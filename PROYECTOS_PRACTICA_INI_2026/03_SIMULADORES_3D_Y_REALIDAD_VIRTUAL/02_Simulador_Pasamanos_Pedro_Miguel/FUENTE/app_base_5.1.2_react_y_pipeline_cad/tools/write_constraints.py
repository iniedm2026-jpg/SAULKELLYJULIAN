# -*- coding: utf-8 -*-
"""
write_constraints.py - FASE 4/5: 03_metadata/constraints.json

Contenido:
  1. Inventario de restricciones y juntas tal como figuran en el navegador de Inventor de cada
     ensamblaje (nombre y tipo: Mate, Flush, Angle, Insert, Tangent, Symmetry, Cylindrical...).
     Los participantes/offsets de cada restriccion estan en nodos binarios no documentados del
     segmento AmDcSegment; sin la API de Inventor no se decodifican (se indica en cada entrada).
  2. Articulaciones DERIVADAS de la geometria original (ejes/pasadores medidos), con componentes,
     eje, pivote, limites en el rango util, grados de libertad y evidencia.
  3. Clasificacion de ocurrencias: FIXED / REVOLUTE / PRISMATIC / LINKAGE / HYDRAULIC / UNKNOWN y rol.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, '04_blender'))
from inv_ole import InventorFile  # noqa: E402
import kinematics as KIN  # noqa: E402

META = os.path.join(ROOT, '03_metadata')
ORIG = os.path.join(ROOT, '00_original', 'Saul')
TYPE_OF = {'AmMateEntry': 'Mate', 'AmFlushEntry': 'Flush', 'AmAngleEntry': 'Angle', 'AmInsertEntry': 'Insert',
           'AmTangentEntry': 'Tangent', 'AmSymmetryEntry': 'Symmetry', 'AmTransitionalEntry': 'Transitional',
           'AmCylindricalJointEntry': 'Joint: Cylindrical', 'AmRigidJointEntry': 'Joint: Rigid',
           'AmRotationalJointEntry': 'Joint: Rotational', 'AmSliderJointEntry': 'Joint: Slider',
           'AmPlanarJointEntry': 'Joint: Planar', 'AmBallJointEntry': 'Joint: Ball'}

CATEGORY = {
    'FIXED': 'FIXED', 'SHAFT1': 'REVOLUTE', 'SHAFT2': 'REVOLUTE', 'OA1': 'REVOLUTE', 'OA2': 'REVOLUTE', 'OA3': 'REVOLUTE',
    'LINK': 'LINKAGE', 'CYL_BODY': 'HYDRAULIC', 'CYL_ROD': 'HYDRAULIC',
}


def category(body):
    if body in CATEGORY:
        return CATEGORY[body]
    if body.startswith('SEG_'):
        return 'LINKAGE'
    if body.startswith('CW_'):
        return 'REVOLUTE'
    return 'UNKNOWN'


def role(body, name):
    n = (name or '').upper()
    if body == 'FIXED':
        return 'frame fijo / estructura'
    if body in ('SHAFT1', 'SHAFT2'):
        if 'BRAZO PRINCIPAL' in n:
            return 'brazo principal'
        if 'BIELA' in n:
            return 'biela (manivela)'
        return 'eje del brazo principal'
    if body.startswith('OA'):
        return 'brazo auxiliar (poste) / eje'
    if body == 'LINK':
        return 'eslabon'
    if body == 'CYL_BODY':
        return 'cuerpo de cilindro'
    if body == 'CYL_ROD':
        return 'piston / vastago'
    if body.startswith('SEG_'):
        return 'pasamanos (tramo de barandal)'
    if body.startswith('CW_'):
        return 'contrapeso colgante'
    return 'sin clasificar'


def main():
    K = json.load(open(os.path.join(META, 'kinematics.json'), encoding='utf-8'))
    tree = json.load(open(os.path.join(META, 'assembly_tree.json'), encoding='utf-8'))
    s = K['solver']
    mech = KIN.Mechanism(s)
    sim = K.get('sim', {})
    elo = sim.get('cylinder_extension_min', 0.0)
    ehi = sim.get('cylinder_extension_max', 1.0)

    # ------------------------------------------------ 1. inventario del navegador
    inventory = {}
    files = set()

    def walk(ns):
        for n in ns:
            if n.get('file') and n['file'].lower().endswith('.iam'):
                files.add(n['file'])
            walk(n['children'])
    walk(tree['components'])
    files.add(tree['file'])
    for rel in sorted(files):
        try:
            f = InventorFile(os.path.join(ORIG, rel))
            e = f.browser_entries()
            f.close()
        except Exception as ex:
            inventory[rel] = {'error': str(ex)}
            continue
        lst = [{'name': n, 'type': TYPE_OF.get(t, t)} for n, t in e if t not in ('AmAssmInstEntry', 'AmPartInstEntry')]
        cnt = {}
        for c in lst:
            cnt[c['type']] = cnt.get(c['type'], 0) + 1
        inventory[rel] = {'count': len(lst), 'by_type': cnt, 'entries': lst}

    # ------------------------------------------------ 2. articulaciones derivadas
    ranges = {}
    mech._last = None
    st0 = mech.solve(s['e0'])
    for direction in (1, -1):
        mech._last = st0
        steps = 100
        for i in range(steps + 1):
            e = s['e0'] + (ehi - s['e0'] if direction > 0 else elo - s['e0']) * i / steps
            st = mech.solve(e)
            if not st:
                continue
            for b in ['SHAFT1', 'SHAFT2', 'OA1', 'OA2', 'OA3', 'LINK', 'CYL_BODY']:
                a = math.degrees(mech.body_motion(st, b)[0])
                r = ranges.setdefault(b, [1e9, -1e9])
                r[0], r[1] = min(r[0], a), max(r[1], a)
            r = ranges.setdefault('CYL_ROD', [1e9, -1e9])
            r[0], r[1] = min(r[0], st['L']), max(r[1], st['L'])
    names = {b: [m['name'] for m in v] for b, v in K['bodies'].items()}

    def piv(p):
        return {'u_Z_cm': round(p[0], 3), 'v_Y_cm': round(p[1], 3),
                'web_m': [0.0, round(p[1] / 100, 5), round(p[0] / 100, 5)]}
    joints = [
        {'id': 'J1', 'type': 'REVOLUTE', 'componentA': names.get('SHAFT1'), 'componentB': 'estructura (chumaceras/base)',
         'axis': 'X de Inventor (medido; desviacion < 0.02)', 'pivot': piv(s['O1']), 'dof': 1,
         'limits_deg': [round(x, 3) for x in ranges['SHAFT1']],
         'evidence': 'eje cuadrado 4 in EJE PRINCIPAL CENTRAL BP:1; centro por seccion y munones coaxiales'},
        {'id': 'J2', 'type': 'REVOLUTE', 'componentA': names.get('SHAFT2'), 'componentB': 'estructura',
         'axis': 'X', 'pivot': piv(s['O2']), 'dof': 1, 'limits_deg': [round(x, 3) for x in ranges['SHAFT2']],
         'evidence': 'eje cuadrado EJE PRINCIPAL CENTRAL BP:2'},
    ]
    for a in ('OA1', 'OA2', 'OA3'):
        pv = [x for x in s['aux_arms'] if x['id'] == a][0]['pivot']
        joints.append({'id': 'J_' + a, 'type': 'REVOLUTE', 'componentA': names.get(a), 'componentB': 'estructura',
                       'axis': 'X', 'pivot': piv(pv), 'dof': 1, 'limits_deg': [round(x, 3) for x in ranges[a]],
                       'evidence': 'eje con chaveta EJE PRINC CHAV (brazo auxiliar)'})
    joints += [
        {'id': 'J_A', 'type': 'REVOLUTE', 'componentA': names.get('CYL_BODY'), 'componentB': 'estructura (EJE DE APOYO DE CILINDRO)',
         'axis': 'X', 'pivot': piv(s['A']), 'dof': 1, 'limits_deg': [round(x, 3) for x in ranges['CYL_BODY']],
         'evidence': 'pasador EJE DE APOPYO DE CILINDRO BP1:2 (ajuste de circunferencia rms ~0)'},
        {'id': 'J_ROD', 'type': 'PRISMATIC', 'componentA': names.get('CYL_ROD'), 'componentB': names.get('CYL_BODY'),
         'axis': 'eje del cilindro A-B', 'direction': 'de A (apoyo) hacia B (biela)', 'dof': 1,
         'limits_pin_to_pin_cm': [round(x, 3) for x in ranges['CYL_ROD']],
         'stroke_catalog_cm': K['cylinder']['stroke_cm'],
         'evidence': 'junta Cylindrical:1 en VASTAGO CILINDRO HIDRAULICO PASAMANOS.iam; carrera x7.000 in (catalogo Parker)'},
        {'id': 'J_B', 'type': 'REVOLUTE', 'componentA': names.get('CYL_ROD'), 'componentB': names.get('SHAFT1'),
         'axis': 'X', 'pivot': piv(s['B0']), 'dof': 1, 'evidence': 'Pasador 1 in del vastago a la manivela de la biela principal'},
        {'id': 'J_P1', 'type': 'REVOLUTE', 'componentA': names.get('LINK'), 'componentB': names.get('SHAFT1'),
         'axis': 'X', 'pivot': piv(s['P1_0']), 'dof': 1, 'evidence': 'Pasador 3 in (pasador y pin 2:2)'},
        {'id': 'J_P2', 'type': 'REVOLUTE', 'componentA': names.get('LINK'), 'componentB': names.get('SHAFT2'),
         'axis': 'X', 'pivot': piv(s['P2_0']), 'dof': 1, 'evidence': 'Pasador 3 in (pasador y pin 2:1)'},
    ]
    for nm, sg in s['segments'].items():
        joints.append({'id': 'J_H_' + nm, 'type': 'REVOLUTE', 'componentA': names.get(nm), 'componentB': 'brazo principal ' + sg['arm'],
                       'axis': 'X', 'pivot': piv(sg['pin0']), 'dof': 1,
                       'evidence': 'pin de liberacion rapida 94748A917 en la cabeza del brazo (clave %s)' % sg['pin_key']})
    for a in s['aux_arms']:
        joints.append({'id': 'J_H_%s_%s' % (a['id'], a['segment']), 'type': 'REVOLUTE', 'componentA': a['segment'],
                       'componentB': 'brazo auxiliar ' + a['id'], 'axis': 'X', 'pivot': piv(a['pin0']), 'dof': 1,
                       'evidence': 'pin 94748A917 (clave %s); paralelogramo no exacto en el modelo (residuo reportado)' % a['pin_key']})
    for t in s.get('telescopes', []):
        joints.append({'id': 'J_TEL_' + t['key'], 'type': 'PRISMATIC', 'componentA': t['sliding_segment'],
                       'componentB': t['fixed_segment'] + ' (telescopio UHMW-PE)', 'axis': 'Z de Inventor (a lo largo del barandal)',
                       'dof': 1, 'slot_z_cm': t['slot_z'],
                       'evidence': 'barra con 2 agujeros (fijos al tramo B) y ranura 7/8 in por la que pasan los pines del tramo A'})
    for c in s.get('counterweights', []):
        joints.append({'id': 'J_' + c['id'], 'type': 'REVOLUTE (pendular)', 'componentA': names.get(c['id']),
                       'componentB': 'palanca del brazo ' + c['arm'], 'axis': 'X', 'pivot': piv(c['pin0']), 'dof': 1,
                       'evidence': 'horquilla de contrapeso + Pasador 4 in; orientacion vertical por gravedad (supuesto documentado)'})

    # ------------------------------------------------ 3. clasificacion
    cls = []
    for b, lst in K['bodies'].items():
        for m in lst:
            cls.append({'key': m['key'], 'name': m['name'], 'kinematicBody': b, 'category': category(b),
                        'role': role(b, m['name']), 'reason': m['reason']})
    cls.sort(key=lambda x: (x['category'], x['name']))
    counts = {}
    for c in cls:
        counts[c['category']] = counts.get(c['category'], 0) + 1
    out = {
        'status': 'PROPUESTA - derivado automaticamente; requiere revision del rol competente',
        'assembly': tree['assembly'],
        'source_notes': [
            'Autodesk Inventor no esta instalado: no hay acceso a AssemblyConstraints/AssemblyJoints por API.',
            'Inventario (nombre y tipo) leido del segmento AmBrowserSegment de cada .iam.',
            'Participantes, offsets y angulos de cada restriccion: nodos binarios de AmDcSegment no decodificados.',
            'Articulaciones: derivadas de la geometria original (ejes, pasadores, agujeros) y de la jerarquia.',
        ],
        'inventory_root': inventory.get(tree['file']),
        'inventory_subassemblies': {k: v for k, v in inventory.items() if k != tree['file']},
        'derived_joints': joints,
        'classification_counts': counts,
        'classification': cls,
        'roles_summary': {
            'frame fijo': [c['name'] for c in cls if c['role'].startswith('frame')][:60],
            'brazo principal': [c['name'] for c in cls if c['role'] == 'brazo principal'],
            'pasamanos': [c['name'] for c in cls if c['role'].startswith('pasamanos')],
            'biela': [c['name'] for c in cls if c['role'].startswith('biela')],
            'eslabon': [c['name'] for c in cls if c['role'] == 'eslabon'],
            'piston': [c['name'] for c in cls if c['role'].startswith('piston')],
            'cuerpo de cilindro': [c['name'] for c in cls if c['role'] == 'cuerpo de cilindro'],
        },
    }
    with open(os.path.join(META, 'constraints.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    print('constraints.json: %d restricciones en el raiz, %d articulaciones derivadas, clasificacion %s' % (
        out['inventory_root']['count'], len(joints), counts))


if __name__ == '__main__':
    main()
