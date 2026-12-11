# -*- coding: utf-8 -*-
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas, realismo as mr, suavizado as mod_su
from processing import parser
r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
p = max([x for x in ps if x.origen == "propio"] or ps, key=len)
trazo = mod_su.calcular(p, mod_su.Ajuste())
mx, my = list(trazo.mx), list(trazo.my)
t0 = trazo.momentos[0]
seg = [(m - t0).total_seconds() for m in trazo.momentos]
n = len(mx)
k = [mr._metros_por_unidad(v) for v in my]
mitad = mr.VENTANA_QUIETO_S / 2.0
a = b = 0
quietos = 0
rangos = []
tam = []
for i in range(n):
    t = seg[i]
    while a < i and seg[a] < t - mitad: a += 1
    if b < i: b = i
    while b + 1 < n and seg[b + 1] <= t + mitad: b += 1
    tam.append(b - a + 1)
    if b - a < 4: continue
    rx = mr._rango(mx[a:b+1]) * k[i]
    ry = mr._rango(my[a:b+1]) * k[i]
    rangos.append(max(rx, ry))
    if rx <= mr.MINIMO_MOVIMIENTO_M and ry <= mr.MINIMO_MOVIMIENTO_M:
        quietos += 1
rangos.sort()
print(u"%s  (%d muestras)" % (p.etiqueta, n))
print(u"muestras por ventana de %.0f s : mediana %d, maximo %d"
      % (mr.VENTANA_QUIETO_S, sorted(tam)[len(tam)//2], max(tam)))
print(u"ventanas evaluadas            : %d" % len(rangos))
print(u"rango intercuartilico         : mediana %.2f m  p90 %.2f m  max %.2f m"
      % (rangos[len(rangos)//2], rangos[int(len(rangos)*0.9)], rangos[-1]))
print(u"ventanas consideradas quietas : %d (%.1f%%)  umbral %.1f m"
      % (quietos, 100.0*quietos/max(1,len(rangos)), mr.MINIMO_MOVIMIENTO_M))
