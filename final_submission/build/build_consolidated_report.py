"""
Build Final_Consolidated_Project_Report.docx & .pdf
  Output: C:\workspace\repo\pbl2-project\final_submission\Final_Consolidated_Project_Report.docx & .pdf

Consolidated PBL-2 Final Project Report synthesizing:
  - Review 1-6 project lifecycle & milestones (Review_3_Submission.pdf, Review_3_Presentation_v2.pptx,
    Review_4_Final.pdf, ASCP_RAG_PBL2_Final_Project_Report.docx)
  - ASCP-RAG IEEE Research Paper (ASCP_RAG_IEEE_Research_Paper.docx)
  - Verified codebase & results in C:\workspace\repo\pbl2-project (config.py, main.py, results/*.json, run.log)

Formatting:
  - A4 Portrait (8.27 x 11.69 in), 1.0 in margins all around
  - Times New Roman, 12 pt body, 1.5 line spacing, Justified
  - Chapter headings (Heading 1): 16 pt bold, new page per chapter
  - Section headings (Heading 2): 14 pt bold
  - Subsection headings (Heading 3): 12 pt bold
  - Automatic Word TOC, List of Figures, List of Tables updated via Word COM before PDF export
  - Native Word OMML equations, third-person objective academic prose
"""
import os
import sys
import time
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import (
    COMP, ABL, CAL, CV, GEN, SYSTEMS, SYS_LABEL, FEATURES, FEAT_STATS,
    FEAT_IMPORTANCE, STAGES, DEC, DELTA, N_TOTAL, N_ANS, N_UNANS,
    N_PASSAGES, N_ARTICLES, FIG, OUT, pct, tokens_per_answered
)
from refs import REFS
from ieee_docx import (
    latex_to_omml_element as latex_to_omml, add_rich_runs, _set_cell_shading
)


def _set_cell_margins(cell, top=50, bottom=50, left=75, right=75):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        '</w:tcMar>'
    )
    tcPr.append(tcMar)


def _set_table_borders(tbl):
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="333333"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="333333"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="888888"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="888888"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def _prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "consolidated_assets")
LOGO_PATH = os.path.join(ASSETS_DIR, "jiit_logo.jpeg")
OUT_DOCX = os.path.join(OUT, "Final_Consolidated_Project_Report.docx")
OUT_PDF = os.path.join(OUT, "Final_Consolidated_Project_Report.pdf")

BODY_W = 6.27  # A4 8.27 in - 2.0 in margins


def configure_styles(doc: docx.Document):
    """Configure A4 1-inch margins, Normal, Headings 1-3, FigureCaption, TableCaption."""
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.different_first_page_header_footer = True

    # Normal style: 12 pt Times New Roman, 1.5 line spacing, Justified
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # Heading 1: Chapter (16 pt bold, new page)
    h1 = doc.styles["Heading 1"]
    h1.font.name = "Times New Roman"
    h1.font.size = Pt(16)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor(0, 0, 0)
    h1.paragraph_format.space_before = Pt(0)
    h1.paragraph_format.space_after = Pt(12)
    h1.paragraph_format.line_spacing = 1.2
    h1.paragraph_format.keep_with_next = True
    h1.paragraph_format.page_break_before = True

    # Heading 2: Section (14 pt bold)
    h2 = doc.styles["Heading 2"]
    h2.font.name = "Times New Roman"
    h2.font.size = Pt(14)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(0, 0, 0)
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.line_spacing = 1.2
    h2.paragraph_format.keep_with_next = True

    # Heading 3: Subsection (12 pt bold)
    h3 = doc.styles["Heading 3"]
    h3.font.name = "Times New Roman"
    h3.font.size = Pt(12)
    h3.font.bold = True
    h3.font.color.rgb = RGBColor(0, 0, 0)
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(4)
    h3.paragraph_format.line_spacing = 1.2
    h3.paragraph_format.keep_with_next = True

    # Custom caption styles for automatic List of Figures / List of Tables
    for st_name in ["FigureCaption", "TableCaption"]:
        if st_name not in doc.styles:
            st = doc.styles.add_style(st_name, docx.enum.style.WD_STYLE_TYPE.PARAGRAPH)
        else:
            st = doc.styles[st_name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(10.5)
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.line_spacing = 1.15
        st.paragraph_format.space_before = Pt(4)
        st.paragraph_format.space_after = Pt(8)

    # Header & Footer for content pages (suppressed on cover page via different_first_page_header_footer)
    hdr = sec.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("ASCP-RAG: Consolidated PBL-2 Project Report")
    hr.font.name = "Times New Roman"
    hr.font.size = Pt(9.5)
    hr.italic = True
    hr.font.color.rgb = RGBColor(90, 90, 90)

    ftr = sec.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_pre = fp.add_run("Page ")
    r_pre.font.name = "Times New Roman"
    r_pre.font.size = Pt(10)
    for instr in ["PAGE", ]:
        r = fp.add_run()
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")
        instr_el = OxmlElement("w:instrText")
        instr_el.set(qn("xml:space"), "preserve")
        instr_el.text = f" {instr} "
        fld_sep = OxmlElement("w:fldChar")
        fld_sep.set(qn("w:fldCharType"), "separate")
        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")
        r._r.append(fld_begin)
        r._r.append(instr_el)
        r._r.append(fld_sep)
        r._r.append(fld_end)


def add_toc_field(doc: docx.Document, title: str, instr: str, page_break: bool = True):
    """Insert a front-matter heading and an updatable Word TOC/TOF/TOT field."""
    if page_break:
        doc.add_page_break()
    p_h = doc.add_paragraph()
    p_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_h.paragraph_format.space_before = Pt(0)
    p_h.paragraph_format.space_after = Pt(12)
    p_h.paragraph_format.keep_with_next = True
    r_h = p_h.add_run(title)
    r_h.font.name = "Times New Roman"
    r_h.font.size = Pt(16)
    r_h.bold = True

    p_f = doc.add_paragraph()
    p_f.paragraph_format.line_spacing = 1.25
    r = p_f.add_run()
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    fld_begin.set(qn("w:dirty"), "true")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = f" {instr} "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_ph = p_f.add_run("Right-click and select 'Update Field' to populate page numbers.")
    r_ph.font.name = "Times New Roman"
    r_ph.font.size = Pt(10.5)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r._r.append(fld_begin)
    r._r.append(instr_el)
    r._r.append(fld_sep)
    p_f._p.append(r_ph._r)
    r_end = p_f.add_run()
    r_end._r.append(fld_end)


def add_front_heading(doc: docx.Document, title: str, page_break: bool = True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.font.name = "Times New Roman"
    r.font.size = Pt(16)
    r.bold = True
    return p


def add_chapter(doc: docx.Document, num: int, title: str):
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(f"CHAPTER {num}: {title.upper()}")
    r.font.name = "Times New Roman"
    r.font.size = Pt(16)
    r.bold = True
    return p


def add_sec(doc: docx.Document, text: str):
    p = doc.add_paragraph(style="Heading 2")
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True
    return p


def add_subsec(doc: docx.Document, text: str):
    p = doc.add_paragraph(style="Heading 3")
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.bold = True
    return p


def add_para(doc: docx.Document, text: str, space_after: float = 6.0):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    add_rich_runs(p, text, font_size_pt=12)
    return p


def add_bullet(doc: docx.Document, text: str):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.30)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    add_rich_runs(p, f"\u2022  {text}", font_size_pt=12)
    return p


def add_eq(doc: docx.Document, latex_str: str, eq_num: str):
    """Add a centered native Word OMML equation with right-aligned equation number."""
    tbl = doc.add_table(rows=1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _prevent_row_split(tbl.rows[0])
    # Remove borders
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)
    widths = [0.65, 4.97, 0.65]
    for i, w in enumerate(widths):
        tbl.rows[0].cells[i].width = Inches(w)
        tbl.rows[0].cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p_eq = tbl.rows[0].cells[1].paragraphs[0]
    p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_eq.paragraph_format.space_before = Pt(4)
    p_eq.paragraph_format.space_after = Pt(4)
    p_eq.paragraph_format.line_spacing = 1.15
    p_eq._p.append(latex_to_omml(latex_str))

    p_num = tbl.rows[0].cells[2].paragraphs[0]
    p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_num.paragraph_format.space_before = Pt(4)
    p_num.paragraph_format.space_after = Pt(4)
    r_num = p_num.add_run(eq_num)
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(12)


def add_fig(doc: docx.Document, img_path: str, caption: str, width_in: float = 5.6):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph(style="FigureCaption")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_rich_runs(p_cap, caption, font_size_pt=10.5)


def add_report_table(doc: docx.Document, caption: str, headers: list, rows: list,
                     col_widths_in: list, font_size_pt: float = 9.5, bold_last_row: bool = False):
    p_cap = doc.add_paragraph(style="TableCaption")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    add_rich_runs(p_cap, caption, font_size_pt=10.5)

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    _prevent_row_split(hdr_row)
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for j, h_txt in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Inches(col_widths_in[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _set_cell_shading(cell, "EAEAEA")
        _set_cell_margins(cell, top=55, bottom=55, left=75, right=75)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.1
        add_rich_runs(p, f"**{h_txt}**", font_size_pt=font_size_pt)

    for i, r_data in enumerate(rows):
        row = tbl.rows[i + 1]
        _prevent_row_split(row)
        is_last = bold_last_row and (i == len(rows) - 1)
        bg = "F5F5F5" if is_last else None
        for j, val in enumerate(r_data):
            cell = row.cells[j]
            cell.width = Inches(col_widths_in[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if bg:
                _set_cell_shading(cell, bg)
            _set_cell_margins(cell, top=45, bottom=45, left=75, right=75)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else (
                WD_ALIGN_PARAGRAPH.LEFT if len(str(val)) > 26 else WD_ALIGN_PARAGRAPH.CENTER
            )
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            add_rich_runs(p, str(val), font_size_pt=font_size_pt)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(4)


def add_algo_box(doc: docx.Document, title: str, lines: list):
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_table_borders(tbl)
    for r in tbl.rows:
        _prevent_row_split(r)
        r.cells[0].width = Inches(BODY_W)

    c0 = tbl.rows[0].cells[0]
    _set_cell_shading(c0, "EAEAEA")
    _set_cell_margins(c0, top=55, bottom=55, left=90, right=90)
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(0)
    p0.paragraph_format.line_spacing = 1.15
    add_rich_runs(p0, f"**{title}**", font_size_pt=10.5)

    c1 = tbl.rows[1].cells[0]
    _set_cell_margins(c1, top=60, bottom=60, left=90, right=90)
    p1 = c1.paragraphs[0]
    p1.paragraph_format.space_after = Pt(0)
    p1.paragraph_format.line_spacing = 1.18
    for idx, ln in enumerate(lines):
        if idx > 0:
            p1.add_run("\n")
        run = p1.add_run(ln)
        run.font.name = "Consolas"
        run.font.size = Pt(9.2)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def add_clean_reference(doc: docx.Document, num: int, text: str):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.first_line_indent = Inches(-0.35)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.2
    add_rich_runs(p, f"[{num}] {text}", font_size_pt=10.5)


def build_cover_page(doc: docx.Document):
    """Build formal JIIT Noida cover page."""
    def center_line(txt, size=12, bold=False, italic=False, after=4, before=0):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.2
        r = p.add_run(txt)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        return p

    center_line("JAYPEE INSTITUTE OF INFORMATION TECHNOLOGY", size=16, bold=True, after=2)
    center_line("(Declared Deemed to be University under Section 3 of the UGC Act, 1956)", size=10.5, italic=True, after=2)
    center_line("A-10, Sector-62, Noida – 201 309, Uttar Pradesh, India", size=11, after=12)

    if os.path.exists(LOGO_PATH):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(4)
        p_logo.paragraph_format.space_after = Pt(14)
        p_logo.add_run().add_picture(LOGO_PATH, width=Inches(1.65))

    center_line("CONSOLIDATED PROJECT REPORT", size=13, bold=True, after=10)
    center_line(
        "ASCP-RAG: ADAPTIVE SUFFICIENCY-CALIBRATED PROGRESSIVE\nRETRIEVAL-AUGMENTED GENERATION FOR HALLUCINATION MITIGATION",
        size=16, bold=True, after=8
    )
    center_line(
        "A Tri-Stage Calibrated Pre-Generation Sufficiency Gating Architecture for\nSelective Question Answering on SQuAD 2.0",
        size=12, italic=True, after=18
    )

    center_line("Submitted in partial fulfillment of the requirements for the course", size=11.5, after=4)
    center_line("Project Based Learning — 2 (Course Code: 17M17CS121 / 25M87CS211)", size=12, bold=True, after=2)
    center_line("ODD Semester 2026 (July – December 2026)", size=11.5, after=18)

    # Team & Supervisors box
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_table_borders(tbl)
    for row in tbl.rows:
        _prevent_row_split(row)
        row.cells[0].width = Inches(3.13)
        row.cells[1].width = Inches(3.14)

    for j, hdr in enumerate(["SUBMITTED BY", "UNDER THE SUPERVISION OF"]):
        c = tbl.rows[0].cells[j]
        _set_cell_shading(c, "EAEAEA")
        _set_cell_margins(c, top=60, bottom=60, left=80, right=80)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(hdr)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.bold = True

    c_l = tbl.rows[1].cells[0]
    _set_cell_margins(c_l, top=80, bottom=80, left=100, right=100)
    p_l = c_l.paragraphs[0]
    p_l.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_l.paragraph_format.line_spacing = 1.35
    p_l.paragraph_format.space_after = Pt(0)
    add_rich_runs(
        p_l,
        "**Aryan Singh** (Enrolment: 22803008)\n"
        "**Abhinav Singh** (Enrolment: 22803010)\n"
        "**Shivam Chaudhary** (Enrolment: 22803025)",
        font_size_pt=11,
    )

    c_r = tbl.rows[1].cells[1]
    _set_cell_margins(c_r, top=80, bottom=80, left=100, right=100)
    p_r = c_r.paragraphs[0]
    p_r.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_r.paragraph_format.line_spacing = 1.35
    p_r.paragraph_format.space_after = Pt(0)
    add_rich_runs(
        p_r,
        "**Dr. Ankita Jaiswal** (Asst. Prof. SG)\n"
        "**Dr. Dhanalekshmi Gopinathan** (Associate Prof.)\n"
        "Department of CSE, JIIT Noida",
        font_size_pt=11,
    )

    center_line("DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING", size=12, bold=True, before=24, after=2)
    center_line("JAYPEE INSTITUTE OF INFORMATION TECHNOLOGY, SECTOR-62, NOIDA", size=11.5, bold=True, after=2)
    center_line("NOVEMBER 2026", size=11.5, bold=True, after=0)


def update_tocs_and_export_pdf(docx_path: str, pdf_path: str):
    """Open DOCX in Word COM, update all TOCs/Fields, re-save DOCX, and export PDF."""
    import win32com.client
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(os.path.abspath(docx_path))
        doc.Repaginate()
        for i in range(1, doc.TablesOfContents.Count + 1):
            doc.TablesOfContents(i).Update()
        doc.Fields.Update()
        doc.Repaginate()
        for i in range(1, doc.TablesOfContents.Count + 1):
            doc.TablesOfContents(i).Update()
        doc.Save()
        doc.ExportAsFixedFormat(
            OutputFileName=os.path.abspath(pdf_path),
            ExportFormat=17,  # wdExportFormatPDF
            OpenAfterExport=False,
            OptimizeFor=0,
            CreateBookmarks=1,
        )
        doc.Close(False)
    finally:
        word.Quit()


def build_report():
    doc = docx.Document()
    configure_styles(doc)

    # =========================================================================
    # FRONT MATTER
    # =========================================================================
    build_cover_page(doc)

    # Abstract & Keywords
    add_front_heading(doc, "ABSTRACT", page_break=True)
    add_para(
        doc,
        "Retrieval-Augmented Generation (RAG) grounds Large Language Models (LLMs) in external non-parametric "
        "corpora, yet conventional pipelines assume that retrieved passages always contain sufficient evidence to "
        "answer user queries. When retrieval returns irrelevant, incomplete, or topically overlapping distractor "
        "passages—particularly on unanswerable questions—unconditional autoregressive decoding induces extrinsic "
        "hallucination while wasting generation tokens. Existing post-generation and mid-generation critique frameworks "
        "detect these failures only after executing expensive decoding passes, and small locally hosted models "
        "lack the capacity to calibrate their own uncertainty reliably."
    )
    add_para(
        doc,
        "This consolidated project report presents the complete lifecycle, mathematical design, software "
        "implementation, and full-scale empirical evaluation of **ASCP-RAG** (*Adaptive Sufficiency-Calibrated "
        "Progressive Retrieval-Augmented Generation*), developed under the Project Based Learning — 2 (PBL-2) "
        "curriculum at Jaypee Institute of Information Technology (JIIT), Noida. ASCP-RAG formulates context "
        "sufficiency as a calibrated pre-generation selective classification problem. Candidate passages are indexed "
        "via hybrid dense search (Facebook AI Similarity Search [FAISS] `IndexFlatIP` over 384-dimensional "
        "`all-MiniLM-L6-v2` embeddings) and sparse lexical search (`BM25Okapi`) merged through Reciprocal Rank "
        "Fusion (RRF, $k_{\\mathrm{rrf}} = 60$). An 8-dimensional retrieval-side feature vector is extracted without "
        "invoking any LLM and scored by a Platt-calibrated logistic regression classifier. A tri-stage cascaded "
        "gate triages queries across: (1) a fast statistical gate ($\\tau_{\\mathrm{high}} = 0.60$, "
        "$\\tau_{\\mathrm{low}} = 0.35$), (2) a score-fusion tier blending calibrated probability with top-2 dense "
        "cosine similarity ($\\alpha = 0.60$, $\\tau_{\\mathrm{mid}} = 0.48$), and (3) a progressive re-retrieval "
        "loop ($T_{\\mathrm{max}} = 3$) expanding candidate depth up to $k = 30$. Surviving queries are answered "
        "by an on-premises `qwen2.5:3b` model under an extractive prompt and a 30% content-token grounding guard."
    )
    add_para(
        doc,
        "Evaluated across all **11,873 questions** of the Stanford Question Answering Dataset 2.0 (SQuAD 2.0) "
        "development set (5,928 answerable and 5,945 unanswerable across 1,204 unique Wikipedia passages), ASCP-RAG "
        "achieves **54.75% Exact Match (EM)** and **58.11% F1**, outperforming Naive RAG (+5.49 percentage points "
        "[pp] EM, +4.13 pp F1), Threshold RAG (+2.32 pp EM), Self-RAG-style (+5.95 pp EM), and SURE-RAG-style "
        "(+5.96 pp EM). Simultaneously, ASCP-RAG lowers the hallucination rate from 52.51% to **35.61%** (a 32.19% "
        "relative reduction), cuts mean generator context words per query from 646.6 to **312.7** (-51.64%), and "
        "attains an Expected Calibration Error (ECE) of **0.0094** at a mean gate-plus-retrieval overhead of "
        "**33.45 ms** per query."
    )
    add_para(
        doc,
        "**Keywords:** Retrieval-Augmented Generation, Context Sufficiency, Selective Prediction, Probability "
        "Calibration, Platt Scaling, Cascaded Gating, Hallucination Mitigation, SQuAD 2.0."
    )

    # Automatic TOC, List of Figures, List of Tables
    add_toc_field(doc, "TABLE OF CONTENTS", r'TOC \o "1-3" \h \z \u', page_break=True)
    add_toc_field(doc, "LIST OF FIGURES", r'TOC \h \z \t "FigureCaption,1"', page_break=True)
    add_toc_field(doc, "LIST OF TABLES", r'TOC \h \z \t "TableCaption,1"', page_break=True)

    # List of Abbreviations
    add_front_heading(doc, "LIST OF ABBREVIATIONS AND ACRONYMS", page_break=True)
    add_report_table(
        doc,
        "Table 0.1: List of Abbreviations, Acronyms, and Technical Notations Used in This Report",
        ["Abbreviation / Symbol", "Full Technical Expansion"],
        [
            ["ASCP-RAG", "Adaptive Sufficiency-Calibrated Progressive Retrieval-Augmented Generation"],
            ["AUPRC", "Area Under the Precision–Recall Curve"],
            ["AUROC", "Area Under the Receiver Operating Characteristic Curve"],
            ["BM25", "Best Matching 25 (Okapi BM25 Sparse Lexical Ranking Function)"],
            ["CRAG", "Corrective Retrieval-Augmented Generation"],
            ["CV", "Cross-Validation (Stratified k-Fold)"],
            ["DRAGIN", "Dynamic Retrieval-Augmented Generation via Information-seeking"],
            ["DPR", "Dense Passage Retrieval"],
            ["ECE", "Expected Calibration Error"],
            ["EM", "Exact Match"],
            ["F1", "Token-Level Harmonic Mean of Precision and Recall"],
            ["FAISS", "Facebook AI Similarity Search (`IndexFlatIP`)"],
            ["FLARE", "Forward-Looking Active Retrieval Augmented Generation"],
            ["FP", "False Positive (Answering an Unanswerable Query)"],
            ["LLM", "Large Language Model (`qwen2.5:3b` via Ollama)"],
            ["LOFO", "Leave-One-Feature-Out Ablation"],
            ["LR / RF / GB", "Logistic Regression / Random Forest / Gradient Boosting"],
            ["NLTK", "Natural Language Toolkit (`word_tokenize`)"],
            ["PBL-2", "Project Based Learning — 2 (`17M17CS121 / 25M87CS211`)"],
            ["pp", "Percentage Points"],
            ["QA", "Question Answering"],
            ["RAG", "Retrieval-Augmented Generation"],
            ["RQ1–RQ4", "Research Questions 1 through 4"],
            ["RRF", "Reciprocal Rank Fusion"],
            ["SelEM / SelF1", "Selective Exact Match / Selective F1 (Conditioned on Answered Queries)"],
            ["SQuAD 2.0", "Stanford Question Answering Dataset Version 2.0"],
        ],
        [1.80, 4.47],
        font_size_pt=9.5,
    )

    # =========================================================================
    # CHAPTER 1: INTRODUCTION
    # =========================================================================
    add_chapter(doc, 1, "Introduction")
    add_para(
        doc,
        "This chapter introduces the foundational problem of hallucination in Retrieval-Augmented Generation (RAG) "
        "systems, motivates the shift toward pre-generation context sufficiency estimation, defines the formal "
        "research problem and project objectives, and outlines the chronological evolution of the Project Based "
        "Learning — 2 (PBL-2) development lifecycle."
    )

    add_sec(doc, "1.1 Background and Context")
    add_para(
        doc,
        "Retrieval-Augmented Generation (RAG) [1]–[3] couples the parametric reasoning capabilities of Large Language "
        "Models (LLMs) with external non-parametric document stores, allowing systems to answer fact-intensive "
        "queries without expensive weight retraining. Despite widespread deployment in enterprise search, clinical "
        "decision support, and technical Question Answering (QA), standard RAG pipelines share a structural "
        "vulnerability: they treat retrieval relevance as an implicit guarantee of answerability [6], [13]. When "
        "a retriever returns passages sharing entities or surface keywords with a query while omitting the decisive "
        "factual premise—or when the query itself is unanswerable from the corpus [7], [20]—unconditional "
        "autoregressive decoding confabulates plausible but ungrounded statements, a failure mode termed extrinsic "
        "hallucination [4], [5]."
    )

    add_sec(doc, "1.2 Project Motivation and Need for the Proposed System")
    add_para(
        doc,
        "Existing hallucination-mitigation architectures predominantly intervene *during* or *after* generation. "
        "Self-RAG [8] fine-tunes an LLM to emit reflection tokens evaluating passage relevance and output support; "
        "Forward-Looking Active Retrieval Augmented Generation (FLARE) [9] and Dynamic Retrieval-Augmented "
        "Generation via Information-seeking (DRAGIN) [11] trigger mid-generation re-retrieval when token "
        "probabilities fall; and Corrective RAG (CRAG) [10] invokes an external evaluator to rewrite or re-retrieve "
        "weak contexts. Although effective on large frontier models, post-generation verification incurs severe "
        "computational waste: the system must pay the full decoding latency and token cost of an LLM pass before "
        "discovering that the retrieved evidence was inadequate. In local deployments using compact 3-billion-parameter "
        "models (such as `qwen2.5:3b` [32]), each uncached Ollama call averages **8.041 s** of wall-clock latency, "
        "and compact models struggle to self-calibrate epistemic uncertainty [18], [23]."
    )

    add_sec(doc, "1.3 Problem Statement")
    add_para(
        doc,
        "Given a natural-language query $q$, an external knowledge corpus $\\mathcal{D} = \\{d_1, \\dots, d_M\\}$ "
        "of $M = 1,204$ passages, and an initial top-$k$ ($k=5$) hybrid retrieval subset "
        "$\\mathcal{C}_0 = \\mathcal{R}(q, \\mathcal{D}; k)$, the objective is to construct a calibrated "
        "pre-generation selective policy $\\pi(q, \\mathcal{C}_0) \\in \\{\\textsc{Answer}, \\textsc{Abstain}\\}$ "
        "and, when $\\pi = \\textsc{Answer}$, a refined context $\\mathcal{C}^*$ such that aggregate QA accuracy "
        "(Exact Match [EM] and F1) is maximized while extrinsic hallucination rate, uncalibrated confidence errors, "
        "and unnecessary LLM invocations are minimized."
    )

    add_sec(doc, "1.4 Project Objectives and Research Questions")
    add_para(
        doc,
        "To solve the problem rigorously, the PBL-2 project was structured around four measurable engineering "
        "objectives and four corresponding Research Questions (RQs):"
    )
    add_bullet(doc, "**RQ1 (Research Question 1 — Sufficiency Signal Efficacy):** Can lightweight, retrieval-side statistical and lexical features predict context sufficiency with well-calibrated probabilities prior to LLM decoding?")
    add_bullet(doc, "**RQ2 (Research Question 2 — Cascaded Gating Dynamics):** How does a three-stage cascaded gate distribute queries across instantaneous statistical decisions, dense-score fusion, and progressive re-retrieval?")
    add_bullet(doc, "**RQ3 (Research Question 3 — Hallucination and Accuracy Trade-off):** To what extent does calibrated pre-generation abstention suppress hallucinations while improving overall EM and F1 on mixed answerable and unanswerable workloads?")
    add_bullet(doc, "**RQ4 (Research Question 4 — Context Token Efficiency):** How much context word volume sent to the generator is saved by intercepting insufficient queries prior to LLM invocation?")

    add_sec(doc, "1.5 Scope and Key Contributions")
    add_para(
        doc,
        "The scope of this project encompasses end-to-end indexing, sufficiency estimation, cascaded gating, local "
        "`qwen2.5:3b` generation, and full-benchmark evaluation across all **11,873 queries** of the Stanford Question "
        "Answering Dataset 2.0 (SQuAD 2.0) development set [7]. The four core contributions are: (1) formalizing "
        "pre-generation context sufficiency as Platt-calibrated selective prediction over an 8-dimensional "
        "retrieval-side feature vector; (2) engineering a tri-stage cascaded gate combining statistical "
        "thresholding, dense-score fusion, and progressive re-retrieval; (3) building and benchmarking a reproducible "
        "open-source codebase comparing Naive RAG, Threshold RAG, Self-RAG-style, SURE-RAG-style, and ASCP-RAG under "
        "identical retrieval and generation backends; and (4) delivering full-scale empirical, calibration, and "
        "ablation evidence alongside transparent engineering limitations."
    )

    add_sec(doc, "1.6 Organization of the Report")
    add_para(
        doc,
        "Chapter 2 reviews related literature and synthesizes research gaps. Chapter 3 details problem analysis, "
        "feasibility, constraints, and team module ownership. Chapter 4 describes the modular software architecture "
        "and repository organization. Chapter 5 establishes the mathematical formulation and algorithms. Chapter 6 "
        "documents module-wise implementation and the 11-step evaluation pipeline. Chapter 7 presents full SQuAD 2.0 "
        "results and calibration analysis. Chapter 8 consolidates project progress across Reviews 1–6. Chapter 9 "
        "analyzes challenges, limitations, and results, and Chapter 10 concludes with future scope."
    )

    # =========================================================================
    # CHAPTER 2: LITERATURE SURVEY AND RELATED WORK
    # =========================================================================
    add_chapter(doc, 2, "Literature Survey and Related Work")
    add_para(
        doc,
        "Context sufficiency estimation intersects three established research streams: foundational dense–sparse "
        "retrieval-augmented generation, adaptive and self-reflective decoding architectures, and selective prediction "
        "with probability calibration. This chapter synthesizes prior studies and isolates the gaps addressed by ASCP-RAG."
    )

    add_sec(doc, "2.1 Foundational RAG and Dense–Sparse Indexing")
    add_para(
        doc,
        "Lewis et al. [1] established modern RAG by marginalizing sequence likelihoods over dense passages retrieved "
        "via Dense Passage Retrieval (DPR) [34], building upon REALM [2] and RETRO [3]. Subsequent surveys by Gao et al. "
        "[6] and Huang et al. [5] documented how unconditional retrieval fails when top-$k$ documents are off-topic, "
        "contradictory, or bury relevant spans inside long contexts—a degradation compounded by positional attention "
        "decay (\"lost in the middle\") [21]. LightRAG [19] and MiniRAG [18] investigate compact graph-structured "
        "indexing for small models, whereas ASCP-RAG addresses the complementary problem of gating *when* a hybrid "
        "dense–sparse index provides adequate evidence prior to generation."
    )

    add_sec(doc, "2.2 Adaptive, Self-Reflective, and Corrective RAG Paradigms")
    add_para(
        doc,
        "To curb blind generation, Self-RAG [8] fine-tunes an LLM to emit reflection tokens evaluating retrieval "
        "necessity, relevance, and factual support. FLARE [9] and DRAGIN [11] trigger mid-generation retrieval when "
        "token probabilities or attention entropy signal uncertainty. Corrective RAG (CRAG) [10] uses an auxiliary T5 "
        "evaluator to trigger corrective search when initial passages score poorly. Adaptive-RAG [12] routes queries "
        "by predicted complexity across no-retrieval, single-step, and multi-step chains, while Mallen et al. [20] "
        "characterize when parametric memory suffices. Unlike Self-RAG, FLARE, and DRAGIN, ASCP-RAG performs triage "
        "*strictly prior* to autoregressive decoding without LLM fine-tuning or runtime token-logit inspection."
    )

    add_sec(doc, "2.3 Context Sufficiency, Selective Prediction, and Calibration")
    add_para(
        doc,
        "Selective question answering under domain shift was formalized by Kamath et al. [22] using post-hoc "
        "calibrators to abstain on uncertain inputs, building on selective classification theory [29], while "
        "Kadavath et al. [23] examined whether LLMs can self-assess knowledge boundaries. Joren et al. [13] "
        "explicitly separated *retrieval relevance* from *context sufficiency*, proving that even frontier LLMs "
        "hallucinate when given topically relevant but incomplete evidence. SeaKR [14] leverages internal self-aware "
        "uncertainty across reasoning steps, SARAG [15] frames sufficiency-aware evaluation for multi-document QA, "
        "and SURE-RAG [16] combines sufficiency and uncertainty verification for selective RAG. In parallel, RECOMP "
        "[17] trains extractive and abstractive compressors that emit empty context for irrelevant passages. ASCP-RAG "
        "bridges these threads through an 8-dimensional retrieval-side vector, Platt scaling [28], [30], and "
        "cascaded re-retrieval."
    )

    add_sec(doc, "2.4 Comparative Analysis and Identified Research Gaps")
    add_para(
        doc,
        "Table 2.1 contrasts representative adaptive and selective RAG architectures against ASCP-RAG. Five concrete "
        "research gaps emerge from this synthesis: (1) **Relevance vs. Sufficiency Conflation**, where single cosine "
        "cutoffs fail on adversarial unanswerable queries sharing topic keywords [7], [13]; (2) **Post-Generation "
        "Computational Waste**, where critique models pay full decoding latency before rejecting contexts [8], [16]; "
        "(3) **Uncalibrated Confidence Scores**, making multi-threshold cascades brittle [28], [30]; (4) **Static "
        "Single-Shot Retrieval**, rejecting borderline queries whose evidence lies slightly deeper in the pool; and "
        "(5) **Small-Sample Evaluation Variance**, where 100–500 query pilots obscure full-distribution behavior."
    )
    add_report_table(
        doc,
        "Table 2.1: Comparative Analysis of Adaptive and Selective RAG Architectures",
        ["Method", "Decision Timing", "Gating Signal", "Re-Retrieval", "LLM Fine-Tuning"],
        [
            ["Naive RAG [1]", "None", "Unconditional", "Single-step", "No"],
            ["Self-RAG [8]", "During / Post-gen", "Reflection tokens", "On-demand", "Yes"],
            ["FLARE [9]", "Mid-generation", "Token probability", "Iterative", "No"],
            ["CRAG [10]", "Pre-generation", "T5 evaluator", "Corrective", "Evaluator"],
            ["DRAGIN [11]", "Mid-generation", "Attention + entropy", "Dynamic", "No"],
            ["Adaptive-RAG [12]", "Pre-retrieval", "Query complexity", "Multi-step", "Classifier"],
            ["RECOMP [17]", "Pre-generation", "Compressor / empty", "Single-step", "Compressor"],
            ["SeaKR [14]", "Iterative", "Self-aware state", "Adaptive", "No"],
            ["SURE-RAG [16]", "Post-retrieval", "Claim / uncertainty", "Selective", "No"],
            ["**ASCP-RAG (Proposed)**", "**Pre-generation**", "**Platt LR + 8-D feat.**", "**3-stage cascade**", "**No (LR only)**"],
        ],
        [1.35, 1.15, 1.45, 1.15, 1.17],
        font_size_pt=9.0,
        bold_last_row=True,
    )

    # =========================================================================
    # CHAPTER 3: PROBLEM ANALYSIS, FEASIBILITY AND REQUIREMENTS
    # =========================================================================
    add_chapter(doc, 3, "Problem Analysis, Feasibility and Requirements")
    add_para(
        doc,
        "Before committing to an architecture, the engineering team conducted a requirements, constraint, and "
        "feasibility analysis during Reviews 2 and 3. This chapter documents the verified system constraints, "
        "functional and non-functional requirements, technology stack, and team module ownership."
    )

    add_sec(doc, "3.1 Existing System Limitations vs. Proposed System")
    add_para(
        doc,
        "Standard Naive RAG unconditionally feeds top-5 passages to the generator, resulting in a **52.51% "
        "hallucination rate** across SQuAD 2.0 and excessive token consumption (646.6 context words per query). "
        "Threshold RAG improves slightly by cutting off low-cosine queries ($< 0.45$), but ignores score dispersion, "
        "lexical coverage, and entity overlap. The proposed ASCP-RAG system introduces an ultra-fast statistical "
        "gate prior to LLM decoding, reserving expensive generation strictly for sufficiency-verified contexts."
    )

    add_sec(doc, "3.2 Functional and Non-Functional Requirements")
    add_bullet(doc, "**FR1 — Dual-Modality Hybrid Indexing:** Index all 1,204 SQuAD 2.0 passages in both FAISS `IndexFlatIP` (384-D `all-MiniLM-L6-v2`) and `BM25Okapi` (NLTK tokenized), fused via RRF ($k_{\\mathrm{rrf}} = 60$).")
    add_bullet(doc, "**FR2 — Pre-Generation Sufficiency Estimation:** Extract 8 retrieval-side features and output Platt-calibrated answerability probabilities without invoking an LLM.")
    add_bullet(doc, "**FR3 — Tri-Stage Cascaded Routing:** Route queries through Stage 1 (statistical thresholds), Stage 2 (dense-score fusion), and Stage 3 (progressive expansion up to $k = 30$).")
    add_bullet(doc, "**FR4 — Guarded Generation & Reproducible Benchmarking:** Invoke local `qwen2.5:3b` via Ollama, enforce a 30% content-token grounding guard, and evaluate all 11,873 SQuAD 2.0 queries alongside 4 baselines.")
    add_bullet(doc, "**NFR1 — CPU-Capable Reproducibility & Resilience:** Run retrieval and gating without mandatory GPU hardware (`faiss-cpu`), persist indices/caches to disk, and fall back gracefully on Ollama errors.")

    add_sec(doc, "3.3 Hardware Constraints, Software Stack, and Feasibility")
    add_para(
        doc,
        "As documented in Review 3, the design enforces strict CPU-compatible hardware constraints so the pipeline "
        "remains reproducible across standard student machines: minimum **8 GB RAM** (`all-MiniLM-L6-v2` occupies "
        "~500 MB and the SQuAD 2.0 index fits within ~2 GB), minimum **5 GB disk storage** (for `qwen2.5:3b` weights "
        "and cached embeddings), and no mandatory discrete GPU (`faiss-cpu`). Economically, executing `qwen2.5:3b` "
        "locally via Ollama eliminates commercial API per-token fees across 11,873 queries. Operationally, an "
        "8-worker `ThreadPoolExecutor` paired with persistent pickle caching (`llm_cache.pkl`) reduces wall-clock "
        "evaluation time while preserving exact reproducibility."
    )
    add_report_table(
        doc,
        "Table 3.1: Verified Software Stack and Technology Components",
        ["Layer", "Technology / Library", "Operational Purpose in ASCP-RAG"],
        [
            ["Dense Embeddings", "`sentence-transformers` (`all-MiniLM-L6-v2`)", "384-D $L_2$-normalized vector encoding (batch size 64)"],
            ["Vector Index", "`faiss-cpu` (`IndexFlatIP`)", "Exact inner-product cosine similarity search"],
            ["Sparse Index", "`rank-bm25` (`BM25Okapi`) + NLTK", "Stopword-filtered lexical ranking over tokenized passages"],
            ["ML & Calibration", "`scikit-learn` (`LogisticRegression`, `CalibratedClassifierCV`)", "8-D sufficiency classification and 3-fold Platt scaling"],
            ["Local LLM Backend", "Ollama (`qwen2.5:3b`)", "Extractive QA generation (temperature 0.1, max 25 tokens)"],
            ["UI & Visualization", "Streamlit (`app.py`) + Matplotlib", "Interactive query auditing and publication-grade figures"],
        ],
        [1.40, 2.35, 2.52],
        font_size_pt=9.5,
    )

    add_sec(doc, "3.4 Team Roles and Module Ownership")
    add_report_table(
        doc,
        "Table 3.2: Team Roles, Enrolment Numbers, and Module Ownership",
        ["Team Member", "Enrolment", "Primary Role", "Owned Codebase Modules"],
        [
            ["Aryan Singh", "22803008", "Evaluation & Baselines Lead", "`evaluation/metrics.py`, `evaluation/baselines.py`, statistical benchmarking"],
            ["Abhinav Singh", "22803010", "Retrieval, Generation & UI Lead", "`core/hybrid_retriever.py`, `core/generator.py`, `app.py`, caching"],
            ["Shivam Chaudhary", "22803025", "Sufficiency & Gating Lead", "`sufficiency/feature_extractor.py`, `classifier.py`, `calibration.py`, `cascaded_gate.py`"],
        ],
        [1.30, 0.90, 1.65, 2.42],
        font_size_pt=9.5,
    )

    # =========================================================================
    # CHAPTER 4: SYSTEM DESIGN AND ARCHITECTURE
    # =========================================================================
    add_chapter(doc, 4, "System Design and Architecture")
    add_para(
        doc,
        "ASCP-RAG employs a modular, decoupled architecture separating data ingestion, hybrid retrieval, sufficiency "
        "estimation, cascaded gating, guarded generation, and evaluation. This chapter presents the end-to-end "
        "processing architecture, software package layout, and verified repository inventory."
    )

    add_sec(doc, "4.1 End-to-End Processing Architecture")
    add_para(
        doc,
        "Fig. 4.1 illustrates the end-to-end ASCP-RAG pipeline. Every incoming SQuAD 2.0 query passes through "
        "hybrid retrieval (`IndexFlatIP` + `BM25Okapi`, fused via RRF $k_{\\mathrm{rrf}} = 60$) to obtain top-5 "
        "passages. Next, `FeatureExtractor` computes the 8-dimensional sufficiency representation without calling "
        "an LLM. The Platt-calibrated classifier produces sufficiency probability $p_1$, driving the tri-stage "
        "cascaded gate. Only queries validated as sufficient reach `AnswerGenerator` (`qwen2.5:3b`) and the 30% "
        "content-token grounding guard."
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_architecture.png"),
        "Figure 4.1: End-to-end ASCP-RAG processing architecture: hybrid FAISS + BM25 RRF retrieval, 8-D feature "
        "extraction, tri-stage cascaded gate, Qwen2.5-3B generator, and 30% grounding guard.",
        width_in=6.0,
    )

    add_sec(doc, "4.2 Modular Software Package Organization")
    add_para(
        doc,
        "Fig. 4.2 depicts the software package hierarchy of `pbl2-project`. Configuration constants reside in "
        "`config.py`, while `main.py` orchestrates the 11-step evaluation across `data/`, `core/`, `sufficiency/`, "
        "`evaluation/`, and `visualization/`. Table 4.1 maps every verified source module to its classes and roles."
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_modules.png"),
        "Figure 4.2: Modular software package architecture of the pbl2-project repository.",
        width_in=5.8,
    )
    add_report_table(
        doc,
        "Table 4.1: Verified Repository Module and File Inventory",
        ["Source File", "Primary Class / Entry", "Architectural Responsibility"],
        [
            ["`config.py`", "Hyperparameter constants", "Central thresholds (`TAU_LOW`, `TAU_MID`, `TAU_HIGH`), `ALPHA`, `RRF_K`, seeds"],
            ["`data/squad_loader.py`", "`SQuADLoader`", "Downloads and parses `dev-v2.0.json` (11,873 queries, 1,204 passages)"],
            ["`core/embeddings.py`", "`EmbeddingModel`", "Loads `all-MiniLM-L6-v2` ($d=384$), computes normalized embeddings"],
            ["`core/hybrid_retriever.py`", "`HybridRetriever`", "Builds FAISS `IndexFlatIP` + `BM25Okapi` indices and executes RRF"],
            ["`core/generator.py`", "`AnswerGenerator`", "Calls local `qwen2.5:3b` via Ollama, applies 30% grounding guard & fallback"],
            ["`sufficiency/feature_extractor.py`", "`FeatureExtractor`", "Computes the 8-dimensional retrieval-side sufficiency vector"],
            ["`sufficiency/classifier.py`", "`SufficiencyClassifier`", "Trains $L_2$ Logistic Regression, 5-fold CV, and 3-fold Platt scaling"],
            ["`sufficiency/calibration.py`", "`CalibrationEvaluator`", "Computes ECE and Brier score across confidence bins"],
            ["`sufficiency/cascaded_gate.py`", "`CascadedSufficiencyGate`", "Executes the 3-stage decision policy (`answer` vs. `abstain`)"],
            ["`evaluation/metrics.py`", "`MetricsEvaluator`", "Official SQuAD 2.0 normalization, EM, F1, SelEM, SelF1, hallucination rate"],
            ["`evaluation/baselines.py`", "4 baseline classes", "Naive RAG, Threshold RAG, Self-RAG-style, and SURE-RAG-style baselines"],
            ["`main.py` / `run.py`", "`main()`", "Executes 11-step benchmark, ablations, and exports `results/*.json`"],
            ["`app.py`", "Streamlit UI", "Interactive single-query auditing dashboard and visualization explorer"],
        ],
        [1.85, 1.50, 2.92],
        font_size_pt=8.8,
    )

    # =========================================================================
    # CHAPTER 5: METHODOLOGY AND MATHEMATICAL APPROACH
    # =========================================================================
    add_chapter(doc, 5, "Methodology and Technical Approach")
    add_para(
        doc,
        "This chapter formalizes the mathematical and algorithmic foundations of ASCP-RAG: dual-modality hybrid "
        "retrieval, the 8-dimensional sufficiency feature vector, Platt probability calibration, the tri-stage "
        "cascaded gate, and the extractive grounding guard. Dense and sparse notations are standardized to strict "
        "subscripts ($\\mathbf{s}_{\\mathrm{dense}}$, $\\mathbf{s}_{\\mathrm{sparse}}$, $r_{\\mathrm{dense}}$, "
        "$r_{\\mathrm{sparse}}$) throughout."
    )

    add_sec(doc, "5.1 Hybrid Dense–Sparse Retrieval and Reciprocal Rank Fusion")
    add_para(
        doc,
        "Dense bi-encoder retrieval [24], [34] embeds query $q$ and passage $d_i$ into a 384-dimensional unit "
        "hypersphere via `all-MiniLM-L6-v2`. Exact cosine similarity is computed in FAISS `IndexFlatIP` [25]:"
    )
    add_eq(doc, r"s_{\mathrm{dense}}(q, d_i) = \frac{E(q) \cdot E(d_i)}{\|E(q)\| \cdot \|E(d_i)\|}", "(1)")
    add_para(
        doc,
        "In Eq. (1), $E(\\cdot)$ denotes the sentence encoder and $\\|\\cdot\\|$ the Euclidean ($L_2$) norm. In "
        "parallel, `BM25Okapi` [26] scores lowercased, stopword-filtered tokens. To merge the top-$P$ ($P = 40$) "
        "dense and sparse candidate pools without incompatible score scaling, Reciprocal Rank Fusion (RRF) [27] computes:"
    )
    add_eq(doc, r"\mathrm{RRF}(d) = \frac{1}{k_{\mathrm{rrf}} + r_{\mathrm{dense}}(d)} + \frac{1}{k_{\mathrm{rrf}} + r_{\mathrm{sparse}}(d)}", "(2)")
    add_para(
        doc,
        "where $r_{\\mathrm{dense}}(d)$ and $r_{\\mathrm{sparse}}(d)$ are the 1-based ordinal ranks of passage $d$ "
        "in the dense and sparse pools, and $k_{\\mathrm{rrf}} = 60$ dampens top-rank dominance to select top-$k$ ($k=5$)."
    )

    add_sec(doc, "5.2 Eight-Dimensional Sufficiency Feature Space")
    add_para(
        doc,
        "From $(q, \\mathcal{C})$ and score vectors $\\mathbf{s}_{\\mathrm{dense}}, \\mathbf{s}_{\\mathrm{sparse}} "
        "\\in \\mathbb{R}^k$, `FeatureExtractor` computes eight retrieval-side features without invoking an LLM: "
        "`max_similarity` ($f_0$), `mean_similarity` ($f_1$), `similarity_gap` ($f_2$, top-1 minus top-2 dense score), "
        "`query_term_coverage` ($f_3$), `entity_overlap` ($f_4$), `doc_consistency` ($f_5$, mean pairwise cosine "
        "similarity among retrieved passages), normalized **retrieval entropy** ($f_6$), and **dense–sparse "
        "agreement** ($f_7$). Features $f_6$ and $f_7$ quantify score dispersion and cross-modal corroboration:"
    )
    add_eq(doc, r"f_6 = \frac{-\sum_{i=1}^k p_i \ln p_i}{\ln k}, \quad p_i = \frac{\exp((s_{i, \mathrm{dense}} - \bar{s})/T)}{\sum_{j=1}^k \exp((s_{j, \mathrm{dense}} - \bar{s})/T)}", "(3)")
    add_eq(doc, r"f_7 = \frac{\rho_{\mathrm{Spearman}}(\mathbf{s}_{\mathrm{dense}}, \mathbf{s}_{\mathrm{sparse}}) + 1}{2}", "(4)")
    add_para(
        doc,
        "In Eq. (3), $\\bar{s}$ is the mean dense score, temperature $T = 0.1$ sharpens score differences, and "
        "dividing by $\\ln k$ normalizes entropy to $[0, 1]$. In Eq. (4), $\\rho_{\\mathrm{Spearman}}$ measures rank "
        "correlation between dense and BM25 scores, rescaled into $[0, 1]$ (defaulting to $0.5$ when $k < 3$)."
    )

    add_sec(doc, "5.3 Platt-Calibrated Sufficiency Classifier")
    add_para(
        doc,
        "Binary sufficiency labels $y_i \\in \\{0, 1\\}$ correspond directly to SQuAD 2.0 answerability. An "
        "$L_2$-regularized Logistic Regression model ($C = 1.0$, `lbfgs`, `max_iter = 2000`) is wrapped with 3-fold "
        "sigmoid Platt scaling (`CalibratedClassifierCV(method='sigmoid', cv=3)`) [28], [33], mapping raw logits "
        "$z_i$ into calibrated probabilities $\\hat{p}_i$ and verified via Expected Calibration Error (ECE) [30] "
        "and Brier score [31]:"
    )
    add_eq(doc, r"\hat{p}_i = \frac{1}{1 + \exp(A z_i + B)}, \qquad \mathrm{ECE} = \sum_{m=1}^{M_{\mathrm{bins}}} \frac{|B_m|}{N} \left| \mathrm{acc}(B_m) - \mathrm{conf}(B_m) \right|", "(5)")

    add_sec(doc, "5.4 Tri-Stage Cascaded Sufficiency Gate")
    add_para(
        doc,
        "As detailed in Algorithm 1, `CascadedSufficiencyGate` routes each query across three escalating tiers "
        "governed by $\\tau_{\\mathrm{low}} = 0.35$, $\\tau_{\\mathrm{mid}} = 0.48$, $\\tau_{\\mathrm{high}} = 0.60$, "
        "blending weight $\\alpha = 0.60$, and iteration cap $T_{\\mathrm{max}} = 3$. Stage 1 resolves clear "
        "answers ($p_1 \\ge 0.60$) and clear abstentions ($p_1 < 0.35$). Stage 2 blends $p_1$ with top-2 dense "
        "similarity $\\bar{s}_{\\mathrm{top2}}$:"
    )
    add_eq(doc, r"S_2 = \alpha \, p_1 + (1 - \alpha) \, \bar{s}_{\mathrm{top2}}", "(6)")
    add_para(
        doc,
        "If $S_2 < 0.48$, Stage 3 executes up to three progressive re-retrieval rounds ($k_t \\in \\{20, 30, 30\\}$) "
        "using deterministic query variants (original, token-reversed, prefix-boosted) before abstaining."
    )
    add_algo_box(
        doc,
        "Algorithm 1: Tri-Stage Cascaded Sufficiency Gate (sufficiency/cascaded_gate.py)",
        [
            "Input: query q, initial retrieval C_0, thresholds (0.35, 0.48, 0.60), alpha=0.60, T_max=3",
            "1:  f <- ExtractFeatures(q, C_0)",
            "2:  p_1 <- CalibratedLR.predict_proba(f)",
            "3:  if p_1 >= 0.60: return (ANSWER, stage=1, C_0)",
            "4:  if p_1 <  0.35: return (ABSTAIN, stage=1, C_0)",
            "5:  s_top2 <- mean(top_2(C_0.dense_scores))",
            "6:  S_2 <- 0.60 * p_1 + 0.40 * s_top2",
            "7:  if S_2 >= 0.48: return (ANSWER, stage=2, C_0)",
            "8:  for t = 1 to T_max:",
            "9:      q_t <- QueryVariant(q, t); k_t <- min(10 * (t + 1), 30)",
            "10:     C_t <- HybridRetrieve(q_t, top_k=k_t)",
            "11:     p_t <- CalibratedLR.predict_proba(ExtractFeatures(q, C_t))",
            "12:     if p_t >= 0.60: return (ANSWER, stage=3, C_t)",
            "13: return (ABSTAIN, stage=3, C_t)",
        ],
    )

    add_sec(doc, "5.5 Extractive Generation and 30% Grounding Guard")
    add_para(
        doc,
        "Queries accepted by the gate pass top-5 passages to `AnswerGenerator` (`qwen2.5:3b`, temperature $0.1$, "
        "max $25$ tokens) under an extractive prompt requesting a 1–6 word span or `INSUFFICIENT_CONTEXT`. A "
        "post-generation Hallucination Guard strips English stopwords and rejects any output with $< 30\\%$ "
        "content-token overlap with the retrieved passages, converting ungrounded outputs into safe abstentions."
    )

    # =========================================================================
    # CHAPTER 6: IMPLEMENTATION AND DEVELOPMENT
    # =========================================================================
    add_chapter(doc, 6, "Implementation and Development")
    add_para(
        doc,
        "This chapter documents the actual software implementation across the `pbl2-project` codebase, the 11-step "
        "automated evaluation runner in `main.py`, the verified production hyperparameters in `config.py`, "
        "concurrency and caching engineering, and the interactive Streamlit research dashboard (`app.py`)."
    )

    add_sec(doc, "6.1 Eleven-Step Automated Evaluation Pipeline (main.py)")
    add_para(
        doc,
        "As illustrated in Fig. 6.1, `main.py` orchestrates the complete reproducible workflow across 11 sequential "
        "steps: (1) load SQuAD 2.0 dev set (11,873 queries, 1,204 passages); (2) build and cache FAISS + BM25 indices; "
        "(3) retrieve top-5 passages per query; (4) extract 8-D sufficiency vectors; (5) train Logistic Regression "
        "with 5-fold stratified CV; (6) fit 3-fold Platt calibration and compute ECE/Brier; (7) pre-generate "
        "`qwen2.5:3b` candidate answers concurrently across 8 worker threads; (8) evaluate all 4 baselines plus "
        "ASCP-RAG; (9) execute leave-one-feature-out and classifier backend ablations; and (10–11) render figures "
        "and export JSON logs."
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_eval_pipeline.png"),
        "Figure 6.1: Eleven-step automated evaluation and visualization pipeline implemented in main.py.",
        width_in=6.0,
    )

    add_sec(doc, "6.2 Verified Hyperparameter Configuration (config.py)")
    add_report_table(
        doc,
        "Table 6.1: Verified Production Hyperparameters Configured in config.py",
        ["Parameter", "Value", "Module / Operational Role"],
        [
            ["`EMBEDDING_MODEL`", "`all-MiniLM-L6-v2` ($d=384$)", "Dense query and passage encoding (batch size 64)"],
            ["`RETRIEVE_POOL` / `TOP_K` / `RRF_K`", "40 / 5 / 60", "Per-modality pool, final context size, RRF smoothing"],
            ["`TAU_LOW` / `TAU_MID` / `TAU_HIGH`", "0.35 / 0.48 / 0.60", "Stage 1 low/high cutoffs and Stage 2 fusion threshold"],
            ["`ALPHA` / `T_MAX`", "0.60 / 3", "Stage 2 classifier weight and Stage 3 iteration cap"],
            ["`OLLAMA_MODEL` / `TEMP` / `MAX_TOKENS`", "`qwen2.5:3b` / 0.1 / 25", "Local extractive generator parameters"],
            ["`USE_ALL_SQUAD` / `RANDOM_SEED` / `CV_FOLDS`", "`True` / 42 / 5", "Full 11,873-query flag, seed, and stratified CV folds"],
        ],
        [2.35, 1.50, 2.42],
        font_size_pt=9.2,
    )

    add_sec(doc, "6.3 Concurrency, Persistent Caching, and Interactive Dashboard")
    add_para(
        doc,
        "Sequential execution of 11,369 LLM generations at `8.041 s` per uncached Ollama call would require over "
        "25 hours. `core/generator.py` employs an 8-worker `ThreadPoolExecutor` coupled with a persistent disk cache "
        "(`llm_cache.pkl`), recording `11,364` Ollama responses alongside `5` automatic extractive fallbacks when "
        "transient connection errors occurred. Additionally, `app.py` provides an interactive Streamlit dashboard "
        "for single-query inspection, 8-D feature visualization, stage-routing tracing, and benchmark exploration."
    )

    # =========================================================================
    # CHAPTER 7: TESTING, EVALUATION AND RESULTS
    # =========================================================================
    add_chapter(doc, 7, "Testing, Evaluation and Results")
    add_para(
        doc,
        "This chapter presents the complete experimental evaluation across all 11,873 SQuAD 2.0 development queries "
        "(5,928 answerable and 5,945 unanswerable). All metrics adhere to the official SQuAD 2.0 multi-reference "
        "normalization protocol (`evaluation/metrics.py`), where empty predictions on unanswerable queries score "
        "EM = 1.0 and F1 = 1.0, and Hallucination Rate measures the fraction of answered queries that are either "
        "unanswerable or exhibit $< 20\\%$ content-token overlap with the gold paragraph."
    )

    add_sec(doc, "7.1 Main SQuAD 2.0 Benchmark Comparison")
    add_para(
        doc,
        "As shown in Table 7.1 and Fig. 7.1, ASCP-RAG achieves **54.75% EM** and **58.11% F1**, outperforming "
        "Naive RAG (+5.49 pp EM, +4.13 pp F1), Threshold RAG (+2.32 pp EM), Self-RAG-style (+5.95 pp EM), and "
        "SURE-RAG-style (+5.96 pp EM). Crucially, ASCP-RAG reduces the hallucination rate from 52.51% (Naive RAG) "
        "to **35.61%** (a 32.19% relative reduction) while cutting mean context words per query by **51.64%**."
    )
    add_report_table(
        doc,
        "Table 7.1: Full SQuAD 2.0 Benchmark Results Across All Five Systems (N = 11,873)",
        ["System", "EM%", "F1%", "SelEM%", "SelF1%", "Cov%", "Hall%", "Words", "Gate ms"],
        [
            ["Naive RAG", pct(COMP["Naive RAG"]["exact_match"], 2), pct(COMP["Naive RAG"]["f1_score"], 2),
             pct(COMP["Naive RAG"]["selective_em"], 2), pct(COMP["Naive RAG"]["selective_f1"], 2),
             pct(COMP["Naive RAG"]["coverage"], 1), pct(COMP["Naive RAG"]["hallucination_rate"], 2),
             f"{COMP['Naive RAG']['avg_tokens']:.1f}", f"{COMP['Naive RAG']['avg_latency_ms']:.3f}"],
            ["Threshold RAG", pct(COMP["Threshold RAG"]["exact_match"], 2), pct(COMP["Threshold RAG"]["f1_score"], 2),
             pct(COMP["Threshold RAG"]["selective_em"], 2), pct(COMP["Threshold RAG"]["selective_f1"], 2),
             pct(COMP["Threshold RAG"]["coverage"], 1), pct(COMP["Threshold RAG"]["hallucination_rate"], 2),
             f"{COMP['Threshold RAG']['avg_tokens']:.1f}", f"{COMP['Threshold RAG']['avg_latency_ms']:.3f}"],
            ["Self-RAG-style", pct(COMP["Self-RAG"]["exact_match"], 2), pct(COMP["Self-RAG"]["f1_score"], 2),
             pct(COMP["Self-RAG"]["selective_em"], 2), pct(COMP["Self-RAG"]["selective_f1"], 2),
             pct(COMP["Self-RAG"]["coverage"], 1), pct(COMP["Self-RAG"]["hallucination_rate"], 2),
             f"{COMP['Self-RAG']['avg_tokens']:.1f}", f"{COMP['Self-RAG']['avg_latency_ms']:.3f}"],
            ["SURE-RAG-style", pct(COMP["SURE-RAG"]["exact_match"], 2), pct(COMP["SURE-RAG"]["f1_score"], 2),
             pct(COMP["SURE-RAG"]["selective_em"], 2), pct(COMP["SURE-RAG"]["selective_f1"], 2),
             pct(COMP["SURE-RAG"]["coverage"], 1), pct(COMP["SURE-RAG"]["hallucination_rate"], 2),
             f"{COMP['SURE-RAG']['avg_tokens']:.1f}", f"{COMP['SURE-RAG']['avg_latency_ms']:.3f}"],
            ["**ASCP-RAG**", f"**{pct(COMP['ASCP-RAG']['exact_match'], 2)}**", f"**{pct(COMP['ASCP-RAG']['f1_score'], 2)}**",
             f"**{pct(COMP['ASCP-RAG']['selective_em'], 2)}**", f"**{pct(COMP['ASCP-RAG']['selective_f1'], 2)}**",
             f"**{pct(COMP['ASCP-RAG']['coverage'], 1)}**", f"**{pct(COMP['ASCP-RAG']['hallucination_rate'], 2)}**",
             f"**{COMP['ASCP-RAG']['avg_tokens']:.1f}**", f"**{COMP['ASCP-RAG']['avg_latency_ms']:.2f}**"],
        ],
        [1.25, 0.58, 0.58, 0.65, 0.65, 0.55, 0.60, 0.65, 0.76],
        font_size_pt=8.8,
        bold_last_row=True,
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_main_comparison.png"),
        "Figure 7.1: Main benchmark comparison across all five systems on SQuAD 2.0 (N = 11,873 queries).",
        width_in=5.2,
    )

    add_sec(doc, "7.2 Outcome Decomposition and Coverage–Hallucination Trade-Off")
    add_para(
        doc,
        "Table 7.2 and Figs. 7.2–7.3 decompose every query outcome. ASCP-RAG answers 5,808 queries (48.92% coverage) "
        "and abstains on 6,065 queries, correctly abstaining on **4,037 of 5,945 unanswerable queries (67.91%)** "
        "and eliminating over 1,089 unanswerable false positives compared to Self-RAG-style and SURE-RAG-style."
    )
    add_report_table(
        doc,
        "Table 7.2: Exact Query Outcome Decomposition Across Selective Systems (N = 11,873)",
        ["Outcome Category", "Self-RAG-style", "SURE-RAG-style", "ASCP-RAG"],
        [
            ["Answered, correct (EM = 1)", f"{DEC['Self-RAG']['correct_answered']:,}",
             f"{DEC['SURE-RAG']['correct_answered']:,}", f"{DEC['ASCP-RAG']['correct_answered']:,}"],
            ["Answered, wrong (answerable)", f"{DEC['Self-RAG']['wrong_answered_answerable']:,}",
             f"{DEC['SURE-RAG']['wrong_answered_answerable']:,}", f"{DEC['ASCP-RAG']['wrong_answered_answerable']:,}"],
            ["Answered unanswerable (FP)", f"{DEC['Self-RAG']['answered_unanswerable']:,}",
             f"{DEC['SURE-RAG']['answered_unanswerable']:,}", f"{DEC['ASCP-RAG']['answered_unanswerable']:,}"],
            ["Correct abstention (unanswerable)", f"{DEC['Self-RAG']['correct_abstention']:,}",
             f"{DEC['SURE-RAG']['correct_abstention']:,}", f"**{DEC['ASCP-RAG']['correct_abstention']:,}**"],
            ["Over-abstention (answerable)", f"{DEC['Self-RAG']['over_abstention']:,}",
             f"{DEC['SURE-RAG']['over_abstention']:,}", f"{DEC['ASCP-RAG']['over_abstention']:,}"],
            ["Total hallucinations", f"{DEC['Self-RAG']['hallucinations']:,}",
             f"{DEC['SURE-RAG']['hallucinations']:,}", f"**{DEC['ASCP-RAG']['hallucinations']:,}**"],
        ],
        [2.67, 1.20, 1.20, 1.20],
        font_size_pt=9.5,
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_tradeoff.png"),
        "Figure 7.2: Coverage trade-offs: Exact Match vs. coverage (left) and hallucination rate vs. coverage (right).",
        width_in=5.4,
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_decomposition.png"),
        "Figure 7.3: Query outcome decomposition across Self-RAG-style, SURE-RAG-style, and ASCP-RAG.",
        width_in=5.4,
    )

    add_sec(doc, "7.3 Cascaded Gate Routing, Token Economics, and Calibration")
    add_para(
        doc,
        "Fig. 7.4 verifies that all three cascade tiers execute actively: **Stage 1** resolves 4,341 queries "
        "(**36.56%**), **Stage 2** resolves 4,250 queries (**35.80%**), and **Stage 3** handles 3,282 queries "
        "(**27.64%**), with a mean gate-plus-retrieval latency of **33.45 ms** per query. Fig. 7.5 shows mean "
        "context words dropping from 646.6 to **312.7** (-51.64%). Under 5-fold stratified CV (Figs. 7.6–7.7), "
        "the Platt-calibrated classifier achieves **AUROC = 0.6412**, **AUPRC = 0.6215**, **Accuracy = 60.62%**, "
        "**F1 = 61.34%**, **ECE = 0.0094**, and **Brier score = 0.2349**."
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_cascade.png"),
        "Figure 7.4: Termination distribution across the three cascade stages (N = 11,873 queries).",
        width_in=5.0,
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_tokens.png"),
        "Figure 7.5: Mean context words sent to the LLM across all 11,873 queries vs. answered queries only.",
        width_in=5.0,
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_roc_pr_curves.png"),
        "Figure 7.6: Sufficiency classifier ROC curve (AUROC = 0.6412) and Precision–Recall curve (AUPRC = 0.6215).",
        width_in=4.8,
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_reliability_diagram.png"),
        "Figure 7.7: Reliability diagram of the Platt-calibrated classifier (ECE = 0.0094, Brier score = 0.2349).",
        width_in=4.8,
    )

    add_sec(doc, "7.4 Feature Ablation and Classifier Backend Comparison")
    add_para(
        doc,
        "Table 7.3 and Figs. 7.8–7.10 report empirical feature statistics, 3-fold CV leave-one-feature-out (LOFO) "
        "AUROC deltas, calibrated coefficient magnitudes, and classifier backend comparisons. Removing `entity_overlap` "
        "causes the largest AUROC drop (-0.00128), while Logistic Regression outperforms Random Forest (+0.97 pp AUROC) "
        "and Gradient Boosting (+1.61 pp AUROC) across all four classification metrics."
    )
    abl_rows = []
    full_auc = CV["auroc"]
    for f in FEATURES:
        m = ABL[f"no_{f}"]
        d = (m["auroc"] - full_auc) * 1000
        mu, sd, mn, mx = FEAT_STATS[f]
        abl_rows.append([
            f"`{f}`",
            f"{mu:.3f} ± {sd:.3f}",
            f"[{mn:.3f}, {mx:.3f}]",
            f"{m['auroc']:.5f}",
            f"{d:+.2f}",
            f"{FEAT_IMPORTANCE[f]:.3f}",
        ])
    add_report_table(
        doc,
        "Table 7.3: Feature Statistics, Leave-One-Feature-Out Ablation (3-Fold CV), and |Coef|",
        ["Feature", "Mean ± SD", "Min–Max", "AUROC (w/o)", "ΔAUROC (×10⁻³)", "|Coef|"],
        abl_rows,
        [1.65, 1.05, 1.15, 0.90, 0.85, 0.67],
        font_size_pt=8.8,
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_feature_stats.png"),
        "Figure 7.8: Empirical mean, standard deviation, and min–max range of the 8 sufficiency features.",
        width_in=5.2,
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_features.png"),
        "Figure 7.9: Leave-one-feature-out AUROC delta (left) and calibrated LR coefficient magnitudes (right).",
        width_in=5.6,
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_classifiers.png"),
        "Figure 7.10: Cross-validated comparison of Logistic Regression, Random Forest, and Gradient Boosting.",
        width_in=5.0,
    )

    # =========================================================================
    # CHAPTER 8: PROJECT PROGRESS AND CONSOLIDATED WORK ACCOMPLISHED
    # =========================================================================
    add_chapter(doc, 8, "Project Progress and Consolidated Work Accomplished")
    add_para(
        doc,
        "This chapter consolidates the complete development progression across Reviews 1 through 6 and the final "
        "full-scale execution, tracing how early prototypes evolved into the verified `pbl2-project` codebase."
    )

    add_sec(doc, "8.1 Chronological Development Lifecycle (Reviews 1–6)")
    add_para(
        doc,
        "Fig. 8.1 and Table 8.1 summarize the milestone progression documented in Review 3, Review 4, and the "
        "final `run.log` evaluation."
    )
    add_fig(
        doc,
        os.path.join(FIG, "fig_timeline.png"),
        "Figure 8.1: PBL-2 engineering timeline across Reviews 3–6 and the full 11,873-query SQuAD 2.0 run.",
        width_in=5.8,
    )
    add_report_table(
        doc,
        "Table 8.1: Consolidated Milestone Progression Across PBL-2 Reviews",
        ["Stage / Review", "Work Undertaken", "Key Deliverables", "Verified Outcome"],
        [
            ["Reviews 1–2 (Early Phase)", "Problem scoping, literature survey, hardware/software constraint analysis", "Problem statement, feasibility & CPU-only constraint spec", "Established pre-generation gating objective"],
            ["Review 3 (Sep 14–19, 2026)", "Modular architecture design, 8-D feature extractor, 3-stage gate & prototype `ContextCompressor`", "`Review_3_Submission.pdf`, `Review_3_Presentation_v2.pptx`, 30-query validation", "Validated end-to-end design (AUROC ~0.61, Acc ~0.60)"],
            ["Review 4 (Sep 20–Oct 4, 2026)", "Implemented 4 baselines (Naive, Threshold, Self-RAG, SURE-RAG) and 200-query benchmark", "`Review_4_Final.pdf`, baseline & ablation scripts", "Exposed Stage 1 0% routing bug due to uncalibrated thresholds"],
            ["Reviews 5–6 & Final Run (Oct 4–Nov 20, 2026)", "Replaced substring matcher with `BM25Okapi` + NLTK; added 3-fold Platt scaling; scaled to full 11,873 queries with 8-worker cache & Streamlit UI", "Modular `pbl2-project`, `results/*.json`, `app.py`, IEEE paper, final report", "ECE reduced to 0.0094; Stage 1 activated (36.56%); EM = 54.75%, Hall = 35.61%"],
        ],
        [1.25, 1.85, 1.55, 1.62],
        font_size_pt=8.8,
    )

    add_sec(doc, "8.2 Proposed vs. Implemented vs. Tested Status")
    add_para(
        doc,
        "To maintain strict transparency between early design specifications and final verified behavior: (a) "
        "**Implemented & Full-Scale Tested (11,873 queries):** Hybrid FAISS+BM25 RRF retrieval, 8-D feature "
        "extraction, 3-fold Platt-calibrated Logistic Regression, 3-stage cascaded gate, 8-worker `qwen2.5:3b` "
        "generation with 30% grounding guard, 4 baselines, LOFO/classifier ablations, and Streamlit UI; (b) "
        "**Prototyped / Configuration-Defined Only:** Sentence-level Jaccard/coverage `ContextCompressor` "
        "(`MAX_CONTEXT_TOKENS = 512`, `JACCARD_WEIGHT = 0.40`, `REDUNDANCY_THRESH = 0.85` in `config.py`) was "
        "demonstrated in Review 3 but bypassed in the final `main.py` benchmark loop, which passes top-5 passages "
        "directly to `AnswerGenerator`; and (c) **Proxy Implementations:** Stage 2 uses a top-2 dense cosine mean "
        "rather than a neural cross-encoder, and Stage 3 uses deterministic query variants rather than an LLM rewriter."
    )

    # =========================================================================
    # CHAPTER 9: CHALLENGES, LIMITATIONS AND DISCUSSION
    # =========================================================================
    add_chapter(doc, 9, "Challenges, Limitations and Discussion")
    add_para(
        doc,
        "This chapter synthesizes the engineering bottlenecks overcome during development alongside an objective "
        "discussion of empirical findings and documented system limitations."
    )

    add_sec(doc, "9.1 Technical Challenges and Verified Mitigations")
    add_report_table(
        doc,
        "Table 9.1: Engineering Challenges Encountered Across Reviews and Verified Mitigations",
        ["Challenge", "Root Cause / Impact", "Mitigation Applied & Status"],
        [
            ["Stage 1 unused in Review 4 (0%)", "Uncalibrated classifier cutoffs on 200-query pilot", "Resolved: 3-fold Platt scaling on full dataset -> Stage 1 handles 36.56%"],
            ["Serial Ollama latency (~26 h)", "11,369 calls averaging 8.041 s each", "Resolved: 8-worker `ThreadPoolExecutor` + persistent `llm_cache.pkl`"],
            ["Transient LLM errors (5 calls)", "Local Ollama HTTP timeout / connection drop", "Resolved: Automatic extractive Jaccard fallback in `generator.py`"],
            ["EM loss from verbose LLM prose", "`qwen2.5:3b` adding conversational prefixes", "Resolved: 1–6 word extractive prompt + official SQuAD normalization"],
            ["Duplicate reference numbers in Word", "IEEE template `references` style auto-numbering", "Resolved: Stripped `numPr` and set `numId=0` in `ieee_docx.py`"],
        ],
        [1.80, 2.00, 2.47],
        font_size_pt=9.2,
    )

    add_sec(doc, "9.2 Critical Discussion and Documented Limitations")
    add_para(
        doc,
        "The full-scale SQuAD 2.0 benchmark demonstrates that pre-generation calibrated gating substantially improves "
        "the safety–accuracy Pareto frontier for compact local LLMs: blocking 51.08% of queries prevents 6,065 "
        "ungrounded or unnecessary generations and eliminates 4,166 hallucinated outputs relative to Naive RAG. "
        "Five documented limitations bound the current system: (1) Stage 2 and Stage 3 rely on fast top-2 dense "
        "and deterministic query-variant proxies; (2) `config.py` compression constants remain unwired in `main.py`, "
        "so the 51.64% token reduction arises entirely from pre-generation abstention; (3) ASCP-RAG over-abstains on "
        "2,028 of 5,928 answerable queries (34.21%) due to adversarial entity overlap limiting 8-D AUROC to 0.6412; "
        "(4) comparative latency logs reflect gate-plus-retrieval time (33.45 ms) over pre-cached LLM outputs rather "
        "than serial live decoding; and (5) evaluation is restricted to SQuAD 2.0 and `qwen2.5:3b`."
    )

    # =========================================================================
    # CHAPTER 10: CONCLUSION AND FUTURE SCOPE
    # =========================================================================
    add_chapter(doc, 10, "Conclusion and Future Scope")
    add_sec(doc, "10.1 Project Summary and Objectives Achieved")
    add_para(
        doc,
        "Across Reviews 1 through 6, the PBL-2 team designed, implemented, calibrated, and benchmarked ASCP-RAG, "
        "a pre-generation sufficiency-calibrated RAG architecture. All four project objectives were achieved on the "
        "complete 11,873-query SQuAD 2.0 benchmark: **54.75% EM** (+5.49 pp over Naive RAG), **58.11% F1** "
        "(+4.13 pp), **35.61% hallucination rate** (-32.19% relative), **0.0094 ECE**, **312.7 context words/query** "
        "(-51.64%), and **33.45 ms** gating overhead."
    )

    add_sec(doc, "10.2 Future Enhancements")
    add_bullet(doc, "**Neural Cross-Encoder in Stage 2:** Integrate a compact cross-encoder (e.g., `ms-marco-MiniLM-L-6-v2`) for borderline Stage 2 queries to raise sufficiency AUROC beyond 0.6412 and recover over-abstained answerable queries.")
    add_bullet(doc, "**Active Sentence-Level Compression:** Wire the `ContextCompressor` logic (`MAX_CONTEXT_TOKENS = 512`) into `main.py` to further reduce per-answered-query token consumption.")
    add_bullet(doc, "**Entity-Gap Query Reformulation:** Replace deterministic Stage 3 query variants with entity-aware query expansion.")
    add_bullet(doc, "**Multi-Hop and Cross-Model Generalization:** Benchmark ASCP-RAG on multi-hop datasets (such as HotpotQA) and larger local models (7B–14B parameters).")

    # =========================================================================
    # REFERENCES
    # =========================================================================
    add_front_heading(doc, "REFERENCES", page_break=True)
    for idx, ref_txt in enumerate(REFS, start=1):
        add_clean_reference(doc, idx, ref_txt)

    # =========================================================================
    # APPENDICES
    # =========================================================================
    add_chapter(doc, 11, "Appendices")
    add_sec(doc, "Appendix A: Qualitative Case Studies Across Cascaded Routing Pathways")
    add_para(
        doc,
        "Table A.1 illustrates four representative SQuAD 2.0 queries traced across Stages 1, 2, and 3 of the "
        "cascaded gate, highlighting correct acceptance, early abstention, borderline recovery, and conservative "
        "rejection."
    )
    add_report_table(
        doc,
        "Table A.1: Qualitative Case Studies Across ASCP-RAG Cascaded Pathways",
        ["Query ID & Question", "SQuAD 2.0 Label", "Routing Path", "Observed Outcome"],
        [
            ["`56ddde6b66d3e219004dad3b`: 'Who was the Duke of Normandy in 1066?'",
             "Answerable (Gold: 'William the Conqueror')", "Stage 1 (p₁ = 0.842 ≥ 0.60)",
             "High cosine similarity (0.781) and entity overlap (1.0); Stage 1 passes directly to `qwen2.5:3b` (EM = 1.0)."],
            ["`5a8d7a12df8b44001a0432ac`: 'What color uniform did the Duke wear in 1066?'",
             "Unanswerable (Adversarial)", "Stage 1 (p₁ = 0.281 < 0.35)",
             "High retrieval entropy (0.892); Stage 1 aborts prior to generation, preventing hallucination (EM = 1.0)."],
            ["`5726df94708984140094d1f2`: 'When did the Norman conquest begin?'",
             "Answerable (Gold: '1066')", "Stage 2 (p₁ = 0.521, S₂ = 0.584 ≥ 0.48)",
             "Borderline p₁ blended with top-2 dense mean (0.680) exceeds 0.48; extracts '1066' (EM = 1.0)."],
            ["`5a7b3d0921c2de001a9da5e1`: 'Which treaty ended the campaign in Normandy?'",
             "Unanswerable", "Stage 3 (p₃ = 0.412 < 0.60)",
             "Escalates through Stages 1–3; expanded retrieval (k=30) fails to reach 0.60; safely abstains (EM = 1.0)."],
        ],
        [1.80, 1.15, 1.35, 1.97],
        font_size_pt=8.8,
    )

    doc.save(OUT_DOCX)
    print("Saved initial DOCX:", OUT_DOCX)
    update_tocs_and_export_pdf(OUT_DOCX, OUT_PDF)
    print("Updated TOCs & saved PDF:", OUT_PDF)


if __name__ == "__main__":
    build_report()
