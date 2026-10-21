"""Add a PDF outline (bookmarks) from a titles JSON and report link count.
Usage: python add_outline_generic.py in.pdf out.pdf titles.json
titles.json: {"total": 6, "doc_title": "...", "toc_marker": "目次", "titles": {"1": "表紙", "2": "..."}}
Section pages are found by the kicker text "NN / TT" (TT = total) in page text.
"""
import json
import re
import sys

import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter

src, dst, cfg_path = sys.argv[1], sys.argv[2], sys.argv[3]
cfg = json.load(open(cfg_path, encoding="utf-8"))
total = int(cfg["total"])
titles = {int(k): v for k, v in cfg["titles"].items()}

doc = pdfium.PdfDocument(src)
first_page = {1: 0}
toc_page = None
pat = re.compile(r"(\d{2}) / %02d" % total)
for i in range(len(doc)):
    text = doc[i].get_textpage().get_text_range()
    head = text[:200]
    if toc_page is None and cfg.get("toc_marker", "目次") in head and i > 0:
        toc_page = i
    for m in pat.finditer(text):
        n = int(m.group(1))
        if 2 <= n <= total and n not in first_page:
            first_page[n] = i
doc.close()

reader = PdfReader(src)
writer = PdfWriter(clone_from=reader)
writer.add_outline_item(titles.get(1, "表紙"), 0)
if toc_page is not None:
    writer.add_outline_item("目次", toc_page)
for n in range(2, total + 1):
    if n in first_page:
        writer.add_outline_item(f"{n:02d}. {titles.get(n, '')}", first_page[n])
writer.add_metadata({"/Title": cfg.get("doc_title", ""), "/Author": cfg.get("author", "")})
with open(dst, "wb") as f:
    writer.write(f)

links = 0
for page in PdfReader(dst).pages:
    for a in page.get("/Annots", []) or []:
        if a.get_object().get("/Subtype") == "/Link":
            links += 1
missing = [n for n in range(2, total + 1) if n not in first_page]
print("pages:", len(reader.pages), "toc_page:", toc_page, "sections found:", len(first_page), "missing:", missing, "link annots:", links)
print("section->page:", {n: p + 1 for n, p in sorted(first_page.items())})
