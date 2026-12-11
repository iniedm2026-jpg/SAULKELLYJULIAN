"""Detección de símbolos del plano.

- Con objetos de Inventor (.idw): globos, marcos de tolerancia geométrica, símbolos de dato, soldaduras y líneas
  de corte vienen identificados por su tipo.
- Símbolo de proyección: por texto («THIRD ANGLE», «TERCER ÁNGULO») o por geometría vectorial: dos círculos
  concéntricos y, a un lado y sobre el mismo eje, un cono truncado cuyos extremos miden lo que los círculos (el cono de
  frente y visto desde un extremo). Tercer ángulo: los círculos están junto al extremo angosto del cono (en la forma
  habitual, círculos a la izquierda); primer ángulo: junto al extremo ancho. Así aparece el símbolo de tercer ángulo en
  los cajetines de los Anexos 32 y 33 de la Guía ACP (pp. 112-113), y es la convención de ISO 128 y ASME Y14.3.
- En imágenes escaneadas, el detector de símbolos entrenado (rvp/detector.py) ubica globos, marcos GD&T, símbolos de
  dato, soldaduras y el símbolo de proyección con su ángulo; sin modelo se buscan los círculos concéntricos con OpenCV.
  El detector aprendió los símbolos derechos: si el dibujo está girado dentro de la hoja (la mayoría del texto del
  archivo corre en vertical, como en las hojas verticales con el dibujo a 90°), mira la imagen enderezada. En un
  escaneo el OCR de la hoja solo lee texto horizontal, así que ese giro todavía no se detecta.
  En ambos casos la certeza es «Inferencia». En toda hoja se descarta la detección que cae en el título de una vista o
  bajo un texto con palabras (un símbolo no las lleva), y el símbolo de proyección visto en tres lugares o más (va una
  vez, en el cajetín) solo se acepta en el cajetín. Los globos de una hoja tienen el mismo tamaño: un círculo mucho
  menor que los globos con número es otra figura (cabeza de tornillo, agujero).
- En un PDF vectorial con capa de texto, el detector solo ubica: cada detección se acepta si el archivo la confirma
  (un marco GD&T tiene un símbolo GD&T o un valor de tolerancia con su dato; un símbolo de dato, su letra dentro de
  un recuadro; una soldadura, su línea de referencia con la flecha y el símbolo apoyado; un globo, su número). Lo que
  el archivo no confirma suele ser otra figura del dibujo (piezas, roscas, títulos de vista, la letra de una línea de
  corte). Los símbolos de dato «-A-» (ANSI) se leen además del texto del archivo, y las soldaduras de los trazos y el
  texto, sin el detector (soldaduras_por_trazos): el detector no reconoce las de otros CAD.
- En un PDF con el texto dibujado con trazos (texto del OCR, líneas del archivo), la forma se prueba en los trazos: un
  marco GD&T es un recuadro con compartimentos, un símbolo de dato lleva su recuadro, el símbolo de proyección sus
  dos círculos concéntricos, y el círculo atravesado por una línea de corte es la llamada de una sección, no un globo.
- En un escaneo (o un PDF sin capa de texto) la evidencia es el texto del OCR: una detección débil de marco GD&T
  necesita leídos dentro el valor de la tolerancia o sus letras de dato, y una del símbolo de proyección, estar en el
  cajetín. Las soldaduras que el modelo puntúa bajo su umbral (dibujos de otro CAD o impresos reducidos) se aceptan si
  la imagen y el OCR muestran la línea de referencia, su flecha inclinada y el tamaño de la soldadura junto a la línea,
  y esa línea no es la de otra soldadura ya aceptada (la misma vista dos veces con cajas corridas se cuenta una vez).
  Las que puntúa sobre el umbral se aceptan sin pedir texto: muchas soldaduras no llevan tamaño (va en una nota) y
  el «TÍP.» de la cola suele caer fuera de la caja del detector.
- El círculo con el número de una vista junto a su título no es un globo: se informa como «identificador_vista»,
  también en los escaneos (globos.titulo_de_vista con el texto del OCR).
"""
from __future__ import annotations

import math
import re
from collections import Counter

import cv2
import numpy as np

from . import globos as lectura_globos
from .vision import contiene, expandir, union

TIPOS_OBJETO = {"globo": "Globo", "marco_gdt": "Marco de tolerancia geométrica", "simbolo_dato": "Símbolo de dato",
                "soldadura": "Símbolo de soldadura", "linea_corte": "Línea de corte", "nota_agujero": "Nota de agujero",
                "identificador_vista": "Identificador de vista"}

# contenido de un marco GD&T: símbolo de la característica (Unicode o una fuente GD&T como AIGDT), valor de tolerancia
# y datos
SIMBOLO_GDT = re.compile(r"[⏤⌖⏥⌭⊥⟂∥⫽∠◎⌯↗⌰⌒⌓○◯]")
FUENTE_GDT = re.compile(r"GDT", re.I)  # AIGDT y AMGDT (AutoCAD, Inventor), SWGDT (SolidWorks)
VALOR_TOLERANCIA = re.compile(r"[⌀Ø∅]?\s*\d*[.,]?\d+\s*(?:[ⓂⓁⓈⓅⓉⓊⒻⒺ]|\([MLSP]\))?")
VALOR_CON_DATOS = re.compile(VALOR_TOLERANCIA.pattern + r"(?:\s+[A-Z](?:\s*-\s*[A-Z])?\s*[ⓂⓁⓈ]?){1,3}")
DATOS_GDT = re.compile(r"[A-Z](?:\s*-\s*[A-Z])?(?:\s+[A-Z](?:\s*-\s*[A-Z])?){0,2}")  # «C», «A-B», «A B C»
LETRA_DATO = re.compile(r"-?[A-Z]{1,2}-?")  # «A»; «-A-» en la forma ANSI antigua
DATO_ANSI = re.compile(r"-[A-Z]-")  # símbolo de dato de ANSI Y14.5-1982: la letra entre guiones, en un recuadro
PALABRA = re.compile(r"[A-Z]{4,}")  # una palabra (texto normalizado): no va dentro de un símbolo
CONFIANZA_ALTA = 0.8  # detección que se acepta sin más evidencia (en el cajetín, en el archivo o en el texto del OCR)
# contenido de un marco GD&T leído con OCR: cifras («.OOO» con letras O por ceros) o letras de dato sueltas
VALOR_OCR = re.compile(r"\d|[.,][0-9OoQ]{2,}")
DATOS_OCR = re.compile(r"(?<![A-Za-z])[A-Z](?:\s+[A-Z]){1,2}(?![A-Za-z])")
# en un escaneo el detector entrega también las soldaduras débiles (bajo su umbral): el modelo las puntúa bajo cuando el
# dibujo no se parece a los planos del entrenamiento (otro CAD, plano impreso reducido). Se aceptan solo con evidencia;
# el piso es el mismo con que se evaluó el modelo (entrenamiento/evaluar.py), no el puntaje de un plano en particular.
CANDIDATOS_ESCANEO = {"soldadura": 0.05}
TAMANO_SOLDADURA = re.compile(r"\d{1,2}(?:[.,]\d)?|\d{1,2}/\d{1,2}")  # «6», «4.5», «1/4», «5/16»
TIPICO = re.compile(r"\bT[IY]P\b|\bTIPIC|\bTYPICAL")  # nota de la cola (texto normalizado): «TÍP.», «TYP», «TÍPICO»


def _mm(hoja, x, y):
    return x * (hoja.ancho_mm or 1000), y * (hoja.alto_mm or 1000)


def _segmentos(hoja):
    """Segmentos rectos del archivo en mm, como arreglo [N, 4] (xa, ya, xb, yb)."""
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    filas = [l[:4] for l in hoja.lineas if not isinstance(l[0], str)]
    if not filas:
        return np.zeros((0, 4))
    return np.asarray(filas, dtype=float) * np.array([W, H, W, H])


def proyeccion_por_texto(hoja):
    for t in hoja.textos:
        if t.fuera:
            continue
        if re.search(r"\b(THIRD|3RD)\s+ANGLE\b|\bTERCER\s+(ANGULO|CUADRANTE)\b", t.norm):
            return {"tipo": "proyeccion", "angulo": "tercer", "caja": t.caja, "certeza": "Observable",
                    "evidencia": f"Proyección declarada por texto: «{t.texto}».", "origen": "texto"}
        if re.search(r"\b(FIRST|1ST)\s+ANGLE\b|\bPRIMER\s+(ANGULO|CUADRANTE)\b", t.norm):
            return {"tipo": "proyeccion", "angulo": "primer", "caja": t.caja, "certeza": "Observable",
                    "evidencia": f"Proyección declarada por texto: «{t.texto}».", "origen": "texto"}
    return None


def proyeccion_por_vectores(hoja, segmentos=None):
    """Símbolo de proyección dibujado con trazos: dos círculos concéntricos y el cono truncado a su lado. Dos círculos
    concéntricos con líneas cerca son frecuentes en las piezas (bujes, agujeros, cabezas de tornillo): se exige el
    cono completo, con sus extremos del tamaño de los círculos."""
    if not hoja.circulos or not hoja.ancho_mm:
        return None
    W, H = hoja.ancho_mm, hoja.alto_mm or hoja.ancho_mm
    seg = _segmentos(hoja) if segmentos is None else segmentos
    if not len(seg):
        return None
    circ = sorted((c[0] * W, c[1] * H, c[2] * W) for c in hoja.circulos if not isinstance(c[0], str))
    for i, (x1, y1, r1) in enumerate(circ):
        for x2, y2, r2 in circ[i + 1:]:
            if x2 - x1 > 4:
                break  # ordenados por x: los concéntricos están a menos de 4 mm
            chico, grande = sorted((r1, r2))
            if not (1.0 <= grande <= 25) or not (1.4 <= grande / max(chico, 1e-6) <= 3.5):
                continue
            if math.hypot(x1 - x2, y1 - y2) > 0.15 * chico:
                continue
            cono = _cono_truncado(seg, (x1 + x2) / 2, (y1 + y2) / 2, grande, chico)
            if not cono:
                continue
            angulo, lado, (a, b, c, d) = cono
            return {"tipo": "proyeccion", "angulo": angulo, "caja": (a / W, b / H, c / W, d / H), "certeza": "Observable",
                    "evidencia": f"Símbolo de proyección en {angulo} ángulo: los círculos están junto al extremo "
                                 f"{'angosto' if angulo == 'tercer' else 'ancho'} del cono (cono {lado}).", "origen": "vector"}
    return None


def _cono_truncado(seg, cx, cy, R, r):
    """Cono truncado junto a dos círculos concéntricos (radios R > r) y sobre su eje: dos segmentos perpendiculares al
    eje, centrados en él, que miden como los diámetros 2R y 2r (son el mismo cono visto de frente y desde un extremo:
    sus extremos miden lo que los círculos y guardan su proporción), unidos por los dos lados inclinados. El símbolo va
    suelto: lo que cruza el cono es otra figura (un tramo cónico de una pieza, con su contorno y sus cotas alrededor).
    El eje puede ser horizontal (cono a la izquierda o a la derecha) o vertical (dibujo girado dentro de la hoja).
    Devuelve (ángulo, lado del cono, caja en mm) o None."""
    for eje in (0, 1):
        s = seg if eje == 0 else seg[:, [1, 0, 3, 2]]  # coordenadas (a lo largo del eje, a través del eje)
        a, b = (cx, cy) if eje == 0 else (cy, cx)
        cerca = ((np.minimum(s[:, 0], s[:, 2]) >= a - 7 * R) & (np.maximum(s[:, 0], s[:, 2]) <= a + 7 * R)
                 & (np.minimum(s[:, 1], s[:, 3]) >= b - 1.6 * R) & (np.maximum(s[:, 1], s[:, 3]) <= b + 1.6 * R))
        s = s[cerca]
        if len(s) < 3:
            continue
        largo = np.hypot(s[:, 2] - s[:, 0], s[:, 3] - s[:, 1])
        um, vm = (s[:, 0] + s[:, 2]) / 2, (s[:, 1] + s[:, 3]) / 2
        perpendicular = ((np.abs(s[:, 2] - s[:, 0]) <= 0.08 * largo) & (largo > 0) & (np.abs(vm - b) <= 0.2 * R)
                         & (np.abs(um - a) >= 1.05 * R))
        grandes = np.nonzero(perpendicular & (largo >= 1.6 * R) & (largo <= 2.5 * R))[0]
        chicos = np.nonzero(perpendicular & (largo >= 1.5 * r) & (largo <= 2.6 * r))[0]
        for g in grandes:
            for c in chicos:
                if g == c or (um[g] - a) * (um[c] - a) <= 0 or largo[g] < 1.2 * largo[c]:
                    continue  # los dos extremos del cono, del mismo lado de los círculos
                if abs(largo[g] / largo[c] / (R / r) - 1) > 0.25:
                    continue  # los extremos no guardan la proporción de los círculos: no es el mismo cono
                if not (0.4 * R <= abs(um[g] - um[c]) <= 5 * R) or min(abs(um[g] - a), abs(um[c] - a)) > 4 * R:
                    continue
                if not all(_une(s, (um[c], vm[c] + k * largo[c] / 2), (um[g], vm[g] + k * largo[g] / 2), 0.25 * R)
                           for k in (-1, 1)):
                    continue  # sin sus dos lados inclinados no es un cono
                u0, u1 = sorted((um[g], um[c]))
                if _cruzan_cono(s, (u0, b - largo[g] / 2, u1, b + largo[g] / 2), (a, b), R):
                    continue
                angulo = "tercer" if abs(um[c] - a) < abs(um[g] - a) else "primer"
                derecha = um[g] > a
                lado = ("a la derecha" if derecha else "a la izquierda") if eje == 0 else ("abajo" if derecha else "arriba")
                u0, u1 = min(a - R, um[g], um[c]), max(a + R, um[g], um[c])
                caja = (u0, b - R, u1, b + R) if eje == 0 else (b - R, u0, b + R, u1)
                return angulo, lado, caja
    return None


def _cruzan_cono(s, caja, centro, R):
    """Trazos ajenos al símbolo que entran en el rectángulo del cono (con un margen de un cuarto de radio): ni sus lados
    ni sus extremos (que quedan dentro), ni líneas de centro sobre el eje del símbolo. Cuatro o más: el cono es parte
    de un dibujo."""
    u0, v0, u1, v1 = caja
    m = 0.25 * R
    entra = ((np.maximum(s[:, 0], s[:, 2]) >= u0 - m) & (np.minimum(s[:, 0], s[:, 2]) <= u1 + m)
             & (np.maximum(s[:, 1], s[:, 3]) >= v0 - m) & (np.minimum(s[:, 1], s[:, 3]) <= v1 + m))
    adentro = ((np.minimum(s[:, 0], s[:, 2]) >= u0 - 0.05 * R) & (np.maximum(s[:, 0], s[:, 2]) <= u1 + 0.05 * R)
               & (np.minimum(s[:, 1], s[:, 3]) >= v0 - 0.05 * R) & (np.maximum(s[:, 1], s[:, 3]) <= v1 + 0.05 * R))
    eje = (np.abs(s[:, 1] - centro[1]) <= 0.05 * R) & (np.abs(s[:, 3] - centro[1]) <= 0.05 * R)
    return int(np.count_nonzero(entra & ~adentro & ~eje)) >= 4


def _une(s, p, q, tol):
    """Hay un segmento con un extremo junto a p y el otro junto a q."""
    d0p = np.hypot(s[:, 0] - p[0], s[:, 1] - p[1])
    d1q = np.hypot(s[:, 2] - q[0], s[:, 3] - q[1])
    d0q = np.hypot(s[:, 0] - q[0], s[:, 1] - q[1])
    d1p = np.hypot(s[:, 2] - p[0], s[:, 3] - p[1])
    return bool(np.any(((d0p <= tol) & (d1q <= tol)) | ((d0q <= tol) & (d1p <= tol))))


def proyeccion_por_imagen(hoja):
    """Círculos concéntricos en la zona del cajetín de una imagen (escaneos)."""
    try:
        from . import imagenes
        gris = imagenes.leer(hoja.imagen)
    except Exception:
        return None
    alto, ancho = gris.shape[:2]
    zona = hoja.rotulo or (0.5, 0.6, 1.0, 1.0)
    x0, y0, x1, y1 = int(zona[0] * ancho), int(zona[1] * alto), int(zona[2] * ancho), int(zona[3] * alto)
    recorte = gris[y0:y1, x0:x1]
    if recorte.size == 0:
        return None
    ppm = ancho / (hoja.ancho_mm or 841)
    circulos = cv2.HoughCircles(cv2.GaussianBlur(recorte, (3, 3), 1), cv2.HOUGH_GRADIENT, dp=1.2, minDist=2,
                                param1=120, param2=18, minRadius=max(3, int(1.5 * ppm)), maxRadius=max(6, int(15 * ppm)))
    if circulos is None:
        return None
    cs = np.round(circulos[0]).astype(int)
    for i, (xa, ya, ra) in enumerate(cs):
        for xb, yb, rb in cs[i + 1:]:
            chico, grande = sorted((ra, rb))
            if 1.4 <= grande / max(chico, 1) <= 3.5 and math.hypot(xa - xb, ya - yb) <= 0.2 * chico:
                caja = ((x0 + xa - 4 * grande) / ancho, (y0 + ya - grande) / alto, (x0 + xa + 4 * grande) / ancho, (y0 + ya + grande) / alto)
                return {"tipo": "proyeccion", "angulo": "", "caja": caja, "certeza": "Inferencia",
                        "evidencia": "Posible símbolo de proyección (círculos concéntricos en la zona del cajetín).", "origen": "imagen"}
    return None


def detecciones(hoja, config):
    """Resultado del detector entrenado en la hoja: [{clase, caja, confianza, debil}] (caja normalizada), de mayor a menor
    confianza. «debil»: bajo el umbral del modelo (solo soldaduras de escaneos, ver CANDIDATOS_ESCANEO); quien use la
    lista debe confirmarlas o dejarlas de lado. None si el detector no está disponible. Se calcula una sola vez por hoja.
    Si el dibujo está girado dentro de la hoja (la mayoría del texto corre en vertical), el detector mira la imagen
    enderezada: aprendió los símbolos derechos. En un escaneo el giro no se conoce todavía (el OCR de la hoja lee solo
    texto horizontal) y el detector mira la imagen tal cual."""
    from . import detector, imagenes
    if not config.get("detector_simbolos", True) or not detector.disponible():
        return None
    if hoja.detecciones is None:
        try:
            gris = imagenes.leer(hoja.imagen)
        except (OSError, ValueError):
            return None
        alto, ancho = gris.shape[:2]
        px_mm = ancho / hoja.ancho_mm if hoja.ancho_mm else 150 / 25.4
        giro = giro_del_dibujo(hoja)
        if giro:
            gris = cv2.rotate(gris, {90: cv2.ROTATE_90_CLOCKWISE, 180: cv2.ROTATE_180, 270: cv2.ROTATE_90_COUNTERCLOCKWISE}[giro])
        hoja.detecciones = []
        for d in detector.detectar(gris, px_mm, candidatos=None if hoja.texto_vectorial else CANDIDATOS_ESCANEO):
            x0, y0, x1, y1 = _caja_sin_giro(d["caja_px"], giro, ancho, alto)
            hoja.detecciones.append({"clase": d["clase"], "confianza": d["confianza"], "debil": d.get("debil", False),
                                     "caja": (max(0.0, x0 / ancho), max(0.0, y0 / alto), min(1.0, x1 / ancho), min(1.0, y1 / alto))})
    return hoja.detecciones


def giro_del_dibujo(hoja):
    """Giro del dibujo dentro de la hoja (90, 180 o 270 grados, antihorario, como la rotación de los textos): el de la
    mayoría de los caracteres de la hoja, si pasa del 60 %. 0 si el dibujo está derecho o hay poco texto. Las cotas
    verticales de un dibujo derecho son minoría frente a notas, títulos y cajetín."""
    cuenta = Counter()
    for t in hoja.textos:
        if t.fuera:
            continue
        g = round((t.rotacion or 0.0) / 90) % 4 * 90
        if abs((((t.rotacion or 0.0) - g + 180) % 360) - 180) < 10:
            cuenta[g] += len(t.texto.strip())
    total = sum(cuenta.values())
    if total < 100:
        return 0
    g, n = cuenta.most_common(1)[0]
    return g if n >= 0.6 * total else 0


def _caja_sin_giro(caja, giro, ancho, alto):
    """Caja (px) de la imagen enderezada con cv2.rotate devuelta a la imagen de la hoja (ancho × alto px)."""
    a, b, c, d = caja
    if giro == 90:  # se giró en sentido horario: (x, y) → (alto - y, x)
        return b, alto - c, d, alto - a
    if giro == 270:  # antihorario: (x, y) → (y, ancho - x)
        return ancho - d, a, ancho - b, c
    if giro == 180:
        return ancho - c, alto - d, ancho - a, alto - b
    return a, b, c, d


def por_detector(hoja, config):
    """Símbolos que encuentra el detector entrenado en la imagen de la hoja. None si el detector no está disponible.
    En un PDF vectorial con texto solo quedan las detecciones que el archivo confirma (ver confirmar_en_archivo). En un
    escaneo, el círculo con el número de una vista junto a su título es un «identificador_vista», no un globo."""
    dets = detecciones(hoja, config)
    if dets is None:
        return None
    vectorial = hoja.texto_vectorial and not hoja.anotaciones
    contexto = _contexto_archivo(hoja) if vectorial else None
    # PDF con el texto dibujado con trazos: el texto es del OCR, pero las líneas son las del archivo y prueban la forma
    del_archivo = not vectorial and not hoja.anotaciones and trazos_del_archivo(hoja)
    seg = _segmentos(hoja) if del_archivo else None
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    imagen = {}  # imagen y líneas del escaneo, se cargan si hace falta confirmar una detección débil
    soldaduras = []  # escaneo: zonas (mm) de las soldaduras ya aceptadas; las detecciones vienen de mayor a menor puntaje
    salida = []
    for d in dets:
        caja = d["caja"]
        if d.get("debil") and vectorial:
            continue  # en un PDF vectorial solo se usan las detecciones sobre el umbral del modelo
        if d["clase"] != "globo" and _sobre_texto(hoja, d):
            continue
        if d["clase"] == "globo" and del_archivo and any(contiene(g["caja"], (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2)
                                                         for g in hoja.globos if g.get("origen") == "vector"):
            continue  # globo ya leído de los círculos del archivo (hoja.globos): no es otro globo sin número
        if d["clase"] == "globo" and del_archivo and _llamada_de_corte(hoja, seg, caja):
            # círculo atravesado por una línea de corte: llamada de sección, no globo; sus textos no son cotas
            salida.append({"tipo": "linea_corte", "caja": caja, "certeza": "Inferencia", "confianza": d["confianza"],
                           "texto": " ".join(t.texto.strip() for t in hoja.textos if not t.fuera and contiene(caja, t.cx, t.cy)),
                           "origen": "detector", "evidencia": "Círculo atravesado por una línea de corte en los trazos del "
                                                             "archivo: llamada de una sección o un detalle, no un globo."})
            continue
        numero = lectura_globos.numero_y_referencia(hoja, caja)[0] if d["clase"] == "globo" else None
        if d["clase"] == "globo" and not vectorial:
            titulo = lectura_globos.titulo_de_vista(hoja, caja, numero)
            if titulo is not None:
                salida.append({"tipo": "identificador_vista", "caja": caja, "texto": numero.texto.strip() if numero else "",
                               "titulo": titulo.texto, "certeza": "Inferencia", "confianza": d["confianza"],
                               "origen": "detector", "evidencia": f"Círculo junto al título de la vista «{titulo.texto}»."})
                continue
        if d["clase"].startswith("proyeccion_"):
            angulo = d["clase"].split("_")[1]
            salida.append({"tipo": "proyeccion", "angulo": angulo, "caja": caja, "certeza": "Inferencia",
                           "confianza": d["confianza"], "origen": "detector",
                           "evidencia": f"Símbolo de proyección en {angulo} ángulo según el detector de símbolos "
                                        f"(confianza {d['confianza']:.2f}); confírmelo en el plano."})
            continue
        textos = [t for t in hoja.textos if not t.fuera and contiene(caja, t.cx, t.cy)]
        if d["clase"] == "simbolo_dato" and any(re.search(r"\d\D*\d", t.texto) for t in textos):
            continue  # la letra de un símbolo de dato no es un número: es una cota (p. ej. vertical) mal tomada por símbolo
        s = {"tipo": d["clase"], "caja": caja, "texto": " ".join(t.texto for t in textos), "certeza": "Inferencia",
             "confianza": d["confianza"], "origen": "detector"}
        if d["clase"] == "globo":  # el número leído en el círculo («» si no se leyó: en un esquema puede ser un componente)
            s["numero"] = numero.texto.strip() if numero is not None else ""
        if vectorial:
            motivo = confirmar_en_archivo(hoja, d, contexto)
            if not motivo:
                continue
            s["evidencia"] = motivo
        elif del_archivo and d["clase"] in ("marco_gdt", "simbolo_dato"):
            caja_mm = (caja[0] * W, caja[1] * H, caja[2] * W, caja[3] * H)
            if d["clase"] == "marco_gdt" and (not _marco_en_trazos(seg, caja_mm) or (
                    d["confianza"] < CONFIANZA_ALTA and not _contenido_de_marco(hoja, caja))):
                continue  # sin el recuadro con sus compartimentos en los trazos es otra figura (un globo partido)
            if d["clase"] == "simbolo_dato" and not _recuadro_en_trazos(seg, caja_mm):
                continue  # la letra suelta de un corte o una vista no va en un recuadro
            s["evidencia"] = ("Marco con sus compartimentos en los trazos del archivo; valores leídos con OCR."
                              if d["clase"] == "marco_gdt" else "Recuadro del símbolo de dato en los trazos del archivo.")
        elif d["clase"] == "marco_gdt" and d["confianza"] < CONFIANZA_ALTA and not _contenido_de_marco(hoja, caja):
            continue  # escaneo: un marco GD&T lleva el valor de la tolerancia y sus datos; sin leerlos, es otra figura
        elif d.get("debil"):
            motivo = _soldadura_en_escaneo(hoja, caja, imagen, soldaduras) if d["clase"] == "soldadura" else ""
            if not motivo:
                continue
            s["evidencia"] = motivo
        elif d["clase"] == "soldadura":
            soldaduras.append(_mm(hoja, caja[0], caja[1]) + _mm(hoja, caja[2], caja[3]))
        salida.append(s)
    return _globos_del_mismo_tamano(hoja, salida)


def _soldadura_en_escaneo(hoja, caja, imagen, ocupadas):
    """Escaneo: una soldadura débil del detector se acepta si la imagen y el OCR muestran las partes del símbolo: una
    línea de referencia horizontal de 4 a 60 mm (líneas de la imagen), la flecha (un trazo recto inclinado que sale
    de uno de sus extremos hacia afuera) y la anotación propia de la soldadura: el tamaño escrito a ambos lados de la
    línea, uno sobre otro (soldadura por ambos lados), o el tamaño de un lado y «TÍP.»/«TYP» en la cola. Una cota
    lleva su número de un solo lado y termina en líneas de extensión; el borde de una pieza con una cifra mal leída
    por el OCR cerca no tiene esa anotación. Nada de eso puede estar dentro de un globo: el globo partido tiene su
    número sobre la línea que lo divide y su línea guía sale inclinada, como una soldadura pequeña.
    ocupadas: zonas (mm) de las soldaduras ya aceptadas. Una línea de referencia es de un solo símbolo: el detector
    entrega a veces la misma soldadura dos veces, con cajas corridas, y la segunda no se cuenta. La línea usada se agrega."""
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    if "gris" not in imagen:
        try:
            from . import imagenes
            imagen["gris"] = imagenes.leer(hoja.imagen)
        except (OSError, ValueError):
            imagen["gris"] = None
        globos = np.asarray([expandir(d["caja"], 1.0 / W, 1.0 / H) for d in hoja.detecciones or [] if d["clase"] == "globo"],
                            dtype=float).reshape(-1, 4) * np.array([W, H, W, H])

        def en_globo(xs, ys):
            """Puntos (mm) dentro de algún globo del detector."""
            xs, ys = np.atleast_1d(xs)[:, None], np.atleast_1d(ys)[:, None]
            return ((xs >= globos[:, 0]) & (xs <= globos[:, 2]) & (ys >= globos[:, 1]) & (ys <= globos[:, 3])).any(axis=1)
        h = np.asarray([l[:4] for l in hoja.lineas if not isinstance(l[0], str) and abs(l[1] - l[3]) * H <= 0.3],
                       dtype=float).reshape(-1, 4) * np.array([W, H, W, H])
        h = h[~en_globo((h[:, 0] + h[:, 2]) / 2, (h[:, 1] + h[:, 3]) / 2)]
        imagen["horizontales"] = np.column_stack([np.minimum(h[:, 0], h[:, 2]), np.maximum(h[:, 0], h[:, 2]),
                                                  (h[:, 1] + h[:, 3]) / 2])
        # el tamaño leído tiene forma de texto: cada carácter es a lo sumo tan ancho como alto (el OCR también «lee»
        # cifras en trazos de un dibujo denso, con cajas mucho más anchas)
        imagen["tamanos"] = [(t, t.caja[0] * W, t.caja[1] * H, t.caja[2] * W, t.caja[3] * H) for t in hoja.textos
                             if not t.fuera and abs(((t.rotacion + 180) % 360) - 180) < 3
                             and TAMANO_SOLDADURA.fullmatch(t.texto.replace(" ", "")) and not en_globo(t.cx * W, t.cy * H)[0]
                             and (t.caja[2] - t.caja[0]) * W <= (t.caja[3] - t.caja[1]) * H * len(t.texto.replace(" ", ""))]
        imagen["tipicos"] = [(t, t.caja[0] * W, t.caja[1] * H, t.caja[2] * W, t.caja[3] * H) for t in hoja.textos
                             if not t.fuera and TIPICO.search(t.norm) and not en_globo(t.cx * W, t.cy * H)[0]]
    gris = imagen["gris"]
    if gris is None or not len(imagen["horizontales"]):
        return ""
    x0, y0, x1, y1 = caja[0] * W, caja[1] * H, caja[2] * W, caja[3] * H
    xl, xr, y = imagen["horizontales"].T
    m = 2.0
    referencia = ((y >= y0 - m) & (y <= y1 + m) & (xr - xl >= 4) & (xr - xl <= 60)
                  & (np.minimum(xr, x1 + m) - np.maximum(xl, x0 - m) >= 0.6 * (xr - xl)))
    for a, b, yy in imagen["horizontales"][referencia]:
        if any(o[0] <= (a + b) / 2 <= o[2] and o[1] <= yy <= o[3] for o in ocupadas):
            continue  # línea de otra soldadura ya aceptada: es el mismo símbolo
        sobre = [(t, tx0, tx1) for t, tx0, ty0, tx1, ty1 in imagen["tamanos"] if tx0 >= a - 1 and tx1 <= b + 1
                 and -0.3 <= yy - ty1 <= 2.0]
        bajo = [(t, tx0, tx1) for t, tx0, ty0, tx1, ty1 in imagen["tamanos"] if tx0 >= a - 1 and tx1 <= b + 1
                and -0.3 <= ty0 - yy <= 2.0]
        par = next(((s, i) for s, sa, sb in sobre for i, ia, ib in bajo if min(sb, ib) > max(sa, ia)), None)
        tipico = next((t for t, tx0, ty0, tx1, ty1 in imagen["tipicos"]
                       if (0 <= tx0 - b <= 6 or 0 <= a - tx1 <= 6) and ty0 - 3 <= yy <= ty1 + 3), None)
        if not (par or ((sobre or bajo) and tipico)) or not _flecha_en_imagen(gris, gris.shape[1] / W, a, b, yy):
            continue
        ocupadas.append((a - 0.5, yy - 0.5, b + 0.5, yy + 0.5))
        if par:
            return (f"Línea de referencia con su flecha y el tamaño a ambos lados («{par[0].texto.strip()}» y "
                    f"«{par[1].texto.strip()}»), leídos con OCR.")
        return (f"Línea de referencia con su flecha, el tamaño «{(sobre or bajo)[0][0].texto.strip()}» y "
                f"«{tipico.texto.strip()}» en la cola (imagen y OCR).")
    return ""


def _flecha_en_imagen(gris, px_mm, xl, xr, y):
    """Trazo recto inclinado entre 15° y 70° que sale de un extremo de la línea de referencia, hacia afuera: 6 mm de
    tinta casi continua. El extremo de una cota tiene una línea de extensión (90°) y la cola de una soldadura, dos trazos
    cortos."""
    for x, afuera in ((xl, -1), (xr, 1)):
        for grados in range(15, 71, 3):
            for arriba in (1, -1):
                dx, dy = afuera * math.cos(math.radians(grados)), -arriba * math.sin(math.radians(grados))
                if any(_cobertura(gris, px_mm, x + corrido, y, dx, dy) >= 0.9 for corrido in (-0.6, -0.3, 0.0, 0.3, 0.6)):
                    return True
    return False


def _cobertura(gris, px_mm, x, y, dx, dy, desde=0.8, hasta=6.0):
    """Fracción del rayo (mm) con tinta: gris < 225 en algún píxel vecino (el trazo escaneado puede correrse uno)."""
    r = np.arange(desde, hasta, 0.5 / px_mm)
    px = np.round((x + r * dx) * px_mm).astype(int)
    py = np.round((y + r * dy) * px_mm).astype(int)
    if px.min() < 1 or py.min() < 1 or px.max() >= gris.shape[1] - 1 or py.max() >= gris.shape[0] - 1:
        return 0.0
    vecinos = np.min([gris[py + i, px + j] for i in (-1, 0, 1) for j in (-1, 0, 1)], axis=0)
    return float(np.mean(vecinos < 225))


def trazos_del_archivo(hoja):
    """Las líneas de la hoja son las del archivo (PDF vectorial, también el que trae el texto dibujado con trazos y se
    lee con OCR), no las que la relectura saca de la imagen de un escaneo: su geometría es exacta y sirve de prueba."""
    return bool(hoja.lineas) and (hoja.texto_vectorial or (hoja.lectura or {}).get("fuente_ocr") == "trazos")


def _llamada_de_corte(hoja, seg, caja):
    """El círculo del archivo que ocupa la caja (normalizada) del detector lo atraviesa una línea de corte
    (globos.atraviesa): es la llamada de una sección o un detalle, no un globo."""
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    x0, y0, x1, y1 = caja[0] * W, caja[1] * H, caja[2] * W, caja[3] * H
    lado = max(x1 - x0, y1 - y0)
    for c in hoja.circulos:
        if isinstance(c[0], str):
            continue
        cx, cy, r = c[0] * W, c[1] * H, c[2] * W
        if x0 <= cx <= x1 and y0 <= cy <= y1 and 0.3 * lado <= r <= 0.7 * lado and lectura_globos.atraviesa(seg, cx, cy, r):
            return True
    return False


def _marco_en_trazos(seg, caja_mm):
    """Marco GD&T dibujado con trazos en la caja (mm) del detector: un rectángulo, con rectas arriba y abajo que cubren
    la mayor parte de su largo, dividido en dos compartimentos o más (el del símbolo y el de la tolerancia). Un globo
    partido, un título subrayado o una cota en un recuadro no tienen esa forma. Si la caja es más alta que ancha, el
    dibujo está girado en la hoja y el marco corre en vertical."""
    if seg is None or not len(seg):
        return False
    x0, y0, x1, y1 = caja_mm
    s = seg
    if y1 - y0 > x1 - x0:
        s, (x0, y0, x1, y1) = seg[:, [1, 0, 3, 2]], (y0, x0, y1, x1)
    alto, largo = max(0.5, y1 - y0), x1 - x0
    xa, xb = np.minimum(s[:, 0], s[:, 2]), np.maximum(s[:, 0], s[:, 2])
    horizontal = np.abs(s[:, 3] - s[:, 1]) <= 0.05 * np.maximum(xb - xa, 1e-9) + 0.05
    cubre = np.minimum(xb, x1) - np.maximum(xa, x0) >= 0.6 * largo
    ym = (s[:, 1] + s[:, 3]) / 2
    arriba = np.any(horizontal & cubre & (np.abs(ym - y0) <= 0.35 * alto))
    abajo = np.any(horizontal & cubre & (np.abs(ym - y1) <= 0.35 * alto))
    return bool(arriba and abajo and _casillas(seg, caja_mm) >= 2)


def _recuadro_en_trazos(seg, caja_mm):
    """Recuadro de trazos alrededor del centro de la caja (mm) del detector: el del símbolo de dato, con la letra
    adentro. Se busca como el de una letra que ocupa el centro de la caja (_letra_en_recuadro)."""
    if seg is None or not len(seg):
        return False
    x0, y0, x1, y1 = caja_mm
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    return _letra_en_recuadro(seg, (cx - 0.15 * w, cy - 0.15 * h, cx + 0.15 * w, cy + 0.15 * h))


def _contenido_de_marco(hoja, caja):
    """Texto del OCR dentro de la caja (con 0,5 mm de margen) con lo que lleva un marco GD&T: cifras del valor de la
    tolerancia (el OCR lee a veces «.OOO» por «.000») o letras de dato sueltas («D C A»)."""
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    zona = expandir(caja, 0.5 / W, 0.5 / H)
    return any(VALOR_OCR.search(t.texto) or DATOS_OCR.search(t.texto)
               for t in hoja.textos if not t.fuera and contiene(zona, t.cx, t.cy))


def _globos_del_mismo_tamano(hoja, simbolos):
    """Los globos de una hoja se dibujan del mismo tamaño: un círculo del detector de menos de la mitad del diámetro
    típico de los globos con número (al menos tres) es otra figura, como una cabeza de tornillo o un agujero."""
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0

    def diametro(c):
        return min((c[2] - c[0]) * W, (c[3] - c[1]) * H)
    tipicos = [diametro(s["caja"]) for s in simbolos if s["tipo"] == "globo"
               and lectura_globos.numero_y_referencia(hoja, s["caja"])[0] is not None]
    tipicos += [diametro(g["caja"]) for g in hoja.globos if g.get("origen") == "vector"]
    if len(tipicos) < 3:
        return simbolos
    tipico = sorted(tipicos)[len(tipicos) // 2]
    return [s for s in simbolos if s["tipo"] != "globo" or diametro(s["caja"]) >= 0.5 * tipico]


def _sobre_texto(hoja, d):
    """La detección cae en el título de una vista o la tapa un texto con palabras (nota, rótulo, número de plano):
    un marco GD&T, una soldadura, un símbolo de dato o el de proyección no llevan palabras de cuatro letras o más (en
    un marco solo hay símbolos, valores y letras de dato), y el de proyección no lleva texto. Vale también en escaneos,
    con el texto del OCR: el detector confunde títulos subrayados con marcos y números grandes con el cono."""
    caja = d["caja"]
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    if any(v.get("caja_etiqueta") and contiene(v["caja_etiqueta"], cx, cy) for v in hoja.vistas):
        return True
    area = max(1e-12, (caja[2] - caja[0]) * (caja[3] - caja[1]))
    proyeccion = d["clase"].startswith("proyeccion")
    for t in hoja.textos:
        if t.fuera or _interseccion(t.caja, caja) < 0.5 * area:
            continue
        if PALABRA.search(t.norm) or (proyeccion and len(re.findall(r"[A-Z0-9]", t.norm)) >= 2):
            return True
    return False


# ------------------------------------------------------------------ evidencia del archivo (PDF vectorial con texto)
def _contexto_archivo(hoja):
    """Datos del archivo que se usan para confirmar detecciones: segmentos en mm, globos e identificadores de vista."""
    return {"segmentos": _segmentos(hoja), "globos": [g["caja"] for g in hoja.globos if g.get("origen") == "vector"],
            "vistas": [v["caja"] for v in lectura_globos.identificadores_vista(hoja)]}


def confirmar_en_archivo(hoja, d, contexto):
    """Motivo por el que el archivo confirma una detección; "" si no la confirma."""
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    caja = d["caja"]
    caja_mm = (caja[0] * W, caja[1] * H, caja[2] * W, caja[3] * H)
    textos = [t for t in hoja.textos if not t.fuera and contiene(expandir(caja, 0.5 / W, 0.5 / H), t.cx, t.cy)]
    seg = contexto["segmentos"]
    clase = d["clase"]
    if clase == "globo":
        return _globo_confirmado(hoja, d, textos, contexto, caja_mm)
    if clase == "marco_gdt":
        return _marco_confirmado(d, textos, seg, caja_mm)
    if clase == "simbolo_dato":
        for t in textos:
            letra = t.texto.strip()
            if LETRA_DATO.fullmatch(letra) and _letra_en_recuadro(seg, (t.caja[0] * W, t.caja[1] * H, t.caja[2] * W, t.caja[3] * H)):
                return f"Letra de dato «{letra}» en su recuadro (texto y trazos del archivo)."
        return ""
    if clase == "soldadura":
        return "Línea de referencia con flecha y símbolo de soldadura en los trazos del archivo." \
            if _soldadura_en_trazos(seg, caja_mm) else ""
    return "Detección sin comprobación en el archivo."


def _letra_en_recuadro(seg, caja_mm):
    """La letra (caja en mm) está encerrada en un recuadro de trazos, como la del símbolo de dato (ASME Y14.5, ISO 5459:
    la letra en un cuadro unido al triángulo): una recta arriba y otra abajo que pasan por encima y por debajo de toda
    la letra, y una a cada lado que cubre su alto, todas a menos de una vez y media su altura. La letra de una línea
    de corte o de una vista va suelta junto a la flecha."""
    if not len(seg):
        return False
    x0, y0, x1, y1 = caja_mm
    alto = max(0.5, y1 - y0, x1 - x0)
    lejos = 1.5 * alto
    xa, xb = np.minimum(seg[:, 0], seg[:, 2]), np.maximum(seg[:, 0], seg[:, 2])
    ya, yb = np.minimum(seg[:, 1], seg[:, 3]), np.maximum(seg[:, 1], seg[:, 3])
    horizontal = (yb - ya) <= 0.05 * np.maximum(xb - xa, 1e-9) + 0.05
    vertical = (xb - xa) <= 0.05 * np.maximum(yb - ya, 1e-9) + 0.05
    cruza_x = (xa <= x0 + 0.1) & (xb >= x1 - 0.1)
    cruza_y = (ya <= y0 + 0.1) & (yb >= y1 - 0.1)
    ym, xm = (ya + yb) / 2, (xa + xb) / 2
    arriba = np.any(horizontal & cruza_x & (ym <= y0 + 0.1) & (ym >= y0 - lejos))
    abajo = np.any(horizontal & cruza_x & (ym >= y1 - 0.1) & (ym <= y1 + lejos))
    izquierda = np.any(vertical & cruza_y & (xm <= x0 + 0.1) & (xm >= x0 - lejos))
    derecha = np.any(vertical & cruza_y & (xm >= x1 - 0.1) & (xm <= x1 + lejos))
    return bool(arriba and abajo and izquierda and derecha)


def _globo_confirmado(hoja, d, textos, contexto, caja_mm):
    caja = d["caja"]
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    if any(contiene(c, cx, cy) for c in contexto["vistas"]):
        return ""  # círculo con el número de una vista, junto a su título
    if any(contiene(c, cx, cy) for c in contexto["globos"]):
        return ""  # globo ya leído de los círculos del archivo (hoja.globos)
    numeros = [t.texto.strip() for t in textos if lectura_globos.NUMERO_GLOBO.fullmatch(t.texto.strip())]
    if numeros:
        return f"Número «{numeros[0]}» en el texto del archivo."
    if textos or contexto["globos"]:
        return ""  # letra de un corte o detalle, o una hoja cuyos globos traen el número como texto
    area = max(1e-12, (caja[2] - caja[0]) * (caja[3] - caja[1]))
    if any(_interseccion(t.caja, caja) >= 0.1 * area for t in hoja.textos if not t.fuera):
        return ""  # una letra redonda de un texto vecino (la «P» o el «0» de una cota)
    # el número puede estar dibujado con trazos (fuentes SHX): un círculo del archivo del tamaño de la detección y
    # varios trazos cortos dentro
    x0, y0, x1, y1 = caja_mm
    w, h = x1 - x0, y1 - y0
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    circulo = any(abs(c[0] * W - (x0 + x1) / 2) <= 0.25 * w and abs(c[1] * H - (y0 + y1) / 2) <= 0.25 * h
                  and 0.3 * max(w, h) <= c[2] * W <= 0.7 * max(w, h) for c in hoja.circulos if not isinstance(c[0], str))
    seg = contexto["segmentos"]
    if circulo and len(seg):
        dentro = ((np.minimum(seg[:, 0], seg[:, 2]) >= x0 + 0.15 * w) & (np.maximum(seg[:, 0], seg[:, 2]) <= x1 - 0.15 * w)
                  & (np.minimum(seg[:, 1], seg[:, 3]) >= y0 + 0.15 * h) & (np.maximum(seg[:, 1], seg[:, 3]) <= y1 - 0.15 * h))
        if np.count_nonzero(dentro) >= 3:
            return "Globo con el número dibujado con trazos (sin texto en el archivo)."
    return ""


def _interseccion(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def _area(c):
    return max(1e-12, (c[2] - c[0]) * (c[3] - c[1]))


def _marco_confirmado(d, textos, seg, caja_mm):
    """Un marco GD&T tiene el símbolo de la característica (Unicode o fuente GD&T) o, si el símbolo está dibujado con
    trazos, un valor de tolerancia con su dato o en una casilla aparte. Una cota básica (un número en un recuadro) o un
    título no son marcos. Las fuentes GD&T escriben también el signo de diámetro de las cotas («n» en AIGDT): un texto
    en esa fuente prueba el marco solo si trae otro símbolo."""
    simbolo = next((t for t in textos if SIMBOLO_GDT.search(t.texto) or (
        FUENTE_GDT.search(t.fuente or "") and re.sub(r"[⌀Ø∅øn\d\s.,±+\-()/xX]", "", t.texto))), None)
    if simbolo:
        return f"Símbolo GD&T en el texto del archivo («{simbolo.texto}»)."
    valores = [t for t in textos if VALOR_TOLERANCIA.fullmatch(t.texto.strip())]
    con_datos = [t for t in textos if VALOR_CON_DATOS.fullmatch(t.texto.strip())]
    datos = [t for t in textos if DATOS_GDT.fullmatch(t.texto.strip())]
    if con_datos or (valores and datos):
        partes = con_datos or valores + datos
        return f"Tolerancia y dato en el texto del archivo («{' | '.join(t.texto for t in partes)}»)."
    casillas = _casillas(seg, caja_mm)
    if valores and casillas >= 2:
        return f"Valor de tolerancia «{valores[0].texto}» en un marco de {casillas} casillas."
    if not textos and d["confianza"] >= CONFIANZA_ALTA and casillas >= 2:
        return f"Marco de {casillas} casillas dibujado con trazos (sin texto en el archivo)."
    return ""


def _casillas(seg, caja_mm):
    """Casillas del recuadro: separadores de la altura del marco dentro de la caja, menos uno. Las casillas van una tras
    otra a lo largo del marco: si la caja es más alta que ancha, el dibujo está girado y los separadores son horizontales."""
    if not len(seg):
        return 0
    x0, y0, x1, y1 = caja_mm
    if y1 - y0 > x1 - x0:
        seg, (x0, y0, x1, y1) = seg[:, [1, 0, 3, 2]], (y0, x0, y1, x1)
    alto = max(0.5, y1 - y0)
    largo = np.hypot(seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1])
    vertical = ((np.abs(seg[:, 2] - seg[:, 0]) <= 0.05 * largo + 0.05) & (largo >= 0.6 * alto) & (largo <= 1.6 * alto)
                & (seg[:, 0] >= x0 - 1) & (seg[:, 0] <= x1 + 1)
                & (np.minimum(seg[:, 1], seg[:, 3]) >= y0 - 0.4 * alto - 1) & (np.maximum(seg[:, 1], seg[:, 3]) <= y1 + 0.4 * alto + 1))
    xs = sorted(seg[vertical][:, 0])
    distintos = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 0.4]
    return max(0, len(distintos) - 1)


def _soldadura_en_trazos(seg, caja_mm):
    """Símbolo de soldadura (AWS A2.4 / ISO 2553) en los trazos: una línea de referencia; en uno de sus extremos, una
    flecha (segmento inclinado con punta en el otro extremo), y el símbolo apoyado sobre la línea (trazos que la tocan
    entre sus extremos). El borde de una pieza tiene esquinas, pero no la flecha con punta. La línea de referencia es
    horizontal, o vertical si el dibujo está girado dentro de la hoja."""
    if not len(seg):
        return False
    x0, y0, x1, y1 = caja_mm
    return _soldadura_horizontal(seg, caja_mm) or _soldadura_horizontal(seg[:, [1, 0, 3, 2]], (y0, x0, y1, x1))


def _soldadura_horizontal(seg, caja_mm):
    x0, y0, x1, y1 = caja_mm
    m = 2.0
    largo = np.hypot(seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1])
    dentro = ((np.minimum(seg[:, 0], seg[:, 2]) >= x0 - m) & (np.maximum(seg[:, 0], seg[:, 2]) <= x1 + m)
              & (np.minimum(seg[:, 1], seg[:, 3]) >= y0 - m) & (np.maximum(seg[:, 1], seg[:, 3]) <= y1 + m))
    horizontal = dentro & (largo > 0.5) & (np.abs(seg[:, 3] - seg[:, 1]) <= 0.03 * largo + 0.05)
    for xl, xr, y in _tramos_horizontales(seg[horizontal]):
        if xr - xl < max(6.0, 0.3 * (x1 - x0)):
            continue
        if not _toca_linea(seg, largo, xl, xr, y):
            continue
        if any(_flecha_desde(seg, largo, (x, y)) for x in (xl, xr)):
            return True
    return False


def _tramos_horizontales(s):
    """Une los segmentos horizontales colineales y contiguos (la línea de referencia puede venir partida)."""
    tramos = sorted(((min(a[0], a[2]), max(a[0], a[2]), (a[1] + a[3]) / 2) for a in s), key=lambda t: t[2])
    filas = []
    for t in tramos:  # filas de segmentos a la misma altura
        if filas and abs(t[2] - filas[-1][-1][2]) <= 0.3:
            filas[-1].append(t)
        else:
            filas.append([t])
    salida = []
    for fila in filas:
        fila.sort()
        actual = list(fila[0])
        for xl, xr, y in fila[1:]:
            if xl <= actual[1] + 1.0:
                actual[1] = max(actual[1], xr)
            else:
                salida.append(tuple(actual))
                actual = [xl, xr, y]
        salida.append(tuple(actual))
    return salida


def _toca_linea(seg, largo, xl, xr, y):
    """Trazos cortos no horizontales con un extremo sobre la línea, entre sus extremos (el símbolo de soldadura)."""
    no_horizontal = (np.abs(seg[:, 3] - seg[:, 1]) >= 0.3 * largo) & (largo >= 1.0) & (largo <= 12.0)
    toca = np.zeros(len(seg), dtype=bool)
    for i in (0, 2):
        toca |= (np.abs(seg[:, i + 1] - y) <= 0.5) & (seg[:, i] > xl + 0.8) & (seg[:, i] < xr - 0.8)
    return bool(np.any(no_horizontal & toca))


def _flecha_desde(seg, largo, extremo):
    """Segmento inclinado de 4 mm o más que sale del extremo de la línea de referencia y termina en punta de flecha."""
    ex, ey = extremo
    inclinado = (np.abs(seg[:, 3] - seg[:, 1]) >= 0.25 * largo) & (largo >= 4.0)
    for i, j in ((0, 2), (2, 0)):
        junto = inclinado & (np.hypot(seg[:, i] - ex, seg[:, i + 1] - ey) <= 1.5)
        for k in np.nonzero(junto)[0]:
            d = ((seg[k, j] - seg[k, i]) / largo[k], (seg[k, j + 1] - seg[k, i + 1]) / largo[k])
            if _punta_de_flecha(seg, largo, (seg[k, j], seg[k, j + 1]), d, k):
                return True
    return False


def _punta_de_flecha(seg, largo, p, d, k, candidatos=None, abertura=35):
    """Punta de flecha en el extremo p de un segmento de dirección d: dos trazos cortos casi paralelos a él que se
    juntan en un vértice sobre su prolongación, a menos de 5 mm de p, uno a cada lado del eje. La línea de la flecha
    puede terminar en la punta o en la base del triángulo. Rayados o hilos de rosca son paralelos, pero no se juntan.
    candidatos: índices de los segmentos que pueden formarla (los de cerca de p, de un índice _Trazos); k (o None) es
    el segmento de la propia línea; abertura: ángulo máximo entre cada lado y la línea."""
    px, py = p
    if candidatos is None:
        candidatos = np.arange(len(seg))
    candidatos = np.asarray(candidatos, dtype=int)
    c = seg[candidatos]
    cerca = (largo[candidatos] >= 0.5) & (largo[candidatos] <= 6.0) & (
        np.minimum(np.hypot(c[:, 0] - px, c[:, 1] - py), np.hypot(c[:, 2] - px, c[:, 3] - py)) <= 5.0)
    if k is not None:
        cerca &= candidatos != k
    idx = candidatos[cerca]
    if len(idx) < 2:
        return False
    paralelo = np.abs((seg[idx, 2] - seg[idx, 0]) * d[0] + (seg[idx, 3] - seg[idx, 1]) * d[1]) / largo[idx]
    lados = idx[paralelo >= math.cos(math.radians(abertura))]
    for a, q1 in enumerate(lados):
        for q2 in lados[a + 1:]:
            for e1 in (0, 2):
                for e2 in (0, 2):
                    vx, vy = seg[q1, e1], seg[q1, e1 + 1]
                    if math.hypot(vx - seg[q2, e2], vy - seg[q2, e2 + 1]) > 0.3:
                        continue
                    if abs((vx - px) * d[1] - (vy - py) * d[0]) > 0.6 or math.hypot(vx - px, vy - py) > 5.0:
                        continue  # el vértice no está sobre la prolongación de la flecha
                    c1 = (seg[q1, 2 - e1] - vx) * d[1] - (seg[q1, 3 - e1] - vy) * d[0]
                    c2 = (seg[q2, 2 - e2] - vx) * d[1] - (seg[q2, 3 - e2] - vy) * d[0]
                    if c1 * c2 < 0:
                        return True
    return False


# ------------------------------------------------------------------ soldaduras leídas de los trazos (PDF vectorial)
# texto que acompaña al símbolo de soldadura junto a la línea de referencia: tamaño («1/4», «(1/4)», «6», «4.5», «a5»
# de ISO 2553), profundidad del bisel con la garganta efectiva entre paréntesis («1/2(3/8)»), largo y paso de una
# soldadura intermitente («2-6», «50-150») o abertura de raíz («0»)
_MEDIDA_SOLDADURA = r"(?:\d{1,2}\s\d{1,2}/\d{1,2}|\d{1,2}/\d{1,2}|\d{1,3}(?:[.,]\d{1,2})?)"
TEXTO_SOLDADURA = re.compile(rf"[az]?\(?{_MEDIDA_SOLDADURA}\)?(?:\s*\({_MEDIDA_SOLDADURA}\))?"
                             rf"(?:\s*-\s*{_MEDIDA_SOLDADURA})?")


class _Trazos:
    """Segmentos en mm con un índice de sus extremos por celdas, para buscar rápido lo que llega a un punto o a una línea
    en una hoja con decenas de miles de trazos."""
    CELDA = 2.0

    def __init__(self, seg):
        self.seg = seg
        self.largo = np.hypot(seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1])
        celdas = np.floor(np.concatenate([seg[:, 0:2], seg[:, 2:4]]) / self.CELDA).astype(np.int64)
        n = len(seg)
        # celda → segmentos con un extremo en ella, en el orden del archivo (ordenados con numpy: una hoja trae hasta
        # 250 000 trazos y un bucle de Python por extremo tarda segundos)
        orden = np.lexsort((np.arange(2 * n), celdas[:, 1], celdas[:, 0]))
        cx, cy = celdas[orden, 0], celdas[orden, 1]
        corte = (np.nonzero((np.diff(cx) != 0) | (np.diff(cy) != 0))[0] + 1).tolist()
        valores = (orden % max(n, 1)).tolist()
        inicios, fines = [0] + corte, corte + [len(valores)]
        claves = zip(cx[inicios].tolist(), cy[inicios].tolist()) if valores else ()
        self.indice = {k: valores[a:b] for k, a, b in zip(claves, inicios, fines)}

    def cerca(self, x, y, r):
        """Índices de los segmentos con un extremo a menos de r del punto (x, y)."""
        c = self.CELDA
        salida = set()
        for i in range(int(math.floor((x - r) / c)), int(math.floor((x + r) / c)) + 1):
            for j in range(int(math.floor((y - r) / c)), int(math.floor((y + r) / c)) + 1):
                salida.update(self.indice.get((i, j), ()))
        if not salida:
            return np.zeros(0, dtype=int)
        idx = np.fromiter(salida, dtype=int)
        s = self.seg[idx]
        d = np.minimum(np.hypot(s[:, 0] - x, s[:, 1] - y), np.hypot(s[:, 2] - x, s[:, 3] - y))
        return idx[d <= r]

    def sobre_linea(self, xl, xr, y, tol=0.5):
        """Índices de los segmentos con un extremo sobre la recta horizontal y (± tol) entre xl y xr."""
        c = self.CELDA
        salida = set()
        for i in range(int(math.floor(xl / c)), int(math.floor(xr / c)) + 1):
            for j in range(int(math.floor((y - tol) / c)), int(math.floor((y + tol) / c)) + 1):
                salida.update(self.indice.get((i, j), ()))
        return np.fromiter(salida, dtype=int) if salida else np.zeros(0, dtype=int)


def soldaduras_por_trazos(hoja, segmentos=None):
    """Símbolos de soldadura (AWS A2.4 / ISO 2553) leídos de los trazos y el texto de un PDF vectorial, sin el detector:
    el detector no reconoce las soldaduras dibujadas por otros CAD (Inventor 2023 en el formato ACP 2025). Se pide:
    - la línea de referencia: horizontal (vertical si el dibujo está girado en la hoja), de 5 a 60 mm;
    - en uno de sus extremos, la flecha: una línea inclinada, recta o quebrada, que termina en punta de flecha (puede
      haber más de una flecha);
    - el símbolo de la soldadura apoyado en la línea, entre sus extremos: trazos cortos que la tocan (el triángulo del
      filete, la V o las rayas de una ranura);
    - y algo propio de la soldadura: el tamaño, el largo o la abertura escritos junto a la línea, arriba o abajo
      («1/4», «(1/4)», «2-6», «0»); la cola («<») en el otro extremo, o el círculo de soldadura en todo el contorno donde
      nace la flecha.
    Una nota con flecha también tiene línea de apoyo y flecha, pero su texto sigue a la línea y nada se apoya en ella;
    una cota termina en sus propias puntas de flecha; el borde de una pieza no termina en punta de flecha. El número de
    un globo no es el tamaño de una soldadura.
    Devuelve los símbolos con su caja (línea, símbolo, textos y cola), origen «vector»."""
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    seg = _segmentos(hoja) if segmentos is None else segmentos
    if not len(seg):
        return []
    globos = [g["caja"] for g in hoja.globos if g.get("caja")]
    textos = [t for t in hoja.textos if not t.fuera and t.texto.strip()
              and not any(contiene(c, t.cx, t.cy) for c in globos)]
    circulos = [(c[0] * W, c[1] * H, c[2] * W) for c in hoja.circulos if not isinstance(c[0], str)]
    salida = []
    for eje in (0, 1):  # 0: línea de referencia horizontal; 1: vertical (se trabaja con x e y intercambiadas)
        s = seg if eje == 0 else seg[:, [1, 0, 3, 2]]
        tr = _Trazos(s)
        horizontal = (tr.largo > 0.3) & (np.abs(s[:, 3] - s[:, 1]) <= 0.03 * tr.largo + 0.05)
        # los textos corren a lo largo de la línea de referencia (girados 90° si la línea es vertical)
        cajas = [(t, (t.caja[0] * W, t.caja[1] * H, t.caja[2] * W, t.caja[3] * H) if eje == 0 else
                  (t.caja[1] * H, t.caja[0] * W, t.caja[3] * H, t.caja[2] * W)) for t in textos
                 if abs((math.sin if eje == 0 else math.cos)(math.radians(t.rotacion or 0.0))) < 0.17]
        circ = [(x, y, r) if eje == 0 else (y, x, r) for x, y, r in circulos]
        for xl, xr, y in _tramos_horizontales(s[horizontal]):
            if not 5.0 <= xr - xl <= 60.0:
                continue
            s_hallado = _soldadura_en_linea(tr, xl, xr, y, cajas, circ)
            if not s_hallado:
                continue
            caja_mm, textos_s, motivo = s_hallado
            a, b, c, d = caja_mm if eje == 0 else (caja_mm[1], caja_mm[0], caja_mm[3], caja_mm[2])
            caja = (max(0.0, a / W), max(0.0, b / H), min(1.0, c / W), min(1.0, d / H))
            if any(_interseccion(caja, o["caja"]) > 0.5 * min(_area(caja), _area(o["caja"])) for o in salida):
                continue  # la misma soldadura vista desde otra línea
            salida.append({"tipo": "soldadura", "caja": caja, "texto": " ".join(t.texto.strip() for t in textos_s),
                           "certeza": "Inferencia", "origen": "vector", "evidencia": motivo})
    return salida


def _soldadura_en_linea(tr, xl, xr, y, cajas, circulos):
    """(caja en mm, textos, motivo) si la línea horizontal y entre xl y xr es la referencia de una soldadura; None si no
    (ver soldaduras_por_trazos). Coordenadas en mm, con la línea horizontal."""
    s, largo = tr.seg, tr.largo
    simbolo = _apoyados(tr, xl, xr, y)
    if not simbolo or len(simbolo) > 8:
        return None  # sin símbolo, o una línea con muchos trazos apoyados (escala gráfica, rayado, contorno)
    if _lado_de_rectangulo(tr, xl, xr, y):
        return None
    sx = [v for k in simbolo for v in (s[k, 0], s[k, 2])]
    sy = [v for k in simbolo for v in (s[k, 1], s[k, 3])]
    # el tamaño va junto al símbolo, arriba o abajo de la línea (antes, encima o después del triángulo o la V)
    junto = [(t, c) for t, c in cajas if TEXTO_SOLDADURA.fullmatch(t.texto.strip())
             and max(xl, min(sx) - 8.0) <= (c[0] + c[2]) / 2 <= min(xr, max(sx) + 8.0)
             and c[2] - c[0] <= 0.8 * (xr - xl) + 3.0 and (-0.6 <= y - c[3] <= 2.5 or -0.6 <= c[1] - y <= 2.5)]
    if not (junto or _cola(tr, xl, y, -1.0) or _cola(tr, xr, y, 1.0) or _circulo_contorno(circulos, (xl, y))
            or _circulo_contorno(circulos, (xr, y))):
        return None  # sin tamaño, cola ni círculo en ningún extremo no es soldadura: no hace falta buscar la flecha
    for x_flecha, x_cola in ((xl, xr), (xr, xl)):
        flecha = _flecha_quebrada(tr, (x_flecha, y), circulos)
        if flecha is not None and abs(flecha[1] - y) >= 2.0:
            break  # la flecha se aparta de la línea hacia la unión que señala
    else:
        return None
    if any(_punta_de_flecha(s, largo, (x, y), (sentido, 0.0), None, tr.cerca(x, y, 5.0), abertura=25)
           for x, sentido in ((xl, -1.0), (xr, 1.0))):
        return None  # la línea termina en su propia punta de flecha: es una cota o una línea guía
    afuera = 1.0 if x_cola > x_flecha else -1.0
    contorno = _circulo_contorno(circulos, (x_flecha, y))
    cola = _cola(tr, x_cola, y, afuera)
    if not (junto or cola or contorno):
        return None
    if not junto and _trazos_alrededor(tr, xl, xr, y) > 40:
        return None  # sin el tamaño escrito, la «cola» o el círculo pueden ser aristas de un dibujo denso
    partes = [(xl, y - 0.5, xr, y + 0.5), (min(sx), min(sy), max(sx), max(sy))] + [c for _, c in junto]
    nota = []
    if cola:
        partes.append(cola)
        extremo = cola[2] if afuera > 0 else cola[0]
        nota = [(t, c) for t, c in cajas if TIPICO.search(t.norm) and c[1] - 1.0 <= y <= c[3] + 1.0
                and (0 <= (c[0] - extremo) * afuera <= 8.0 or 0 <= (extremo - c[2]) * -afuera <= 8.0)]
        partes += [c for _, c in nota]
    if contorno:
        partes.append((contorno[0] - contorno[2], contorno[1] - contorno[2], contorno[0] + contorno[2], contorno[1] + contorno[2]))
    pila, en_pila = _pila_vertical(tr, simbolo, y, [(t, c) for t, c in cajas if all(t is not x for x, _ in junto + nota)])
    if pila:  # Inventor 2025: los símbolos apilados en una línea vertical que cruza la de referencia
        partes.append(pila)
        partes += [c for _, c in en_pila]
        junto = junto + en_pila
    detalle = [f"el tamaño «{' '.join(t.texto.strip() for t, _ in junto)}» junto a la línea"] if junto else []
    detalle += ["la cola en el otro extremo"] if cola else []
    detalle += ["el círculo de soldadura en todo el contorno"] if contorno else []
    motivo = ("Línea de referencia con su flecha y el símbolo de soldadura apoyado en ella, con " + ", ".join(detalle)
              + " (trazos y texto del archivo).")
    caja = (min(p[0] for p in partes), min(p[1] for p in partes), max(p[2] for p in partes), max(p[3] for p in partes))
    return caja, [t for t, _ in sorted(junto + nota, key=lambda x: (x[1][0], x[1][1]))], motivo


# dato de una soldadura apilada: tamaño, abertura de raíz o ángulo del bisel («1/2», «1/4», «45°»)
DATO_PILA = re.compile(rf"\(?{_MEDIDA_SOLDADURA}\)?|\d{{1,3}}(?:[.,]\d+)?\s*°")


def _pila_vertical(tr, simbolo, y, cajas):
    """Símbolos apilados de una soldadura (Inventor 2025, formato «Canal de Panamá»): la raya vertical del símbolo que
    se apoya en la línea de referencia sigue de largo, alejándose de ella, y en esa línea vertical se apoyan más
    símbolos (el bisel con su ángulo y su abertura, el filete con su tamaño). Devuelve (caja de la pila en mm, textos
    de la soldadura junto a ella: tamaños, aberturas y ángulos), o (None, []) si la soldadura no tiene pila. La caja
    de la soldadura la abarca, para que esos datos no se lean como cotas (acotado._en_simbolos)."""
    s, largo = tr.seg, tr.largo
    verticales = [k for k in simbolo if abs(s[k, 2] - s[k, 0]) <= 0.05 * largo[k]]
    cadena = set()
    for k in verticales:
        x = (s[k, 0] + s[k, 2]) / 2
        e = 0 if abs(s[k, 1] - y) <= abs(s[k, 3] - y) else 2
        punta, sentido, recorrido = s[k, 3 - e], 1.0 if s[k, 3 - e] > y else -1.0, largo[k]
        while recorrido <= 40.0:  # la raya sigue en otro tramo vertical que nace donde terminó el anterior
            siguiente = None
            for j in tr.cerca(x, punta, 0.3):
                if j in cadena or j == k or abs(s[j, 2] - s[j, 0]) > 0.05 * largo[j] or not 1.0 <= largo[j] <= 15.0:
                    continue
                if abs((s[j, 0] + s[j, 2]) / 2 - x) > 0.3:
                    continue
                lejos = max(s[j, 1], s[j, 3]) if sentido > 0 else min(s[j, 1], s[j, 3])
                if (lejos - punta) * sentido >= 0.8:
                    siguiente = (j, lejos)
                    break
            if siguiente is None:
                break
            cadena.add(siguiente[0])
            punta, recorrido = siguiente[1], recorrido + largo[siguiente[0]]
    if not cadena:
        return None, []
    tramos = list(cadena) + verticales
    x0 = min(min(s[k, 0], s[k, 2]) for k in tramos)
    x1 = max(max(s[k, 0], s[k, 2]) for k in tramos)
    y0 = min(min(s[k, 1], s[k, 3]) for k in tramos)
    y1 = max(max(s[k, 1], s[k, 3]) for k in tramos)
    # los símbolos apoyados en la raya: trazos cortos con un extremo donde empieza o termina uno de sus tramos
    apoyados = []
    for k in tramos:
        for e in (0, 2):
            for j in tr.cerca(s[k, e], s[k, e + 1], 0.3):
                if j not in cadena and j not in verticales and largo[j] <= 12.0:
                    apoyados.append(j)
    for j in apoyados:
        x0, x1 = min(x0, s[j, 0], s[j, 2]), max(x1, s[j, 0], s[j, 2])
        y0, y1 = min(y0, s[j, 1], s[j, 3]), max(y1, s[j, 1], s[j, 3])
    textos = [(t, c) for t, c in cajas if DATO_PILA.fullmatch(t.texto.strip())
              and y0 - 0.5 <= (c[1] + c[3]) / 2 <= y1 + 0.5 and c[0] <= x1 + 2.0 and c[2] >= x0 - 2.0]
    return (x0, y0, x1, y1), textos


def _trazos_alrededor(tr, xl, xr, y, banda=4.0):
    """Trazos de medio milímetro o más que pasan a menos de «banda» mm de la línea de referencia, entre sus extremos,
    sin contar la línea. El símbolo de soldadura se dibuja en un lugar despejado: alrededor solo están sus propios
    trazos (el símbolo, el arranque de la flecha y la cola, una veintena a lo sumo); en una vista en 3D en líneas, un
    rayado o una rejilla son cientos. Los tramos más cortos son curvas aproximadas con rectas (el círculo de todo el
    contorno en algunos PDF) y no cuentan."""
    s = tr.seg
    sobre = (np.abs(s[:, 1] - y) <= 0.3) & (np.abs(s[:, 3] - y) <= 0.3)
    cerca = ((np.maximum(s[:, 0], s[:, 2]) >= xl) & (np.minimum(s[:, 0], s[:, 2]) <= xr) & (tr.largo >= 0.5)
             & (np.maximum(s[:, 1], s[:, 3]) >= y - banda) & (np.minimum(s[:, 1], s[:, 3]) <= y + banda))
    return int(np.count_nonzero(cerca & ~sobre))


def _lado_de_rectangulo(tr, xl, xr, y):
    """La línea es el lado de un rectángulo (escala gráfica, contorno de una pieza o de una celda): de sus dos extremos
    sale un trazo perpendicular hacia el mismo lado. La línea de referencia tiene en un extremo la flecha inclinada y en
    el otro la cola o nada."""
    s, largo = tr.seg, tr.largo
    lados = []
    for x in (xl, xr):
        sentidos = set()
        for k in tr.cerca(x, y, 0.3):
            if largo[k] < 0.5 or abs(s[k, 2] - s[k, 0]) > 0.1 * largo[k]:
                continue
            e = 0 if math.hypot(s[k, 0] - x, s[k, 1] - y) <= math.hypot(s[k, 2] - x, s[k, 3] - y) else 2
            sentidos.add(1 if s[k, 3 - e] > s[k, e + 1] else -1)
        lados.append(sentidos)
    return bool(lados[0] & lados[1])


def _apoyados(tr, xl, xr, y):
    """Trazos del símbolo de soldadura apoyados en la línea, entre sus extremos: cortos (1 a 12 mm), no horizontales,
    con un extremo sobre la línea. No cuentan las puntas de flecha que llegan a la línea (dos trazos que nacen del
    mismo punto casi en la misma dirección): son de una cota o una nota que señala esa línea."""
    s, largo = tr.seg, tr.largo
    salida = []
    for k in tr.sobre_linea(xl + 0.8, xr - 0.8, y):
        if not (1.0 <= largo[k] <= 12.0 and abs(s[k, 3] - s[k, 1]) >= 0.3 * largo[k]):
            continue
        if any(abs(s[k, i + 1] - y) <= 0.5 and xl + 0.8 < s[k, i] < xr - 0.8 for i in (0, 2)):
            salida.append(k)
    if len(salida) > 16:
        return salida  # una línea con muchos trazos apoyados no es de soldadura: no hace falta separar las flechas
    flecha = set()
    for i, a in enumerate(salida):
        for b in salida[i + 1:]:
            for ea in (0, 2):
                for eb in (0, 2):
                    if abs(s[a, ea + 1] - y) > 0.5 or math.hypot(s[a, ea] - s[b, eb], s[a, ea + 1] - s[b, eb + 1]) > 0.2:
                        continue
                    ua = (s[a, 2 - ea] - s[a, ea], s[a, 3 - ea] - s[a, ea + 1])
                    ub = (s[b, 2 - eb] - s[b, eb], s[b, 3 - eb] - s[b, eb + 1])
                    coseno = (ua[0] * ub[0] + ua[1] * ub[1]) / max(1e-9, largo[a] * largo[b])
                    if coseno >= math.cos(math.radians(40)):
                        flecha.update((a, b))
    return [k for k in salida if k not in flecha]


def _flecha_quebrada(tr, p, circulos, nivel=0, usados=(), recorrido=0.0):
    """Línea de la flecha de una soldadura desde el punto p (extremo de la línea de referencia, o el centro del círculo
    de todo el contorno): una línea que sale inclinada (de 15° a 80°: la que sale en escuadra es el contorno de una
    pieza) y termina en punta de flecha, recta o quebrada en hasta tres tramos de hasta 50 mm. Devuelve la punta (x, y)
    o None."""
    s, largo = tr.seg, tr.largo
    tol = 1.0 if nivel == 0 else 0.3
    if nivel == 0:
        contorno = _circulo_contorno(circulos, p)
        if contorno:  # la flecha nace en el centro o en el borde del círculo de todo el contorno
            p, tol = contorno[:2], contorno[2] + 0.4
    for k in tr.cerca(p[0], p[1], tol):
        if k in usados or largo[k] < 1.0 or largo[k] > 50.0:
            continue
        e = 0 if math.hypot(s[k, 0] - p[0], s[k, 1] - p[1]) <= math.hypot(s[k, 2] - p[0], s[k, 3] - p[1]) else 2
        q = (s[k, 2 - e], s[k, 3 - e])
        if nivel == 0 and not (largo[k] >= 3.0 and 0.25 * largo[k] <= abs(s[k, 3] - s[k, 1]) <= 0.985 * largo[k]):
            continue  # el primer tramo sale inclinado de la línea de referencia
        d = ((q[0] - s[k, e]) / largo[k], (q[1] - s[k, e + 1]) / largo[k])
        if largo[k] >= 2.0 and _punta_de_flecha(s, largo, q, d, k, tr.cerca(q[0], q[1], 5.0)):
            return q
        if nivel < 2 and recorrido + largo[k] <= 80.0:
            punta = _flecha_quebrada(tr, q, circulos, nivel + 1, tuple(usados) + (k,), recorrido + largo[k])
            if punta is not None:
                return punta
    return None


def _circulo_contorno(circulos, p):
    """Círculo de soldadura en todo el contorno en el extremo p de la línea de referencia (la línea nace en su centro o
    en su borde): (cx, cy, r) o None."""
    return next(((cx, cy, r) for cx, cy, r in circulos if 0.5 <= r <= 3.0 and math.hypot(cx - p[0], cy - p[1]) <= r + 0.6),
                None)


def _cola(tr, x, y, afuera):
    """Cola del símbolo de soldadura en el extremo (x, y): dos trazos cortos que salen de él hacia afuera, uno hacia
    arriba y otro hacia abajo, de 20° a 70° de la línea. Devuelve su caja o None."""
    s, largo = tr.seg, tr.largo
    arriba = abajo = None
    for k in tr.cerca(x, y, 0.4):
        if not 1.0 <= largo[k] <= 8.0:
            continue
        e = 0 if math.hypot(s[k, 0] - x, s[k, 1] - y) <= math.hypot(s[k, 2] - x, s[k, 3] - y) else 2
        dx, dy = s[k, 2 - e] - s[k, e], s[k, 3 - e] - s[k, e + 1]
        angulo = math.degrees(math.atan2(abs(dy), abs(dx)))
        if dx * afuera <= 0 or not 20 <= angulo <= 70:
            continue
        if dy < 0:
            arriba = (s[k, 2 - e], s[k, 3 - e])
        else:
            abajo = (s[k, 2 - e], s[k, 3 - e])
    if arriba is None or abajo is None:
        return None
    xs, ys = (x, arriba[0], abajo[0]), (y, arriba[1], abajo[1])
    return min(xs), min(ys), max(xs), max(ys)


def globos_detectados(hoja, simbolos=None):
    """Globos del detector con su número leído (OCR o texto del PDF) y, en el globo partido, la referencia de abajo:
    [{numero, caja, origen, referencia}]. simbolos: la lista donde buscarlos (por omisión, hoja.simbolos)."""
    salida = []
    for s in hoja.simbolos if simbolos is None else simbolos:
        if s["tipo"] == "globo" and s.get("origen") == "detector":
            numero, referencia = lectura_globos.numero_y_referencia(hoja, s["caja"])
            if numero is not None:
                salida.append({"numero": numero.texto.strip(), "caja": s["caja"], "origen": "detector", "referencia": referencia})
    return salida


def de_tipo(hoja, tipo):
    """Objetos de un tipo: los de Inventor si existen; si no, los leídos de los trazos del PDF y los del detector."""
    objetos = [a for a in hoja.anotaciones if a.get("tipo") == tipo and not a.get("fuera")]
    return objetos or sorted((s for s in hoja.simbolos if s["tipo"] == tipo and s.get("origen") in ("vector", "detector")),
                             key=lambda s: s.get("origen") == "detector")  # primero lo leído del archivo


def datos_ansi(hoja):
    """Símbolos de dato con la forma de ANSI Y14.5-1982 («-A-» en un recuadro), leídos del texto del archivo: el
    detector no siempre los ubica y el texto los identifica sin duda."""
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    return [{"tipo": "simbolo_dato", "caja": expandir(t.caja, 1.0 / W, 1.0 / H), "texto": t.texto.strip(), "certeza": "Observable",
             "origen": "vector", "evidencia": f"Símbolo de dato «{t.texto.strip()}» (forma ANSI) en el texto del archivo."}
            for t in hoja.textos if not t.fuera and DATO_ANSI.fullmatch(t.texto.strip())]


def _zona_cajetin(hoja):
    """Zona del cajetín (el rótulo y los campos leídos) con un margen: allí va el símbolo de proyección. None si no se
    ubicó el cajetín."""
    zona = union([hoja.rotulo] + [d.get("caja") for d in (hoja.datos_rotulo or {}).values() if d.get("valor")])
    return expandir(zona, 0.03) if zona else None


def _centro_en(zona, caja):
    return contiene(zona, (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2)


def _proyeccion_confirmada(hoja, p_det):
    """En una hoja cuyas líneas son las del archivo (PDF vectorial, o con el texto en trazos leído por OCR), el símbolo
    de proyección del detector (cuando la lectura de trazos no encontró el cono) se acepta solo si en su lugar hay dos
    círculos concéntricos del archivo, y además está en el cajetín, donde va el símbolo, o el detector lo da con
    confianza muy alta. Sin los círculos es otra figura (la escala gráfica, un título de vista, un número grande);
    fuera del cajetín, dos círculos concéntricos suelen ser una pieza (bujes, cabezas de tornillo)."""
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or hoja.ancho_mm or 1000.0
    caja = expandir(p_det["caja"], 1.0 / W, 1.0 / H)
    circ = [(c[0] * W, c[1] * H, c[2] * W) for c in hoja.circulos if not isinstance(c[0], str) and contiene(caja, c[0], c[1])]
    concentricos = any(1.4 <= max(r1, r2) / max(min(r1, r2), 1e-6) <= 3.5 and math.hypot(x1 - x2, y1 - y2) <= 0.15 * min(r1, r2)
                       for i, (x1, y1, r1) in enumerate(circ) for x2, y2, r2 in circ[i + 1:])
    if not concentricos:
        return False
    if p_det["confianza"] >= CONFIANZA_ALTA:
        return True
    zona = _zona_cajetin(hoja)
    return bool(zona and _centro_en(zona, p_det["caja"]))


def detectar(hoja, config=None):
    """Símbolo de proyección, objetos de Inventor y, en hojas sin objetos de Inventor, el detector entrenado, las
    soldaduras de los trazos y las llamadas de corte («linea_corte»). Si la hoja ya trae globos leídos de los círculos
    del archivo, les suma los del detector con su número (hoja.globos)."""
    config = config or {}
    salida = []
    vectorial = hoja.texto_vectorial and not hoja.anotaciones
    proy = proyeccion_por_texto(hoja) or proyeccion_por_vectores(hoja)
    detectados = None if hoja.anotaciones else por_detector(hoja, config)
    if detectados:
        proyecciones = [s for s in detectados if s["tipo"] == "proyeccion"]
        zona = _zona_cajetin(hoja)
        if len(proyecciones) >= 3:
            # el símbolo de proyección va una sola vez en la hoja, en el cajetín: visto en muchos lugares, el detector
            # confunde otra figura repetida (globos partidos o círculos de vista de un dibujo girado en la hoja)
            proyecciones = [s for s in proyecciones if zona and _centro_en(zona, s["caja"])]
        elif zona and not vectorial:
            # escaneo: lejos del cajetín solo se acepta con confianza alta; una detección débil allí es otra figura
            # (círculos de una pieza o un globo junto a un cono del dibujo)
            proyecciones = [s for s in proyecciones if _centro_en(zona, s["caja"]) or s["confianza"] >= CONFIANZA_ALTA]
        p_det = max(proyecciones, key=lambda s: s["confianza"], default=None)
        if p_det and (vectorial or trazos_del_archivo(hoja)) and proy is None and not _proyeccion_confirmada(hoja, p_det):
            p_det = None
        if p_det and (proy is None or not proy.get("angulo")):
            proy = p_det
        salida += [s for s in detectados if s["tipo"] != "proyeccion"]
    if proy is None and not hoja.texto_vectorial and detectados is None:
        proy = proyeccion_por_imagen(hoja)
    if proy:
        salida.insert(0, proy)
    if vectorial:
        # símbolos de dato «-A-» del texto del archivo; la misma detección del detector no se repite
        ansi = datos_ansi(hoja)
        salida = [s for s in salida if not (s["tipo"] == "simbolo_dato" and s.get("origen") == "detector" and any(
            contiene(s["caja"], (a["caja"][0] + a["caja"][2]) / 2, (a["caja"][1] + a["caja"][3]) / 2) for a in ansi))] + ansi
        # soldaduras leídas de los trazos y el texto del archivo; la misma soldadura del detector no se repite
        por_trazos = soldaduras_por_trazos(hoja)
        salida = [s for s in salida if not (s["tipo"] == "soldadura" and s.get("origen") == "detector" and any(
            _interseccion(s["caja"], v["caja"]) > 0.3 * min(_area(s["caja"]), _area(v["caja"])) for v in por_trazos))]
        salida += por_trazos
        # el número de una vista junto a su título: no es globo ni cota
        for v in lectura_globos.identificadores_vista(hoja):
            salida.append({"tipo": "identificador_vista", "caja": v["caja"], "texto": v["numero"], "titulo": v["titulo"],
                           "certeza": "Observable", "origen": "vector",
                           "evidencia": f"Círculo con el número de la vista «{v['titulo']}»."})
    if not hoja.anotaciones and hoja.circulos:
        # círculo partido del archivo atravesado por una línea de corte: la llamada de una sección o un detalle, no un
        # globo; sus textos (la letra, que el OCR puede leer como cifra, y el plano) no son cotas
        cortes = [s["caja"] for s in salida if s["tipo"] == "linea_corte"]
        for c in lectura_globos.llamadas_de_corte(hoja):
            cx, cy = (c["caja"][0] + c["caja"][2]) / 2, (c["caja"][1] + c["caja"][3]) / 2
            if not any(contiene(o, cx, cy) for o in cortes):
                salida.append({"tipo": "linea_corte", "caja": c["caja"], "texto": f"{c['numero']} / {c['referencia']}",
                               "certeza": "Inferencia", "origen": "vector",
                               "evidencia": "Círculo partido atravesado por una línea de corte: llamada de una sección o "
                                            "un detalle, no un globo."})
    for a in hoja.anotaciones:
        if a.get("tipo") in TIPOS_OBJETO and not a.get("fuera"):
            salida.append({"tipo": a["tipo"], "caja": a["caja"], "texto": " ".join(a.get("textos", [])),
                           "certeza": "Observable", "origen": a.get("origen", "idw")})
    if hoja.globos and not hoja.anotaciones:
        # la hoja ya tiene los globos leídos de los círculos del archivo: los del detector con su número que no están
        # entre ellos (otra forma de globo, o un círculo que el archivo no trae entero) se suman, para que las reglas
        # no los cuenten como globos sin número
        hoja.globos = hoja.globos + [g for g in globos_detectados(hoja, salida) if not any(
            contiene(o["caja"], (g["caja"][0] + g["caja"][2]) / 2, (g["caja"][1] + g["caja"][3]) / 2) for o in hoja.globos)]
    return salida


def resumen(hoja):
    conteo = {}
    for s in hoja.simbolos:
        conteo[s["tipo"]] = conteo.get(s["tipo"], 0) + 1
    return conteo


COLOR_TIPO = {"proyeccion": (0, 140, 0), "globo": (0, 90, 200), "marco_gdt": (170, 0, 170), "simbolo_dato": (200, 120, 0),
              "soldadura": (210, 0, 0), "linea_corte": (0, 120, 120), "nota_agujero": (90, 90, 90),
              "identificador_vista": (90, 90, 160)}  # RGB


def dibujar(hojas, carpeta):
    """Capa «Símbolos reconocidos»: copia de cada hoja donde actuó el detector o donde se leyeron soldaduras de los
    trazos del PDF, con los símbolos que la aplicación usa (tipo y confianza). En los .idw los símbolos vienen del
    archivo y no se dibujan."""
    from PIL import Image, ImageDraw, ImageFont
    from . import imagenes
    from .fuentes import archivo_fuente
    for hoja in hojas:
        if not any(s.get("origen") == "detector" or (s.get("origen") == "vector" and s["tipo"] == "soldadura")
                   for s in hoja.simbolos):
            continue
        carpeta.mkdir(exist_ok=True)
        try:
            img = Image.fromarray(imagenes.leer(hoja.imagen)).convert("RGB")
        except (OSError, ValueError):
            continue
        ancho, alto = img.size
        grosor = max(2, round(ancho / 2500))
        try:
            letra = ImageFont.truetype(str(archivo_fuente("arial", True)), max(12, round(ancho / 220)))
        except OSError:
            letra = ImageFont.load_default()
        dibujo = ImageDraw.Draw(img)
        for s in hoja.simbolos:
            x0, y0, x1, y1 = s["caja"]
            a, b, c, d = int(x0 * ancho), int(y0 * alto), int(x1 * ancho), int(y1 * alto)
            color = COLOR_TIPO.get(s["tipo"], (0, 0, 0))
            dibujo.rectangle((a - 3, b - 3, c + 3, d + 3), outline=color, width=grosor)
            nombre = ("Proyección " + s.get("angulo", "")).strip() if s["tipo"] == "proyeccion" else TIPOS_OBJETO.get(s["tipo"], s["tipo"])
            if s.get("confianza") is not None:
                nombre += f" {s['confianza']:.2f}"
            dibujo.text((a, max(0, b - 4)), nombre, fill=color, font=letra, anchor="lb")
        img.save(carpeta / f"hoja_{hoja.numero:03d}.png", optimize=False)
