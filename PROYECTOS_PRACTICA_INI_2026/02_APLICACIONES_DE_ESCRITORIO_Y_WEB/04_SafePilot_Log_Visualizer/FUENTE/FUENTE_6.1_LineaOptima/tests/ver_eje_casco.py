# -*- coding: utf-8 -*-
"""Donde cae el EJE DEL CASCO respecto al eje de la camara, con cada hipotesis."""
import math, os, sys, statistics
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas, suavizado as mod_su
from mapview.proyeccion import de_mercator
from processing import parser, esclusas

r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
pista = max([p for p in ps if p.origen == "propio"] or ps, key=len)
ficha = (r.vessels or {}).get(pista.clave) or {}
manga = float(ficha.get("Beam_m") or 0)
babor = float(ficha.get("Dim_Port_m") or 0)
estribor = float(ficha.get("Dim_Starboard_m") or 0)
print(u"%s   manga %.1f   babor %.2f  estribor %.2f" % (pista.etiqueta, manga, babor, estribor))
# descentramiento declarado: del punto GPS al eje del casco, positivo a estribor
decl = (estribor - babor) / 2.0
print(u"descentramiento declarado del eje del casco: %+.2f m" % decl)

serie = mod_su.rumbos(pista, ficha, mod_su.Ajuste(), True)
esclusas.cargar()
antena, centrado, declarado = [], [], []
for i in range(len(pista)):
    lat, lon = de_mercator(pista.mx[i], pista.my[i])
    c = esclusas.camara_en(lat, lon, 5.0)
    if c is None:
        continue
    rumbo = serie[i] if i < len(serie) else None
    if rumbo is None:
        continue
    _l, t = c.coordenadas_locales(lat, lon)
    antena.append(t)
    # El eje del casco esta a `decl` metros a estribor del GPS, girado segun el rumbo.
    # Componente de traves respecto al eje de la camara:
    ang = math.radians(rumbo - c.rumbo_deg)
    centrado.append(t)                       # hipotesis: antena centrada
    declarado.append(t + decl * math.cos(ang))
def resumen(v, etiqueta):
    if not v: 
        print(u"   %-34s sin datos" % etiqueta); return
    a = [abs(x) for x in v]
    print(u"   %-34s mediana %+7.2f m   |mediana| %6.2f   max %6.2f"
          % (etiqueta, statistics.median(v), statistics.median(a), max(a)))
print(u"muestras dentro de camara: %d" % len(antena))
resumen(antena, u"punto GPS (antena)")
resumen(declarado, u"eje del casco con el dato declarado")
