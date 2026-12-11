# -*- coding: utf-8 -*-
"""Dimensiones declaradas del buque propio y descentramiento del casco."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ANCHO_CAMARA_M = 33.53

from processing import parser
from mapview import casco as mod_casco

print(u"%-22s %6s %6s %6s %6s %7s %7s %8s %9s"
      % ("buque", "proa", "popa", "babor", "estrib", "eslora", "manga",
         "descentr", "margen"))
print(u"-" * 96)
for ruta in sys.argv[1:]:
    r = parser.parse_log_file(ruta, parser.ParseOptions())
    propios = [v for v in (r.vessels or {}).values()
               if v.get("Source") == "Buque propio"]
    for f in propios:
        dim = mod_casco.Dimensiones.desde_ficha(f)
        nombre = (f.get("Vessel") or "?")[:22]
        if dim is None:
            print(u"%-22s  (el archivo no trae las cuatro distancias)" % nombre)
            continue
        # Descentramiento: cuanto se separa el eje del casco del punto GPS.
        descentrado = (dim.estribor - dim.babor) / 2.0
        margen = (ANCHO_CAMARA_M - dim.manga) / 2.0
        print(u"%-22s %6.1f %6.1f %6.1f %6.1f %7.1f %7.1f %8.2f %9.2f"
              % (nombre, dim.proa, dim.popa, dim.babor, dim.estribor,
                 dim.eslora, dim.manga, descentrado, margen))
        if abs(descentrado) > margen:
            print(u"   AVISO: el eje del casco queda %.2f m del punto GPS, "
                  u"mas que el margen de %.2f m de la camara"
                  % (abs(descentrado), margen))
