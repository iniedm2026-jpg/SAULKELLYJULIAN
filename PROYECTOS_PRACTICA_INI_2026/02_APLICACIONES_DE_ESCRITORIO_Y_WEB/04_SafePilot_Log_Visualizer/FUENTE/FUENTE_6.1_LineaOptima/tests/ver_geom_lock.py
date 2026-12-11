# -*- coding: utf-8 -*-
import gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from processing.esclusas import _puntos_de, _camara_de

GEO = (r"C:\Users\FABLAB\Downloads\LOG A CSV\SafePilot_Lista_Para_Entregar"
       r"\Fuentes_del_mapa\datos_render.geojson.gz")
with gzip.open(GEO, "rt", encoding="utf-8") as fh:
    d = json.load(fh)
n = 0
for f in d["features"]:
    t = (f.get("properties") or {}).get("osm_tags") or {}
    if str(t.get("lock", "")).lower() != "yes":
        continue
    n += 1
    g = f.get("geometry") or {}
    pts = _puntos_de(g)
    c = _camara_de(t.get("lock_name") or "?", pts)
    print(u"%-28s %-14s %4d vértices  capa=%s"
          % ((t.get("lock_name") or "?")[:28], g.get("type"), len(pts),
             (f.get("properties") or {}).get("render_layer")))
    if c:
        print(u"      -> %7.1f x %6.2f m   rumbo %5.1f   centro %.6f, %.6f"
              % (c.largo_m, c.ancho_m, c.rumbo_deg, c.lat, c.lon))
print(u"total con lock=yes: %d" % n)
