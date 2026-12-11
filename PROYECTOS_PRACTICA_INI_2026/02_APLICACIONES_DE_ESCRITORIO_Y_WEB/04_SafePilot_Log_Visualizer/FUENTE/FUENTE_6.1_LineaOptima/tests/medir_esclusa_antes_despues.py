# -*- coding: utf-8 -*-
"""Cuanto se aparta el casco del eje de la camara, antes y despues."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas, casco as mod_casco
from mapview.proyeccion import de_mercator
from processing import parser, esclusas

r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
pista = max([p for p in ps if p.origen == "propio"] or ps, key=len)
ficha = (r.vessels or {}).get(pista.clave) or {}
dim = mod_casco.Dimensiones.desde_ficha(ficha)
manga = dim.manga if dim else (ficha.get("Beam_m") or 0)
print(u"%s   manga %.1f m   (%d muestras)" % (pista.etiqueta, manga, len(pista)))
print(u"camaras cargadas: %d" % len(esclusas.cargar()))

dentro = ajustados = 0
antes_max = despues_max = 0.0
desplaz = []
for i in range(len(pista)):
    lat, lon = de_mercator(pista.mx[i], pista.my[i])
    a = esclusas.estabilizar(lat, lon, 0.0, manga)
    if a.camara is None:
        continue
    dentro += 1
    antes_max = max(antes_max, abs(a.traves_original_m))
    despues_max = max(despues_max, abs(a.traves_aplicado_m))
    if a.activo:
        ajustados += 1
        desplaz.append(abs(a.traves_original_m) - abs(a.traves_aplicado_m))

print()
print(u"muestras dentro de una camara : %d" % dentro)
print(u"muestras ajustadas            : %d (%.1f%%)"
      % (ajustados, 100.0 * ajustados / dentro if dentro else 0))
print(u"desvio del eje, maximo  ANTES : %.2f m" % antes_max)
print(u"desvio del eje, maximo DESPUES: %.2f m" % despues_max)
if desplaz:
    print(u"correccion media aplicada     : %.2f m  (maxima %.2f m)"
          % (sum(desplaz)/len(desplaz), max(desplaz)))
print(u"hueco geometrico por banda    : %.2f m + %.1f m de holgura"
      % (max(0.0,(33.53-manga)/2.0), esclusas.HOLGURA_M))
