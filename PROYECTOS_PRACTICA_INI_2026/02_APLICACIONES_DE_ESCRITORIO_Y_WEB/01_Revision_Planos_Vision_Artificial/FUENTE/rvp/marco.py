"""Marco de la hoja y su cuadrícula de zonas de referencia (letras y números en los bordes).

En los PDF de AutoCAD los rótulos de zona suelen estar dibujados con una fuente de trazos (SHX): no están en la capa de
texto, pero sí en las líneas del archivo. Se agrupan los trazos cortos del margen en caracteres y cada carácter se
compara con las fuentes de trazos Hershey de OpenCV (la base de las fuentes SHX «simplex» y «txt»). En un escaneo cuyos
rótulos no leyó el OCR, los caracteres del margen se comparan con las mismas plantillas y cada par de lados opuestos se
lee como una secuencia (1, 2, 3… o A, B, C…) a intervalos iguales. Es una lectura por visión: no se miden cotas con ella.
"""
from __future__ import annotations

import re

from .vision import contiene

ROTULO_ZONA = r"[A-K]|[1-9]|1[0-6]"


def visibles(hoja):
    return [t for t in hoja.textos if not t.fuera]


# ------------------------------------------------------------------ marco a partir de las líneas del archivo
def _rieles(lineas, horizontal, minimo=0.5):
    """Rectas largas agrupadas por posición: {posición: [(desde, hasta)] tramos cubiertos} (fracciones de la hoja)."""
    tramos = {}
    for l in lineas:
        x0, y0, x1, y1 = l[0], l[1], l[2], l[3]
        if isinstance(x0, str):
            continue
        if horizontal and abs(y1 - y0) < 0.0004:
            pos, a, b = (y0 + y1) / 2, min(x0, x1), max(x0, x1)
        elif not horizontal and abs(x1 - x0) < 0.0004:
            pos, a, b = (x0 + x1) / 2, min(y0, y1), max(y0, y1)
        else:
            continue
        if b - a > 0.02:
            tramos.setdefault(round(pos / 0.0008), []).append((a, b, pos))
    rieles = {}
    for grupo in tramos.values():
        unidos = []
        for a, b, _ in sorted(grupo):
            if unidos and a <= unidos[-1][1] + 0.002:
                unidos[-1][1] = max(unidos[-1][1], b)
            else:
                unidos.append([a, b])
        if sum(b - a for a, b in unidos) >= minimo:
            rieles[sum(p for _, _, p in grupo) / len(grupo)] = unidos
    return rieles


def _cubre(tramos, a, b):
    """Fracción del intervalo [a, b] cubierta por los tramos de un riel."""
    return sum(max(0.0, min(y, b) - max(x, a)) for x, y in tramos) / max(1e-9, b - a)


def _llega(tramos, p, tol):
    """Algún tramo del riel pasa por la posición p (con tolerancia)."""
    return any(a - tol <= p <= b + tol for a, b in tramos)


def _rectangulos(hs, vs, tx, ty):
    """Rectángulos cerrados por cuatro rieles que abarcan media hoja o más: cada lado cubierto en un 80 % o más y las
    cuatro esquinas cerradas (los dos rieles de cada esquina llegan a ella; si no, un lado del borde exterior y tres del
    marco formarían otro rectángulo). En cada lado se prueban solo los seis rieles más cercanos al borde del papel (las
    tablas largas quedan dentro)."""
    salida = []
    arriba, abajo = sorted(p for p in hs if p < 0.5)[:6], sorted((p for p in hs if p > 0.5), reverse=True)[:6]
    izquierda, derecha = sorted(p for p in vs if p < 0.5)[:6], sorted((p for p in vs if p > 0.5), reverse=True)[:6]
    for y0 in arriba:
        for y1 in abajo:
            for x0 in izquierda:
                for x1 in derecha:
                    if (x1 - x0) * (y1 - y0) >= 0.4 and min(_cubre(hs[y0], x0, x1), _cubre(hs[y1], x0, x1),
                                                            _cubre(vs[x0], y0, y1), _cubre(vs[x1], y0, y1)) >= 0.8 \
                            and all(_llega(hs[y], x, tx) and _llega(vs[x], y, ty) for x in (x0, x1) for y in (y0, y1)):
                        salida.append((x0, y0, x1, y1))
    return salida


def _partido(r, rects, ancho_mm, alto_mm):
    """El rectángulo sale de otro mayor partido por una línea interior (la franja o la columna del cajetín a todo lo
    ancho o lo alto del marco): comparte tres lados con él y su margen hasta el papel en el cuarto lado es más del doble
    que el de los otros. Los márgenes de un marco son parecidos (el de archivo, a la izquierda, llega al doble)."""
    escala = (ancho_mm, alto_mm, ancho_mm, alto_mm)
    margenes = (r[0] * ancho_mm, r[1] * alto_mm, (1 - r[2]) * ancho_mm, (1 - r[3]) * alto_mm)
    for otro in rects:
        distintos = [i for i in range(4) if abs(otro[i] - r[i]) * escala[i] > 1.0]
        if len(distintos) != 1:
            continue
        i = distintos[0]
        if (otro[i] < r[i]) != (i < 2):
            continue  # el otro no contiene al rectángulo
        resto = sorted(m for j, m in enumerate(margenes) if j != i)
        if margenes[i] > 2 * resto[1]:
            return True
    return False


def _deja_fuera(r, textos):
    """Textos que quedan fuera del rectángulo."""
    return sum(1 for t in textos if not contiene(r, t.cx, t.cy))


def marco_lineas(hoja):
    """(marco interior, borde exterior) a partir de las rectas largas de una hoja vectorial; None si no se encuentra.

    El marco es el rectángulo cerrado más pequeño que abarca media hoja o más, sin contar los que deja una línea interior
    a todo lo ancho o lo alto (franja o columna del cajetín) ni los que dejan fuera texto de la hoja; el borde exterior,
    el siguiente que lo rodea con todos sus lados a 3 mm o más (o el papel si no hay otro). Los rótulos de zona quedan
    entre los dos."""
    if not hoja.lineas:
        return None
    ancho_mm, alto_mm = hoja.ancho_mm or 1000.0, hoja.alto_mm or 1000.0
    hs, vs = _rieles(hoja.lineas, True), _rieles(hoja.lineas, False)
    rects = _rectangulos(hs, vs, 2.0 / ancho_mm, 2.0 / alto_mm)
    # fuera del marco solo hay rótulos de zona y algún dato suelto (número de plano en la franja, escala gráfica, sello
    # de ploteo); el recuadro grande de una vista o del área de dibujo deja fuera el cajetín y las notas
    textos = [t for t in visibles(hoja) if not re.fullmatch(ROTULO_ZONA, t.texto.strip())]
    tope = max(12, 0.02 * len(textos))
    rects = sorted([r for r in rects if not _partido(r, rects, ancho_mm, alto_mm) and _deja_fuera(r, textos) <= tope],
                   key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    if not rects:
        return None
    interior = rects[0]
    mm_x, mm_y = 3.0 / (hoja.ancho_mm or 1000), 3.0 / (hoja.alto_mm or 1000)
    exterior = next((r for r in rects[1:] if interior[0] - r[0] > mm_x and interior[1] - r[1] > mm_y
                     and r[2] - interior[2] > mm_x and r[3] - interior[3] > mm_y), (0.0, 0.0, 1.0, 1.0))
    return interior, exterior


def en_margen(marcos, x, y):
    """El punto está entre el marco interior y el borde exterior (franja de los rótulos de zona)."""
    interior, exterior = marcos
    return contiene(exterior, x, y) and not contiene(interior, x, y)


def lado(interior, x, y):
    """Lado del margen en que está un punto: arriba, abajo, izquierda o derecha."""
    distancias = {"arriba": interior[1] - y, "abajo": y - interior[3], "izquierda": interior[0] - x, "derecha": x - interior[2]}
    return max(distancias, key=distancias.get)


# ------------------------------------------------------------------ caracteres dibujados con trazos
ALTO_GLIFO = 40
_PLANTILLAS = []


def _plantillas():
    """Letras y cifras de las fuentes de trazos Hershey de OpenCV, recortadas a su tinta y llevadas al alto ALTO_GLIFO."""
    if not _PLANTILLAS:
        import cv2
        import numpy as np
        for fuente in (cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_COMPLEX,
                       cv2.FONT_HERSHEY_TRIPLEX):
            for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
                lienzo = np.zeros((300, 300), np.uint8)
                cv2.putText(lienzo, ch, (40, 220), fuente, 5, 255, 8, cv2.LINE_AA)
                img = _a_alto(lienzo)
                if img is not None:
                    _PLANTILLAS.append((ch, img))
    return _PLANTILLAS


def _a_alto(img):
    import cv2
    import numpy as np
    ys, xs = np.nonzero(img > 60)
    if len(xs) == 0:
        return None
    r = img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    w = max(1, int(round(r.shape[1] * ALTO_GLIFO / r.shape[0])))
    return ((cv2.resize(r, (w, ALTO_GLIFO), interpolation=cv2.INTER_AREA) > 60) * 255).astype(np.uint8)


def _dibujar(trazos, ancho_mm, alto_mm):
    """Imagen del carácter formado por los trazos (tinta 255 sobre 0), con el alto ALTO_GLIFO."""
    import cv2
    import numpy as np
    xs = [p * ancho_mm for s in trazos for p in (s[0], s[2])]
    ys = [p * alto_mm for s in trazos for p in (s[1], s[3])]
    x0, y0, y1 = min(xs), min(ys), max(ys)
    escala = (ALTO_GLIFO * 3 - 1) / max(1e-6, y1 - y0)
    img = np.zeros((ALTO_GLIFO * 3 + 1, int((max(xs) - x0) * escala) + 2), np.uint8)
    for s in trazos:
        a = (int(round((s[0] * ancho_mm - x0) * escala)), int(round((s[1] * alto_mm - y0) * escala)))
        b = (int(round((s[2] * ancho_mm - x0) * escala)), int(round((s[3] * alto_mm - y0) * escala)))
        cv2.line(img, a, b, 255, 6, cv2.LINE_AA)
    return _a_alto(img)


def _distancia(a, b):
    """Distancia de chaflán simétrica (px) entre dos caracteres del mismo alto, centrados."""
    import cv2
    import numpy as np
    ancho = max(a.shape[1], b.shape[1]) + 8

    def lienzo(x):
        c = np.zeros((ALTO_GLIFO + 8, ancho), np.uint8)
        o = (ancho - x.shape[1]) // 2
        c[4:4 + ALTO_GLIFO, o:o + x.shape[1]] = x
        return c
    a, b = lienzo(a), lienzo(b)
    da = cv2.distanceTransform(255 - a, cv2.DIST_L2, 3)
    db = cv2.distanceTransform(255 - b, cv2.DIST_L2, 3)
    return (db[a > 0].mean() + da[b > 0].mean()) / 2


def clasificar_glifo(img):
    """(carácter, distancia, distancia del segundo carácter) del glifo frente a las plantillas Hershey."""
    mejor = {}
    for ch, p in _plantillas():
        d = _distancia(img, p)
        if d < mejor.get(ch, 1e9):
            mejor[ch] = d
    orden = sorted(mejor.items(), key=lambda x: x[1])
    return orden[0][0], orden[0][1], orden[1][1]


def _agrupar(trazos, tolerancia):
    """Trazos que se tocan (cajas ampliadas por la tolerancia) agrupados en caracteres."""
    padre = list(range(len(trazos)))

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i
    cajas = [(min(s[0], s[2]) - tolerancia, min(s[1], s[3]) - tolerancia, max(s[0], s[2]) + tolerancia,
              max(s[1], s[3]) + tolerancia) for s in trazos]
    orden = sorted(range(len(trazos)), key=lambda i: cajas[i][0])
    for k, i in enumerate(orden):
        a = cajas[i]
        for j in orden[k + 1:]:
            b = cajas[j]
            if b[0] > a[2]:
                break
            if b[1] <= a[3] and a[1] <= b[3]:
                padre[raiz(i)] = raiz(j)
    grupos = {}
    for i in range(len(trazos)):
        grupos.setdefault(raiz(i), []).append(trazos[i])
    return list(grupos.values())


def rotulos_trazos(hoja, marcos=None):
    """Rótulos de zona dibujados con trazos en el margen de una hoja vectorial: [(texto, caja normalizada)].

    Solo se aceptan caracteres que se parecen claramente a una letra o cifra (con margen sobre la segunda opción), de
    la altura de la mayoría y del tipo (letras o cifras) que domina en su lado del margen."""
    marcos = marcos or marco_lineas(hoja)
    if not marcos or not hoja.ancho_mm or not hoja.alto_mm:
        return []
    interior, exterior = marcos
    ancho_mm, alto_mm = hoja.ancho_mm, hoja.alto_mm
    trazos = []
    for l in hoja.lineas:
        x0, y0, x1, y1 = l[0], l[1], l[2], l[3]
        if isinstance(x0, str) or max(abs(x1 - x0) * ancho_mm, abs(y1 - y0) * alto_mm) > 15:
            continue  # las divisiones de zona y los bordes no son parte de un carácter
        if en_margen(marcos, x0, y0) and en_margen(marcos, x1, y1):
            trazos.append((x0, y0, x1, y1))
    if len(trazos) > 20000:
        return []
    candidatos = []
    for g in _agrupar(trazos, 0.6 / ancho_mm):
        x0, y0 = min(min(s[0], s[2]) for s in g), min(min(s[1], s[3]) for s in g)
        x1, y1 = max(max(s[0], s[2]) for s in g), max(max(s[1], s[3]) for s in g)
        w, h = (x1 - x0) * ancho_mm, (y1 - y0) * alto_mm
        if not (2.0 <= h <= 15 and w <= 1.3 * h):
            continue
        img = _dibujar(g, ancho_mm, alto_mm)
        if img is None:
            continue
        ch, d, d2 = clasificar_glifo(img)
        if d <= 0.7 and d2 - d >= 0.2:
            candidatos.append({"ch": ch, "caja": (x0, y0, x1, y1), "h": h})
    if not candidatos:
        return []
    alturas = sorted(c["h"] for c in candidatos)
    tipica = alturas[len(alturas) // 2]
    candidatos = [c for c in candidatos if abs(c["h"] - tipica) <= 0.25 * tipica]
    # cifras vecinas de un mismo rótulo («10», «12»)
    candidatos.sort(key=lambda c: (round(c["caja"][1], 3), c["caja"][0]))
    unidos = []
    for c in candidatos:
        previo = unidos[-1] if unidos else None
        if previo and previo["ch"].isdigit() and c["ch"].isdigit() and abs(previo["caja"][1] - c["caja"][1]) * alto_mm < 0.2 * c["h"] \
                and 0 <= (c["caja"][0] - previo["caja"][2]) * ancho_mm <= 0.6 * c["h"]:
            previo["ch"] += c["ch"]
            previo["caja"] = (previo["caja"][0], min(previo["caja"][1], c["caja"][1]), c["caja"][2], max(previo["caja"][3], c["caja"][3]))
        else:
            unidos.append(dict(c))
    por_lado = {}
    for c in unidos:
        cx, cy = (c["caja"][0] + c["caja"][2]) / 2, (c["caja"][1] + c["caja"][3]) / 2
        por_lado.setdefault(lado(interior, cx, cy), []).append(c)
    salida = []
    for grupo in por_lado.values():
        cifras = sum(c["ch"].isdigit() for c in grupo)
        letras = len(grupo) - cifras
        if cifras == letras:
            continue  # sin un tipo dominante en el lado: no se puede saber cuáles son rótulos
        salida += [(c["ch"], c["caja"]) for c in grupo if c["ch"].isdigit() == (cifras > letras)
                   and re.fullmatch(ROTULO_ZONA, c["ch"])]
    return salida


# ------------------------------------------------------------------ cuadrícula de zonas
def rotulos_zona(hoja):
    """Letras y números de la cuadrícula de zonas del marco: (letras, números) como conjuntos de textos.

    Firma de la cuadrícula: la misma letra arriba y abajo en la misma columna, el mismo número a izquierda y derecha
    en la misma fila, o una fila/columna de 3 o más etiquetas consecutivas junto al borde.
    Las letras pueden ir arriba y abajo o a izquierda y derecha (Anexo 32: números arriba y abajo, letras a los lados).
    En una hoja vectorial con marco y borde exterior dibujados, solo cuentan los textos de la franja entre los dos
    (no los globos ni las letras de corte de las vistas) y se leen también los rótulos dibujados con trazos. En un
    escaneo en que el OCR no leyó los rótulos de un par de lados, se leen en la imagen (rotulos_imagen).
    """
    sueltos = [t for t in visibles(hoja) if re.fullmatch(ROTULO_ZONA, t.texto) and not t.vista]
    marcos = marco_lineas(hoja) if hoja.texto_vectorial else None
    if hoja.marco and not hoja.texto_vectorial:  # escaneo: solo cuentan los rótulos del margen (no globos ni letras de corte)
        sueltos = [t for t in sueltos if not contiene(hoja.marco, t.cx, t.cy)]
    elif marcos:
        sueltos = [t for t in sueltos if en_margen(marcos, t.cx, t.cy)]
    letras, numeros = set(), set()
    for i, a in enumerate(sueltos):
        for b in sueltos[i + 1:]:
            if a.texto != b.texto:
                continue
            if (abs(a.cx - b.cx) < 0.015 and abs(a.cy - b.cy) > 0.5) or (abs(a.cy - b.cy) < 0.015 and abs(a.cx - b.cx) > 0.5):
                (letras if a.texto.isalpha() else numeros).add(a.texto)
    for eje, otro in (("cy", "cx"), ("cx", "cy")):
        for t in sueltos:
            if 0.2 < getattr(t, eje) < 0.8:
                continue
            fila = [x for x in sueltos if abs(getattr(x, eje) - getattr(t, eje)) < 0.006]
            if len({x.texto for x in fila}) >= 3:
                (letras if t.texto.isalpha() else numeros).update(x.texto for x in fila if x.texto.isalpha() == t.texto.isalpha())
    if marcos and hoja.lineas:
        letras_t, numeros_t = _zonas_trazos(hoja, marcos)
        letras |= letras_t
        numeros |= numeros_t
    if hoja.marco and not hoja.texto_vectorial and not (letras and numeros):
        # escaneo sin rótulos leídos por el OCR en algún par de lados: se leen en la imagen
        letras_i, numeros_i = _zonas_imagen(hoja)
        letras |= letras_i
        numeros |= numeros_i
    return letras, numeros


# ------------------------------------------------------------------ rótulos de zona en la imagen de un escaneo
# lecturas confundidas por la forma: en un lado de cifras, «Z» es 2; en uno de letras, «8» es B (solo para votar)
COMO_CIFRA = {"I": 1, "L": 1, "Z": 2, "S": 5, "G": 6, "T": 7, "B": 8}
COMO_LETRA = {"8": "B", "0": "D", "6": "G", "5": "S", "2": "Z"}


def _glifos_franja(gris, x0, y0, x1, y1, px_mm, umbral):
    """Caracteres sueltos de una franja del margen (px de la imagen), sin las líneas largas (marco, borde, divisiones de
    zona) ni los trazos rectos y delgados (marcas de las divisiones): [(cx, cy, ancho, alto, carácter, distancia)].
    ``umbral``: el de toda la hoja (en una franja casi blanca, Otsu dejaría fuera los trazos finos y grises)."""
    import cv2
    import numpy as np
    region = gris[y0:y1, x0:x1]
    if region.size == 0 or min(region.shape) < 3:
        return []
    binaria = cv2.threshold(region, umbral, 255, cv2.THRESH_BINARY_INV)[1]
    largo = max(15, int(4 * px_mm))
    lh = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (largo, 1)))
    lv = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, largo)))
    tinta = cv2.bitwise_and(binaria, cv2.bitwise_not(cv2.dilate(cv2.bitwise_or(lh, lv), np.ones((3, 3), np.uint8))))
    n, etiquetas, stats, _ = cv2.connectedComponentsWithStats(tinta, connectivity=8)
    salida = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if not (1.0 * px_mm <= h <= 10 * px_mm and 0.25 * h <= w <= 1.3 * h and area >= 0.08 * w * h):
            continue
        if len(salida) >= 120:
            return []  # franja con dibujo o ruido, no una fila de rótulos (con una parte se leería una secuencia falsa)
        img = _a_alto(np.pad((etiquetas[y:y + h, x:x + w] == i).astype(np.uint8) * 255, 4))
        if img is None:
            continue
        ch, d, _ = clasificar_glifo(img)
        salida.append((x0 + x + w / 2, y0 + y + h / 2, w, h, ch, d))
    return salida


def _fila_regular(glifos, eje):
    """Los caracteres de la franja que forman la fila de rótulos: alineados, de alto parecido y a intervalos iguales.
    Devuelve (fila, paso) con la fila ordenada a lo largo del lado; ([], 0) si no hay una fila clara."""
    if len(glifos) < 3:
        return [], 0.0
    otro = 1 - eje
    altos = sorted(g[3] for g in glifos)
    tipico = altos[len(altos) // 2]
    mejor = []
    for g in glifos:  # la línea de rótulos con más caracteres de alto parecido al típico
        fila = [x for x in glifos if abs(x[otro] - g[otro]) <= 0.5 * tipico and abs(x[3] - tipico) <= 0.35 * tipico]
        if len(fila) > len(mejor):
            mejor = fila
    fila = sorted(mejor, key=lambda g: g[eje])
    if len(fila) < 3:
        return [], 0.0
    # el intervalo es la separación que deja más caracteres sobre la cuadrícula (entre iguales, la mayor: la mitad del
    # intervalo también los deja a todos)
    mejor_paso, alineados = 0.0, []
    for paso in sorted({round(b[eje] - a[eje], 1) for a, b in zip(fila, fila[1:])}, reverse=True):
        if paso < 2 * tipico:
            continue  # caracteres juntos: un texto escrito en el margen, no rótulos de zona
        for origen in fila:
            en_cuadricula = [g for g in fila if abs((g[eje] - origen[eje]) / paso - round((g[eje] - origen[eje]) / paso)) <= 0.2]
            if len(en_cuadricula) > len(alineados):
                mejor_paso, alineados = paso, en_cuadricula
    if len(alineados) < 3:
        return [], 0.0
    return alineados, mejor_paso


def _secuencia(lados, cifras):
    """Lee los rótulos de dos lados opuestos como una sola secuencia 1, 2, 3… o A, B, C… en uno u otro sentido.

    ``lados``: [(fila, paso, eje)] de cada lado. Cada carácter vota por la secuencia que lo explica según su posición; se
    acepta la más votada que empieza en 1 (o A) en una punta si la apoyan tres caracteres o más, al menos dos de cada
    cinco, el doble que otra secuencia así y más que cualquier otra.
    Devuelve [(texto, (cx, cy))] con el valor que la secuencia da a cada posición con carácter."""
    lados = sorted([x for x in lados if x[0] and x[1]], key=lambda x: -len(x[0]))
    if not lados:
        return []
    # los dos lados opuestos tienen la misma cuadrícula: un lado con otro intervalo no es de rótulos
    lados = [x for x in lados if abs(x[1] - lados[0][1]) <= 0.15 * lados[0][1]]
    paso = sum(x[1] for x in lados) / len(lados)
    fila_total = [(g, eje) for fila, _, eje in lados for g in fila]
    origen = min(g[eje] for g, eje in fila_total)
    votos, posiciones = {}, []
    for g, eje in fila_total:
        k = round((g[eje] - origen) / paso)
        if abs(g[eje] - origen - k * paso) > 0.25 * paso:
            continue  # fuera del intervalo de la cuadrícula
        posiciones.append((k, g))
        ch = g[4]
        if cifras:
            v = int(ch) if ch.isdigit() else COMO_CIFRA.get(ch)
        else:
            letra = ch if ch.isalpha() else COMO_LETRA.get(ch)
            v = ord(letra) - ord("A") if letra else None
        if v is None:
            continue
        for sentido in (1, -1):
            clave = (v - sentido * k, sentido)
            votos[clave] = votos.get(clave, 0) + 1
    if not votos:
        return []
    # la cuadrícula empieza en 1 (o A) en una de sus puntas: la secuencia debe tener ese valor en el primer o en el último
    # carácter leído; las demás («G, F, E, D…» que forman dos lecturas erradas) solo cuentan para exigir más votos
    k_min, k_max, primero = min(k for k, _ in posiciones), max(k for k, _ in posiciones), (1 if cifras else 0)
    validas = [(c, n) for c, n in votos.items() if primero in (c[0] + c[1] * k_min, c[0] + c[1] * k_max)]
    if not validas:
        return []
    (base, sentido), n = max(validas, key=lambda x: x[1])
    otra_valida = max((m for c, m in validas if c != (base, sentido)), default=0)
    otra = max((m for c, m in votos.items() if (c, m) not in validas), default=0)
    if n < 3 or n < 0.4 * len(posiciones) or n < 2 * otra_valida or n <= otra:
        return []
    salida = []
    for k, g in posiciones:
        v = base + sentido * k
        texto = str(v) if cifras else (chr(ord("A") + v) if 0 <= v < 26 else "")
        if texto and re.fullmatch(ROTULO_ZONA, texto) and (not cifras or v >= 1):
            salida.append((texto, (g[0], g[1])))
    return salida


def rotulos_imagen(hoja):
    """Rótulos de zona de un escaneo leídos en la imagen, para cuando el OCR no los leyó: [(texto, (cx, cy) normalizado)].

    En el Anexo 33 (escaneo claro a 150 ppp) los rótulos son trazos finos y grises junto a la línea del marco y el OCR
    no los lee. En cada franja entre el marco y el borde del papel se buscan los caracteres sueltos, se comparan con las
    plantillas de trazos y los dos lados opuestos se leen juntos como una secuencia: los rótulos están a intervalos
    iguales y siguen el orden 1, 2, 3… o A, B, C… (en uno u otro sentido); un carácter mal comparado («9» por «3») toma
    el valor de su posición. Es una lectura por visión (Inferencia)."""
    if not hoja.marco or not hoja.ancho_mm:
        return []
    from . import imagenes
    try:
        gris = imagenes.leer(hoja.imagen_ocr or hoja.imagen)
    except (OSError, ValueError):
        return []
    import cv2
    alto, ancho = gris.shape[:2]
    px_mm = ancho / hoja.ancho_mm
    umbral = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[0]
    m = hoja.marco
    x0, y0, x1, y1 = int(m[0] * ancho), int(m[1] * alto), int(m[2] * ancho), int(m[3] * alto)
    # cada franja llega 1 mm dentro del marco: los rótulos pueden tocar su línea, que se quita como línea larga
    ext, borde, dentro = int(15 * px_mm), int(2 * px_mm), -int(1.0 * px_mm)
    izq, der = max(borde, x0 - ext), min(ancho - borde, x1 + ext)
    arr, aba = max(borde, y0 - ext), min(alto - borde, y1 + ext)
    franjas = {"arriba": (izq, arr, der, y0 - dentro, 0), "abajo": (izq, y1 + dentro, der, aba, 0),
               "izquierda": (izq, y0, x0 - dentro, y1, 1), "derecha": (x1 + dentro, y0, der, y1, 1)}
    filas = {}
    for lado_, (a, b, c, d, eje) in franjas.items():
        fila, paso = _fila_regular(_glifos_franja(gris, a, b, c, d, px_mm, umbral), eje)
        if fila:
            filas[lado_] = (fila, paso, eje)
    salida = []
    for par in (("arriba", "abajo"), ("izquierda", "derecha")):
        lados = [filas[x] for x in par if x in filas]
        todos = [g for fila, _, _ in lados for g in fila]
        if not todos:
            continue
        cifras = sum(g[4].isdigit() for g in todos) > len(todos) / 2
        salida += [(t, (cx / ancho, cy / alto)) for t, (cx, cy) in _secuencia(lados, cifras)]
    return salida


def _zonas_imagen(hoja):
    """Letras y números de zona leídos en la imagen de un escaneo (una vez por hoja; quedan en hoja.lectura)."""
    guardado = (hoja.lectura or {}).get("zonas_imagen")
    if guardado is None:
        try:
            leidos = rotulos_imagen(hoja)
        except Exception:  # una imagen que no se puede procesar no debe detener el análisis: quedan sin leer
            leidos = []
        guardado = {"letras": sorted({t for t, _ in leidos if t.isalpha()}),
                    "numeros": sorted({t for t, _ in leidos if t.isdigit()}, key=int)}
        hoja.lectura = dict(hoja.lectura or {}, zonas_imagen=guardado)
    return set(guardado["letras"]), set(guardado["numeros"])


def _zonas_trazos(hoja, marcos):
    """Letras y números de zona dibujados con trazos (se calculan una vez por hoja y quedan en hoja.lectura)."""
    guardado = (hoja.lectura or {}).get("zonas_trazos")
    if guardado is None:
        leidos = rotulos_trazos(hoja, marcos)
        guardado = {"letras": sorted({t for t, _ in leidos if t.isalpha()}),
                    "numeros": sorted({t for t, _ in leidos if t.isdigit()}, key=int)}
        if leidos:
            hoja.lectura = dict(hoja.lectura or {}, zonas_trazos=guardado)
    return set(guardado["letras"]), set(guardado["numeros"])
