# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Produccion v3: pintura (franjas rojas visibles + zonas locales) de las 30 piezas -> 3MF por pieza + ensamblaje.
import sys, os, re, glob, time, pickle, json
import numpy as np
sys.path.insert(0, 'scripts')
from multiprocessing import Pool

OVERRIDES = {"enable_prime_tower": "0", "mmu_segmented_region_max_width": "1",
             "top_color_penetration_layers": "1", "bottom_color_penetration_layers": "1"}
OUT = 'deliver3'
CACHE = 'cache3'


def names():
    ns = [os.path.basename(p)[:-4] for p in glob.glob('stl/*.stl')]
    return sorted(ns, key=lambda s: (int(re.search(r'c(\d+)', s).group(1)), int(re.search(r'r(\d+)', s).group(1))))


def ranges():
    from colormodel import RED_BANDS
    return [(a, b, 2, 0.2) for a, b in RED_BANDS]


def paint_one(name):
    from build3 import paint_piece
    rec = paint_piece(name, CACHE)
    return name, round(rec['seconds'], 1), rec['chars']


def write_one(name):
    from write3mf import write_project
    rec = pickle.load(open('%s/%s.pkl' % (CACHE, name), 'rb'))
    tp = 'an/thumbs3/%s.png' % name
    thumb = open(tp, 'rb').read() if os.path.exists(tp) else None
    write_project('%s/3MF_POR_PIEZA/%s.3mf' % (OUT, name),
                  [dict(name=name, V=rec['V'], F=rec['F'], paint=rec['paint'], M=rec['M'], A=rec['A'])],
                  settings_overrides=OVERRIDES, thumbnail_png=thumb, title=name, ranges=ranges(), range_id_mode='idx')
    return name


if __name__ == '__main__':
    step = sys.argv[1]
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(OUT + '/3MF_POR_PIEZA', exist_ok=True); os.makedirs(OUT + '/ENSAMBLAJE', exist_ok=True)
    ns = names()
    if step == 'paint':
        todo = [n for n in ns if not os.path.exists('%s/%s.pkl' % (CACHE, n))]
        with Pool(8) as p:
            for r in p.imap_unordered(paint_one, todo):
                print(*r, flush=True)
    elif step == 'write':
        with Pool(6) as p:
            for r in p.imap_unordered(write_one, ns):
                print('3MF', r, flush=True)
    elif step == 'assembly':
        from write3mf import write_project
        objs = []
        for n in ns:
            rec = pickle.load(open('%s/%s.pkl' % (CACHE, n), 'rb'))
            objs.append(dict(name=n, V=rec['V'], F=rec['F'], paint=rec['paint'], M=rec['A'], A=rec['A']))
        write_project(OUT + '/ENSAMBLAJE/MAQUETA_1906_ENSAMBLADA.3mf', objs, settings_overrides=OVERRIDES,
                      title='MAQUETA 1906 - conjunto armado (30 piezas)', ranges=ranges(), range_id_mode='idx')
        print('assembly ok')
