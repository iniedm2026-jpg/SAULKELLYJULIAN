# -*- coding: utf-8 -*-
"""
find_limits.py - Topes mecanicos por CONTACTO (FASE 14/15 + "cuando falten datos").

La carrera del cilindro (catalogo) define el rango maximo. Si antes del fin de carrera una
pieza movil toca la estructura fija, el tope real es ese contacto. Se detecta con una rejilla
de voxeles de 1 cm de la superficie de la estructura fija y muestras de superficie de cada
cuerpo movil, transformadas con el solver analitico. Solo cuentan contactos NUEVOS respecto
a la configuracion original (pasadores en sus alojamientos no se consideran choque).

Actualiza 03_metadata/kinematics.json -> 'limits'.
"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import geom  # noqa: E402

ROOT = geom.ROOT
sys.path.insert(0, os.path.join(ROOT, '04_blender'))
import kinematics as KIN  # noqa: E402

VOX = 1.0
LOG = []


def log(m):
    line = '%s %s' % (time.strftime('%H:%M:%S'), m)
    LOG.append(line)
    print(line, flush=True)


def surface_samples(P, F, spacing):
    """Muestras sobre la superficie de triangulos (vertices + puntos interiores segun area)."""
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = np.clip(np.ceil(area / (spacing * spacing)).astype(int), 1, 400)
    rep = np.repeat(np.arange(len(F)), n)
    r1 = np.sqrt(np.random.rand(len(rep)))
    r2 = np.random.rand(len(rep))
    pts = (1 - r1)[:, None] * a[rep] + (r1 * (1 - r2))[:, None] * b[rep] + (r1 * r2)[:, None] * c[rep]
    return np.concatenate([P, pts])


def main():
    np.random.seed(7)
    M = geom.Model()
    K = json.load(open(os.path.join(geom.META, 'kinematics.json'), encoding='utf-8'))
    mech = KIN.Mechanism(K['solver'])
    body_of = {}
    for b, lst in K['bodies'].items():
        for m in lst:
            body_of[m['key']] = b
    lo = np.array([-70.0, -70.0, -1000.0])
    hi = np.array([70.0, 110.0, 420.0])
    shape = np.ceil((hi - lo) / VOX).astype(int)
    owner = np.full(shape, -1, dtype=np.int16)
    fixed_keys = [k for k, b in body_of.items() if b == 'FIXED']
    for i, k in enumerate(fixed_keys):
        P, N, F = M.world_geometry(k, True)
        if not len(P):
            continue
        S = surface_samples(P, F, 0.7)
        S = S[np.all((S >= lo) & (S < hi), axis=1)]
        ijk = ((S - lo) / VOX).astype(int)
        owner[ijk[:, 0], ijk[:, 1], ijk[:, 2]] = i
    log('voxeles fijos ocupados: %d' % int((owner >= 0).sum()))

    moving = {}
    for k, b in body_of.items():
        if b == 'FIXED':
            continue
        P, N, F = M.world_geometry(k, True)
        if not len(P):
            continue
        S = surface_samples(P, F, 1.0)
        moving.setdefault(b, []).append(S)
    moving = {b: np.concatenate(v) for b, v in moving.items()}

    def transform(S, st, b):
        ang, c, t = mech.body_motion(st, b)
        u, v = S[:, 2] - c[0], S[:, 1] - c[1]
        cs, sn = math.cos(ang), math.sin(ang)
        out = S.copy()
        out[:, 2] = c[0] + cs * u - sn * v + t[0]
        out[:, 1] = c[1] + sn * u + cs * v + t[1]
        return out

    def hits(st):
        res = {}
        for b, S in moving.items():
            T = transform(S, st, b)
            ok = np.all((T >= lo) & (T < hi), axis=1)
            ijk = ((T[ok] - lo) / VOX).astype(int)
            own = owner[ijk[:, 0], ijk[:, 1], ijk[:, 2]]
            res[b] = own[own >= 0]
        return res

    e0 = K['solver']['e0']
    base = hits(mech.solve(e0))
    base_cnt = {b: len(v) for b, v in base.items()}
    base_set = {b: set(np.unique(v).tolist()) for b, v in base.items()}
    log('contactos en la configuracion original (pasadores/alojamientos): %s' % base_cnt)

    def scan(direction):
        mech._last = mech.solve(e0)
        e = e0
        step = 0.0025
        hist = []
        while True:
            e2 = e + direction * step
            if e2 < 0 or e2 > 1:
                return None, hist
            st = mech.solve(e2)
            if st is None:
                return ('singularidad', e2), hist
            h = hits(st)
            new = {}
            for b, v in h.items():
                extra = len(v) - base_cnt.get(b, 0)
                if extra > 25:
                    who = np.bincount(v, minlength=len(fixed_keys))
                    wb = np.bincount(base[b], minlength=len(fixed_keys)) if len(base[b]) else np.zeros_like(who)
                    diff = who - wb
                    j = int(np.argmax(diff))
                    if diff[j] > 25:
                        new[b] = (fixed_keys[j], int(diff[j]))
            hist.append((round(e2, 4), {b: x for b, x in new.items()}))
            if new:
                return ('contacto', e2, new), hist
            e = e2

    lim_lo, _ = scan(-1)
    lim_hi, _ = scan(+1)
    idx = M.index

    def desc(lim):
        if lim is None:
            return None
        if lim[0] == 'singularidad':
            return {'type': 'singularity', 'extension': lim[1]}
        return {'type': 'contact', 'extension_at_contact': lim[1],
                'contacts': [{'moving_body': b, 'fixed_key': k, 'fixed_name': idx[k]['name'], 'samples': n}
                             for b, (k, n) in lim[2].items()]}
    L = {'lower': desc(lim_lo), 'upper': desc(lim_hi), 'voxel_cm': VOX,
         'method': 'rejilla de voxeles de superficie de la estructura fija + muestras de superficie de cuerpos moviles'}
    # rango util del parametro maestro
    e_lo = 0.0 if lim_lo is None else max(0.0, (lim_lo[1] if lim_lo[0] == 'singularidad' else lim_lo[1]) + 0.0025)
    e_hi = 1.0 if lim_hi is None else min(1.0, lim_hi[1] - 0.0025)
    L['usable_cylinder_extension'] = [round(e_lo, 4), round(e_hi, 4)]
    L['usable_L_cm'] = [mech.length(e_lo), mech.length(e_hi)]
    log('limite inferior: %s' % json.dumps(L['lower'], ensure_ascii=False))
    log('limite superior: %s' % json.dumps(L['upper'], ensure_ascii=False))
    log('rango util de extension del cilindro: %s  (L = %.3f .. %.3f cm)' % (L['usable_cylinder_extension'], *L['usable_L_cm']))
    K['limits'] = L
    with open(os.path.join(geom.META, 'kinematics.json'), 'w', encoding='utf-8') as fh:
        json.dump(K, fh, indent=1, ensure_ascii=False)


if __name__ == '__main__':
    try:
        main()
    finally:
        with open(os.path.join(ROOT, '08_logs', 'kinematics.log'), 'a', encoding='utf-8') as fh:
            fh.write('\n'.join(LOG) + '\n')
