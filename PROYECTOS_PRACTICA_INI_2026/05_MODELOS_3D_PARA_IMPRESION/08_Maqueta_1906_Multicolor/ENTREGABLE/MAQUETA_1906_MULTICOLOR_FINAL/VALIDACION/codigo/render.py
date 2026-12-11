# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Renderizado propio (z-buffer en numpy) de las mallas entregadas con su pintura decodificada.
# No usa imagenes generativas: cada pixel procede de un triangulo (o subtriangulo pintado) de los 3MF.
import sys, pickle, glob, os, re
import numpy as np
sys.path.insert(0, 'scripts')
from paint_codec import decode

HEX = {1: '#F2E3C6', 2: '#C6001A', 3: '#004EA8', 4: '#2E8B3E'}
RGB = {k: np.array([int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16)], float) / 255 for k, v in HEX.items()}


def leaves(V, F, paint):
    """triangulos hoja (k,3,3) y estado (k,) + indice de cara original (k,)"""
    out_t, out_s, out_f = [], [], []
    plain = [i for i, p in enumerate(paint) if not p]
    out_t.append(V[F[plain]]); out_s.append(np.zeros(len(plain), np.uint8)); out_f.append(np.array(plain))
    T, S, Fi = [], [], []

    from paint3 import children as _children   # geometria de hijos verificada (divisiones de 1, 2 y 3 lados)

    def walk(n, t, fi):
        if n[0] == 'leaf':
            T.append(t); S.append(n[1]); Fi.append(fi); return
        for c, k in zip(n[3], _children(t, n[1], n[2])):
            walk(c, k, fi)
    for i, p in enumerate(paint):
        if p:
            walk(decode(p), V[F[i]].astype(float), i)
    if T:
        out_t.append(np.array(T)); out_s.append(np.array(S, np.uint8)); out_f.append(np.array(Fi))
    return np.concatenate(out_t).astype(np.float64), np.concatenate(out_s), np.concatenate(out_f)


def raster(tri, W, H, zbuf=None, ibuf=None, base=0):
    """tri ya en coordenadas de pantalla (col, fila, profundidad: mayor = mas cerca). Rellena zbuf/ibuf."""
    if zbuf is None:
        zbuf = np.full((H, W), -np.inf); ibuf = np.full((H, W), -1, np.int64)
    P = tri[:, :, :2] - 0.5
    Z = tri[:, :, 2]
    a, b, c = P[:, 0], P[:, 1], P[:, 2]
    den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    jmin = np.clip(np.ceil(P[:, :, 0].min(1)).astype(int), 0, W - 1); jmax = np.clip(np.floor(P[:, :, 0].max(1)).astype(int), -1, W - 1)
    imin = np.clip(np.ceil(P[:, :, 1].min(1)).astype(int), 0, H - 1); imax = np.clip(np.floor(P[:, :, 1].max(1)).astype(int), -1, H - 1)
    w = jmax - jmin + 1; h = imax - imin + 1
    ok = (w > 0) & (h > 0) & (np.abs(den) > 1e-12)
    big = ok & ((w > 24) | (h > 24))
    ok &= ~big
    groups = {}
    for idx in np.where(ok)[0]:
        groups.setdefault((w[idx], h[idx]), []).append(idx)
    for (ww, hh), sel in groups.items():
        sel = np.array(sel)
        dj, di = np.meshgrid(np.arange(ww), np.arange(hh)); dj = dj.ravel(); di = di.ravel()
        J = jmin[sel][:, None] + dj[None]; I = imin[sel][:, None] + di[None]
        A, B, C, D = a[sel], b[sel], c[sel], den[sel][:, None]
        l1 = ((B[:, 1] - C[:, 1])[:, None] * (J - C[:, 0][:, None]) + (C[:, 0] - B[:, 0])[:, None] * (I - C[:, 1][:, None])) / D
        l2 = ((C[:, 1] - A[:, 1])[:, None] * (J - C[:, 0][:, None]) + (A[:, 0] - C[:, 0])[:, None] * (I - C[:, 1][:, None])) / D
        l3 = 1 - l1 - l2
        ins = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        zz = l1 * Z[sel, 0][:, None] + l2 * Z[sel, 1][:, None] + l3 * Z[sel, 2][:, None]
        ids = np.broadcast_to(sel[:, None], J.shape)
        I, J, zz, ids = I[ins], J[ins], zz[ins], ids[ins]
        if len(zz) == 0:
            continue
        flat = I * W + J
        o = np.lexsort((zz, flat)); flat, zz, ids = flat[o], zz[o], ids[o]
        last = np.r_[flat[1:] != flat[:-1], True]
        flat, zz, ids = flat[last], zz[last], ids[last]
        zb = zbuf.ravel(); ib = ibuf.ravel()
        upd = zz > zb[flat]
        zb[flat[upd]] = zz[upd]; ib[flat[upd]] = ids[upd] + base
    if big.any():   # triangulos grandes (paredes): subdividir y reintentar
        t = tri[big]
        m01 = (t[:, 0] + t[:, 1]) / 2; m12 = (t[:, 1] + t[:, 2]) / 2; m20 = (t[:, 2] + t[:, 0]) / 2
        sub = np.concatenate([np.stack([t[:, 0], m01, m20], 1), np.stack([m01, t[:, 1], m12], 1),
                              np.stack([m12, t[:, 2], m20], 1), np.stack([m01, m12, m20], 1)])
        bid = np.tile(np.where(big)[0], 4)
        # registrar ids originales
        zb2 = np.full((H, W), -np.inf); ib2 = np.full((H, W), -1, np.int64)
        raster(sub, W, H, zb2, ib2, 0)
        m = (zb2 > zbuf) & (ib2 >= 0)
        zbuf[m] = zb2[m]; ibuf[m] = bid[ib2[m]] + base
    return zbuf, ibuf


def shade(tri_world, state, ibuf, light=np.array([-0.4, 0.5, 0.75]), amb=0.45, zworld=None):
    n = np.cross(tri_world[:, 1] - tri_world[:, 0], tri_world[:, 2] - tri_world[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-30
    L = light / np.linalg.norm(light)
    lam = np.clip(n @ L, 0, 1)
    pal = np.zeros((5, 3)); [pal.__setitem__(k, RGB[k]) for k in RGB]
    img = np.ones(ibuf.shape + (3,))
    m = ibuf >= 0
    ids = ibuf[m]
    s = state[ids].astype(int).copy()
    s[s == 0] = 1
    if zworld is not None:   # v3: lo que se imprime: capa de franja completa en rojo (prioridad sobre zonas locales)
        from colormodel import RED_BANDS, Z0
        hz = zworld[m] - Z0
        inb = np.zeros(len(hz), bool)
        for a, b in RED_BANDS: inb |= (hz >= a) & (hz < b)
        s[inb] = 2
    img[m] = pal[s] * (amb + (1 - amb) * lam[ids])[:, None]
    return img
