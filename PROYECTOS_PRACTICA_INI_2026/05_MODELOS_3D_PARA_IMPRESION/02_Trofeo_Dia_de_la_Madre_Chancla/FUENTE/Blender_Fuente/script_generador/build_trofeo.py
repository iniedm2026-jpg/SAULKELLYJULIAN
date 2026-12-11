# -*- coding: utf-8 -*-
"""
Trofeo "La Chancla de Oro" - generador paramétrico para Blender 5.x  (1 BU = 1 mm)
Piezas: 01 Base pedestal | 02 Placa frontal | 03 Columna | 04 Suela chancla | 05 Tira chancla
Uso: blender -b --factory-startup -P build_trofeo.py -- <stl_dir> <blend_path> <render_dir> <outline_json> <params_json> [cams_json]
"""
import bpy, bmesh, math, json, sys, os
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
STL_DIR, BLEND_PATH, RENDER_DIR, OUTLINE_JSON, PARAMS_JSON = argv[:5]
CAMS_JSON = argv[5] if len(argv) > 5 else None
for d in (STL_DIR, os.path.dirname(BLEND_PATH), RENDER_DIR):
    os.makedirs(d, exist_ok=True)
PR = json.load(open(PARAMS_JSON))

FONT_PATH = r"C:\Windows\Fonts\GeorgiaPro-CondBold.ttf"
if not os.path.exists(FONT_PATH):
    FONT_PATH = r"C:\Windows\Fonts\BOD_CB.TTF"

# ---------------------------------------------------------------- parámetros
CLR = 0.20                                   # holgura radial de los conectores (FDM, boquilla 0.4)
S_PX = 130.0 / 470.0                         # mm/píxel de las vistas ortográficas de la chancla (escala base)
IMG_XC, IMG_YC = 155.0, 256.0
BW, BD, BH = PR["base"]["W"], PR["base"]["D"], PR["base"]["H"]
SIG = PR["sole"]["sigma"]                    # factor de escala de la chancla
SOLE_T0 = 5.0                                # espesor de suela antes de escalar
GROOVE_R0, GROOVE_PITCH0, N_GROOVES = 1.2, 5.0, 26
COL = PR["column"]
PLQ = PR["plaque"]

# ---------------------------------------------------------------- escena
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 0.001
scene.unit_settings.length_unit = 'MILLIMETERS'

def link(ob):
    scene.collection.objects.link(ob)
    return ob

def bm_to_obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me))

def loft(name, rings, triangulate_caps=True):
    """rings: lista de arrays (n,3); un ring de 1 punto actúa como polo."""
    bm = bmesh.new()
    vr = [[bm.verts.new(tuple(p)) for p in r] for r in rings]
    for a, b in zip(vr[:-1], vr[1:]):
        if len(a) == 1 and len(b) > 1:
            n = len(b)
            for j in range(n): bm.faces.new((a[0], b[(j + 1) % n], b[j]))
        elif len(b) == 1 and len(a) > 1:
            n = len(a)
            for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[0]))
        else:
            n = len(a); assert n == len(b)
            for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    caps = []
    if len(vr[0]) > 1: caps.append(bm.faces.new(vr[0][::-1]))
    if len(vr[-1]) > 1: caps.append(bm.faces.new(vr[-1]))
    if triangulate_caps and caps:
        bmesh.ops.triangulate(bm, faces=caps, quad_method='BEAUTY', ngon_method='BEAUTY')
    return bm_to_obj(name, bm)

def ring_xy(pts2d, z):
    p = np.asarray(pts2d, float)
    return np.column_stack([p[:, 0], p[:, 1], np.full(len(p), z)])

def rrect(hw, hd, r, k=6):
    pts = []
    for cx, cy, a0 in ((hw - r, hd - r, 0), (-hw + r, hd - r, 90), (-hw + r, -hd + r, 180), (hw - r, -hd + r, 270)):
        for i in range(k + 1):
            a = math.radians(a0 + 90.0 * i / k)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def circle(R, n=64, xf=None):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = R * math.cos(a), R * math.sin(a)
        if xf is not None and x > xf: x = xf      # perfil en "D" (cara plana anti-giro)
        pts.append((x, y))
    return pts

def box(name, mn, mx):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector([mn[i] + (v.co[i] + 0.5) * (mx[i] - mn[i]) for i in range(3)])
    return bm_to_obj(name, bm)

def cyl(name, r1, r2, p0, p1, seg=48):
    p0, p1 = Vector(p0), Vector(p1)
    axis = p1 - p0
    q = axis.normalized().to_track_quat('Z', 'X')
    M = Matrix.Translation(p0) @ q.to_matrix().to_4x4()
    rings = [ring_xy(circle(r1, seg), 0.0), ring_xy(circle(r2, seg), axis.length)]
    rings = [np.array([M @ Vector(p) for p in r]) for r in rings]
    return loft(name, rings)

def pin(name, r, z_top, z_bot, x, y, cham=0.4, seg=40):
    rings = [ring_xy(circle(r, seg), z_top), ring_xy(circle(r, seg), z_bot + cham), ring_xy(circle(r - cham, seg), z_bot)]
    for rr in rings: rr[:, 0] += x; rr[:, 1] += y
    return loft(name, rings)

def cleanup(ob, dist=1e-4):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=dist)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()

def boolean(target, operands, op, solver='MANIFOLD', use_self=False):
    if not isinstance(operands, (list, tuple)): operands = [operands]
    mod = target.modifiers.new("bool", 'BOOLEAN')
    mod.solver = solver
    mod.operation = op
    if solver == 'EXACT':
        mod.use_self = use_self
        mod.use_hole_tolerant = True
    coll = None
    if len(operands) == 1:
        mod.operand_type = 'OBJECT'; mod.object = operands[0]
    else:
        coll = bpy.data.collections.new("tmp_ops")
        scene.collection.children.link(coll)
        for o in operands: coll.objects.link(o)
        mod.operand_type = 'COLLECTION'; mod.collection = coll
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(target.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    target.modifiers.clear()
    old = target.data; target.data = me; bpy.data.meshes.remove(old)
    for o in operands:
        bpy.data.objects.remove(o, do_unlink=True)
    if coll: bpy.data.collections.remove(coll)
    return target

def report(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(signed=True)
    shells = len(bm.verts) and count_shells(bm)
    print("[CHECK] %-22s verts=%7d tris~%7d no-manifold=%d cuerpos=%d volumen=%.1f cm3" %
          (ob.name, len(bm.verts), sum(len(f.verts) - 2 for f in bm.faces), nm, shells, vol / 1000))
    bm.free()
    return nm, vol, shells

def count_shells(bm):
    bm.verts.ensure_lookup_table()
    seen = set(); n = 0
    for v in bm.verts:
        if v.index in seen: continue
        n += 1; stack = [v]
        while stack:
            w = stack.pop()
            if w.index in seen: continue
            seen.add(w.index)
            for e in w.link_edges:
                o = e.other_vert(w)
                if o.index not in seen: stack.append(o)
    return n

def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)

def scale_obj(ob, s):
    ob.data.transform(Matrix.Diagonal((s, s, s, 1.0))); ob.data.update()

# ================================================================ 01 BASE
PLQ_W, PLQ_H, PLQ_ZC = PLQ["w"], PLQ["h"], PLQ["zc"]
POCKET_D = 2.5
def build_base():
    hx, hy = BW / 2, BD / 2
    bx, by = hx - 3.5, hy - 3.5                      # cuerpo
    R = []
    def ring(z, a, b, r): R.append(ring_xy(rrect(a, b, r), z))
    ring(0.0, hx, hy, 2.5); ring(5.6, hx, hy, 2.5); ring(6.4, hx - 0.8, hy - 0.8, 2.0)          # zócalo + chaflán
    ring(6.4, hx - 1.6, hy - 1.6, 2.0); ring(8.2, hx - 1.6, hy - 1.6, 2.0)                       # segundo escalón
    ring(9.4, bx + 0.6, by + 0.6, 1.6); ring(10.0, bx, by, 1.5)
    ring(BH - 5.0, bx, by, 1.5); ring(BH - 3.8, bx + 1.6, by + 1.6, 1.8)                        # bisel bajo cornisa
    ring(BH - 3.8, hx - 0.5, hy - 0.5, 2.2); ring(BH - 0.6, hx - 0.5, hy - 0.5, 2.2)             # cornisa
    ring(BH, hx - 1.1, hy - 1.1, 1.8)
    base = loft("01_Base_Pedestal", R)
    z0, z1 = 10.0 + 3.0, BH - 5.0 - 3.0
    cut = [
        box("panel_izq", (-bx - 1.0, -by + 3.0, z0), (-bx + 0.8, by - 3.0, z1)),
        box("panel_der", (bx - 0.8, -by + 3.0, z0), (bx + 1.0, by - 3.0, z1)),
        box("panel_tras", (-bx + 3.0, by - 0.8, z0), (bx - 3.0, by + 1.0, z1)),
        box("hueco_placa", (-PLQ_W / 2, -by - 1.0, PLQ_ZC - PLQ_H / 2), (PLQ_W / 2, -by + POCKET_D, PLQ_ZC + PLQ_H / 2)),
    ]
    boolean(base, cut, 'DIFFERENCE')
    yb = -by + POCKET_D
    px = PLQ_W / 2 - 11.0
    add = [cyl("perno_placa_izq", 2.0, 1.75, (-px, yb + 0.5, PLQ_ZC), (-px, yb - 1.8, PLQ_ZC), 40),
           cyl("perno_placa_der", 2.0, 1.75, (px, yb + 0.5, PLQ_ZC), (px, yb - 1.8, PLQ_ZC), 40),
           loft("espiga_D", [ring_xy(circle(7.0, 72, 5.3), BH - 0.5), ring_xy(circle(7.0, 72, 5.3), BH + 8.3),
                             ring_xy(circle(6.2, 72, 4.5), BH + 9.0)])]
    boolean(base, add, 'UNION')
    return base

# ================================================================ 03 COLUMNA (local: z=0 apoyada sobre la base)
def column_profile():
    Rp, R1, R2, Rs = COL["R_plinth"], COL["R_torus1"], COL["R_torus2"], COL["R_shaft"]
    P = [(Rp - 0.7, 0.0), (Rp, 0.7), (Rp, 6.3), (Rp - 0.7, 7.0)]
    def torus(rmax, zb, rho, n=16):
        rc, zc = rmax - rho, zb + rho
        out = [(rc + 0.414 * rho, zb)]                       # arranque a 45º: imprimible sin soportes
        for i in range(n + 1):
            a = math.radians(-45 + 135.0 * i / n)
            out.append((rc + rho * math.cos(a), zc + rho * math.sin(a)))
        return out
    P += torus(R1, 7.0, 3.5)                                 # toro inferior  z 7.0 - 14.0
    rs0 = R1 - 3.5 - 1.2
    P += [(rs0, 14.0), (rs0, 14.6)]
    for i in range(1, 11):                                   # escocia z 14.6 - 17.0
        t = i / 10.0
        P.append((rs0 - 0.6 * t - 1.0 * math.sin(math.pi * t), 14.6 + 2.4 * t))
    P += torus(R2, 17.0, 2.5)                                # toro superior z 17.0 - 22.0
    rf = R2 - 2.5 - 0.6
    P += [(rf, 22.0), (rf, 22.6)]
    for i in range(1, 9):                                    # apófige hasta el fuste
        a = math.radians(90 * i / 8)
        P.append((Rs + (rf - Rs) * (1 - math.sin(a)), 22.6 + 1.8 * (1 - math.cos(a))))
    return P

def build_column():
    NSEG, NFL = 216, 12
    Rs = COL["R_shaft"]
    prof = column_profile()
    z_s0 = prof[-1][1]
    sector_arc = 2 * math.pi * Rs / NFL
    hw, depth = 0.36 * sector_arc, 0.095 * Rs                # ancho/profundidad de estría
    rr = (hw * hw + depth * depth) / (2 * depth); c = rr - depth
    z_e = z_s0 + 0.8 + hw
    th = np.linspace(0, 2 * np.pi, NSEG, endpoint=False)
    sector = 2 * np.pi / NFL
    rel = (th + sector / 2) % sector - sector / 2
    x_arc = Rs * rel
    rings = [np.array([[0.0, 0.0, 0.0]])]
    for r, z in prof[:-1]:
        rings.append(np.column_stack([r * np.cos(th), r * np.sin(th), np.full(NSEG, z)]))
    ztop = 140.0
    zs = list(np.arange(z_s0, z_e + 0.6, 0.2)) + list(np.arange(z_e + 0.6, ztop, 1.5)) + [ztop]
    for z in zs:
        dz = max(0.0, z_e - z)
        d = np.sqrt(np.maximum(0.0, rr * rr - x_arc ** 2 - dz * dz)) - c
        r = Rs - np.maximum(0.0, d)
        rings.append(np.column_stack([r * np.cos(th), r * np.sin(th), np.full(NSEG, z)]))
    rings.append(np.array([[0.0, 0.0, ztop]]))
    col = loft("03_Columna", rings)
    hole = loft("hueco_D", [ring_xy(circle(7.0 + CLR + 1.2, 72, 5.3 + CLR + 1.2), -1.0),
                            ring_xy(circle(7.0 + CLR, 72, 5.3 + CLR), 0.2),
                            ring_xy(circle(7.0 + CLR, 72, 5.3 + CLR), 9.6),
                            ring_xy(circle(3.0, 72, 2.0), 13.0)])          # techo cónico: sin puentes
    boolean(col, hole, 'DIFFERENCE')
    return col

# ================================================================ 04 SUELA (local: Z=0 plano inferior, +Y hacia la punta)
outline = np.array(json.load(open(OUTLINE_JSON)))

def offset_poly(P, d):
    e_prev = P - np.roll(P, 1, 0); e_next = np.roll(P, -1, 0) - P
    def left(e):
        e = e / np.linalg.norm(e, axis=1)[:, None]
        return np.column_stack([-e[:, 1], e[:, 0]])
    n = left(e_prev) + left(e_next)
    n /= np.linalg.norm(n, axis=1)[:, None]
    return P + d * n

def make_grooves(prefix, s=1.0, ymin=-1e9, ymax=1e9, xlen=80.0, zshift=0.0):
    objs = []
    for i in range(N_GROOVES):
        y = (65.0 - 2.5 - GROOVE_PITCH0 * i) * s
        if ymin <= y <= ymax:
            objs.append(cyl("%s_%02d" % (prefix, i), GROOVE_R0 * s, GROOVE_R0 * s,
                            (-xlen / 2, y, zshift), (xlen / 2, y, zshift), 28))
    return objs

def img2local(x, row):
    return ((x - IMG_XC) * S_PX, (IMG_YC - row) * S_PX)

KNOB_PX = (139.5, 72.0)
LEFT_PX = [(139.5, 74), (137, 88), (132, 100), (118, 109), (104, 119), (91, 129), (80, 140), (71, 153), (65, 167),
           (61.5, 182), (60, 197), (61, 212), (63.5, 227), (68, 243), (74.5, 258), (82, 272), (90.5, 287),
           (100, 301), (109.5, 314), (118, 326), (124.5, 337), (128, 345)]
RIGHT_PX = [(139.5, 74), (140, 88), (141, 100), (146, 110), (153, 120), (163, 132), (172, 144), (181, 157), (188, 170),
            (194, 184), (198.5, 198), (201.5, 212), (203.5, 228), (204, 245), (203.5, 260), (202, 275), (199.5, 290),
            (196, 305), (193, 318), (190.5, 330), (189.5, 338)]
H_ROWS = [72, 84, 95, 105, 115, 125, 140, 155, 170, 185, 200, 215, 230, 245, 260, 275, 290, 305, 320, 335, 350]
H_VALS = [2.4, 4.2, 6.2, 8.8, 10.8, 11.9, 12.4, 12.2, 11.6, 10.8, 9.8, 8.8, 7.4, 6.0, 4.9, 4.1, 3.4, 2.9, 2.6, 2.4, 2.4]

def arm_height(row, side):
    c = np.interp(row, H_ROWS, H_VALS)
    d = 2.2 * smoothstep((row - 84) / 41.0) * (1 - smoothstep((row - 240) / 65.0))
    return c + side * d

def strap_pin_points():                     # ya escaladas (mm reales en la suela)
    return [tuple(SIG * np.array(img2local(*p))) for p in (KNOB_PX, LEFT_PX[-1], RIGHT_PX[-1])]

# sistema local de la suela -> mundo
def sole_matrix():
    s = PR["sole"]
    c, sn = math.cos(math.radians(s["beta"])), math.sin(math.radians(s["beta"]))
    M0 = Matrix(((-1, 0, 0), (0, -c, -sn), (0, -sn, c)))
    g = math.radians(s["gamma"]); Ry = Matrix(((math.cos(g), 0, math.sin(g)), (0, 1, 0), (-math.sin(g), 0, math.cos(g))))
    Rz = Matrix.Rotation(math.radians(s["psi"]), 3, 'Z')
    R = Rz @ M0 @ Ry
    M = R.to_4x4(); M.translation = Vector(s["t"])
    return M
M_SOLE = sole_matrix()

def column_contact_local():
    """punto (X,Y) del plano inferior de la suela por donde pasa el eje de la columna."""
    R = M_SOLE.to_3x3(); t = M_SOLE.translation
    A = np.array([[R[0][0], R[0][1]], [R[1][0], R[1][1]]])
    return tuple(np.linalg.solve(A, -np.array([t.x, t.y])))
XC, YC = column_contact_local()
PEG_R, PEG_LEN = 4.0, 3.6                  # espiga columna -> suela

def build_sole():
    P = outline
    rings = [ring_xy(P, 0.0), ring_xy(P, SOLE_T0 - 0.6), ring_xy(offset_poly(P, 0.6), SOLE_T0)]
    sole = loft("04_Suela_Chancla", rings)
    boolean(sole, make_grooves("ranura"), 'DIFFERENCE')
    scale_obj(sole, SIG)
    T = SOLE_T0 * SIG
    cut = []
    for i, (x, y) in enumerate(strap_pin_points()):              # agujeros pasantes para los pines de la tira
        cut.append(cyl("agujero_tira_%d" % i, 2.0 + CLR, 2.0 + CLR, (x, y, -1.0), (x, y, T + 1.0), 40))
    cut.append(cyl("agujero_columna", PEG_R + CLR, PEG_R + CLR, (XC, YC, -1.0), (XC, YC, PEG_LEN + 0.4), 56))
    boolean(sole, cut, 'DIFFERENCE')
    return sole

def column_cutter():
    """volumen por encima del plano inferior de la suela, con el negativo de su dibujo (escalado)."""
    cutter = box("cutter_suela", (-45, -60, 0.0), (45, 60, 120.0))
    boolean(cutter, make_grooves("ranura_c", SIG, -62, 62, 96.0), 'DIFFERENCE')
    cutter.data.transform(Matrix.Translation((0, 0, -CLR)))      # holgura de asiento
    return cutter

# ================================================================ 05 TIRA
def catmull_rom(pts, n=24):
    P = np.asarray(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)

def resample(path, step):
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    n = max(2, int(cum[-1] / step) + 1)
    t = np.linspace(0, cum[-1], n)
    return np.column_stack([np.interp(t, cum, path[:, k]) for k in range(3)]), t

def build_arm(name, ctrl_px, side, centroid):
    S_up = np.array([0, 0, 1.0])
    pts = [(*img2local(x, row), 0.0) for (x, row) in ctrl_px]
    path, s = resample(catmull_rom(pts), 0.2)
    S = s[-1]; u = s / S
    a = 2.8 + 0.5 * smoothstep((u - 0.65) / 0.35)
    b = 2.7 - 1.0 * smoothstep((u - 0.60) / 0.40)
    ctrl_rows = np.array([r for _, r in ctrl_px], float)
    cp = np.array([img2local(x, r) for x, r in ctrl_px])
    idx = [int(np.argmin(np.linalg.norm(path[:, :2] - c, axis=1))) for c in cp]
    idx[0] = 0; idx[-1] = len(path) - 1
    idx = np.maximum.accumulate(idx)
    row_along = np.interp(np.arange(len(path)), idx, ctrl_rows)
    z = np.array([arm_height(r, side) for r in row_along])
    z = np.maximum(z, b - 0.25)
    z[:6] = np.linspace(2.4, z[6], 6)
    path[:, 2] = z
    for _ in range(20):
        path[1:-1, 2] = 0.25 * path[:-2, 2] + 0.5 * path[1:-1, 2] + 0.25 * path[2:, 2]
    T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    N = S_up - (T @ S_up)[:, None] * T; N /= np.linalg.norm(N, axis=1)[:, None]
    B = np.cross(T, N)
    NSEG = 64
    phi = np.linspace(0, 2 * np.pi, NSEG, endpoint=False)
    cphi, sphi = np.cos(phi), np.sin(phi)
    rope_s0, rope_s1 = 3.0, 0.80 * S
    tilt_k, pitch, amp = 7.0, 1.7, 0.65
    rings = []
    for i in range(len(path)):
        d = np.outer(cphi, B[i]) + np.outer(sphi, N[i])
        base = path[i] + np.outer(a[i] * cphi, B[i]) + np.outer(b[i] * sphi, N[i])
        nrm = np.outer(cphi / a[i], B[i]) + np.outer(sphi / b[i], N[i])
        nrm /= np.linalg.norm(nrm, axis=1)[:, None]
        outer = B[i] if B[i] @ (path[i] - centroid) > 0 else -B[i]
        dir0 = outer * math.cos(math.radians(35)) + N[i] * math.sin(math.radians(35))
        dir0 /= np.linalg.norm(dir0)
        cosang = d @ dir0
        w = smoothstep((cosang - math.cos(math.radians(55))) / (1 - math.cos(math.radians(55))))
        psi = np.arctan2(np.cross(dir0, d) @ T[i], cosang)
        fade = smoothstep((s[i] - rope_s0) / 3.0) * smoothstep((rope_s1 - s[i]) / 4.0)
        bump = amp * w * fade * (0.5 + 0.5 * np.cos(2 * np.pi * s[i] / pitch + tilt_k * psi)) ** 1.5
        rings.append(base + bump[:, None] * nrm)
    def cap(i, sign):
        out = []
        L = 0.8 * max(a[i], b[i])
        for k in range(1, 8):
            tau = k / 8.0; sc = math.sqrt(1 - tau * tau)
            c0 = path[i] + sign * T[i] * L * tau
            out.append(c0 + np.outer(sc * a[i] * cphi, B[i]) + np.outer(sc * b[i] * sphi, N[i]))
        out.append(np.array([path[i] + sign * T[i] * L]))
        return out
    return loft(name, cap(0, -1)[::-1] + rings + cap(len(path) - 1, +1))

def build_strap():
    cen = np.array([*img2local(132, 220), 6.0])
    left = build_arm("brazo_izq", LEFT_PX, +1, cen)
    right = build_arm("brazo_der", RIGHT_PX, -1, cen)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    kx, ky = img2local(*KNOB_PX)
    for v in bm.verts:
        v.co = Vector((kx + 2.1 * v.co.x, ky + 2.9 * v.co.y, 2.0 + 2.4 * v.co.z))
    strap = bm_to_obj("05_Tira_Chancla", bm)
    boolean(strap, [left, right], 'UNION', solver='EXACT', use_self=True)
    cleanup(strap)
    boolean(strap, box("corte_inf", (-60, -90, -20), (60, 90, 0.0)), 'DIFFERENCE')
    scale_obj(strap, SIG)
    T = SOLE_T0 * SIG
    pins = [pin("pin_%d" % i, 2.0, 1.0, -(T - 0.4), x, y) for i, (x, y) in enumerate(strap_pin_points())]
    boolean(strap, pins, 'UNION')
    return strap

# ================================================================ 02 PLACA (local: tumbada, cara hacia +Z)
def text_mesh(name, body, size, spacing=1.0):
    font = bpy.data.fonts.load(FONT_PATH, check_existing=True)
    cu = bpy.data.curves.new(name + "_cu", 'FONT')
    cu.body = body; cu.font = font; cu.size = size
    cu.align_x = 'CENTER'; cu.space_character = spacing
    cu.extrude = 0.5; cu.fill_mode = 'BOTH'; cu.resolution_u = 6
    tob = link(bpy.data.objects.new(name + "_tmp", cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tob.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(tob, do_unlink=True); bpy.data.curves.remove(cu)
    return link(bpy.data.objects.new(name, me))

def bbox(ob):
    vs = np.array([v.co[:] for v in ob.data.vertices])
    return vs.min(0), vs.max(0)

def place_text(ob, sy, width_target, baseline):
    """altura de mayúscula fija (sy) y ancho ajustado al de la captura (condensado/expandido <= 30 %)."""
    mn, mx = bbox(ob)
    sx = width_target / (mx[0] - mn[0])
    sx = max(0.7 * sy, min(1.3 * sy, sx))
    cx = 0.5 * (mn[0] + mx[0])
    M = Matrix.Translation((0, baseline, 3.3)) @ Matrix.Diagonal((sx, sy, 1.0, 1.0)) @ Matrix.Translation((-cx, 0, 0))
    ob.data.transform(M)
    mn, mx = bbox(ob)
    print("[PLACA] %-5s ancho %.1f mm  Y[%.2f, %.2f]" % (ob.name, mx[0] - mn[0], mn[1], mx[1]))

def build_plaque():
    W2, H2 = PLQ_W / 2 - 0.3, PLQ_H / 2 - 0.3            # 0.3 mm de holgura por lado en el alojamiento
    rings = [ring_xy(rrect(W2 - 0.3, H2 - 0.3, 0.3, 2), 0.0), ring_xy(rrect(W2, H2, 0.6, 2), 0.3),
             ring_xy(rrect(W2, H2, 0.6, 2), 2.5), ring_xy(rrect(W2 - 0.5, H2 - 0.5, 0.3, 2), 3.0)]
    plate = loft("02_Placa_Frontal", rings)
    frame = box("marco", (-W2 + 1.4, -H2 + 1.4, 2.8), (W2 - 1.4, H2 - 1.4, 3.6))
    boolean(frame, box("marco_in", (-W2 + 2.6, -H2 + 2.6, 2.0), (W2 - 2.6, H2 - 2.6, 4.0)), 'DIFFERENCE')
    t1 = text_mesh("txt1", "LA CHANCLA DE ORO", 10.0)
    t2 = text_mesh("txt2", "DE LA MEJOR", 10.0)
    t3 = text_mesh("txt3", "MAMÁ", 10.0, 1.35)
    mn, mx = bbox(t1)
    cap_ratio = mx[1] / 10.0
    inner = H2 - 2.6                                      # semialtura útil dentro del marco
    k = (2 * inner - 1.6) / 33.0                          # reparto vertical proporcional a la captura
    small, big = 5.0 * k, 14.0 * k
    s_small = small / (cap_ratio * 10.0); s_big = big / (cap_ratio * 10.0)
    top = inner - 0.9
    wi = 2 * (W2 - 2.6)                                   # ancho útil dentro del marco
    place_text(t1, s_small, 0.94 * wi, top - small)       # proporciones medidas en la captura
    place_text(t2, s_small, 0.62 * wi, top - small - 2.0 * k - small)
    place_text(t3, s_big, 0.88 * wi, -inner + 0.9)
    boolean(plate, [frame, t1, t2, t3], 'UNION', solver='EXACT', use_self=True)
    cleanup(plate)
    px = PLQ_W / 2 - 11.0
    holes = [cyl("agujero_placa_%d" % i, 2.0 + CLR, 2.0 + CLR, (x, 0, -1.0), (x, 0, 2.0), 40) for i, x in enumerate((-px, px))]
    boolean(plate, holes, 'DIFFERENCE')
    return plate

# ================================================================ construcción
base = build_base()
column = build_column()
sole = build_sole()
strap = build_strap()
plaque = build_plaque()

M_COL = Matrix.Translation((0, 0, BH))
M_PLAQ = Matrix.Translation((0, -(BD / 2 - 3.5) + POCKET_D, 0)) @ Matrix.Translation((0, 0, PLQ_ZC)) @ Matrix.Rotation(math.radians(90), 4, 'X')
M_STRAP = M_SOLE @ Matrix.Translation((0, 0, SOLE_T0 * SIG))      # la tira apoya sobre la cara superior
column.matrix_world = M_COL
sole.matrix_world = M_SOLE
strap.matrix_world = M_STRAP
plaque.matrix_world = M_PLAQ

cutter = column_cutter(); cutter.matrix_world = M_SOLE
boolean(column, cutter, 'DIFFERENCE')
peg = loft("espiga_suela", [ring_xy(circle(PEG_R, 56), -8.0), ring_xy(circle(PEG_R, 56), PEG_LEN - 0.5),
                            ring_xy(circle(PEG_R - 0.5, 56), PEG_LEN)])
peg.data.transform(Matrix.Translation((XC, YC, 0)))
peg.matrix_world = M_SOLE
boolean(column, peg, 'UNION')

parts = [base, plaque, column, sole, strap]

def final_clean(ob, dist=0.002):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=dist)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=dist)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()

def stl_sim_check(ob):
    """simula el STL (float32, soldado por posición exacta) y cuenta aristas no-manifold."""
    me = ob.data; me.calc_loop_triangles()
    co = np.array([v.co[:] for v in me.vertices], np.float32)
    tri = np.array([t.vertices[:] for t in me.loop_triangles])
    _, inv = np.unique(co, axis=0, return_inverse=True)
    T = inv.reshape(-1)[tri]
    deg = ((T[:, 0] == T[:, 1]) | (T[:, 1] == T[:, 2]) | (T[:, 0] == T[:, 2])).sum()
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(E, axis=0, return_counts=True)
    return int((cnt != 2).sum()), int(deg)

def mesh_ok(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    return nm == 0 and stl_sim_check(ob) == (0, 0)

ok = True
for p in parts:
    original = p.data.copy()
    for dist in (0.002, 1e-4, 1e-5, 0.0):
        if dist > 0:
            final_clean(p, dist)
        else:
            bmt = bmesh.new(); bmt.from_mesh(p.data)
            bmesh.ops.triangulate(bmt, faces=bmt.faces); bmt.to_mesh(p.data); bmt.free()
        if mesh_ok(p):
            print("[CLEAN] %-22s tolerancia de soldadura %.0e mm" % (p.name, dist)); break
        old = p.data; p.data = original.copy(); bpy.data.meshes.remove(old)
    bpy.data.meshes.remove(original)
    nm, vol, sh = report(p)
    nm32, deg32 = stl_sim_check(p)
    print("[CHECK] %-22s simulación STL float32: no-manifold=%d triángulos degenerados=%d" % (p.name, nm32, deg32))
    ok &= (nm == 0 and vol > 0 and sh == 1 and nm32 == 0 and deg32 == 0)
print("[CHECK] todas las piezas estancas y de un solo cuerpo:", ok)

def world_copy(ob):
    me = ob.data.copy(); me.transform(ob.matrix_world)
    return link(bpy.data.objects.new(ob.name + "_wc", me))
def overlap(a, b):
    ca, cb = world_copy(a), world_copy(b)
    boolean(ca, cb, 'INTERSECT')
    bm = bmesh.new(); bm.from_mesh(ca.data); v = abs(bm.calc_volume()); bm.free()
    bpy.data.objects.remove(ca, do_unlink=True)
    return v
for a, b in ((base, column), (base, plaque), (column, sole), (sole, strap), (column, strap)):
    print("[INTERF] %s x %s = %.3f mm3" % (a.name, b.name, overlap(a, b)))
print("[INFO] eje de columna en la suela (local): X=%.2f Y=%.2f" % (XC, YC))

# ---------------------------------------------------------------- materiales
def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1.0)
    try: m.use_nodes = True
    except Exception: pass
    bsdf = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        if name.startswith("Oro"):
            bsdf.inputs["Metallic"].default_value = 0.8
            bsdf.inputs["Roughness"].default_value = 0.35
    return m
WHITE = mat("Blanco", (0.88, 0.89, 0.91)); GOLD = mat("Oro", (0.86, 0.60, 0.12))
for p, m in ((base, WHITE), (column, WHITE), (plaque, GOLD), (sole, GOLD), (strap, GOLD)):
    p.data.materials.append(m)
    p.color = m.diffuse_color

# ---------------------------------------------------------------- render de verificación
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.cavity_type = 'BOTH'
world = bpy.data.worlds.new("W"); scene.world = world; world.color = (0.80, 0.82, 0.86)
scene.render.image_settings.file_format = 'PNG'
camd = bpy.data.cameras.new("Cam"); camo = link(bpy.data.objects.new("Cam", camd)); scene.camera = camo

def look(loc, target):
    camo.location = Vector(loc)
    camo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

def render(path, w, h):
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = 100
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

def calib_view(fname, cam, w, h, scale=2):
    """reproduce una cámara calibrada (theta, elev, dist, F[px], cx, cy) de las capturas."""
    th, el, d, F, cx, cy = cam
    t, e = math.radians(th), math.radians(el)
    T = Vector((0, 0, 80.0))
    C = T + d * Vector((math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e)))
    camd.type = 'PERSP'; camd.sensor_fit = 'HORIZONTAL'; camd.sensor_width = 36.0
    camd.lens = F * 36.0 / w
    camd.shift_x = -(cx - w / 2) / max(w, h)
    camd.shift_y = (cy - h / 2) / max(w, h)
    camd.clip_start = 1.0; camd.clip_end = 5000
    look(C, T)
    render(os.path.join(RENDER_DIR, fname), w * scale, h * scale)

if CAMS_JSON:
    cams = json.load(open(CAMS_JSON))
    for k, (w, h) in cams["sizes"].items():
        calib_view("calib_%s.png" % k, cams["cams"][k], w, h)

def persp_view(fname, az, el, dist=520.0, target=(0, 0, 95.0), lens=50):
    camd.type = 'PERSP'; camd.lens = lens; camd.shift_x = camd.shift_y = 0
    a, e = math.radians(az), math.radians(el)
    loc = (target[0] + dist * math.sin(a) * math.cos(e), target[1] - dist * math.cos(a) * math.cos(e), target[2] + dist * math.sin(e))
    look(loc, target); render(os.path.join(RENDER_DIR, fname), 900, 900)

persp_view("vista_frontal.png", 0, 10)
persp_view("vista_lateral.png", 90, 10)
M_EXP = {base: Matrix.Identity(4), plaque: Matrix.Translation((0, -45, 0)) @ M_PLAQ,
         column: Matrix.Translation((0, 0, 40)) @ M_COL, sole: Matrix.Translation((0, 0, 85)) @ M_SOLE,
         strap: Matrix.Translation((0, -20, 105)) @ M_STRAP}
for p, m in M_EXP.items(): p.matrix_world = m
persp_view("vista_explosionada.png", 35, 12, dist=760, target=(0, -15, 150), lens=45)
ASSEMBLY = {base: Matrix.Identity(4), plaque: M_PLAQ, column: M_COL, sole: M_SOLE, strap: M_STRAP}
for p, m in ASSEMBLY.items(): p.matrix_world = m

# vistas ortográficas de la chancla en su sistema local (comparación con las capturas 153440 / 153428)
for p in parts: p.hide_render = True
sole.hide_render = strap.hide_render = False
UNS = Matrix.Diagonal((1 / SIG, 1 / SIG, 1 / SIG, 1))
sole.matrix_world = UNS; strap.matrix_world = UNS @ Matrix.Translation((0, 0, SOLE_T0 * SIG))
camd.type = 'ORTHO'; camd.shift_x = camd.shift_y = 0; camd.sensor_fit = 'AUTO'
camd.ortho_scale = 511 * S_PX
look((1.38, 0.14, 300), (1.38, 0.14, 0)); render(os.path.join(RENDER_DIR, "chancla_superior.png"), 640, 1022)
camd.ortho_scale = 498 * S_PX
camo.location = (300, -0.55, 2.93)
camo.rotation_euler = Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))).to_euler()
render(os.path.join(RENDER_DIR, "chancla_lateral.png"), 542, 996)
for p, m in ASSEMBLY.items(): p.matrix_world = m
for p in parts: p.hide_render = False

# ---------------------------------------------------------------- exportación STL
def select_only(objs):
    for o in scene.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

def export(objs, fname):
    select_only(objs)
    fp = os.path.join(STL_DIR, fname)
    bpy.ops.wm.stl_export(filepath=fp, export_selected_objects=True, ascii_format=False,
                          apply_modifiers=True, global_scale=1.0, use_scene_unit=False,
                          forward_axis='Y', up_axis='Z')
    print("[STL]", fp, os.path.getsize(fp), "bytes")

def print_matrix(ob):
    """orientación de impresión: apoyada en Z=0 y centrada en XY."""
    vs = np.array([v.co[:] for v in ob.data.vertices])
    mn, mx = vs.min(0), vs.max(0)
    return Matrix.Translation((-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mn[2]))

names = {base: "01_Base_Pedestal.stl", plaque: "02_Placa_Frontal.stl", column: "03_Columna.stl",
         sole: "04_Suela_Chancla.stl", strap: "05_Tira_Chancla.stl"}
for p, fn in names.items():
    p.matrix_world = print_matrix(p)
    export([p], fn)
for p, m in ASSEMBLY.items(): p.matrix_world = m
export(parts, "00_Trofeo_Completo_Ensamblado.stl")

allv = np.vstack([np.array([(p.matrix_world @ v.co)[:] for v in p.data.vertices]) for p in parts])
print("[DIM] conjunto: X %.1f  Y %.1f  Z %.1f mm" % tuple(allv.max(0) - allv.min(0)))
for p in parts:
    vs = np.array([v.co[:] for v in p.data.vertices]); d = vs.max(0) - vs.min(0)
    print("[DIM] %-22s %.1f x %.1f x %.1f mm" % (p.name, d[0], d[1], d[2]))

camo.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print("[OK] guardado", BLEND_PATH)
