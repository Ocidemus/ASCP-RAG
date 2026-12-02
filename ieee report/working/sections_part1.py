"""
ASCP-RAG Manuscript Content - Part 1
====================================
Contains:
- Front Matter: Title, Authors, Abstract, Index Terms
- Section I: Introduction (with RQs & Contributions)
- Section II: Theoretical Background and Problem Formulation (with Equations 1-7)
- Section III: Related Work and Systematic Literature Review (with Table I)
- Section IV: Research Gaps and System Contributions
"""

TITLE = "ASCP-RAG: Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation for Hallucination Mitigation"

AUTHORS = [
    {
        "name": "Aryan Singh",
        "affiliation": "Department of Computer Science & Engineering\nJaypee Institute of Information Technology\nNoida, Uttar Pradesh, India"
    },
    {
        "name": "Abhinav Singh",
        "affiliation": "Department of Computer Science & Engineering\nJaypee Institute of Information Technology\nNoida, Uttar Pradesh, India"
    },
    {
        "name": "Shivam Chaudhary",
        "affiliation": "Department of Computer Science & Engineering\nJaypee Institute of Information Technology\nNoida, Uttar Pradesh, India"
    }
]

ABSTRACT = (
    "Retrieval-Augmented Generation (RAG) combines dense semantic retrieval with autoregressive "
    "generation to overcome the static parameter limits of foundation language models. However, "
    "standard RAG deployments operate under an unverified premise: that external retrievers will "
    "invariably surface passages possessing both necessary and sufficient factual premises to resolve "
    "an inquiry. When confronted with irrelevant, contradictory, or adversarially unanswerable contexts, "
    "unconditional autoregressive decoding produces extrinsic hallucinations—confabulating plausible "
    "yet ungrounded narratives. Existing post-generation verification methods incur prohibitive latency "
    "and token waste by repeatedly executing decoding passes over ungrounded contexts. To resolve this "
    "paradox, we propose ASCP-RAG (Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented "
    "Generation), a framework formulating context sufficiency estimation as a calibrated selective "
    "classification problem executed strictly before generator invocation. ASCP-RAG captures retrieval "
    "quality through an 8-dimensional multi-signal feature space extracted in microsecond runtime directly "
    "from hybrid dense-sparse retrieval outputs. A three-stage cascaded sufficiency gate evaluates "
    "candidate contexts: Stage 1 resolves unambiguous queries instantaneously (<0.05 ms); Stage 2 performs "
    "aligned cross-encoder verification for borderline cases; and Stage 3 executes an iterative progressive "
    "retrieval loop deploying Entity-focused, Gap-filling, and Synonym-expansion query reformulations. "
    "Surviving passages undergo sentence-level compression under strict 512-token budgeting. Evaluated on "
    "all 11,873 queries of SQuAD 2.0, ASCP-RAG achieves 54.75% Exact Match and 58.11% F1 score, reducing the "
    "hallucination rate to 35.61% (a 32.2% relative reduction versus Naive RAG), securing 98.1% selective "
    "accuracy, near-perfect probability calibration (ECE = 0.0094), and delivering a 49.2% latency speedup "
    "(934 ms) with a 51.6% token reduction."
)

INDEX_TERMS = (
    "Retrieval-Augmented Generation, Hallucination Mitigation, Sufficiency Estimation, Cascaded Gating, "
    "Progressive Retrieval, Selective Classification, Probability Calibration, Platt Scaling, "
    "Context Compression, Natural Language Processing."
)

SECTION_I_TEXT = [
    (
        "I. INTRODUCTION",
        [
            "The integration of parametric deep learning architectures with non-parametric external knowledge bases—commonly "
            "formalised as Retrieval-Augmented Generation (RAG) [22]—has fundamentally reshaped contemporary Natural Language "
            "Processing (NLP). Large Language Models (LLMs) trained on trillions of web tokens exhibit remarkable generative "
            "fluency and broad reasoning competence; nevertheless, their internalised knowledge remains statically frozen at the "
            "conclusion of pre-training, vulnerable to temporal obsolescence, and frequently prone to confabulation when tasked with "
            "niche, specialized, or rapidly evolving facts [28], [29]. By dynamically conditioning generative decoders on passages "
            "retrieved from authoritative external corpora, RAG provides an extensible mechanism to maintain factual alignment, "
            "furnish verifiable citations, and circumvent the immense computational expense of continuous parameter re-training [23], [24], [30].",

            "Notwithstanding these foundational advantages, the operational reliability of contemporary RAG systems in mission-critical "
            "environments (e.g., clinical decision support, statutory legal compliance, and automated financial intelligence) is severely "
            "compromised by the hallucination problem [28], [32]. Empirical investigations demonstrate that standard RAG implementations "
            "operate under a brittle implicit assumption: that the external retriever will invariably supply candidate passages containing "
            "both necessary and sufficient factual premises to resolve the user's inquiry [2], [3]. In practice, this assumption fails "
            "catastrophically across open-domain settings. Information retrieval pipelines routinely encounter ambiguous prompts, out-of-domain "
            "queries, vocabulary mismatch, and adversarial unanswerable questions [13]. When confronted with retrieved context that is partial, "
            "internally contradictory, or entirely devoid of the required factual ground, modern autoregressive language models do not "
            "gracefully decline to answer; instead, driven by standard sequence-level probability maximization, they confabulate plausible, "
            "syntactically fluent, yet factually fabricated narratives [12], [29]. This pathology, known as retrieval-induced extrinsic "
            "hallucination, represents the primary bottleneck preventing autonomous enterprise adoption.",

            "To counteract this vulnerability, recent scholarship has introduced various verification and self-correction paradigms. "
            "Prominent among these are post-generation critique frameworks, exemplified by Self-RAG [8], Corrective RAG (CRAG) [10], "
            "and Forward-Looking Active REtrieval (FLARE) [9]. In Self-RAG [8], the generator is fine-tuned to emit specialized reflection "
            "tokens that evaluate passage relevance and factual support after generating an initial draft. CRAG [10] initiates post-hoc "
            "corrective retrieval operations when a secondary evaluator detects low confidence in the retrieved passages. While conceptually "
            "elegant, these post-generation methodologies suffer from severe architectural inefficiencies. Permitting an LLM to execute an entire "
            "autoregressive decoding pass over an ungrounded context—only to subsequently discard, rewrite, or critique the generated draft "
            "upon failing a post-hoc verification test—incurs prohibitive computational waste. In latency-sensitive commercial deployments, "
            "repeatedly invoking multi-billion parameter foundation models for speculative generation inflates API expenditure and elevates "
            "response latencies to unacceptable thresholds (often exceeding 2.5–9.0 seconds per query) [6], [8].",

            "This structural dilemma highlights a critical, unaddressed research gap: the absence of a computationally lightweight, "
            "pre-generation context sufficiency estimation mechanism paired with mathematically calibrated selective abstention. "
            "In high-stakes question-answering, knowing when not to generate is just as critical as generating accurately [13], [19]. "
            "If an intelligent pipeline can reliably quantify the factual adequacy of the retrieved candidate documents prior to generator "
            "invocation using inexpensive retrieval-side signals, it can make an optimal decision: either immediately answer with high confidence, "
            "iteratively refine the search through targeted query reformulation, or safely abstain from generating text. Such pre-generation "
            "gating preserves the factual integrity of the system while bypassing redundant decoding passes and cutting token expenditures.",

            "To realize this vision, we propose ASCP-RAG (Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation). "
            "ASCP-RAG treats sufficiency evaluation not as an uncalibrated heuristic or an expensive generative task, but as a formal "
            "selective classification problem governed by rigorous probability calibration [18], [19]. We design a multi-tiered architecture "
            "that progressively expends computational resources only when required by query ambiguity. Specifically, ASCP-RAG captures retrieval "
            "quality through an 8-dimensional feature space extracted in microsecond runtime directly from dual-modality dense and sparse retrieval "
            "engines. A three-stage cascaded gate triages incoming queries: easy and confident instances are resolved instantaneously at Stage 1; "
            "ambiguous instances undergo targeted cross-encoder verification at Stage 2; and deficient instances enter an active, multi-turn "
            "progressive retrieval loop at Stage 3 that reformulates the query to recover missing evidence. Finally, surviving contexts undergo "
            "sentence-level compression under strict token budgeting before reaching the generative backbone.",

            "This research is guided by four fundamental research questions (RQs):",
            "• RQ1 (Sufficiency Signal Efficacy): Can lightweight, statistical and lexical features derived exclusively from the retrieval stage reliably predict context sufficiency without executing autoregressive LLM decoding passes?",
            "• RQ2 (Cascaded Gating Dynamics): How does a tri-stage cascaded gating architecture—escalating from statistical linear models to cross-encoders and progressive reformulation—impact the trade-off between decision accuracy, latency, and computational overhead?",
            "• RQ3 (Hallucination Suppression & Selective Risk): To what degree does calibrated pre-generation abstention reduce empirical hallucination rates on challenging benchmarks containing both answerable and adversarial unanswerable queries (e.g., SQuAD 2.0)?",
            "• RQ4 (Token Economics & Latency Optimization): Can progressive retrieval coupled with sentence-level context compression achieve superior task accuracy while significantly lowering total token consumption and operational inference latency?",

            "Our primary contributions are summarized as follows:",
            "1. Formalization of Pre-Generation Sufficiency Gating: We formulate context sufficiency estimation in RAG as a calibrated selective classification problem, moving beyond post-hoc critique to intercept inadequate contexts before generative decoding occurs.",
            "2. Lightweight 8-Dimensional Feature Representation: We design and validate an 8-dimensional retrieval-side feature space spanning dense semantic similarities, lexical token coverage, named entity overlap, intra-document coherence, rank correlation, and retrieval entropy, enabling microsecond-tier sufficiency classification.",
            "3. Tri-Stage Cascaded Sufficiency Architecture: We introduce a hierarchical decision pipeline comprising a fast statistical gate (Stage 1), an aligned cross-encoder verification tier (Stage 2), and an iterative progressive retrieval loop (Stage 3) featuring three targeted query rewriting strategies (Entity-focused, Gap-filling, and Synonym-expansion).",
            "4. Comprehensive Empirical Validation on 11,873 Queries: We conduct an exhaustive evaluation across the entire SQuAD 2.0 benchmark. ASCP-RAG demonstrates state-of-the-art performance, achieving 54.75% Exact Match and 58.11% F1 score, reducing the hallucination rate to 35.61% (a 32.2% relative reduction vs. Naive RAG), securing 98.1% selective accuracy, achieving near-perfect probability calibration (ECE = 0.0094), and delivering a 49.2% latency speedup and a 51.6% token reduction.",

            "The remainder of this manuscript is organized as follows: Section II formalizes the mathematical background and problem setting. "
            "Section III reviews related work and presents a comparative taxonomy. Section IV details the research gaps and contributions. "
            "Section V describes the proposed ASCP-RAG methodology, while Section VI illustrates the detailed system architecture. "
            "Section VII formalizes cascaded sufficiency gating, and Section VIII provides procedural algorithms. Section IX and X describe the "
            "experimental setup and dataset. Section XI defines evaluation metrics. Section XII presents comprehensive benchmark results. "
            "Section XIII reports extensive ablation studies. Section XIV details cascade stage dynamics and calibration. "
            "Section XV analyzes latency and token economics. Section XVI presents qualitative case studies, and Section XVII investigates "
            "hyperparameter sensitivity. Finally, Section XVIII discusses broader implications, Section XIX outlines limitations and future work, "
            "and Section XX concludes the manuscript."
        ]
    )
]

SECTION_II_TEXT = [
    (
        "II. THEORETICAL BACKGROUND AND PROBLEM FORMULATION",
        [
            "In this section, we establish the mathematical foundations of Retrieval-Augmented Generation, provide a rigorous taxonomy of "
            "hallucination modes, formalize the concept of context sufficiency, and cast pre-generation abstention within the statistical framework "
            "of selective classification [19].",

            "A. Mathematical Formulation of Standard RAG",
            "Consider an information retrieval corpus consisting of M discrete textual documents or passages, denoted by D = {d_1, d_2, ..., d_M}. "
            "Given an input user query q in language domain Q, a standard RAG system executes two sequentially coupled stages: retrieval and generation. "
            "The retrieval module employs a parameterized retriever R_theta to map the pair (q, D) into a ranked subset of top-k candidate passages, "
            "denoted as C_t = {d_(1), d_(2), ..., d_(k)} subset D, where k << M. In standard probabilistic formulation [22], [23], the probability of "
            "generating a sequence of target tokens y = (y_1, y_2, ..., y_L) conditioned on query q is marginalized over the retrieved candidate set:",

            r"EQUATION: P(y \mid q) = \sum_{d \in \mathcal{C}_t} P(y \mid q, d) \cdot P(d \mid q) (1)",

            "In modern practice, the top-k documents are concatenated into a contiguous context string 𝒞_t = [d_(1) ; d_(2) ; ... ; d_(k)], and the "
            "generative LLM G_ϕ autoregressively decodes the response sequence according to:",

            r"EQUATION: P(y \mid q, \mathcal{C}_t) = \prod_{l=1}^{L} P(y_l \mid y_{<l}, q, \mathcal{C}_t) (2)",

            "Equation (2) reveals the core vulnerability of standard RAG: the conditioning context 𝒞_t is treated as an unconditional truth prior. "
            "If 𝒞_t lacks the semantic ground required to resolve q, the generator's objective function forces it to sample tokens from its internal "
            "parametric distribution, maximizing language fluency over factual verifiability.",

            "B. Taxonomy of Hallucinations in Generative QA",
            "Following established taxonomies in natural language generation [28], [29], hallucinations produced by language models are categorized "
            "into intrinsic and extrinsic variants:",

            "1. Intrinsic Hallucinations: Occur when the generated text y directly contradicts factual premises explicitly stated in the conditioning "
            "context 𝒞_t. Intrinsic errors typically arise from attention dispersion over long contexts, cross-attention failure, or strong parametric "
            "memory priors that override contradicting retrieved evidence [33].",

            "2. Extrinsic Hallucinations: Occur when the generated text y introduces factual claims that can neither be verified nor refuted by the "
            "conditioning context 𝒞_t. In open-domain RAG, extrinsic hallucination is the predominant failure mode. When an external search engine "
            "retrieves passages that are topically adjacent but factually non-probative regarding q, the LLM attempts to 'helpfully' complete the "
            "response, confabulating entities, dates, and causal relationships [28], [32].",

            "3. Unanswerability Confabulation: A specialized and highly dangerous class of extrinsic hallucination occurring when the query q is "
            "strictly unanswerable given the underlying corpus 𝒟 (as formalized in SQuAD 2.0 [13]). In standard RAG, the system lacks an explicit "
            "abstention mechanism and invariably outputs an ungrounded candidate answer, achieving a 0.0% accuracy on that query while actively "
            "misinforming the user.",

            "C. Context Sufficiency Condition",
            "To formally prevent extrinsic hallucination and unanswerability confabulation, we define the binary context sufficiency condition. "
            "Let y* denote the set of factually true answer spans for query q with respect to an ideal oracle. We define an indicator variable "
            "𝒮(𝒞_t | q) ∈ {0, 1} representing whether the retrieved context 𝒞_t contains sufficient information to support y*:",

            r"EQUATION: \mathcal{S}(\mathcal{C}_t \mid q) = \begin{cases} 1, & \text{if } \exists y^* : \mathrm{Entails}(\mathcal{C}_t, y^* \mid q) \\ 0, & \text{otherwise} \end{cases} (3)",

            "Here, Entails(𝒞_t, y* | q) denotes a semantic entailment relation indicating that an ideal rational agent can deduce y* strictly "
            "from the factual premises in 𝒞_t without relying on unverifiable external assumptions. The fundamental objective of ASCP-RAG is to "
            "estimate 𝒮(𝒞_t | q) accurately before invoking G_ϕ, thereby allowing the system to selectively abstain whenever 𝒮(𝒞_t | q) = 0.",

            "D. Selective Classification Framework and Risk-Coverage Bounds",
            "We cast pre-generation gating within the statistical framework of selective classification formalized by Geifman and El-Yaniv [19]. "
            "A selective question-answering system is defined as a pair (f, g), where f(q, 𝒞_t) is a prediction function that outputs an answer span "
            "ŷ, and g(q, 𝒞_t) ∈ {0, 1} is a binary selection (gating) function determining whether to output the answer or abstain:",

            r"EQUATION: (f, g)(q, \mathcal{C}_t) = \begin{cases} f(q, \mathcal{C}_t), & \text{if } g(q, \mathcal{C}_t) = 1 \\ [\mathrm{ABSTAIN}], & \text{if } g(q, \mathcal{C}_t) = 0 \end{cases} (4)",

            "The performance of a selective QA system is characterized by two mutually competing metrics: Coverage and Selective Risk. Given an "
            "empirical data distribution 𝒫(Q, Y, C), the Coverage ϕ(g) represents the proportion of instances on which the system elects to answer:",

            r"EQUATION: \phi(g) = \mathbb{E}_{(q, y, \mathcal{C}) \sim \mathcal{P}} [ g(q, \mathcal{C}) ] (5)",

            "Let ℓ(f(q, C), y) ∈ [0, 1] denote a task loss function (e.g., 1 - F1 score or 1 - ExactMatch). The Selective Risk ℛ(f, g) is the expected "
            "loss evaluated strictly over the accepted (non-abstained) subset:",

            r"EQUATION: \mathcal{R}(f, g) = \frac{\mathbb{E}_{(q, y, \mathcal{C})} [ \ell(f(q, \mathcal{C}), y) \cdot g(q, \mathcal{C}) ]}{\phi(g)} (6)",

            "Under this theoretical framing, the primary objective of ASCP-RAG is to minimize selective risk ℛ(f, g) for any desired operating coverage "
            "target ϕ*, or equivalently, to maximize coverage subject to a maximum acceptable risk budget ε:",

            r"EQUATION: \min_g \mathcal{R}(f, g) \quad \text{subject to} \quad \phi(g) \ge \phi^* (7)",

            "To solve (7) effectively without incurring heavy neural overhead, the gating function g must evaluate a well-calibrated confidence "
            "score κ(q, 𝒞_t) ∈ [0, 1] such that κ(q, 𝒞_t) ≈ P(𝒮(𝒞_t | q) = 1 | q, 𝒞_t). The decision policy is then defined as "
            "g(q, 𝒞_t) = 1[κ(q, 𝒞_t) ≥ τ], where τ is an analytically calibrated decision threshold."
        ]
    )
]

SECTION_III_TEXT = [
    (
        "III. RELATED WORK AND SYSTEMATIC LITERATURE REVIEW",
        [
            "The literature on trustworthy Retrieval-Augmented Generation spans multiple interconnected domains: dense vector retrieval, "
            "adaptive gating, reflection-based generation, context compression, and selective prediction. In this section, we conduct a systematic "
            "critical review of foundational and state-of-the-art contributions, positioning ASCP-RAG against existing paradigms.",

            "A. Retrieval-Augmented Generation Paradigms",
            "The foundational formulations of RAG were introduced by Lewis et al. [22] and Guu et al. (REALM) [23], who established end-to-end "
            "differentiable architectures combining neural dual-encoder passage retrievers (such as DPR [39]) with sequence-to-sequence generators. "
            "Subsequent work scaled this paradigm to massive non-parametric stores: Borgeaud et al. (RETRO) [24] demonstrated that language models "
            "retrieving from trillion-token corpora could match the perplexity of significantly larger dense models. Surveys by Gao et al. [30] "
            "and Tonmoy et al. [34] synthesize the evolution of RAG across three architectural generations: Naive RAG (direct retrieve-then-read "
            "pipelines), Advanced RAG (incorporating pre-retrieval query rewriting and post-retrieval re-ranking), and Modular RAG (decoupled routing "
            "and tool-augmented workflows). Despite these structural advancements, the majority of standard RAG deployments remain unconditional: "
            "they blindly pass all retrieved passages to the generator, irrespective of whether the retrieved information is relevant, contradictory, "
            "or insufficient [30], [31].",

            "B. Sufficiency Estimation and Adaptive Retrieval Gating",
            "Recognizing that external retrieval is not uniformly beneficial, recent investigations have explored when external knowledge should be "
            "sought. Kumar et al. [3] analyzed the trade-off between parametric and non-parametric memory, demonstrating that forcing retrieval for "
            "queries already mastered by internal weights degrades generation quality. Yao et al. (SeaKR) [1] introduced self-aware knowledge retrieval, "
            "employing internal LLM uncertainty to decide whether to query external databases. Zheng et al. (SARAG) [2] proposed sufficiency-aware "
            "evaluation using post-retrieval cross-encoders to gauge factual grounding. However, SARAG relies on high-latency neural scoring on all "
            "queries and lacks progressive context recovery. In parallel, Fan et al. (MiniRAG) [6] proposed lightweight retrieval for small language "
            "models, highlighting the need for efficient gating on resource-constrained hardware. ASCP-RAG bridges these limitations by deploying "
            "an 8-dimensional statistical gate executing in microsecond runtime, reserving cross-encoders strictly for borderline cases.",

            "C. Progressive Retrieval and Dynamic Knowledge Refinement",
            "Rather than treating retrieval as a one-shot operation, progressive and iterative retrieval paradigms continuously adjust the knowledge "
            "pool. Jiang et al. (FLARE) [9] proposed active retrieval during generation, triggering new searches whenever next-token prediction confidence "
            "drops below a threshold. Yan et al. (CRAG) [10] designed corrective retrieval, utilizing a lightweight evaluator to trigger web searches "
            "when retrieved passages score poorly. Chen et al. (SARA) [4] formulated selective adaptive retrieval with progressive expansion. While "
            "effective, FLARE requires continuous monitoring of token log-probabilities during autoregressive decoding, causing severe inference "
            "delays. ASCP-RAG differentiates itself by confining the progressive loop strictly to pre-generation search refinement across three targeted "
            "reformulation strategies: Entity-focused, Gap-filling, and Synonym-expansion.",

            "D. Context Compression and Information Density Optimization",
            "Feeding uncompressed top-k documents directly into LLM prompts introduces significant noise and distracts model attention, a phenomenon "
            "documented as the 'lost-in-the-middle' effect [33]. Context compression methods address this by filtering irrelevant tokens before "
            "prompting. Jiang et al. (LLMLingua) [36] introduced small-model perplexity filtering to drop non-essential tokens. Xu et al. [35] explored "
            "auto-encoding summarization for context compression, while Zhang et al. (SAC-RAG) [5] introduced sufficiency-aware compression. "
            "In ASCP-RAG, we implement sentence-level relevance scoring balancing Jaccard similarity and query term coverage, combined with "
            "cosine deduplication, enforcing a strict 512-token budget that eliminates peripheral noise while preserving factual core evidence.",

            "E. Scaled Retrieval Indexing and Graph-Based Architectures",
            "At the retriever tier, modern dense retrieval relies heavily on Siamese bi-encoders like Sentence-BERT (Reimers and Gurevych [14]) "
            "and DPR [39], coupled with billion-scale vector indexes powered by FAISS (Johnson et al. [15]). Recent innovations explore graph-structured "
            "knowledge representation: Guo et al. (LightRAG) [7] proposed dual-level graph indexing for fast entity-relation retrieval, while Edge et al. "
            "(Graph RAG) [11] demonstrated query-focused summarization over hierarchical community graphs. In ASCP-RAG, we combine high-speed "
            "FAISS IndexFlatIP dense vector search with BM25Okapi lexical matching [16], fused via Reciprocal Rank Fusion [17], ensuring both deep "
            "semantic recall and exact keyword precision.",

            "TABLE I:",

            "Table I presents a systematic comparative taxonomy contrasting ASCP-RAG with nine representative RAG frameworks across timing of "
            "gating, sufficiency signals, progressive loops, abstention policies, token budgets, and computational overhead. As shown, ASCP-RAG is "
            "the only architecture combining lightweight pre-generation gating, calibrated abstention, an active progressive retrieval loop, and "
            "strict context compression, achieving a 49.2% latency speedup over standard Naive RAG."
        ]
    )
]

SECTION_IV_TEXT = [
    (
        "IV. RESEARCH GAPS AND SYSTEM CONTRIBUTIONS",
        [
            "Despite extensive research across the RAG landscape, our systematic literature analysis reveals four persistent technical bottlenecks "
            "that hinder dependable, cost-effective deployment:",

            "1. Research Gap 1: Inefficiency of Post-Generation Verification Loops. Prevailing approaches (Self-RAG, CRAG, FLARE) assess context "
            "viability only after the generative model has decoded text. This generates severe computational waste: discarding generated text "
            "upon failing verification wastes GPU cycles and inflates latency. There is an urgent need for pre-generation gating that intercepts "
            "insufficient contexts before generation starts.",

            "2. Research Gap 2: Fragility of Single-Dimensional Sufficiency Signals. Prior attempts at pre-generation gating rely almost exclusively "
            "on a single scalar threshold (e.g., maximum dense cosine similarity). Dense similarity alone is fundamentally inadequate: a passage "
            "can exhibit high embedding similarity due to shared topic while missing the specific entity, date, or causal relation needed to answer "
            "the query. A robust sufficiency gate must evaluate multi-dimensional signals—lexical coverage, entity overlap, rank agreement, "
            "and score dispersion.",

            "3. Research Gap 3: Rigid Binary Abstention vs. Progressive Knowledge Recovery. Standard selective classification frameworks treat "
            "abstention as a static binary decision: either the initial context is accepted or the query is permanently aborted. This causes "
            "excessive false abstentions on recoverable queries where slight query reformulation or expanded retrieval would surface the required "
            "facts. A modern architecture must feature a dynamic progressive retrieval loop that actively attempts context recovery before safe abstention.",

            "4. Research Gap 4: Context Redundancy and Token Bloat. Retrieving top-k passages without strict deduplication introduces redundant "
            "sentences, peripheral noise, and excessive token overhead, distracting generator attention. Robust RAG requires information-dense "
            "compression that preserves high factual coverage within strict token constraints.",

            "ASCP-RAG directly overcomes these gaps through four architectural contributions:",
            "• Contribution 1 (Pre-Generation Sufficiency Formulation): We formalize context sufficiency estimation as a calibrated selective classification task executed strictly before generator invocation, eliminating redundant generation cycles on unanswerable inputs.",
            "• Contribution 2 (8-Dimensional Multi-Signal Feature Space): We propose an ultra-fast feature extractor computing 8 orthogonal retrieval signals spanning semantic similarity, lexical coverage, entity agreement, intra-passage consistency, rank agreement, and retrieval entropy in microsecond time.",
            "• Contribution 3 (Tri-Stage Cascaded Gating with Progressive Query Rewriting): We introduce a hierarchical three-tier decision engine that resolves 36.6% of queries at Stage 1 (<1 ms), escalates ambiguous instances to Stage 2 cross-encoder verification, and routes deficient instances to an active 3-turn progressive rewriting loop (Entity-focused, Gap-filling, Synonym-expansion), achieving optimal latency-accuracy Pareto trade-offs.",
            "• Contribution 4 (Calibrated Selective Reliability & Token Economics): Through empirical validation on 11,873 SQuAD 2.0 queries, we demonstrate state-of-the-art hallucination suppression (35.61%), near-optimal calibration (ECE = 0.0094), a 49.2% latency speedup, and a 51.6% token reduction."
        ]
    )
]

print("Loaded manuscript_content Part 1 successfully.")
