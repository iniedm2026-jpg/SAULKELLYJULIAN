# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Pintura v3: franjas rojas de capa completa PINTADAS en toda la superficie (terreno y paredes) para que se vean
# en la vista de preparacion de Bambu Studio, mas zonas locales azul/verde fuera de las franjas.
# Codificacion TriangleSelector verificada empiricamente (laminando cubos de prueba):
#   division 1 lado, especial s: r=[v_s,v_s+1,v_s+2], m=mid(r1,r2); flujo = [(m,r2,r0), (r0,r1,m)]
#   division 3 lados:             flujo = [(v0,m01,m20), (m01,v1,m12), (m12,v2,m20), (m01,m12,m20)]
import numpy as np
from colormodel import RED_BANDS, Z0, BLUE, GREEN, mask_idx, ztop, SKIN
from paint_codec import encode

HALF = 0.1        # mm: media capa (perfil de 0,2 mm). Bambu colorea la cara superior de la capa k con la pintura
                  # situada entre su plano medio y el de la capa k+1; por eso la zona pintada en rojo se desplaza +0,1 mm.
BANDS = [(a + Z0 + HALF, b + Z0 + HALF) for a, b in RED_BANDS]   # zona efectiva de pintura roja, en Z original del STL
EDGES = np.array(sorted({x for ab in BANDS for x in ab}))
import os
TAU = float(os.environ.get('PAINT_TAU', '0.2'))   # mm: extension vertical maxima de una hoja que cruza un limite de franja
SAFE = 0.095      # mm: margen hasta el plano de corte de la capa vecina (las franjas estan en multiplos de 0,2 mm; los planos a +-0,1)
EDGE_XY = 0.35    # mm: refinamiento minimo para bordes de zonas locales (mascaras a 0.5 mm)
MAXD = 30


def state_pts(P, wall):
    """estado por punto: 2 rojo (franja de capa completa, prioridad), 3 azul / 4 verde (local, piel superior, no paredes), 0 crema"""
    z = P[:, 2]
    st = np.zeros(len(P), np.uint8)
    if not wall:
        i, j = mask_idx(P[:, 0], P[:, 1])
        zt = ztop(P[:, 0], P[:, 1])
        skin = np.nan_to_num(z >= zt - SKIN, nan=True).astype(bool)
        st[BLUE[i, j] & skin] = 3
        st[GREEN[i, j] & skin] = 4
    for a, b in BANDS:
        st[(z >= a) & (z < b)] = 2
    return st


EPS = 0.02        # mm: margen de seguridad alrededor de cada plano limite. Una hoja que se acerca a menos de EPS de un
                  # limite se trata como si lo cruzara (se subdivide y queda sin pintar). Evita que el redondeo float32 del
                  # laminador haga tocar a una hoja roja el plano de corte de la capa vecina (caso detectado en c1_r10).


def crosses(zmin, zmax):
    return bool(((EDGES > zmin - EPS) & (EDGES < zmax + EPS)).any())


def samples(t):
    m01 = (t[0] + t[1]) / 2; m12 = (t[1] + t[2]) / 2; m20 = (t[2] + t[0]) / 2
    return np.array([t[0], t[1], t[2], m01, m12, m20, (t[0] + t[1] + t[2]) / 3])


def merge(node):
    ch = node[3]
    if all(c[0] == 'leaf' for c in ch) and len({c[1] for c in ch}) == 1:
        return ch[0]
    return node


def children(t, kind, s):
    """geometria de los hijos en el ORDEN DEL FLUJO serializado (verificado laminando)"""
    if kind == 1:
        r0, r1, r2 = t[s], t[(s + 1) % 3], t[(s + 2) % 3]
        m = (r1 + r2) / 2
        return [np.array([m, r2, r0]), np.array([r0, r1, m])]
    if kind == 2:
        r0, r1, r2 = t[s], t[(s + 1) % 3], t[(s + 2) % 3]
        ma = (r0 + r1) / 2; mb = (r0 + r2) / 2
        return [np.array([r1, r2, mb]), np.array([ma, r1, mb]), np.array([r0, ma, mb])]
    v0, v1, v2 = t
    m01, m12, m20 = (v0 + v1) / 2, (v1 + v2) / 2, (v2 + v0) / 2
    return [np.array([v0, m01, m20]), np.array([m01, v1, m12]), np.array([m12, v2, m20]), np.array([m01, m12, m20])]


def zcost(ch):
    c = 0.0
    for k in ch:
        lo, hi = k[:, 2].min(), k[:, 2].max()
        if crosses(lo, hi):
            c += hi - lo
    return c


def refine(t, wall, depth=0):
    zmin, zmax = t[:, 2].min(), t[:, 2].max()
    cr = crosses(zmin, zmax)
    if cr and (zmax - zmin) > TAU and depth < MAXD:
        best = None
        for kind in (2, 1):
            for s in range(3):
                ch = children(t, kind, s)
                key = (zcost(ch), len(ch))
                if best is None or key < best[0]:
                    best = (key, kind, s, ch)
        _, kind, s, ch = best
        return merge(('split', kind, s, [refine(k, wall, depth + 1) for k in ch]))
    st = state_pts(samples(t), wall)
    if not cr and (st != st[0]).any() and depth < MAXD:
        e = max(np.linalg.norm(t[0] - t[1]), np.linalg.norm(t[1] - t[2]), np.linalg.norm(t[2] - t[0]))
        if e > EDGE_XY:
            return merge(('split', 3, 0, [refine(k, wall, depth + 1) for k in children(t, 3, 0)]))
    if not cr:
        return ('leaf', int(st[6]))
    # hoja que cruza un limite de la zona efectiva (extension <= TAU): queda SIN PINTAR, que siempre es seguro:
    # en capas de franja el rango de altura la hace roja y fuera de ellas queda crema.
    return ('leaf', 0)


def count_nodes(n):
    return 1 if n[0] == 'leaf' else 1 + sum(count_nodes(c) for c in n[3])


def paint_faces(V, F):
    tri = V[F].astype(np.float64)
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nn = np.linalg.norm(nrm, axis=1) + 1e-30
    nz = nrm[:, 2] / nn
    base = nz < -0.99                      # base plana: sin pintura
    wall = np.abs(nz) < 0.05               # paredes verticales: solo franjas rojas
    out = [''] * len(F)
    nref = 0
    zmin = tri[:, :, 2].min(1); zmax = tri[:, :, 2].max(1)
    S = np.stack([tri[:, 0], tri[:, 1], tri[:, 2], (tri[:, 0] + tri[:, 1]) / 2, (tri[:, 1] + tri[:, 2]) / 2,
                  (tri[:, 2] + tri[:, 0]) / 2, tri.mean(1)], 1)
    st_all = np.zeros(S.shape[:2], np.uint8)
    for w in (False, True):
        sel = np.where(wall == w)[0]
        if len(sel):
            st_all[sel] = state_pts(S[sel].reshape(-1, 3), w).reshape(len(sel), 7)
    cross = np.zeros(len(F), bool)
    for e in EDGES:
        cross |= (zmin < e + EPS) & (zmax > e - EPS)
    uniform = (st_all == st_all[:, :1]).all(1)
    for k in range(len(F)):
        if base[k]:
            continue
        if not cross[k] and uniform[k]:
            s = int(st_all[k, 6])
            out[k] = '' if s == 0 else encode(('leaf', s))
            continue
        nref += 1
        tr = refine(tri[k], bool(wall[k]))
        out[k] = '' if tr == ('leaf', 0) else encode(tr)
    return out, nref
