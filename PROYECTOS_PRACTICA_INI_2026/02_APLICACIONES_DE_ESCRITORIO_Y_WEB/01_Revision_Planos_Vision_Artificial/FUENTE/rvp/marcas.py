"""Dónde va cada marca de hallazgo sobre la hoja: lo usan el visor de la aplicación y las hojas anotadas del reporte.

Cada número de la lista de hallazgos aparece en la hoja, con el mismo número:
- un hallazgo con zona lleva un recuadro y una etiqueta con su número. Los hallazgos con la misma zona (cuatro puntos
  sobre el cajetín) comparten el recuadro y ponen sus etiquetas una al lado de la otra; antes se dibujaban en el mismo
  lugar y solo se veía la última;
- un hallazgo con varias zonas precisas (cada cota en fracciones, cada abreviatura) marca cada una con su número;
- ninguna etiqueta tapa a otra: se prueba arriba, a la derecha, abajo y a los lados del recuadro, y si no hay lugar se
  corre a lo largo del borde;
- los que no tienen una zona en la hoja (el marco entero, las fuentes de toda la hoja, un texto escrito fuera del papel)
  y, en la primera hoja, los del documento completo, van en una franja sobre la hoja con su número.
Todo se calcula en píxeles de la imagen de la hoja; la franja queda en y negativa (de ``-alto_franja`` a 0).
"""
from __future__ import annotations

MARCADOS = ("Hallazgo", "No verificable")
MAX_ZONAS = 15  # zonas precisas de un hallazgo que se marcan (las demás se describen en la evidencia)
TITULO_HALLAZGOS = "Hallazgos sin zona en la hoja:"
TITULO_NO_VERIFICABLES = "No verificables sin zona en la hoja:"


def zonas(h):
    """Recuadros (fracciones de la hoja) de un hallazgo: sus zonas precisas o, si no tiene, su zona. Solo los que están
    dentro del papel: un texto escrito fuera de la hoja no se puede señalar sobre ella."""
    salida = []
    for c in list(h.get("cajas") or [])[:MAX_ZONAS] or ([h["caja"]] if h.get("caja") else []):
        try:
            x0, y0, x1, y1 = (float(v) for v in c)
        except (TypeError, ValueError):
            continue
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        if x1 <= 0 or y1 <= 0 or x0 >= 1 or y0 >= 1:
            continue
        salida.append((max(0.0, x0), max(0.0, y0), min(1.0, x1), min(1.0, y1)))
    return salida


def de_la_hoja(hallazgos, numero, primera=False, resultados=MARCADOS):
    """Hallazgos que se marcan en la hoja ``numero``: los suyos y, en la primera hoja, los del documento completo
    (hoja 0), en el orden de la lista. ``resultados``: cuáles se marcan (el reporte, solo los «Hallazgo»; la aplicación,
    los que muestra la lista con su filtro)."""
    return sorted((h for h in hallazgos if h.get("resultado") in resultados
                   and (h.get("hoja") == numero or (primera and not h.get("hoja")))),
                  key=lambda h: h.get("numero") or 0)


def _choca(r, ocupados):
    return any(r[0] < o[2] and o[0] < r[2] and r[1] < o[3] and o[1] < r[3] for o in ocupados)


def disponer(hallazgos, ancho, alto, medir, relleno=None, separacion=None):
    """Recuadros, etiquetas y franja de los ``hallazgos`` de una hoja de ``ancho`` × ``alto`` px.

    ``medir(texto)`` → (ancho, alto) en px del texto con la letra de las etiquetas. Devuelve
    {"recuadros": [{rect, hallazgos}], "etiquetas": [{rect, hallazgo, texto, grupo (índice de su recuadro)}],
     "franja": [{rect, texto, hallazgo (None en un título)}], "alto_franja": px}.
    """
    _, alto_texto = medir("0")
    relleno = relleno if relleno is not None else max(2, round(alto_texto * 0.25))
    separacion = separacion if separacion is not None else max(2, round(alto_texto * 0.2))
    alto_etiqueta = alto_texto + 2 * relleno

    def ancho_etiqueta(texto):
        return medir(texto)[0] + 2 * relleno

    # zonas iguales (redondeadas) se agrupan: un recuadro, varias etiquetas
    grupos, sin_zona = {}, []
    for h in hallazgos:
        cajas = zonas(h)
        if not cajas:
            sin_zona.append(h)
        for c in cajas:
            clave = tuple(round(v, 3) for v in c)
            grupo = grupos.setdefault(clave, {"caja": c, "hallazgos": []})["hallazgos"]
            if not any(x is h for x in grupo):  # la misma zona dos veces en un hallazgo: una sola etiqueta
                grupo.append(h)

    # franja: primero, para que nada quede debajo de ella
    franja, y = [], separacion
    for titulo, lista in ((TITULO_HALLAZGOS, [h for h in sin_zona if h.get("resultado") == "Hallazgo"]),
                          (TITULO_NO_VERIFICABLES, [h for h in sin_zona if h.get("resultado") != "Hallazgo"])):
        if not lista:
            continue
        x = separacion
        w = medir(titulo)[0]
        franja.append({"rect": (x, y, x + w, y + alto_etiqueta), "texto": titulo, "hallazgo": None})
        x += w + 2 * separacion
        for h in lista:
            texto = str(h.get("numero", ""))
            w = ancho_etiqueta(texto)
            if x + w > ancho - separacion:  # renglón nuevo
                y += alto_etiqueta + separacion
                x = separacion
            franja.append({"rect": (x, y, x + w, y + alto_etiqueta), "texto": texto, "hallazgo": h})
            x += w + separacion
        y += alto_etiqueta + separacion
    alto_franja = y if franja else 0
    for f in franja:  # la franja va sobre la hoja: y negativa
        x0, y0, x1, y1 = f["rect"]
        f["rect"] = (x0, y0 - alto_franja, x1, y1 - alto_franja)

    recuadros, etiquetas, ocupadas = [], [], []
    orden = sorted(grupos.values(), key=lambda g: (min(h.get("numero") or 0 for h in g["hallazgos"]),
                                                   (g["caja"][2] - g["caja"][0]) * (g["caja"][3] - g["caja"][1])))
    todas = [(g["caja"][0] * ancho, g["caja"][1] * alto, g["caja"][2] * ancho, g["caja"][3] * alto) for g in orden]
    for k, g in enumerate(orden):
        x0, y0, x1, y1 = todas[k]
        # una etiqueta no tapa el recuadro de otro hallazgo, salvo el de una zona que contiene a esta (el cajetín entero
        # alrededor del número de plano): ahí adentro es donde se busca
        ajenas = [r for j, r in enumerate(todas) if j != k
                  and not (r[0] <= x0 + 1 and r[1] <= y0 + 1 and r[2] >= x1 - 1 and r[3] >= y1 - 1)]
        # «fino»: solo lo marcan hallazgos de varias zonas (cada cota sin tolerancia): se dibuja delgado y sin relleno, para
        # que quince recuadros de un mismo hallazgo no tapen la hoja
        recuadros.append({"rect": (x0, y0, x1, y1), "hallazgos": g["hallazgos"],
                          "fino": all(len(zonas(h)) > 1 for h in g["hallazgos"])})
        textos = [str(h.get("numero", "")) for h in g["hallazgos"]]
        anchos = [ancho_etiqueta(t) for t in textos]
        fila = sum(anchos) + separacion * (len(anchos) - 1)
        s = separacion
        candidatos = [(x0, y0 - alto_etiqueta - s), (x1 - fila, y0 - alto_etiqueta - s), (x0, y1 + s),
                      (x1 + s, y0), (x0 - fila - s, y0), (x0 + s, y0 + s)]
        # sin lugar en los seis: a lo largo del borde de arriba hacia la derecha y luego hacia arriba
        candidatos += [(x0 + n * (anchos[0] + s), y0 - alto_etiqueta - s) for n in range(1, 25)]
        candidatos += [(x0, y0 - (alto_etiqueta + s) * (n + 1)) for n in range(1, 12)]
        elegido = None
        for estorbos in (ocupadas + ajenas, ocupadas):  # primero sin tapar nada; si no hay lugar, sin tapar etiquetas
            for cx, cy in candidatos:
                cx = min(max(0.0, cx), max(0.0, ancho - fila))
                cy = min(max(0.0, cy), max(0.0, alto - alto_etiqueta))
                if not _choca((cx, cy, cx + fila, cy + alto_etiqueta), estorbos):
                    elegido = (cx, cy)
                    break
            if elegido:
                break
        if elegido is None:
            elegido = (min(max(0.0, candidatos[0][0]), max(0.0, ancho - fila)),
                       min(max(0.0, candidatos[0][1]), max(0.0, alto - alto_etiqueta)))
        cx, cy = elegido
        ocupadas.append((cx, cy, cx + fila, cy + alto_etiqueta))
        for h, texto, w in zip(g["hallazgos"], textos, anchos):  # «grupo»: su recuadro (el visor las ancla a él)
            etiquetas.append({"rect": (cx, cy, cx + w, cy + alto_etiqueta), "hallazgo": h, "texto": texto, "grupo": k})
            cx += w + separacion
    return {"recuadros": recuadros, "etiquetas": etiquetas, "franja": franja, "alto_franja": alto_franja}


def union(cajas):
    """Recuadro que abarca todas las ``cajas`` (None si no hay)."""
    cajas = [c for c in cajas if c]
    if not cajas:
        return None
    return (min(c[0] for c in cajas), min(c[1] for c in cajas), max(c[2] for c in cajas), max(c[3] for c in cajas))
