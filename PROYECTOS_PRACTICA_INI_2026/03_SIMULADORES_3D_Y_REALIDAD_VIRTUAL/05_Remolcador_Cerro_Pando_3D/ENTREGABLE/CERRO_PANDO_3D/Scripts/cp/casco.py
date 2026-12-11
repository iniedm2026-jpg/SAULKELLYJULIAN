# -*- coding: utf-8 -*-
"""
casco.py - Casco paramétrico del CERRO PANDO: forma, amurada, cubierta, skeg, quillas de balance, patín.

Forma: secciones superelípticas por estaciones longitudinales.
  - semimanga en cubierta B(x): superelipse en planta (popa ancha N_PLANTA_POPA, proa N_PLANTA_PROA);
  - perfil de crujía z_k(x): roda lanzada con codillo, pie de roda curvo, quilla en línea base, ascenso
    de popa y espejo lanzado (trazado del plano oficial calibrado);
  - arrufo z_d(x) con puntal oficial a media eslora;
  - sección: y = B sin(t)^(2/n), z = z_d - H cos(t)^(2/n), n(x) variable (pantoque redondo en el centro,
    secciones en V hacia proa).
"""
import math
from mathutils import Vector, Matrix
from . import params as P
from .geo import MB, interp, fillet, resample, smoothstep


class Casco:
    def __init__(self, x_popa=None, x_proa=None, b_max=None):
        self.xp = P.X_POPA if x_popa is None else x_popa
        self.xf = P.X_PROA if x_proa is None else x_proa
        self.B0 = P.B_MAX if b_max is None else b_max
        self.xm = P.X_MANGA_MAX
        # perfil de crujía completo como polilínea (x creciente)
        popa = [(self.xp + dx, z) for dx, z in P.PERFIL_POPA_OFF]  # x creciente, z decreciente
        proa = [(self.xf + dx, z) for dx, z in P.PERFIL_PROA_OFF][::-1]  # x creciente, z creciente
        prof = popa + P.PERFIL_POPA_PIE + [(0.0, P.Z_BASE)] + P.PERFIL_PROA_PIE[::-1] + proa
        prof = sorted(prof, key=lambda p: p[0])
        self.kx = [p[0] for p in prof]
        self.kz = [p[1] for p in prof]
        self.ax = [p[0] for p in P.ARRUFO]
        self.az = [p[1] for p in P.ARRUFO]
        self.rx = [p[0] for p in P.REGALA]
        self.rz = [p[1] for p in P.REGALA]
        self.nx = [p[0] for p in P.N_SECCION]
        self.nv = [p[1] for p in P.N_SECCION]
        self.stations = self._stations()

    # ---------------------------------------------------------------------------------------
    def _stations(self):
        n = 150
        xs = [self.xp + (self.xf - self.xp) * k / (n - 1) for k in range(n)]
        for d in (0.004, 0.012, 0.025, 0.045, 0.07, 0.10, 0.14):
            xs.append(self.xp + d)
            xs.append(self.xf - d)
        for xk in (-7.15, -6.95, -4.45, -4.05):
            xs.append(xk)
        return sorted(set(round(x, 5) for x in xs if self.xp <= x <= self.xf))

    def B(self, x):
        """Semimanga en la regala/cubierta (planta)."""
        if x <= self.xp or x >= self.xf:
            return 0.0
        if x < self.xm:
            t = (self.xm - x) / (self.xm - self.xp)
            n = P.N_PLANTA_POPA
        else:
            t = (x - self.xm) / (self.xf - self.xm)
            n = P.N_PLANTA_PROA
        return self.B0 * max(0.0, 1 - t ** n) ** (1 / n)

    def dB(self, x, h=1e-3):
        return (self.B(min(x + h, self.xf)) - self.B(max(x - h, self.xp))) / (2 * h)

    def z_deck(self, x):
        return interp(self.ax, self.az, x)

    def z_keel(self, x):
        return min(interp(self.kx, self.kz, x), self.z_deck(x))

    def z_rail(self, x):
        return interp(self.rx, self.rz, x)

    def n_sec(self, x):
        return interp(self.nx, self.nv, x)

    def normal2d(self, x, side):
        """Normal exterior en planta (nx, ny) de la línea de regala en la estación x, banda side (+1 Br)."""
        if x <= self.xp + 1e-9:
            return (-1.0, 0.0)
        if x >= self.xf - 1e-9:
            return (1.0, 0.0)
        d = self.dB(x)
        L = math.hypot(d, 1.0)
        return (-d / L, side / L)

    # ---------------------------------------------------------------------------------------
    def section_pt(self, x, th):
        """Punto (y >= 0, z) de la sección en x para el parámetro th en [0, pi/2]."""
        zd, zk, B = self.z_deck(x), self.z_keel(x), self.B(x)
        H = max(zd - zk, 1e-6)
        n = self.n_sec(x)
        c, s = math.cos(th), math.sin(th)
        zz = zd - H * (max(c, 0.0) ** (2 / n))
        s01 = (zz - zk) / H
        yy = B * (max(s, 0.0) ** (2 / n)) * (1 - P.ESTRECH_FLOT * (1 - s01))
        return yy, zz

    def half_breadth(self, x, z):
        """Semimanga del casco (o de la amurada por encima de cubierta) en (x, z); None si no hay casco."""
        zd, zk, B = self.z_deck(x), self.z_keel(x), self.B(x)
        if z < zk - 1e-9:
            return None
        if z >= zd:
            # amurada: retranqueo en popa por encima de cubierta
            w = smoothstep(-10.5, -12.5, x)
            zr = max(self.z_rail(x), zd + 0.05)
            k = min(1.0, (z - zd) / (zr - zd))
            return max(0.0, B - P.RETRANQUEO_POPA * w * k)
        H = max(zd - zk, 1e-6)
        n = self.n_sec(x)
        q = max(0.0, min(1.0, (zd - z) / H)) ** (n / 2)
        th = math.acos(q)
        s01 = (z - zk) / H
        return B * (math.sin(th) ** (2 / n)) * (1 - P.ESTRECH_FLOT * (1 - s01))

    def surface_frame(self, x, z, side):
        """Punto del costado y normal exterior en (x, z) para la banda side (+1 babor, -1 estribor)."""
        y = self.half_breadth(x, z) or 0.0
        h = 0.02
        y1 = self.half_breadth(min(x + h, self.xf - 1e-4), z) or y
        y0 = self.half_breadth(max(x - h, self.xp + 1e-4), z) or y
        yz1 = self.half_breadth(x, z + h)
        yz0 = self.half_breadth(x, z - h)
        dydx = (y1 - y0) / (2 * h)
        dydz = ((yz1 if yz1 is not None else y) - (yz0 if yz0 is not None else y)) / (2 * h)
        tx = Vector((1.0, side * dydx, 0.0))
        tz = Vector((0.0, side * dydz, 1.0))
        nrm = tz.cross(tx) if side > 0 else tx.cross(tz)
        if nrm.y * side < 0:
            nrm = -nrm
        return Vector((x, side * y, z)), nrm.normalized()

    # ---------------------------------------------------------------------------------------
    def outline_loop(self, zfun, x_lo=None, x_hi=None, closed=True, offset=0.0):
        """Contorno exterior en planta siguiendo la altura zfun(x), desplazado 'offset' hacia fuera.
        Recorrido: babor de popa a proa y estribor de proa a popa (cerrado), o el tramo [x_lo, x_hi]
        alrededor de la popa (si x_hi is None) / de la proa (si x_lo is None) cuando no es cerrado."""
        xs = self.stations
        port, stbd = [], []
        for x in xs:
            z = zfun(x)
            y = self.half_breadth(x, z)
            if y is None:
                continue
            nx, ny = self.normal2d(x, 1)
            port.append(Vector((x + nx * offset, y + ny * offset, z)))
            stbd.append(Vector((x + nx * offset, -(y + ny * offset), z)))
        if closed:
            return port + stbd[::-1][1:-1]
        if x_hi is not None and x_lo is None:      # tramo de popa: babor (x_hi -> popa) + estribor (popa -> x_hi)
            pp = [p for p in port if p.x <= x_hi][::-1]
            ss = [p for p in stbd if p.x <= x_hi]
            return pp + ss[1:]
        if x_lo is not None and x_hi is None:      # tramo de proa: estribor (x_lo -> proa) + babor (proa -> x_lo)
            ss = [p for p in stbd if p.x >= x_lo]
            pp = [p for p in port if p.x >= x_lo][::-1]
            return ss + pp[1:]
        raise ValueError('tramo no soportado')


# =============================================================================================
# Mallas
# =============================================================================================
def build_hull(cas, M, coll, NT=30):
    """Casco exterior (forro), partido en la línea de pintura: rojo abajo, azul arriba."""
    import bmesh, bpy
    from .propulsion import hull_recess_z
    mb = MB()
    rows = []
    ths = [(math.pi / 2) * (k / NT) ** 1.45 for k in range(NT + 1)]
    for x in cas.stations:
        pts = [cas.section_pt(x, th) for th in ths]
        port = [(x, y, hull_recess_z(x, y, z)) for (y, z) in pts][::-1]
        stbd = [(x, -y, hull_recess_z(x, y, z)) for (y, z) in pts][1:]
        rows.append(mb.vs(port + stbd))
    mb.grid(rows, 0, flip=True)
    ob = mb.to_object('Casco_Forro', [M['casco'], M['fondo']], coll, smooth=None, uv_scale=1.0)
    # cortar en la línea de pintura y asignar material por altura
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, P.Z_PINTURA), plane_no=(0, 0, 1))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for f in bm.faces:
        f.material_index = 1 if f.calc_center_median().z < P.Z_PINTURA else 0
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(50))
    except Exception:
        pass
    _uv_project_side(me)
    return ob


def _uv_project_side(me):
    """UV del forro: u = x, v = z (proyección lateral, adecuada para la textura enlosable)."""
    uvl = me.uv_layers.active or me.uv_layers.new(name='UVMap')
    data = []
    for li, lp in enumerate(me.loops):
        co = me.vertices[lp.vertex_index].co
        data.extend((co.x, co.z + abs(co.y) * 0.3))
    uvl.data.foreach_set('uv', data)


def build_bulwark_and_deck(cas, M, coll):
    """Amurada (cara exterior, interior y canto), regala redondeada y cubierta principal con bombeo."""
    mb = MB()            # amurada
    T = P.T_AMURADA
    out_rows, in_rows, deck_rows = [], [], []
    rail_pts_p, rail_pts_s = [], []
    xs = cas.stations
    for x in xs:
        zd, zr, B = cas.z_deck(x), cas.z_rail(x), cas.B(x)
        zr = max(zr, zd + 0.05)
        prow_o, prow_i = [], []
        for side in (1, -1):
            nx, ny = cas.normal2d(x, side)
            y_bot = side * B
            yt = cas.half_breadth(x, zr) or 0.0
            # cara exterior: de cubierta a regala (con 3 niveles para el retranqueo de popa)
            ring_o, ring_i = [], []
            for k in range(4):
                z = zd - 0.02 + (zr - zd + 0.02) * k / 3
                yy = cas.half_breadth(x, max(z, zd)) or 0.0
                ring_o.append(Vector((x, side * yy, z)))
                ring_i.append(Vector((x - nx * T, side * yy - ny * T, z)))
            prow_o.append(ring_o)
            prow_i.append(ring_i)
            (rail_pts_p if side > 0 else rail_pts_s).append(
                Vector((x - nx * T * 0.5, side * yt - ny * T * 0.5, zr)))
        out_rows.append(prow_o)
        in_rows.append(prow_i)
    # tiras: babor y estribor por separado (se unen en los extremos porque B = 0 allí)
    for si in (0, 1):
        R_o = [mb.vs(r[si]) for r in out_rows]
        R_i = [mb.vs(r[si]) for r in in_rows]
        flip = (si == 1)
        mb.grid(R_o, 0, flip=flip)
        mb.grid(R_i, 0, flip=not flip)
        # canto superior
        tops = [[ro[-1], ri[-1]] for ro, ri in zip(R_o, R_i)]
        mb.grid(tops, 0, flip=flip)
    amurada = mb.to_object('Amurada', [M['azul']], coll, smooth=40)
    # regala (tapa redondeada) - lazo cerrado
    mb2 = MB()
    loop = rail_pts_p + rail_pts_s[::-1][1:-1]
    loop = resample(loop, 0.12)
    mb2.tube(loop, 0.10, 0, segs=10, closed=True, up=(0, 0, 1))
    regala = mb2.to_object('Regala', [M['azul']], coll, smooth=60)
    # cubierta principal (bajo la caseta también)
    mb3 = MB()
    NC = 14
    for x in xs:
        zd = cas.z_deck(x)
        B = cas.B(x)
        nx, ny = cas.normal2d(x, 1)
        xi = x - nx * T
        yi = max(0.0, B - ny * T)
        row = []
        for k in range(NC + 1):
            y = yi * (1 - 2 * k / NC)
            z = zd + P.BOMBEO * (1 - (y / yi) ** 2 if yi > 1e-6 else 0)
            row.append((xi, y, z))
        deck_rows.append(mb3.vs(row))
    mb3.grid(deck_rows, 0, flip=False)
    cubierta = mb3.to_object('Cubierta_Principal', [M['cubierta']], coll, smooth=None, uv_scale=1.0)
    return amurada, regala, cubierta


def build_skeg(M, coll):
    mb = MB()
    t = P.SKEG['espesor'] / 2
    # polígono en el plano XZ -> prisma en Y (marco local: u = x, v = z, w = y)
    Mx = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    poly = P.SKEG['pts']
    mb.prism(poly, -t, t, 0, Mx)
    ob = mb.to_object('Skeg', [M['fondo']], coll, smooth=35)
    from .geo import apply_bevel
    apply_bevel(ob, 0.12, 3)
    return ob


def build_bilge_keels(cas, M, coll):
    mb = MB()
    q = P.QUILLA_BALANCE
    n = 60
    for side in (1, -1):
        prev = None
        for k in range(n + 1):
            x = q['x0'] + (q['x1'] - q['x0']) * k / n
            p, nrm = cas.surface_frame(x, q['z'], side)
            d = (nrm + Vector((0, 0, -0.9))).normalized()
            fade = min(1.0, (x - q['x0']) / 1.2, (q['x1'] - x) / 1.2)
            h = q['alto'] * max(0.08, fade)
            a = p - nrm * 0.03
            b = p + d * h
            cur = (a, b)
            if prev:
                mb.box_pts((prev[0] + prev[1]) / 2, (cur[0] + cur[1]) / 2, 0.035, h, 0, up=tuple(d))
            prev = cur
    return mb.to_object('Quillas_Balance', [M['fondo']], coll, smooth=None)


def build_skid(M, coll):
    mb = MB()
    pt = P.PATIN
    w, e = pt['ancho'], pt['espesor']
    for (a, b) in (pt['pata_popa'], pt['pata_proa']):
        mb.box_pts((a[0], 0, a[1] + 0.3), (b[0], 0, b[1] + w / 2), e, w, 0, up=(0, 1, 0))
    x0 = pt['pata_popa'][1][0] - 0.25
    x1 = pt['pata_proa'][1][0] + 0.25
    mb.box(((x0 + x1) / 2, 0, P.Z_FONDO + 0.14), (x1 - x0, e * 1.2, 0.28), 0)
    return mb.to_object('Patin_Proteccion_Propulsores', [M['fondo']], coll, smooth=None)
