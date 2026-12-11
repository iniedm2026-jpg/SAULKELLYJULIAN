import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
FF=r"C:/Users/FABLAB/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
def cargar(src):
    if src.startswith("v1@") or src.startswith("v2@"):
        v, t = src.split("@")
        ruta = {"v1":"zip/BOVEDA DE PLANOS/Screen Recording 2026-12-10 092525.mp4","v2":"zip/BOVEDA DE PLANOS/Portal Interno - Home and 3 more pages - Work - Microsoft_ Edge 2026-12-10 09-38-10 (1).mp4"}[v]
        w = 1918 if v=="v1" else 1920
        b = subprocess.run([FF,"-loglevel","error","-ss",t,"-i",ruta,"-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
        return Image.fromarray(np.frombuffer(b,np.uint8).reshape(1040,w,3))
    return Image.open(src).convert("RGB")
src, caja, out = sys.argv[1], sys.argv[2], sys.argv[3]
esc = float(sys.argv[4]) if len(sys.argv)>4 else 1.0
im = cargar(src)
x0,y0,x1,y1 = map(int, caja.split(","))
im = im.crop((x0,y0,x1,y1))
d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 12)
for x in range((x0//50+1)*50, x1, 50):
    d.line([(x-x0,0),(x-x0,y1-y0)], fill=(255,0,0) if x%100==0 else (255,150,150), width=1)
    if x%100==0: d.text((x-x0+2,2), str(x), fill=(255,0,0), font=f)
for y in range((y0//50+1)*50, y1, 50):
    d.line([(0,y-y0),(x1-x0,y-y0)], fill=(255,0,0) if y%100==0 else (255,150,150), width=1)
    if y%100==0: d.text((2,y-y0+2), str(y), fill=(255,0,0), font=f)
if esc!=1.0: im = im.resize((int(im.width*esc), int(im.height*esc)), Image.LANCZOS)
im.save(out)
