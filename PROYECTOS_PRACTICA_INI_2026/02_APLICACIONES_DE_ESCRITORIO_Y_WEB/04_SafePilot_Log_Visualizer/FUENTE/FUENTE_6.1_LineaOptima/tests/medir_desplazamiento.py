# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).
"""
Mide cuánto SEPARA el suavizado el casco dibujado de la posición registrada.

Por qué esta medida y no otra: en el registro de referencia los datos crudos
del buque propio son limpios —saltos laterales de centímetros y oscilaciones de
rumbo por debajo de un grado—, así que el casco que se sale del carril no puede
venir del ruido de la posición. Lo que sí puede desplazarlo es el propio
suavizado, al que se le permite mover el punto dibujado hasta `LIMITE_M` metros.

El margen real dentro de una cámara Panamax es la diferencia entre el ancho de
la cámara y la manga del buque, repartida entre las dos bandas. Con un buque de
32 m en una cámara de 33,53 m quedan 0,76 m por banda: cualquier
desplazamiento visual mayor que eso mete el casco en la pared.

Uso:
    python tests/medir_desplazamiento.py <archivo.log> [--json salida.json]
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from mapview.proyeccion import de_mercator                    # noqa: E402

# Ancho útil de una cámara de las esclusas Panamax, en metros. Es dato público
# y conocido; se usa sólo para expresar el margen disponible, no para colocar
# el barco en ninguna parte.
ANCHO_CAMARA_M = 33.53


def metros_por_unidad(my):
    latitud, _ = de_mercator(0.0, my)
    return math.cos(math.radians(latitud))


def percentil(v, p):
    if not v:
        return None
    s = sorted(v)
    return s[min(len(s) - 1, int(len(s) * p))]


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    ruta = sys.argv[1]

    from mapview import pistas as mod_pistas, suavizado as mod_suave
    from processing import parser

    print(u"analizando %s …" % os.path.basename(ruta))
    r = parser.parse_log_file(ruta, parser.ParseOptions())
    pistas = mod_pistas.construir(r.navigation, r.ais, r.vessels)
    propias = [p for p in pistas if p.origen == "propio"]
    pista = max(propias or pistas, key=len)
    ficha = (r.vessels or {}).get(pista.clave) or {}
    manga = ficha.get("Beam_m")
    print(u"buque: %s  (%d muestras)  manga %s m"
          % (pista.etiqueta, len(pista), manga))

    margen = None
    if manga:
        margen = (ANCHO_CAMARA_M - float(manga)) / 2.0
        print(u"margen por banda dentro de una cámara: %.2f m" % margen)
    print(u"LIMITE_M del suavizado: %.1f m" % mod_suave.LIMITE_M)
    print()

    salida = {"archivo": os.path.basename(ruta), "buque": pista.etiqueta,
              "mmsi": pista.clave, "manga_m": manga,
              "margen_por_banda_m": (round(margen, 2) if margen else None),
              "limite_suavizado_m": mod_suave.LIMITE_M, "niveles": []}

    for nombre, ventana_s in mod_suave.NIVELES:
        ajuste = mod_suave.Ajuste(ventana_s)
        trazo = mod_suave.vista(pista, ajuste)
        if trazo is pista:
            desplaz = [0.0]
        else:
            desplaz = []
            for i in range(len(pista)):
                k = metros_por_unidad(pista.my[i])
                desplaz.append(math.hypot(trazo.mx[i] - pista.mx[i],
                                          trazo.my[i] - pista.my[i]) * k)
        fila = {
            "nivel": nombre,
            "ventana_s": ventana_s,
            "desplazamiento_max_m": round(max(desplaz), 2),
            "desplazamiento_p95_m": round(percentil(desplaz, 0.95), 2),
            "desplazamiento_medio_m": round(sum(desplaz) / len(desplaz), 3),
            "muestras_sobre_margen": (
                sum(1 for d in desplaz if margen and d > margen)
                if margen else None),
        }
        fila["pct_sobre_margen"] = (
            round(100.0 * fila["muestras_sobre_margen"] / len(desplaz), 1)
            if margen else None)
        salida["niveles"].append(fila)
        print(u"%-12s  máx %7.2f m   p95 %7.2f m   medio %6.3f m   "
              u"sobre el margen: %s (%s%%)"
              % (nombre, fila["desplazamiento_max_m"],
                 fila["desplazamiento_p95_m"], fila["desplazamiento_medio_m"],
                 fila["muestras_sobre_margen"], fila["pct_sobre_margen"]))

    if "--json" in sys.argv:
        destino = sys.argv[sys.argv.index("--json") + 1]
        with open(destino, "w", encoding="utf-8") as fh:
            json.dump(salida, fh, ensure_ascii=False, indent=2)
        print()
        print(u"medidas guardadas en %s" % destino)
    return 0


if __name__ == "__main__":
    sys.exit(main())
