# V4.2 · Comparación FOTO vs. JUEGO (procedimiento repetible, encargo V4.2 §5).
#  1) referencia real (recurso con licencia que permita su uso; aquí, fotos de dominio público en recursos/referencias_dp)
#  2) cámara estimada: la vista con nombre en pruebas/vistas_v42.mjs (posición, objetivo y campo de visión)
#  3) captura del juego con pruebas/capturar_vistas.mjs
#  4) lámina: foto | juego | mezcla 50 % | bordes del juego (magenta) sobre la foto en gris, + indicadores de diagnóstico
# Los indicadores (coincidencia de bordes y diferencia de color medio) solo orientan: no declaran que algo sea idéntico;
# la iluminación, la marea, la lente y la posición real de la cámara difieren.
# Uso: python herramientas/comparar_foto.py <foto> <captura_juego> <salida.jpg> [x0 y0 x1 y1 (recorte de la foto)] [--titulo "..."] [--antes captura_anterior]
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

args = sys.argv[1:]
def opt(name):
    if name in args: i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return None
titulo, antes = opt('--titulo') or '', opt('--antes')
VA, VD = opt('--va') or 'V4.2', opt('--vd') or 'V4.3'      # V4.3: etiquetas de versión parametrizadas
foto, juego, salida = args[:3]; box = tuple(map(int, args[3:7])) if len(args) >= 7 else None
F = Image.open(foto).convert('RGB')
if box: F = F.crop(box)
G = Image.open(juego).convert('RGB')
# recorte central del juego con la proporción de la foto (misma relación de aspecto, sin deformar)
fw, fh = F.size; gw, gh = G.size; ar = fw / fh
if gw / gh > ar: nw = int(gh * ar); G = G.crop(((gw - nw) // 2, 0, (gw + nw) // 2, gh))
else: nh = int(gw / ar); G = G.crop((0, (gh - nh) // 2, gw, (gh + nh) // 2))
W = 760; H = int(W / ar); F = F.resize((W, H), Image.LANCZOS); G = G.resize((W, H), Image.LANCZOS)
def edges(im): return np.asarray(im.convert('L').filter(ImageFilter.FIND_EDGES)) > 40
eF, eG = edges(F), edges(G)
dil = lambda e: np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
prec = (eG & dil(eF)).sum() / max(1, eG.sum()); rec = (eF & dil(eG)).sum() / max(1, eF.sum())
dcol = np.abs(np.asarray(F, float).mean((0, 1)) - np.asarray(G, float).mean((0, 1)))
mix = Image.blend(F, G, 0.5)
ov = ImageOps.grayscale(F).convert('RGB'); ov.paste((255, 0, 255), (0, 0), Image.fromarray((dil(eG) & eG) .astype(np.uint8) * 255))
panels = [(F, 'FOTO REAL'), (G, 'JUEGO ' + VD), (mix, 'MEZCLA 50 %'), (ov, 'BORDES DEL JUEGO SOBRE LA FOTO')]
if antes:
    A = Image.open(antes).convert('RGB'); aw, ah = A.size
    if aw / ah > ar: nw = int(ah * ar); A = A.crop(((aw - nw) // 2, 0, (aw + nw) // 2, ah))
    else: nh = int(aw / ar); A = A.crop((0, (ah - nh) // 2, aw, (ah + nh) // 2))
    panels.insert(1, (A.resize((W, H), Image.LANCZOS), 'JUEGO ANTES (' + VA + ')'))
cols = 2; rows = (len(panels) + 1) // 2
S = Image.new('RGB', (cols * W + 10, rows * (H + 26) + 52), (24, 26, 30)); D = ImageDraw.Draw(S)
for i, (im, t) in enumerate(panels):
    x, y = (i % cols) * (W + 10), (i // cols) * (H + 26)
    S.paste(im, (x, y + 24)); D.text((x + 6, y + 6), t, fill=(240, 190, 60))
D.text((6, rows * (H + 26) + 6), f'{titulo}', fill=(230, 230, 230))
D.text((6, rows * (H + 26) + 26), f'Diagnóstico (no es una medida de exactitud): bordes del juego que coinciden con la foto {prec:.0%} · bordes de la foto cubiertos {rec:.0%} · diferencia de color medio R{dcol[0]:.0f} G{dcol[1]:.0f} B{dcol[2]:.0f}', fill=(200, 200, 200))
S.save(salida, quality=88)
print(f'{os.path.basename(salida)} · coincidencia de bordes {prec:.2f}/{rec:.2f} · dif. color {dcol.round(0)}')
