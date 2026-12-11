# -*- coding: utf-8 -*-
"""Desfase sistematico entre el HDG del feed ESG y el COG del mismo mensaje."""
import os, sys, statistics
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from processing import parser, buques

for ruta in sys.argv[1:]:
    r = parser.parse_log_file(ruta, parser.ParseOptions())
    propio = buques.clave((r.metadata or {}).get("MMSI"))
    print(u"%s   (buque propio: %s)" % (os.path.basename(ruta)[:44], propio))
    por_buque = {}
    for fila in r.ais:
        if (fila.get("Feed") or "") != "ESG":
            continue
        h, c = fila.get("Heading_deg"), fila.get("COG_deg")
        if h is None or c is None:
            continue
        # solo cuando el buque se mueve: con SOG casi nulo el COG es ruido
        if (fila.get("SOG_kn") or 0) < 2.0:
            continue
        d = ((h - c + 180) % 360) - 180
        por_buque.setdefault(buques.clave(fila.get("MMSI")), []).append(d)
    propios, otros = [], []
    for clave, ds in por_buque.items():
        if len(ds) < 5:
            continue
        m = statistics.median(ds)
        (propios if clave == propio else otros).append(m)
    def resumen(v, etiqueta):
        if not v:
            print(u"   %-22s sin datos" % etiqueta)
            return
        print(u"   %-22s %3d buques   mediana %7.2f   min %7.2f   max %7.2f"
              % (etiqueta, len(v), statistics.median(v), min(v), max(v)))
    resumen(propios, u"buque propio")
    resumen(otros, u"las demas")
    print()
