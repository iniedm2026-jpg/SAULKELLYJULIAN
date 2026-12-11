# -*- coding: utf-8 -*-
"""Heading, COG y rumbo de trayectoria de una embarcacion del feed ESG."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas, orientacion as mod_or
from processing import parser

r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
aguja = sys.argv[2].lower()
for p in ps:
    if aguja not in p.etiqueta.lower() or len(p) < 20:
        continue
    ficha = (r.vessels or {}).get(p.clave) or {}
    print(u"%s   (%d muestras)  feed=%s" % (p.etiqueta, len(p), p.feed))
    print(u"   %-21s %9s %9s %9s %9s" % ("instante", "heading", "COG", "bearing", "hdg-brg"))
    n = 0
    for i in range(3, len(p) - 3, max(1, len(p) // 12)):
        o = mod_or.resolver(p.filas[i], ficha, p, i)
        b = mod_or.bearing_de(p, i)
        if o.heading_bruto is None and o.cog is None:
            continue
        dif = (None if (o.heading_normalizado is None or b is None)
               else round(((o.heading_normalizado - b + 180) % 360) - 180, 1))
        print(u"   %-21s %9s %9s %9s %9s"
              % (str(p.momentos[i])[11:19], o.heading_bruto, o.cog,
                 round(b, 1) if b is not None else None, dif))
        n += 1
        if n >= 10:
            break
    print()
