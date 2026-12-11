# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# v3: proyecto 3MF por pieza = geometria original + franjas rojas PINTADAS (visibles en Bambu Studio)
#     + rangos de altura con filamento F2 (capa completa al laminar) + zonas locales azul/verde.
import sys, os, json, time, pickle
import numpy as np
sys.path.insert(0, 'scripts')
from build_piece import load_piece, best_rotation, placement, Z_LIFT
from paint3 import paint_faces
from write3mf import write_project
from colormodel import RED_BANDS

OVERRIDES = {"enable_prime_tower": "0", "mmu_segmented_region_max_width": "1"}
import os
# Rangos de altura: franja = filamento F2 en toda la capa; penetracion del color superior/inferior = 1 capa dentro de la
# franja y en el milimetro superior (evita que el color pintado se propague a capas vecinas). Fuera, el perfil (5/3).
PEN = {'top_color_penetration_layers': '1', 'bottom_color_penetration_layers': '1'}
RANGES = []
for a, b in RED_BANDS:
    RANGES.append((a, b, 2, 0.2, dict(PEN)))
    RANGES.append((b, b + 1.0, 0, 0.2, dict(PEN)))


def paint_piece(name, cache_dir='cache3'):
    os.makedirs(cache_dir, exist_ok=True)
    t0 = time.time()
    V, F = load_piece(name)
    paint, nref = paint_faces(V.astype(np.float64), F)
    m, th, w, h = best_rotation(V)
    M = placement(V, th); M[np.abs(M) < 1e-12] = 0.0
    A = np.eye(4); A[2, 3] = Z_LIFT
    rec = dict(name=name, V=V, F=F, paint=paint, M=M, A=A, refined=nref, rot=th, fit_w=w, fit_h=h, margin=m,
               seconds=time.time() - t0, chars=sum(len(p) for p in paint))
    pickle.dump(rec, open('%s/%s.pkl' % (cache_dir, name), 'wb'))
    return rec


def write_piece(rec, path, overrides=None, thumb=None):
    write_project(path, [dict(name=rec['name'], V=rec['V'], F=rec['F'], paint=rec['paint'], M=rec['M'], A=rec['A'])],
                  settings_overrides=overrides or OVERRIDES, thumbnail_png=thumb, title=rec['name'], ranges=RANGES, range_id_mode='idx')


if __name__ == '__main__':
    name, out = sys.argv[1], sys.argv[2]
    rec = paint_piece(name, 'cache3_test')
    write_piece(rec, out)
    print(json.dumps(dict(name=name, refined=rec['refined'], chars=rec['chars'], seconds=round(rec['seconds'], 1), margin=round(rec['margin'], 1))))
