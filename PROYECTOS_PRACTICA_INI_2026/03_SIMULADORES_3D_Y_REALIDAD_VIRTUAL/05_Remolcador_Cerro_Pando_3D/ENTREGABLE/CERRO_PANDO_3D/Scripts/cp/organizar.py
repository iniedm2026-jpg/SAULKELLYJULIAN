# -*- coding: utf-8 -*-
"""
organizar.py - Colecciones, raíz del asset, propiedades, referencias, presentación, validación,
LODs, colisión simplificada y exportación (GLB / FBX).
"""
import bpy, bmesh, os, math, json
from mathutils import Vector, Matrix
from . import params as P

COLECCIONES = ['00_REFERENCIAS', '01_CASCO', '02_DEFENSAS', '03_CUBIERTA', '04_SUPERESTRUCTURA', '05_PUENTE',
               '06_CHIMENEAS', '07_EQUIPOS_POPA', '08_EQUIPOS_PROA', '09_PROPULSION', '10_BARANDAS_DETALLES',
               '11_ROTULOS', '12_RIG', '90_PRESENTACION']

ASIGNACION = [
    ('Casco_', '01_CASCO'), ('Amurada', '01_CASCO'), ('Regala', '01_CASCO'), ('Skeg', '01_CASCO'),
    ('Quillas_', '01_CASCO'), ('Patin_', '01_CASCO'),
    ('Defensa_', '02_DEFENSAS'),
    ('Cubierta_', '03_CUBIERTA'), ('Bitas', '03_CUBIERTA'), ('Gateras_Panama', '03_CUBIERTA'),
    ('Caseta', '04_SUPERESTRUCTURA'), ('Guardacalor', '04_SUPERESTRUCTURA'), ('Pedestal', '04_SUPERESTRUCTURA'),
    ('Contraincendios', '04_SUPERESTRUCTURA'),
    ('Puente_', '05_PUENTE'), ('Mastil', '05_PUENTE'), ('Radar', '05_PUENTE'), ('Placas_Nombre', '05_PUENTE'),
    ('Chimenea_', '06_CHIMENEAS'),
    ('Chigre_', '07_EQUIPOS_POPA'), ('Gatera_Popa', '07_EQUIPOS_POPA'), ('Pines_', '07_EQUIPOS_POPA'),
    ('Cabestrante', '08_EQUIPOS_PROA'), ('Contenedor_Amarillo', '08_EQUIPOS_PROA'),
    ('Azimutal_', '09_PROPULSION'),
    ('Barandillas', '10_BARANDAS_DETALLES'),
    ('Rotulos', '11_ROTULOS'),
]

# objetos de detalle fino que se omiten en LOD2
DETALLE_FINO = ('Barandillas', 'Puente_Interior', 'Caseta_Detalles', 'Rotulos', 'Gateras_Panama',
                'Contraincendios', 'Quillas_Balance')


def crear_colecciones(nombre='CERRO_PANDO'):
    sc = bpy.context.scene
    top = bpy.data.collections.new(nombre)
    sc.collection.children.link(top)
    C = {}
    for n in COLECCIONES:
        c = bpy.data.collections.new(n)
        top.children.link(c)
        C[n] = c
    return top, C


def asignar(objs, C, staging):
    for ob in objs:
        dest = None
        for pref, cn in ASIGNACION:
            if ob.name.startswith(pref):
                dest = C[cn]
                break
        if dest is None:
            dest = C['04_SUPERESTRUCTURA']
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        dest.objects.link(ob)


def crear_raiz(C, objs):
    root = bpy.data.objects.new('CERRO_PANDO_ROOT', None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 3.0
    C['12_RIG'].objects.link(root)
    for k, v in P.OFICIAL.items():
        root['ACP_' + k] = v
    root['asset_sistema_ejes'] = 'Origen: centro de eslora sobre defensas en la flotación de calado máximo; ' \
                                 '+X proa, +Y babor, +Z arriba; 1 u = 1 m'
    for ob in objs:
        if ob.parent is None:
            ob.parent = root
            ob.matrix_parent_inverse = Matrix.Identity(4)
    return root


def referencias(C, refdir):
    """Planos y fotografías como Image Empties no renderizables."""
    col = C['00_REFERENCIAS']
    col.hide_render = True
    out = []

    def img_empty(name, path, loc, rot, size, scale=(1, 1, 1), alpha=0.6):
        if not os.path.exists(path):
            print('AVISO referencia ausente:', path)
            return None
        im = bpy.data.images.load(path, check_existing=True)
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = 'IMAGE'
        e.data = im
        e.empty_display_size = size
        e.location = loc
        e.rotation_euler = rot
        e.scale = scale
        e.color[3] = alpha
        e.use_empty_image_alpha = True
        e.empty_image_side = 'FRONT'
        e.hide_render = True
        col.objects.link(e)
        out.append(e)
        return e
    cal = P.CALIBRACION
    # plano del gemelo (isótropo): píxel (513, 428) = origen
    cj = cal['CJ']
    pth = os.path.join(refdir, 'Complementarias_gemelo_Cerro_Jefe', 'Plano_lateral_Cerro_Jefe_ACP.png')
    W, H = 1075, 679
    img_empty('REF_Plano_Gemelo_CerroJefe_isotropo', pth,
              ((W / 2 - cj['x_mid']) / cj['px_m'], 14.0, (cj['y_wl'] - H / 2) / cj['px_m']),
              (math.radians(90), 0, 0), W / cj['px_m'])
    # plano oficial del CERRO PANDO con calibración anisótropa declarada
    cp = cal['CP']
    pth = os.path.join(refdir, '01_Referencias', 'Oficial_ACP', 'Plano_lateral_oficial_ACP.png')
    W, H = 628, 338
    wm = W / cp['px_m_x']
    hm = H / cp['px_m_z']
    img_empty('REF_Plano_Oficial_CerroPando_calibrado', pth,
              ((W / 2 - cp['x_mid']) / cp['px_m_x'], 15.0, (cp['y_wl'] - H / 2) / cp['px_m_z']),
              (math.radians(90), 0, 0), wm, scale=(1, hm / (wm * H / W), 1))
    # fotografías (consulta), apartadas del modelo
    fotos = ['01_Tres_cuartos_desde_arriba_MarineTraffic.png', '02_Lateral_y_cubierta_VesselFinder.png',
             '03_Operacion_en_esclusas.png', '04_Perfil_lateral_en_navegacion.png']
    for i, f in enumerate(fotos):
        img_empty('REF_Foto_' + f[:2], os.path.join(refdir, '01_Referencias', 'Fotografias', f),
                  (-45 + i * 30, 40, 8), (math.radians(90), 0, 0), 26, alpha=1.0)
    img_empty('REF_Foto_Oficial_ACP', os.path.join(refdir, '01_Referencias', 'Oficial_ACP', 'Foto_oficial_ACP.jpeg'),
              (75, 40, 8), (math.radians(90), 0, 0), 26, alpha=1.0)
    return out


def animacion_demo(root):
    """Animación demostrativa (no representa velocidades operativas verificadas)."""
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, 240
    for ob in bpy.data.objects:
        if ob.name.endswith('_Pivote'):
            ob.rotation_euler = (0, 0, 0)
            ob.keyframe_insert('rotation_euler', index=2, frame=1)
            ob.rotation_euler = (0, 0, math.radians(360 if 'Babor' in ob.name else -360))
            ob.keyframe_insert('rotation_euler', index=2, frame=240)
        elif ob.name.endswith('_Helice'):
            ob.rotation_euler = (0, 0, 0)
            ob.keyframe_insert('rotation_euler', index=0, frame=1)
            ob.rotation_euler = (math.radians(360 * 8), 0, 0)
            ob.keyframe_insert('rotation_euler', index=0, frame=240)
        elif ob.name == 'Radar_Antena':
            ob.rotation_euler = (0, 0, 0)
            ob.keyframe_insert('rotation_euler', index=2, frame=1)
            ob.rotation_euler = (0, 0, math.radians(360 * 4))
            ob.keyframe_insert('rotation_euler', index=2, frame=240)
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if ad and ad.action:
            try:
                fcs = ad.action.fcurves
            except Exception:
                fcs = []
                for layer in getattr(ad.action, 'layers', []):
                    for strip in layer.strips:
                        for cb in strip.channelbags:
                            fcs.extend(cb.fcurves)
            for fc in fcs:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
    sc.frame_set(1)


# ---------------------------------------------------------------------------------------------
# Validación
# ---------------------------------------------------------------------------------------------
def world_coords(ob):
    me = ob.data
    mw = ob.matrix_world
    return [mw @ v.co for v in me.vertices]


def bbox(objs):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for ob in objs:
        if ob.type != 'MESH':
            continue
        for p in world_coords(ob):
            mn.x, mn.y, mn.z = min(mn.x, p.x), min(mn.y, p.y), min(mn.z, p.z)
            mx.x, mx.y, mx.z = max(mx.x, p.x), max(mx.y, p.y), max(mx.z, p.z)
    return mn, mx


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def integridad(objs):
    res = {}
    for ob in objs:
        if ob.type != 'MESH':
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        deg = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
        loose = sum(1 for v in bm.verts if not v.link_edges)
        nonman = sum(1 for e in bm.edges if not e.is_manifold)
        dup = 0
        seen = set()
        for f in bm.faces:
            key = tuple(sorted(v.index for v in f.verts))
            if key in seen:
                dup += 1
            seen.add(key)
        bm.free()
        res[ob.name] = {'tris': tris(ob), 'caras_degeneradas': deg, 'vertices_sueltos': loose,
                        'aristas_no_manifold': nonman, 'caras_duplicadas': dup,
                        'materiales': [m.name for m in ob.data.materials if m]}
    return res


# ---------------------------------------------------------------------------------------------
# LODs y colisión
# ---------------------------------------------------------------------------------------------
def _copy_obj(ob, coll, suffix):
    o2 = ob.copy()
    if ob.type == 'MESH':
        o2.data = ob.data.copy()
    o2.name = ob.name + suffix
    o2.animation_data_clear()
    coll.objects.link(o2)
    return o2


def _decimate(ob, ratio):
    if ratio >= 0.999 or tris(ob) < 200:
        return
    md = ob.modifiers.new('dec', 'DECIMATE')
    md.ratio = max(0.02, ratio)
    md.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.remove(md)
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


def crear_lod(asset_objs, root, nivel, objetivo, top):
    coll = bpy.data.collections.new(f'LOD{nivel}')
    top.children.link(coll)
    r2 = bpy.data.objects.new(f'CERRO_PANDO_ROOT_LOD{nivel}', None)
    coll.objects.link(r2)
    mapping = {root: r2}
    meshes = [o for o in asset_objs if o.type == 'MESH']
    if nivel >= 2:
        meshes = [o for o in meshes if not o.name.startswith(DETALLE_FINO)]
    if nivel >= 1:
        meshes = [o for o in meshes if o.name != 'Puente_Interior']
    total = sum(tris(o) for o in meshes)
    ratio = min(1.0, objetivo / max(total, 1))
    empties = [o for o in asset_objs if o.type == 'EMPTY' and o is not root]
    for e in empties:
        mapping[e] = _copy_obj(e, coll, f'_LOD{nivel}')
    for ob in meshes:
        o2 = _copy_obj(ob, coll, f'_LOD{nivel}')
        mapping[ob] = o2
        # piezas pequeñas se reducen menos que las grandes
        t = tris(o2)
        rr = ratio if t > 3000 else min(1.0, ratio * 2.0)
        _decimate(o2, rr)
    for src, dst in mapping.items():
        if src is root:
            continue
        if src.parent in mapping:
            mw = src.matrix_world.copy()
            dst.parent = mapping[src.parent]
            dst.matrix_world = mw
    bpy.context.view_layer.update()
    return coll, r2, sum(tris(o) for o in coll.objects if o.type == 'MESH')


def _convex(name, objs, coll, mat):
    pts = []
    for ob in objs:
        pts.extend(world_coords(ob))
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    unused = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=unused, context='VERTS')
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.hide_render = True
    ob.display_type = 'WIRE'
    return ob


def crear_colision(by_name, top, mat):
    coll = bpy.data.collections.new('COLISION')
    top.children.link(coll)
    r = bpy.data.objects.new('CERRO_PANDO_ROOT_COLISION', None)
    coll.objects.link(r)
    g = lambda pref: [o for n, o in by_name.items() if n.startswith(pref) and o.type == 'MESH']
    parts = [
        ('UCX_Cerro_Pando_00_Casco', g('Casco_') + g('Defensa_') + g('Amurada')),
        ('UCX_Cerro_Pando_01_Skeg', g('Skeg')),
        ('UCX_Cerro_Pando_02_Caseta', g('Caseta') + g('Guardacalor')),
        ('UCX_Cerro_Pando_03_Puente', g('Puente_Gobierno') + g('Pedestal')),
        ('UCX_Cerro_Pando_04_Chimenea_Br', g('Chimenea_Babor')),
        ('UCX_Cerro_Pando_05_Chimenea_Er', g('Chimenea_Estribor')),
        ('UCX_Cerro_Pando_06_Propulsor_Br', g('Azimutal_Babor_Unidad')),
        ('UCX_Cerro_Pando_07_Propulsor_Er', g('Azimutal_Estribor_Unidad')),
        ('UCX_Cerro_Pando_08_Patin', g('Patin_')),
        ('UCX_Cerro_Pando_09_Mastil', g('Mastil')),
    ]
    out = []
    for name, objs in parts:
        if objs:
            ob = _convex(name, objs, coll, mat)
            ob.parent = r
            out.append(ob)
    return coll, r, out


# ---------------------------------------------------------------------------------------------
# Exportación
# ---------------------------------------------------------------------------------------------
def _select_only(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        try:
            o.select_set(True)
        except Exception:
            pass
    if objs:
        bpy.context.view_layer.objects.active = objs[0]


def export_glb(path, objs, anim=False):
    _select_only(objs)
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
              export_yup=True, export_image_format='AUTO', export_cameras=False, export_lights=False)
    try:
        bpy.ops.export_scene.gltf(export_animations=anim, **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    return os.path.exists(path)


def export_fbx(path, objs):
    _select_only(objs)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'EMPTY', 'MESH'},
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                             axis_forward='-Z', axis_up='Y', path_mode='COPY', embed_textures=True,
                             use_mesh_modifiers=True, bake_anim=False, add_leaf_bones=False)
    return os.path.exists(path)
