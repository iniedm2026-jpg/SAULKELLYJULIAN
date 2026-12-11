# -*- coding: utf-8 -*-
"""
superestructura.py - Caseta, cubierta superior, guardacalores "PD", pedestal y puente panorámico.

Puente: anillos octogonales (base z 6.20, máximo z 8.85, techo z 9.55) medidos en el perfil oficial; las
caras de la banda de ventanas se inclinan hacia fuera (vidrios invertidos). Las ventanas son aberturas reales
con vidrio rehundido y jambas, y el interior tiene piso, techo, consolas y sillas (sugeridos, no documentados).
"""
import math
from mathutils import Vector, Matrix
from . import params as P
from .geo import MB, frame_axes


# ---------------------------------------------------------------------------------------------
# Fachada con huecos rectangulares sobre un cuadrilátero bilineal
# ---------------------------------------------------------------------------------------------
def facade(mb, P00, P10, P01, P11, holes, m_wall, m_glass, m_jamb, m_door=None, depth=0.07):
    """holes: lista de (u0, u1, v0, v1, tipo) con tipo 'vent' | 'puerta'. Normal exterior = (P10-P00)x(P01-P00)."""
    P00, P10, P01, P11 = map(Vector, (P00, P10, P01, P11))

    def pt(u, v):
        return (P00.lerp(P10, u)).lerp(P01.lerp(P11, u), v)
    nrm = (P10 - P00).cross(P01 - P00).normalized()
    us = sorted(set([0.0, 1.0] + [h[0] for h in holes] + [h[1] for h in holes]))
    vs = sorted(set([0.0, 1.0] + [h[2] for h in holes] + [h[3] for h in holes]))
    grid = [[mb.v(pt(u, v)) for u in us] for v in vs]
    for j in range(len(vs) - 1):
        for i in range(len(us) - 1):
            uc, vc = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
            inside = any(h[0] <= uc <= h[1] and h[2] <= vc <= h[3] for h in holes)
            if inside:
                continue
            mb.f([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]], m_wall)
    for (u0, u1, v0, v1, kind) in holes:
        o = [pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)]
        d = depth if kind == 'vent' else depth * 0.6
        inn = [p - nrm * d for p in o]
        io = mb.vs(o)
        ii = mb.vs(inn)
        for k in range(4):
            k2 = (k + 1) % 4
            mb.f([io[k], ii[k], ii[k2], io[k2]], m_jamb)
        if kind == 'vent':
            mb.f(ii, m_glass)
        else:
            # puerta: hoja con ventanuco superior
            md = m_door if m_door is not None else m_jamb

            def q(u, v):
                return inn[0].lerp(inn[1], u).lerp(inn[3].lerp(inn[2], u), v)
            for (a0, a1, b0, b1, mm) in ((0, 1, 0, 0.62, md), (0, 0.22, 0.62, 1, md), (0.78, 1, 0.62, 1, md),
                                         (0.22, 0.78, 0.62, 0.68, md), (0.22, 0.78, 0.92, 1, md),
                                         (0.22, 0.78, 0.68, 0.92, m_glass)):
                mb.f(mb.vs([q(a0, b0), q(a1, b0), q(a1, b1), q(a0, b1)]), mm)


def octagon(x0, x1, semi, cx, cy, z):
    """Puntos CCW (vista superior), empezando por el frente: cara 0 = frente, 1 = esquina proa-babor,
    2 = costado babor, 3 = esquina popa-babor, 4 = popa, 5 = esquina popa-estribor, 6 = costado estribor,
    7 = esquina proa-estribor."""
    return [Vector(p) for p in (
        (x1, -semi + cy, z), (x1, semi - cy, z), (x1 - cx, semi, z), (x0 + cx, semi, z),
        (x0, semi - cy, z), (x0, -semi + cy, z), (x0 + cx, -semi, z), (x1 - cx, -semi, z))]


# ---------------------------------------------------------------------------------------------
def caseta_footprint():
    c = P.CASETA
    s, xp, xf, xa, sf = c['semi'], c['x_popa'], c['x_proa'], c['x_ahusado'], c['proa_semi']
    r = 0.35
    pts = [(xp + r, -s), (xa, -s), (xf, -sf), (xf, sf), (xa, s), (xp + r, s), (xp, s - r), (xp, -s + r)]
    return pts


def inset_poly(poly, d):
    """Desplaza hacia dentro un polígono CCW (offset de aristas, intersección de líneas)."""
    n = len(poly)
    lines = []
    for i in range(n):
        a, b = Vector((*poly[i], 0)), Vector((*poly[(i + 1) % n], 0))
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x, 0))       # normal interior para CCW
        lines.append((a + nn * d, t))
    out = []
    for i in range(n):
        (p1, t1), (p2, t2) = lines[i - 1], lines[i]
        den = t1.x * t2.y - t1.y * t2.x
        if abs(den) < 1e-9:
            out.append((p2.x, p2.y))
            continue
        s = ((p2.x - p1.x) * t2.y - (p2.y - p1.y) * t2.x) / den
        q = p1 + t1 * s
        out.append((q.x, q.y))
    return out


def ccw(poly):
    n = len(poly)
    a = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    return poly if a > 0 else poly[::-1]


def build_caseta(M, coll):
    c = P.CASETA
    mb = MB()
    poly = ccw(caseta_footprint())
    top = inset_poly(poly, c['chaflan'])
    z0, z1, z2 = 1.75, c['z_techo'] - c['chaflan'], c['z_techo']
    r0 = mb.vs([(x, y, z0) for x, y in poly])
    r1 = mb.vs([(x, y, z1) for x, y in poly])
    r2 = mb.vs([(x, y, z2) for x, y in top])
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        mb.f([r0[i], r0[j], r1[j], r1[i]], 0)
        mb.f([r1[i], r1[j], r2[j], r2[i]], 0)
    mb.f(r2, 1)                                   # cubierta superior
    # bloque bajo de proa
    b = P.CASETA_PROA_BAJA
    pb = ccw([(b['x0'] - 0.3, -b['semi']), (b['x1'] - 0.35, -b['semi']), (b['x1'], -b['semi'] + 0.45),
              (b['x1'], b['semi'] - 0.45), (b['x1'] - 0.35, b['semi']), (b['x0'] - 0.3, b['semi'])])
    pt = inset_poly(pb, 0.25)
    q0 = mb.vs([(x, y, 2.2) for x, y in pb])
    q1 = mb.vs([(x, y, b['z_techo'] - 0.25) for x, y in pb])
    q2 = mb.vs([(x, y, b['z_techo']) for x, y in pt])
    for i in range(len(pb)):
        j = (i + 1) % len(pb)
        mb.f([q0[i], q0[j], q1[j], q1[i]], 0)
        mb.f([q1[i], q1[j], q2[j], q2[i]], 0)
    mb.f(q2, 1)
    ob = mb.to_object('Caseta', [M['blanco'], M['cubierta']], coll, smooth=None, uv_scale=0.5)
    return ob, top


def build_casings(M, coll):
    """Guardacalores azul marino con base trapecial ("PD") a ambas bandas."""
    c = P.CASING
    mb = MB()
    Mx = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # u = x, v = z, w = y
    poly = [(c['x0'], c['z0']), (c['x1'], c['z0']), (c['x1_top'], c['z1']), (c['x0_top'], c['z1'])]
    for side in (1, -1):
        a, b = side * c['y_in'], side * c['y_out']
        mb.prism(poly, min(a, b), max(a, b), 0, Mx)
        # brazola superior donde nace la chimenea
        mb.cyl((P.CHIMENEA['x'], side * P.CHIMENEA['y'], c['z1'] - 0.02),
               (P.CHIMENEA['x'], side * P.CHIMENEA['y'], c['z1'] + 0.12), P.CHIMENEA['r'] + 0.07, 0, segs=24)
    ob = mb.to_object('Guardacalor_PD', [M['azul']], coll, smooth=None)
    return ob


def build_pedestal(M, coll):
    p = P.PEDESTAL
    mb = MB()
    mb.box(((p['x0'] + p['x1']) / 2, 0, (p['z0'] + p['z1']) / 2),
           (p['x1'] - p['x0'], 2 * p['semi'], p['z1'] - p['z0']), 0)
    return mb.to_object('Pedestal_Puente', [M['blanco']], coll, smooth=None)


# ---------------------------------------------------------------------------------------------
# Puente
# ---------------------------------------------------------------------------------------------
def _side_holes(f_list, port):
    out = []
    for (f0, f1, kind) in f_list:
        if port:
            out.append((1 - f1, 1 - f0, kind))
        else:
            out.append((f0, f1, kind))
    return out


def build_puente(M, coll):
    pp = P.PUENTE
    rb = octagon(pp['base']['x0'], pp['base']['x1'], pp['base']['semi'], pp['base']['cx'], pp['base']['cy'],
                 pp['base']['z'])
    rw = octagon(pp['ancho']['x0'], pp['ancho']['x1'], pp['ancho']['semi'], pp['ancho']['cx'],
                 pp['ancho']['cy'], pp['ancho']['z'])
    rt = octagon(pp['techo']['x0'], pp['techo']['x1'], pp['techo']['semi'], pp['techo']['cx'],
                 pp['techo']['cy'], pp['techo']['z'])
    H = pp['ancho']['z'] - pp['base']['z']
    v0 = (pp['z_vent0'] - pp['base']['z']) / H
    v1 = (pp['z_vent1'] - pp['base']['z']) / H
    vd0 = 0.04
    # ventanas por cara (u relativo a cada cara, de P00 a P10 en sentido CCW)
    side_f = [(0.045, 0.235, 'vent'), (0.31, 0.51, 'vent'), (0.585, 0.73, 'puerta'), (0.80, 0.975, 'vent')]
    holes = {
        0: [(0.04, 0.48, v0, v1, 'vent'), (0.52, 0.96, v0, v1, 'vent')],
        1: [(0.10, 0.90, v0, v1, 'vent')],
        2: [(u0, u1, vd0 if k == 'puerta' else v0, v1, k) for (u0, u1, k) in _side_holes(side_f, True)],
        3: [(0.10, 0.90, v0, v1, 'vent')],
        4: [(0.05, 0.47, v0 + 0.08, v1, 'vent'), (0.53, 0.95, v0 + 0.08, v1, 'vent')],
        5: [(0.10, 0.90, v0, v1, 'vent')],
        6: [(u0, u1, vd0 if k == 'puerta' else v0, v1, k) for (u0, u1, k) in _side_holes(side_f, False)],
        7: [(0.10, 0.90, v0, v1, 'vent')],
    }
    # lunas superiores en el chaflán del techo
    vv0, vv1 = 0.18, 0.80
    holes_top = {0: [(0.08, 0.46, vv0, vv1, 'vent'), (0.54, 0.92, vv0, vv1, 'vent')],
                 1: [(0.12, 0.88, vv0, vv1, 'vent')], 7: [(0.12, 0.88, vv0, vv1, 'vent')],
                 2: [(0.08, 0.45, vv0, vv1, 'vent'), (0.55, 0.92, vv0, vv1, 'vent')],
                 6: [(0.08, 0.45, vv0, vv1, 'vent'), (0.55, 0.92, vv0, vv1, 'vent')],
                 3: [(0.15, 0.85, vv0, vv1, 'vent')], 5: [(0.15, 0.85, vv0, vv1, 'vent')]}
    mb = MB()
    W, G, J, D = 0, 1, 2, 3
    for i in range(8):
        j = (i + 1) % 8
        facade(mb, rb[i], rb[j], rw[i], rw[j], [(h[0], h[1], h[2], h[3], h[4]) for h in holes[i]], W, G, J, D)
        facade(mb, rw[i], rw[j], rt[i], rt[j], holes_top.get(i, []), W, G, J, D, depth=0.05)
    # techo (cubierta) y suelo
    top = mb.vs(rt)
    mb.f(top, 4)
    bot = mb.vs(rb)
    mb.f(bot[::-1], W)
    ob = mb.to_object('Puente_Gobierno', [M['blanco'], M['vidrio'], M['blanco'], M['blanco'], M['cubierta']],
                      coll, smooth=None)
    # separar vidrios a su propio objeto (malla de vidrio diferenciada)
    vid = _split_material(ob, 1, 'Puente_Vidrios', coll)
    return ob, vid, rt


def _split_material(ob, mat_index, name, coll):
    import bmesh, bpy
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    faces = [f for f in bm.faces if f.material_index == mat_index]
    if not faces:
        bm.free()
        return None
    me2 = bpy.data.meshes.new(name)
    bm2 = bmesh.new()
    vmap = {}
    for f in faces:
        vs = []
        for v in f.verts:
            if v.index not in vmap:
                vmap[v.index] = bm2.verts.new(v.co)
            vs.append(vmap[v.index])
        nf = bm2.faces.new(vs)
        nf.material_index = 0
    bmesh.ops.delete(bm, geom=faces, context='FACES_ONLY')
    bm.to_mesh(me)
    bm.free()
    bm2.to_mesh(me2)
    bm2.free()
    me2.materials.append(me.materials[mat_index])
    uvl = me2.uv_layers.new(name='UVMap')
    ob2 = bpy.data.objects.new(name, me2)
    coll.objects.link(ob2)
    return ob2


def build_interior(M, coll):
    """Interior ligero sugerido (no documentado): piso, techo, consolas de proa y popa, dos sillas."""
    pp = P.PUENTE
    mb = MB()
    zf = pp['base']['z'] + 0.02
    rb = octagon(pp['base']['x0'] + 0.05, pp['base']['x1'] - 0.05, pp['base']['semi'] - 0.05,
                 pp['base']['cx'], pp['base']['cy'], zf)
    mb.f(mb.vs(rb), 0)
    rc = octagon(pp['ancho']['x0'] + 0.1, pp['ancho']['x1'] - 0.1, pp['ancho']['semi'] - 0.1,
                 pp['ancho']['cx'], pp['ancho']['cy'], pp['ancho']['z'] + 0.05)
    mb.f(mb.vs(rc)[::-1], 2)
    x1 = pp['base']['x1']
    mb.box((x1 - 0.45, 0, zf + 0.45), (0.6, 3.2, 0.9), 1)          # consola de proa
    mb.box((x1 - 0.70, 0, zf + 1.0), (0.12, 3.0, 0.25), 1, Matrix.Rotation(math.radians(-25), 4, 'Y'))
    x0 = pp['base']['x0']
    mb.box((x0 + 0.55, 0, zf + 0.45), (0.5, 2.4, 0.9), 1)          # consola de popa (maniobra de remolque)
    for yy in (-0.65, 0.65):
        cxs = x1 - 1.5
        mb.cyl((cxs, yy, zf), (cxs, yy, zf + 0.45), 0.08, 1, segs=10)
        mb.box((cxs, yy, zf + 0.55), (0.55, 0.55, 0.12), 1)
        mb.box((cxs - 0.25, yy, zf + 0.9), (0.1, 0.55, 0.65), 1)
    return mb.to_object('Puente_Interior', [M['interior'], M['consola'], M['blanco']], coll, smooth=None)
