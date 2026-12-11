import sys, os, fitz
sys.stdout.reconfigure(encoding='utf-8')
pdf, outdir, zoom = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.9
os.makedirs(outdir, exist_ok=True)
doc = fitz.open(pdf)
print('pages', doc.page_count)
for i, p in enumerate(doc):
    pix = p.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
    pix.save(os.path.join(outdir, f'p{i+1:03d}.png'))
