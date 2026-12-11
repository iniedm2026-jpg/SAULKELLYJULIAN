# V5.0 · Sector Pacífico: datos del entorno al sur de la región detallada (hasta el Puente de las Américas y la bahía).
# Entradas (herramientas/fuentes): teselas «terrarium» z14 (AWS Terrain Tiles) y el extracto OSM de descargar_pacifico.py.
# Salida: src/world/data/pacifico.js con
#   · relieve a 25 m (decímetros, base64 int16) — el mar con su batimetría aproximada;
#   · máscara de agua a 10 m (RLE): 3 = mar/canal (cota 0), 20+ = estanques interiores con su cota;
#     el mar se obtiene de la línea de costa OSM (tierra a la izquierda del sentido de la vía) por relleno desde semillas
#     a su derecha, más los polígonos de agua que tocan el mar y el relieve bajo cero (batimetría);
#   · calles (principales en todo el sector; residenciales y de servicio solo en el corredor del canal), con puentes;
#   · edificios del corredor (huella, altura por niveles/altura OSM o estimada) y rascacielos lejanos de la ciudad;
#   · grúas del puerto de Balboa, muelles y rompeolas, eje del Puente de las Américas y topónimos para el mapa.
# Datos © OpenStreetMap contributors (ODbL 1.0). Relieve: AWS Terrain Tiles (SRTM, GEBCO y otras fuentes abiertas).
import os, sys, json, math, base64, struct, collections, xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'fuentes', 'pacifico'); DEMDIR = os.path.join(HERE, 'fuentes', 'dem_terrarium_z14')
OSM = sorted(f for f in os.listdir(SRC) if f.endswith('.osm'))[-1]
OUT = os.path.join(HERE, '..', 'src', 'world', 'data', 'pacifico.js')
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
X0, Z0, X1, Z1 = -4600, 1800, 3600, 9600
MAIN = (-1600, -2400, 1600, 2400)                      # región detallada existente (sitio.js): manda sobre esta
def in_main(x, z, m=0): return MAIN[0] - m <= x <= MAIN[2] + m and MAIN[1] - m <= z <= MAIN[3] + m

# ------------------------------------------------------------------ relieve (25 m)
tiles = {}
for f in os.listdir(DEMDIR):
    _, tx, ty = f[:-4].split('_'); a = np.asarray(Image.open(os.path.join(DEMDIR, f)).convert('RGB'), dtype=np.float64)
    tiles[(int(tx), int(ty))] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
def dem_ll(lat, lon):
    n = 2 ** 14; gx = (lon + 180) / 360 * n * 256; la = math.radians(lat); gy = (1 - math.log(math.tan(la) + 1 / math.cos(la)) / math.pi) / 2 * n * 256
    def px(X, Y):
        t = tiles.get((X // 256, Y // 256)); return None if t is None else t[Y % 256, X % 256]
    x0, y0 = int(math.floor(gx - 0.5)), int(math.floor(gy - 0.5)); fx, fy = gx - 0.5 - x0, gy - 0.5 - y0
    v = [px(x0, y0), px(x0 + 1, y0), px(x0, y0 + 1), px(x0 + 1, y0 + 1)]
    if any(q is None for q in v): return None
    return (v[0] * (1 - fx) + v[1] * fx) * (1 - fy) + (v[2] * (1 - fx) + v[3] * fx) * fy
DS = 25; DNX = (X1 - X0) // DS + 1; DNZ = (Z1 - Z0) // DS + 1
dem = np.zeros((DNZ, DNX), dtype=np.float64)
for j in range(DNZ):
    for i in range(DNX):
        h = dem_ll(*model2ll(X0 + i * DS, Z0 + j * DS)); dem[j, i] = h if h is not None else 0
dem = np.clip(dem, -40, 400)                              # sin valores sin dato (−1015 m en algún píxel)
print('relieve', DNX, DNZ, 'min', dem.min().round(1), 'max', dem.max().round(1))
def dem_at(x, z):
    fx = min(max((x - X0) / DS, 0), DNX - 1.001); fz = min(max((z - Z0) / DS, 0), DNZ - 1.001); i, j = int(fx), int(fz); tx, tz = fx - i, fz - j
    return (dem[j, i] * (1 - tx) + dem[j, i + 1] * tx) * (1 - tz) + (dem[j + 1, i] * (1 - tx) + dem[j + 1, i + 1] * tx) * tz

# ------------------------------------------------------------------ OSM
root = ET.parse(os.path.join(SRC, OSM)).getroot()
NODES = {n.get('id'): (float(n.get('lat')), float(n.get('lon'))) for n in root.findall('node')}
NTAGS = {n.get('id'): {t.get('k'): t.get('v') for t in n.findall('tag')} for n in root.findall('node') if n.find('tag') is not None}
WAYS = {w.get('id'): ({t.get('k'): t.get('v') for t in w.findall('tag')}, [n.get('ref') for n in w.findall('nd')]) for w in root.findall('way')}
RELS = [({t.get('k'): t.get('v') for t in r.findall('tag')}, [(m.get('type'), m.get('ref'), m.get('role')) for m in r.findall('member')]) for r in root.findall('relation')]
def pts_of(nds): return [ll2model(*NODES[n]) for n in nds if n in NODES]
def en_of(nds): return [((NODES[n][1] - LON0) * KX - OX, (NODES[n][0] - LAT0) * KY - OY) for n in nds if n in NODES]
def en2model(e, n): return e * cb - n * sb, -(e * sb + n * cb)

# ------------------------------------------------------------------ agua (10 m)
WS = 10; WNX = (X1 - X0) // WS; WNZ = (Z1 - Z0) // WS
def cell(x, z): return int((x - X0) // WS), int((z - Z0) // WS)
barrier = np.zeros((WNZ, WNX), dtype=bool); seeds = []
for wid, (t, nds) in WAYS.items():
    if t.get('natural') != 'coastline': continue
    en = en_of(nds)
    for k in range(len(en) - 1):
        (ea, na), (eb, nb) = en[k], en[k + 1]; L = math.hypot(eb - ea, nb - na)
        if L < 1e-6: continue
        for s in range(int(L / 2) + 1):
            u = s * 2 / L; x, z = en2model(ea + (eb - ea) * u, na + (nb - na) * u); i, j = cell(x, z)
            if 0 <= i < WNX and 0 <= j < WNZ: barrier[j, i] = True
        # votos: a la derecha del sentido (tierra a la izquierda en OSM) mar, a la izquierda tierra, en el plano este-norte
        rx, ry = (nb - na) / L, -(eb - ea) / L
        for frac in (0.25, 0.5, 0.75):
            ex, ny = ea + (eb - ea) * frac, na + (nb - na) * frac
            for off, vote in ((9, 1), (-9, -1)):
                x, z = en2model(ex + rx * off, ny + ry * off); i, j = cell(x, z)
                if 0 <= i < WNX and 0 <= j < WNZ: seeds.append((i, j, vote))
# componentes conexas (4-vecinos) fuera de la línea de costa; cada una es mar si la mayoría de sus votos es de mar
comp = -np.ones((WNZ, WNX), dtype=np.int32); nc = 0
for j0 in range(WNZ):
    for i0 in range(WNX):
        if barrier[j0, i0] or comp[j0, i0] >= 0: continue
        comp[j0, i0] = nc; q = collections.deque([(i0, j0)])
        while q:
            i, j = q.popleft()
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = i + di, j + dj
                if 0 <= a < WNX and 0 <= b < WNZ and comp[b, a] < 0 and not barrier[b, a]: comp[b, a] = nc; q.append((a, b))
        nc += 1
votes = collections.Counter()
for i, j, v in seeds:
    c = comp[j, i]
    if c >= 0: votes[c] += v
sea_c = {c for c, v in votes.items() if v > 0}
sea = np.isin(comp, list(sea_c))
# la línea de costa: mar si sus vecinos lo son
sea |= barrier & (np.roll(sea, 1, 0) | np.roll(sea, -1, 0)) & (np.roll(sea, 1, 1) | np.roll(sea, -1, 1))
print('componentes', nc, 'de mar', len(sea_c))
print('mar por costa: %.1f %% de la región' % (100 * sea.mean()))
# polígonos de agua (estanques; o mar si tocan el mar)
def raster_poly(pts):
    if len(pts) < 3: return None
    xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
    i0, i1 = max(0, int((min(xs) - X0) // WS)), min(WNX - 1, int((max(xs) - X0) // WS)); j0, j1 = max(0, int((min(zs) - Z0) // WS)), min(WNZ - 1, int((max(zs) - Z0) // WS))
    if i1 < i0 or j1 < j0: return None
    out = []
    for j in range(j0, j1 + 1):
        zc = Z0 + (j + 0.5) * WS; xs_cross = []
        for k in range(len(pts)):
            (ax, az), (bx, bz) = pts[k], pts[(k + 1) % len(pts)]
            if (az > zc) != (bz > zc): xs_cross.append(ax + (zc - az) / (bz - az) * (bx - ax))
        xs_cross.sort()
        for a, b in zip(xs_cross[::2], xs_cross[1::2]):
            for i in range(max(i0, int((a - X0) // WS)), min(i1, int((b - X0) // WS)) + 1):
                if a <= X0 + (i + 0.5) * WS <= b: out.append((i, j))
    return out
mask = np.where(sea, 3, 0).astype(np.uint8); ponds = {}; pid = 20
polys = []
for wid, (t, nds) in WAYS.items():
    if (t.get('natural') == 'water' or t.get('waterway') in ('riverbank', 'dock', 'canal') and len(nds) > 3) and nds and nds[0] == nds[-1]: polys.append(pts_of(nds))
for t, mem in RELS:
    if t.get('natural') == 'water' or t.get('type') == 'multipolygon' and t.get('water'):
        for ty, ref, role in mem:
            if ty == 'way' and role == 'outer' and ref in WAYS and WAYS[ref][1] and WAYS[ref][1][0] == WAYS[ref][1][-1]: polys.append(pts_of(WAYS[ref][1]))
for P in polys:
    cells = raster_poly(P)
    if not cells: continue
    touch = any(sea[j, i] for i, j in cells) or any(sea[min(WNZ - 1, max(0, j + dj)), min(WNX - 1, max(0, i + di))] for i, j in cells[::7] for di, dj in ((2, 0), (-2, 0), (0, 2), (0, -2)))
    if touch:
        for i, j in cells: mask[j, i] = 3
    elif len(cells) > 30 and pid < 250:
        lvl = float(np.median([dem_at(X0 + (i + 0.5) * WS, Z0 + (j + 0.5) * WS) for i, j in cells[::3]]))
        for i, j in cells: mask[j, i] = pid
        ponds[pid] = round(max(0.5, lvl), 1); pid += 1
# batimetría: relieve bajo −1 m CONECTADO al mar también es mar (sin charcos sueltos tierra adentro)
q = collections.deque((i, j) for j in range(WNZ) for i in range(WNX) if mask[j, i] == 3)
while q:
    i, j = q.popleft()
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        a2, b2 = i + di, j + dj
        if 0 <= a2 < WNX and 0 <= b2 < WNZ and mask[b2, a2] == 0 and not barrier[b2, a2] and dem_at(X0 + (a2 + 0.5) * WS, Z0 + (b2 + 0.5) * WS) < -1.0: mask[b2, a2] = 3; q.append((a2, b2))
# la región detallada manda: fuera de ella solamente
for j in range(WNZ):
    z = Z0 + (j + 0.5) * WS
    for i in range(WNX):
        if in_main(X0 + (i + 0.5) * WS, z): mask[j, i] = 0
print('agua: mar %.1f %%, estanques %d' % (100 * (mask == 3).mean(), len(ponds)))
if len(sys.argv) > 1: Image.fromarray(np.where(mask == 3, 200, np.where(mask > 0, 120, 0)).astype(np.uint8)).save(sys.argv[1])
def rle(a):
    a = a.ravel(); out = []; v = a[0]; n = 0
    for x in a:
        if x == v and n < 65535: n += 1
        else: out += [int(v), n]; v = x; n = 1
    out += [int(v), n]; return out

# ------------------------------------------------------------------ calles, puentes y el Puente de las Américas
CW = {'motorway': 14, 'trunk': 13, 'primary': 10, 'secondary': 9, 'tertiary': 8, 'motorway_link': 7, 'trunk_link': 7, 'primary_link': 7, 'secondary_link': 6.5, 'tertiary_link': 6, 'residential': 6, 'unclassified': 6, 'service': 4.2}
CCLS = {'motorway': 1, 'trunk': 1, 'primary': 2, 'secondary': 2, 'tertiary': 3, 'motorway_link': 2, 'trunk_link': 2, 'primary_link': 2, 'secondary_link': 3, 'tertiary_link': 3, 'residential': 3, 'unclassified': 3, 'service': 4}
def corridor(x, z): return -4600 <= x <= 1500 and 1800 <= z <= 9600
roads, bridge_axis = [], []
for wid, (t, nds) in WAYS.items():
    hw = t.get('highway')
    if hw not in CW: continue
    P = pts_of(nds)
    if len(P) < 2: continue
    if t.get('name', '').startswith('Puente de las Am') and t.get('bridge'):   # v1.5: solo el puente (antes entraban ramales del «Bulevar de las Américas»)
        bridge_axis.append([[round(x, 1), round(z, 1)] for x, z in P]); continue
    if all(in_main(x, z, 30) for x, z in P): continue
    if CCLS[hw] >= 3 and hw not in ('tertiary', 'tertiary_link') and not any(corridor(x, z) for x, z in P): continue
    if not any(X0 <= x <= X1 and Z0 <= z <= Z1 for x, z in P): continue
    br = 1 if t.get('bridge') in ('yes', 'viaduct') else 0
    roads.append([CCLS[hw], CW[hw], br] + [round(v, 1) for p in P for v in p])
for wid, (t, nds) in WAYS.items():                      # el puente completo (way del puente sin calle)
    if t.get('name', '').startswith('Puente de las Am') and t.get('man_made') == 'bridge' or wid == '745707421':
        bridge_axis.append([[round(x, 1), round(z, 1)] for x, z in pts_of(nds)])
print('calles', len(roads), 'puente', [len(b) for b in bridge_axis])
# ------------------------------------------------------------------ edificios
def area(P): return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
def height_of(t, A):
    try:
        if 'height' in t: return min(250, float(t['height'].split()[0].replace(',', '.')))
        if 'building:levels' in t: return min(250, float(t['building:levels'].split(';')[0]) * 3.1 + 1)
    except ValueError: pass
    return 7.0 if A < 300 else 9.0 if A < 1500 else 12.0
blds, sky = [], []
for wid, (t, nds) in WAYS.items():
    if 'building' not in t or not nds or nds[0] != nds[-1]: continue
    P = pts_of(nds[:-1])
    if len(P) < 3: continue
    cx = sum(p[0] for p in P) / len(P); cz = sum(p[1] for p in P) / len(P)
    if in_main(cx, cz, 5) or not (X0 <= cx <= X1 and Z0 <= cz <= Z1): continue
    A = area(P); h = height_of(t, A)
    if h >= 30:
        xs = [p[0] for p in P]; zs = [p[1] for p in P]
        sky.append([round(cx, 1), round(cz, 1), round(max(xs) - min(xs), 1), round(max(zs) - min(zs), 1), round(h, 1)])
    elif corridor(cx, cz) and A > 25:
        roof = 1 if A < 450 else 2 if A > 2500 else 3
        blds.append([roof, round(h, 1)] + [round(v, 1) for p in P for v in p])
print('edificios del corredor', len(blds), 'rascacielos', len(sky))
# ------------------------------------------------------------------ puerto, grúas, muelles y topónimos
cranes = []
for nid, t in NTAGS.items():
    if t.get('man_made') == 'crane' and nid in NODES:
        x, z = ll2model(*NODES[nid]); cranes.append([round(x, 1), round(z, 1), 1 if t.get('crane:type') in ('portal_crane', 'gantry_crane', 'container_crane', 'STS') or True else 0])
piers = []
for wid, (t, nds) in WAYS.items():
    if t.get('man_made') in ('pier', 'quay', 'breakwater'):
        P = pts_of(nds)
        if len(P) >= 2 and not all(in_main(x, z) for x, z in P): piers.append([1 if t.get('man_made') == 'breakwater' else 0, 1 if nds[0] == nds[-1] else 0] + [round(v, 1) for p in P for v in p])
places = []
for nid, t in NTAGS.items():
    if 'place' in t and 'name' in t and nid in NODES:
        x, z = ll2model(*NODES[nid])
        if X0 - 2000 <= x <= X1 + 2000 and Z0 - 4000 <= z <= Z1 + 2000: places.append([t['name'], t['place'], round(x), round(z)])
print('grúas', len(cranes), 'muelles', len(piers), 'topónimos', len(places))
# ------------------------------------------------------------------ escritura
dm = np.clip(np.round(dem * 10), -32000, 32000).astype('<i2')
js = ('// Generado por herramientas/datos_pacifico.py (V5.0). Datos © OpenStreetMap contributors (ODbL 1.0); relieve: AWS Terrain Tiles.\n'
      f'export const PAC_REG = {{ x0: {X0}, z0: {Z0}, x1: {X1}, z1: {Z1} }};\n'
      f'export const PAC_DEM = {{ x0: {X0}, z0: {Z0}, step: {DS}, nx: {DNX}, nz: {DNZ}, b64: "{base64.b64encode(dm.tobytes()).decode()}" }};\n'
      f'export const PAC_AGUA = {{ x0: {X0}, z0: {Z0}, step: {WS}, nx: {WNX}, nz: {WNZ}, rle: {json.dumps(rle(mask), separators=(",", ":"))}, estanques: {json.dumps(ponds)} }};\n'
      f'export const PAC_CALLES = {json.dumps(roads, separators=(",", ":"))};\n'
      f'export const PAC_EDIFICIOS = {json.dumps(blds, separators=(",", ":"))};\n'
      f'export const PAC_RASCACIELOS = {json.dumps(sky, separators=(",", ":"))};\n'
      f'export const PAC_GRUAS = {json.dumps(cranes, separators=(",", ":"))};\n'
      f'export const PAC_MUELLES = {json.dumps(piers, separators=(",", ":"))};\n'
      f'export const PAC_PUENTE = {json.dumps(bridge_axis, separators=(",", ":"))};\n'
      f'export const PAC_LUGARES = {json.dumps(places, ensure_ascii=False, separators=(",", ":"))};\n'
      f'export const PAC_META = {json.dumps({"osm": OSM, "fuentes": ["OpenStreetMap (ODbL 1.0)", "AWS Terrain Tiles terrarium z14"]}, ensure_ascii=False)};\n')
open(OUT, 'w', encoding='utf-8').write(js)
print('escrito', OUT, len(js) // 1024, 'KB')
