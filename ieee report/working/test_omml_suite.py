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

# Two columns
cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="2" w:space="360"/>')
section._sectPr.append(cols)

def add_omml_eq(doc, latex_str, eq_num, col_w=3.35):
    omml_str = latex_to_omml(latex_str)
    omml_elm = parse_xml(omml_str)
    
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    # zero margins
    tblPr = table._tbl.tblPr
    tblCellMar = parse_xml(f'<w:tblCellMar {nsdecls("w")}><w:top w:w="0" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>')
    tblPr.append(tblCellMar)
    
    num_w = 0.55
    c1 = table.rows[0].cells[0]
    c1.width = Inches(col_w - num_w)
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
        tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}><w:top w:val="none"/><w:bottom w:val="none"/><w:left w:val="none"/><w:right w:val="none"/></w:tcBorders>')
        tcPr.append(tcBorders)

# Test several equations with vertical fractions, summations, products
add_omml_eq(doc, r"P(y \mid q) = \sum_{d \in \mathcal{C}_t} P(y \mid q, d) \cdot P(d \mid q)", "(1)")
add_omml_eq(doc, r"P(y \mid q, \mathcal{C}_t) = \prod_{l=1}^L P(y_l \mid y_{<l}, q, \mathcal{C}_t)", "(2)")
add_omml_eq(doc, r"v_q = \frac{E(q)}{\|E(q)\|_2}, \quad v_{d_i} = \frac{E(d_i)}{\|E(d_i)\|_2} \in \mathbb{R}^{384}", "(8)")
add_omml_eq(doc, r"s_{\mathrm{dense}}(q, d_i) = v_q^T v_{d_i} = \cos(q, d_i)", "(9)")
add_omml_eq(doc, r"s_{\mathrm{sparse}}(q, d_i) = \sum_{w \in q \cap d_i} \mathrm{IDF}(w) \cdot \frac{\mathrm{TF}(w, d_i)(k_1 + 1)}{\mathrm{TF}(w, d_i) + k_1(1 - b + b \frac{|d_i|}{L_{\mathrm{avg}}})}", "(10)")
add_omml_eq(doc, r"\mathrm{RRF}(d) = \frac{1}{k_{\mathrm{rrf}} + \mathrm{rank}_{\mathrm{dense}}(d)} + \frac{1}{k_{\mathrm{rrf}} + \mathrm{rank}_{\mathrm{sparse}}(d)}", "(11)")
add_omml_eq(doc, r"f_2 = \frac{1}{k} \sum_{i=1}^k \cos(q, d_i)", "(13)")
add_omml_eq(doc, r"f_4 = \frac{|Q_{\mathrm{tokens}} \cap D_{\mathrm{tokens}}|}{|Q_{\mathrm{tokens}}|}, \quad D_{\mathrm{tokens}} = \bigcup_{i=1}^k \mathrm{tokens}(d_i)", "(15)")
add_omml_eq(doc, r"\mathrm{ECE} = \sum_{m=1}^{M_{\mathrm{bins}}} \frac{|B_m|}{N} \left| \mathrm{acc}(B_m) - \mathrm{conf}(B_m) \right|", "(22)")
add_omml_eq(doc, r"\mathrm{Brier} = \frac{1}{N} \sum_{i=1}^N (P_{\mathrm{cal}}(y_i = 1 \mid z_i) - y_i)^2", "(23)")

docx_test = r"s:\research_paper_1\ascp_rag_final\ieee report\working\test_omml_all.docx"
pdf_test = r"s:\research_paper_1\ascp_rag_final\ieee report\working\test_omml_all.pdf"
doc.save(docx_test)

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
d = word.Documents.Open(docx_test)
d.SaveAs(pdf_test, FileFormat=17)
d.Close(False)
word.Quit()
print("SUCCESS: All test OMML equations rendered perfectly into DOCX and PDF!")
