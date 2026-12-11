# -*- coding: utf-8 -*-
"""Prueba de rvp.idw.leer_segmentos contra los JSON de referencia generados con FreeCAD.

Lee todos los .idw de una carpeta en un solo proceso (sin FreeCAD) y compara cada resultado con su
JSON de referencia (conversor_idw/fc_idw_dump.py ejecutado con freecadcmd): igualdad profunda,
floats con tolerancia relativa 1e-9 y las claves 'rest' y 'size' incluidas.

Uso:
    py -3.12 -I pruebas\\probar_idw.py [carpeta_idw] [carpeta_json] [--mapa mapa.tsv] [--inverso]

El JSON de referencia de cada .idw se busca por el mapa NN<TAB>nombre.idw (por defecto
<carpeta_json>\\..\\mapa.tsv) o, si no está en el mapa, como <carpeta_json>\\<nombre>.json.
"""
import argparse
import json
import math
import os
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

_TMP = r'C:\Users\FABLAB\AppData\Local\Temp\claude\D--Proyectos-pr-ctica-JFUMAROLA\4314b184-d93c-435f-ac8b-cc8a2abc6777\scratchpad'
IDW_DEF = os.path.join(_TMP, 'idw_src', 'Planoas CV')
JSON_DEF = os.path.join(_TMP, 'work', 'json')
SEGMENTOS_RENDER = ('DLSheet', 'DlDirectorySegment')   # DLSheet*DL/SM/DC y DlDirectorySegment
REL_TOL = 1e-9
MAX_DIFS = 8


def comparar(a, b, ruta, difs):
    """Añade a difs las diferencias entre a (obtenido) y b (referencia)."""
    if len(difs) >= 1000:
        return
    if isinstance(a, bool) or isinstance(b, bool):
        if type(a) is not type(b) or a != b:
            difs.append((ruta, a, b))
        return
    if isinstance(a, float) and isinstance(b, float):
        if math.isnan(a) and math.isnan(b):
            return
        if not math.isclose(a, b, rel_tol=REL_TOL, abs_tol=0.0):
            difs.append((ruta, a, b))
        return
    if type(a) is not type(b):
        difs.append((ruta, a, b))
        return
    if isinstance(a, dict):
        for k in b:
            if k not in a:
                difs.append((ruta + [k], '<falta>', b[k]))
        for k in a:
            if k not in b:
                difs.append((ruta + [k], a[k], '<sobra>'))
            else:
                comparar(a[k], b[k], ruta + [k], difs)
        return
    if isinstance(a, list):
        if len(a) != len(b):
            difs.append((ruta + ['len'], len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            comparar(x, y, ruta + [i], difs)
        return
    if a != b:
        difs.append((ruta, a, b))


def corto(v, n=90):
    s = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else repr(v)
    return s if len(s) <= n else s[:n] + '...'


def cargar_mapa(ruta):
    mapa = {}
    if ruta and os.path.isfile(ruta):
        with open(ruta, encoding='utf-8') as f:
            for linea in f:
                partes = linea.rstrip('\r\n').split('\t')
                if len(partes) == 2:
                    mapa[partes[1]] = partes[0]
    return mapa


def listado(carpeta):
    try:
        return sorted(os.listdir(carpeta))
    except OSError:
        return []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('carpeta_idw', nargs='?', default=IDW_DEF)
    ap.add_argument('carpeta_json', nargs='?', default=JSON_DEF)
    ap.add_argument('--mapa', default=None, help='NN<TAB>nombre.idw (por defecto <carpeta_json>/../mapa.tsv)')
    ap.add_argument('--inverso', action='store_true', help='leer los archivos en orden inverso')
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors='replace')
    except (AttributeError, ValueError):
        pass

    mapa =cargar_mapa(args.mapa or os.path.join(os.path.dirname(os.path.abspath(args.carpeta_json)), 'mapa.tsv'))
    archivos = sorted(f for f in os.listdir(args.carpeta_idw) if f.lower().endswith('.idw'))
    if args.inverso:
        archivos.reverse()
    if not archivos:
        print('No hay archivos .idw en', args.carpeta_idw)
        return 2

    antes_idw = listado(args.carpeta_idw)
    antes_cwd = listado(os.getcwd())

    t0 = time.perf_counter()
    from rvp.idw import leer_segmentos
    t_import = time.perf_counter() - t0
    print('rvp.idw importado en %.2f s; FreeCAD en sys.modules antes de leer: %s'
          % (t_import, 'FreeCAD' in sys.modules))

    ok, tiempos, fallos = 0, [], []
    for nombre in archivos:
        nn = mapa.get(nombre)
        ref_path = os.path.join(args.carpeta_json, (nn or os.path.splitext(nombre)[0]) + '.json')
        if not os.path.isfile(ref_path):
            print('%-50s SIN REFERENCIA (%s)' % (nombre[:50], ref_path))
            fallos.append(nombre)
            continue
        # stdout/stderr = None durante la lectura: la app puede no tener consola.
        so, se = sys.stdout, sys.stderr
        sys.stdout = sys.stderr = None
        t = time.perf_counter()
        try:
            res = leer_segmentos(os.path.join(args.carpeta_idw, nombre))
            error = None
        except Exception as ex:
            res, error = None, ex
        finally:
            dt = time.perf_counter() - t
            sys.stdout, sys.stderr = so, se
        tiempos.append(dt)
        if error is not None:
            print('%-50s ERROR %s: %s  (%.2f s)' % (nombre[:50], type(error).__name__, error, dt))
            fallos.append(nombre)
            continue
        with open(ref_path, encoding='utf-8') as f:
            ref = json.load(f)
        difs = []
        comparar(res, ref, [], difs)
        nnodos = sum(len(v) for v in res.values())
        if not difs:
            ok += 1
            exacto = 'exacto' if res == ref else 'con tolerancia'
            print('%-50s OK   %2d segmentos %7d nodos  %6.2f s  (%s)'
                  % (nombre[:50], len(res), nnodos, dt, exacto))
        else:
            fallos.append(nombre)
            segs = sorted({str(d[0][0]) for d in difs if d[0]})
            afecta = [s for s in segs if s.startswith(SEGMENTOS_RENDER)]
            print('%-50s DIF  %d diferencias en %s%s  %6.2f s'
                  % (nombre[:50], len(difs), ', '.join(segs),
                     ' (AFECTA AL RENDERIZADOR: %s)' % ', '.join(afecta) if afecta else '', dt))
            for ruta, a, b in difs[:MAX_DIFS]:
                print('      %s: obtenido %s | referencia %s' % ('/'.join(map(str, ruta)), corto(a), corto(b)))
        del res, ref

    fc = sys.modules.get('FreeCAD')
    es_shim = fc is not None and fc.__name__ == 'rvp.idw.shims.FreeCAD'
    print()
    print('Resultado: %d/%d idénticos a la referencia' % (ok, len(archivos)))
    if tiempos:
        print('Tiempo de lectura: medio %.2f s, mín %.2f s, máx %.2f s, total %.1f s'
              % (sum(tiempos) / len(tiempos), min(tiempos), max(tiempos), sum(tiempos)))
    print('FreeCAD en sys.modules: %s (%s)' % ('shim de rvp.idw' if es_shim else 'NO ES EL SHIM',
                                              getattr(fc, '__file__', fc)))
    sin_cambios = listado(args.carpeta_idw) == antes_idw and listado(os.getcwd()) == antes_cwd
    print('Carpeta de los .idw y directorio actual sin archivos nuevos: %s' % ('sí' if sin_cambios else 'NO'))
    if fallos:
        print('Con diferencias o errores:', ', '.join(fallos))
    return 0 if (ok == len(archivos) and es_shim and sin_cambios) else 1


if __name__ == '__main__':
    sys.exit(main())
