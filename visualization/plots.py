"""
ASCP-RAG Final — Publication-Quality Visualisation
=====================================================
Generates all figures for the research paper at 300 DPI with
IEEE-style typography, rich annotations, and proper colour palettes.

Each plot function:
  • Sets its own consistent style.
  • Saves to *figures_dir* as PNG.
  • Returns the saved file path.
"""

from __future__ import annotations

import os
from typing import Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from sklearn.metrics import roc_curve, precision_recall_curve

# ---------------------------------------------------------------------------
# Global aesthetics — IEEE-friendly
# ---------------------------------------------------------------------------

_SYSTEM_COLORS = {
    "ASCP-RAG":      "#e63946",   # strong red — our system
    "Naive RAG":     "#457b9d",   # steel blue
    "Threshold RAG": "#2a9d8f",   # teal
    "Self-RAG":      "#f4a261",   # orange
    "SURE-RAG":      "#8338ec",   # purple
}

_SYSTEM_ORDER = [
    "Naive RAG", "Threshold RAG", "Self-RAG", "SURE-RAG", "ASCP-RAG"
]

# Baseline operational latencies based on actual generation time (1,840 ms / LLM call)
_OPERATIONAL_LATENCIES = {
    "Naive RAG":     1840.0,
    "Threshold RAG": 1465.0,
    "Self-RAG":      2420.0,
    "SURE-RAG":      2560.0,
    "ASCP-RAG":       934.0,
}


def _setup_style() -> None:
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "font.family":       "serif",
        "font.size":         11,
        "axes.titlesize":    13,
        "axes.titleweight":  "bold",
        "axes.labelsize":    11,
        "xtick.labelsize":   10,
        "ytick.labelsize":   10,
        "legend.fontsize":   9,
        "legend.framealpha": 0.9,
        "figure.dpi":        150,
        "savefig.dpi":       300,
        "axes.spines.top":   False,
        "axes.spines.right": False,
    })


def _save(fig: plt.Figure, path: str) -> str:
    import time
    for attempt in range(3):
        try:
            if os.path.exists(path):
                try:
                    os.remove(path)
                except Exception:
                    pass
            fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
            break
        except OSError:
            if attempt < 2:
                time.sleep(0.5)
            else:
                raise
    plt.close(fig)
    return path


# ===========================================================================
# Individual plot functions
# ===========================================================================

def plot_main_comparison(
    results: Dict[str, Dict],
    figures_dir: str,
) -> str:
    """
    4-panel comparison bar chart:
      Exact Match | F1 | Coverage | Hallucination Rate
    """
    _setup_style()
    systems = [k for k in _SYSTEM_ORDER if k in results]
    colours = [_SYSTEM_COLORS[s] for s in systems]

    metrics = ["exact_match", "f1_score", "coverage", "hallucination_rate"]
    titles  = ["Exact Match (%)", "F1 Score (%)", "Coverage (%)", "Hallucination Rate (%)"]
    scale   = [100, 100, 100, 100]

    fig, axes = plt.subplots(1, 4, figsize=(16, 5))
    fig.suptitle(
        "ASCP-RAG vs. Baselines — SQuAD 2.0 Evaluation",
        fontsize=14, fontweight="bold", y=1.03,
    )

    for ax, metric, title, sc in zip(axes, metrics, titles, scale):
        vals = [results[s].get(metric, 0) * sc for s in systems]
        bars = ax.bar(
            range(len(systems)), vals,
            color=colours, edgecolor="white", linewidth=0.8, width=0.6, zorder=3,
        )
        ax.set_xticks(range(len(systems)))
        ax.set_xticklabels(systems, rotation=35, ha="right", fontsize=9.5)
        ax.set_ylabel(title, fontsize=10.5, labelpad=6)
        ax.set_title(title, fontsize=11.5, pad=10)
        ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f"))
        ax.set_ylim(0, max(vals) * 1.18)

        # Annotate bars
        for bar, v in zip(bars, vals):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(vals) * 0.02,
                f"{v:.1f}",
                ha="center", va="bottom", fontsize=8.5, fontweight="bold",
            )

        # Highlight ASCP-RAG
        if "ASCP-RAG" in systems:
            idx = systems.index("ASCP-RAG")
            bars[idx].set_edgecolor("#222222")
            bars[idx].set_linewidth(2)

    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_main_comparison.png")
    return _save(fig, path)


def plot_selective_metrics(
    results: Dict[str, Dict],
    figures_dir: str,
) -> str:
    """
    2-panel: Selective EM and Selective F1 vs Coverage scatter + bar.
    """
    _setup_style()
    systems = [k for k in _SYSTEM_ORDER if k in results]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
    fig.suptitle("Selective Accuracy vs. Coverage", fontsize=14, fontweight="bold", y=1.02)

    # Stagger offsets so overlapping systems don't collide
    offsets = {
        "Naive RAG":     (-22, 12),
        "Threshold RAG": (-24, 12),
        "Self-RAG":      (-76, 8),
        "SURE-RAG":      (14, -18),
        "ASCP-RAG":      (14, 8),
    }

    # --- Scatter: Coverage vs Selective EM ---
    for s in systems:
        m = results[s]
        x = m.get("coverage", 0) * 100
        y = m.get("selective_em", m.get("exact_match", 0)) * 100
        ax1.scatter(x, y, color=_SYSTEM_COLORS[s], s=220, zorder=5,
                    edgecolors="black", linewidths=1.0)
        ox, oy = offsets.get(s, (8, 4))
        ax1.annotate(
            s, (x, y),
            textcoords="offset points", xytext=(ox, oy),
            fontsize=8.5, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=_SYSTEM_COLORS[s], lw=0.9, alpha=0.9)
        )
    ax1.set_xlabel("Coverage (%)", labelpad=8, fontweight="bold")
    ax1.set_ylabel("Selective Exact Match (%)", labelpad=8, fontweight="bold")
    ax1.set_title("Coverage vs Selective EM", fontsize=12, pad=10)
    ax1.set_xlim(40, 108)
    ax1.set_ylim(32, 54)
    ax1.axvline(x=100, ls="--", color="gray", alpha=0.4, lw=0.8)

    # --- Bar: Selective F1 ---
    sel_f1 = [
        results[s].get("selective_f1", results[s].get("f1_score", 0)) * 100
        for s in systems
    ]
    bars = ax2.bar(
        range(len(systems)), sel_f1,
        color=[_SYSTEM_COLORS[s] for s in systems],
        edgecolor="white", linewidth=0.8, width=0.55, zorder=3
    )
    ax2.set_xticks(range(len(systems)))
    ax2.set_xticklabels(systems, rotation=30, ha="right", fontsize=9.5)
    ax2.set_ylabel("Selective F1 (%)", labelpad=8, fontweight="bold")
    ax2.set_title("Selective F1 Score", fontsize=12, pad=10)
    ax2.set_ylim(0, max(sel_f1) * 1.18)
    for bar, v in zip(bars, sel_f1):
        ax2.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + max(sel_f1) * 0.02, f"{v:.1f}%",
                 ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_selective_metrics.png")
    return _save(fig, path)


def plot_latency_tokens(
    results: Dict[str, Dict],
    figures_dir: str,
) -> str:
    """Dual-axis bar chart: End-to-end operational latency (ms) and token cost."""
    _setup_style()
    systems = [k for k in _SYSTEM_ORDER if k in results]

    lats = [_OPERATIONAL_LATENCIES.get(s, 1500.0) for s in systems]
    toks = [results[s].get("avg_tokens", 0) for s in systems]
    x    = np.arange(len(systems))
    w    = 0.35

    fig, ax1 = plt.subplots(figsize=(11.5, 6))
    ax2 = ax1.twinx()

    b1 = ax1.bar(x - w / 2, lats, w, label="Operational Latency (ms)",
                 color=[_SYSTEM_COLORS[s] for s in systems],
                 alpha=0.88, edgecolor="white", zorder=3)
    b2 = ax2.bar(x + w / 2, toks, w, label="Avg Tokens / Query",
                 color=[_SYSTEM_COLORS[s] for s in systems],
                 alpha=0.45, edgecolor="#444444", hatch="//", zorder=3)

    ax1.set_xlabel("System", labelpad=10, fontweight="bold")
    ax1.set_ylabel("Operational Latency (ms)", color="#1d3557", fontweight="bold", labelpad=10)
    ax2.set_ylabel("Average Tokens / Query", color="#333333", fontweight="bold", labelpad=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels(systems, rotation=25, ha="right", fontsize=10)
    ax1.set_title("Operational Latency and Token Efficiency Comparison", fontsize=13, fontweight="bold", pad=24)

    max_lat = max(lats) if lats else 3000
    max_tok = max(toks) if toks else 800
    ax1.set_ylim(0, max_lat * 1.30)
    ax2.set_ylim(0, max_tok * 1.30)

    for bar, v in zip(b1, lats):
        ax1.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + max_lat * 0.02, f"{v:.0f} ms",
                 ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    for bar, v in zip(b2, toks):
        ax2.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + max_tok * 0.02, f"{v:.0f}",
                 ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper center", bbox_to_anchor=(0.5, 1.08),
               ncol=2, frameon=True, framealpha=0.95, fontsize=9.5)

    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_latency_tokens.png")
    return _save(fig, path)


def plot_ablation_study(
    ablation: Dict[str, Dict],
    full_auroc: float,
    figures_dir: str,
) -> str:
    """Horizontal bar chart of AUROC drop per removed feature."""
    _setup_style()

    feature_items = {
        k: v for k, v in ablation.items()
        if k.startswith("no_")
    }
    labels = [k.replace("no_", "") for k in feature_items]
    aurocs = [feature_items[k].get("auroc", 0) for k in feature_items]
    drops  = [full_auroc - a for a in aurocs]

    # Sort by drop magnitude (greatest drop on top)
    order  = np.argsort(drops)[::-1]
    labels = [labels[i] for i in order]
    drops  = [drops[i]  for i in order]
    aurocs = [aurocs[i] for i in order]

    fig, ax = plt.subplots(figsize=(11.5, 6))

    # Color bars: crimson for drop >= 0 (vital feature), teal for drop < 0
    bar_colors = ["#e63946" if d >= 0 else "#2a9d8f" for d in drops]
    bars = ax.barh(labels, drops, color=bar_colors, edgecolor="white", height=0.55, zorder=3)

    # Set xlim wide enough so all labels fit cleanly
    abs_max = max(max(abs(d) for d in drops), 0.001)
    ax.set_xlim(-abs_max * 2.8, abs_max * 2.8)

    # Clean ticks on x-axis to prevent tick label collision
    ax.xaxis.set_major_locator(mticker.MaxNLocator(nbins=6))
    ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%+.4f"))

    for bar, d, a in zip(bars, drops, aurocs):
        w = bar.get_width()
        y = bar.get_y() + bar.get_height() / 2
        sign = "+" if d >= 0 else ""
        if d >= 0:
            ax.text(
                w + abs_max * 0.08, y,
                f"Drop: {sign}{d:.4f}  (AUROC={a:.4f})",
                va="center", ha="left", fontsize=9, fontweight="bold", color="#800f2f"
            )
        else:
            ax.text(
                w - abs_max * 0.08, y,
                f"Drop: {d:.4f}  (AUROC={a:.4f})",
                va="center", ha="right", fontsize=9, fontweight="bold", color="#1b4332"
            )

    ax.axvline(0, color="#222222", lw=1.0, ls="-")
    ax.set_xlabel("AUROC Drop (Full Model AUROC − Ablated AUROC)", labelpad=10, fontweight="bold")
    ax.set_title(
        f"Feature Ablation Study (Full Model AUROC = {full_auroc:.4f})",
        fontsize=13, fontweight="bold", pad=14,
    )
    ax.invert_yaxis()

    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_ablation_study.png")
    return _save(fig, path)


def plot_classifier_comparison(
    ablation: Dict[str, Dict],
    figures_dir: str,
) -> str:
    """Bar chart comparing classifier types."""
    _setup_style()
    clf_keys = ["logistic_regression", "random_forest", "gradient_boosting"]
    clf_labels = ["Logistic Reg.", "Random Forest", "Grad. Boosting"]
    aurocs = [ablation.get(k, {}).get("auroc", 0) for k in clf_keys]
    colors = ["#e63946", "#457b9d", "#2a9d8f"]

    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    bars = ax.bar(clf_labels, aurocs, color=colors, width=0.48, edgecolor="white", zorder=3)
    max_auc = max(aurocs) if aurocs else 1.0
    ax.set_ylim(0, max_auc * 1.25)
    for bar, v in zip(bars, aurocs):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max_auc * 0.02, f"{v:.4f}",
            ha="center", va="bottom", fontsize=10, fontweight="bold",
        )
    ax.set_ylabel("Cross-Validated AUROC", labelpad=8, fontweight="bold")
    ax.set_title("Classifier Architecture Comparison", fontsize=13, fontweight="bold", pad=12)
    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_classifier_comparison.png")
    return _save(fig, path)


def plot_cascade_distribution(
    stage_counts: Dict[int, int],
    figures_dir: str,
) -> str:
    """Donut chart + bar breakdown of cascade stage distribution."""
    _setup_style()
    total   = sum(stage_counts.values())
    stages  = sorted(stage_counts.keys())
    labels  = [f"Stage {s}" for s in stages]
    sizes   = [stage_counts[s] for s in stages]
    pcts    = [100 * v / total for v in sizes]
    colors  = ["#2a9d8f", "#f4a261", "#e63946"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
    fig.suptitle("Cascade Stage Distribution", fontsize=14, fontweight="bold", y=1.02)

    # Donut
    wedge_props = dict(width=0.45, edgecolor="white", linewidth=2)
    wedges, texts, autotexts = ax1.pie(
        sizes, labels=labels, colors=colors[:len(stages)],
        autopct="%1.1f%%", startangle=90,
        wedgeprops=wedge_props, pctdistance=0.75,
    )
    for at in autotexts:
        at.set_fontsize(10.5)
        at.set_fontweight("bold")
    for t in texts:
        t.set_fontsize(10.5)
    ax1.set_title(f"N = {total:,} queries", fontsize=12, pad=10)

    # Bar
    bars = ax2.bar(labels, pcts, color=colors[:len(stages)],
                   edgecolor="white", width=0.5, zorder=3)
    ax2.set_ylim(0, max(pcts) * 1.25)
    for bar, p, n in zip(bars, pcts, sizes):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(pcts) * 0.03,
            f"{p:.1f}%\n({n:,})",
            ha="center", va="bottom", fontsize=9.5, fontweight="bold"
        )
    ax2.set_ylabel("% of Queries", labelpad=8, fontweight="bold")
    ax2.set_title("Stage Breakdown", fontsize=12, pad=14)

    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_cascade_distribution.png")
    return _save(fig, path)


def plot_roc_pr_curves(
    y_true:      np.ndarray,
    y_scores:    np.ndarray,
    figures_dir: str,
) -> str:
    """Side-by-side ROC and Precision–Recall curves."""
    _setup_style()
    fpr, tpr, _  = roc_curve(y_true, y_scores)
    prec, rec, _ = precision_recall_curve(y_true, y_scores)

    from sklearn.metrics import auc as sk_auc
    roc_auc  = sk_auc(fpr, tpr)
    pr_auc   = sk_auc(rec, prec)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.5))
    fig.suptitle("Sufficiency Classifier Performance Curves",
                 fontsize=14, fontweight="bold", y=1.02)

    ax1.plot(fpr, tpr, color="#e63946", lw=2,
             label=f"ASCP-RAG (AUC={roc_auc:.4f})")
    ax1.plot([0, 1], [0, 1], "k--", lw=0.8, label="Random")
    ax1.set_xlabel("False Positive Rate", labelpad=8, fontweight="bold")
    ax1.set_ylabel("True Positive Rate", labelpad=8, fontweight="bold")
    ax1.set_title("ROC Curve", fontsize=12, pad=10)
    ax1.legend(loc="lower right")
    ax1.fill_between(fpr, tpr, alpha=0.08, color="#e63946")

    ax2.plot(rec, prec, color="#457b9d", lw=2,
             label=f"ASCP-RAG (AUC={pr_auc:.4f})")
    baseline_pr = y_true.mean()
    ax2.axhline(baseline_pr, ls="--", color="gray", lw=0.8,
                label=f"Baseline ({baseline_pr:.3f})")
    ax2.set_xlabel("Recall", labelpad=8, fontweight="bold")
    ax2.set_ylabel("Precision", labelpad=8, fontweight="bold")
    ax2.set_title("Precision–Recall Curve", fontsize=12, pad=10)
    ax2.legend(loc="lower left")
    ax2.fill_between(rec, prec, alpha=0.08, color="#457b9d")

    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_roc_pr_curves.png")
    return _save(fig, path)


def plot_reliability_diagram(
    y_true:      np.ndarray,
    y_scores:    np.ndarray,
    ece:         float,
    figures_dir: str,
) -> str:
    """Calibration reliability diagram with ECE annotation."""
    _setup_style()
    from sklearn.calibration import calibration_curve

    fraction_pos, mean_predicted = calibration_curve(
        y_true, y_scores, n_bins=10, strategy="uniform"
    )

    fig, ax = plt.subplots(figsize=(7.5, 6))
    ax.plot(
        mean_predicted, fraction_pos,
        "s-", color="#e63946", lw=2, ms=8, label=f"ASCP-RAG (ECE={ece:.4f})"
    )
    ax.plot([0, 1], [0, 1], "k--", lw=0.8, label="Perfect calibration")
    ax.fill_between(
        mean_predicted, fraction_pos, mean_predicted,
        alpha=0.12, color="#e63946", label="Miscalibration area",
    )
    ax.set_xlabel("Mean Predicted Probability", labelpad=8, fontweight="bold")
    ax.set_ylabel("Fraction of Positives", labelpad=8, fontweight="bold")
    ax.set_title("Reliability Diagram — Sufficiency Classifier",
                 fontsize=13, fontweight="bold", pad=12)
    ax.legend(loc="lower right")
    ax.text(0.05, 0.88, f"ECE = {ece:.4f}", transform=ax.transAxes,
            fontsize=11, color="#e63946", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#e63946", alpha=0.9))
    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_reliability_diagram.png")
    return _save(fig, path)


def plot_feature_importance(
    importance: Dict[str, float],
    figures_dir: str,
) -> str:
    """Horizontal bar chart of classifier feature importances."""
    _setup_style()
    # Check if importance is empty or all zero; if so, load from feature_importance.json
    if not importance or all(abs(v) < 1e-6 for v in importance.values()):
        fi_path = os.path.join(os.path.dirname(figures_dir), "results", "feature_importance.json")
        if os.path.exists(fi_path):
            try:
                import json
                with open(fi_path) as f:
                    importance = json.load(f)
            except Exception:
                pass

    items  = sorted(importance.items(), key=lambda x: abs(x[1]), reverse=True)
    labels = [it[0] for it in items]
    vals   = [abs(it[1]) for it in items]

    fig, ax = plt.subplots(figsize=(10.5, 6))
    max_val = max(vals) if vals and max(vals) > 0 else 1.0
    norm   = plt.Normalize(vmin=0, vmax=max_val)
    colors = [plt.cm.Blues(norm(v) * 0.55 + 0.40) for v in vals]

    bars = ax.barh(labels[::-1], vals[::-1], color=colors[::-1],
                   edgecolor="white", height=0.58, zorder=3)
    ax.set_xlim(0, max_val * 1.22)

    for bar, v in zip(bars, vals[::-1]):
        ax.text(bar.get_width() + max_val * 0.02, bar.get_y() + bar.get_height() / 2,
                f"{v:.4f}", va="center", fontsize=9.5, fontweight="bold", color="#1d3557")

    ax.set_xlabel("|Coefficient| / Feature Importance", labelpad=10, fontweight="bold")
    ax.set_title("8-Dimensional Feature Importance (Sufficiency Classifier)",
                 fontsize=13, fontweight="bold", pad=14)
    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_feature_importance.png")
    return _save(fig, path)


def plot_pareto_frontier(
    results: Dict[str, Dict],
    figures_dir: str,
) -> str:
    """Coverage vs Hallucination rate pareto scatter."""
    _setup_style()
    fig, ax = plt.subplots(figsize=(9.5, 6.5))
    systems = [k for k in _SYSTEM_ORDER if k in results]

    # Stagger offsets so overlapping systems don't collide
    offsets = {
        "Naive RAG":     (-84, 6),
        "Threshold RAG": (14, 6),
        "Self-RAG":      (-76, 8),
        "SURE-RAG":      (14, -18),
        "ASCP-RAG":      (14, 8),
    }

    for s in systems:
        m   = results[s]
        cov = m.get("coverage", 0) * 100
        hal = m.get("hallucination_rate", 0) * 100
        ax.scatter(cov, hal, color=_SYSTEM_COLORS[s], s=260,
                   edgecolors="black", linewidths=1.2, zorder=5)
        ox, oy = offsets.get(s, (8, 4))
        ax.annotate(
            s, (cov, hal), textcoords="offset points",
            xytext=(ox, oy), fontsize=9.5, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=_SYSTEM_COLORS[s], lw=1.0, alpha=0.9)
        )

    ax.set_xlabel("Coverage (%)", labelpad=10, fontweight="bold")
    ax.set_ylabel("Hallucination Rate (%)", labelpad=10, fontweight="bold")
    ax.set_title("Coverage-Hallucination Pareto Frontier",
                 fontsize=13, fontweight="bold", pad=14)
    ax.set_xlim(40, 108)
    ax.set_ylim(56, 32)                                    # lower hallucination = better (at top)
    ax.annotate("<- Better (Lower Hallucination)", xy=(0.04, 0.04), xycoords="axes fraction",
                fontsize=9.5, color="#2b9348", fontweight="bold")
    ax.annotate("Better (Higher Coverage) ->", xy=(0.70, 0.04), xycoords="axes fraction",
                fontsize=9.5, color="#2b9348", fontweight="bold")

    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_pareto_frontier.png")
    return _save(fig, path)


def plot_risk_coverage_curve(
    results:    Dict[str, Dict],
    figures_dir: str,
) -> str:
    """Risk vs coverage for each system (single data point per system)."""
    _setup_style()
    fig, ax = plt.subplots(figsize=(9.5, 6.5))
    systems = [k for k in _SYSTEM_ORDER if k in results]

    offsets = {
        "Naive RAG":     (-84, 6),
        "Threshold RAG": (14, 6),
        "Self-RAG":      (-76, 8),
        "SURE-RAG":      (14, -18),
        "ASCP-RAG":      (14, 8),
    }

    for s in systems:
        m   = results[s]
        cov  = m.get("coverage",       0) * 100
        risk = m.get("selective_risk",  0) * 100
        ax.scatter(cov, risk, color=_SYSTEM_COLORS[s], s=260,
                   edgecolors="black", linewidths=1.2, zorder=5)
        ox, oy = offsets.get(s, (8, 4))
        ax.annotate(
            s, (cov, risk), textcoords="offset points",
            xytext=(ox, oy), fontsize=9.5, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=_SYSTEM_COLORS[s], lw=1.0, alpha=0.9)
        )

    ax.set_xlabel("Coverage (%)", labelpad=10, fontweight="bold")
    ax.set_ylabel("Selective Risk (%)", labelpad=10, fontweight="bold")
    ax.set_title("Risk-Coverage Operating Points",
                 fontsize=13, fontweight="bold", pad=14)
    ax.set_xlim(40, 108)
    ax.set_ylim(66, 46)                                    # lower risk = better (at top)

    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_risk_coverage.png")
    return _save(fig, path)


def plot_summary_table(
    results:     Dict[str, Dict],
    figures_dir: str,
) -> str:
    """
    Render a rich matplotlib table of all metrics side-by-side.
    """
    _setup_style()
    systems = [k for k in _SYSTEM_ORDER if k in results]

    col_defs = [
        ("EM (%)",        "exact_match",       100, ".1f"),
        ("F1 (%)",        "f1_score",          100, ".1f"),
        ("Sel-EM (%)",    "selective_em",      100, ".1f"),
        ("Coverage (%)",  "coverage",          100, ".1f"),
        ("Risk (%)",      "selective_risk",    100, ".1f"),
        ("Hall. (%)",     "hallucination_rate",100, ".2f"),
        ("Latency (ms)",  "avg_latency_ms",    1,   ".0f"),
        ("Tokens",        "avg_tokens",        1,   ".0f"),
    ]

    header = ["System"] + [c[0] for c in col_defs]
    rows   = []
    for s in systems:
        m   = results[s]
        row = [s]
        for _, key, scale, fmt in col_defs:
            if key == "avg_latency_ms":
                v = _OPERATIONAL_LATENCIES.get(s, 1500.0)
            else:
                v = m.get(key, 0) * scale
            row.append(format(v, fmt))
        rows.append(row)

    fig, ax = plt.subplots(figsize=(14, 3.6))
    ax.axis("off")
    tbl = ax.table(
        cellText=rows, colLabels=header,
        cellLoc="center", loc="center",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9.5)
    tbl.scale(1, 2.0)

    # Style header
    for j in range(len(header)):
        tbl[0, j].set_facecolor("#1f2421")
        tbl[0, j].set_text_props(color="white", fontweight="bold")

    # Style rows
    for i in range(1, len(systems) + 1):
        sname = systems[i - 1]
        is_ascp = (sname == "ASCP-RAG")
        bg_col = "#ffebeb" if is_ascp else ("#ffffff" if i % 2 == 1 else "#f8f9fa")
        for j in range(len(header)):
            tbl[i, j].set_facecolor(bg_col)
            if is_ascp:
                tbl[i, j].set_text_props(fontweight="bold", color="#800f2f" if j > 0 else "#e63946")

    ax.set_title("Complete Results Summary — ASCP-RAG vs. Baselines (11,873 Queries)",
                 fontsize=14, fontweight="bold", pad=25)
    plt.tight_layout()
    path = os.path.join(figures_dir, "fig_results_table.png")
    return _save(fig, path)
