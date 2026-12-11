# V4 · Comparación automática en planta: imagen satelital reproyectada al marco del juego frente a la vista cenital ortográfica.
# Para cada sector de pruebas/sectores.json compone 4 paneles: satélite | juego | mezcla 50 % | bordes del juego sobre el
# satélite. Con --antes también produce la lámina antes/después (versión anterior | versión nueva | satélite).
# Las marcas opcionales (--marcas JSON: [{"sector","x","z","r","texto"}]) señalan diferencias detectadas o corregidas.
#
# Uso: python herramientas/comparar_planta.py --sat <carpeta_satelite> --juego <carpeta_renders> --sufijo v4
#        [--antes <carpeta_renders> --sufijo-antes v3] [--marcas herramientas/marcas_v4.json] --salida <carpeta> [--ids R1_NC,D1_vertedero]
# La carpeta satelital contiene los mosaicos Esri World Imagery t16/t18/t19b (*_mosaic.jpg + meta.json). No se redistribuyen:
# solo se usan como referencia de medición (WorldView-2, captura 2025-06-30).
import argparse, json, math, os
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops

LAT0, LON0 = 8.9966, -79.5915
OX, OY, B = -16.69, 2.20, -44.1          # origen del juego en el marco local OSM y rumbo del eje -Z (ver CAMBIOS_V3.md)

def geo(x, z):
    b = math.radians(B)
    e = OX + x * math.cos(b) + (-z) * math.sin(b)
    n = OY - x * math.sin(b) + (-z) * math.cos(b)
    return LAT0 + n / 110574, LON0 + e / (111320 * math.cos(math.radians(LAT0)))

def sat_crop(satdir, s, cache):
    f = os.path.join(cache, s['id'] + '_sat.jpg')
    if os.path.exists(f): return Image.open(f).convert('RGB')
    W, H = round((s['x1'] - s['x0']) / s['mpp']), round((s['z1'] - s['z0']) / s['mpp'])
    out = Image.new('RGB', (W, H))
    for mos in ('t16', 't18', 't19b'):                      # de grueso a fino: la más fina tapa a las otras donde existe
        mp = os.path.join(satdir, mos)
        if not os.path.exists(mp + '_mosaic.jpg'): continue
        m = json.load(open(mp + '/meta.json')); S = 256 * 2 ** m['z']
        def pix(lat, lon):
            r = math.radians(lat)
            return (lon + 180) / 360 * S - m['x0'] * 256, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * S - m['y0'] * 256
        uv = lambda u, v: pix(*geo(s['x0'] + u * s['mpp'], s['z0'] + v * s['mpp']))
        p0, pu, pv = uv(0, 0), uv(1, 0), uv(0, 1)
        im = Image.open(mp + '_mosaic.jpg')
        t = im.transform((W, H), Image.AFFINE, (pu[0] - p0[0], pv[0] - p0[0], p0[0], pu[1] - p0[1], pv[1] - p0[1], p0[1]), resample=Image.BICUBIC)
        mask = t.convert('L').point(lambda v: 255 if v > 6 else 0).filter(ImageFilter.MinFilter(5))
        out.paste(t, (0, 0), mask)
    out.save(f, quality=92)
    return out

def grid(im, s, step=50, color=(255, 230, 0)):
    d = ImageDraw.Draw(im); W, H = im.size; k = W / (s['x1'] - s['x0'])
    for x in range(math.ceil(s['x0'] / step) * step, int(s['x1']) + 1, step):
        u = (x - s['x0']) * k; d.line([(u, 0), (u, 8)], fill=color); d.text((u + 2, 9), str(x), fill=color)
    for z in range(math.ceil(s['z0'] / step) * step, int(s['z1']) + 1, step):
        v = (z - s['z0']) * k; d.line([(0, v), (8, v)], fill=color); d.text((10, v - 5), str(z), fill=color)
    return im

def marks(im, s, ms):
    d = ImageDraw.Draw(im); k = im.size[0] / (s['x1'] - s['x0'])
    for m in ms:
        if m['sector'] != s['id']: continue
        u, v, r = (m['x'] - s['x0']) * k, (m['z'] - s['z0']) * k, m.get('r', 20) * k
        for w in range(3): d.ellipse([u - r - w, v - r - w, u + r + w, v + r + w], outline=(255, 40, 40))
        d.text((u + r + 4, v - 6), m['texto'], fill=(255, 60, 60))
    return im

def edges(game):
    e = game.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 38 else 0)
    return e.filter(ImageFilter.MaxFilter(3))

def sheet(panels, titles, foot, maxw=900):
    # paneles en rejilla de 2 columnas (legibles a tamaño completo)
    W0, H0 = panels[0].size; k = min(1, maxw / W0); w, h = int(W0 * k), int(H0 * k)
    cols = 2 if len(panels) > 1 else 1; rows = math.ceil(len(panels) / cols)
    out = Image.new('RGB', (w * cols + 10 * (cols - 1), rows * (h + 30) + 30), (24, 26, 30)); d = ImageDraw.Draw(out)
    for i, (p, t) in enumerate(zip(panels, titles)):
        cx, cy = (i % cols) * (w + 10), (i // cols) * (h + 30)
        out.paste(p.resize((w, h), Image.LANCZOS), (cx, cy + 24)); d.text((cx + 6, cy + 6), t, fill=(240, 190, 60))
    d.text((6, rows * (h + 30) + 8), foot, fill=(200, 200, 200))
    return out

ap = argparse.ArgumentParser()
ap.add_argument('--sat', required=True); ap.add_argument('--juego', required=True); ap.add_argument('--sufijo', default='v4')
ap.add_argument('--antes'); ap.add_argument('--sufijo-antes', default='v3'); ap.add_argument('--marcas'); ap.add_argument('--salida', required=True)
ap.add_argument('--ids'); ap.add_argument('--cache', help='carpeta para los recortes satelitales (por defecto <salida>/_sat; no se redistribuyen)')
a = ap.parse_args()
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
secs = json.load(open(os.path.join(root, 'pruebas', 'sectores.json'), encoding='utf-8'))['sectores']
if a.ids: secs = [s for s in secs if s['id'] in a.ids.split(',')]
ms = json.load(open(a.marcas, encoding='utf-8')) if a.marcas else []
os.makedirs(a.salida, exist_ok=True); cache = a.cache or os.path.join(a.salida, '_sat'); os.makedirs(cache, exist_ok=True)
FOOT = 'Satélite: Esri World Imagery · Vantor/Maxar WorldView-2, captura 2025-06-30 (solo referencia, no redistribuir). Juego: render ortográfico real. Rejilla cada 50 m en el marco del juego.'
for s in secs:
    gf = os.path.join(a.juego, f"{s['id']}_{a.sufijo}.jpg")
    if not os.path.exists(gf): print('falta', gf); continue
    sat = sat_crop(a.sat, s, cache); game = Image.open(gf).convert('RGB').resize(sat.size)
    mix = Image.blend(sat, game, 0.5)
    ov = ImageOps.grayscale(sat).convert('RGB'); ov = Image.blend(ov, Image.new('RGB', ov.size, (0, 0, 0)), 0.25)
    ov.paste((255, 0, 255), (0, 0), edges(game))
    P = [grid(marks(x.copy(), s, ms), s) for x in (sat, game, mix, ov)]
    sheet(P, ['SATÉLITE 2025-06-30', f'JUEGO {a.sufijo.upper()}', 'MEZCLA 50 %', f'BORDES DEL JUEGO {a.sufijo.upper()} (magenta) SOBRE SATÉLITE'],
          f"{s['id']} · {s['nombre']} · x {s['x0']}..{s['x1']} m, z {s['z0']}..{s['z1']} m. " + FOOT).save(os.path.join(a.salida, f"CMP_{s['id']}.jpg"), quality=88)
    if a.antes:
        bf = os.path.join(a.antes, f"{s['id']}_{a.sufijo_antes}.jpg")
        if os.path.exists(bf):
            before = Image.open(bf).convert('RGB').resize(sat.size)
            P = [grid(marks(x.copy(), s, ms), s) for x in (before, game, sat)]
            sheet(P, [f'ANTES · {a.sufijo_antes.upper()}', f'DESPUÉS · {a.sufijo.upper()}', 'SATÉLITE 2025-06-30'],
                  f"{s['id']} · {s['nombre']}. Misma cámara ortográfica. " + FOOT).save(os.path.join(a.salida, f"AD_{s['id']}.jpg"), quality=88)
    print('ok', s['id'])
