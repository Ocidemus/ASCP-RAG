"""Generate every figure used in the paper and the report from the project's
result files (via data.py). Output: final_submission/figures/*.png (300 DPI)."""
import shutil
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

from data import (COMP, ABL, CV, SYSTEMS, SYS_LABEL, FEATURES, FEAT_STATS,
                  FEAT_IMPORTANCE, STAGES, DEC, N_TOTAL, FIG, ROOT,
                  tokens_per_answered)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 8,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 6.8,
    "axes.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
})

GREYS = ["#d9d9d9", "#bdbdbd", "#969696", "#737373", "#252525"]
HATCH = ["", "///", "...", "xxx", ""]
COL_W = 3.45


def save(fig, name):
    path = os.path.join(FIG, name)
    fig.savefig(path)
    plt.close(fig)
    print("  wrote", name)


def short(s):
    return SYS_LABEL[s].replace("-style", "\n-style").replace("Threshold ", "Threshold\n")


# --------------------------------------------------------------------------
# Fig: architecture
# --------------------------------------------------------------------------
def fig_architecture():
    fig, ax = plt.subplots(figsize=(7.1, 3.7))
    ax.set_xlim(0, 102)
    ax.set_ylim(-3.5, 50.5)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc="#ffffff", lw=0.8, bold=True):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.8",
                           fc=fc, ec="#222222", lw=lw)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h - 1.4, title, ha="center", va="top",
                fontsize=7.2, fontweight="bold" if bold else "normal")
        if body:
            ax.text(x + w / 2, y + h - 4.7, body, ha="center", va="top",
                    fontsize=6.0, linespacing=1.25)

    def arrow(x1, y1, x2, y2, label=None, lx=0, ly=0, style="-|>", ls="-"):
        a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=7,
                            lw=0.8, color="#222222", linestyle=ls,
                            shrinkA=0, shrinkB=0)
        ax.add_patch(a)
        if label:
            ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, fontsize=5.7,
                    ha="center", va="center",
                    bbox=dict(fc="white", ec="none", pad=0.35))

    # Row 1 -------------------------------------------------------------
    box(0.5, 35, 10.5, 12, "Query q", "SQuAD 2.0\nquestion")
    box(13.5, 33, 20.5, 16, "Hybrid Retrieval",
        "FAISS IndexFlatIP over\nMiniLM-L6-v2 (384-d)\n+ BM25Okapi (NLTK)\npool 40 each, RRF k = 60\n-> top-5 passages", fc="#f2f2f2")
    box(36.5, 33, 18.5, 16, "Feature Extraction",
        "8-D vector f(q, C):\nsimilarity (max, mean, gap),\nterm coverage, entity\noverlap, consistency,\nentropy, BM25-dense agree.", fc="#f2f2f2")
    box(57.5, 33, 20.0, 16, "Stage 1: Statistical Gate",
        "Platt-calibrated logistic\nregression p = P(suff | f)\np >= 0.60 -> answer\np < 0.35 -> abstain", fc="#e6e6e6")
    box(84.5, 35, 16.5, 12, "ABSTAIN", "return empty answer\n(no LLM call)", fc="#ffffff")

    arrow(11.3, 41, 13.2, 41)
    arrow(34.3, 41, 36.2, 41)
    arrow(55.3, 41, 57.2, 41)
    arrow(77.8, 41, 84.2, 41, "p < 0.35", ly=2.1)

    # Row 2 -------------------------------------------------------------
    box(57.5, 14, 20.0, 14.5, "Stage 2: Score Fusion",
        "S2 = 0.6 p + 0.4 s_top2\n(s_top2: mean of two best\ndense cosine scores)\nS2 >= 0.48 -> answer", fc="#e6e6e6")
    box(84.5, 14, 16.5, 14.5, "Stage 3: Progressive",
        "t = 1..3 re-retrieval,\nk_t = 20, 30, 30,\nquery variants;\nre-score p_t >= 0.60\n-> answer, else abstain", fc="#e6e6e6")
    arrow(67.5, 32.7, 67.5, 28.8, "0.35 <= p < 0.60", lx=7.5)
    arrow(77.8, 21, 84.2, 21, "S2 < 0.48", ly=2.1)
    arrow(92.7, 28.8, 92.7, 34.7, "exhausted", lx=4.8)

    # Answer path -------------------------------------------------------
    box(35.0, 1.5, 19.5, 15, "Generator",
        "Qwen2.5-3B via Ollama\nextractive span prompt\n<= 25 tokens, T = 0.1\ncontext = top-5 passages", fc="#f2f2f2")
    box(13.5, 1.5, 19.0, 15, "Hallucination Guard",
        "abstain if output is\nINSUFFICIENT_CONTEXT,\nempty, or < 30% content-\ntoken overlap with context", fc="#f2f2f2")
    box(0.5, 3.5, 10.5, 11, "Answer", "short extractive\nspan")

    # answer arrows into generator
    arrow(59.0, 9.0, 54.8, 9.0)
    ax.plot([59.0, 59.0], [32.7, 9.0], color="#222222", lw=0.8, ls="--")
    ax.text(59.8, 30.4, "p >= 0.60", fontsize=5.7, ha="left")
    ax.plot([67.5, 67.5], [13.7, 9.0], color="#222222", lw=0.8, ls="--")
    ax.text(68.3, 11.2, "S2 >= 0.48", fontsize=5.7, ha="left")
    ax.plot([92.7, 92.7, 59.0], [13.7, 9.0, 9.0], color="#222222", lw=0.8, ls="--")
    ax.text(85.0, 10.0, "p_t >= 0.60", fontsize=5.7, ha="left")
    arrow(34.7, 9.0, 32.8, 9.0)
    arrow(13.2, 9.0, 11.3, 9.0, "grounded", ly=2.3)
    ax.text(23.0, -1.5, "ungrounded -> abstain", fontsize=5.8, ha="center")
    save(fig, "fig_architecture.png")


# --------------------------------------------------------------------------
# Fig: main comparison (EM, F1, coverage, hallucination)
# --------------------------------------------------------------------------
def fig_main_comparison():
    metrics = [("exact_match", "EM"), ("f1_score", "F1"),
               ("coverage", "Coverage"), ("hallucination_rate", "Halluc. rate")]
    fig, ax = plt.subplots(figsize=(COL_W, 2.05))
    x = np.arange(len(metrics))
    w = 0.16
    for i, s in enumerate(SYSTEMS):
        vals = [COMP[s][k] * 100 for k, _ in metrics]
        b = ax.bar(x + (i - 2) * w, vals, w, color=GREYS[i], hatch=HATCH[i],
                   edgecolor="#222222", lw=0.4, label=SYS_LABEL[s])
        if s == "ASCP-RAG":
            for xi, v in zip(x + (i - 2) * w, vals):
                ax.text(xi, v + 1.5, f"{v:.1f}", ha="center", fontsize=5.6, rotation=90)
    ax.set_xticks(x)
    ax.set_xticklabels([m for _, m in metrics])
    ax.set_ylabel("Percentage (%)")
    ax.set_ylim(0, 112)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.25), frameon=False,
              columnspacing=0.8, handlelength=1.4)
    ax.yaxis.grid(True, lw=0.3, color="#cccccc")
    ax.set_axisbelow(True)
    save(fig, "fig_main_comparison.png")


# --------------------------------------------------------------------------
# Fig: coverage trade-offs
# --------------------------------------------------------------------------
def fig_tradeoff():
    fig, axes = plt.subplots(1, 2, figsize=(COL_W, 1.85))
    marks = ["o", "s", "^", "v", "D"]
    for i, s in enumerate(SYSTEMS):
        m = COMP[s]
        for ax, key in zip(axes, ["exact_match", "hallucination_rate"]):
            ax.scatter(m["coverage"] * 100, m[key] * 100, marker=marks[i], s=22,
                       color=GREYS[i] if s != "ASCP-RAG" else "#000000",
                       edgecolor="#222222", lw=0.5, label=SYS_LABEL[s], zorder=3)
    axes[0].set_ylabel("Exact Match (%)")
    axes[1].set_ylabel("Hallucination rate (%)")
    for ax in axes:
        ax.set_xlabel("Coverage (%)")
        ax.set_xlim(40, 105)
        ax.grid(True, lw=0.3, color="#cccccc")
    axes[0].set_ylim(47, 56)
    axes[1].set_ylim(30, 56)
    axes[0].legend(loc="upper center", bbox_to_anchor=(1.15, 1.32), ncol=3, frameon=False,
                   columnspacing=0.6, handletextpad=0.2)
    fig.subplots_adjust(wspace=0.45)
    save(fig, "fig_tradeoff.png")


# --------------------------------------------------------------------------
# Fig: cascade stage distribution
# --------------------------------------------------------------------------
def fig_cascade():
    fig, ax = plt.subplots(figsize=(COL_W, 1.45))
    names = ["Stage 1\nstatistical gate", "Stage 2\nscore fusion", "Stage 3\nprogressive loop"]
    vals = [STAGES[1], STAGES[2], STAGES[3]]
    y = np.arange(3)[::-1]
    ax.barh(y, vals, color=GREYS[1:4], edgecolor="#222222", lw=0.5, height=0.6)
    for yi, v in zip(y, vals):
        ax.text(v + 80, yi, f"{v:,} ({v / N_TOTAL * 100:.1f}%)", va="center", fontsize=7)
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.set_xlim(0, 5600)
    ax.set_xlabel("Queries terminating at stage (N = 11,873)")
    save(fig, "fig_cascade.png")


# --------------------------------------------------------------------------
# Fig: outcome decomposition
# --------------------------------------------------------------------------
def fig_decomposition():
    systems = ["Self-RAG", "SURE-RAG", "ASCP-RAG"]
    cats = [("correct_answered", "Answered, correct (EM=1)", "#ffffff", ""),
            ("wrong_answered_answerable", "Answered, wrong (answerable)", "#bdbdbd", ""),
            ("answered_unanswerable", "Answered unanswerable", "#525252", ""),
            ("correct_abstention", "Abstained, unanswerable", "#ffffff", "///"),
            ("over_abstention", "Abstained, answerable", "#969696", "...")]
    fig, ax = plt.subplots(figsize=(COL_W, 1.75))
    y = np.arange(len(systems))[::-1]
    left = np.zeros(len(systems))
    for key, lab, c, h in cats:
        vals = np.array([DEC[s][key] for s in systems])
        ax.barh(y, vals, left=left, color=c, hatch=h, edgecolor="#222222", lw=0.4,
                height=0.58, label=lab)
        for yi, l, v in zip(y, left, vals):
            if v > 700:
                ax.text(l + v / 2, yi, f"{v:,}", ha="center", va="center", fontsize=5.8,
                        color="white" if c == "#525252" else "black",
                        bbox=dict(fc="white", ec="none", pad=0.3) if h else None)
        left += vals
    ax.set_yticks(y)
    ax.set_yticklabels([SYS_LABEL[s] for s in systems])
    ax.set_xlim(0, N_TOTAL)
    ax.set_xlabel("Number of queries")
    ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.42, 1.52), frameon=False,
              fontsize=6.2, columnspacing=0.8, handlelength=1.6)
    save(fig, "fig_decomposition.png")


# --------------------------------------------------------------------------
# Fig: classifier comparison
# --------------------------------------------------------------------------
def fig_classifiers():
    keys = [("logistic_regression", "Logistic reg.\n(5-fold)"),
            ("random_forest", "Random forest\n(3-fold)"),
            ("gradient_boosting", "Grad. boosting\n(3-fold)")]
    mets = [("auroc", "AUROC"), ("auprc", "AUPRC"), ("accuracy", "Accuracy"), ("f1", "F1")]
    fig, ax = plt.subplots(figsize=(COL_W, 1.8))
    x = np.arange(len(mets))
    w = 0.25
    for i, (k, lab) in enumerate(keys):
        vals = [ABL[k][m] for m, _ in mets]
        ax.bar(x + (i - 1) * w, vals, w, color=GREYS[i * 2 if i < 2 else 4] if i != 2 else "#525252",
               hatch=["", "///", ""][i], edgecolor="#222222", lw=0.4, label=lab.replace("\n", " "))
        for xi, v in zip(x + (i - 1) * w, vals):
            ax.text(xi, v + 0.004, f"{v:.3f}", ha="center", fontsize=5.2, rotation=90)
    ax.set_xticks(x)
    ax.set_xticklabels([m for _, m in mets])
    ax.set_ylim(0.55, 0.67)
    ax.set_ylabel("Cross-validated score")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.22), frameon=False,
              columnspacing=0.7)
    ax.yaxis.grid(True, lw=0.3, color="#cccccc")
    ax.set_axisbelow(True)
    save(fig, "fig_classifiers.png")


# --------------------------------------------------------------------------
# Fig: feature ablation + importance (two panels)
# --------------------------------------------------------------------------
def fig_features():
    full = CV["auroc"]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.0))
    # ablation
    items = sorted(FEATURES, key=lambda f: ABL[f"no_{f}"]["auroc"] - full)
    deltas = [(ABL[f"no_{f}"]["auroc"] - full) * 1000 for f in items]
    y = np.arange(len(items))[::-1]
    axes[0].barh(y, deltas, color=["#525252" if d < 0 else "#d9d9d9" for d in deltas],
                 edgecolor="#222222", lw=0.4, height=0.6)
    axes[0].axvline(0, color="#222222", lw=0.6)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(items)
    for yi, d in zip(y, deltas):
        axes[0].text(d + (0.06 if d >= 0 else -0.06), yi, f"{d:+.2f}",
                     va="center", ha="left" if d >= 0 else "right", fontsize=6)
    axes[0].set_xlim(-1.8, 1.0)
    axes[0].set_xlabel(r"$\Delta$AUROC when feature zeroed ($\times10^{-3}$)")
    axes[0].set_title("(a) Leave-one-feature-out ablation", fontsize=8)
    # importance
    items2 = sorted(FEAT_IMPORTANCE, key=FEAT_IMPORTANCE.get)
    vals = [FEAT_IMPORTANCE[f] for f in items2]
    y2 = np.arange(len(items2))
    axes[1].barh(y2, vals, color="#969696", edgecolor="#222222", lw=0.4, height=0.6)
    axes[1].set_yticks(y2)
    axes[1].set_yticklabels(items2)
    for yi, v in zip(y2, vals):
        axes[1].text(v + 0.04, yi, f"{v:.2f}", va="center", fontsize=6)
    axes[1].set_xlim(0, 2.9)
    axes[1].set_xlabel("|coefficient| of calibrated LR")
    axes[1].set_title("(b) Logistic-regression coefficient magnitude", fontsize=8)
    fig.subplots_adjust(wspace=0.95)
    save(fig, "fig_features.png")


# --------------------------------------------------------------------------
# Fig: feature statistics
# --------------------------------------------------------------------------
def fig_feature_stats():
    fig, ax = plt.subplots(figsize=(COL_W, 2.0))
    y = np.arange(len(FEATURES))[::-1]
    for yi, f in zip(y, FEATURES):
        mu, sd, lo, hi = FEAT_STATS[f]
        ax.plot([lo, hi], [yi, yi], color="#969696", lw=0.8)
        ax.plot([lo, hi], [yi, yi], "|", color="#969696", ms=5)
        ax.errorbar(mu, yi, xerr=sd, fmt="o", color="#000000", ms=3.2, capsize=2, lw=0.9)
    ax.set_yticks(y)
    ax.set_yticklabels(FEATURES)
    ax.set_xlim(-0.03, 1.05)
    ax.set_xlabel("Feature value (mean $\\pm$ s.d.; grey = min-max range)")
    ax.xaxis.grid(True, lw=0.3, color="#cccccc")
    save(fig, "fig_feature_stats.png")


# --------------------------------------------------------------------------
# Fig: context tokens
# --------------------------------------------------------------------------
def fig_tokens():
    fig, ax = plt.subplots(figsize=(COL_W, 1.85))
    x = np.arange(len(SYSTEMS))
    w = 0.38
    per_q = [COMP[s]["avg_tokens"] for s in SYSTEMS]
    per_a = [tokens_per_answered(s) for s in SYSTEMS]
    ax.bar(x - w / 2, per_q, w, color="#969696", edgecolor="#222222", lw=0.4,
           label="Mean over all 11,873 queries")
    ax.bar(x + w / 2, per_a, w, color="#ffffff", hatch="///", edgecolor="#222222", lw=0.4,
           label="Mean over answered queries")
    for xi, v in zip(x - w / 2, per_q):
        ax.text(xi, v + 12, f"{v:.0f}", ha="center", fontsize=5.8)
    for xi, v in zip(x + w / 2, per_a):
        ax.text(xi, v + 12, f"{v:.0f}", ha="center", fontsize=5.8)
    ax.set_xticks(x)
    ax.set_xticklabels([short(s) for s in SYSTEMS], fontsize=6.3)
    ax.set_ylabel("Context words sent to LLM")
    ax.set_ylim(0, 780)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2, frameon=False)
    save(fig, "fig_tokens.png")


# --------------------------------------------------------------------------
# Report-only figures
# --------------------------------------------------------------------------
def fig_modules():
    fig, ax = plt.subplots(figsize=(6.3, 3.3))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")

    def pkg(x, y, w, h, name, files, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1",
                                    fc=fc, ec="#222222", lw=0.8))
        ax.text(x + w / 2, y + h - 1.5, name, ha="center", va="top", fontsize=8, fontweight="bold")
        ax.text(x + w / 2, y + h - 5.5, files, ha="center", va="top", fontsize=6.5, linespacing=1.35)

    pkg(35, 43, 30, 11.5, "main.py / run.py", "11-step evaluation pipeline\nconfig.py (all hyper-parameters)", "#e6e6e6")
    pkg(0.5, 19, 18.5, 19, "data/", "squad_loader.py\nSQuAD 2.0 download,\nparsing, labels,\nknowledge base", "#f7f7f7")
    pkg(20.5, 19, 19.5, 19, "core/", "embeddings.py\nhybrid_retriever.py\ngenerator.py\n(MiniLM, FAISS, BM25,\nRRF, Ollama client)", "#f7f7f7")
    pkg(41.5, 19, 19.5, 19, "sufficiency/", "feature_extractor.py\nclassifier.py\ncalibration.py\ncascaded_gate.py", "#f7f7f7")
    pkg(62.5, 19, 18, 19, "evaluation/", "metrics.py\nbaselines.py\n(EM, F1, coverage,\nhallucination, AUROC)", "#f7f7f7")
    pkg(82, 19, 17.5, 19, "visualization/", "plots.py\ngenerate_architecture\n_diagram.py", "#f7f7f7")
    pkg(16, 1, 31, 13.5, "results/", "comparison, ablation,\ncalibration, CV, generator JSON\n+ run.log", "#ffffff")
    pkg(54, 1, 30, 13.5, "app.py (Streamlit)", "interactive dashboard over\nresults/ and figures/", "#ffffff")
    for xc in (9.75, 30.25, 51.25, 71.5, 90.75):
        ax.add_patch(FancyArrowPatch((50, 42.7), (xc, 38.3), arrowstyle="-|>", mutation_scale=7,
                                     lw=0.7, color="#222222"))
    ax.add_patch(FancyArrowPatch((50, 18.7), (31.5, 14.8), arrowstyle="-|>", mutation_scale=7, lw=0.7, color="#222222"))
    ax.add_patch(FancyArrowPatch((47.3, 7.8), (53.7, 7.8), arrowstyle="-|>", mutation_scale=7, lw=0.7, color="#222222"))
    save(fig, "fig_modules.png")


def fig_eval_pipeline():
    steps = ["1. Load SQuAD 2.0\n(11,873 Q, 1,204 P)", "2. Build FAISS\n+ BM25 indices",
             "3. Retrieve top-5\nfor every query", "4. Extract 8-D\nfeatures",
             "5. Train LR,\n5-fold CV", "6. Calibration\n(ECE, Brier)",
             "7. Pre-generate LLM\nanswers (8 workers)", "8. Run 4 baselines\n+ ASCP-RAG",
             "9. Feature &\nclassifier ablation", "10-11. Figures\n+ JSON results"]
    fig, ax = plt.subplots(figsize=(6.3, 1.9))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 30)
    ax.axis("off")
    for i, s in enumerate(steps):
        r, c = divmod(i, 5)
        x = 1 + c * 20
        y = 17 - r * 15
        ax.add_patch(FancyBboxPatch((x, y), 16.5, 11, boxstyle="round,pad=0.3,rounding_size=1",
                                    fc="#f2f2f2" if r == 0 else "#e6e6e6", ec="#222222", lw=0.7))
        ax.text(x + 8.25, y + 5.5, s, ha="center", va="center", fontsize=6.6)
        if c < 4:
            ax.add_patch(FancyArrowPatch((x + 16.9, y + 5.5), (x + 20.1, y + 5.5),
                                         arrowstyle="-|>", mutation_scale=6, lw=0.7, color="#222222"))
    ax.add_patch(FancyArrowPatch((89.25, 16.7), (9.25, 13.3), arrowstyle="-|>", mutation_scale=6,
                                 lw=0.7, color="#222222", connectionstyle="arc3,rad=0.05"))
    save(fig, "fig_eval_pipeline.png")


def fig_timeline():
    import datetime as dt
    rows = [
        ("Review 3: system design & initial implementation", dt.date(2026, 9, 14), dt.date(2026, 9, 19)),
        ("Review 4: baselines & 200-query benchmark", dt.date(2026, 9, 20), dt.date(2026, 10, 3)),
        ("Review 5: evaluation & optimisation", dt.date(2026, 10, 4), dt.date(2026, 10, 24)),
        ("Full SQuAD 2.0 evaluation run (run.log)", dt.date(2026, 10, 30), dt.date(2026, 10, 31)),
        ("Review 6 / end-term: report & demonstration", dt.date(2026, 10, 25), dt.date(2026, 11, 20)),
    ]
    fig, ax = plt.subplots(figsize=(6.3, 1.8))
    base = dt.date(2026, 9, 10)
    for i, (lab, a, b) in enumerate(rows[::-1]):
        ax.barh(i, (b - a).days + 1, left=(a - base).days, color=GREYS[i % 4 + 1] if i != 1 else "#000000",
                edgecolor="#222222", lw=0.5, height=0.55)
        ax.text((b - base).days + 2, i, f"{a:%d %b} - {b:%d %b}", va="center", fontsize=6.3)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=6.8)
    ticks = [dt.date(2026, 9, 14), dt.date(2026, 10, 1), dt.date(2026, 10, 15), dt.date(2026, 11, 1), dt.date(2026, 11, 15)]
    ax.set_xticks([(t - base).days for t in ticks])
    ax.set_xticklabels([f"{t:%d %b}" for t in ticks])
    ax.set_xlim(0, 85)
    save(fig, "fig_timeline.png")


def copy_pipeline_figures():
    """ROC/PR and reliability figures were produced by main.py from the real
    labels and calibrated scores; they are reused unchanged."""
    for name in ("fig_roc_pr_curves.png", "fig_reliability_diagram.png"):
        shutil.copy(os.path.join(ROOT, "figures", name), os.path.join(FIG, name))
        print("  copied", name)


if __name__ == "__main__":
    fig_architecture()
    fig_main_comparison()
    fig_tradeoff()
    fig_cascade()
    fig_decomposition()
    fig_classifiers()
    fig_features()
    fig_feature_stats()
    fig_tokens()
    fig_modules()
    fig_eval_pipeline()
    fig_timeline()
    copy_pipeline_figures()
