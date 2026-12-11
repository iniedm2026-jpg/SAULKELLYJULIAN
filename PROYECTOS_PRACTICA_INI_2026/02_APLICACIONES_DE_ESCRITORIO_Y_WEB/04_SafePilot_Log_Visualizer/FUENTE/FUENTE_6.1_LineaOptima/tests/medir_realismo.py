# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).
"""
Mide en qué se nota que una trayectoria es irreal.

Un buque no se mueve como un punto libre. Tiene inercia enorme, gobierna por
la proa y no puede desplazarse de costado salvo empujado. Dentro de una cámara
está además encajonado: sólo puede avanzar a lo largo del eje. Esas tres cosas
se pueden medir, y son las que delatan un recorrido imposible:

  deriva_lateral_deg   Ángulo entre el desplazamiento de una muestra a la
                       siguiente y el rumbo del casco. Un buque que avanza lo
                       hace cerca de su proa: ángulos grandes significan que
                       el dibujo lo está moviendo de lado.
  sway_m               Componente de ese desplazamiento PERPENDICULAR al
                       rumbo. Es el movimiento de costado en metros.
  retrocesos           Veces que el avance a lo largo del eje de la cámara
                       cambia de signo. Un buque amarrado en una esclusa no
                       va y viene; si el recorrido lo hace, es ruido.
  zigzag_m             Suma de los cambios de la componente transversal. Mide
                       cuánto serpentea el recorrido dentro del carril.

Uso:
    python tests/medir_realismo.py <archivo.log> [--json salida.json]
"""

import json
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

# Por debajo de este desplazamiento entre muestras, la dirección del
# movimiento es ruido del GPS y su ángulo no significa nada.
MINIMO_PASO_M = 0.5


def metros_por_unidad(my):
    lat, _ = de_mercator(0.0, my)
    return math.cos(math.radians(lat))


def analizar(pista, serie, dentro_de_camara):
    """Las cuatro medidas sobre las muestras seleccionadas."""
    derivas, sways, avances, travs = [], [], [], []
    for i in range(1, len(pista)):
        if not dentro_de_camara(i):
            continue
        k = metros_por_unidad(pista.my[i])
        dx = (pista.mx[i] - pista.mx[i - 1]) * k
        dy = (pista.my[i] - pista.my[i - 1]) * k
        paso = math.hypot(dx, dy)
        if paso < MINIMO_PASO_M:
            continue
        rumbo = serie[i] if i < len(serie) else None
        if rumbo is None:
            continue
        # Dirección del desplazamiento, en convención náutica.
        direccion = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
        d = abs(((direccion - rumbo + 180.0) % 360.0) - 180.0)
        derivas.append(d)
        sways.append(abs(paso * math.sin(math.radians(d))))
    return derivas, sways


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    ruta = sys.argv[1]

    r = parser.parse_log_file(ruta, parser.ParseOptions())
    ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
    pista = max([p for p in ps if p.origen == "propio"] or ps, key=len)
    ficha = (r.vessels or {}).get(pista.clave) or {}
    serie = mod_su.rumbos(pista, ficha, mod_su.Ajuste(), True)
    esclusas.cargar()

    # Se mide por el camino REAL del dibujo: suavizado.vista ya aplica la capa
    # de realismo por dentro. Llamarla aparte la aplicaria dos veces y la
    # medida no diria nada.
    ajuste = mod_su.Ajuste()
    ajuste.realismo = "--realismo" in sys.argv
    pista._suave = None
    pista._realista = None
    trazo = mod_su.vista(pista, ajuste, ficha)
    if hasattr(trazo, "resumen"):
        print(u"capa de realismo: %s" % trazo.resumen())
        print()

    class _Dibujado(object):
        def __init__(self, t, p):
            self.mx, self.my = list(t.mx), list(t.my)
            self.momentos = t.momentos
            self.etiqueta = p.etiqueta
        def __len__(self):
            return len(self.mx)

    pista = _Dibujado(trazo, pista)

    # Qué muestras están dentro de una cámara
    camara_de = [None] * len(pista)
    for i in range(len(pista)):
        lat, lon = de_mercator(pista.mx[i], pista.my[i])
        camara_de[i] = esclusas.camara_en(lat, lon, 5.0)
    en_camara = [i for i, c in enumerate(camara_de) if c is not None]

    print(u"%s   (%d muestras, %d dentro de cámara)"
          % (pista.etiqueta, len(pista), len(en_camara)))
    print()

    salida = {"archivo": os.path.basename(ruta), "buque": pista.etiqueta}

    for etiqueta, prueba in ((u"dentro de cámara",
                              lambda i: camara_de[i] is not None),
                             (u"fuera de cámara",
                              lambda i: camara_de[i] is None)):
        derivas, sways = analizar(pista, serie, prueba)
        if not derivas:
            print(u"%-18s sin muestras utilizables" % etiqueta)
            continue
        derivas.sort()
        sways.sort()
        datos = {
            "muestras": len(derivas),
            "deriva_mediana_deg": round(statistics.median(derivas), 1),
            "deriva_p90_deg": round(derivas[int(len(derivas) * 0.90)], 1),
            "deriva_max_deg": round(derivas[-1], 1),
            "de_lado_pct": round(100.0 * sum(1 for d in derivas if d > 60.0)
                                 / len(derivas), 1),
            "sway_mediano_m": round(statistics.median(sways), 2),
            "sway_max_m": round(sways[-1], 2),
        }
        salida[etiqueta] = datos
        print(u"%-18s %5d pasos" % (etiqueta, datos["muestras"]))
        print(u"   deriva respecto a la proa : mediana %5.1f°   p90 %5.1f°   "
              u"máx %5.1f°"
              % (datos["deriva_mediana_deg"], datos["deriva_p90_deg"],
                 datos["deriva_max_deg"]))
        print(u"   pasos de LADO (>60°)      : %.1f %%" % datos["de_lado_pct"])
        print(u"   movimiento de costado     : mediana %.2f m   máx %.2f m"
              % (datos["sway_mediano_m"], datos["sway_max_m"]))
        print()

    # Retrocesos y serpenteo dentro de cada cámara
    tramos = []
    i = 0
    while i < len(camara_de):
        if camara_de[i] is None:
            i += 1
            continue
        j = i
        while j + 1 < len(camara_de) and camara_de[j + 1] is camara_de[i]:
            j += 1
        if j - i >= 20:
            tramos.append((camara_de[i], i, j))
        i = j + 1

    salida["tramos"] = []
    for c, a, b in tramos:
        largos, travs = [], []
        for i in range(a, b + 1):
            lat, lon = de_mercator(pista.mx[i], pista.my[i])
            l, t = c.coordenadas_locales(lat, lon)
            largos.append(l)
            travs.append(t)
        cambios = 0
        for i in range(2, len(largos)):
            d1 = largos[i - 1] - largos[i - 2]
            d2 = largos[i] - largos[i - 1]
            if abs(d1) > 0.2 and abs(d2) > 0.2 and d1 * d2 < 0:
                cambios += 1
        zigzag = sum(abs(travs[i] - travs[i - 1]) for i in range(1, len(travs)))
        recorrido = abs(largos[-1] - largos[0])
        t = {"camara": c.nombre, "muestras": b - a + 1,
             "recorrido_m": round(recorrido, 1),
             "retrocesos": cambios,
             "zigzag_transversal_m": round(zigzag, 1),
             "traves_min_m": round(min(travs), 2),
             "traves_max_m": round(max(travs), 2)}
        salida["tramos"].append(t)
        print(u"%-24s %5d muestras  recorrido %7.1f m" % (c.nombre[:24],
                                                          t["muestras"],
                                                          t["recorrido_m"]))
        print(u"   cambios de sentido a lo largo del eje : %d" % cambios)
        print(u"   serpenteo transversal acumulado       : %.1f m" % zigzag)
        print(u"   banda transversal ocupada             : %.2f a %.2f m"
              % (t["traves_min_m"], t["traves_max_m"]))

    if "--json" in sys.argv:
        destino = sys.argv[sys.argv.index("--json") + 1]
        with open(destino, "w", encoding="utf-8") as fh:
            json.dump(salida, fh, ensure_ascii=False, indent=2)
        print()
        print(u"guardado en %s" % destino)
    return 0


if __name__ == "__main__":
    sys.exit(main())
