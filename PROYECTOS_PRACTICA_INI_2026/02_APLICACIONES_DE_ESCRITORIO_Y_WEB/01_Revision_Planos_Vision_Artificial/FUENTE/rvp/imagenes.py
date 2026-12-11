"""Lectura y escritura de imágenes compatibles con rutas Unicode en Windows, y limpieza de la imagen para el OCR."""
from pathlib import Path

import cv2
import numpy as np


def leer(ruta, gris=True):
    datos = np.fromfile(str(ruta), dtype=np.uint8)
    img = cv2.imdecode(datos, cv2.IMREAD_GRAYSCALE if gris else cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"No se pudo leer la imagen {Path(ruta).name}")
    return img


def guardar(ruta, img, extension=".png", parametros=None):
    ok, buffer = cv2.imencode(extension, img, parametros or [])
    if not ok:
        raise ValueError(f"No se pudo guardar la imagen {Path(ruta).name}")
    buffer.tofile(str(ruta))


def solo_texto(gris, px_mm, maximo_mm=20.0, largo_mm=8.0, lineas=True):
    """Copia de la imagen con solo la tinta del tamaño de una letra y las rectas horizontales y verticales: sin el resto
    del dibujo.

    El OCR de Windows estima la inclinación del texto con todas las rayas de la imagen: una vista isométrica (rectas a
    30°) le hace leer inclinado todo el mosaico y no reconoce ni los títulos de al lado (lee «scN-E. .S.» por
    «ISO VIEW / SCALE: N.T.S.»). Se conserva cada mancha de tinta conexa que cabe en ``maximo_mm`` (las letras, los
    números y los círculos chicos) con un píxel de borde, para no perder el suavizado de las letras; el dibujo, unido
    por sus líneas, forma manchas grandes y se borra. Las rectas horizontales y verticales de más de ``largo_mm`` se
    dejan: no inclinan la lectura y separan las celdas de una tabla (sin ellas el OCR junta «15-SEP-2016» con
    «AS-BUILT DRAWING»); con ``lineas=False`` también se borran. Con menos que leer, el OCR también tarda menos.
    Solo sirve para imágenes nítidas (PDF con el texto en trazos): en un escaneo las letras que tocan una línea se
    perderían con ella.
    """
    binaria = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
    n, etiquetas, stats, _ = cv2.connectedComponentsWithStats(binaria, connectivity=8)
    conservar = np.maximum(stats[:, cv2.CC_STAT_WIDTH], stats[:, cv2.CC_STAT_HEIGHT]) <= maximo_mm * px_mm
    conservar[0] = False  # el fondo
    mascara = conservar.astype(np.uint8)[etiquetas]
    del etiquetas
    largo = max(15, int(largo_mm * px_mm))
    for forma in ((largo, 1), (1, largo)) if lineas else ():
        mascara |= cv2.morphologyEx(binaria, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, forma)) > 0
    del binaria
    mascara = cv2.dilate(mascara, np.ones((3, 3), np.uint8))
    salida = np.full_like(gris, 255)
    np.copyto(salida, gris, where=mascara.astype(bool))
    return salida
