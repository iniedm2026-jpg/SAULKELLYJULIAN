"""Convierte el 3MF de Bambu Studio en el paquete jugable de PUZZLEVERSE (web).

Uso:  py -I build_puzzle.py <archivo.3mf> <carpeta_salida>

Salida:
  pv-1.txt, pv-2.txt ...     paquete binario (base64, en fragmentos)
  inventario.json            inventario de piezas
  solucion_ensamblaje.json   posiciones finales y correcciones aplicadas
"""
import base64, json, os, re, struct, sys, zipfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load3mf import parse_mesh
from paint import face_weights

SRC, OUT = sys.argv[1], sys.argv[2]
CHUNK = 6_000_000  # caracteres base64 por fragmento


def mat4(s):
    a = np.array(s.split(), dtype=np.float64).reshape(4, 3)
    M = np.eye(4); M[:3, :3] = a[:3].T; M[:3, 3] = a[3]
    return M


def classify(W):
    """0 terreno, 1 curvas de nivel (rojo), 2 agua."""
    land = W[:, 0] + W[:, 1]
    cls = np.where(W[:, 3] > land, 2, 0)
    cls[W[:, 2] >= 0.25] = 1
    return cls


# ---------- 1. lectura ----------
z = zipfile.ZipFile(SRC)
main = z.read('3D/3dmodel.model').decode()
settings = z.read('Metadata/model_settings.config').decode()
names = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"', settings))
comps = {m.group(1): (m.group(2).lstrip('/'), m.group(3)) for m in re.finditer(
    r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)" objectid="\d+"[^>]*transform="([^"]+)"', main)}
pieces = {}
for oid, tr in re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', main):
    path, ctr = comps[oid]
    raw = z.read(path)
    v, t = parse_mesh(raw)
    M = mat4(tr) @ mat4(ctr)
    if not np.allclose(M[:3, :3], np.eye(3)):
        raise SystemExit(f'{names[oid]}: rotación en la placa; requiere el Editor de Ensamblaje')
    v = v + M[:3, 3]
    pieces[names[oid]] = {'v': v, 't': t, 'cls': classify(face_weights(raw))}


# ---------- 2. ensamblaje: verificar uniones y corregir piezas desplazadas ----------
def nn(a, b):
    idx = np.empty(len(a), int); dist = np.empty(len(a))
    for i in range(0, len(a), 2000):
        d = ((a[i:i + 2000, None, :] - b[None, :, :]) ** 2).sum(-1)
        idx[i:i + 2000] = d.argmin(1); dist[i:i + 2000] = np.sqrt(d.min(1))
    return b[idx] - a, dist


def border(a, b):
    lo = np.maximum(a.min(0), b.min(0)) - 2; hi = np.minimum(a.max(0), b.max(0)) + 2
    return a[np.all((a >= lo) & (a <= hi), 1)], b[np.all((b >= lo) & (b <= hi), 1)]


def cr(n):
    c, r = map(int, re.findall(r'\d+', n)); return c, r


def neighbors(n):
    c, r = cr(n)
    return [m for m in (f'piece_c{c-1}_r{r}', f'piece_c{c+1}_r{r}', f'piece_c{c}_r{r-1}', f'piece_c{c}_r{r+1}') if m in pieces]


def joint_ok(a, b):
    sa, sb = border(pieces[a]['v'], pieces[b]['v'])
    _, d = nn(sa, sb); c = d[d < 3]
    return len(c) > 0 and (c < 0.05).mean() > 0.4


def solve_shift(n, fixed):
    shift = np.zeros(3)
    for it in range(8):
        vecs = []
        for m in fixed:
            sa, sb = border(pieces[n]['v'] + shift, pieces[m]['v'])
            vv, d = nn(sa, sb); vecs.append(vv[d < 1.5])
        vv = np.concatenate(vecs); med = np.median(vv, 0)
        step = med if it == 0 else np.median(vv[np.linalg.norm(vv - med, axis=1) < 0.3], 0)
        shift += step
        if np.linalg.norm(step) < 1e-4:
            break
    return shift


pairs = sorted({tuple(sorted((n, m))) for n in pieces for m in neighbors(n)})
bad = [p for p in pairs if not joint_ok(*p)]
print('uniones', len(pairs), 'sin coincidencia exacta', len(bad))
corrections = {}
for _ in range(len(pieces)):
    if not bad:
        break
    cnt = {}
    for a, b in bad:
        cnt[a] = cnt.get(a, 0) + 1; cnt[b] = cnt.get(b, 0) + 1
    # la pieza con más uniones malas está desplazada: se registra contra sus vecinos no sospechosos
    n = max(cnt, key=lambda k: cnt[k])
    fixed = [m for m in neighbors(n) if cnt.get(m, 0) < 2]
    if cnt[n] < 2 or not fixed:
        break
    s = solve_shift(n, fixed)
    pieces[n]['v'] = pieces[n]['v'] + s
    corrections[n] = corrections.get(n, np.zeros(3)) + s
    bad = [p for p in pairs if not joint_ok(*p)]
print('correcciones (mm):', {k: np.round(v, 4).tolist() for k, v in corrections.items()})
print('uniones sin coincidencia tras corregir:', bad)
if bad:
    raise SystemExit('Ensamblaje no verificable automáticamente: usar el Editor de Ensamblaje')

# ---------- 3. marco del juego: Y arriba, metros, centrado ----------
allv = np.concatenate([p['v'] for p in pieces.values()])
lo, hi = allv.min(0), allv.max(0)
ctr = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])


def to_game(v):
    v = (v - ctr) / 1000.0
    return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)


def outline(v, t):
    """Aristas del contorno de la cara inferior (perfil exacto de encaje)."""
    bottom = np.all(v[t][:, :, 1] < 1e-6, axis=1)
    tb = t[bottom]
    e = np.sort(np.concatenate([tb[:, [0, 1]], tb[:, [1, 2]], tb[:, [2, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True)
    return u[c == 1]


blob = bytearray(); meta = []; inventory = []; solution = []


def put(arr):
    while len(blob) % 4: blob.append(0)
    off = len(blob); blob.extend(arr.tobytes()); return off


order = sorted(pieces, key=lambda n: (cr(n)[1], cr(n)[0]))
for n in order:
    p = pieces[n]
    g = to_game(p['v'])
    gmin, gmax = g.min(0), g.max(0)
    center = np.array([(gmin[0] + gmax[0]) / 2, 0.0, (gmin[2] + gmax[2]) / 2])
    local = g - center
    qmin = local.min(0); ext = local.max(0) - qmin
    qs = float(ext.max() / 65535.0)
    q = np.round((local - qmin) / qs).astype(np.uint16)
    err = np.abs(q * qs + qmin - local).max() * 1000
    idx = []
    for k in range(3):
        sel = p['t'][p['cls'] == k].astype(np.uint16).ravel()
        idx.append([put(sel) if len(sel) else 0, int(len(sel))])
    ol = outline(local, p['t'])
    olq = q[ol.ravel()][:, [0, 2]].astype(np.uint16)
    c, r = cr(n)
    dims = (p['v'].max(0) - p['v'].min(0))
    vol = np.einsum('ij,ij->i', p['v'][p['t'][:, 0]], np.cross(p['v'][p['t'][:, 1]], p['v'][p['t'][:, 2]])).sum() / 6
    meta.append({'id': n, 'c': c, 'r': r, 'target': center.round(6).tolist(),
                 'qmin': qmin.tolist(), 'qs': qs, 'nv': int(len(q)), 'pos': put(q), 'idx': idx,
                 'ol': [put(olq), int(olq.size)], 'tris': int(len(p['t'])),
                 'dims_mm': dims.round(1).tolist(), 'vol_cm3': round(float(vol) / 1000, 1)})
    inventory.append({'id': n, 'nombre': f'Columna {c} · Fila {r}', 'columna': c, 'fila': r,
                      'dimensiones_mm': {'x': round(float(dims[0]), 1), 'y': round(float(dims[1]), 1), 'z': round(float(dims[2]), 1)},
                      'volumen_cm3': round(float(vol) / 1000, 1), 'triangulos': int(len(p['t'])), 'vertices': int(len(q)),
                      'triangulos_por_color': {'terreno': idx[0][1] // 3, 'curvas': idx[1][1] // 3, 'agua': idx[2][1] // 3},
                      'error_cuantizacion_mm': round(float(err), 4),
                      'vecinos': neighbors(n)})
    solution.append({'id': n, 'posicion_m': center.round(6).tolist(), 'rotacion_y_grados': 0,
                     'correccion_mm': np.round(corrections.get(n, np.zeros(3)), 4).tolist()})

dims_all = (hi - lo)
header = {'name': 'Maqueta 1930', 'source': os.path.basename(SRC), 'units': 'm',
          'size_mm': dims_all.round(1).tolist(), 'pieces': meta,
          'colors': ['#EED39D', '#E10000', '#0086D6']}
hj = json.dumps(header, separators=(',', ':')).encode()
hj += b' ' * (-(len(hj) + 4) % 4)
payload = struct.pack('<I', len(hj)) + hj + bytes(blob)
gz = payload  # sin gzip: apenas reduce (~9 %) y exigiría DecompressionStream en Safari
b64 = base64.b64encode(gz).decode()
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if re.fullmatch(r'pv-\d+\.txt', f):
        os.remove(os.path.join(OUT, f))
chunks = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)]
for i, ch in enumerate(chunks):
    open(os.path.join(OUT, f'pv-{i + 1}.txt'), 'w').write(ch)
json.dump({'modelo': 'Maqueta 1930', 'archivo_origen': os.path.basename(SRC), 'piezas': inventory},
          open(os.path.join(OUT, 'inventario.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'uniones_verificadas': len(pairs), 'tolerancia_mm': 0.05, 'piezas': solution},
          open(os.path.join(OUT, 'solucion_ensamblaje.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('payload MB', round(len(payload) / 1e6, 2),
      'base64 fragmentos', len(chunks), 'tamaño total', round(len(b64) / 1e6, 2), 'MB')
print('error máx cuantización mm', max(i['error_cuantizacion_mm'] for i in inventory))
print('segmentos de contorno por pieza', [m['ol'][1] // 4 for m in meta][:5], '...')
