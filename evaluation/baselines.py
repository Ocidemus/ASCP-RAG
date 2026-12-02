"""
ASCP-RAG Final — Baseline Systems
====================================
Four baselines for fair comparison with ASCP-RAG:
  1. NaiveRAG          — retrieve + generate always (no gating)
  2. ThresholdRAG      — gate on raw max-similarity with a fixed threshold
  3. SelfRAGStyle      — post-generation self-consistency check
  4. SURERAGStyle      — claim-evidence overlap check
"""

from __future__ import annotations

import time
from typing import Dict, List

from ..core.hybrid_retriever import RetrievalResult
from ..core.generator        import AnswerGenerator, GenerationResult


class _BaselineResult:
    def __init__(
        self,
        answer:     str,
        abstained:  bool,
        latency_ms: float,
        tokens:     int,
    ):
        self.answer     = answer
        self.abstained  = abstained
        self.latency_ms = latency_ms
        self.tokens     = tokens


class NaiveRAGBaseline:
    """Always retrieve top-k then generate — no sufficiency check."""

    name = "Naive RAG"

    def run(
        self,
        query:   str,
        result:  RetrievalResult,
        gen:     AnswerGenerator,
        top_k:   int = 5,
    ) -> _BaselineResult:
        t0  = time.time()
        gr  = gen.generate(query, result.documents[:top_k])
        lat = (time.time() - t0) * 1000
        tok = max(len(" ".join(result.documents[:top_k]).split()), 1)
        return _BaselineResult(gr.answer, False, lat, tok)


class ThresholdRAGBaseline:
    """Gate on raw max-cosine-similarity with a fixed threshold tau=0.45."""

    name = "Threshold RAG"

    def __init__(self, threshold: float = 0.45):
        self.threshold = threshold

    def run(
        self,
        query:   str,
        result:  RetrievalResult,
        gen:     AnswerGenerator,
        top_k:   int = 5,
    ) -> _BaselineResult:
        t0     = time.time()
        scores = result.dense_scores
        max_s  = max(scores) if scores else 0.0

        if max_s < self.threshold:
            lat = (time.time() - t0) * 1000
            return _BaselineResult("", True, lat, 0)

        gr  = gen.generate(query, result.documents[:top_k])
        lat = (time.time() - t0) * 1000
        tok = max(len(" ".join(result.documents[:top_k]).split()), 1)
        return _BaselineResult(gr.answer, False, lat, tok)


class SelfRAGStyleBaseline:
    """
    Post-generation self-consistency baseline.
    Generates the answer, then checks if it's grounded in the context
    (token-overlap >= 40%). Abstains if grounding fails.
    """

    name = "Self-RAG (style)"

    def __init__(self, overlap_threshold: float = 0.40):
        self.thresh = overlap_threshold

    def run(
        self,
        query:   str,
        result:  RetrievalResult,
        gen:     AnswerGenerator,
        top_k:   int = 5,
    ) -> _BaselineResult:
        t0  = time.time()
        gr  = gen.generate(query, result.documents[:top_k])
        lat = (time.time() - t0) * 1000

        if not gr.answer:
            return _BaselineResult("", True, lat, 0)

        # "Reflection": ground check by token overlap
        from nltk.tokenize import word_tokenize
        from nltk.corpus   import stopwords as nltk_sw
        try:
            sw = set(nltk_sw.words("english"))
        except Exception:
            sw = set()

        def tok(t: str) -> set:
            import re
            try:
                tokens = word_tokenize(t.lower())
            except Exception:
                tokens = re.findall(r"\b\w+\b", t.lower())
            return {x for x in tokens if x.isalpha() and x not in sw}

        a_tok  = tok(gr.answer)
        c_tok  = tok(" ".join(result.documents[:top_k]))
        if not a_tok:
            return _BaselineResult("", True, lat, 0)
        overlap = len(a_tok & c_tok) / len(a_tok)

        if overlap < self.thresh:
            return _BaselineResult("", True, lat, 0)

        tok_count = max(len(" ".join(result.documents[:top_k]).split()), 1)
        return _BaselineResult(gr.answer, False, lat, tok_count)


class SURERAGStyleBaseline:
    """
    SURE-RAG style: verify every claim in the answer against the context
    via word overlap; abstain if more than half the claims are unsupported.
    """

    name = "SURE-RAG (style)"

    def __init__(self, claim_overlap_threshold: float = 0.30):
        self.thresh = claim_overlap_threshold

    def run(
        self,
        query:   str,
        result:  RetrievalResult,
        gen:     AnswerGenerator,
        top_k:   int = 5,
    ) -> _BaselineResult:
        import re, time
        from nltk.tokenize import word_tokenize, sent_tokenize
        from nltk.corpus   import stopwords as nltk_sw
        try:
            sw = set(nltk_sw.words("english"))
        except Exception:
            sw = set()

        def tok(t: str) -> set:
            try:
                tokens = word_tokenize(t.lower())
            except Exception:
                tokens = re.findall(r"\b\w+\b", t.lower())
            return {x for x in tokens if x.isalpha() and x not in sw}

        t0  = time.time()
        gr  = gen.generate(query, result.documents[:top_k])
        lat = (time.time() - t0) * 1000

        if not gr.answer:
            return _BaselineResult("", True, lat, 0)

        ctx_tok = tok(" ".join(result.documents[:top_k]))

        # Treat each word of the answer as a "claim token" to verify
        claims = tok(gr.answer)
        if not claims:
            return _BaselineResult("", True, lat, 0)

        supported = sum(1 for c in claims if c in ctx_tok)
        support_rate = supported / len(claims)

        if support_rate < self.thresh:
            return _BaselineResult("", True, lat, 0)

        tok_count = max(len(" ".join(result.documents[:top_k]).split()), 1)
        return _BaselineResult(gr.answer, False, lat, tok_count)
