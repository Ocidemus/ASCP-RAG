import pymupdf
import os

pdf_path = r"s:\research_paper_1\ascp_rag_final\ieee report\IEEE_Research_Paper.pdf"
doc = pymupdf.open(pdf_path)
print(f"Total pages in PDF: {len(doc)}")

search_terms = [
    "Abstract", 
    "Selective Classification Framework", 
    "Maximum Semantic Similarity",
    "Stage 1: Statistical Gating Mechanics", 
    "TABLE IIb", 
    "Computational efficiency benchmark"
]

for term in search_terms:
    found = []
    for i, page in enumerate(doc):
        text = page.get_text()
        if term.lower() in text.lower():
            found.append(i + 1)
    print(f"Term '{term}': found on pages {found}")

# Render key pages: Page 1 (Title/Abstract/RQs), Page 2 (Sec II-D/Eq 4), Page 5 (8 features), Page 13 (Table IIb), Page 16 (Latency/Tokens Fig 11)
out_dir = r"s:\research_paper_1\ascp_rag_final\ieee report\working\audit_renders"
os.makedirs(out_dir, exist_ok=True)

pages_to_render = [1, 2, 5, 8, 13, 16]
for p_num in pages_to_render:
    if p_num <= len(doc):
        page = doc[p_num - 1]
        pix = page.get_pixmap(dpi=150)
        out_png = os.path.join(out_dir, f"page_{p_num}.png")
        pix.save(out_png)
        print(f"Rendered Page {p_num} -> {out_png}")
