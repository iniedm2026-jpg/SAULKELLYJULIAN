# -*- coding: utf-8 -*-
"""
stl_2_unir_y_exportar.py - Paso 2 de la exportación para impresión 3D (Python 3 + numpy + manifold3d).

Une todas las piezas cerradas del paso 1 en un único sólido con booleanas exactas (biblioteca Manifold),
rellena las cavidades internas (en resina, una cavidad cerrada atrapa líquido y puede reventar la pieza),
comprueba que no queden piezas sueltas, escala a milímetros y escribe dos STL binarios:
  - <nombre>_casco_completo.stl : barco completo, con obra viva, skeg y propulsores;
  - <nombre>_linea_flotacion.stl: cortado en la flotación de diseño (z = 0), base plana para maqueta.
Después relee cada STL y verifica que es una malla cerrada y orientada (cada arista en exactamente dos
triángulos, en sentidos opuestos), de un solo cuerpo y sin cavidades.

Uso:  py -3 Scripts/stl_2_unir_y_exportar.py <islas.npz> <carpeta_salida> [nombre_base] [--obj]
      --obj : escribe además cada malla en .obj (mismas coordenadas en mm, vértices compartidos)
"""
import sys, os, json, time, struct
import numpy as np
from manifold3d import Manifold, Mesh, OpType

_ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
CON_OBJ = '--obj' in sys.argv[1:]
NPZ = _ARGS[0]
OUTD = _ARGS[1]
BASE = _ARGS[2] if len(_ARGS) > 2 else None
t0 = time.time()
LOG = []


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


d = np.load(NPZ)
names, nv, nf, V, F = d['names'], d['nv'], d['nf'], d['V'], d['F']
ESC = float(d['escala'])
SIMPLE = bool(d['simplificado']) if 'simplificado' in d.files else False
BASE = BASE or 'Cerro_Pando_1-%d%s' % (round(ESC), '_simplificado' if SIMPLE else '')
log('Piezas:', len(names), '| escala 1:%d' % ESC)


def to_manifold(v, f):
    return Manifold(Mesh(vert_properties=np.ascontiguousarray(v, dtype=np.float32),
                         tri_verts=np.ascontiguousarray(f, dtype=np.uint32)))


GRUPO = d['grupo'] if 'grupo' in d.files else np.zeros(len(names), dtype=int)
OPS = d['op'] if 'op' in d.files else np.array(['+'] * len(names))
# desplazamiento aleatorio de cada pieza (1.5 micras en la pieza impresa): evita que dos piezas queden
# exactamente alineadas (p. ej. el eje de un candelero sobre el eje del pasamanos), configuración degenerada
# que la unión resuelve con "pellizcos" (vértices coincidentes) que en STL son aristas no-variedad
JIT = 0.0015 * ESC / 1000.0
rng = np.random.default_rng(2013)
groups, bad = {}, []
ov = of = 0
for i, nm in enumerate(names):
    v = V[ov:ov + nv[i]]
    f = F[of:of + nf[i]]
    ov += nv[i]
    of += nf[i]
    dj = rng.normal(size=3)
    m = to_manifold(v + dj / np.linalg.norm(dj) * JIT, f)
    st = m.status()
    if st.name != 'NoError' or m.is_empty():
        bad.append((str(nm), st.name, [round(float(x), 2) for x in v.mean(0)]))
        continue
    groups.setdefault(int(GRUPO[i]), {'+': [], '-': []})[str(OPS[i])].append(m)
parts = list(groups.get(0, {'+': []})['+'])
for g, dd in sorted(groups.items()):
    if g == 0:
        continue
    A = Manifold.batch_boolean(dd['+'], OpType.Add)
    if dd['-']:
        A = A - Manifold.batch_boolean(dd['-'], OpType.Add)      # cortes propios del grupo (boca de escapes)
    parts.append(A)
log('Piezas válidas para Manifold: %d; rechazadas: %d; grupos con corte: %d'
    % (sum(len(x['+']) + len(x['-']) for x in groups.values()), len(bad), len(groups) - (1 if 0 in groups else 0)))
for b in bad[:30]:
    log('  rechazada:', b)

TOL = 0.001 * ESC / 1000.0          # 1 micra en la pieza impresa (muy por debajo de la resolución de 25 micras)
log('Unión booleana...')
U = Manifold.batch_boolean(parts, OpType.Add).simplify(TOL)
log('  unión: %d triángulos, volumen %.2f m3, %.1f s' % (U.num_tri(), U.volume(), time.time() - t0))


def components(man):
    """Componentes conexas de la malla (por vértices compartidos) con su volumen con signo."""
    mesh = man.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float64)
    t = np.asarray(mesh.tri_verts).astype(np.int64)
    # unir vértices coincidentes (Manifold puede duplicar vértices en costuras de propiedades)
    key = np.round(v / 1e-6).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    t2 = inv.reshape(-1)[t]
    parent = np.arange(inv.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in t2:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    roots = np.array([find(x) for x in t2[:, 0]])
    out = []
    for r in np.unique(roots):
        sel = t[roots == r]
        p0, p1, p2 = v[sel[:, 0]], v[sel[:, 1]], v[sel[:, 2]]
        vol = float(np.einsum('ij,ij->i', p0, np.cross(p1, p2)).sum() / 6.0)
        out.append({'tris': sel, 'vol': vol, 'min': v[np.unique(sel)].min(0), 'max': v[np.unique(sel)].max(0)})
    return out, v


# rellenar cavidades: cada componente de volumen negativo es una cavidad; se convierte en sólido y se une
def submesh(vv, tri):
    idx = np.unique(tri)
    remap = np.full(idx.max() + 1, -1)
    remap[idx] = np.arange(len(idx))
    return to_manifold(vv[idx], remap[tri])


MIN_VOL = 1e-5 * (ESC / 200.0) ** 3   # ~0.001 mm3 impresos: astillas sin significado físico
for it in range(4):
    comps, vv = components(U)
    voids = [c for c in comps if c['vol'] < 0]
    tiny = [c for c in comps if 0 <= c['vol'] < MIN_VOL]
    if not voids and not tiny:
        break
    keep = [c for c in comps if c['vol'] >= MIN_VOL]
    log('  pasada %d: cavidades %d (%.3f m3) se rellenan; astillas %d se eliminan'
        % (it + 1, len(voids), -sum(c['vol'] for c in voids), len(tiny)))
    base = Manifold.batch_boolean([submesh(vv, c['tris']) for c in keep], OpType.Add)
    fills = []
    for c in voids:
        if -c['vol'] < 1e-9:
            continue
        m = submesh(vv, c['tris'][:, ::-1])
        if m.status().name == 'NoError' and not m.is_empty():
            fills.append(m)
    U = Manifold.batch_boolean([base] + fills, OpType.Add).simplify(TOL)

def closest_on_tris(p, A, B, C):
    """Punto más próximo a p sobre cada triángulo (A, B, C) (Ericson, vectorizado)."""
    ab, ac = B - A, C - A
    ap, bp, cp = p - A, p - B, p - C
    d1, d2 = np.einsum('ij,ij->i', ab, ap), np.einsum('ij,ij->i', ac, ap)
    d3, d4 = np.einsum('ij,ij->i', ab, bp), np.einsum('ij,ij->i', ac, bp)
    d5, d6 = np.einsum('ij,ij->i', ab, cp), np.einsum('ij,ij->i', ac, cp)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    nz = lambda x: np.where(np.abs(x) < 1e-30, 1e-30, x)
    den = nz(va + vb + vc)
    res = A + ab * (vb / den)[:, None] + ac * (vc / den)[:, None]
    m = (va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0)
    res[m] = (B + (C - B) * ((d4 - d3) / nz((d4 - d3) + (d5 - d6)))[:, None])[m]
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    res[m] = (A + ac * (d2 / nz(d2 - d6))[:, None])[m]
    m = (d6 >= 0) & (d5 <= d6)
    res[m] = C[m]
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    res[m] = (A + ab * (d1 / nz(d1 - d3))[:, None])[m]
    m = (d3 >= 0) & (d4 <= d3)
    res[m] = B[m]
    m = (d1 <= 0) & (d2 <= 0)
    res[m] = A[m]
    return res


def connector(p, q, r):
    """Soporte cilíndrico (envolvente convexa de dos esferas) de p a q, que entra 3 cm en cada pieza."""
    d = q - p
    L = np.linalg.norm(d)
    u = d / max(L, 1e-9)
    a, b = p - u * 0.03, q + u * 0.03
    k = np.arange(26) + 0.5
    ph = np.arccos(1 - 2 * k / 26)
    th = np.pi * (1 + 5 ** 0.5) * k
    dirs = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    return Manifold.hull_points(np.vstack([a + dirs * r, b + dirs * r]))


# piezas sueltas (en el modelo de render quedaban a pocos centímetros de su apoyo, invisibles en imagen):
#  - holgura vertical de hasta 5 cm (p. ej. antena de radar sobre su pedestal): se baja lo justo;
#  - si no: soportes de 0.45 mm de diámetro desde los puntos más próximos (hasta 25 cm), como abrazaderas.
comps, vv = components(U)
comps.sort(key=lambda c: -c['vol'])
asentadas = []
R_CON = 0.45 / 2 * ESC / 1000.0
if len(comps) > 1 and comps[0]['vol'] > 0:
    body = submesh(vv, comps[0]['tris'])
    bt = comps[0]['tris']
    BA, BB, BC = vv[bt[:, 0]], vv[bt[:, 1]], vv[bt[:, 2]]
    bmin, bmax = np.minimum(np.minimum(BA, BB), BC), np.maximum(np.maximum(BA, BB), BC)
    extra = []
    for c in comps[1:]:
        if c['vol'] <= 0:
            continue
        fl = submesh(vv, c['tris'])
        mv = None
        for dz in np.arange(0.005, 0.055, 0.005):
            if fl.translate((0, 0, -dz)).min_gap(body, 0.02) < 1e-6:
                mv = np.array((0.0, 0.0, -(dz + 0.01)))          # 1 cm de solape para una unión franca
                break
        info = {'min': [round(float(x), 2) for x in c['min']], 'max': [round(float(x), 2) for x in c['max']]}
        if mv is not None:
            extra.append(fl.translate(tuple(mv)))
            info['bajada_m'] = round(float(-mv[2]), 3)
            log('  pieza suelta bajada %.3f m: %s - %s' % (-mv[2], np.round(c['min'], 2), np.round(c['max'], 2)))
        else:
            sel = ((bmax >= c['min'] - 0.3) & (bmin <= c['max'] + 0.3)).all(1)
            fv = vv[np.unique(c['tris'])]
            if sel.any():
                A, B, C = BA[sel], BB[sel], BC[sel]
                dist, near = [], []
                for p in fv:
                    q = closest_on_tris(p, A, B, C)
                    dd = np.linalg.norm(q - p, axis=1)
                    j = int(dd.argmin())
                    dist.append(dd[j])
                    near.append(q[j])
                dist = np.array(dist)
                order = np.argsort(dist)
                picks = []
                if dist[order[0]] < 0.25:
                    for i in order:
                        if dist[i] > dist[order[0]] + 0.06:
                            break
                        if all(np.linalg.norm(fv[i] - fv[k]) > 1.2 for k in picks):
                            picks.append(i)
                        if len(picks) >= 6:
                            break
                for i in picks:
                    extra.append(connector(fv[i], near[i], R_CON))
                info['soportes'] = len(picks)
                info['holgura_m'] = round(float(dist[order[0]]), 3)
                if picks:
                    extra.append(fl)
                    log('  pieza suelta con %d soportes (holgura %.3f m): %s - %s'
                        % (len(picks), dist[order[0]], np.round(c['min'], 2), np.round(c['max'], 2)))
            else:
                picks = []
            if not picks:
                # sin apoyo cercano (p. ej. colgaba de una barandilla quitada): una pieza suelta no se puede
                # imprimir (caería a la cubeta), así que se descarta
                info['descartada'] = True
                log('  pieza suelta sin apoyo cercano, descartada: %s - %s (%.4f m3)'
                    % (np.round(c['min'], 2), np.round(c['max'], 2), c['vol']))
        asentadas.append(info)
    U = Manifold.batch_boolean([body] + extra, OpType.Add).simplify(TOL)

comps, vv = components(U)
comps.sort(key=lambda c: -c['vol'])
log('Cuerpos finales: %d (cavidades %d)' % (len([c for c in comps if c['vol'] > 0]), len([c for c in comps if c['vol'] < 0])))
sueltas = []
for c in comps[1:]:
    sueltas.append({'volumen_m3': round(c['vol'], 6), 'min': [round(float(x), 2) for x in c['min']],
                    'max': [round(float(x), 2) for x in c['max']]})
for s in sueltas[:40]:
    log('  pieza suelta o cavidad:', s)


def write_stl(path, man, title):
    mesh = man.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float32)
    t = np.asarray(mesh.tri_verts).astype(np.int64)
    p0, p1, p2 = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(p1 - p0, p2 - p0)
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    n = n / np.where(ln > 0, ln, 1)
    rec = np.zeros(len(t), dtype=[('n', '<f4', 3), ('a', '<f4', 3), ('b', '<f4', 3), ('c', '<f4', 3), ('x', '<u2')])
    rec['n'], rec['a'], rec['b'], rec['c'] = n, p0, p1, p2
    with open(path, 'wb') as fh:
        fh.write(title.encode('ascii', 'replace')[:80].ljust(80, b' '))
        fh.write(struct.pack('<I', len(t)))
        fh.write(rec.tobytes())


def read_stl(path):
    with open(path, 'rb') as fh:
        fh.read(80)
        n = struct.unpack('<I', fh.read(4))[0]
        rec = np.frombuffer(fh.read(), dtype=[('n', '<f4', 3), ('a', '<f4', 3), ('b', '<f4', 3), ('c', '<f4', 3),
                                              ('x', '<u2')], count=n)
    return np.stack([rec['a'], rec['b'], rec['c']], axis=1)       # (n, 3, 3)


def write_obj(path, man, title):
    mesh = man.to_mesh()
    # mismos valores float32 que el STL, escritos con 9 cifras (ida y vuelta exacta): con menos cifras dos
    # vértices muy próximos pueden coincidir y dejar triángulos degenerados
    v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float32).astype(np.float64)
    # convención OBJ (Blender, Maya, 3ds Max): +Y arriba, proa hacia +X -> (x, z, -y); es un giro, no espeja
    v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], axis=1)
    t = np.asarray(mesh.tri_verts).astype(np.int64) + 1
    with open(path, 'w', encoding='ascii', newline='\n') as fh:
        fh.write('# %s\n# unidades: mm | eje vertical +Y | %d vertices, %d triangulos\n' % (title, len(v), len(t)))
        fh.write('o %s\n' % os.path.splitext(os.path.basename(path))[0])
        fh.write(''.join('v %.9g %.9g %.9g\n' % tuple(p) for p in v))
        fh.write(''.join('f %d %d %d\n' % tuple(f) for f in t))


def read_obj(path):
    vs, fs = [], []
    with open(path, encoding='ascii') as fh:
        for ln in fh:
            if ln.startswith('v '):
                vs.append(ln.split()[1:4])
            elif ln.startswith('f '):
                fs.append([int(x.split('/')[0]) - 1 for x in ln.split()[1:4]])
    return np.array(vs, dtype=np.float64), np.array(fs, dtype=np.int64)


def verify(path):
    if path.lower().endswith('.obj'):
        vs, t = read_obj(path)
        # vértices con coordenadas de texto idénticas cuentan como el mismo (así los fusionan los laminadores)
        uniq, inv = np.unique(vs, axis=0, return_inverse=True)
        t = np.asarray(inv).reshape(-1)[t]
    else:
        tri = read_stl(path)
        pts = tri.reshape(-1, 3)
        # vértices iguales = coordenadas float32 idénticas (como hacen los laminadores)
        uniq, inv = np.unique(pts.view(np.dtype((np.void, 12))).reshape(-1), return_inverse=True)
        uniq = uniq.view(np.float32).reshape(-1, 3).astype(np.float64)
        t = inv.reshape(-1, 3)
    degen = int(((t[:, 0] == t[:, 1]) | (t[:, 1] == t[:, 2]) | (t[:, 0] == t[:, 2])).sum())
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    und = np.sort(e, axis=1)
    _, cnt = np.unique(und, axis=0, return_counts=True)
    dir_, dcnt = np.unique(e, axis=0, return_counts=True)
    v = uniq
    p0, p1, p2 = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    vol = float(np.einsum('ij,ij->i', p0, np.cross(p1, p2)).sum() / 6.0)
    m = to_manifold(v, t)
    comps, _ = components(m) if m.status().name == 'NoError' else ([], None)
    return {'triangulos': int(len(t)), 'aristas_con_2_caras': bool((cnt == 2).all()),
            'aristas_orientadas': bool((dcnt == 1).all()), 'triangulos_degenerados': degen,
            'manifold_ok': m.status().name, 'cuerpos': len([c for c in comps if c['vol'] > 0]),
            'cavidades': len([c for c in comps if c['vol'] < 0]), 'volumen_ml': round(vol / 1000.0, 1),
            'medidas_mm': [round(float(x), 2) for x in (v.max(0) - v.min(0))],
            'tamano_MB': round(os.path.getsize(path) / 2 ** 20, 1)}


# escala a mm, centrado en XY, base en z = 0
k = 1000.0 / ESC
os.makedirs(OUTD, exist_ok=True)
res = {}
for tag, man in (('casco_completo', U), ('linea_flotacion', U.trim_by_plane((0.0, 0.0, 1.0), 0.0))):
    lo, hi = man.bounding_box()[:3], man.bounding_box()[3:]
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    mm = man.translate((-cx, -cy, -lo[2])).scale((k, k, k)).simplify(0.001)
    # vértices distintos que coincidirían en float32 harían triángulos degenerados: comprobar
    mv = np.asarray(mm.to_mesh().vert_properties)[:, :3].astype(np.float32)
    dup = len(mv) - len(np.unique(mv.view(np.dtype((np.void, 12))).reshape(-1)))
    if dup:
        log('  aviso: %d vértices coinciden en float32; se simplifica a 2 micras' % dup)
        mm = mm.simplify(0.002)
    path = os.path.join(OUTD, '%s_%s.stl' % (BASE, tag))
    write_stl(path, mm, 'CERRO PANDO 1:%d %s - mm' % (ESC, tag))
    res[tag] = verify(path)
    res[tag]['archivo'] = os.path.basename(path)
    res[tag]['z_original_m'] = [round(lo[2], 3), round(hi[2], 3)]
    log(tag, json.dumps(res[tag], ensure_ascii=False))
    if CON_OBJ:
        po = os.path.splitext(path)[0] + '.obj'
        write_obj(po, mm, 'CERRO PANDO 1:%d %s' % (ESC, tag))
        res[tag + '_obj'] = verify(po)
        res[tag + '_obj']['archivo'] = os.path.basename(po)
        log(tag + ' (obj)', json.dumps(res[tag + '_obj'], ensure_ascii=False))

json.dump({'escala': ESC, 'piezas': int(len(names)), 'rechazadas': bad, 'piezas_asentadas': asentadas,
           'piezas_sueltas': sueltas,
           'resultados': res, 'segundos': round(time.time() - t0, 1)},
          open(os.path.join(OUTD, BASE + '_verificacion.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
log('Listo en %.1f s' % (time.time() - t0))
