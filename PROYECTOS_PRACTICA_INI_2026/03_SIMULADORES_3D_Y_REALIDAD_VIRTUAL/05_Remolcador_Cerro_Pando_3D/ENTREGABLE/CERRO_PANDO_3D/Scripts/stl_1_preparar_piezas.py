# -*- coding: utf-8 -*-
"""
stl_1_preparar_piezas.py - Paso 1 de la exportación para impresión 3D en resina (Blender).

Lee el modelo maestro (Blender/Cerro_Pando_Master.blend) y convierte cada pieza en un sólido cerrado
(malla 2-variedad, sin bordes abiertos ni autointersecciones), listo para la unión booleana del paso 2:
  - casco: se tapa la boca de la cubierta con una "cremallera" de triángulos estación a estación (sólido);
  - amurada, cubierta, láminas y superficies sin espesor: se cierran o se les da espesor;
  - tubos y piezas con extremos abiertos: se tapan;
  - puente: bloque macizo (envolvente convexa de sus fachadas) menos un rebaje por ventana y puerta;
  - escapes: tramos cilíndricos con esfera en cada codo y corte exacto de la boca (booleana en el paso 2);
  - rótulos: se reproyectan para que entren 5 cm en la superficie y sobresalgan 3 cm (relieve de 0.15 mm
    a 1:200), en lugar de flotar 7 mm sobre ella como en el modelo de render;
  - piezas finas: se engruesan hasta el mínimo imprimible (por cara, sin deformar las piezas gruesas);
  - todas las piezas (salvo casco y rótulos) se dilatan 5 mm para que las que solo se tocan se fundan;
  - las piezas que aún se autointersecan se rehacen por vóxeles (3-15 mm).
Versión "simplificada": barandillas como paneles macizos de 0.6 mm con pasamanos y candeleros en relieve,
escaleras como bloques escalonados macizos; sin antenas, bandera, tubos auxiliares, tirantes, tuberías ni
aros salvavidas (elementos finos y frágiles); conserva volúmenes y detalles en relieve.

Uso:
  blender -b Blender/Cerro_Pando_Master.blend --python Scripts/stl_1_preparar_piezas.py -- <salida.npz>
          [escala] [simplificado|detallado]
La escala (denominador, 200 por defecto) fija los mínimos imprimibles: 0.4 mm en la impresión (0.6 mm en la
versión simplificada).
"""
import bpy, bmesh, sys, os, math, json, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cp import params as P                       # parámetros del modelo (escapes)
from cp.geo import MB as MB_cls, fillet as fillet_fn, resample as resample_fn
from mathutils import Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(bpy.data.filepath), '..', 'Export', 'islas_impresion.npz')
ESCALA = float(argv[1]) if len(argv) > 1 else 200.0
SIMPLE = len(argv) > 2 and argv[2].lower().startswith('simpl')
CON_NOMBRE = not any(a.lower() == 'sin_nombre' for a in argv[2:])   # 'sin_nombre': no añade NOMBRE_EXTRA
# versión simplificada: sin elementos finos y frágiles (barandillas, escaleras, antenas, tubos auxiliares...)
QUITAR_SIMPLE = {'Placas_Nombre_Puente'}
MACIZAS_SIMPLE = {'Barandillas_Escaleras'}      # se rehacen como paneles macizos
MM = ESCALA / 1000.0            # metros reales por milímetro impreso

# mínimos imprimibles (Formlabs Form 3): pared/hilo 0.4 mm; mástiles altos 0.6 mm; detalles adosados 0.25 mm
T_MIN = {'default': 0.40 * MM, 'Mastil_Techo_Puente': 0.60 * MM, 'Caseta_Detalles': 0.25 * MM,
         'Placas_Nombre_Puente': 0.40 * MM}
T_SHEET = {'default': 0.40 * MM, 'Cubierta_Principal': 0.45, 'Caseta_Detalles': 0.25 * MM}
for _n in ('Defensa_Hilera_Inferior', 'Defensa_Hilera_Superior', 'Defensa_Popa_Hilera_Media',
           'Defensa_Popa_Rollo_Inferior', 'Defensa_Popa_Rollo_Superior', 'Defensa_Proa_Hilera_3'):
    T_SHEET[_n] = 0.06                           # cinchas de las defensas: banda centrada (relieve ~0.18 mm)
SHEET_CENTER = ('Helice', 'Defensa')             # láminas con espesor centrado (palas, cinchas)
if SIMPLE:
    # versión robusta: nada saliente por debajo de 0.6 mm (más grueso que la punta de un soporte de PreForm),
    # el palo a 0.8 mm; los detalles adosados a paredes (puertas, portillos) se quedan en 0.25 mm
    T_MIN['default'] = 0.60 * MM
    T_MIN['Mastil_Techo_Puente'] = 0.80 * MM
    T_SHEET['default'] = 0.60 * MM
SKIP = {'Puente_Interior', 'Puente_Vidrios'}
ROTULOS = {'Rotulos', 'Placas_Nombre_Puente'}
REL_SALIENTE = 0.15 * MM                          # relieve de rótulos
REL_EMBEBIDO = 0.05                               # penetración en la superficie
# rótulos del costado (amurada): CERRO PANDO, emblema ACP, CANAL DE PANAMÁ y el nombre añadido. Más relieve y
# trazo algo más grueso (los trazos miden ~0.2-0.3 mm a 1:200; un relieve mucho mayor que el trazo se rompería)
REL_GRANDE = 0.60 * MM
NEGRITA = 0.05 * MM                               # engrosamiento del trazo, por lado
SOPORTE_GRANDE = {'Amurada'}
NOMBRE_EXTRA = 'Pamela Aguilar'                   # en la amurada, a popa de CANAL DE PANAMÁ (ambas bandas)
NOMBRE_X = -0.45                                  # centro del nombre (m); queda entre x -1.9 y 1.0
DILATA = 0.005                                    # dilatación de todas las piezas (fusiona contactos)
# el casco es grueso donde importa; en las aristas vivas de roda y espejo el engrosamiento y la dilatación lo
# autointersecarían. Las piezas que se apoyan en él (amurada, defensas, skeg...) sí se dilatan y lo solapan.
SIN_ENGROSAR = {'Casco_Forro'}

LOG = []


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s)
    LOG.append(s)


def tmin_for(name):
    return T_MIN.get(name, T_MIN['default'])


def tsheet_for(name):
    return T_SHEET.get(name, T_SHEET['default'])


# ---------------------------------------------------------------------------------------------
def object_bmesh(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(dg)
    me = eo.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(ob.matrix_world)
    eo.to_mesh_clear()
    return bm


def clean(bm, dist=1e-5):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges[:])
    # aristas con más de dos caras y vértices no-variedad: separar (piezas que solo se tocan en una arista)
    nm = [e for e in bm.edges if len(e.link_faces) > 2]
    if nm:
        bmesh.ops.split_edges(bm, edges=nm)
    for v in [v for v in bm.verts if not v.is_manifold and not v.is_boundary and v.link_faces]:
        try:
            bmesh.utils.vert_separate(v, v.link_edges)
        except Exception:
            pass
    fix_t_junctions(bm)


def fix_t_junctions(bm, tol=2e-4):
    """Parte las aristas de borde que tienen un vértice de borde en su interior (uniones en T)."""
    for _ in range(3):
        bnd_e = [e for e in bm.edges if e.is_boundary]
        if not bnd_e:
            return
        bnd_v = list({v for e in bnd_e for v in e.verts})
        if len(bnd_v) > 20000:
            return
        co = np.array([v.co[:] for v in bnd_v])
        splits = []
        for e in bnd_e:
            a, b = np.array(e.verts[0].co[:]), np.array(e.verts[1].co[:])
            d = b - a
            L2 = d @ d
            if L2 < 1e-12:
                continue
            t = (co - a) @ d / L2
            pr = a + np.outer(t, d)
            dist = np.linalg.norm(co - pr, axis=1)
            idx = np.where((t > 1e-4) & (t < 1 - 1e-4) & (dist < tol))[0]
            if len(idx):
                splits.append((e, sorted((t[i], bnd_v[i]) for i in idx)))
        if not splits:
            return
        for e, lst in splits:
            if not e.is_valid:
                continue
            v0 = e.verts[0]
            cur_e = e
            tprev = 0.0
            for t, vt in lst:
                if not cur_e.is_valid or not vt.is_valid:
                    break
                fac = (t - tprev) / (1 - tprev)
                ne, nv = bmesh.utils.edge_split(cur_e, v0 if v0 in cur_e.verts else cur_e.verts[0], fac)
                nv.co = vt.co
                # la arista que sigue es la que no contiene a v0
                cur_e = [x for x in nv.link_edges if x.is_boundary and v0 not in x.verts and x in (ne, cur_e)]
                cur_e = cur_e[0] if cur_e else ne
                v0 = nv
                tprev = t
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=tol * 0.5)


def islands(bm):
    bm.faces.ensure_lookup_table()
    seen = set()
    out = []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, isl = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        out.append(isl)
    return out


def sub_bmesh(faces):
    nb = bmesh.new()
    vm = {}
    for f in faces:
        vs = []
        for v in f.verts:
            if v not in vm:
                vm[v] = nb.verts.new(v.co)
            vs.append(vm[v])
        try:
            nf = nb.faces.new(vs)
            nf.material_index = f.material_index
        except ValueError:
            pass
    return nb


def is_closed(bm):
    if not bm.faces:
        return False
    return all(len(e.link_faces) == 2 for e in bm.edges) and all(v.is_manifold for v in bm.verts)


def orient(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])


def area(bm, faces=None):
    return sum(f.calc_area() for f in (faces if faces is not None else bm.faces))


def solidify(bm, t, center=False):
    me = bpy.data.meshes.new('_tmp_solid')
    bm.to_mesh(me)
    ob = bpy.data.objects.new('_tmp_solid', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('S', 'SOLIDIFY')
    md.thickness = t
    md.offset = 0.0 if center else -1.0
    md.use_even_offset = True
    md.use_rim = True
    md.use_quality_normals = True
    dg = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(dg)
    m2 = eo.to_mesh()
    nb = bmesh.new()
    nb.from_mesh(m2)
    eo.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(nb, verts=nb.verts, dist=1e-6)
    return nb


def self_intersects_quick(bm):
    tb = bm.copy()
    bmesh.ops.triangulate(tb, faces=tb.faces[:])
    r = self_intersects(tb)
    tb.free()
    return r


def close_island(bm, name, stats):
    """Devuelve un bmesh cerrado (o None) y la acción aplicada."""
    if is_closed(bm):
        orient(bm)
        return bm, 'cerrada'
    a0 = area(bm)
    bnd = [e for e in bm.edges if e.is_boundary]
    if name == 'Casco_Forro' and bnd:
        # tapa de la boca del casco "en escalera": une babor y estribor en cada estación (a la altura del
        # arrufo); un n-gono triangulado libremente tendría diagonales largas que cortan el casco en la proa
        # se recorre el borde (orden topológico) de la punta de popa a la de proa por cada banda y se
        # "cose" con una cremallera de triángulos según la fracción de longitud recorrida
        bv = {v for e in bnd for v in e.verts}
        tips = sorted([v for v in bv if abs(v.co.y) <= 1e-4], key=lambda v: v.co.x)
        if len(tips) == 2:
            # en la roda el borde corre unos centímetros en sentido transversal y la tapa rozaría el casco:
            # esos puntos (dentro de la amurada, no visibles) se funden con la punta
            for tip in tips:
                near_tip = [v for v in bv if v is not tip and (v.co.xy - tip.co.xy).length < 0.2]
                if near_tip:
                    bmesh.ops.pointmerge(bm, verts=near_tip + [tip], merge_co=tip.co.copy())
            bnd = [e for e in bm.edges if e.is_boundary]
            bv = {v for e in bnd for v in e.verts}
            tips = sorted([v for v in bv if abs(v.co.y) <= 1e-4], key=lambda v: v.co.x)
        nb_ = {v: [w for e in v.link_edges if e.is_boundary for w in e.verts if w is not v] for v in bv}
        chains = []
        if len(tips) == 2 and all(len(nb_[v]) == 2 for v in bv):
            for start in nb_[tips[0]]:
                ch, prev, cur = [tips[0]], tips[0], start
                while cur is not tips[1] and len(ch) <= len(bv):
                    ch.append(cur)
                    prev, cur = cur, [w for w in nb_[cur] if w is not prev][0]
                ch.append(tips[1])
                chains.append(ch)
        if len(chains) == 2 and len(chains[0]) + len(chains[1]) == len(bv) + 2:
            def frac(ch):
                L = [0.0]
                for i in range(1, len(ch)):
                    L.append(L[-1] + (ch[i].co - ch[i - 1].co).length)
                return [x / L[-1] for x in L]
            A, B = chains
            fa, fb = frac(A), frac(B)
            bm.verts.index_update()
            tb = bm.copy()
            tb.verts.ensure_lookup_table()
            im = {v: tb.verts[v.index] for v in bm.verts}
            try:
                i = j = 0
                while i < len(A) - 1 or j < len(B) - 1:
                    adv_a = j == len(B) - 1 or (i < len(A) - 1 and fa[i + 1] <= fb[j + 1])
                    if adv_a:
                        tri = [A[i], A[i + 1], B[j]]
                        i += 1
                    else:
                        tri = [A[i], B[j + 1], B[j]]
                        j += 1
                    if len({id(x) for x in tri}) == 3:
                        tb.faces.new([im[x] for x in tri])
                if is_closed(tb) and not self_intersects_quick(tb):
                    orient(tb)
                    bm.free()
                    return tb, 'tapada_cremallera'
                log('  tapa en cremallera: no cerrada o autointersecada')
            except ValueError as ex:
                log('  tapa en cremallera falló:', ex)
            tb.free()
        else:
            log('  tapa en cremallera no aplicable: puntas %d cadenas %s' % (len(tips), [len(c) for c in chains]))
    if name == 'Cubierta_Principal':
        # las puntas de proa y popa, donde la cubierta se estrecha a cero y el espesor la plegaría, ya las
        # cubren la amurada y el casco
        xs = [v.co.x for v in bm.verts]
        x0, x1 = min(xs), max(xs)
        cut = [f for f in bm.faces if not (x0 + 0.4 < f.calc_center_median().x < x1 - 0.9)]
        bmesh.ops.delete(bm, geom=cut, context='FACES')
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        a0 = area(bm)
    if name == 'Amurada' and bnd:
        # dos lazos (pie exterior e interior): puente de caras entre ellos
        try:
            bmesh.ops.bridge_loops(bm, edges=bnd)
            if is_closed(bm):
                orient(bm)
                return bm, 'puente_lazos'
        except Exception as ex:
            log('  bridge_loops falló:', ex)
    # 1) tapar agujeros
    tb = bm.copy()
    bnd = [e for e in tb.edges if e.is_boundary]
    res = bmesh.ops.holes_fill(tb, edges=bnd, sides=0)
    nf = res['faces']
    cap_area = area(tb, nf)
    if nf:
        tri = bmesh.ops.triangulate(tb, faces=nf, quad_method='BEAUTY', ngon_method='BEAUTY')
    force_fill = name in ('Casco_Forro', 'Caseta', 'Puente_Gobierno')
    if name == 'Cubierta_Principal':
        tb.free()
        nb = solidify(bm, tsheet_for(name))
        if is_closed(nb):
            orient(nb)
            bm.free()
            return nb, 'espesor'
        nb.free()
        return None, 'FALLO'
    if is_closed(tb):
        orient(tb)
        vol = tb.calc_volume(signed=True)
        ratio = cap_area / max(a0, 1e-9)
        if force_fill or (ratio < 0.8 and vol > 0.002 * a0):
            bm.free()
            return tb, 'tapada'
    tb.free()
    # 2) lámina: dar espesor
    nb = solidify(bm, tsheet_for(name), center=any(k in name for k in SHEET_CENTER))
    if is_closed(nb):
        orient(nb)
        bm.free()
        return nb, 'espesor'
    nb.free()
    return None, 'FALLO'


# ---------------------------------------------------------------------------------------------
def thicken(bm, t_min):
    """Engruesa zonas más finas que t_min: cada cara se desplaza hacia fuera (t_min - espesor)/2;
    el desplazamiento de cada vértice resuelve las restricciones de sus caras (mínimos cuadrados)."""
    bmesh.ops.triangulate(bm, faces=bm.faces[:])      # el centro de un triángulo está sobre él (cuadriláteros alabeados no)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    bvh = BVHTree.FromBMesh(bm)
    need = {}
    eps = 1e-4
    for f in bm.faces:
        c = f.calc_center_median()
        n = f.normal
        if n.length < 0.5 or f.calc_area() < 1e-10:
            continue
        hit = bvh.ray_cast(c - n * eps, -n, t_min * 2)
        d = (hit[3] + eps) if hit[0] is not None else t_min * 2
        if d < t_min:
            need[f.index] = (t_min - d) / 2
    if not need:
        return 0
    moved = 0
    newco = {}
    for v in {v for fi in need for v in bm.faces[fi].verts}:
        A, b = [], []
        for f in v.link_faces:
            if f.normal.length < 0.5:
                continue
            A.append(f.normal[:])
            b.append(need.get(f.index, 0.0))
        if not A:
            continue
        A, b = np.array(A), np.array(b)
        D, *_ = np.linalg.lstsq(A, b, rcond=1e-3)
        L = np.linalg.norm(D)
        if L > t_min:
            D *= t_min / L
        newco[v] = v.co + Vector(D)
    for v, c in newco.items():
        v.co = c
        moved += 1
    return moved


def dilate(bm, d):
    """Dilata la pieza d (todas las caras hacia fuera), para que las piezas que solo se tocan
    (apoyadas o enrasadas) se solapen y se fundan en la unión. d = 5 mm reales = 0.025 mm a 1:200."""
    bm.normal_update()
    newco = []
    for v in bm.verts:
        A = [f.normal[:] for f in v.link_faces if f.normal.length > 0.5]
        if not A:
            continue
        A = np.array(A)
        D, *_ = np.linalg.lstsq(A, np.full(len(A), d), rcond=1e-2)
        L = np.linalg.norm(D)
        if L > 4 * d:
            D *= 4 * d / L
        newco.append((v, v.co + Vector(D)))
    for v, c in newco:
        v.co = c


def mb_to_bmesh(mb):
    nb = bmesh.new()
    vs = [nb.verts.new(p) for p in mb.verts]
    for f in mb.faces:
        try:
            nb.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(nb, verts=nb.verts, dist=1e-6)
    return nb


def oriented_box(c, n, a, ext_n, ext_a, ext_b):
    """Caja en el marco (n, a, b = n x a) con rangos [min, max] en cada eje, centrada en el punto c."""
    n, a = Vector(n).normalized(), Vector(a).normalized()
    b = n.cross(a).normalized()
    mb = MB_cls()
    pts = [c + n * en + a * ea + b * eb for en in ext_n for ea in ext_a for eb in ext_b]
    idx = mb.vs(pts)
    q = lambda i, j, k: idx[i * 4 + j * 2 + k]
    for f in ((q(0, 0, 0), q(0, 1, 0), q(0, 1, 1), q(0, 0, 1)), (q(1, 0, 0), q(1, 0, 1), q(1, 1, 1), q(1, 1, 0)),
              (q(0, 0, 0), q(0, 0, 1), q(1, 0, 1), q(1, 0, 0)), (q(0, 1, 0), q(1, 1, 0), q(1, 1, 1), q(0, 1, 1)),
              (q(0, 0, 0), q(1, 0, 0), q(1, 1, 0), q(0, 1, 0)), (q(0, 0, 1), q(0, 1, 1), q(1, 1, 1), q(1, 0, 1))):
        mb.f(list(f), 0)
    bm = mb_to_bmesh(mb)
    orient(bm)
    return bm


def stack_print(path, r, mouth_n, codo_r, segs, pocket_wall=None):
    """Escape para impresión, con la misma trayectoria y el mismo corte de boca que cp.equipos._stack:
    tubo cerrado prolongado más allá de la boca, caja de corte al otro lado del plano de la boca y, si se
    pide, cajera cilíndrica (boca hueca) con pared de 'pocket_wall'. Devuelve [(bmesh, op)]."""
    P_ = [Vector(q) for q in path]
    c = P_[-1].copy()
    n = Vector(mouth_n).normalized()
    T = (P_[-1] - P_[-2]).normalized()
    tn = T.dot(n)
    if tn < 0.2:
        n = (n + T * (0.2 - tn)).normalized()
        tn = T.dot(n)
    reach = r * math.sqrt(max(0.0, 1 - tn * tn)) / tn
    ext = reach + 0.15 + 0.3
    pts = P_[:-1] + [P_[-1] + T * ext]
    # codos vivos: tramos rectos cilíndricos y una esfera en cada codo (un barrido con radio de codo menor
    # que el del tubo se autointersecaría por el lado interior del codo)
    out = []
    for i in range(len(pts) - 1):
        mb = MB_cls()
        mb.cyl(pts[i], pts[i + 1], r, 0, segs=segs)
        tb = mb_to_bmesh(mb)
        orient(tb)
        out.append((tb, '+'))
    for i in range(1, len(pts) - 1):
        mb = MB_cls()
        mb.sphere(pts[i], r, 0, segs=segs, rings=segs // 2)
        sb = mb_to_bmesh(mb)
        orient(sb)
        out.append((sb, '+'))
    a = (T - n * tn).normalized()
    span_a = r / max(tn, 0.2) + 0.25
    out.append((oriented_box(c, n, a, (0.0, 3.0), (-span_a, 3.0), (-r - 0.6, r + 0.6)), '-'))
    if pocket_wall is not None:
        rp = r - pocket_wall
        mb2 = MB_cls()
        mb2.cyl(c - T * (reach + 0.20), c + T * (reach + 0.6), rp, 0, segs=segs)
        pk = mb_to_bmesh(mb2)
        orient(pk)
        out.append((pk, '-'))
    return out


def convex_hull_bm(points):
    nb = bmesh.new()
    vs = [nb.verts.new(p) for p in points]
    res = bmesh.ops.convex_hull(nb, input=vs, use_existing_faces=False)
    junk = list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(nb, geom=junk, context='VERTS')
    bmesh.ops.remove_doubles(nb, verts=nb.verts, dist=1e-6)
    bmesh.ops.triangulate(nb, faces=nb.faces[:])
    orient(nb)
    return nb


def build_bridge_print(ob, group):
    """Puente para impresión: bloque macizo (envolvente convexa de sus fachadas: dos troncos octogonales,
    banda de ventanas abierta hacia arriba y chaflán del techo) menos un rebaje por cada ventana y puerta,
    con la forma exacta de su jamba (de la cara exterior al plano del vidrio u hoja), prolongado hacia fuera."""
    bm = object_bmesh(ob)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 3], context='FACES')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    pts = [v.co.copy() for v in bm.verts if v.link_faces]
    out = [(convex_hull_bm(pts), '+')]
    cen = sum(pts, Vector()) / len(pts)
    jamb = [f for f in bm.faces if f.material_index == 2]
    seen = set()
    n_cut = 0
    for f in jamb:
        if f in seen:
            continue
        comp, stack = [], [f]
        seen.add(f)
        while stack:
            g = stack.pop()
            comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.material_index == 2 and h not in seen:
                        seen.add(h)
                        stack.append(h)
        vs = list({v for g in comp for v in g.verts})
        if len(vs) != 8:
            continue
        # exteriores: los que también pertenecen a caras de fachada; interiores: solo a la jamba
        outer = [v for v in vs if any(g.material_index != 2 for g in v.link_faces)]
        inner = [v for v in vs if v not in outer]
        if len(outer) != 4 or len(inner) != 4:
            continue
        ci = sum((v.co for v in inner), Vector()) / 4
        co_ = sum((v.co for v in outer), Vector()) / 4
        dirn = (co_ - ci).normalized()
        cut = [v.co.copy() for v in inner] + [v.co + dirn * 0.15 for v in outer]
        out.append((convex_hull_bm(cut), '-'))
        n_cut += 1
    bm.free()
    log('  puente: bloque macizo y %d rebajes de ventanas/puertas' % n_cut)
    return [['Puente_Gobierno', b, group, op] for b, op in out]


# ---------------------------------------------------------------------------------------------
# Barandillas y escaleras "macizas" para impresión (versión simplificada)
# Las barandillas abiertas (candeleros y pasamanos de 0.2-0.3 mm a 1:200) se rompen con los soportes y al
# lavar/curar. Se sustituyen por un panel continuo de 0.6 mm que nace de la cubierta, con pasamanos superior,
# un pasamanos intermedio y candeleros en relieve (0.8-0.9 mm): una sola pared rígida, sin voladizos, que no
# necesita soportes propios. Las escaleras inclinadas pasan a ser un bloque escalonado macizo con el mismo
# panel como pasamanos; la escala vertical al techo del puente se omite.
RAIL_PANEL = 0.60      # mm impresos (panel continuo)
RAIL_TOP = 0.90        # diámetro del pasamanos superior, mm
RAIL_MID = 0.80        # diámetro del pasamanos intermedio y de los candeleros, mm


def railing_print(mb, pts, mat, h=1.0, closed=False, n_mid=2, step=1.35, z_bottom=-0.06, **kw):
    Pp = [Vector(p) for p in pts]
    if len(Pp) < 2:
        return
    up = Vector((0, 0, 1))
    tw = RAIL_PANEL * MM
    seq = Pp + ([Pp[0]] if closed else [])
    zt = h - 0.02
    for a, b in zip(seq[:-1], seq[1:]):
        if (b - a).length < 1e-4:
            continue
        zc = (z_bottom + zt) / 2
        mb.box_pts(a + up * zc, b + up * zc, tw, zt - z_bottom, mat, up=(0, 0, 1))
    for p in (seq[:-1] if closed else Pp[1:-1]):                    # rellenos de esquina
        mb.cyl(p + up * z_bottom, p + up * zt, tw / 2, mat, segs=12)
    mb.tube([p + up * h for p in Pp], RAIL_TOP * MM / 2, mat, segs=12, closed=closed, caps='round')
    mb.tube([p + up * (h * 0.5) for p in Pp], RAIL_MID * MM / 2, mat, segs=12, closed=closed, caps='round')
    posts = resample_fn(seq, step)
    if closed:
        posts = posts[:-1]
    for p in posts:
        mb.cyl(p + up * z_bottom, p + up * h, RAIL_MID * MM / 2, mat, segs=12)


def stair_print(mb, bottom, top, width, m_steps, m_rail, rails=(True, True), h_rail=0.95):
    b, t = Vector(bottom), Vector(top)
    d = t - b
    run = Vector((d.x, d.y, 0))
    L = run.length
    fwd = run.normalized()
    lat = Vector((-fwd.y, fwd.x, 0))
    n = max(3, int(round(d.z / 0.22)))
    base = -0.30                                   # el bloque entra en la cubierta o el techo que lo sostiene
    poly = [(0.0, base), (L, base)]
    for k in range(n, 0, -1):
        poly += [(L * k / n, d.z * k / n), (L * (k - 1) / n, d.z * k / n)]
    M = Matrix(((fwd.x, 0, lat.x, b.x), (fwd.y, 0, lat.y, b.y), (0, 1, 0, b.z), (0, 0, 0, 1)))
    mb.prism(poly, -width / 2, width / 2, m_steps, M)
    tw = RAIL_PANEL * MM
    for s, on in zip((-1, 1), rails):
        if on:
            o = lat * (s * (width / 2 - tw / 2))
            railing_print(mb, [b + o, t + o], m_rail, h=h_rail, step=1.2, z_bottom=-0.30)


def vertical_ladder_print(*a, **k):
    return None


def build_railings_print():
    """Barandillas y escaleras con la misma trazada que cp.detalles.build_barandillas, en versión maciza."""
    from cp import detalles as D, casco as C, superestructura as S
    root = bpy.data.objects.get('CERRO_PANDO_ROOT')
    cas = C.Casco(root['calibracion_X_POPA'], root['calibracion_X_PROA'], root['calibracion_B_MAX'])
    roof_top = S.inset_poly(S.ccw(S.caseta_footprint()), P.CASETA['chaflan'])
    mats = {k: bpy.data.materials.new('_tmp_' + k) for k in ('baranda', 'blanco', 'cubierta')}
    coll = bpy.data.collections.new('_tmp_barandillas')
    bpy.context.scene.collection.children.link(coll)
    orig = (D.railing, D.stair, D.vertical_ladder)
    D.railing, D.stair, D.vertical_ladder = railing_print, stair_print, vertical_ladder_print
    try:
        ob = D.build_barandillas(cas, mats, coll, roof_top)
    finally:
        D.railing, D.stair, D.vertical_ladder = orig
    ob.name = 'Barandillas_Escaleras_macizas'
    isls = raw_islands(ob)
    me = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bpy.data.collections.remove(coll)
    for m in mats.values():
        bpy.data.materials.remove(m)
    return isls


def build_propeller_print(ob):
    """Hélice como sólidos cerrados limpios (cubo + palas) con la misma geometría helicoidal del modelo
    (cp/propulsion.py), pero con el espesor mínimo imprimible incorporado al perfil (canto redondeado de
    diámetro t_min en los bordes): no hay que engrosar después, así que no se autointerseca ni se rehace por
    vóxeles. La punta de pala llega 3 cm (reales) dentro de la tobera: con la holgura real (4 cm = 0.2 mm a
    1:200) la resina se fusionaría a medias; unida, la pala queda sujeta por ambos extremos."""
    from cp import propulsion as PR
    pr = P.PROPULSORES
    tmin = tmin_for(ob.name)
    Mx = Matrix.Rotation(math.radians(90), 4, 'Y')
    R_imp = pr['r_tobera_int'] + 0.03
    mb = MB_cls()
    mb.lathe(PR.CUBO_PERFIL, 48, 0, Mx)
    for k in range(pr['n_palas']):
        PR._blade(mb, 0, 2 * math.pi * k / pr['n_palas'] + 0.3, 0.27, R_imp, P.D_HELICE, 0.95 * P.D_HELICE,
                  t_min=tmin)
    bm = mb_to_bmesh(mb)
    bm.transform(ob.matrix_world)
    out = [sub_bmesh(isl) for isl in islands(bm)]
    bm.free()
    for b in out:
        orient(b)
    return out


def build_stacks_print():
    """Tubos principal y auxiliar de ambos escapes (parámetros de cp/params.py, como build_chimeneas)."""
    c = P.CHIMENEA
    res = []
    for side, banda, g_main, g_aux in ((1, 'Babor', 1, 2), (-1, 'Estribor', 3, 4)):
        x = c['x']
        y0 = side * c['y']
        z0 = c['z0'] + 0.05
        z1 = c['z_codo1']
        y2 = side * c['y_codo2']
        z2 = z1 + abs(c['y'] - c['y_codo2']) / math.tan(math.radians(c['incl_deg']))
        yb = side * (c['y_codo2'] + c['remate_largo'] * math.sin(math.radians(c['remate_deg'])))
        zb = z2 + c['remate_largo'] * math.cos(math.radians(c['remate_deg']))
        el = math.radians(c['boca_elev_deg'])
        n = (0.0, side * math.cos(el), math.sin(el))
        for bm, op in stack_print([(x, y0, z0), (x, y0, z1), (x, y2, z2), (x, yb, zb)], c['r'], n, c['codo_r'], 48,
                                  pocket_wall=max(0.06, T_MIN['default'] * 0.75)):
            res.append(['Chimenea_' + banda, bm, g_main, op])
        if SIMPLE:
            continue
        ox, oy = c['off_aux']
        xa, ya = x + ox, side * (c['y'] + oy)
        for bm, op in stack_print([(xa, ya, z0), (xa, ya, c['z_aux_top'] - 0.5), (xa, ya, c['z_aux_top'])],
                                  c['r_aux'], (0.0, side * 0.5, 0.866), 0.02, 24):
            res.append(['Chimenea_' + banda, bm, g_aux, op])
    return res


class Support:
    """Conjunto de piezas de soporte con BVH global y BVH por pieza (para proyectar un rótulo solo sobre la
    superficie en la que está, sin saltar a piezas vecinas como marcos de ventana)."""

    def __init__(self, bms, names=None):
        import bisect
        self._bisect = bisect.bisect_right
        self.bms = bms
        self.names = names or [''] * len(bms)
        verts, polys, self.off, voff = [], [], [0], 0
        for b in bms:
            b.verts.ensure_lookup_table()
            idx = {v: i for i, v in enumerate(b.verts)}
            verts.extend(v.co.copy() for v in b.verts)
            polys.extend([voff + idx[v] for v in f.verts] for f in b.faces)
            voff += len(b.verts)
            self.off.append(len(polys))
        self.bvh = BVHTree.FromPolygons(verts, polys)
        self.cache = {}

    def name_of(self, poly_index):
        return self.names[self._bisect(self.off, poly_index) - 1]

    def island(self, poly_index):
        k = self._bisect(self.off, poly_index) - 1
        if k not in self.cache:
            self.cache[k] = BVHTree.FromBMesh(self.bms[k])
        return self.cache[k]


def place_lettering(bm, sup, final_bvh, rel=None, bold=0.0):
    """Rótulo (texto extruido a unos milímetros de su superficie): cada vértice se proyecta sobre la pieza de
    soporte (la más próxima al centro del rótulo); los de la cara base quedan REL_EMBEBIDO dentro y los de la
    cara vista REL_SALIENTE fuera (más lo que haya engrosado el soporte, p. ej. una placa)."""
    co = np.array([v.co[:] for v in bm.verts])
    cen = Vector(co.mean(0))
    h = sup.bvh.find_nearest(cen, 1.0)
    if h[0] is None:
        return False
    isl = sup.island(h[2])
    h2 = final_bvh.find_nearest(cen, 1.0)
    grow = max(0.0, h[3] - h2[3]) if h2[0] is not None else 0.0
    rel = REL_SALIENTE if rel is None else rel
    # cara vista / cara base por la orientación de las propias caras del rótulo (la distancia no sirve:
    # las dos caras distan 4 mm y el facetado del casco desvía hasta ~4 mm de la superficie teórica)
    orient(bm)
    n_loc = (cen - h[0]).normalized() if (cen - h[0]).length > 1e-6 else h[1]
    if bold > 0:
        # negrita: las caras laterales del trazo se desplazan 'bold' hacia fuera, en el plano del rótulo
        bm.normal_update()
        moves = []
        for v in bm.verts:
            A, b = [], []
            for f in v.link_faces:
                if f.normal.length < 0.5:
                    continue
                A.append(f.normal[:])
                b.append(0.0 if abs(f.normal.dot(n_loc)) > 0.5 else bold)
            if not A or max(b) == 0:
                continue
            D, *_ = np.linalg.lstsq(np.array(A), np.array(b), rcond=1e-2)
            L = np.linalg.norm(D)
            if L > 3 * bold:
                D *= 3 * bold / L
            moves.append((v, v.co + Vector(D)))
        for v, c in moves:
            v.co = c
    near = [isl.find_nearest(v.co, 1.0) for v in bm.verts]
    if any(x[0] is None for x in near):
        return False
    top_v, bot_v = set(), set()
    for f in bm.faces:
        d = f.normal.dot(n_loc)
        if d > 0.5:
            top_v.update(f.verts)
        elif d < -0.5:
            bot_v.update(f.verts)
    ds = [x[3] for x in near]
    thr = (min(ds) + max(ds)) / 2
    # proyección a lo largo de una dirección fija (n_loc): es inyectiva, a diferencia del punto más próximo
    # sobre una superficie facetada (que lleva varios puntos a la misma arista y pliega el rótulo)
    newco = []
    for v, (pn, nrm, _, dist) in zip(bm.verts, near):
        if v in top_v and v not in bot_v:
            top = True
        elif v in bot_v and v not in top_v:
            top = False
        else:
            top = dist > thr
        hit = isl.ray_cast(v.co + n_loc * 0.3, -n_loc, 0.6)
        p = hit[0] if hit[0] is not None else pn
        newco.append(p + n_loc * ((rel + grow) if top else -REL_EMBEBIDO))
    for v, c in zip(bm.verts, newco):
        v.co = c
    orient(bm)
    return True


def build_name_islands():
    """NOMBRE_EXTRA en la amurada de ambas bandas, con la misma letra, cuerpo y altura que CERRO PANDO,
    ajustado a la superficie igual que los demás rótulos (cp.rotulos)."""
    from cp import rotulos as R, casco as C, defensas as Dd
    root = bpy.data.objects.get('CERRO_PANDO_ROOT')
    cas = C.Casco(root['calibracion_X_POPA'], root['calibracion_X_PROA'], root['calibracion_B_MAX'])
    mb = MB_cls()
    for side in (1, -1):
        xc = NOMBRE_X
        zr = cas.z_rail(xc)
        zc = (zr + Dd.z_sup(xc) + P.R_DEF_LAT) / 2 + 0.06
        slope = (cas.z_rail(xc + 0.5) - cas.z_rail(xc - 0.5)) * -side
        sm = R.SurfaceMap(cas, side, xc, zc, slope=slope)
        R._place_text(mb, 0, NOMBRE_EXTRA, R.F_BOLD_IT, 0.50, sm, spacing=1.1)
    bm = mb_to_bmesh(mb)
    out = [sub_bmesh(isl) for isl in islands(bm)]
    bm.free()
    return out


def self_intersects(bm):
    bm.faces.ensure_lookup_table()
    bvh = BVHTree.FromBMesh(bm)
    for a, b in bvh.overlap(bvh):
        if a < b and not (set(bm.faces[a].verts) & set(bm.faces[b].verts)):
            return True
    return False


def voxel_fix(bm, vox):
    """Reconstruye una pieza autointersecada por volumen (remallado por vóxeles)."""
    me = bpy.data.meshes.new('_vox')
    bm.to_mesh(me)
    ob = bpy.data.objects.new('_vox', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('R', 'REMESH')
    md.mode = 'VOXEL'
    md.voxel_size = vox
    md.adaptivity = 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(dg)
    m2 = eo.to_mesh()
    nb = bmesh.new()
    nb.from_mesh(m2)
    eo.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(nb, faces=nb.faces[:])
    if nb.faces:
        orient(nb)
    return nb


# ---------------------------------------------------------------------------------------------
t0 = time.time()
log('Escala 1:%d -> 1 mm impreso = %.3f m reales; mínimo general %.3f m%s' % (
    ESCALA, MM, T_MIN['default'], ' | VERSIÓN SIMPLIFICADA' if SIMPLE else ''))
objs = []
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.hide_render or ob.name in SKIP or ob.name.startswith('UCX_'):
        continue
    if any(c.name.startswith(('00_', '90_')) for c in ob.users_collection):
        continue
    objs.append(ob)
log('Objetos a preparar:', len(objs))

def bvh_of(bms):
    verts, polys, off = [], [], 0
    for b in bms:
        b.verts.ensure_lookup_table()
        idx = {v: i for i, v in enumerate(b.verts)}
        verts.extend(v.co.copy() for v in b.verts)
        polys.extend([off + idx[v] for v in f.verts] for f in b.faces)
        off += len(b.verts)
    return BVHTree.FromPolygons(verts, polys)


def dist_range(bvh, bm):
    ds = []
    for v in bm.verts:
        h = bvh.find_nearest(v.co, 1.0)
        ds.append(h[3] if h[0] is not None else 9.0)
    return min(ds), max(ds)


def obb_dims(bm):
    co = np.array([v.co[:] for v in bm.verts])
    c = co - co.mean(0)
    _, _, vt = np.linalg.svd(c, full_matrices=False)
    return np.sort((c @ vt.T).ptp(0))


def keep_simple(name, ib):
    """Filtro de la versión simplificada (isla original, antes de cerrar)."""
    if name == 'Mastil_Techo_Puente':
        d = obb_dims(ib)                 # se conservan el palo principal, su base y el pedestal del radar
        return d[0] >= 0.2 and d[2] >= 0.5
    if name.startswith('Chimenea_') and is_closed(ib):
        return obb_dims(ib)[1] >= 0.5    # anillos y collarines; fuera tirantes, riostras y abrazaderas
    return True


def keep_simple_closed(name, cb):
    """Filtro sobre la pieza ya cerrada: elementos de sección fina (tuberías, aros salvavidas, postes)."""
    if name == 'Contraincendios_Salvamento':
        a = area(cb)
        return a > 0 and 4 * abs(cb.calc_volume(signed=True)) / a >= 0.25
    return True


def raw_islands(ob):
    """Islas del objeto según su conectividad original (sin fusionar piezas que solo se tocan)."""
    bm = object_bmesh(ob)
    if ob.name == 'Puente_Gobierno':
        # sin hojas de puerta: las puertas quedan como huecos rehundidos, igual que las ventanas
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 3], context='FACES')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    out = [sub_bmesh(isl) for isl in islands(bm)]
    bm.free()
    return out


def prepare_island(ib, name, st):
    """Cierra (y si hace falta limpia) una isla; devuelve lista de bmesh cerrados."""
    if is_closed(ib):
        # anillos duplicados y caras degeneradas (p. ej. puntos repetidos en el recorrido de un tubo)
        tb = ib.copy()
        bmesh.ops.remove_doubles(tb, verts=tb.verts, dist=1e-6)
        bmesh.ops.dissolve_degenerate(tb, dist=1e-6, edges=tb.edges[:])
        if is_closed(tb):
            ib.free()
            ib = tb
        else:
            tb.free()
        orient(ib)
        st['acciones']['cerrada'] = st['acciones'].get('cerrada', 0) + 1
        return [ib]
    clean(ib)
    out = []
    for sub in islands(ib):
        sb = sub_bmesh(sub)
        cb, act = close_island(sb, name, st)
        st['acciones'][act] = st['acciones'].get(act, 0) + 1
        if cb is None:
            co = np.array([v.co[:] for v in sb.verts]) if sb.is_valid and len(sb.verts) else np.zeros((1, 3))
            st['fallos'].append({'caras': len(sub), 'cerca_de': [round(float(x), 2) for x in co.mean(0)]})
            continue
        out.append(cb)
    ib.free()
    return out


no_dilate = set()    # piezas que no se dilatan (rótulos embebidos, casco)
pieces = []          # [nombre, bmesh cerrado, grupo, op]: grupo 0 = unión general; op '-' = corte del grupo
report = {}
support_raw = []     # geometría original (para clasificar las caras de los rótulos)
support_names = []   # objeto de cada isla de soporte
rot_cands = []       # (nombre, bmesh) islas de objetos de rotulación aún sin clasificar

for ob in sorted(objs, key=lambda o: o.name):
    name = ob.name
    isls = raw_islands(ob)
    st = report.setdefault(name, {'islas': len(isls), 'acciones': {}, 'engrosadas_vert': 0, 'fallos': []})
    if SIMPLE and name in QUITAR_SIMPLE:
        st['acciones']['quitada_simplificado'] = len(isls)
        continue
    if SIMPLE and name in MACIZAS_SIMPLE:
        for ib in isls:
            ib.free()
        isls = build_railings_print()
        st['acciones']['rehecha_maciza'] = len(isls)
    if SIMPLE:
        n0 = len(isls)
        isls = [ib for ib in isls if keep_simple(name, ib)]
        if len(isls) < n0:
            st['acciones']['islas_quitadas_simplificado'] = n0 - len(isls)
    if name in ROTULOS:
        rot_cands.extend((name, ib) for ib in isls)
        continue
    if name == 'Puente_Gobierno':
        support_raw.extend(isls)
        support_names.extend([name] * len(isls))
        pieces.extend(build_bridge_print(ob, 5))
        st['acciones']['bloque_con_rebajes'] = 1
        continue
    if name.endswith('_Helice'):
        support_raw.extend(isls)
        support_names.extend([name] * len(isls))
        hp = build_propeller_print(ob)
        if all(is_closed(b) for b in hp):
            pieces.extend([name, b, 0, '+'] for b in hp)
            st['acciones']['rehecha_solida_espesor_minimo'] = len(hp)
            continue
        for b in hp:
            b.free()
        st['fallos'].append({'helice_solida': 'no cerrada; se usa la malla del modelo'})
        isls = raw_islands(ob)
    for ib in isls:
        support_raw.append(ib.copy())
        support_names.append(name)
        if name.startswith('Chimenea_') and not is_closed(ib):
            # tubos principal y auxiliar: se rehacen abajo con corte booleano exacto de la boca
            st['acciones']['rehecha'] = st['acciones'].get('rehecha', 0) + 1
            ib.free()
            continue
        for cb in prepare_island(ib, name, st):
            if SIMPLE and not keep_simple_closed(name, cb):
                st['acciones']['piezas_quitadas_simplificado'] = st['acciones'].get('piezas_quitadas_simplificado', 0) + 1
                continue
            if name not in SIN_ENGROSAR:
                st['engrosadas_vert'] += thicken(cb, tmin_for(name))
            orient(cb)
            pieces.append([name, cb, 0, '+'])
            if name in SIN_ENGROSAR:
                no_dilate.add(id(cb))
pieces.extend(build_stacks_print())

# rótulos: una isla es "rótulo" si toda ella está a 3-16 mm de una superficie de soporte (modelo de render:
# separación 7 mm + espesor 4 mm). Dos pasadas: la segunda incluye las placas como soporte.
letters = []
sup = bvh_of(support_raw)
pend = []
for name, ib in rot_cands:
    if name == 'Rotulos':            # este objeto solo contiene rotulación (textos, emblemas, marcas)
        letters.append((name, ib))
        continue
    lo, hi = dist_range(sup, ib)
    (letters if (lo > 0.002 and hi < 0.016) else pend).append((name, ib))
if pend:
    rest = []
    for i, (name, ib) in enumerate(pend):
        others = [b for j, (_, b) in enumerate(pend) if j != i]
        lo, hi = dist_range(bvh_of(support_raw + others), ib)
        (letters if (lo > 0.002 and hi < 0.016) else rest).append((name, ib))
    for name, ib in rest:                       # placas y demás: piezas normales
        st = report[name]
        support_raw.append(ib.copy())
        support_names.append(name)
        for cb in prepare_island(ib, name, st):
            st['engrosadas_vert'] += thicken(cb, tmin_for(name))
            orient(cb)
            pieces.append([name, cb, 0, '+'])
sup_final = bvh_of([p[1] for p in pieces if p[3] == '+'])
sup_orig = Support(support_raw, support_names)
if CON_NOMBRE:
    _nombre = 'Rotulo_' + NOMBRE_EXTRA.replace(' ', '_')
    report[_nombre] = {'islas': 0, 'acciones': {}, 'engrosadas_vert': 0, 'fallos': []}
    for ib in build_name_islands():
        letters.append((_nombre, ib))
        report[_nombre]['islas'] += 1
else:
    log('Sin el nombre añadido (%s)' % NOMBRE_EXTRA)
quitados_caseta = 0
for name, ib in letters:
    st = report[name]
    if not is_closed(ib):
        clean(ib)
        r = bmesh.ops.holes_fill(ib, edges=[e for e in ib.edges if e.is_boundary], sides=0)
        bmesh.ops.triangulate(ib, faces=r['faces'])
    co_l = np.array([v.co[:] for v in ib.verts]) if ib.verts else np.zeros((1, 3))
    h_l = sup_orig.bvh.find_nearest(Vector(co_l.mean(0)), 1.0)
    s_name = sup_orig.name_of(h_l[2]) if h_l[0] is not None else ''
    lo_l, hi_l = co_l.min(0), co_l.max(0)
    if name == 'Rotulos' and -1.35 < lo_l[0] and hi_l[0] < -0.15 and 4.10 < lo_l[2] and hi_l[2] < 4.275 \
            and 4.15 < abs(co_l[:, 1].mean()) < 4.30:
        # "CANAL DE PANAMÁ" pequeño de los costados de la caseta (tocaba el portillo): se elimina; la
        # estrella pequeña de encima (z > 4.27) se conserva
        quitados_caseta += 1
        st['acciones']['quitado_texto_caseta'] = st['acciones'].get('quitado_texto_caseta', 0) + 1
        ib.free()
        continue
    big = s_name in SOPORTE_GRANDE
    if not is_closed(ib) or not place_lettering(ib, sup_orig, sup_final, rel=REL_GRANDE if big else REL_SALIENTE,
                                                bold=NEGRITA if big else 0.0):
        st['fallos'].append({'rotulo_abierto_o_sin_soporte': len(ib.faces)})
        continue
    if big:
        k_ = 'rotulo_relieve_%.2fmm' % (REL_GRANDE / MM)
        st['acciones'][k_] = st['acciones'].get(k_, 0) + 1
    st['acciones']['rotulo'] = st['acciones'].get('rotulo', 0) + 1
    pieces.append([name, ib, 0, '+'])
    no_dilate.add(id(ib))          # ya entra 5 cm en su soporte: no necesita dilatarse
log('Rótulos reubicados: %d; texto pequeño de la caseta quitado: %d piezas' % (len(letters), quitados_caseta))
for name in sorted(report):
    st = report[name]
    log('%-34s islas=%-4d %s engros=%d fallos=%d' % (name, st['islas'], st['acciones'], st['engrosadas_vert'],
                                                    len(st['fallos'])))

# exportar (con dilatación mínima de todas las piezas; un poco distinta en cada una para que no queden
# caras exactamente coplanarias entre piezas distintas, que en STL darían aristas no-variedad)
names, V, F, grupos, ops = [], [], [], [], []
rng = np.random.default_rng(723)
revox = {}
for name, b, grp, op in pieces:
    bmesh.ops.triangulate(b, faces=b.faces[:])
    jit = 1.0 + 0.12 * rng.random()
    if op == '+' and id(b) not in no_dilate:
        dilate(b, DILATA * jit)
    if self_intersects(b):
        # pieza autointersecada (una unión booleana exacta no la admite): se rehace por vóxeles
        co = np.array([v.co[:] for v in b.verts])
        c0 = co - co.mean(0)
        _, _, vt = np.linalg.svd(c0, full_matrices=False)
        mind = float((c0 @ vt.T).ptp(0).min())
        vox = 0.004 if (name in ROTULOS or name.startswith('Rotulo')) else float(np.clip(mind / 6.0, 0.003, 0.015))
        nb = voxel_fix(b, vox)
        if nb.faces and is_closed(nb):
            b.free()
            b = nb
            revox[name] = revox.get(name, 0) + 1
            if self_intersects(b):
                report[name]['fallos'].append({'autointerseccion_tras_voxel': [round(float(x), 2) for x in co.mean(0)]})
        else:
            nb.free()
            report[name]['fallos'].append({'autointersecada': [round(float(x), 2) for x in co.mean(0)]})
    b.verts.ensure_lookup_table()
    idx = {v: i for i, v in enumerate(b.verts)}
    V.append(np.array([v.co[:] for v in b.verts], dtype=np.float64))
    F.append(np.array([[idx[v] for v in f.verts] for f in b.faces], dtype=np.int32))
    names.append(name)
    grupos.append(grp)
    ops.append(op)
    b.free()
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
np.savez_compressed(OUT, names=np.array(names), nv=np.array([len(v) for v in V]), nf=np.array([len(f) for f in F]),
                    V=np.concatenate(V), F=np.concatenate(F), escala=ESCALA, grupo=np.array(grupos),
                    op=np.array(ops), simplificado=SIMPLE)
log('Piezas rehechas por vóxeles (autointersecadas):', revox)
json.dump({'escala': ESCALA, 'objetos': report, 'piezas': len(names), 'rehechas_voxel': revox,
           'segundos': round(time.time() - t0, 1)},
          open(os.path.splitext(OUT)[0] + '_informe.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
log('Piezas cerradas exportadas: %d (%.1f s) -> %s' % (len(names), time.time() - t0, OUT))
