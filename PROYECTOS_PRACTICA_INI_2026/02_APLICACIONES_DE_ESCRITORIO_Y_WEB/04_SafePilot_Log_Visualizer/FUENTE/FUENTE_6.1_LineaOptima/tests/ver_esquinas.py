# -*- coding: utf-8 -*-
"""Localiza las peores esquinas de la linea dibujada y dice de donde salen."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas, suavizado as mod_su, realismo as mod_real
from mapview.proyeccion import de_mercator
from processing import esclusas, parser

r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
esclusas.cargar()
pista = max([p for p in ps if p.origen == "propio"] or ps, key=len)
ficha = (r.vessels or {}).get(pista.clave) or {}
base = mod_su.calcular(pista, mod_su.Ajuste())
trazo = mod_real.vista(pista, base, ficha, True)
print(u"%s  -> %s" % (pista.etiqueta, trazo.resumen()
                      if hasattr(trazo, 'resumen') else 'sin capa'))

def k_de(my):
    lat, _ = de_mercator(0.0, my)
    return math.cos(math.radians(lat))

k = k_de(trazo.my[len(trazo.my)//2])
peores = []
prev = None
for i in range(1, len(trazo.mx)):
    dx = (trazo.mx[i]-trazo.mx[i-1])*k
    dy = (trazo.my[i]-trazo.my[i-1])*k
    L = math.hypot(dx, dy)
    if L < 1.0:
        prev = None
        continue
    d = math.degrees(math.atan2(dx, dy))
    if prev is not None:
        q = abs(((d - prev + 180) % 360) - 180)
        if q > 30:
            peores.append((q, i, L))
    prev = d
peores.sort(reverse=True)
print(u"esquinas mayores de 30 grados: %d" % len(peores))
print(u"   %-7s %-7s %-8s %-9s %-10s %s" % ("angulo","indice","tramo_m","movido_m","en camara","hora"))
for q, i, L in peores[:12]:
    movido = math.hypot(trazo.mx[i]-pista.mx[i], trazo.my[i]-pista.my[i])*k
    lat, lon = de_mercator(pista.mx[i], pista.my[i])
    c = esclusas.camara_en(lat, lon, 5.0)
    print(u"   %6.1f  %6d  %7.2f  %8.2f  %-10s %s"
          % (q, i, L, movido, "si" if c else "no", str(pista.momentos[i])[11:19]))
