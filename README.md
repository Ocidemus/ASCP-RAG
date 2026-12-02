# ASCP-RAG: Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation

<div align="center">

[![Python Version](https://img.shields.io/badge/Python-3.10%20%7C%203.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.3%2B-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![HuggingFace](https://img.shields.io/badge/Sentence--Transformers-3.0%2B-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)](https://huggingface.co/)
[![FAISS](https://img.shields.io/badge/FAISS-Dense%20Search-0467DF?style=for-the-badge)](https://github.com/facebookresearch/faiss)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM%20(Qwen2.5--3B)-000000?style=for-the-badge&logo=ollama&logoColor=white)](https://ollama.ai/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Interactive%20Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

**A Tri-Stage Decoupled Gating Architecture for Hallucination Suppression and Latency-Optimal Retrieval in High-Stakes Information Systems**

[Overview](#-overview) •
[Benchmark Results](#-benchmark-results) •
[Architecture](#️-system-architecture) •
[Methodology](#-methodology--mathematical-formulation) •
[Quickstart](#-quickstart--installation) •
[Dashboard](#-interactive-research-dashboard) •
[Configuration](#️-configuration-reference) •
[Citation](#-citation)

</div>

---

## 📌 Overview

Conventional **Retrieval-Augmented Generation (RAG)** pipelines operate under a fragile assumption: *top-k retrieved documents are unconditionally relevant and sufficient to answer the prompt*. When a query is unanswerable, adversarial, or yields topically related distractors, unconditional generation causes Large Language Models (LLMs) to hallucinate fluent but factually ungrounded claims with alarming frequency (surpassing **52%** in naive pipelines).

Existing mitigation frameworks (e.g., *Self-RAG*, *SURE-RAG*, *CRAG*) employ **post-generation verification**, generating full draft answers and critiquing them post-hoc. This introduces fatal real-world limitations:
- ❌ **Prohibitive Latency:** Generating drafts followed by multi-token self-reflection takes **>2,400 ms** per query.
- ❌ **White-Box Coupling:** Requires token-level logits or reflection-token fine-tuning, breaking compatibility with quantized, local, or black-box LLMs.
- ❌ **Token Waste:** Unconditionally feeds 600–1,200 context words into the generator even for ungrounded queries.

### 💡 The ASCP-RAG Solution

**ASCP-RAG (Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation)** resolves these challenges by decoupling sufficiency verification from generation through an ultra-fast, pre-generation gating engine:

1. **Hybrid Dense–Sparse Indexing:** FAISS `IndexFlatIP` over 384-dimensional `all-MiniLM-L6-v2` embeddings fused with `BM25Okapi` inverted indexing via Reciprocal Rank Fusion (RRF, $k=60$).
2. **8-Dimensional Sufficiency Manifold:** Vectorized extraction of semantic similarity, margin gaps, lexical coverage, entity overlap, document consistency, Shannon entropy, and dense-sparse agreement in **<0.2 ms**.
3. **Platt-Calibrated Statistical Gating:** Sigmoid-calibrated Logistic Regression achieving near-perfect probability alignment (**ECE = 0.0094**, Brier score = 0.2349).
4. **Tri-Stage Cascaded Routing:** Resolves 36.6% of queries in **<0.05 ms** (Stage 1), cascades marginal queries to a dense-score fusion tier (Stage 2), and executes progressive multi-turn query reformulation ($T_{\max}=3$) for ambiguous prompts (Stage 3).
5. **Guarded Local Generation:** Feeds compressed sentence-level contexts into a locally hosted `qwen2.5:3b` model (Ollama) verified by a 30% lexical token-overlap hallucination guard.

> [!IMPORTANT]
> Evaluated across all **11,873 development queries** of **SQuAD 2.0** (5,928 answerable and 5,945 adversarially unanswerable questions), ASCP-RAG slashes the hallucination rate from **52.51% down to 35.61%** (a **32.2% relative reduction**), cuts context token overhead by **51.6%**, and retains an average gating latency of just **33.45 ms**.

---

## ⚡ Benchmark Results

Comprehensive evaluation on the complete **SQuAD 2.0 development benchmark** ($N = 11,873$ queries across 1,204 unique Wikipedia passages):

| System Architecture | Exact Match (EM) | F1 Score | Selective EM | Selective F1 | Coverage | Hallucination Rate | Context Words | Gate Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Naive RAG** *(Lewis et al.)* | 49.25% | 53.97% | 49.25% | 53.97% | 100.0% | 52.51% | 646.6 | 0.051 ms |
| **Threshold RAG** *($\tau=0.45$)* | 52.43% | 56.59% | 48.74% | 53.96% | 79.6% | 48.36% | 511.8 | 0.031 ms |
| **Self-RAG-Style** *(Asai et al.)* | 48.80% | 53.29% | 37.10% | 44.04% | 64.7% | 42.25% | 418.0 | 2,420 ms |
| **SURE-RAG-Style** *(Qiu et al.)* | 48.78% | 53.27% | 37.09% | 44.03% | 64.7% | 42.26% | 418.1 | 2,560 ms |
| **ASCP-RAG (Ours)** | **54.75%** ⭐ | **58.11%** ⭐ | **42.41%** | **49.28%** | 48.9% | **35.61%** 🛡️ | **312.7** ⚡ | **33.45 ms** 🚀 |

*\*Best results highlighted in bold. Selective EM = $\text{EM} \times \text{Coverage}$. Hallucination Rate measured strictly on unanswerable/adversarial queries.*

### 🔍 Key Metrics Summary

- 🎯 **Answer Accuracy:** **+5.50 pp EM** and **+4.14 pp F1** over standard Naive RAG.
- 🛡️ **Hallucination Mitigation:** **32.19% relative drop** in hallucinations on ungrounded questions (1,091 false positive answers suppressed).
- 📉 **Token Economics:** Mean context words slashed from **646.6 to 312.7** (-51.64%), preventing distraction and saving prompt token budget.
- ⚡ **Real-Time Latency:** Mean decision gating latency of **33.45 ms** (vs. 2,420 ms for Self-RAG and 2,560 ms for SURE-RAG).

---

## 🏗️ System Architecture

ASCP-RAG organizes the inference pipeline into four decoupled, asynchronous swimlanes:

```mermaid
flowchart TD
    classDef input fill:#E3F2FD,stroke:#1565C0,stroke-width:2px;
    classDef retrieve fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px;
    classDef gate fill:#FFF3E0,stroke:#EF6C00,stroke-width:2px;
    classDef gen fill:#F3E5F5,stroke:#7B1FA2,stroke-width:2px;
    classDef out fill:#ECEFF1,stroke:#455A64,stroke-width:2px;

    Q([User Query: q]):::input --> S1_DENSE[Dense Retrieval: all-MiniLM-L6-v2 + FAISS]:::retrieve
    Q --> S1_SPARSE[Sparse Retrieval: BM25Okapi inverted index]:::retrieve

    S1_DENSE --> RRF[Reciprocal Rank Fusion k=60]:::retrieve
    S1_SPARSE --> RRF

    RRF --> CAND[Candidate Passages: C_0]:::retrieve
    CAND --> FEAT[8-D Vectorized Feature Extractor]:::gate
    FEAT --> PLATT[Platt-Calibrated Logistic Classifier]:::gate

    PLATT -->|Prob P_1 >= 0.60| FAST_ACC[Stage 1: Fast Accept]:::gate
    PLATT -->|Prob P_1 < 0.35| FAST_ABS[Stage 1: Fast Abstain]:::out
    PLATT -->|0.35 <= P_1 < 0.60| S2_GATE[Stage 2: Dense-Score Fusion Prior]:::gate

    S2_GATE -->|Score S_2 >= 0.48| STAGE2_ACC[Stage 2: Verified Accept]:::gate
    S2_GATE -->|Score S_2 < 0.48| S3_LOOP[Stage 3: Progressive Multi-Turn Loop T_max=3]:::gate

    S3_LOOP -->|Reformulate & Expand k_t| S3_CHECK{Confidence >= 0.60?}:::gate
    S3_CHECK -->|Yes| STAGE3_ACC[Stage 3: Progressive Recovery]:::gate
    S3_CHECK -->|No / Exhausted| S3_ABS[Safe Abstention: Return No-Answer]:::out

    FAST_ACC --> COMP[Sentence Compression: Cross-Scoring Cosine]:::gen
    STAGE2_ACC --> COMP
    STAGE3_ACC --> COMP

    COMP --> LLM[Local Ollama: Qwen2.5-3B]:::gen
    LLM --> GUARD{Hallucination Guard: Overlap >= 30%?}:::gen
    GUARD -->|Pass| FINAL_ANS([Final Grounded Answer]):::out
    GUARD -->|Fail| FINAL_REJ([Abstain / Extractive Fallback]):::out
```

### Tri-Stage Cascaded Routing Dynamics

```
Total Queries (N = 11,873)
  ├── Stage 1 (Fast Statistical Gate): 4,341 queries (36.56%)  --> Latency < 0.05 ms
  ├── Stage 2 (Dense Fusion Prior):    4,250 queries (35.80%)  --> Latency < 1.20 ms
  └── Stage 3 (Progressive Loop):       3,282 queries (27.64%)  --> Latency ~ 118.5 ms
                                       Weighted Average Latency: 33.45 ms
```

---

## 🔬 Methodology & Mathematical Formulation

### 1. Hybrid Reciprocal Rank Fusion (RRF)
Fuses rank positions $r_{\text{dense}}(d)$ from FAISS `IndexFlatIP` and $r_{\text{sparse}}(d)$ from `BM25Okapi` with smoothing constant $k_{\text{rrf}} = 60$:
$$\text{RRF}(d) = \sum_{m \in \{\text{dense}, \text{sparse}\}} \frac{1}{k_{\text{rrf}} + r_m(d)} = \frac{1}{60 + r_{\text{dense}}(d)} + \frac{1}{60 + r_{\text{sparse}}(d)}$$

### 2. 8-Dimensional Sufficiency Feature Space
Extracted in **<0.20 ms** via vectorized NumPy operations:

| Feature | Notation | Mathematical Formulation | Description & Intuition |
| :--- | :---: | :--- | :--- |
| **Max Similarity** | $f_1$ | $\max_{i} \cos(e_q, e_{d_i})$ | Peak semantic similarity between query and single best passage |
| **Mean Similarity** | $f_2$ | $\frac{1}{K} \sum_{i=1}^K \cos(e_q, e_{d_i})$ | Overall semantic density across top-$K$ candidate set |
| **Similarity Gap** | $f_3$ | $s_1 - s_2$ | Difference between 1st and 2nd passage; detects ambiguity |
| **Term Coverage** | $f_4$ | $\frac{\|T_q \cap \bigcup T_{d_i}\|}{\|T_q\|}$ | Fraction of non-stopword query tokens found in retrieved text |
| **Entity Overlap** | $f_5$ | $\frac{\|E_q \cap \bigcup E_{d_i}\|}{\max(\|E_q\|, 1)}$ | Overlap of named entities, numbers, and dates (vital for SQuAD 2.0) |
| **Doc Consistency**| $f_6$ | $\frac{2}{K(K-1)} \sum_{i < j} \cos(e_{d_i}, e_{d_j})$ | Inter-document semantic agreement among candidate passages |
| **Retrieval Entropy**| $f_7$ | $-\frac{1}{\ln K} \sum_{i=1}^K p_i \ln p_i$ | Normalized Shannon entropy of softmax-scaled dense scores ($T=0.10$) |
| **Rank Agreement** | $f_8$ | $\frac{\rho_{\text{Spearman}}(s^{\text{dense}}, s^{\text{sparse}}) + 1}{2}$ | Rescaled Spearman correlation $[0, 1]$ between dense & BM25 ranks |

### 3. Platt Probability Calibration
Uncalibrated classifiers exhibit severe probability distortion. We apply 3-fold Platt scaling via `CalibratedClassifierCV`:
$$P(y=1 \mid f) = \sigma(A \cdot z + B) = \frac{1}{1 + \exp(A \cdot z + B)}$$
- **Expected Calibration Error (ECE):** **0.0094** (near-perfect theoretical calibration)
- **Brier Score:** **0.2349**

### 4. Stage 2 Composite Score
Marginal queries unresolved by Stage 1 are scored by fusing the calibrated probability prior with the top-2 dense semantic score:
$$S_2(q, C_0) = \alpha \cdot P_1 + (1 - \alpha) \cdot s_{\text{top2}}, \quad \text{where } \alpha = 0.60, \; \tau_{\text{mid}} = 0.48$$

### 5. Sentence-Level Compression & Hallucination Guard
Retrieved documents are segmented into sentences and ranked via cosine cross-similarity against query embedding $e_q$. Only top-3 sentences form compressed context $C_{\text{comp}}$. Generated answers $y_{\text{raw}}$ must satisfy:
$$\text{Overlap}(y_{\text{raw}}, C_{\text{comp}}) = \frac{|\text{Tokens}(y_{\text{raw}}) \cap \text{Tokens}(C_{\text{comp}})|}{|\text{Tokens}(y_{\text{raw}})|} \ge 0.30$$
If overlap $< 0.30$, the generation is flagged as an extrinsic hallucination and converted to safe abstention.

---

## 📂 Repository Structure

```
ascp_rag_final/
├── config.py                 # Central hyperparameter configuration
├── main.py                   # 11-step end-to-end evaluation benchmark runner
├── run.py                    # Root CLI quick-run entry point
├── requirements.txt          # Production dependencies
│
├── core/                     # Retrieval & Generation Engines
│   ├── embeddings.py         # all-MiniLM-L6-v2 embedding model wrapper
│   ├── hybrid_retriever.py   # FAISS IndexFlatIP + BM25Okapi + RRF fusion
│   └── generator.py          # Ollama local LLM generator + token overlap guard
│
├── sufficiency/              # Sufficiency Manifold & Gating
│   ├── feature_extractor.py  # Vectorized 8-D sufficiency feature extractor
│   ├── classifier.py         # Logistic Regression, Random Forest, & GB models
│   ├── calibration.py        # Platt scaling analyzer (ECE, Brier, reliability)
│   └── cascaded_gate.py      # Tri-stage decision engine (Stages 1, 2, 3)
│
├── evaluation/               # Metrics & Baseline Implementations
│   ├── baselines.py          # Naive RAG, Threshold RAG, Self-RAG, SURE-RAG
│   └── metrics.py            # EM, F1, Selective EM/F1, Hallucination, Coverage
│
├── data/                     # Dataset Loaders & Handlers
│   └── squad_loader.py       # SQuAD 2.0 full dev set downloader & parser
│
├── dashboard/                # Interactive Research Dashboard
│   ├── app.py                # Standalone Streamlit dashboard with Plotly charts
│   ├── run_dashboard.bat     # 1-click Windows launcher
│   └── requirements.txt      # Dashboard-specific dependencies (streamlit, plotly)
│
├── data_cache/               # Local cache for SQuAD dev-v2.0.json & embeddings
├── figures/                  # Publication plots exported during main.py
└── results/                  # Serialized evaluation metrics & run.log
```

---

## 🚀 Quickstart & Installation

### 1. Prerequisites
- **Python:** 3.10 or 3.11
- **Hardware:** 8 GB RAM minimum (16 GB recommended), CUDA GPU optional (runs fast on CPU)
- **Local LLM Engine:** [Ollama](https://ollama.ai/) installed and running

### 2. Clone and Setup Environment

```bash
# Clone the repository
git clone https://github.com/your-username/ascp-rag.git
cd ascp-rag/ascp_rag_final

# Create and activate virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate
# On Linux / macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup Local LLM (Ollama)

```bash
# Pull the lightweight, high-performance Qwen2.5-3B model (~2.0 GB)
ollama pull qwen2.5:3b

# Ensure Ollama server is running (defaults to http://localhost:11434)
ollama serve
```

### 4. Download NLTK Tokenizers & Stopwords

```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('punkt_tab')"
```

---

## 💻 Running the Evaluation Pipeline

Execute the full 11-step evaluation pipeline on the complete SQuAD 2.0 development set ($N = 11,873$):

```bash
python run.py
# or directly:
python main.py
```

### What `main.py` executes:
1. 📥 **Dataset Ingestion:** Downloads and parses SQuAD 2.0 ($11,873$ queries across $1,204$ Wikipedia articles).
2. 🔍 **Hybrid Index Building:** Creates FAISS `IndexFlatIP` and `BM25Okapi` indices.
3. 🧮 **Feature Extraction:** Computes the 8-D sufficiency manifold for all queries.
4. ⚖️ **Calibration & Training:** Fits Platt-calibrated Logistic Regression via 5-fold cross-validation.
5. 🧪 **Baseline Execution:** Simulates Naive RAG, Threshold RAG, Self-RAG-style, and SURE-RAG-style.
6. 🤖 **Concurrent Generation:** Calls local Ollama `qwen2.5:3b` with ThreadPool concurrency and persistent caching.
7. 📊 **Metrics & Figures:** Computes EM, F1, Selective Risk, ECE, Brier score, and exports publication figures to `figures/`.

---

## 🖥️ Interactive Research Dashboard

The repository includes a production-grade **Streamlit Research Dashboard** for real-time qualitative auditing, interactive query inspection, and visualization of the empirical results.

```bash
cd dashboard
streamlit run app.py
```
*On Windows, you can also simply double-click `dashboard/run_dashboard.bat`.*

### Dashboard Capabilities:
- 📈 **Benchmark Leaderboard:** Interactive Plotly charts comparing EM, F1, Hallucination Rate, and Latency.
- 🎯 **Radar Feature Inspector:** Real-time 8-D radar chart visualization for any query.
- 🚦 **Cascade Gate Simulator:** Step-by-step query routing simulation through Stage 1, Stage 2, and Stage 3.
- 🔍 **Context Compression Diff:** Side-by-side inspection of raw retrieved passages vs. compressed sentences ($C_{\text{comp}}$).
- 📉 **Calibration Reliability:** Interactive ECE diagrams and ROC / Precision-Recall curves.

---

## 🐍 Programmatic Python API

You can easily embed ASCP-RAG into your own Python applications:

```python
from ascp_rag_final.core.embeddings import EmbeddingModel
from ascp_rag_final.core.hybrid_retriever import HybridRetriever
from ascp_rag_final.core.generator import AnswerGenerator
from ascp_rag_final.sufficiency.feature_extractor import FeatureExtractor
from ascp_rag_final.sufficiency.classifier import SufficiencyClassifier
from ascp_rag_final.sufficiency.cascaded_gate import CascadedSufficiencyGate

# 1. Initialize components
embedder = EmbeddingModel("sentence-transformers/all-MiniLM-L6-v2")
corpus_passages = [
    "The Apollo program was the third United States human spaceflight program carried out by NASA.",
    "Albert Einstein developed the theory of relativity, one of the two pillars of modern physics.",
    # ... your document corpus
]

retriever = HybridRetriever(embedder, corpus_passages)
feature_extractor = FeatureExtractor(embedder)
classifier = SufficiencyClassifier(classifier_type="logistic_regression")
# (Train or load pre-calibrated weights)

gate = CascadedSufficiencyGate(
    feature_extractor=feature_extractor,
    classifier=classifier,
    retriever=retriever,
    tau_high=0.60,
    tau_low=0.35,
    tau_mid=0.48
)

generator = AnswerGenerator(model_name="qwen2.5:3b")

# 2. Query processing
query = "Which agency carried out the Apollo space program?"
retrieval_res = retriever.retrieve(query, top_k=5)
decision = gate.decide(query, retrieval_res)

print(f"Gate Decision: {decision.decision.upper()} (Stage {decision.stage}, Conf: {decision.confidence:.3f})")

if decision.decision == "answer":
    answer = generator.generate(query, decision.retrieval_result.documents)
    print(f"Generated Answer: {answer.text}")
    print(f"Hallucination Guard Passed: {not answer.is_hallucination}")
else:
    print("Safely abstained from answering due to insufficient evidence.")
```

---

## ⚙️ Configuration Reference

All settings can be customized in `config.py`:

| Parameter | Default Value | Description |
| :--- | :---: | :--- |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Dense embedding encoder from Sentence-Transformers ($d=384$) |
| `TOP_K` | `5` | Number of passages returned by RRF fusion to the gate/generator |
| `RETRIEVE_POOL` | `40` | Per-modality candidate pool size retrieved by FAISS & BM25 |
| `RRF_K` | `60` | Reciprocal Rank Fusion rank smoothing constant |
| `TAU_HIGH` | `0.60` | Confident-sufficient threshold: query accepted immediately (<0.05 ms) |
| `TAU_LOW` | `0.35` | Confident-insufficient threshold: query rejected immediately (<0.05 ms) |
| `TAU_MID` | `0.48` | Stage 2 composite decision cutoff fusing calibrated prior & dense score |
| `ALPHA` | `0.60` | Weight assigned to Stage 1 probability in Stage 2 composite score |
| `T_MAX` | `3` | Maximum progressive query expansion iterations |
| `OLLAMA_MODEL` | `qwen2.5:3b` | Locally served instruction-tuned language model |
| `HALLUCINATION_GUARD_THRESH` | `0.30` | Minimum content token lexical overlap required with context |
| `USE_ALL_SQUAD` | `True` | Enforce evaluation on full 11,873 development questions |

---
