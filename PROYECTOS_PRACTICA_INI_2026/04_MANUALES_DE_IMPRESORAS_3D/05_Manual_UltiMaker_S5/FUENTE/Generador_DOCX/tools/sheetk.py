import sys, os, glob
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(os.path.join(src, 'esq_*.png')))
W = 900
for s in range(0, len(files), 4):
    ims = []
    for f in files[s:s+4]:
        im = Image.open(f).convert('RGB'); im.thumbnail((W, 900)); ims.append((f, im))
    H = max(i.height for _, i in ims)
    sheet = Image.new('RGB', (2 * (W + 10), 2 * (H + 30)), 'white'); d = ImageDraw.Draw(sheet)
    for k, (f, im) in enumerate(ims):
        x = (k % 2) * (W + 10); y = (k // 2) * (H + 30)
        sheet.paste(im, (x, y + 25)); d.text((x + 4, y + 4), os.path.basename(f), fill='red')
    sheet.save(os.path.join(out, f'ksheet_{s//4+1}.png'))
