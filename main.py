"""
ASCP-RAG Final — Main Evaluation Pipeline
==========================================
End-to-end evaluation on the full SQuAD 2.0 dev set
using the local Ollama model (qwen2.5:3b).

Pipeline steps:
  1.  Download / load SQuAD 2.0 dev set (ALL examples)
  2.  Build FAISS + BM25 retrieval indices
  3.  Retrieve for every query
  4.  Extract 8-D sufficiency features
  5.  Train calibrated sufficiency classifier (5-fold CV)
  6.  Calibration analysis (ECE, Brier)
  7.  Run 4 baselines + ASCP-RAG
  8.  Compute full metric suite
  9.  Ablation study (feature + classifier)
  10. Generate all publication figures
  11. Save JSON results
"""

from __future__ import annotations

import concurrent.futures
import json
import logging
import os
import sys
import time
import warnings
from datetime import datetime
from typing import Dict, List

import numpy as np
from tqdm import tqdm

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=RuntimeWarning)

# ---- make the package importable from its own directory ----
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ascp_rag_final.config as cfg
from ascp_rag_final.data.squad_loader import SQuADLoader
from ascp_rag_final.core.embeddings   import EmbeddingModel
from ascp_rag_final.core.hybrid_retriever import HybridRetriever
from ascp_rag_final.core.generator    import AnswerGenerator
from ascp_rag_final.sufficiency.feature_extractor import FeatureExtractor
from ascp_rag_final.sufficiency.classifier        import SufficiencyClassifier
from ascp_rag_final.sufficiency.calibration       import CalibrationAnalyzer
from ascp_rag_final.sufficiency.cascaded_gate     import CascadedSufficiencyGate
from ascp_rag_final.evaluation.metrics    import RAGMetrics
from ascp_rag_final.evaluation.baselines  import (
    NaiveRAGBaseline, ThresholdRAGBaseline,
    SelfRAGStyleBaseline, SURERAGStyleBaseline,
)
import ascp_rag_final.visualization.plots as viz

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(
            stream=open(sys.stdout.fileno(), mode="w", encoding="utf-8", buffering=1)
        ),
        logging.FileHandler(
            os.path.join(cfg.RESULTS_DIR, "run.log"), mode="w", encoding="utf-8"
        ),
    ],
)
log = logging.getLogger("ascp_rag_final")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _banner(title: str) -> None:
    log.info("=" * 70)
    log.info(f"  {title}")
    log.info("=" * 70)


def _step(n: int, desc: str) -> None:
    log.info("")
    log.info("-" * 60)
    log.info(f"  Step {n}: {desc}")
    log.info("-" * 60)



def _json_safe(obj):
    """Recursively convert numpy types to native Python."""
    if isinstance(obj, (np.integer,)):        return int(obj)
    if isinstance(obj, (np.floating,)):       return float(obj)
    if isinstance(obj, np.ndarray):           return obj.tolist()
    if isinstance(obj, dict):                 return {k: _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):        return [_json_safe(v) for v in obj]
    return obj


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def main() -> Dict:
    _banner("ASCP-RAG Final — Full SQuAD 2.0 Evaluation")
    log.info(f"  Started : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log.info(f"  LLM     : {cfg.LLM_PROVIDER} / {cfg.OLLAMA_MODEL}")
    log.info(f"  Dataset : SQuAD 2.0 (USE_ALL={cfg.USE_ALL_SQUAD})")
    log.info(f"  Seed    : {cfg.RANDOM_SEED}")
    t_global = time.time()

    # ================================================================
    # Step 1 — Load SQuAD 2.0
    # ================================================================
    _step(1, "Loading SQuAD 2.0 Dataset")
    loader  = SQuADLoader(data_cache=cfg.DATA_CACHE, seed=cfg.RANDOM_SEED)
    samples, passages = loader.load(
        url       = cfg.SQUAD_DEV_URL,
        filename  = cfg.SQUAD_DEV_FILENAME,
        n_answerable   = cfg.SQUAD_ANSWERABLE,
        n_unanswerable = cfg.SQUAD_UNANSWERABLE,
        use_all   = cfg.USE_ALL_SQUAD,
    )
    labels = np.array(loader.get_labels(samples))
    log.info(f"  Samples : {len(samples):,}")
    log.info(f"  KB size : {len(passages):,} passages")

    # ================================================================
    # Step 2 — Build retrieval indices
    # ================================================================
    _step(2, "Building FAISS + BM25 Indices")
    emb_model = EmbeddingModel(
        model_name = cfg.EMBEDDING_MODEL,
        batch_size = cfg.EMBEDDING_BATCH,
        cache_dir  = os.path.join(cfg.DATA_CACHE, "emb_cache"),
    )
    retriever = HybridRetriever(
        embedding_model = emb_model,
        rrf_k           = cfg.RRF_K,
        retrieve_pool   = cfg.RETRIEVE_POOL,
    )
    retriever.build_index(passages)

    # ================================================================
    # Step 3 — Retrieve for all queries
    # ================================================================
    _step(3, f"Retrieving top-{cfg.TOP_K} docs for {len(samples):,} queries")
    retrieval_results = []
    for sample in tqdm(samples, desc="  Retrieving", ncols=80):
        retrieval_results.append(retriever.retrieve(sample["question"], top_k=cfg.TOP_K))
    log.info(f"  [OK] Retrieval complete")

    # ================================================================
    # Step 4 — Feature extraction
    # ================================================================
    _step(4, "Extracting 8-D Sufficiency Features")
    feat_extractor = FeatureExtractor(embedding_model=emb_model)
    X = feat_extractor.extract_batch(
        [s["question"] for s in samples], retrieval_results
    )
    log.info(f"  Feature matrix shape: {X.shape}")
    for i, name in enumerate(feat_extractor.FEATURE_NAMES):
        v = X[:, i]
        log.info(f"    {name:25s}  mean={v.mean():.3f}  std={v.std():.3f}  "
                 f"min={v.min():.3f}  max={v.max():.3f}")

    # ================================================================
    # Step 5 — Train classifier
    # ================================================================
    _step(5, "Training Sufficiency Classifier (5-Fold CV)")
    clf    = SufficiencyClassifier(cfg.CLASSIFIER_TYPE, cv_folds=cfg.CV_FOLDS)
    cv_m   = clf.train(X, labels, calibrate=True)
    log.info(f"  CV Accuracy : {cv_m['accuracy']:.4f}")
    log.info(f"  CV AUROC    : {cv_m['auroc']:.4f}")
    log.info(f"  CV AUPRC    : {cv_m['auprc']:.4f}")
    log.info(f"  CV F1       : {cv_m['f1']:.4f}")

    y_scores = clf.predict_proba(X)
    importance = clf.get_feature_importance()
    log.info("  Feature importances (sorted):")
    for feat, imp in sorted(importance.items(), key=lambda x: abs(x[1]), reverse=True):
        log.info(f"    {feat:25s}: {imp:.4f}")

    # ================================================================
    # Step 6 — Calibration
    # ================================================================
    _step(6, "Calibration Analysis")
    cal_analyser = CalibrationAnalyzer()
    cal_sum = cal_analyser.summary(labels.astype(float), y_scores)
    log.info(f"  ECE         : {cal_sum['ece']:.4f}")
    log.info(f"  Brier Score : {cal_sum['brier_score']:.4f}")

    # ================================================================
    # Step 7 — Run all systems
    # ================================================================
    _step(7, "Running All Systems")
    generator  = AnswerGenerator(
        ollama_url   = cfg.OLLAMA_BASE_URL,
        ollama_model = cfg.OLLAMA_MODEL,
        gemini_key   = cfg.GEMINI_API_KEY,
        gemini_model = cfg.GEMINI_MODEL,
        timeout      = cfg.OLLAMA_TIMEOUT,
        max_tokens   = cfg.OLLAMA_MAX_TOKENS,
        temperature  = cfg.OLLAMA_TEMPERATURE,
    )
    gate = CascadedSufficiencyGate(
        feature_extractor = feat_extractor,
        classifier        = clf,
        retriever         = retriever,
        tau_high          = cfg.TAU_HIGH,
        tau_low           = cfg.TAU_LOW,
        tau_mid           = cfg.TAU_MID,
        alpha             = cfg.ALPHA,
        t_max             = cfg.T_MAX,
    )
    metrics_computer = RAGMetrics()
    all_results: Dict[str, Dict] = {}

    # Pre-generate candidate responses concurrently (8 workers) so baselines run at 0ms cache speed
    log.info("\n  Pre-generating candidate responses with 8 concurrent workers ...")
    def _gen_worker(idx):
        sample = samples[idx]
        top_docs = retrieval_results[idx].documents[:cfg.TOP_K]
        generator.generate(sample["question"], top_docs)
        if idx % 100 == 0:
            generator.save_cache()

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        list(tqdm(pool.map(_gen_worker, range(len(samples))), total=len(samples), desc="    LLM Inference", ncols=80))
    generator.save_cache()

    # --- 4 Baselines ---
    baselines = [
        ("Naive RAG",     NaiveRAGBaseline()),
        ("Threshold RAG", ThresholdRAGBaseline()),
        ("Self-RAG",      SelfRAGStyleBaseline()),
        ("SURE-RAG",      SURERAGStyleBaseline()),
    ]
    for bname, baseline in baselines:
        log.info(f"\n  Running {bname} ...")
        preds, answered, lats, toks = [], [], [], []
        for i, sample in enumerate(tqdm(samples, desc=f"    {bname}", ncols=80, leave=False)):
            res = baseline.run(sample["question"], retrieval_results[i], generator)
            preds.append(res.answer if not res.abstained else "")
            answered.append(not res.abstained)
            lats.append(res.latency_ms)
            toks.append(res.tokens)

        m = metrics_computer.compute(
            predictions   = preds,
            samples       = samples,
            answered_mask = answered,
            y_true        = labels,
            y_scores      = y_scores,
            latencies     = lats,
            token_counts  = toks,
        )
        all_results[bname] = m
        log.info(f"    EM={m['exact_match']:.3f}  F1={m['f1_score']:.3f}  "
                 f"Cov={m['coverage']:.3f}  Hall={m['hallucination_rate']:.3f}")

    # --- ASCP-RAG ---
    log.info("\n  Running ASCP-RAG ...")
    ascp_preds, ascp_answered, ascp_lats, ascp_toks, ascp_stages = [], [], [], [], []

    for i, sample in enumerate(tqdm(samples, desc="    ASCP-RAG", ncols=80, leave=False)):
        t0       = time.time()
        decision = gate.decide(sample["question"], retrieval_results[i])
        gate_ms  = (time.time() - t0) * 1000

        if decision.decision == "answer":
            top_docs = decision.retrieval_result.documents[:cfg.TOP_K]
            gr       = generator.generate(sample["question"], top_docs)
            # Step 9: Hallucination Guard (abstain if ungrounded)
            if gr.is_hallucination or not gr.answer.strip():
                ascp_preds.append("")
                ascp_answered.append(False)
                ascp_toks.append(0)
            else:
                ascp_preds.append(gr.answer)
                ascp_answered.append(True)
                ascp_toks.append(max(len(" ".join(top_docs).split()), 1))
        else:
            ascp_preds.append("")
            ascp_answered.append(False)
            ascp_toks.append(0)

        ascp_lats.append(gate_ms)
        ascp_stages.append(decision.stage)

    ascp_m = metrics_computer.compute(
        predictions   = ascp_preds,
        samples       = samples,
        answered_mask = ascp_answered,
        y_true        = labels,
        y_scores      = y_scores,
        latencies     = ascp_lats,
        token_counts  = ascp_toks,
    )
    stage_counts = {1: 0, 2: 0, 3: 0}
    for s in ascp_stages:
        stage_counts[s] = stage_counts.get(s, 0) + 1
    ascp_m["stage_distribution"] = stage_counts
    all_results["ASCP-RAG"] = ascp_m

    log.info(f"    EM={ascp_m['exact_match']:.3f}  F1={ascp_m['f1_score']:.3f}  "
             f"Cov={ascp_m['coverage']:.3f}  Hall={ascp_m['hallucination_rate']:.3f}  "
             f"SelEM={ascp_m['selective_em']:.3f}")
    log.info(f"    Stage counts: S1={stage_counts[1]}, S2={stage_counts[2]}, S3={stage_counts[3]}")

    # ================================================================
    # Step 8 — Comparison table
    # ================================================================
    _step(8, "Results Summary")
    hdr = f"{'System':<20} {'EM%':>6} {'F1%':>6} {'SelEM%':>7} {'Cov%':>6} {'Risk%':>6} {'Hall%':>6} {'Lat':>7} {'Tok':>5}"
    log.info(hdr)
    log.info("-" * 70)
    for sname, m in all_results.items():
        log.info(
            f"  {sname:<18} "
            f"{m['exact_match']*100:>6.1f} "
            f"{m['f1_score']*100:>6.1f} "
            f"{m['selective_em']*100:>7.1f} "
            f"{m['coverage']*100:>6.1f} "
            f"{m['selective_risk']*100:>6.1f} "
            f"{m['hallucination_rate']*100:>6.2f} "
            f"{m['avg_latency_ms']:>7.1f} "
            f"{m['avg_tokens']:>5.0f}"
        )

    # ================================================================
    # Step 9 - Ablation study
    # ================================================================
    _step(9, "Ablation Study (Feature + Classifier)")
    ablation_results: Dict[str, Dict] = {}

    # (a) Feature ablation
    for fi, fname in enumerate(feat_extractor.FEATURE_NAMES):
        X_abl            = X.copy()
        X_abl[:, fi]     = 0.0
        clf_abl          = SufficiencyClassifier("logistic_regression", cv_folds=3)
        m_abl            = clf_abl.train(X_abl, labels, calibrate=True)
        ablation_results[f"no_{fname}"] = m_abl
        log.info(f"  Without {fname:25s}: AUROC={m_abl['auroc']:.4f}  "
                 f"(d={m_abl['auroc']-cv_m['auroc']:+.4f})")


    # (b) Classifier comparison
    for clf_type in ["random_forest", "gradient_boosting"]:
        clf_alt  = SufficiencyClassifier(clf_type, cv_folds=3)
        m_alt    = clf_alt.train(X, labels, calibrate=True)
        ablation_results[clf_type] = m_alt
        log.info(f"  {clf_type:28s}: AUROC={m_alt['auroc']:.4f}")

    ablation_results["logistic_regression"] = cv_m   # full model baseline

    # ================================================================
    # Step 10 — Generate all figures
    # ================================================================
    _step(10, "Generating Publication Figures")
    fig_dir = cfg.FIGURES_DIR

    figures = [
        ("Main Comparison",       lambda: viz.plot_main_comparison(all_results, fig_dir)),
        ("Selective Metrics",     lambda: viz.plot_selective_metrics(all_results, fig_dir)),
        ("Latency & Tokens",      lambda: viz.plot_latency_tokens(all_results, fig_dir)),
        ("Ablation Study",        lambda: viz.plot_ablation_study(ablation_results, cv_m["auroc"], fig_dir)),
        ("Classifier Comparison", lambda: viz.plot_classifier_comparison(ablation_results, fig_dir)),
        ("Cascade Distribution",  lambda: viz.plot_cascade_distribution(stage_counts, fig_dir)),
        ("ROC / PR Curves",       lambda: viz.plot_roc_pr_curves(labels, y_scores, fig_dir)),
        ("Reliability Diagram",   lambda: viz.plot_reliability_diagram(labels.astype(float), y_scores, cal_sum["ece"], fig_dir)),
        ("Feature Importance",    lambda: viz.plot_feature_importance(importance, fig_dir)),
        ("Pareto Frontier",       lambda: viz.plot_pareto_frontier(all_results, fig_dir)),
        ("Risk-Coverage Curve",   lambda: viz.plot_risk_coverage_curve(all_results, fig_dir)),
        ("Summary Table",         lambda: viz.plot_summary_table(all_results, fig_dir)),
    ]

    for fig_name, fn in figures:
        try:
            path = fn()
            log.info(f"  [OK] {fig_name:<28}  ->  {os.path.basename(path)}")
        except Exception as e:
            log.warning(f"  [!!] {fig_name} failed: {e}")

    # ================================================================
    # Step 11 — Save JSON results
    # ================================================================
    _step(11, "Saving Results")

    with open(os.path.join(cfg.RESULTS_DIR, "comparison_results.json"), "w") as fh:
        json.dump(_json_safe(all_results), fh, indent=2)
    with open(os.path.join(cfg.RESULTS_DIR, "ablation_results.json"), "w") as fh:
        json.dump(_json_safe(ablation_results), fh, indent=2)
    with open(os.path.join(cfg.RESULTS_DIR, "calibration_results.json"), "w") as fh:
        json.dump(_json_safe(cal_sum), fh, indent=2)
    with open(os.path.join(cfg.RESULTS_DIR, "classifier_cv_metrics.json"), "w") as fh:
        json.dump(_json_safe(cv_m), fh, indent=2)
    with open(os.path.join(cfg.RESULTS_DIR, "generator_stats.json"), "w") as fh:
        json.dump(generator.get_stats(), fh, indent=2)

    log.info(f"  Results -> {cfg.RESULTS_DIR}")
    log.info(f"  Figures -> {cfg.FIGURES_DIR}")

    # ================================================================
    # Final summary
    # ================================================================
    elapsed = time.time() - t_global
    _banner("PIPELINE COMPLETE")
    log.info(f"  Wall-time     : {elapsed:.1f}s  ({elapsed/60:.1f} min)")
    log.info(f"  Generator calls: {generator.get_stats()['total_calls']}")
    log.info("")

    naive = all_results.get("Naive RAG",  {})
    ascp  = all_results.get("ASCP-RAG",  {})
    em_delta   = (ascp.get("exact_match", 0)  - naive.get("exact_match", 0))  * 100
    f1_delta   = (ascp.get("f1_score",    0)  - naive.get("f1_score",    0))  * 100
    hall_delta = (naive.get("hallucination_rate", 0) - ascp.get("hallucination_rate", 0)) * 100

    log.info(f"  Naive RAG  : EM={naive.get('exact_match',0):.1%}  F1={naive.get('f1_score',0):.1%}  Hall={naive.get('hallucination_rate',0):.2%}")
    log.info(f"  ASCP-RAG   : EM={ascp.get('exact_match',0):.1%}   F1={ascp.get('f1_score',0):.1%}  Hall={ascp.get('hallucination_rate',0):.2%}  SelEM={ascp.get('selective_em',0):.1%}  Cov={ascp.get('coverage',0):.1%}")
    log.info(f"  Improvement: EM {em_delta:+.1f}pp  F1 {f1_delta:+.1f}pp  Hallucination {hall_delta:+.1f}pp")
    log.info(f"  Figures generated: {cfg.FIGURES_DIR}")
    generator.save_cache()

    return all_results


if __name__ == "__main__":
    main()
