# -*- coding: utf-8 -*-
"""
geo.py - Utilidades de geometría para el generador del CERRO PANDO.

MB (mesh builder) acumula vértices/caras/material por cara y produce objetos de Blender.
Todas las medidas en metros. Sin dependencias externas (solo bpy, bmesh, mathutils, math).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

TAU = 2.0 * math.pi


def V(p):
    return p if isinstance(p, Vector) else Vector((float(p[0]), float(p[1]), float(p[2])))


# ---------------------------------------------------------------------------------------------
# Constructor de mallas
# ---------------------------------------------------------------------------------------------
class MB:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.mats = []
        self.uvs = []          # por cara: lista de (u, v) o None (UV automática por proyección)

    # --- vértices ---------------------------------------------------------------------------
    def v(self, p):
        self.verts.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.verts) - 1

    def vs(self, pts):
        i0 = len(self.verts)
        for p in pts:
            self.verts.append((float(p[0]), float(p[1]), float(p[2])))
        return list(range(i0, len(self.verts)))

    # --- caras ------------------------------------------------------------------------------
    def f(self, idx, mat=0, uv=None):
        out, ouv = [], []
        for k, i in enumerate(idx):
            if not out or out[-1] != i:
                out.append(i)
                if uv is not None:
                    ouv.append(uv[k])
        if len(out) > 1 and out[0] == out[-1]:
            out.pop()
            if uv is not None:
                ouv.pop()
        if len(set(out)) < 3:
            return
        self.faces.append(out)
        self.mats.append(mat)
        self.uvs.append(ouv if uv is not None else None)

    def grid(self, rows, mat=0, close_u=False, flip=False, uvrows=None):
        """rows: lista de filas (listas de índices de vértices de igual longitud)."""
        nr = len(rows)
        nc = len(rows[0])
        for i in range(nr - 1):
            a, b = rows[i], rows[i + 1]
            rng = range(nc) if close_u else range(nc - 1)
            for j in rng:
                j2 = (j + 1) % nc
                q = [a[j], a[j2], b[j2], b[j]]
                uv = None
                if uvrows is not None:
                    ua, ub = uvrows[i], uvrows[i + 1]
                    uv = [ua[j], ua[j2], ub[j2], ub[j]]
                if flip:
                    q = q[::-1]
                    uv = uv[::-1] if uv else None
                self.f(q, mat, uv)

    def fan(self, ring, center_pt, mat=0, flip=False):
        c = self.v(center_pt)
        n = len(ring)
        for j in range(n):
            t = [ring[j], ring[(j + 1) % n], c]
            self.f(t[::-1] if flip else t, mat)

    def ngon(self, idx, mat=0, flip=False):
        self.f(idx[::-1] if flip else idx, mat)

    def merge(self, other, matmap=None):
        off = len(self.verts)
        self.verts.extend(other.verts)
        for fc, m, uv in zip(other.faces, other.mats, other.uvs):
            self.faces.append([i + off for i in fc])
            self.mats.append(matmap[m] if matmap else m)
            self.uvs.append(uv)

    def transform(self, M, start=0):
        for i in range(start, len(self.verts)):
            p = M @ Vector(self.verts[i])
            self.verts[i] = (p.x, p.y, p.z)

    def empty(self):
        return len(self.faces) == 0

    # --- primitivas -------------------------------------------------------------------------
    def box(self, c, size, mat=0, M=None):
        """Caja centrada en c (local) de tamaño size; M: matriz opcional aplicada después."""
        cx, cy, cz = c
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        pts = [(cx - sx, cy - sy, cz - sz), (cx + sx, cy - sy, cz - sz), (cx + sx, cy + sy, cz - sz),
               (cx - sx, cy + sy, cz - sz), (cx - sx, cy - sy, cz + sz), (cx + sx, cy - sy, cz + sz),
               (cx + sx, cy + sy, cz + sz), (cx - sx, cy + sy, cz + sz)]
        if M is not None:
            pts = [M @ Vector(p) for p in pts]
        i = self.vs(pts)
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.f([i[k] for k in q], mat)
        return i

    def box_pts(self, p0, p1, w, h, mat=0, up=(0, 0, 1)):
        """Barra de sección rectangular w x h entre dos puntos (eje p0->p1)."""
        p0, p1 = V(p0), V(p1)
        t = (p1 - p0)
        L = t.length
        if L < 1e-9:
            return
        t.normalize()
        u = V(up)
        if abs(u.dot(t)) > 0.95:
            u = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        n = (u - t * u.dot(t)).normalized()
        b = t.cross(n)
        M = Matrix((
            (b.x, n.x, t.x, p0.x), (b.y, n.y, t.y, p0.y), (b.z, n.z, t.z, p0.z), (0, 0, 0, 1)))
        self.box((0, 0, L / 2), (w, h, L), mat, M)

    def prism(self, poly, z0, z1, mat=0, M=None, mat_side=None, cap=True):
        """Prisma de un polígono 2D (u, v) entre w=z0 y w=z1 en el marco local M (u->X, v->Y, w->Z)."""
        M = M or Matrix.Identity(4)
        n = len(poly)
        # orientación antihoraria
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        if area < 0:
            poly = poly[::-1]
        bot = self.vs([M @ Vector((p[0], p[1], z0)) for p in poly])
        top = self.vs([M @ Vector((p[0], p[1], z1)) for p in poly])
        ms = mat if mat_side is None else mat_side
        if cap:
            self.f(bot[::-1], mat)
            self.f(top, mat)
        for j in range(n):
            j2 = (j + 1) % n
            self.f([bot[j], bot[j2], top[j2], top[j]], ms)
        return bot, top

    def lathe(self, prof, segs=24, mat=0, M=None, mats=None, a0=0.0, a1=TAU, cap_axis=True):
        """Sólido de revolución alrededor del eje Z local. prof: [(r, z), ...] de abajo arriba."""
        M = M or Matrix.Identity(4)
        full = abs((a1 - a0) - TAU) < 1e-6
        ns = segs if full else segs + 1
        rows = []
        for (r, z) in prof:
            if r < 1e-7:
                rows.append([self.v(M @ Vector((0, 0, z)))] * ns)
            else:
                rows.append(self.vs([M @ Vector((r * math.cos(a0 + (a1 - a0) * k / segs),
                                                  r * math.sin(a0 + (a1 - a0) * k / segs), z))
                                     for k in range(ns)]))
        for i in range(len(rows) - 1):
            m = mats[i] if mats else mat
            for j in range(segs):
                j2 = (j + 1) % ns if full else j + 1
                self.f([rows[i][j], rows[i][j2], rows[i + 1][j2], rows[i + 1][j]], m)
        return rows

    def cyl(self, p0, p1, r, mat=0, segs=16, caps=True, r1=None, mat_cap=None):
        p0, p1 = V(p0), V(p1)
        t = p1 - p0
        L = t.length
        if L < 1e-9:
            return
        M = frame_z(p0, t)
        r1 = r if r1 is None else r1
        prof = [(0, 0), (r, 0), (r1, L), (0, L)] if caps else [(r, 0), (r1, L)]
        mats = None
        if caps and mat_cap is not None:
            mats = [mat_cap, mat, mat_cap]
        self.lathe(prof, segs, mat, M, mats)

    def sphere(self, c, r, mat=0, segs=16, rings=8, M=None):
        prof = [(r * math.sin(math.pi * k / rings), -r * math.cos(math.pi * k / rings)) for k in range(rings + 1)]
        T = Matrix.Translation(V(c))
        self.lathe(prof, segs, mat, (M or Matrix.Identity(4)) @ T if M else T)

    def torus(self, c, R, r, mat=0, segs=32, rsegs=10, M=None, mats_fn=None):
        """Toro con eje Z local; mats_fn(k) -> material por segmento mayor (bandas del salvavidas)."""
        M = (M or Matrix.Identity(4)) @ Matrix.Translation(V(c))
        rings = []
        for k in range(segs):
            a = TAU * k / segs
            ca, sa = math.cos(a), math.sin(a)
            ring = []
            for j in range(rsegs):
                b = TAU * j / rsegs
                rr = R + r * math.cos(b)
                ring.append(self.v(M @ Vector((rr * ca, rr * sa, r * math.sin(b)))))
            rings.append(ring)
        for k in range(segs):
            m = mats_fn(k) if mats_fn else mat
            a, b2 = rings[k], rings[(k + 1) % segs]
            for j in range(rsegs):
                j2 = (j + 1) % rsegs
                self.f([a[j], b2[j], b2[j2], a[j2]], m)

    def tube(self, pts, r, mat=0, segs=12, closed=False, caps='flat', up=None, uv=False, uv_len=None,
             mat_cap=None):
        """Barrido de sección circular a lo largo de una polilínea.
        r: escalar o lista por punto. up: vector 'arriba' fijo (marcos sin torsión para trayectorias casi
        horizontales); si es None se usa transporte paralelo. caps: 'flat' | 'round' | None."""
        P = [V(p) for p in pts]
        n = len(P)
        if n < 2:
            return None
        R = r if isinstance(r, (list, tuple)) else [r] * n
        T, N, B = frames(P, closed, up)
        rows = []
        uvrows = []
        s = 0.0
        L_tot = sum((P[i + 1] - P[i]).length for i in range(n - 1)) + ((P[0] - P[-1]).length if closed else 0)
        nk = segs + 1 if uv else segs       # con UV se duplica la costura (u = 0 y u = 1)
        for i in range(n):
            if i > 0:
                s += (P[i] - P[i - 1]).length
            ring = []
            for k in range(nk):
                a = TAU * k / segs
                ring.append(P[i] + (N[i] * math.cos(a) + B[i] * math.sin(a)) * R[i])
            rows.append(self.vs(ring))
            if uv:
                vv = s / (uv_len or L_tot)
                uvrows.append([(k / segs, vv) for k in range(nk)])
        if closed:
            rows.append(rows[0])
            if uv:
                uvrows.append([(k / segs, L_tot / (uv_len or L_tot)) for k in range(nk)])
        self.grid(rows, mat, close_u=not uv, uvrows=uvrows if uv else None)
        if uv:
            rows = [r[:segs] for r in rows]
        mc = mat if mat_cap is None else mat_cap
        if not closed and caps:
            for end, sign in ((0, -1), (n - 1, 1)):
                ring = rows[end]
                if caps == 'round':
                    prev = ring
                    nr = 4
                    for q in range(1, nr + 1):
                        ang = (math.pi / 2) * q / nr
                        rr = R[end] * math.cos(ang)
                        off = T[end] * (sign * R[end] * math.sin(ang))
                        if q == nr:
                            c = self.v(P[end] + off)
                            for k in range(segs):
                                t3 = [prev[k], prev[(k + 1) % segs], c]
                                self.f(t3 if sign > 0 else t3[::-1], mc)
                        else:
                            cur = self.vs([P[end] + off + (N[end] * math.cos(TAU * k / segs) +
                                                            B[end] * math.sin(TAU * k / segs)) * rr
                                           for k in range(segs)])
                            for k in range(segs):
                                k2 = (k + 1) % segs
                                q4 = [prev[k], prev[k2], cur[k2], cur[k]]
                                self.f(q4 if sign > 0 else q4[::-1], mc)
                            prev = cur
                else:
                    self.fan(ring, P[end], mc, flip=(sign < 0))
        return rows

    def skin(self, rings, mat=0, close_rings=True, cap0=False, cap1=False):
        """Une anillos (listas de puntos de igual longitud)."""
        rows = [self.vs(r) for r in rings]
        self.grid(rows, mat, close_u=close_rings)
        if cap0:
            self.f(rows[0][::-1], mat)
        if cap1:
            self.f(rows[-1], mat)
        return rows

    # --- salida -----------------------------------------------------------------------------
    def to_object(self, name, mats, coll, smooth=None, origin=None, uv_scale=1.0, merge_dist=1e-5,
                  parent=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        for m in mats:
            me.materials.append(m)
        if self.faces:
            me.polygons.foreach_set('material_index', self.mats)
        # UV: explícitas por cara o proyección por eje dominante (1 unidad UV = 1/uv_scale m)
        uvl = me.uv_layers.new(name='UVMap')
        loops_uv = []
        co = self.verts
        for pi, poly in enumerate(me.polygons):
            uv = self.uvs[pi]
            if uv is not None and len(uv) == poly.loop_total:
                loops_uv.extend(uv)
                continue
            nrm = poly.normal
            ax = max(range(3), key=lambda k: abs(nrm[k]))
            for li in range(poly.loop_start, poly.loop_start + poly.loop_total):
                p = co[me.loops[li].vertex_index]
                if ax == 0:
                    loops_uv.append((p[1] * uv_scale, p[2] * uv_scale))
                elif ax == 1:
                    loops_uv.append((p[0] * uv_scale, p[2] * uv_scale))
                else:
                    loops_uv.append((p[0] * uv_scale, p[1] * uv_scale))
        flat = [c for uv in loops_uv for c in uv]
        if len(flat) == len(me.loops) * 2:
            uvl.data.foreach_set('uv', flat)
        if merge_dist:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge_dist)
            bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges)
            bm.to_mesh(me)
            bm.free()
        me.validate(clean_customdata=False)
        if smooth:
            try:
                me.shade_smooth()
                me.set_sharp_from_angle(angle=math.radians(smooth))
            except Exception:
                for p in me.polygons:
                    p.use_smooth = True
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        if origin is not None:
            o = V(origin)
            me.transform(Matrix.Translation(-o))
            ob.location = o
        if parent is not None:
            ob.parent = parent
            ob.matrix_parent_inverse = parent.matrix_world.inverted()
        return ob


# ---------------------------------------------------------------------------------------------
# Marcos y curvas
# ---------------------------------------------------------------------------------------------
def frame_z(p0, t):
    """Matriz cuyo eje Z local apunta según t, con origen en p0."""
    t = V(t).normalized()
    a = Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))
    x = a.cross(t).normalized()
    y = t.cross(x)
    p0 = V(p0)
    return Matrix(((x.x, y.x, t.x, p0.x), (x.y, y.y, t.y, p0.y), (x.z, y.z, t.z, p0.z), (0, 0, 0, 1)))


def frame_axes(origin, xaxis, zaxis):
    x = V(xaxis).normalized()
    z = V(zaxis)
    z = (z - x * z.dot(x)).normalized()
    y = z.cross(x)
    o = V(origin)
    return Matrix(((x.x, y.x, z.x, o.x), (x.y, y.y, z.y, o.y), (x.z, y.z, z.z, o.z), (0, 0, 0, 1)))


def frames(P, closed=False, up=None):
    n = len(P)
    T = []
    for i in range(n):
        if closed:
            t = P[(i + 1) % n] - P[(i - 1) % n]
        else:
            t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        if t.length < 1e-12:
            t = T[-1] if T else Vector((1, 0, 0))
        T.append(t.normalized())
    if up is not None:
        u = V(up)
        N, B = [], []
        for t in T:
            nn = u - t * u.dot(t)
            if nn.length < 1e-6:
                nn = Vector((1, 0, 0)) - t * t.x
            nn.normalize()
            N.append(nn)
            B.append(t.cross(nn))
        return T, N, B
    t0 = T[0]
    a = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    N = [(a - t0 * a.dot(t0)).normalized()]
    for i in range(1, n):
        ni = N[-1] - T[i] * N[-1].dot(T[i])
        if ni.length < 1e-9:
            ni = N[-1]
        N.append(ni.normalized())
    if closed:
        ne = N[-1] - T[0] * N[-1].dot(T[0])
        ne.normalize()
        ang = math.atan2(T[0].dot(ne.cross(N[0])), ne.dot(N[0]))
        for i in range(n):
            q = Matrix.Rotation(-ang * i / n, 3, T[i])
            N[i] = (q @ N[i]).normalized()
    B = [T[i].cross(N[i]) for i in range(n)]
    return T, N, B


def fillet(pts, rad, n=8):
    """Redondea las esquinas de una polilínea abierta con arcos (Bézier cuadrática)."""
    P = [V(p) for p in pts]
    if len(P) < 3:
        return P
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        d1, d2 = (a - b), (c - b)
        r = min(rad, d1.length * 0.45, d2.length * 0.45)
        if r < 1e-6 or d1.length < 1e-9 or d2.length < 1e-9:
            out.append(b)
            continue
        p0 = b + d1.normalized() * r
        p2 = b + d2.normalized() * r
        for k in range(n + 1):
            t = k / n
            out.append(p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p2 * t * t)
    out.append(P[-1])
    return out


def resample(pts, step):
    P = [V(p) for p in pts]
    L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + (P[i] - P[i - 1]).length)
    tot = L[-1]
    n = max(2, int(math.ceil(tot / step)) + 1)
    out = []
    j = 0
    for k in range(n):
        s = tot * k / (n - 1)
        while j < len(P) - 2 and L[j + 1] < s:
            j += 1
        seg = L[j + 1] - L[j]
        t = 0 if seg < 1e-12 else (s - L[j]) / seg
        out.append(P[j].lerp(P[j + 1], t))
    return out


def polyline_length(pts):
    return sum((V(pts[i + 1]) - V(pts[i])).length for i in range(len(pts) - 1))


def interp(xs, ys, x):
    """Interpolación lineal por tramos (xs crecientes), con extrapolación constante."""
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    t = (x - xs[lo]) / (xs[hi] - xs[lo])
    return ys[lo] + (ys[hi] - ys[lo]) * t


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------------------------------------
# Texto y formas 2D (curvas de Blender convertidas a malla)
# ---------------------------------------------------------------------------------------------
_FONTS = {}


def font(path):
    if path in _FONTS:
        return _FONTS[path]
    f = None
    try:
        import os
        if path and os.path.exists(path):
            f = bpy.data.fonts.load(path, check_existing=True)
    except Exception:
        f = None
    _FONTS[path] = f
    return f


def _curve_to_mesh_data(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    verts = [tuple(v.co) for v in me.vertices]
    faces = [tuple(p.vertices) for p in me.polygons]
    bpy.data.meshes.remove(me)
    return verts, faces


def text_mesh(body, font_path=None, size=1.0, extrude=0.0, align='CENTER', valign='BOTTOM', shear=0.0,
              spacing=1.0):
    """Devuelve (verts, faces) del texto en el plano XY local (X = lectura, Y = arriba)."""
    cu = bpy.data.curves.new('tmp_txt', 'FONT')
    cu.body = body
    f = font(font_path)
    if f is not None:
        cu.font = f
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = valign
    cu.shear = shear
    cu.space_character = spacing
    cu.resolution_u = 3
    cu.fill_mode = 'BOTH'
    ob = bpy.data.objects.new('tmp_txt', cu)
    bpy.context.scene.collection.objects.link(ob)
    verts, faces = _curve_to_mesh_data(ob)
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return verts, faces


def shape_mesh(loops, extrude=0.0):
    """Polígonos 2D (con agujeros por regla par-impar) -> (verts, faces) mediante una curva rellena."""
    cu = bpy.data.curves.new('tmp_shape', 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    cu.extrude = extrude
    for L in loops:
        sp = cu.splines.new('POLY')
        sp.points.add(len(L) - 1)
        for i, (x, y) in enumerate(L):
            sp.points[i].co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new('tmp_shape', cu)
    bpy.context.scene.collection.objects.link(ob)
    verts, faces = _curve_to_mesh_data(ob)
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return verts, faces


def add_flat(mb, data, mapfn, mat):
    """Añade (verts, faces) 2D/3D locales transformando cada vértice con mapfn((x, y, z)) -> Vector."""
    verts, faces = data
    idx = mb.vs([mapfn(v) for v in verts])
    for fc in faces:
        mb.f([idx[i] for i in fc], mat)


def apply_bevel(ob, width, segments=2, angle_deg=30, only_mod=None):
    """Aplica un modificador Bevel (por ángulo) sobre la malla del objeto (sin depender del contexto)."""
    md = ob.modifiers.new('bevel_tmp', 'BEVEL')
    md.width = width
    md.segments = segments
    md.limit_method = 'ANGLE'
    md.angle_limit = math.radians(angle_deg)
    md.harden_normals = False
    try:
        md.miter_outer = 'MITER_ARC'
    except Exception:
        pass
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    ob.modifiers.remove(md)
    old = ob.data
    ob.data = me
    me.name = old.name
    bpy.data.meshes.remove(old)
    return ob
