# -*- coding: utf-8 -*-
"""common.py - rutas y conversion de sistemas de coordenadas Inventor -> Blender.

SISTEMA DE COORDENADAS (FASE 9), verificado con la geometria:
  Inventor (cache OGS): unidades cm, eje Y vertical (altura del barandal ~ +89 cm en Y),
                        Z = eje largo de la pasarela (~20 m), X = ancho. Dextrogiro.
  Blender:              unidades m, eje Z vertical, dextrogiro.
  Conversion:           p_blender = C * (p_inventor * 0.01),  C = rotacion +90 grados en X
                        (x, y, z) -> (x, -z, y). det(C)=+1 -> no invierte la quiralidad.
  glTF (web):           el exportador de Blender aplica la conversion inversa (Y arriba), por lo que
                        las coordenadas web coinciden con las de Inventor en metros.
"""
import json
import os

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(ROOT, '02_cad_export')
META = os.path.join(ROOT, '03_metadata')
BLEND = os.path.join(ROOT, '04_blender')
GLB = os.path.join(ROOT, '05_glb')
TESTS = os.path.join(ROOT, '07_tests')
LOGS = os.path.join(ROOT, '08_logs')

CM_TO_M = 0.01
C = Matrix(((1, 0, 0, 0),
            (0, 0, -1, 0),
            (0, 1, 0, 0),
            (0, 0, 0, 1)))


def load_json(*parts):
    with open(os.path.join(*parts), encoding='utf-8') as fh:
        return json.load(fh)


def save_json(obj, *parts):
    p = os.path.join(*parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, indent=1, ensure_ascii=False)


def inv_matrix_to_blender(m_rows):
    """Matriz 4x4 (filas, cm, coordenadas Inventor) -> Matrix mundo Blender (m, Z arriba)."""
    M = Matrix([list(r) for r in m_rows])
    M.translation = M.translation * CM_TO_M
    return C @ M


def inv_point_to_blender(p):
    return C @ (Vector(p) * CM_TO_M)


def inv_dir_to_blender(d):
    return (C.to_3x3() @ Vector(d)).normalized()


class Logger(object):
    def __init__(self, name):
        self.path = os.path.join(LOGS, name)
        self.lines = []

    def __call__(self, msg):
        import time
        line = '%s %s' % (time.strftime('%H:%M:%S'), msg)
        print(line, flush=True)
        self.lines.append(line)

    def flush(self):
        with open(self.path, 'a', encoding='utf-8') as fh:
            fh.write('\n'.join(self.lines) + '\n')
        self.lines = []
