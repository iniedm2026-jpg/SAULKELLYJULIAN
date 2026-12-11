"""Estructura del plano a partir del texto posicionado: tablas, notas, tolerancias generales, vistas, cotas y globos.

Funciona con cualquier origen (``.idw``, PDF vectorial u OCR). Con un ``.idw`` aprovecha además los objetos de
Inventor (cada cota, nota, globo o tabla trae sus textos agrupados y las vistas traen su escala real).
Cada parte vive en su módulo: tablas.py, notas.py (notas y tolerancias), vistas.py, acotado.py (cotas) y globos.py;
las utilidades comunes están en base_texto.py. Este módulo las reúne y mantiene los nombres de siempre.
"""
from __future__ import annotations

from .acotado import COTA, ESCALA_ANTES, NOTA_ABAJO, PARTE_COTA, TIPICO, cotas  # noqa: F401
from .base_texto import (NUM, SIN_ESCALA, _alto, _solapa, _unir, agrupar_filas, altura_tipica, bloque_bajo,  # noqa: F401
                         del_grupo, fraccion, horizontal, renglones_texto, valor_escala)
from .globos import globos  # noqa: F401
from .notas import ENCABEZADO_NOTAS, ISO2768, PALABRAS_NUM, notas, tolerancias  # noqa: F401
from .tablas import CLAVE_FILA, COLUMNAS, PRIORIDAD_CLAVE, clave_columna, tablas  # noqa: F401
from .vistas import ESCALA_ILEGIBLE, ETIQUETA_VISTA, vistas  # noqa: F401


def analizar(hoja):
    """Completa en la hoja: tablas, notas, tolerancias, vistas, cotas y globos."""
    hoja.tablas = tablas(hoja)
    hoja.notas = notas(hoja)
    hoja.tolerancias = tolerancias(hoja)
    hoja.vistas = vistas(hoja)
    hoja.cotas = cotas(hoja)
    hoja.globos = globos(hoja)
    return hoja
