"""Estructura de líneas de una hoja vectorial: celdas cerradas por líneas (cajetín, tablas de revisiones y de partes).

En un escaneo, relectura.py saca las celdas de la imagen. En un PDF vectorial o un .idw, las líneas ya vienen del
archivo (hoja.lineas): se dibujan las rectas horizontales y verticales en una máscara y se buscan los rectángulos
cerrados con el mismo criterio que en los escaneos (relectura.celdas_imagen). Así el cajetín y las tablas se leen por
celdas en cualquier origen.
Las celdas de la franja de zonas (entre el marco y el borde exterior) no son del cajetín ni de una tabla: se descartan,
porque si no el cajetín se une por el marco con los recuadros del margen.
"""
from __future__ import annotations

import cv2
import numpy as np

PX_MM = 4.0  # resolución de la máscara: suficiente para separar celdas de 2.5 mm
ALTO_MAXIMO_GRANDE = 150  # mm: el recuadro del título de un cajetín ANSI E puede medir más de 40 mm de alto


def _mascara(hoja):
    """Máscara de las rectas horizontales y verticales de 2 mm o más (las de las vistas oblicuas no cierran celdas)."""
    ancho, alto = int(hoja.ancho_mm * PX_MM), int(hoja.alto_mm * PX_MM)
    mascara = np.zeros((alto, ancho), np.uint8)
    for l in hoja.lineas:
        x0, y0, x1, y1 = l[0], l[1], l[2], l[3]
        if isinstance(x0, str):
            continue
        dx, dy = abs(x1 - x0) * hoja.ancho_mm, abs(y1 - y0) * hoja.alto_mm
        if min(dx, dy) > 0.3 or max(dx, dy) < 2.0:
            continue
        cv2.line(mascara, (int(x0 * ancho), int(y0 * alto)), (int(x1 * ancho), int(y1 * alto)), 255, 1)
    return mascara


def _fuera_del_margen(celdas, hoja):
    """Celdas (normalizadas) dentro del marco interior; las de la franja de zonas se descartan."""
    from .marco import marco_lineas
    marcos = marco_lineas(hoja)
    if not marcos:
        return celdas
    m = marcos[0]
    return [c for c in celdas if m[0] <= (c[0] + c[2]) / 2 <= m[2] and m[1] <= (c[1] + c[3]) / 2 <= m[3]]


def celdas_vectoriales(hoja):
    """Celdas y grupos de celdas (normalizados) a partir de las líneas rectas del archivo. ([celdas], [bloques])."""
    from .relectura import bloques, celdas_imagen
    if not hoja.lineas or not hoja.ancho_mm or not hoja.alto_mm:
        return [], []
    mascara = _mascara(hoja)
    alto, ancho = mascara.shape
    celdas = celdas_imagen(mascara, PX_MM, ancho * alto)
    norm = _fuera_del_margen([(c[0] / ancho, c[1] / alto, c[2] / ancho, c[3] / alto) for c in celdas], hoja)
    px = [(c[0] * ancho, c[1] * alto, c[2] * ancho, c[3] * alto) for c in norm]
    grupos = bloques(px, PX_MM)
    return norm, [(g[0][0] / ancho, g[0][1] / alto, g[0][2] / ancho, g[0][3] / alto) for g in grupos]


def celdas_grandes(hoja):
    """Rectángulos cerrados más altos que una celda de tabla (hasta ALTO_MAXIMO_GRANDE mm y 8 % de la hoja), dentro del
    marco: el recuadro del título del cajetín. Solo hojas vectoriales; no se guardan en hoja.celdas para no tomar como
    celda el recuadro de una vista."""
    if not hoja.texto_vectorial or not hoja.lineas or not hoja.ancho_mm or not hoja.alto_mm:
        return []
    mascara = cv2.dilate(_mascara(hoja), np.ones((3, 3), np.uint8))
    alto, ancho = mascara.shape
    n, _, stats, _ = cv2.connectedComponentsWithStats(255 - mascara, connectivity=8)
    salida = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if x <= 1 or y <= 1 or x + w >= ancho - 1 or y + h >= alto - 1:
            continue  # exterior o borde del papel
        if h <= 40 * PX_MM or h > ALTO_MAXIMO_GRANDE * PX_MM or w < 2.5 * PX_MM or w * h > 0.08 * ancho * alto:
            continue  # las de hasta 40 mm ya están en hoja.celdas
        if area < 0.80 * w * h:
            continue
        salida.append((x / ancho, y / alto, (x + w) / ancho, (y + h) / alto))
    return _fuera_del_margen(salida, hoja)


def completar(hoja):
    """Pone hoja.celdas y hoja.bloques en hojas vectoriales que no los tienen (los escaneos los traen de relectura.py)."""
    if hoja.celdas or not hoja.texto_vectorial:
        return
    hoja.celdas, hoja.bloques = celdas_vectoriales(hoja)
