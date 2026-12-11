# -*- coding: utf-8 -*-
"""Diagnostico POR BUQUE del desfase entre el rumbo recibido y su COG."""
import os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas
from processing import parser

r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
print(u"%-34s %5s %8s %8s %8s  %s"
      % ("pista", "n", "mediana", "p25", "p75", "veredicto"))
print(u"-" * 94)
filas = []
for p in ps:
    difs = []
    for f in p.filas:
        h, c, s = f.get("Heading_deg"), f.get("COG_deg"), f.get("SOG_kn")
        if h is None or c is None:
            continue
        try:
            if float(s) < 3.0:
                continue
        except (TypeError, ValueError):
            continue
        difs.append(((float(h) - float(c) + 180) % 360) - 180)
    if len(difs) < 10:
        continue
    difs.sort()
    med = statistics.median(difs)
    p25 = difs[len(difs)//4]
    p75 = difs[3*len(difs)//4]
    girado = 85.0 <= abs(med) <= 95.0 and (p75 - p25) < 20.0
    if abs(med) > 20.0:
        filas.append((p.etiqueta, len(difs), med, p25, p75, girado))
for n, c, m, a, b, g in sorted(filas, key=lambda x: -abs(x[2]))[:16]:
    print(u"%-34s %5d %8.1f %8.1f %8.1f  %s"
          % (n[:34], c, m, a, b, u"GIRADO" if g else u""))
