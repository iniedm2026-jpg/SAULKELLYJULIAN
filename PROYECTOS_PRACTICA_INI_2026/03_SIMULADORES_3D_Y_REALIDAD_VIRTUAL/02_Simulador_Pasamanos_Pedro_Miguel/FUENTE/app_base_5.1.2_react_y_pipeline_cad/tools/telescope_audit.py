# -*- coding: utf-8 -*-
"""telescope_audit.py - auditoria del telescopio del barandal (FASE 3 del NuevoPrompt).

Mide, a lo largo de todo el recorrido del cilindro, el movimiento relativo entre el tramo A y el tramo B
del barandal (cada uno movido por su brazo principal O1 / O2) y lo compara con lo que permite la junta
pasador-ranura del telescopio (solo deslizamiento a lo largo de la ranura, eje Z de Inventor).
Salida: 07_tests/telescope_audit.json
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, '04_blender'))
import kinematics as KIN  # noqa: E402

K = json.load(open(os.path.join(ROOT, '03_metadata', 'kinematics.json'), encoding='utf-8'))
S = K['solver']
M = KIN.Mechanism(S)
O1, O2 = S['O1'], S['O2']


def ang(v):
    return math.atan2(v[1], v[0])


rows = []
M._last = None
for i in range(0, 101):
    e = i / 100.0
    st = M.solve(e)
    if st is None:
        rows.append({'e': e, 'valid': False})
        continue
    r = {'e': e, 'd1_deg': math.degrees(st['d1']), 'd2_deg': math.degrees(st['d2'])}
    for side in ('L', 'R'):
        ta, tb = st['seg']['SEG_A_' + side], st['seg']['SEG_B_' + side]
        r['dz_A_' + side], r['dy_A_' + side] = ta
        r['dz_B_' + side], r['dy_B_' + side] = tb
        r['rel_dz_' + side] = ta[0] - tb[0]  # deslizamiento a lo largo de la ranura (permitido)
        r['rel_dy_' + side] = ta[1] - tb[1]  # desfase perpendicular a la ranura (NO permitido)
    rows.append(r)

segs = S['segments']
info = {}
for nm, sg in segs.items():
    O = O1 if sg['arm'] == 'O1' else O2
    v = (sg['pin0'][0] - O[0], sg['pin0'][1] - O[1])
    info[nm] = {'arm': sg['arm'], 'head_radius_cm': math.hypot(*v), 'head_angle_deg': math.degrees(ang(v))}

cranks = {
    'r_B_cm (cilindro-eje1)': M.r_B,
    'r_P1_cm (manivela eje1)': math.hypot(S['P1_0'][0] - O1[0], S['P1_0'][1] - O1[1]),
    'r_P2_cm (manivela eje2)': M.r_P2,
    'link_cm (eslabon P1-P2)': M.link,
    'O1O2_cm': math.hypot(O2[0] - O1[0], O2[1] - O1[1]),
    'ang_P1_deg': math.degrees(ang((S['P1_0'][0] - O1[0], S['P1_0'][1] - O1[1]))),
    'ang_P2_deg': math.degrees(ang((S['P2_0'][0] - O2[0], S['P2_0'][1] - O2[1]))),
}
lim = K.get('sim', {})
valid = [r for r in rows if r.get('d1_deg') is not None]
out = {
    'segments_head': info, 'cranks': cranks, 'telescopes': S.get('telescopes'),
    'max_abs_rel_dy_cm': max(abs(r['rel_dy_L']) for r in valid),
    'max_abs_rel_dz_cm': max(abs(r['rel_dz_L']) for r in valid),
    'rows': rows,
}
json.dump(out, open(os.path.join(ROOT, '07_tests', 'telescope_audit.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ('segments_head', 'cranks', 'max_abs_rel_dy_cm', 'max_abs_rel_dz_cm')}, indent=1))
for r in rows[::10]:
    if r.get('d1_deg') is not None:
        print('e=%.2f d1=%7.2f d2=%7.2f  A(dz,dy)=(%6.2f,%6.2f) B(dz,dy)=(%6.2f,%6.2f)  rel dz=%6.2f dy=%6.2f' % (
            r['e'], r['d1_deg'], r['d2_deg'], r['dz_A_L'], r['dy_A_L'], r['dz_B_L'], r['dy_B_L'], r['rel_dz_L'], r['rel_dy_L']))
print('telescopios:', json.dumps(S.get('telescopes'), ensure_ascii=False)[:800])
print('sim:', json.dumps(lim, ensure_ascii=False)[:400])
