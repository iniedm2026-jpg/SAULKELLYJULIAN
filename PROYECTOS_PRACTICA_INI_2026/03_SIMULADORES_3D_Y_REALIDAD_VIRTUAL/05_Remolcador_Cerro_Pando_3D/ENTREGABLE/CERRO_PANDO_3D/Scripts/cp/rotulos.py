# -*- coding: utf-8 -*-
"""
rotulos.py - Rotulación convertida a malla, ajustada a la superficie (sin calcomanías proyectadas):
  * "CERRO PANDO" en las amuradas de proa (ambas bandas, lectura correcta en cada una).
  * Emblema ACP (estrella trazada de la referencia) + "CANAL DE PANAMÁ" en las amuradas a media eslora;
    la estrella precede al texto en el sentido de lectura de cada banda (como en las fotos).
  * Emblema y "CANAL DE PANAMÁ" pequeños en la caseta.
  * "PD" en las caras exteriores de los guardacalores.
  * Placas marrones "CERRO PANDO" en la barandilla del techo del puente (babor y estribor).
  * Marcas de calado (proa y popa), marcas "SKEG" y símbolo de propulsor, visibles en las fotos/plano.
No se rotulan HP-8132 ni el número de casco (no hay evidencia de que estén pintados).
"""
import bpy, os, json, math
from mathutils import Vector, Matrix
from . import params as P
from .geo import MB, text_mesh, shape_mesh, frame_axes
from .defensas import z_sup

WIN_FONTS = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')
F_BOLD = os.path.join(WIN_FONTS, 'arialbd.ttf')
F_BOLD_IT = os.path.join(WIN_FONTS, 'arialbi.ttf')
OFF = 0.007          # separación sobre la superficie (evita z-fighting)
EXT = 0.004          # espesor del rótulo


def _emblem_loops():
    path = os.path.join(os.path.dirname(__file__), 'emblema_acp.json')
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    return d['contornos']


def _bbox(verts):
    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    return min(xs), max(xs), min(ys), max(ys)


class SurfaceMap:
    """Mapea coordenadas de rótulo (u a lo largo de la lectura, v arriba, w hacia fuera) sobre el costado."""

    def __init__(self, cas, side, x_center, z_center, slope=0.0, hull=False):
        self.cas, self.side, self.zc, self.slope = cas, side, z_center, slope
        self.dirx = 1.0 if side < 0 else -1.0       # estribor: lectura hacia proa; babor: hacia popa
        # tabla longitud de arco -> x a la altura z_center
        xs = [x_center + self.dirx * k * 0.02 for k in range(-300, 301)]
        xs = [x for x in xs if cas.xp + 0.05 < x < cas.xf - 0.05]
        pts = []
        for x in xs:
            y = cas.half_breadth(x, z_center)
            pts.append((x, y if y is not None else 0.0))
        s = [0.0]
        for i in range(1, len(pts)):
            s.append(s[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        i0 = min(range(len(xs)), key=lambda i: abs(xs[i] - x_center))
        self.s = [v - s[i0] for v in s]
        self.xs = xs

    def __call__(self, v3):
        u, v, w = v3
        from .geo import interp
        x = interp(self.s, self.xs, u)
        z = self.zc + v + self.slope * u
        p, n = self.cas.surface_frame(x, z, self.side)
        return p + n * (OFF + w)


def _place_text(mb, mat, body, font, size, mapfn, align='CENTER', shear=0.0, spacing=1.0, vcenter=True):
    verts, faces = text_mesh(body, font, size, EXT, align=align, shear=shear, spacing=spacing)
    if not verts:
        return
    x0, x1, y0, y1 = _bbox(verts)
    cy = (y0 + y1) / 2 if vcenter else 0.0
    cx = (x0 + x1) / 2 if align == 'CENTER' else 0.0
    idx = mb.vs([mapfn((vx - cx, vy - cy, vz)) for (vx, vy, vz) in verts])
    for fc in faces:
        mb.f([idx[i] for i in fc], mat)
    return (x1 - x0, y1 - y0)


def _place_shape(mb, mat, loops, width, mapfn, extrude=EXT):
    verts, faces = shape_mesh(loops, extrude)
    x0, x1, y0, y1 = _bbox(verts)
    sc = width / (x1 - x0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    idx = mb.vs([mapfn(((vx - cx) * sc, (vy - cy) * sc, vz)) for (vx, vy, vz) in verts])
    for fc in faces:
        mb.f([idx[i] for i in fc], mat)


def _flat_map(origin, xdir, ydir):
    o, xd, yd = Vector(origin), Vector(xdir).normalized(), Vector(ydir).normalized()
    nd = xd.cross(yd).normalized()

    def f(v3):
        u, v, w = v3
        return o + xd * u + yd * v + nd * (OFF + w)
    return f


def build(cas, M, coll):
    mb = MB()
    W, MAR = 0, 1
    loops = _emblem_loops()
    for side in (1, -1):
        # --- nombre en la amurada de proa -------------------------------------------------------
        xc = 11.45
        zr = cas.z_rail(xc)
        zc = (zr + z_sup(xc) + P.R_DEF_LAT) / 2 + 0.04
        slope = (cas.z_rail(xc + 0.5) - cas.z_rail(xc - 0.5)) * -side * 0.6
        sm = SurfaceMap(cas, side, xc, zc, slope=slope)
        _place_text(mb, W, 'CERRO PANDO', F_BOLD_IT, 0.50, sm, spacing=1.12)
        # --- emblema + CANAL DE PANAMÁ a media eslora ------------------------------------------
        xs, xe = (5.6, 3.55) if side > 0 else (2.75, 4.8)     # centro de la estrella y del texto
        for (xx, kind) in ((xs, 'star'), (xe, 'text')):
            zr = cas.z_rail(xx)
            zc = (zr + z_sup(xx) + P.R_DEF_LAT) / 2 + 0.06
            slope = (cas.z_rail(xx + 0.5) - cas.z_rail(xx - 0.5)) * -side
            sm = SurfaceMap(cas, side, xx, zc, slope=slope)
            if kind == 'star':
                _place_shape(mb, W, loops, 0.80, sm)
            else:
                _place_text(mb, W, 'CANAL DE PANAMÁ', F_BOLD, 0.40, sm, spacing=1.05)
        # --- caseta: estrella pequeña y texto ---------------------------------------------------
        c = P.CASETA
        y = side * (c['semi'] + 0.0)
        xdir = (1, 0, 0) if side < 0 else (-1, 0, 0)
        fm = _flat_map((-0.75, y, 4.22), xdir, (0, 0, 1))
        _place_text(mb, W, 'CANAL DE PANAMÁ', F_BOLD, 0.16, fm)
        fm2 = _flat_map((-0.35 if side < 0 else -1.15, y, 4.42), xdir, (0, 0, 1))
        _place_shape(mb, W, loops, 0.30, fm2)
        # --- PD en el guardacalor ---------------------------------------------------------------
        cs = P.CASING
        y = side * cs['y_out']
        fm = _flat_map(((cs['x0'] + cs['x1']) / 2, y, 5.62), xdir, (0, 0, 1))
        _place_text(mb, W, 'PD', F_BOLD, 0.44, fm, spacing=1.1)
        # --- marcas de calado (proa x 11.0 y popa x -11.0): calado sobre el canto bajo del patín -------
        for xm in (11.0, -11.15):
            for d10 in range(56, 72, 2):
                dm = d10 / 10.0
                z = dm - P.CALADO
                if z > 1.05 or z < -0.75:
                    continue
                lab = f'{int(dm)}M' if abs(dm - round(dm)) < 1e-6 else str(int(round((dm % 1) * 10)))
                sm = SurfaceMap(cas, side, xm, z + 0.05)
                _place_text(mb, W, lab, F_BOLD, 0.13, sm, align='CENTER')
        # --- marcas SKEG y símbolo de propulsor --------------------------------------------------
        for (xk, zk) in ((-10.85, 0.72), (-7.45, 0.50)):
            sm = SurfaceMap(cas, side, xk, zk)
            _place_text(mb, W, 'SKEG', F_BOLD, 0.15, sm)
            # subrayado (barra) bajo la palabra
            verts = [(-0.30, -0.115, 0), (0.30, -0.115, 0), (0.30, -0.09, 0), (-0.30, -0.09, 0)]
            ids = mb.vs([sm(v) for v in verts])
            mb.f(ids, W)
        sm = SurfaceMap(cas, side, 4.9, 0.78)
        ring = [(0.16 * math.cos(a), 0.16 * math.sin(a)) for a in [2 * math.pi * k / 32 for k in range(32)]]
        ring_i = [(0.12 * math.cos(a), 0.12 * math.sin(a)) for a in [2 * math.pi * k / 32 for k in range(32)]]
        _place_shape(mb, W, [ring, ring_i[::-1]], 0.32, sm)
        _place_shape(mb, W, [[(-0.13, -0.018), (0.13, -0.018), (0.13, 0.018), (-0.13, 0.018)]], 0.26, sm)
        _place_shape(mb, W, [[(-0.018, -0.13), (0.018, -0.13), (0.018, 0.13), (-0.018, 0.13)]], 0.036, sm)
    ob = mb.to_object('Rotulos', [M['rotulo']], coll, smooth=None)
    # --- placas de nombre en el techo del puente -----------------------------------------------
    mp = MB()
    pt = P.PUENTE['techo']
    for side in (1, -1):
        y = side * (pt['semi'] - 0.02)
        xc = 1.9
        mp.box((xc, y, 10.0), (2.5, 0.04, 0.40), 0)
        xdir = (1, 0, 0) if side < 0 else (-1, 0, 0)
        fm = _flat_map((xc, y + side * 0.02, 10.0), xdir, (0, 0, 1))
        _place_text(mp, 1, 'CERRO PANDO', F_BOLD, 0.27, fm, spacing=1.08)
    placas = mp.to_object('Placas_Nombre_Puente', [M['rotulo_marron'], M['rotulo']], coll, smooth=None)
    return ob, placas
