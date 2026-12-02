"""
Script to re-render all publication figures using the latest non-overlapping
and consistent plotting functions from ascp_rag_final.visualization.plots.
"""

import json
import os
import sys

# Ensure project root is in sys.path
BASE_DIR = r"s:\research_paper_1"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ascp_rag_final.visualization import plots as viz

RESULTS_DIR = r"s:\research_paper_1\ascp_rag_final\results"
FIGURES_DIR = r"s:\research_paper_1\ascp_rag_final\figures"

def main():
    print("Loading evaluation results...")
    with open(os.path.join(RESULTS_DIR, "comparison_results.json")) as f:
        all_results = json.load(f)

    with open(os.path.join(RESULTS_DIR, "ablation_results.json")) as f:
        ablation_results = json.load(f)

    with open(os.path.join(RESULTS_DIR, "classifier_cv_metrics.json")) as f:
        cv_m = json.load(f)

    with open(os.path.join(RESULTS_DIR, "feature_importance.json")) as f:
        importance = json.load(f)

    # Parse stage counts as integers
    raw_stage_counts = all_results.get("ASCP-RAG", {}).get("stage_distribution", {"1": 4341, "2": 5230, "3": 2302})
    stage_counts = {int(k): int(v) for k, v in raw_stage_counts.items()}

    print(f"Target figures directory: {FIGURES_DIR}")
    os.makedirs(FIGURES_DIR, exist_ok=True)

    figures = [
        ("Main Comparison",       lambda: viz.plot_main_comparison(all_results, FIGURES_DIR)),
        ("Selective Metrics",     lambda: viz.plot_selective_metrics(all_results, FIGURES_DIR)),
        ("Latency & Tokens",      lambda: viz.plot_latency_tokens(all_results, FIGURES_DIR)),
        ("Ablation Study",        lambda: viz.plot_ablation_study(ablation_results, cv_m["auroc"], FIGURES_DIR)),
        ("Classifier Comparison", lambda: viz.plot_classifier_comparison(ablation_results, FIGURES_DIR)),
        ("Cascade Distribution",  lambda: viz.plot_cascade_distribution(stage_counts, FIGURES_DIR)),
        ("Feature Importance",    lambda: viz.plot_feature_importance(importance, FIGURES_DIR)),
        ("Pareto Frontier",       lambda: viz.plot_pareto_frontier(all_results, FIGURES_DIR)),
        ("Risk-Coverage Curve",   lambda: viz.plot_risk_coverage_curve(all_results, FIGURES_DIR)),
        ("Summary Table",         lambda: viz.plot_summary_table(all_results, FIGURES_DIR)),
    ]

    success_count = 0
    for fig_name, fn in figures:
        try:
            path = fn()
            print(f"  [OK] {fig_name:<26} -> {os.path.basename(path)}")
            success_count += 1
        except Exception as e:
            print(f"  [ERROR] {fig_name:<24} -> {e}")
            import traceback
            traceback.print_exc()

    print(f"\nRendered {success_count}/{len(figures)} figures successfully.")

if __name__ == "__main__":
    main()
