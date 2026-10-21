import sys, pypdfium2 as pdfium
pdf = pdfium.PdfDocument(sys.argv[1])
n = len(pdf)
print("pages:", n)
out = sys.argv[2]
pages = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(range(1, n+1))
for p in pages:
    if p < 1 or p > n: continue
    page = pdf[p-1]
    w, h = page.get_size()
    img = page.render(scale=1.4).to_pil()
    img.save(f"{out}/p{p:02d}.png")
    print(p, round(w), round(h), img.size)
