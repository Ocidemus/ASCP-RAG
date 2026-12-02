"""
Shared IEEE DOCX builder utilities using the user's IEEE conference template
and Microsoft Office MML2OMML.XSL for native Word OMML equations.
"""
import os
import latex2mathml.converter
from lxml import etree
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

TEMPLATE_PATH = (
    r"C:\Users\aryan\.gemini\antigravity\brain\7e1440a4-330a-4ab8-b9fc-8b451af38526"
    r"\.user_uploaded\media_1794486137330_0df898c8.docx"
)
XSL_PATH = r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"

_xslt = etree.parse(XSL_PATH)
_transform = etree.XSLT(_xslt)


def latex_to_omml_element(latex_code: str):
    """Convert a LaTeX math string to a Word OMML XML element."""
    mathml = latex2mathml.converter.convert(latex_code)
    dom = etree.fromstring(mathml.encode("utf-8"))
    omml_dom = _transform(dom)
    return parse_xml(etree.tostring(omml_dom, encoding="unicode"))


def clear_document_body(doc: docx.Document):
    """Remove all existing template body paragraphs/tables while preserving sectPr and styles."""
    body = doc.element.body
    for child in list(body):
        if not child.tag.endswith("sectPr"):
            body.remove(child)


def configure_a4_section(section, cols: int = 2, col_space_dxa: int = 360,
                         left_in: float = 0.51, right_in: float = 0.51,
                         top_in: float = 0.75, bottom_in: float = 0.85):
    """Configure an A4 section with IEEE-compliant margins and column count."""
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(left_in)
    section.right_margin = Inches(right_in)
    section.top_margin = Inches(top_in)
    section.bottom_margin = Inches(bottom_in)
    for el in section._sectPr.findall(qn("w:cols")):
        section._sectPr.remove(el)
    if cols > 1:
        cols_el = parse_xml(
            f'<w:cols {nsdecls("w")} w:num="{cols}" w:space="{col_space_dxa}"/>'
        )
        section._sectPr.append(cols_el)
    else:
        cols_el = parse_xml(f'<w:cols {nsdecls("w")} w:num="1"/>')
        section._sectPr.append(cols_el)


def add_page_number_footer(section):
    """Add centered Times New Roman 8pt page number in footer."""
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("Page ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(8)
    fld = parse_xml(
        f'<w:fldSimple {nsdecls("w")} w:instr="PAGE">'
        f'<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/>'
        f'<w:sz w:val="16"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>'
    )
    p._p.append(fld)


def _format_inline_latex(expr: str) -> str:
    """Convert inline LaTeX math (inside $...$) to clean Unicode text."""
    import re
    repl = [
        (r"\\tau", "τ"), (r"\\alpha", "α"), (r"\\beta", "β"), (r"\\rho", "ρ"),
        (r"\\pi", "π"), (r"\\sigma", "σ"), (r"\\Delta", "Δ"), (r"\\varnothing", "∅"),
        (r"\\le", "≤"), (r"\\ge", "≥"), (r"\\times", "×"), (r"\\pm", "±"),
        (r"\\cdot", "·"), (r"\\langle", "⟨"), (r"\\rangle", "⟩"),
        (r"\\in", "∈"), (r"\\subset", "⊂"), (r"\\cap", "∩"), (r"\\cup", "∪"),
        (r"\\Rightarrow", "⇒"), (r"\\rightarrow", "→"), (r"\\mid", "|"), (r"\\\|", "‖"),
        (r"\\top", "ᵀ"), (r"\\%", "%"), (r"\\,", " "),
        (r"\\mathcal\{([A-Za-z])\}", r"\1"),
        (r"\\mathrm\{([^}]*)\}", r"\1"),
        (r"\\text\{([^}]*)\}", r"\1"),
        (r"\\textsc\{([^}]*)\}", r"\1"),
        (r"\\mathbf\{([^}]*)\}", r"\1"),
        (r"\\mathbb\{R\}", "ℝ"),
        (r"\\max", "max"), (r"\\min", "min"), (r"\\ln", "ln"),
        (r"\\exp", "exp"), (r"\\sum", "Σ"), (r"\\frac\{([^}]*)\}\{([^}]*)\}", r"(\1)/(\2)"),
        (r"\\dots", "…"), (r"\\cdots", "⋯"),
        (r"\\hat\{([A-Za-z])\}", r"\1̂"),
        (r"\\bar\{([A-Za-z])\}", r"\1̄"),
        (r"\\\{", "\uE000"), (r"\\\}", "\uE001"),
    ]
    s = expr
    for pat, sub in repl:
        s = re.sub(pat, sub, s)
    s = re.sub(r"_\{([^}]*)\}", r"_\1", s)
    s = re.sub(r"\^\{([^}]*)\}", r"^\1", s)
    s = s.replace("{", "").replace("}", "")
    s = s.replace("\uE000", "{").replace("\uE001", "}")
    return s


def add_rich_runs(p, text: str, font_name="Times New Roman", font_size_pt=10,
                  bold=False, italic=False, color=None):
    """
    Parse lightweight inline markup:
      **bold**   *italic*   `code`   $inline math$
    and append formatted runs to paragraph p.
    """
    import re
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\$[^$]+\$)", text)
    for tok in tokens:
        if not tok:
            continue
        b, it, fn, sz = bold, italic, font_name, font_size_pt
        txt = tok
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            b = True
            txt = tok[2:-2]
            if "$" in txt:
                txt = re.sub(r"\$([^$]+)\$", lambda m: _format_inline_latex(m.group(1)), txt)
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            it = True
            txt = tok[1:-1]
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            fn = "Consolas"
            sz = max(font_size_pt - 1, 8)
            txt = tok[1:-1]
        elif tok.startswith("$") and tok.endswith("$") and len(tok) > 2:
            it = True
            txt = _format_inline_latex(tok[1:-1])
        r = p.add_run(txt)
        r.font.name = fn
        r.font.size = Pt(sz)
        r.bold = b
        r.italic = it
        if color:
            r.font.color.rgb = color


def add_body_para(doc, text: str, style_name="Normal", font_size_pt=10,
                  first_line_indent_in=0.15, space_after_pt=3):
    p = doc.add_paragraph(style=style_name if style_name in doc.styles else "Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Inches(first_line_indent_in)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after_pt)
    p.paragraph_format.line_spacing = 1.08
    add_rich_runs(p, text, font_size_pt=font_size_pt)
    return p


def add_bullet_para(doc, text: str, font_size_pt=10):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.22)
    p.paragraph_format.first_line_indent = Inches(-0.12)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.06
    r_bul = p.add_run("• ")
    r_bul.font.name = "Times New Roman"
    r_bul.font.size = Pt(font_size_pt)
    add_rich_runs(p, text, font_size_pt=font_size_pt)
    return p


def add_h1(doc, roman_title: str):
    """IEEE Level-1 Heading: centered, uppercase, 10pt Times New Roman."""
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(roman_title.upper())
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.bold = True
    return p


def add_h2(doc, alpha_title: str):
    """IEEE Level-2 Heading: left-aligned, italic, 10pt Times New Roman."""
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(alpha_title)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True
    r.bold = False
    return p


def add_h3(doc, title: str):
    """IEEE Level-3 Heading: indented, italic, 10pt Times New Roman."""
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Inches(0.15)
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True
    return p


def add_omml_equation(doc, latex_str: str, eq_num: str, col_w_in: float = 3.45):
    """Insert a centered native Word OMML equation with flush-right equation number."""
    omml_elm = latex_to_omml_element(latex_str)
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    tblPr = table._tbl.tblPr
    tblCellMar = parse_xml(
        f'<w:tblCellMar {nsdecls("w")}>'
        f'<w:top w:w="0" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/>'
        f'<w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/>'
        f'</w:tblCellMar>'
    )
    tblPr.append(tblCellMar)

    num_w = 0.45
    c1 = table.rows[0].cells[0]
    c1.width = Inches(col_w_in - num_w)
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(3)
    p1.paragraph_format.space_after = Pt(3)
    p1._p.append(omml_elm)

    c2 = table.rows[0].cells[1]
    c2.width = Inches(num_w)
    c2.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p2 = c2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_before = Pt(3)
    p2.paragraph_format.space_after = Pt(3)
    r2 = p2.add_run(eq_num)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(9.5)

    for c in (c1, c2):
        tcPr = c._tc.get_or_add_tcPr()
        tcBorders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="none"/><w:bottom w:val="none"/>'
            f'<w:left w:val="none"/><w:right w:val="none"/>'
            f'</w:tcBorders>'
        )
        tcPr.append(tcBorders)


def add_figure(doc, img_path: str, caption: str, width_in: float = 3.35):
    """Insert an IEEE figure with centered image and 8pt caption below."""
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(5)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph(style="Normal")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cap.paragraph_format.space_before = Pt(1)
    p_cap.paragraph_format.space_after = Pt(6)
    add_rich_runs(p_cap, caption, font_size_pt=8)


def _set_cell_borders(cell, top=None, bottom=None, left="none", right="none"):
    tcPr = cell._tc.get_or_add_tcPr()
    parts = []
    for side, spec in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        if spec == "none" or spec is None:
            parts.append(f'<w:{side} w:val="none"/>')
        else:
            sz, color = spec
            parts.append(f'<w:{side} w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>')
    tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}>{"".join(parts)}</w:tcBorders>')
    tcPr.append(tcBorders)


def _set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def add_ieee_table(doc, title: str, headers: list, rows: list, col_widths_in: list,
                   font_size_pt: float = 7.5, bold_last_row: bool = False):
    """Insert an IEEE booktabs-style table with centered uppercase title above."""
    p_title = doc.add_paragraph(style="Normal")
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(3)
    p_title.paragraph_format.keep_with_next = True
    add_rich_runs(p_title, title, font_size_pt=8)

    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Tight cell padding
    tblPr = table._tbl.tblPr
    tblCellMar = parse_xml(
        f'<w:tblCellMar {nsdecls("w")}>'
        f'<w:top w:w="35" w:type="dxa"/><w:bottom w:w="35" w:type="dxa"/>'
        f'<w:left w:w="55" w:type="dxa"/><w:right w:w="55" w:type="dxa"/>'
        f'</w:tblCellMar>'
    )
    tblPr.append(tblCellMar)

    # Header row
    trPr_hdr = table.rows[0]._tr.get_or_add_trPr()
    trPr_hdr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr_hdr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.width = Inches(col_widths_in[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _set_cell_borders(cell, top=(12, "000000"), bottom=(6, "000000"))
        _set_cell_shading(cell, "EFEFEF")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(str(h))
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size_pt)
        r.bold = True

    # Data rows
    for i, row in enumerate(rows):
        is_last = (i == len(rows) - 1)
        trPr = table.rows[i + 1]._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for j, val in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            cell.width = Inches(col_widths_in[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_borders(
                cell,
                top=None,
                bottom=(12, "000000") if is_last else (2, "DDDDDD"),
            )
            if is_last and bold_last_row:
                _set_cell_shading(cell, "F5F5F5")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            add_rich_runs(p, str(val), font_size_pt=font_size_pt,
                          bold=(is_last and bold_last_row))

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(4)


def add_algorithm_box(doc, title: str, lines: list, col_w_in: float = 3.45):
    """Insert an IEEE-style framed algorithm box."""
    table = doc.add_table(rows=2, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    c0 = table.rows[0].cells[0]
    c0.width = Inches(col_w_in)
    _set_cell_borders(c0, top=(12, "000000"), bottom=(6, "000000"))
    _set_cell_shading(c0, "F2F2F2")
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_before = Pt(2)
    p0.paragraph_format.space_after = Pt(2)
    r0 = p0.add_run(title)
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(8.5)
    r0.bold = True

    c1 = table.rows[1].cells[0]
    c1.width = Inches(col_w_in)
    _set_cell_borders(c1, top=None, bottom=(12, "000000"))
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p1.paragraph_format.space_before = Pt(2)
    p1.paragraph_format.space_after = Pt(2)
    p1.paragraph_format.line_spacing = 1.05
    for idx, ln in enumerate(lines):
        if idx > 0:
            p1.add_run("\n")
        r = p1.add_run(ln)
        r.font.name = "Consolas"
        r.font.size = Pt(7.2)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(4)


def add_reference(doc, num: int, text: str):
    """Add an IEEE numbered reference [n] with hanging indent."""
    p = doc.add_paragraph(style="references" if "references" in doc.styles else "Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.24)
    p.paragraph_format.first_line_indent = Inches(-0.24)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.line_spacing = 1.03

    # Suppress automatic list numbering inherited from the Word template's style definition.
    # In OpenXML, removing numPr or setting numId=0 disables the style's auto-numbering.
    pPr = p._element.get_or_add_pPr()
    numPr = pPr.find(qn("w:numPr"))
    if numPr is not None:
        pPr.remove(numPr)
    numPr_override = OxmlElement("w:numPr")
    numId_override = OxmlElement("w:numId")
    numId_override.set(qn("w:val"), "0")
    numPr_override.append(numId_override)
    pPr.append(numPr_override)

    # Also clean the style element itself if present
    if "references" in doc.styles:
        st_pPr = doc.styles["references"]._element.find(qn("w:pPr"))
        if st_pPr is not None:
            st_numPr = st_pPr.find(qn("w:numPr"))
            if st_numPr is not None:
                st_pPr.remove(st_numPr)

    add_rich_runs(p, f"[{num}] {text}", font_size_pt=8)


def convert_to_pdf_via_word(docx_path: str, pdf_path: str):
    """Convert DOCX to PDF using local Microsoft Word COM automation."""
    import win32com.client
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        d = word.Documents.Open(os.path.abspath(docx_path))
        d.SaveAs(os.path.abspath(pdf_path), FileFormat=17)
        d.Close(False)
    finally:
        word.Quit()
