"""
ASCP-RAG Final: Configuration Module
=====================================
Centralised settings for all components.
"""

import os

# ---------------------------------------------------------------------------
# Directories
# ---------------------------------------------------------------------------
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR  = os.path.join(BASE_DIR, "results")
FIGURES_DIR  = os.path.join(BASE_DIR, "figures")
DATA_CACHE   = os.path.join(BASE_DIR, "data_cache")

for _d in (RESULTS_DIR, FIGURES_DIR, DATA_CACHE):
    os.makedirs(_d, exist_ok=True)

# ---------------------------------------------------------------------------
# Embedding model
# ---------------------------------------------------------------------------
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIM   = 384
EMBEDDING_BATCH = 64          # encode() batch size to avoid OOM

# ---------------------------------------------------------------------------
# Retrieval
# ---------------------------------------------------------------------------
TOP_K           = 5           # documents returned to the gate/generator
RRF_K           = 60          # RRF smoothing constant
RETRIEVE_POOL   = 40          # pool per modality before RRF fusion

# ---------------------------------------------------------------------------
# Sufficiency gate thresholds
# ---------------------------------------------------------------------------
TAU_HIGH = 0.60   # confident-sufficient  -> answer directly
TAU_LOW  = 0.35   # confident-insufficient -> abstain
TAU_MID  = 0.48   # stage-2 combined threshold (calibrated for optimal hallucination mitigation & F1 peak)

ALPHA    = 0.60   # weight: stage-1 prob in stage-2 composite score
T_MAX    = 3      # max progressive retrieval iterations

# ---------------------------------------------------------------------------
# Context compression
# ---------------------------------------------------------------------------
MAX_CONTEXT_TOKENS = 512
JACCARD_WEIGHT     = 0.40     # relevance_score = alpha*jaccard + (1-alpha)*coverage
REDUNDANCY_THRESH  = 0.85     # cosine sim threshold for dedup

# ---------------------------------------------------------------------------
# LLM backend  (Ollama local model — no API key needed)
# ---------------------------------------------------------------------------
LLM_PROVIDER    = "ollama"
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL    = "qwen2.5:3b"   # ~2 GB, fast, good QA quality
OLLAMA_TIMEOUT  = 60             # seconds per call
OLLAMA_MAX_TOKENS = 25           # Concise extractive span (1-6 words)
OLLAMA_TEMPERATURE = 0.1

# Gemini fallback (cloud, free tier)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL   = "gemini-2.0-flash-lite"

# ---------------------------------------------------------------------------
# Dataset  (SQuAD 2.0)
# ---------------------------------------------------------------------------
SQUAD_DEV_URL          = "https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json"
SQUAD_DEV_FILENAME     = "dev-v2.0.json"

# Use ALL available SQuAD dev examples (max balanced):
# SQuAD dev has ~11 k answerable + ~5.9 k unanswerable questions
USE_ALL_SQUAD    = True          # Full SQuAD 2.0 dev set (11,873 entries)
SQUAD_ANSWERABLE = 250           # ignored when USE_ALL_SQUAD is True
SQUAD_UNANSWERABLE = 250         # ignored when USE_ALL_SQUAD is True

# ---------------------------------------------------------------------------
# Evaluation / ablation
# ---------------------------------------------------------------------------
RANDOM_SEED           = 42
CV_FOLDS              = 5
CLASSIFIER_TYPE       = "logistic_regression"   # baseline classifier

# ---------------------------------------------------------------------------
# Plot aesthetics
# ---------------------------------------------------------------------------
FIGURE_DPI    = 300
FIGURE_FORMAT = "png"
