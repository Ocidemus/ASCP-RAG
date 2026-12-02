import docx, re
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

doc = docx.Document()
section = doc.sections[0]
sectPr = section._sectPr
cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="2" w:space="360"/>')
sectPr.append(cols)

def add_equation(doc, eq_text, col_w=3.35):
    eq_text_clean = eq_text.strip()
    match = re.search(r'\(([0-9]+[a-z]?)\)\s*$', eq_text_clean)
    if match:
        formula_part = eq_text_clean[:match.start()].strip()
        eq_num = match.group(0).strip()
    else:
        formula_part = eq_text_clean
        eq_num = ''
        
    num_w = 0.55
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    tblPr = table._tbl.tblPr
    tblCellMar = parse_xml(f'<w:tblCellMar {nsdecls("w")}><w:top w:w="0" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>')
    tblPr.append(tblCellMar)
    
    c1 = table.rows[0].cells[0]
    c1.width = Inches(col_w - num_w)
    
    lines = formula_part.split('\n')
    is_multiline = len(lines) > 1
    for idx, line in enumerate(lines):
        p1 = c1.paragraphs[0] if idx == 0 else c1.add_paragraph()
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT if is_multiline else WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.space_before = Pt(1) if is_multiline else Pt(3)
        p1.paragraph_format.space_after = Pt(1) if is_multiline else Pt(3)
        p1.paragraph_format.line_spacing = 1.0
        r1 = p1.add_run(line)
        r1.italic = True
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(8.5 if is_multiline else 9.0)
        
    c2 = table.rows[0].cells[1]
    c2.width = Inches(num_w)
    c2.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p2 = c2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_before = Pt(3)
    p2.paragraph_format.space_after = Pt(3)
    p2.paragraph_format.line_spacing = 1.0
    r2 = p2.add_run(eq_num)
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(9.0)
    
    for cell in (c1, c2):
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}><w:top w:val="none"/><w:bottom w:val="none"/><w:left w:val="none"/><w:right w:val="none"/></w:tcBorders>')
        tcPr.append(tcBorders)

eq_pw = """Decision₁(q, 𝒞_t) = ⎧ ACCEPT,  if P₁ ≥ τ_high;
                    ⎨ REJECT,  if P₁ < τ_low;
                    ⎩ ESCALATE, if τ_low ≤ P₁ < τ_high.               (24)"""
add_equation(doc, eq_pw)
doc.save('s:/research_paper_1/ascp_rag_final/ieee report/working/test_eq_pw.docx')
print('Piecewise test saved!')
