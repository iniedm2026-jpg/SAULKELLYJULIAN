"""Segunda lectura de hojas escaneadas: líneas, celdas y OCR por zonas.

El OCR de la hoja completa falla en tres casos frecuentes de los planos escaneados:
- pierde las letras que tocan las líneas de una tabla (p, q, g, j: «So orte», «Descri ción», «Com onente»);
- junta en una línea el texto de celdas vecinas («16-Nov-2016 Como construido»);
- no lee caracteres sueltos: números de ítem y de globo, letras y números de las zonas del margen.
Por eso, en cada hoja sin texto vectorial:
1. Se extraen de la imagen las líneas horizontales y verticales (hoja.lineas) y las celdas que cierran (hoja.celdas).
2. Cada grupo de celdas (tablas y cajetín) se vuelve a leer sin las líneas y ampliado al doble. El texto se reparte por
   celda y reemplaza al de la primera lectura cuando reconoce más palabras.
3. Lo que sigue sin leer y es corto (celdas con tinta, palabras cortas sueltas en una celda con texto, globos ubicados
   por el detector, rótulos del margen) se lee en un mosaico: una columna de recortes entre dos palabras guía. El OCR
   de Windows no lee un carácter aislado, pero sí una columna de renglones.
4. La hoja girada 90° a cada lado da los textos verticales: cotas y las notas que las acompañan («4X 2210.0 LENGTH»).
La hoja llega ya en la orientación del dibujo (orientacion.py): imagen, textos, líneas y círculos están girados igual.
En un PDF con el texto en trazos (hoja.lectura["fuente_ocr"] == "trazos") la hoja girada se lee sin el dibujo
(imagenes.solo_texto), como la primera lectura.
Todo usa el OCR integrado de Windows, sin servicios externos. La imagen solo se usa para leer texto: no se miden cotas.
"""
from __future__ import annotations

import re
import tempfile
from pathlib import Path

import cv2
import numpy as np

from . import imagenes, ocr
from .documento import _texto
from .extraccion import TODAS_ETIQUETAS
from .ortografia import calidad
from .vision import contiene, union

GUIA = "ITEM"  # palabra guía del mosaico
ALTO_MOSAICO = 36  # alto en píxeles de cada recorte dentro del mosaico
FILAS_MOSAICO = 36
MAX_RECORTES = 160
MAX_RESTOS = 40  # textos cortos sin leer en celdas con texto (_sin_leer)
MAX_NOTAS = 30  # notas sin leer bajo el valor de una cota (_notas_de_cota)
LADO_MAXIMO = 9000  # el OCR de Windows admite hasta 10 000 px por lado
PNG_RAPIDO = [cv2.IMWRITE_PNG_COMPRESSION, 1]  # imágenes de trabajo: se escriben rápido
NUMERO_GLOBO = re.compile(r"\d{1,3}[A-Z]?")
REFERENCIA_GLOBO = re.compile(r"(?:[A-Z]{1,4}-)?\d{3,5}(?:-[A-Z0-9]{1,5}){0,3}")
DIGITOS = str.maketrans({"I": "1", "l": "1", "|": "1", "i": "1", "O": "0", "o": "0", "D": "0", "S": "5", "Z": "2", "B": "8"})


def aplica(hoja):
    return not hoja.texto_vectorial and bool(hoja.imagen_ocr or hoja.textos)


# ------------------------------------------------------------------ líneas y celdas
def _componentes(mascara, centros=False):
    n, etiquetas, stats, c = cv2.connectedComponentsWithStats(mascara, connectivity=8)
    return (n, etiquetas, stats, c) if centros else (n, etiquetas, stats)


def lineas_imagen(binaria, px_mm, cajas_texto=()):
    """Máscaras de líneas horizontales y verticales largas y sus segmentos (px).

    Se descartan los trazos verticales dentro de un texto: en un número de plano de 12 mm el trazo de un «1» es tan largo
    como una línea de tabla.
    """
    largo_h, largo_v = max(15, int(8 * px_mm)), max(15, int(7 * px_mm))
    grosor = max(3, int(1.6 * px_mm))  # el marco interior suele ser la línea más gruesa (1,4 mm en un ARCH E)
    hueco = max(3, int(0.4 * px_mm))  # cortes de un escaneo binarizado a lo largo de la línea
    salida, segmentos = [], []
    for horizontal, largo in ((True, largo_h), (False, largo_v)):
        forma = (lambda n: (n, 1)) if horizontal else (lambda n: (1, n))
        cerrada = cv2.morphologyEx(binaria, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, forma(hueco)))
        mascara = cv2.morphologyEx(cerrada, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, forma(largo)))
        n, etiquetas, stats, centros = _componentes(mascara, True)
        conservar = np.zeros(n, bool)
        for i in range(1, n):
            x, y, w, h, area = stats[i]
            # grosor medio (no el alto de la caja: una línea larga apenas girada en el escaneo ocupa varias filas)
            if area / max(1, w if horizontal else h) > grosor:
                continue
            cx, cy = centros[i]
            if not horizontal and any(c[0] <= cx <= c[2] and c[1] <= cy <= c[3] for c in cajas_texto):
                continue
            conservar[i] = True
            segmentos.append((float(x), float(cy), float(x + w), float(cy)) if horizontal
                             else (float(cx), float(y), float(cx), float(y + h)))
        salida.append((conservar[etiquetas] * 255).astype(np.uint8))
    return salida[0], salida[1], segmentos


def marco_lineas(segmentos, ancho, alto):
    """Marco interior a partir de las líneas largas: en cada lado, la más interior cerca del borde (las zonas quedan
    entre el borde del papel o una franja exterior y esta línea). None si falta algún lado."""
    hs = [s for s in segmentos if s[1] == s[3] and s[2] - s[0] >= 0.5 * ancho]
    vs = [s for s in segmentos if s[0] == s[2] and s[3] - s[1] >= 0.5 * alto]
    arriba = [s[1] for s in hs if s[1] < 0.15 * alto]
    abajo = [s[1] for s in hs if s[1] > 0.85 * alto]
    izquierda = [s[0] for s in vs if s[0] < 0.15 * ancho]
    derecha = [s[0] for s in vs if s[0] > 0.85 * ancho]
    if not (arriba and abajo and izquierda and derecha):
        return None
    return (max(izquierda) / ancho, max(arriba) / alto, min(derecha) / ancho, min(abajo) / alto)


def _lineas_unidas(m_h, m_v, px_mm, hueco_mm=1.6):
    """Máscara de líneas para buscar celdas, con los cortes de una misma línea cerrados a lo largo de ella.

    En un escaneo binarizado el borde fino de una tabla sale punteado y con huecos de más de un milímetro (Anexo 32: el
    borde izquierdo de la lista de partes junto al ítem 4): la celda no cierra y su contenido no se relee. Se cierra solo
    entre tramos que ya son líneas largas (horizontal con horizontal, vertical con vertical), sin crear rayas nuevas."""
    k = max(3, int(hueco_mm * px_mm))
    h = cv2.morphologyEx(m_h, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (k, 1)))
    v = cv2.morphologyEx(m_v, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (1, k)))
    return cv2.bitwise_or(h, v)


def celdas_imagen(mascara_lineas, px_mm, area_hoja):
    """Rectángulos cerrados por líneas con tamaño de celda de tabla o de cajetín (px)."""
    cerrada = cv2.dilate(mascara_lineas, np.ones((3, 3), np.uint8))
    n, etiquetas, stats = _componentes(255 - cerrada)
    alto_img, ancho_img = mascara_lineas.shape
    salida = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if x <= 1 or y <= 1 or x + w >= ancho_img - 1 or y + h >= alto_img - 1:
            continue  # exterior o borde del papel
        if w < 2.5 * px_mm or h < 1.8 * px_mm or h > 40 * px_mm or w > 300 * px_mm or w * h > 0.05 * area_hoja:
            continue
        if area < 0.80 * w * h:
            continue  # no es un rectángulo
        salida.append((x, y, x + w, y + h))
    return salida


def bloques(celdas, px_mm):
    """Grupos de celdas vecinas (tablas, cajetín): [(caja, [índices])]."""
    tol = 1.5 * px_mm
    padre = list(range(len(celdas)))

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i
    for i, a in enumerate(celdas):
        for j in range(i + 1, len(celdas)):
            b = celdas[j]
            if a[0] - tol <= b[2] and b[0] - tol <= a[2] and a[1] - tol <= b[3] and b[1] - tol <= a[3]:
                padre[raiz(i)] = raiz(j)
    grupos = {}
    for i in range(len(celdas)):
        grupos.setdefault(raiz(i), []).append(i)
    return [(union([celdas[i] for i in g]), g) for g in grupos.values() if len(g) >= 2]


# ------------------------------------------------------------------ recortes
def _caja_tinta(g, minimo=6, umbral=128):
    """Caja (x0, y0, x1, y1) de la tinta sin motas sueltas (restos de líneas o polvo del escaneo). None si no hay."""
    if g.size == 0:
        return None
    n, _, stats = _componentes(((g < umbral) * 255).astype(np.uint8))
    piezas = [stats[i] for i in range(1, n) if stats[i][4] >= minimo]
    if not piezas:
        return None
    return (min(p[0] for p in piezas), min(p[1] for p in piezas), max(p[0] + p[2] for p in piezas),
            max(p[1] + p[3] for p in piezas))


def _ajustar(g, margen=3, minimo=6, umbral=128):
    """Recorte ajustado a la tinta. None si no hay tinta."""
    c = _caja_tinta(g, minimo, umbral)
    if c is None:
        return None
    recorte = g[max(0, c[1] - margen):c[3] + margen, max(0, c[0] - margen):c[2] + margen]
    return recorte if recorte.size else None


def _tinta_corta(g, px_mm):
    """La celda tiene tinta con forma de texto corto (1 a 4 caracteres)."""
    if g.shape[0] < 6 or g.shape[1] < 6:
        return False
    c = _caja_tinta(g[2:-2, 2:-2], max(6, int((0.3 * px_mm) ** 2)))
    if c is None:
        return False
    alto, ancho = c[3] - c[1], c[2] - c[0]
    return 1.0 * px_mm <= alto <= 8 * px_mm and ancho <= 6 * alto


def _sin_leer(limpia, celda, cajas_texto, px_mm, excluir=(), maximo=3):
    """Textos cortos de una celda con texto que la primera lectura saltó («REV» leído y «UA» debajo no: el OCR de
    Windows pierde las palabras cortas sueltas): [(caja px, recorte)].

    Solo tinta con forma de letras de la altura de las ya leídas en la celda (sueltas, alineadas y a lo más seis); si
    queda un trazo mayor (una firma, un logotipo, un sello) la celda no se toca. ``excluir``: cajas px que no son texto
    del dibujo (las imágenes pegadas en un PDF con el texto en trazos: firmas y logotipos)."""
    x0, y0, x1, y1 = (int(v) for v in celda)
    dentro = [c for c in cajas_texto if x0 <= (c[0] + c[2]) / 2 <= x1 and y0 <= (c[1] + c[3]) / 2 <= y1]
    if not dentro or x1 - x0 < 8 or y1 - y0 < 8:
        return []
    alto = sorted(c[3] - c[1] - 4 for c in dentro)[len(dentro) // 2]  # las cajas traen 2 px de margen por lado
    if alto < max(6, 0.8 * px_mm):
        return []
    b = 2  # sin el borde de la celda
    tinta = (limpia[y0 + b:y1 - b, x0 + b:x1 - b] < 128).astype(np.uint8)
    m = max(2, int(0.25 * alto))
    for c in list(cajas_texto) + list(excluir):  # lo ya leído (de esta celda o de una vecina que la cruza)
        tinta[max(0, int(c[1]) - y0 - b - m):max(0, int(c[3]) - y0 - b + m),
              max(0, int(c[0]) - x0 - b - m):max(0, int(c[2]) - x0 - b + m)] = 0
    n, _, stats = _componentes(tinta)
    piezas = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if max(w, h) > 1.6 * alto:
            if min(w, h) <= max(3, 0.2 * alto):
                continue  # raya corta que no se tomó como línea (el separador de dos celdas de un renglón bajo)
            return []  # firma, logotipo o resto de dibujo: no se lee
        # también las minúsculas (más bajas): así la «P» de «Parte» queda en su palabra y no se lee sola
        if h >= 0.35 * alto and w <= 1.6 * alto and area >= 0.1 * w * h:
            piezas.append((x, y, x + w, y + h))
    if not piezas or len(piezas) > 12:
        return []
    # piezas vecinas de un mismo renglón: una palabra
    piezas.sort(key=lambda c: c[0])
    palabras = []
    for c in piezas:
        p = next((p for p in palabras if min(p[3], c[3]) - max(p[1], c[1]) >= 0.5 * min(p[3] - p[1], c[3] - c[1])
                  and -0.2 * alto <= c[0] - p[2] <= 0.8 * alto), None)
        if p:
            p[:] = [min(p[0], c[0]), min(p[1], c[1]), max(p[2], c[2]), max(p[3], c[3]), p[4] + 1]
        else:
            palabras.append([*c, 1])
    salida = []
    for p in palabras:
        if p[4] > 6 or p[2] - p[0] > 6 * alto:
            continue
        caja = (x0 + b + p[0], y0 + b + p[1], x0 + b + p[2], y0 + b + p[3])
        if any(min(caja[3], c[3]) - max(caja[1], c[1]) >= 0.5 * (caja[3] - caja[1])
               and max(c[0] - caja[2], caja[0] - c[2]) < 1.5 * alto for c in cajas_texto):
            continue  # pegado a un texto leído del mismo renglón: un trozo de esa palabra («W» de «WATER»), no otra
        r = limpia[max(0, caja[1] - 3):caja[3] + 3, max(0, caja[0] - 3):caja[2] + 3]
        if r.size:
            salida.append((caja, r))
    return salida[:maximo]


def _notas_de_cota(limpia, textos, cajas_texto, ancho, alto):
    """Notas cortas sin leer justo debajo del valor de una cota («639» / «REF»): [(caja px, recorte)].

    El OCR de la hoja lee el valor y salta la palabra corta del renglón de abajo, sobre todo cuando la línea de cota
    pasa entre los dos. Bajo cada número solo y horizontal se busca tinta de la altura de sus cifras que forme una
    palabra de 2 a 6 letras que nadie leyó. Se lee en el mosaico y solo se acepta una nota de cota (NOTA_SOLA)."""
    umbral = _umbral_tinta(limpia)
    salida = []
    for t in textos:
        if t.origen != "ocr" or t.rotacion or not COTA_SUELTA.match(t.texto.strip()):
            continue
        x0, y0, x1, y1 = t.caja[0] * ancho, t.caja[1] * alto, t.caja[2] * ancho, t.caja[3] * alto
        h = y1 - y0
        if h < 6:
            continue
        zx0, zy0 = max(0, int(x0 - 0.8 * h)), max(0, int(y1 + 0.15 * h))
        zx1, zy1 = min(ancho, int(x1 + 0.8 * h)), min(alto, int(y1 + 1.9 * h))
        if zx1 - zx0 < h or zy1 - zy0 < 0.8 * h:
            continue
        tinta = (limpia[zy0:zy1, zx0:zx1] < umbral).astype(np.uint8)
        m = int(0.15 * h)
        for c in cajas_texto:  # lo ya leído
            if c[2] >= zx0 and c[0] <= zx1 and c[3] >= zy0 and c[1] <= zy1:
                tinta[max(0, int(c[1]) - zy0 - m):max(0, int(c[3]) - zy0 + m),
                      max(0, int(c[0]) - zx0 - m):max(0, int(c[2]) - zx0 + m)] = 0
        n, _, stats = _componentes(tinta)
        piezas = sorted((x, y, x + w, y + hh) for x, y, w, hh, area in (stats[i] for i in range(1, n))
                        if 0.55 * h <= hh <= 1.4 * h and w <= 1.6 * h and area >= 0.1 * w * hh)
        if not 2 <= len(piezas) <= 6:
            continue
        centro = sorted((p[1] + p[3]) / 2 for p in piezas)[len(piezas) // 2]
        if any(abs((p[1] + p[3]) / 2 - centro) > 0.35 * h for p in piezas) or \
                any(b[0] - a[2] > 0.9 * h for a, b in zip(piezas, piezas[1:])):
            continue  # no es una palabra de un renglón
        caja = (zx0 + min(p[0] for p in piezas), zy0 + min(p[1] for p in piezas),
                zx0 + max(p[2] for p in piezas), zy0 + max(p[3] for p in piezas))
        r = limpia[max(0, caja[1] - 3):caja[3] + 3, max(0, caja[0] - 3):caja[2] + 3]
        if r.size:
            salida.append((caja, r))
    return salida


def _tapado(textos, caja, ancho, alto):
    """Un texto ya leído cubre buena parte de la caja (px) o sigue pegado en el mismo renglón: la segunda lectura de
    la celda leyó esa palabra, o el recorte es la letra que le faltaba a otra («P» de «Parte» leída «arte»)."""
    x0, y0, x1, y1 = caja
    area = max(1.0, (x1 - x0) * (y1 - y0))
    h = y1 - y0
    for t in textos:
        a, b, c, d = t.caja[0] * ancho, t.caja[1] * alto, t.caja[2] * ancho, t.caja[3] * alto
        ix, iy = min(x1, c) - max(x0, a), min(y1, d) - max(y0, b)
        if ix > 0 and iy > 0 and ix * iy >= 0.3 * area:
            return True
        if iy >= 0.5 * h and max(a - x1, x0 - c) < 1.5 * h:
            return True
    return False


GIROS_GLOBO = ("", "cw", "ccw")  # el globo derecho primero; después leído girado a la derecha y a la izquierda
ROTACION_GIRO = {"": 0.0, "cw": 90.0, "ccw": 270.0}  # rotación (antihoraria) del texto que se lee con ese giro


def _interior_globo(gris, caja, giro=""):
    """Interior de un globo sin su borde, girado ``giro`` para leerlo: {"numero": (recorte, caja px),
    "referencia": (recorte, caja px)} o None.

    La caja del número es la del globo, salvo en un globo partido (número arriba de una raya y el plano de referencia
    abajo: «5 / M-3828»): ahí el número es la mitad de arriba, porque con la raya y la referencia el recorte no es un
    número y el OCR no lo lee, y la mitad de abajo se lee aparte como referencia. «Arriba» es en el sentido de lectura:
    en un globo girado (dibujo de lado) la raya es vertical y el número queda a un costado."""
    x0, y0, x1, y1 = caja
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    a = int(min(x1 - x0, y1 - y0) / 2 * 0.72)
    if a < 4:
        return None
    gx0, gy0 = max(0, int(cx - a)), max(0, int(cy - a))
    g = gris[gy0:int(cy + a), gx0:int(cx + a)].copy()
    yy, xx = np.ogrid[:g.shape[0], :g.shape[1]]
    radio2 = (a * 0.98) ** 2
    g[(xx - g.shape[1] / 2) ** 2 + (yy - g.shape[0] / 2) ** 2 > radio2] = 255
    alto, ancho = g.shape[:2]
    if giro:
        g = cv2.rotate(g, GIROS[giro])

    def en_hoja(f0, f1):
        """Caja px de las filas [f0, f1) del recorte girado."""
        if giro == "cw":  # fila del girado = columna x del original
            return (gx0 + f0, y0, gx0 + f1, y1)
        if giro == "ccw":  # fila del girado = columna ancho - 1 - x
            return (gx0 + ancho - f1, y0, gx0 + ancho - f0, y1)
        return (x0, gy0 + f0, x1, gy0 + f1)
    partes = {"numero": (g, caja)}
    # raya del globo partido: una fila cerca del centro con tinta en casi toda la cuerda del círculo
    filas = (g < 128).sum(axis=1)
    centro = g.shape[0] / 2
    for y in range(max(1, int(centro - a / 3)), min(g.shape[0] - 1, int(centro + a / 3) + 1)):
        cuerda = 2 * max(0.0, radio2 - (y - centro) ** 2) ** 0.5
        if cuerda > 0 and filas[y] >= 0.8 * cuerda:
            arriba = max(1, y - 1)
            partes = {"numero": (g[:arriba], en_hoja(0, arriba) if giro else (x0, y0, x1, gy0 + arriba)),
                      "referencia": (g[y + 2:], en_hoja(y + 2, g.shape[0]) if giro else (x0, gy0 + y + 2, x1, y1))}
            break
    salida = {}
    for parte, (recorte, caja_parte) in partes.items():
        recorte = _ajustar(recorte) if recorte.size else None
        if recorte is not None:
            salida[parte] = (recorte, caja_parte)
    return salida if "numero" in salida else None


def _palabra(texto, alto):
    from PIL import Image, ImageDraw, ImageFont
    from .fuentes import archivo_fuente
    try:
        fuente = ImageFont.truetype(str(archivo_fuente("arial", False)), int(alto * 0.62))
    except OSError:
        fuente = ImageFont.load_default()
    ancho = int(fuente.getlength(texto)) + 4
    lienzo = Image.new("L", (ancho, alto), 255)
    ImageDraw.Draw(lienzo).text((2, alto // 2), texto, font=fuente, fill=0, anchor="lm")
    return np.array(lienzo)


def mosaicos(recortes, alto=ALTO_MOSAICO):
    """Columnas de recortes entre dos palabras guía: [(imagen, [(x0, y0, x1, y1) de cada recorte])]."""
    guia = _palabra(GUIA, alto)
    hueco = np.full((alto, int(alto * 0.6)), 255, np.uint8)
    filas = []
    for g in recortes:
        f = alto / max(1, g.shape[0])
        e = cv2.resize(g, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
        if e.shape[1] > 8 * alto:
            e = cv2.resize(e, (8 * alto, alto), interpolation=cv2.INTER_AREA)
        filas.append(e)
    salida = []
    paso, margen = int(alto * 2.2), 60
    for inicio in range(0, len(filas), FILAS_MOSAICO):
        grupo = filas[inicio:inicio + FILAS_MOSAICO]
        ancho = margen * 2 + guia.shape[1] * 2 + hueco.shape[1] * 2 + max(e.shape[1] for e in grupo)
        lienzo = np.full((margen * 2 + paso * len(grupo), max(ancho, 600)), 255, np.uint8)
        lugares = []
        for k, e in enumerate(grupo):
            y = margen + k * paso
            fila = np.hstack([guia, hueco, e, hueco, guia])
            lienzo[y:y + alto, margen:margen + fila.shape[1]] = fila
            x0 = margen + guia.shape[1] + hueco.shape[1]
            lugares.append((x0, y, x0 + e.shape[1], y + alto))
        salida.append((lienzo, lugares))
    return salida


def _escalar(g, alto):
    f = alto / max(1, g.shape[0])
    return cv2.resize(g, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC if f > 1 else cv2.INTER_AREA)


def filas_sueltas(recortes, alto, separacion, por_fila=14, margen=60):
    """Recortes de un carácter puestos en fila, como una palabra: [(imagen, lugares, índices)].

    El OCR de Windows no lee un carácter aislado, pero sí una fila de ellos (devuelve una palabra o varias). Las filas
    cortas se repiten hasta tener al menos seis caracteres: dan contexto al OCR y cada copia vota.
    """
    if not recortes:
        return []
    filas = -(-len(recortes) // por_fila)
    tamano = -(-len(recortes) // filas)
    salida = []
    for inicio in range(0, len(recortes), tamano):
        indices = list(range(inicio, min(len(recortes), inicio + tamano)))
        while len(indices) < 6:
            indices += indices[:6 - len(indices)]
        paso = int(alto * separacion)
        grupo = [_escalar(recortes[i], alto) for i in indices]
        ancho = margen * 2 + sum(e.shape[1] for e in grupo) + paso * (len(grupo) - 1)
        lienzo = np.full((alto + margen * 2, max(ancho, 400)), 255, np.uint8)
        x, lugares = margen, []
        for e in grupo:
            lienzo[margen:margen + alto, x:x + e.shape[1]] = e
            lugares.append((x, margen, x + e.shape[1], margen + alto))
            x += e.shape[1] + paso
        salida.append((lienzo, lugares, indices))
    return salida


# ------------------------------------------------------------------ hoja ampliada y girada
GIROS = {"cw": cv2.ROTATE_90_CLOCKWISE, "ccw": cv2.ROTATE_90_COUNTERCLOCKWISE}
COTA_SUELTA = re.compile(r"^(?:\d+X\s+)?(?:R|⌀|Ø)?\s*(?:\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)(?:\s*°)?(?:\s*±\s*\d*\.?\d+)?$")
CORTOS_CAJETIN = re.compile(r"^(A[0-4]|ARCH\s*[A-E]1?|ANSI\s*[A-E]|B2|\d{1,2}\s*(?:DE|/|OF)\s*\d{1,2})$", re.I)
VOLTEADAS = str.maketrans({"6": "9", "9": "6"})  # cifras que leídas de cabeza cambian (0, 1 y 8 no)


def paginas(limpia, gris, factor):
    """Trabajos de OCR de la hoja completa: girada 90° a cada lado sin líneas largas (cotas verticales) y, si el texto
    es pequeño, ampliada tal cual (con las líneas el OCR separa mejor las celdas angostas del cajetín: «1 de 2», «A3»)."""
    def escalar(img):
        return img if factor == 1 else cv2.resize(img, None, fx=factor, fy=factor, interpolation=cv2.INTER_CUBIC)
    imagen = escalar(limpia)
    salida = [{"tipo": "pagina", "giro": g, "factor": factor, "imagen": cv2.rotate(imagen, GIROS[g]),
               "alto": imagen.shape[0], "ancho": imagen.shape[1]} for g in GIROS]
    if factor > 1.2:
        ampliada = escalar(gris)
        salida.insert(0, {"tipo": "pagina", "giro": "", "factor": factor, "imagen": ampliada,
                          "alto": ampliada.shape[0], "ancho": ampliada.shape[1]})
    return salida


def _caja_en_hoja(caja, t):
    """Caja de una lectura de la hoja girada o ampliada, en píxeles de la imagen original."""
    a, b, c, d = caja
    if t["giro"] == "cw":  # (x, y) → (alto - 1 - y, x)
        x0, x1, y0, y1 = b, d, t["alto"] - 1 - c, t["alto"] - 1 - a
    elif t["giro"] == "ccw":  # (x, y) → (y, ancho - 1 - x)
        x0, x1, y0, y1 = t["ancho"] - 1 - d, t["ancho"] - 1 - b, a, c
    else:
        x0, y0, x1, y1 = a, b, c, d
    f = t["factor"]
    return x0 / f, y0 / f, x1 / f, y1 / f


def _cifras_ocr(texto):
    """Número leído con letras parecidas («6C0» → 600); None si no queda una cota."""
    s = texto.strip().replace(",", ".")
    if sum(ch.isdigit() for ch in s) < 2:
        return None
    s = re.sub(r"(?<=\d)[CDOo](?=\d|$)|(?<=^)[Oo](?=\d)", "0", s).translate(DIGITOS) if re.search(r"\d", s) else s
    return s if COTA_SUELTA.match(s) else None


NOTA_COTA = re.compile(r"\s+(\(?REF\.?\)?|TYP\.?|T[IÍ]P\.?|MIN\.?|MAX\.?|NOM\.?)$", re.I)
NOTA_SOLA = re.compile(r"\(?REF\.?\)?|TYP\.?|T[IÍ]P\.?|MIN\.?|MAX\.?|NOM\.?|BASIC|B[AÁ]SICA?")


def _cota_ocr(texto):
    """Cota leída con OCR con su nota al final («23540 REF», «6000 TYP»); None si no es una cota."""
    m = NOTA_COTA.search(texto.strip())
    if not m:
        return _cifras_ocr(texto)
    valor = _cifras_ocr(texto.strip()[:m.start()])
    return f"{valor} {m.group(1).upper()}" if valor else None


def _resto_de_lado(x):
    """Texto de la primera lectura que puede ser un texto vertical leído de lado: dos o tres letras sueltas («co» por
    «589»). El OCR no lee un texto vertical, pero a veces devuelve restos así."""
    return x is not None and x.origen == "ocr" and not x.rotacion and len(x.texto.replace(" ", "")) <= 3


def _vertical_ocr(texto):
    """Texto vertical con palabras que no es una cota sola: la nota de una cota («4X 2210.0 LENGTH», «CONDUIT VALVE
    ROD»), un rótulo. Se acepta solo si casi todo es palabras conocidas o cifras y trae una palabra conocida de cuatro
    letras o más: leída al revés (la hoja girada al otro lado) la misma línea da letras sin sentido («HIONBI 9ZE6L»),
    a veces con una palabra corta suelta («-n ORO»)."""
    from .ortografia import es_palabra
    texto = re.sub(r"\s+", " ", texto).strip()
    letras = sum(ch.isalnum() for ch in texto)
    if letras < 4 or not any(es_palabra(p) for p in re.findall(r"[A-Za-z]{4,}", texto)):
        return None
    return texto if calidad([texto]) >= 0.8 * letras else None


def lecturas_pagina(t, lineas_ocr, ancho, alto, px_mm, marco, existentes):
    """Textos nuevos de una lectura de la hoja girada o ampliada: cotas que la primera lectura no tiene y, ampliada,
    tamaño de hoja y «1 de 2» del cajetín. ``existentes``: [(caja px, texto o None)].

    Devuelve (nuevos, sobran). No reemplaza nada de lo ya leído, salvo los restos de la misma cota vertical leída de lado
    en la primera lectura (_resto_de_lado): la cota leída en la hoja girada los reemplaza (``sobran``)."""
    nuevos, sobran = [], []
    for linea in lineas_ocr:
        x0, y0, x1, y1 = _caja_en_hoja(linea["caja_px"], t)
        cx, cy = (x0 + x1) / 2 / ancho, (y0 + y1) / 2 / alto
        if marco and not contiene(marco, cx, cy):
            continue
        tapados = [x for e, x in existentes if e[0] - 3 <= cx * ancho <= e[2] + 3 and e[1] - 3 <= cy * alto <= e[3] + 3]
        if tapados and not (t["giro"] and all(_resto_de_lado(x) for x in tapados)):
            continue  # ya leído en la primera lectura
        restos = []
        if t["giro"]:  # restos de la cota leída de lado dentro de su caja
            restos = [x for e, x in existentes if _resto_de_lado(x)
                      and x0 <= (e[0] + e[2]) / 2 <= x1 and y0 <= (e[1] + e[3]) / 2 <= y1]
        texto = linea["texto"].strip()
        if t["giro"]:
            # un texto vertical es más alto que ancho: su alto es el largo del texto y su ancho, el alto de la letra. Uno
            # de dos cifras («15») apenas; el largo debe alcanzar para sus caracteres (unos 0,42 del alto de la letra
            # cada uno): las marcas repetidas de un dibujo leídas como «12.1» son más cortas. Un solo carácter girado
            # puede verse igual de lado («0», «X»): ese no se toma
            alnum = sum(ch.isalnum() for ch in texto)
            otros = sum(not ch.isalnum() and not ch.isspace() for ch in texto)
            if (y1 - y0) < (max(0.85, 0.42 * alnum + 0.15 * otros) if alnum >= 2 else 1.3) * (x1 - x0):
                continue
            valor = _cota_ocr(texto)
            if valor and re.fullmatch(r"0\d+", valor) and set(valor) <= set("01689"):
                valor = valor[::-1].translate(VOLTEADAS)  # «009»: el «600» leído de cabeza
            elif valor and re.fullmatch(r"0[1-9]\d+", valor):
                valor = "⌀" + valor[1:]  # no se lee de cabeza («3» no da una cifra): el «⌀» leído como «0» («0130»)
            if not valor or re.fullmatch(r"0\d+", valor):
                valor = _vertical_ocr(texto)
            if not valor:
                continue
            nuevo = _texto(valor, _norm((x0, y0, x1, y1), ancho, alto), (x1 - x0) / px_mm, "ocr",
                           rotacion=90 if t["giro"] == "cw" else 270)
        else:
            valor = _cifras_ocr(texto) or (texto if CORTOS_CAJETIN.match(texto) else None)
            if not valor:
                continue
            nuevo = _texto(valor, _norm((x0, y0, x1, y1), ancho, alto), (y1 - y0) / px_mm, "ocr")
        if nuevo:
            nuevos.append(nuevo)
            sobran += [x for x in tapados + restos if all(x is not s for s in sobran)]
            existentes.append(((x0, y0, x1, y1), None))
    return nuevos, sobran


def _lectura_fila(lineas, lugares):
    """Carácter leído para cada recorte de una fila de sueltos ("" si no se pudo asignar con seguridad).

    Cada palabra cubre uno o varios recortes; se asigna carácter por carácter solo si coinciden en número.
    """
    leidos = [""] * len(lugares)
    for linea in lineas:
        for p in linea.get("palabras") or []:
            a, b, c, d = p["caja_px"]
            # el «4» abierto de las fuentes técnicas (ISOCPEUR, Simplex) sale como «1+»
            texto = re.sub(r"[1lI|]\+", "4", re.sub(r"\s+", "", p["texto"]))
            cubiertos = [i for i, (x0, y0, x1, y1) in enumerate(lugares)
                         if a - 6 <= (x0 + x1) / 2 <= c + 6 and b - 10 <= (y0 + y1) / 2 <= d + 10]
            if not cubiertos or not texto:
                continue
            if len(texto) == len(cubiertos):
                for i, ch in zip(cubiertos, texto):
                    leidos[i] = ch
                continue
            # cantidades distintas: cada carácter va al recorte más cercano a su posición estimada en la palabra;
            # solo quedan los recortes que reciben exactamente un carácter
            asignados = {}
            for j, ch in enumerate(texto):
                x = a + (j + 0.5) * (c - a) / len(texto)
                i = min(cubiertos, key=lambda i: abs((lugares[i][0] + lugares[i][2]) / 2 - x))
                asignados.setdefault(i, []).append(ch)
            for i, chs in asignados.items():
                if len(chs) == 1:
                    leidos[i] = chs[0]
    return leidos


def _lectura_mosaico(lineas, lugar):
    """Texto leído en la fila del recorte, sin las palabras guía."""
    x0, y0, x1, y1 = lugar
    palabras = []
    for linea in lineas:
        for p in linea.get("palabras") or []:
            a, b, c, d = p["caja_px"]
            cx, cy = (a + c) / 2, (b + d) / 2
            if y0 - 4 <= cy <= y1 + 4 and x0 - 12 <= cx <= x1 + 12:
                texto = re.sub(GUIA, "", p["texto"], flags=re.I).strip()
                if texto:
                    palabras.append((a, texto))
    return " ".join(t for _, t in sorted(palabras))


# ------------------------------------------------------------------ texto por celda
def _renglones(palabras):
    """Agrupa palabras [(texto, caja_px)] en renglones [(texto, caja_px)], separando huecos grandes."""
    salida = []
    for texto, caja in sorted(palabras, key=lambda p: (p[1][1] + p[1][3]) / 2):
        cy, h = (caja[1] + caja[3]) / 2, caja[3] - caja[1]
        destino = next((r for r in salida if abs(r["cy"] - cy) <= 0.5 * min(h, r["h"])), None)
        if destino is None:
            salida.append({"cy": cy, "h": h, "palabras": [(texto, caja)]})
        else:
            destino["palabras"].append((texto, caja))
    renglones = []
    for r in salida:
        ps = sorted(r["palabras"], key=lambda p: p[1][0])
        grupo = [ps[0]]
        for anterior, p in zip(ps, ps[1:]):
            if p[1][0] - anterior[1][2] > 2.2 * r["h"]:
                renglones.append(grupo)
                grupo = []
            grupo.append(p)
        renglones.append(grupo)
    return [(" ".join(t for t, _ in g), union([c for _, c in g])) for g in renglones]


def _norm(caja, ancho, alto):
    return (caja[0] / ancho, caja[1] / alto, caja[2] / ancho, caja[3] / alto)


def _cruzan(a, b):
    """Las dos cajas comparten superficie."""
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def _area(c):
    return (c[2] - c[0]) * (c[3] - c[1])


def _separadores(textos):
    """Separadores entre cifras («7/16», «1.219», «27-08-2024», «1:20») de una lectura."""
    return sum(len(re.findall(r"\d\s?[/.:-]\s?\.?\d", t.texto)) for t in textos)


def _junto_en_renglon(a, b, ancho, alto):
    """Dos textos del mismo renglón separados a lo ancho por menos que el hueco que separa celdas (_renglones)."""
    ca, cb = a.caja, b.caja
    ha, hb = (ca[3] - ca[1]) * alto, (cb[3] - cb[1]) * alto
    if min(ca[3], cb[3]) - max(ca[1], cb[1]) < 0.5 * min(ca[3] - ca[1], cb[3] - cb[1]):
        return False
    hueco = (max(ca[0], cb[0]) - min(ca[2], cb[2])) * ancho
    return 0 <= hueco <= 2.2 * min(ha, hb)


def _tapa(nuevo, viejo):
    """El texto nuevo ocupa el lugar del viejo, o el viejo no vale la pena: se cruzan en el mismo renglón, o el viejo
    no reconoce ninguna palabra ni cifra (un resto de firma leído como «d'»)."""
    a, b = nuevo.caja, viejo.caja
    if calidad([viejo.texto]) < 1:
        return True
    if min(a[3], b[3]) - max(a[1], b[1]) <= 0.3 * min(a[3] - a[1], b[3] - b[1]):
        return False  # otro renglón de la celda
    return min(a[2], b[2]) > max(a[0], b[0])


# ------------------------------------------------------------------ segunda lectura
def mejorar(hoja, config, globos=(), marco=None):
    """Segunda lectura de una hoja escaneada. ``globos``: cajas normalizadas del detector; ``marco``: caja del marco.

    Completa hoja.lineas, hoja.celdas, hoja.bloques y hoja.lectura y mejora hoja.textos.
    """
    ruta = hoja.imagen_ocr or hoja.imagen
    try:
        gris = imagenes.leer(ruta)
    except (OSError, ValueError):
        return
    alto, ancho = gris.shape[:2]
    px_mm = ancho / hoja.ancho_mm if hoja.ancho_mm else max(ancho, alto) / 420.0
    binaria = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
    cajas_texto = [(t.caja[0] * ancho - 2, t.caja[1] * alto - 2, t.caja[2] * ancho + 2, t.caja[3] * alto + 2)
                   for t in hoja.textos]
    m_h, m_v, segmentos = lineas_imagen(binaria, px_mm, cajas_texto)
    if not hoja.lineas:
        hoja.lineas = [(a / ancho, b / alto, c / ancho, d / alto, "", "") for a, b, c, d in segmentos]
    marco = marco_lineas(segmentos, ancho, alto) or marco
    hoja.marco = marco
    lineas = cv2.bitwise_or(m_h, m_v)
    celdas = celdas_imagen(lineas, px_mm, ancho * alto)
    # dentro de las tablas ya halladas (la mayoría de sus celdas con texto), los cortes de sus bordes se cierran y se
    # buscan otra vez las celdas: así aparece la celda de borde punteado. En el dibujo no: los rectángulos que cierran
    # las aristas y las líneas de cota no son tablas, y partirlos cambia lo que se relee de ellos
    tablas = [caja for caja, ind in bloques(celdas, px_mm)
              if len(ind) >= 6 and sum(1 for i in ind if any(celdas[i][0] <= t.cx * ancho <= celdas[i][2]
                                                             and celdas[i][1] <= t.cy * alto <= celdas[i][3]
                                                             for t in hoja.textos)) >= 0.5 * len(ind)]
    if tablas:
        m, nuevas, zonas_tabla = int(1.0 * px_mm), [], []
        for caja in tablas:  # solo en el recorte de cada tabla, con su borde exterior dentro
            x0, y0 = max(0, int(caja[0]) - m), max(0, int(caja[1]) - m)
            x1, y1 = min(ancho, int(caja[2]) + m), min(alto, int(caja[3]) + m)
            unidas = _lineas_unidas(m_h[y0:y1, x0:x1], m_v[y0:y1, x0:x1], px_mm)
            nuevas += [(c[0] + x0, c[1] + y0, c[2] + x0, c[3] + y0) for c in celdas_imagen(unidas, px_mm, ancho * alto)]
            zonas_tabla.append((x0, y0, x1, y1))
        celdas = [c for c in celdas if not any(z[0] <= (c[0] + c[2]) / 2 <= z[2] and z[1] <= (c[1] + c[3]) / 2 <= z[3]
                                               for z in zonas_tabla)] + nuevas
    hoja.celdas = [_norm(c, ancho, alto) for c in celdas]
    grupos = bloques(celdas, px_mm)
    limpia = gris.copy()
    limpia[cv2.dilate(lineas, np.ones((3, 3), np.uint8)) > 0] = 255

    def textos_en(caja_px):
        return [t for t in hoja.textos if caja_px[0] <= t.cx * ancho <= caja_px[2] and caja_px[1] <= t.cy * alto <= caja_px[3]]

    # trabajos de OCR: bloques ampliados y recortes cortos para el mosaico
    trabajos, recortes, sin_leer = [], [], []  # recortes: (tipo, caja_px, imagen)
    usados = set()
    # imágenes pegadas en un PDF con el texto en trazos (firmas, logotipos, sellos): su tinta no es texto del dibujo
    pegadas = [(c[0] * ancho, c[1] * alto, c[2] * ancho, c[3] * alto) for c in hoja.lectura.get("imagenes") or ()]
    for caja, indices in grupos:
        con_texto = any(textos_en(celdas[i]) for i in indices)
        cortas = [i for i in indices if _tinta_corta(limpia[celdas[i][1]:celdas[i][3], celdas[i][0]:celdas[i][2]], px_mm)]
        if not con_texto and len(cortas) < 2:
            continue  # rectángulos de una vista, no una tabla
        m = int(1.0 * px_mm)
        x0, y0, x1, y1 = max(0, caja[0] - m), max(0, caja[1] - m), min(ancho, caja[2] + m), min(alto, caja[3] + m)
        lado = max(x1 - x0, y1 - y0)
        # dos lecturas sin líneas: al doble (recupera p, q, g, j) y a tamaño real (lee mejor cifras sueltas)
        for f in sorted({min(2.0, (LADO_MAXIMO - 80) / lado), min(1.0, (LADO_MAXIMO - 80) / lado)}):
            recorte = limpia[y0:y1, x0:x1]
            if f != 1.0:
                recorte = cv2.resize(recorte, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC if f > 1 else cv2.INTER_AREA)
            recorte = cv2.copyMakeBorder(recorte, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=255)
            trabajos.append({"tipo": "bloque", "imagen": recorte, "origen": (x0, y0), "factor": f, "relleno": 40,
                             "celdas": indices})
        usados.update(indices)
        for i in cortas:
            if not textos_en(celdas[i]):
                c = celdas[i]
                g = _ajustar(limpia[c[1] + 2:c[3] - 2, c[0] + 2:c[2] - 2], minimo=max(6, int((0.3 * px_mm) ** 2)))
                if g is not None:
                    recortes.append(("celda", c, g))
        for i in indices:
            if textos_en(celdas[i]):
                sin_leer += [("resto", c, g) for c, g in _sin_leer(limpia, celdas[i], cajas_texto, px_mm, pegadas)]
    globo_de = {}  # índice del recorte → (globo, giro, parte): el número y, en un globo partido, la referencia
    for n_globo, caja in enumerate(globos):
        c = (caja[0] * ancho, caja[1] * alto, caja[2] * ancho, caja[3] * alto)
        if any(NUMERO_GLOBO.fullmatch(t.texto.strip()) for t in textos_en(c)):
            continue
        # derecho y girado a cada lado: se queda la primera orientación que da un número. La raya de un globo partido
        # dice cómo está: horizontal, derecho (o de cabeza); vertical, de lado
        lecturas_globo = {giro: _interior_globo(gris, c, giro) for giro in GIROS_GLOBO}
        if "referencia" in (lecturas_globo[""] or {}):
            lecturas_globo = {"": lecturas_globo[""]}
        elif any("referencia" in (lecturas_globo[g] or {}) for g in ("cw", "ccw")):
            lecturas_globo.pop("")
        for giro, partes in lecturas_globo.items():
            for parte, (g, caja_parte) in (partes or {}).items():
                globo_de[len(recortes)] = (n_globo, giro, parte)
                recortes.append(("globo" if parte == "numero" else "referencia", caja_parte, g))
    if marco:
        recortes += [("margen", c, g) for c, g in _rotulos_margen(limpia, marco, px_mm, cajas_texto)]
    recortes = recortes[:MAX_RECORTES]
    recortes += sin_leer[:max(0, min(MAX_RESTOS, MAX_RECORTES - len(recortes)))]  # después de globos y zonas
    notas_cota = _notas_de_cota(limpia, hoja.textos, cajas_texto, ancho, alto)
    recortes += [("nota", c, g) for c, g in notas_cota[:max(0, min(MAX_NOTAS, MAX_RECORTES - len(recortes)))]]
    # un carácter (cifra o letra): en filas, con tres tamaños para votar; varios caracteres: entre palabras guía. Los
    # globos leídos de lado van en filas y mosaicos aparte: un recorte que no se lee desordena la fila de los demás
    girados = {k for k, (_, giro, _) in globo_de.items() if giro}
    sueltos = [k for k, (_, _, g) in enumerate(recortes) if g.shape[1] <= 1.15 * g.shape[0]]
    largos = [k for k in range(len(recortes)) if k not in set(sueltos)]
    for grupo in ([k for k in sueltos if k not in girados], [k for k in sueltos if k in girados]):
        for alto_fila, separacion in ((24, 0.8), (28, 1.0), (32, 1.0), (36, 1.5), (40, 1.2)) if grupo else ():
            for imagen, lugares, indices in filas_sueltas([recortes[k][2] for k in grupo], alto_fila, separacion):
                trabajos.append({"tipo": "sueltos", "imagen": imagen, "lugares": lugares, "indices": [grupo[i] for i in indices]})
    for grupo in ([k for k in largos if k not in girados], [k for k in largos if k in girados]):
        for n, (imagen, lugares) in enumerate(mosaicos([recortes[k][2] for k in grupo]) if grupo else ()):
            trabajos.append({"tipo": "mosaico", "imagen": imagen, "lugares": lugares,
                             "indices": grupo[n * FILAS_MOSAICO:n * FILAS_MOSAICO + len(lugares)]})
    # la hoja completa, ampliada si el texto es pequeño y girada para las cotas verticales
    alturas = sorted((t.caja[3] - t.caja[1]) * alto for t in hoja.textos if t.origen == "ocr")
    factor = 2.0 if alturas and alturas[len(alturas) // 2] < 30 else 1.0
    girada = limpia
    if hoja.lectura.get("fuente_ocr") == "trazos":
        # PDF con el texto en trazos (imagen nítida): girada solo queda la tinta del tamaño de una letra. Las rectas
        # inclinadas del dibujo le hacen leer inclinado al OCR (documento.py); sin ellas lee las cotas y tarda menos
        girada = imagenes.solo_texto(limpia, px_mm, lineas=False)
    trabajos += paginas(girada, gris, min(factor, (LADO_MAXIMO - 80) / max(ancho, alto)))
    del girada

    with tempfile.TemporaryDirectory(prefix="rvp_relectura_") as tmp:
        rutas = []
        for k, t in enumerate(trabajos):
            r = Path(tmp) / f"{t['tipo']}_{k:03d}.png"
            imagenes.guardar(r, t["imagen"], parametros=PNG_RAPIDO)  # la hoja girada pesa decenas de MB sin comprimir
            rutas.append(str(r.resolve()))
        try:
            resultados = ocr.reconocer(rutas, config.get("ocr_idioma", "es-MX"))
        except Exception:
            return
    lecturas = [resultados.get(r, {}).get("lineas", []) for r in rutas]

    # bloques: texto por celda; de las lecturas de cada celda queda la que reconoce más palabras
    candidatas = {}
    for t, lineas_ocr in zip(trabajos, lecturas):
        if t["tipo"] != "bloque":
            continue
        (ox, oy), f, p = t["origen"], t["factor"], t["relleno"]
        por_celda = {}
        for linea in lineas_ocr:
            for w in linea.get("palabras") or []:
                a, b, c, d = w["caja_px"]
                caja = (ox + (a - p) / f, oy + (b - p) / f, ox + (c - p) / f, oy + (d - p) / f)
                cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
                i = next((i for i in t["celdas"] if celdas[i][0] <= cx <= celdas[i][2] and celdas[i][1] <= cy <= celdas[i][3]), None)
                if i is not None:
                    por_celda.setdefault(i, []).append((w["texto"], caja))
        for i, palabras in por_celda.items():
            nuevos = [x for x in (_texto(texto, _norm(caja, ancho, alto), (caja[3] - caja[1]) / px_mm, "ocr")
                                  for texto, caja in _renglones(palabras)) if x]
            if nuevos:
                candidatas.setdefault(i, []).append(nuevos)
    def propios(i):
        """Textos de la primera lectura que caben en la celda (los que juntan celdas vecinas se separan después)."""
        c = celdas[i]
        return [t for t in textos_en(c) if min(t.caja[2] * ancho, c[2]) - max(t.caja[0] * ancho, c[0])
                >= 0.7 * (t.caja[2] - t.caja[0]) * ancho]

    def etiqueta_perdida(viejo, nuevos):
        """Rótulo del cajetín («Aprobado:») que la lectura nueva no trae: una firma encima suele taparlo."""
        patron = next((p for p in TODAS_ETIQUETAS if re.search(p, viejo.norm)), None)
        return patron is not None and not any(re.search(patron, x.norm) for x in nuevos)

    reemplazadas, releidas, nuevos_ids = 0, set(), set()
    for i, opciones in candidatas.items():
        mejor = max(opciones, key=lambda ns: calidad([x.texto for x in ns]))
        propios_i = propios(i)
        if any(x.origen != "ocr" for x in textos_en(celdas[i])):
            continue  # hoja mixta (documento._completar_con_contraste): el texto de la capa del PDF es exacto, no se relee
        # la lectura nueva no puede perder la raya de una fracción, el punto decimal o los guiones de una fecha que la
        # primera tenía: el OCR los lee como «1» o los salta («7/16» → «7116») y así suma cifras en calidad()
        if propios_i and _separadores(mejor) < _separadores(propios_i):
            continue
        if not propios_i or calidad([x.texto for x in mejor]) >= calidad([x.texto for x in propios_i]) - 0.5:
            # la lectura nueva reemplaza lo que tapa; una palabra de la primera lectura que queda aparte en el renglón
            # (la nueva no leyó nada ahí: «Gen.» delante de «ISO 2768:») se conserva, unida al renglón nuevo si le sigue
            # o le precede como en _renglones
            viejos = [v for v in propios_i if not etiqueta_perdida(v, mejor) and any(_tapa(x, v) for x in mejor)]
            for v in propios_i:
                if any(v is x for x in viejos) or etiqueta_perdida(v, mejor):
                    continue
                j = next((j for j, x in enumerate(mejor) if _junto_en_renglon(v, x, ancho, alto)), None)
                if j is not None:
                    par = sorted((v, mejor[j]), key=lambda x: x.caja[0])
                    unido = _texto(f"{par[0].texto} {par[1].texto}", union([par[0].caja, par[1].caja]),
                                   max(v.altura_mm, mejor[j].altura_mm), "ocr")
                    if unido:
                        mejor = mejor[:j] + [unido] + mejor[j + 1:]
                        viejos.append(v)
            hoja.textos = [x for x in hoja.textos if all(x is not v for v in viejos)] + mejor
            reemplazadas += 1
            releidas.add(i)
            nuevos_ids.update(id(x) for x in mejor)

    def separar(x):
        """Renglón de la primera lectura que juntaba celdas vecinas («16-Nov-2016 Como construido»): se quita lo que
        ya trae la lectura nueva de cada celda y queda el resto en las celdas que no se releyeron."""
        if x.origen != "ocr" or id(x) in nuevos_ids:
            return [x]
        tocadas = [i for i, c in enumerate(celdas) if c[1] <= x.cy * alto <= c[3]
                   and min(x.caja[2] * ancho, c[2]) - max(x.caja[0] * ancho, c[0]) > 0.3 * (c[2] - c[0])]
        if len(tocadas) < 2 or not any(i in releidas for i in tocadas):
            return [x]
        resto = x.texto
        for i in tocadas:
            for y in textos_en(celdas[i]):
                if id(y) in nuevos_ids and y.texto in resto:
                    resto = resto.replace(y.texto, " ", 1)
        resto = re.sub(r"\s+", " ", resto).strip()
        sin_releer = [celdas[i] for i in tocadas if i not in releidas]
        if not resto or not sin_releer:
            return []
        if resto == x.texto:
            return [x]
        caja = union(sin_releer)
        caja = (max(caja[0], x.caja[0] * ancho), x.caja[1] * alto, min(caja[2], x.caja[2] * ancho), x.caja[3] * alto)
        nuevo = _texto(resto, _norm(caja, ancho, alto), x.altura_mm, "ocr")
        return [nuevo] if nuevo else []
    hoja.textos = [y for x in hoja.textos for y in separar(x)]

    # textos cortos: votación de las filas de sueltos y lectura de los mosaicos
    votos = {}
    for t, lineas_ocr in zip(trabajos, lecturas):
        if t["tipo"] == "sueltos":
            for k, ch in zip(t["indices"], _lectura_fila(lineas_ocr, t["lugares"])):
                if ch:
                    votos.setdefault(k, []).append(ch)
        elif t["tipo"] == "mosaico":
            for k, lugar in zip(t["indices"], t["lugares"]):
                texto = _lectura_mosaico(lineas_ocr, lugar).replace(" ", "")
                if texto:
                    votos.setdefault(k, []).append(texto)
    votos = _margen_coherente(votos, recortes, hoja, marco, ancho, alto)
    desempates = _desempate_margen(votos, recortes, marco, ancho, alto)
    leidos = {"celda": 0, "globo": 0, "margen": 0, "resto": 0, "referencia": 0, "nota": 0}
    # globos: de cada uno vale la primera orientación (derecho, girado a la derecha o a la izquierda) cuyo número se lee;
    # el número y la referencia de un globo partido quedan con la rotación con que se leyeron
    globos_leidos = {}  # globo → [(índice del recorte, texto, rotación)]
    por_globo = {}
    for k, (n_globo, giro, parte) in globo_de.items():
        por_globo.setdefault(n_globo, {}).setdefault(giro, {})[parte] = k
    for n_globo, por_giro in por_globo.items():
        for giro in GIROS_GLOBO:
            partes = por_giro.get(giro) or {}
            numero = _mayoria([x.translate(DIGITOS) if re.fullmatch(r"[\dIlOoi|SZB]{1,3}[A-Z]?", x) else x
                               for x in votos.get(partes.get("numero"), [])])  # en un globo solo hay números
            if not numero or not NUMERO_GLOBO.fullmatch(numero):
                continue
            globos_leidos[n_globo] = [(partes["numero"], numero, ROTACION_GIRO[giro])]
            referencia = _mayoria(votos.get(partes.get("referencia"), []))
            if referencia and REFERENCIA_GLOBO.fullmatch(referencia):  # plano de referencia: «M-3828», «5029-201»
                globos_leidos[n_globo].append((partes["referencia"], referencia, ROTACION_GIRO[giro]))
            break
    for leidas in globos_leidos.values():
        for k, texto, rotacion in leidas:
            tipo, caja, _ = recortes[k]
            alto_letra = (caja[2] - caja[0] if rotacion else caja[3] - caja[1]) / px_mm * 0.6  # a través del renglón
            nuevo = _texto(texto, _norm(caja, ancho, alto), alto_letra, "ocr", rotacion=rotacion)
            if nuevo and not any(x.norm == nuevo.norm and _cruzan(x.caja, nuevo.caja) for x in hoja.textos):
                hoja.textos.append(nuevo)
                leidos[tipo] += 1
    for k, opciones in sorted(votos.items()):
        tipo, caja, _ = recortes[k]
        if tipo in ("globo", "referencia"):
            continue  # ya resueltos arriba
        texto = _mayoria(opciones) or desempates.get(k)
        if texto is None:
            continue  # lecturas distintas sin mayoría: mejor no inventar
        if tipo == "margen":
            texto = "1" if texto in ("I", "l", "|") else texto.upper()
            if not re.fullmatch(r"[A-Z]|\d{1,2}", texto):
                continue
        if tipo == "resto" and (not re.fullmatch(r"[A-Z0-9][A-Z0-9./-]{0,5}", texto) or _tapado(hoja.textos, caja, ancho, alto)):
            continue  # junto a un texto ya leído solo se agrega un código corto en mayúsculas («UA», «B», «2»)
        if tipo == "nota" and not NOTA_SOLA.fullmatch(texto.upper()):
            continue  # bajo el valor de una cota solo se agrega su nota («REF», «TYP.»)
        if len(texto) > 8 or (tipo == "celda" and textos_en(caja)):
            continue  # en la celda, la lectura del bloque ya lo resolvió
        factor = 1.0 if tipo in ("resto", "nota") else 0.8  # caja de la palabra o de la celda
        nuevo = _texto(texto, _norm(caja, ancho, alto), (caja[3] - caja[1]) / px_mm * factor, "ocr")
        if not nuevo:
            continue
        previo = next((x for x in hoja.textos if x.norm == nuevo.norm and _cruzan(x.caja, nuevo.caja)), None)
        if previo is not None:
            # el mismo texto leído en dos recortes (la celda del margen y su rótulo: «D» dos veces): queda uno, con la
            # caja más ajustada (la del rótulo, no la de toda la celda)
            if previo.origen == "ocr" and _area(nuevo.caja) < _area(previo.caja):
                hoja.textos = [nuevo if x is previo else x for x in hoja.textos]
            continue
        hoja.textos.append(nuevo)
        leidos[tipo] += 1
    # hoja ampliada y girada: solo agrega cotas y datos cortos del cajetín que no estaban (y quita los restos de una cota
    # vertical que la primera lectura leyó de lado)
    existentes = [((t.caja[0] * ancho, t.caja[1] * alto, t.caja[2] * ancho, t.caja[3] * alto), t) for t in hoja.textos]
    agregados = {"girada": 0, "ampliada": 0}
    sobran = []
    for t, lineas_ocr in zip(trabajos, lecturas):
        if t["tipo"] == "pagina":
            nuevos, restos = lecturas_pagina(t, lineas_ocr, ancho, alto, px_mm, marco, existentes)
            hoja.textos += nuevos
            sobran += restos
            agregados["girada" if t["giro"] else "ampliada"] += len(nuevos)
    if sobran:  # solo restos del OCR: el texto de la capa de un PDF (hoja mixta) no se quita
        hoja.textos = [x for x in hoja.textos if x.origen != "ocr" or all(x is not s for s in sobran)]
    hoja.textos = unir_fracciones(fracciones_sin_raya(hoja.textos), hoja.ancho_mm or ancho / px_mm,
                                  hoja.alto_mm or alto / px_mm)
    hoja.bloques = [_norm(c, ancho, alto) for c, ind in grupos if any(i in usados for i in ind)]
    # se suma a lo que anotó la carga (orientación del dibujo y resolución del OCR)
    hoja.lectura.update({"celdas": len(celdas), "bloques": len(hoja.bloques), "celdas_releidas": reemplazadas,
                         "cortos_leidos": leidos["celda"], "globos_leidos": leidos["globo"], "margen_leidos": leidos["margen"],
                         "sin_leer_leidos": leidos["resto"], "notas_cota_leidas": leidos["nota"], "recortes": len(recortes),
                         "textos_girados": agregados["girada"], "textos_ampliados": agregados["ampliada"]})


FRACCION_PULGADAS = re.compile(r"(?:^|[\s⌀R])\d{1,2}/(?:2|4|8|16|32|64)\b")
NUMERO_SOLO = re.compile(r"((?:\d{1,2}\s?[xX]\s?)?(?:R|⌀)?)(\d{3,5})((?:\"|\s+(?:TYP|REF)\.?)?)")
DENOMINADORES = ("2", "4", "8", "16", "32", "64")


def fracciones_sin_raya(textos, minimo=3):
    """Fracciones en pulgadas cuya raya el OCR leyó como «1» («19132» → «19/32», «718» → «7/8»).

    Solo en una hoja con fracciones (al menos ``minimo`` textos con una fracción de denominador 2 a 64 bien leída): en
    una hoja en milímetros «718» es un número. Se corrige un número solo de 3 a 5 cifras si hay una única forma de
    leer un «1» interior como raya que da una fracción propia y reducida (numerador impar menor que un denominador
    potencia de 2)."""
    if sum(1 for t in textos if t.origen == "ocr" and FRACCION_PULGADAS.search(t.texto)) < minimo:
        return textos
    salida = []
    for t in textos:
        m = NUMERO_SOLO.fullmatch(t.texto.strip()) if t.origen == "ocr" else None
        if m:
            s = m.group(2)
            opciones = [f"{s[:i]}/{s[i + 1:]}" for i in range(1, len(s) - 1) if s[i] == "1" and s[i + 1:] in DENOMINADORES
                        and s[0] != "0" and int(s[:i]) % 2 == 1 and int(s[:i]) < int(s[i + 1:])]
            if len(opciones) == 1:
                nuevo = _texto(m.group(1) + opciones[0] + m.group(3), t.caja, t.altura_mm, "ocr", rotacion=t.rotacion)
                if nuevo:
                    salida.append(nuevo)
                    continue
        salida.append(t)
    return salida


ENTERO = re.compile(r"(?:\d{1,2}\s?[xX]\s?)?(?:R|⌀)?\d{1,3}")
FRACCION = re.compile(r"(\d{1,2})/(\d{1,2})(?:\"|\s+(?:TYP|T[IÍ]P|REF)\.?)?")


def _ejes(t, ancho_mm, alto_mm):
    """Caja de un texto en mm en su sentido de lectura: (u0, v0, u1, v1), u a lo largo del renglón y v hacia abajo de
    las letras."""
    g = np.radians(t.rotacion or 0.0)
    du, dv = (np.cos(g), -np.sin(g)), (np.sin(g), np.cos(g))  # en la hoja (x a la derecha, y hacia abajo)
    esquinas = [(x * ancho_mm, y * alto_mm) for x in (t.caja[0], t.caja[2]) for y in (t.caja[1], t.caja[3])]
    us = [x * du[0] + y * du[1] for x, y in esquinas]
    vs = [x * dv[0] + y * dv[1] for x, y in esquinas]
    return min(us), min(vs), max(us), max(vs)


def unir_fracciones(textos, ancho_mm, alto_mm):
    """Une el entero y la fracción de una medida mixta que quedaron en dos textos del OCR («17» y «1/2» → «17 1/2»).

    Pasa cuando una línea del dibujo cruza el número: la primera lectura toma solo la fracción y la relectura de la
    celda o de la hoja sin líneas lee el entero aparte. Se unen si van en el mismo renglón, con la misma rotación y
    altura de letra, la fracción justo después del entero (a menos de una letra) y es una fracción propia («1/2», no
    «3/2»): dos cotas distintas, o dos celdas de una tabla con su margen, no quedan tan pegadas. No se mira si hay una
    raya entre los dos: la arista que cruza la cota también la separa."""
    ocr_ = [t for t in textos if t.origen == "ocr"]
    enteros = [t for t in ocr_ if ENTERO.fullmatch(t.texto.strip())]
    fracciones = [t for t in ocr_ if (m := FRACCION.fullmatch(t.texto.strip())) and 0 < int(m.group(1)) < int(m.group(2))]
    if not enteros or not fracciones:
        return textos
    quitar, nuevos, usadas = set(), [], set()
    for e in enteros:
        a = _ejes(e, ancho_mm, alto_mm)
        ha = a[3] - a[1]
        mejor = None
        for f in fracciones:
            if id(f) in usadas or abs(((f.rotacion - e.rotacion + 180) % 360) - 180) > 3:
                continue
            b = _ejes(f, ancho_mm, alto_mm)
            hb = b[3] - b[1]
            if not 0.6 <= hb / max(ha, 1e-6) <= 1.7 or min(a[3], b[3]) - max(a[1], b[1]) < 0.6 * min(ha, hb):
                continue  # otro renglón
            hueco = b[0] - a[2]
            if -0.3 * ha <= hueco <= 1.0 * ha and (mejor is None or hueco < mejor[0]):
                mejor = (hueco, f)
        if mejor is None:
            continue
        f = mejor[1]
        caja = (min(e.caja[0], f.caja[0]), min(e.caja[1], f.caja[1]), max(e.caja[2], f.caja[2]), max(e.caja[3], f.caja[3]))
        nuevo = _texto(f"{e.texto.strip()} {f.texto.strip()}", caja, max(e.altura_mm, f.altura_mm), "ocr",
                       rotacion=e.rotacion)
        if nuevo:
            nuevos.append(nuevo)
            quitar.update((id(e), id(f)))
            usadas.add(id(f))
    return [t for t in textos if id(t) not in quitar] + nuevos


def _mayoria(opciones):
    """Lectura con mayoría entre las de un recorte (filas de sueltos y mosaico); None si no hay una clara."""
    if not opciones:
        return None
    conteo = {x: opciones.count(x) for x in opciones}
    texto = max(conteo, key=conteo.get)
    orden = sorted(conteo.values(), reverse=True)
    if len(orden) > 1 and (orden[0] < 2 or orden[0] == orden[1]):
        return None
    return texto


def _lado(caja_norm, marco):
    """Lado del margen en que está un rótulo: arriba, abajo, izquierda o derecha."""
    cx, cy = (caja_norm[0] + caja_norm[2]) / 2, (caja_norm[1] + caja_norm[3]) / 2
    distancias = {"arriba": marco[1] - cy, "abajo": cy - marco[3], "izquierda": marco[0] - cx, "derecha": cx - marco[2]}
    return max(distancias, key=distancias.get)


def _rotulo_margen(texto):
    """Lectura de un rótulo de zona normalizada («I» → «1», minúscula → mayúscula) o None si no lo es."""
    texto = "1" if texto in ("I", "l", "|") else (texto or "").upper()
    return texto if re.fullmatch(r"[A-Z]|\d{1,2}", texto) else None


def _desempate_margen(votos, recortes, marco, ancho, alto):
    """Rótulos de zona sin mayoría que la cuadrícula decide: {índice del recorte: texto}.

    Las zonas de un lado son consecutivas («6 7 8», «C D E»): un rótulo con lecturas empatadas («7» y «1» dos veces
    cada una) entre dos vecinos ya leídos que difieren en dos («6» y «8») es el del medio, si es una de sus lecturas."""
    if not marco:
        return {}
    lados = {}
    for k, opciones in votos.items():
        tipo, caja, _ = recortes[k]
        if tipo != "margen":
            continue
        c = _norm(caja, ancho, alto)
        lado = _lado(c, marco)
        pos = (c[0] + c[2]) / 2 if lado in ("arriba", "abajo") else (c[1] + c[3]) / 2
        candidatos = {x for x in (_rotulo_margen(o) for o in opciones) if x}
        lados.setdefault(lado, []).append((pos, k, _rotulo_margen(_mayoria(opciones)), candidatos))

    def valor(x):
        return int(x) if x.isdigit() else ord(x)
    salida = {}
    for rotulos in lados.values():
        rotulos.sort()
        leidos = [(pos, v) for pos, _, v, _ in rotulos if v]
        for pos, k, v, candidatos in rotulos:
            if v:
                continue
            antes = [x for x in leidos if x[0] < pos]
            despues = [x for x in leidos if x[0] > pos]
            if not antes or not despues or antes[-1][1].isdigit() != despues[0][1].isdigit():
                continue
            a, b = valor(antes[-1][1]), valor(despues[0][1])
            if abs(a - b) != 2:
                continue
            medio = str((a + b) // 2) if antes[-1][1].isdigit() else chr((a + b) // 2)
            if medio in candidatos:
                salida[k] = medio
    return salida


def _margen_coherente(votos, recortes, hoja, marco, ancho, alto):
    """En cada lado del margen las zonas son todas cifras o todas letras: se descartan las lecturas del tipo minoritario
    (el «7» con barra de ISOCPEUR se lee como «F»)."""
    if not marco:
        return votos
    tipos = {}
    for t in hoja.textos:  # rótulos ya leídos en la primera pasada
        if re.fullmatch(r"[A-Z]|\d{1,2}", t.texto) and not (marco[0] <= t.cx <= marco[2] and marco[1] <= t.cy <= marco[3]):
            tipos.setdefault(_lado(t.caja, marco), []).append(t.texto.isdigit())
    lados = {}
    for k, opciones in votos.items():
        tipo, caja, _ = recortes[k]
        if tipo == "margen":
            lado = _lado(_norm(caja, ancho, alto), marco)
            lados[k] = lado
            texto = max(set(opciones), key=opciones.count)
            tipos.setdefault(lado, []).append(texto.isdigit())
    salida = dict(votos)
    for k, lado in lados.items():
        cifras = sum(tipos[lado])
        letras = len(tipos[lado]) - cifras
        texto = max(set(votos[k]), key=votos[k].count)
        if cifras != letras and texto.isdigit() != (cifras > letras):
            del salida[k]
    return salida


def _umbral_tinta(gris):
    """Umbral de tinta de la hoja (Otsu), entre 128 y 210: en una copia en color los rótulos del margen salen grises
    (Anexo 33) y con 128 se pierden; más de 210 ya es el halo del papel."""
    try:  # el histograma de una muestra de la hoja (uno de cada 3 píxeles por lado) da el mismo umbral, más rápido
        t = cv2.threshold(np.ascontiguousarray(gris[::3, ::3]), 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[0]
    except cv2.error:
        return 128
    return int(min(210, max(128, t)))


def _marcas_division(grupos):
    """Marcas de las divisiones del margen entre los rótulos de un lado: [grupo].

    Arriba y abajo del marco las marcas son trazos verticales delgados de la altura de los rótulos y el OCR las lee
    como «1». Los rótulos van al centro de cada zona, a paso fijo, y las marcas a medio paso entre ellos: el paso se
    mide con los rótulos anchos (letras y cifras que no son «1») y un trazo delgado a medio paso es una marca. Un «1»
    delgado cae en el paso de los rótulos y se queda."""
    def ancho_rel(g):
        return (g[2] - g[0]) / max(1, g[3] - g[1])
    anchos = sorted(((g[0] + g[2]) / 2 for g in grupos if ancho_rel(g) >= 0.45))
    if len(anchos) < 2:
        return []
    difs = [b - a for a, b in zip(anchos, anchos[1:])]
    paso = sorted(difs)[len(difs) // 2]
    if paso <= 0:
        return []
    marcas = []
    for g in grupos:
        if ancho_rel(g) >= 0.45:
            continue
        k = ((g[0] + g[2]) / 2 - anchos[0]) / paso
        if abs(k - round(k)) >= 0.35:  # a medio paso de los rótulos
            marcas.append(g)
    return marcas


def _rotulos_margen(limpia, marco, px_mm, cajas_texto):
    """Rótulos de zona entre el borde del papel y el marco: [(caja_px, recorte)].

    La tinta se toma con el umbral de la hoja (rótulos grises en una copia en color). Se tapa el interior del marco y
    solo 0,3 mm alrededor: la línea del marco ya se borró (limpia) y con más se cortan las letras que la tocan («D»,
    «E» y «F» del lado derecho). Las marcas de las divisiones, rectas y delgadas, no son rótulos: el OCR las lee como
    «1» (_marcas_division)."""
    alto, ancho = limpia.shape[:2]
    mx0, my0, mx1, my1 = marco[0] * ancho, marco[1] * alto, marco[2] * ancho, marco[3] * alto
    umbral = _umbral_tinta(limpia)
    binaria = (limpia < umbral).astype(np.uint8) * 255
    zona = np.full_like(binaria, 255)
    m = max(1, int(0.3 * px_mm))
    zona[max(0, int(my0) - m):int(my1) + m, max(0, int(mx0) - m):int(mx1) + m] = 0
    borde = int(2 * px_mm)  # el borde del escaneo
    zona[:borde, :] = 0
    zona[-borde:, :] = 0
    zona[:, :borde] = 0
    zona[:, -borde:] = 0
    n, _, stats = _componentes(cv2.bitwise_and(binaria, zona))
    piezas = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if 1.5 * px_mm <= h <= 12 * px_mm and w <= 10 * px_mm and area >= 0.08 * w * h:
            piezas.append([x, y, x + w, y + h])
    # cifras de un mismo rótulo («10», «12»): piezas vecinas a la misma altura
    piezas.sort(key=lambda c: (c[1], c[0]))
    grupos = []
    for c in piezas:
        g = next((g for g in grupos if abs((g[1] + g[3]) / 2 - (c[1] + c[3]) / 2) < 0.3 * (c[3] - c[1])
                  and -0.1 * (c[3] - c[1]) <= c[0] - g[2] <= 0.6 * (c[3] - c[1])), None)
        if g:
            g[:] = [min(g[0], c[0]), min(g[1], c[1]), max(g[2], c[2]), max(g[3], c[3])]
        else:
            grupos.append(list(c))
    marcas = _marcas_division([g for g in grupos if g[3] <= my0]) + _marcas_division([g for g in grupos if g[1] >= my1])
    grupos = [g for g in grupos if all(g is not x for x in marcas)]
    salida = []
    for c in grupos:
        cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
        if any(a <= cx <= b and d <= cy <= e for a, d, b, e in cajas_texto):
            continue  # ya leído en la primera pasada
        g = _ajustar(limpia[max(0, c[1] - 3):c[3] + 3, max(0, c[0] - 3):c[2] + 3], umbral=umbral)
        if g is not None:
            salida.append((tuple(c), g))
    return salida[:60]
