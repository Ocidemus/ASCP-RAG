"""
ASCP-RAG Final — Sufficiency Classifier
=========================================
Logistic Regression with Platt-scaling calibration, evaluated via 5-fold CV.
"""

from __future__ import annotations

from typing import Dict

import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, average_precision_score,
    f1_score, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold
from sklearn.svm import SVC


_FEATURE_NAMES = [
    "max_similarity", "mean_similarity", "similarity_gap",
    "query_term_coverage", "entity_overlap", "doc_consistency",
    "retrieval_entropy", "bm25_dense_agreement",
]


class SufficiencyClassifier:
    """
    Binary classifier: given an 8-D feature vector, predict whether
    retrieved context is sufficient to answer the query.

    Parameters
    ----------
    classifier_type : One of 'logistic_regression', 'random_forest',
                      'gradient_boosting', 'svm'.
    cv_folds        : Number of stratified cross-validation folds.
    """

    def __init__(
        self,
        classifier_type: str = "logistic_regression",
        cv_folds: int = 5,
    ):
        self.classifier_type = classifier_type
        self.cv_folds        = cv_folds
        self._base            = self._build_base(classifier_type)
        self._calibrated: CalibratedClassifierCV | None = None

    # ------------------------------------------------------------------
    # Training
    # ------------------------------------------------------------------

    def train(
        self,
        X: np.ndarray,
        y: np.ndarray,
        calibrate: bool = True,
    ) -> Dict[str, float]:
        """
        Train with stratified k-fold CV, then fit calibrated model on full data.

        Returns cross-validated metrics dict.
        """
        skf = StratifiedKFold(n_splits=self.cv_folds, shuffle=True, random_state=42)

        all_y_true, all_y_pred, all_y_prob = [], [], []

        for train_idx, val_idx in skf.split(X, y):
            X_tr, X_val = X[train_idx], X[val_idx]
            y_tr, y_val = y[train_idx], y[val_idx]

            base = self._build_base(self.classifier_type)
            base.fit(X_tr, y_tr)

            prob = (
                base.predict_proba(X_val)[:, 1]
                if hasattr(base, "predict_proba")
                else self._sigmoid(base.decision_function(X_val))
            )
            pred = (prob >= 0.5).astype(int)

            all_y_true.extend(y_val.tolist())
            all_y_pred.extend(pred.tolist())
            all_y_prob.extend(prob.tolist())

        metrics = {
            "accuracy":  accuracy_score(all_y_true, all_y_pred),
            "auroc":     roc_auc_score(all_y_true, all_y_prob),
            "auprc":     average_precision_score(all_y_true, all_y_prob),
            "f1":        f1_score(all_y_true, all_y_pred, zero_division=0),
            "precision": precision_score(all_y_true, all_y_pred, zero_division=0),
            "recall":    recall_score(all_y_true, all_y_pred, zero_division=0),
        }

        # Fit base model
        self._base.fit(X, y)

        # Fit calibrated on full dataset
        if calibrate:
            self._calibrated = CalibratedClassifierCV(
                self._build_base(self.classifier_type),
                method="sigmoid",
                cv=min(self.cv_folds, 3),
            )
            self._calibrated.fit(X, y)

        return metrics

    # ------------------------------------------------------------------
    # Inference
    # ------------------------------------------------------------------

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Return P(sufficient) for each row of X. Shape: (N,)."""
        model = self._calibrated if self._calibrated is not None else self._base
        if X.ndim == 1:
            X = X.reshape(1, -1)
        return model.predict_proba(X)[:, 1]

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        return (self.predict_proba(X) >= threshold).astype(int)

    # ------------------------------------------------------------------
    # Interpretability
    # ------------------------------------------------------------------

    def get_feature_importance(self) -> Dict[str, float]:
        """Return feature importances / coefficients (absolute values)."""
        # Average across CalibratedClassifierCV fold estimators
        if self._calibrated is not None and hasattr(self._calibrated, "calibrated_classifiers_"):
            fold_coefs = []
            for cc in self._calibrated.calibrated_classifiers_:
                est = getattr(cc, "estimator", None)
                if est is not None and hasattr(est, "coef_"):
                    fold_coefs.append(np.abs(est.coef_[0]))
                elif est is not None and hasattr(est, "feature_importances_"):
                    fold_coefs.append(est.feature_importances_)
            if fold_coefs:
                vals = np.mean(fold_coefs, axis=0)
                return dict(zip(_FEATURE_NAMES, vals.tolist()))

        if hasattr(self._base, "coef_"):
            vals = np.abs(self._base.coef_[0])
        elif hasattr(self._base, "feature_importances_"):
            vals = self._base.feature_importances_
        else:
            vals = np.zeros(len(_FEATURE_NAMES))

        return dict(zip(_FEATURE_NAMES, vals.tolist()))

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _build_base(clf_type: str):
        if clf_type == "logistic_regression":
            return LogisticRegression(C=1.0, max_iter=2000, solver="lbfgs")
        if clf_type == "random_forest":
            return RandomForestClassifier(
                n_estimators=200, max_depth=8, random_state=42
            )
        if clf_type == "gradient_boosting":
            return GradientBoostingClassifier(
                n_estimators=200, max_depth=4, learning_rate=0.05,
                random_state=42,
            )
        if clf_type == "svm":
            return SVC(probability=True, kernel="rbf", C=1.0)
        raise ValueError(f"Unknown classifier_type: {clf_type!r}")

    @staticmethod
    def _sigmoid(x: np.ndarray) -> np.ndarray:
        return 1.0 / (1.0 + np.exp(-x))
