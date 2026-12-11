# -*- coding: utf-8 -*-
"""import_cad.py - Reconstruccion del ensamblaje original en Blender (FASES 8, 9).

- mallas ORIGINALES de la cache de Inventor (02_cad_export/meshes)
- una malla Blender por geometria de pieza unica (instancias comparten datos: 'mesh reuse')
- normales originales de Inventor como normales personalizadas (sombreado identico al CAD)
- jerarquia Assembly -> Subassembly -> Component con Empties
- transformaciones mundiales exactas (conversion Y-arriba/cm -> Z-arriba/m en common.C)
"""
import collections
import os
import re

import bpy
import numpy as np
from mathutils import Matrix

import classify
import common
import materials as MAT

COLLECTIONS = ['FRAME', 'HANDRAIL', 'ARMS', 'LINKAGES', 'CYLINDER', 'FASTENERS', 'OTHER']


def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)


def ensure_collections(root_name='PASAMANOS'):
    scene = bpy.context.scene
    root = bpy.data.collections.new(root_name)
    scene.collection.children.link(root)
    out = {'ROOT': root}
    for n in COLLECTIONS + ['RIG']:
        c = bpy.data.collections.new(n)
        root.children.link(c)
        out[n] = c
    return out


def load_mesh_arrays(info):
    p = os.path.join(common.EXPORT, info['file'])
    nv = info['vertices']
    raw = np.fromfile(p, dtype=np.uint8)
    pos = np.frombuffer(raw[:nv * 12].tobytes(), dtype=np.float32).reshape(nv, 3)
    nor = np.frombuffer(raw[nv * 12:nv * 24].tobytes(), dtype=np.float32).reshape(nv, 3)
    idx = np.frombuffer(raw[nv * 24:].tobytes(), dtype=np.uint32)
    return pos, nor, idx


def build_part_mesh(name, draws, mesh_index, mat_lookup, cache, stats):
    """Une los cuerpos (dibujos OGS) de una pieza en una malla con slots de material."""
    verts, norms, tris, mat_idx = [], [], [], []
    slot_of = {}
    slots = []
    off = 0
    for d in draws:
        info = mesh_index[d['mesh']]
        if d['mesh'] not in cache:
            cache[d['mesh']] = load_mesh_arrays(info)
        pos, nor, idx = cache[d['mesh']]
        p = pos.astype(np.float64)
        n = nor.astype(np.float64)
        if d.get('local'):
            L = np.array(d['local'], dtype=np.float64)
            p = p @ L[:3, :3].T + L[:3, 3]
            n = n @ L[:3, :3].T
        verts.append(p * common.CM_TO_M)
        norms.append(n)
        t = idx.reshape(-1, 3).astype(np.int64) + off
        tris.append(t)
        mkey = d.get('material') or 'default'
        if mkey not in slot_of:
            slot_of[mkey] = len(slots)
            slots.append(mat_lookup(mkey))
        mat_idx.append(np.full(len(t), slot_of[mkey], dtype=np.int32))
        off += len(p)
    V = np.concatenate(verts)
    N = np.concatenate(norms)
    T = np.concatenate(tris)
    MI = np.concatenate(mat_idx)
    # eliminar triangulos degenerados (indices repetidos): no altera la geometria visible
    good = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    stats['degenerate_tris_removed'] += int((~good).sum())
    T, MI = T[good], MI[good]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(len(T) * 3)
    me.loops.foreach_set('vertex_index', T.astype(np.int32).ravel())
    me.polygons.add(len(T))
    me.polygons.foreach_set('loop_start', np.arange(0, len(T) * 3, 3, dtype=np.int32))
    me.polygons.foreach_set('material_index', MI)
    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), dtype=bool))
    ln = np.linalg.norm(N, axis=1, keepdims=True)
    ln[ln == 0] = 1.0
    if len(me.vertices) == len(N):
        me.normals_split_custom_set_from_vertices((N / ln).astype(np.float32).tolist())
    else:
        stats['normals_fallback'] += 1
    for m in slots:
        me.materials.append(m)
    stats['meshes'] += 1
    stats['triangles'] += len(T)
    return me


def safe_name(s, maxlen=55):
    s = re.sub(r'[^\w\-\.:/ ]+', '_', s or 'pieza')
    return s[:maxlen]


def import_assembly(log):
    tree = common.load_json(common.META, 'assembly_tree.json')
    mesh_list = common.load_json(common.EXPORT, 'meshes.json')
    mats_json = common.load_json(common.EXPORT, 'materials.json')
    mesh_index = {m['id']: m for m in mesh_list}
    colls = ensure_collections()

    mat_cache = {}

    def mat_lookup(mkey):
        if mkey in mat_cache:
            return mat_cache[mkey]
        props = mats_json.get(mkey, {})
        col = props.get('diffuse') or [0.6, 0.6, 0.6, 1.0]
        # agrupar por color (materiales compartidos)
        key = tuple(round(c, 3) for c in col[:3])
        name = 'MAT_%02x%02x%02x' % tuple(int(max(0, min(1, c)) * 255) for c in key)
        m = MAT.make_material(name, key, metal=bool(props.get('metal')), glossiness=props.get('glossiness'))
        mat_cache[mkey] = m
        return m

    stats = collections.Counter()
    geo_cache = {}
    arr_cache = {}
    counters = collections.Counter()
    records = []
    root_empty = bpy.data.objects.new('ASM_' + tree['assembly'], None)
    root_empty.empty_display_type = 'PLAIN_AXES'
    root_empty.empty_display_size = 0.5
    colls['ROOT'].objects.link(root_empty)
    root_empty['inventorName'] = tree['assembly']
    root_empty['inventorFile'] = tree['file']
    root_empty['nodeType'] = 'assembly'

    def world_of(node, parent_world):
        if node.get('transform'):
            return common.inv_matrix_to_blender(node['transform'])
        return parent_world.copy()

    def create(node, parent_obj, parent_world, top):
        top = top or node
        coll_name, typ = classify.classify(node, top)
        if node['type'] == 'assembly':
            typ = typ if node is top else 'subensamblaje'
        W = world_of(node, parent_world)
        base = classify.norm(node.get('partNumber') or node['name']).lower()
        slugname = re.sub(r'[^a-z0-9]+', '_', base).strip('_')[:40] or 'pieza'
        counters[slugname] += 1
        uid = '%s_%03d' % (slugname, counters[slugname])
        if node['type'] == 'assembly' or not node.get('draws'):
            obj = bpy.data.objects.new(('ASM_' if node['type'] == 'assembly' else 'OBJ_') + uid, None)
            obj.empty_display_type = 'PLAIN_AXES'
            obj.empty_display_size = 0.1
        else:
            sig = tuple((d['mesh'], d.get('material'), str(d.get('local'))) for d in node['draws'])
            me = geo_cache.get(sig)
            if me is None:
                me = build_part_mesh('ME_' + uid, node['draws'], mesh_index, mat_lookup, arr_cache, stats)
                geo_cache[sig] = me
            else:
                stats['instances_reused'] += 1
            obj = bpy.data.objects.new(uid, me)
        colls[coll_name if node['type'] == 'part' else 'ROOT'].objects.link(obj)
        obj.parent = parent_obj
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.matrix_basis = parent_world.inverted() @ W
        obj['inventorName'] = node['name']
        obj['inventorKey'] = node['key']
        obj['inventorFile'] = node.get('file') or ''
        obj['partNumber'] = node.get('partNumber') or ''
        obj['description'] = node.get('description') or ''
        obj['collection'] = coll_name
        obj['partType'] = typ
        obj['partTypeLabel'] = classify.TYPE_LABEL.get(typ, typ)
        obj['topAssembly'] = top['name']
        obj['nodeType'] = node['type']
        obj['internalId'] = uid
        records.append({'id': uid, 'object': obj.name, 'inventorName': node['name'], 'key': node['key'],
                        'file': node.get('file'), 'type': typ, 'collection': coll_name, 'nodeType': node['type'],
                        'parentKey': node.get('parent'), 'top': top['name'],
                        'description': node.get('description'), 'hasGeometry': bool(node.get('draws'))})
        for ch in node['children']:
            if ch.get('visibleInCache') or ch.get('draws'):
                create(ch, obj, W, top)
            else:
                stats['children_without_geometry'] += 1
        return obj

    for n in tree['components']:
        if n.get('visibleInCache') or n.get('draws'):
            create(n, root_empty, Matrix.Identity(4), None)
        else:
            stats['top_without_geometry'] += 1
    log('importacion: %s' % dict(stats))
    return {'root': root_empty, 'records': records, 'collections': colls, 'stats': dict(stats), 'tree': tree}
