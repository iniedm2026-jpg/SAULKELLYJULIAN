# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).
"""
Contrasta el SIGNO del desplazamiento transversal contra la geometría real.

La pregunta: el eje del casco, ¿queda sobre el eje de la cámara con el signo
declarado del desplazamiento transversal, o con el contrario?

Es una pregunta que los datos pueden responder solos. Dentro de una cámara de
33,53 m, un buque de 32 m de manga tiene que ir a menos de un metro del eje:
no hay sitio para más. Así que basta con probar las dos hipótesis sobre miles
de muestras reales y ver cuál deja el casco donde cabe.

    python tests/ver_signo_lateral.py <log> [<log> ...]
"""

import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from mapview import pistas as mod_pistas, suavizado as mod_su   # noqa: E402
from mapview.proyeccion import de_mercator                      # noqa: E402
from processing import esclusas, parser                         # noqa: E402


def medir(ruta):
    r = parser.parse_log_file(ruta, parser.ParseOptions())
    ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
    pista = max([p for p in ps if p.origen == "propio"] or ps, key=len)
    ficha = (r.vessels or {}).get(pista.clave) or {}
    manga = float(ficha.get("Beam_m") or 0)
    # Se usa el MISMO camino que el dibujo: Dimensiones.desde_ficha aplica
    # las correcciones de lado y de referencia. Leer la ficha a pelo mediria
    # otra cosa.
    from mapview import casco as mod_casco
    dim = mod_casco.Dimensiones.desde_ficha(ficha)
    if dim is None or manga <= 0:
        return None
    decl = (dim.estribor - dim.babor) / 2.0
    origen_dim = dim.origen

    serie = mod_su.rumbos(pista, ficha, mod_su.Ajuste(), True)
    esclusas.cargar()
    antena, tal_cual, invertido = [], [], []
    for i in range(len(pista)):
        lat, lon = de_mercator(pista.mx[i], pista.my[i])
        c = esclusas.camara_en(lat, lon, 5.0)
        if c is None:
            continue
        rumbo = serie[i] if i < len(serie) else None
        if rumbo is None:
            continue
        _l, t = c.coordenadas_locales(lat, lon)
        # El eje del casco esta a `decl` metros de la antena, medido sobre el
        # traves del BUQUE; se proyecta sobre el traves de la CAMARA.
        proy = math.cos(math.radians(rumbo - c.rumbo_deg))
        antena.append(t)
        tal_cual.append(t + decl * proy)
        invertido.append(t - decl * proy)
    if not antena:
        return None
    hueco = (33.53 - manga) / 2.0
    return {
        "buque": pista.etiqueta,
        "manga": manga,
        "declarado": decl,
        "origen": origen_dim,
        "hueco": hueco,
        "muestras": len(antena),
        "antena": statistics.median([abs(x) for x in antena]),
        "tal_cual": statistics.median([abs(x) for x in tal_cual]),
        "invertido": statistics.median([abs(x) for x in invertido]),
    }


print(u"%-26s %6s %8s %8s %9s %10s %10s"
      % ("buque", "manga", "usado", "hueco", "antena", "tal cual", "invertido"))
print(u"-" * 92)
mejor_tal_cual = mejor_invertido = 0
for ruta in sys.argv[1:]:
    m = medir(ruta)
    if m is None:
        print(u"%-26s  (sin muestras dentro de camara o sin dimensiones)"
              % os.path.basename(ruta)[:26])
        continue
    print(u"%-26s %6.1f %+8.2f %8.2f %9.2f %10.2f %10.2f"
          % (m["buque"][:26], m["manga"], m["declarado"], m["hueco"],
             m["antena"], m["tal_cual"], m["invertido"]))
    if m["tal_cual"] < m["invertido"]:
        mejor_tal_cual += 1
    else:
        mejor_invertido += 1

print()
print(u"deja el casco MAS CERCA del eje de la camara:")
print(u"   con el signo declarado  : %d buques" % mejor_tal_cual)
print(u"   con el signo invertido  : %d buques" % mejor_invertido)
