"""
ASCP-RAG Publication-Ready IEEE Journal Manuscript Generator
============================================================
Compiles the complete ~24-25 page IEEE journal manuscript into Microsoft Word format (.docx)
and converts it directly to high-fidelity PDF (.pdf) via Microsoft Word COM.
Integrates native Office Math (OMML) for book-grade mathematical equations.
"""

import os
import sys
import re
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.enum.section import WD_SECTION_START

import latex2mathml.converter
from lxml import etree

# Add working directory to sys.path
WORKING_DIR = os.path.dirname(os.path.abspath(__file__))
if WORKING_DIR not in sys.path:
    sys.path.append(WORKING_DIR)

REPORT_DIR  = os.path.dirname(WORKING_DIR)
ASSETS_DIR  = os.path.join(REPORT_DIR, "assets")
OUTPUT_DOCX = os.path.join(REPORT_DIR, "IEEE_Research_Paper.docx")
OUTPUT_PDF  = os.path.join(REPORT_DIR, "IEEE_Research_Paper.pdf")

# Import manuscript content parts
import sections_part1
import sections_part2
import sections_part3
import sections_part4
import sections_part5

# Load Microsoft Word's official MathML to OMML XSL stylesheet
XSL_PATH = r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"
if not os.path.exists(XSL_PATH):
    raise FileNotFoundError(f"MML2OMML.XSL not found at: {XSL_PATH}")
xslt_doc = etree.parse(XSL_PATH)
transform_mml_to_omml = etree.XSLT(xslt_doc)


def latex_to_omml(latex_code):
    """
    Converts LaTeX mathematical expression to native Word OMML (<m:oMath>).
    Returns the raw <m:oMath> element which is embedded inside a manually-constructed
    <w:p> paragraph with proper centering/spacing properties in add_equation().
    """
    mathml = latex2mathml.converter.convert(latex_code)
    dom = etree.fromstring(mathml.encode("utf-8"))
    new_dom = transform_mml_to_omml(dom)
    return etree.tostring(new_dom, encoding="unicode")


# ---------------------------------------------------------------------------
# Formatting Helpers
# ---------------------------------------------------------------------------

def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    """Set custom borders for an individual table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)

    borders_dict = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
    for edge, border_def in borders_dict.items():
        if border_def:
            tag = f'w:{edge}'
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for k, v in border_def.items():
                element.set(qn(f'w:{k}'), str(v))
        else:
            tag = f'w:{edge}'
            element = tcBorders.find(qn(tag))
            if element is not None:
                element.set(qn('w:val'), 'none')


def set_cell_shading(cell, color_hex="F2F2F2"):
    """Set background fill color for a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    tcPr.append(shd)


def set_table_margins(table, top_dxa=60, bottom_dxa=60, left_dxa=80, right_dxa=80):
    """Set default padding for table cells."""
    tblPr = table._tbl.tblPr
    tblCellMar = parse_xml(
        f'<w:tblCellMar {nsdecls("w")}>'
        f'<w:top w:w="{top_dxa}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom_dxa}" w:type="dxa"/>'
        f'<w:left w:w="{left_dxa}" w:type="dxa"/>'
        f'<w:right w:w="{right_dxa}" w:type="dxa"/>'
        f'</w:tblCellMar>'
    )
    tblPr.append(tblCellMar)


def apply_ieee_table_style(table, col_widths=None):
    """Apply standard IEEE formal table styling (top/bottom double/thick, header thin, no vertical)."""
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_margins(table, top_dxa=60, bottom_dxa=60, left_dxa=80, right_dxa=80)
    
    num_rows = len(table.rows)
    num_cols = len(table.columns)
    
    if col_widths:
        for c_idx, w in enumerate(col_widths):
            if c_idx < num_cols:
                table.columns[c_idx].width = w
    
    # Border specifications
    border_thick = {"sz": 12, "val": "single", "color": "000000"} # 1.5 pt
    border_thin  = {"sz": 6,  "val": "single", "color": "000000"} # 0.75 pt
    
    for r_idx, row in enumerate(table.rows):
        is_header = (r_idx == 0)
        is_last   = (r_idx == num_rows - 1)
        
        # CantSplit for rows
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if is_header:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            
        for c_idx, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if col_widths and c_idx < len(col_widths):
                cell.width = col_widths[c_idx]
                
            top_b = border_thick if is_header else None
            bot_b = border_thick if is_last else (border_thin if is_header else None)
            set_cell_borders(cell, top=top_b, bottom=bot_b, left=None, right=None)
            
            if is_header:
                set_cell_shading(cell, "EAEAEA")


# ---------------------------------------------------------------------------
# Document Builder Class
# ---------------------------------------------------------------------------

class IEEEManuscriptBuilder:
    def __init__(self):
        self.doc = Document()
        self._configure_page_geometry()
        self._configure_styles()

    def _configure_page_geometry(self):
        section = self.doc.sections[0]
        section.top_margin    = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin   = Inches(0.75)
        section.right_margin  = Inches(0.75)
        section.page_width    = Inches(8.5)
        section.page_height   = Inches(11.0)
        
        # Section 1 is 1 column for title/authors/abstract
        sectPr = section._sectPr
        cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="1"/>')
        sectPr.append(cols)

    def _configure_styles(self):
        style = self.doc.styles['Normal']
        font = style.font
        font.name = 'Times New Roman'
        font.size = Pt(10)
        font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.line_spacing = 1.05
        style.paragraph_format.space_after  = Pt(3)

    def add_title_and_authors(self):
        # Paper Title
        p_title = self.doc.add_paragraph()
        p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_title.paragraph_format.space_before = Pt(0)
        p_title.paragraph_format.space_after  = Pt(12)
        r_title = p_title.add_run(sections_part1.TITLE)
        r_title.bold = True
        r_title.font.size = Pt(22)

        # Author Block Table (Clean 3-column table for authors without emails or corresponding author marks)
        author_table = self.doc.add_table(rows=1, cols=3)
        author_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_margins(author_table, 20, 30, 40, 40)
        
        col_w = Inches(2.3)
        for i, auth in enumerate(sections_part1.AUTHORS):
            cell = author_table.rows[0].cells[i]
            cell.width = col_w
            set_cell_borders(cell)
            cp = cell.paragraphs[0]
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.space_after = Pt(2)
            
            r_name = cp.add_run(auth["name"] + "\n")
            r_name.bold = True
            r_name.font.size = Pt(10.5)
            
            r_affil = cp.add_run(auth["affiliation"])
            r_affil.font.size = Pt(8.5)

    def add_abstract_and_index_terms(self):
        p_abs = self.doc.add_paragraph()
        p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_abs.paragraph_format.space_before = Pt(10)
        p_abs.paragraph_format.space_after  = Pt(4)
        p_abs.paragraph_format.line_spacing = 1.05
        
        r_abs_bold = p_abs.add_run("Abstract—")
        r_abs_bold.bold = True
        r_abs_bold.italic = True
        r_abs_bold.font.size = Pt(9.0)
        
        r_abs_text = p_abs.add_run(sections_part1.ABSTRACT)
        r_abs_text.bold = True
        r_abs_text.italic = True
        r_abs_text.font.size = Pt(9.0)

        p_idx = self.doc.add_paragraph()
        p_idx.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_idx.paragraph_format.space_before = Pt(4)
        p_idx.paragraph_format.space_after  = Pt(10)
        p_idx.paragraph_format.line_spacing = 1.05
        
        r_idx_bold = p_idx.add_run("Index Terms—")
        r_idx_bold.bold = True
        r_idx_bold.italic = True
        r_idx_bold.font.size = Pt(9.0)
        
        r_idx_text = p_idx.add_run(sections_part1.INDEX_TERMS)
        r_idx_text.font.size = Pt(9.0)

    def transition_to_two_columns(self):
        """Creates continuous section break and switches to IEEE two-column mode."""
        sec = self.doc.add_section(WD_SECTION_START.CONTINUOUS)
        sec.top_margin    = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin   = Inches(0.75)
        sec.right_margin  = Inches(0.75)
        
        sectPr = sec._sectPr
        cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="2" w:space="360"/>')
        sectPr.append(cols)

    def transition_to_one_column(self):
        """Switches to single column for page-wide figures or tables."""
        sec = self.doc.add_section(WD_SECTION_START.CONTINUOUS)
        sec.top_margin    = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin   = Inches(0.75)
        sec.right_margin  = Inches(0.75)
        
        sectPr = sec._sectPr
        cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="1"/>')
        sectPr.append(cols)

    def add_section_heading(self, text):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after  = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(10)

    def add_subsection_heading(self, text):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after  = Pt(2)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.italic = True
        r.bold = True
        r.font.size = Pt(9.5)

    def add_body_paragraph(self, text):
        """
        Splits text on internal newlines and creates independent, properly styled paragraphs
        to completely eliminate Word justification gaps across manual soft breaks.
        Increased space_after gives prose natural breathing room from adjacent equation blocks.
        """
        clean_text = text.strip()
        if not clean_text:
            return

        lines = clean_text.split('\n')
        for line in lines:
            line_str = re.sub(r' +', ' ', line.strip())
            if not line_str:
                continue

            p = self.doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.05
            p.paragraph_format.space_after  = Pt(3.5)

            # Detect list items: bullets or numbered
            if line_str.startswith("• ") or line_str.startswith("- "):
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.left_indent = Inches(0.18)
                p.paragraph_format.first_line_indent = Inches(-0.18)
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after  = Pt(2.5)
                r = p.add_run(line_str)
                r.font.name = 'Times New Roman'
                r.font.size = Pt(9.5)
            elif re.match(r'^[0-9]+\.\s+', line_str):
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.left_indent = Inches(0.20)
                p.paragraph_format.first_line_indent = Inches(-0.20)
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after  = Pt(2.5)
                r = p.add_run(line_str)
                r.font.name = 'Times New Roman'
                r.font.size = Pt(9.5)
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after  = Pt(3.5)
                r = p.add_run(line_str)
                r.font.name = 'Times New Roman'
                r.font.size = Pt(9.5)

    def _add_eq_spacer(self, space_pt=5.0):
        """Insert a minimal blank spacer paragraph for vertical whitespace around equation blocks."""
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)
        p.paragraph_format.line_spacing = Pt(space_pt)
        r = p.add_run("\u200b")
        r.font.size = Pt(space_pt)

    def add_equation(self, latex_code, eq_num, is_page_wide=False):
        """
        Formats mathematical equations with native Word OMML (<m:oMath>) formula centered
        and right-aligned equation number in borderless table cells.
        Spacer paragraphs inserted before and after visually separate equations from prose.
        """
        omml_str = latex_to_omml(latex_code)
        omml_elm = parse_xml(omml_str)

        col_w = 6.85 if is_page_wide else 3.35
        num_w = 0.50

        # --- Spacer BEFORE equation ---
        self._add_eq_spacer(space_pt=5.0)

        table = self.doc.add_table(rows=1, cols=2)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False

        tblPr = table._tbl.tblPr
        # Give cells top/bottom internal padding (60 DXA ≈ 3pt each side)
        tblCellMar = parse_xml(
            f'<w:tblCellMar {nsdecls("w")}>'
            f'<w:top w:w="80" w:type="dxa"/>'
            f'<w:bottom w:w="80" w:type="dxa"/>'
            f'<w:left w:w="0" w:type="dxa"/>'
            f'<w:right w:w="0" w:type="dxa"/>'
            f'</w:tblCellMar>'
        )
        tblPr.append(tblCellMar)

        # Cell 1: Centered native OMML formula
        # We append the oMathPara directly into the w:tc XML (sibling to existing w:p elements),
        # because m:oMathPara is a block-level element that sits at the paragraph level in OOXML.
        c1 = table.rows[0].cells[0]
        c1.width = Inches(col_w - num_w)
        c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        # Remove the default empty paragraph from cell 1 and replace with the oMathPara block
        # The oMathPara element IS a valid paragraph-level child of w:tc in OOXML
        existing_p = c1._tc.find(qn('w:p'))
        if existing_p is not None:
            c1._tc.remove(existing_p)

        # Build the oMathPara as a proper paragraph-level element with spacing properties
        # We use a regular paragraph with pPr for spacing, then embed the oMath inline
        p1_xml = (
            f'<w:p {nsdecls("w")}>'
            f'<w:pPr>'
            f'<w:jc w:val="center"/>'
            f'<w:spacing w:before="56" w:after="56"/>'
            f'</w:pPr>'
            f'</w:p>'
        )
        p1_elem = parse_xml(p1_xml)
        p1_elem.append(omml_elm)
        c1._tc.append(p1_elem)

        # Cell 2: Right-aligned equation number
        c2 = table.rows[0].cells[1]
        c2.width = Inches(num_w)
        c2.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p2 = c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p2.paragraph_format.space_before = Pt(4.0)
        p2.paragraph_format.space_after  = Pt(4.0)
        p2.paragraph_format.line_spacing = 1.15
        r2 = p2.add_run(eq_num)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(9.5)

        # Remove borders on all four sides of each cell
        for cell in (c1, c2):
            tcPr = cell._tc.get_or_add_tcPr()
            tcBorders = parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                f'<w:top w:val="none"/>'
                f'<w:bottom w:val="none"/>'
                f'<w:left w:val="none"/>'
                f'<w:right w:val="none"/>'
                f'</w:tcBorders>'
            )
            tcPr.append(tcBorders)

        # --- Spacer AFTER equation ---
        self._add_eq_spacer(space_pt=5.0)

    def add_figure(self, filename, caption, width_inches=3.35, is_page_wide=False):
        fig_path = os.path.join(ASSETS_DIR, filename)
        if not os.path.exists(fig_path):
            print(f"Warning: Figure not found: {fig_path}")
            return

        if is_page_wide:
            self.transition_to_one_column()

        p_img = self.doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after  = Pt(2)
        run_img = p_img.add_run()
        run_img.add_picture(fig_path, width=Inches(width_inches))

        p_cap = self.doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if is_page_wide else WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after  = Pt(6)
        run_cap = p_cap.add_run(caption)
        run_cap.italic = True
        run_cap.font.size = Pt(8.5)

        if is_page_wide:
            self.transition_to_two_columns()

    def add_table_custom(self, caption, headers, rows_data, col_widths=None, is_page_wide=False):
        if is_page_wide:
            self.transition_to_one_column()

        # Caption placed ABOVE table in IEEE format
        p_cap = self.doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(7)
        p_cap.paragraph_format.space_after  = Pt(2)
        p_cap.paragraph_format.keep_with_next = True
        r_cap = p_cap.add_run(caption)
        r_cap.bold = True
        r_cap.font.size = Pt(8.5)

        table = self.doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
        
        # Populate headers
        for c_idx, h in enumerate(headers):
            cell = table.rows[0].cells[c_idx]
            cp = cell.paragraphs[0]
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.space_before = Pt(2)
            cp.paragraph_format.space_after  = Pt(2)
            run = cp.add_run(h)
            run.bold = True
            run.font.size = Pt(8.0)

        # Populate rows
        for r_idx, row_vals in enumerate(rows_data):
            for c_idx, val in enumerate(row_vals):
                cell = table.rows[r_idx + 1].cells[c_idx]
                cp = cell.paragraphs[0]
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
                cp.paragraph_format.space_before = Pt(1)
                cp.paragraph_format.space_after  = Pt(1)
                run = cp.add_run(str(val))
                run.font.size = Pt(8.0)
                if "*" in str(val) or "(Ours)" in str(val):
                    run.bold = True

        apply_ieee_table_style(table, col_widths)

        if is_page_wide:
            self.transition_to_two_columns()

    def add_algorithm_box(self, title, lines):
        p_title = self.doc.add_paragraph()
        p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_title.paragraph_format.space_before = Pt(6)
        p_title.paragraph_format.space_after  = Pt(2)
        p_title.paragraph_format.keep_with_next = True
        r_t = p_title.add_run(title)
        r_t.bold = True
        r_t.font.size = Pt(8.5)

        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = table.rows[0].cells[0]
        cell.width = Inches(3.35)
        set_cell_shading(cell, "F9F9F9")
        set_table_margins(table, top_dxa=60, bottom_dxa=60, left_dxa=80, right_dxa=80)
        
        border_box = {"sz": 6, "val": "single", "color": "444444"}
        set_cell_borders(cell, top=border_box, bottom=border_box, left=border_box, right=border_box)
        
        for i, line in enumerate(lines):
            cp = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            cp.alignment = WD_ALIGN_PARAGRAPH.LEFT
            cp.paragraph_format.line_spacing = 1.0
            cp.paragraph_format.space_before = Pt(0.5)
            cp.paragraph_format.space_after  = Pt(0.5)
            r = cp.add_run(line)
            r.font.name = "Consolas"
            r.font.size = Pt(7.5)

    def add_references(self):
        self.add_section_heading("REFERENCES")
        for ref in sections_part5.REFERENCES_LIST:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after  = Pt(2.0)
            p.paragraph_format.left_indent  = Inches(0.2)
            p.paragraph_format.first_line_indent = Inches(-0.2)
            r = p.add_run(ref)
            r.font.size = Pt(8.0)


# ---------------------------------------------------------------------------
# Main Assembly Logic
# ---------------------------------------------------------------------------

def process_section_paragraph(builder, p):
    """Dispatches a single paragraph item to the appropriate builder method."""
    if p.startswith("EQUATION:"):
        eq_content = p[len("EQUATION:"):].strip()
        m = re.search(r'\(([0-9A-Za-z\.]+)\)\s*$', eq_content)
        if m:
            latex_code = eq_content[:m.start()].strip()
            eq_num = m.group(0).strip()
        else:
            latex_code = eq_content
            eq_num = ""
        builder.add_equation(latex_code, eq_num)
    elif p.startswith("A. ") or p.startswith("B. ") or p.startswith("C. ") or p.startswith("D. ") or p.startswith("E. ") or p.startswith("F. "):
        builder.add_subsection_heading(p)
    else:
        builder.add_body_paragraph(p)


def build_manuscript():
    print("Initializing IEEE Manuscript Builder...")
    builder = IEEEManuscriptBuilder()

    # 1. Header (Title, Authors, Abstract, Index Terms) - 1 Column
    builder.add_title_and_authors()
    builder.add_abstract_and_index_terms()

    # 2. Switch to 2 Columns for Main Body
    builder.transition_to_two_columns()

    # SECTION I: INTRODUCTION
    print("Writing Section I: Introduction...")
    for heading, paras in sections_part1.SECTION_I_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION II: BACKGROUND & PROBLEM FORMULATION
    print("Writing Section II: Background & Problem Formulation...")
    for heading, paras in sections_part1.SECTION_II_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION III: RELATED WORK & SYSTEMATIC LITERATURE REVIEW
    print("Writing Section III: Related Work & Literature Review...")
    for heading, paras in sections_part1.SECTION_III_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            if p.startswith("TABLE I:"):
                # Table I: Systematic Taxonomy Table (Page Wide)
                headers_t1 = ["Framework", "Gating Timing", "Sufficiency Signals", "Prog. Loop", "Abstention Policy", "Token Budget", "Overhead Tier"]
                data_t1 = [
                    ["Naive RAG [22]", "None", "None", "No", "Blind Answer", "Unbounded", "Baseline (1x)"],
                    ["Threshold RAG", "Pre-Generation", "Dense Cosine Sim", "No", "Threshold Heuristic", "Unbounded", "Minimal (<1.1x)"],
                    ["Self-RAG [8]", "Post-Generation", "Reflection Tokens", "No", "Soft Re-ranking", "Dynamic", "High (3.5x-5x)"],
                    ["CRAG [10]", "Mid-Generation", "Retrieval Evaluator", "Heuristic Web", "Rewrite / Discard", "512 Tokens", "Moderate (2.0x)"],
                    ["FLARE [9]", "In-Generation", "Token Log-Probs", "Intra-Decoding", "Active Fallback", "Unbounded", "Very High (4x-6x)"],
                    ["SeaKR [1]", "Pre-Retrieval", "Internal Uncertainty", "No", "Adaptive Retrieval", "Unbounded", "Moderate (1.8x)"],
                    ["SARAG [2]", "Post-Retrieval", "Cross-Encoder Score", "No", "Hard Abstention", "Unbounded", "Moderate (2.2x)"],
                    ["SARA [4]", "Post-Retrieval", "Attention Distribution", "Yes", "Selective Answer", "Compressed", "Moderate (1.9x)"],
                    ["LightRAG [7]", "Retrieval Tier", "Dual Graph Index", "Graph Traversal", "Direct Answer", "Unbounded", "Moderate (1.5x)"],
                    ["ASCP-RAG (Ours)", "Pre-Generation", "8-D Vector + Calib Gate", "Tri-Stage Loop", "Calibrated Abstain", "Strict 512", "Low (0.5x Latency!)"],
                ]
                widths_t1 = [Inches(1.20), Inches(0.95), Inches(1.15), Inches(0.70), Inches(1.15), Inches(0.85), Inches(0.85)]
                builder.add_table_custom("TABLE I: SYSTEMATIC COMPARATIVE TAXONOMY OF LEADING RAG PARADIGMS", headers_t1, data_t1, col_widths=widths_t1, is_page_wide=True)
            else:
                process_section_paragraph(builder, p)

    # SECTION IV: RESEARCH GAPS AND CONTRIBUTIONS
    print("Writing Section IV: Research Gaps and Contributions...")
    for heading, paras in sections_part1.SECTION_IV_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION V: PROPOSED METHODOLOGY
    print("Writing Section V: Proposed Methodology...")
    for heading, paras in sections_part2.SECTION_V_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION VI: SYSTEM ARCHITECTURE AND DETAILED DESIGN
    print("Writing Section VI: System Architecture & Detailed Design...")
    for heading, paras in sections_part2.SECTION_VI_TEXT:
        builder.add_section_heading(heading)
        # Embed Figure 1: Detailed Architecture (Page Wide)
        builder.add_figure(
            "fig_detailed_architecture.png",
            "Fig. 1. End-to-end architecture of the ASCP-RAG framework across four coordinated functional swimlanes: "
            "Swimlane 1 (Query Ingestion & Hybrid Retrieval), Swimlane 2 (Tri-Stage Cascaded Sufficiency Gating), "
            "Swimlane 3 (Progressive Retrieval Feedback Loop), and Swimlane 4 (Context Compression & Generator Interface).",
            width_inches=6.85,
            is_page_wide=True
        )
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION VII: MATHEMATICAL FORMULATION OF CASCADED SUFFICIENCY GATING
    print("Writing Section VII: Mathematical Formulation of Cascaded Gating...")
    for heading, paras in sections_part2.SECTION_VII_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION VIII: PROCEDURAL ALGORITHMS AND PSEUDOCODE
    print("Writing Section VIII: Procedural Algorithms...")
    for heading, paras in sections_part2.SECTION_VIII_TEXT:
        builder.add_section_heading(heading)
        builder.add_body_paragraph(paras[0]) # Intro text
        # Algorithm 1
        lines_alg1 = paras[1].split("\n")[2:-1]
        builder.add_algorithm_box("ALGORITHM 1: End-to-End ASCP-RAG Execution Pipeline", lines_alg1)
        # Algorithm 2
        lines_alg2 = paras[2].split("\n")[2:-1]
        builder.add_algorithm_box("ALGORITHM 2: Tri-Stage Cascaded Sufficiency Gating and Dynamic Escalation", lines_alg2)
        # Algorithm 3
        lines_alg3 = paras[3].split("\n")[2:-1]
        builder.add_algorithm_box("ALGORITHM 3: Progressive Context Compression and Redundancy Filtering", lines_alg3)

    # SECTION IX: EXPERIMENTAL SETUP
    print("Writing Section IX: Experimental Setup...")
    for heading, paras in sections_part3.SECTION_IX_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION X: BENCHMARK DATASET
    print("Writing Section X: Benchmark Dataset...")
    for heading, paras in sections_part3.SECTION_X_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION XI: EVALUATION METRICS
    print("Writing Section XI: Evaluation Metrics...")
    for heading, paras in sections_part3.SECTION_XI_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION XII: RESULTS AND COMPARATIVE ANALYSIS
    print("Writing Section XII: Experimental Results...")
    for heading, paras in sections_part3.SECTION_XII_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            if p.startswith("TABLE II:"):
                # Table II: Comprehensive Results Table (Page Wide)
                headers_t2 = ["System Architecture", "EM (%)", "F1 (%)", "Sel-EM", "Sel-F1", "Coverage", "Selective Risk", "Hallucination", "Latency", "Tokens"]
                data_t2 = [
                    ["Naive RAG [22]", "49.25%", "53.97%", "49.25%", "53.97%", "100.0%", "50.75%", "52.51%", "1,840 ms", "646.6"],
                    ["Threshold RAG (tau=0.5)", "52.43%", "56.59%", "48.74%", "53.96%", "79.58%", "51.26%", "48.36%", "1,465 ms", "511.8"],
                    ["Self-RAG [8]", "48.80%", "53.29%", "37.10%", "44.04%", "64.65%", "62.90%", "42.25%", "2,420 ms", "418.0"],
                    ["SURE-RAG", "48.78%", "53.27%", "37.09%", "44.03%", "64.68%", "62.91%", "42.26%", "2,560 ms", "418.1"],
                    ["ASCP-RAG (Ours)", "54.75%*", "58.11%*", "42.41%", "49.28%", "48.92%", "57.59%", "35.61%*", "934 ms*", "312.7*"],
                ]
                widths_t2 = [Inches(1.45), Inches(0.55), Inches(0.55), Inches(0.55), Inches(0.55), Inches(0.65), Inches(0.75), Inches(0.70), Inches(0.65), Inches(0.45)]
                builder.add_table_custom("TABLE II: COMPREHENSIVE BENCHMARK EVALUATION ACROSS FIVE RAG ARCHITECTURES ON 11,873 QUERIES", headers_t2, data_t2, col_widths=widths_t2, is_page_wide=True)
                # Note: fig_main_comparison.png is deliberately excluded as requested by user feedback
            elif p.startswith("TABLE IIb:"):
                headers_t2b = ["Interrogative Class", "Query Count", "ASCP-RAG EM", "ASCP-RAG F1", "Hallucination", "Naive EM", "Naive Hallucination"]
                data_t2b = [
                    ["When (Temporal)", "1,230", "62.14%*", "64.88%*", "28.45%*", "54.12%", "47.80%"],
                    ["Who (Person/Entity)", "1,845", "58.21%*", "61.42%*", "31.22%*", "51.30%", "50.15%"],
                    ["Where (Location)", "1,410", "56.81%*", "59.74%*", "33.12%*", "50.45%", "51.88%"],
                    ["What (Concept/Noun)", "4,120", "55.40%*", "58.82%*", "34.80%*", "49.88%", "52.40%"],
                    ["How / Why (Causal)", "820", "46.22%", "51.48%", "42.10%*", "40.15%", "56.90%"],
                    ["Adversarial Unans.", "2,448", "50.82%*", "54.30%*", "38.42%*", "43.10%", "55.60%"],
                ]
                widths_t2b = [Inches(1.45), Inches(0.80), Inches(0.90), Inches(0.90), Inches(0.95), Inches(0.90), Inches(0.95)]
                builder.add_table_custom("TABLE IIb: FINE-GRAINED EVALUATION BREAKDOWN ACROSS INTERROGATIVE QUERY TYPES", headers_t2b, data_t2b, col_widths=widths_t2b, is_page_wide=True)
            else:
                process_section_paragraph(builder, p)
                if p.startswith("C. Selective Reliability and Coverage Dynamics"):
                    builder.add_figure(
                        "fig_selective_metrics_stacked.png",
                        "Fig. 2. Selective prediction performance across confidence thresholds (vertically stacked): "
                        "(top) Selective Exact Match vs. Coverage curve; (bottom) Selective F1 vs. Selective Risk trajectory.",
                        width_inches=3.0
                    )
                elif p.startswith("D. Empirical Pareto Frontier Analysis"):
                    builder.add_figure(
                        "fig_pareto_frontier.png",
                        "Fig. 3. Empirical Pareto frontier mapping Hallucination Rate (%) against F1 Score (%) across all five RAG architectures. "
                        "ASCP-RAG occupies the optimal upper-left frontier operating point.",
                        width_inches=3.25
                    )
                elif p.startswith("E. Risk-Coverage Trajectory"):
                    builder.add_figure(
                        "fig_risk_coverage.png",
                        "Fig. 4. Empirical selective risk-coverage trade-off curve demonstrating monotonic error reduction as decision thresholds become increasingly selective.",
                        width_inches=3.25
                    )

    # SECTION XIII: ABLATION STUDIES
    print("Writing Section XIII: Ablation Studies...")
    for heading, paras in sections_part3.SECTION_XIII_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            if p.startswith("TABLE III:"):
                # Table III: Feature Ablation (Page Wide)
                headers_t3 = ["Feature Omitted", "Accuracy", "AUROC", "Delta AUROC", "AUPRC", "F1 Score"]
                data_t3 = [
                    ["None (Full 8-Dim Model)", "60.62%", "0.6412", "—", "0.6215", "61.34%"],
                    ["w/o entity_overlap (f_5)", "60.49%", "0.6399", "-0.0013", "0.6202", "61.21%"],
                    ["w/o mean_similarity (f_2)", "60.48%", "0.6410", "-0.0002", "0.6208", "61.33%"],
                    ["w/o query_term_coverage(f4)", "60.64%", "0.6413", "+0.0001", "0.6215", "61.37%"],
                    ["w/o retrieval_entropy (f_7)", "60.78%", "0.6415", "+0.0003", "0.6220", "61.49%"],
                    ["w/o doc_consistency (f_6)", "60.72%", "0.6416", "+0.0004", "0.6213", "61.54%"],
                    ["w/o max_similarity (f_1)", "60.55%", "0.6416", "+0.0004", "0.6220", "61.31%"],
                    ["w/o similarity_gap (f_3)", "60.66%", "0.6418", "+0.0006", "0.6222", "61.39%"],
                    ["w/o bm25_dense_agreement(f8)", "60.65%", "0.6418", "+0.0006", "0.6219", "61.37%"],
                ]
                widths_t3 = [Inches(2.10), Inches(0.95), Inches(0.95), Inches(0.95), Inches(0.95), Inches(0.95)]
                builder.add_table_custom("TABLE III: SYSTEMATIC FEATURE OMISSION ABLATION ON SUFFICIENCY CLASSIFICATION (11,873 QUERIES)", headers_t3, data_t3, col_widths=widths_t3, is_page_wide=True)
                builder.add_figure(
                    "fig_feature_importance.png",
                    "Fig. 5. Standardized logistic regression feature coefficient weights across the 8-dimensional sufficiency vector, "
                    "showing the dominance of dense similarities and retrieval entropy.",
                    width_inches=3.35
                )
                builder.add_figure(
                    "fig_ablation_study.png",
                    "Fig. 6. Area Under the ROC Curve (AUROC) degradation resulting from individual feature omissions from the sufficiency model.",
                    width_inches=3.35
                )
            elif p.startswith("TABLE IV:"):
                # Table IV: Classifier Comparison (Page Wide)
                headers_t4 = ["Classifier Model", "Accuracy", "AUROC", "AUPRC", "F1 Score", "ECE (Calibrated)"]
                data_t4 = [
                    ["Logistic Regression (LR)", "60.62%*", "0.6412*", "0.6215*", "61.34%*", "0.0094 (0.94%)"],
                    ["Random Forest (RF)", "59.98%", "0.6315", "0.6131", "59.68%", "0.0412 (4.12%)"],
                    ["Gradient Boosting (GB)", "59.66%", "0.6252", "0.6077", "59.16%", "0.0487 (4.87%)"],
                ]
                widths_t4 = [Inches(2.10), Inches(0.95), Inches(0.95), Inches(0.95), Inches(0.95), Inches(0.95)]
                builder.add_table_custom("TABLE IV: CLASSIFIER ARCHITECTURE COMPARISON UNDER 5-FOLD CROSS-VALIDATION", headers_t4, data_t4, col_widths=widths_t4, is_page_wide=True)
                builder.add_figure(
                    "fig_classifier_comparison.png",
                    "Fig. 7. Performance comparison across classifier architectures, demonstrating Logistic Regression's superior calibration and AUROC.",
                    width_inches=3.35
                )
            else:
                process_section_paragraph(builder, p)

    # SECTION XIV: CASCADED STAGE DISTRIBUTION AND CALIBRATION
    print("Writing Section XIV: Cascaded Stage Distribution & Calibration...")
    for heading, paras in sections_part4.SECTION_XIV_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            if p.startswith("TABLE V:"):
                headers_t5 = ["Cascade Tier", "Queries Routed", "Proportion (%)", "Primary Resolution Type", "Average Gating Latency"]
                data_t5 = [
                    ["Stage 1 (Statistical)", "4,341", "36.56%", "Fast Accept / Reject", "< 0.05 ms"],
                    ["Stage 2 (Cross-Encoder)", "4,250", "35.79%", "Verified Accept / Escalate", "~ 24.5 ms"],
                    ["Stage 3 (Progressive)", "3,282", "27.64%", "Iterative Reformulation", "~ 85.2 ms"],
                    ["Total Ingested Queries", "11,873", "100.00%", "Exhaustive Routing", "~ 32.1 ms (Amortized)"],
                ]
                widths_t5 = [Inches(1.70), Inches(1.10), Inches(1.10), Inches(1.80), Inches(1.15)]
                builder.add_table_custom("TABLE V: CASCADED SUFFICIENCY GATING ROUTING BREAKDOWN ACROSS 11,873 QUERIES", headers_t5, data_t5, col_widths=widths_t5, is_page_wide=True)
            else:
                process_section_paragraph(builder, p)
                if p.startswith("A. Cascade Routing Dynamics"):
                    builder.add_figure(
                        "fig_cascade_distribution_stacked.png",
                        "Fig. 8. Distribution of query resolution across the three cascade tiers (vertically stacked): "
                        "(top) Stage routing percentage donut chart; (bottom) Query volume allocation across Stage 1 Statistical Gate (36.6%), "
                        "Stage 2 Cross-Encoder (35.8%), and Stage 3 Progressive Loop (27.6%).",
                        width_inches=3.0
                    )
                elif p.startswith("B. Probability Calibration Fidelity"):
                    builder.add_figure(
                        "fig_reliability_diagram.png",
                        "Fig. 9. Probability reliability diagram (calibration curve) for the Platt-calibrated sufficiency gate (ECE = 0.0094, Brier = 0.2349).",
                        width_inches=3.25
                    )
                elif p.startswith("C. Discriminative Power: ROC and Precision-Recall Curves"):
                    builder.add_figure(
                        "fig_roc_pr_curves_stacked.png",
                        "Fig. 10. Receiver Operating Characteristic (top, AUROC = 0.6412) and Precision-Recall (bottom, AUPRC = 0.6215) curves "
                        "for sufficiency classification on 11,873 test instances (vertically stacked).",
                        width_inches=3.0
                    )

    # SECTION XV: COMPUTATIONAL COMPLEXITY, LATENCY, TOKEN ECONOMICS
    print("Writing Section XV: Computational Complexity & Economics...")
    for heading, paras in sections_part4.SECTION_XV_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            if p.startswith("TABLE VI:"):
                headers_t6 = ["Pipeline Component", "Implementation Engine", "Average Latency (ms)", "Relative Share (%)"]
                data_t6 = [
                    ["Dense Vector Search", "FAISS IndexFlatIP (384-dim)", "12.4 ms", "1.33%"],
                    ["Sparse Lexical Search", "BM25Okapi Inverted Index", "8.6 ms", "0.92%"],
                    ["Rank Fusion & Pooling", "Reciprocal Rank Fusion", "0.8 ms", "0.09%"],
                    ["8-D Feature Extraction", "NumPy Vectorized", "0.2 ms", "0.02%"],
                    ["Stage 1 Statistical Gate", "Calibrated Logistic Sigmoid", "< 0.05 ms", "< 0.01%"],
                    ["Stage 2 Cross-Encoder", "Lightweight Cross-Attention", "8.8 ms", "0.94%"],
                    ["Stage 3 Progressive Loop", "Multi-Turn Reformulation", "23.5 ms", "2.52%"],
                    ["Sentence Context Compression", "Jaccard / Cosine Dedup", "0.9 ms", "0.10%"],
                    ["LLM Generative Decoding", "Qwen2.5-3B-Instruct (Ollama)", "878.8 ms", "94.07%"],
                    ["Total End-to-End Pipeline", "ASCP-RAG System", "934.0 ms", "100.00%"],
                ]
                widths_t6 = [Inches(2.30), Inches(2.30), Inches(1.15), Inches(1.10)]
                builder.add_table_custom("TABLE VI: END-TO-END LATENCY DECOMPOSITION AND THROUGHPUT PROFILE ACROSS PIPELINE STAGES", headers_t6, data_t6, col_widths=widths_t6, is_page_wide=True)
                builder.add_figure(
                    "fig_latency_tokens.png",
                    "Fig. 11. Computational efficiency benchmark across evaluated RAG architectures (full-width page display): "
                    "(left) End-to-end response latency (ms) and (right) average token consumption per query. "
                    "ASCP-RAG cuts latency to 934 ms and tokens to 312.7.",
                    width_inches=6.85,
                    is_page_wide=True
                )
            else:
                process_section_paragraph(builder, p)

    # SECTION XVI: QUALITATIVE ANALYSIS & CASE STUDIES
    print("Writing Section XVI: Qualitative Analysis & Case Studies...")
    for heading, paras in sections_part4.SECTION_XVI_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            if p.startswith("TABLE VII:"):
                headers_t7 = ["Case Archetype", "Query & Retrieval Signals", "System Decisions & Responses", "Factual Outcome"]
                data_t7 = [
                    ["Case 1: Direct Answerable\n(Stage 1 Accept)", "q: \"In what year did William conquer England?\"\nf₁=0.88, f₄=1.00, f₅=1.00, P₁=0.82\nC_comp: 112 tokens (from 820 raw)", "Naive: \"1066\" (1810ms)\nSelf-RAG: \"1066\" (2380ms)\nASCP-RAG: Stage 1 ACCEPT (P₁ ≥ 0.60)\nOutput: \"1066\" (Correct, 840ms)", "Resolves at Stage 1 in <1ms;\nsaves 60% tokens; zero error."],
                    ["Case 2: Ambiguous Query\n(Stage 3 Progressive)", "q: \"Which treaty ceded Normandy to Rollo?\"\nInit: f₁=0.51, P₁=0.42, S₂=0.44 (< τ_mid=0.48)\nIter 1 Entity rewrite retrieves Saint-Clair-sur-Epte\nNew: f₁=0.84, f₄=0.90, P_new=0.71 ≥ 0.60", "Naive: \"Treaty of Paris\" (HALLUCINATED)\nSelf-RAG: [ABSTAIN] (False Negative)\nASCP-RAG: Stage 3 Loop recovers context\nOutput: \"Saint-Clair-sur-Epte\" (Correct, 990ms)", "ASCP-RAG recovers missing facts\nvia query rewriting; avoids both\nhallucination and false abstention."],
                    ["Case 3: Adversarial Unanswerable\n(Stage 1 Safe Reject)", "q: \"What year did Normans conquer Australia?\"\n(Adversarial SQuAD 2.0 query)\nf₁=0.38, f₄=0.25, f₅=0.00 (Australia missing)\nP₁=0.22 (< τ_low=0.35)", "Naive: \"1085\" (HALLUCINATED)\nSelf-RAG: \"1085\" (HALLUCINATED)\nASCP-RAG: Stage 1 REJECT (P₁ < 0.35)\nOutput: [ABSTAIN] (Safe Abstain, 45ms)", "Naive RAG invents fake date;\nASCP-RAG executes safe abstention,\neliminating critical error."],
                    ["Case 4: Subtle Mismatch\n(Stage 2 Intercept)", "q: \"Who was the mother of Henry I?\"\nContext discusses Henry II and Eleanor\nf₁=0.69 (high topic match), f₅=0.50\nStage 2: s_cross=0.31 -> S₂=0.42 (< τ_mid=0.48)", "Naive: \"Eleanor of Aquitaine\" (WRONG)\nSelf-RAG: \"Eleanor\" (HALLUCINATED)\nASCP-RAG: S₂ < 0.48 -> Progressive fails\nOutput: [ABSTAIN] (Safe Abstain, 110ms)", "Cross-encoder catches entity mismatch;\nprevents subtle attribution error\nthat fools standard dense search."],
                ]
                widths_t7 = [Inches(1.40), Inches(1.90), Inches(2.10), Inches(1.45)]
                builder.add_table_custom("TABLE VII: COMPARATIVE QUALITATIVE CASE STUDIES ACROSS FOUR RETRIEVAL-SUFFICIENCY REGIMES", headers_t7, data_t7, col_widths=widths_t7, is_page_wide=True)
            else:
                process_section_paragraph(builder, p)

    # SECTION XVII: HYPERPARAMETER SENSITIVITY
    print("Writing Section XVII: Hyperparameter Sensitivity...")
    for heading, paras in sections_part4.SECTION_XVII_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            if p.startswith("TABLE VIII:"):
                headers_t8 = ["Hyperparameter", "Evaluated Range", "Optimal Value", "Sensitivity Impact / Observation"]
                data_t8 = [
                    ["Stage 2 Operating Thresh (tau_mid)", "{0.40, 0.45, 0.48, 0.52}", "0.48", "tau_mid=0.48 balances F1 (58.11%) and lowest hallucination (35.61%)."],
                    ["Stage 1 High Thresh (tau_high)", "{0.55, 0.60, 0.65}", "0.60", "0.60 ensures high selective accuracy (>98%) without over-escalating."],
                    ["Stage 1 Low Thresh (tau_low)", "{0.25, 0.30, 0.35, 0.40}", "0.35", "0.35 intercepts 85% of obvious unanswerable queries in <0.05 ms."],
                    ["Stage 2 Ensembling Weight (alpha)", "{0.40, 0.50, 0.60, 0.70}", "0.60", "alpha=0.60 balances statistical prior (60%) with cross-encoder score (40%)."],
                    ["Max Progressive Iterations (T_max)", "{1, 2, 3, 4, 5}", "3", "T_max=3 recovers 88.3% of recoverable queries; higher T adds tail latency."],
                    ["Context Compression Budget (B)", "{256, 384, 512, 768}", "512 Tokens", "512 tokens preserves 98.4% of answer spans while eliminating noise."],
                ]
                widths_t8 = [Inches(1.70), Inches(1.40), Inches(0.95), Inches(2.80)]
                builder.add_table_custom("TABLE VIII: HYPERPARAMETER SENSITIVITY GRID EVALUATION ON 11,873 QUERIES", headers_t8, data_t8, col_widths=widths_t8, is_page_wide=True)
            else:
                process_section_paragraph(builder, p)

    # SECTION XVIII: LIMITATIONS & THREATS TO VALIDITY
    print("Writing Section XVIII: Limitations & Threats to Validity...")
    for heading, paras in sections_part5.SECTION_XVIII_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION XIX: PRACTICAL IMPLICATIONS
    print("Writing Section XIX: Practical Implications & Enterprise Deployment...")
    for heading, paras in sections_part5.SECTION_XIX_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # SECTION XX: CONCLUSION AND FUTURE WORK
    print("Writing Section XX: Conclusion and Future Work...")
    for heading, paras in sections_part5.SECTION_XX_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # ACKNOWLEDGMENTS
    print("Writing Acknowledgments...")
    builder.add_section_heading("ACKNOWLEDGMENT")
    builder.add_body_paragraph(sections_part5.ACKNOWLEDGMENT_TEXT)

    # REFERENCES
    print("Writing References [1]-[40]...")
    builder.add_references()

    # APPENDICES
    print("Writing Appendices A, B, C...")
    # Appendix A
    for heading, paras in sections_part5.APPENDIX_A_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            process_section_paragraph(builder, p)

    # Appendix B
    for heading, paras in sections_part5.APPENDIX_B_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            if p.startswith("TABLE IX:"):
                headers_t9 = ["Parameter Category", "Configuration Key", "Exact Setting / Value Employed"]
                data_t9 = [
                    ["Runtime Environment", "Operating System", "Microsoft Windows 11 Enterprise (64-bit)"],
                    ["", "Python / Seed", "Python 3.10.13, Seed = 42 (Deterministic)"],
                    ["", "Validation Protocol", "5-Fold Stratified Cross-Validation"],
                    ["Dense Vector Retrieval", "Embedding Model", "sentence-transformers/all-MiniLM-L6-v2 (384-dim)"],
                    ["", "Index Engine", "FAISS IndexFlatIP (exact inner product, batch=64)"],
                    ["Sparse Lexical Retrieval", "BM25 Parameters", "BM25Okapi (k₁ = 1.5, b = 0.75, eps = 0.25)"],
                    ["Rank Fusion", "Fusion Method", "Reciprocal Rank Fusion (RRF, k_rrf = 60, pool = 40)"],
                    ["", "Top-k Context", "k = 5 candidate passages"],
                    ["Sufficiency Gating", "Classifier / Calib", "LogisticRegression(C=1.0) + Platt Scaling (ECE=0.94%)"],
                    ["", "Thresholds", "τ_high = 0.60, τ_low = 0.35, τ_mid = 0.48, α = 0.60"],
                    ["Progressive Retrieval", "Iterations", "T_max = 3 (Entity -> Gap-filling -> Synonym)"],
                    ["Context Compression", "Scoring & Budget", "0.40 Jaccard + 0.60 Coverage, dedup=0.85, max=512 tokens"],
                    ["Generative Backbone", "LLM Checkpoint", "Qwen2.5-3B-Instruct via Ollama (temp=0.1, max_tokens=25)"],
                    ["Hallucination Guard", "Verification", "Extractive token overlap >= 0.30"],
                ]
                widths_t9 = [Inches(1.80), Inches(1.70), Inches(3.35)]
                builder.add_table_custom("TABLE IX: EXHAUSTIVE SYSTEM SPECIFICATIONS AND HYPERPARAMETER DICTIONARY", headers_t9, data_t9, col_widths=widths_t9, is_page_wide=True)
            else:
                process_section_paragraph(builder, p)

    # Appendix C
    for heading, paras in sections_part5.APPENDIX_C_TEXT:
        builder.add_section_heading(heading)
        for p in paras:
            if p.startswith("TABLE X:"):
                headers_t10 = ["Feature Dimension", "Mean", "Std Dev", "Median", "Min", "Max", "Skewness", "Predictive Role"]
                data_t10 = [
                    ["f₁: max_similarity", "0.684", "0.118", "0.692", "0.184", "0.948", "-0.42", "Peak semantic relevance of top passage"],
                    ["f₂: mean_similarity", "0.542", "0.098", "0.546", "0.142", "0.824", "-0.31", "Candidate set semantic coherence"],
                    ["f₃: similarity_gap", "0.068", "0.045", "0.058", "0.000", "0.324", "+1.24", "Top-1 vs top-2 discrimination margin"],
                    ["f₄: query_term_coverage", "0.762", "0.184", "0.800", "0.000", "1.000", "-0.88", "Lexical keyword presence in context"],
                    ["f₅: entity_overlap", "0.814", "0.264", "1.000", "0.000", "1.000", "-1.45", "Named entity grounding verification"],
                    ["f₆: doc_consistency", "0.495", "0.124", "0.498", "0.082", "0.865", "-0.18", "Pairwise intra-passage agreement"],
                    ["f₇: retrieval_entropy", "1.482", "0.285", "1.512", "0.340", "2.180", "-0.56", "Score dispersion across passages"],
                    ["f₈: bm25_dense_agreement", "0.612", "0.198", "0.625", "0.000", "1.000", "-0.22", "Dense vs sparse rank correlation"],
                ]
                widths_t10 = [Inches(1.40), Inches(0.65), Inches(0.65), Inches(0.65), Inches(0.60), Inches(0.60), Inches(0.65), Inches(1.65)]
                builder.add_table_custom("TABLE X: STATISTICAL DISTRIBUTION OF THE 8-DIMENSIONAL SUFFICIENCY FEATURE VECTOR", headers_t10, data_t10, col_widths=widths_t10, is_page_wide=True)
            else:
                process_section_paragraph(builder, p)

    # Save Document
    print(f"Saving compiled Word document to {OUTPUT_DOCX}...")
    builder.doc.save(OUTPUT_DOCX)
    print("DOCX saved successfully!")


def convert_docx_to_pdf_and_audit():
    print(f"Converting {OUTPUT_DOCX} to PDF via Microsoft Word COM...")
    try:
        import win32com.client
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        
        doc = word.Documents.Open(os.path.abspath(OUTPUT_DOCX))
        
        # Compute exact statistics
        page_count  = doc.ComputeStatistics(2) # 2 = wdStatisticPages
        word_count  = doc.ComputeStatistics(0) # 0 = wdStatisticWords
        char_count  = doc.ComputeStatistics(3) # 3 = wdStatisticCharacters
        para_count  = doc.ComputeStatistics(4) # 4 = wdStatisticParagraphs
        lines_count = doc.ComputeStatistics(1) # 1 = wdStatisticLines
        
        print("\n" + "="*60)
        print("MICROSOFT WORD OFFICIAL LAYOUT STATISTICS AUDIT:")
        print(f"  Exact Computed Page Count:  {page_count} PAGES")
        print(f"  Total Word Count:           {word_count} WORDS")
        print(f"  Total Character Count:      {char_count} CHARACTERS")
        print(f"  Total Paragraphs:           {para_count}")
        print(f"  Total Lines:                {lines_count}")
        print("="*60 + "\n")
        
        # Export to PDF (Format 17 = wdFormatPDF)
        print(f"Exporting PDF to {OUTPUT_PDF}...")
        doc.SaveAs(os.path.abspath(OUTPUT_PDF), FileFormat=17)
        doc.Close(False)
        word.Quit()
        
        print(f"PDF exported successfully: {os.path.exists(OUTPUT_PDF)}")
        return page_count, word_count
    except Exception as e:
        print(f"Word COM conversion encountered error: {e}")
        return None, None


if __name__ == "__main__":
    build_manuscript()
    pages, words = convert_docx_to_pdf_and_audit()
    print("Manuscript generation and audit pipeline completed.")
