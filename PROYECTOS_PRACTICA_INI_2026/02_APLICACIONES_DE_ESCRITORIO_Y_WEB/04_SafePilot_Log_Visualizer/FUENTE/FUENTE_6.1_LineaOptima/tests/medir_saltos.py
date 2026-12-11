# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).
"""
Mide los saltos bruscos de la trayectoria dibujada.

Un barco de doscientos metros no cambia de rumbo de golpe: tiene inercia y un
radio de giro. Si la línea dibujada hace esquinas, es que está siguiendo el
ruido punto a punto en vez de describir el camino que el buque recorrió.

Qué se mide:

  quiebro_deg      Ángulo entre el tramo que llega a un punto y el que sale de
                   él. Cero es una línea recta; noventa es una esquina.
  esquinas_pct     Proporción de puntos con un quiebro mayor de 30°.
  curvatura_1_m    Inverso del radio del círculo que pasa por tres puntos
                   seguidos. Un buque grande no baja de unos cientos de metros
                   de radio; valores mucho menores son imposibles.
  salto_paso       Cuánto cambia la longitud de un tramo respecto al anterior.
                   Un buque no pasa de avanzar un metro a avanzar veinte.

Uso:
    python tests/medir_saltos.py <archivo.log> [--realismo] [--buque NOMBRE]
"""

import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from mapview import pistas as mod_pistas, suavizado as mod_su    # noqa: E402
from mapview.proyeccion import de_mercator                       # noqa: E402
from processing import esclusas, parser                          # noqa: E402

# Por debajo de este tramo, el angulo entre segmentos es ruido y no significa
# nada: dos puntos a diez centimetros pueden formar cualquier esquina.
MINIMO_TRAMO_M = 1.0


def metros_por_unidad(my):
    lat, _ = de_mercator(0.0, my)
    return math.cos(math.radians(lat))


def analizar(mx, my):
    """Quiebros, curvatura y saltos de paso de una polilinea."""
    n = len(mx)
    k = metros_por_unidad(my[n // 2])
    quiebros, curvaturas, saltos, pasos = [], [], [], []
    anterior = None
    for i in range(1, n):
        dx = (mx[i] - mx[i - 1]) * k
        dy = (my[i] - my[i - 1]) * k
        largo = math.hypot(dx, dy)
        if largo < MINIMO_TRAMO_M:
            continue
        direccion = math.degrees(math.atan2(dx, dy))
        if anterior is not None:
            q = abs(((direccion - anterior[0] + 180.0) % 360.0) - 180.0)
            quiebros.append(q)
            # Radio del circulo por los tres puntos: cuerda / (2 sen(mitad)).
            seno = math.sin(math.radians(q) / 2.0)
            if seno > 1e-9:
                radio = (largo + anterior[1]) / 2.0 / (2.0 * seno)
                if radio > 1e-6:
                    curvaturas.append(1.0 / radio)
            saltos.append(abs(largo - anterior[1]))
        pasos.append(largo)
        anterior = (direccion, largo)
    return quiebros, curvaturas, saltos, pasos


def resumen(etiqueta, quiebros, curvaturas, saltos, pasos):
    if not quiebros:
        print(u"   %-22s sin tramos utilizables" % etiqueta)
        return None
    quiebros.sort()
    datos = {
        "tramos": len(pasos),
        "quiebro_mediana": statistics.median(quiebros),
        "quiebro_p95": quiebros[int(len(quiebros) * 0.95)],
        "quiebro_max": quiebros[-1],
        "esquinas_pct": 100.0 * sum(1 for q in quiebros if q > 30.0)
                        / len(quiebros),
        "radio_minimo": (1.0 / max(curvaturas)) if curvaturas else None,
        "salto_p95": sorted(saltos)[int(len(saltos) * 0.95)] if saltos else 0.0,
    }
    print(u"   %-22s %6d tramos" % (etiqueta, datos["tramos"]))
    print(u"      quiebro entre tramos : mediana %5.1f°  p95 %5.1f°  "
          u"máx %5.1f°"
          % (datos["quiebro_mediana"], datos["quiebro_p95"],
             datos["quiebro_max"]))
    print(u"      esquinas (>30°)      : %5.1f %%" % datos["esquinas_pct"])
    if datos["radio_minimo"] is not None:
        print(u"      radio de giro mínimo : %7.1f m" % datos["radio_minimo"])
    print(u"      salto de paso p95    : %7.2f m" % datos["salto_p95"])
    return datos


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    ruta = sys.argv[1]
    aguja = None
    if "--buque" in sys.argv:
        aguja = sys.argv[sys.argv.index("--buque") + 1].lower()

    r = parser.parse_log_file(ruta, parser.ParseOptions())
    ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
    esclusas.cargar()

    if aguja:
        elegidas = [p for p in ps if aguja in p.etiqueta.lower() and len(p) > 50]
    else:
        propias = [p for p in ps if p.origen == "propio"]
        elegidas = [max(propias or ps, key=len)]

    for pista in elegidas[:3]:
        ficha = (r.vessels or {}).get(pista.clave) or {}
        print(u"%s   (%d muestras)" % (pista.etiqueta, len(pista)))
        resumen(u"puntos registrados", *analizar(list(pista.mx), list(pista.my)))
        aj = mod_su.Ajuste()
        aj.realismo = False
        for p_ in (pista,):
            p_._suave = None
            p_._realista = None
        t_sin = mod_su.vista(pista, aj, ficha)
        resumen(u"suavizado, SIN la capa", *analizar(list(t_sin.mx),
                                                    list(t_sin.my)))
        aj2 = mod_su.Ajuste()
        pista._suave = None
        pista._realista = None
        t_con = mod_su.vista(pista, aj2, ficha)
        resumen(u"suavizado + capa", *analizar(list(t_con.mx), list(t_con.my)))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
