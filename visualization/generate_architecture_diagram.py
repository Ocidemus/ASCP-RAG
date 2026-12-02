"""
Generate Publication-Ready Detailed System Architecture Diagram for ASCP-RAG
Precision layout with zero text overlaps, rich mathematical formulas,
explicit decision conditions, polyline routing, and professional IEEE color palette.
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

def create_detailed_architecture_diagram():
    # Setup Figure with wide landscape aspect ratio (24x15 inches at 300 DPI)
    fig = plt.figure(figsize=(24, 15), dpi=300, facecolor='#FFFFFF')
    ax = fig.add_subplot(111)
    ax.set_xlim(0, 24)
    ax.set_ylim(0, 15)
    ax.axis('off')

    # Color Palette - Professional Academic Journal Theme
    C_BG_CONTAINER_1 = '#F8FAFC'  # Slate-50
    C_BORDER_CONT_1  = '#94A3B8'  # Slate-400
    C_TITLE_CONT_1   = '#0F172A'

    C_BG_CONTAINER_2 = '#F0FDF4'  # Emerald-50
    C_BORDER_CONT_2  = '#86EFAC'  # Emerald-300
    C_TITLE_CONT_2   = '#064E3B'

    C_BG_CONTAINER_3 = '#FAF5FF'  # Purple-50
    C_BORDER_CONT_3  = '#D8B4FE'  # Purple-300
    C_TITLE_CONT_3   = '#581C87'

    C_BG_CONTAINER_4 = '#FFF1F2'  # Rose-50
    C_BORDER_CONT_4  = '#FECDD3'  # Rose-300
    C_TITLE_CONT_4   = '#881337'

    # Helper: draw rounded container (swimlane)
    def draw_container(x, y, w, h, bg, border, title, title_color):
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.25",
                             facecolor=bg, edgecolor=border, linewidth=1.8, zorder=1)
        ax.add_patch(box)
        # Title banner pill
        tb = FancyBboxPatch((x + 0.3, y + h - 0.58), w - 0.6, 0.48,
                            boxstyle="round,pad=0.03,rounding_size=0.12",
                            facecolor='#FFFFFF', edgecolor=border, linewidth=1.2, zorder=2)
        ax.add_patch(tb)
        ax.text(x + w / 2, y + h - 0.34, title, ha='center', va='center',
                fontsize=11.5, fontweight='bold', color=title_color, zorder=3)

    # Helper: draw element box
    def draw_box(x, y, w, h, title, lines, facecolor, edgecolor, title_color='#0F172A',
                 text_color='#334155', title_size=10.5, text_size=8.6, zorder=4):
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                             facecolor=facecolor, edgecolor=edgecolor, linewidth=1.4, zorder=zorder)
        ax.add_patch(box)
        if title:
            ax.text(x + w/2, y + h - 0.28, title, ha='center', va='center',
                    fontsize=title_size, fontweight='bold', color=title_color, zorder=zorder+1)
        
        # Render lines of text
        n = len(lines)
        if n > 0:
            start_y = y + h - 0.62 if title else y + h - 0.28
            step = (h - 0.72) / max(n, 1) if title else (h - 0.48) / max(n, 1)
            step = min(step, 0.34)
            for i, line in enumerate(lines):
                ax.text(x + w/2, start_y - i * step, line, ha='center', va='center',
                        fontsize=text_size, color=text_color, zorder=zorder+1)

    # Helper: draw single arrow
    def draw_arrow(x1, y1, x2, y2, color='#334155', lw=1.6, style="->", rad=0.0,
                   linestyle='-', zorder=6):
        conn = f"arc3,rad={rad}"
        arrow = FancyArrowPatch((x1, y1), (x2, y2),
                                connectionstyle=conn,
                                arrowstyle=style,
                                mutation_scale=13,
                                color=color,
                                linewidth=lw,
                                linestyle=linestyle,
                                zorder=zorder)
        ax.add_patch(arrow)

    # Helper: draw multi-segment polyline path with clean ending arrowhead and optional label
    def draw_polyline(points, color='#334155', lw=1.6, linestyle='-', arrow=True,
                      label=None, lbl_pos=None, lbl_bg='#FFFFFF', lbl_color='#1E293B',
                      lbl_size=8.5, zorder=6):
        for i in range(len(points) - 1):
            p1 = points[i]
            p2 = points[i+1]
            is_last = (i == len(points) - 2)
            style = "->" if (is_last and arrow) else "-"
            draw_arrow(p1[0], p1[1], p2[0], p2[1], color=color, lw=lw,
                       style=style, linestyle=linestyle, zorder=zorder)
            
        if label and lbl_pos:
            bbox_props = dict(boxstyle='round,pad=0.25', facecolor=lbl_bg,
                              edgecolor=color, linewidth=1.0, alpha=0.96)
            ax.text(lbl_pos[0], lbl_pos[1], label, ha='center', va='center',
                    fontsize=lbl_size, fontweight='bold', color=lbl_color,
                    bbox=bbox_props, zorder=zorder+2)

    # =========================================================================
    # HEADER BANNER
    # =========================================================================
    header_box = FancyBboxPatch((0.5, 13.8), 23.0, 1.0, boxstyle="round,pad=0.05,rounding_size=0.15",
                                facecolor='#0F172A', edgecolor='#1E293B', linewidth=1.5, zorder=2)
    ax.add_patch(header_box)
    ax.text(12.0, 14.45, "ASCP-RAG: Complete System Architecture",
            ha='center', va='center', fontsize=18, fontweight='bold', color='#FFFFFF', zorder=3)
    ax.text(12.0, 14.05,
            "Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation with Cascaded Gating & Hallucination Guard",
            ha='center', va='center', fontsize=10.5, color='#94A3B8', zorder=3)

    # =========================================================================
    # FOUR MAJOR CONTAINERS (SWIMLANES)
    # =========================================================================
    # Phase 1: Hybrid Retrieval & 8-D Features (x: 0.5 -> 5.6, w=5.1)
    draw_container(0.5, 0.4, 5.1, 13.1,
                   C_BG_CONTAINER_1, C_BORDER_CONT_1,
                   "PHASE 1: RETRIEVAL & EXTRACTION", C_TITLE_CONT_1)

    # Phase 2: Cascaded Sufficiency Gate (x: 6.2 -> 11.9, w=5.7)
    draw_container(6.2, 0.4, 5.7, 13.1,
                   C_BG_CONTAINER_2, C_BORDER_CONT_2,
                   "PHASE 2: CASCADED SUFFICIENCY GATE", C_TITLE_CONT_2)

    # Phase 3: Compression & Generation (x: 12.7 -> 17.5, w=4.8)
    draw_container(12.7, 0.4, 4.8, 13.1,
                   C_BG_CONTAINER_3, C_BORDER_CONT_3,
                   "PHASE 3: COMPRESSION & GENERATION", C_TITLE_CONT_3)

    # Phase 4: Groundedness Guard & Outcomes (x: 18.2 -> 23.5, w=5.3)
    draw_container(18.2, 0.4, 5.3, 13.1,
                   C_BG_CONTAINER_4, C_BORDER_CONT_4,
                   "PHASE 4: GROUNDEDNESS & OUTCOMES", C_TITLE_CONT_4)

    # =========================================================================
    # PHASE 1 ELEMENTS
    # =========================================================================
    # 1. User Query
    draw_box(0.8, 11.7, 4.5, 0.9,
             "Input User Query $q$",
             ["Natural Language Question / Retrieval Prompt"],
             facecolor='#E0F2FE', edgecolor='#0284C7', title_color='#0369A1')

    # 2. Dual Retrieval Paths
    draw_box(0.8, 9.9, 2.15, 1.25,
             "Dense Retrieval",
             ["all-MiniLM-L6-v2 (384-d)",
              "FAISS IndexFlatIP (Cosine)",
              r"$s_{\mathrm{dense}} = \cos(q, d_i)$"],
             facecolor='#EFF6FF', edgecolor='#3B82F6', title_color='#1D4ED8', text_size=7.8)

    draw_box(3.15, 9.9, 2.15, 1.25,
             "Sparse Retrieval",
             ["BM25Okapi Exact Match",
              "Token Inverted Index",
              r"$s_{\mathrm{sparse}} = \mathrm{BM25}(q, d_i)$"],
             facecolor='#EFF6FF', edgecolor='#3B82F6', title_color='#1D4ED8', text_size=7.8)

    draw_polyline([(1.87, 11.7), (1.87, 11.15)], color='#0284C7')
    draw_polyline([(4.22, 11.7), (4.22, 11.15)], color='#0284C7')

    # 3. Reciprocal Rank Fusion
    draw_box(0.8, 8.2, 4.5, 1.2,
             "Reciprocal Rank Fusion (RRF)",
             [r"$\mathrm{RRF}(d) = \sum_{m \in \{\mathrm{dense}, \mathrm{sparse}\}} \frac{1}{60 + \mathrm{rank}_m(d)}$",
              r"Unified Ranking $\longrightarrow$ Candidate Chunks $C_t = \{d_1, d_2, \dots, d_k\}$"],
             facecolor='#DBEAFE', edgecolor='#1E40AF', title_color='#1E3A8A', text_size=8.0)

    draw_polyline([(1.87, 9.9), (1.87, 9.4)], color='#3B82F6')
    draw_polyline([(4.22, 9.9), (4.22, 9.4)], color='#3B82F6')

    # 4. 8-D Feature Extraction
    features_lines = [
        r"$\bullet\ f_1 = \max_{i}\ \cos(q, d_i)$  —  Max Semantic Similarity",
        r"$\bullet\ f_2 = \frac{1}{k}\sum_{i=1}^k \cos(q, d_i)$  —  Mean Semantic Similarity",
        r"$\bullet\ f_3 = s_1 - s_2$  —  Top-1 vs. Top-2 Similarity Margin Gap",
        r"$\bullet\ f_4 = |Q \cap D| / |Q|$  —  Lexical Query Term Coverage",
        r"$\bullet\ f_5 = |E_q \cap E_D| / |E_q|$  —  Named Entity Overlap Ratio",
        r"$\bullet\ f_6 = \frac{2}{k(k-1)}\sum_{i<j}\cos(d_i, d_j)$  —  Doc Consistency",
        r"$\bullet\ f_7 = -\sum p_i \log p_i / \log k$  —  Retrieval Softmax Entropy",
        r"$\bullet\ f_8 = \frac{1}{2}(\rho_{\mathrm{Spearman}} + 1)$  —  Dense-BM25 Agreement",
    ]
    draw_box(0.8, 0.7, 4.5, 7.0,
             r"8-D Sufficiency Vector $\mathbf{f}(q, C_t) \in \mathbb{R}^8$",
             features_lines,
             facecolor='#EEF2FF', edgecolor='#4F46E5', title_color='#3730A3', text_size=8.2)

    draw_polyline([(3.05, 8.2), (3.05, 7.7)], color='#1E40AF')

    # =========================================================================
    # PHASE 2 ELEMENTS (CASCADED SUFFICIENCY GATE)
    # =========================================================================
    # Stage 1: Statistical Gate
    draw_box(6.45, 10.4, 5.2, 2.1,
             "Stage 1: Calibrated Statistical Gate",
             ["Lightweight Pre-Generation Sufficiency Gating",
              "Model: Logistic Regression + Platt Scaling Calibration",
              r"Formula: $P_1 = \sigma(\mathbf{w}^T \mathbf{f} + b) = \frac{1}{1 + e^{-(\mathbf{w}^T \mathbf{f} + b)}}$",
              r"Thresholds: $\tau_{\mathrm{low}} = 0.35, \quad \tau_{\mathrm{high}} = 0.60$"],
             facecolor='#ECFDF5', edgecolor='#059669', title_color='#065F46', text_size=8.5)

    # Route Feature Vector from Phase 1 into Stage 1 (clean path at x=5.75, badge on horizontal entry at 6.1)
    draw_polyline([(5.3, 6.8), (5.75, 6.8), (5.75, 11.45), (6.45, 11.45)],
                  color='#4F46E5', lw=1.8,
                  label=r"$\mathbf{f} \in \mathbb{R}^8$", lbl_pos=(6.1, 11.45),
                  lbl_bg='#EEF2FF', lbl_color='#3730A3')

    # Stage 2: Cross-Encoder Verification
    draw_box(6.45, 7.5, 5.2, 2.1,
             "Stage 2: Cross-Encoder Verification",
             ["Fine-Grained Token Interaction Verification",
              "Model: ms-marco-MiniLM-L-6-v2 Cross-Attention",
              r"Formula: $S_2 = \alpha \cdot P_1 + (1 - \alpha) \cdot \mathrm{CE}(q, d_{\mathrm{top}}), \quad \alpha = 0.5$",
              r"Operating Calibrated Threshold: $\mathbf{\tau_{\mathrm{mid}} = 0.48}$"],
             facecolor='#F0FDF4', edgecolor='#10B981', title_color='#047857', text_size=8.5)

    # Arrow Stage 1 -> Stage 2 (Ambiguous Zone)
    draw_polyline([(9.05, 10.4), (9.05, 9.6)],
                  color='#D97706', lw=1.8,
                  label=r"Ambiguous: $0.35 \leq P_1 < 0.60$", lbl_pos=(9.05, 10.0),
                  lbl_bg='#FEF3C7', lbl_color='#B45309')

    # Stage 3: Progressive Retrieval Loop (Container & Content)
    stage3_box = FancyBboxPatch((6.45, 0.7), 5.2, 5.9, boxstyle="round,pad=0.05,rounding_size=0.15",
                                facecolor='#FFFBEB', edgecolor='#F59E0B', linewidth=1.5, zorder=3)
    ax.add_patch(stage3_box)
    ax.text(9.05, 6.3, r"Stage 3: Progressive Retrieval Loop ($t = 1 \dots T_{\max} = 3$)",
            ha='center', va='center', fontsize=10.5, fontweight='bold', color='#B45309', zorder=4)

    # Stage 3 sub-boxes
    draw_box(6.7, 4.7, 4.7, 1.3,
             "Iterative Query Rewriting",
             [r"$t=1$: Entity-focused (expand Named Entities)",
              r"$t=2$: Information Gap (identify missing query terms)",
              r"$t=3$: Synonym expansion & contextual paraphrase"],
             facecolor='#FEF3C7', edgecolor='#D97706', title_color='#92400E', text_size=7.8)

    draw_box(6.7, 3.1, 4.7, 1.2,
             "Expanded Re-Retrieval & Merging",
             [r"Increment Document Budget: $k \leftarrow k + \Delta k$",
              r"Candidate Chunks Expanded: $k \in \{3 \to 5 \to 7\}$",
              r"Re-compute Hybrid RRF with Expanded Pool"],
             facecolor='#FEF3C7', edgecolor='#D97706', title_color='#92400E', text_size=7.8)

    draw_box(6.7, 1.1, 4.7, 1.6,
             "Re-Extraction & Re-Classification",
             [r"Re-extract 8-D Features: $\mathbf{f}^{(t)} = f(q^{(t)}, C^{(t)})$",
              r"Evaluate Calibrated Score: $P^{(t)} = \sigma(\mathbf{w}^T \mathbf{f}^{(t)} + b)$",
              r"$\bullet$ If $P^{(t)} \geq 0.60 \longrightarrow$ Break & Proceed to Phase 3",
              r"$\bullet$ If $t < 3 \longrightarrow$ Increment $t \leftarrow t + 1$ & Re-loop"],
             facecolor='#FEF3C7', edgecolor='#D97706', title_color='#92400E', text_size=7.8)

    # Connect Stage 2 -> Stage 3
    draw_polyline([(9.05, 7.5), (9.05, 6.6)],
                  color='#DC2626', lw=1.8,
                  label=r"Insufficient: $S_2 < 0.48$", lbl_pos=(9.05, 7.05),
                  lbl_bg='#FEE2E2', lbl_color='#B91C1C')

    # Internal Stage 3 flow
    draw_polyline([(9.05, 4.7), (9.05, 4.3)], color='#D97706')
    draw_polyline([(9.05, 3.1), (9.05, 2.7)], color='#D97706')

    # Feedback Loop inside Stage 3 (clean polyline)
    draw_polyline([(11.4, 1.9), (11.55, 1.9), (11.55, 5.35), (11.4, 5.35)],
                  color='#D97706', lw=1.5,
                  label=r"Next $t \leq 3$", lbl_pos=(11.55, 3.6),
                  lbl_bg='#FEF3C7', lbl_color='#92400E')

    # =========================================================================
    # PHASE 3 ELEMENTS (COMPRESSION & GENERATION)
    # =========================================================================
    # Context Compression Engine
    draw_box(12.9, 7.5, 4.4, 4.8,
             "Context Compression Engine",
             ["Sentence-Level Relevance Filtering",
              r"$\mathrm{Rel}(s) = 0.4 \cdot \mathrm{Jaccard}(s, q) + 0.6 \cdot \mathrm{Coverage}(s, q)$",
              "",
              "Redundancy Filter",
              r"Cosine Similarity $\leq 0.85$ between selected sentences",
              "",
              "Budget Enforcement",
              r"Strict Budget Limit: $\leq 512$ tokens",
              "",
              r"Output: Condensed Context $\widetilde{C}$",
              "(Preserves answer spans, purges noise)"],
             facecolor='#F5F3FF', edgecolor='#7C3AED', title_color='#5B21B6', text_size=8.2)

    # Fast-Forward Arrows from Sufficiency Gates into Compression:
    # 1. From Stage 1 (P1 >= 0.60)
    draw_polyline([(11.65, 11.45), (12.9, 11.45)],
                  color='#059669', lw=2.0,
                  label=r"Confident: $P_1 \geq 0.60$", lbl_pos=(12.28, 11.45),
                  lbl_bg='#D1FAE5', lbl_color='#065F46')

    # 2. From Stage 2 (S2 >= 0.48)
    draw_polyline([(11.65, 8.55), (12.9, 8.55)],
                  color='#059669', lw=2.0,
                  label=r"Sufficient: $S_2 \geq 0.48$", lbl_pos=(12.28, 8.55),
                  lbl_bg='#D1FAE5', lbl_color='#065F46')

    # 3. From Stage 3 (P(t) >= 0.60)
    draw_polyline([(11.65, 1.4), (12.35, 1.4), (12.35, 7.8), (12.9, 7.8)],
                  color='#059669', lw=2.0,
                  label=r"Resolved: $P^{(t)} \geq 0.60$", lbl_pos=(12.35, 4.6),
                  lbl_bg='#D1FAE5', lbl_color='#065F46')

    # Generative LLM
    draw_box(12.9, 1.5, 4.4, 4.8,
             "Generative Language Model",
             ["Instruction-Tuned Generator",
              "Model: Ollama Qwen2.5-3B-Instruct (Local)",
              "",
              "Inference Configuration",
              r"Prompt: Instructions + Context $\widetilde{C}$ + Query $q$",
              r"Deterministic: Temperature = 0.1, Top-p = 0.9",
              r"Average Generation Tokens: 313 tokens",
              "",
              r"$\longrightarrow$ Candidate Answer $A$"],
             facecolor='#EDE9FE', edgecolor='#6D28D9', title_color='#4C1D95', text_size=8.2)

    # Arrow Compression -> LLM
    draw_polyline([(15.1, 7.5), (15.1, 6.3)],
                  color='#7C3AED', lw=2.0,
                  label=r"Clean Context $\widetilde{C} \leq 512$", lbl_pos=(15.1, 6.9),
                  lbl_bg='#F5F3FF', lbl_color='#5B21B6')

    # =========================================================================
    # PHASE 4 ELEMENTS (HALLUCINATION GUARD & TERMINAL OUTCOMES)
    # =========================================================================
    # Step 9: Groundedness Guard
    draw_box(18.4, 7.5, 4.9, 4.8,
             "Step 9: Hallucination Guard",
             ["Post-Generation Factual Verification",
              "",
              "Token Grounding Formula",
              r"$\mathrm{Overlap}(A, \widetilde{C}) = \frac{|V(A) \cap V(\widetilde{C})|}{|V(A)|}$",
              "",
              r"Operating Threshold: $\mathrm{Overlap} \geq 30\%$",
              r"Named Entity Preservation & Non-Empty Check",
              "",
              r"Decision: Pass $\longrightarrow$ Grounded Answer",
              r"Fail $\longrightarrow$ Trigger Abstention"],
             facecolor='#FFE4E6', edgecolor='#E11D48', title_color='#9F1239', text_size=8.2)

    # Arrow LLM -> Guard (clean path in gutter x=17.75)
    draw_polyline([(17.3, 3.9), (17.75, 3.9), (17.75, 9.9), (18.4, 9.9)],
                  color='#6D28D9', lw=2.0,
                  label=r"Candidate $A$", lbl_pos=(17.75, 6.9),
                  lbl_bg='#EDE9FE', lbl_color='#4C1D95')

    # Terminal Outcome 1: Reliable Answer Output
    draw_box(18.4, 4.2, 4.9, 2.5,
             "SUCCESS: Reliable Output Answer",
             [r"$\checkmark$ Factual, contextually grounded response returned",
              r"$\checkmark$ Validated against ground truth SQuAD 2.0 answers",
              r"Exact Match: 54.7% | F1 Score: 58.1%",
              r"Hallucination Rate: 35.61% (Decisively Lowest)",
              r"Operational Latency: 934 ms | Tokens: 313"],
             facecolor='#15803D', edgecolor='#14532D', title_color='#FFFFFF',
             text_color='#F0FDF4', text_size=8.4)

    # Terminal Outcome 2: Calibrated Selective Abstention
    draw_box(18.4, 0.8, 4.9, 2.6,
             "CALIBRATED ABSTENTION",
             [r'"I do not have sufficient reliable information."',
              r"$\bullet$ Stage 1 Abstention: Low feature confidence ($P_1 < 0.35$)",
              r"$\bullet$ Stage 3 Abstention: Query rewrite budget exhausted",
              r"$\bullet$ Guard Abstention: Hallucination prevented (< 30% overlap)",
              r"Zero Hallucination Penalty on Unanswerable Queries"],
             facecolor='#991B1B', edgecolor='#7F1D1D', title_color='#FFFFFF',
             text_color='#FEF2F2', text_size=8.4)

    # Connect Guard -> Success
    draw_polyline([(20.85, 7.5), (20.85, 6.7)],
                  color='#15803D', lw=2.2,
                  label=r"Grounded: $\geq 30\%$", lbl_pos=(20.85, 7.1),
                  lbl_bg='#DCFCE7', lbl_color='#166534')

    # Connect Guard -> Abstain (when hallucinated, clean path in gutter x=18.1)
    draw_polyline([(18.4, 8.4), (18.1, 8.4), (18.1, 2.1), (18.4, 2.1)],
                  color='#DC2626', lw=1.6,
                  label=r"Guard Reject", lbl_pos=(18.1, 5.25),
                  lbl_bg='#FEE2E2', lbl_color='#991B1B')

    # =========================================================================
    # ABSTENTION ROUTING BUS (STAGE 1 & STAGE 3)
    # =========================================================================
    # 1. From Stage 1 early exit (P1 < 0.35)
    # Uses the distinct gutter x=6.0, dropping down to lower channel y=0.55
    draw_polyline([(6.45, 10.9), (6.0, 10.9), (6.0, 0.55), (18.9, 0.55), (18.9, 0.8)],
                  color='#DC2626', lw=1.6, linestyle='--',
                  label=r"Stage 1 Insufficient ($P_1 < 0.35$)", lbl_pos=(11.5, 0.55),
                  lbl_bg='#FEE2E2', lbl_color='#991B1B')

    # 2. From Stage 3 budget exhausted (t=3 and P(t) < 0.60)
    draw_polyline([(11.65, 0.95), (18.4, 0.95)],
                  color='#DC2626', lw=1.6, linestyle='--',
                  label=r"Budget Exhausted ($t=3$)", lbl_pos=(15.0, 0.95),
                  lbl_bg='#FEE2E2', lbl_color='#991B1B')

    # Save to all target figure directories
    out_paths = [
        r"s:\research_paper_1\ascp_rag_final\figures\fig_detailed_architecture.png",
        r"s:\research_paper_1\ieee_paper\figures\fig_detailed_architecture.png",
        r"s:\research_paper_1\ieee_paper\figures\fig_system_architecture.png"
    ]

    for p in out_paths:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        fig.savefig(p, dpi=300, bbox_inches='tight', facecolor='#FFFFFF')
        print(f"Saved architecture diagram to: {p}")

    plt.close(fig)

if __name__ == '__main__':
    create_detailed_architecture_diagram()
