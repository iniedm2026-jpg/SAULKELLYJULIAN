#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
analyze_chamber.py — Análisis geométrico de una recámara a partir de una nube de puntos .PTS

Determina, con respecto a un modelo ideal de paredes paralelas separadas W (55.000 m por defecto):
paredes reales, desviaciones perpendiculares, sistema de defensas (defensas fijas, elementos en la
línea de agua, elementos verticales) e irregularidades, protuberancias individuales (ID, coordenadas,
intrusión), luz libre W(Y,Z) operable / sin elementos en línea de agua / entre paramentos, mínimos por
tramo y global, secciones cada N m y críticas, mapas, modelos 3D (STL/PLY/OBJ/GLB), visor 3D HTML,
reporte técnico (HTML/PDF, CSV/XLSX) y verificación de que cada archivo de salida se puede abrir.
Con --barrido-completo analiza toda la recámara como un solo bloque; con --solo-concreto omite las
defensas y los elementos adosados (solo la pared de concreto) y genera VISOR_BARRIDO_CONCRETO.html.

Uso:
    python analyze_chamber.py archivo.pts
    python analyze_chamber.py archivo.pts --ideal-width 55 --station-spacing 5 --slice-thickness 0.25 \
        --output ./RESULTADOS_RECAMARA
    python analyze_chamber.py archivo.pts --barrido-completo --solo-concreto --output ./Barrido_Completo

El archivo .PTS nunca se modifica. Ver --help para todos los parámetros.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2). Uso interno ACP: los resultados son apoyo
técnico y requieren validación por el rol competente.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
import time
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# NaN intencionales (celdas/tramos NO DATA): se silencian solo estos avisos esperables de numpy
warnings.filterwarnings("ignore", message="Mean of empty slice")
warnings.filterwarnings("ignore", message="All-NaN slice encountered")
warnings.filterwarnings("ignore", message="All-NaN axis encountered")

from chamber import __version__  # noqa: E402
from chamber import pipeline as PL  # noqa: E402
from chamber import outputs as OUT  # noqa: E402
from chamber import util as U  # noqa: E402


def build_parser():
    ap = argparse.ArgumentParser(
        description="Análisis geométrico de recámaras desde nubes de puntos .PTS (Contenido elaborado con apoyo de IA, "
                    "TD-NCI-013 num. 5.2)")
    ap.add_argument("pts", help="archivo .PTS (ASCII)")
    ap.add_argument("--ideal-width", type=float, default=55.0, help="separación ideal entre caras interiores (m) [55]")
    ap.add_argument("--station-spacing", type=float, default=5.0, help="espaciado de secciones/tramos (m) [5]")
    ap.add_argument("--slice-thickness", type=float, default=None,
                    help="SEMIANCHO de la ventana de cada sección, Y ± valor (m); por defecto automático según densidad")
    ap.add_argument("--output", default=None,
                    help="carpeta de resultados [./RESULTADOS_RECAMARA; con --barrido-completo: ./Barrido_Completo]")
    ap.add_argument("--station-origin", type=float, default=0.0,
                    help="estación oficial (m) asignada a Y = 0; p. ej. 7660 para 7K+660 [0 = estación local]")
    ap.add_argument("--station-style", choices=["plus", "k"], default="plus",
                    help="formato de estación: 'plus' = 0+005, 'k' = 0K+005 [plus]")
    ap.add_argument("--y-direction", choices=["S", "N", "E", "W"], default="S",
                    help="sentido de +Y (define izquierda/derecha); por defecto S, como el croquis (S arriba) [S]")
    ap.add_argument("--registration", choices=["auto", "none", "force"], default="auto",
                    help="corrección del registro entre márgenes: auto (solo si es inconsistente), none, force [auto]")
    ap.add_argument("--k-sigma", type=float, default=3.0, help="tolerancia = k·σ del ruido local [3]")
    ap.add_argument("--min-points", type=int, default=4, help="puntos mínimos sobre tolerancia por protuberancia [4]")
    ap.add_argument("--split-ratio", type=float, default=0.30,
                    help="prominencia relativa para separar salientes contiguos [0.30]")
    ap.add_argument("--cell", type=float, default=None, help="celda de la rejilla (m); por defecto automática")
    ap.add_argument("--in-band", type=float, default=2.5, help="alcance hacia el interior de la banda de pared (m) [2.5]")
    ap.add_argument("--out-band", type=float, default=1.0, help="alcance hacia el exterior de la banda de pared (m) [1.0]")
    ap.add_argument("--relief", type=float, nargs="+", default=[5.0, 10.0],
                    help="factores de exageración visual del relieve [5 10]")
    ap.add_argument("--max-critical-sections", type=int, default=150, help="máximo de secciones críticas [150]")
    ap.add_argument("--fender-min-relief", type=float, default=0.10,
                    help="relieve mínimo (m) de una banda horizontal para considerarla del sistema de defensas [0.10]")
    ap.add_argument("--fender-ztol", type=float, default=0.10,
                    help="tolerancia de cota (m) para emparejar líneas de defensa entre paredes [0.10]")
    ap.add_argument("--barrido-completo", "--sweep", dest="sweep", action="store_true",
                    help="BARRIDO COMPLETO: analiza toda la recámara como un solo bloque (una sección de barrido con todos "
                         "los puntos, un solo tramo de luz libre y envolvente por cota) en lugar de secciones y tramos "
                         "cada --station-spacing m")
    ap.add_argument("--solo-concreto", "--concrete-only", dest="concrete_only", action="store_true",
                    help="SOLO PARED DE CONCRETO: omite el sistema de defensas (defensa fija, defensas en la línea de agua, "
                         "elementos horizontales y verticales) y los elementos adosados; protuberancias, luz libre y barrido "
                         "solo con la cara de concreto; genera VISOR_BARRIDO_CONCRETO.html")
    ap.add_argument("--attach-relief", type=float, default=0.10,
                    help="solo concreto: relieve (m) de los núcleos de elementos adosados [0.10]")
    ap.add_argument("--attach-relief-lo", type=float, default=0.05,
                    help="solo concreto: relieve (m) de bordes/herrajes conectados a un elemento [0.05]")
    ap.add_argument("--attach-relief-big", type=float, default=0.15,
                    help="solo concreto: relieve (m) ajeno al concreto, omitido sin otra condición [0.15]")
    ap.add_argument("--revalidate", action="store_true", help="recalcular la validación aunque exista")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    if not os.path.exists(args.pts):
        print(f"No existe el archivo: {args.pts}")
        return 2
    U.STATION_STYLE = args.station_style
    if args.output is None:
        args.output = "./Barrido_Completo" if args.sweep else "./RESULTADOS_RECAMARA"
    P = PL.Params(ideal_width=args.ideal_width, station_spacing=args.station_spacing,
                  slice_thickness=args.slice_thickness, output=os.path.abspath(args.output),
                  station_origin=args.station_origin, y_direction=args.y_direction, registration=args.registration,
                  k_sigma=args.k_sigma, min_points=args.min_points, split_ratio=args.split_ratio, cell=args.cell,
                  in_band=args.in_band, out_band=args.out_band, relief_factors=tuple(args.relief),
                  max_critical_sections=args.max_critical_sections, revalidate=args.revalidate,
                  fender_min_relief=args.fender_min_relief, fender_ztol=args.fender_ztol, sweep=args.sweep,
                  concrete_only=args.concrete_only, attach_relief=args.attach_relief,
                  attach_relief_lo=args.attach_relief_lo, attach_relief_big=args.attach_relief_big)
    D = PL.output_dirs(P.output, sweep=P.sweep)
    # archivos temporales SIEMPRE dentro de la carpeta de resultados (no en la unidad del sistema)
    tmp = os.path.join(P.output, "_tmp")
    os.makedirs(tmp, exist_ok=True)
    tempfile.tempdir = tmp
    os.environ["TMP"] = os.environ["TEMP"] = tmp
    log = U.Logger(os.path.join(D["rep"], "run_log.txt"), mode="w")     # un registro por corrida
    cmd = "python " + " ".join([os.path.basename(sys.argv[0])] + [f'"{a}"' if " " in a else a for a in sys.argv[1:]])
    log(f"analyze_chamber.py v{__version__} — {time.strftime('%Y-%m-%d %H:%M:%S')}")
    log(f"Comando: {cmd}")
    log(f"Parámetros: {P.as_dict()}")
    t0 = time.time()
    pc = PL.stage_load(os.path.abspath(args.pts), P, D, log)
    val = PL.stage_validate(pc, P, D, log)
    geo, WP = PL.stage_geometry(pc, P, D, log)
    noise = PL.stage_noise(WP, geo, P, log)
    G = PL.stage_grids(WP, geo, noise, P, log)
    PR = PL.stage_protrusions(WP, geo, G, P, log)
    if P.concrete_only:
        PL.stage_concrete_only(WP, geo, G, PR, P, log)
    CL = PL.stage_clearance(G, PR, geo, P, log)
    res = OUT.all_outputs(pc, os.path.abspath(args.pts), P, D, log, val, geo, WP, noise, G, PR, CL, cmdline=cmd)
    log("")
    for line in res["summary"].splitlines():
        log(line)
    ver = res.get("verification") or []
    nbad = sum(r["Estado"] == "FALLA" for r in ver)
    log(f"Verificación de archivos: {sum(r['Estado'] == 'OK' for r in ver)} de {len(ver)} abren correctamente"
        + (f"; {nbad} con FALLA (ver 07_REPORTE/VERIFICACION_ARCHIVOS.txt)" if nbad else ""))
    log(f"Terminado en {time.time() - t0:.0f} s. Resultados en {P.output}")
    log.close()
    shutil.rmtree(tmp, ignore_errors=True)
    return 0 if nbad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
