# Hojas de verificación visual de los vínculos pieza → plano: recorta cada ubicación del PDF y dibuja encima el
# resaltado (rojo: globo, rótulo o fila; azul: línea guía y punto señalado) con el código y el nombre de la pieza.
# Uso:  python -I hojas_verificacion.py <plano.pdf> <vinculos_plano.json> <carpeta de salida>
import fitz, json, sys, math
from PIL import Image, ImageDraw, ImageFont
pdf, vin, outdir = sys.argv[1:4]
d = fitz.open(pdf); V = json.load(open(vin, encoding='utf-8'))
font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13)
tiles = []
for nid, v in V['vinculos'].items():
    for k, s in enumerate(v['sitios']):
        p = d[s['pagina']-1]; W, H = p.rect.width, p.rect.height
        xs = [s['rect'][0], s['rect'][2]] + ([s['destino'][0]] if 'destino' in s else []); ys = [s['rect'][1], s['rect'][3]] + ([s['destino'][1]] if 'destino' in s else [])
        x0, x1, y0, y1 = min(xs)*W, max(xs)*W, min(ys)*H, max(ys)*H
        if s['tipo'] == 'lista': x1 = min(x1, x0 + 330)
        cx, cy = (x0+x1)/2, (y0+y1)/2; w = max(x1-x0+80, 240); h = max(y1-y0+80, 160)
        if w/h > 1.5: h = w/1.5
        else: w = h*1.5
        clip = fitz.Rect(cx-w/2, cy-h/2, cx+w/2, cy+h/2)
        z = 360 / w
        pix = p.get_pixmap(matrix=fitz.Matrix(z, z), clip=clip)
        im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples).resize((360, 240))
        g = ImageDraw.Draw(im); tx = lambda X: (X*W - clip.x0) * 360 / w; ty = lambda Y: (Y*H - clip.y0) * 240 / h
        g.rectangle([tx(s['rect'][0]), ty(s['rect'][1]), tx(s['rect'][2]), ty(s['rect'][3])], outline=(230, 30, 30), width=2)
        if 'guia' in s:
            g.line([(tx(a), ty(b)) for a, b in s['guia']], fill=(0, 160, 230), width=2)
            a, b = s['destino']; g.ellipse([tx(a)-6, ty(b)-6, tx(a)+6, ty(b)+6], outline=(0, 160, 230), width=3)
        lab = f"{v['codigo']} {v['nombre'][:28]} | {s['tipo']} {s['hoja']}"
        g.rectangle([0, 0, 360, 16], fill=(255, 255, 220)); g.text((3, 1), lab, fill=(0, 0, 0), font=font)
        tiles.append(im)
n = 0
for i in range(0, len(tiles), 24):
    sheet = Image.new('RGB', (360*4, 240*6), 'white')
    for j, t in enumerate(tiles[i:i+24]): sheet.paste(t, ((j % 4)*360, (j//4)*240))
    sheet.save(f'{outdir}/verif_{n:02d}.png'); n += 1
print(len(tiles), 'sitios en', n, 'hojas')
