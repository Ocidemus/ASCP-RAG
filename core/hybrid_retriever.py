"""
ASCP-RAG Final — Hybrid Retriever (FAISS + BM25 + RRF)
========================================================
Dense retrieval  : FAISS IndexFlatIP on L2-normalised MiniLM embeddings.
Sparse retrieval : rank-bm25 BM25Okapi with NLTK tokenisation.
Fusion           : Reciprocal Rank Fusion (RRF).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import faiss
import numpy as np
from nltk.corpus import stopwords as nltk_stopwords
from nltk.tokenize import word_tokenize
from rank_bm25 import BM25Okapi

from .embeddings import EmbeddingModel


# ---------------------------------------------------------------------------
# NLTK stop-word set (English) — proper library usage
# ---------------------------------------------------------------------------
try:
    _SW = set(nltk_stopwords.words("english"))
except LookupError:
    import nltk
    nltk.download("stopwords", quiet=True)
    nltk.download("punkt",     quiet=True)
    nltk.download("punkt_tab", quiet=True)
    _SW = set(nltk_stopwords.words("english"))


def _tokenize(text: str) -> List[str]:
    """Lowercase, word-tokenise, drop stop-words and non-alpha tokens."""
    try:
        tokens = word_tokenize(text.lower())
    except Exception:
        tokens = re.findall(r"\b[a-z]+\b", text.lower())
    return [t for t in tokens if t.isalpha() and t not in _SW and len(t) > 1]


# ---------------------------------------------------------------------------
# Data containers
# ---------------------------------------------------------------------------

@dataclass
class RetrievalResult:
    """Output of HybridRetriever.retrieve()."""
    query:           str
    documents:       List[str]
    doc_indices:     List[int]
    dense_scores:    List[float]
    sparse_scores:   List[float]
    fused_scores:    List[float]
    query_embedding: np.ndarray
    doc_embeddings:  np.ndarray = field(default_factory=lambda: np.array([]))

    @property
    def scores(self) -> Dict[str, List[float]]:
        """Compatibility shim for code that expects a scores dict."""
        return {
            "dense_scores":  self.dense_scores,
            "sparse_scores": self.sparse_scores,
            "fused_scores":  self.fused_scores,
        }


# ---------------------------------------------------------------------------
# Retriever
# ---------------------------------------------------------------------------

class HybridRetriever:
    """
    Hybrid retriever combining dense (FAISS) and sparse (BM25Okapi) search
    fused via Reciprocal Rank Fusion.

    Parameters
    ----------
    embedding_model : EmbeddingModel instance.
    rrf_k           : RRF smoothing constant (default 60).
    retrieve_pool   : Number of candidates fetched from each modality before
                      fusion (default 40).
    """

    def __init__(
        self,
        embedding_model: EmbeddingModel,
        rrf_k: int = 60,
        retrieve_pool: int = 40,
    ):
        self.embedding_model = embedding_model
        self.rrf_k           = rrf_k
        self.retrieve_pool   = retrieve_pool

        self._documents:    List[str]      = []
        self._doc_embs:     Optional[np.ndarray] = None
        self._faiss_index:  Optional[faiss.Index] = None
        self._bm25:         Optional[BM25Okapi]   = None
        self._tokenized:    List[List[str]] = []

    # ------------------------------------------------------------------
    # Index building
    # ------------------------------------------------------------------

    def build_index(self, documents: List[str]) -> None:
        """Build FAISS dense index + BM25 sparse index over *documents*."""
        if not documents:
            return

        self._documents = documents
        n = len(documents)
        print(f"  Building dense index for {n:,} documents …")

        # Dense
        self._doc_embs   = self.embedding_model.encode(documents, show_progress=True)
        dim              = self._doc_embs.shape[1]
        self._faiss_index = faiss.IndexFlatIP(dim)
        self._faiss_index.add(self._doc_embs.astype(np.float32))

        # Sparse — NLTK tokenisation with proper stop-word removal
        print(f"  Building BM25 index …")
        self._tokenized = [_tokenize(d) for d in documents]
        self._bm25      = BM25Okapi(self._tokenized)

        print(f"  [OK] Indices ready — {n:,} passages")

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    def retrieve(self, query: str, top_k: int = 5) -> RetrievalResult:
        """
        Return top-*k* documents using hybrid search.

        Returns a RetrievalResult with dense, sparse, and fused scores.
        """
        pool = max(top_k * 2, self.retrieve_pool)

        q_emb  = self.embedding_model.encode_single(query).astype(np.float32)
        q_emb  = q_emb.reshape(1, -1)

        # --- Dense retrieval ---
        dense_scores_raw, dense_indices = self._faiss_index.search(
            q_emb, min(pool, len(self._documents))
        )
        dense_hits = [
            (int(idx), float(score))
            for idx, score in zip(dense_indices[0], dense_scores_raw[0])
            if idx >= 0
        ]

        # --- Sparse retrieval ---
        q_tokens      = _tokenize(query)
        bm25_scores_all = self._bm25.get_scores(q_tokens)
        # Top-pool by BM25
        bm25_top_idx  = np.argsort(bm25_scores_all)[::-1][:pool]
        sparse_hits   = [
            (int(idx), float(bm25_scores_all[idx]))
            for idx in bm25_top_idx
        ]

        # --- RRF fusion ---
        rrf: Dict[int, float] = {}
        for rank, (idx, _) in enumerate(dense_hits):
            rrf[idx] = rrf.get(idx, 0.0) + 1.0 / (self.rrf_k + rank + 1)
        for rank, (idx, _) in enumerate(sparse_hits):
            rrf[idx] = rrf.get(idx, 0.0) + 1.0 / (self.rrf_k + rank + 1)

        fused_order = sorted(rrf.keys(), key=lambda i: rrf[i], reverse=True)[:top_k]

        # Build look-up dicts for dense/sparse scores by doc-index
        dense_lookup  = dict(dense_hits)
        sparse_lookup = dict(sparse_hits)

        doc_indices   = fused_order
        documents_out = [self._documents[i] for i in doc_indices]
        dense_out     = [dense_lookup.get(i, 0.0)  for i in doc_indices]
        sparse_out    = [sparse_lookup.get(i, 0.0) for i in doc_indices]
        fused_out     = [rrf[i]                     for i in doc_indices]
        doc_embs_out  = self._doc_embs[doc_indices] if self._doc_embs is not None else np.array([])

        return RetrievalResult(
            query           = query,
            documents       = documents_out,
            doc_indices     = doc_indices,
            dense_scores    = dense_out,
            sparse_scores   = sparse_out,
            fused_scores    = fused_out,
            query_embedding = q_emb[0],
            doc_embeddings  = doc_embs_out,
        )
