# -*- coding: utf-8 -*-
"""
build_mechanism.py - SCRIPT MAESTRO DE BLENDER (FASES 8 a 18 y 36).

Uso:  blender --background --factory-startup --python build_mechanism.py

1. limpia la escena e importa el ensamblaje ORIGINAL (import_cad)      -> PASAMANOS_MASTER.blend
2. rig mecanico rigido con pivotes reales (rig)
3. topes por contacto con BVH (validation) + mapeo del parametro maestro
4. barrido cinematico (07_tests/kinematics_report.json) y colisiones (07_tests/collisions.json)
5. animacion 0-10 s a 30 fps controlada por mechanism["extension"] (horneada para glTF)
6. camara, luces, suelo y fondo (scene_setup)                          -> PASAMANOS_SIMULATOR.blend
7. exportacion 05_glb/pasamanos_simulator.glb (geometria, jerarquia, materiales, animacion, nombres, extras)
"""
import json
import math
import os
import sys
import time
import traceback

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import import_cad  # noqa: E402
import rig  # noqa: E402
import scene_setup  # noqa: E402
import validation as V  # noqa: E402

FPS = 30
T_EXT, T_HOLD, T_END = 4.0, 6.0, 10.0
log = common.Logger('blender.log')


def checkpoint(cond, msg):
    if not cond:
        log('CHECKPOINT FALLIDO: ' + msg)
        log.flush()
        raise RuntimeError(msg)
    log('checkpoint OK: ' + msg)


def _part_top_z(suffix):
    """Cota superior (m, Z de Blender) de la pieza cuyo nombre de Inventor termina en 'suffix' (con sus mallas)."""
    roots = [o for o in bpy.data.objects if (o.get('inventorName') or '').endswith(suffix)]
    if not roots:
        return None
    top = None
    for r in roots[:1]:
        for o in [r] + list(r.children_recursive):
            if o.type != 'MESH':
                continue
            z = V.world_aabb(o)[1].z
            top = z if top is None else max(top, z)
    return top


def find_flush_retraction(mech, kin, ctrl, e_contact, log):
    """Extension del cilindro en la que la parte superior del barandal queda al nivel de la rejilla (a ras de piso)."""
    rail_sfx, grid_sfx = 'TUBO INOX 4X2X20 BP1:1', 'GRID BP:1'

    def height(e):
        mech._last = None
        if rig.pose(mech, kin, ctrl, e) is None:
            return None
        bpy.context.view_layer.update()
        rt, gt = _part_top_z(rail_sfx), _part_top_z(grid_sfx)
        return None if rt is None or gt is None else rt - gt

    h_hi = height(e_contact)
    h_lo = height(0.0)
    if h_hi is None or h_lo is None or h_hi <= 0 or h_lo > 0:
        log('ras de piso: no alcanzable dentro de la carrera (h=%s..%s m)' % (h_lo, h_hi))
        return None
    lo, hi = 0.0, e_contact
    for _ in range(40):
        mid = (lo + hi) / 2
        if height(mid) > 0:
            hi = mid
        else:
            lo = mid
    e = math.ceil(hi * 1e5) / 1e5  # nunca por debajo de la rejilla
    h = height(e)
    log('ras de piso: cilindro %.5f (L %.2f cm), barandal %.4f m sobre la rejilla (tope por contacto en %.4f, %.3f m)'
        % (e, mech.length(e), h, e_contact, h_hi))
    return {'type': 'ras_de_piso', 'extension': e, 'rail_top_above_grid_m': round(h, 5),
            'rail_top_above_grid_at_contact_stop_m': round(h_hi, 4), 'rail': rail_sfx, 'grid': grid_sfx}


def collect_interferences(mech, kin, ctrl, chk, e_from, e_to, log, n=12):
    """Contactos nuevos (respecto a la pose del modelo) entre e_from (ras de piso) y e_to (primer contacto rigido)."""
    pairs = {}
    for i in range(n + 1):
        e = e_from + (e_to - e_from) * i / n
        mech._last = None
        rig.pose(mech, kin, ctrl, e)
        new = chk.new_contacts(chk.contacts(), min_pairs=1)
        for (a, b), cnt in new.items():
            oa, ob = bpy.data.objects.get(a), bpy.data.objects.get(b)
            depth = None
            if ob is not None and ob.get('kinBody', 'FIXED') == 'FIXED':
                depth = max(V.penetration_depth(oa, ob, chk._fixed_tree(ob)),
                            V.penetration_depth(ob, oa, V.bvh_world(oa, chk._dg)))
            g = pairs.setdefault((a, b), {'a': V.describe(a), 'b': V.describe(b), 'max_penetration_cm': 0.0,
                                          'triangle_pairs': 0, 'from_extension': e})
            if depth is not None:
                g['max_penetration_cm'] = round(max(g['max_penetration_cm'], depth * 100), 2)
            g['triangle_pairs'] = max(g['triangle_pairs'], cnt)
            g['from_extension'] = max(g['from_extension'], round(e, 5))
    out = sorted(pairs.values(), key=lambda g: -g['max_penetration_cm'])
    for g in out[:20]:
        log('  interferencia ras de piso: %s / %s  %.2f cm (desde cilindro %.4f)' % (
            g['a'].get('inventorName'), g['b'].get('inventorName'), g['max_penetration_cm'], g['from_extension']))
    log('ras de piso: %d pares en contacto nuevo entre %.4f y %.4f' % (len(out), e_from, e_to))
    return out


def main():
    t0 = time.time()
    # ------------------------------------------------------------------ 1. importacion
    import_cad.clean_scene()
    res = import_cad.import_assembly(log)
    checkpoint(len([o for o in bpy.data.objects if o.type == 'MESH']) > 500, 'piezas importadas (%d objetos malla)' % len(
        [o for o in bpy.data.objects if o.type == 'MESH']))
    common.save_json(res['records'], common.META, 'blender_objects.json')
    master = os.path.join(common.BLEND, 'PASAMANOS_MASTER.blend')
    bpy.ops.wm.save_as_mainfile(filepath=master)
    checkpoint(os.path.getsize(master) > 0, 'PASAMANOS_MASTER.blend guardado')

    # ------------------------------------------------------------------ 2. rig
    K = common.load_json(common.META, 'kinematics.json')
    K['sim'] = {'e_model': K['solver']['e0']}
    mech, kin, ctrl = rig.build_rig(K, log)
    # v2: telescopio rigido (sin shape key). La guia pasador-ranura gobierna la sincronia del eje 2.
    K['solver']['sync'] = 'telescope'
    mech.sync = 'telescope'
    flex = []
    bpy.context.view_layer.update()

    # ------------------------------------------------------------------ 3. topes por contacto
    chk = V.Checker(log)
    mech._last = None
    rig.pose(mech, kin, ctrl, K['solver']['e0'], flex)
    base = chk.set_baseline()
    log('contactos intencionales en la posicion del modelo: %d pares' % len(base))
    # topes mecanicos: primer contacto rigido (>= 3 mm) contra la estructura, buscado en pasos de 0,2 % de la
    # carrera; el recorrido util termina un paso antes del contacto
    STEP = 0.002
    lim = V.find_contact_limits(mech, kin, ctrl, chk, K['solver']['e0'], step=STEP, log=log, depth_tol=0.003)
    e_lo = 0.0 if not lim['lower'] else round(lim['lower']['extension'] + STEP, 4)
    e_hi = 1.0 if not lim['upper'] else round(lim['upper']['extension'] - STEP, 4)
    # FINAL2: el barandal retraido debe quedar A RAS DE PISO (parte superior del tubo al nivel de la rejilla).
    # El tope inferior pasa a ser esa pose; los contactos que aparecen por debajo del primer contacto rigido se
    # registran como interferencias de diseno (no se ocultan ni se modifica la geometria).
    flush = find_flush_retraction(mech, kin, ctrl, e_lo, log)
    if flush:
        flush['contact_stop_extension'] = e_lo
        flush['interferences'] = collect_interferences(mech, kin, ctrl, chk, flush['extension'], e_lo, log)
        lim['ras_de_piso'] = flush
        e_lo = flush['extension']
    span = e_hi - e_lo
    e_model_master = (K['solver']['e0'] - e_lo) / span
    K['limits_bvh'] = lim
    K['sim'] = {
        'master_parameter': 'mechanism["extension"] (0 = retraido / pasamanos abajo, 1 = extendido / arriba)',
        'cylinder_extension_min': e_lo, 'cylinder_extension_max': e_hi,
        'cylinder_length_min_cm': mech.length(e_lo), 'cylinder_length_max_cm': mech.length(e_hi),
        'stroke_used_cm': mech.length(e_hi) - mech.length(e_lo),
        'e_model': e_model_master,
        'note': 'Topes mecanicos: primer contacto rigido con la estructura (BVH en ambos sentidos, penetracion '
                '>= 3 mm, pasadores incluidos), buscado en pasos de 0,2 % de la carrera. Fuera de este rango el '
                'cilindro aun tendria carrera de catalogo.',
    }
    if lim.get('ras_de_piso'):
        K['sim']['lower_stop'] = 'ras_de_piso'
        K['sim']['note'] = ('Tope inferior (FINAL2): barandal retraido A RAS DE PISO, parte superior del tubo al nivel '
                            'de la rejilla (cilindro %.4f). El primer contacto rigido con la estructura aparece antes '
                            '(cilindro %.4f); las interferencias de ese tramo se listan en limits_bvh.ras_de_piso. '
                            'Tope superior: primer contacto rigido (BVH, penetracion >= 3 mm).' % (
                                e_lo, lim['ras_de_piso']['contact_stop_extension']))
    with open(os.path.join(common.META, 'kinematics.json'), 'w', encoding='utf-8') as fh:
        json.dump(K, fh, indent=1, ensure_ascii=False)
    ctrl['extension'] = float(e_model_master)
    ctrl['cylinder_extension_min'] = e_lo
    ctrl['cylinder_extension_max'] = e_hi
    log('rango util: cilindro %.3f..%.3f (L %.2f..%.2f cm); modelo original en extension=%.3f' % (
        e_lo, e_hi, mech.length(e_lo), mech.length(e_hi), e_model_master))

    def e_map(em):
        return e_lo + max(0.0, min(1.0, em)) * span

    # ------------------------------------------------------------------ 4. validacion
    mech._last = None
    rig.pose(mech, kin, ctrl, K['solver']['e0'], flex)   # sondas de articulacion en la pose del modelo
    bpy.context.view_layer.update()
    V.joint_probes()
    rows = V.kinematic_sweep(mech, kin, ctrl, e_map, n=21, log=log)
    # union telescopica: desfase perpendicular a la ranura (debe ser 0) y holgura residual del eslabon
    for r in rows:
        mech._last = None
        st = mech.solve(r['cylinder_extension'])
        if st:
            r['telescope_dy_cm'] = {k: round(v, 4) for k, v in st['telescope_dy_cm'].items()}
            r['telescope_slide_cm'] = {k: round(v, 3) for k, v in st['telescope_dz_cm'].items()}
            r['link_residual_cm'] = round(st['link_residual_cm'], 3)
            r['aux_arm_pin_residual_cm'] = round(max(abs(a['residual_cm']) for a in st['aux']), 3)
    report = {
        'status': 'PROPUESTA - resultado automatico; requiere revision del rol competente',
        'assembly': 'PasamanoMoves Assem BP V5',
        'method': K['method'],
        'master_parameter': K['sim'],
        'cylinder': K['cylinder'],
        'limits': lim,
        'checks': ['NaN', 'rotaciones imposibles (>120 grados)', 'saltos (>15 grados entre pasos de 0.05)',
                   'singularidades (sin interseccion de circunferencias)',
                   'desconexiones (distancia entre ambos lados de cada articulacion > 1.5 cm)'],
        'sweep': rows,
        'all_valid': all(r.get('valid') for r in rows),
        'notes': [
            'Manivelas del cuadrilatero con radios distintos en el modelo (%.2f cm y %.2f cm, relacion %.2f): con el '
            'eslabon rigido el eje 2 giraria menos que el eje 1 y los tramos del barandal se desfasarian hasta 10 cm, '
            'lo que la guia del telescopio no permite. v2: la guia pasador-ranura gobierna el eje 2 (telescope_dy_cm = 0, '
            'telescopio rigido) y el desajuste queda como holgura del eslabon/tensor (link_residual_cm, repartida entre '
            'sus dos pasadores). HALLAZGO DE DISENO: validar con el responsable (manivelas iguales o ajuste del tensor).' % (K['solver'].get('r_P1', 0) or math.dist(K['solver']['P1_0'], K['solver']['O1']),
                                                              math.dist(K['solver']['P2_0'], K['solver']['O2']),
                                                              math.dist(K['solver']['P1_0'], K['solver']['O1']) / math.dist(K['solver']['P2_0'], K['solver']['O2'])),
            'Residuo en los pines de los brazos auxiliares por paralelogramos no exactos en el modelo (aux_arm_pin_residual_cm).',
        ],
    }
    common.save_json(report, common.TESTS, 'kinematics_report.json')
    checkpoint(os.path.exists(os.path.join(common.TESTS, 'kinematics_report.json')), 'kinematics_report.json')

    # colisiones en posiciones representativas
    col_rows = []
    for em in (0.0, 0.25, 0.5, 0.75, 1.0):
        mech._last = None
        rig.pose(mech, kin, ctrl, e_map(em), flex, em)
        cur = chk.contacts()
        new = chk.new_contacts(cur, min_pairs=1)
        items = []
        for (a, b), n in sorted(new.items(), key=lambda x: -x[1]):
            oa, ob = bpy.data.objects.get(a), bpy.data.objects.get(b)
            fast = V.is_fastener(a) or V.is_fastener(b)
            depth = None
            if ob is not None and ob.get('kinBody', 'FIXED') == 'FIXED':
                depth = round(V.penetration_depth(oa, ob, chk._fixed_tree(ob)) * 100, 2)
            tele = bool(oa and ob and ('TELESCOPIO' in (oa.get('inventorName', '') + ob.get('inventorName', ''))))
            sev = 'info'
            if tele:
                sev = 'deslizante_telescopio'
            elif fast:
                sev = 'tornilleria (no critico)'
            elif depth is not None and depth > 1.0:
                sev = 'interferencia'
            elif depth is not None:
                sev = 'roce (<1 cm)'
            else:
                sev = 'contacto entre cuerpos moviles'
            items.append({'a': V.describe(a), 'b': V.describe(b), 'triangle_pairs': n, 'penetration_cm': depth,
                          'severity': sev})
        col_rows.append({'extension': em, 'new_contacts': len(items),
                         'interferences': sum(1 for i in items if i['severity'] == 'interferencia'),
                         'items': items[:60]})
        log('colisiones e=%.2f: %d contactos nuevos, %d interferencias' % (em, len(items), col_rows[-1]['interferences']))
    common.save_json({'method': 'mathutils.bvhtree (triangulo-triangulo) con prefiltro AABB; contactos presentes en la '
                                'posicion original = intencionales (pasadores, arandelas, apoyos)',
                      'intentional_contacts_in_model_pose': len(base),
                      'intentional_examples': [{'a': V.describe(a)['inventorName'], 'b': V.describe(b)['inventorName']}
                                               for (a, b) in list(base)[:40]],
                      'positions': col_rows}, common.TESTS, 'collisions.json')

    # ------------------------------------------------------------------ 5. animacion
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start = 0
    sc.frame_end = int(T_END * FPS)
    ctrl.animation_data_create()
    act = bpy.data.actions.new('MECHANISM_extension')
    ctrl.animation_data.action = act
    for t, v in ((0, 0.0), (T_EXT, 1.0), (T_HOLD, 1.0), (T_END, 0.0)):
        ctrl['extension'] = v
        ctrl.keyframe_insert('["extension"]', frame=t * FPS)
    fc = None
    for f in V_fcurves(ctrl):
        fc = f
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'
        kp.easing = 'EASE_IN_OUT'
    # horneado de los cuerpos (glTF no evalua drivers): una clave por fotograma
    for f in range(sc.frame_start, sc.frame_end + 1):
        em = fc.evaluate(f)
        mech._last = None
        st = rig.pose(mech, kin, ctrl, e_map(em), flex)
        for body, (e, loc) in kin.items():
            e.keyframe_insert('location', frame=f)
            e.keyframe_insert('rotation_euler', frame=f)
        for o, t in flex:
            o.data.shape_keys.key_blocks['flex_UHMW'].keyframe_insert('value', frame=f)
    for body, (e, loc) in kin.items():
        if e.animation_data and e.animation_data.action:
            e.animation_data.action.name = 'KIN_%s_ciclo' % body
            for fcv in V_fcurves(e):
                for kp in fcv.keyframe_points:
                    kp.interpolation = 'LINEAR'
    log('animacion horneada: %d fotogramas a %d fps' % (sc.frame_end + 1, FPS))
    # dejar la escena en la posicion del modelo original
    sc.frame_set(0)
    mech._last = None
    rig.pose(mech, kin, ctrl, e_map(0.0), flex, 0.0)

    # ------------------------------------------------------------------ 6. presentacion
    focus = rig.uv_to_blender(K['solver']['O1'])
    scene_setup.setup(log, mech_focus=None)
    # manejador para ver el mecanismo al mover 'extension' (requiere autoejecucion de scripts)
    txt = bpy.data.texts.new('kinematics_handler.py')
    txt.write(HANDLER_SRC)
    txt.use_module = True
    sim = os.path.join(common.BLEND, 'PASAMANOS_SIMULATOR.blend')
    bpy.ops.wm.save_as_mainfile(filepath=sim)
    checkpoint(os.path.getsize(sim) > 0, 'PASAMANOS_SIMULATOR.blend guardado')

    # ------------------------------------------------------------------ metadatos de componentes
    write_components(K)

    # ------------------------------------------------------------------ 7. GLB
    os.makedirs(common.GLB, exist_ok=True)
    glb = os.path.join(common.GLB, 'pasamanos_simulator.glb')
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if not o.name.startswith(('ENV_', 'CAM_', 'InspCam')):
            o.select_set(True)
    kw = dict(filepath=glb, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
              export_apply=False, export_animations=True, export_morph=True, export_cameras=False,
              export_lights=False, export_normals=True, export_texcoords=False, export_materials='EXPORT')
    try:
        bpy.context.scene.name = 'PASAMANOS_Ciclo'
        bpy.ops.export_scene.gltf(**kw, export_animation_mode='SCENE', export_force_sampling=True,
                                  export_frame_range=True)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    checkpoint(os.path.exists(glb) and os.path.getsize(glb) > 1000, 'GLB exportado (%.1f MB)' % (
        os.path.getsize(glb) / 1e6 if os.path.exists(glb) else 0))
    log('build_mechanism completado en %.1f s' % (time.time() - t0))


JOINT_TYPES = {
    'SHAFT1': ('REVOLUTE', 'Eje del brazo principal 1 (giro en X)'),
    'SHAFT2': ('REVOLUTE', 'Eje del brazo principal 2 (giro en X)'),
    'OA1': ('REVOLUTE', 'Eje de brazo auxiliar (giro en X)'),
    'OA2': ('REVOLUTE', 'Eje de brazo auxiliar (giro en X)'),
    'OA3': ('REVOLUTE', 'Eje de brazo auxiliar (giro en X)'),
    'LINK': ('LINKAGE', 'Eslabon central (movimiento plano: pasadores en ambas bielas)'),
    'CYL_BODY': ('HYDRAULIC', 'Camisa del cilindro (giro sobre el pasador de apoyo)'),
    'CYL_ROD': ('PRISMATIC', 'Vastago (desliza en el eje del cilindro)'),
}


def joint_of(body):
    if body in JOINT_TYPES:
        return JOINT_TYPES[body]
    if body and body.startswith('SEG_'):
        return ('LINKAGE', 'Tramo de barandal (traslacion por paralelogramo de brazos)')
    if body and body.startswith('CW_'):
        return ('REVOLUTE', 'Contrapeso colgante (pendulo en su pasador)')
    return ('FIXED', 'Estructura fija')


def write_components(K):
    comps = []
    objs = {}
    for o in bpy.data.objects:
        if not o.get('inventorKey'):
            continue
        body = o.get('kinBody', 'FIXED')
        jt, jd = joint_of(body)
        par = o.parent
        while par is not None and not par.get('inventorKey') and not par.name.startswith('ASM_'):
            par = par.parent
        comps.append({
            'id': o.get('internalId'), 'object': o.name, 'inventorName': o.get('inventorName'),
            'inventorKey': o.get('inventorKey'), 'inventorFile': o.get('inventorFile'),
            'partNumber': o.get('partNumber'), 'description': o.get('description') or None,
            'type': o.get('partType'), 'typeLabel': o.get('partTypeLabel'), 'collection': o.get('collection'),
            'parent': par.get('inventorName', par.name) if par is not None else None,
            'topAssembly': o.get('topAssembly'), 'nodeType': o.get('nodeType'),
            'kinematicBody': body, 'movable': body != 'FIXED', 'joint': jt, 'jointDescription': jd,
            'visible': True, 'hasGeometry': o.type == 'MESH',
        })
        objs[o.get('inventorKey')] = o.name
        o['movable'] = body != 'FIXED'
        o['jointType'] = jt
    common.save_json({'assembly': 'PasamanoMoves Assem BP V5', 'count': len(comps), 'components': comps},
                     common.META, 'components.json')
    cmap = common.load_json(common.META, 'component_map.json')
    for c in cmap:
        c['blenderObject'] = objs.get(c['key'])
    common.save_json(cmap, common.META, 'component_map.json')
    for o in bpy.data.objects:
        if o.name.startswith('KIN_'):
            jt, jd = joint_of(o['kinBody'])
            o['jointType'] = jt
            o['jointDescription'] = jd
    log('components.json: %d componentes' % len(comps))


def V_fcurves(obj):
    """fcurves de la accion activa (compatible con acciones por capas de Blender 4.4+/5.x)."""
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, 'fcurves') and len(getattr(act, 'fcurves', [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in getattr(strip, 'channelbags', []):
                out.extend(cb.fcurves)
    return out


HANDLER_SRC = r'''#
# Manejador opcional: recalcula el mecanismo al cambiar MECHANISM["extension"] fuera de la animacion
# horneada. Requiere permitir la autoejecucion de scripts (Preferencias > Guardar y cargar).
import bpy, sys, os
d = bpy.path.abspath('//')
if d not in sys.path:
    sys.path.insert(0, d)
try:
    import common, rig, kinematics as KIN
    _K = common.load_json(common.META, 'kinematics.json')
    _M = KIN.Mechanism(_K['solver'])
    _kin = {o['kinBody']: (o, None) for o in bpy.data.objects if o.name.startswith('KIN_')}
    def _upd(scene, *a):
        c = bpy.data.objects.get('MECHANISM')
        if c is None or scene.get('use_baked_animation', True):
            return
        s = _K['sim']
        e = s['cylinder_extension_min'] + c['extension'] * (s['cylinder_extension_max'] - s['cylinder_extension_min'])
        st = _M.solve(e)
        if st:
            rig.apply_state(_M, _kin, st)
    bpy.app.handlers.depsgraph_update_post.append(_upd)
except Exception as ex:
    print('kinematics_handler:', ex)
'''

if __name__ == '__main__':
    try:
        main()
    except Exception:
        log('ERROR\n' + traceback.format_exc())
        raise
    finally:
        log.flush()
