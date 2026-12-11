# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Escritura de los CSV de salida (compatibles con Excel y Power BI).

Las cuatro tablas se unen entre sí por ``MMSI`` y por ``Transit_ID``:

    VesselMetadata   un registro por embarcación (tabla de dimensión)
    NavigationData   el buque propio, una fila por segundo, con calidad GNSS
    AISTraffic       el resto del tráfico, decodificado del AIS
    EventLog         la bitácora traducida, atribuida a cada embarcación

NavigationData y AISTraffic se mantienen separadas a propósito: el AIS no
entrega calidad GNSS (HDOP, PDOP, RMS), y mezclarlas falsearía cualquier
promedio de esas columnas.
"""

import csv
import os

from .parser import (NAV_COLUMNS, META_COLUMNS, EVENT_COLUMNS,
                     AIS_COLUMNS, VESSEL_COLUMNS)

# utf-8-sig para que Excel en español abra las tildes correctamente.
ENCODING = "utf-8-sig"


def write_csv(path, columns, rows):
    """Escribe filas (dicts) en CSV con las columnas dadas, en orden."""
    directorio = os.path.dirname(os.path.abspath(path))
    if directorio and not os.path.isdir(directorio):
        os.makedirs(directorio)
    with open(path, "w", newline="", encoding=ENCODING) as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({c: _clean(row.get(c)) for c in columns})
    return path


def _clean(value):
    if value is None:
        return ""
    if isinstance(value, float):
        # Evita notación científica en las coordenadas.
        return ("%.9f" % value).rstrip("0").rstrip(".") if abs(value) < 1e15 else value
    return value


def export_all(results, output_dir, prefix=None, one_file=True,
               export_navigation=True, export_metadata=True, export_events=True,
               export_ais=True):
    """
    Exporta los resultados a CSV.

    one_file=True  -> un juego de archivos con todos los tránsitos apilados
                      (lo recomendable para Power BI).
    one_file=False -> un juego de archivos por cada log procesado.

    Devuelve la lista de rutas escritas.
    """
    if not os.path.isdir(output_dir):
        os.makedirs(output_dir)

    def juego(base, lote):
        rutas = []
        if export_navigation:
            rutas.append(write_csv(
                os.path.join(output_dir, "%s_NavigationData.csv" % base),
                NAV_COLUMNS, (f for r in lote for f in r.navigation)))
        if export_ais:
            rutas.append(write_csv(
                os.path.join(output_dir, "%s_AISTraffic.csv" % base),
                AIS_COLUMNS, (f for r in lote for f in r.ais)))
        if export_metadata:
            rutas.append(write_csv(
                os.path.join(output_dir, "%s_VesselMetadata.csv" % base),
                VESSEL_COLUMNS,
                (v for r in lote for v in buques_ordenados(r))))
        if export_events:
            rutas.append(write_csv(
                os.path.join(output_dir, "%s_EventLog.csv" % base),
                EVENT_COLUMNS, (e for r in lote for e in r.events)))
        return rutas

    if one_file:
        return juego(prefix or "SafePilot", results)

    escritos = []
    for r in results:
        escritos.extend(juego(_safe(r.transit_id), [r]))
    return escritos


def buques_ordenados(resultado):
    """Las embarcaciones de un resultado, en el orden en que se colorean."""
    from . import buques
    return buques.ordenar(list(resultado.vessels.values()))


def _safe(name):
    malos = '<>:"/\\|?*'
    return "".join("_" if c in malos else c for c in str(name)).strip() or "SafePilot"
