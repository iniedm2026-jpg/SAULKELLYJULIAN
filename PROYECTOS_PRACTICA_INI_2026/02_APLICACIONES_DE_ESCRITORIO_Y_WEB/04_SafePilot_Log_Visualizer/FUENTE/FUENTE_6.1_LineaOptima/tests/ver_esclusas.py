# -*- coding: utf-8 -*-
"""Camaras extraidas de la cartografia y donde cae un punto dado."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from processing import esclusas

GEO = (r"C:\Users\FABLAB\Downloads\LOG A CSV\SafePilot_Lista_Para_Entregar"
       r"\Fuentes_del_mapa\datos_render.geojson.gz")
c = esclusas.cargar(GEO)
print(u"cámaras encontradas: %d" % len(c))
for x in sorted(c, key=lambda k: k.lat, reverse=True):
    print(u"   %-26s %7.1f x %5.1f m  rumbo %5.1f  centro %.6f, %.6f"
          % (x.nombre[:26], x.largo_m, x.ancho_m, x.rumbo_deg, x.lat, x.lon))

LAT, LON = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 \
    else (8.998739, -79.591936)
print()
print(u"punto: %.6f, %.6f" % (LAT, LON))
print(u"cae en: %s" % esclusas.camara_en(LAT, LON, margen_m=30.0))
for x in c:
    largo, trav = x.coordenadas_locales(LAT, LON)
    if abs(largo) < x.largo_m / 2 + 300 and abs(trav) < 300:
        print(u"   %-26s  a lo largo %8.1f m   de través %7.2f m  "
              u"(media anchura %.1f m)"
              % (x.nombre[:26], largo, trav, x.ancho_m / 2))
