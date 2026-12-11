# -*- coding: utf-8 -*-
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
    print(u"%s  feed=%s  (%d)" % (p.etiqueta, p.feed, len(p)))
    print(u"   %-9s %8s %8s %8s %9s %8s" % ("hora","hdg","cog","sog","hdg-cog","bearing"))
    n=0
    for i in range(3, len(p)-3, max(1, len(p)//10)):
        f = p.filas[i]
        h, c, sg = f.get("Heading_deg"), f.get("COG_deg"), f.get("SOG_kn")
        b = mod_or.bearing_de(p, i)
        d = None if (h is None or c is None) else round(((h-c+180)%360)-180,1)
        print(u"   %-9s %8s %8s %8s %9s %8s"
              % (str(p.momentos[i])[11:19], h, c, sg, d,
                 round(b,1) if b is not None else None))
        n+=1
        if n>=8: break
    print()
