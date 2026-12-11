# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Produccion: pintura de las 30 piezas (una sola vez) -> 3MF por pieza + 3MF del conjunto armado.
import sys, os, json, re, glob, time, pickle
import numpy as np
sys.path.insert(0, 'scripts')
from multiprocessing import Pool

OVERRIDES = {"enable_prime_tower": "0", "mmu_segmented_region_max_width": "1"}
OUT = 'deliver'
from colormodel import RED_BANDS
RANGES = [(a, b, 2, 0.2) for a, b in RED_BANDS]   # rojo = capa completa (modificador de rango de altura, filamento F2)


def names():
    ns = [os.path.basename(p)[:-4] for p in glob.glob('stl/*.stl')]
    return sorted(ns, key=lambda s: (int(re.search(r'c(\d+)', s).group(1)), int(re.search(r'r(\d+)', s).group(1))))


def paint_one(name):
    from build_piece import load_piece, best_rotation, placement, Z_LIFT
    from paint import paint_faces
    t0 = time.time()
    V, F = load_piece(name)
    paint, nref = paint_faces(V.astype(np.float64), F)
    m, th, w, h = best_rotation(V)
    M = placement(V, th)
    M[np.abs(M) < 1e-12] = 0.0
    A = np.eye(4); A[2, 3] = Z_LIFT
    rec = dict(name=name, V=V, F=F, paint=paint, M=M, A=A, refined=nref, rot=th, fit_w=w, fit_h=h, margin=m,
               seconds=time.time() - t0)
    pickle.dump(rec, open('cache/%s.pkl' % name, 'wb'))
    return name, round(time.time() - t0, 1)


def write_one(name):
    from write3mf import write_project
    rec = pickle.load(open('cache/%s.pkl' % name, 'rb'))
    thumb = None
    tp = 'an/thumbs/%s.png' % name
    if os.path.exists(tp):
        thumb = open(tp, 'rb').read()
    write_project('%s/3MF_POR_PIEZA/%s.3mf' % (OUT, name),
                  [dict(name=name, V=rec['V'], F=rec['F'], paint=rec['paint'], M=rec['M'], A=rec['A'])],
                  settings_overrides=OVERRIDES, thumbnail_png=thumb, title=name, ranges=RANGES, range_id_mode='idx')
    return name


if __name__ == '__main__':
    step = sys.argv[1]
    os.makedirs('cache', exist_ok=True)
    os.makedirs(OUT + '/3MF_POR_PIEZA', exist_ok=True)
    os.makedirs(OUT + '/ENSAMBLAJE', exist_ok=True)
    ns = names()
    if step == 'paint':
        with Pool(8) as p:
            for r in p.imap_unordered(paint_one, ns):
                print(*r, flush=True)
    elif step == 'write':
        with Pool(6) as p:
            for r in p.imap_unordered(write_one, ns):
                print('3MF', r, flush=True)
    elif step == 'assembly':
        from write3mf import write_project
        objs = []
        for n in ns:
            rec = pickle.load(open('cache/%s.pkl' % n, 'rb'))
            objs.append(dict(name=n, V=rec['V'], F=rec['F'], paint=rec['paint'], M=rec['A'], A=rec['A']))
        write_project(OUT + '/ENSAMBLAJE/MAQUETA_1906_ENSAMBLADA.3mf', objs, settings_overrides=OVERRIDES,
                      title='MAQUETA 1906 - conjunto armado (30 piezas)', ranges=RANGES, range_id_mode='idx')
        print('assembly ok')
