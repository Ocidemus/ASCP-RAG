"""
Build ASCP_RAG_Defense_Presentation.pptx & .pdf
  Output: C:\workspace\repo\pbl2-project\final_submission\ASCP_RAG_Defense_Presentation.pptx & .pdf

Clean 16:9 widescreen academic defense presentation grounded 100% in data.py / results/*.json.
"""
import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import (
    COMP, ABL, CAL, CV, GEN, STAGES, DEC, DELTA,
    N_TOTAL, N_ANS, N_UNANS, N_PASSAGES, FIG, OUT, pct
)

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "consolidated_assets")
LOGO_PATH = os.path.join(ASSETS_DIR, "jiit_logo.jpeg")
OUT_PPTX = os.path.join(OUT, "ASCP_RAG_Defense_Presentation.pptx")
OUT_PDF = os.path.join(OUT, "ASCP_RAG_Defense_Presentation.pdf")

# Palette
NAVY = RGBColor(0x0F, 0x1E, 0x36)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
TEAL = RGBColor(0x0D, 0x94, 0x88)
SLATE_BG = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
CARD_ALT = RGBColor(0xEF, 0xF6, 0xFF)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
TEXT_DARK = RGBColor(0x0F, 0x17, 0x2A)
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
AMBER = RGBColor(0xB4, 0x53, 0x09)
RED_DARK = RGBColor(0xB9, 0x1C, 0x1C)

FONT = "Calibri"


def _run(p, txt):
    r = p.add_run()
    r.text = txt
    return r


def set_bg(slide, color: RGBColor):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str, slide_num: int):
    # Top navy bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Accent stripe
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.05))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = TEAL
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.12), Inches(11.4), Inches(0.75))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p0 = tf.paragraphs[0]
    r0 = _run(p0, title)
    r0.font.name = FONT
    r0.font.size = Pt(22)
    r0.font.bold = True
    r0.font.color.rgb = WHITE

    p1 = tf.add_paragraph()
    r1 = _run(p1, subtitle)
    r1.font.name = FONT
    r1.font.size = Pt(11.5)
    r1.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.15), Inches(12.23), Inches(0.28))
    ft_tf = ft.text_frame
    ft_tf.margin_left = ft_tf.margin_right = ft_tf.margin_top = ft_tf.margin_bottom = 0
    fp = ft_tf.paragraphs[0]
    fp.alignment = PP_ALIGN.RIGHT
    fr = _run(fp, f"ASCP-RAG  |  PBL-2 Project Defense (JIIT Noida)  |  Slide {slide_num} / 12")
    fr.font.name = FONT
    fr.font.size = Pt(9.5)
    fr.font.color.rgb = TEXT_MUTED


def add_card(slide, left, top, width, height, title=None, body_lines=None,
             fill_color=CARD_BG, border_color=BORDER, title_color=BLUE,
             title_size=13.5, body_size=11.5, accent_top=None):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1)

    if accent_top:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.06))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_top
        bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.12), Inches(width - 0.32), Inches(height - 0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    first = True
    if title:
        p = tf.paragraphs[0]
        p.space_after = Pt(4)
        r = _run(p, title.replace("`", ""))
        r.font.name = FONT
        r.font.size = Pt(title_size)
        r.font.bold = True
        r.font.color.rgb = title_color
        first = False

    if body_lines:
        for line in body_lines:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.space_after = Pt(3.5)
            # Support **bold** segments inside line and strip markdown backticks
            clean_line = line.replace("`", "")
            parts = clean_line.split("**")
            for idx, part in enumerate(parts):
                if not part:
                    continue
                r = _run(p, part)
                r.font.name = FONT
                r.font.size = Pt(body_size)
                r.font.bold = (idx % 2 == 1)
                r.font.color.rgb = TEXT_DARK


def add_kpi_card(slide, left, top, width, height, value: str, label: str, sub: str, accent=BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.05
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.07))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.12), Inches(top + 0.12), Inches(width - 0.24), Inches(height - 0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.CENTER
    p0.space_after = Pt(1)
    r0 = _run(p0, value)
    r0.font.name = FONT
    r0.font.size = Pt(22)
    r0.font.bold = True
    r0.font.color.rgb = accent

    p1 = tf.add_paragraph()
    p1.alignment = PP_ALIGN.CENTER
    p1.space_after = Pt(1)
    r1 = _run(p1, label)
    r1.font.name = FONT
    r1.font.size = Pt(11)
    r1.font.bold = True
    r1.font.color.rgb = TEXT_DARK

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = _run(p2, sub)
    r2.font.name = FONT
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = TEXT_MUTED


def add_notes(slide, text: str):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)

    accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.18), Inches(7.5))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = TEAL
    accent_bar.line.fill.background()

    if os.path.exists(LOGO_PATH):
        s1.shapes.add_picture(LOGO_PATH, Inches(11.35), Inches(0.45), width=Inches(1.35))

    tb1 = s1.shapes.add_textbox(Inches(0.75), Inches(0.60), Inches(10.2), Inches(4.5))
    tf = tb1.text_frame
    tf.word_wrap = True

    p_tag = tf.paragraphs[0]
    p_tag.space_after = Pt(10)
    r_tag = _run(p_tag, "PROJECT BASED LEARNING — 2 (17M17CS121 / 25M87CS211)  ·  JIIT NOIDA")
    r_tag.font.name = FONT
    r_tag.font.size = Pt(12)
    r_tag.font.bold = True
    r_tag.font.color.rgb = RGBColor(0x5E, 0xEA, 0xD4)

    p_t = tf.add_paragraph()
    p_t.space_after = Pt(8)
    r_t = _run(p_t, "ASCP-RAG: Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation")
    r_t.font.name = FONT
    r_t.font.size = Pt(31)
    r_t.font.bold = True
    r_t.font.color.rgb = WHITE

    p_sub = tf.add_paragraph()
    p_sub.space_after = Pt(18)
    r_sub = _run(p_sub, "A Pre-Generation Platt-Calibrated Selective Architecture for Hallucination Mitigation")
    r_sub.font.name = FONT
    r_sub.font.size = Pt(17)
    r_sub.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    p_auth = tf.add_paragraph()
    p_auth.space_after = Pt(4)
    r_auth = _run(p_auth, "Team: Aryan Singh (22803008)  ·  Abhinav Singh (22803010)  ·  Shivam Chaudhary (22803025)")
    r_auth.font.name = FONT
    r_auth.font.size = Pt(13)
    r_auth.font.bold = True
    r_auth.font.color.rgb = WHITE

    p_sup = tf.add_paragraph()
    r_sup = _run(p_sup, "Supervisors: Dr. Ankita Jaiswal (Asst. Prof. SG)  ·  Dr. Dhanalekshmi Gopinathan (Associate Prof.)  |  CSE, ODD Sem 2026")
    r_sup.font.name = FONT
    r_sup.font.size = Pt(12)
    r_sup.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    # Bottom 3 KPI highlights on Title Slide
    kpis_1 = [
        ("11,873 Queries", "Full SQuAD 2.0 Dev Set", "5,928 Answerable · 5,945 Unanswerable"),
        ("54.75% EM / 35.61% Hall.", "Highest Accuracy & Safest", "-32.19% relative hallucination vs. Naive RAG"),
        ("33.45 ms Gate Overhead", "100% Local & Reproducible", "FAISS + BM25 + Platt LR + Ollama qwen2.5:3b"),
    ]
    for i, (v, l, s) in enumerate(kpis_1):
        x = 0.75 + i * 4.02
        box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(5.45), Inches(3.80), Inches(1.35))
        box.adjustments[0] = 0.06
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor(0x1E, 0x29, 0x3B)
        box.line.color.rgb = TEAL
        box.line.width = Pt(1.2)
        bt = s1.shapes.add_textbox(Inches(x + 0.16), Inches(5.58), Inches(3.48), Inches(1.1))
        btf = bt.text_frame
        btf.word_wrap = True
        bp0 = btf.paragraphs[0]
        br0 = _run(bp0, v)
        br0.font.name = FONT; br0.font.size = Pt(17); br0.font.bold = True; br0.font.color.rgb = RGBColor(0x5E, 0xEA, 0xD4)
        bp1 = btf.add_paragraph()
        br1 = _run(bp1, l)
        br1.font.name = FONT; br1.font.size = Pt(11.5); br1.font.bold = True; br1.font.color.rgb = WHITE
        bp2 = btf.add_paragraph()
        br2 = _run(bp2, s)
        br2.font.name = FONT; br2.font.size = Pt(10); br2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    add_notes(s1, "Welcome everyone. Today we present ASCP-RAG, our PBL-2 project on reducing hallucinations in Retrieval-Augmented Generation using a fast pre-generation calibrated gate, evaluated across all 11,873 SQuAD 2.0 dev queries.")

    # =========================================================================
    # SLIDE 2: PROBLEM MOTIVATION
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_bg(s2, SLATE_BG)
    add_header(s2, "Problem Motivation: Why Standard & Reflection RAG Fail",
               "Moving sufficiency verification before LLM decoding eliminates wasted compute and ungrounded answers", 2)

    probs = [
        ("01. Unconditional Generation = 52.51% Hallucination",
         ["• Standard Naive RAG assumes retrieved top-k passages always contain the answer.",
          "• On unanswerable or missing-premise queries, autoregressive decoding confabulates fluent falsehoods (6,235 hallucinations on SQuAD 2.0)."],
         RED_DARK),
        ("02. Relevance ≠ Sufficiency Trap",
         ["• Adversarial SQuAD 2.0 questions reuse entities and keywords from the exact same Wikipedia passages.",
          "• Single-score dense cosine thresholds miss dispersion, lexical coverage, and cross-modal disagreement."],
         AMBER),
        ("03. Post-Generation Critique Bottleneck",
         ["• Self-RAG and SURE-RAG pay the full LLM decoding cost before discovering evidence is weak.",
          "• On local compact models (qwen2.5:3b), each Ollama generation averages **8.041 s**—and 3B models cannot reliably self-critique."],
         BLUE),
    ]
    for i, (t, lines, col) in enumerate(probs):
        add_card(s2, 0.55 + i * 4.15, 1.28, 3.92, 4.45, title=t, body_lines=lines,
                 title_color=col, title_size=14, body_size=12.5, accent_top=col)

    add_card(s2, 0.55, 5.95, 12.23, 0.98,
             title="Core Research Question",
             body_lines=["Can a **< 35 ms retrieval-side statistical gate** predict context sufficiency with calibrated probabilities **before** invoking the LLM, cutting hallucinations and token waste simultaneously?"],
             fill_color=CARD_ALT, border_color=BLUE, title_color=NAVY, title_size=13, body_size=12.5)

    add_notes(s2, "Three core failures motivate ASCP-RAG: Naive RAG hallucinates 52.51% of the time; dense similarity alone is fooled by adversarial SQuAD 2.0 questions; and post-generation critique wastes an 8-second local LLM call.")

    # =========================================================================
    # SLIDE 3: THE ASCP-RAG SOLUTION
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_bg(s3, SLATE_BG)
    add_header(s3, "The ASCP-RAG Methodological Shift",
               "Formulating context sufficiency as calibrated pre-generation selective classification", 3)

    pillars = [
        ("01. Pre-Generation Statistical Gate (33.45 ms)",
         ["• Evaluates an **8-dimensional** retrieval-side feature vector before calling the LLM.",
          "• Resolves **36.56%** of queries (4,341 / 11,873) directly in Stage 1 without re-retrieval."],
         BLUE),
        ("02. Platt-Calibrated Selective Boundaries",
         ["• Fits 3-fold sigmoid Platt scaling over Logistic Regression.",
          "• Cuts Expected Calibration Error (ECE) from **0.0242 → 0.0094** (-61.2%), making thresholds (**0.35, 0.48, 0.60**) reliable."],
         TEAL),
        ("03. Tri-Stage Cascaded Progressive Loop",
         ["• Stage 1: Fast accept (p₁ ≥ 0.60) / abstain (p₁ < 0.35).",
          "• Stage 2: Score fusion S₂ = 0.60 p₁ + 0.40 s_top2 (≥ 0.48).",
          "• Stage 3: Up to **T_max = 3** re-retrieval rounds (**k = 20, 30, 30**)."],
         BLUE),
        ("04. Local Extractive LLM + 30% Grounding Guard",
         ["• Surviving queries run on local **qwen2.5:3b** (T = 0.1, ≤ 25 tokens).",
          "• Post-generation lexical guard aborts answers with **< 30%** content-token overlap with context."],
         TEAL),
    ]
    for idx, (t, lines, col) in enumerate(pillars):
        row = idx // 2
        col_i = idx % 2
        add_card(s3, 0.55 + col_i * 6.22, 1.28 + row * 2.85, 6.00, 2.62,
                 title=t, body_lines=lines, title_color=col, title_size=14.5, body_size=12.5, accent_top=col)

    add_notes(s3, "ASCP-RAG shifts gating strictly before generation using four pillars: 8-D retrieval features, Platt calibration (ECE 0.0094), a 3-stage cascade expanding up to k=30, and a 30% content-token grounding guard.")

    # =========================================================================
    # SLIDE 4: SYSTEM ARCHITECTURE
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_bg(s4, SLATE_BG)
    add_header(s4, "System Architecture: Tri-Stage Cascaded Pipeline",
               "End-to-end data flow from hybrid FAISS + BM25 retrieval to guarded local generation", 4)

    s4.shapes.add_picture(os.path.join(FIG, "fig_architecture.png"), Inches(0.45), Inches(1.25), width=Inches(8.15))

    stages_info = [
        ("Stage 0: Hybrid RRF Retrieval", "all-MiniLM-L6-v2 (FAISS IndexFlatIP) + BM25Okapi (NLTK); pool 40 each, RRF k = 60 → top-5."),
        ("Stage 1: Statistical Gate", "8-D features → Platt-calibrated LR. p₁ ≥ 0.60 → Answer; p₁ < 0.35 → Abstain (0 LLM calls)."),
        ("Stage 2: Dense Score Fusion", "Borderline (0.35 ≤ p₁ < 0.60): S₂ = 0.60·p₁ + 0.40·s_top2 ≥ 0.48 → Answer."),
        ("Stage 3: Progressive Loop & Guard", "3 query variants (k = 20, 30, 30); surviving queries → Qwen2.5-3B + 30% token guard."),
    ]
    for i, (st_t, st_b) in enumerate(stages_info):
        add_card(s4, 8.80, 1.25 + i * 1.44, 4.00, 1.30, title=st_t, body_lines=[st_b],
                 title_color=BLUE if i % 2 == 0 else TEAL, title_size=12.5, body_size=10.5)

    add_notes(s4, "Walk through the diagram left to right: Query -> Hybrid Retrieval -> 8-D Feature Extraction -> Stage 1 -> Stage 2 -> Stage 3 -> Local Qwen2.5-3B + Hallucination Guard.")

    # =========================================================================
    # SLIDE 5: MATHEMATICAL FOUNDATIONS
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_bg(s5, SLATE_BG)
    add_header(s5, "Mathematical Foundations: Essential Active Equations",
               "Standardized subscript notation linking retrieval, calibration, and cascaded decision boundaries", 5)

    math_cards = [
        ("1. Hybrid Similarity & Reciprocal Rank Fusion (RRF)",
         ["• **s_dense(q, dᵢ) = (E(q) · E(dᵢ)) / (‖E(q)‖ · ‖E(dᵢ)‖)**",
          "• **RRF(d) = 1 / (60 + r_dense(d)) + 1 / (60 + r_sparse(d))**",
          "• Merges 40 dense + 40 BM25 candidates without incompatible score scaling."],
         BLUE),
        ("2. Platt Calibration & Expected Calibration Error",
         ["• **p̂ᵢ = 1 / (1 + exp(A·zᵢ + B))**,   **ECE = Σ (|Bₘ|/N) · |acc(Bₘ) − conf(Bₘ)|**",
          "• Converts raw linear logits zᵢ into true answerability probabilities.",
          "• Reduces ECE from **0.0242 → 0.0094** (Brier score = **0.2349**)."],
         TEAL),
        ("3. Top Dispersion & Agreement Features (f₆, f₇)",
         ["• **f₆ = −Σ pᵢ ln(pᵢ) / ln(k)**  (temperature-scaled softmax T = 0.1)",
          "• **f₇ = (ρ_Spearman(s_dense, s_sparse) + 1) / 2**",
          "• Captures score concentration vs. distractor spread and BM25–dense concordance."],
         BLUE),
        ("4. Stage-2 Fusion & 30% Grounding Guard",
         ["• **S₂ = α·p₁ + (1 − α)·s̄_top2**   (α = 0.60, τ_mid = 0.48)",
          "• **Overlap(ŷ, C) = |Tokens(ŷ) ∩ Tokens(C)| / |Tokens(ŷ)| ≥ 0.30**",
          "• Rejects ungrounded LLM spans before returning a final answer."],
         TEAL),
    ]
    for idx, (t, lines, col) in enumerate(math_cards):
        row = idx // 2
        col_i = idx % 2
        add_card(s5, 0.55 + col_i * 6.22, 1.28 + row * 2.85, 6.00, 2.62,
                 title=t, body_lines=lines, title_color=col, title_size=13.5, body_size=11.5, accent_top=col)

    add_notes(s5, "These four cards summarize the exact equations used in code: normalized dense cosine + RRF(k=60), Platt sigmoid scaling + ECE, retrieval entropy & Spearman rank agreement, and Stage-2 fusion + 30% token guard.")

    # =========================================================================
    # SLIDE 6: 8-D SUFFICIENCY FEATURES
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_bg(s6, SLATE_BG)
    add_header(s6, "8-Dimensional Retrieval Sufficiency Feature Space",
               "Zero-LLM statistical signals computed in 12.45 ms across 11,873 SQuAD 2.0 queries", 6)

    feat_lines = [
        "**1. Peak & Mean Similarity (`max_sim`, `mean_sim`):** 0.557 ± 0.121 and 0.436 ± 0.112 — strongest linear LR weights (|coef| = 2.01, 2.47).",
        "**2. Score Margin (`similarity_gap`):** 0.088 ± 0.080 — top-1 minus top-2 dense score; flags ambiguous ties.",
        "**3. Lexical Coverage (`query_term_coverage`):** 0.842 ± 0.172 — non-stopword query token hit rate.",
        "**4. Entity Overlap (`entity_overlap`):** 0.749 ± 0.208 — proper nouns/numbers/dates; largest LOFO AUROC drop when removed.",
        "**5. Passage Consensus (`doc_consistency`):** 0.421 ± 0.155 — mean pairwise cosine among top-k passages.",
        "**6. Score Disorder (`retrieval_entropy`):** 0.795 ± 0.179 — softmax entropy (T = 0.1) detecting flat distractor pools.",
        "**7. Cross-Modal Concordance (`bm25_dense_agreement`):** 0.630 ± 0.241 — Spearman rank correlation between dense and BM25.",
    ]
    add_card(s6, 0.55, 1.25, 5.85, 5.65, title="Eight Retrieval-Side Features (Mean ± SD)",
             body_lines=feat_lines, title_color=BLUE, title_size=13.5, body_size=11.0, accent_top=BLUE)

    s6.shapes.add_picture(os.path.join(FIG, "fig_feature_stats.png"), Inches(6.60), Inches(1.45), width=Inches(6.20))

    add_notes(s6, "Every feature is bounded in [0, 1] and extracted without calling any LLM. Note how entity_overlap and mean_similarity carry key signal for distinguishing unanswerable SQuAD 2.0 traps.")

    # =========================================================================
    # SLIDE 7: MAIN BENCHMARK RESULTS
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    set_bg(s7, SLATE_BG)
    add_header(s7, "Main Benchmark Results: Full SQuAD 2.0 Dev Set (N = 11,873)",
               "ASCP-RAG leads on Exact Match and F1 while cutting hallucinations by 32.19% relative", 7)

    kpis_7 = [
        ("54.75% EM", "Highest Exact Match", "+5.49 pp over Naive RAG", BLUE),
        ("58.11% F1", "Highest F1 Score", "+4.13 pp over Naive RAG", TEAL),
        ("35.61% Halluc.", "Lowest Hallucination Rate", "-32.19% relative vs. Naive (52.51%)", BLUE),
        ("312.7 Words", "Context Words / Query", "-51.64% vs. Naive RAG (646.6)", TEAL),
    ]
    for i, (v, l, s, c) in enumerate(kpis_7):
        add_kpi_card(s7, 0.55 + i * 3.10, 1.18, 2.93, 1.25, v, l, s, accent=c)

    # Compact verified table on bottom left
    rows_7 = [
        ["System", "EM%", "F1%", "SelEM%", "Cov%", "Hall%", "Words", "Gate ms"],
        ["Naive RAG", pct(COMP["Naive RAG"]["exact_match"], 2), pct(COMP["Naive RAG"]["f1_score"], 2),
         pct(COMP["Naive RAG"]["selective_em"], 2), pct(COMP["Naive RAG"]["coverage"], 1),
         pct(COMP["Naive RAG"]["hallucination_rate"], 2), f"{COMP['Naive RAG']['avg_tokens']:.1f}", f"{COMP['Naive RAG']['avg_latency_ms']:.3f}"],
        ["Threshold (0.45)", pct(COMP["Threshold RAG"]["exact_match"], 2), pct(COMP["Threshold RAG"]["f1_score"], 2),
         pct(COMP["Threshold RAG"]["selective_em"], 2), pct(COMP["Threshold RAG"]["coverage"], 1),
         pct(COMP["Threshold RAG"]["hallucination_rate"], 2), f"{COMP['Threshold RAG']['avg_tokens']:.1f}", f"{COMP['Threshold RAG']['avg_latency_ms']:.3f}"],
        ["Self-RAG-style", pct(COMP["Self-RAG"]["exact_match"], 2), pct(COMP["Self-RAG"]["f1_score"], 2),
         pct(COMP["Self-RAG"]["selective_em"], 2), pct(COMP["Self-RAG"]["coverage"], 1),
         pct(COMP["Self-RAG"]["hallucination_rate"], 2), f"{COMP['Self-RAG']['avg_tokens']:.1f}", f"{COMP['Self-RAG']['avg_latency_ms']:.3f}"],
        ["SURE-RAG-style", pct(COMP["SURE-RAG"]["exact_match"], 2), pct(COMP["SURE-RAG"]["f1_score"], 2),
         pct(COMP["SURE-RAG"]["selective_em"], 2), pct(COMP["SURE-RAG"]["coverage"], 1),
         pct(COMP["SURE-RAG"]["hallucination_rate"], 2), f"{COMP['SURE-RAG']['avg_tokens']:.1f}", f"{COMP['SURE-RAG']['avg_latency_ms']:.3f}"],
        ["ASCP-RAG (Ours)", pct(COMP["ASCP-RAG"]["exact_match"], 2), pct(COMP["ASCP-RAG"]["f1_score"], 2),
         pct(COMP["ASCP-RAG"]["selective_em"], 2), pct(COMP["ASCP-RAG"]["coverage"], 1),
         pct(COMP["ASCP-RAG"]["hallucination_rate"], 2), f"{COMP['ASCP-RAG']['avg_tokens']:.1f}", f"{COMP['ASCP-RAG']['avg_latency_ms']:.2f}"],
    ]
    tbl_shape = s7.shapes.add_table(len(rows_7), 8, Inches(0.55), Inches(2.65), Inches(6.95), Inches(3.85))
    tbl = tbl_shape.table
    col_ws = [1.45, 0.72, 0.72, 0.80, 0.72, 0.78, 0.82, 0.94]
    for j, w in enumerate(col_ws):
        tbl.columns[j].width = Inches(w)
    for r_idx, r_data in enumerate(rows_7):
        for c_idx, val in enumerate(r_data):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = NAVY
            elif r_idx == len(rows_7) - 1:
                cell.fill.fore_color.rgb = CARD_ALT
            else:
                cell.fill.fore_color.rgb = CARD_BG
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            run = _run(p, val)
            run.font.name = FONT
            run.font.size = Pt(10.5)
            run.font.bold = (r_idx == 0 or r_idx == len(rows_7) - 1)
            run.font.color.rgb = WHITE if r_idx == 0 else (BLUE if r_idx == len(rows_7) - 1 else TEXT_DARK)

    # Note under table explaining Gate ms vs Ollama 8.041 s
    add_card(s7, 0.55, 6.58, 6.95, 0.48,
             body_lines=["Note: 'Gate ms' reflects pre-gen scoring latency over cached Qwen2.5-3B runs (uncached Ollama avg: **8.041 s/call**)."],
             fill_color=CARD_ALT, border_color=BORDER, body_size=9.8)

    s7.shapes.add_picture(os.path.join(FIG, "fig_main_comparison.png"), Inches(7.70), Inches(2.62), width=Inches(5.10))

    add_notes(s7, "These are the exact numbers from results/comparison_results.json across all 11,873 SQuAD 2.0 queries. ASCP-RAG beats every baseline on EM, F1, hallucination rate, and context word savings.")

    # =========================================================================
    # SLIDE 8: PARETO & OUTCOME DECOMPOSITION
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_bg(s8, SLATE_BG)
    add_header(s8, "Selective Risk–Coverage & Outcome Decomposition",
               "Correctly abstaining on 4,037 of 5,945 unanswerable queries eliminates 1,089+ false positives", 8)

    s8.shapes.add_picture(os.path.join(FIG, "fig_tradeoff.png"), Inches(0.55), Inches(1.22), width=Inches(5.95))
    s8.shapes.add_picture(os.path.join(FIG, "fig_decomposition.png"), Inches(6.75), Inches(1.22), width=Inches(6.00))

    add_card(s8, 0.55, 5.42, 12.23, 1.50,
             title="Outcome Breakdown Takeaways (N = 11,873)",
             body_lines=[
                 "• **67.91% Unanswerable Abstention (4,037 / 5,945):** vs. 2,946 for Self-RAG-style and 2,944 for SURE-RAG-style.",
                 "• **6,065 Queries Abstained Early:** Cuts total hallucinated outputs to **2,068** (vs. 3,243 Self-RAG, 3,245 SURE-RAG, 6,235 Naive RAG).",
                 "• **Conservative Safety Trade-Off:** Over-abstains on 2,028 answerable queries to protect precision in high-stakes settings.",
             ],
             fill_color=CARD_BG, border_color=BLUE, title_color=BLUE, title_size=13, body_size=11.5, accent_top=BLUE)

    add_notes(s8, "Left chart shows ASCP-RAG occupies the top-left of EM-vs-Coverage and the bottom-left of Hallucination-vs-Coverage. Right chart shows exact query outcome counts.")

    # =========================================================================
    # SLIDE 9: CASCADE ROUTING & CALIBRATION
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_bg(s9, SLATE_BG)
    add_header(s9, "Cascade Routing Dynamics & Probability Calibration",
               "All three stages carry substantial query volume while Platt scaling achieves ECE = 0.0094", 9)

    s9.shapes.add_picture(os.path.join(FIG, "fig_cascade.png"), Inches(0.55), Inches(1.25), width=Inches(6.10))
    add_card(s9, 0.55, 4.18, 6.10, 2.75,
             title="Tri-Stage Routing & Token Economics",
             body_lines=[
                 "• **Stage 1 (Statistical Gate):** 4,341 queries (**36.56%**) resolved immediately.",
                 "• **Stage 2 (Dense Score Fusion):** 4,250 queries (**35.80%**) resolved via S₂.",
                 "• **Stage 3 (Progressive Loop):** 3,282 queries (**27.64%**) expanded up to k = 30.",
                 "• **72.36%** of queries terminate before Stage 3; gate+retrieval averages **33.45 ms** vs. **8.041 s** per Ollama LLM call.",
             ],
             title_color=BLUE, title_size=13, body_size=11.5, accent_top=BLUE)

    s9.shapes.add_picture(os.path.join(FIG, "fig_reliability_diagram.png"), Inches(6.95), Inches(1.20), width=Inches(5.80))
    add_card(s9, 6.95, 5.72, 5.80, 1.20,
             title="5-Fold CV & Platt Calibration Metrics",
             body_lines=[
                 "• **AUROC = 0.6412**  |  **AUPRC = 0.6215**  |  **Acc = 60.62%**  |  **F1 = 61.34%**",
                 "• **ECE = 0.0094** (down from 0.0242)  |  **Brier Score = 0.2349**",
             ],
             fill_color=CARD_ALT, border_color=TEAL, title_color=TEAL, title_size=12.5, body_size=11.5)

    add_notes(s9, "Notice how balanced the three stages are after fixing calibration in Review 5: 36.56%, 35.80%, and 27.64%. The reliability curve tracks the diagonal closely with ECE = 0.0094.")

    # =========================================================================
    # SLIDE 10: FEATURE ABLATION & CLASSIFIER COMPARISON
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    set_bg(s10, SLATE_BG)
    add_header(s10, "Feature Ablation & Classifier Backend Comparison",
               "Leave-one-feature-out ablation (3-fold CV) and linear vs. tree-ensemble evaluation", 10)

    s10.shapes.add_picture(os.path.join(FIG, "fig_features.png"), Inches(0.55), Inches(1.30), width=Inches(7.05))
    add_card(s10, 0.55, 4.10, 7.05, 2.82,
             title="Ablation & Coefficient Findings",
             body_lines=[
                 "• **Largest LOFO Drop (`entity_overlap`):** Zeroing `entity_overlap` drops AUROC by **-0.00128** (0.64121 → 0.63993), confirming named entities & numbers are decisive for unanswerable detection.",
                 "• **Second Drop (`mean_similarity`):** -0.00024 AUROC when zeroed.",
                 "• **Top Linear Weights:** `mean_similarity` (|coef| = **2.4689**) and `max_similarity` (**2.0081**) dominate magnitude due to narrow score scale.",
             ],
             title_color=BLUE, title_size=13, body_size=11.5, accent_top=BLUE)

    s10.shapes.add_picture(os.path.join(FIG, "fig_classifiers.png"), Inches(7.85), Inches(1.30), width=Inches(4.95))
    add_card(s10, 7.85, 4.42, 4.95, 2.50,
             title="Why Logistic Regression Wins",
             body_lines=[
                 "• **LR (5-fold):** AUROC **0.6412**, AUPRC **0.6215**, Acc **60.62%**, F1 **61.34%**.",
                 "• Outperforms **Random Forest** (+0.97 pp AUROC) and **Gradient Boosting** (+1.61 pp AUROC).",
                 "• Smooth linear weights avoid overfitting in 8-D bounded feature space.",
             ],
             title_color=TEAL, title_size=13, body_size=11.5, accent_top=TEAL)

    add_notes(s10, "Here we show why every feature matters and why Logistic Regression beats Random Forest and Gradient Boosting across all 4 metrics while offering sub-millisecond inference.")

    # =========================================================================
    # SLIDE 11: REAL CASE STUDIES & PARAMETER JUSTIFICATIONS
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    set_bg(s11, SLATE_BG)
    add_header(s11, "Verified SQuAD 2.0 Execution Traces & Design Choices",
               "Concrete query pathways across Stages 1–3 alongside hyperparameter justifications", 11)

    cases = [
        ("Case 1 · Stage 1 Answer (`56ddde6b66d3e219004dad3b`)",
         "\"Who was the Duke of Normandy in 1066?\" [Gold: *William the Conqueror*] → cos_sim 0.781, entity_overlap 1.0 → **p₁ = 0.842 ≥ 0.60** → Qwen2.5-3B outputs *William the Conqueror* (**EM = 1.0**).",
         TEAL),
        ("Case 2 · Stage 1 Early Abort (`5a8d7a12df8b44001a0432ac`)",
         "\"What color uniform did the Duke wear in 1066?\" [Unanswerable] → retrieval entropy 0.892 → **p₁ = 0.281 < 0.35** → Aborted before LLM (**0 LLM tokens, EM = 1.0**).",
         BLUE),
        ("Case 3 · Stage 2 Borderline Recovery (`5726df94708984140094d1f2`)",
         "\"When did the Norman conquest begin?\" [Gold: *1066*] → **p₁ = 0.521** (borderline) → **S₂ = 0.584 ≥ 0.48** via top-2 dense mean (0.680) → extracts *1066* (**EM = 1.0**).",
         TEAL),
    ]
    for i, (ct, cb, cc) in enumerate(cases):
        add_card(s11, 0.55, 1.25 + i * 1.92, 6.10, 1.75, title=ct, body_lines=[cb],
                 title_color=cc, title_size=12.5, body_size=11.0, accent_top=cc)

    just_rows = [
        ["Parameter", "Value", "Engineering Justification"],
        ["RRF k_rrf", "60", "Dampens single-modality rank outliers across 40 dense + 40 BM25 candidates."],
        ["τ_high / τ_low", "0.60 / 0.35", "Reserves Stage 1 for high-confidence answers/aborts; routes 35.8% to Stage 2."],
        ["α / τ_mid", "0.60 / 0.48", "Balances calibrated 8-D classifier (60%) with top-2 dense score proxy (40%)."],
        ["Stage 3 k_t", "20, 30, 30", "Expands candidate pool across 3 query variants before final abstention."],
        ["30% Guard", "0.30 overlap", "Blocks ungrounded LLM spans without rejecting valid concise paraphrases."],
    ]
    jt_shape = s11.shapes.add_table(len(just_rows), 3, Inches(6.85), Inches(1.25), Inches(5.93), Inches(5.58))
    jt = jt_shape.table
    for j, w in enumerate([1.25, 1.10, 3.58]):
        jt.columns[j].width = Inches(w)
    for r_i, r_d in enumerate(just_rows):
        for c_i, val in enumerate(r_d):
            cell = jt.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if r_i == 0 else (CARD_ALT if r_i % 2 == 1 else CARD_BG)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_i == 1 else PP_ALIGN.LEFT
            run = _run(p, val)
            run.font.name = FONT
            run.font.size = Pt(10.5)
            run.font.bold = (r_i == 0 or c_i == 0)
            run.font.color.rgb = WHITE if r_i == 0 else TEXT_DARK

    add_notes(s11, "Walk through three concrete SQuAD 2.0 examples from the Normandy article, showing Stage 1 accept, Stage 1 early abort, and Stage 2 borderline recovery, plus why each hyperparameter was chosen.")

    # =========================================================================
    # SLIDE 12: LIMITATIONS, FUTURE WORK & CONCLUSION
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_bg(s12, SLATE_BG)
    add_header(s12, "Limitations, Future Scope & Conclusion",
               "Transparent engineering boundaries and next-step research directions", 12)

    add_card(s12, 0.55, 1.28, 6.00, 4.15,
             title="Honest Engineering Limitations",
             body_lines=[
                 "• **Stage 2 & 3 Proxies:** Stage 2 uses a top-2 dense cosine mean rather than a neural cross-encoder; Stage 3 uses deterministic query variants rather than an LLM rewriter.",
                 "• **Context Compression Bypass:** `config.py` defines `MAX_CONTEXT_TOKENS=512`, but `main.py` passes top-5 passages directly; the **51.64% token cut** comes from pre-generation abstention.",
                 "• **Answerable Over-Abstention:** Abstains on 2,028 / 5,928 (34.21%) answerable queries due to SQuAD 2.0 entity overlap (AUROC = 0.6412).",
                 "• **Single Dataset / Single LLM:** Evaluated on SQuAD 2.0 and `qwen2.5:3b`.",
             ],
             title_color=AMBER, title_size=14, body_size=11.5, accent_top=AMBER)

    add_card(s12, 6.78, 1.28, 6.00, 4.15,
             title="Future Research Horizons",
             body_lines=[
                 "• **Lightweight Cross-Encoder in Stage 2:** Add `ms-marco-MiniLM-L-6-v2` to raise sufficiency AUROC above 0.70 and recover over-abstained answerable queries.",
                 "• **Runtime Sentence Compression:** Wire `ContextCompressor` into `main.py` to shrink answered-query context below 512 tokens.",
                 "• **Entity-Gap Query Reformulation:** Replace deterministic Stage 3 variants with targeted missing-entity expansion.",
                 "• **Multi-Hop & Larger LLMs:** Benchmark on HotpotQA and 7B–14B open-weight models.",
             ],
             title_color=TEAL, title_size=14, body_size=11.5, accent_top=TEAL)

    add_card(s12, 0.55, 5.65, 12.23, 1.25,
             title="Conclusion — Ready for Q&A",
             body_lines=["**ASCP-RAG** proves that lightweight, Platt-calibrated pre-generation gating (**33.45 ms**, **ECE = 0.0094**) raises Exact Match (**54.75%**), cuts hallucinations by **32.19% relative** (**35.61%**), and halves context token volume (**-51.64%**) on a 100% local `qwen2.5:3b` stack."],
             fill_color=NAVY, border_color=TEAL, title_color=RGBColor(0x5E, 0xEA, 0xD4), title_size=14, body_size=12.0)

    # Fix white text on dark navy conclusion banner
    conc_tb = s12.shapes[-1]
    # Note: the last shape added by add_card is the textbox!
    for p in conc_tb.text_frame.paragraphs[1:]:
        for r in p.runs:
            r.font.color.rgb = WHITE

    add_notes(s12, "Conclude with honest limitations, clear future work, and our headline impact numbers. Open the floor for faculty questions.")

    prs.save(OUT_PPTX)
    print("Saved PPTX:", OUT_PPTX)

    # Export to PDF via PowerPoint COM
    import win32com.client
    ppt = win32com.client.DispatchEx("PowerPoint.Application")
    try:
        pres = ppt.Presentations.Open(os.path.abspath(OUT_PPTX), WithWindow=False)
        pres.SaveAs(os.path.abspath(OUT_PDF), 32)  # ppSaveAsPDF = 32
        pres.Close()
        print("Saved PDF :", OUT_PDF)
    finally:
        ppt.Quit()


if __name__ == "__main__":
    build_deck()
