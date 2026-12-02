"""
ASCP-RAG Final — Calibration Analyser
=======================================
ECE, Brier score, and reliability diagram data for sufficiency classifier.
"""

from __future__ import annotations

import numpy as np
from typing import Dict, List, Tuple


class CalibrationAnalyzer:
    """Compute calibration metrics for a probabilistic classifier."""

    def ece(
        self,
        y_true: np.ndarray,
        y_prob: np.ndarray,
        n_bins: int = 10,
    ) -> float:
        """Expected Calibration Error (ECE)."""
        bins   = np.linspace(0.0, 1.0, n_bins + 1)
        ece    = 0.0
        n      = len(y_true)
        for lo, hi in zip(bins[:-1], bins[1:]):
            mask = (y_prob >= lo) & (y_prob < hi)
            if not mask.any():
                continue
            frac_pos = y_true[mask].mean()
            conf     = y_prob[mask].mean()
            ece     += mask.sum() / n * abs(frac_pos - conf)
        return float(ece)

    def brier_score(self, y_true: np.ndarray, y_prob: np.ndarray) -> float:
        """Brier score (mean squared error of probability estimates)."""
        return float(np.mean((y_prob - y_true) ** 2))

    def reliability_data(
        self,
        y_true: np.ndarray,
        y_prob: np.ndarray,
        n_bins: int = 10,
    ) -> Tuple[List[float], List[float], List[int]]:
        """
        Return bin centres, mean accuracy per bin, and bin counts.
        Useful for plotting reliability diagrams.
        """
        bins      = np.linspace(0.0, 1.0, n_bins + 1)
        centres, accs, counts = [], [], []
        for lo, hi in zip(bins[:-1], bins[1:]):
            mask = (y_prob >= lo) & (y_prob < hi)
            if not mask.any():
                continue
            centres.append(float((lo + hi) / 2))
            accs.append(float(y_true[mask].mean()))
            counts.append(int(mask.sum()))
        return centres, accs, counts

    def summary(
        self,
        y_true: np.ndarray,
        y_prob: np.ndarray,
    ) -> Dict[str, float]:
        return {
            "ece":         self.ece(y_true, y_prob),
            "brier_score": self.brier_score(y_true, y_prob),
        }
