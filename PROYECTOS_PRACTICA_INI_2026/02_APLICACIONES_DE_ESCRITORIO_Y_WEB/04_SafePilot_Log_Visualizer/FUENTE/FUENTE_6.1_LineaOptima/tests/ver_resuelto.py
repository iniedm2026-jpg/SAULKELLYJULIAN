# -*- coding: utf-8 -*-
"""Angulo RESUELTO (el que se dibuja) frente al rumbo real de la trayectoria."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas, orientacion as mod_or
from processing import parser

r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
for p in ps:
    if sys.argv[2].lower() not in p.etiqueta.lower() or len(p) < 20:
        continue
    ficha = (r.vessels or {}).get(p.clave) or {}
    giro = mod_or.giro_del_feed(p)
    print(u"%s  (%d)   giro del feed detectado: %+.0f grados"
          % (p.etiqueta, len(p), giro))
    print(u"   %-9s %9s %9s %9s %9s"
          % ("hora", "bruto", "DIBUJADO", "bearing", "dif"))
    n = 0
    for i in range(3, len(p) - 3, max(1, len(p) // 8)):
        o = mod_or.resolver(p.filas[i], ficha, p, i)
        b = mod_or.bearing_de(p, i)
        if o.rumbo is None or b is None:
            continue
        d = round(((o.rumbo - b + 180) % 360) - 180, 1)
        print(u"   %-9s %9s %9.1f %9.1f %9s"
              % (str(p.momentos[i])[11:19], o.heading_bruto, o.rumbo, b, d))
        n += 1
        if n >= 8:
            break
    print()
