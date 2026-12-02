# ASCP-RAG Figure Inventory & Visual Assets Audit

This document provides a systematic inventory of all 11 publication-ready visual assets generated, verified, and embedded in the IEEE journal manuscript: **"ASCP-RAG: Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation for Hallucination Mitigation"**.

All figures are rendered at **300 DPI** using the Matplotlib Agg backend, adhering to IEEE visual publication guidelines (Times-compatible typography, distinct color palettes, high contrast, non-overlapping labels, and tight bounding boxes).

---

## 1. Visual Assets Summary Table

| ID | Filename | Resolution (px) | DPI | Layout Scope | Target Manuscript Section | Description / Key Takeaway |
|:---|:---|:---:|:---:|:---:|:---|:---|
| **Fig. 1** | `fig_detailed_architecture.png` | 5640 × 3525 | 300 | Page-Wide (6.85 in) | **Section VI: System Architecture & Design** | 4-swimlane end-to-end architecture diagram: Query Ingestion & Hybrid Retrieval, Tri-Stage Cascaded Sufficiency Gating, Progressive Retrieval Feedback Loop, and Context Compression with Generator Interface. Includes exact mathematical decision formulas. |
| **Fig. 2** | `fig_selective_metrics_stacked.png` | 1950 × 2850 | 300 | Single Column (3.35 in, Stacked 2×1) | **Section XII: Comparative Analysis** | Vertically stacked selective prediction analysis: (top) Selective Exact Match vs. Coverage curve; (bottom) Selective F1 vs. Selective Risk trajectory across confidence thresholds. |
| **Fig. 3** | `fig_pareto_frontier.png` | 2812 × 1915 | 300 | Single Column (3.35 in) | **Section XII: Comparative Analysis** | Empirical Pareto frontier mapping Hallucination Rate (%) against F1 Score (%) across all systems. ASCP-RAG occupies the dominant upper-left Pareto-optimal operating point. |
| **Fig. 4** | `fig_risk_coverage.png` | 2812 × 1915 | 300 | Single Column (3.35 in) | **Section XII: Risk-Coverage Analysis** | Empirical risk-coverage profile demonstrating monotonic reduction in selective error as coverage decreases, establishing safe operating bounds for high-stakes deployment. |
| **Fig. 5** | `fig_feature_importance.png` | 3109 × 1765 | 300 | Single Column (3.35 in) | **Section XIII: Ablation Studies** | Horizontal coefficient importance plot of the 8 retrieval-side sufficiency features, highlighting the dominance of dense semantic similarities and retrieval entropy. |
| **Fig. 6** | `fig_ablation_study.png` | 3409 × 1765 | 300 | Single Column (3.35 in) | **Section XIII: Feature Ablation** | Feature omission ablation impact showing the AUROC degradation resulting from the removal of individual features from the 8-dimensional sufficiency vector. |
| **Fig. 7** | `fig_classifier_comparison.png` | 2212 × 1614 | 300 | Single Column (3.35 in) | **Section XIII: Classifier Ablation** | Multi-metric comparative evaluation of three classifier backends (Logistic Regression, Random Forest, Gradient Boosting) showing Logistic Regression's superior calibration and AUROC. |
| **Fig. 8** | `fig_cascade_distribution_stacked.png` | 2100 × 3000 | 300 | Single Column (3.35 in, Stacked 2×1) | **Section XIV: Cascaded Stage Breakdown** | Vertically stacked distribution of query resolutions across cascade tiers: (top) Stage routing percentage donut chart; (bottom) Query volume allocation across Stage 1 Statistical Gate (36.6%), Stage 2 Cross-Encoder (35.8%), and Stage 3 Progressive Loop (27.6%). |
| **Fig. 9** | `fig_reliability_diagram.png` | 2212 × 1766 | 300 | Single Column (3.35 in) | **Section XIV: Calibration Quality** | Probability reliability diagram showing empirical accuracy versus predicted confidence for the Platt-calibrated sufficiency gate ($ECE = 0.0094$, Brier score = 0.2349). |
| **Fig. 10** | `fig_roc_pr_curves_stacked.png` | 2100 × 3000 | 300 | Single Column (3.35 in, Stacked 2×1) | **Section XIV: Calibration & Discriminative Power** | Vertically stacked discriminative power curves: (top) Receiver Operating Characteristic (AUROC = 0.6412); (bottom) Precision-Recall curve (AUPRC = 0.6215) for sufficiency classification on 11,873 instances. |
| **Fig. 11** | `fig_latency_tokens.png` | 3414 × 1765 | 300 | Page-Wide (6.85 in) | **Section XV: Computational Complexity & Economics** | Dual-axis computational efficiency profile comparing end-to-end response latency (ms) and token consumption across all five architectures. ASCP-RAG achieves 934 ms and 312.7 tokens per query. |

---

## 2. Technical Quality & Typography Audit

- **Figure Layout Enhancements**:
  - `fig_main_comparison.png` has been removed as Table II already presents the complete 11,873 query benchmark results in formal IEEE table format.
  - Figs. 2, 8, and 10 employ vertically stacked (2×1) layouts to ensure maximum clarity and legibility when rendered within standard single-column boundaries (3.35 inches).
  - Fig. 11 is placed in full-width page-spanning layout (6.85 inches) to ensure both latency and token bars and labels are prominently visible.
- **Color Contrast & Accessibility**: All plots employ color palettes optimized for scientific publications (deep blue `#1f77b4`, forest green `#2ca02c`, safety orange `#ff7f0e`, crimson red `#d62728`, and muted charcoal `#333333`). All lines and markers maintain high contrast against pure white backgrounds (`#ffffff`).
- **Label & Font Verification**: Font sizes conform to standard IEEE specifications: axis titles at 11–12 pt, tick labels at 9–10 pt, legends at 9–10 pt, and annotations at 9 pt. No text elements clip or overlap with plotted curves, data bars, or figure boundaries.
- **DPI and Raster Integrity**: All images have an embedded DPI metadata of 300.0, ensuring high print fidelity in 600 DPI and 1200 DPI production pipelines.
