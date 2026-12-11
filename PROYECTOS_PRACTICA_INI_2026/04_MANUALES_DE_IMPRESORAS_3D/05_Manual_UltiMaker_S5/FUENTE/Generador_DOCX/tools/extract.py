import sys, fitz, os
pdf, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
doc = fitz.open(pdf)
with open(os.path.join(out, "text.txt"), "w", encoding="utf-8") as f:
    for i, p in enumerate(doc):
        f.write(f"\n===== PAGE {i+1} =====\n")
        f.write(p.get_text())
n=0
for i, p in enumerate(doc):
    for img in p.get_images(full=True):
        xref = img[0]
        try:
            pix = doc.extract_image(xref)
        except Exception as e:
            continue
        w,h = pix["width"], pix["height"]
        if w < 150 or h < 150: continue
        fn = os.path.join(out, f"p{i+1:02d}_x{xref}_{w}x{h}.{pix['ext']}")
        if not os.path.exists(fn):
            open(fn,"wb").write(pix["image"]); n+=1
print("images", n, "pages", len(doc))
