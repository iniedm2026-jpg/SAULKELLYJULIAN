# -*- coding: utf-8 -*-
"""De donde salen las dimensiones del casco de cada buque propio."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from processing import parser

for ruta in sys.argv[1:]:
    r = parser.parse_log_file(ruta, parser.ParseOptions())
    for f in (r.vessels or {}).values():
        if f.get("Source") != "Buque propio":
            continue
        print(u"%-24s  origen=%-22s L=%s B=%s"
              % ((f.get("Vessel") or "?")[:24], f.get("Dim_Source"),
                 f.get("Length_m"), f.get("Beam_m")))
        print(u"   A/B/C/D = %s / %s / %s / %s"
              % (f.get("Dim_Bow_m"), f.get("Dim_Stern_m"),
                 f.get("Dim_Port_m"), f.get("Dim_Starboard_m")))
        print(u"   Length_Offset_m=%s  Width_Offset_m=%s  "
              u"Length_Offset_GPS_m=%s  Width_Offset_GPS_m=%s  origenGPS=%s"
              % (f.get("Length_Offset_m"), f.get("Width_Offset_m"),
                 f.get("Length_Offset_GPS_m"), f.get("Width_Offset_GPS_m"),
                 f.get("Width_Offset_GPS_Origen")))
