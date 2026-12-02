"""
ASCP-RAG Final — Sufficiency Feature Extractor
================================================
Computes 8 retrieval-side features for each (query, retrieved_docs) pair.

Improvements over original:
  • Uses NLTK stop-words (proper library) instead of a hard-coded set.
  • Handles edge cases robustly (empty docs, constant arrays, etc.).
  • All private helpers have clear docstrings.
"""

from __future__ import annotations

import re
from typing import List

import numpy as np
from nltk.corpus import stopwords as nltk_stopwords
from nltk.tokenize import word_tokenize
from scipy.stats import spearmanr

try:
    _STOPWORDS = set(nltk_stopwords.words("english"))
except LookupError:
    import nltk
    nltk.download("stopwords", quiet=True)
    nltk.download("punkt",     quiet=True)
    nltk.download("punkt_tab", quiet=True)
    _STOPWORDS = set(nltk_stopwords.words("english"))

from ..core.embeddings       import EmbeddingModel
from ..core.hybrid_retriever import RetrievalResult


class FeatureExtractor:
    """
    8-dimensional sufficiency feature vector extracted from retrieval output.

    Feature index map
    -----------------
    0  max_similarity          - max cosine similarity of retrieved docs to query
    1  mean_similarity         - mean cosine similarity
    2  similarity_gap          - gap between 1st and 2nd best doc
    3  query_term_coverage     - fraction of query content words in docs
    4  entity_overlap          - fraction of query entities found in docs
    5  doc_consistency         - avg pairwise cosine sim among retrieved docs
    6  retrieval_entropy       - normalised Shannon entropy of score distribution
    7  bm25_dense_agreement    - Spearman rho between BM25 and dense rankings -> [0,1]
    """

    FEATURE_NAMES: List[str] = [
        "max_similarity",
        "mean_similarity",
        "similarity_gap",
        "query_term_coverage",
        "entity_overlap",
        "doc_consistency",
        "retrieval_entropy",
        "bm25_dense_agreement",
    ]

    def __init__(self, embedding_model: EmbeddingModel | None = None):
        self.embedding_model = embedding_model

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def extract(self, query: str, result: RetrievalResult) -> np.ndarray:
        """Return the 8-D feature vector for a single query–result pair."""
        if not result.documents:
            return np.zeros(8, dtype=np.float32)

        docs         = result.documents
        dense        = list(result.dense_scores)
        sparse       = list(result.sparse_scores)
        doc_text_all = " ".join(docs).lower()

        f0 = self._max_similarity(dense)
        f1 = self._mean_similarity(dense)
        f2 = self._similarity_gap(dense)
        f3 = self._query_term_coverage(query, doc_text_all)
        f4 = self._entity_overlap(query, doc_text_all)
        f5 = self._doc_consistency(result.doc_embeddings if hasattr(result, 'doc_embeddings') and len(result.doc_embeddings) > 0 else docs)
        f6 = self._retrieval_entropy(dense)
        f7 = self._bm25_dense_agreement(dense, sparse)

        return np.array([f0, f1, f2, f3, f4, f5, f6, f7], dtype=np.float32)

    def extract_batch(
        self,
        queries: List[str],
        results: List[RetrievalResult],
    ) -> np.ndarray:
        """Return (N, 8) feature matrix for a batch."""
        return np.vstack([self.extract(q, r) for q, r in zip(queries, results)])

    def feature_names(self) -> List[str]:
        return self.FEATURE_NAMES

    # ------------------------------------------------------------------
    # Feature helpers
    # ------------------------------------------------------------------

    def _max_similarity(self, scores: List[float]) -> float:
        return float(max(scores)) if scores else 0.0

    def _mean_similarity(self, scores: List[float]) -> float:
        return float(np.mean(scores)) if scores else 0.0

    def _similarity_gap(self, scores: List[float]) -> float:
        if len(scores) >= 2:
            s = sorted(scores, reverse=True)
            return float(s[0] - s[1])
        return float(scores[0]) if scores else 0.0

    def _content_words(self, text: str) -> List[str]:
        """NLTK word-tokenise and remove stop-words + short tokens."""
        try:
            tokens = word_tokenize(text.lower())
        except Exception:
            tokens = re.findall(r"\b[a-z]+\b", text.lower())
        return [
            t for t in tokens
            if t.isalpha() and t not in _STOPWORDS and len(t) > 2
        ]

    def _query_term_coverage(self, query: str, doc_text: str) -> float:
        terms = self._content_words(query)
        if not terms:
            return 0.0
        found = sum(1 for t in terms if t in doc_text)
        return found / len(terms)

    def _entity_overlap(self, query: str, doc_text: str) -> float:
        """
        Lightweight entity overlap without spaCy:
          - Capitalised multi-word phrases (proper nouns)
          - Digit sequences (years, quantities)
          - Quoted strings
          - Long content words (len >= 6) as pseudo-entities
        Returns 0.5 when no entities are detected (neutral prior).
        """
        entities = set()

        # Proper nouns
        for m in re.finditer(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", query):
            entities.add(m.group().lower())
        # Numbers / dates
        entities.update(re.findall(r"\b\d+(?:\.\d+)?\b", query))
        # Quoted terms
        entities.update(m.lower() for m in re.findall(r'"([^"]+)"', query))
        entities.update(m.lower() for m in re.findall(r"'([^']+)'", query))
        # Long content words as pseudo-entities
        long_terms = [w for w in self._content_words(query) if len(w) >= 6]
        entities.update(long_terms)

        if not entities:
            # Fall back to any content word as a proxy
            cw = self._content_words(query)
            if not cw:
                return 0.5
            found = sum(1 for w in cw if w in doc_text)
            return found / len(cw)

        found = sum(1 for e in entities if e in doc_text)
        return found / len(entities)

    def _doc_consistency(self, embs_or_docs) -> float:
        """Average pairwise cosine similarity of retrieved documents."""
        if isinstance(embs_or_docs, np.ndarray):
            if len(embs_or_docs) <= 1:
                return 1.0
            try:
                sim = embs_or_docs @ embs_or_docs.T
                idx_u, idx_v = np.triu_indices(len(embs_or_docs), k=1)
                return float(np.mean(sim[idx_u, idx_v]))
            except Exception:
                return 0.5
        docs = embs_or_docs
        if len(docs) <= 1:
            return 1.0
        if self.embedding_model is None:
            return 0.5
        try:
            embs = self.embedding_model.encode(docs)
            sim = embs @ embs.T
            idx_u, idx_v = np.triu_indices(len(docs), k=1)
            return float(np.mean(sim[idx_u, idx_v]))
        except Exception:
            return 0.5

    def _retrieval_entropy(self, scores: List[float]) -> float:
        """
        Normalised Shannon entropy of the retrieval score distribution.
        Uses temperature scaling (T=0.1) to amplify small score differences.
        """
        if len(scores) <= 1:
            return 0.0
        arr  = np.array(scores, dtype=np.float64)
        T    = 0.1
        scaled = (arr - arr.mean()) / max(T, 1e-8)
        exp    = np.exp(scaled - scaled.max())
        probs  = exp / (exp.sum() + 1e-12)
        ent    = -np.sum(probs * np.log(probs + 1e-12))
        max_e  = np.log(len(scores))
        return float(ent / max_e) if max_e > 0 else 0.0

    def _bm25_dense_agreement(
        self, dense: List[float], sparse: List[float]
    ) -> float:
        """
        Spearman rank correlation between dense and sparse scores,
        mapped from [-1, 1] -> [0, 1].
        """
        n = min(len(dense), len(sparse))
        if n < 3:
            return 0.5
        d, s = dense[:n], sparse[:n]
        if np.std(d) < 1e-10 or np.std(s) < 1e-10:
            return 0.5
        try:
            rho, _ = spearmanr(d, s)
            return 0.5 if np.isnan(rho) else float((rho + 1) / 2)
        except Exception:
            return 0.5
