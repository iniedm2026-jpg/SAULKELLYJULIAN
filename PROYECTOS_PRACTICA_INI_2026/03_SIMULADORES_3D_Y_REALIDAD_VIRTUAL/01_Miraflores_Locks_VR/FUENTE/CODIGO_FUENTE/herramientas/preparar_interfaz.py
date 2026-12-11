# Prepara las capas de la pantalla de carga y del menú a partir de las DOS IMÁGENES APROBADAS
# (recursos/interfaz_aprobada/). No rediseña nada: separa los elementos existentes en capas para poder animarlos.
#
#  Pantalla de carga ("IMAGEN DE CARGA DE INICIO"):
#   - carga_fondo.webp: la imagen aprobada sin los elementos de interfaz (logotipo, título, emblema, subtítulo, barra y
#     mensaje), rellenando solo los píxeles que ocupaban (OpenCV inpaint) para que puedan aparecer con una transición.
#   - carga_logo / carga_titulo / carga_emblema / carga_subtitulo.webp: cada elemento con canal alfa obtenido por
#     diferencia con el fondo rellenado (alfa = |I − B| / T; color = B + (I − B) / alfa). Superpuestos sobre el fondo
#     reproducen la imagen aprobada (el script informa el error de recomposición).
#   - La barra y el mensaje horneados se retiran: el juego los dibuja como elementos reales (progreso real).
#  Menú ("SEGUNDA FASE, MENU MIRAFLORES LOCKS"):
#   - menu_cabecera.webp: logotipo, "CANAL DE PANAMÁ", líneas doradas, título y subtítulo con alfa, para colocarlos
#     sobre el escenario 3D en vivo. Las opciones, el marco de selección y el pie son elementos HTML/CSS reales.
#
# Uso: python herramientas/preparar_interfaz.py        (requiere numpy, Pillow y opencv-python)
import json, os
import numpy as np
import cv2
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'recursos', 'interfaz_aprobada')
OUT = os.path.join(ROOT, 'src', 'assets', 'inicio')
os.makedirs(OUT, exist_ok=True)
CARGA = np.asarray(Image.open(os.path.join(SRC, 'IMAGEN DE CARGA DE INICIO.png')).convert('RGB')).astype(np.float32)
MENU = np.asarray(Image.open(os.path.join(SRC, 'SEGUNDA FASE, MENU MIRAFLORES LOCKS.png')).convert('RGB')).astype(np.float32)
H, W = CARGA.shape[:2]

def elem_mask(img, box, med=41, thr=22, grow=5):
    """Píxeles del elemento dentro de la caja: diferencia con la mediana local (fondo) + crecimiento."""
    x0, y0, x1, y1 = box
    reg = Image.fromarray(img[y0:y1, x0:x1].astype(np.uint8))
    bg = np.asarray(reg.filter(ImageFilter.MedianFilter(med))).astype(np.float32)
    d = np.abs(img[y0:y1, x0:x1] - bg).max(2)
    m = (d > thr).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
    full = np.zeros((H, W), np.uint8); full[y0:y1, x0:x1] = m
    return full

def inpaint(img, mask):
    return cv2.inpaint(np.clip(img, 0, 255).astype(np.uint8), mask, 6, cv2.INPAINT_TELEA).astype(np.float32)

def layer(img, bg, box, mask, T=70.0, name=''):
    """Capa RGBA recortada a la caja: alfa por diferencia con el fondo rellenado."""
    x0, y0, x1, y1 = box
    I, B, m = img[y0:y1, x0:x1], bg[y0:y1, x0:x1], mask[y0:y1, x0:x1] > 0
    d = np.abs(I - B).max(2)
    a = np.clip(d / T, 0, 1) * m
    a[a < 0.03] = 0
    F = np.where(a[..., None] > 0, B + (I - B) / np.maximum(a[..., None], 1e-3), 0)
    rgba = np.dstack([np.clip(F, 0, 255), a * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')

def recompose_error(bg, layers):
    out = bg.copy()
    for im, (x0, y0, x1, y1) in layers:
        a = np.asarray(im).astype(np.float32); al = a[..., 3:4] / 255
        out[y0:y1, x0:x1] = a[..., :3] * al + out[y0:y1, x0:x1] * (1 - al)
    return out

meta = {'carga': {'w': W, 'h': H, 'capas': {}}, 'menu': {'w': MENU.shape[1], 'h': MENU.shape[0], 'capas': {}}}
# ---------------------------------------------------------------- pantalla de carga
BOX = {
    'logo': (684, 66, 995, 248), 'titulo': (416, 262, 1246, 338), 'emblema': (447, 336, 1204, 386), 'subtitulo': (505, 385, 1152, 421),
}
masks = {k: elem_mask(CARGA, b, med=41 if k in ('logo', 'titulo') else 25) for k, b in BOX.items()}
# barra (franja completa con el destello del extremo) y mensaje: se retiran del fondo
bar = np.zeros((H, W), np.uint8); bar[702:733, 432:1242] = 255; bar[690:745, 540:700] = 255
msg = elem_mask(CARGA, (547, 739, 1131, 775), med=25, thr=20, grow=4)
allm = np.maximum.reduce([*masks.values(), bar, msg])
B = inpaint(CARGA, allm)
B_img = Image.fromarray(np.clip(B, 0, 255).astype(np.uint8))
B_img.save(os.path.join(OUT, 'carga_fondo.webp'), 'WEBP', quality=94, method=6)
lays = []
for k, box in BOX.items():
    im = layer(CARGA, B, box, masks[k], name=k)
    im.save(os.path.join(OUT, f'carga_{k}.webp'), 'WEBP', quality=96, alpha_quality=100, method=6)
    meta['carga']['capas'][k] = box; lays.append((im, box))
# comprobación: fondo + capas ≈ imagen aprobada (fuera de la barra y el mensaje, que el juego dibuja en vivo)
rec = recompose_error(B, lays)
keep = (np.maximum(bar, msg) == 0)
err = np.abs(rec - CARGA).max(2)[keep]
print(f'carga: error de recomposición medio {err.mean():.2f}, p99 {np.percentile(err, 99):.1f}, máx {err.max():.0f} (0–255)')
Image.fromarray(np.clip(rec, 0, 255).astype(np.uint8)).save(os.path.join(ROOT, 'recursos', 'interfaz_aprobada', '_control_recomposicion_carga.jpg'), quality=90)
# muestras de color de la barra aprobada (para el CSS): pista, relleno y destello
for x in (470, 520, 560, 590, 604, 640, 700, 900, 1200): print('barra', x, CARGA[716, x].astype(int).tolist())
# ---------------------------------------------------------------- menú: cabecera
MB = (66, 22, 738, 270)
Hm, Wm = MENU.shape[:2]
H, W = Hm, Wm
# Sub-cajas de cada elemento y criterio de color, para no arrastrar las nubes de la ilustración (x0, y0, x1, y1, tipo)
SUB = [(97, 34, 212, 144, 'estrella'), (219, 64, 234, 118, 'oro'), (242, 64, 642, 116, 'claro'), (215, 124, 566, 152, 'oro'),
       (68, 163, 726, 228, "claro"), (68, 229, 716, 266, "claro"), (68, 229, 716, 266, "oro")]
x0, y0, x1, y1 = MB
reg = Image.fromarray(MENU[y0:y1, x0:x1].astype(np.uint8))
bgm = np.asarray(reg.filter(ImageFilter.MedianFilter(41))).astype(np.float32)
I = MENU[y0:y1, x0:x1]; d = np.abs(I - bgm).max(2); V = I.max(2); Sat = (V - I.min(2)) / (V + 1e-3)
core = np.zeros(d.shape, bool)
for sx0, sy0, sx1, sy1, kind in SUB:
    sl = (slice(max(0, sy0 - y0), sy1 - y0), slice(max(0, sx0 - x0), sx1 - x0))   # recorte dentro de la caja
    ok = d[sl] > 20
    if kind == 'estrella': ok &= (Sat[sl] > 0.35) | (V[sl] > 170)
    elif kind == 'oro': ok &= (I[sl][..., 0] > I[sl][..., 2] + 25) & (V[sl] > 70)
    else: ok &= V[sl] > 120
    core[sl] |= ok
m = cv2.dilate(core.astype(np.uint8) * 255, np.ones((9, 9), np.uint8))
mm = np.zeros((H, W), np.uint8); mm[y0:y1, x0:x1] = m
Bm = inpaint(MENU, mm)
head = layer(MENU, Bm, MB, mm, T=60.0)
head.save(os.path.join(OUT, 'menu_cabecera.webp'), 'WEBP', quality=96, alpha_quality=100, method=6)
meta['menu']['capas']['cabecera'] = MB
recm = recompose_error(Bm, [(head, MB)])
e2 = np.abs(recm - MENU).max(2)[MB[1]:MB[3], MB[0]:MB[2]]
print(f'menú: error de recomposición de la cabecera medio {e2.mean():.2f}, p99 {np.percentile(e2, 99):.1f}')
with open(os.path.join(ROOT, 'src', 'ui', 'inicio_capas.js'), 'w', encoding='utf-8') as f:
    f.write('// Generado por herramientas/preparar_interfaz.py: tamaño de las imágenes aprobadas y cajas [x0, y0, x1, y1] de cada capa (px).\n')
    f.write('export const CAPAS = ' + json.dumps(meta, ensure_ascii=False) + ';\n')
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, 'KB')
