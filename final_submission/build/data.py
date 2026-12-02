"""
Single source of truth for every number used in the paper and report.
All values are read from the project's own result files; derived values are
computed here so that text, tables and figures can never disagree.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "results")
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIG = os.path.join(OUT, "figures")
os.makedirs(FIG, exist_ok=True)


def _load(name):
    with open(os.path.join(RES, name), encoding="utf-8") as fh:
        return json.load(fh)


COMP = _load("comparison_results.json")
ABL = _load("ablation_results.json")
CAL = _load("calibration_results.json")
CV = _load("classifier_cv_metrics.json")
GEN = _load("generator_stats.json")

SYSTEMS = ["Naive RAG", "Threshold RAG", "Self-RAG", "SURE-RAG", "ASCP-RAG"]
SYS_LABEL = {
    "Naive RAG": "Naive RAG",
    "Threshold RAG": "Threshold RAG",
    "Self-RAG": "Self-RAG-style",
    "SURE-RAG": "SURE-RAG-style",
    "ASCP-RAG": "ASCP-RAG",
}

# SQuAD 2.0 development set composition (official split, confirmed by the
# positive-class rate 0.499 in the PR curve produced by the pipeline).
N_TOTAL = 11873
N_ANS = 5928
N_UNANS = 5945
N_PASSAGES = 1204          # results/run.log, Step 1
N_ARTICLES = 35            # SQuAD 2.0 dev set Wikipedia articles

FEATURES = [
    "max_similarity", "mean_similarity", "similarity_gap",
    "query_term_coverage", "entity_overlap", "doc_consistency",
    "retrieval_entropy", "bm25_dense_agreement",
]

# results/run.log, Step 4 (feature matrix statistics over 11,873 queries)
FEAT_STATS = {
    "max_similarity":       (0.557, 0.121, 0.201, 0.894),
    "mean_similarity":      (0.436, 0.112, 0.131, 0.775),
    "similarity_gap":       (0.088, 0.080, 0.000, 0.476),
    "query_term_coverage":  (0.842, 0.172, 0.000, 1.000),
    "entity_overlap":       (0.749, 0.208, 0.000, 1.000),
    "doc_consistency":      (0.421, 0.155, 0.005, 0.811),
    "retrieval_entropy":    (0.795, 0.179, 0.070, 1.000),
    "bm25_dense_agreement": (0.630, 0.241, 0.000, 1.000),
}

# results/run.log, Step 5 (|coefficient| of the calibrated LR, averaged over
# calibration folds; features are NOT standardised, so magnitudes are only a
# coarse indication of influence).
FEAT_IMPORTANCE = {
    "mean_similarity": 2.4689,
    "max_similarity": 2.0081,
    "retrieval_entropy": 0.6634,
    "entity_overlap": 0.4559,
    "doc_consistency": 0.3358,
    "similarity_gap": 0.2760,
    "query_term_coverage": 0.2019,
    "bm25_dense_agreement": 0.0732,
}

STAGES = {int(k): v for k, v in COMP["ASCP-RAG"]["stage_distribution"].items()}


def pct(x, nd=1):
    return f"{x * 100:.{nd}f}"


def decomposition(system):
    """Outcome decomposition for systems whose 'answered' set contains only
    non-empty answers (ASCP-RAG, Self-RAG-style, SURE-RAG-style).

    An answered unanswerable question always scores EM = 0, and an abstention
    on an unanswerable question scores EM = 1, hence:
        correct answered   = SelEM * A
        correct abstention = EM * N - SelEM * A
    """
    m = COMP[system]
    A = m["n_answered"]
    correct = round(m["selective_em"] * A)
    abst_u = round(m["exact_match"] * N_TOTAL) - correct
    ans_u = N_UNANS - abst_u
    ans_a = A - ans_u
    wrong_a = ans_a - correct
    abst_a = N_ANS - ans_a
    hall = round(m["hallucination_rate"] * A)
    return {
        "answered": A,
        "correct_answered": correct,
        "wrong_answered_answerable": wrong_a,
        "answered_unanswerable": ans_u,
        "correct_abstention": abst_u,
        "over_abstention": abst_a,
        "hallucinations": hall,
        "low_overlap_answerable": hall - ans_u,
        "abstained": N_TOTAL - A,
    }


DEC = {s: decomposition(s) for s in ("ASCP-RAG", "Self-RAG", "SURE-RAG")}


def tokens_per_answered(system):
    m = COMP[system]
    return m["avg_tokens"] * N_TOTAL / m["n_answered"]


A = COMP["ASCP-RAG"]
NV = COMP["Naive RAG"]
TH = COMP["Threshold RAG"]

DELTA = {
    "em_vs_naive": (A["exact_match"] - NV["exact_match"]) * 100,
    "em_vs_thr": (A["exact_match"] - TH["exact_match"]) * 100,
    "f1_vs_naive": (A["f1_score"] - NV["f1_score"]) * 100,
    "f1_vs_thr": (A["f1_score"] - TH["f1_score"]) * 100,
    "hall_rel_vs_naive": (NV["hallucination_rate"] - A["hallucination_rate"]) / NV["hallucination_rate"] * 100,
    "hall_rel_vs_thr": (TH["hallucination_rate"] - A["hallucination_rate"]) / TH["hallucination_rate"] * 100,
    "tok_rel_vs_naive": (NV["avg_tokens"] - A["avg_tokens"]) / NV["avg_tokens"] * 100,
}

if __name__ == "__main__":
    import pprint
    pprint.pprint(DEC)
    pprint.pprint(DELTA)
    print({s: round(tokens_per_answered(s), 1) for s in SYSTEMS})
    print(STAGES)
