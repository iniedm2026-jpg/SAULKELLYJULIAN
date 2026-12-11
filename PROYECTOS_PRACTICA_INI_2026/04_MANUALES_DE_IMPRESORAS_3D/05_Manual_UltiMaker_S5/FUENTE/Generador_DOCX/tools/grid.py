"""Labeled thumbnail grid: py -I grid.py <dir> <out_prefix> [cols] [thumb_w] [per_sheet]"""
import sys, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
tw = int(sys.argv[4]) if len(sys.argv) > 4 else 300
per = int(sys.argv[5]) if len(sys.argv) > 5 else 36
files = sorted(f for f in os.listdir(d) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')))
th = int(tw * 0.75)
for s in range(0, len(files), per):
    chunk = files[s:s + per]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 26) + 8), 'white')
    dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        try:
            im = Image.open(os.path.join(d, f)).convert('RGB')
        except Exception:
            continue
        im.thumbnail((tw, th))
        x = 8 + (i % cols) * (tw + 8); y = 8 + (i // cols) * (th + 26)
        sheet.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        dr.text((x, y + th + 4), f[:44], fill='black')
    sheet.save(f'{out}_{s // per + 1:02d}.png')
    print(f'{out}_{s // per + 1:02d}.png', len(chunk))
