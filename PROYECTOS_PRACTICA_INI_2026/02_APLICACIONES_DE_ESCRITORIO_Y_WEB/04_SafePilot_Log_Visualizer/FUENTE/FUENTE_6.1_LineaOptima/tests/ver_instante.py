# -*- coding: utf-8 -*-
"""Que ocurre en el instante y la posicion de una captura."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas, orientacion as mod_or, suavizado as mod_su
from mapview.proyeccion import de_mercator
from processing import parser, esclusas

GEO = (r"C:\Users\FABLAB\Downloads\LOG A CSV\SafePilot_Lista_Para_Entregar"
       r"\Fuentes_del_mapa\datos_render.geojson.gz")
ruta, LAT, LON = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])

r = parser.parse_log_file(ruta, parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
pista = max([p for p in ps if p.origen == "propio"] or ps, key=len)
ficha = (r.vessels or {}).get(pista.clave) or {}
print(u"%s  (%d muestras)" % (pista.etiqueta, len(pista)))

# muestra mas cercana a la posicion de la captura
mejor, dmin = None, 1e18
for i in range(len(pista)):
    la, lo = de_mercator(pista.mx[i], pista.my[i])
    d = (la - LAT) ** 2 + (lo - LON) ** 2
    if d < dmin:
        mejor, dmin = i, d
i = mejor
la, lo = de_mercator(pista.mx[i], pista.my[i])
print(u"muestra %d  %s  lat %.6f lon %.6f  (a %.1f m de la captura)"
      % (i, pista.momentos[i], la, lo,
         math.hypot((la-LAT)*111320, (lo-LON)*111320*math.cos(math.radians(LAT)))))

o = mod_or.resolver(pista.filas[i], ficha, pista, i)
print()
print(u"heading bruto       : %s" % o.heading_bruto)
print(u"correccion montaje  : %s" % o.correccion)
print(u"heading corregido   : %s" % o.heading_corregido)
print(u"COG                 : %s" % o.cog)
print(u"bearing trayectoria : %s" % mod_or.bearing_de(pista, i))
print(u"via elegida         : %s" % o.fuente)
print(u"ANGULO DIBUJADO     : %s" % o.rumbo)

# rumbo suavizado, que es el que usa el casco
serie = mod_su.rumbos(pista, ficha, mod_su.Ajuste(), True)
print(u"angulo suavizado    : %s" % (serie[i] if i < len(serie) else None))

esclusas.cargar(GEO)
c = min(esclusas.cargar(), key=lambda k: abs(k.coordenadas_locales(la, lo)[1]))
largo, trav = c.coordenadas_locales(la, lo)
print()
print(u"camara mas cercana  : %s  rumbo del eje %.1f" % (c.nombre, c.rumbo_deg))
print(u"   a lo largo %8.1f m   de traves %8.2f m" % (largo, trav))
dif = ((o.rumbo - c.rumbo_deg + 180) % 360) - 180 if o.rumbo is not None else None
print(u"   diferencia entre el angulo dibujado y el eje: %s grados"
      % (round(dif, 1) if dif is not None else None))
