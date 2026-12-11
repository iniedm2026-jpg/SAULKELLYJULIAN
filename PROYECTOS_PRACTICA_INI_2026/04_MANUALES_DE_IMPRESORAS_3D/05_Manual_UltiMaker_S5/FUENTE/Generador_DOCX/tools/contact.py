import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
src, out, start, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
files = sorted(glob.glob(os.path.join(src, 'c*.png')))[start:start+n]
W, H, cols = 480, 293, 4
rows = (len(files)+cols-1)//cols
sheet = Image.new('RGB', (cols*W, rows*(H+22)), 'white')
d = ImageDraw.Draw(sheet)
f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 16)
for i, p in enumerate(files):
    im = Image.open(p).convert('RGB'); im.thumbnail((W, H))
    x, y = (i%cols)*W, (i//cols)*(H+22)
    sheet.paste(im, (x, y+22)); d.text((x+4, y+2), os.path.basename(p), fill='red', font=f)
sheet.save(out); print(len(files), sheet.size)
