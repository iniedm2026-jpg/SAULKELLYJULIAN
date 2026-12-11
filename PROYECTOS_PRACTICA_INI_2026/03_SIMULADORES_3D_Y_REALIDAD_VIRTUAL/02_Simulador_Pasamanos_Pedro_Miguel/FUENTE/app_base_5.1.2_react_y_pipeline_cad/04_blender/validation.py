# -*- coding: utf-8 -*-
"""
validation.py - FASES 14 y 15: barrido cinematico y comprobacion de interferencias (BVH).

Cinematica: para extension = 0.00, 0.05, ... 1.00 comprueba NaN, rotaciones imposibles,
saltos, singularidades y desconexiones (distancia entre los dos lados de cada articulacion).
Colisiones: mathutils.bvhtree triangulo-triangulo entre cuerpos moviles y estructura fija,
y entre cuerpos moviles distintos. Los contactos que ya existen en la posicion original del
modelo (pasadores en sus agujeros, arandelas, apoyos) se registran como 'intencionales'.
"""
import math

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import common
import rig


def world_aabb(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def aabb_overlap(a, b, margin=0.002):
    return all(a[0][i] - margin <= b[1][i] and b[0][i] - margin <= a[1][i] for i in range(3))


def bvh_world(o, depsgraph):
    me = o.data
    M = o.matrix_world
    verts = [M @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0)


class Checker(object):
    def __init__(self, log):
        self.log = log
        self.meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('inventorKey')]
        self.fixed = [o for o in self.meshes if o.get('kinBody', 'FIXED') == 'FIXED']
        self.moving = [o for o in self.meshes if o.get('kinBody', 'FIXED') != 'FIXED']
        dg = bpy.context.evaluated_depsgraph_get()
        self.fixed_bvh = {}
        self.fixed_box = {}
        for o in self.fixed:
            self.fixed_box[o.name] = world_aabb(o)
        self._dg = dg
        self.baseline = None

    def _fixed_tree(self, o):
        t = self.fixed_bvh.get(o.name)
        if t is None:
            t = bvh_world(o, self._dg)
            self.fixed_bvh[o.name] = t
        return t

    def contacts(self):
        """Pares (movil, otro) con triangulos que se intersectan en la pose actual."""
        bpy.context.view_layer.update()
        out = {}
        mov_tree = {}
        mov_box = {}
        for o in self.moving:
            mov_box[o.name] = world_aabb(o)
        for o in self.moving:
            bo = mov_box[o.name]
            cands = [f for f in self.fixed if aabb_overlap(bo, self.fixed_box[f.name])]
            cands += [m for m in self.moving if m.name > o.name and m.get('kinBody') != o.get('kinBody')
                      and aabb_overlap(bo, mov_box[m.name])]
            if not cands:
                continue
            t = mov_tree.get(o.name) or bvh_world(o, self._dg)
            mov_tree[o.name] = t
            for f in cands:
                if f in self.fixed:
                    tf = self._fixed_tree(f)
                else:
                    tf = mov_tree.get(f.name) or bvh_world(f, self._dg)
                    mov_tree[f.name] = tf
                pairs = t.overlap(tf)
                if pairs:
                    out[(o.name, f.name)] = len(pairs)
        return out

    def set_baseline(self):
        self.baseline = self.contacts()
        return self.baseline

    def new_contacts(self, cur, min_pairs=3):
        base = self.baseline or {}
        return {k: v for k, v in cur.items() if k not in base and v >= min_pairs}


def penetration_depth(mov, fixed_obj, fixed_tree, max_samples=4000):
    """Profundidad maxima (m) de vertices de 'mov' dentro de 'fixed_obj' (normal saliente de la
    superficie mas cercana). Aproximada; suficiente para distinguir roce de choque."""
    M = mov.matrix_world
    lo, hi = world_aabb(fixed_obj)
    verts = mov.data.vertices
    step = max(1, len(verts) // max_samples)
    best = 0.0
    for i in range(0, len(verts), step):
        p = M @ verts[i].co
        if not all(lo[j] - 0.01 <= p[j] <= hi[j] + 0.01 for j in range(3)):
            continue
        loc, nor, idx, dist = fixed_tree.find_nearest(p)
        if loc is None:
            continue
        if (p - loc).dot(nor) < 0 and dist > best:
            best = dist
    return best


def describe(name):
    o = bpy.data.objects.get(name)
    if o is None:
        return {'object': name}
    return {'object': name, 'inventorName': o.get('inventorName'), 'type': o.get('partTypeLabel'),
            'collection': o.get('collection'), 'kinBody': o.get('kinBody')}


def is_fastener(name):
    o = bpy.data.objects.get(name)
    return bool(o and o.get('collection') == 'FASTENERS')


def find_contact_limits(mech, kin, ctrl, checker, e_start, step=0.01, log=print, depth_tol=0.003):
    """Recorre desde e_start hacia 0 y hacia 1; devuelve el primer contacto rigido nuevo contra la estructura.

    v2 (NuevoPrompt, limites mecanicos): penetracion medida en AMBOS sentidos (vertices del movil dentro del
    fijo y del fijo dentro del movil), tolerancia 3 mm (antes 1 cm) y basta 1 par de triangulos. Se incluyen
    pasadores y tornilleria moviles (un pasador de un tramo que golpea un tornillo fijo es un tope real)."""
    res = {}
    for direction, key in ((-1, 'lower'), (1, 'upper')):
        mech._last = None
        rig.pose(mech, kin, ctrl, e_start)
        e = e_start
        found = None
        while True:
            e2 = round(e + direction * step, 6)
            if e2 < 0 or e2 > 1:
                break
            st = rig.pose(mech, kin, ctrl, e2)
            if st is None:
                found = {'type': 'singularity', 'extension': e2}
                break
            cur = checker.contacts()
            new = checker.new_contacts(cur, min_pairs=1)
            crit = {}
            for k, v in new.items():
                fo = bpy.data.objects.get(k[1])
                if fo is None or fo.get('kinBody', 'FIXED') != 'FIXED':
                    continue  # solo choques contra la estructura fija definen topes
                mo = bpy.data.objects[k[0]]
                depth = max(penetration_depth(mo, fo, checker._fixed_tree(fo)),
                            penetration_depth(fo, mo, bvh_world(mo, checker._dg)))
                if depth > depth_tol:
                    crit[k] = (v, depth)
            if crit:
                found = {'type': 'contact', 'extension': e2,
                         'pairs': [{'a': describe(a), 'b': describe(b), 'triangle_pairs': n[0],
                                    'penetration_cm': round(n[1] * 100, 2)}
                                   for (a, b), n in sorted(crit.items(), key=lambda x: -x[1][1])[:12]]}
                break
            e = e2
        res[key] = found
        log('tope %s: %s' % (key, 'ninguno (fin de carrera)' if found is None else
                            '%s en e=%.3f %s' % (found['type'], found.get('extension', -1),
                                                 [(p['a'].get('inventorName'), p['b'].get('inventorName'))
                                                  for p in found.get('pairs', [])][:4])))
    return res


def kinematic_sweep(mech, kin, ctrl, e_map, n=21, log=print):
    """Barrido FASE 14 sobre el parametro maestro (0..1 -> extension del cilindro via e_map)."""
    rows = []
    prev = None
    joints = joint_probes()
    for i in range(n):
        em = i / (n - 1)
        ec = e_map(em)
        mech._last = None
        st = rig.pose(mech, kin, ctrl, ec)
        bpy.context.view_layer.update()
        row = {'extension': round(em, 3), 'cylinder_extension': round(ec, 4)}
        if st is None:
            row.update({'valid': False, 'issue': 'singularidad / sin solucion'})
            rows.append(row)
            continue
        vals = [st['d1'], st['d2'], st['cyl_angle'], st['link_angle'], st['L']]
        row['nan'] = any(math.isnan(v) or math.isinf(v) for v in vals)
        row['L_cm'] = round(st['L'], 3)
        row['arm1_delta_deg'] = round(math.degrees(st['d1']), 3)
        row['arm2_delta_deg'] = round(math.degrees(st['d2']), 3)
        row['cylinder_angle_deg'] = round(math.degrees(st['cyl_angle']), 3)
        row['rod_slide_cm'] = round(st['rod_slide'], 3)
        row['impossible_rotation'] = abs(st['d1']) > math.radians(120) or abs(st['d2']) > math.radians(120)
        if prev:
            row['jump_arm1_deg'] = round(abs(row['arm1_delta_deg'] - prev['arm1_delta_deg']), 3)
            row['jump_arm2_deg'] = round(abs(row['arm2_delta_deg'] - prev['arm2_delta_deg']), 3)
            row['jump'] = row['jump_arm1_deg'] > 15 or row['jump_arm2_deg'] > 15
        gaps = {}
        for name, (oa, pa, ob, pb) in joints.items():
            a = oa.matrix_world @ pa
            b = ob.matrix_world @ pb
            gaps[name] = round((a - b).length * 100.0, 3)  # cm
        row['joint_gap_cm'] = gaps
        row['max_joint_gap_cm'] = max(gaps.values()) if gaps else 0.0
        row['disconnected'] = row['max_joint_gap_cm'] > 1.5
        row['valid'] = not (row['nan'] or row['impossible_rotation'] or row.get('jump') or row['disconnected'])
        rows.append(row)
        prev = row
    bad = [r for r in rows if not r.get('valid')]
    log('barrido: %d posiciones, invalidas: %d, holgura maxima en articulaciones: %.3f cm' % (
        len(rows), len(bad), max(r.get('max_joint_gap_cm', 0) for r in rows)))
    return rows


_JOINTS = None


def joint_probes():
    """Pares de puntos que deben coincidir en cada articulacion (uno en cada cuerpo)."""
    global _JOINTS
    if _JOINTS is not None:
        return _JOINTS
    K = common.load_json(common.META, 'kinematics.json')
    s = K['solver']
    kin = {o['kinBody']: o for o in bpy.data.objects if o.name.startswith('KIN_')}
    fixed_ref = [o for o in bpy.data.objects if o.name.startswith('ASM_') and o.parent is None][0]

    def probe(point_uv, body_a, body_b, x_inv=0.0):
        p = rig.uv_to_blender(point_uv, x_inv)
        oa = kin.get(body_a, fixed_ref) if body_a != 'FIXED' else fixed_ref
        ob = kin.get(body_b, fixed_ref) if body_b != 'FIXED' else fixed_ref
        return (oa, oa.matrix_world.inverted() @ p, ob, ob.matrix_world.inverted() @ p)
    J = {
        'A cilindro-apoyo': probe(s['A'], 'CYL_BODY', 'FIXED'),
        'B vastago-biela': probe(s['B0'], 'CYL_ROD', 'SHAFT1'),
        'P1 eslabon-biela1': probe(s['P1_0'], 'LINK', 'SHAFT1'),
        'P2 eslabon-biela2': probe(s['P2_0'], 'LINK', 'SHAFT2'),
        'O1 eje1-estructura': probe(s['O1'], 'SHAFT1', 'FIXED'),
        'O2 eje2-estructura': probe(s['O2'], 'SHAFT2', 'FIXED'),
    }
    for nm, sg in s['segments'].items():
        J['cabeza brazo principal %s' % nm] = probe(sg['pin0'], nm, 'SHAFT1' if sg['arm'] == 'O1' else 'SHAFT2')
    for a in s['aux_arms']:
        J['cabeza brazo auxiliar %s/%s' % (a['id'], a['segment'])] = probe(a['pin0'], a['segment'], a['id'])
    for c in s['counterweights']:
        J['contrapeso %s' % c['id']] = probe(c['pin0'], c['id'], 'SHAFT1' if c['arm'] == 'O1' else
                                             ('SHAFT2' if c['arm'] == 'O2' else c['arm']))
    _JOINTS = J
    return J
