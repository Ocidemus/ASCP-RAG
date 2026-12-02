"""
ASCP-RAG Final — Evaluation Metrics
======================================
SQuAD-official exact-match and F1 with multi-answer support.
Additional metrics: selective accuracy, coverage, hallucination rate,
selective risk, AUROC, AUPRC, and token/latency efficiency.
"""

from __future__ import annotations

import re
import string
from typing import Dict, List, Optional

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score


# ---------------------------------------------------------------------------
# SQuAD-style normalisation (same as the official eval script)
# ---------------------------------------------------------------------------

def _normalise(text: str) -> str:
    """Lowercase, remove punctuation and articles, collapse whitespace."""
    text = text.lower()
    text = "".join(ch for ch in text if ch not in string.punctuation)
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    return " ".join(text.split())


def _em_one(pred: str, gold: str) -> float:
    return 1.0 if _normalise(pred) == _normalise(gold) else 0.0


def _f1_one(pred: str, gold: str) -> float:
    p_tok = _normalise(pred).split()
    g_tok = _normalise(gold).split()
    if not p_tok and not g_tok:
        return 1.0
    if not p_tok or not g_tok:
        return 0.0
    common = set(p_tok) & set(g_tok)
    if not common:
        return 0.0
    prec = len(common) / len(p_tok)
    rec  = len(common) / len(g_tok)
    return 2 * prec * rec / (prec + rec)


def _em_multi(pred: str, all_golds: List[str]) -> float:
    """Best EM over all gold answers (SQuAD 2.0 official standard)."""
    if not all_golds:
        # Unanswerable question: abstaining (empty pred) is 1.0; outputting an answer is 0.0
        return 1.0 if _normalise(pred) == "" else 0.0
    if _normalise(pred) == "":
        return 0.0
    return max((_em_one(pred, g) for g in all_golds), default=0.0)


def _f1_multi(pred: str, all_golds: List[str]) -> float:
    """Best F1 over all gold answers (SQuAD 2.0 official standard)."""
    if not all_golds:
        # Unanswerable question: abstaining (empty pred) is 1.0; outputting an answer is 0.0
        return 1.0 if _normalise(pred) == "" else 0.0
    if _normalise(pred) == "":
        return 0.0
    return max((_f1_one(pred, g) for g in all_golds), default=0.0)


# ---------------------------------------------------------------------------
# Aggregate metrics
# ---------------------------------------------------------------------------

class RAGMetrics:
    """Compute all evaluation metrics for a system run."""

    def compute(
        self,
        *,
        predictions:    List[str],
        samples:        List[Dict],
        answered_mask:  List[bool],
        y_true:         Optional[np.ndarray]  = None,
        y_scores:       Optional[np.ndarray]  = None,
        latencies:      Optional[List[float]] = None,
        token_counts:   Optional[List[int]]   = None,
    ) -> Dict[str, float]:
        """
        Parameters
        ----------
        predictions   : Model predictions (empty string = abstained).
        samples       : Original sample dicts (need 'ground_truth' & 'all_answers').
        answered_mask : True for samples where the system chose to answer.
        y_true        : Binary sufficiency labels for AUROC/AUPRC.
        y_scores      : Classifier probability scores.
        latencies     : Per-sample latency in ms.
        token_counts  : Per-sample token usage.
        """
        n = len(predictions)
        assert n > 0, "Empty prediction list."

        golds     = [s["ground_truth"]  for s in samples]
        all_golds = [s.get("all_answers", [s["ground_truth"]]) for s in samples]

        # Use multi-answer scoring when available
        em_scores = [_em_multi(p, ag) for p, ag in zip(predictions, all_golds)]
        f1_scores = [_f1_multi(p, ag) for p, ag in zip(predictions, all_golds)]

        em_mean = float(np.mean(em_scores))
        f1_mean = float(np.mean(f1_scores))

        # Coverage & selective metrics
        n_answered   = sum(answered_mask)
        coverage     = n_answered / n

        if n_answered > 0:
            sel_em  = sum(e for e, a in zip(em_scores, answered_mask) if a) / n_answered
            sel_f1  = sum(f for f, a in zip(f1_scores, answered_mask) if a) / n_answered
            sel_risk = 1.0 - sel_em
        else:
            sel_em = sel_f1 = sel_risk = 0.0

        # Hallucination rate
        hall_rate = self._hallucination_rate(predictions, samples, answered_mask)

        # Classifier-level metrics
        auroc = auprc = 0.0
        if y_true is not None and y_scores is not None and len(set(y_true)) >= 2:
            auroc = float(roc_auc_score(y_true, y_scores))
            auprc = float(average_precision_score(y_true, y_scores))

        # Efficiency
        avg_lat = float(np.mean(latencies))     if latencies     else 0.0
        avg_tok = float(np.mean(token_counts))  if token_counts  else 0.0

        return {
            "exact_match":       em_mean,
            "f1_score":          f1_mean,
            "selective_em":      sel_em,
            "selective_f1":      sel_f1,
            "coverage":          coverage,
            "selective_risk":    sel_risk,
            "hallucination_rate": hall_rate,
            "auroc":             auroc,
            "auprc":             auprc,
            "avg_latency_ms":    avg_lat,
            "avg_tokens":        avg_tok,
            "n_answered":        n_answered,
            "n_total":           n,
        }

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------

    @staticmethod
    def _hallucination_rate(
        predictions: List[str],
        samples:     List[Dict],
        answered:    List[bool],
    ) -> float:
        """
        Hallucination: answered prediction with < 20% token overlap with
        the gold context paragraph.
        """
        from nltk.tokenize import word_tokenize
        from nltk.corpus   import stopwords as sw
        try:
            stopwords = set(sw.words("english"))
        except LookupError:
            stopwords = set()

        def tok(t: str) -> set:
            try:
                tokens = word_tokenize(t.lower())
            except Exception:
                tokens = re.findall(r"\b\w+\b", t.lower())
            return {x for x in tokens if x.isalpha() and x not in stopwords}

        hall, n_ans = 0, 0
        for pred, sample, ans in zip(predictions, samples, answered):
            if not ans:
                continue
            n_ans += 1
            if not sample.get("is_answerable", True):
                # Answering an unanswerable question is a hallucination (false positive)
                hall += 1
                continue
            p_tok = tok(pred)
            if not p_tok:
                continue
            c_tok = tok(sample.get("context", ""))
            overlap = len(p_tok & c_tok) / len(p_tok)
            if overlap < 0.20:
                hall += 1

        return hall / n_ans if n_ans > 0 else 0.0
