import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

doc = docx.Document()
section = doc.sections[0]
section.top_margin = Inches(0.75)
section.bottom_margin = Inches(0.75)
section.left_margin = Inches(0.75)
section.right_margin = Inches(0.75)

# 2 columns
sectPr = section._sectPr
cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="2" w:space="360"/>')
sectPr.append(cols)

def add_eq(doc, formula, eq_num, col_w=3.35):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    tblPr = table._tbl.tblPr
    tblCellMar = parse_xml(f'<w:tblCellMar {nsdecls("w")}><w:top w:w="0" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>')
    tblPr.append(tblCellMar)
    
    c1 = table.rows[0].cells[0]
    c1.width = Inches(col_w - 0.55)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(3)
    p1.paragraph_format.space_after = Pt(3)
    p1.paragraph_format.line_spacing = 1.0
    r1 = p1.add_run(formula)
    r1.italic = True
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(9.0)
    
    c2 = table.rows[0].cells[1]
    c2.width = Inches(0.55)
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

add_eq(doc, 'P(y | q) = ∑_{d ∈ 𝒞_t} P(y | q, d) · P(d | q)', '(1)')
add_eq(doc, 's_dense(q, d_i) = v_qᵀ · v_{d_i} = cos(q, d_i)', '(9)')
add_eq(doc, 'R(t) = 1 - ∏_{j=1}^t (1 - r_j)', '(27a)')

doc.save('s:/research_paper_1/ascp_rag_final/ieee report/working/test_eq_table.docx')
print('Saved test_eq_table.docx successfully!')
