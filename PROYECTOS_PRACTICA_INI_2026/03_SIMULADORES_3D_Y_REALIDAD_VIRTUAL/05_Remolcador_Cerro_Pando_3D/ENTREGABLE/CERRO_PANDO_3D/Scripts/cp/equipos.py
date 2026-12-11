# -*- coding: utf-8 -*-
"""
equipos.py - Chimeneas (escapes) y equipos de cubierta.

Chimeneas: según la galería de pruebas de mar de Armon (2013) y las fotos del CERRO PANDO, cada tubo sale
vertical del guardacalor "PD", se inclina 45° hacia crujía y remata con un tramo abierto hacia fuera; vistos de
proa forman una "Λ" de puntas vueltas hacia fuera; boca en bisel que mira hacia fuera, negra de hollín.
(El plano de 2013 y las fotos del gemelo muestran tubos verticales: discrepancia documentada.)
Chigres de popa Ibercisa MR-H (2, lado a lado, eje transversal), cabestrante vertical de proa (tambor
D 0.45 m), bitas dobles, gatera de popa con rodillos, pines de remolque, guías y gateras tipo Panamá.
"""
import bpy, math
from mathutils import Vector, Matrix
from . import params as P
from .geo import MB, fillet, frame_z, frame_axes


def deck_z(cas, x, y):
    zd = cas.z_deck(x)
    yi = max(cas.B(x) - P.T_AMURADA, 1e-3)
    return zd + P.BOMBEO * max(0.0, 1 - (y / yi) ** 2)


# ---------------------------------------------------------------------------------------------
# Chimeneas
# ---------------------------------------------------------------------------------------------
def _stack(mb, path, r, mouth_n, m_tube, m_black, codo_r=0.32, segs=32):
    """Tubo de escape a lo largo de la polilínea 'path' (codos redondeados con radio codo_r).
    La boca es el corte del tubo con el plano que pasa por el último punto con normal 'mouth_n';
    la boca mira hacia 'mouth_n' (debe tener componente positiva según el último tramo)."""
    P_ = [Vector(q) for q in path]
    c = P_[-1].copy()
    n = Vector(mouth_n).normalized()
    T = (P_[-1] - P_[-2]).normalized()
    tn = T.dot(n)
    if tn < 0.2:
        n = (n + T * (0.2 - tn)).normalized()
        tn = T.dot(n)
    reach = r * math.sqrt(max(0.0, 1 - tn * tn)) / tn          # alcance del corte a lo largo del eje
    ext = reach + 0.15
    pts = fillet(P_[:-1] + [P_[-1] + T * ext], codo_r, 12)
    # densificar el tramo final (anillos cada ~5 cm en la zona del corte)
    a0, a1 = pts[-2], pts[-1]
    L = (a1 - a0).length
    span = min(L, ext + reach + 0.25)
    m = max(2, int(span / 0.05))
    tail = [a0.lerp(a1, 1 - span / L * (1 - k / m)) for k in range(1, m + 1)]
    pts = pts[:-1] + tail
    ltot = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
    rows = mb.tube(pts, r, m_tube, segs=segs, caps=None, uv=True, uv_len=ltot - ext + reach)
    for row in rows[-(m + 1):]:                         # solo los anillos del tramo final
        for vi in row[:segs]:
            pv = Vector(mb.verts[vi])
            d = (pv - c).dot(n)
            if d > 0:                                   # más allá del plano de la boca: proyectar sobre él
                pv = pv - T * (d / tn)
                mb.verts[vi] = (pv.x, pv.y, pv.z)
    # boca hueca: canto, pared interior negra y fondo (el último anillo yace en el plano)
    rim_o = [Vector(mb.verts[vi]) for vi in rows[-1][:segs]]
    ctr = sum(rim_o, Vector()) / len(rim_o)
    rim_i = [ctr + (q - ctr) * 0.88 for q in rim_o]
    deep = [q - T * ((q - c).dot(T) + reach + 0.20) for q in rim_i]   # fondo plano, dentro del remate
    io = rows[-1][:segs]
    ii = mb.vs(rim_i)
    idp = mb.vs(deep)
    for j in range(segs):
        j2 = (j + 1) % segs
        mb.f([io[j], io[j2], ii[j2], ii[j]], m_black)
        mb.f([ii[j], ii[j2], idp[j2], idp[j]], m_black)
    mb.fan(idp, sum(deep, Vector()) / len(deep), m_black, flip=True)
    return pts[:-(m + 1)] + [q for q in pts[-(m + 1):] if (q - c).dot(n) <= 0]


def _point_at_z(pts, z, start=0):
    for i in range(max(1, start), len(pts)):
        if (pts[i - 1].z - z) * (pts[i].z - z) <= 0 and abs(pts[i].z - pts[i - 1].z) > 1e-9:
            t = (z - pts[i - 1].z) / (pts[i].z - pts[i - 1].z)
            return pts[i - 1].lerp(pts[i], t)
    return pts[-1]


def build_chimeneas(M, coll):
    """Escapes del CERRO PANDO según la galería de pruebas de mar de Armon (2013) y las fotos 01-06.
    Cada tubo (simétricos, misma x a ambas bandas):
      1) tramo vertical desde el guardacalor "PD" (bronce oscuro) hasta el primer codo (~7.45 m);
      2) tramo recto inclinado 45° hacia crujía (dorado) hasta el segundo codo (~10.1 m, a 0.8 m de crujía);
      3) remate que se abre hacia fuera y arriba (~30°) hasta la boca (centro ~11.25 m; alturas según la foto
         oficial de la ficha ACP 2026 con cámara calibrada).
    Vistos de proa forman una "Λ" con las puntas vueltas hacia fuera (no se cruzan); de costado se ven
    verticales. Boca: corte vertical que mira hacia fuera (óvalo negro de ~2 diámetros; desde la otra banda
    se ve el dorso del remate como una "pala" dorada). Tubo auxiliar fino de inox vertical a proa, tirante
    horizontal al techo del puente y riostra diagonal a la cubierta superior."""
    c = P.CHIMENEA
    objs = []
    pt = P.PUENTE['techo']
    for side, banda in ((1, 'Babor'), (-1, 'Estribor')):
        mb = MB()
        x = c['x']
        y0 = side * c['y']
        z0 = c['z0'] + 0.05
        z1 = c['z_codo1']
        y2 = side * c['y_codo2']
        z2 = z1 + abs(c['y'] - c['y_codo2']) / math.tan(math.radians(c['incl_deg']))
        yb = side * (c['y_codo2'] + c['remate_largo'] * math.sin(math.radians(c['remate_deg'])))
        zb = z2 + c['remate_largo'] * math.cos(math.radians(c['remate_deg']))
        path = [(x, y0, z0), (x, y0, z1), (x, y2, z2), (x, yb, zb)]
        el = math.radians(c['boca_elev_deg'])
        n = (0.0, side * math.cos(el), math.sin(el))          # boca hacia fuera
        pts = _stack(mb, path, c['r'], n, 0, 1, codo_r=c['codo_r'])
        # tubo auxiliar (generador): inox, vertical, a proa y por fuera del principal
        ox, oy = c['off_aux']
        xa, ya = x + ox, side * (c['y'] + oy)
        mb2 = MB()
        pts2 = _stack(mb2, [(xa, ya, z0), (xa, ya, c['z_aux_top'] - 0.5), (xa, ya, c['z_aux_top'])],
                      c['r_aux'], (0.0, side * 0.5, 0.866), 0, 1, codo_r=0.02, segs=16)
        mb.merge(mb2, matmap=[3, 1])
        # abrazadera del auxiliar al principal y anillos en los codos
        pa = _point_at_z(pts, z1 - 0.45)
        pb = _point_at_z(pts2, z1 - 0.45)
        mb.box_pts(pa, pb, 0.05, 0.08, 2)
        for pp, rr in ((pa, c['r']), (pb, c['r_aux'])):
            mb.cyl(pp - Vector((0, 0, 0.05)), pp + Vector((0, 0, 0.05)), rr + 0.015, 2, segs=28)
        # tirante horizontal al techo del puente (desde el tramo inclinado)
        ps = Vector((x, side * (c['y'] - (c['z_tirante'] - z1) * math.tan(math.radians(c['incl_deg']))),
                     c['z_tirante']))
        tdir = Vector((0, y2 - y0, z2 - z1)).normalized()
        mb.cyl(ps - tdir * 0.07, ps + tdir * 0.07, c['r'] + 0.02, 2, segs=32)
        anchor = Vector((pt['x1'], side * (pt['semi'] - pt['cy']), pt['z'] + 0.05))
        mb.cyl(Vector((x - c['r'] * 0.6, ps.y, ps.z)), anchor, 0.04, 2, segs=10)
        # riostra diagonal desde el segundo codo a la cubierta superior (por fuera y a popa)
        q0 = Vector((x - 0.15, y2 + side * 0.15, z2 - 0.35))
        q1 = Vector((x - 0.55, side * (P.CASING['y_out'] - 0.12), P.CASING['z1'] + 0.02))
        mb.cyl(q0, q1, 0.035, 2, segs=10)
        mb.cyl(q0 - tdir * 0.06, q0 + tdir * 0.06, c['r'] + 0.02, 2, segs=32)
        ob = mb.to_object(f'Chimenea_{banda}', [M['inox'], M['hollin'], M['acero'], M['inox_plata']], coll,
                          smooth=50)
        objs.append(ob)
    return objs


# ---------------------------------------------------------------------------------------------
# Chigres de popa
# ---------------------------------------------------------------------------------------------
def build_chigres(cas, M, coll):
    ch = P.CHIGRES
    objs = []
    for side, banda in ((1, 'Babor'), (-1, 'Estribor')):
        x, y = ch['x'], side * ch['y']
        z0 = deck_z(cas, x, y)
        zc = z0 + ch['eje_z_sobre_cubierta']
        Ly = ch['largo_tambor']
        # bastidor fijo
        mb = MB()
        for sy in (-1, 1):
            yy = y + sy * (Ly / 2 + 0.12)
            poly = [(x - 1.05, z0), (x + 1.05, z0), (x + 0.55, zc + 0.25), (x - 0.55, zc + 0.25)]
            Mx = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
            mb.prism(poly, yy - 0.06, yy + 0.06, 0, Mx)
            mb.cyl((x, yy - 0.12, zc), (x, yy + 0.12, zc), 0.22, 1, segs=24)       # cojinete
        mb.box((x, y, z0 + 0.08), (2.3, Ly + 0.6, 0.16), 0)                       # bancada
        # motor hidráulico y reductora en el lado de crujía (hacia y = 0)
        yin = y - side * (Ly / 2 + 0.18)
        mb.cyl((x, yin, zc), (x, yin - side * 0.55, zc), 0.36, 0, segs=24)
        mb.cyl((x, yin - side * 0.55, zc), (x, yin - side * 0.85, zc), 0.24, 1, segs=20)
        mb.box((x + 0.35, yin - side * 0.3, zc - 0.55), (0.7, 0.5, 0.6), 0)
        # freno de banda (semiaro) sobre la brida exterior
        yb = y + side * (Ly / 2 + 0.02)
        pts = []
        for k in range(17):
            a = math.radians(-30 + 240 * k / 16)
            pts.append((x + (ch['r_brida'] + 0.06) * math.cos(a), yb, zc + (ch['r_brida'] + 0.06) * math.sin(a)))
        mb.tube(pts, 0.045, 1, segs=8, caps='flat')
        # guía de cabo (rodillos verticales) a popa del chigre
        xg = x - 1.55
        zg = deck_z(cas, xg, y)
        for sy in (-1, 1):
            mb.cyl((xg, y + sy * 0.45, zg), (xg, y + sy * 0.45, zg + 1.35), 0.11, 0, segs=16)
        for zz in (zg + 0.25, zg + 1.25):
            mb.box((xg, y, zz), (0.22, 1.12, 0.14), 0)
        for sy in (-1, 1):
            mb.cyl((xg + 0.16, y + sy * 0.28, zg + 0.32), (xg + 0.16, y + sy * 0.28, zg + 1.18), 0.09, 1, segs=14)
        fijo = mb.to_object(f'Chigre_{banda}_Bastidor', [M['gris'], M['acero']], coll, smooth=40)
        objs.append(fijo)
        # tambor giratorio (origen en el eje)
        mt = MB()
        rb, rt = ch['r_brida'], ch['r_tambor']
        Ry = Matrix.Rotation(math.radians(-90), 4, 'X')          # eje Z de lathe -> Y
        prof = [(0, -Ly / 2 - 0.06), (rb, -Ly / 2 - 0.06), (rb, -Ly / 2), (rt, -Ly / 2), (rt, Ly / 2),
                (rb, Ly / 2), (rb, Ly / 2 + 0.06), (0, Ly / 2 + 0.06)]
        mt.lathe(prof, 40, 0, Ry)
        # cabo sintético enrollado (capas)
        cab = [(rt + 0.01, -Ly / 2 + 0.01), (rt + 0.30, -Ly / 2 + 0.02), (rt + 0.33, 0), (rt + 0.30, Ly / 2 - 0.02),
               (rt + 0.01, Ly / 2 - 0.01)]
        mt.lathe(cab, 40, 1, Ry)
        tam = mt.to_object(f'Chigre_{banda}_Tambor', [M['gris'], M['cabo']], coll, smooth=40)
        tam.location = (x, y, zc)
        objs.append(tam)
    return objs


# ---------------------------------------------------------------------------------------------
def _bita(mb, cas, x, y, m_post, m_cap, along_x=True, h=0.62, r=0.16, gap=0.62):
    z0 = deck_z(cas, x, y)
    d = Vector((1, 0, 0)) if along_x else Vector((0, 1, 0))
    c = Vector((x, y, z0))
    mb.box((x, y, z0 + 0.05), ((gap + 2 * r + 0.25) if along_x else 2 * r + 0.2,
                                (2 * r + 0.2) if along_x else (gap + 2 * r + 0.25), 0.1), m_post)
    for s in (-0.5, 0.5):
        p = c + d * gap * s
        mb.cyl(p, p + Vector((0, 0, h)), r, m_post, segs=18)
        mb.cyl(p + Vector((0, 0, h)), p + Vector((0, 0, h + 0.06)), r + 0.04, m_cap, segs=18)
        q = p + Vector((0, 0, h * 0.72))
        nd = Vector((0, 1, 0)) if along_x else Vector((1, 0, 0))
        mb.cyl(q - nd * (r + 0.12), q + nd * (r + 0.12), 0.05, m_post, segs=10)


def build_cubierta_equipos(cas, M, coll):
    objs = []
    # bitas dobles (azul con remate amarillo, fotos 01)
    mb = MB()
    for side in (1, -1):
        _bita(mb, cas, -3.75, side * 5.05, 0, 1, along_x=True)
        _bita(mb, cas, 7.55, side * 4.55, 0, 1, along_x=True)
        _bita(mb, cas, 10.35, side * 3.65, 0, 1, along_x=True, h=0.55)
        _bita(mb, cas, 12.75, side * 1.75, 0, 1, along_x=False, h=0.5, r=0.14, gap=0.5)
    objs.append(mb.to_object('Bitas', [M['azul'], M['amarillo']], coll, smooth=40))
    # cabestrante vertical de proa Ibercisa C-H/20/6-15 (tambor D 0.45 m)
    cb = P.CABESTRANTE
    z0 = deck_z(cas, cb['x'], cb['y'])
    mc = MB()
    rd = P.D_TAMBOR_CABESTRANTE / 2
    prof = [(0, 0), (0.42, 0), (0.42, 0.22), (0.30, 0.26), (rd, 0.30), (rd - 0.02, 0.55), (rd, 0.78),
            (0.34, 0.82), (0.34, 0.88), (0.2, 0.92), (0, 0.93)]
    mc.lathe(prof, 32, 0, Matrix.Translation((cb['x'], cb['y'], z0)))
    objs.append(mc.to_object('Cabestrante_Proa', [M['gris']], coll, smooth=35))
    # gatera / guía de popa con rodillos verticales sobre la amurada (centro, inclinada a popa)
    mg = MB()
    xs = cas.xp + 0.55
    zt = cas.z_rail(xs)
    R = Matrix.Translation((xs, 0, zt + 0.05)) @ Matrix.Rotation(math.radians(18), 4, 'Y')
    mg.box((0, 0, 0.32), (0.55, 1.25, 0.08), 0, R)
    mg.box((0, 0, -0.02), (0.55, 1.25, 0.08), 0, R)
    for s in (-1, 1):
        mg.box((0, s * 0.58, 0.15), (0.55, 0.09, 0.42), 0, R)
        p0 = R @ Vector((0.0, s * 0.30, 0.02))
        p1 = R @ Vector((0.0, s * 0.30, 0.30))
        mg.cyl(p0, p1, 0.11, 1, segs=16)
    objs.append(mg.to_object('Gatera_Popa', [M['azul'], M['acero']], coll, smooth=None))
    # pines de remolque (gris) a popa de los chigres
    mp = MB()
    xpin = -11.2
    zp = deck_z(cas, xpin, 0)
    for s in (-1, 1):
        mp.cyl((xpin, s * 0.55, zp), (xpin, s * 0.55, zp + 0.95), 0.13, 0, segs=18)
        mp.cyl((xpin, s * 0.55, zp + 0.95), (xpin, s * 0.55, zp + 1.0), 0.17, 0, segs=18)
    mp.box((xpin, 0, zp + 0.12), (0.55, 1.6, 0.24), 1)
    mp.box((xpin + 0.2, 0, zp + 0.55), (0.18, 1.1, 0.16), 0)
    objs.append(mp.to_object('Pines_Remolque', [M['gris'], M['azul']], coll, smooth=40))
    # gateras tipo Panamá en la amurada (aro azul con hueco oscuro)
    mpan = MB()
    for (x, z) in ((9.25, 3.45), (-3.35, 2.55)):
        for side in (1, -1):
            p, n = cas.surface_frame(x, z, side)
            Mf = frame_axes(p + n * 0.02, Vector((1, 0, 0)), n)
            S = Matrix.Diagonal((1.0, 0.68, 1.0, 1.0))
            mpan.torus((0, 0, 0), 0.24, 0.07, 0, segs=28, rsegs=10, M=Mf @ S)
            pts = [Mf @ S @ Vector((0.22 * math.cos(a), 0.22 * math.sin(a), -0.03))
                   for a in [2 * math.pi * k / 24 for k in range(24)]]
            ring = mpan.vs(pts)
            mpan.fan(ring, Mf @ Vector((0, 0, -0.03)), 1)
    objs.append(mpan.to_object('Gateras_Panama', [M['azul'], M['negro']], coll, smooth=50))
    # contenedor amarillo en proa (estribor) visible en la foto 01 (función no identificada)
    my = MB()
    xa, ya = 12.65, -2.55
    za = deck_z(cas, xa, ya)
    my.cyl((xa, ya, za), (xa, ya, za + 0.62), 0.27, 0, segs=20)
    my.cyl((xa, ya, za + 0.62), (xa, ya, za + 0.66), 0.29, 0, segs=20)
    objs.append(my.to_object('Contenedor_Amarillo_Proa', [M['amarillo']], coll, smooth=40))
    return objs
