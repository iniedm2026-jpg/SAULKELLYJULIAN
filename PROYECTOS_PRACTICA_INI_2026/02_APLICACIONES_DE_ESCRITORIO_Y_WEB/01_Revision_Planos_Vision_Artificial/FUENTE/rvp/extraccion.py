"""Extracción de campos del rótulo y del bloque de revisiones a partir del texto posicionado."""
from __future__ import annotations

import re

from . import fechas
from .vision import contiene, expandir, union

PATRON_FECHA = fechas.PATRON  # día-mes-año, mes-día-año en inglés, numéricas y mes-año
PATRON_PERSONA = r"[A-Z]{2,}|(?:[A-Z]\.\s?){2,}"
# pulgadas y pies con comillas rectas o tipográficas (normalizar deja la doble prima «″» como «′′»)
PULGADAS, PIES = r"(?:\"|”|''|’’|′′)", r"(?:'|’|′)"

CAMPOS = {
    "numero_plano": {
        "nombre": "Número de plano",
        # «NUMERO» antes que «NUM»: el rótulo «PLANO NÚMERO» entero, sin dejar «ERO» como si fuera su valor
        "etiquetas": [r"\bPLANO\s*(N\s*O|NUMERO|NUM|#)", r"\b(N\s*O|NUMERO)\.?\s*(DE\s+)?(PLANO|DIBUJO)\b", r"\bDWG\.?\s*(NO|#)",
                      r"\bDRAWING\s+(NO|NUMBER)\b", r"^PLANO\s*:?$", r"\bDIBUJO\s+(N\s*O|NUMERO|NUM)"],
        "valor": r"(?=[A-Z0-9\-_./]*\d)[A-Z0-9][A-Z0-9\-_./]{2,}",
    },
    "titulo": {
        "valor_completo": True,
        "nombre": "Título del plano",
        "etiquetas": [r"\bTITULO\b", r"\bTITLE\b", r"\bNOMBRE DEL PLANO\b", r"^CONTENIDO\s*:?$"],
        "valor": r"[A-Z0-9][^\n]{3,}",
    },
    "escala": {
        "nombre": "Escala",
        "etiquetas": [r"\bESCALA\b", r"\bSCALE\b"],
        # la escala en pulgadas va primero: «1/4"=1'-0"» no es «1/4»; «N/A» y «NONE» en diagramas sin escala
        "valor": rf"\d+(?:\s*/\s*\d+)?\s*{PULGADAS}\s*=\s*\d+\s*{PIES}(?:\s*-?\s*\d+(?:\s*/\s*\d+)?\s*{PULGADAS})?"
                 r"|\d+\s*[:/]\s*\d+|\bS\s*/\s*E\b"
                 r"|SIN ESCALA|\bNTS\b|INDICADA|SE INDICA|COMO SE MUESTRA|VARIAS|AS SHOWN|AS NOTED|NOT TO SCALE|FULL SIZE"
                 r"|\bHALF\b|\bN\s*/\s*A\b|\bNONE\b",
    },
    # «ISSUED 20-Dec-13»: fecha de emisión en cajetines en inglés
    "fecha": {"nombre": "Fecha", "etiquetas": [r"\bFECHA\b", r"\bDATE\b", r"^ISSUED\s*:?$", r"^(EMITIDO|EMISION)\s*:?$"],
              "valor": PATRON_FECHA},
    "revision": {
        "nombre": "Revisión",
        "etiquetas": [r"^(N\s*O\.?\s*)?(DE\s+)?REV(\.|ISION)?\s*(N\s*O\.?)?\s*:?$", r"\bREV(\.|ISION)?\s*(N\s*O|#)?\s*:",
                      r"^REVISION\s+(N\s*O|ACTUAL|VIGENTE)"],
        "valor": r"^[A-Z0-9]{1,3}$",
        "valor_en_linea": r"^[A-Z0-9]{1,3}\b",
    },
    "disenado": {
        "valor_completo": True,
        "nombre": "Diseñado por",
        # «AUTHOR»: quien origina el plano (cajetines con «AUTHOR/CHECKED/REVIEWED»)
        "etiquetas": [r"\bDISENAD[OA]\b", r"^DIS\.?\s*:?$", r"^DIS\.\s*:", r"\bDESIGNED\b", r"^DISENA[A-Z]{0,2}\s*:?$",
                      r"^AUTHOR\s*:?$", r"^AUTOR\s*:?$", r"^DISENO\s*:"],  # «DISEÑÓ:» (el cargo «DISEÑO DE MÁQUINAS» no)
        "valor": PATRON_PERSONA,
    },
    "dibujado": {
        "valor_completo": True,
        "nombre": "Dibujado por",
        # abreviaturas en inglés de algunos contratistas: «DRN BY:», «DRAFTED BY:»
        "etiquetas": [r"\bDIBUJAD[OA]\b", r"\bDIBUJO\s*:", r"\bDIBUJO\s*$", r"\bDRAWN\b", r"^DIB\.?\s*:?$", r"^DIB\.\s*:",
                      r"^DRN\.?(\s*BY)?\s*:?$", r"^DRAFTED(\s+BY)?\s*:?$",
                      r"^ELABOR(ADO|O)(\s+POR)?\s*:?$", r"^PREPARED(\s+BY)?\s*:?$"],  # «ELABORÓ», «PREPARED BY»
        "valor": PATRON_PERSONA,
    },
    "verificado": {
        "valor_completo": True,
        "nombre": "Verificado por",
        "etiquetas": [r"\bVERIFICAD[OA]\b", r"^VERIF\.?\s*:?$", r"^VERIF\.\s*:", r"\bCHECKED\b", r"^VERIFIC[A-Z]{0,3}\s*:?$",
                      r"^CHK['’]?D?\.?(\s*BY)?\s*:?$"],
        "valor": PATRON_PERSONA,
    },
    "revisado": {
        "valor_completo": True,
        "nombre": "Revisado por",
        "etiquetas": [r"\bREVISAD[OA]\b", r"\bREVISO\b", r"\bREVIEWED\b", r"\bREV\.?\s*POR\b"],
        "valor": PATRON_PERSONA,
    },
    "presentado": {
        "valor_completo": True,
        "nombre": "Presentado por",
        "etiquetas": [r"\bPRESENTAD[OA]\b", r"\bSUBMITTED\b", r"^PRESENT[A-Z]{0,3}\s*:?$"],  # «PRESENT»: una firma tapa el resto
        "valor": PATRON_PERSONA,
    },
    "aprobado": {
        "valor_completo": True,
        "nombre": "Aprobado por",
        "etiquetas": [r"\bAPROBAD[OA]\b", r"\bAPROBO\b", r"\bAPPROVED\b", r"\bAPROB\.?\s*POR\b", r"^APROBA\w{0,2}\s*:?$",
                      r"^APP(R|['’]?D)\.?(\s*BY)?\s*:?$"],
        "valor": PATRON_PERSONA,
    },
    "tamano": {
        "nombre": "Tamaño de hoja",
        "etiquetas": [r"\bTAMANO\b", r"^SIZE\s*:?$", r"\bSHEET SIZE\b", r"^FORMATO\s*:?$"],
        "valor": r"\b(A[0-4]|ARCH\s*[A-E]|ANSI\s*[A-E]|[A-E]|B2|CARTA|TABLOIDE|LETTER|TABLOID)\b",
    },
    "proyecto": {
        "valor_completo": True,
        "nombre": "Proyecto",
        # solo el rótulo: en «THIRD SET OF LOCKS PROJECT» la palabra es parte del valor (el nombre del proyecto)
        "etiquetas": [r"^PROYECTO\s*:?$", r"\bPROYECTO\s*:", r"^PROJECT(\s+(NAME|TITLE))?\s*:?$",
                      r"\bPROJECT(\s+(NAME|TITLE))?\s*:", r"\bNOMBRE DEL PROYECTO\b"],
        "valor": r"[A-Z0-9][^\n]{3,}",
    },
    "hoja": {
        "nombre": "Hoja",
        "etiquetas": [r"\bH\s?OJA\b", r"\bSHEET\b", r"\bLAMINA\b"],
        "valor": r"\b\d+\s*(DE|/|OF)\s*\d+\b|^\d+$",
    },
}

TODAS_ETIQUETAS = [p for c in CAMPOS.values() for p in c["etiquetas"]] + [
    r"\bDESCRIPCION\b", r"\bDISENAD", r"\bCONTRATO\b", r"\bSELLO\b", r"\bFIRMA\b", r"\bNOTAS?\b",
]


def es_etiqueta(texto) -> bool:
    """El texto es solo una etiqueta (sin valor adjunto)."""
    for p in TODAS_ETIQUETAS:
        m = re.search(p, texto.norm)
        if m:
            resto = (texto.norm[:m.start()] + texto.norm[m.end():]).strip(" :.-#=/")
            if len(resto) <= 2:
                return True
    return False


def _px(t, hoja):
    return t.caja[0] * hoja.ancho_px, t.caja[1] * hoja.alto_px, t.caja[2] * hoja.ancho_px, t.caja[3] * hoja.alto_px


def _traslape(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def misma_fila(a, b, hoja, minimo=0.4):
    ax0, ay0, ax1, ay1 = _px(a, hoja)
    bx0, by0, bx1, by1 = _px(b, hoja)
    alto = max(1.0, min(ay1 - ay0, by1 - by0))
    return _traslape(ay0, ay1, by0, by1) / alto >= minimo


def celda_de_texto(t, celdas):
    """Celda más pequeña (rectángulo de líneas) que contiene el texto."""
    for r in celdas or ():
        if contiene(r, t.cx, t.cy) and (r[2] - r[0]) * (r[3] - r[1]) > (t.caja[2] - t.caja[0]) * (t.caja[3] - t.caja[1]) * 1.5:
            return r if (r[2] - r[0]) * (r[3] - r[1]) < 0.03 else None
    return None


def valor_cercano(etq, textos, patron, hoja, zona=None, excluir=(), celdas=None, completo=False):
    ex0, ey0, ex1, ey1 = _px(etq, hoja)
    h = max(4.0, ey1 - ey0)
    celda = celda_de_texto(etq, celdas)
    candidatos = []
    for c in textos:
        if c is etq or c in excluir or (zona and not contiene(zona, c.cx, c.cy)) or es_etiqueta(c):
            continue
        cx0, cy0, cx1, cy1 = _px(c, hoja)
        if celda and contiene(celda, c.cx, c.cy) and cy0 >= ey0 - h * 0.5:
            distancia = 0.1 * (abs(cy0 - ey1) + abs(cx0 - ex0))
        elif misma_fila(etq, c, hoja) and cx0 >= ex1 - h * 0.5 and cx0 - ex1 <= h * 14:
            distancia = cx0 - ex1
        elif cy0 >= ey1 - h * 0.3 and cy0 - ey1 <= h * 3.5 and (
                _traslape(ex0, ex1 + h * 4, cx0, cx1) > 0 or abs(cx0 - ex0) <= h * 3):
            distancia = (cy0 - ey1) * 1.5 + abs(cx0 - ex0) * 0.2 + h
        else:
            continue
        m = re.search(patron, c.norm.strip(" .:-"))
        if m:
            candidatos.append((distancia, c, m.group(0)))
    if not candidatos:
        return None
    distancia, c, valor = min(candidatos, key=lambda x: x[0])
    return {"valor": c.texto.strip() if completo else valor.strip(), "texto": c.texto, "caja": c.caja}


def extraer_campo(clave, textos, hoja, zona=None, parametros=None, excluir=(), celdas=None):
    """Busca la etiqueta del campo y su valor. Devuelve dict o None si no hay etiqueta."""
    definicion = dict(CAMPOS[clave])
    if parametros:
        if parametros.get("etiquetas"):
            definicion["etiquetas"] = parametros["etiquetas"]
        if parametros.get("patron_valor"):
            definicion["valor"] = parametros["patron_valor"]
    zona_busqueda = expandir(zona, 0.01) if zona else None
    etiquetas = []
    for t in textos:
        if t in excluir or (zona_busqueda and not contiene(zona_busqueda, t.cx, t.cy)):
            continue
        for p in definicion["etiquetas"]:
            m = re.search(p, t.norm)
            if m:
                etiquetas.append((t, m))
                break
    if not etiquetas:
        return None
    etiquetas.sort(key=lambda e: -(e[0].cx + e[0].cy))  # prioriza la esquina inferior derecha
    primera = None
    for t, m in etiquetas:
        resto = t.norm[m.end():].strip(" :.-#=")
        patron_linea = definicion.get("valor_en_linea", definicion["valor"])
        if resto:
            v = re.search(patron_linea, resto)
            if v and not re.fullmatch(r"(POR|DE|NO)", v.group(0)):
                valor = resto if definicion.get("valor_completo") else v.group(0)
                return {"valor": valor.strip(), "etiqueta": t.texto, "caja_etiqueta": t.caja, "caja": t.caja}
        cercano = valor_cercano(t, textos, definicion["valor"], hoja, zona_busqueda, excluir, celdas,
                                definicion.get("valor_completo", False))
        if cercano:
            return {"valor": cercano["valor"], "etiqueta": t.texto, "caja_etiqueta": t.caja,
                    "caja": union([t.caja, cercano["caja"]])}
        primera = primera or {"valor": "", "etiqueta": t.texto, "caja_etiqueta": t.caja, "caja": t.caja}
    return primera


def orden_revision(valor):
    v = (valor or "").strip().upper()
    if v.isdigit():
        return (1, int(v), "")
    return (0, 0, v.rjust(3))


def _celda_px(t, hoja):
    """Celda más pequeña de hoja.celdas que contiene el texto, en px; None si no está en una celda de tabla."""
    area_t = (t.caja[2] - t.caja[0]) * (t.caja[3] - t.caja[1])
    dentro = [c for c in getattr(hoja, "celdas", None) or () if contiene(c, t.cx, t.cy)
              and 1.5 * area_t < (c[2] - c[0]) * (c[3] - c[1]) < 0.03]
    if not dentro:
        return None
    c = min(dentro, key=lambda c: (c[2] - c[0]) * (c[3] - c[1]))
    return c[0] * hoja.ancho_px, c[1] * hoja.alto_px, c[2] * hoja.ancho_px, c[3] * hoja.alto_px


def _filas_contiguas(a, b, hueco_max):
    """Dos celdas (px) de una misma columna, una encima de la otra y pegadas: filas vecinas de una tabla aunque sean
    mucho más altas que su texto (formato ACP 2025: filas de 13 mm con letra de 1,5 mm)."""
    if not a or not b:
        return False
    solape = min(a[2], b[2]) - max(a[0], b[0])
    hueco = max(a[1], b[1]) - min(a[3], b[3])
    return solape >= 0.6 * min(a[2] - a[0], b[2] - b[0]) and hueco <= hueco_max


def bloque_revisiones(textos, hoja):
    """Tabla de revisiones: encabezado REV + DESCRIPCIÓN y sus filas, encima o debajo del encabezado. Devuelve dict o
    None. Una fila sigue a la anterior si su texto está a menos de 4,5 altos de letra o si las dos están en celdas
    pegadas de la misma columna (filas altas)."""
    encabezados = [t for t in textos if re.fullmatch(r"(N\s*O\.?\s*)?(DE\s+)?REV(\.|ISION)?\s*(N\s*O\.?)?", t.norm)]
    px_mm = hoja.alto_px / hoja.alto_mm if getattr(hoja, "alto_mm", None) else 6.0
    for enc in encabezados:
        ex0, ey0, ex1, ey1 = _px(enc, hoja)
        h = max(4.0, ey1 - ey0)
        descripcion = [t for t in textos if t is not enc and re.search(r"\bDESCRIPCION|\bDESCRIPTION|\bDETALLE", t.norm)
                       and misma_fila(enc, t, hoja, 0.3) and 0 < _px(t, hoja)[0] - ex1 <= h * 60]
        if not descripcion:
            continue
        desc = min(descripcion, key=lambda t: _px(t, hoja)[0])
        ancho = ex1 - ex0
        col0, col1 = ex0 - ancho * 0.8, ex1 + ancho * 0.8
        candidatas = []
        for t in textos:
            if t is enc:
                continue
            tx0, ty0, tx1, ty1 = _px(t, hoja)
            centro = (tx0 + tx1) / 2
            if col0 <= centro <= col1 and re.fullmatch(r"[A-Z0-9]{1,3}", t.norm.strip(" .-")) and abs(ty0 - ey0) <= h * 30:
                candidatas.append(t)
        filas = []
        for direccion in (1, -1):
            lado = sorted([t for t in candidatas if (t.cy - enc.cy) * direccion > 0], key=lambda t: abs(t.cy - enc.cy))
            previo = enc
            for t in lado:
                if abs(_px(t, hoja)[1] - _px(previo, hoja)[1]) > h * 4.5 and not _filas_contiguas(
                        _celda_px(previo, hoja), _celda_px(t, hoja), max(h, 3 * px_mm)):
                    break
                filas.append(t)
                previo = t
        limite_x = _px(desc, hoja)[2] + h * 40
        resultado = []
        for f in filas:
            en_fila = [t for t in textos if t is not f and t is not enc and misma_fila(f, t, hoja, 0.35)
                       and _px(f, hoja)[0] < _px(t, hoja)[0] <= limite_x]
            fecha = next((re.search(PATRON_FECHA, t.norm).group(0) for t in en_fila if re.search(PATRON_FECHA, t.norm)), "")
            otros = [t.texto for t in en_fila if not re.search(PATRON_FECHA, t.norm) and len(t.texto) > 3]
            resultado.append({"revision": f.norm.strip(" .-"), "fecha": fecha, "descripcion": max(otros, key=len) if otros else "",
                              "caja": union([f.caja] + [t.caja for t in en_fila])})
        caja = union([enc.caja, desc.caja] + [r["caja"] for r in resultado])
        return {"encabezado": enc, "caja": caja, "filas": resultado,
                "ultima": max((r["revision"] for r in resultado), key=orden_revision) if resultado else ""}
    return None


def revision_en_nombre(nombre_archivo):
    from .documento import normalizar
    base = normalizar(nombre_archivo.rsplit(".", 1)[0])
    m = re.search(r"(?:^|[_\-\s.])R(?:EV)?[_\-.\s]?([A-Z0-9]{1,2})(?=[_\-\s.(]|$)", base)
    return m.group(1) if m else ""
