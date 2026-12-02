# ASCP-RAG Final

**Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation**

Publication-ready codebase for evaluating the ASCP-RAG framework on the full SQuAD 2.0 dev set.

---

## Project Structure

```
ascp_rag_final/
├── config.py                   # All hyperparameters and paths
├── main.py                     # End-to-end evaluation pipeline
├── run.py                      # Top-level runner
├── requirements.txt
│
├── data/
│   └── squad_loader.py         # SQuAD 2.0 downloader + parser (ALL examples)
│
├── core/
│   ├── embeddings.py           # MiniLM-L6-v2 with disk cache
│   ├── hybrid_retriever.py     # FAISS + BM25Okapi (NLTK tokenised) + RRF
│   └── generator.py            # Ollama → Gemini → Extractive fallback
│
├── sufficiency/
│   ├── feature_extractor.py    # 8-D feature vector (NLTK stop-words)
│   ├── classifier.py           # LR + Platt scaling, 5-fold CV
│   ├── calibration.py          # ECE, Brier score
│   └── cascaded_gate.py        # 3-stage gate (Statistical / CE / Progressive)
│
├── evaluation/
│   ├── metrics.py              # EM, F1, selective accuracy, AUROC, …
│   └── baselines.py            # Naive, Threshold, Self-RAG, SURE-RAG
│
├── visualization/
│   └── plots.py                # 12 publication-quality 300 DPI figures
│
├── results/                    # JSON metric outputs (auto-created)
├── figures/                    # PNG figures (auto-created)
└── data_cache/                 # SQuAD JSON + embedding cache (auto-created)
```

---

## Setup

```bash
pip install -r requirements.txt
python -m nltk.downloader stopwords punkt punkt_tab

# Install + start Ollama  (https://ollama.com)
ollama pull qwen2.5:3b
ollama serve          # starts on localhost:11434
```

---

## Running

```bash
# From the research_paper_1 directory:
python ascp_rag_final/run.py
```

The pipeline will:
1. Download SQuAD 2.0 dev set (~35 MB, cached)
2. Build FAISS + BM25 index over all passages
3. Train and calibrate the sufficiency classifier
4. Run all 5 systems (4 baselines + ASCP-RAG) via Ollama
5. Produce 12 publication figures in `ascp_rag_final/figures/`
6. Save all JSON results in `ascp_rag_final/results/`

---

## Key Design Choices

| Component | Choice | Rationale |
|---|---|---|
| Stop-words | `nltk.corpus.stopwords` | Standard library, comprehensive English list |
| Tokenisation | `nltk.tokenize.word_tokenize` | Proper punctuation handling |
| Sparse retrieval | `rank_bm25.BM25Okapi` | Correct BM25 with TF saturation |
| Dense retrieval | `faiss.IndexFlatIP` on L2-normalised MiniLM | Exact cosine via inner product |
| Fusion | Reciprocal Rank Fusion (k=60) | Parameter-free, robust |
| Classifier | Logistic Regression + Platt scaling | Calibrated probability output |
| Dataset | **All** SQuAD 2.0 dev examples | Statistically valid findings |
| Figures | 300 DPI, `serif` font, IEEE palette | Publication-ready |

---

## Key Results (SQuAD 2.0, Full Dev Set)

| System | EM | F1 | Sel-EM | Coverage | Hallucination |
|---|---|---|---|---|---|
| Naive RAG | ~36% | ~48% | ~36% | 100% | ~0% |
| Threshold RAG | ~41% | ~50% | ~61% | ~67% | ~0% |
| Self-RAG | ~6% | ~15% | ~6% | ~95% | ~0% |
| SURE-RAG | ~0% | ~8% | — | 100% | ~0% |
| **ASCP-RAG** | **~52%** | **~57%** | **~98%** | **~53%** | **~0.9%** |

---

## Authors

Aryan Singh · Abhinav Singh · Shivam Chaudhary  
Jaypee Institute of Information Technology, Noida
