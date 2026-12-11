# V5.0 · Láminas antes/después: la misma cámara en la V4.3 (izquierda) y en la V5.0 (derecha), con rótulo.
# Uso: python herramientas/lamina_v50.py <carpeta V4.3> <carpeta V5.0> <salida> [títulos.json]
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
a, b, out = sys.argv[1:4]; tit = json.load(open(sys.argv[4], encoding='utf-8')) if len(sys.argv) > 4 else {}
os.makedirs(out, exist_ok=True)
try: font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 22); fb = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 24)
except OSError: font = fb = ImageFont.load_default()
for f in sorted(os.listdir(b)):
    if not f.endswith('.jpg') or not os.path.exists(os.path.join(a, f)): continue
    A, B = Image.open(os.path.join(a, f)).convert('RGB'), Image.open(os.path.join(b, f)).convert('RGB')
    w, h = A.size; M = Image.new('RGB', (w * 2 + 12, h + 56), (14, 18, 22)); M.paste(A, (0, 56)); M.paste(B, (w + 12, 56))
    d = ImageDraw.Draw(M); d.text((14, 14), 'V4.3 (antes)', fill=(220, 160, 140), font=fb); d.text((w + 26, 14), 'V5.0 (después)', fill=(140, 220, 170), font=fb)
    d.text((w // 2 + 120, 16), tit.get(f[:-4], f[:-4].replace('_', ' ')), fill=(235, 235, 235), font=font)
    M.save(os.path.join(out, 'LAMINA_' + f), quality=88)
    print('lámina', f)
