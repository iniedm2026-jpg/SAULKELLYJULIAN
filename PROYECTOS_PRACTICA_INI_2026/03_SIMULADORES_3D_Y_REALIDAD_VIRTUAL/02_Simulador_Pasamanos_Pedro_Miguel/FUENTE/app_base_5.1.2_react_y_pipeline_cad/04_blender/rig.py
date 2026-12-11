# -*- coding: utf-8 -*-
"""
rig.py - Rigging mecanico rigido (FASES 10, 11, 12).

- Un Empty 'KIN_<cuerpo>' por cuerpo rigido, con origen EXACTO en su eje de giro medido
  (pivote real, no el centro geometrico). Las piezas originales cuelgan de el sin deformarse.
- La jerarquia de Inventor se conserva por debajo: KIN_* -> ASM_subensamblaje -> piezas -> tornilleria.
- Giros: todos alrededor del eje X (en Inventor y Blender coinciden: common.C es un giro en X).
  Angulo plano 'a' (u=Z_inv hacia v=Y_inv)  ->  rotation_euler.x = -a.
- Traslaciones planas (tu, tv) cm -> Blender (0, -tu, tv) * 0.01 m.
- El vastago es hijo de la camisa (gira con ella y desliza sobre su eje local).
- 'MECHANISM' guarda la propiedad maestra ["extension"] (0 = retraido, 1 = extendido).
"""
import math

import bpy
from mathutils import Matrix, Vector

import common
import kinematics as KIN


def uv_to_blender(p_uv, x_inv=0.0):
    """Punto del plano (u=Z_inv, v=Y_inv, cm) -> Blender (m)."""
    return common.inv_point_to_blender((x_inv, p_uv[1], p_uv[0]))


def t_to_blender(t):
    return Vector((0.0, -t[0] * common.CM_TO_M, t[1] * common.CM_TO_M))


def build_rig(K, log):
    solver = K['solver']
    mech = KIN.Mechanism(solver)
    objs_by_key = {}
    for o in bpy.data.objects:
        k = o.get('inventorKey')
        if k:
            objs_by_key[k] = o
    rig_coll = bpy.data.collections.get('RIG')
    root = [o for o in bpy.data.objects if o.name.startswith('ASM_') and o.parent is None][0]
    ctrl = bpy.data.objects.new('MECHANISM', None)
    ctrl.empty_display_type = 'ARROWS'
    ctrl.empty_display_size = 0.3
    rig_coll.objects.link(ctrl)
    ctrl.parent = root
    ctrl['extension'] = float(K['sim']['e_model'])
    ctrl.id_properties_ui('extension').update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0,
                                              description='0 = retraido (pasamanos abajo), 1 = extendido (arriba)')
    ctrl['cylinder_length_cm'] = float(solver['L0'])
    ctrl['stroke_cm'] = float(K['cylinder']['stroke_cm'])

    pivots = {
        'SHAFT1': solver['O1'], 'SHAFT2': solver['O2'], 'LINK': solver['P1_0'],
        'CYL_BODY': solver['A'], 'CYL_ROD': solver['A'],
    }
    for a in solver['aux_arms']:
        pivots[a['id']] = a['pivot']
    for c in solver['counterweights']:
        pivots[c['id']] = c['pin0']
    kin = {}
    for body in K['bodies']:
        if body == 'FIXED':
            continue
        if body.startswith('SEG_'):
            pv = (0.0, 0.0)
            # origen del tramo: pin del brazo principal (punto que traslada)
            pv = solver['segments'][body]['pin0']
        else:
            pv = pivots.get(body, (0.0, 0.0))
        e = bpy.data.objects.new('KIN_' + body, None)
        e.empty_display_type = 'SINGLE_ARROW' if body != 'CYL_ROD' else 'PLAIN_AXES'
        e.empty_display_size = 0.15
        rig_coll.objects.link(e)
        loc = uv_to_blender(pv)
        e['pivot_uv_cm'] = list(pv)
        e['kinBody'] = body
        kin[body] = (e, loc)
    # jerarquia: vastago bajo la camisa
    for body, (e, loc) in kin.items():
        if body == 'CYL_ROD' and 'CYL_BODY' in kin:
            e.parent = kin['CYL_BODY'][0]
            e.matrix_parent_inverse = Matrix.Identity(4)
            e.matrix_basis = Matrix.Translation(loc - kin['CYL_BODY'][1])
        else:
            e.parent = root
            e.matrix_parent_inverse = Matrix.Identity(4)
            e.matrix_basis = root.matrix_world.inverted() @ Matrix.Translation(loc)
        e['rest_matrix'] = [list(r) for r in e.matrix_basis]
    bpy.context.view_layer.update()
    # reasignar piezas (conservando su transformacion mundial y su jerarquia interna)
    moved = 0
    for body, lst in K['bodies'].items():
        if body == 'FIXED':
            continue
        kobj = kin[body][0]
        for m in lst:
            o = objs_by_key.get(m['key'])
            if o is None:
                continue
            W = o.matrix_world.copy()
            o.parent = kobj
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_basis = kobj.matrix_world.inverted() @ W
            o['kinBody'] = body
            for ch in o.children_recursive:
                ch['kinBody'] = body
            moved += 1
    for o in bpy.data.objects:
        if o.get('inventorKey') and 'kinBody' not in o:
            o['kinBody'] = 'FIXED'
    log('rig: %d cuerpos cinematicos, %d ocurrencias reasignadas' % (len(kin), moved))
    return mech, kin, ctrl


FLEX_REF_CM = 10.0


def add_telescope_flex(K, log):
    """OBSOLETA en v2 (NuevoPrompt FASE 4): deformaba la geometria del telescopio. Se conserva solo como
    referencia historica; build_mechanism ya no la usa (el telescopio es rigido y la cinematica respeta su guia)."""
    return _add_telescope_flex_v1(K, log)


def _add_telescope_flex_v1(K, log):
    """Telescopio UHMW-PE (polimero flexible): fijo al tramo B por 2 pasadores y guiado dentro del
    tramo A por su ranura. La diferencia de altura entre tramos (manivelas de radios distintos en el
    modelo) se representa como flexion de la barra plastica mediante una shape key 'flex_UHMW'
    (desplazamiento vertical de 10 cm con transicion suave en el tramo expuesto). Piezas metalicas: rigidas."""
    out = []
    for t in K['solver'].get('telescopes', []):
        obj = [o for o in bpy.data.objects if o.get('inventorKey') == t['key'] and o.type == 'MESH']
        if not obj:
            continue
        o = obj[0]
        me = o.data
        if me.users > 1:
            o.data = me = me.copy()
        z_a_end = max(t['sliding_pins_z']) + 13.0     # final del tubo del tramo A (acople) aprox.
        holes = t['holes_z']
        z_b_start = min(h[0] for h in holes) - 5.0      # inicio de la zona sujeta por los pasadores de B
        if not o.data.shape_keys:
            o.shape_key_add(name='Basis', from_mix=False)
        sk = o.shape_key_add(name='flex_UHMW', from_mix=False)
        sk.slider_min = -5.0
        sk.slider_max = 5.0
        Mw = o.matrix_world
        Minv = Mw.inverted().to_3x3()
        off_local = Minv @ Vector((0.0, 0.0, FLEX_REF_CM * common.CM_TO_M))
        for i, v in enumerate(me.vertices):
            wz = -(Mw @ v.co).y * 100.0        # Z de Inventor (cm)
            if wz <= z_a_end:
                w = 1.0
            elif wz >= z_b_start:
                w = 0.0
            else:
                x = (wz - z_a_end) / (z_b_start - z_a_end)
                w = 1.0 - (3 * x * x - 2 * x * x * x)
            sk.data[i].co = v.co + off_local * w
        o['flexShapeKey'] = 'flex_UHMW'
        o['flexReferenceCm'] = FLEX_REF_CM
        o['flexSlidingSegment'] = t['sliding_segment']
        o['flexFixedSegment'] = t['fixed_segment']
        out.append((o, t))
        log('telescopio %s: shape key flex_UHMW (transicion Z %.1f..%.1f cm)' % (o.name, z_a_end, z_b_start))
    return out


def apply_flex(flex, st):
    for o, t in flex:
        va = st['seg'][t['sliding_segment']][1]
        vb = st['seg'][t['fixed_segment']][1]
        o.data.shape_keys.key_blocks['flex_UHMW'].value = (va - vb) / FLEX_REF_CM


def axis_dir_blender(K):
    s = K['solver']
    A, B = s['A'], s['B0']
    d = Vector(uv_to_blender(B)) - Vector(uv_to_blender(A))
    return d.normalized()


def apply_state(mech, kin, st, K=None):
    """Aplica un estado del solver a los empties KIN_*."""
    for body, (e, loc) in kin.items():
        rest = Matrix([list(r) for r in e['rest_matrix']])
        ang, c, t = mech.body_motion(st, body)
        if body == 'CYL_ROD':
            # local respecto a la camisa: solo deslizamiento axial (en el marco de reposo de la camisa)
            d = Vector(uv_to_blender(mech.B0)) - Vector(uv_to_blender(mech.A))
            d.normalize()
            e.matrix_basis = Matrix.Translation(d * (st['rod_slide'] * common.CM_TO_M)) @ rest
            continue
        R = Matrix.Rotation(-ang, 4, 'X')
        e.matrix_basis = Matrix.Translation(rest.translation + t_to_blender(t)) @ R @ \
            Matrix.Translation(-rest.translation) @ rest


def pose(mech, kin, ctrl, e_value, flex=None, e_master=None):
    """Posa el mecanismo para una extension del CILINDRO e_value (0..1 de la carrera de catalogo)."""
    st = mech.solve(e_value)
    if st is None:
        return None
    apply_state(mech, kin, st)
    if flex:
        apply_flex(flex, st)
    ctrl['cylinder_extension'] = float(e_value)
    if e_master is not None:
        ctrl['extension'] = float(e_master)
    ctrl['cylinder_length_cm'] = float(st['L'])
    return st
