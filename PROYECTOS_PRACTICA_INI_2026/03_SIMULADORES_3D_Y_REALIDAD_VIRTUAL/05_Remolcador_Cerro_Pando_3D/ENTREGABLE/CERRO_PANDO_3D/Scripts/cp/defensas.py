# -*- coding: utf-8 -*-
"""
defensas.py - Sistema de defensas de caucho negro del CERRO PANDO.

  * Hilera superior e inferior (D 0.45 m) que rodean todo el casco siguiendo el arrufo medido en el plano.
  * Tercera hilera corta en la nariz de proa (plano: tres hileras en el extremo de proa).
  * Paquete de popa: dos rollos gruesos (D 0.76 y 0.84 m) sobre la amurada de popa y una hilera
    intermedia, que avanzan por los costados hasta la zona de los chigres (plano y fotos 01/gemelo).
  * Cinchas de sujeción oscuras a intervalos.
Incluye la calibración de extremos y manga (eslora 28.90 / manga 13.50 m sobre defensas).
"""
import math
from mathutils import Vector
from . import params as P
from .geo import MB, interp, resample

OVERLAP = 0.04       # penetración de la defensa en el casco (apoyo)


def _smooth(pts, passes=3, closed=False):
    pts = [Vector(p) for p in pts]
    n = len(pts)
    for _ in range(passes):
        new = []
        for i in range(n):
            if not closed and (i == 0 or i == n - 1):
                new.append(pts[i])
                continue
            a, b, c = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
            new.append(a * 0.25 + b * 0.5 + c * 0.25)
        pts = new
    return pts


def z_sup(x):
    return interp(P.DEF_X, P.DEF_SUP_Z, x)


def z_inf(x):
    return interp(P.DEF_X, P.DEF_INF_Z, x)


def paths(cas):
    """Devuelve lista de (nombre, puntos, radio, cerrado)."""
    out = []
    r = P.R_DEF_LAT
    for nombre, zf in (('Defensa_Hilera_Superior', z_sup), ('Defensa_Hilera_Inferior', z_inf)):
        pts = cas.outline_loop(zf, closed=True, offset=r - OVERLAP)
        pts = _smooth(resample(pts + [pts[0]], 0.12)[:-1], 4, closed=True)
        out.append((nombre, pts, r, True))
    d3 = P.DEF_PROA_3
    pts = cas.outline_loop(lambda x: d3['z'], x_lo=d3['x_ini'], closed=False, offset=d3['r'] - OVERLAP)
    pts = _smooth(resample(pts, 0.10), 3)
    out.append(('Defensa_Proa_Hilera_3', pts, d3['r'], False))
    for d in P.DEF_POPA:
        def zf(x, d=d):
            t = max(0.0, min(1.0, (x - cas.xp) / (d['x_fin'] - cas.xp)))
            return d['z_popa'] + (d['z_fin'] - d['z_popa']) * t
        pts = cas.outline_loop(zf, x_hi=d['x_fin'], closed=False, offset=d['r'] - OVERLAP * 2)
        # en los costados el rollo se retranquea para quedar enrasado con la línea de defensas laterales
        # (sólo sobresale en la popa, donde forma el paquete)
        kmax = 2 * d['r'] - OVERLAP - 2 * P.R_DEF_LAT + 0.01
        sh = []
        for p in pts:
            w = max(0.0, min(1.0, (p.x - (cas.xp + 1.6)) / 1.8))
            w = w * w * (3 - 2 * w)
            nx, ny = cas.normal2d(min(max(p.x, cas.xp + 1e-3), cas.xf - 1e-3), 1 if p.y >= 0 else -1)
            sh.append(Vector((p.x - nx * kmax * w, p.y - ny * kmax * w, p.z)))
        pts = _smooth(resample(sh, 0.12), 4)
        out.append((d['nombre'], pts, d['r'], False))
    return out


def extents(cas):
    xmin, xmax, ymax = 1e9, -1e9, 0.0
    for nombre, pts, r, closed in paths(cas):
        for p in pts:
            xmin = min(xmin, p.x - r - 0.006)
            xmax = max(xmax, p.x + r + 0.006)
            ymax = max(ymax, abs(p.y) + r + 0.006)
    return xmin, xmax, ymax


def calibrar(Casco):
    """Ajusta X_POPA, X_PROA y B_MAX para que la envolvente sobre defensas mida 28.90 x 13.50 m."""
    xp, xf, b0 = P.X_POPA, P.X_PROA, P.B_MAX
    log = []
    for it in range(4):
        cas = Casco(xp, xf, b0)
        xmin, xmax, ymax = extents(cas)
        log.append((it, xp, xf, b0, xmin, xmax, ymax))
        dxp = -P.ESLORA / 2 - xmin
        dxf = P.ESLORA / 2 - xmax
        dy = P.MANGA / 2 - ymax
        if abs(dxp) < 0.002 and abs(dxf) < 0.002 and abs(dy) < 0.002:
            break
        xp += dxp
        xf += dxf
        b0 += dy
    return Casco(xp, xf, b0), log


def build(cas, M, coll):
    objs = []
    for nombre, pts, r, closed in paths(cas):
        mb = MB()
        segs = 20 if r > 0.3 else 16
        mb.tube(pts, r, 0, segs=segs, closed=closed, caps='round', up=(0, 0, 1), uv=True, uv_len=1.0)
        # cinchas de sujeción cada ~1.6 m (anillos oscuros ligeramente mayores)
        acc = 0.0
        step = 1.6
        for i in range(1, len(pts)):
            acc += (pts[i] - pts[i - 1]).length
            if acc >= step and (closed or 2 < i < len(pts) - 3):
                acc = 0.0
                t = (pts[min(i + 1, len(pts) - 1)] - pts[i - 1]).normalized()
                mb.cyl(pts[i] - t * 0.04, pts[i] + t * 0.04, r + 0.006, 1, segs=segs, caps=False)
        ob = mb.to_object(nombre, [M['defensa'], M['negro']], coll, smooth=70)
        objs.append(ob)
    return objs
