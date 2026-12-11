# MIRAFLORES LOCKS V3 · Generador de datos del sitio (src/world/data/sitio.js)
# ---------------------------------------------------------------------------------------------
# Convierte fuentes abiertas al marco de coordenadas del juego y las empaqueta en un módulo JS:
#   · OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0): agua, edificios, calles, estacionamientos.
#   · Relieve: AWS Terrain Tiles "terrarium" z14 (SRTM y otras fuentes abiertas; ver LICENCIAS).
#   · Cobertura del suelo (bosque / césped / suelo desnudo / construido): clasificación propia y aproximada
#     de los colores de la imagen satelital Esri World Imagery (WorldView-2, 2025-06-30), usada solo como
#     referencia; la imagen NO se incluye en el juego.
# Marco del juego: origen = punto medio de las compuertas centrales; -Z = eje de las esclusas hacia el lago
# (rumbo 315,9°), +X = 90° a la derecha (hacia el Centro de Visitantes). Y = metros sobre el nivel medio del mar.
#
# Uso: python herramientas/datos_sitio.py <carpeta_satelite> [salida]
#   <carpeta_satelite> contiene t16_mosaic.jpg + t16/meta.json (y opcional t18_mosaic.jpg + t18/meta.json),
#   descargados con herramientas/descargar_satelite.mjs (no se distribuyen).
import sys, os, json, math, base64, xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SAT = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'src', 'world', 'data', 'sitio.js')
OSM = os.path.join(HERE, 'fuentes', 'osm_miraflores_2026-11-20.osm')
DEM = os.path.join(HERE, 'fuentes', 'dem_terrarium_z14')

LAT0, LON0 = 8.9966, -79.5915
OX, OY, BEAR = -16.69, 2.20, -44.1
cb, sb = math.cos(math.radians(BEAR)), math.sin(math.radians(BEAR))
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574.0

def ll2model(lat, lon):
    de, dn = (lon - LON0) * KX - OX, (lat - LAT0) * KY - OY
    return de * cb - dn * sb, -(de * sb + dn * cb)
def model2ll(x, z):
    e = OX + x * cb + (-z) * sb; n = OY - x * sb + (-z) * cb
    return LAT0 + n / KY, LON0 + e / KX

# ------------------------------------------------------------------ OSM
root = ET.parse(OSM).getroot()
NODES = {n.get('id'): (float(n.get('lat')), float(n.get('lon'))) for n in root.findall('node')}
WAYS = {}
for w in root.findall('way'):
    WAYS[w.get('id')] = ({c.get('k'): c.get('v') for c in w.findall('tag')}, [n.get('ref') for n in w.findall('nd')])
RELS = [({c.get('k'): c.get('v') for c in r.findall('tag')}, [(m.get('type'), m.get('ref'), m.get('role')) for m in r.findall('member')]) for r in root.findall('relation')]
# V4.2 · Extracto adicional de Corozal Oeste (API 0.6 de OSM, 2026-11-23): solo edificios, calles, rieles y
# estacionamientos que no estén ya en el extracto principal (el agua y las relaciones salen del extracto principal).
OSM2 = os.path.join(HERE, 'fuentes', 'osm_corozal_oeste_2026-11-23.osm')
if os.path.exists(OSM2):
    r2 = ET.parse(OSM2).getroot()
    for n in r2.findall('node'): NODES.setdefault(n.get('id'), (float(n.get('lat')), float(n.get('lon'))))
    for w in r2.findall('way'):
        t = {c.get('k'): c.get('v') for c in w.findall('tag')}
        if w.get('id') not in WAYS and ('building' in t or 'highway' in t or t.get('railway') == 'rail' or t.get('amenity') == 'parking'):
            WAYS[w.get('id')] = (t, [n.get('ref') for n in w.findall('nd')])
# V4.2 · Edificio 721 de la ACP (División de Ingeniería, Corozal Oeste): se modela aparte (src/world/data/corozal.js)
SPECIAL_BUILDINGS = {'450670209'}
def way_pts(nds): return [ll2model(*NODES[n]) for n in nds if n in NODES]

# ------------------------------------------------------------------ Máscara de agua (5 m)
WX0, WX1, WZ0, WZ1, WS = -1600, 1600, -2400, 2400, 5.0
WW, WH = int((WX1 - WX0) / WS), int((WZ1 - WZ0) / WS)
def wpix(p): return ((p[0] - WX0) / WS, (p[1] - WZ0) / WS)
bar = Image.new('L', (WW, WH), 0); d = ImageDraw.Draw(bar)
water_ways = set()
for t, mem in RELS:
    if t.get('natural') == 'water' and t.get('water') != 'lock':
        for m in mem:
            if m[0] == 'way': water_ways.add(m[1])
ponds = []
for wid, (t, nds) in WAYS.items():
    is_w = wid in water_ways or t.get('natural') in ('coastline',) or t.get('waterway') in ('riverbank', 'dam')
    if t.get('natural') == 'water' and t.get('water') not in ('lock',) and nds[0] == nds[-1] and wid not in water_ways:
        ponds.append((t, way_pts(nds)))
        continue
    if is_w:
        pts = way_pts(nds)
        if len(pts) > 1: d.line([wpix(p) for p in pts], fill=255, width=1)
# zona de las esclusas: barrera (se trata aparte en el juego)
LOCKZ = (-62, -565, 62, 500)
d.rectangle([wpix((LOCKZ[0], LOCKZ[1])), wpix((LOCKZ[2], LOCKZ[3]))], fill=255)
BODIES = {1: ('lago', 16.5, [(0, -1300), (150, -700)]), 2: ('acceso_pacifico', 26.0, [(-780, -1000), (-760, 200)]), 3: ('mar', 0.0, [(60, 1400), (40, 700)])}
for k, (_, _, seeds) in BODIES.items():
    for s in seeds:
        u, v = map(int, wpix(s))
        if bar.getpixel((u, v)) == 0: ImageDraw.floodfill(bar, (u, v), k)
# Río Cárdenas (cauce de marea que nace en el vertedero, nivel del mar). OSM no cierra su orilla oeste dentro del
# extracto, así que el cauce se digitaliza sobre la imagen satelital: eje (x, z) y semiancho (m) [EST ±10 m].
RIO = [(140, -530, 40), (200, -420, 25), (240, -320, 22), (280, -240, 35), (330, -120, 25), (345, 0, 28), (370, 100, 25),
       (370, 200, 40), (320, 320, 25), (325, 400, 20), (315, 500, 22), (320, 620, 30), (305, 740, 30), (330, 860, 35),
       (385, 980, 30), (395, 1100, 25), (375, 1200, 25), (340, 1260, 30), (300, 1340, 30), (250, 1420, 40)]
Wt = np.asarray(bar).copy()
xs_ = WX0 + (np.arange(WW) + 0.5) * WS; zs_ = WZ0 + (np.arange(WH) + 0.5) * WS
XX, ZZ = np.meshgrid(xs_, zs_)
east = (((XX > 62) & (ZZ < 420)) | ((XX > 230) & (ZZ < 1300))) & (Wt == 3)
Wt[east] = 0
# V4.2 · Cauce del Pacífico al sur de las esclusas (z > 520): el relleno por inundación desbordaba el "mar" sobre tierra
# firme (bosque y Corozal Oeste, al este) y no cubría la orilla oeste real. Orillas digitalizadas cada 100 m sobre la
# imagen Esri World Imagery (z16/z18, consulta 2026-11-23), marco del juego, ±15 m. Fuera de este polígono no hay "mar"
# en ese tramo (el cauce de salida del vertedero y la poza se agregan después).
CANAL_O = [(-105, 500), (-110, 700), (-125, 800), (-150, 900), (-190, 1000), (-205, 1100), (-220, 1200), (-240, 1300), (-265, 1400),
           (-285, 1500), (-300, 1600), (-335, 1700), (-380, 1800), (-420, 1900), (-455, 2000), (-495, 2100), (-540, 2200), (-575, 2300),
           (-610, 2400), (-620, 2430)]
CANAL_E = [(125, 500), (140, 700), (155, 900), (160, 1000), (190, 1100), (200, 1200), (196, 1300), (180, 1400), (170, 1500), (140, 1580),
           (230, 1555), (260, 1590), (180, 1650), (130, 1700), (80, 1750), (36, 1800), (10, 1850), (0, 1900), (-80, 2000), (-160, 2100),
           (-200, 2150), (-210, 2200), (-240, 2300), (-300, 2400), (-310, 2430)]
cp = Image.new('L', (WW, WH), 0); ImageDraw.Draw(cp).polygon([wpix(p) for p in CANAL_O + CANAL_E[::-1]], fill=1)
cin = np.asarray(cp) == 1
south = ZZ > 520
Wt[south & (Wt == 3) & ~cin] = 0
Wt[south & cin & (Wt != 1)] = 3
dmin = np.full(XX.shape, 1e9); wmin = np.zeros(XX.shape)
for (ax, az, aw), (bx, bz, bw) in zip(RIO[:-1], RIO[1:]):
    vx, vz = bx - ax, bz - az; L2 = vx * vx + vz * vz
    t = np.clip(((XX - ax) * vx + (ZZ - az) * vz) / L2, 0, 1)
    dd = np.hypot(XX - ax - vx * t, ZZ - az - vz * t); ww = aw + (bw - aw) * t
    m = dd - ww < dmin - wmin
    dmin = np.where(m, dd, dmin); wmin = np.where(m, ww, wmin)
river = (dmin < wmin) & (Wt != 1)
Wt[river] = 3
# V4 · Poza de disipación del vertedero (aguas abajo de la represa, agua de cola al nivel del Pacífico). OSM no la
# cierra; contorno digitalizado sobre la imagen WorldView-2 del 2025-06-30 (marco del juego, ±3 m): orilla oeste recta de
# concreto (108,-464)→(130,-414), orilla este recta (236,-512)→(280,-433), salida al sur bajo los puentes de servicio.
POZA = [(108, -464), (236, -512), (280, -433), (262, -415), (250, -390), (242, -355), (225, -325), (200, -305), (185, -310),
        (165, -350), (152, -385), (135, -408), (130, -414)]
pz = Image.new('L', (WW, WH), 0); ImageDraw.Draw(pz).polygon([wpix(p) for p in POZA], fill=1)
Wt[(np.asarray(pz) == 1) & (Wt != 1)] = 3
bar = Image.fromarray(Wt); d = ImageDraw.Draw(bar)
# V4 · Dos lagunas dentro del humedal OSM 837207295 (al oeste de las esclusas superiores) que OSM no marca como agua
# pero que aparecen con agua oscura en la imagen WorldView-2 del 2025-06-30. Contornos digitalizados (marco del juego, ±3 m).
ponds.append(({'natural': 'water', 'fuente': 'satelite 2025-06-30'}, [(-440, -185), (-425, -197), (-400, -190), (-387, -165), (-382, -135),
              (-377, -110), (-367, -75), (-370, -45), (-395, -32), (-410, -60), (-427, -85), (-432, -110), (-437, -145), (-441, -170), (-440, -185)]))
ponds.append(({'natural': 'water', 'fuente': 'satelite 2025-06-30'}, [(-485, -140), (-465, -120), (-462, -85), (-472, -65), (-485, -55), (-495, -25),
              (-515, -20), (-526, -50), (-525, -75), (-505, -95), (-492, -125), (-485, -140)]))
# V4.2 · Las cámaras y tinas de Cocolí se construyen en src/world/cocoli_build.js con su geometría completa (OSM solo
# tiene 4 de las 9 tinas): se omiten aquí los cuerpos de agua cuyo centro cae dentro del recinto de las esclusas.
def in_cocoli(x, z):
    dx, dz = x + 950.0, z - 1454.8
    t, n = dx * -0.1051 + dz * 0.9945, dx * 0.9945 + dz * 0.1051
    return -760 < t < 860 and -95 < n < 370
ponds = [(t, pts) for t, pts in ponds if not in_cocoli(sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))]
pond_meta = []
for t, pts in ponds:
    if len(pts) < 3: continue
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    if not (WX0 < cx < WX1 and WZ0 < cz < WZ1): continue
    k = 4 + len(pond_meta)                                               # 4..: lagunas, tinas y cámaras de Cocolí (cada una con su nivel)
    if k > 60: continue
    pond_meta.append((k, 'cocoli' if abs(cx + 950) < 220 else 'laguna', pts))
    ImageDraw.Draw(bar).polygon([wpix(p) for p in pts], fill=k)
W = np.asarray(bar).copy()
W[W == 255] = 0
# ------------------------------------------------------------------ Relieve (40 m)
Z14 = 14; tiles = sorted(os.listdir(DEM))
xs_t = sorted({int(f.split('_')[1]) for f in tiles}); ys_t = sorted({int(f.split('_')[2].split('.')[0]) for f in tiles})
mos = np.zeros((len(ys_t) * 256, len(xs_t) * 256), np.float32)
for f in tiles:
    _, tx, ty = f.split('.')[0].split('_'); tx, ty = int(tx), int(ty)
    a = np.asarray(Image.open(os.path.join(DEM, f)).convert('RGB')).astype(np.float32)
    mos[(ty - ys_t[0]) * 256:(ty - ys_t[0] + 1) * 256, (tx - xs_t[0]) * 256:(tx - xs_t[0] + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
S = 256 * 2 ** Z14
def merc(lat, lon, x0t, y0t):
    r = math.radians(lat)
    return (lon + 180) / 360 * S - x0t * 256, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * S - y0t * 256
DX0, DX1, DZ0, DZ1, DS = -4000, 4000, -4500, 4500, 40.0
dnx, dnz = int((DX1 - DX0) / DS) + 1, int((DZ1 - DZ0) / DS) + 1
Hd = np.zeros((dnz, dnx), np.float32)
for j in range(dnz):
    for i in range(dnx):
        px, py = merc(*model2ll(DX0 + i * DS, DZ0 + j * DS), xs_t[0], ys_t[0])
        px = min(max(px, 0), mos.shape[1] - 1.001); py = min(max(py, 0), mos.shape[0] - 1.001)
        i0, j0 = int(px), int(py)
        # media 3×3 de píxeles (~9 m) para suavizar el ruido del modelo de superficie
        Hd[j, i] = float(np.median(mos[max(0, j0 - 1):j0 + 2, max(0, i0 - 1):i0 + 2]))
Hd = np.clip(Hd, -2, 400)
# ------------------------------------------------------------------ Cobertura (10 m) desde la imagen satelital
CX0, CX1, CZ0, CZ1, CS = -1600, 1600, -2400, 2400, 10.0
cnx, cnz = int((CX1 - CX0) / CS), int((CZ1 - CZ0) / CS)
def load_mos(name):
    p = os.path.join(SAT, name + '_mosaic.jpg')
    if not os.path.exists(p): return None
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32), json.load(open(os.path.join(SAT, name, 'meta.json')))
M16 = load_mos('t16'); M18 = load_mos('t18')
def sample(M, lat, lon):
    img, m = M; Sx = 256 * 2 ** m['z']; r = math.radians(lat)
    px = (lon + 180) / 360 * Sx - m['x0'] * 256; py = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * Sx - m['y0'] * 256
    if 0 <= px < img.shape[1] - 1 and 0 <= py < img.shape[0] - 1: return img[int(py), int(px)]
    return None
C = np.zeros((cnz, cnx), np.uint8)
offs = [(-3.5, -3.5), (0, -3.5), (3.5, -3.5), (-3.5, 0), (0, 0), (3.5, 0), (-3.5, 3.5), (0, 3.5), (3.5, 3.5)]
for j in range(cnz):
    for i in range(cnx):
        x, z = CX0 + (i + 0.5) * CS, CZ0 + (j + 0.5) * CS
        cols = [sample(M16, *model2ll(x + a, z + b)) for a, b in offs]
        cols = [c for c in cols if c is not None]
        if not cols: continue
        arr = np.array(cols); mean = arr.mean(0); var = float(arr.mean(1).std())
        R, G, Bc = mean; V = max(R, G, Bc); Sat = (V - min(R, G, Bc)) / (V + 1e-3)
        if V > 200 and Sat < 0.12: cls = 6                      # nube / muy claro (sin dato fiable)
        elif R > G + 55 and R > Bc + 55 and V > 110: cls = 4     # techo rojo (los suelos anaranjados quedan como tierra)
        elif Sat < 0.16 and V > 105: cls = 4                    # pavimento, techos claros
        elif R >= G - 2 and R > Bc + 12: cls = 5 if Sat < 0.24 else 7 if (Sat > 0.36 and R > G + 18) else 3   # V4: grava gris (5), laterita intensa (7), tierra (3)
        elif V < 80 or (var > 14 and V < 110): cls = 1          # bosque (oscuro, con textura)
        else: cls = 2                                           # césped / vegetación baja
        C[j, i] = cls
# OSM: bosque y césped explícitos
cov = Image.fromarray(C); dc = ImageDraw.Draw(cov)
def cpix(p): return ((p[0] - CX0) / CS, (p[1] - CZ0) / CS)
for wid, (t, nds) in WAYS.items():
    if nds[0] != nds[-1]: continue
    k = 1 if t.get('natural') in ('wood',) or t.get('landuse') == 'forest' else 2 if t.get('landuse') in ('grass', 'recreation_ground') or t.get('leisure') in ('park', 'pitch', 'garden') else 0
    if k: dc.polygon([cpix(p) for p in way_pts(nds)], fill=k)
# V4: la laterita intensa (7, p. ej. el talud del dique de Cocolí) y el pavimento (4) observados en la imagen de 2025
# prevalecen sobre los polígonos OSM de césped/bosque; las clases 3 y 5 (mezclas ambiguas a 2,4 m/px) ceden ante OSM.
C = np.where(np.isin(C, (4, 7)), C, np.asarray(cov)).astype(np.uint8)
# ------------------------------------------------------------------ Edificios, calles, estacionamientos
def in_zone(x, z, zone): return zone[0] <= x <= zone[2] and zone[1] <= z <= zone[3]
VC_ZONE = (52, -105, 152, 82)          # Centro de Visitantes + IMAX: modelados a mano
REG = (-1650, -2500, 1650, 2500)          # V4.2: incluye Corozal Oeste (edificio 721)
def roof_class(pts):
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    cols = []
    for M in (M18, M16):                              # V4: respaldo z16 fuera de la cobertura z18
        if M is None: continue
        for p in pts[:-1]:
            for f in (0.3, 0.6):
                s = sample(M, *model2ll(cx + (p[0] - cx) * f, cz + (p[1] - cz) * f))
                if s is not None: cols.append(s)
        s = sample(M, *model2ll(cx, cz))
        if s is not None: cols.append(s)
        if cols: break
    if not cols: return 0
    R, G, Bc = np.median(np.array(cols), 0)
    V = max(R, G, Bc); Sat = (V - min(R, G, Bc)) / (V + 1e-3)
    if R > G + 25 and R > Bc + 25: return 1          # teja roja
    if Bc > R + 15 and Bc > G: return 4             # azul
    if V > 170 and Sat < 0.2: return 2              # metal blanco / claro
    return 3                                        # gris / oscuro
def area(pts): return abs(sum(pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1] for i in range(len(pts) - 1))) / 2
blds, roads, parks = [], [], []
WIDTH = {'motorway': 14, 'trunk': 14, 'primary': 12, 'primary_link': 7, 'secondary': 9, 'tertiary': 7.5, 'tertiary_link': 6, 'residential': 6.5, 'unclassified': 6, 'service': 5, 'track': 3.5, 'footway': 2.2, 'path': 1.6, 'steps': 2.2, 'pedestrian': 4}
for wid, (t, nds) in WAYS.items():
    pts = way_pts(nds)
    if len(pts) < 2: continue
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    is_line = (t.get('highway') in WIDTH or t.get('railway') == 'rail') and not ('building' in t or t.get('amenity') == 'parking')
    if is_line:
        # V4: las vías largas (p. ej. la calle de servicio del dique de Cocolí, OSM 1113747655, de ~5 km) se recortan a la
        # región; la V3 las descartaba si su centroide caía fuera de ella.
        runs, cur = [], []
        for k in range(len(pts)):
            if in_zone(*pts[k], REG) or (k + 1 < len(pts) and in_zone(*pts[k + 1], REG)) or (k > 0 and in_zone(*pts[k - 1], REG)): cur.append(pts[k])
            else:
                if len(cur) > 1: runs.append(cur)
                cur = []
        if len(cur) > 1: runs.append(cur)
        if not runs: continue
    elif not in_zone(cx, cz, REG): continue
    if 'building' in t and nds[0] == nds[-1]:
        if in_zone(cx, cz, (-62, -570, 62, 500)) or in_zone(cx, cz, VC_ZONE) or wid in SPECIAL_BUILDINGS: continue
        a = area(pts); kind = t['building']
        if 'building:levels' in t:
            try: h = float(t['building:levels']) * 3.4 + 0.6
            except ValueError: h = 7
        elif 'height' in t:
            try: h = float(t['height'].split()[0])
            except ValueError: h = 7
        elif kind in ('house', 'semidetached_house', 'shed', 'hut', 'garage', 'kiosk'): h = 4.2 if a < 120 else 6.8
        elif kind in ('apartments',): h = 10.0
        elif kind in ('industrial', 'warehouse'): h = 9.0
        elif kind in ('storage_tank',) or t.get('man_made') == 'storage_tank': h = 12.0
        else: h = 4.0 if a < 80 else 7.0 if a < 900 else 10.0
        tank = 1 if (kind == 'storage_tank' or t.get('man_made') == 'storage_tank') else 0
        blds.append([roof_class(pts), round(h * 10), tank] + [round(v * 10) for p in pts[:-1] for v in p])
    elif t.get('amenity') == 'parking' and nds[0] == nds[-1]:
        if in_zone(cx, cz, (-62, -570, 62, 500)): continue
        parks.append([round(v * 10) for p in pts[:-1] for v in p])
    elif t.get('highway') in WIDTH:
        hw = t['highway']
        if hw in ('footway', 'path', 'steps') and in_zone(cx, cz, (-62, -570, 62, 500)): continue
        if t.get('bridge') == 'yes' and 'abandoned:highway' in t: continue
        w = WIDTH[hw]
        if 'lanes' in t:
            try: w = max(w, float(t['lanes']) * 3.3 + 1.5)
            except ValueError: pass
        surf = 0 if t.get('surface') in (None, 'asphalt', 'paved') else 1 if t.get('surface') in ('concrete', 'paving_stones', 'concrete:plates') else 2
        cls = 0 if hw in ('motorway', 'trunk', 'primary', 'primary_link', 'secondary') else 1 if hw in ('tertiary', 'tertiary_link', 'residential', 'unclassified') else 2 if hw in ('service', 'track', 'pedestrian') else 3
        if hw == 'track' or t.get('surface') in ('unpaved', 'dirt', 'gravel', 'ground'): surf = 2
        for run in runs: roads.append([cls, round(w * 10), surf, 1 if t.get('bridge') == 'yes' else 0] + [round(v * 10) for p in run for v in p])
    elif t.get('railway') == 'rail':
        for run in runs: roads.append([4, 30, 3, 0] + [round(v * 10) for p in run for v in p])

# ------------------------------------------------------------------ Empaquetado
def rle(a):
    flat = a.astype(np.uint8).ravel(); out = bytearray(); i = 0; n = len(flat)
    while i < n:
        v = flat[i]; j = i
        while j < n and flat[j] == v and j - i < 255: j += 1
        out += bytes((int(v), j - i)); i = j
    return base64.b64encode(bytes(out)).decode()
def dem_at(x, z):
    i = min(max((x - DX0) / DS, 0), dnx - 1.001); j = min(max((z - DZ0) / DS, 0), dnz - 1.001)
    return float(Hd[int(j), int(i)])
for k, kind, pts in pond_meta:
    if kind == 'cocoli': lvl = 12.0                                      # [EST] nivel intermedio representativo
    else: lvl = float(np.clip(np.median([dem_at(*p) for p in pts]) - 2.0, 1.5, 24.0))
    BODIES[k] = (kind, round(lvl, 1), [])
dem_b64 = base64.b64encode(np.round(Hd * 10).astype('<i2').tobytes()).decode()
meta = {
    'origen': {'lat': LAT0, 'lon': LON0, 'este': OX, 'norte': OY, 'rumboEje': BEAR},
    'fuentes': ['OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0), extracto 2026-11-20',
                'AWS Terrain Tiles terrarium z14 (relieve; incluye SRTM ~2000: no refleja obras posteriores como el canal de acceso de Cocolí)',
                'Cobertura del suelo: clasificación aproximada propia sobre Esri World Imagery (WorldView-2, 2025-06-30); la imagen no se incluye'],
}
pond_levels = {}
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write('// GENERADO por herramientas/datos_sitio.py — no editar a mano.\n')
    f.write('// Contiene datos derivados de OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0), de AWS Terrain Tiles y una\n')
    f.write('// clasificación aproximada de cobertura del suelo hecha sobre imagen satelital de referencia (no incluida).\n')
    f.write('export const META = ' + json.dumps(meta, ensure_ascii=False) + ';\n')
    f.write(f'export const DEM = {{ x0: {DX0}, z0: {DZ0}, step: {DS}, nx: {dnx}, nz: {dnz}, b64: "{dem_b64}" }};\n')
    f.write(f'export const AGUA = {{ x0: {WX0}, z0: {WZ0}, step: {WS}, nx: {WW}, nz: {WH}, cuerpos: {json.dumps({k: {"nombre": v[0], "nivel": v[1]} for k, v in BODIES.items()}, ensure_ascii=False)}, rle: "{rle(W)}" }};\n')
    f.write(f'export const COBERTURA = {{ x0: {CX0}, z0: {CZ0}, step: {CS}, nx: {cnx}, nz: {cnz}, rle: "{rle(C)}" }};\n')
    f.write('// [techo (0 desconocido, 1 teja roja, 2 claro, 3 gris, 4 azul), altura en dm, tanque, x,z... en dm]\n')
    f.write('export const EDIFICIOS = ' + json.dumps(blds, separators=(',', ':')) + ';\n')
    f.write('// [clase (0 principal, 1 local, 2 servicio, 3 peatonal, 4 ferrocarril), ancho dm, superficie (0 asfalto, 1 concreto, 2 tierra, 3 balasto), puente, x,z... dm]\n')
    f.write('export const CALLES = ' + json.dumps(roads, separators=(',', ':')) + ';\n')
    f.write('export const ESTACIONAMIENTOS = ' + json.dumps(parks, separators=(',', ':')) + ';\n')
print('edificios', len(blds), 'calles', len(roads), 'estacionamientos', len(parks), 'tamaño', os.path.getsize(OUT))
vals, cnts = np.unique(W, return_counts=True); print('agua', dict(zip(vals.tolist(), cnts.tolist())))
vals, cnts = np.unique(C, return_counts=True); print('cobertura', dict(zip(vals.tolist(), cnts.tolist())))
# vista de control
col = np.array([[90, 80, 70], [30, 70, 30], [120, 170, 80], [160, 120, 80], [200, 80, 70], [150, 150, 160], [255, 255, 255], [190, 90, 50]], np.uint8)   # V4: 7 = laterita intensa
im = col[C]; big = np.asarray(Image.fromarray(im).resize((WW, WH), Image.NEAREST)).copy()
wc = {1: (70, 90, 160), 2: (40, 120, 140), 3: (30, 60, 140), 4: (60, 140, 200), 5: (90, 160, 220)}
for k, c in wc.items(): big[W == k] = c
Image.fromarray(big).resize((WW // 2, WH // 2)).save(os.path.join(SAT, 'control_sitio.png'))
