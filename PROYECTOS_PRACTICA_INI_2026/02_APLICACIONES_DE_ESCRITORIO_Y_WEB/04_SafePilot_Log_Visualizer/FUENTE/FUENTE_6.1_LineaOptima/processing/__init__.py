# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Motor de procesamiento de logs SafePilot.

Estos modulos vienen de la version anterior de la aplicacion y NO se han
tocado: interpretan el log, decodifican el AIS, arman las tablas y escriben
los CSV exactamente igual que antes. La interfaz nueva se limita a llamarlos.
"""

from .parser import (
    ParseOptions,
    ParseResult,
    parse_log_file,
    NAV_COLUMNS,
    META_COLUMNS,
    EVENT_COLUMNS,
    AIS_COLUMNS,
    VESSEL_COLUMNS,
)
from .export import write_csv, export_all
from . import buques, fondo, nmea

__all__ = [
    "ParseOptions", "ParseResult", "parse_log_file",
    "NAV_COLUMNS", "META_COLUMNS", "EVENT_COLUMNS",
    "AIS_COLUMNS", "VESSEL_COLUMNS",
    "write_csv", "export_all", "buques", "fondo", "nmea",
]
