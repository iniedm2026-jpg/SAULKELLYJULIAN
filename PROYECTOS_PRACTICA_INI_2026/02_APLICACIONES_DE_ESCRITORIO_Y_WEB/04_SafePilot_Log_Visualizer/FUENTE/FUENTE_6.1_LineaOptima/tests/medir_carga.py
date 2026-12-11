# -*- coding: utf-8 -*-
"""Cuanto tarda cada etapa de abrir un registro grande."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from processing import parser

ruta = sys.argv[1]
mb = os.path.getsize(ruta) / 1e6
print(u"%s  (%.0f MB)" % (os.path.basename(ruta), mb))
t0 = time.perf_counter()
r = parser.parse_log_file(ruta, parser.ParseOptions())
t = time.perf_counter() - t0
print(u"analisis            : %7.1f s   (%.1f MB/s)" % (t, mb / t))
print(u"filas               : nav %d  ais %d  eventos %d  buques %d"
      % (len(r.navigation), len(r.ais), len(r.events), len(r.vessels)))

from mapview import pistas as mod_pistas, suavizado as mod_su
t0 = time.perf_counter()
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
print(u"construir pistas    : %7.1f s   (%d pistas, %d puntos)"
      % (time.perf_counter() - t0, len(ps), sum(len(p) for p in ps)))

from processing import esclusas
esclusas.cargar()
t0 = time.perf_counter()
for p in ps:
    mod_su.vista(p, mod_su.Ajuste(), (r.vessels or {}).get(p.clave))
print(u"preparar el dibujo  : %7.1f s   (suavizado + capa de realismo)"
      % (time.perf_counter() - t0))
