# -*- coding: utf-8 -*-
"""Cuanto cuesta la capa de realismo, y donde."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas, realismo as mod_real, suavizado as mod_su
from processing import esclusas, parser

r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
esclusas.cargar()
print(u"%d pistas, %d puntos en total" % (len(ps), sum(len(p) for p in ps)))

# --- coste del suavizado solo ---
for p in ps:
    p._suave = None
t0 = time.perf_counter()
for p in ps:
    ficha = (r.vessels or {}).get(p.clave)
    base = mod_su.calcular(p, mod_su.Ajuste())
t_suave = time.perf_counter() - t0
print(u"suavizado de todas las pistas     : %6.2f s" % t_suave)

# --- coste de la capa de realismo ---
grande = max(ps, key=len)
ficha = (r.vessels or {}).get(grande.clave)
base = mod_su.calcular(grande, mod_su.Ajuste())
t0 = time.perf_counter()
salida = mod_real.vista(grande, base, ficha, True)
t_real = time.perf_counter() - t0
print(u"capa de realismo, pista de %6d : %6.2f s   (%.0f us por punto)"
      % (len(grande), t_real, 1e6 * t_real / max(1, len(grande))))
print(u"   %s" % salida.resumen())

# --- segunda llamada: debe venir de la cache ---
t0 = time.perf_counter()
mod_real.vista(grande, base, ficha, True)
print(u"segunda llamada (cache)           : %6.4f s" % (time.perf_counter()-t0))

# --- coste sobre TODAS las pistas ---
t0 = time.perf_counter()
total_puntos = 0
for p in ps:
    f = (r.vessels or {}).get(p.clave)
    b = mod_su.vista(p, mod_su.Ajuste(), f)
    total_puntos += len(p)
t_todas = time.perf_counter() - t0
print(u"todas las pistas por vista()      : %6.2f s  (%d puntos)"
      % (t_todas, total_puntos))
