# Generador de los 4 trofeos "Dia del Personal de Campo INI 2026".
# Uso: blender -b --factory-startup --python trofeos.py -- <carpeta_salida> [1,2,3,4]
# Unidades: mm. Z hacia arriba, frente del trofeo hacia -Y.
import bpy, bmesh, math, os, sys, json, struct
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.abspath('salida')
ONLY = [int(x) for x in argv[1].split(',')] if len(argv) > 1 else [1, 2, 3, 4]

SOLVER = 'MANIFOLD'
FONT_DIR = 'C:/Windows/Fonts/'
LOGO_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logo_estrella.json')

# ---------------------------------------------------------------- base
PLATE = (56.0, 36.0, 8.0)            # medio ancho, medio fondo, alto
PED_Z0, PED_Z1 = 7.6, 72.0           # pedestal
PED_BOT = (52.0, 32.0)               # medio ancho/fondo a z=8
PED_TOP = (44.0, 25.0)               # medio ancho/fondo a z=72
Z0 = PED_Z1                          # cara superior del pedestal

# cara frontal inclinada: pasa por (y=-32,z=8) y (y=-25,z=72)
_dy, _dz = PED_BOT[1] - PED_TOP[1], PED_Z1 - 8.0
FACE_L = math.hypot(_dy, _dz)
FU = Vector((1, 0, 0))
FV = Vector((0, _dy / FACE_L, _dz / FACE_L))
FN = Vector((0, -_dz / FACE_L, _dy / FACE_L))
PLAQUE_V0 = 5.0                       # la placa empieza 5 mm sobre el borde inferior de la cara
_O = Vector((0, -PED_BOT[1], 8.0)) + FV * PLAQUE_V0
M_FACE = Matrix(((FU.x, FV.x, FN.x, _O.x),
                 (FU.y, FV.y, FN.y, _O.y),
                 (FU.z, FV.z, FN.z, _O.z),
                 (0, 0, 0, 1)))

# placa (coordenadas locales: x ancho, y alto 0..54, z normal; cara visible en z=0)
PLAQUE_H = 54.0
PLAQUE_CORNERS = [(-43.0, 3.0), (43.0, 3.0), (36.3, 51.0), (-36.3, 51.0)]
PLAQUE_R = 3.0
PLAQUE_T = 2.0
TEXT_H = 0.8


def plaque_hw(y):
    return 46.4 - 6.7 * y / PLAQUE_H


COLORS = {
    'azul': (0.07, 0.16, 0.38, 1),
    'blanco': (0.92, 0.92, 0.90, 1),
    'rojo': (0.80, 0.12, 0.10, 1),
    'naranja': (0.93, 0.38, 0.12, 1),
}

# ---------------------------------------------------------------- utilidades de escena
_fonts = {}
_cap = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _fonts.clear()


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def from_bm(name, bm):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me))


def remove(ob):
    data = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    if isinstance(data, bpy.types.Mesh) and data.users == 0:
        bpy.data.meshes.remove(data)


def dup(ob, name=None):
    return link(bpy.data.objects.new(name or ob.name + '_c', ob.data.copy()))


def xform(ob, M):
    ob.data.transform(M)
    ob.data.update()
    return ob


def apply_mods(ob):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)
    return ob


def boolean(a, b, op, keep_b=True):
    m = a.modifiers.new('B', 'BOOLEAN')
    m.operation = op
    m.object = b
    m.solver = SOLVER
    apply_mods(a)
    if not keep_b:
        remove(b)
    return a


def union(objs, name):
    objs = [o for o in objs if o is not None]
    if len(objs) == 1:
        objs[0].name = name
        return objs[0]
    base, rest = objs[0], objs[1:]
    coll = bpy.data.collections.new(name + '_ops')
    bpy.context.scene.collection.children.link(coll)
    for o in rest:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
    m = base.modifiers.new('U', 'BOOLEAN')
    m.operation = 'UNION'
    m.operand_type = 'COLLECTION'
    m.collection = coll
    m.solver = SOLVER
    apply_mods(base)
    for o in list(coll.objects):
        remove(o)
    bpy.data.collections.remove(coll)
    base.name = name
    return base


# ---------------------------------------------------------------- primitivas
def hull(name, pts):
    bm = bmesh.new()
    seen = {}
    for p in pts:
        k = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        if k not in seen:
            seen[k] = bm.verts.new(k)
    res = bmesh.ops.convex_hull(bm, input=list(seen.values()), use_existing_faces=False)
    junk = list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
    bmesh.ops.delete(bm, geom=junk, context='VERTS')
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return from_bm(name, bm)


def disc_pts(cu, cv, r, t, rho, wc, plane='XZ', na=48, nb=4):
    """Disco de radio r en el plano (u,v), grosor t en w, cantos redondeados rho."""
    rho = max(0.0, min(rho, r, t / 2 - 1e-3))
    h = t / 2
    pts = []
    for i in range(na):
        a = 2 * math.pi * i / na
        ca, sa = math.cos(a), math.sin(a)
        for j in range(nb + 1 if rho > 0 else 1):
            b = (math.pi / 2) * j / nb if rho > 0 else 0.0
            rr = r - rho + rho * math.cos(b)
            dw = h - rho + rho * math.sin(b)
            for s in (1, -1):
                u, v, w = cu + rr * ca, cv + rr * sa, wc + s * dw
                if plane == 'XZ':
                    pts.append((u, w, v))
                elif plane == 'XY':
                    pts.append((u, v, w))
                else:  # 'YZ', grosor en X
                    pts.append((w, u, v))
    return pts


def D(x, z, r, t=16.0, rho=3.5, yc=0.0):
    """Disco en el plano XZ con z relativo a la cara superior del pedestal."""
    return (x, Z0 + z, r, t, rho, yc)


def blob(name, discs, plane='XZ'):
    pts = []
    for d in discs:
        pts += disc_pts(*d, plane=plane)
    return hull(name, pts)


def chain(name, discs, plane='XZ'):
    return [blob(f'{name}_{i}', [discs[i], discs[i + 1]], plane) for i in range(len(discs) - 1)]


def box(name, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return frustum(name, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                          (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], bevel)


def frustum(name, v8, bevel=0.0, skip_bottom=False):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in v8]
    for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel > 0:
        zmin = min(p[2] for p in v8)
        edges = [e for e in bm.edges
                 if not (skip_bottom and all(abs(vv.co.z - zmin) < 1e-6 for vv in e.verts))]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=3, profile=0.5,
                        affect='EDGES', clamp_overlap=True)
    return from_bm(name, bm)


def oriented_box(name, center, axes, half):
    c = Vector(center)
    a = [Vector(x) * h for x, h in zip(axes, half)]
    pts = [c + sx * a[0] + sy * a[1] + sz * a[2] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return hull(name, pts)


def uv_sphere(name, center, r, u=96, v=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=Vector(center))
    return from_bm(name, bm)


def capsule(name, p, q, r):
    pts = []
    for c in (Vector(p), Vector(q)):
        for i in range(8 + 1):
            th = math.pi * i / 8
            for j in range(16):
                ph = 2 * math.pi * j / 16
                pts.append(tuple(c + r * Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))))
    return hull(name, pts)


def revolve(name, prof, cx, cy, segs=128):
    """Revoluciona un perfil cerrado [(r, z)] alrededor del eje vertical en (cx, cy)."""
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), z)) for r, z in prof])
    n = len(prof)
    for i in range(segs):
        A, B = rings[i], rings[(i + 1) % segs]
        for j in range(n):
            bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return from_bm(name, bm)


def rounded_rect(x0, x1, y0, y1, rr, steps=4):
    pts = []
    for cx, cy, a0 in ((x1 - rr, y0 + rr, -90), (x1 - rr, y1 - rr, 0), (x0 + rr, y1 - rr, 90), (x0 + rr, y0 + rr, 180)):
        for k in range(steps + 1):
            a = math.radians(a0 + 90 * k / steps)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def prism_x(name, prof_yz, x0, x1):
    """Extruye un poligono cerrado (y, z) a lo largo de X."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in prof_yz]
    b = [bm.verts.new((x1, y, z)) for y, z in prof_yz]
    n = len(prof_yz)
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return from_bm(name, bm)


def arc(cy, cz, r, a0, a1, steps):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * k / steps)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / steps))) for k in range(steps + 1)]


# ---------------------------------------------------------------- texto
def font(fname):
    if fname not in _fonts:
        _fonts[fname] = bpy.data.fonts.load(FONT_DIR + fname, check_existing=True)
    return _fonts[fname]


def text_raw(name, s, fname, size):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = s
    cu.font = font(fname)
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'BOTTOM_BASELINE'
    cu.extrude = 0.5
    cu.resolution_u = 6
    return curve_to_mesh(name, cu)


def curve_to_mesh(name, cu):
    ob = link(bpy.data.objects.new(name, cu))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me))


def cap_info(fname):
    if fname not in _cap:
        ob = text_raw('H', 'H', fname, 10.0)
        ys = [v.co.y for v in ob.data.vertices]
        _cap[fname] = ((max(ys) - min(ys)) / 10.0, min(ys) / 10.0)
        remove(ob)
    return _cap[fname]


def text_mesh(name, s, fname, cap, baseline, z0, z1, maxw=None):
    ratio, base_off = cap_info(fname)
    size = cap / ratio
    ob = text_raw(name, s, fname, size)
    co = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    xmin, xmax = co[:, 0].min(), co[:, 0].max()
    zmin, zmax = co[:, 2].min(), co[:, 2].max()
    sc = 1.0
    if maxw and (xmax - xmin) > maxw:
        sc = maxw / (xmax - xmin)
    M = (Matrix.Translation((0, baseline, z0))
         @ Matrix.Diagonal((sc, sc, (z1 - z0) / (zmax - zmin), 1))
         @ Matrix.Translation((-(xmin + xmax) / 2, -base_off * size, -zmin)))
    return xform(ob, M)


def logo_mesh(name, loops, cy, z0, z1):
    """Extruye los contornos [(x, y)] del logo (centrados en 0,0) entre z0 y z1, desplazados a y=cy."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    cu.extrude = 0.5
    for loop in loops:
        sp = cu.splines.new('POLY')
        sp.points.add(len(loop) - 1)
        for p, (x, y) in zip(sp.points, loop):
            p.co = (x, y + cy, 0, 1)
        sp.use_cyclic_u = True
    ob = curve_to_mesh(name, cu)
    zs = [v.co.z for v in ob.data.vertices]
    zmin, zmax = min(zs), max(zs)
    return xform(ob, Matrix.Translation((0, 0, z0)) @ Matrix.Diagonal((1, 1, (z1 - z0) / (zmax - zmin), 1))
                 @ Matrix.Translation((0, 0, -zmin)))


def plaque_content(category, z0):
    """Devuelve {'azul': [...], 'rojo': [...]} con los relieves de la placa en coordenadas locales."""
    lines = [
        ('CANAL DE PANAMÁ', 'arialbd.ttf', 3.4, 38.5, 'azul'),
        ('PRIMER LUGAR', 'ariblk.ttf', 6.0, 28.5, 'azul'),
        (category, 'ariblk.ttf', 5.4, 19.5, 'rojo'),
        ('DÍA DEL PERSONAL DE CAMPO', 'arialbd.ttf', 3.2, 11.5, 'azul'),
        ('INI 2026', 'ariblk.ttf', 4.0, 4.0, 'azul'),
    ]
    out = {'azul': [], 'rojo': []}
    for i, (s, f, cap, base, col) in enumerate(lines):
        maxw = 2 * plaque_hw(base + cap / 2) - 10
        out[col].append(text_mesh(f'txt{i}', s, f, cap, base, z0, TEXT_H, maxw))
    # logo oficial del Canal: estrella vectorizada del PNG (9 mm de alto), azul arriba y roja abajo
    logo = json.load(open(LOGO_JSON, encoding='utf-8'))
    for col in ('azul', 'rojo'):
        out[col].append(logo_mesh(f'logo_{col}', logo[col], 48.0, z0, TEXT_H))
    return out


def plaque_outline(name, r, z0, z1, rho=0.0):
    return blob(name, [(x, y, r, z1 - z0, rho, (z0 + z1) / 2) for x, y in PLAQUE_CORNERS], plane='XY')


# ---------------------------------------------------------------- base
def build_base(name, mode):
    """mode='pocket' (cajeado para la placa impresa aparte) o 'groove' (ranura de marco, version una pieza)."""
    plate = box(name + '_plato', -PLATE[0], PLATE[0], -PLATE[1], PLATE[1], 0, PLATE[2], bevel=1.5)
    # pedestal: extiende la cara frontal hasta z=PED_Z0 para solaparse con el plato
    def at(z):
        f = (z - 8.0) / (PED_Z1 - 8.0)
        return (PED_BOT[0] + (PED_TOP[0] - PED_BOT[0]) * f, PED_BOT[1] + (PED_TOP[1] - PED_BOT[1]) * f)
    bx, by = at(PED_Z0)
    tx, ty = at(PED_Z1)
    ped = frustum(name + '_ped', [(-bx, -by, PED_Z0), (bx, -by, PED_Z0), (bx, by, PED_Z0), (-bx, by, PED_Z0),
                                  (-tx, -ty, PED_Z1), (tx, -ty, PED_Z1), (tx, ty, PED_Z1), (-tx, ty, PED_Z1)],
                  bevel=1.2, skip_bottom=True)
    base = union([plate, ped], name)
    if mode == 'pocket':
        cut = xform(plaque_outline('cajeado', PLAQUE_R + 0.2, -PLAQUE_T, 3.0), M_FACE)
        boolean(base, cut, 'DIFFERENCE', keep_b=False)
    else:
        outer = plaque_outline('marco_o', PLAQUE_R + 1.0, -0.6, 2.0)
        inner = plaque_outline('marco_i', PLAQUE_R, -1.0, 3.0)
        ring = boolean(outer, inner, 'DIFFERENCE', keep_b=False)
        boolean(base, xform(ring, M_FACE), 'DIFFERENCE', keep_b=False)
    return base


# ---------------------------------------------------------------- figuras
def tri(name, pts, r=2.0, t=12.0, rho=1.5, yc=0.0):
    return blob(name, [D(x, z, r, t, rho, yc) for x, z in pts])


def fig_baloncesto():
    g = []
    bc = Vector((-4.0, -3.0, Z0 + 97.0))
    R = 33.0
    # balon con ranuras de costura
    ball = uv_sphere('balon', bc, R, 128, 64)
    rot = Matrix.Rotation(math.radians(-18), 4, 'X') @ Matrix.Rotation(math.radians(28), 4, 'Z')
    ax = [rot.col[i].xyz for i in range(3)]
    w = 2.2
    slabs = []
    for axis, off in ((0, 0.0), (2, 0.0), (0, 0.62 * R), (0, -0.62 * R)):
        half = [1.3 * R] * 3
        half[axis] = w / 2
        slabs.append(oriented_box(f'losa{len(slabs)}', bc + ax[axis] * off, ax, half))
    slabs = union(slabs, 'losas')
    shell = boolean(uv_sphere('cas_o', bc, R + 2, 128, 64), uv_sphere('cas_i', bc, R - 1.2, 128, 64), 'DIFFERENCE', keep_b=False)
    cutter = boolean(slabs, shell, 'INTERSECT', keep_b=False)
    seams = boolean(dup(ball, 'costuras'), cutter, 'INTERSECT')
    boolean(ball, cutter, 'DIFFERENCE', keep_b=False)
    # aro y red
    rim = revolve('aro', rounded_rect(30.0, 36.5, Z0 + 80.0, Z0 + 84.5, 1.5), bc.x, bc.y)
    levels = [(Z0 + 80.6, 33.0), (Z0 + 66.0, 29.0), (Z0 + 52.0, 25.0), (Z0 + 38.0, 21.0)]
    nodes = [[(bc.x + rr * math.cos(math.radians((j + k / 2) * 30)), bc.y + rr * math.sin(math.radians((j + k / 2) * 30)), z)
              for j in range(12)] for k, (z, rr) in enumerate(levels)]
    struts = []
    for k in range(3):
        for j in range(12):
            struts.append(capsule(f'r{k}_{j}a', nodes[k][j], nodes[k + 1][j], 1.3))
            struts.append(capsule(f'r{k}_{j}b', nodes[k][j], nodes[k + 1][j - 1], 1.3))
    for j in range(12):
        struts.append(capsule(f'anillo{j}', nodes[3][j], nodes[3][(j + 1) % 12], 1.3))
    white = union([rim] + struts, 'aro_red')
    # columna/brazo que sostiene el aro y el balon
    col = chain('columna', [D(9, 10, 14, 16, 3.5, 14), D(14, 32, 11, 16, 3.5, 14), D(20, 55, 9.5, 16, 3.5, 14),
                            D(25, 78, 9, 16, 3.5, 14), D(28, 96, 8.5, 16, 3.5, 14), D(28, 104, 7, 16, 3.5, 14)])
    foot = blob('pie_columna', [D(-17, 1, 2.5, 16, 3.5, 14), D(33, 1, 2.5, 16, 3.5, 14), D(9, 10, 14, 16, 3.5, 14)])
    navy = union(col + [foot], 'columna')
    red = tri('triangulo', [(-6, 1), (34, 1), (33, 32)], t=14, yc=1)
    # orden de prioridad (el primero conserva su volumen donde hay solapes)
    g.append(('blanco', white, False))
    g.append(('azul', seams, True))      # incrustacion: solo en la version multicolor
    g.append(('rojo', red, False))
    g.append(('naranja', ball, False))
    g.append(('azul', navy, False))
    return g


def fig_juegos():
    g = []
    yc, t = 2.0, 16.0
    head = blob('cabeza', [D(12, 100.5, 12.5, t, 5.0, yc)])
    neck = blob('cuello', [D(11, 90, 5.5, 13, 3.0, yc)])
    torso = blob('torso', [D(-14, 82, 6, t, 3.5, yc), D(20, 81, 6, t, 3.5, yc), D(-9, 40, 6, t, 3.5, yc), D(15, 40, 6, t, 3.5, yc)])
    arm_l = chain('brazo_i', [D(-15, 82, 5.5, 14, 3.5, yc), D(-29, 70, 4.8, 14, 3.5, yc), D(-22, 55, 5, 14, 3.5, yc - 2)])
    arm_r = chain('brazo_d', [D(21, 81, 5.5, 14, 3.5, yc), D(33, 68, 4.8, 14, 3.5, yc), D(29, 54, 5, 14, 3.5, yc - 2)])
    fin = tri('aleta', [(14, 1), (38, 1), (36, 22)], r=2.5, t=10, yc=16)
    navy = union([head, neck, torso, fin] + arm_l + arm_r, 'figura')
    # saco "acolchado": por nivel (z, medio ancho, grosor) un disco a cada lado y uno central abombado
    sack_discs = []
    for k in range(15):
        z = 4 + 46 * k / 14
        hw = 24.5 - 3.0 * ((40 - min(z, 40)) / 36) ** 2
        th = 29 - 8 * ((33 - z) / 29) ** 2 if z < 33 else 29 - 3 * ((z - 33) / 17) ** 2
        sack_discs += [D(-hw + 6, z, 5, th - 6, 5, 0), D(hw - 4, z, 5, th - 6, 5, 0), D(1, z, 9, th, 9, 0)]
    sack = blob('saco', sack_discs)
    rim_pts = [(-24, 54), (-15, 52), (-6, 55.5), (3, 52.5), (12, 55.5), (21, 52), (27, 54)]
    ruffles = chain('borde_saco', [D(x, z, 3.6, 24, 3.6, 0) for x, z in rim_pts])
    white = union([sack] + ruffles, 'saco')
    red = tri('triangulo', [(-39, 1), (-10, 1), (-38, 27)], t=10, yc=-19)
    g.append(('rojo', red, False))
    g.append(('blanco', white, False))
    g.append(('azul', navy, False))
    return g


def fig_tesoro():
    g = []
    zc = Z0 + 38.0
    # cuerpo del cofre
    body = box('cofre', -36, 36, -22, 12, Z0 - 1, zc, bevel=0.8)
    boolean(body, box('hueco', -32.5, 32.5, -18.5, 8.5, Z0 + 24, Z0 + 50), 'DIFFERENCE', keep_b=False)
    grooves = []
    for z in (7.5, 16.0, 24.5):
        grooves.append(box(f'gf{z}', -31, 31, -22.8, -21.2, Z0 + z - 0.6, Z0 + z + 0.6))
        for s in (-1, 1):
            grooves.append(box(f'gl{z}{s}', s * 36 - 0.8, s * 36 + 0.8, -17, 7, Z0 + z - 0.6, Z0 + z + 0.6))
    boolean(body, union(grooves, 'tablas'), 'DIFFERENCE', keep_b=False)
    hinge = blob('bisagra', [(12.0, zc, 3.2, 60.0, 0.8, 0.0)], plane='YZ')
    # tapa (se modela cerrada y luego se abre 100 grados sobre la bisagra)
    yl = -5.0
    shell = prism_x('tapa', arc(yl, zc, 17.0, 0, 180, 48) + arc(yl, zc, 13.5, 180, 0, 48), -33, 33)
    lgrooves = []
    for th in (60, 120):
        a = math.radians(th)
        radial = Vector((0, math.cos(a), math.sin(a)))
        tang = Vector((0, -math.sin(a), math.cos(a)))
        lgrooves.append(oriented_box(f'gt{th}', Vector((0, yl, zc)) + radial * 13.5, [Vector((1, 0, 0)), radial, tang], [31, 0.8, 0.6]))
    boolean(shell, union(lgrooves, 'tablas_tapa'), 'DIFFERENCE', keep_b=False)
    caps = [prism_x(f'tapa_lat{s}', arc(yl, zc, 18.0, 0, 180, 48), x0, x1) for s, (x0, x1) in enumerate(((-37, -32.5), (32.5, 37)))]
    lip = prism_x('labio', arc(yl, zc, 18.0, 160, 180, 8) + arc(yl, zc, 13.0, 180, 160, 8), -32.6, 32.6)
    clasp = box('cierre', -4.5, 4.5, -23.5, -18.0, zc - 7.5, zc + 0.5, bevel=0.6)
    pivot = Vector((0, 12.0, zc))
    M_open = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(-100), 4, 'X') @ Matrix.Translation(-pivot)
    for o in [shell, lip, clasp] + caps:
        xform(o, M_open)
    # herrajes blancos del cuerpo
    posts = [box(f'poste{i}', x0, x1, y0, y1, Z0 - 1, zc + 0.5, bevel=0.6)
             for i, ((x0, x1), (y0, y1)) in enumerate([(a, b) for a in ((-37, -32), (32, 37)) for b in ((-23, -18), (8, 13))])]
    band = boolean(box('banda', -37, 37, -23, 13, Z0 + 33, zc + 0.5, bevel=0.6),
                   box('banda_i', -32.5, 32.5, -18.5, 8.5, Z0 + 20, Z0 + 50), 'DIFFERENCE', keep_b=False)
    # llave
    kyc, kt = -7.0, 5.0
    cb = (19.0, 53.0)
    d = (math.cos(math.radians(220)), math.sin(math.radians(220)))
    n = (-d[1], d[0])
    P = lambda s, o=0.0: (cb[0] + s * d[0] + o * n[0], cb[1] + s * d[1] + o * n[1])
    bow = blob('ojo', [D(cb[0], cb[1], 8.5, kt, 1.2, kyc)])
    boolean(bow, blob('ojo_h', [D(cb[0], cb[1], 4.5, kt + 4, 0, kyc)]), 'DIFFERENCE', keep_b=False)
    shaft = blob('cana', [D(*P(6), 2.8, kt, 1.2, kyc), D(*P(48), 2.8, kt, 1.2, kyc)])
    teeth = [blob(f'diente{i}', [D(*P(s), 2.2, kt, 1.0, kyc), D(*P(s, L), 2.2, kt, 1.0, kyc)])
             for i, (s, L) in enumerate(((36, 6.5), (42, 4.5)))]
    white = union([bow, shaft] + teeth + posts + [band, lip, clasp] + caps, 'herrajes_llave')
    navy = union([body, shell, hinge], 'cofre')
    red = tri('triangulo', [(-41, 1), (-22, 1), (-40, 30)], t=10, yc=-20)
    g.append(('rojo', red, False))
    g.append(('blanco', white, False))
    g.append(('azul', navy, False))
    return g


def fig_baile():
    g = []
    t, rho = 16.0, 3.5
    head = blob('cabeza', [D(6, 109, 11.5, t, 5.0)])
    neck = chain('cuello', [D(3, 90, 4.5, 12, 3.0), D(5, 100, 4.5, 12, 3.0)])
    torso = blob('torso', [D(-9, 85, 6, t, rho), D(14, 87, 6, t, rho), D(-2, 55, 6, t, rho), D(9, 55, 6, t, rho)])
    pelvis = blob('pelvis', [D(4, 50, 7.5, t, rho)])
    arm_up = chain('brazo_arriba', [D(-9, 86, 5.5, 14, rho), D(-20, 110, 5, 14, rho), D(-30, 134, 4.8, 14, rho)])
    arm_hip = chain('brazo_cadera', [D(15, 86, 5.5, 14, rho), D(29, 77, 4.8, 14, rho), D(24, 58, 4.8, 14, rho)])
    leg_l = chain('pierna_i', [D(0, 50, 6.5, t, rho), D(-20, 34, 5.8, t, rho), D(-12, 4, 5.2, t, rho)])
    leg_r = chain('pierna_d', [D(8, 50, 6.5, t, rho), D(17, 27, 5.8, t, rho), D(22, 4, 5.4, t, rho)])
    navy = union([head, torso, pelvis] + neck + arm_up + arm_hip + leg_l + leg_r, 'bailarin')
    red = tri('triangulo', [(-2, 1), (40, 1), (38, 36)], t=12, yc=10)
    g.append(('azul', navy, False))
    g.append(('rojo', red, False))
    return g


TROPHIES = {
    1: ('01_baloncesto', 'BALONCESTO', fig_baloncesto),
    2: ('02_juegos_recreativos', 'JUEGOS RECREATIVOS', fig_juegos),
    3: ('03_busqueda_del_tesoro', 'BÚSQUEDA DEL TESORO', fig_tesoro),
    4: ('04_just_dance', 'JUST DANCE', fig_baile),
}


# ---------------------------------------------------------------- exportacion / chequeos
def mesh_stats(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(signed=True)
    co = np.array([v.co[:] for v in bm.verts]) if bm.verts else np.zeros((1, 3))
    bm.free()
    return {'tris': sum(len(p.vertices) - 2 for p in ob.data.polygons), 'non_manifold_edges': nm,
            'volume_cm3': round(vol / 1000, 2), 'min': [round(x, 2) for x in co.min(0)], 'max': [round(x, 2) for x in co.max(0)]}


def write_stl(ob, path):
    me = ob.data
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    vi = np.empty(nt * 3, dtype=np.int32)
    me.loop_triangles.foreach_get('vertices', vi)
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    tri = co[vi.reshape(-1, 3)]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = nrm / np.where(ln == 0, 1, ln)
    rec = np.zeros(nt, dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'] = nrm
    rec['v'] = tri
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(b'Trofeo INI 2026'.ljust(80, b' '))
        f.write(struct.pack('<I', nt))
        f.write(rec.tobytes())


def build(idx):
    reset()
    slug, category, figfn = TROPHIES[idx]
    folder = os.path.join(OUT, slug)
    report = {}

    groups = figfn()

    # --- version de una sola pieza (todo fusionado, texto en relieve sobre la cara)
    merged_parts = [dup(o) for _, o, inlay in groups if not inlay]
    merged_parts.append(build_base('base_m', 'groove'))
    content = plaque_content(category, -0.3)
    for objs in content.values():
        for o in objs:
            merged_parts.append(xform(o, M_FACE))
    merged = union(merged_parts, slug + '_completo')
    write_stl(merged, os.path.join(folder, f'{slug}_completo.stl'))
    report['completo'] = mesh_stats(merged)
    remove(merged)

    # --- version multicolor: cuerpo por colores (sin solapes) + placa plana aparte
    groups.append(('azul', build_base('base_c', 'pocket'), False))
    acc = None
    parts = {}
    for color, ob, _ in groups:
        piece = dup(ob, f'{color}_{ob.name}')
        if acc is not None:
            boolean(piece, acc, 'DIFFERENCE')
            boolean(acc, ob, 'UNION')
        else:
            acc = dup(ob, 'acc')
        parts.setdefault(color, []).append(piece)
        remove(ob)
    remove(acc)
    mc = os.path.join(folder, 'multicolor')
    for color, objs in parts.items():
        ob = union(objs, f'cuerpo_{color}')
        write_stl(ob, os.path.join(mc, f'{slug}_cuerpo_{color}.stl'))
        report[f'cuerpo_{color}'] = mesh_stats(ob)
        remove(ob)

    M_print = Matrix.Translation((0, -PLAQUE_H / 2, PLAQUE_T))
    plaque = xform(plaque_outline('placa', PLAQUE_R, -PLAQUE_T, 0.0, rho=0.4), M_print)
    write_stl(plaque, os.path.join(mc, f'{slug}_placa_blanco.stl'))
    report['placa_blanco'] = mesh_stats(plaque)
    content = plaque_content(category, 0.0)
    for color, objs in content.items():
        ob = xform(union(objs, f'placa_{color}'), M_print)
        write_stl(ob, os.path.join(mc, f'{slug}_placa_texto_{color}.stl'))
        report[f'placa_texto_{color}'] = mesh_stats(ob)
    return report


if __name__ == '__main__':
    full = {}
    for i in ONLY:
        full[TROPHIES[i][0]] = build(i)
        print('OK', TROPHIES[i][0], json.dumps(full[TROPHIES[i][0]]))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f'reporte_{"_".join(map(str, ONLY))}.json'), 'w', encoding='utf-8') as f:
        json.dump(full, f, indent=1, ensure_ascii=False)
