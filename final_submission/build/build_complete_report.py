"""
Build Paper 2: Complete PBL-2 Final Project Report in IEEE Format
  Output: final_submission/ASCP_RAG_PBL2_Complete_Report.docx & .pdf
Uses IEEE formatting conventions (Times New Roman, Roman-numeral sections,
IEEE tables/captions, native Word OMML equations, numbered IEEE citations)
in a clean single-column technical report layout suitable for PBL-2 submission.
"""
import os
import sys
import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import (
    COMP, ABL, CAL, CV, GEN, SYSTEMS, SYS_LABEL, FEATURES, FEAT_STATS,
    FEAT_IMPORTANCE, STAGES, DEC, DELTA, N_TOTAL, N_ANS, N_UNANS,
    N_PASSAGES, N_ARTICLES, FIG, OUT, pct, tokens_per_answered
)
from refs import REFS
from ieee_docx import (
    TEMPLATE_PATH, clear_document_body, configure_a4_section,
    add_page_number_footer, add_rich_runs, add_body_para, add_bullet_para,
    add_h1, add_h2, add_h3, add_omml_equation, add_figure, add_ieee_table,
    add_algorithm_box, add_reference, convert_to_pdf_via_word
)


def build_report():
    doc = docx.Document(TEMPLATE_PATH)
    clear_document_body(doc)

    # Clean single-column IEEE Technical Report layout (A4, 0.75 in margins -> 6.77 in text width)
    sec0 = doc.sections[0]
    configure_a4_section(sec0, cols=1, left_in=0.75, right_in=0.75, top_in=0.75, bottom_in=0.80)
    add_page_number_footer(sec0)
    BODY_W = 6.77

    # =========================================================================
    # COVER / TITLE BLOCK (IEEE Technical Report Header)
    # =========================================================================
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(4)
    p_top.paragraph_format.space_after = Pt(4)
    r_top = p_top.add_run("PROJECT BASED LEARNING – 2 (17M17CS121 / 25M87CS211) • FINAL TECHNICAL REPORT")
    r_top.font.name = "Times New Roman"
    r_top.font.size = Pt(9.5)
    r_top.bold = True

    p_title = doc.add_paragraph(style="paper title" if "paper title" in doc.styles else "Normal")
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(6)
    r_t = p_title.add_run(
        "ASCP-RAG: Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation "
        "for Hallucination Mitigation"
    )
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(20)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(10)
    r_s = p_sub.add_run(
        "Department of Computer Science & Engineering • Jaypee Institute of Information Technology, "
        "Sector 62, Noida, India • ODD Semester 2026"
    )
    r_s.font.name = "Times New Roman"
    r_s.font.size = Pt(10)
    r_s.italic = True

    # Project Metadata & Team Tables (verified from Review 4 PDF)
    add_ieee_table(
        doc,
        "PROJECT METADATA",
        ["Field", "Details"],
        [
            ["Course / Subject", "Project Based Learning — 2 (17M17CS121 / 25M87CS211)"],
            ["Academic Session", "ODD Semester 2026"],
            ["Institution", "Jaypee Institute of Information Technology (JIIT), Sector 62, Noida"],
            ["Department", "Computer Science & Engineering (CSE)"],
            ["Faculty Guides", "Dr. Ankita Jaiswal & Dr. Dhanalekshmi Gopinathan"],
            ["Primary Benchmark", "Full SQuAD 2.0 Development Set (11,873 queries; 1,204 passages)"],
            ["Local LLM Backend", "Ollama (`qwen2.5:3b`) with Gemini & Extractive Fallback"],
        ],
        [1.85, 4.90],
        font_size_pt=8.5,
    )

    add_ieee_table(
        doc,
        "PROJECT TEAM & MODULE OWNERSHIP",
        ["Team Member", "Enrollment No.", "Primary Engineering Responsibility"],
        [
            ["Aryan Singh", "22803008", "Evaluation & Baselines Module Lead (`evaluation/metrics.py`, `baselines.py`)"],
            ["Abhinav Singh", "22803010", "Progressive Retrieval & Generation Lead (`core/generator.py`, `app.py`)"],
            ["Shivam Chaudhary", "22803025", "Sufficiency Classification & Feature Engineering Lead (`sufficiency/*`)"],
        ],
        [1.50, 1.25, 4.00],
        font_size_pt=8.5,
    )

    # Abstract & Index Terms
    p_abs = doc.add_paragraph(style="Abstract" if "Abstract" in doc.styles else "Normal")
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.space_before = Pt(4)
    p_abs.paragraph_format.space_after = Pt(4)
    p_abs.paragraph_format.line_spacing = 1.08
    add_rich_runs(
        p_abs,
        "**Abstract—**This report documents the complete design, implementation, engineering evolution, and "
        "full-scale experimental validation of **ASCP-RAG** (*Adaptive Sufficiency-Calibrated Progressive "
        "Retrieval-Augmented Generation*), developed as our Project Based Learning – 2 (PBL-2) capstone at "
        "Jaypee Institute of Information Technology. Conventional Retrieval-Augmented Generation (RAG) "
        "pipelines unconditionally invoke a Large Language Model (LLM) on top-$k$ retrieved passages, causing "
        "high rates of extrinsic hallucination and wasted computation when retrieved evidence is incomplete or "
        "when queries are unanswerable. ASCP-RAG resolves this by introducing a pre-generation, "
        "Platt-calibrated selective prediction gate driven by an 8-dimensional retrieval-side feature vector "
        "extracted from a hybrid dense–sparse index (FAISS `IndexFlatIP` over 384-dimensional "
        "`all-MiniLM-L6-v2` embeddings and `BM25Okapi`, fused via Reciprocal Rank Fusion with $k=60$). A "
        "three-stage cascaded gate triages queries across a fast statistical gate ($\\tau_{\\text{high}}=0.60$, "
        "$\\tau_{\\text{low}}=0.35$), a dense-score fusion tier ($\\alpha=0.60$, $\\tau_{\\text{mid}}=0.48$), and "
        "a progressive re-retrieval loop ($T_{\\text{max}}=3$, $k \\le 30$), routing surviving queries to a "
        "locally hosted `qwen2.5:3b` generator protected by a 30% content-token hallucination guard. Scaling "
        "from our Review 4 200-query pilot to the **entire 11,873-query SQuAD 2.0 development set** (5,928 "
        "answerable and 5,945 unanswerable across 1,204 passages), ASCP-RAG achieves **54.75% Exact Match** "
        "and **58.11% F1**, outperforming Naive RAG (+5.49 pp EM), Threshold RAG (+2.32 pp EM), Self-RAG-style "
        "(+5.95 pp EM), and SURE-RAG-style (+5.96 pp EM). It lowers the hallucination rate from 52.51% to "
        "**35.61%** (-32.19% relative), reduces mean context words per query from 646.6 to **312.7** (-51.64%), "
        "and attains near-ideal probability calibration (**ECE = 0.0094**).",
        font_size_pt=9.5,
    )

    p_kw = doc.add_paragraph(style="key words" if "key words" in doc.styles else "Normal")
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(0)
    p_kw.paragraph_format.space_after = Pt(10)
    add_rich_runs(
        p_kw,
        "*Index Terms—*Retrieval-augmented generation, context sufficiency, selective classification, "
        "Platt scaling, cascaded gating, hallucination mitigation, SQuAD 2.0, software engineering.",
        font_size_pt=9.5,
    )

    # =========================================================================
    # I. INTRODUCTION AND PROJECT EVOLUTION
    # =========================================================================
    add_h1(doc, "I. Introduction and Project Evolution")

    add_h2(doc, "A. Problem Background and Motivation")
    add_body_para(
        doc,
        "Large Language Models (LLMs) exhibit strong fluency and reasoning but remain constrained by static "
        "parametric knowledge cutoffs and factual confabulation [4], [5]. Retrieval-Augmented Generation (RAG) "
        "[1]–[3], [6] mitigates parametric staleness by grounding generation in passages retrieved from an "
        "external corpus. However, production RAG pipelines almost universally assume that top-$k$ retrieved "
        "documents are both *relevant* and *sufficient* to answer the query. When retrieval surfaces topically "
        "related distractors—or when the user asks an unanswerable question—unconditional autoregressive "
        "decoding produces plausible yet fabricated answers [13], [20]. Existing corrective methods such as "
        "Self-RAG [8], FLARE [9], CRAG [10], and DRAGIN [11] either require fine-tuning the generator, incur "
        "multiple decoding passes, or inspect token-level probabilities unavailable in lightweight local "
        "serving setups."
    )
    add_body_para(
        doc,
        "Our PBL-2 project addresses this gap by moving sufficiency estimation *before* LLM generation. "
        "By extracting eight inexpensive statistical, lexical, entity, and rank-agreement signals directly "
        "from hybrid dense–sparse retrieval outputs and calibrating a logistic regression gate via Platt "
        "scaling [28], ASCP-RAG decides whether to answer immediately, fuse dense scores, run progressive "
        "re-retrieval, or abstain—without wasting LLM tokens on hopeless contexts."
    )

    add_h2(doc, "B. Project Milestones: From Review 3 Pilot to Full-Scale Validation")
    add_body_para(
        doc,
        "The ASCP-RAG system was developed iteratively across four PBL-2 review cycles during ODD Semester "
        "2026, as summarized in Fig. 1 and Table I. During **Review 3** (September 14–19, 2026), the team "
        "established the core retrieval, 8-dimensional feature extraction, Platt-calibrated classifier, and "
        "three-stage gate on a 200-query SQuAD 2.0 subset. During **Review 4** (September 20 – October 3, "
        "2026), we implemented the four baseline systems (Naive, Threshold, Self-RAG-style, SURE-RAG-style), "
        "integrated local Ollama `qwen2.5:3b` generation, and conducted a 200-query benchmark and sensitivity "
        "study. Between **Review 5** and **Review 6**, we refactored the codebase into the modular "
        "`ascp_rag_final` architecture, replaced substring heuristics with NLTK tokenization and `BM25Okapi`, "
        "enabled full-corpus indexing (`1,204` unique passages), and executed the full **11,873-query** "
        "evaluation (`results/run.log`, October 30, 2026) alongside an interactive Streamlit research dashboard "
        "(`app.py`)."
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_timeline.png"),
        "Fig. 1. PBL-2 engineering timeline across Reviews 3–6 and the full 11,873-query SQuAD 2.0 evaluation.",
        width_in=6.20,
    )

    add_ieee_table(
        doc,
        "TABLE I. EVOLUTION FROM REVIEW 4 PILOT TO FINAL FULL-SCALE EVALUATION",
        ["Dimension", "Review 4 Pilot (Oct 4, 2026)", "Final System (`run.log`, Oct 30, 2026)"],
        [
            ["Evaluation Dataset", "200 SQuAD 2.0 queries (100 ans. + 100 unans.)", "All **11,873** SQuAD 2.0 dev queries (5,928 + 5,945)"],
            ["Knowledge Base", "Subset passages", "All **1,204** unique Wikipedia dev passages"],
            ["Sparse Retrieval & Tokens", "Initial prototype tokenizer", "NLTK `word_tokenize` + stopwords + `BM25Okapi`"],
            ["Classifier CV & Calibration", "AUROC = 0.539, ECE = 0.035", "**AUROC = 0.6412**, AUPRC = 0.6215, **ECE = 0.0094**"],
            ["Stage 1 / Stage 2 / Stage 3", "0% / 75.0% / 25.0% (Stage 1 unused)", "**36.56% / 35.80% / 27.64%** (all 3 stages active)"],
            ["ASCP-RAG EM / F1 / Halluc.", "52.0% / 57.4% / 0.9% (small-sample)", "**54.75% / 58.11% / 35.61%** (statistically grounded)"],
        ],
        [1.70, 2.35, 2.70],
        font_size_pt=8.0,
    )

    # =========================================================================
    # II. LITERATURE SURVEY AND RESEARCH GAPS
    # =========================================================================
    add_h1(doc, "II. Literature Survey and Research Gaps")
    add_body_para(
        doc,
        "Our literature survey spans foundational RAG [1]–[3], hallucination taxonomies [4]–[6], [21], "
        "adaptive and self-reflective RAG [8]–[12], [14], context sufficiency and selective QA [13], [15], "
        "[16], [20], [22], [23], context compression [17], and retrieval/calibration primitives [24]–[31]. "
        "Table II synthesizes key prior studies alongside the gaps addressed by ASCP-RAG."
    )
    add_ieee_table(
        doc,
        "TABLE II. SYNTHESIS OF PRIOR LITERATURE AND IDENTIFIED RESEARCH GAPS",
        ["Study", "Core Mechanism", "Primary Limitation Addressed by ASCP-RAG"],
        [
            ["Naive RAG (Lewis et al. [1])", "Dense DPR + unconditional decoding", "No sufficiency check; hallucinates on unanswerable queries"],
            ["Self-RAG (Asai et al. [8])", "Fine-tuned reflection tokens", "Requires LLM fine-tuning and decoding before critique"],
            ["FLARE / DRAGIN [9], [11]", "Mid-generation token uncertainty", "Requires token-level logprobs and repeated mid-gen retrieval"],
            ["CRAG (Yan et al. [10])", "T5 retrieval evaluator + corrective search", "Separate neural evaluator overhead without Platt calibration"],
            ["Adaptive-RAG (Jeong et al. [12])", "Complexity router (0/1/multi-step)", "Routes by query complexity, not retrieved-context sufficiency"],
            ["Sufficient Context (Joren et al. [13])", "Separates relevance from sufficiency", "Uses LLM autorater rather than microsecond retrieval features"],
            ["SURE-RAG (Qiu et al. [16])", "Evidence verification + uncertainty", "Evaluates claims post-retrieval/generation on longer texts"],
            ["RECOMP (Xu et al. [17])", "Extractive/abstractive compression", "Requires trained neural compressor models"],
        ],
        [1.95, 2.15, 2.65],
        font_size_pt=8.0,
    )
    add_body_para(
        doc,
        "Five research gaps emerge directly from this synthesis: (1) conflating dense cosine similarity with "
        "answer sufficiency; (2) paying full LLM generation latency before detecting ungrounded contexts; "
        "(3) relying on uncalibrated heuristic thresholds; (4) failing to escalate borderline queries to "
        "deeper retrieval; and (5) evaluating on small subsamples rather than full-scale benchmarks."
    )

    # =========================================================================
    # III. SYSTEM ARCHITECTURE AND CODEBASE ORGANIZATION
    # =========================================================================
    add_h1(doc, "III. System Architecture and Codebase Organization")
    add_body_para(
        doc,
        "The final repository (`pbl2-project`) is organized into five core Python packages orchestrated by "
        "`main.py` (and `run.py`), centralized configuration in `config.py`, and an interactive Streamlit "
        "research dashboard (`app.py`). Fig. 2 maps the package hierarchy and data flow across modules, and "
        "Table III inventories every source file verified in the repository."
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_modules.png"),
        "Fig. 2. Modular software architecture of the `pbl2-project` repository.",
        width_in=6.20,
    )

    add_ieee_table(
        doc,
        "TABLE III. VERIFIED REPOSITORY MODULE AND FILE INVENTORY",
        ["Package / File", "Key Classes / Functions", "Engineering Role"],
        [
            ["`config.py`", "Hyperparameter constants", "Centralizes model, retrieval, gate, LLM, and plot settings"],
            ["`main.py`, `run.py`", "`main()` (11-step pipeline)", "End-to-end indexing, CV, benchmarking, ablation, JSON & plots"],
            ["`data/squad_loader.py`", "`SQuADLoader`", "Downloads/caches `dev-v2.0.json`, extracts 11,873 QAs & 1,204 passages"],
            ["`core/embeddings.py`", "`EmbeddingModel`", "384-d `all-MiniLM-L6-v2` encoder with disk embedding cache"],
            ["`core/hybrid_retriever.py`", "`HybridRetriever`, `RetrievalResult`", "FAISS `IndexFlatIP` + `BM25Okapi` (NLTK) + RRF ($k=60$)"],
            ["`core/generator.py`", "`AnswerGenerator`, `GeneratorStats`", "Ollama (`qwen2.5:3b`) -> Gemini -> Extractive fallback + disk cache"],
            ["`sufficiency/feature_extractor.py`", "`FeatureExtractor`", "Computes 8-D sufficiency feature vector per query–context pair"],
            ["`sufficiency/classifier.py`", "`SufficiencyClassifier`", "5-fold CV + 3-fold Platt-calibrated LR / RF / GBT / SVM"],
            ["`sufficiency/calibration.py`", "`CalibrationAnalyzer`", "Computes Expected Calibration Error (ECE) and Brier score"],
            ["`sufficiency/cascaded_gate.py`", "`CascadedSufficiencyGate`", "3-stage decision gate (`_stage1`, `_stage2`, `_stage3`)"],
            ["`evaluation/metrics.py`", "`RAGMetrics`", "Multi-answer SQuAD 2.0 EM/F1, selective metrics, hallucination rate"],
            ["`evaluation/baselines.py`", "4 baseline classes", "Naive RAG, Threshold RAG, Self-RAG-style, SURE-RAG-style"],
            ["`visualization/plots.py`", "12 plotting functions", "300 DPI IEEE-styled empirical figures"],
            ["`app.py`", "Streamlit dashboard", "Interactive explorer for `results/` and `figures/`"],
        ],
        [1.80, 1.80, 3.15],
        font_size_pt=7.8,
    )

    # =========================================================================
    # IV. METHODOLOGY AND MATHEMATICAL DESIGN
    # =========================================================================
    add_h1(doc, "IV. Methodology and Mathematical Design")
    add_body_para(
        doc,
        "Fig. 3 presents the complete ASCP-RAG execution flow from query ingestion to final answer or "
        "abstention."
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_architecture.png"),
        "Fig. 3. End-to-end ASCP-RAG data flow: hybrid retrieval, 8-D feature extraction, tri-stage "
        "cascaded sufficiency gate, Qwen2.5-3B generator, and 30% token-overlap hallucination guard.",
        width_in=6.50,
    )

    add_h2(doc, "A. Hybrid Dense–Sparse Retrieval and RRF")
    add_body_para(
        doc,
        "All $1,204$ unique passages are embedded with `all-MiniLM-L6-v2` ($L_2$-normalized, $d=384$) and "
        "indexed in FAISS `IndexFlatIP` [24], [25], where inner product equals cosine similarity. Sparse "
        "indexing uses `BM25Okapi` [26] over NLTK-tokenized alphabetic tokens excluding English stopwords. "
        "Each modality retrieves a pool of $P=40$ candidates ($\\max(2k, 40)$ during progressive expansion), "
        "and Reciprocal Rank Fusion [27] ($k_{\\mathrm{rrf}}=60$) merges both rankings without needing "
        "cross-modal score normalization:"
    )
    add_omml_equation(
        doc,
        r"\mathrm{RRF}(d) = \frac{1}{60 + r_{\mathrm{dense}}(d)} + \frac{1}{60 + r_{\mathrm{sparse}}(d)}",
        "(1)",
        col_w_in=BODY_W,
    )
    add_body_para(
        doc,
        "where $r_{\\mathrm{dense}}(d)$ and $r_{\\mathrm{sparse}}(d)$ are the 1-based ranks of passage $d$ in "
        "each pool; the top-$k=5$ passages by $\\mathrm{RRF}(d)$ form the initial context $\\mathcal{C}_0$."
    )

    add_h2(doc, "B. Eight-Dimensional Sufficiency Feature Representation")
    add_body_para(
        doc,
        "Given query $q$ and top-$k$ retrieved passages $\\mathcal{C}$, `FeatureExtractor` computes eight "
        "retrieval-side features without invoking any LLM. Six are direct statistics: `max_similarity`, "
        "`mean_similarity`, `similarity_gap` (top-1 minus top-2 dense score), `query_term_coverage` (content-word "
        "overlap ratio), `entity_overlap` (proper nouns, numbers, quotes, and $\\ge 6$-char terms), and "
        "`doc_consistency` (mean pairwise cosine similarity among passages). Two non-trivial signals measure "
        "score dispersion and cross-modal agreement:"
    )
    add_omml_equation(
        doc,
        r"f_6 = \frac{-\sum_{i=1}^k p_i \ln p_i}{\ln k}, \quad p_i = \frac{\exp((s_{i, \mathrm{dense}} - \bar{s})/0.1)}{\sum_j \exp((s_{j, \mathrm{dense}} - \bar{s})/0.1)}, \qquad f_7 = \frac{\rho_{\mathrm{Spearman}}(\mathbf{s}_{\mathrm{dense}}, \mathbf{s}_{\mathrm{sparse}}) + 1}{2}",
        "(2)",
        col_w_in=BODY_W,
    )
    add_body_para(
        doc,
        "Here $f_6 \\in [0,1]$ is temperature-scaled ($T=0.1$) normalized Shannon entropy over dense scores "
        "(detecting whether relevance is concentrated or scattered across distractors), and $f_7 \\in [0,1]$ "
        "rescales the Spearman rank correlation between dense and BM25 scores to measure whether semantic and "
        "lexical retrievers agree. All eight features are passed into the sufficiency classifier."
    )

    add_h2(doc, "C. Platt-Calibrated Classifier and Tri-Stage Cascaded Gate")
    add_body_para(
        doc,
        "A Logistic Regression classifier ($C=1.0$, `lbfgs`, `max_iter=2000`) is wrapped in 3-fold sigmoid "
        "Platt scaling (`CalibratedClassifierCV`) [28], [33] to output calibrated sufficiency probabilities "
        "$p_1 = P_{\\mathrm{cal}}(y=1 \\mid \\mathbf{f})$ (verified via Expected Calibration Error, ECE $= 0.0094$). "
        "As detailed in Algorithm 1, Stage 1 resolves clear queries ($p_1 \\ge 0.60 \\Rightarrow \\textsc{Answer}$, "
        "$p_1 < 0.35 \\Rightarrow \\textsc{Abstain}$). Borderline queries ($0.35 \\le p_1 < 0.60$) enter Stage 2, "
        "which combines $p_1$ with $\\bar{s}_{\\mathrm{top2}}$ (the mean of the top-2 dense cosine scores):"
    )
    add_omml_equation(
        doc,
        r"S_2 = \alpha \, p_1 + (1 - \alpha) \, \bar{s}_{\mathrm{top2}}, \qquad \alpha = 0.60",
        "(3)",
        col_w_in=BODY_W,
    )
    add_body_para(
        doc,
        "Stage 2 answers immediately if $S_2 \\ge \\tau_{\\mathrm{mid}} = 0.48$; otherwise, Stage 3 runs up to "
        "$T_{\\mathrm{max}}=3$ progressive retrieval iterations ($k_t \\in \\{20, 30, 30\\}$) with query "
        "variants (original, token-reversed, prefix-boosted), answering if $p_t \\ge 0.60$ and abstaining "
        "otherwise."
    )
    add_algorithm_box(
        doc,
        "Algorithm 1: ASCP-RAG Tri-Stage Cascaded Sufficiency Gate",
        [
            "Input: query q, initial retrieval C_0, thresholds (tau_low=0.35, tau_mid=0.48, tau_high=0.60), alpha=0.60, T_max=3",
            "1: f <- FeatureExtractor.extract(q, C_0)",
            "2: p_1 <- CalibratedLR.predict_proba(f)",
            "3: if p_1 >= 0.60: return GateDecision('answer', p_1, stage=1, C_0)",
            "4: if p_1 <  0.35: return GateDecision('abstain', p_1, stage=1, C_0)",
            "5: s_top2 <- mean(top_2(C_0.dense_scores)); S_2 <- 0.60 * p_1 + 0.40 * s_top2",
            "6: if S_2 >= 0.48: return GateDecision('answer', S_2, stage=2, C_0)",
            "7: for t in [1, 2, 3]:",
            "8:     q_t <- query_variant(q, t); k_t <- min((len(C_0) + 5) * (t + 1), 30)",
            "9:     C_t <- HybridRetriever.retrieve(q_t, top_k=k_t)",
            "10:    p_t <- CalibratedLR.predict_proba(FeatureExtractor.extract(q, C_t))",
            "11:    if p_t >= 0.60: return GateDecision('answer', p_t, stage=3, C_t)",
            "12: return GateDecision('abstain', p_t, stage=3, C_t)",
        ],
        col_w_in=BODY_W,
    )

    # =========================================================================
    # V. IMPLEMENTATION DETAILS AND END-TO-END PIPELINE
    # =========================================================================
    add_h1(doc, "V. Implementation Details and End-to-End Pipeline")
    add_body_para(
        doc,
        "Fig. 4 illustrates the 11-step evaluation pipeline implemented in `main.py`, and Table IV lists the "
        "exact hyperparameter configuration enforced by `config.py`. To make full-scale 11,873-query "
        "evaluation practical on a local Ollama server (`qwen2.5:3b`, temperature `0.1`, `num_predict=25`), "
        "`main.py` pre-generates candidate responses concurrently using an 8-worker `ThreadPoolExecutor` and "
        "persists them in `data_cache/llm_cache.pkl`. Across the full run (`results/generator_stats.json`), "
        "`AnswerGenerator` executed 11,369 total calls (11,364 via Ollama at 8.041 s average call time and "
        "5 automatic extractive fallbacks on timeout/error)."
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_eval_pipeline.png"),
        "Fig. 4. Eleven-step automated evaluation and visualization pipeline in `main.py`.",
        width_in=6.20,
    )
    add_ieee_table(
        doc,
        "TABLE IV. VERIFIED HYPERPARAMETER CONFIGURATION (`config.py`)",
        ["Parameter", "Value", "Component / Purpose"],
        [
            ["`EMBEDDING_MODEL`", "`all-MiniLM-L6-v2` ($d=384$)", "Dense passage and query embeddings (batch=64)"],
            ["`TOP_K`, `RETRIEVE_POOL`, `RRF_K`", "5, 40, 60", "Hybrid retrieval top-$k$, per-modality pool, RRF constant"],
            ["`TAU_LOW`, `TAU_MID`, `TAU_HIGH`", "0.35, 0.48, 0.60", "Stage 1–3 abstention, fusion, and answer thresholds"],
            ["`ALPHA`, `T_MAX`", "0.60, 3", "Stage 2 probability weight and max progressive rounds"],
            ["`OLLAMA_MODEL`, `TEMP`, `MAX_TOK`", "`qwen2.5:3b`, 0.1, 25", "Local extractive answer generation"],
            ["`USE_ALL_SQUAD`, `RANDOM_SEED`, `CV_FOLDS`", "`True`, 42, 5", "Full SQuAD 2.0 dev set, deterministic split, 5-fold CV"],
        ],
        [2.05, 1.85, 2.85],
        font_size_pt=8.0,
    )

    # =========================================================================
    # VI. EXPERIMENTAL RESULTS AND ANALYSIS
    # =========================================================================
    add_h1(doc, "VI. Experimental Results and Analysis")
    add_body_para(
        doc,
        "Table V and Fig. 5 present the complete benchmark results across all 11,873 SQuAD 2.0 development "
        "queries (5,928 answerable, 5,945 unanswerable). ASCP-RAG achieves **54.75% Exact Match** and "
        "**58.11% F1**, surpassing Naive RAG by **+5.49 pp EM** (+11.15% relative) and **+4.13 pp F1**, and "
        "surpassing Threshold RAG (`threshold=0.45`) by **+2.32 pp EM** and **+1.52 pp F1**. Simultaneously, "
        "ASCP-RAG reduces the hallucination rate among answered queries to **35.61%** (a 32.19% relative "
        "reduction versus Naive RAG's 52.51%) and cuts mean context words per query from 646.6 to **312.7** "
        "(-51.64%)."
    )
    add_ieee_table(
        doc,
        "TABLE V. FULL SQuAD 2.0 BENCHMARK RESULTS (N = 11,873 QUERIES)",
        ["System", "EM (%)", "F1 (%)", "Sel-EM (%)", "Sel-F1 (%)", "Cov (%)", "Hall (%)", "Words", "Gate ms"],
        [
            ["Naive RAG", pct(COMP["Naive RAG"]["exact_match"], 2), pct(COMP["Naive RAG"]["f1_score"], 2),
             pct(COMP["Naive RAG"]["selective_em"], 2), pct(COMP["Naive RAG"]["selective_f1"], 2),
             pct(COMP["Naive RAG"]["coverage"], 1), pct(COMP["Naive RAG"]["hallucination_rate"], 2),
             f"{COMP['Naive RAG']['avg_tokens']:.1f}", f"{COMP['Naive RAG']['avg_latency_ms']:.3f}"],
            ["Threshold RAG", pct(COMP["Threshold RAG"]["exact_match"], 2), pct(COMP["Threshold RAG"]["f1_score"], 2),
             pct(COMP["Threshold RAG"]["selective_em"], 2), pct(COMP["Threshold RAG"]["selective_f1"], 2),
             pct(COMP["Threshold RAG"]["coverage"], 1), pct(COMP["Threshold RAG"]["hallucination_rate"], 2),
             f"{COMP['Threshold RAG']['avg_tokens']:.1f}", f"{COMP['Threshold RAG']['avg_latency_ms']:.3f}"],
            ["Self-RAG-style", pct(COMP["Self-RAG"]["exact_match"], 2), pct(COMP["Self-RAG"]["f1_score"], 2),
             pct(COMP["Self-RAG"]["selective_em"], 2), pct(COMP["Self-RAG"]["selective_f1"], 2),
             pct(COMP["Self-RAG"]["coverage"], 1), pct(COMP["Self-RAG"]["hallucination_rate"], 2),
             f"{COMP['Self-RAG']['avg_tokens']:.1f}", f"{COMP['Self-RAG']['avg_latency_ms']:.3f}"],
            ["SURE-RAG-style", pct(COMP["SURE-RAG"]["exact_match"], 2), pct(COMP["SURE-RAG"]["f1_score"], 2),
             pct(COMP["SURE-RAG"]["selective_em"], 2), pct(COMP["SURE-RAG"]["selective_f1"], 2),
             pct(COMP["SURE-RAG"]["coverage"], 1), pct(COMP["SURE-RAG"]["hallucination_rate"], 2),
             f"{COMP['SURE-RAG']['avg_tokens']:.1f}", f"{COMP['SURE-RAG']['avg_latency_ms']:.3f}"],
            ["**ASCP-RAG**", f"**{pct(COMP['ASCP-RAG']['exact_match'], 2)}**",
             f"**{pct(COMP['ASCP-RAG']['f1_score'], 2)}**",
             f"**{pct(COMP['ASCP-RAG']['selective_em'], 2)}**",
             f"**{pct(COMP['ASCP-RAG']['selective_f1'], 2)}**",
             f"**{pct(COMP['ASCP-RAG']['coverage'], 1)}**",
             f"**{pct(COMP['ASCP-RAG']['hallucination_rate'], 2)}**",
             f"**{COMP['ASCP-RAG']['avg_tokens']:.1f}**",
             f"**{COMP['ASCP-RAG']['avg_latency_ms']:.2f}**"],
        ],
        [1.15, 0.62, 0.62, 0.72, 0.72, 0.62, 0.68, 0.62, 1.00],
        font_size_pt=7.5,
        bold_last_row=True,
    )

    add_figure(
        doc,
        os.path.join(FIG, "fig_main_comparison.png"),
        "Fig. 5. Main benchmark comparison across all five systems on SQuAD 2.0 (N = 11,873).",
        width_in=4.80,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_tradeoff.png"),
        "Fig. 6. Coverage trade-offs: Exact Match vs. coverage (left) and hallucination rate vs. coverage (right).",
        width_in=5.20,
    )

    add_h2(doc, "A. Outcome Decomposition and Error Analysis")
    add_body_para(
        doc,
        "Table VI and Fig. 7 break down the 11,873 queries into exact outcomes. ASCP-RAG answers 5,808 "
        "queries (2,463 exact matches) and abstains on 6,065 queries, correctly abstaining on **4,037 of "
        "5,945 unanswerable queries (67.91%)**. Over-abstention accounts for 2,028 answerable queries, "
        "pointing directly to future improvements in semantic cross-encoder scoring."
    )
    add_ieee_table(
        doc,
        "TABLE VI. EXACT QUERY OUTCOME DECOMPOSITION (N = 11,873)",
        ["Outcome Category", "Self-RAG-style", "SURE-RAG-style", "ASCP-RAG"],
        [
            ["Answered, correct (EM = 1)", f"{DEC['Self-RAG']['correct_answered']:,}",
             f"{DEC['SURE-RAG']['correct_answered']:,}", f"{DEC['ASCP-RAG']['correct_answered']:,}"],
            ["Answered, wrong (answerable)", f"{DEC['Self-RAG']['wrong_answered_answerable']:,}",
             f"{DEC['SURE-RAG']['wrong_answered_answerable']:,}", f"{DEC['ASCP-RAG']['wrong_answered_answerable']:,}"],
            ["Answered unanswerable (False Positive)", f"{DEC['Self-RAG']['answered_unanswerable']:,}",
             f"{DEC['SURE-RAG']['answered_unanswerable']:,}", f"{DEC['ASCP-RAG']['answered_unanswerable']:,}"],
            ["Correct abstention (unanswerable)", f"{DEC['Self-RAG']['correct_abstention']:,}",
             f"{DEC['SURE-RAG']['correct_abstention']:,}", f"**{DEC['ASCP-RAG']['correct_abstention']:,}**"],
            ["Over-abstention (answerable)", f"{DEC['Self-RAG']['over_abstention']:,}",
             f"{DEC['SURE-RAG']['over_abstention']:,}", f"{DEC['ASCP-RAG']['over_abstention']:,}"],
            ["Total hallucinations (unans. + <20% overlap)", f"{DEC['Self-RAG']['hallucinations']:,}",
             f"{DEC['SURE-RAG']['hallucinations']:,}", f"**{DEC['ASCP-RAG']['hallucinations']:,}**"],
        ],
        [2.85, 1.30, 1.30, 1.30],
        font_size_pt=8.0,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_decomposition.png"),
        "Fig. 7. Exact outcome breakdown across Self-RAG-style, SURE-RAG-style, and ASCP-RAG.",
        width_in=5.20,
    )

    add_h2(doc, "B. Cascade Dynamics, Calibration, and Token Efficiency")
    add_body_para(
        doc,
        "All three cascade stages participate meaningfully in the final run (Fig. 8): Stage 1 resolves "
        "4,341 queries (36.56%), Stage 2 resolves 4,250 (35.80%), and Stage 3 handles 3,282 (27.64%), "
        "requiring only **33.45 ms** average gate+retrieval overhead. Pre-generation abstention reduces mean "
        "context words per query by **51.64%** (312.7 vs. 646.6, Fig. 9). Under 5-fold stratified CV, the "
        "sufficiency classifier reaches **AUROC = 0.6412**, **AUPRC = 0.6215**, and **ECE = 0.0094** "
        "(Brier = 0.2349, Figs. 10–11)."
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_cascade.png"),
        "Fig. 8. Cascade termination distribution across Stages 1, 2, and 3 (N = 11,873).",
        width_in=5.00,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_tokens.png"),
        "Fig. 9. Context words sent to the LLM across all queries vs. answered queries only.",
        width_in=5.00,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_roc_pr_curves.png"),
        "Fig. 10. Classifier ROC (AUROC = 0.6412) and Precision–Recall (AUPRC = 0.6215) curves.",
        width_in=4.30,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_reliability_diagram.png"),
        "Fig. 11. Platt-calibrated reliability diagram (ECE = 0.0094, Brier score = 0.2349).",
        width_in=4.60,
    )

    # =========================================================================
    # VII. ABLATION STUDIES AND CHALLENGES MITIGATED
    # =========================================================================
    add_h1(doc, "VII. Ablation Studies and Challenges Mitigated")
    add_body_para(
        doc,
        "Fig. 12 and Table VII report the empirical feature distributions, leave-one-feature-out ablation "
        "(3-fold CV), and calibrated LR coefficient magnitudes. Zeroing `entity_overlap` causes the largest "
        "AUROC drop (-0.00128), while `mean_similarity` (2.4689) and `max_similarity` (2.0081) carry the "
        "highest linear weights. Fig. 13 confirms that Logistic Regression outperforms Random Forest (0.6315 "
        "AUROC) and Gradient Boosting (0.6252 AUROC)."
    )

    abl_rows = []
    full_auc = CV["auroc"]
    for f in FEATURES:
        m = ABL[f"no_{f}"]
        d = (m["auroc"] - full_auc) * 1000
        mu, sd, lo, hi = FEAT_STATS[f]
        abl_rows.append([
            f"`{f}`", f"{mu:.3f} ± {sd:.3f}", f"[{lo:.3f}, {hi:.3f}]",
            f"{m['auroc']:.4f}", f"{d:+.2f}", f"{FEAT_IMPORTANCE[f]:.4f}",
        ])
    add_ieee_table(
        doc,
        "TABLE VII. FEATURE STATISTICS, ABLATION (3-FOLD CV), AND CALIBRATED LR |COEF|",
        ["Feature", "Mean ± SD", "Min–Max", "AUROC (w/o)", "ΔAUROC (×10⁻³)", "|Coef|"],
        abl_rows,
        [1.55, 1.05, 1.15, 0.95, 1.05, 1.00],
        font_size_pt=7.8,
    )

    add_figure(
        doc,
        os.path.join(FIG, "fig_feature_stats.png"),
        "Fig. 12. Empirical feature statistics across 11,873 SQuAD 2.0 queries.",
        width_in=5.00,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_features.png"),
        "Fig. 13. (a) Leave-one-feature-out AUROC delta and (b) calibrated LR coefficient magnitudes.",
        width_in=6.40,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_classifiers.png"),
        "Fig. 14. Cross-validated comparison of Logistic Regression, Random Forest, and Gradient Boosting.",
        width_in=5.00,
    )

    add_h2(doc, "A. Engineering Challenges and Applied Mitigations")
    add_ieee_table(
        doc,
        "TABLE VIII. ENGINEERING CHALLENGES AND VERIFIED MITIGATIONS",
        ["Challenge Encountered", "Root Cause / Impact", "Mitigation Implemented & Status"],
        [
            ["Stage 1 unused in Review 4 (0%)", "Small 200-query training set & uncalibrated cutoffs", "**Resolved:** Full 11,873-query CV + Platt scaling -> Stage 1 handles 36.56%"],
            ["Ollama latency on 11,873 queries", "8.041 s mean call time would take ~26 h serially", "**Resolved:** 8-worker concurrency + persistent `llm_cache.pkl`"],
            ["Occasional LLM timeouts/errors", "5 transient errors out of 11,369 calls", "**Resolved:** Automatic extractive Jaccard fallback in `generator.py`"],
            ["EM sensitivity to verbose phrasing", "LLM adds conversational prefixes", "**Resolved:** Extractive 1–6 word prompt + `_clean()` + SQuAD normalization"],
            ["Stage 2/3 proxy implementations", "True cross-encoder & LLM rewriter too slow locally", "**Documented:** Fast top-2 dense proxy & deterministic query variants"],
        ],
        [1.85, 2.25, 2.65],
        font_size_pt=8.0,
    )

    # =========================================================================
    # VIII. LIMITATIONS, FUTURE WORK, AND CONCLUSION
    # =========================================================================
    add_h1(doc, "VIII. Limitations, Future Work, and Conclusion")
    add_body_para(
        doc,
        "An honest code audit highlights four concrete limitations for future engineering: (1) Stage 2 "
        "currently uses a top-2 dense cosine proxy rather than a neural cross-encoder; (2) Stage 3 uses "
        "deterministic query variants rather than semantic query rewriting; (3) `config.py` declares context "
        "compression constants (`MAX_CONTEXT_TOKENS=512`, `JACCARD_WEIGHT=0.40`, `REDUNDANCY_THRESH=0.85`) "
        "that are not yet wired into `main.py`'s generation call, meaning the 51.64% token savings come "
        "exclusively from pre-generation abstention; and (4) over-abstention on 2,028 answerable queries "
        "reflects the 0.6412 AUROC ceiling of surface retrieval features."
    )
    add_body_para(
        doc,
        "In conclusion, our PBL-2 project successfully delivered a complete, reproducible, and interactive "
        "ASCP-RAG framework validated on all 11,873 queries of SQuAD 2.0. By combining hybrid FAISS+BM25 RRF "
        "retrieval, an 8-dimensional sufficiency vector, Platt-calibrated logistic regression (`ECE = 0.0094`), "
        "a three-stage cascaded gate, and a 30% token-overlap grounding guard, ASCP-RAG improves Exact Match "
        "to 54.75% (+5.49 pp over Naive RAG) and F1 to 58.11%, cuts the hallucination rate by 32.19% "
        "relative, and reduces generator context word volume by 51.64%."
    )

    # =========================================================================
    # REFERENCES
    # =========================================================================
    p_ref_h = doc.add_paragraph(style="Normal")
    p_ref_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ref_h.paragraph_format.space_before = Pt(12)
    p_ref_h.paragraph_format.space_after = Pt(4)
    p_ref_h.paragraph_format.keep_with_next = True
    r_rh = p_ref_h.add_run("REFERENCES")
    r_rh.font.name = "Times New Roman"
    r_rh.font.size = Pt(10)
    r_rh.bold = True

    for idx, ref_txt in enumerate(REFS, start=1):
        add_reference(doc, idx, ref_txt)

    out_docx = os.path.join(OUT, "ASCP_RAG_PBL2_Complete_Report.docx")
    out_pdf = os.path.join(OUT, "ASCP_RAG_PBL2_Complete_Report.pdf")
    doc.save(out_docx)
    print("Saved DOCX:", out_docx)
    convert_to_pdf_via_word(out_docx, out_pdf)
    print("Saved PDF :", out_pdf)


if __name__ == "__main__":
    build_report()
