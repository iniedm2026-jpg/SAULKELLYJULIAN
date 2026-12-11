# -*- coding: utf-8 -*-
"""
analyze_kinematics.py - FASES 4, 5, 10, 12, 13: cinematica REAL derivada del ensamblaje.

No hay acceso a la API de Inventor (no instalado), por lo que las restricciones no pueden
leerse como objetos. Se usan, en este orden de prioridad:
  1. la jerarquia y descripciones del proyecto (UFRxDoc) para identificar cuerpos;
  2. la geometria ORIGINAL para medir ejes de giro (ejes/pasadores) y centros de agujeros;
  3. el dato de catalogo embebido en el nombre del cilindro Parker (carrera 7.000 in);
  4. las listas de restricciones del navegador (tipo y cantidad) como inventario.

Salidas: 03_metadata/constraints.json, 03_metadata/kinematics.json, 08_logs/kinematics.log
"""
import json
import math
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import geom  # noqa: E402
from inv_ole import InventorFile  # noqa: E402

ROOT = geom.ROOT
META = geom.META
LOG = []


def log(m):
    line = '%s %s' % (time.strftime('%H:%M:%S'), m)
    LOG.append(line)
    print(line, flush=True)


X = np.array([1.0, 0.0, 0.0])


def pin_center(M, key, approx=None, rwin=None):
    """Centro (Y,Z) de un pasador/eje paralelo a X por ajuste robusto de circunferencia al vastago."""
    P, N, F = M.world_geometry(key, True)
    Nn = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    lat = np.abs(Nn[:, 0]) < 0.1
    Q = P[lat]
    if approx is not None and rwin is not None:
        d = np.hypot(Q[:, 1] - approx[0], Q[:, 2] - approx[1])
        Q = Q[d < rwin]
    y, z = Q[:, 1], Q[:, 2]
    c = np.array([np.median(y), np.median(z)]) if approx is None else np.array(approx, dtype=float)
    r = None
    for it in range(8):
        A = np.c_[2 * y, 2 * z, np.ones(len(y))]
        sol, *_ = np.linalg.lstsq(A, y * y + z * z, rcond=None)
        c = sol[:2]
        rr = np.hypot(y - c[0], z - c[1])
        if r is None:
            # radio dominante (vastago): moda del histograma de radios
            hist, edges = np.histogram(rr, bins=60)
            # radio dominante (superficie mas muestreada; coaxial con el vastago)
            k = int(np.argmax(hist))
            r = 0.5 * (edges[k] + edges[k + 1])
        keep = np.abs(rr - r) < max(0.08 * r, 0.05)
        if keep.sum() < 8:
            break
        y, z = y[keep], z[keep]
        r = float(np.median(np.hypot(y - c[0], z - c[1])))
    rr = np.hypot(y - c[0], z - c[1])
    xs = P[:, 0]
    return {'yz': [float(c[0]), float(c[1])], 'radius': float(r), 'rms': float(np.sqrt(np.mean((rr - r) ** 2))),
            'samples': int(len(y)), 'x_range': [float(xs.min()), float(xs.max())]}


def rot2(v, a):
    c, s = math.cos(a), math.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def circle_intersections(c0, r0, c1, r1):
    d = np.linalg.norm(c1 - c0)
    if d > r0 + r1 or d < abs(r0 - r1) or d == 0:
        return []
    a = (r0 * r0 - r1 * r1 + d * d) / (2 * d)
    h = math.sqrt(max(r0 * r0 - a * a, 0))
    p = c0 + a * (c1 - c0) / d
    perp = np.array([-(c1 - c0)[1], (c1 - c0)[0]]) / d
    return [p + h * perp, p - h * perp]


def angle(v):
    return math.atan2(v[1], v[0])


def main():
    M = geom.Model()
    idx = M.index
    name = lambda k: idx[k]['name'] if k in idx else k  # noqa: E731

    # ------------------------------------------------------------- inventario de restricciones
    root = InventorFile(os.path.join(ROOT, '00_original', 'Saul', 'PasamanoMoves Assem BP V5.iam'))
    entries = root.browser_entries()
    cons = [n for n, t in entries if t not in ('AmAssmInstEntry', 'AmPartInstEntry')]
    ctypes = [t for n, t in entries if t not in ('AmAssmInstEntry', 'AmPartInstEntry')]
    by_type = {}
    for t in ctypes:
        by_type[t] = by_type.get(t, 0) + 1
    log('restricciones en el navegador del raiz: %d %s' % (len(ctypes), by_type))
    sub_joints = {}
    for rel in sorted({n['file'] for n in idx.values() if n.get('file') and n['file'].lower().endswith('.iam')}):
        try:
            f = InventorFile(os.path.join(ROOT, '00_original', 'Saul', rel))
            e = f.browser_entries()
            js = [(n, t) for n, t in e if 'Joint' in t]
            cc = {}
            for n, t in e:
                if t not in ('AmAssmInstEntry', 'AmPartInstEntry'):
                    cc[t] = cc.get(t, 0) + 1
            sub_joints[rel] = {'constraints': cc, 'joints': [{'name': n, 'type': t} for n, t in js]}
            f.close()
        except Exception as ex:  # registrar
            sub_joints[rel] = {'error': str(ex)}

    # ------------------------------------------------------------- ejes de giro (medidos)
    PIV = {
        'O1': ('39', 'Eje del brazo principal 1 (EJE PRINCIPAL CENTRAL BP:1)'),
        'O2': ('81', 'Eje del brazo principal 2 (EJE PRINCIPAL CENTRAL BP:2)'),
        'OA1': ('55:1', 'Eje de brazo auxiliar (EJE PRINC CHAV:3)'),
        'OA2': ('50:1', 'Eje de brazo auxiliar (EJE PRINC CHAV:1)'),
        'OA3': ('54:1', 'Eje de brazo auxiliar (EJE PRINC CHAV:2)'),
        'A': ('304', 'Pasador de apoyo del cilindro (EJE DE APOPYO DE CILINDRO BP1:2)'),
        'B': ('281:1', 'Pasador del vastago a la biela principal (Pasador 1 in)'),
        'P1': ('288:1', 'Pasador eslabon - biela principal (Pasador 3 in)'),
        'P2': ('282:1', 'Pasador eslabon - biela secundaria (Pasador 3 in)'),
    }
    pts = {}
    for k, (key, lab) in PIV.items():
        pc = pin_center(M, key)
        pts[k] = pc
        log('pivote %-4s %-62s YZ=(%.3f, %.3f) r=%.3f rms=%.4f n=%d' % (k, lab, pc['yz'][0], pc['yz'][1],
                                                                       pc['radius'], pc['rms'], pc['samples']))

    # pines de cabeza de brazo (brazo <-> acople del barandal) y pines de contrapeso
    top_pins = {'99': 'OA1', '100': 'OA2', '101': 'O1', '102': 'O2', '103': 'OA3',
                '305': 'OA1', '314': 'OA2', '311': 'O1', '313': 'O2', '312': 'OA3'}
    for k in top_pins:
        pc = pin_center(M, k)
        pts['H_' + k] = pc
    cw_pins = {}
    for k, n in idx.items():
        if n.get('partNumber', '') and re.search(r'Pasador 4 in', n['partNumber']) and k.count(':') == 1:
            cw_pins[k] = pin_center(M, k)
    for k, pc in cw_pins.items():
        pts['CW_' + k] = pc
    log('pines de cabeza de brazo: %d, pines de contrapeso: %d' % (len(top_pins), len(cw_pins)))

    # ------------------------------------------------------------- plano de movimiento 2D
    # coordenadas 2D: u = Z Inventor (a lo largo de la pasarela), v = Y Inventor (vertical)
    P2D = {k: np.array([v['yz'][1], v['yz'][0]]) for k, v in pts.items()}
    O1, O2, A, B, P1, P2 = [P2D[k] for k in ('O1', 'O2', 'A', 'B', 'P1', 'P2')]
    r_B = float(np.linalg.norm(B - O1))
    r_P1 = float(np.linalg.norm(P1 - O1))
    link = float(np.linalg.norm(P2 - P1))
    r_P2 = float(np.linalg.norm(P2 - O2))
    L0 = float(np.linalg.norm(B - A))
    log('manivela vastago r_B=%.3f cm, manivela eslabon r_P1=%.3f cm, eslabon=%.3f cm, manivela 2 r_P2=%.3f cm, '
        'L0 (pasador-pasador cilindro)=%.3f cm' % (r_B, r_P1, link, r_P2, L0))

    # ------------------------------------------------------------- cilindro: carrera
    m = re.search(r'x(\d+\.\d+)', name('75:1'))
    stroke_in = float(m.group(1)) if m else None
    bore_m = re.search(r'Cylinders_(\d+\.\d+)', name('75:1'))
    stroke = stroke_in * 2.54 if stroke_in else None
    u_ax = (B - A) / np.linalg.norm(B - A)
    # proyecciones de camisa y vastago sobre el eje del cilindro
    Pb = M.world_geometry('72:1')
    Pr = M.world_geometry('75:1')
    Pc = M.world_geometry('75:4')

    def proj(P):
        q = np.c_[P[:, 2], P[:, 1]]
        return (q - A) @ u_ax
    sb, sr, sc = proj(Pb), proj(Pr), proj(Pc)
    log('cilindro: carrera catalogo=%s in (%.2f cm), diametro interior=%s in; camisa s=[%.2f, %.2f], vastago s=[%.2f, %.2f], '
        'horquilla s=[%.2f, %.2f] (cm desde el pasador de apoyo)' % (stroke_in, stroke or 0, bore_m.group(1) if bore_m else None,
                                                                  sb.min(), sb.max(), sr.min(), sr.max(), sc.min(), sc.max()))
    # extremo interior del vastago y extremo de la tapa
    rod_inner = float(sr.min())
    body_cap_face = float(sb.min())
    body_head_face = float(sb.max())
    out = {
        'pivots': {k: {'key': PIV[k][0], 'label': PIV[k][1], **pts[k]} for k in PIV},
        'lengths_cm': {'r_B': r_B, 'r_P1': r_P1, 'link': link, 'r_P2': r_P2, 'L0': L0},
        'cylinder': {'stroke_in': stroke_in, 'stroke_cm': stroke, 'rod_inner_s': rod_inner, 'body_cap_s': body_cap_face,
                     'body_head_s': body_head_face, 'rod_s': [float(sr.min()), float(sr.max())],
                     'body_s': [float(sb.min()), float(sb.max())]},
        'top_pins': {k: {'pivot': v, **pts['H_' + k]} for k, v in top_pins.items()},
        'cw_pins': cw_pins,
        'sub_joints': sub_joints,
        'root_constraints': by_type,
    }
    with open(os.path.join(META, '_kin_measure.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)

    # ------------------------------------------------------------- caras internas de la camisa
    Pn, Nn_, _ = M.world_geometry('72:1', True)
    q = np.c_[Pn[:, 2], Pn[:, 1]] - A
    s_all = q @ u_ax
    nu = (np.c_[Nn_[:, 2], Nn_[:, 1]] @ u_ax) / np.maximum(np.linalg.norm(Nn_, axis=1), 1e-9)
    rad = np.abs(q @ np.array([-u_ax[1], u_ax[0]]))
    cap_faces = s_all[(nu > 0.98) & (rad > 3.5) & (s_all < 20)]
    head_faces = s_all[(nu < -0.98) & (rad > 3.5) & (s_all > 20)]
    s_cap_in = float(cap_faces.max())
    s_head_in = float(head_faces.min())
    piston = (s_head_in - s_cap_in) - stroke
    retract = rod_inner - s_cap_in
    extend = s_head_in - (rod_inner + piston)
    L_min, L_max = L0 - retract, L0 + extend
    e0 = retract / stroke
    log('camisa: cara interior tapa s=%.3f, cara interior cabeza s=%.3f -> recorrido interno %.3f cm; '
        'piston deducido = %.3f cm (%.3f in)' % (s_cap_in, s_head_in, s_head_in - s_cap_in, piston, piston / 2.54))
    log('carrera: retraer %.3f cm, extender %.3f cm desde el modelo -> L_min=%.3f L_max=%.3f, e0=%.4f' % (
        retract, extend, L_min, L_max, e0))

    # ------------------------------------------------------------- cuerpos rigidos
    tops = [k for k in idx if ':' not in k]

    def bbox(k):
        P = M.world_geometry(k)
        return P.min(0), P.max(0)

    BB = {k: bbox(k) for k in tops if M.leaves(k)}
    cls = {}
    for k in tops:
        n = idx[k]
        txt = ((n.get('partNumber') or '') + ' ' + (n.get('description') or '') + ' ' + (n.get('file') or '')).upper()
        cls[k] = txt
    bodies = {}

    def add(body, k, why):
        bodies.setdefault(body, []).append({'key': k, 'name': name(k), 'reason': why})

    # ejes principales y lo que gira con ellos (hub coaxial con el eje)
    for k in tops:
        if k not in BB:
            continue
        lo, hi = BB[k]
        t = cls[k]
        cz = 0.5 * (lo[2] + hi[2])
        if 'EJE PRINCIPAL CENTRAL' in t:
            add('SHAFT1' if abs(cz - O1[0]) < abs(cz - O2[0]) else 'SHAFT2', k, 'eje del brazo principal (descripcion) coaxial con %s' % ('O1' if abs(cz - O1[0]) < abs(cz - O2[0]) else 'O2'))
    for k in tops:
        if k not in BB:
            continue
        t = cls[k]
        lo, hi = BB[k]
        if re.search(r'BRAZO PRINCIPAL|BIELA', t):
            # pertenece al eje cuya linea atraviesa su volumen
            for body, O in (('SHAFT1', O1), ('SHAFT2', O2)):
                if lo[2] - 1 <= O[0] <= hi[2] + 1 and lo[1] - 1 <= O[1] <= hi[1] + 1:
                    add(body, k, 'brazo/biela cuyo cubo contiene el eje %s' % ('O1' if body == 'SHAFT1' else 'O2'))
                    break
        if 'CONTRAPESO REDONDO' in t:
            for body, O in (('SHAFT1', O1), ('SHAFT2', O2)):
                if abs(0.5 * (lo[2] + hi[2]) - O[0]) < 30:
                    add(body, k, 'contrapeso atornillado (pasador roscado) a la palanca del brazo principal')
    # brazos auxiliares
    aux_def = []
    for pid in ('OA1', 'OA2', 'OA3'):
        O = P2D[pid]
        mem = []
        for k in tops:
            if k not in BB:
                continue
            lo, hi = BB[k]
            if re.search(r'POSTE|EJE PRINC CHAV', cls[k]) and lo[2] - 1 <= O[0] <= hi[2] + 1 and lo[1] - 1 <= O[1] <= hi[1] + 1:
                mem.append(k)
                add(pid, k, 'brazo auxiliar/eje con chaveta coaxial con %s' % pid)
        aux_def.append({'id': pid, 'pivot': O.tolist(), 'members': mem})
    # eslabon central + tensor + sus pasadores
    for k in tops:
        t = cls[k]
        if 'ESLABON' in t or 'TORNILLO DOBLE' in t or 'PASADOR DEL ESLABON' in t or 'PASADOR Y PIN 2' in t:
            add('LINK', k, 'eslabon central modular / tensor / pasador del eslabon')
    # cilindro
    for k in tops:
        t = cls[k]
        if 'CUERPO DE CILINDRO' in t:
            add('CYL_BODY', k, 'camisa del cilindro (gira sobre el pasador de apoyo A)')
        if 'VASTAGO' in t:
            add('CYL_ROD', k, 'vastago + horquilla (gira con la camisa y desliza sobre su eje)')
        if 'PASADOR DE LA BIELA' in t or re.search(r'PASADOR Y PIN:', name(k).upper()):
            add('CYL_ROD', k, 'pasador vastago-biela (acompana a la horquilla del vastago)')
    # barandales: lado por signo de X, tramo por Z respecto al hueco central
    hA = pts['H_101']['yz'][1]
    hB = pts['H_102']['yz'][1]
    zgap = 0.5 * (hA + hB)
    tele = []
    telescopes = []
    for k in tops:
        if k not in BB:
            continue
        t = cls[k]
        lo, hi = BB[k]
        if not re.search(r'TUBO INOX|ACOPLE|TELESCOPIO|QUICK RELEASE|QUICK-RELEASE|94748A917', t):
            continue
        side = 'L' if 0.5 * (lo[0] + hi[0]) < 0 else 'R'
        if 'TELESCOPIO' in t:
            tele.append((k, side, lo, hi))
            continue
        seg = 'A' if 0.5 * (lo[2] + hi[2]) < zgap else 'B'
        add('SEG_%s_%s' % (seg, side), k, 'pieza de barandal lado %s, tramo %s (Z centro %.0f vs hueco %.0f)' % (side, seg, 0.5 * (lo[2] + hi[2]), zgap))
    for k, side, lo, hi in tele:
        # Telescopio = barra plana con AGUJEROS en un extremo y una RANURA larga. Queda fijo al tramo
        # cuyos pines de barandal (92384A138) pasan por los agujeros; los pines del otro tramo pasan por
        # la ranura (junta prismatica pasador-ranura con topes en los extremos de la ranura).
        Pt, Nt, _ = M.world_geometry(k, True)
        Ntn = Nt / np.maximum(np.linalg.norm(Nt, axis=1, keepdims=True), 1e-12)
        wall = (np.abs(Ntn[:, 0]) < 0.05) & (Pt[:, 1] > Pt[:, 1].min() + 0.3) & (Pt[:, 1] < Pt[:, 1].max() - 0.3)
        zs = np.sort(Pt[wall, 2])
        clusters = []
        for z in zs:
            if clusters and z - clusters[-1][-1] < 1.0:
                clusters[-1].append(z)
            else:
                clusters.append([z])
        clusters = [(min(c), max(c)) for c in clusters]
        inner = [c for c in clusters if c[0] > lo[2] + 0.5 and c[1] < hi[2] - 0.5]
        holes = [c for c in inner if 1.0 < c[1] - c[0] < 4.0]
        pin_z = {}
        for seg in ('A', 'B'):
            for m in bodies.get('SEG_%s_%s' % (seg, side), []):
                if 'QUICK RELEASE' not in cls[m['key']]:
                    continue
                for ch in idx[m['key']]['children']:
                    Q = M.world_geometry(ch['key'])
                    if len(Q):
                        pin_z.setdefault(seg, []).append((ch['key'], float(0.5 * (Q[:, 2].min() + Q[:, 2].max()))))
        fixed_to, slide_seg = None, None
        for seg, lst in pin_z.items():
            if any(h[0] - 0.5 <= z <= h[1] + 0.5 for _, z in lst for h in holes):
                fixed_to = seg
        # agujeros reales = los que alojan pines del tramo fijo
        holes = [h for h in holes if any(h[0] - 0.5 <= z <= h[1] + 0.5 for _, z in pin_z.get(fixed_to, []))]
        slide_seg = 'A' if fixed_to == 'B' else 'B'
        others = [z for _, z in pin_z.get(slide_seg, []) if lo[2] < z < hi[2]]
        slot = None
        if others:
            zc = float(np.mean(others))
            below = [c for c in inner if c[1] < min(others) and c not in holes]
            above = [c for c in inner if c[0] > max(others) and c not in holes]
            if below and above:
                slot = [max(below, key=lambda c: c[1])[1], min(above, key=lambda c: c[0])[0]]
        seg_fixed = fixed_to or 'B'
        add('SEG_%s_%s' % (seg_fixed, side), k, 'telescopio: agujeros en Z=%s atravesados por los pines del tramo %s (fijo); '
            'ranura Z=%s por la que pasan los pines del tramo %s (desliza)' % (
                [round(0.5 * (h[0] + h[1]), 1) for h in holes], seg_fixed, [round(x, 1) for x in slot] if slot else None,
                slide_seg))
        telescopes.append({'key': k, 'side': side, 'fixed_segment': 'SEG_%s_%s' % (seg_fixed, side),
                           'sliding_segment': 'SEG_%s_%s' % (slide_seg, side), 'slot_z': slot,
                           'sliding_pins_z': others, 'holes_z': holes})
    # contrapesos colgantes (horquilla + pasador 4 in)
    cws = []
    for k in tops:
        if 'MODULO DE CONTRAPESO' in cls[k]:
            pin = [c for c in cw_pins if c.startswith(k + ':')]
            if not pin:
                continue
            pc = P2D['CW_' + pin[0]]
            # brazo al que cuelga: pivote mas cercano
            cand = [('O1', O1), ('O2', O2)] + [(a['id'], np.array(a['pivot'])) for a in aux_def]
            arm = min(cand, key=lambda c: np.linalg.norm(pc - c[1]))
            add('CW_' + k, k, 'contrapeso modular colgante del pasador %s (pendulo, cuelga del brazo %s)' % (name(pin[0]), arm[0]))
            cws.append({'id': 'CW_' + k, 'key': k, 'pin0': pc.tolist(), 'arm': arm[0],
                        'pin_key': pin[0]})
    moving = {m['key'] for b in bodies.values() for m in b}
    for k in tops:
        if k not in moving:
            add('FIXED', k, 'estructura / soporte sin articulacion hacia el mecanismo')

    # segmentos y brazos auxiliares -> pines de cabeza
    segs = {}
    for side, (kA, kB) in (('L', ('101', '102')), ('R', ('311', '313'))):
        segs['SEG_A_' + side] = {'arm': 'O1', 'pin0': P2D['H_' + kA].tolist(), 'pin_key': kA}
        segs['SEG_B_' + side] = {'arm': 'O2', 'pin0': P2D['H_' + kB].tolist(), 'pin_key': kB}
    aux_pins = {'OA1': (('99', 'SEG_A_L'), ('305', 'SEG_A_R')), 'OA2': (('100', 'SEG_A_L'), ('314', 'SEG_A_R')),
                'OA3': (('103', 'SEG_B_L'), ('312', 'SEG_B_R'))}
    aux_arms = []
    for a in aux_def:
        for pk, seg in aux_pins[a['id']]:
            aux_arms.append({'id': a['id'], 'pivot': a['pivot'], 'pin0': P2D['H_' + pk].tolist(), 'segment': seg,
                             'pin_key': pk})
    # verificacion del paralelogramo
    for seg, sg in segs.items():
        O = O1 if sg['arm'] == 'O1' else O2
        v0 = np.array(sg['pin0']) - O
        for a in aux_arms:
            if a['segment'] == seg:
                v = np.array(a['pin0']) - np.array(a['pivot'])
                log('paralelogramo %s: brazo principal |v|=%.3f ang=%.3f deg ; auxiliar %s |v|=%.3f ang=%.3f deg ; '
                    'diferencia %.3f cm' % (seg, np.linalg.norm(v0), math.degrees(angle(v0)), a['id'],
                                             np.linalg.norm(v), math.degrees(angle(v)), np.linalg.norm(v - v0)))

    solver = {'O1': O1.tolist(), 'O2': O2.tolist(), 'A': A.tolist(), 'B0': B.tolist(), 'P1_0': P1.tolist(),
              'P2_0': P2.tolist(), 'L_min': L_min, 'L_max': L_max, 'L0': L0, 'e0': e0,
              'segments': segs, 'aux_arms': aux_arms, 'counterweights': cws, 'telescopes': telescopes,
              'plane': {'u': 'Z_inventor', 'v': 'Y_inventor', 'axis': 'X_inventor', 'units': 'cm'}}
    sys.path.insert(0, os.path.join(ROOT, '04_blender'))
    import kinematics as KIN
    mech = KIN.Mechanism(solver)
    sweep = mech.sweep(21)
    rows = []
    prev = None
    ok = True
    for e, st in sweep:
        if st is None:
            ok = False
            rows.append({'extension': round(e, 2), 'valid': False})
            continue
        row = {'extension': round(e, 2), 'L_cm': round(st['L'], 3),
               'arm1_deg': round(math.degrees(angle(np.array(segs['SEG_A_L']['pin0']) - O1) + st['d1']), 3),
               'arm2_deg': round(math.degrees(angle(np.array(segs['SEG_B_L']['pin0']) - O2) + st['d2']), 3),
               'd1_deg': round(math.degrees(st['d1']), 3), 'd2_deg': round(math.degrees(st['d2']), 3),
               'cyl_deg': round(math.degrees(st['cyl_angle']), 3),
               'handrail_A_rise_cm': round(st['seg']['SEG_A_L'][1], 3),
               'handrail_B_rise_cm': round(st['seg']['SEG_B_L'][1], 3),
               'aux_residual_cm': round(max(abs(a['residual_cm']) for a in st['aux']), 4), 'valid': True}
        if prev is not None:
            row['jump_d1_deg'] = round(abs(row['d1_deg'] - prev['d1_deg']), 3)
            row['jump_d2_deg'] = round(abs(row['d2_deg'] - prev['d2_deg']), 3)
        prev = row
        rows.append(row)
    for r in rows:
        log('barrido %s' % json.dumps(r))
    kin = {
        'status': 'PROPUESTA - derivada de geometria y datos del proyecto; requiere validacion del rol competente',
        'method': 'cinematica analitica plana (interseccion de circunferencias) impulsada por la longitud del cilindro',
        'drivers': {'extension': 'parametro maestro normalizado 0=retraido (pasamanos abajo), 1=extendido (pasamanos arriba)'},
        'cylinder': {'catalog': name('75:1'), 'bore_in': float(bore_m.group(1)) if bore_m else None,
                     'stroke_in': stroke_in, 'stroke_cm': stroke, 'pin_to_pin_model_cm': L0,
                     'pin_to_pin_min_cm': L_min, 'pin_to_pin_max_cm': L_max, 'extension_in_model': e0,
                     'barrel_inner_cap_s_cm': s_cap_in, 'barrel_inner_head_s_cm': s_head_in,
                     'piston_deduced_cm': piston, 'rod_inner_end_s_cm': rod_inner,
                     'source': 'carrera: nombre de catalogo Parker incluido en el ensamblaje (x7.000); '
                               'posicion: geometria de camisa y vastago (deduccion documentada)'},
        'solver': solver,
        'bodies': bodies,
        'sweep': rows,
        'valid_full_range': ok,
    }
    with open(os.path.join(META, 'kinematics.json'), 'w', encoding='utf-8') as fh:
        json.dump(kin, fh, indent=1, ensure_ascii=False)
    log('kinematics.json escrito; cuerpos: %s' % {b: len(v) for b, v in bodies.items()})
    return kin


if __name__ == '__main__':
    try:
        main()
    finally:
        with open(os.path.join(ROOT, '08_logs', 'kinematics.log'), 'a', encoding='utf-8') as fh:
            fh.write('\n'.join(LOG) + '\n')
