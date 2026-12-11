# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).
"""
Localiza los tramos de esclusa en un registro real y MIDE el comportamiento.

Se usa antes y después de tocar el filtro, con el mismo archivo, buque, hora y
escala, para poder comparar. No modifica nada: sólo lee.

Qué mide, y por qué cada cosa:

  salto_lateral_max_m   El mayor desplazamiento PERPENDICULAR al avance entre
                        dos muestras consecutivas. Es lo que se ve como «el
                        casco se va de lado»: un barco en una cámara no puede
                        moverse de través más de lo que la cámara permite.
  oscilacion_rumbo_deg  La mayor variación de rumbo entre muestras seguidas.
                        Dentro de una cámara, y sobre todo parado, el rumbo no
                        puede dar tirones: si los da, es ruido del COG.
  desvio_transversal_m  Distancia de cada punto al eje local del tramo, que se
                        ajusta por mínimos cuadrados sobre el propio tramo. Un
                        barco amarrado a una cámara recta debe mantenerse en
                        una banda estrecha alrededor de ese eje.
  velocidad_max_ms      Velocidad implícita entre muestras, en metros de
                        TERRENO. Sirve para distinguir una maniobra de un salto.

Uso:
    python tests/medir_esclusas.py <archivo.log> [--json salida.json]
"""

import json
import math
import os
import sys

# La consola de Windows usa cp1252 y no sabe escribir flechas ni tildes sueltas.
# Se fuerza UTF-8 en la salida para que el informe se lea igual en consola y en
# archivo, en vez de caerse a mitad de una medida.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mapview.proyeccion import de_mercator                    # noqa: E402

R_TIERRA = 6378137.0

# Cámaras de las tres esclusas del Canal, por su recuadro envolvente en grados.
# Son recuadros HOLGADOS para localizar el tramo, no la geometría del carril:
# la geometría fina se deduce del propio tramo con un ajuste de eje.
ESCLUSAS = (
    (u"Gatún", 9.255, 9.290, -79.932, -79.910),
    (u"Pedro Miguel", 9.008, 9.030, -79.620, -79.602),
    (u"Miraflores", 8.986, 9.008, -79.600, -79.580),
)

# Por debajo de esta velocidad se considera que el buque está parado o casi.
# Es donde el ruido del COG produce los giros imposibles.
PARADO_MS = 0.3


def metros_por_unidad(my):
    """
    Cuántos metros de TERRENO vale una unidad de Mercator a esa latitud.

    Mercator estira las distancias por 1/cos(latitud). En el Canal, a 9°, el
    factor es 0,9877: confundirlo con metros mete un 1,2 % de error en cada
    distancia, y en los umbrales de un filtro ese error decide qué se acepta.
    """
    latitud, _ = de_mercator(0.0, my)
    return math.cos(math.radians(latitud))


def distancia_m(mx0, my0, mx1, my1):
    """Distancia en metros de terreno entre dos puntos de Mercator."""
    k = metros_por_unidad((my0 + my1) / 2.0)
    return math.hypot(mx1 - mx0, my1 - my0) * k


def eje_local(xs, ys):
    """
    Eje del tramo por mínimos cuadrados: (x0, y0, ux, uy) con (ux, uy) unitario.

    Se ajusta una recta a la nube de puntos por su dirección principal, que es
    robusta frente a un tramo casi vertical (donde una recta y = ax + b falla).
    """
    n = len(xs)
    cx, cy = sum(xs) / n, sum(ys) / n
    sxx = syy = sxy = 0.0
    for x, y in zip(xs, ys):
        dx, dy = x - cx, y - cy
        sxx += dx * dx
        syy += dy * dy
        sxy += dx * dy
    # Dirección del autovector mayor de la matriz de covarianza.
    theta = 0.5 * math.atan2(2.0 * sxy, sxx - syy)
    return cx, cy, math.cos(theta), math.sin(theta)


def medir_tramo(pista, desde, hasta):
    """Las cuatro medidas sobre [desde, hasta] de una pista."""
    xs = pista.mx[desde:hasta + 1]
    ys = pista.my[desde:hasta + 1]
    ts = pista.momentos[desde:hasta + 1]
    if len(xs) < 3:
        return None

    cx, cy, ux, uy = eje_local(xs, ys)
    k = metros_por_unidad(cy)

    desvios = []
    for x, y in zip(xs, ys):
        dx, dy = x - cx, y - cy
        # Componente perpendicular al eje.
        desvios.append(abs(dx * (-uy) + dy * ux) * k)

    saltos = []
    velocidades = []
    for i in range(1, len(xs)):
        seg = (ts[i] - ts[i - 1]).total_seconds()
        if seg <= 0:
            continue
        dx, dy = xs[i] - xs[i - 1], ys[i] - ys[i - 1]
        lateral = abs(dx * (-uy) + dy * ux) * k
        saltos.append(lateral)
        velocidades.append(math.hypot(dx, dy) * k / seg)

    from mapview import orientacion as mod_or
    rumbos = []
    for i in range(desde, hasta + 1):
        o = mod_or.resolver(pista.filas[i], None, pista, i)
        rumbos.append(o.rumbo)
    saltos_rumbo = []
    for i in range(1, len(rumbos)):
        a, b = rumbos[i - 1], rumbos[i]
        if a is None or b is None:
            continue
        saltos_rumbo.append(abs(((b - a + 180.0) % 360.0) - 180.0))

    return {
        "muestras": len(xs),
        "desde": str(ts[0]),
        "hasta": str(ts[-1]),
        "duracion_s": round((ts[-1] - ts[0]).total_seconds(), 1),
        "salto_lateral_max_m": round(max(saltos), 2) if saltos else None,
        "salto_lateral_p95_m": (round(sorted(saltos)[int(len(saltos) * 0.95)], 2)
                                if saltos else None),
        "desvio_transversal_max_m": round(max(desvios), 2),
        "desvio_transversal_p95_m": round(
            sorted(desvios)[int(len(desvios) * 0.95)], 2),
        "oscilacion_rumbo_max_deg": (round(max(saltos_rumbo), 1)
                                     if saltos_rumbo else None),
        "velocidad_max_ms": round(max(velocidades), 2) if velocidades else None,
        "parado_pct": (round(100.0 * sum(1 for v in velocidades
                                         if v < PARADO_MS) / len(velocidades))
                       if velocidades else None),
    }


def tramos_en_esclusa(pista):
    """(nombre, desde, hasta) de cada paso por una cámara."""
    dentro = []
    for i in range(len(pista)):
        lat, lon = de_mercator(pista.mx[i], pista.my[i])
        cual = None
        for nombre, s, n, o, e in ESCLUSAS:
            if s <= lat <= n and o <= lon <= e:
                cual = nombre
                break
        dentro.append(cual)

    tramos = []
    i = 0
    while i < len(dentro):
        if dentro[i] is None:
            i += 1
            continue
        j = i
        while j + 1 < len(dentro) and dentro[j + 1] == dentro[i]:
            j += 1
        if j - i >= 4:
            tramos.append((dentro[i], i, j))
        i = j + 1
    return tramos


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    ruta = sys.argv[1]

    from mapview import pistas as mod_pistas
    from processing import buques, parser

    print(u"analizando %s …" % os.path.basename(ruta))
    r = parser.parse_log_file(ruta, parser.ParseOptions())
    pistas = mod_pistas.construir(r.navigation, r.ais, r.vessels)
    print(u"%d pistas, %d filas de navegación" % (len(pistas), len(r.navigation)))

    # El buque propio del tránsito: el que tiene recorrido por el Canal.
    propias = [p for p in pistas if p.origen == "propio"]
    pista = max(propias or pistas, key=len)
    ficha = (r.vessels or {}).get(pista.clave) or {}
    print(u"buque: %s  MMSI %s  origen %s  (%d muestras)"
          % (pista.etiqueta, pista.clave, pista.origen, len(pista)))
    print(u"eslora %s m, manga %s m"
          % (ficha.get("Length_m"), ficha.get("Beam_m")))
    print()

    salida = {
        "archivo": os.path.basename(ruta),
        "mmsi": pista.clave,
        "buque": pista.etiqueta,
        "origen": pista.origen,
        "muestras": len(pista),
        "eslora_m": ficha.get("Length_m"),
        "manga_m": ficha.get("Beam_m"),
        "tramos": [],
    }

    tramos = tramos_en_esclusa(pista)
    if not tramos:
        print(u"no se encontró ningún paso por las cámaras de las esclusas")
    for nombre, a, b in tramos:
        m = medir_tramo(pista, a, b)
        if m is None:
            continue
        m["esclusa"] = nombre
        m["indices"] = [a, b]
        salida["tramos"].append(m)
        print(u"%-14s muestras %5d  %s → %s  (%.0f s, %s%% parado)"
              % (nombre, m["muestras"], m["desde"][11:19], m["hasta"][11:19],
                 m["duracion_s"], m["parado_pct"]))
        print(u"   salto lateral     max %7s m   p95 %7s m"
              % (m["salto_lateral_max_m"], m["salto_lateral_p95_m"]))
        print(u"   desvío al eje     max %7s m   p95 %7s m"
              % (m["desvio_transversal_max_m"], m["desvio_transversal_p95_m"]))
        print(u"   oscilación rumbo  max %7s °" % m["oscilacion_rumbo_max_deg"])
        print(u"   velocidad         max %7s m/s" % m["velocidad_max_ms"])
        print()

    if "--json" in sys.argv:
        destino = sys.argv[sys.argv.index("--json") + 1]
        with open(destino, "w", encoding="utf-8") as fh:
            json.dump(salida, fh, ensure_ascii=False, indent=2)
        print(u"medidas guardadas en %s" % destino)
    return 0


if __name__ == "__main__":
    sys.exit(main())
