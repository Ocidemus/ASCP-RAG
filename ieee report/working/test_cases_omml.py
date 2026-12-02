import docx
import latex2mathml.converter
from lxml import etree
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import win32com.client

XSL_PATH = r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"
xslt = etree.parse(XSL_PATH)
transform = etree.XSLT(xslt)

def latex_to_omml(latex_code):
    mathml = latex2mathml.converter.convert(latex_code)
    dom = etree.fromstring(mathml.encode("utf-8"))
    new_dom = transform(dom)
    return etree.tostring(new_dom, encoding="unicode")

doc = docx.Document()
section = doc.sections[0]
section.top_margin = Inches(0.75)
section.bottom_margin = Inches(0.75)
section.left_margin = Inches(0.75)
section.right_margin = Inches(0.75)
cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="2" w:space="360"/>')
section._sectPr.append(cols)

def add_omml_eq(doc, latex_str, eq_num, col_w=3.35):
    omml_str = latex_to_omml(latex_str)
    omml_elm = parse_xml(omml_str)
    
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    tblPr = table._tbl.tblPr
    tblCellMar = parse_xml(f'<w:tblCellMar {nsdecls("w")}><w:top w:w="0" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>')
    tblPr.append(tblCellMar)
    
    num_w = 0.50
    c1 = table.rows[0].cells[0]
    c1.width = Inches(col_w - num_w)
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(2)
    p1.paragraph_format.space_after = Pt(2)
    p1._p.append(omml_elm)
    
    c2 = table.rows[0].cells[1]
    c2.width = Inches(num_w)
    c2.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p2 = c2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_before = Pt(2)
    p2.paragraph_format.space_after = Pt(2)
    r2 = p2.add_run(eq_num)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(9.5)
    
    for c in (c1, c2):
        tcPr = c._tc.get_or_add_tcPr()
        tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}><w:top w:val="none"/><w:bottom w:val="none"/><w:left w:val="none"/><w:right w:val="none"/></w:tcBorders>')
        tcPr.append(tcBorders)

cases_eqs = [
    (r"\mathcal{S}(\mathcal{C}_t \mid q) = \begin{cases} 1, & \text{if } \exists y^* : \mathrm{Entails}(\mathcal{C}_t, y^* \mid q) \\ 0, & \text{otherwise} \end{cases}", "(3)"),
    (r"(f, g)(q, \mathcal{C}_t) = \begin{cases} f(q, \mathcal{C}_t), & \text{if } g(q, \mathcal{C}_t) = 1 \\ [\mathrm{ABSTAIN}], & \text{if } g(q, \mathcal{C}_t) = 0 \end{cases}", "(4)"),
    (r"f_5 = \begin{cases} \frac{|E_q \cap E_D|}{|E_q|}, & \text{if } |E_q| > 0 \\ 1.0, & \text{if } |E_q| = 0 \end{cases}", "(16)"),
    (r"g_1(q, \mathcal{C}_t) = \begin{cases} \mathrm{ACCEPT}, & P_{\mathrm{cal}} \ge \tau_{\mathrm{high}} \\ \mathrm{ABSTAIN}, & P_{\mathrm{cal}} < \tau_{\mathrm{low}} \\ \mathrm{ESCALATE}, & \tau_{\mathrm{low}} \le P_{\mathrm{cal}} < \tau_{\mathrm{high}} \end{cases}", "(24)"),
    (r"g_2(q, \mathcal{C}_t) = \begin{cases} \mathrm{ACCEPT}, & S_2 \ge \tau_{\mathrm{mid}} \\ \mathrm{PROGRESSIVE}, & S_2 < \tau_{\mathrm{mid}} \end{cases}", "(27)")
]

for l, n in cases_eqs:
    add_omml_eq(doc, l, n)

out_docx = r"s:\research_paper_1\ascp_rag_final\ieee report\working\test_cases_omml.docx"
out_pdf = r"s:\research_paper_1\ascp_rag_final\ieee report\working\test_cases_omml.pdf"
doc.save(out_docx)

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
d = word.Documents.Open(out_docx)
d.SaveAs(out_pdf, FileFormat=17)
d.Close(False)
word.Quit()

import pymupdf
doc_pdf = pymupdf.open(out_pdf)
pix = doc_pdf[0].get_pixmap(dpi=150)
pix.save(r"s:\research_paper_1\ascp_rag_final\ieee report\working\test_cases_page1.png")
print("Compact piecewise rendered and saved to test_cases_page1.png successfully!")
