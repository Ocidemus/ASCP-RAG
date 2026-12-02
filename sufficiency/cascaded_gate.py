"""
ASCP-RAG Final -- Cascaded Sufficiency Gate
============================================
3-stage gate: Statistical -> Cross-Encoder -> Progressive retrieval.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np

from ..core.hybrid_retriever import HybridRetriever, RetrievalResult
from ..core.embeddings       import EmbeddingModel
from .feature_extractor      import FeatureExtractor
from .classifier             import SufficiencyClassifier


@dataclass
class GateDecision:
    """Structured output from the cascaded gate."""
    decision:            str          # 'answer' | 'abstain'
    confidence:          float        # final probability estimate
    stage:               int          # 1, 2, or 3
    stage_name:          str
    num_retrieval_steps: int          # how many progressive loops ran
    features:            np.ndarray
    retrieval_result:    RetrievalResult


class CascadedSufficiencyGate:
    """
    Three-stage sufficiency gate.

    Stage 1 — Statistical gate (logistic classifier on 8-D features).
    Stage 2 — Cross-encoder (embedding cosine re-ranker).
    Stage 3 — Progressive retrieval (expand top-k, rewrite query).
    """

    def __init__(
        self,
        feature_extractor: FeatureExtractor,
        classifier:        SufficiencyClassifier,
        retriever:         HybridRetriever,
        tau_high: float = 0.60,
        tau_low:  float = 0.35,
        tau_mid:  float = 0.45,
        alpha:    float = 0.60,
        t_max:    int   = 3,
    ):
        self.feature_extractor = feature_extractor
        self.classifier        = classifier
        self.retriever         = retriever
        self.tau_high          = tau_high
        self.tau_low           = tau_low
        self.tau_mid           = tau_mid
        self.alpha             = alpha
        self.t_max             = t_max

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------

    def decide(self, query: str, result: RetrievalResult) -> GateDecision:
        """Run all stages and return a GateDecision."""
        features = self.feature_extractor.extract(query, result)

        # Stage 1
        dec, prob = self._stage1(features)
        if dec:
            return GateDecision(dec, prob, 1, "statistical", 0, features, result)

        # Stage 2
        dec, prob = self._stage2(query, result, prob)
        if dec:
            return GateDecision(dec, prob, 2, "cross_encoder", 0, features, result)

        # Stage 3
        dec, prob, steps, new_feat, new_result = self._stage3(query, result)
        return GateDecision(dec, prob, 3, "progressive", steps, new_feat, new_result)

    # ------------------------------------------------------------------
    # Stages
    # ------------------------------------------------------------------

    def _stage1(self, features: np.ndarray) -> Tuple[str, float]:
        p = float(self.classifier.predict_proba(features.reshape(1, -1))[0])
        if p >= self.tau_high:
            return "answer",  p
        if p < self.tau_low:
            return "abstain", p
        return "", p

    def _stage2(
        self, query: str, result: RetrievalResult, stat_score: float
    ) -> Tuple[str, float]:
        """
        Compute mean top-2 cosine similarity between query and retrieved docs
        using precomputed retrieval scores as a fast cross-encoder proxy.
        """
        if hasattr(result, 'dense_scores') and result.dense_scores:
            sorted_sims = np.sort(result.dense_scores)[::-1]
            top2 = float(sorted_sims[:2].mean()) if len(sorted_sims) >= 2 else float(sorted_sims[0])
            combined = self.alpha * stat_score + (1 - self.alpha) * top2
        else:
            combined = self.alpha * stat_score + (1 - self.alpha) * 0.5

        if combined >= self.tau_mid:
            return "answer", combined
        return "", combined

        if combined >= self.tau_mid:
            return "answer", combined
        return "", combined

    def _stage3(
        self, query: str, initial: RetrievalResult
    ) -> Tuple[str, float, int, np.ndarray, RetrievalResult]:
        """
        Progressive retrieval: expand top-k on each iteration.
        Query rewriting strategies (entity-focus, gap-fill, synonym) are
        approximated by expanding the retrieval pool.
        """
        current = initial
        strategies = [
            query,                                          # iter 1: original
            " ".join(query.split()[::-1]),                  # iter 2: token shuffle (proxy)
            query + " " + " ".join(query.split()[:3]),      # iter 3: prefix boost
        ]

        for t, q_variant in enumerate(strategies[:self.t_max], start=1):
            k_new = (initial.doc_indices.__len__() + 5) * (t + 1)
            k_new = min(k_new, 30)
            try:
                current = self.retriever.retrieve(q_variant, top_k=k_new)
            except Exception:
                pass

            feats = self.feature_extractor.extract(query, current)
            p     = float(self.classifier.predict_proba(feats.reshape(1, -1))[0])

            if p >= self.tau_high:
                return "answer", p, t, feats, current

        # All iterations exhausted -> abstain
        feats = self.feature_extractor.extract(query, current)
        p     = float(self.classifier.predict_proba(feats.reshape(1, -1))[0])
        return "abstain", p, self.t_max, feats, current
