# -*- coding: utf-8 -*-
"""
detalles.py - Barandillas, escaleras, escalas, mástil, radar, luces, proyectores, bandera, equipo contra
incendios (monitor, tubería, devanaderas), balsas, salvavidas, portillos, puertas y rejillas.
Posiciones: perfil oficial y fotografías; las que no se distinguen se declaran como estimación en el informe.
"""
import bpy, math
from mathutils import Vector, Matrix
from . import params as P
from .geo import MB, resample, frame_axes, frame_z
from .superestructura import octagon


# ---------------------------------------------------------------------------------------------
# Barandillas y escaleras
# ---------------------------------------------------------------------------------------------
def railing(mb, pts, mat, h=1.0, closed=False, n_mid=2, step=1.35, r_top=0.026, r_mid=0.016, r_post=0.02):
    Pp = [Vector(p) for p in pts]
    if len(Pp) < 2:
        return
    up = Vector((0, 0, 1))
    mb.tube([p + up * h for p in Pp], r_top, mat, segs=8, closed=closed, caps='flat')
    for k in range(1, n_mid + 1):
        mb.tube([p + up * (h * k / (n_mid + 1)) for p in Pp], r_mid, mat, segs=6, closed=closed, caps='flat')
    seq = Pp + ([Pp[0]] if closed else [])
    posts = resample(seq, step)
    if closed:
        posts = posts[:-1]
    for p in posts:
        mb.cyl(p, p + up * h, r_post, mat, segs=6, caps=False)


def split_by_gaps(loop, gaps, step=0.1, closed=True):
    """Remuestrea un contorno y lo parte donde cae dentro de 'gaps' (funciones p -> bool)."""
    seq = [Vector(p) for p in loop] + ([Vector(loop[0])] if closed else [])
    pts = resample(seq, step)
    runs, cur = [], []
    for p in pts:
        if any(g(p) for g in gaps):
            if len(cur) > 1:
                runs.append(cur)
            cur = []
        else:
            cur.append(p)
    if len(cur) > 1:
        if closed and runs and (cur[-1] - runs[0][0]).length < step * 1.5:
            runs[0] = cur + runs[0]
        else:
            runs.append(cur)
    return runs


def stair(mb, bottom, top, width, m_steps, m_rail, rails=(True, True), h_rail=0.95):
    b, t = Vector(bottom), Vector(top)
    d = t - b
    run = Vector((d.x, d.y, 0))
    L = run.length
    fwd = run.normalized()
    lat = Vector((-fwd.y, fwd.x, 0))
    n = max(3, int(round(d.z / 0.22)))
    for s in (-1, 1):
        o = lat * (s * width / 2)
        mb.box_pts(b + o, t + o, 0.04, 0.22, m_rail, up=tuple(lat))
    for k in range(1, n):
        p = b + d * (k / n)
        mb.box((0, 0, 0), (0.24, width - 0.06, 0.04), m_steps,
               Matrix.Translation(p) @ Matrix(((fwd.x, lat.x, 0, 0), (fwd.y, lat.y, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
    up = Vector((0, 0, h_rail))
    for s, on in zip((-1, 1), rails):
        if not on:
            continue
        o = lat * (s * (width / 2 + 0.02))
        mb.tube([b + o + up, t + o + up], 0.022, m_rail, segs=8, caps='flat')
        for f in (0.05, 0.5, 0.95):
            p = b + d * f + o
            mb.cyl(p, p + up, 0.018, m_rail, segs=6, caps=False)


def vertical_ladder(mb, base, height, lat, mat, width=0.45, out=None):
    b = Vector(base)
    lat = Vector(lat).normalized()
    up = Vector((0, 0, 1))
    for s in (-1, 1):
        o = lat * (s * width / 2)
        mb.cyl(b + o, b + o + up * height, 0.025, mat, segs=8)
    n = int(height / 0.3)
    for k in range(1, n + 1):
        p = b + up * (k * 0.3)
        mb.cyl(p - lat * width / 2, p + lat * width / 2, 0.016, mat, segs=6, caps=False)


# ---------------------------------------------------------------------------------------------
def build_barandillas(cas, M, coll, roof_top):
    """Barandillas de la cubierta superior, escaleras de acceso, techo del puente."""
    mb = MB()
    BAR, BLA, CUB = 0, 1, 2
    c = P.CASETA
    # --- cubierta superior (z 5.0): contorno del techo de la caseta, retranqueado 0.08 ---
    from .superestructura import inset_poly
    loop = [(x, y) for (x, y) in inset_poly(roof_top, 0.08)]
    loop3 = [(x, y, c['z_techo']) for (x, y) in loop]
    cs = P.CASING
    gaps = [
        lambda p: cs['x0'] - 0.05 <= p.x <= cs['x1'] + 0.05 and abs(p.y) > cs['y_in'] - 0.1,      # guardacalores
        lambda p: p.x < c['x_popa'] + 0.8 and -3.95 <= p.y <= -3.05,                                  # escalera popa Er
        lambda p: p.x > c['x_proa'] - 0.9 and 2.45 <= abs(p.y) <= 3.30,                              # escaleras proa
    ]
    for run in split_by_gaps(loop3, gaps, 0.1, closed=True):
        railing(mb, run, BAR, 1.0, closed=False)
    # escalera de popa (estribor), paralela al mamparo de popa
    xa = c['x_popa'] - 0.45
    z_bot = cas.z_deck(xa) + 0.05
    stair(mb, (xa, -1.05, z_bot), (xa, -3.50, c['z_techo']), 0.75, CUB, BAR)
    mb.box((xa + 0.30, -3.50, c['z_techo'] - 0.03), (1.5, 0.85, 0.06), CUB)                        # descansillo
    railing(mb, [(xa - 0.38, -3.08, c['z_techo']), (xa - 0.38, -3.92, c['z_techo']),
                 (xa + 0.9, -3.92, c['z_techo'])], BAR, 1.0)
    # escaleras de proa (ambas bandas) hacia la cubierta de castillo
    for side in (1, -1):
        y = side * 2.88
        x_top = c['x_proa'] + 0.05
        mb.box((x_top - 0.25, y, c['z_techo'] - 0.03), (0.9, 0.8, 0.06), CUB)
        xb = x_top + 2.35
        stair(mb, (xb, y, cas.z_deck(xb) + 0.08), (x_top + 0.2, y, c['z_techo']), 0.72, CUB, BAR)
    # --- accesos al puente: descansillo en la puerta lateral y escalera desde la cubierta superior ---
    for side in (1, -1):
        zl = P.PUENTE['base']['z']
        mb.box((2.2, side * 2.72, zl - 0.04), (2.1, 0.95, 0.08), CUB)
        stair(mb, (0.15, side * 2.85, c['z_techo']), (1.2, side * 2.85, zl), 0.70, CUB, BAR, rails=(True, True))
        railing(mb, [(1.2, side * 3.2, zl), (3.25, side * 3.2, zl), (3.25, side * 2.3, zl)], BAR, 1.0)
        mb.cyl((3.2, side * 3.15, c['z_techo']), (3.2, side * 3.15, zl), 0.05, BAR, segs=10)
        mb.cyl((1.25, side * 3.15, c['z_techo']), (1.25, side * 3.15, zl), 0.05, BAR, segs=10)
    # escala vertical al techo del puente (estribor, como en el perfil oficial)
    vertical_ladder(mb, (1.45, -3.08, P.PUENTE['base']['z']), 3.9, (1, 0, 0), BAR)
    # --- techo del puente: barandilla blanca perimetral ---
    pt = P.PUENTE['techo']
    ro = octagon(pt['x0'] + 0.06, pt['x1'] - 0.06, pt['semi'] - 0.06, pt['cx'], pt['cy'], pt['z'])
    railing(mb, ro, BLA, 1.0, closed=True, step=1.0)
    ob = mb.to_object('Barandillas_Escaleras', [M['baranda'], M['blanco'], M['cubierta']], coll, smooth=None)
    return ob


# ---------------------------------------------------------------------------------------------
def build_mastil_y_techo(M, coll):
    """Mástil, luces de navegación/remolque, radar (antena giratoria), proyectores, antenas y bandera."""
    t = P.TECHO_PUENTE
    z0 = t['z']
    mx = t['mastil_x']
    mb = MB()
    BL, NE, LZ, RO, VE, AC = 0, 1, 2, 3, 4, 5
    mb.cyl((mx, 0, z0), (mx, 0, t['mastil_top']), 0.11, BL, segs=16, r1=0.065)
    mb.box((mx, 0, z0 + 0.12), (0.5, 0.5, 0.24), BL)
    # cruceta y luces
    mb.box((mx, 0, 11.05), (0.12, 1.6, 0.08), BL)
    for zz in (11.45, 12.15, 12.85):          # tres luces de tope (remolque) a proa del mástil
        mb.box((mx + 0.16, 0, zz), (0.16, 0.3, 0.05), BL)
        mb.box((mx + 0.27, 0, zz + 0.14), (0.14, 0.18, 0.24), NE)
        mb.cyl((mx + 0.345, 0, zz + 0.05), (mx + 0.345, 0, zz + 0.23), 0.06, LZ, segs=10)
    mb.cyl((mx, 0, t['mastil_top']), (mx, 0, t['mastil_top'] + 0.2), 0.06, LZ, segs=10)
    mb.cyl((mx, 0, t['mastil_top'] + 0.2), (mx, 0, t['mastil_top'] + 1.6), 0.012, NE, segs=6)
    # pico de la bandera (a popa) y bandera de Panamá ondeando
    zb = 12.55
    mb.cyl((mx, 0, zb), (mx - 1.0, 0, zb + 0.25), 0.025, BL, segs=6)
    fl_w, fl_h = 1.2, 0.8
    rows = []
    uvr = []
    for i in range(9):
        u = i / 8
        xx = mx - 0.95 - u * fl_w
        yy = 0.08 * math.sin(u * 5.5) * u
        rows.append(mb.vs([(xx, yy, zb + 0.22 - fl_h * (1 - j / 4)) for j in range(5)]))
        uvr.append([(1 - u, j / 4) for j in range(5)])
    mb.grid(rows, VE, uvrows=uvr)
    # luces de costado (roja babor, verde estribor) en las esquinas de proa del techo
    pt = P.PUENTE['techo']
    for side, mat in ((1, RO), (-1, AC)):
        p = Vector((pt['x1'] - 0.55, side * (pt['semi'] - 0.25), z0 + 0.95))
        mb.box(p, (0.3, 0.05, 0.3), NE)
        mb.box(p + Vector((0.0, side * 0.06, 0)), (0.18, 0.06, 0.18), mat)
    # proyectores en el techo (pedestal + cuerpo + lente)
    for (x, y) in ((pt['x1'] - 0.35, 1.25), (pt['x1'] - 0.35, -1.25), (pt['x0'] + 0.5, 0.0)):
        mb.cyl((x, y, z0), (x, y, z0 + 0.55), 0.06, BL, segs=10)
        fwd = 1 if x > 1 else -1
        a = Vector((x - fwd * 0.2, y, z0 + 0.75))
        b2 = Vector((x + fwd * 0.25, y, z0 + 0.75))
        mb.cyl(a, b2, 0.17, BL, segs=18)
        mb.cyl(b2, b2 + Vector((fwd * 0.03, 0, 0)), 0.15, LZ, segs=18)
    # antenas látigo
    for (x, y) in ((pt['x0'] + 0.25, 1.9), (pt['x0'] + 0.25, -1.9), (mx, 0.75)):
        zz = z0 + 1.0 if abs(y) > 1 else 11.05
        mb.cyl((x, y, zz), (x, y, zz + 2.6), 0.014, BL, segs=6)
    # pedestal del radar
    xr = 0.55
    mb.box((xr, 0, z0 + 0.35), (0.42, 0.42, 0.7), BL)
    mb.box((xr, 0, z0 + 0.82), (0.55, 0.45, 0.24), BL)
    ob = mb.to_object('Mastil_Techo_Puente', [M['blanco'], M['negro'], M['luz'],
                                              _mat_color('CP_Luz_Roja', (0.6, 0.02, 0.02)), M['bandera'],
                                              _mat_color('CP_Luz_Verde', (0.02, 0.5, 0.1))], coll, smooth=None)
    # antena de radar (pieza giratoria, origen en el eje)
    mr = MB()
    mr.box((0, 0, 0.06), (0.30, 2.2, 0.16), 0)
    mr.box((0.0, 0, -0.06), (0.30, 0.3, 0.12), 0)
    rad = mr.to_object('Radar_Antena', [M['blanco']], coll, smooth=None)
    rad.location = (xr, 0, z0 + 1.0)
    return ob, rad


_EXTRA = {}


def _mat_color(name, col):
    if name in _EXTRA:
        return _EXTRA[name]
    from .materiales import principled
    m = principled(name, col, 0.0, 0.3, emit=0.0)
    _EXTRA[name] = m
    return m


# ---------------------------------------------------------------------------------------------
def build_contraincendios_y_salvamento(cas, M, coll):
    c = P.CASETA
    mb = MB()
    RO, BL, AZ, NA, GR = 0, 1, 2, 3, 4
    zt = c['z_techo']
    # monitor contra incendios (Jason Engineering) en la cubierta superior a popa
    xm, ym = -1.9, -0.95
    mb.cyl((xm, ym, zt), (xm, ym, zt + 1.05), 0.13, RO, segs=16)
    mb.cyl((xm, ym, zt), (xm, ym, zt + 0.08), 0.28, RO, segs=16)
    mb.sphere((xm, ym, zt + 1.12), 0.17, RO, segs=14, rings=7)
    a = Vector((xm, ym, zt + 1.15))
    d = Vector((math.cos(math.radians(15)), 0, math.sin(math.radians(15))))
    mb.cyl(a, a + d * 0.75, 0.10, RO, segs=14, r1=0.07)
    mb.cyl(a + d * 0.75, a + d * 0.95, 0.07, RO, segs=14, r1=0.10)
    mb.cyl((xm - 0.05, ym - 0.22, zt + 1.12), (xm - 0.35, ym - 0.22, zt + 1.12), 0.025, RO, segs=8)  # palanca
    # tubería principal roja por el costado de la caseta (bajo el chaflán) y montante al monitor
    for side in (1, -1):
        yw = side * (c['semi'] + 0.12)
        mb.tube([(-2.75, yw, 4.45), (4.45, yw, 4.45)], 0.07, RO, segs=12, caps='flat')
        mb.tube([(1.95, yw, 4.45), (1.95, yw, 2.4)], 0.07, RO, segs=12, caps='flat')
        # devanaderas de manguera (aros blancos con soporte rojo)
        for x in (2.6, 3.75):
            p = Vector((x, side * (c['semi'] + 0.18), 3.25))
            Mf = frame_axes(p, Vector((1, 0, 0)), Vector((0, side, 0)))
            mb.torus((0, 0, 0), 0.30, 0.07, BL, segs=24, rsegs=8, M=Mf)
            mb.torus((0, 0, 0.05), 0.22, 0.05, BL, segs=20, rsegs=6, M=Mf)
            mb.box(p + Vector((0, -side * 0.12, 0)), (0.12, 0.12, 0.65), RO)
    mb.tube([(-2.75, -(c['semi'] + 0.12), 4.45), (-3.12, -(c['semi'] - 0.4), 4.45), (-3.12, ym, 4.45),
             (-3.12, ym, zt - 0.1), (xm, ym, zt - 0.1), (xm, ym, zt)], 0.07, RO, segs=12, caps='flat')
    # balsas salvavidas (contenedor blanco en cuna roja): Br a proa del guardacalor, Er a popa
    for (x, y) in ((7.0, 3.05), (3.95, -3.25)):
        mb.box((x, y, zt + 0.12), (1.3, 0.7, 0.24), RO)
        for s in (-0.45, 0.45):
            mb.box((x + s, y, zt + 0.45), (0.08, 0.72, 0.5), RO)
        mb.cyl((x - 0.65, y, zt + 0.55), (x + 0.65, y, zt + 0.55), 0.30, BL, segs=20)
        for s in (-0.3, 0.0, 0.3):
            mb.cyl((x + s - 0.02, y, zt + 0.55), (x + s + 0.02, y, zt + 0.55), 0.305, RO, segs=20)
    # aros salvavidas en barandillas (naranja con bandas blancas)
    def aro(p, n):
        Mf = frame_axes(Vector(p), Vector((0, 0, 1)) if abs(n[2]) < 0.9 else Vector((1, 0, 0)), Vector(n))
        mb.torus((0, 0, 0), 0.30, 0.065, NA, segs=24, rsegs=8, M=Mf, mats_fn=lambda k: BL if (k // 3) % 2 == 0 and k % 6 < 2 else NA)
    aro((-2.3, -3.62, zt + 0.55), (0, -1, 0))
    aro((-2.3, 3.62, zt + 0.55), (0, 1, 0))
    aro((2.2, -3.62, zt + 0.55), (0, -1, 0))
    aro((6.7, 3.55, zt + 0.55), (0, 1, 0))
    aro((c['x_proa'] + 0.04, 1.6, 3.45), (1, 0, 0))
    ob = mb.to_object('Contraincendios_Salvamento', [M['rojo'], M['blanco'], M['azul'], M['salvavidas_r'],
                                                     M['gris']], coll, smooth=40)
    return ob


# ---------------------------------------------------------------------------------------------
def build_detalles_caseta(cas, M, coll):
    """Portillos, puertas, rejillas de ventilación y cajas en las paredes de la caseta."""
    c = P.CASETA
    mb = MB()
    BL, VI, NE, RJ, GR = 0, 1, 2, 3, 4
    s = c['semi']

    def porthole(p, n, r=0.22):
        Mf = frame_axes(Vector(p), Vector((0, 0, 1)) if abs(n[2]) < 0.9 else Vector((1, 0, 0)), Vector(n))
        mb.torus((0, 0, 0.0), r, 0.04, BL, segs=24, rsegs=6, M=Mf)
        ring = mb.vs([Mf @ Vector((r * math.cos(a), r * math.sin(a), -0.01))
                      for a in [2 * math.pi * k / 24 for k in range(24)]])
        mb.fan(ring, Mf @ Vector((0, 0, -0.01)), VI)

    for side in (1, -1):
        for x in (-1.0, 3.05):
            porthole((x, side * (s + 0.012), 4.0), (0, side, 0))
        porthole((-2.55, side * (s + 0.012), 4.05), (0, side, 0), 0.18)
        # puerta estanca lateral
        y = side * (s + 0.02)
        mb.box((1.05, y, 3.0), (0.86, 0.05, 1.95), BL)
        mb.box((1.05, y + side * 0.03, 3.0), (0.74, 0.02, 1.8), GR)
        mb.box((1.32, y + side * 0.06, 3.0), (0.05, 0.04, 0.25), NE)
        # rejillas de ventilación de la cámara de máquinas (paneles oscuros con lamas)
        for (x0, x1) in ((6.15, 6.95), (7.0, 7.45)):
            mb.box(((x0 + x1) / 2, y, 3.75), (x1 - x0, 0.04, 1.15), RJ)
            for k in range(7):
                zz = 3.25 + k * 0.16
                mb.box(((x0 + x1) / 2, y + side * 0.035, zz), (x1 - x0 - 0.06, 0.03, 0.05), NE)
        # cajas eléctricas / armarios
        mb.box((-1.9, side * (s + 0.08), 3.2), (0.5, 0.16, 0.6), BL)
    # puerta en el mamparo de popa (babor de crujía) y en el frente bajo de proa
    xa = c['x_popa'] - 0.02
    mb.box((xa, 1.2, 3.0), (0.05, 0.86, 1.95), BL)
    mb.box((xa - 0.03, 1.2, 3.0), (0.02, 0.74, 1.8), GR)
    b = P.CASETA_PROA_BAJA
    mb.box((b['x1'] + 0.02, 0.0, 3.2), (0.05, 0.8, 1.7), GR)
    porthole((c['x_popa'] - 0.012, -2.4, 4.0), (-1, 0, 0))
    porthole((c['x_proa'] + 0.012, -1.6, 4.55), (1, 0, 0), 0.18)
    porthole((c['x_proa'] + 0.012, 1.6, 4.55), (1, 0, 0), 0.18)
    ob = mb.to_object('Caseta_Detalles', [M['blanco'], M['vidrio'], M['negro'], M['rejilla'], M['gris']],
                      coll, smooth=40)
    return ob
