# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Precalcula los ejes de las camaras de esclusa a un archivo pequeno.

La cartografia de origen (datos_render.geojson.gz) pesa 11 MB y sobra dentro
de la aplicacion: de ella solo hacen falta nueve ejes. Este guion los extrae y
los deja en assets/maps/esclusas.json, que ocupa unos pocos kilobytes y se lee
al instante. Se ejecuta antes de empaquetar.

    python generar_esclusas.py <datos_render.geojson.gz>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from processing import esclusas


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    camaras = esclusas.cargar(sys.argv[1])
    if not camaras:
        print("No se encontro ninguna camara en %s" % sys.argv[1])
        return 1
    datos = {
        "fuente": os.path.basename(sys.argv[1]),
        "nota": ("Ejes de las camaras tomados de los elementos lock=yes de la "
                 "cartografia incluida. El ancho NO esta en los datos: es el "
                 "valor publicado de las camaras Panamax y se puede ajustar."),
        "camaras": [
            {"nombre": c.nombre, "lat": round(c.lat, 8), "lon": round(c.lon, 8),
             "ux": round(c.ux, 10), "uy": round(c.uy, 10),
             "largo_m": round(c.largo_m, 2), "ancho_m": round(c.ancho_m, 2)}
            for c in camaras],
    }
    destino = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "assets", "maps", "esclusas.json")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1)
    print("%d camaras -> %s (%d bytes)"
          % (len(camaras), destino, os.path.getsize(destino)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
