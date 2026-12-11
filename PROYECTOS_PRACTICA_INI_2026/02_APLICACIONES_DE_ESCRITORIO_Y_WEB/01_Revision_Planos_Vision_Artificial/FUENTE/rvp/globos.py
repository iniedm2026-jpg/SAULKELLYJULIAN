"""Globos de identificación de partes: objetos de Inventor, círculos del PDF con un número dentro o círculos que ubica el
detector de símbolos en un escaneo (simbolos.py), con el texto del OCR.

En un PDF vectorial el globo es un círculo del archivo con el número del ítem. El globo partido (línea por el centro)
lleva el ítem arriba y abajo el plano donde se detalla la parte («1 / M-3831»): ese texto se guarda en «referencia».
No es globo el círculo con el número de una vista junto a su título («2 ROD END ASSEMBLY» con la escala debajo):
identifica la vista, no una parte (identificadores_vista). Tampoco el círculo partido que atraviesa una línea de
corte: es la llamada de una sección o un detalle («B / M-3810»). Las mismas reglas valen para los círculos del
detector (numero_y_referencia, titulo_de_vista). Cuando el número no cabe en un círculo («24G»), Inventor dibuja el
globo en óvalo (ovalos_con_numero).
«Arriba», «abajo» y «a la derecha» se miden en el sentido de lectura del número (su rotación): en un dibujo girado
dentro de la hoja (hojas verticales con el dibujo a 90°) el ítem queda al costado de la referencia y el título de la
vista corre en vertical.
"""
from __future__ import annotations

import math
import re
from collections import Counter

import numpy as np

# número de ítem; el ítem 0 no existe (un «0» dentro de un círculo es un agujero o una cabeza de tornillo leída por el OCR)
NUMERO_GLOBO = re.compile(r"(?!0+[A-Z]?$)\d{1,3}[A-Z]?")
ESCALA_TITULO = re.compile(r"\b(SCALE|ESCALA|ESC)\b|\bN\.?T\.?S\b|\bSIN\s+ESCALA\b")


class _Marco:
    """Coordenadas en mm en el sentido de lectura de un texto girado: «a» a lo largo del renglón y «b» hacia abajo de
    las letras (con rotación 0 son x e y de la hoja)."""

    def __init__(self, hoja, rotacion=0.0):
        self.W = hoja.ancho_mm or 1000.0
        self.H = hoja.alto_mm or hoja.ancho_mm or 1000.0
        g = math.radians(rotacion or 0.0)  # rotación antihoraria; la hoja tiene y hacia abajo
        self.renglon = (math.cos(g), -math.sin(g))
        self.arriba = (-math.sin(g), -math.cos(g))
        self.rotacion = rotacion or 0.0

    def punto(self, x, y):
        X, Y = x * self.W, y * self.H
        return X * self.renglon[0] + Y * self.renglon[1], -(X * self.arriba[0] + Y * self.arriba[1])

    def caja(self, c):
        esquinas = [self.punto(x, y) for x in (c[0], c[2]) for y in (c[1], c[3])]
        a, b = [e[0] for e in esquinas], [e[1] for e in esquinas]
        return min(a), min(b), max(a), max(b)

    def mismo_giro(self, t):
        return abs(((t.rotacion - self.rotacion + 180) % 360) - 180) < 3


def _largo_renglon(hoja, t):
    """Largo del texto a lo largo de su renglón, en mm."""
    a0, _, a1, _ = _Marco(hoja, t.rotacion).caja(t.caja)
    return a1 - a0


def _giro_comun(textos):
    """Rotación de lectura de un grupo de textos (la más frecuente, redondeada a grados)."""
    giros = Counter(round(t.rotacion or 0.0) % 360 for t in textos)
    return giros.most_common(1)[0][0] if giros else 0.0


def globos(hoja):
    """Globos de identificación: [{numero, caja, origen, referencia}]. Un globo apilado de Inventor (un objeto con
    varios ítems, cada uno en su círculo: «1R 1Q 1F 1B») cuenta como un globo por ítem, como en el PDF del mismo plano."""
    salida = []
    for a in hoja.anotaciones:
        if a.get("tipo") == "globo":
            textos = [x.strip() for x in a.get("textos", []) if x.strip()]
            numeros = [x for x in textos if NUMERO_GLOBO.fullmatch(x)]
            if numeros and not a.get("fuera"):
                for numero in dict.fromkeys(numeros):  # sin repetir el mismo ítem del objeto
                    salida.append({"numero": numero, "caja": a["caja"], "origen": "idw", "referencia": ""})
    if salida or hoja.anotaciones:
        return salida
    return [{k: c[k] for k in ("numero", "caja", "origen", "referencia")} for c in circulos_con_numero(hoja)
            if not c["vista"] and not c.get("corte")]


def identificadores_vista(hoja):
    """Círculos del PDF con el número de una vista junto a su título: [{numero, caja, titulo}]."""
    if hoja.anotaciones:
        return []
    return [{"numero": c["numero"], "caja": c["caja"], "titulo": c["titulo"]} for c in circulos_con_numero(hoja) if c["vista"]]


def llamadas_de_corte(hoja):
    """Círculos partidos del PDF que atraviesa una línea de corte (llamadas de sección o detalle, «B / M-3810»):
    [{numero, caja, referencia}]. «numero» es lo leído arriba (la letra, que el OCR puede leer como cifra)."""
    if hoja.anotaciones:
        return []
    return [{"numero": c["numero"], "caja": c["caja"], "referencia": c["referencia"]} for c in circulos_con_numero(hoja)
            if c.get("corte")]


def circulos_con_numero(hoja):
    """Círculos del archivo con un número dentro (globo simple o partido), y si identifican una vista. Después, los
    globos en óvalo (ovalos_con_numero) de los números que no quedaron en un círculo."""
    salida, usados = [], set()
    W = hoja.ancho_mm or 1000.0
    proporcion = (hoja.ancho_mm or 1.0) / (hoja.alto_mm or hoja.ancho_mm or 1.0)
    textos = [t for t in hoja.textos if not t.fuera]
    con_numero = [t for t in textos if NUMERO_GLOBO.fullmatch(t.texto.strip())]
    lineas = _Lineas(hoja)
    circulos = [(i, c) for i, c in enumerate(hoja.circulos) if not isinstance(c[0], str)]
    for i, c in sorted(circulos, key=lambda x: x[1][2]):  # de menor a mayor: el número queda en su círculo más ajustado
        cx, cy, r = c[0], c[1], c[2]
        if not 0.002 < r < 0.03:
            continue
        rx, ry = r, r * proporcion  # el radio viene en fracción del ancho; en y se escala por la proporción de la hoja
        R = r * W  # radio en mm

        def adentro(t):
            return ((t.cx - cx) / rx) ** 2 + ((t.cy - cy) / ry) ** 2 <= 1.0 and _largo_renglon(hoja, t) <= 2.2 * R

        def altura(t, marco):
            """Cuánto sube el centro del texto sobre el del círculo, en el sentido de lectura (mm)."""
            return marco.punto(cx, cy)[1] - marco.punto(t.cx, t.cy)[1]
        numeros = [t for t in con_numero if adentro(t)]
        if not numeros:
            continue
        arriba = [t for t in numeros if altura(t, _Marco(hoja, t.rotacion)) > 0.1 * R]
        if len(numeros) == 1:
            numero = numeros[0]
        elif len(arriba) == 1:  # globo partido con un número también abajo
            numero = arriba[0]
        else:
            continue  # dos números lado a lado: no se sabe cuál es el ítem
        if id(numero) in usados:
            continue  # el mismo globo dibujado con dos círculos (o repetido): se cuenta una vez, con el círculo menor
        usados.add(id(numero))
        marco = _Marco(hoja, numero.rotacion)
        referencia = ""
        if altura(numero, marco) > 0.1 * R:  # globo partido: abajo, el plano donde se detalla la parte
            abajo = [t for t in textos if t is not numero and altura(t, marco) < -0.1 * R and adentro(t)]
            referencia = " ".join(t.texto.strip() for t in sorted(abajo, key=lambda t: marco.punto(t.cx, t.cy)[::-1]))
        titulo = _titulo_de_vista(hoja, textos, cx, cy, rx, ry, numero, lineas)
        corte = bool(referencia) and atraviesa(lineas.en_mm(), cx * W, cy * marco.H, R)
        salida.append((i, {"numero": numero.texto.strip(), "caja": (cx - rx, cy - ry, cx + rx, cy + ry), "origen": "vector",
                           "referencia": referencia, "vista": titulo is not None, "titulo": titulo.texto if titulo else "",
                           "corte": corte}))
    # el óvalo se reconoce en las rectas del archivo (PDF vectorial o con el texto en trazos); las que la relectura saca
    # de un escaneo son aproximadas y su número es del OCR: ahí los globos los ubica el detector
    del_archivo = hoja.texto_vectorial or (hoja.lectura or {}).get("fuente_ocr") == "trazos"
    ovalos = ovalos_con_numero(hoja, textos, [t for t in con_numero if id(t) not in usados], lineas) if del_archivo else []
    return [g for _, g in sorted(salida, key=lambda x: x[0])] + ovalos  # en el orden del archivo


def ovalos_con_numero(hoja, textos, con_numero, lineas=None):
    """Globos en óvalo: cuando el número no cabe en el círculo («24G»), Inventor alarga el globo en dos medios círculos
    unidos por dos rectas cortas paralelas al renglón. Los medios círculos vienen como curvas sueltas que no forman un
    círculo del archivo; quedan las dos rectas, que se reconocen así: son iguales, una arriba y otra abajo del número a
    la misma distancia (el radio de los extremos), centradas en él y más cortas que el número (los extremos redondos
    lo abrazan). La base de las puntas de flecha de una cota corta también deja dos rectas así junto a su número, pero
    cada una toca por sus dos extremos los lados del triángulo; la recta del óvalo tiene a lo sumo la línea guía en un
    extremo. Los medios círculos se confirman en la imagen de la hoja: un trazo más oscuro que su entorno a lo largo de
    cada extremo. [{numero, caja, origen, referencia, vista, titulo}]"""
    lineas = lineas or _Lineas(hoja)
    seg = lineas.en_mm()
    if not con_numero or not len(seg):
        return []
    largo = np.hypot(seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1])
    cortas = seg[(largo >= 0.05) & (largo <= 20.0)]
    if not len(cortas):
        return []
    # una hoja puede traer cientos de miles de trazos y cientos de números: cada número mira solo las rectas de su
    # entorno (por el punto medio, ordenadas por x) y cada recta, los trazos que llegan a sus extremos (_Extremos)
    medio_x, medio_y = (cortas[:, 0] + cortas[:, 2]) / 2, (cortas[:, 1] + cortas[:, 3]) / 2
    orden = np.argsort(medio_x, kind="stable")
    medio_x_orden = medio_x[orden]
    extremos = _Extremos(seg)
    imagen = {}
    salida, tomadas = [], set()
    for t in con_numero:
        marco = _Marco(hoja, t.rotacion)
        a0, b0, a1, b1 = marco.caja(t.caja)
        ca, cb, ancho, alto = (a0 + a1) / 2, (b0 + b1) / 2, a1 - a0, b1 - b0
        if alto <= 0:
            continue
        # el medio de una recta candidata está a lo sumo a 0,3 + 0,08 del ancho del centro del número a lo largo del
        # renglón y a 2 alturas a través: dentro de ese radio (el marco del renglón es un giro y conserva distancias)
        X, Y, radio = t.cx * marco.W, t.cy * marco.H, math.hypot(0.3 + 0.08 * ancho, 2.0 * alto) + 0.01
        i0 = int(np.searchsorted(medio_x_orden, X - radio, side="left"))
        i1 = int(np.searchsorted(medio_x_orden, X + radio, side="right"))
        cerca = np.sort(orden[i0:i1])  # en el orden del archivo: el par que se toma es el primero que aparece en él
        cerca = cerca[np.abs(medio_y[cerca] - Y) <= radio]
        if not len(cerca):
            continue
        A0, B0 = _a_marco(marco, cortas[cerca, 0], cortas[cerca, 1])
        A1, B1 = _a_marco(marco, cortas[cerca, 2], cortas[cerca, 3])
        L = np.hypot(A1 - A0, B1 - B0)
        d = (B0 + B1) / 2 - cb
        candidatas = np.nonzero((np.abs(B1 - B0) <= 0.05 + 0.03 * L) & (L <= ancho + 0.3)
                                & (np.abs((A0 + A1) / 2 - ca) <= 0.3 + 0.08 * ancho)
                                & (np.abs(d) >= 0.4 * alto) & (np.abs(d) <= 2.0 * alto))[0]
        arriba = [k for k in candidatas if d[k] < 0]
        abajo = [k for k in candidatas if d[k] > 0]
        for ku in arriba:
            par = None
            for kd in abajo:
                iu, fu = sorted((A0[ku], A1[ku]))
                idn, fd = sorted((A0[kd], A1[kd]))
                if abs(iu - idn) > 0.15 or abs(fu - fd) > 0.15:
                    continue
                R = (d[kd] - d[ku]) / 2
                centro = cb + (d[kd] + d[ku]) / 2
                if not 1.0 <= R <= 15.0 or abs(centro - cb) > 0.3 * R or alto > 2 * R + 0.2:
                    continue
                ini, fin = (iu + idn) / 2, (fu + fd) / 2
                if a0 < ini - R - 0.3 or a1 > fin + R + 0.3:
                    continue  # el número no cabe entre los extremos redondos
                if _cerrada(extremos, cortas[cerca[ku]]) or _cerrada(extremos, cortas[cerca[kd]]):
                    continue  # base de una punta de flecha o lado de un polígono
                par = (ini, fin, centro, R)
                break
            if par is None:
                continue
            ini, fin, centro, R = par
            clave = (round(ini, 1), round(centro, 1), round(t.rotacion or 0))
            if clave in tomadas or not _extremos_en_imagen(hoja, marco, ini, fin, centro, R, imagen):
                continue
            tomadas.add(clave)
            esquinas = [_de_marco(marco, a, b) for a in (ini - R, fin + R) for b in (centro - R, centro + R)]
            xs, ys = [e[0] / marco.W for e in esquinas], [e[1] / marco.H for e in esquinas]
            caja = (min(xs), min(ys), max(xs), max(ys))
            cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
            titulo = _titulo_de_vista(hoja, textos, cx, cy, (caja[2] - caja[0]) / 2, R / marco.H, t, lineas,
                                      semilargo=(fin - ini) / 2 + R)
            salida.append({"numero": t.texto.strip(), "caja": caja, "origen": "vector", "referencia": "",
                           "vista": titulo is not None, "titulo": titulo.texto if titulo else ""})
            break
    return salida


def atraviesa(seg, cx, cy, R):
    """Una línea atraviesa el círculo (centro y radio en mm; seg: segmentos [N, 4] en mm): hay trazos que salen de él
    hacia afuera por los dos extremos de un mismo diámetro, alineados con ese diámetro. Es la línea de corte que pasa
    por la llamada de una sección o un detalle (círculo partido con la letra arriba y el plano abajo, «B / M-3810»),
    no un globo: la línea guía de un globo sale de un solo punto del círculo."""
    if seg is None or not len(seg) or R <= 0:
        return False
    d0 = np.hypot(seg[:, 0] - cx, seg[:, 1] - cy)
    d1 = np.hypot(seg[:, 2] - cx, seg[:, 3] - cy)
    angulos = []
    for cerca, lejos, (xa, ya, xb, yb) in ((d0, d1, (0, 1, 2, 3)), (d1, d0, (2, 3, 0, 1))):
        k = np.nonzero((np.abs(cerca - R) <= 0.15 * R) & (lejos >= cerca + 0.3 * R))[0]
        if not len(k):
            continue
        ux, uy = seg[k, xa] - cx, seg[k, ya] - cy  # del centro al punto de contacto
        vx, vy = seg[k, xb] - seg[k, xa], seg[k, yb] - seg[k, ya]  # del contacto hacia afuera
        radial = (ux * vx + uy * vy) / np.maximum(np.hypot(ux, uy) * np.hypot(vx, vy), 1e-9) >= 0.98
        angulos += list(np.degrees(np.arctan2(uy[radial], ux[radial])))
    return any(abs(((a - b) % 360) - 180) <= 6 for i, a in enumerate(angulos) for b in angulos[i + 1:])


def _a_marco(marco, X, Y):
    """Puntos en mm de la hoja (arreglos) a coordenadas del renglón: a lo largo del renglón y hacia abajo de las letras."""
    return X * marco.renglon[0] + Y * marco.renglon[1], -(X * marco.arriba[0] + Y * marco.arriba[1])


def _de_marco(marco, a, b):
    """Coordenadas del renglón (a, b) a mm de la hoja: inversa de _a_marco (renglón y arriba son ortonormales)."""
    return (a * marco.renglon[0] - b * marco.arriba[0], a * marco.renglon[1] - b * marco.arriba[1])


class _Extremos:
    """Extremos de los segmentos (mm) ordenados por x, para hallar sin recorrer toda la hoja los que llegan a un punto."""

    def __init__(self, seg):
        self.seg = seg
        x = np.concatenate([seg[:, 0], seg[:, 2]])
        self.orden = np.argsort(x, kind="stable")
        self.x = x[self.orden]
        self.y = np.concatenate([seg[:, 1], seg[:, 3]])[self.orden]

    def cerca(self, x, y, r):
        """Índices de los segmentos con un extremo a menos de r del punto (x, y)."""
        i0 = int(np.searchsorted(self.x, x - r, side="left"))
        i1 = int(np.searchsorted(self.x, x + r, side="right"))
        junto = np.hypot(self.x[i0:i1] - x, self.y[i0:i1] - y) <= r
        return np.unique(self.orden[i0:i1][junto] % len(self.seg))


def _cerrada(extremos, s, tol=0.1):
    """La recta s tiene otra recta (no alineada con ella) pegada en cada uno de sus extremos: base de una punta de
    flecha, lado de un rectángulo o de un polígono. extremos: los segmentos de la hoja (_Extremos)."""
    largo = max(1e-9, math.hypot(s[2] - s[0], s[3] - s[1]))
    u = ((s[2] - s[0]) / largo, (s[3] - s[1]) / largo)
    for x, y in ((s[0], s[1]), (s[2], s[3])):
        otros = extremos.seg[extremos.cerca(x, y, tol)]
        lg = np.maximum(1e-9, np.hypot(otros[:, 2] - otros[:, 0], otros[:, 3] - otros[:, 1]))
        alineada = np.abs((otros[:, 2] - otros[:, 0]) * u[1] - (otros[:, 3] - otros[:, 1]) * u[0]) / lg <= 0.05
        if not np.any(~alineada & (lg >= 0.05)):
            return False
    return True


def _extremos_en_imagen(hoja, marco, ini, fin, centro, R, imagen):
    """Los dos medios círculos del óvalo se ven en la imagen de la hoja: en la mayoría de los puntos de cada uno hay un
    trazo más oscuro que el papel justo adentro y afuera (el contraste con el entorno sirve también sobre una vista
    sombreada o bajo una marca de agua, donde el papel no es blanco). Sin imagen no se confirma."""
    if "gris" not in imagen:
        try:
            from . import imagenes
            imagen["gris"] = imagenes.leer(hoja.imagen)
        except (OSError, ValueError, TypeError):
            imagen["gris"] = None
    gris = imagen["gris"]
    if gris is None:
        return False
    px_mm = gris.shape[1] / marco.W
    alto_px, ancho_px = gris.shape[:2]
    angulos = np.radians(np.arange(-75, 76, 15))  # sin las puntas donde el arco se junta con las rectas
    vecinos = [(di, dj) for di in (-1, 0, 1) for dj in (-1, 0, 1)]

    def valores(a, b, minimo):
        """Mínimo (el trazo) o mediana (el papel) de los 3 × 3 píxeles en cada punto, y si el punto cae en la imagen."""
        x, y = _de_marco(marco, a, b)
        j, i = np.round(x * px_mm).astype(int), np.round(y * px_mm).astype(int)
        dentro_img = (i >= 1) & (i < alto_px - 1) & (j >= 1) & (j < ancho_px - 1)
        i, j = np.where(dentro_img, i, 1), np.where(dentro_img, j, 1)
        v = np.stack([gris[i + di, j + dj] for di, dj in vecinos]).astype(int)
        return (v.min(axis=0) if minimo else np.median(v, axis=0).astype(int)), dentro_img
    for ac, lado in ((ini, -1), (fin, 1)):
        ux, uy = lado * np.cos(angulos), np.sin(angulos)
        trazo, ok_t = valores(ac + R * ux, centro + R * uy, True)
        dentro, ok_d = valores(ac + 0.6 * R * ux, centro + 0.6 * R * uy, False)
        fuera, ok_f = valores(ac + 1.4 * R * ux, centro + 1.4 * R * uy, False)
        validos = ok_t & ok_d & ok_f
        total = int(np.count_nonzero(validos))
        bien = int(np.count_nonzero(validos & (np.maximum(dentro, fuera) - trazo >= 12)))  # adentro puede caer en el número
        if not total or bien < 0.6 * total:
            return False
    return True


def numero_y_referencia(hoja, caja):
    """Número del ítem y referencia de un círculo que ubicó el detector (caja normalizada), con los textos de su
    interior: (texto del número, referencia) o (None, ""). En el globo partido el número va arriba del centro y la
    referencia abajo (en el sentido de lectura del número); con el número en el centro no hay referencia (una letra
    vecina que cae en la caja no lo es). La relectura de un escaneo devuelve el número con la caja de todo el globo:
    entonces no se sabe dónde está y la referencia es lo que queda abajo del centro."""
    x0, y0, x1, y1 = caja
    textos = [t for t in hoja.textos if not t.fuera and x0 <= t.cx <= x1 and y0 <= t.cy <= y1]
    numeros = [t for t in textos if NUMERO_GLOBO.fullmatch(t.texto.strip())]
    if not numeros:
        return None, ""
    marco = _Marco(hoja, _giro_comun(numeros))
    _, b0, _, b1 = marco.caja(caja)
    centro, alto = (b0 + b1) / 2, b1 - b0

    def bajada(t):
        return marco.punto(t.cx, t.cy)[1]
    if len({t.texto.strip() for t in numeros}) > 1:
        numeros = [t for t in numeros if bajada(t) < centro - 0.1 * alto]  # globo partido con otro número abajo
    if len({t.texto.strip() for t in numeros}) != 1:
        return None, ""
    numero = min(numeros, key=bajada)  # el mismo número leído dos veces (OCR de la hoja y relectura)
    _, nb0, _, nb1 = marco.caja(numero.caja)
    if bajada(numero) >= centro - 0.1 * alto and nb1 - nb0 < 0.8 * alto:
        return numero, ""
    abajo = sorted((t for t in textos if t not in numeros and bajada(t) > centro + 0.1 * alto),
                   key=lambda t: marco.punto(t.cx, t.cy)[::-1])
    return numero, " ".join(t.texto.strip() for t in abajo)


def titulo_de_vista(hoja, caja, numero=None):
    """Título de vista junto a un círculo (caja normalizada) que ubicó el detector: el texto o None."""
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    return _titulo_de_vista(hoja, [t for t in hoja.textos if not t.fuera], cx, cy, (caja[2] - caja[0]) / 2,
                            (caja[3] - caja[1]) / 2, numero)


def _titulo_de_vista(hoja, textos, cx, cy, rx, ry, numero, lineas=None, semilargo=None):
    """Título de vista que empieza junto al círculo, a su derecha (a menos de un radio): tan alto como el número (o más)
    y con la escala debajo, subrayado o reconocido como vista. Un globo puede tener al lado un «REF» o una nota corta,
    pero en letra menor que su número, o quedar cerca del rótulo de una vista, pero no pegado a él. La altura del número
    se toma hasta 0,45 del diámetro (lo que cabe en el círculo): en un escaneo la relectura la estima con la caja de
    todo el globo. Todo se mide en el sentido de lectura del número (el título corre como él). semilargo: mitad del
    largo del globo a lo largo del renglón cuando es un óvalo (por omisión, el radio)."""
    marco = _Marco(hoja, numero.rotacion if numero is not None else 0.0)
    ca, cb = marco.punto(cx, cy)
    R = ry * marco.H  # radio en mm
    diametro = 2 * R
    referencia = min(numero.altura_mm or 0, 0.45 * diametro) if numero is not None else 0.35 * diametro
    for t in textos:
        if t is numero or not marco.mismo_giro(t):
            continue
        a0, b0, a1, b1 = marco.caja(t.caja)
        hueco = a0 - (ca + (semilargo or R))
        if not (-0.3 * R <= hueco <= 1.2 * R and cb - 1.4 * R <= (b0 + b1) / 2 <= cb + 0.6 * R):
            continue
        if len(re.findall(r"[A-Z]", t.norm)) < 4 or t.altura_mm < 0.8 * referencia:
            continue
        if _escala_debajo(marco, textos, t) or _en_vistas(hoja, t) or (lineas or _Lineas(hoja)).subrayado(marco, t):
            return t
    return None


def _escala_debajo(marco, textos, titulo):
    a0, b0, a1, b1 = marco.caja(titulo.caja)
    alto = b1 - b0
    for t in textos:
        if t is titulo or not ESCALA_TITULO.search(t.norm):
            continue
        ta0, tb0, ta1, tb1 = marco.caja(t.caja)
        if 0 < (tb0 + tb1) / 2 - (b0 + b1) / 2 <= 3 * alto and a0 - 3 * alto <= ta0 <= a1:
            return True
    return False


def _en_vistas(hoja, titulo):
    for v in hoja.vistas:
        c = v.get("caja_etiqueta")
        if c and c[0] <= titulo.cx <= c[2] and c[1] <= titulo.cy <= c[3]:
            return True
    return False


class _Lineas:
    """Segmentos rectos de la hoja en mm (se arman la primera vez que se buscan)."""

    def __init__(self, hoja):
        self.hoja = hoja
        self.mm = None

    def en_mm(self):
        """Segmentos [N, 4] (xa, ya, xb, yb) en mm de la hoja."""
        if self.mm is None:
            W = self.hoja.ancho_mm or 1000.0
            H = self.hoja.alto_mm or self.hoja.ancho_mm or 1000.0
            filas = [ln[:4] for ln in self.hoja.lineas if not isinstance(ln[0], str)]
            self.mm = np.asarray(filas, dtype=float).reshape(-1, 4) * np.array([W, H, W, H])
        return self.mm

    def subrayado(self, marco, titulo):
        """Línea paralela al renglón justo debajo del título que cubre al menos la mitad de su largo."""
        self.en_mm()
        if not len(self.mm):
            return False
        a0, b0, a1, b1 = marco.caja(titulo.caja)
        alto = b1 - b0
        u, v = marco.renglon, marco.arriba
        pa = self.mm[:, 0] * u[0] + self.mm[:, 1] * u[1], self.mm[:, 2] * u[0] + self.mm[:, 3] * u[1]
        pb = -(self.mm[:, 0] * v[0] + self.mm[:, 1] * v[1]), -(self.mm[:, 2] * v[0] + self.mm[:, 3] * v[1])
        paralela = np.abs(pb[0] - pb[1]) <= 0.05 * alto
        debajo = (pb[0] >= b1 - 0.1 * alto) & (pb[0] <= b1 + 0.9 * alto)
        cubre = np.minimum(np.maximum(pa[0], pa[1]), a1) - np.maximum(np.minimum(pa[0], pa[1]), a0) >= 0.5 * (a1 - a0)
        return bool(np.any(paralela & debajo & cubre))
