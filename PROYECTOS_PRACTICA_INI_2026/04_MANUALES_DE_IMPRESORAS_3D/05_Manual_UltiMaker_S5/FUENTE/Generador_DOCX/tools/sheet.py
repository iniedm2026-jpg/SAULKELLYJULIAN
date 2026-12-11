import sys, os, glob
from PIL import Image, ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
src, out, per = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8
os.makedirs(out, exist_ok=True)
files = sorted(glob.glob(os.path.join(src, 'p*.png')))
cols = 4
W, H = 460, 600
for s in range(0, len(files), per):
    chunk = files[s:s+per]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (W + 10), rows * (H + 30)), 'white')
    d = ImageDraw.Draw(sheet)
    for k, f in enumerate(chunk):
        im = Image.open(f); im.thumbnail((W, H))
        x = (k % cols) * (W + 10); y = (k // cols) * (H + 30)
        sheet.paste(im, (x, y + 25)); d.rectangle([x, y + 25, x + im.width - 1, y + 25 + im.height - 1], outline='grey')
        d.text((x + 5, y + 5), os.path.basename(f), fill='red')
    sheet.save(os.path.join(out, f'sheet_{s//per+1:02d}.png'))
print('sheets', (len(files) + per - 1) // per)
