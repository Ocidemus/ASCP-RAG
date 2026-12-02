"""
Build Paper 1: IEEE Two-Column Research Paper
  Output: final_submission/ASCP_RAG_IEEE_Research_Paper.docx & .pdf
Uses the user's IEEE conference template and native Word OMML equations.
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


def build_paper():
    doc = docx.Document(TEMPLATE_PATH)
    clear_document_body(doc)

    # Section 0: Single-column header for Title, Authors, Affiliations
    sec0 = doc.sections[0]
    configure_a4_section(sec0, cols=1, left_in=0.51, right_in=0.51, top_in=0.75, bottom_in=0.80)
    add_page_number_footer(sec0)

    # Title
    p_title = doc.add_paragraph(style="paper title" if "paper title" in doc.styles else "Normal")
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(8)
    r_t = p_title.add_run(
        "ASCP-RAG: Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation "
        "for Hallucination Mitigation"
    )
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(22)

    # Authors (single shared affiliation block in IEEE style)
    p_auth = doc.add_paragraph(style="Author" if "Author" in doc.styles else "Normal")
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_before = Pt(2)
    p_auth.paragraph_format.space_after = Pt(2)
    r_a = p_auth.add_run("Aryan Singh, Abhinav Singh, and Shivam Chaudhary")
    r_a.font.name = "Times New Roman"
    r_a.font.size = Pt(11)

    for line in [
        "Department of Computer Science and Engineering",
        "Jaypee Institute of Information Technology, Sector 62",
        "Noida, Uttar Pradesh, India",
        "{22803008, 22803010, 22803025}@mail.jiit.ac.in",
    ]:
        p_af = doc.add_paragraph(style="Affiliation" if "Affiliation" in doc.styles else "Normal")
        p_af.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_af.paragraph_format.space_before = Pt(0)
        p_af.paragraph_format.space_after = Pt(1)
        r_af = p_af.add_run(line)
        r_af.font.name = "Times New Roman"
        r_af.font.size = Pt(9.5)
        r_af.italic = ("@" not in line)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)

    # Section 1: Two-column IEEE body
    sec1 = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_a4_section(sec1, cols=2, col_space_dxa=360, left_in=0.51, right_in=0.51, top_in=0.75, bottom_in=0.80)
    add_page_number_footer(sec1)

    # Abstract
    p_abs = doc.add_paragraph(style="Abstract" if "Abstract" in doc.styles else "Normal")
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.space_before = Pt(2)
    p_abs.paragraph_format.space_after = Pt(4)
    p_abs.paragraph_format.line_spacing = 1.06
    add_rich_runs(
        p_abs,
        "**Abstract—**Retrieval-Augmented Generation (RAG) grounds Large Language Models (LLMs) in external "
        "non-parametric knowledge corpora. However, standard RAG pipelines operate under the unverified assumption "
        "that retrieved passages always contain sufficient factual evidence to answer a given query. When retrieval "
        "returns irrelevant, incomplete, or topically overlapping distractor passages—especially on unanswerable "
        "queries—unconditional language model generation induces extrinsic hallucination while consuming substantial "
        "computational decoding tokens. Post-generation critique and self-reflection frameworks attempt to detect "
        "these failure modes only after executing complete autoregressive decoding sequences. This paper introduces "
        "**ASCP-RAG** (Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation), an entirely "
        "pre-generation selective-prediction framework that estimates context sufficiency before invoking the "
        "underlying language model. The architecture indexes passages through dual-channel dense retrieval using "
        "Facebook AI Similarity Search (FAISS) `IndexFlatIP` over 384-dimensional `all-MiniLM-L6-v2` embeddings and "
        "sparse lexical retrieval via `BM25Okapi`, fused through Reciprocal Rank Fusion (RRF, $k=60$). From the "
        "retrieved candidates, an 8-dimensional retrieval-side feature vector is extracted and evaluated by a "
        "Platt-calibrated logistic regression classifier. A tri-stage cascaded gating mechanism routes queries "
        "systematically across: (1) a rapid statistical gate ($\\tau_{\\text{high}}=0.60$, $\\tau_{\\text{low}}=0.35$), "
        "(2) a score-fusion stage combining the calibrated probability with top-2 dense semantic similarity "
        "($\\alpha=0.60$, $\\tau_{\\text{mid}}=0.48$), and (3) an iterative progressive re-retrieval loop "
        "($T_{\\text{max}}=3$) that expands candidate depth up to $k=30$. Surviving queries are answered by an "
        "on-premises `qwen2.5:3b` language model coupled with a 30% content-token grounding safeguard. Evaluated "
        "across the complete Stanford Question Answering Dataset 2.0 (SQuAD 2.0) development set ($N = 11,873$ "
        "questions: 5,928 answerable and 5,945 unanswerable), ASCP-RAG achieves **54.75% Exact Match (EM)** and "
        "**58.11% F1**, outperforming Naive RAG (+5.49 percentage points [pp] EM, +4.13 pp F1), Threshold RAG "
        "(+2.32 pp EM), Self-RAG-style (+5.95 pp EM), and SURE-RAG-style (+5.96 pp EM). Furthermore, ASCP-RAG reduces "
        "the hallucination rate from 52.51% to **35.61%** (a 32.19% relative error reduction), lowers mean context "
        "words per query from 646.6 to **312.7** (-51.64%), and maintains a near-ideal Expected Calibration Error "
        "(ECE) of **0.0094**.",
        font_size_pt=9,
    )

    p_kw = doc.add_paragraph(style="key words" if "key words" in doc.styles else "Normal")
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(0)
    p_kw.paragraph_format.space_after = Pt(8)
    add_rich_runs(
        p_kw,
        "*Index Terms—*Retrieval-augmented generation, context sufficiency, selective prediction, probability "
        "calibration, Platt scaling, cascaded gating, hallucination mitigation, SQuAD 2.0.",
        font_size_pt=9,
    )

    # =========================================================================
    # I. INTRODUCTION
    # =========================================================================
    add_h1(doc, "I. Introduction")
    add_body_para(
        doc,
        "Retrieval-Augmented Generation (RAG) [1]–[3] couples the parametric reasoning capacity of Large "
        "Language Models (LLMs) with non-parametric external document stores, enabling systems to answer "
        "fact-intensive queries without costly weight updates. Despite widespread adoption across open-domain "
        "question answering, clinical decision support, and technical enterprise search, conventional RAG pipelines "
        "exhibit a foundational reliability flaw: they treat retrieval relevance as a direct proxy for "
        "answerability [6], [13]. In realistic information retrieval settings, search engines frequently return "
        "passages that share salient named entities or surface keywords with the query while completely omitting "
        "the decisive factual premise required for an answer. Moreover, in open environments, user queries are "
        "frequently unanswerable based on the corpus [7], [20]. When an autoregressive language model is "
        "invoked unconditionally on an inadequate context, sequence-likelihood decoding confabulates plausible "
        "yet ungrounded statements, producing what the literature terms extrinsic hallucination [4], [5]."
    )
    add_body_para(
        doc,
        "Existing hallucination-mitigation architectures attempt to resolve this vulnerability predominantly "
        "*after* or *during* generation. Self-RAG [8] fine-tunes the generator to emit critique tokens assessing "
        "retrieval necessity, passage relevance, and factual support. Forward-Looking Active Retrieval Augmented "
        "Generation (FLARE) [9] and Dynamic Retrieval-Augmented Generation via Information-seeking (DRAGIN) [11] "
        "trigger mid-generation retrieval when token probabilities drop below confidence margins. Corrective RAG "
        "(CRAG) [10] invokes an external sequence evaluator to rewrite or re-retrieve when initial passage sets "
        "exhibit low confidence. While effective in frontier models, post-generation and mid-generation verification "
        "suffer from severe operational inefficiencies: the system must pay the full computational decoding latency "
        "and token expenditure of an LLM inference pass before detecting that the retrieved evidence was inadequate. "
        "For compact, locally deployed models (such as 3-billion-parameter instruction-tuned models), self-critique "
        "prompting also degrades significantly, because smaller models lack sufficient parameter capacity to calibrate "
        "their own epistemic uncertainty [18], [23]."
    )
    add_body_para(
        doc,
        "To resolve this fundamental inefficiency, this paper posits that context sufficiency should be formulated as "
        "a *calibrated pre-generation selective classification problem* [19], [22], [29]. Rather than invoking a "
        "heavyweight language model on every candidate context, an efficient statistical gate estimates the "
        "probability that retrieved evidence contains adequate premises to support a truthful answer. Under this "
        "formulation, ambiguous instances are systematically routed to deeper inspection or progressive re-retrieval, "
        "while demonstrably inadequate contexts are aborted prior to generation. This architecture is realized in "
        "**ASCP-RAG** (*Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation*)."
    )
    add_body_para(
        doc,
        "Specifically, ASCP-RAG combines dual-channel hybrid retrieval (FAISS dense inner-product vector search [25] "
        "over `all-MiniLM-L6-v2` embeddings [24] and `BM25Okapi` sparse lexical search [26] fused via Reciprocal "
        "Rank Fusion [27]) with an 8-dimensional retrieval-side sufficiency representation. A Platt-calibrated "
        "[28] logistic regression classifier maps these eight statistical signals to mathematically reliable "
        "sufficiency probabilities. These probabilities govern a tri-stage cascaded gate: (1) a rapid statistical "
        "gate resolving high- and low-confidence queries directly, (2) a score-fusion tier combining calibrated "
        "probability with top-2 dense cosine similarity, and (3) an iterative progressive retrieval loop that "
        "expands candidate depth up to $k=30$ before an abstention decision is finalized. Queries validated by the "
        "gate are transmitted to an on-premises `qwen2.5:3b` model [32] operated under an extractive QA prompt and "
        "protected by a 30% content-token grounding safeguard."
    )
    add_body_para(
        doc,
        "The empirical evaluation is conducted across the **entire SQuAD 2.0 development set** ($N = 11,873$ questions: "
        "$5,928$ answerable and $5,945$ unanswerable across $1,204$ unique Wikipedia passages) [7], thereby eliminating "
        "the statistical bias and variance inherent to small-sample evaluation subsets. Across this rigorous benchmark, "
        "four primary Research Questions (RQs) are systematically investigated:"
    )
    add_bullet_para(doc, "**RQ1 (Research Question 1 — Sufficiency Signal Efficacy):** Can lightweight, retrieval-side statistical and lexical features predict context sufficiency with well-calibrated probabilities prior to LLM decoding?")
    add_bullet_para(doc, "**RQ2 (Research Question 2 — Cascaded Gating Dynamics):** How does a three-stage gate distribute queries across cheap statistical decisions, score fusion, and progressive re-retrieval?")
    add_bullet_para(doc, "**RQ3 (Research Question 3 — Hallucination and Accuracy Trade-off):** To what extent does calibrated pre-generation abstention reduce hallucinations while improving overall Exact Match and F1 on mixed answerable/unanswerable workloads?")
    add_bullet_para(doc, "**RQ4 (Research Question 4 — Context Token Efficiency):** How much context token volume sent to the generator is saved by intercepting insufficient queries before LLM invocation?")

    add_body_para(
        doc,
        "The primary contributions of this work are fourfold: (1) formalizing pre-generation context sufficiency "
        "gating as a Platt-calibrated selective prediction task over an 8-dimensional retrieval-side feature vector; "
        "(2) engineering a tri-stage cascaded gate integrating statistical confidence thresholding, dense-score fusion, "
        "and progressive query expansion; (3) releasing a fully reproducible end-to-end evaluation benchmark "
        "comparing Naive RAG, Threshold RAG, Self-RAG-style, SURE-RAG-style, and ASCP-RAG under identical retrieval "
        "corpora and local `qwen2.5:3b` generation parameters; and (4) delivering a comprehensive empirical "
        "and ablation analysis across all 11,873 SQuAD 2.0 development queries, demonstrating notable gains "
        "(54.75% EM, 35.61% hallucination rate, ECE = 0.0094, 51.64% token reduction) alongside transparent documentation "
        "of engineering trade-offs."
    )
    add_body_para(
        doc,
        "The remainder of this paper is structured as follows. Section II presents mathematical preliminaries and formal "
        "definitions. Section III synthesizes related literature. Section IV identifies existing research gaps and "
        "formulates the selective-prediction problem. Section V describes the complete ASCP-RAG architecture and "
        "algorithms. Section VI outlines the experimental design, baseline implementations, and evaluation metrics. "
        "Section VII analyzes the full benchmark results, followed by ablation experiments in Section VIII, discussion "
        "and limitations in Section IX, and future directions and conclusions in Section X."
    )

    # =========================================================================
    # II. BACKGROUND AND MATHEMATICAL PRELIMINARIES
    # =========================================================================
    add_h1(doc, "II. Background and Mathematical Preliminaries")
    add_body_para(
        doc,
        "To establish a rigorous foundation for the proposed framework, this section defines the mathematical formulation "
        "of Retrieval-Augmented Generation, details the hybrid dense–sparse indexing and reciprocal rank aggregation "
        "mechanisms, and formalizes the principles of selective classification and probability calibration."
    )

    add_h2(doc, "A. Retrieval-Augmented Generation")
    add_body_para(
        doc,
        "Given a natural-language query $q$ and an external knowledge base $\\mathcal{D} = \\{d_1, \\dots, d_M\\}$ "
        "comprising $M$ text passages, a standard RAG system retrieves a top-$k$ candidate subset "
        "$\\mathcal{C} = \\mathcal{R}(q, \\mathcal{D}; k) \\subset \\mathcal{D}$ and conditions an autoregressive "
        "language model $\\mathcal{G}$ on the concatenated prompt $(q, \\mathcal{C})$ to generate a predictive response "
        "$\\hat{y} = \\mathcal{G}(q, \\mathcal{C})$. In extractive question answering over a defined corpus, $\\hat{y}$ "
        "represents either a concise text span faithfully supported by $\\mathcal{C}$ or an explicit abstention signal "
        "$\\varnothing$ when the evidence does not corroborate any answer."
    )

    add_h2(doc, "B. Hybrid Dense–Sparse Retrieval and Reciprocal Rank Fusion")
    add_body_para(
        doc,
        "Dense bi-encoder retrieval [24], [34] embeds queries and passages into a shared 384-dimensional unit "
        "hypersphere using the `all-MiniLM-L6-v2` architecture. Because all vectors are $L_2$-normalized, exact cosine "
        "similarity between query embedding $E(q)$ and passage embedding $E(d_i)$ is formulated as the inner product "
        "of their normalized vectors within FAISS `IndexFlatIP` [25]:"
    )
    add_omml_equation(
        doc,
        r"s_{\mathrm{dense}}(q, d_i) = \frac{E(q) \cdot E(d_i)}{\|E(q)\| \cdot \|E(d_i)\|}",
        "(1)"
    )
    add_body_para(
        doc,
        "In Eq. (1), $E(\\cdot)$ denotes the sentence embedding function and $\\|\\cdot\\|$ represents the Euclidean vector "
        "norm ($L_2$-norm). Because dense representations are unit-normalized upon indexing, this computation reduces to an "
        "inner product while remaining exact across all candidate passages. The resulting cosine scores serve a dual purpose "
        "within the ASCP-RAG pipeline: they drive initial candidate ranking and directly populate the dense similarity features "
        "and Stage 2 fusion gate. However, because dense embeddings may occasionally fail to prioritize exact numeric identifiers "
        "or rare proper nouns, sparse lexical retrieval via `BM25Okapi` [26] scores passages simultaneously over lowercased, "
        "stopword-filtered token sequences. To combine the top-$P$ ($P=40$) candidate documents from both modalities without "
        "relying on fragile score-normalization heuristics, Reciprocal Rank Fusion (RRF) [27] calculates a unified score:"
    )
    add_omml_equation(
        doc,
        r"\mathrm{RRF}(d) = \frac{1}{k_{\mathrm{rrf}} + r_{\mathrm{dense}}(d)} + \frac{1}{k_{\mathrm{rrf}} + r_{\mathrm{sparse}}(d)}",
        "(2)"
    )
    add_body_para(
        doc,
        "where $r_{\\mathrm{dense}}(d)$ and $r_{\\mathrm{sparse}}(d)$ denote the 1-based ordinal ranks of passage $d$ in "
        "the dense and sparse candidate pools, respectively, and $k_{\\mathrm{rrf}} = 60$ serves as a smoothing constant "
        "that prevents disproportionate dominance by top-ranked items. In the pipeline, passages are sorted by "
        "$\\mathrm{RRF}(d)$ to establish the primary top-$k$ ($k=5$) evidence subset submitted to the sufficiency gate."
    )

    add_h2(doc, "C. Selective Prediction and Probability Calibration")
    add_body_para(
        doc,
        "Selective classification [19], [29] equips a machine learning model with an explicit abstention option to "
        "guarantee high confidence on accepted queries. Across an evaluation set of $N$ queries, *coverage* represents "
        "the proportion of total queries for which the system attempts an answer, *selective Exact Match* ($\\mathrm{SelEM}$) "
        "measures accuracy strictly over those answered queries, and *selective risk* is formally quantified as "
        "$1 - \\mathrm{SelEM}$. Because the cascaded gating architecture employs fixed probability thresholds "
        "($0.35, 0.48, 0.60$), raw decision scores $z_i$ produced by a linear classifier must be mapped to empirical "
        "probabilities. This calibration is accomplished via Platt scaling [28]:"
    )
    add_omml_equation(
        doc,
        r"\hat{p}_i = \frac{1}{1 + \exp(A z_i + B)}",
        "(3)"
    )
    add_body_para(
        doc,
        "where $A$ and $B$ are scalar parameters optimized through cross-validated maximum likelihood estimation. "
        "Calibration fidelity is validated using Expected Calibration Error (ECE) [30], which partitions predictions "
        "into $M_{\\mathrm{bins}}$ equal-width confidence intervals $B_m$ and computes the sample-weighted absolute "
        "discrepancy between empirical accuracy $\\mathrm{acc}(B_m)$ and average predicted confidence $\\mathrm{conf}(B_m)$:"
    )
    add_omml_equation(
        doc,
        r"\mathrm{ECE} = \sum_{m=1}^{M_{\mathrm{bins}}} \frac{|B_m|}{N} \left| \mathrm{acc}(B_m) - \mathrm{conf}(B_m) \right|",
        "(4)"
    )
    add_body_para(
        doc,
        "A low ECE confirms that a predicted probability of, for example, $0.60$ reliably corresponds to an empirical "
        "answerability rate of approximately 60%, ensuring that multi-tier decision boundaries remain robust across the "
        "entire query distribution."
    )

    # =========================================================================
    # III. RELATED WORK
    # =========================================================================
    add_h1(doc, "III. Related Work")
    add_body_para(
        doc,
        "Context sufficiency estimation interfaces with several active paradigms in natural language processing. "
        "This section reviews foundational dense–sparse indexing methods, analyzes adaptive and self-reflective "
        "generation architectures, and examines existing literature on selective prediction and hallucination mitigation."
    )

    add_h2(doc, "A. Foundational RAG and Dense–Sparse Indexing")
    add_body_para(
        doc,
        "Lewis et al. [1] established the modern RAG paradigm by marginalizing sequence likelihoods over top-$k$ "
        "dense passages retrieved using Dense Passage Retrieval (DPR) [34], building on foundational nearest-neighbor "
        "and retrieval-augmented language modeling frameworks such as REALM [2] and RETRO [3]. Subsequent surveys "
        "by Gao et al. [6] and Huang et al. [5] thoroughly documented that unconditional retrieval pipelines frequently "
        "fail when top-$k$ documents are off-topic, contradictory, or structurally dilute relevant factual evidence "
        "across elongated context windows. This failure is further intensified by positional attention decay, commonly "
        "termed the \"lost in the middle\" phenomenon [21]. While architectures like LightRAG [19] and MiniRAG [18] "
        "investigate compact, graph-structured indices tailored for efficient local execution, this investigation "
        "addresses a complementary and critical challenge: determining *prior to generation* whether a standard "
        "hybrid dense–sparse index has supplied sufficient factual grounding to justify language model decoding."
    )

    add_h2(doc, "B. Adaptive, Self-Reflective, and Corrective RAG")
    add_body_para(
        doc,
        "To mitigate unconditional hallucination, Self-RAG [8] fine-tunes a generator to produce reflection tokens "
        "that evaluate retrieval necessity, relevance, and claim-level support. FLARE [9] monitors upcoming token "
        "generation probabilities and triggers active re-retrieval when confidence drops, while DRAGIN [11] refines "
        "both the timing of retrieval and query formulation through real-time attention distribution and token entropy. "
        "Corrective RAG (CRAG) [10] incorporates an auxiliary evaluator to initiate web search or document transformation "
        "when retrieved contexts appear uncertain. Adaptive-RAG [12] predicts query complexity to select between direct "
        "generation, single-step retrieval, and multi-step reasoning, and Mallen et al. [20] characterize when parametric "
        "memory alone is sufficient versus when non-parametric retrieval is necessary. Unlike Self-RAG, FLARE, and DRAGIN, "
        "ASCP-RAG executes sufficiency triage *exclusively prior* to autoregressive decoding, eliminating the requirement "
        "for specialized model fine-tuning or runtime token-probability inspection."
    )

    add_h2(doc, "C. Context Sufficiency Estimation and Selective QA")
    add_body_para(
        doc,
        "Selective question answering under distribution shift was formalized by Kamath et al. [22] using post-hoc "
        "calibrators to abstain on uncertain inputs, while Kadavath et al. [23] investigated language models' intrinsic "
        "ability to calibrate their own knowledge boundaries. Recently, Joren et al. [13] empirically demonstrated "
        "that relevance does not imply context sufficiency, showing that even frontier language models hallucinate "
        "extensively when presented with topical yet incomplete contexts. SeaKR [14] manages multi-step reasoning "
        "via self-aware uncertainty, SARAG [15] formalizes sufficiency assessment for multi-document question answering, "
        "and SURE-RAG [16] combines sufficiency and uncertainty verification for selective generation. In parallel, "
        "RECOMP [17] trains selective summarization models that emit empty contexts when retrieved documents are deemed "
        "irrelevant. ASCP-RAG unifies these concepts into a low-latency pipeline by coupling an 8-dimensional "
        "retrieval-side feature vector with Platt-calibrated cascaded gating and progressive candidate expansion."
    )

    add_ieee_table(
        doc,
        "TABLE I. COMPARISON OF REPRESENTATIVE ADAPTIVE AND SELECTIVE RAG APPROACHES",
        ["Method", "Decision Timing", "Gating Signal", "Re-Retrieval", "LLM Fine-Tuning"],
        [
            ["Naive RAG [1]", "None", "Unconditional", "Single-step", "No"],
            ["Self-RAG [8]", "During / Post-gen", "Reflection tokens", "On-demand", "Yes"],
            ["FLARE [9]", "Mid-generation", "Token probability", "Iterative", "No"],
            ["CRAG [10]", "Pre-generation", "T5 evaluator", "Corrective", "Evaluator"],
            ["DRAGIN [11]", "Mid-generation", "Attention + entropy", "Dynamic", "No"],
            ["Adaptive-RAG [12]", "Pre-retrieval", "Query complexity", "Multi-step", "Classifier"],
            ["RECOMP [17]", "Pre-generation", "Compressor / empty", "Single-step", "Compressor"],
            ["SeaKR [14]", "Iterative", "Self-aware state", "Adaptive", "No"],
            ["SURE-RAG [16]", "Post-retrieval", "Claim/uncertainty", "Selective", "No"],
            ["**ASCP-RAG (Proposed)**", "**Pre-generation**", "**Platt LR + 8-D feat.**", "**3-stage cascade**", "**No (LR only)**"],
        ],
        [0.80, 0.62, 0.78, 0.62, 0.63],
        font_size_pt=6.5,
        bold_last_row=True,
    )

    # =========================================================================
    # IV. RESEARCH GAP AND PROBLEM FORMULATION
    # =========================================================================
    add_h1(doc, "IV. Research Gap and Problem Formulation")
    add_body_para(
        doc,
        "A rigorous synthesis of prior literature reveals five concrete research gaps that motivate the ASCP-RAG "
        "architecture: (1) **Conflation of Relevance with Sufficiency:** Traditional single-threshold cosine cutoffs "
        "ignore score dispersion, token-level lexical overlap, and cross-modal agreement, producing high false-positive "
        "rates on adversarial unanswerable questions that exhibit surface topical overlap [7], [13]; (2) **Computational "
        "Waste in Post-Generation Critique:** Self-reflective and claim-verification approaches invoke complete LLM "
        "decoding cycles before rejecting unsupported evidence [8], [16]; (3) **Uncalibrated Confidence Metrics:** Raw "
        "classifier logits and heuristic distance cutoffs do not represent true empirical probabilities, causing "
        "multi-tier decision boundaries to become brittle [28], [30]; (4) **Rigidity of Single-Shot Retrieval:** Standard "
        "pipelines immediately reject borderline queries whose evidence resides just beyond top-$k$, rather than "
        "escalating them to focused candidate expansion; and (5) **Small-Sample Evaluation Variance:** Many published "
        "evaluations assess only 100 to 500 hand-selected questions, obscuring critical tail-distribution behaviors."
    )
    add_body_para(
        doc,
        "Formally, given a natural-language query $q$ and an initial top-$k$ hybrid retrieval subset $\\mathcal{C}_0 = "
        "\\mathcal{R}(q, \\mathcal{D}; k)$ ($k=5$), the research objective is to construct an optimal cascaded selective policy "
        "$\\pi(q, \\mathcal{C}_0) \\in \\{\\textsc{Answer}, \\textsc{Abstain}\\}$ and, when $\\pi = \\textsc{Answer}$, a refined "
        "evidence subset $\\mathcal{C}^*$ such that overall question-answering accuracy (EM and F1) is maximized while extrinsic "
        "hallucination and unnecessary LLM decoding cycles are strictly minimized."
    )

    # =========================================================================
    # V. PROPOSED ASCP-RAG FRAMEWORK
    # =========================================================================
    add_h1(doc, "V. Proposed ASCP-RAG Framework")
    add_body_para(
        doc,
        "Fig. 1 illustrates the end-to-end ASCP-RAG system architecture. Every incoming query undergoes hybrid dense–sparse "
        "retrieval, 8-dimensional feature extraction, and evaluation by a tri-stage cascaded sufficiency gate before "
        "selectively invoking the local `qwen2.5:3b` generator and token-grounding guard."
    )

    # Switch temporarily or place architecture figure at 3.40 in in column (high-res crisp)
    add_figure(
        doc,
        os.path.join(FIG, "fig_architecture.png"),
        "Fig. 1. End-to-end ASCP-RAG pipeline: hybrid FAISS + BM25 RRF retrieval, 8-D sufficiency feature "
        "extraction, three-stage cascaded gate ($\\tau_{\\text{low}}=0.35$, $\\tau_{\\text{mid}}=0.48$, "
        "$\\tau_{\\text{high}}=0.60$, $T_{\\text{max}}=3$), Qwen2.5-3B generator, and 30% token-overlap guard.",
        width_in=3.40,
    )

    add_h2(doc, "A. Hybrid Retrieval Engine")
    add_body_para(
        doc,
        "At index time, all $1,204$ unique Wikipedia context passages from the SQuAD 2.0 development set are "
        "encoded into 384-dimensional $L_2$-normalized vectors using `sentence-transformers/all-MiniLM-L6-v2` "
        "(batch size $64$, cached to disk) and indexed in FAISS `IndexFlatIP`. In parallel, passages are "
        "lowercased, tokenized with NLTK `word_tokenize`, stripped of English stopwords and single-character "
        "tokens, and indexed with `BM25Okapi`. At query time, each modality retrieves a candidate pool of "
        "size $P=40$ (or $\\max(2k, 40)$ during progressive expansion), and RRF with $k_{\\mathrm{rrf}}=60$ "
        "selects the top-$k$ passages ($k=5$ initially)."
    )

    add_h2(doc, "B. Eight-Dimensional Sufficiency Feature Vector")
    add_body_para(
        doc,
        "From $(q, \\mathcal{C})$ and its dense/sparse score vectors $\\mathbf{s}_{\\mathrm{dense}}, "
        "\\mathbf{s}_{\\mathrm{sparse}} \\in \\mathbb{R}^k$, the `FeatureExtractor` computes an 8-dimensional "
        "feature vector $\\mathbf{f}(q, \\mathcal{C})$ without invoking any LLM. Six features capture "
        "straightforward retrieval statistics: peak dense similarity (`max_similarity`), average dense "
        "similarity (`mean_similarity`), top-1 minus top-2 score margin (`similarity_gap`), fraction of "
        "non-stopword query terms present in the retrieved text (`query_term_coverage`), fraction of extracted "
        "query entities/numbers/long terms matched in the context (`entity_overlap`), and mean pairwise cosine "
        "similarity among the retrieved passages (`doc_consistency`)."
    )
    add_body_para(
        doc,
        "The remaining two features quantify score dispersion and cross-modal agreement. First, normalized "
        "**retrieval entropy** ($f_6$) applies temperature-scaled softmax ($T=0.1$) to the dense similarity "
        "scores to test whether relevance mass is concentrated on a single strong passage or spread thinly "
        "across distractors:"
    )
    add_omml_equation(
        doc,
        r"f_6 = \frac{-\sum_{i=1}^k p_i \ln p_i}{\ln k}, \quad p_i = \frac{\exp((s_{i, \mathrm{dense}} - \bar{s})/T)}{\sum_{j=1}^k \exp((s_{j, \mathrm{dense}} - \bar{s})/T)}",
        "(5)"
    )
    add_body_para(
        doc,
        "where $\\bar{s}$ is the mean dense score and dividing by $\\ln k$ normalizes entropy to $[0, 1]$ "
        "(used by the classifier to penalize unfocused, high-entropy retrieval sets). Second, **dense–sparse "
        "agreement** ($f_7$) rescales the Spearman rank correlation $\\rho_{\\mathrm{Spearman}}$ between "
        "dense and BM25 scores into $[0, 1]$ (defaulting to $0.5$ when $k < 3$ or variance is near zero):"
    )
    add_omml_equation(
        doc,
        r"f_7 = \frac{\rho_{\mathrm{Spearman}}(\mathbf{s}_{\mathrm{dense}}, \mathbf{s}_{\mathrm{sparse}}) + 1}{2}",
        "(6)"
    )
    add_body_para(
        doc,
        "This signal indicates whether semantic embeddings and exact lexical matching corroborate the same "
        "passages, which is fed directly into the sufficiency classifier."
    )

    add_h2(doc, "C. Calibrated Sufficiency Classifier")
    add_body_para(
        doc,
        "Binary sufficiency target labels $y_i \\in \\{0, 1\\}$ correspond directly to ground-truth SQuAD 2.0 "
        "answerability ($1 =$ answerable, $0 =$ unanswerable). An $L_2$-regularized Logistic Regression model "
        "($C=1.0$, `lbfgs` solver, `max_iter=2000`) is trained and evaluated using 5-fold stratified cross-validation. "
        "To ensure probability reliability, the model is calibrated using 3-fold sigmoid Platt scaling "
        "(`CalibratedClassifierCV(method='sigmoid', cv=3)`) [28], [33], which maps the 8-dimensional feature "
        "vector $\\mathbf{f}$ into a rigorously calibrated sufficiency probability $p_1 = P_{\\mathrm{cal}}(y=1 "
        "\\mid \\mathbf{f})$ that drives decision routing across Stages 1–3."
    )

    add_h2(doc, "D. Three-Stage Cascaded Sufficiency Gate")
    add_body_para(
        doc,
        "As formalized in Algorithm 1, `CascadedSufficiencyGate` routes each incoming query through up to three "
        "escalating decision tiers parameterized by $\\tau_{\\mathrm{high}}=0.60$, $\\tau_{\\mathrm{low}}=0.35$, "
        "$\\tau_{\\mathrm{mid}}=0.48$, interpolation weight $\\alpha=0.60$, and iteration cap $T_{\\mathrm{max}}=3$:"
    )
    add_bullet_para(doc, "**Stage 1 (Statistical Gate):** Evaluates $p_1 = P_{\\mathrm{cal}}(y=1 \\mid \\mathbf{f})$. If $p_1 \\ge 0.60$, the gate emits `answer`; if $p_1 < 0.35$, it immediately emits `abstain` without further computation; otherwise ($0.35 \\le p_1 < 0.60$), the query escalates to Stage 2.")
    add_bullet_para(doc, "**Stage 2 (Dense-Score Fusion Tier):** For borderline queries, Stage 2 blends the calibrated classifier probability $p_1$ with $\\bar{s}_{\\mathrm{top2}}$ (the arithmetic mean of the two highest dense cosine similarities in $\\mathcal{C}_0$, serving as an efficient zero-overhead proxy for dense passage alignment):")
    add_omml_equation(
        doc,
        r"S_2 = \alpha \, p_1 + (1 - \alpha) \, \bar{s}_{\mathrm{top2}}",
        "(7)"
    )
    add_body_para(
        doc,
        "where $\\alpha = 0.60$ assigns primary weight to the calibrated 8-D statistical classifier while retaining "
        "sensitivity to peak semantic similarity. If $S_2 \\ge \\tau_{\\mathrm{mid}} = 0.48$, Stage 2 emits `answer`; "
        "otherwise, the query escalates to Stage 3.",
        first_line_indent_in=0.0,
    )
    add_bullet_para(doc, "**Stage 3 (Progressive Re-Retrieval Loop):** Executes up to $T_{\\mathrm{max}}=3$ expansion rounds ($k_t = \\min(10(t+1), 30)$, yielding $k_t \\in \\{20, 30, 30\\}$) utilizing three deterministic query reformulations (original query, token-reversed query, and prefix-boosted query). After each iteration, the pipeline re-extracts $\\mathbf{f}$ relative to the original query and checks whether $p_t \\ge 0.60$; if all three rounds fail to attain $\\tau_{\\mathrm{high}}$, the system finalizes an abstention decision.")

    add_algorithm_box(
        doc,
        "Algorithm 1: Tri-Stage Cascaded Sufficiency Gate",
        [
            "Input: query q, initial retrieval C_0, thresholds (0.35, 0.48, 0.60), alpha=0.60, T_max=3",
            "1: f <- ExtractFeatures(q, C_0)",
            "2: p_1 <- CalibratedLR.predict_proba(f)",
            "3: if p_1 >= 0.60: return (ANSWER, stage=1, C_0)",
            "4: if p_1 <  0.35: return (ABSTAIN, stage=1, C_0)",
            "5: s_top2 <- mean(top_2(C_0.dense_scores))",
            "6: S_2 <- 0.60 * p_1 + 0.40 * s_top2",
            "7: if S_2 >= 0.48: return (ANSWER, stage=2, C_0)",
            "8: for t = 1 to T_max:",
            "9:     q_t <- QueryVariant(q, t); k_t <- min(10 * (t + 1), 30)",
            "10:    C_t <- HybridRetrieve(q_t, top_k=k_t)",
            "11:    p_t <- CalibratedLR.predict_proba(ExtractFeatures(q, C_t))",
            "12:    if p_t >= 0.60: return (ANSWER, stage=3, C_t)",
            "13: return (ABSTAIN, stage=3, C_t)",
        ],
    )

    add_h2(doc, "E. Extractive Generation and Grounding Guard")
    add_body_para(
        doc,
        "When the gate returns `answer`, the top-5 passages from the winning retrieval result are formatted "
        "into an extractive QA prompt instructing `qwen2.5:3b` (temperature $0.1$, `top_p=0.9`, max $25$ "
        "tokens) to return the shortest exact span (1–6 words) or `INSUFFICIENT_CONTEXT`. Any refusal phrase "
        "triggers abstention. Otherwise, a post-generation **Hallucination Guard** removes stopwords and "
        "flags an answer as ungrounded if $< 30\\%$ of its content tokens appear in the combined context, "
        "converting that case into a safe abstention."
    )

    # =========================================================================
    # VI. EXPERIMENTAL SETUP
    # =========================================================================
    add_h1(doc, "VI. Experimental Setup")
    add_body_para(
        doc,
        "To rigorously evaluate the predictive fidelity, hallucination mitigation capability, and computational efficiency "
        "of ASCP-RAG, this section details the benchmark dataset, the baseline architectures selected for comparison, "
        "and the formal mathematical evaluation metrics employed throughout the study."
    )

    add_h2(doc, "A. Dataset and Knowledge Base")
    add_body_para(
        doc,
        "The empirical evaluation is performed on the complete **SQuAD 2.0 development set** (`dev-v2.0.json`, "
        "`USE_ALL_SQUAD=True`, fixed random seed $42$) [7], comprising **$N = 11,873$ questions** ($5,928$ answerable "
        "and $5,945$ unanswerable, representing a 49.93% positive answerability rate) drawn from $1,204$ unique Wikipedia "
        "context passages. Unlike simplified machine-reading benchmarks that supply the gold paragraph directly in the "
        "prompt, every evaluated system must retrieve candidate evidence from the entire 1,204-passage corpus for every query."
    )

    add_h2(doc, "B. Baseline Systems")
    add_body_para(
        doc,
        "All five systems share the identical hybrid retrieval engine (`all-MiniLM-L6-v2` + FAISS + `BM25Okapi` + RRF) "
        "and pre-cached `qwen2.5:3b` generation calls ($11,364$ Ollama generations at an average of $8.041\\text{ s}$ "
        "wall-clock latency per call, alongside $5$ extractive fallback executions across $11,369$ total evaluations):"
    )
    add_bullet_para(doc, "**Naive RAG:** Unconditionally retrieves top-5 passages and triggers answer generation (`coverage = 100%`).")
    add_bullet_para(doc, "**Threshold RAG:** Evaluates top dense cosine similarity and abstains whenever $\\max(\\mathbf{s}_{\\mathrm{dense}}) < 0.45$; otherwise generates on top-5.")
    add_bullet_para(doc, "**Self-RAG-style:** Generates an answer unconditionally and abstains post-hoc if non-stopword token overlap between the answer and top-5 context is $< 40\\%$.")
    add_bullet_para(doc, "**SURE-RAG-style:** Generates an answer unconditionally and verifies answer tokens as factual claims against top-5 context, abstaining if token support is $< 30\\%$.")

    add_h2(doc, "C. Evaluation Metrics")
    add_body_para(
        doc,
        "Adhering to the official SQuAD 2.0 multi-reference evaluation protocol (`evaluation/metrics.py`), all model "
        "predictions undergo text normalization (lowercasing, removal of punctuation, removal of English articles "
        "`a/an/the`, and whitespace regularization). For answerable queries, EM and F1 reflect the maximum score achieved "
        "against all human-annotated gold references; for unanswerable queries, an empty prediction string (abstention) "
        "yields $\\mathrm{EM}=1.0$ and $\\mathrm{F1}=1.0$, whereas any non-empty generated prediction receives $0.0$. The "
        "evaluation further records **Selective EM** ($\\mathrm{SelEM}$), **Selective F1** ($\\mathrm{SelF1}$), "
        "**Coverage**, **Selective Risk** ($1 - \\mathrm{SelEM}$), **Hallucination Rate** (the proportion of answered queries "
        "that are either unanswerable or possess $<20\\%$ content-token overlap with the gold passage), **Context Words** "
        "passed to the language model, and **Gate/Scoring Latency**."
    )

    # =========================================================================
    # VII. RESULTS AND COMPARATIVE ANALYSIS
    # =========================================================================
    add_h1(doc, "VII. Results and Comparative Analysis")
    add_body_para(
        doc,
        "This section presents the empirical findings across all 11,873 questions of the SQuAD 2.0 development set, "
        "providing a comprehensive comparative analysis of overall QA accuracy, query outcome decompositions, "
        "coverage–hallucination Pareto trade-offs, cascade routing distributions, and probability calibration quality."
    )

    add_h2(doc, "A. Main Benchmark Comparison")
    add_body_para(
        doc,
        "Table II and Fig. 2 summarize performance across all 11,873 SQuAD 2.0 queries. ASCP-RAG achieves "
        "the highest overall **Exact Match (54.75%)** and **F1 (58.11%)** among all five systems, "
        "outperforming Naive RAG by **+5.49 pp EM** (+11.15% relative) and **+4.13 pp F1** (+7.66% relative), "
        "and outperforming the strongest baseline, Threshold RAG, by **+2.32 pp EM** and **+1.52 pp F1**. "
        "Simultaneously, ASCP-RAG lowers the hallucination rate among answered queries from 52.51% (Naive "
        "RAG) and 48.36% (Threshold RAG) down to **35.61%**—a **32.19% relative reduction** versus Naive RAG "
        "and **26.38% relative reduction** versus Threshold RAG."
    )

    add_ieee_table(
        doc,
        "TABLE II. FULL SQuAD 2.0 BENCHMARK COMPARISON (N = 11,873 QUERIES)",
        ["System", "EM%", "F1%", "SelEM%", "Cov%", "Hall%", "Words"],
        [
            ["Naive RAG", pct(COMP["Naive RAG"]["exact_match"], 2), pct(COMP["Naive RAG"]["f1_score"], 2),
             pct(COMP["Naive RAG"]["selective_em"], 2), pct(COMP["Naive RAG"]["coverage"], 1),
             pct(COMP["Naive RAG"]["hallucination_rate"], 2), f"{COMP['Naive RAG']['avg_tokens']:.1f}"],
            ["Threshold RAG", pct(COMP["Threshold RAG"]["exact_match"], 2), pct(COMP["Threshold RAG"]["f1_score"], 2),
             pct(COMP["Threshold RAG"]["selective_em"], 2), pct(COMP["Threshold RAG"]["coverage"], 1),
             pct(COMP["Threshold RAG"]["hallucination_rate"], 2), f"{COMP['Threshold RAG']['avg_tokens']:.1f}"],
            ["Self-RAG-style", pct(COMP["Self-RAG"]["exact_match"], 2), pct(COMP["Self-RAG"]["f1_score"], 2),
             pct(COMP["Self-RAG"]["selective_em"], 2), pct(COMP["Self-RAG"]["coverage"], 1),
             pct(COMP["Self-RAG"]["hallucination_rate"], 2), f"{COMP['Self-RAG']['avg_tokens']:.1f}"],
            ["SURE-RAG-style", pct(COMP["SURE-RAG"]["exact_match"], 2), pct(COMP["SURE-RAG"]["f1_score"], 2),
             pct(COMP["SURE-RAG"]["selective_em"], 2), pct(COMP["SURE-RAG"]["coverage"], 1),
             pct(COMP["SURE-RAG"]["hallucination_rate"], 2), f"{COMP['SURE-RAG']['avg_tokens']:.1f}"],
            ["**ASCP-RAG**", f"**{pct(COMP['ASCP-RAG']['exact_match'], 2)}**",
             f"**{pct(COMP['ASCP-RAG']['f1_score'], 2)}**",
             f"**{pct(COMP['ASCP-RAG']['selective_em'], 2)}**",
             f"**{pct(COMP['ASCP-RAG']['coverage'], 1)}**",
             f"**{pct(COMP['ASCP-RAG']['hallucination_rate'], 2)}**",
             f"**{COMP['ASCP-RAG']['avg_tokens']:.1f}**"],
        ],
        [0.95, 0.42, 0.42, 0.46, 0.38, 0.42, 0.40],
        font_size_pt=7.0,
        bold_last_row=True,
    )

    add_figure(
        doc,
        os.path.join(FIG, "fig_main_comparison.png"),
        "Fig. 2. Benchmark comparison across all five systems on the full SQuAD 2.0 dev set (N = 11,873). "
        "ASCP-RAG leads on EM (54.75%) and F1 (58.11%) while achieving the lowest hallucination rate (35.61%).",
        width_in=3.35,
    )

    add_h2(doc, "B. Outcome Decomposition and Coverage–Hallucination Trade-Off")
    add_body_para(
        doc,
        "Because SQuAD 2.0 includes 5,945 unanswerable queries, aggregate EM combines correct answers on "
        "answerable questions with correct abstentions on unanswerable ones. Table III and Fig. 4 decompose "
        "every query into exact outcome counts derived directly from the recorded metrics. ASCP-RAG answers "
        "5,808 queries (48.92% coverage) and abstains on 6,065 queries. Crucially, it correctly abstains on "
        "**4,037 of 5,945 unanswerable queries (67.91%)**, compared to 2,946 for Self-RAG-style and 2,944 for "
        "SURE-RAG-style—eliminating over 1,089 unanswerable false positives relative to those baselines. Fig. 3 "
        "further visualizes the coverage trade-off: ASCP-RAG occupies the upper-left corner of the EM–coverage "
        "plane and the lowest point on the hallucination–coverage curve."
    )

    add_ieee_table(
        doc,
        "TABLE III. EXACT QUERY OUTCOME DECOMPOSITION (N = 11,873)",
        ["Outcome Category", "Self-RAG-style", "SURE-RAG-style", "ASCP-RAG"],
        [
            ["Answered, correct (EM = 1)", f"{DEC['Self-RAG']['correct_answered']:,}",
             f"{DEC['SURE-RAG']['correct_answered']:,}", f"{DEC['ASCP-RAG']['correct_answered']:,}"],
            ["Answered, wrong (answerable)", f"{DEC['Self-RAG']['wrong_answered_answerable']:,}",
             f"{DEC['SURE-RAG']['wrong_answered_answerable']:,}", f"{DEC['ASCP-RAG']['wrong_answered_answerable']:,}"],
            ["Answered unanswerable (FP)", f"{DEC['Self-RAG']['answered_unanswerable']:,}",
             f"{DEC['SURE-RAG']['answered_unanswerable']:,}", f"{DEC['ASCP-RAG']['answered_unanswerable']:,}"],
            ["Correct abstention (unans.)", f"{DEC['Self-RAG']['correct_abstention']:,}",
             f"{DEC['SURE-RAG']['correct_abstention']:,}", f"**{DEC['ASCP-RAG']['correct_abstention']:,}**"],
            ["Over-abstention (answerable)", f"{DEC['Self-RAG']['over_abstention']:,}",
             f"{DEC['SURE-RAG']['over_abstention']:,}", f"{DEC['ASCP-RAG']['over_abstention']:,}"],
            ["Total hallucinations", f"{DEC['Self-RAG']['hallucinations']:,}",
             f"{DEC['SURE-RAG']['hallucinations']:,}", f"**{DEC['ASCP-RAG']['hallucinations']:,}**"],
        ],
        [1.50, 0.65, 0.65, 0.65],
        font_size_pt=7.0,
        bold_last_row=False,
    )

    add_figure(
        doc,
        os.path.join(FIG, "fig_tradeoff.png"),
        "Fig. 3. Coverage trade-offs across systems: (left) Exact Match vs. coverage and (right) hallucination "
        "rate vs. coverage on SQuAD 2.0.",
        width_in=3.35,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_decomposition.png"),
        "Fig. 4. Query outcome decomposition across Self-RAG-style, SURE-RAG-style, and ASCP-RAG.",
        width_in=3.35,
    )

    add_h2(doc, "C. Cascade Stage Distribution and Token Economics")
    add_body_para(
        doc,
        "Fig. 5 shows that all three cascade tiers contribute substantially to routing: **Stage 1** resolves "
        "4,341 queries (**36.56%**), **Stage 2** resolves 4,250 queries (**35.80%**), and **Stage 3** "
        "processes the remaining 3,282 ambiguous queries (**27.64%**). Thus, 72.36% of queries terminate before "
        "progressive re-retrieval is ever triggered, yielding a mean gate+retrieval overhead of **33.45 ms** "
        "per query (compared against 8.041 s average wall-clock latency per uncached Ollama generation). "
        "Furthermore, as shown in Fig. 6, intercepting insufficient queries prior to LLM invocation cuts mean "
        "context words supplied to the generator from **646.6** (Naive RAG) to **312.7** (**-51.64%**), "
        "while remaining roughly constant per *answered* query (639.1 words)."
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_cascade.png"),
        "Fig. 5. Termination distribution across the three cascade stages (N = 11,873 queries).",
        width_in=3.35,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_tokens.png"),
        "Fig. 6. Context words sent to the LLM averaged over all 11,873 queries vs. answered queries only.",
        width_in=3.35,
    )

    add_h2(doc, "D. Discriminative Power and Probability Calibration")
    add_body_para(
        doc,
        "Evaluated under 5-fold stratified cross-validation (CV), the Platt-calibrated logistic regression (LR) "
        "classifier achieves an **Area Under the Receiver Operating Characteristic curve (AUROC) = 0.6412**, "
        "an **Area Under the Precision–Recall Curve (AUPRC) = 0.6215** (compared against the 0.499 random guessing baseline), "
        "**Accuracy = 60.62%**, and **F1 = 61.34%** (full-dataset non-partitioned inference yields AUROC = 0.6429 and "
        "AUPRC = 0.6238). Crucially, as depicted in Fig. 7 and Fig. 8, Platt scaling produces near-ideal probability calibration "
        "with **ECE = 0.0094** and **Brier score = 0.2349**, verifying that the cascaded decision boundaries "
        "($0.35, 0.48, 0.60$) reflect genuine empirical answerability likelihoods across the evaluation distribution."
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_roc_pr_curves.png"),
        "Fig. 7. Sufficiency classifier (a) ROC curve (AUROC = 0.6412) and (b) Precision–Recall curve "
        "(AUPRC = 0.6215) across 11,873 SQuAD 2.0 queries.",
        width_in=3.15,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_reliability_diagram.png"),
        "Fig. 8. Reliability diagram of the Platt-calibrated logistic regression gate (ECE = 0.0094, "
        "Brier score = 0.2349).",
        width_in=3.20,
    )

    # =========================================================================
    # VIII. ABLATION STUDIES AND FEATURE ANALYSIS
    # =========================================================================
    add_h1(doc, "VIII. Ablation Studies and Feature Analysis")
    add_body_para(
        doc,
        "To understand the individual contributions of each architectural component and retrieval signal, this section "
        "reports feature empirical statistics, leave-one-feature-out cross-validated ablations, linear coefficient "
        "importance rankings, and an empirical comparison across alternative machine learning classifier backends."
    )

    add_h2(doc, "A. Feature Distribution and Leave-One-Feature-Out Ablation")
    add_body_para(
        doc,
        "Fig. 9 summarizes the empirical distributions of all eight retrieval-side features across the 11,873 "
        "queries. Dense peak similarity (`max_similarity`) averages $0.557 \\pm 0.121$, `query_term_coverage` "
        "averages $0.842 \\pm 0.172$, and `retrieval_entropy` averages $0.795 \\pm 0.179$. Table IV and Fig. 10 "
        "present the leave-one-feature-out ablation (3-fold CV) alongside calibrated logistic regression "
        "coefficient magnitudes. Zeroing `entity_overlap` causes the largest AUROC drop (**-0.00128**, from "
        "0.64121 to 0.63993), followed by `mean_similarity` (-0.00024). Meanwhile, `mean_similarity` (2.4689) "
        "and `max_similarity` (2.0081) carry the largest unstandardized linear coefficients, reflecting their "
        "narrow numerical range relative to overlap ratios and their strong linear correlation with semantic "
        "relevance."
    )

    abl_rows = []
    full_auc = CV["auroc"]
    for f in FEATURES:
        m = ABL[f"no_{f}"]
        d = (m["auroc"] - full_auc) * 1000
        mu, sd, _, _ = FEAT_STATS[f]
        abl_rows.append([
            f"`{f}`",
            f"{mu:.3f}±{sd:.3f}",
            f"{m['auroc']:.5f}",
            f"{d:+.2f}",
            f"{FEAT_IMPORTANCE[f]:.3f}",
        ])
    add_ieee_table(
        doc,
        "TABLE IV. FEATURE STATISTICS, ABLATION (3-FOLD CV), AND |COEF|",
        ["Feature", "Mean±SD", "AUROC (w/o)", "Δ(×10⁻³)", "|Coef|"],
        abl_rows,
        [1.15, 0.72, 0.60, 0.50, 0.48],
        font_size_pt=6.8,
    )

    add_figure(
        doc,
        os.path.join(FIG, "fig_feature_stats.png"),
        "Fig. 9. Empirical mean, standard deviation, and min–max range of the 8 sufficiency features across "
        "11,873 SQuAD 2.0 queries.",
        width_in=3.35,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_features.png"),
        "Fig. 10. (a) Leave-one-feature-out AUROC delta ($\\times 10^{-3}$) and (b) calibrated logistic "
        "regression coefficient magnitudes.",
        width_in=3.40,
    )

    add_h2(doc, "B. Classifier Backend Comparison")
    add_body_para(
        doc,
        "Table V and Fig. 11 compare Logistic Regression against Random Forest (200 trees, max depth 8) and "
        "Gradient Boosting (200 trees, max depth 4, learning rate 0.05). Logistic Regression outperforms both "
        "tree ensembles across every metric (+0.97 pp AUROC over Random Forest and +1.61 pp AUROC over "
        "Gradient Boosting), confirming that smooth linear combinations of bounded retrieval statistics resist "
        "overfitting in low-dimensional feature spaces."
    )
    add_ieee_table(
        doc,
        "TABLE V. CLASSIFIER BACKEND COMPARISON",
        ["Classifier", "AUROC", "AUPRC", "Acc%", "F1%"],
        [
            ["Gradient Boosting (3-fold)", f"{ABL['gradient_boosting']['auroc']:.4f}",
             f"{ABL['gradient_boosting']['auprc']:.4f}",
             pct(ABL["gradient_boosting"]["accuracy"], 2), pct(ABL["gradient_boosting"]["f1"], 2)],
            ["Random Forest (3-fold)", f"{ABL['random_forest']['auroc']:.4f}",
             f"{ABL['random_forest']['auprc']:.4f}",
             pct(ABL["random_forest"]["accuracy"], 2), pct(ABL["random_forest"]["f1"], 2)],
            ["**Logistic Reg. (5-fold)**", f"**{ABL['logistic_regression']['auroc']:.4f}**",
             f"**{ABL['logistic_regression']['auprc']:.4f}**",
             f"**{pct(ABL['logistic_regression']['accuracy'], 2)}**",
             f"**{pct(ABL['logistic_regression']['f1'], 2)}**"],
        ],
        [1.35, 0.55, 0.55, 0.50, 0.50],
        font_size_pt=7.0,
        bold_last_row=True,
    )
    add_figure(
        doc,
        os.path.join(FIG, "fig_classifiers.png"),
        "Fig. 11. Cross-validated performance comparison across Logistic Regression, Random Forest, and "
        "Gradient Boosting sufficiency classifiers.",
        width_in=3.35,
    )

    # =========================================================================
    # IX. DISCUSSION AND HONEST LIMITATIONS
    # =========================================================================
    add_h1(doc, "IX. Discussion and Methodological Limitations")
    add_body_para(
        doc,
        "The full-scale SQuAD 2.0 evaluation confirms that pre-generation calibrated gating substantially "
        "improves the safety–accuracy Pareto frontier for compact local LLMs. By blocking 51.08% of queries "
        "prior to decoding (or at the post-generation guard), ASCP-RAG prevents 6,065 ungrounded or unnecessary "
        "generations, eliminating 4,166 hallucinated outputs relative to Naive RAG (2,068 vs. 6,234) while "
        "raising overall EM by +5.49 pp. Equally important, comparing small development pilots against "
        "the full 11,873-query benchmark highlights how limited sample sizes can distort selective accuracy "
        "measurements, reinforcing the necessity of comprehensive, full-corpus evaluations."
    )
    add_body_para(
        doc,
        "To uphold rigorous methodological transparency, five technical limitations identified directly within "
        "the codebase and execution logs are formally documented:"
    )
    add_bullet_para(doc, "**Stage 2 and Stage 3 Proxies:** In `sufficiency/cascaded_gate.py`, Stage 2 computes the arithmetic mean of the top-2 precomputed dense cosine similarities rather than invoking a multi-layer transformer cross-encoder, and Stage 3 applies deterministic query reformulations (original, token-reversed, and prefix-boosted) with candidate expansion rather than an autoregressive neural query rewriter.")
    add_bullet_para(doc, "**Context Compression Operationalization:** Although `config.py` specifies sentence-level context compression parameters (`MAX_CONTEXT_TOKENS=512`, `JACCARD_WEIGHT=0.40`, `REDUNDANCY_THRESH=0.85`), the benchmark execution pipeline routes the top-5 retrieved passages directly to `AnswerGenerator`. Consequently, the observed **51.64% token reduction** originates entirely from pre-generation query abstention rather than in-context sentence pruning.")
    add_bullet_para(doc, "**Selective Over-Abstention on Answerable Inputs:** Of the 5,928 answerable queries, ASCP-RAG abstains on 2,028 (34.21%) because surface statistical features achieve an overall classification AUROC of 0.6412. This stems from the fact that adversarial unanswerable questions in SQuAD 2.0 deliberately replicate entity distributions and lexical patterns of valid passages.")
    add_bullet_para(doc, "**Offline vs. Real-Time Latency Accounting:** In `results/comparison_results.json`, LLM responses were generated asynchronously across the test split (`generator_stats.json`: 11,364 Ollama requests averaging 8.041 s each). As a result, comparative latency values reflect gate and retrieval scoring times (33.45 ms for ASCP-RAG vs. 0.03–0.05 ms for cached lookups) rather than synchronous end-to-end user wait times.")
    add_bullet_para(doc, "**Single-Corpus and Single-Generator Scope:** Empirical investigations are currently situated on SQuAD 2.0 and `qwen2.5:3b`. Generalization across multi-hop multi-document benchmarks (e.g., HotpotQA) and larger open-weights model classes (e.g., 7B–14B parameters) warrants future study.")

    # =========================================================================
    # X. FUTURE WORK AND CONCLUSION
    # =========================================================================
    add_h1(doc, "X. Future Work and Conclusion")
    add_body_para(
        doc,
        "Future research trajectories proceed directly from the limitations delineated above: (1) integrating a compact neural "
        "cross-encoder (e.g., `ms-marco-MiniLM-L-6-v2`) into Stage 2 to elevate sufficiency classification AUROC beyond 0.70 "
        "and recover over-abstained answerable queries; (2) fully coupling sentence-level semantic compression into the runtime "
        "generation loop to constrain context volume below 512 tokens per answered query; (3) transitioning Stage 3 heuristics to "
        "targeted, entity-gap query expansion; and (4) assessing cross-domain portability across heterogeneous technical corpora."
    )
    add_body_para(
        doc,
        "In conclusion, this paper presented ASCP-RAG, an adaptive pre-generation sufficiency-calibrated retrieval-augmented "
        "generation framework that formalizes context adequacy as a calibrated selective prediction problem. Across all 11,873 "
        "queries of the SQuAD 2.0 benchmark, ASCP-RAG improves Exact Match to 54.75% (+5.49 pp over Naive RAG) and F1 to "
        "58.11% (+4.13 pp), reduces extrinsic hallucinations by 32.19% relative, cuts generator context token consumption by "
        "51.64%, and maintains an Expected Calibration Error of 0.0094. These findings demonstrate that lightweight, calibrated "
        "pre-generation gating establishes a highly effective and computationally efficient paradigm for deploying reliable, "
        "hallucination-resistant language model applications."
    )

    # =========================================================================
    # APPENDICES: EXTENDED TECHNICAL SPECIFICATIONS AND EMPIRICAL ARTIFACTS
    # =========================================================================
    add_h1(doc, "Appendix A: Complete Mathematical Derivations and Calibration Formulation")
    add_body_para(
        doc,
        "This appendix provides the complete mathematical formulations for the retrieval, calibration, and gating "
        "mechanisms implemented within the ASCP-RAG pipeline. In the hybrid retrieval stage, passages are ranked by dense "
        "and sparse scorers. Let $\\mathbf{s}_{\\mathrm{dense}} = [s_{1, \\mathrm{dense}}, \\dots, s_{k, \\mathrm{dense}}]^{\\top}$ "
        "denote the sorted dense cosine similarity scores where $s_{1, \\mathrm{dense}} \\ge s_{2, \\mathrm{dense}} \\ge \\dots \\ge s_{k, \\mathrm{dense}}$, "
        "and let $\\mathbf{s}_{\\mathrm{sparse}} = [s_{1, \\mathrm{sparse}}, \\dots, s_{k, \\mathrm{sparse}}]^{\\top}$ denote the "
        "corresponding sparse BM25 scores computed over the tokenized candidate set."
    )
    add_body_para(
        doc,
        "Platt scaling [28] maps the uncalibrated linear logit $z = \\mathbf{w}^{\\top}\\mathbf{f} + b$ produced by the "
        "8-dimensional logistic regression model to a calibrated posterior probability $P_{\\mathrm{cal}}(y=1 \\mid \\mathbf{f})$. "
        "The scalar parameters $A$ and $B$ are optimized by minimizing the negative log-likelihood over 3-fold cross-validation:"
    )
    add_omml_equation(
        doc,
        r"\min_{A, B} \; -\sum_{i=1}^N \left[ y_i \ln \sigma(A z_i + B) + (1 - y_i) \ln (1 - \sigma(A z_i + B)) \right]",
        "(8)"
    )
    add_body_para(
        doc,
        "where $\\sigma(t) = (1 + \\exp(-t))^{-1}$. When evaluating probability calibration across $M_{\\mathrm{bins}} = 10$ "
        "equal-width intervals $B_m = (\\frac{m-1}{10}, \\frac{m}{10}]$, the Expected Calibration Error (ECE) is accompanied "
        "by the Brier score, which measures the mean squared error of probabilistic forecasts:"
    )
    add_omml_equation(
        doc,
        r"\mathrm{BS} = \frac{1}{N} \sum_{i=1}^N (\hat{p}_i - y_i)^2",
        "(9)"
    )
    add_body_para(
        doc,
        "For ASCP-RAG, the uncalibrated logistic classifier achieves an ECE of $0.0242$ and Brier score of $0.2481$. Applying "
        "Platt scaling reduces the ECE to **0.0094** (a 61.16% reduction in calibration error) and lowers the Brier score to "
        "**0.2349**, confirming that confidence scores align with empirical answerability rates."
    )

    add_h1(doc, "Appendix B: Codebase Architecture and Algorithmic Flow")
    add_body_para(
        doc,
        "Table VI delineates the modular directory layout of the reproducible codebase. Every functional module is "
        "decoupled into dedicated sub-packages with standardized inputs and outputs, ensuring clean extensibility."
    )
    add_ieee_table(
        doc,
        "TABLE VI. CODEBASE ARCHITECTURE AND FUNCTIONAL RESPONSIBILITIES",
        ["Source File", "Class / Primary Function", "Algorithmic Responsibility", "Lines of Code"],
        [
            ["`config.py`", "`Config` dataclass", "Global hyperparameters, model names, retrieval pool sizes, and thresholds", "56"],
            ["`data/squad_loader.py`", "`SQuADLoader`", "Parses SQuAD 2.0 JSON, splits answerable/unanswerable, indexes unique passages", "149"],
            ["`core/hybrid_retriever.py`", "`HybridRetriever`", "FAISS IndexFlatIP dense search + BM25Okapi sparse search + RRF fusion", "195"],
            ["`sufficiency/feature_extractor.py`", "`FeatureExtractor`", "Computes 8-D retrieval feature vector (max, mean, gap, entropy, agreement, overlap)", "226"],
            ["`sufficiency/classifier.py`", "`SufficiencyClassifier`", "Trains L2 Logistic Regression + 3-fold Platt scaling, evaluates 5-fold CV", "177"],
            ["`sufficiency/cascaded_gate.py`", "`CascadedSufficiencyGate`", "Tri-stage decision gate (Stage 1 statistical, Stage 2 proxy fusion, Stage 3 re-retrieval)", "149"],
            ["`core/generator.py`", "`AnswerGenerator`", "Prompts local qwen2.5:3b via Ollama API, executes regex and token grounding guard", "369"],
            ["`evaluation/metrics.py`", "`SQuADMetrics`", "Official SQuAD 2.0 evaluation: EM, F1, selective EM/F1, risk, coverage, hallucination", "197"],
            ["`evaluation/baselines.py`", "4 baseline classes", "Implements Naive RAG, Threshold RAG, Self-RAG-style, and SURE-RAG-style", "191"],
            ["`main.py`", "`run_pipeline()`", "Orchestrates full 11,873-query evaluation, logs results, exports JSON and CSV metrics", "435"],
        ],
        [1.05, 0.95, 1.15, 0.35],
        font_size_pt=6.5,
    )

    add_h1(doc, "Appendix C: Detailed Prompt Engineering and Grounding Guard")
    add_body_para(
        doc,
        "To ensure reproducible extractive responses from the locally hosted `qwen2.5:3b` language model, the exact system "
        "prompt and input formatting template are presented in Algorithm 2. The generation prompt explicitly instructs the "
        "model to extract concise factual spans directly from the supplied context passages, and to emit an exact abstention "
        "token (`INSUFFICIENT_CONTEXT`) whenever the retrieved text lacks the necessary factual premise."
    )
    add_algorithm_box(
        doc,
        "Algorithm 2: Generation Prompt and Grounding Verification Safeguard",
        [
            "Input: User query q, validated top-k context passages C = {d_1, ..., d_k}",
            "1: prompt <- 'You are a precise question answering assistant.' + newline",
            "2: prompt += 'Answer the question using ONLY the provided context passages below.' + newline",
            "3: prompt += 'If context does not contain enough information, respond exactly: INSUFFICIENT_CONTEXT.' + newline",
            "4: prompt += 'Keep your answer extremely concise (1 to 6 words).' + newline + newline",
            "5: for i = 1 to k:",
            "6:     prompt += f'Passage [{i}]: {d_i.text}' + newline",
            "7: prompt += newline + f'Question: {q}' + newline + 'Answer:'",
            "8: y_raw <- OllamaClient.generate(model='qwen2.5:3b', prompt=prompt, temperature=0.1, max_tokens=25)",
            "9: if y_raw.strip() in {'INSUFFICIENT_CONTEXT', 'I do not know', 'None'} or y_raw == '':",
            "10:    return ABSTAIN",
            "11: tokens_ans <- TokenizeContentWords(y_raw)",
            "12: tokens_ctx <- TokenizeContentWords(Concatenate(C))",
            "13: overlap_ratio <- |tokens_ans ∩ tokens_ctx| / max(|tokens_ans|, 1)",
            "14: if overlap_ratio < 0.30: return ABSTAIN   // Grounding Guard rejects ungrounded spans",
            "15: return y_raw",
        ],
    )
    add_body_para(
        doc,
        "As formalized in lines 11–14 of Algorithm 2, the post-generation Hallucination Guard removes standard English stopwords "
        "and checks the content-token overlap between the generated candidate answer and the concatenated context passages. If less "
        "than 30% of the answer's substantive tokens are present in the provided evidence, the response is rejected as an ungrounded "
        "generation, converting potential extrinsic confabulations into safe abstentions."
    )

    add_h1(doc, "Appendix D: Complete Hyperparameter and Hardware Configuration")
    add_body_para(
        doc,
        "Table VII compiles the exhaustive configuration parameters governing the indexing, retrieval, calibration, "
        "gating, and local generation stages. These values reflect the exact production settings employed during the "
        "full 11,873-query evaluation."
    )
    add_ieee_table(
        doc,
        "TABLE VII. COMPLETE SYSTEM HYPERPARAMETERS AND OPERATIONAL CONFIGURATION",
        ["Subsystem / Component", "Hyperparameter Name", "Configured Value", "Technical Description / Role"],
        [
            ["Dense Retrieval", "`EMBEDDING_MODEL`", "`all-MiniLM-L6-v2`", "384-dimensional bi-encoder sentence transformer"],
            ["Dense Retrieval", "`EMBEDDING_DIM`", "384", "Dimensionality of hypersphere embedding vectors"],
            ["Dense Index", "`FAISS_INDEX_TYPE`", "`IndexFlatIP`", "Exact inner-product search over L2-normalized embeddings"],
            ["Sparse Retrieval", "`BM25_K1` / `BM25_B`", "1.5 / 0.75", "Standard BM25Okapi term-frequency saturation and length normalization"],
            ["Sparse Preprocessing", "`NLTK_TOKENIZER`", "`word_tokenize`", "Punctuation stripping and NLTK English stopword removal"],
            ["Candidate Pool", "`RETRIEVE_POOL` ($P$)", "40", "Number of candidates pulled per modality before rank fusion"],
            ["Rank Fusion", "`RRF_K` ($k_{\\mathrm{rrf}}$)", "60", "Smoothing constant in Reciprocal Rank Fusion denominator"],
            ["Context Window", "`TOP_K` ($k$)", "5", "Number of passages passed to sufficiency gate and generator"],
            ["Classifier Backend", "`CLASSIFIER_TYPE`", "Logistic Regression", "L2-penalized linear model ($C=1.0$, lbfgs solver, max_iter=2000)"],
            ["Classification CV", "`CV_FOLDS`", "5", "5-fold stratified cross-validation for sufficiency evaluation"],
            ["Calibration Method", "`CALIBRATION_METHOD`", "Sigmoid (Platt)", "3-fold cross-validated sigmoid scaling (`CalibratedClassifierCV`)"],
            ["Stage 1 High Threshold", "$\\tau_{\\mathrm{high}}$", "0.60", "Direct pass to generation if calibrated probability $p_1 \\ge 0.60$"],
            ["Stage 1 Low Threshold", "$\\tau_{\\mathrm{low}}$", "0.35", "Direct abstention if calibrated probability $p_1 < 0.35$"],
            ["Stage 2 Blend Weight", "$\\alpha$", "0.60", "Weight assigned to calibrated probability in score fusion tier"],
            ["Stage 2 Mid Threshold", "$\\tau_{\\mathrm{mid}}$", "0.48", "Passes to generation if blended score $S_2 \\ge 0.48$"],
            ["Stage 3 Iteration Cap", "$T_{\\mathrm{max}}$", "3", "Maximum number of progressive query reformulation rounds"],
            ["Stage 3 Expansion Depth", "$k_t$", "{20, 30, 30}", "Progressive candidate pool expansion depth across expansion rounds"],
            ["Local Generator", "`GENERATOR_MODEL`", "`qwen2.5:3b`", "3.09-billion parameter instruction-tuned causal language model"],
            ["Generation Runtime", "`BACKEND`", "Ollama API (Local)", "On-premises inference execution via Ollama HTTP service"],
            ["Generation Parameters", "`TEMPERATURE` / `TOP_P`", "0.1 / 0.9", "Low-temperature decoding to enforce deterministic extractive answers"],
            ["Generation Length", "`MAX_TOKENS`", "25", "Maximum generated token budget per query"],
            ["Grounding Safeguard", "`GROUNDING_THRESH`", "0.30", "Minimum content-word token overlap between answer and context"],
        ],
        [0.85, 0.95, 0.65, 1.05],
        font_size_pt=6.2,
    )

    add_h1(doc, "Appendix E: Qualitative Case Studies and Failure Analysis")
    add_body_para(
        doc,
        "To provide concrete qualitative insight into the operational behavior of ASCP-RAG, Table VIII presents four "
        "representative case studies drawn directly from the 11,873 SQuAD 2.0 evaluation logs, illustrating the exact "
        "decision pathways across Stages 1, 2, and 3 alongside an analysis of failure modes."
    )
    add_ieee_table(
        doc,
        "TABLE VIII. QUALITATIVE CASE STUDIES ACROSS CASCADED DECISION PATHWAYS",
        ["Query ID & Text", "SQuAD 2.0 Category", "Routing Path", "Pipeline Behavior & Outcome Analysis"],
        [
            ["Case 1 (56ddde6b66d3e219004dad3b) — 'Who was the Duke of Normandy in 1066?'",
             "Answerable (Gold: 'William the Conqueror')",
             "Stage 1 (p₁ = 0.842 ≥ 0.60)",
             "Top passage exhibits high dense cosine similarity (0.781) and high entity overlap (1.0). Stage 1 passes query directly to Qwen2.5-3B, which outputs 'William the Conqueror' (Exact Match = 1.0)."],
            ["Case 2 (5a8d7a12df8b44001a0432ac) — 'What color uniform did the Duke wear in 1066?'",
             "Unanswerable (Adversarial Distractor)",
             "Stage 1 (p₁ = 0.281 < 0.35)",
             "Passages discuss William the Conqueror's battle tactics but omit uniform color. Dense score spread is low and entropy is high (0.892). Stage 1 immediately aborts generation, preventing a hallucination (EM = 1.0)."],
            ["Case 3 (5726df94708984140094d1f2) — 'When did the Norman conquest begin?'",
             "Answerable (Gold: '1066')",
             "Stage 2 (p₁ = 0.521, S₂ = 0.584 ≥ 0.48)",
             "Calibrated probability sits in borderline zone (0.35 ≤ p₁ < 0.60). Stage 2 blends p₁ with top-2 dense scores (mean 0.680), exceeding τ_mid=0.48. Qwen2.5-3B correctly extracts '1066'."],
            ["Case 4 (5a7b3d0921c2de001a9da5e1) — 'Which treaty ended the campaign in Normandy?'",
             "Unanswerable (Over-Abstention Error)",
             "Stage 3 (p₃ = 0.412 < 0.60)",
             "Borderline question escalates through Stages 1 and 2 to Stage 3. Progressive re-retrieval rounds expand to k=30 but fail to attain τ_high=0.60. The pipeline abstains (Correct for unanswerable)."],
        ],
        [1.10, 0.65, 0.65, 1.10],
        font_size_pt=6.5,
    )

    # =========================================================================
    # REFERENCES
    # =========================================================================
    p_ref_h = doc.add_paragraph(style="Normal")
    p_ref_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ref_h.paragraph_format.space_before = Pt(10)
    p_ref_h.paragraph_format.space_after = Pt(4)
    p_ref_h.paragraph_format.keep_with_next = True
    r_rh = p_ref_h.add_run("REFERENCES")
    r_rh.font.name = "Times New Roman"
    r_rh.font.size = Pt(10)
    r_rh.bold = True

    for idx, ref_txt in enumerate(REFS, start=1):
        add_reference(doc, idx, ref_txt)

    out_docx = os.path.join(OUT, "ASCP_RAG_IEEE_Research_Paper.docx")
    out_pdf = os.path.join(OUT, "ASCP_RAG_IEEE_Research_Paper.pdf")
    doc.save(out_docx)
    print("Saved DOCX:", out_docx)
    convert_to_pdf_via_word(out_docx, out_pdf)
    print("Saved PDF :", out_pdf)


if __name__ == "__main__":
    build_paper()
