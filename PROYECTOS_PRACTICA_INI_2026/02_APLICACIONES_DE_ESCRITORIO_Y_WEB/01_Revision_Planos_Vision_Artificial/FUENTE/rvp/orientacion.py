"""Orientación del contenido en hojas que se leen con OCR (PDF sin capa de texto y escaneos).

Hay planos con el dibujo girado dentro de la hoja: un plano horizontal impreso o convertido a PDF en una hoja vertical,
con el cajetín de lado. El OCR de Windows solo lee renglones horizontales y esa hoja se lee casi vacía. Antes del OCR
se prueba una muestra de la hoja en las cuatro orientaciones y se queda la que reconoce más palabras
(ortografia.calidad). Después todo se trabaja en esa orientación (imagen, medidas, textos, líneas y círculos), como si
el plano hubiera llegado derecho: el resto de la aplicación no necesita saber que hubo giro.

Giro: grados en sentido horario que hay que girar la hoja tal como se ve para leer el dibujo derecho (0, 90, 180, 270).
La muestra son recortes cuadrados donde la tinta tiene forma de letras, ampliados para que la letra mida unos 30 px
(el OCR de Windows no lee letras de menos de 10 a 12 px). Todo es local: la imagen solo se usa para leer texto.
"""
from __future__ import annotations

import cv2
import numpy as np

GIROS = (0, 90, 180, 270)
_ROTAR = {90: cv2.ROTATE_90_CLOCKWISE, 180: cv2.ROTATE_180, 270: cv2.ROTATE_90_COUNTERCLOCKWISE}
ALTO_LETRA = 30  # px de la letra en las muestras de orientación (de 20 a 40 lee bien; a menos de 12 casi nada)
LADO_RECORTE = 760  # px de cada recorte de la muestra (unas 25 letras de lado)
RECORTES = 9
HUECO = 50  # px en blanco entre recortes: que el OCR no una renglones de recortes vecinos
VENTAJA = 1.5  # la orientación elegida debe reconocer al menos 1,5 veces lo de la hoja tal como se ve...
MINIMO = 25.0  # ...y unos puntos más: con muy poco texto legible la hoja se deja como está


# ------------------------------------------------------------------ geometría
def girar(img, giro):
    """Imagen girada ``giro`` grados en sentido horario."""
    return img if not giro else cv2.rotate(img, _ROTAR[giro])


def punto(x, y, giro):
    """Punto normalizado (0 a 1, y hacia abajo) de la hoja tal como se ve, en la hoja girada."""
    if giro == 90:
        return 1.0 - y, x
    if giro == 180:
        return 1.0 - x, 1.0 - y
    if giro == 270:
        return y, 1.0 - x
    return x, y


def caja(c, giro):
    """Caja normalizada (x0, y0, x1, y1) en la hoja girada."""
    if not giro or c is None:
        return c
    xa, ya = punto(c[0], c[1], giro)
    xb, yb = punto(c[2], c[3], giro)
    return (min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb))


def caja_original(c, giro):
    """Caja de la hoja girada en la hoja tal como se ve (giro inverso)."""
    return caja(c, (360 - giro) % 360)


def rotacion_texto(rotacion, giro):
    """Ángulo de un texto (grados, antihorario) en la hoja girada en sentido horario."""
    return round((rotacion - giro) % 360, 1)


def lineas(segmentos, giro):
    """Segmentos (x0, y0, x1, y1, categoría, grupo) normalizados en la hoja girada."""
    if not giro:
        return segmentos
    salida = []
    for s in segmentos:
        if isinstance(s[0], str):
            salida.append(s)
            continue
        a = punto(s[0], s[1], giro)
        b = punto(s[2], s[3], giro)
        salida.append(a + b + tuple(s[4:]))
    return salida


def circulos(lista, giro, ancho_mm, alto_mm):
    """Círculos (cx, cy, radio/ancho, categoría, grupo) en la hoja girada: con 90 o 270 el ancho de la hoja cambia."""
    if not giro:
        return lista
    factor = (ancho_mm / alto_mm) if giro in (90, 270) and ancho_mm and alto_mm else 1.0
    salida = []
    for c in lista:
        if isinstance(c[0], str):
            salida.append(c)
            continue
        salida.append(punto(c[0], c[1], giro) + (c[2] * factor,) + tuple(c[3:]))
    return salida


def girar_hoja(hoja, giro):
    """Deja la hoja en la orientación del dibujo: medidas, textos, líneas y círculos (la imagen la gira quien la tiene)."""
    if not giro:
        return
    hoja.lineas = lineas(hoja.lineas, giro)
    hoja.circulos = circulos(hoja.circulos, giro, hoja.ancho_mm, hoja.alto_mm)  # con las medidas sin girar
    if giro in (90, 270):
        hoja.ancho_mm, hoja.alto_mm = hoja.alto_mm, hoja.ancho_mm
        hoja.ancho_px, hoja.alto_px = hoja.alto_px, hoja.ancho_px
    for t in hoja.textos:
        t.caja = caja(t.caja, giro)
        t.rotacion = rotacion_texto(t.rotacion, giro)
    if hoja.lectura.get("imagenes"):  # imágenes pegadas en el PDF (documento.py)
        hoja.lectura["imagenes"] = [caja(c, giro) for c in hoja.lectura["imagenes"]]


# ------------------------------------------------------------------ muestra de texto
def letras(gris, px_mm):
    """Componentes de tinta con forma de letra: arreglo [(cx, cy, lado)] en px. ``lado`` es el mayor de ancho y alto,
    que es el alto de la letra en cualquier orientación."""
    binaria = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
    n, _, stats, centros = cv2.connectedComponentsWithStats(binaria, connectivity=8)
    if n <= 1:
        return np.zeros((0, 3), np.float32)
    w, h, area = stats[1:, 2].astype(np.float32), stats[1:, 3].astype(np.float32), stats[1:, 4].astype(np.float32)
    lado, corto = np.maximum(w, h), np.minimum(w, h)
    # de 0,6 a 10 mm, no una raya ni un punto, ni una mancha llena ni un trazo suelto de un rayado
    ok = (lado >= max(4.0, 0.6 * px_mm)) & (lado <= 10 * px_mm) & (corto >= 0.2 * lado) \
        & (area >= 0.12 * w * h) & (area <= 0.75 * w * h)
    return np.column_stack([centros[1:][ok], lado[ok]]).astype(np.float32)


def alto_letra(componentes):
    """Alto típico de las letras (px) o None si hay muy pocas para decidir."""
    if len(componentes) < 40:
        return None
    return float(np.median(componentes[:, 2]))


def regiones(componentes, ancho, alto, lado, maximo=RECORTES):
    """Cuadrados de ``lado`` px (en la imagen de las componentes) con más letras, sin solaparse: [(x0, y0, x1, y1)]."""
    if not len(componentes):
        return []
    lado = max(8, int(lado))
    columnas, filas = max(1, -(-ancho // lado)), max(1, -(-alto // lado))
    conteo = np.zeros((filas, columnas), np.int32)
    ix = np.clip((componentes[:, 0] // lado).astype(int), 0, columnas - 1)
    iy = np.clip((componentes[:, 1] // lado).astype(int), 0, filas - 1)
    np.add.at(conteo, (iy, ix), 1)
    salida = []
    for k in np.argsort(-conteo, axis=None)[:maximo]:
        f, c = divmod(int(k), columnas)
        if conteo[f, c] < 8:
            break
        x0, y0 = c * lado, f * lado
        salida.append((x0, y0, min(ancho, x0 + lado), min(alto, y0 + lado)))
    return salida


def componer(recortes, giro, lado=LADO_RECORTE, hueco=HUECO):
    """Recortes girados en una cuadrícula (una imagen para el OCR)."""
    if not recortes:
        return None
    columnas = int(np.ceil(np.sqrt(len(recortes))))
    filas = -(-len(recortes) // columnas)
    paso = lado + hueco
    lienzo = np.full((hueco + filas * paso, hueco + columnas * paso), 255, np.uint8)
    for k, r in enumerate(recortes):
        g = girar(r, giro)[:lado, :lado]
        f, c = divmod(k, columnas)
        y, x = hueco + f * paso, hueco + c * paso
        lienzo[y:y + g.shape[0], x:x + g.shape[1]] = g
    return lienzo


def elegir(puntajes):
    """Giro con más texto reconocido; 0 si no supera con claridad a la hoja tal como se ve."""
    if not puntajes:
        return 0
    mejor = max(puntajes, key=puntajes.get)
    base = puntajes.get(0, 0.0)
    if mejor and puntajes[mejor] >= VENTAJA * max(base, 0.0) + MINIMO:
        return mejor
    return 0


ANALISIS_MAXIMO = 5000  # px: las letras se buscan en una copia reducida de las imágenes grandes


def alto_letra_imagen(gris, px_mm):
    """Alto típico de las letras de una imagen (px de esa imagen) o None si hay muy pocas para decidir."""
    f = min(1.0, ANALISIS_MAXIMO / max(gris.shape[:2]))
    chica = gris if f == 1 else cv2.resize(gris, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    h = alto_letra(letras(chica, px_mm * f))
    return h / f if h else None


def detectar(fuentes, idioma="es-MX"):
    """Orientación de varias hojas: [(giro, alto de letra en px de su imagen o None, {giro: puntaje})].

    ``fuentes``: [(gris, px_mm, recortar)], con la imagen de la hoja tal como se ve (en un PDF con el texto en trazos,
    la de su primera lectura OCR, ya sin el dibujo), sus px por mm y una función ``recortar(x0, y0, x1, y1, zoom)`` que
    devuelve esa región (px de ``gris``) ampliada ``zoom`` veces. Las muestras de todas las hojas se leen en una sola
    llamada al OCR.
    """
    import tempfile
    from pathlib import Path

    from . import imagenes, ocr
    from .ortografia import calidad
    salida = [(0, None, {}) for _ in fuentes]
    trabajos = []  # (hoja, giro, ruta)
    with tempfile.TemporaryDirectory(prefix="rvp_orientacion_") as tmp:
        for i, (gris, px_mm, recortar) in enumerate(fuentes):
            f = min(1.0, ANALISIS_MAXIMO / max(gris.shape[:2]))
            chica = gris if f == 1 else cv2.resize(gris, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            componentes = letras(chica, px_mm * f)
            h = alto_letra(componentes)
            if h is None:
                continue  # sin texto suficiente para decidir: la hoja queda como está
            salida[i] = (0, h / f, {})
            zoom = min(8.0, max(0.5, ALTO_LETRA * f / h))  # respecto de ``gris``
            recortes = []
            for x0, y0, x1, y1 in regiones(componentes, chica.shape[1], chica.shape[0], LADO_RECORTE * f / zoom):
                r = recortar(x0 / f, y0 / f, x1 / f, y1 / f, zoom)
                if r is not None and r.size:
                    recortes.append(r[:LADO_RECORTE, :LADO_RECORTE])
            if not recortes:
                continue
            for giro in GIROS:
                ruta = Path(tmp) / f"muestra_{i:03d}_{giro:03d}.png"
                imagenes.guardar(ruta, componer(recortes, giro))
                trabajos.append((i, giro, str(ruta.resolve())))
        if not trabajos:
            return salida
        try:
            resultados = ocr.reconocer([r for _, _, r in trabajos], idioma, tiempo_espera=max(600, 10 * len(trabajos)))
        except Exception:  # sin OCR la hoja queda como está
            return salida
    puntajes, fallidas = {}, set()
    for i, giro, ruta in trabajos:
        res = resultados.get(ruta) or {"error": "sin respuesta"}
        if res.get("error"):
            fallidas.add(i)
        puntajes.setdefault(i, {})[giro] = round(calidad([l["texto"] for l in res.get("lineas") or []]), 1)
    for i, p in puntajes.items():
        # una orientación que el OCR no leyó (proceso caído o fuera de plazo) puntúa 0: sin las cuatro no se puede
        # comparar, y con la hoja tal como se ve en 0 se elegiría cualquier otra. La hoja queda como está
        salida[i] = (0 if i in fallidas else elegir(p), salida[i][1], p)
    return salida
