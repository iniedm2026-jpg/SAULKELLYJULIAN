"""Visión artificial sobre la imagen de cada hoja (OpenCV)."""
from __future__ import annotations

import math
import re

import cv2
import numpy as np

from . import imagenes

PALABRAS_ROTULO = [
    r"\bPLANO\b", r"\bDIBUJ", r"\bREVISAD", r"\bREVISO\b", r"\bAPROB", r"\bESCALA\b", r"\bFECHA\b",
    r"\bPROYECTO\b", r"\bHOJA\b", r"\bTITULO\b", r"\bDISEN", r"\bCONTRATO\b", r"\bREV\b", r"\bSCALE\b",
    r"\bDRAWN\b", r"\bCHECKED\b", r"\bAPPROVED\b", r"\bSHEET\b", r"\bDATE\b", r"\bLAMINA\b",
]
PALABRAS_SELLO = [r"\bSELLO\b", r"\bIDONEIDAD\b", r"\bLICENCIA\b", r"\bLIC\.\s*\d", r"\bJ\.?\s?T\.?\s?I\.?\s?A\b",
                  r"\bSTAMP\b", r"\bSEAL\b"]


class ImagenHoja:
    """Imagen binarizada de una hoja con utilidades de conversión de coordenadas."""

    def __init__(self, hoja):
        self.hoja = hoja
        self.gris = imagenes.leer(hoja.imagen)
        self.alto, self.ancho = self.gris.shape[:2]
        _, self.binaria = cv2.threshold(self.gris, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
        self._rects = None
        self._lineas = None

    @property
    def px_por_mm(self):
        if self.hoja.ancho_mm:
            return self.ancho / self.hoja.ancho_mm
        return max(self.ancho, self.alto) / 841.0  # supuesto: hoja A1 cuando no hay tamaño real

    def a_px(self, caja):
        return (int(caja[0] * self.ancho), int(caja[1] * self.alto), int(caja[2] * self.ancho), int(caja[3] * self.alto))

    def a_norm(self, x0, y0, x1, y1):
        return (max(0.0, x0 / self.ancho), max(0.0, y0 / self.alto), min(1.0, x1 / self.ancho), min(1.0, y1 / self.alto))

    def lineas(self):
        """Máscara de líneas horizontales y verticales largas (bordes de marco, rótulo y tablas)."""
        if self._lineas is None:
            largo = max(15, int(min(self.ancho, self.alto) / 60))
            h = cv2.morphologyEx(self.binaria, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (largo, 1)))
            v = cv2.morphologyEx(self.binaria, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, largo)))
            self._lineas = cv2.dilate(cv2.bitwise_or(h, v), np.ones((3, 3), np.uint8))
        return self._lineas

    def rectangulos(self):
        """Rectángulos cerrados formados por líneas (celdas, rótulo, marco). Cajas normalizadas."""
        if self._rects is None:
            contornos, _ = cv2.findContours(self.lineas(), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
            area_hoja = self.ancho * self.alto
            rects = []
            for c in contornos:
                x, y, w, h = cv2.boundingRect(c)
                if w < 12 or h < 8 or w * h < area_hoja * 0.00005:
                    continue
                if cv2.contourArea(c) / float(w * h) < 0.80:
                    continue
                rects.append(self.a_norm(x, y, x + w, y + h))
            self._rects = sorted(set(rects), key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
        return self._rects


def area(c):
    return max(0.0, c[2] - c[0]) * max(0.0, c[3] - c[1])


def contiene(caja, x, y):
    return caja[0] <= x <= caja[2] and caja[1] <= y <= caja[3]


def union(cajas):
    cajas = [c for c in cajas if c]
    if not cajas:
        return None
    return (min(c[0] for c in cajas), min(c[1] for c in cajas), max(c[2] for c in cajas), max(c[3] for c in cajas))


def expandir(caja, dx, dy=None):
    dy = dx if dy is None else dy
    return (max(0.0, caja[0] - dx), max(0.0, caja[1] - dy), min(1.0, caja[2] + dx), min(1.0, caja[3] + dy))


def detectar_marco(img: ImagenHoja):
    """Marco de la hoja: rectángulo que abarca al menos 55 % del área y no coincide con el borde del papel."""
    for r in reversed(img.rectangulos()):
        a = area(r)
        if a < 0.55:
            break
        if a < 0.995 and (r[0] > 0.002 or r[1] > 0.002):
            return r
    return None


def coincide(norm, patrones):
    return any(re.search(p, norm) for p in patrones)


def detectar_rotulo(img: ImagenHoja, textos):
    """Rótulo: rectángulo que concentra más etiquetas típicas del cuadro de títulos. Devuelve (caja, confianza)."""
    claves = [t for t in textos if coincide(t.norm, PALABRAS_ROTULO)]
    mejor, mejor_puntos = None, 0
    for r in img.rectangulos():
        a = area(r)
        if a < 0.004 or a > 0.40:
            continue
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        if cx < 0.45 and cy < 0.55:
            continue
        puntos = sum(1 for t in claves if contiene(r, t.cx, t.cy))
        if puntos > mejor_puntos or (puntos == mejor_puntos and mejor and a < area(mejor) and puntos > 0):
            mejor, mejor_puntos = r, puntos
    zona = [t for t in claves if t.cx > 0.45 or t.cy > 0.55]
    if mejor is not None and mejor_puntos >= 3 and mejor_puntos >= 0.7 * len(zona):
        return mejor, min(95, 55 + mejor_puntos * 6)
    # Rótulo unido al marco: se reconstruye con las celdas que contienen etiquetas del cuadro de títulos.
    celdas = []
    for t in zona:
        for r in img.rectangulos():
            if contiene(r, t.cx, t.cy) and area(r) > area(t.caja) * 1.5:
                if area(r) < 0.03:
                    celdas.append(r)
                break
    if len(set(celdas)) >= 3:
        caja = union(celdas)
        dentro = sum(1 for t in zona if contiene(caja, t.cx, t.cy))
        return caja, min(92, 50 + dentro * 4)
    if mejor is not None and mejor_puntos >= 3:
        return mejor, min(90, 50 + mejor_puntos * 6)
    if len(zona) >= 2:
        return expandir(union([t.caja for t in zona]), 0.02), min(70, 35 + len(zona) * 5)
    if mejor is not None and mejor_puntos >= 1:
        return mejor, 40
    return None, 0


def detectar_sellos(img: ImagenHoja, textos, zona=None):
    """Sellos circulares (Hough) y zonas rotuladas como sello. Devuelve lista de (caja, confianza, motivo)."""
    hallados = []
    escala = min(1.0, 2200 / max(img.ancho, img.alto))
    peq = cv2.resize(img.gris, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA) if escala < 1 else img.gris
    ppm = img.px_por_mm * escala
    rmin, rmax = int(11 * ppm), int(36 * ppm)
    if rmax > 6:
        suave = cv2.GaussianBlur(peq, (5, 5), 1.5)
        circulos = cv2.HoughCircles(suave, cv2.HOUGH_GRADIENT, dp=1.3, minDist=max(10, rmin * 2),
                                    param1=120, param2=45, minRadius=max(4, rmin), maxRadius=rmax)
        _, bin_peq = cv2.threshold(peq, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
        bin_peq = cv2.dilate(bin_peq, np.ones((3, 3), np.uint8))
        if circulos is not None:
            for x, y, r in np.round(circulos[0]).astype(int)[:40]:
                angulos = np.linspace(0, 2 * math.pi, 96, endpoint=False)
                tocados = np.zeros(len(angulos), bool)
                for dr in range(-4, 5):
                    xs = np.clip((x + (r + dr) * np.cos(angulos)).astype(int), 0, bin_peq.shape[1] - 1)
                    ys = np.clip((y + (r + dr) * np.sin(angulos)).astype(int), 0, bin_peq.shape[0] - 1)
                    tocados |= bin_peq[ys, xs] > 0
                borde = float(np.mean(tocados))
                interior = bin_peq[max(0, y - r // 2):y + r // 2, max(0, x - r // 2):x + r // 2]
                tinta = float(np.mean(interior > 0)) if interior.size else 0
                if borde < 0.80 or not 0.02 < tinta < 0.6:
                    continue
                caja = img.a_norm((x - r) / escala, (y - r) / escala, (x + r) / escala, (y + r) / escala)
                cx_n, cy_n, alto_n = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2, caja[3] - caja[1]
                if any(contiene(t.caja, cx_n, cy_n) and t.alto > alto_n * 0.5 for t in textos):
                    continue  # letra «O» de un texto grande, no un sello
                if zona and not contiene(expandir(zona, 0.08), (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2):
                    confianza = 55
                else:
                    confianza = 75
                hallados.append((caja, int(confianza + 20 * (borde - 0.8)), "Sello circular detectado"))
    for t in textos:
        if coincide(t.norm, PALABRAS_SELLO):
            caja = expandir(t.caja, 0.03, 0.04)
            if densidad_tinta(img, caja, excluir=[t.caja]) > 0.04:
                hallados.append((caja, 60, f"Zona de sello con contenido junto a «{t.texto}»"))
    return _sin_traslapes(hallados)


def _sin_traslapes(hallados):
    salida = []
    for h in sorted(hallados, key=lambda x: -x[1]):
        if all(_iou(h[0], s[0]) < 0.3 for s in salida):
            salida.append(h)
    return salida


def _iou(a, b):
    inter = area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))
    total = area(a) + area(b) - inter
    return inter / total if total else 0


def densidad_tinta(img: ImagenHoja, caja, excluir=()):
    """Proporción de píxeles con tinta en la caja, sin líneas de tabla ni las cajas excluidas."""
    x0, y0, x1, y1 = img.a_px(caja)
    if x1 - x0 < 3 or y1 - y0 < 3:
        return 0.0
    region = cv2.subtract(img.binaria[y0:y1, x0:x1], img.lineas()[y0:y1, x0:x1])
    region = region.copy()
    for e in excluir:
        ex0, ey0, ex1, ey1 = img.a_px(e)
        region[max(0, ey0 - y0 - 2):max(0, ey1 - y0 + 2), max(0, ex0 - x0 - 2):max(0, ex1 - x0 + 2)] = 0
    return float(np.count_nonzero(region)) / region.size


def celda_de(img: ImagenHoja, caja_texto, limite=None):
    """Celda (rectángulo) más pequeña que contiene el texto, opcionalmente dentro de un límite."""
    cx, cy = (caja_texto[0] + caja_texto[2]) / 2, (caja_texto[1] + caja_texto[3]) / 2
    for r in img.rectangulos():
        if contiene(r, cx, cy) and area(r) > area(caja_texto) * 1.5:
            if limite and area(r) > area(limite) * 0.9:
                return None
            return r
    return None


COLOR_MARCA = {"Alta": (192, 0, 0), "Media": (217, 100, 10), "Baja": (179, 134, 0), "Crítico": (192, 0, 0),
               "Mayor": (217, 100, 10), "Menor": (179, 134, 0), "Informativo": (47, 117, 181)}  # RGB, como en el visor
GRIS_MARCA = (107, 107, 107)


def _fuente_marcas(px):
    """Letra de las etiquetas: Segoe UI negrita (la del visor) o Arial negrita; la de PIL si no hay ninguna."""
    from PIL import ImageFont
    for nombre in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(nombre, px)
        except OSError:
            continue
    try:
        return ImageFont.load_default(px)
    except TypeError:
        return ImageFont.load_default()


def anotar(ruta_imagen, hallazgos, ruta_salida, ancho_max=2400):
    """Copia de la hoja con los hallazgos marcados como en el visor (marcas.disponer): rojo prioridad alta, naranja
    media, ocre baja y gris no verificable. Cada número de la lista aparece en la imagen: los hallazgos de una misma
    zona comparten el recuadro con una etiqueta cada uno, y los que no tienen zona van en una franja sobre la hoja."""
    from PIL import Image, ImageDraw

    from . import marcas
    gris = imagenes.leer(ruta_imagen)
    escala = min(1.0, ancho_max / gris.shape[1])
    if escala < 1:
        gris = cv2.resize(gris, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA)
    alto, ancho = gris.shape[:2]
    fuente = _fuente_marcas(max(14, ancho // 110))
    try:
        sube, baja = fuente.getmetrics()
    except AttributeError:
        sube, baja = 11, 3

    def medir(texto):
        return fuente.getlength(texto), sube + baja
    d = marcas.disponer(hallazgos, ancho, alto, medir)
    dy = d["alto_franja"]
    lienzo = Image.new("RGB", (ancho, alto + dy), "white")
    lienzo.paste(Image.fromarray(gris).convert("RGB"), (0, dy))
    dibujo = ImageDraw.Draw(lienzo)
    # líneas delgadas y por fuera de lo marcado (2.7.1): PIL dibuja el contorno hacia adentro de los límites, así que se
    # agrandan en el grosor más un pixel de aire y la línea no pisa el texto de una cota chica
    grosor = max(1, ancho // 1200)

    def color(h):
        if h.get("resultado") == "No verificable":
            return GRIS_MARCA
        return COLOR_MARCA.get(h.get("prioridad") or h.get("severidad"), (128, 128, 128))
    if dy:
        dibujo.line([(0, dy - 1), (ancho, dy - 1)], fill=(154, 165, 177), width=max(1, grosor // 2))
    for r in d["recuadros"]:
        x0, y0, x1, y1 = r["rect"]
        w = max(1, grosor // 2) if r.get("fino") else grosor
        dibujo.rectangle([x0 - w - 1, y0 + dy - w - 1, max(x0 + 4, x1) + w + 1, max(y0 + 4, y1) + dy + w + 1],
                         outline=color(r["hallazgos"][0]), width=w)
    for e in d["etiquetas"] + d["franja"]:
        x0, y0, x1, y1 = e["rect"]
        y0, y1 = y0 + dy, y1 + dy
        if e.get("hallazgo") is None:  # título de la franja
            dibujo.text((x0, (y0 + y1) / 2), e["texto"], font=fuente, fill=(38, 38, 38), anchor="lm")
            continue
        dibujo.rectangle([x0, y0, x1, y1], fill=color(e["hallazgo"]))
        dibujo.text(((x0 + x1) / 2, (y0 + y1) / 2), e["texto"], font=fuente, fill="white", anchor="mm")
    img = cv2.cvtColor(np.asarray(lienzo), cv2.COLOR_RGB2BGR)
    imagenes.guardar(ruta_salida, img, ".jpg", [cv2.IMWRITE_JPEG_QUALITY, 85])
    return ruta_salida
