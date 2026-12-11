"""Partes del plano: qué se reconoció de cada una, cuánto se leyó, de dónde sale y qué puntos de la lista la verifican.

Para cada hoja se inventarían el marco y sus zonas, el cajetín, la tabla de revisiones, la lista de partes, las otras
tablas, las notas, la tolerancia general, las vistas, las cotas, los globos, los símbolos, las unidades y, si la hoja se
leyó con OCR, su orientación. Cada parte queda con:
- un estado de la lectura: «Leída» (se encontró y se leyó lo necesario para verificarla), «Leída con dudas» (faltan
  datos o la lectura viene del OCR o del detector y conviene confirmarla), «No encontrada» (no se ubicó en la hoja:
  puede faltar en el plano o no haberse reconocido) o «No aplica» (el tipo de plano no la lleva);
- su cantidad (campos, filas, notas, vistas, cotas…) y lo que no se pudo leer («faltante»);
- el origen de lo leído, porque no pesa igual (CLAUDE.md §6.5): «Escrito en el plano» (texto del PDF o del DXF tal
  como está escrito), «Extraído del CAD» (objetos del archivo de Inventor) o «Inferido» (OCR, visión o deducción: el
  número de una nota por el orden, las unidades por las cotas). Lo inferido se confirma en el plano.
El estado describe la lectura, no el cumplimiento: los puntos de la lista dicen si la parte cumple, y una parte leída
no demuestra que el plano cumpla.
"""
from __future__ import annotations

import re
from bisect import bisect_left, bisect_right
from collections import Counter

from .vision import union

ESTADOS = ["Leída", "Leída con dudas", "No encontrada", "No aplica"]
NOMBRES = {
    "marco": "Marco y zonas", "cajetin": "Cajetín", "revisiones": "Tabla de revisiones", "lista": "Lista de partes",
    "tablas": "Otras tablas", "notas": "Notas", "tolerancias": "Tolerancia general", "vistas": "Vistas", "cotas": "Cotas",
    "globos": "Globos", "simbolos": "Símbolos", "unidades": "Unidades", "orientacion": "Orientación de la hoja",
}
TIPOS_VISTA = {"vista": "vista", "seccion": "sección", "detalle": "detalle", "isometrico": "isométrico",
               "explosion": "explosión"}
SUBTIPOS_VISTA = {"planta": "planta", "elevacion": "elevación", "esquema": "esquema"}
TIPOS_TABLA = {"revisiones": "tabla de revisiones", "lista_partes": "lista de partes", "lista_planos": "lista de planos",
               "tabla": "tabla"}
CAMPOS_CAJETIN = {"numero_plano": "número", "titulo": "título", "escala": "escala", "fecha": "fecha", "hoja": "hoja",
                  "tamano": "tamaño", "dibujado": "dibujó", "disenado": "diseñó", "verificado": "verificó",
                  "revisado": "revisó", "presentado": "presentó", "aprobado": "aprobó"}
ESPERADOS_CAJETIN = ("numero_plano", "titulo", "escala", "fecha", "hoja")  # datos que todo cajetín muestra
# nombre en plural de cada clase de símbolo (simbolos.TIPOS_OBJETO tiene el singular)
NOMBRES_SIMBOLO = {"marco_gdt": "marcos GD&T", "simbolo_dato": "símbolos de dato", "soldadura": "soldaduras",
                   "linea_corte": "líneas de corte", "nota_agujero": "notas de agujero",
                   "identificador_vista": "identificadores de vista", "globo": "globos", "proyeccion": "símbolos de proyección"}
UNIDADES = {"mm": "milímetros", "in": "pulgadas"}

# Origen de lo leído (CLAUDE.md §6.5: distinguir medidas escritas, datos extraídos del CAD e inferencias)
ESCRITO = "Escrito en el plano"
CAD = "Extraído del CAD"
OCR = "Inferido (OCR)"
VISION = "Inferido (visión)"
DEDUCIDO = "Inferido (deducción)"
ORIGEN_TEXTO = {"pdf": ESCRITO, "dxf": ESCRITO, "idw": CAD, "ocr": OCR}
ORIGEN_OBJETO = {"idw": CAD, "vector": ESCRITO, "texto": ESCRITO, "celdas": ESCRITO, "detector": VISION, "imagen": VISION}

# Puntos de la lista DM que verifican cada parte: por la letra de su categoría, con excepciones por código
POR_CATEGORIA = {"A": "cajetin", "B": "cajetin", "C": "vistas", "D": "vistas", "E": "cotas", "F": "tolerancias",
                 "G": "simbolos", "H": "lista", "I": "notas", "J": "notas", "K": "notas", "L": "revisiones", "N": "notas"}
POR_CODIGO = {"A-02": "notas", "A-05": "notas", "B-02": "marco", "B-04": "tolerancias", "B-07": "revisiones",
              "E-01": "unidades", "E-02": "unidades", "F-03": "notas", "H-07": "globos", "N-04": "cajetin",
              "B-05": "simbolos"}


def parte_de(codigo):
    """Parte del plano que verifica un punto de la lista (None si es del juego o no corresponde a una parte)."""
    if codigo in POR_CODIGO:
        return POR_CODIGO[codigo]
    return POR_CATEGORIA.get((codigo or " ")[0])


def _metodo(hoja):
    if hoja.anotaciones:
        return "Objetos de Inventor (.idw)"
    if hoja.texto_vectorial:
        return "Texto vectorial del PDF"
    extra = " y segunda lectura por celdas" if hoja.lectura.get("celdas_releidas") else ""
    return "OCR de Windows" + extra


def _p(clave, estado, lectura, detalle, caja=None, cantidad=None, unidad="", origen="", faltante=(), texto_cantidad=""):
    """Una parte del inventario. ``cantidad`` y ``unidad`` dan «12 filas» (o ``texto_cantidad``, si lo leído no se cuenta:
    «milímetros»); ``faltante``: lo que no se pudo leer."""
    if cantidad is not None and not texto_cantidad:
        texto_cantidad = f"{cantidad} {unidad}".strip() if unidad else str(cantidad)
    return {"clave": clave, "parte": NOMBRES[clave], "estado": estado, "lectura": lectura, "detalle": detalle,
            "caja": list(caja) if caja else None, "cantidad": cantidad, "cantidad_texto": texto_cantidad,
            "origen": origen, "faltante": list(faltante)}


def _plural(n, singular, plural=None):
    return f"{n} {singular if n == 1 else (plural or singular + 's')}"


def clave_natural(v):
    """Orden natural de ítems, globos, notas y zonas: «2» < «10» < «24» < «24A» < «24B» < «A» (los ítems alfanuméricos
    del formato ACP 2025 van después de su número y no entre el 2 y el 3, como en el orden alfabético)."""
    return [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in re.findall(r"\d+|\D+", str(v).strip().upper())]


def _posicion(v):
    """(grupo, posición) para unir valores consecutivos: «7» → ("", 7); «C» → ("letra", 3); «24C» → ("24", 3)."""
    s = str(v).strip()
    if s.isdigit():
        return "", int(s)
    m = re.fullmatch(r"(\d*)([A-Za-z])", s)
    return (m.group(1) or "letra", ord(m.group(2).upper())) if m else None


def serie(valores):
    """«A-F», «1-8», «1-3, 5», «24A-24H»: valores consecutivos (números, letras o un número con su letra) unidos con
    guion, en orden natural y sin repetir."""
    orden = sorted({str(v).strip() for v in valores if str(v).strip()}, key=clave_natural)
    if not orden:
        return ""
    tramos, actual = [], [orden[0]]
    for v in orden[1:]:
        a, b = _posicion(actual[-1]), _posicion(v)
        if a and b and a[0] == b[0] and b[1] == a[1] + 1:
            actual.append(v)
        else:
            tramos.append(actual)
            actual = [v]
    tramos.append(actual)
    return ", ".join(f"{t[0]}-{t[-1]}" if len(t) > 2 else ", ".join(t) for t in tramos)


def lista_numeros(valores):
    """«1-33 (repetidos: 9, 23)»: números de ítem o de globo en serie y los que aparecen más de una vez (un globo
    repetido es normal en otra vista, pero conviene verlo)."""
    conteo = Counter(str(v).strip() for v in valores if str(v).strip())
    repetidos = [f"{v} ×{n}" if n > 2 else v for v, n in sorted(conteo.items(), key=lambda x: clave_natural(x[0])) if n > 1]
    return serie(conteo) + (f" (repetidos: {', '.join(repetidos)})" if repetidos else "")


def razon(e):
    """Escala como razón a partir de su factor: 0.0625 → «1:16», 2 → «2:1» (la escala arquitectónica «3/4"=1'» es 1:16)."""
    try:
        e = float(e)
    except (TypeError, ValueError):
        return ""
    if e <= 0:
        return ""
    if e >= 1:
        return f"{e:g}:1" if abs(e - round(e)) < 1e-6 else f"{e:.3g}:1"
    inv = 1 / e
    return f"1:{round(inv):g}" if abs(inv - round(inv)) < 0.02 else f"1:{inv:.3g}"


def escala_equivalente(v):
    """Razón de la escala escrita en el título de una vista cuando no está escrita como razón («3/4"=1'» → «1:16»,
    «1/4"=1"» → «1:4»): la conversión es exacta, así que vale lo mismo que lo escrito. "" si ya es una razón o no hay."""
    equivale = razon(v.get("escala_declarada"))
    escrita = re.sub(r"\s+", "", str(v.get("escala_texto") or "")).upper()
    if not equivale or re.sub(r"^(?:ESCALA|SCALE):?", "", escrita) == equivale:  # «SCALE: 1:16» ya es la razón
        return ""
    return equivale


# ------------------------------------------------------------------ origen de lo leído
def origen_hoja(hoja):
    """Origen de los textos de la hoja en general: objetos de Inventor, texto del PDF u OCR."""
    if hoja.anotaciones:
        return CAD
    return ESCRITO if hoja.texto_vectorial else OCR


def de_textos(origenes):
    """Origen de un dato según el origen de sus textos (pdf, idw, ocr). Con un tercio o más de OCR es inferido: un
    carácter mal leído cambia el dato."""
    origenes = [o for o in origenes if o]
    if not origenes:
        return ""
    if sum(1 for o in origenes if o == "ocr") * 3 >= len(origenes):
        return OCR
    return Counter(ORIGEN_TEXTO.get(o, ESCRITO) for o in origenes).most_common(1)[0][0]


def resumen_origen(origenes):
    """«Escrito en el plano» o, si hay varios, «Escrito en el plano (12); Inferido (OCR) (3)»."""
    conteo = Counter(o for o in origenes if o)
    if not conteo:
        return ""
    if len(conteo) == 1:
        return next(iter(conteo))
    return "; ".join(f"{o} ({n})" for o, n in conteo.most_common())


class Origenes:
    """Origen de los textos de una hoja por zona (índice por la coordenada x para no recorrer todos los textos)."""

    def __init__(self, hoja):
        self.textos = sorted((t for t in hoja.textos if not t.fuera), key=lambda t: t.cx)
        self.xs = [t.cx for t in self.textos]
        self.base = origen_hoja(hoja)

    def de_caja(self, caja, margen=0.002):
        if not caja:
            return self.base
        x0, y0, x1, y1 = caja[0] - margen, caja[1] - margen, caja[2] + margen, caja[3] + margen
        i, j = bisect_left(self.xs, x0), bisect_right(self.xs, x1)
        return de_textos([t.origen for t in self.textos[i:j] if y0 <= t.cy <= y1]) or self.base


def origen_campo(hoja, d, idx=None):
    """(origen, cómo) de un campo del cajetín: «cómo» explica una lectura que no es la de una etiqueta con su valor."""
    if not d.get("valor"):
        return "", ""
    if d.get("firma"):
        return VISION, "tinta de firma junto a la etiqueta; el nombre no se lee"
    origen = (idx or Origenes(hoja)).de_caja(d.get("caja"))
    como = []
    if d.get("sin_etiqueta"):
        como.append("sin etiqueta: el campo se dedujo por su forma y posición en el cajetín")
    if isinstance(d.get("origen"), str) and d["origen"]:
        como.append(f"tomado de la {d['origen']}" if d["origen"].startswith("tabla") else d["origen"])
    if len(d.get("valores") or []) > 1:
        como.append(f"{len(d['valores'])} nombres en el mismo campo")
    return origen, "; ".join(como)


def zonas_de(hoja, idx=None):
    """(letras, números, origen) de los rótulos de zona del marco, con la misma lectura que B-02 (marco.rotulos_zona)."""
    from . import marco  # evita cargar la lectura del marco al importar el inventario
    try:
        letras, numeros = marco.rotulos_zona(hoja)
    except Exception:  # una hoja que no se puede procesar no debe detener el inventario
        letras, numeros = set(), set()
    lectura = hoja.lectura or {}
    por_imagen = {x for k in ("letras", "numeros") for x in (lectura.get("zonas_imagen") or {}).get(k, [])}
    por_trazos = {x for k in ("letras", "numeros") for x in (lectura.get("zonas_trazos") or {}).get(k, [])}
    base = (idx or Origenes(hoja)).base
    origenes = [OCR if x in por_imagen else "Inferido (forma de los trazos)" if x in por_trazos else base
                for x in list(letras) + list(numeros)]
    return sorted(letras), sorted(numeros, key=int), resumen_origen(origenes)


def revisiones(hoja):
    """Revisiones de la hoja con sus responsables: [{revision, fecha, descripcion, responsables, caja}].

    Los responsables vienen de hoja.revisiones o, si no los trae, de la fila de la tabla de revisiones (tablas.py los
    lee en «_responsables»: uno por renglón de cada celda de personas)."""
    tabla = next((t for t in hoja.tablas if t.get("tipo") == "revisiones"), None)
    filas = (tabla or {}).get("filas", [])
    salida = []
    for i, r in enumerate(hoja.revisiones):
        responsables = r.get("responsables")
        if responsables is None:
            fila = next((f for f in filas if f.get("_caja") and r.get("caja") and list(f["_caja"]) == list(r["caja"])), None)
            if fila is None and len(filas) == len(hoja.revisiones):
                fila = filas[i]
            responsables = (fila or {}).get("_responsables") or []
        if isinstance(responsables, str):
            responsables = [x.strip() for x in re.split(r"[,;/]", responsables) if x.strip()]
        salida.append(dict(r, revision=r.get("revision", ""), fecha=r.get("fecha", ""), descripcion=r.get("descripcion", ""),
                           responsables=[str(x) for x in responsables], caja=r.get("caja")))
    return salida


def unidades_de(hoja, unidad=None, origen=""):
    """(unidad, origen) del plano: la del análisis (``unidad``, con su origen si se conoce) o la de unidades.py."""
    from .unidades import unidades_y_origen
    if unidad and origen:
        return unidad, origen
    calculada, de_donde = unidades_y_origen(hoja)
    if not unidad:
        return calculada, de_donde
    return unidad, de_donde if calculada == unidad else origen


def segun(origen):
    """«según la nota de unidades», «según la unidad de las cotas» (los orígenes de unidades.py son femeninos)."""
    return f"según la {origen}" if origen else ""


def origen_unidades(hoja, origen):
    """Origen de las unidades según de dónde salen: la nota o la escala gráfica están escritas; lo demás se deduce."""
    if not origen:
        return ""
    if "geometr" in origen:
        return CAD
    if origen in ("nota de unidades", "escala gráfica"):
        return origen_hoja(hoja)
    return DEDUCIDO


# ------------------------------------------------------------------ inventario
def inventario(hoja, tipo_plano="", hallazgos=(), unidades=None, zonas=None):
    """Partes de una hoja: [{clave, parte, estado, lectura, detalle, caja, cantidad, cantidad_texto, origen, faltante,
    puntos}]. ``hallazgos``: resultados de la hoja; ``unidades``: (unidad, origen) y ``zonas``: (letras, números, origen)
    del análisis, si ya se conocen."""
    escaneo = not hoja.texto_vectorial
    metodo = _metodo(hoja)
    idx = Origenes(hoja)
    b02 = next((h for h in hallazgos if _campo(h, "criterio_codigo") == "B-02"), None)
    salida = [_marco(hoja, escaneo, b02, idx, zonas), _cajetin(hoja, metodo, escaneo, idx), _revisiones(hoja, metodo, idx),
              _lista(hoja, metodo, tipo_plano, idx)]
    otras = _tablas(hoja, metodo, idx)
    if otras:  # no todos los planos llevan otras tablas: solo se listan si hay
        salida.append(otras)
    salida += [_notas(hoja, metodo, idx), _tolerancias(hoja, metodo, idx), _vistas(hoja, metodo, idx),
               _cotas(hoja, metodo, escaneo, idx), _globos(hoja, tipo_plano, idx), _simbolos(hoja, idx),
               _unidades(hoja, *(unidades or (None, "")))]
    if "orientacion" in (hoja.lectura or {}):  # solo las hojas que se leyeron con OCR buscan su orientación
        salida.append(_orientacion(hoja))
    for parte in salida:
        puntos = [h for h in hallazgos if parte_de(_campo(h, "criterio_codigo")) == parte["clave"]]
        parte["puntos"] = resumen_puntos(puntos)
    return salida


def _campo(h, clave):
    return h.get(clave) if isinstance(h, dict) else getattr(h, clave, None)


def resumen_puntos(puntos):
    """«B-03 Hallazgo · B-06 Cumple …» ordenado: primero hallazgos, luego no verificables y cumple."""
    orden = {"Hallazgo": 0, "No verificable": 1, "Cumple": 2, "No aplica": 3}
    vistos = {}
    for h in puntos:
        codigo, resultado = _campo(h, "criterio_codigo"), _campo(h, "resultado")
        if codigo not in vistos or orden.get(resultado, 9) < orden.get(vistos[codigo], 9):
            vistos[codigo] = resultado
    return " · ".join(f"{c} {r}" for c, r in sorted(vistos.items(), key=lambda x: (orden.get(x[1], 9), x[0]))
                      if r != "No aplica")


# ------------------------------------------------------------------ cada parte
def _marco(hoja, escaneo, b02=None, idx=None, zonas=None):
    letras, numeros, origen = zonas or zonas_de(hoja, idx)
    cantidad = len(letras) + len(numeros)
    if not hoja.marco and not cantidad:
        return _p("marco", "No encontrada", "Imagen de la hoja", "No se ubicó el marco de la hoja ni rótulos de zona.",
                  faltante=["no se leyó el marco ni sus rótulos de zona"])
    rotulos = (f"letras {serie(letras) or 'ninguna'} y números {serie(numeros) or 'ninguno'}")
    detalle = ("Marco ubicado. " if hoja.marco else "") + f"Rótulos de zona leídos: {rotulos}."
    faltante = []
    if not letras and not numeros:
        faltante.append("no se leyeron rótulos de zona en el margen")
    elif not letras or not numeros:
        faltante.append("rótulos de zona sin " + ("letras" if not letras else "números"))
    if not escaneo:  # texto vectorial: el margen sin rótulos se lee con certeza (B-02 dice si faltan)
        if b02 and _campo(b02, "resultado") == "Hallazgo" and not cantidad:
            detalle = ("Marco ubicado. " if hoja.marco else "") + "El margen no tiene rótulos de zona (letras y números)."
            faltante = []
        return _p("marco", "Leída", "Imagen de la hoja y texto", detalle, hoja.marco, cantidad, "rótulos de zona",
                  origen, faltante)
    if not letras and not numeros:
        detalle = "Marco ubicado. No se leyeron rótulos de zona en el margen (pueden faltar o no haberse leído con OCR)."
    estado = "Leída" if len(letras) >= 2 and len(numeros) >= 2 else "Leída con dudas"
    return _p("marco", estado, "Líneas de la imagen y OCR de los rótulos del margen", detalle, hoja.marco, cantidad,
              "rótulos de zona", origen, faltante)


def _cajetin(hoja, metodo, escaneo, idx=None):
    d = hoja.datos_rotulo
    leidos, origenes = [], []
    for k, n in CAMPOS_CAJETIN.items():
        v = d.get(k) or {}
        if not v.get("valor"):
            continue
        otros = [x for x in (v.get("valores") or []) if x and x != v["valor"]]
        leidos.append(f"{n} «{v['valor']}»" + (f" (también {', '.join(f'«{x}»' for x in otros)})" if otros else ""))
        origenes.append(origen_campo(hoja, v, idx)[0])
    vacios = [n for k, n in CAMPOS_CAJETIN.items() if k in d and not d[k].get("valor")]
    firmas = [n for k, n in CAMPOS_CAJETIN.items() if d.get(k, {}).get("firma")]
    sin_etiqueta = [n for k, n in CAMPOS_CAJETIN.items() if d.get(k, {}).get("valor") and d[k].get("sin_etiqueta")]
    faltan = [CAMPOS_CAJETIN[k] for k in ESPERADOS_CAJETIN if k not in d]
    cantidad = sum(1 for v in d.values() if v.get("valor"))
    if not hoja.rotulo and not leidos:
        return _p("cajetin", "No encontrada", metodo, "No se ubicó el cajetín ni sus campos.", cantidad=0, unidad="campos",
                  faltante=["no se leyó el cajetín"])
    detalle = "Campos leídos: " + ("; ".join(leidos) if leidos else "ninguno") + "."
    if vacios:
        detalle += " Etiqueta sin valor legible: " + ", ".join(vacios) + "."
    if firmas:
        detalle += " Con firma manuscrita (no se lee el nombre): " + ", ".join(firmas) + "."
    if sin_etiqueta:
        detalle += " Sin etiqueta (campo deducido por su posición): " + ", ".join(sin_etiqueta) + "."
    faltante = ([f"etiqueta sin valor: {', '.join(vacios)}"] if vacios else []) + \
        ([f"no se encontró: {', '.join(faltan)}"] if faltan else [])
    completo = d.get("numero_plano", {}).get("valor") and d.get("titulo", {}).get("valor")
    estado = "Leída" if completo and not vacios and not escaneo else "Leída con dudas"
    caja = hoja.rotulo or union([v.get("caja") for v in d.values() if v.get("caja")])
    return _p("cajetin", estado, metodo, detalle, caja, cantidad, "campo" if cantidad == 1 else "campos",
              resumen_origen(origenes), faltante)


def _revisiones(hoja, metodo, idx=None):
    t = next((x for x in hoja.tablas if x["tipo"] == "revisiones"), None)
    if not t:
        return _p("revisiones", "No encontrada", metodo, "No se encontró la tabla de revisiones (encabezado Rev. y Descripción).",
                  cantidad=0, unidad="revisiones", faltante=["no se leyó la tabla de revisiones"])
    filas = revisiones(hoja) or [{"revision": f.get("revision", ""), "fecha": f.get("fecha", ""),
                                  "descripcion": f.get("descripcion", ""), "responsables": f.get("_responsables") or [],
                                  "caja": f.get("_caja")} for f in t.get("filas", [])]
    textos = []
    for r in filas:
        datos = ", ".join(x for x in (r["fecha"], r["descripcion"]) if x)
        if r["responsables"]:
            datos += ("; " if datos else "") + "responsables " + ", ".join(r["responsables"])
        textos.append(f"{r['revision'] or '?'}" + (f" ({datos})" if datos else ""))
    detalle = f"Columnas: {', '.join(t['columnas'])}. " + (f"{_plural(len(filas), 'revisión', 'revisiones')}: {'; '.join(textos)}."
                                                           if filas else "Sin revisiones registradas.")
    # los responsables solo se esperan si la tabla tiene columnas de personas (Designed/Checked, Dibujado, Aprobado)
    personas = {"disenado", "dibujado", "verificado", "revisado", "presentado", "aprobado"} & set(t.get("claves", []))
    faltante = []
    for r in filas:
        sin = [nombre for nombre, valor in (("fecha", r["fecha"]), ("descripción", r["descripcion"]),
                                            ("responsables", r["responsables"] or not personas)) if not valor]
        if sin:
            faltante.append(f"revisión {r['revision'] or '?'} sin {', '.join(sin)}")
    dudas = any(k.startswith("sin_titulo") for k in t["claves"])
    idx = idx or Origenes(hoja)
    origen = resumen_origen([idx.de_caja(r.get("caja")) for r in filas]) or idx.de_caja(t.get("caja"))
    return _p("revisiones", "Leída con dudas" if dudas else "Leída", metodo, detalle, t.get("caja"), len(filas),
              "revisión" if len(filas) == 1 else "revisiones", origen, faltante)


def _lista(hoja, metodo, tipo_plano, idx=None):
    listas = [x for x in hoja.tablas if x["tipo"] == "lista_partes"]
    if not listas:
        if tipo_plano and tipo_plano not in ("E", "H"):
            return _p("lista", "No aplica", metodo, "El tipo de plano no lleva lista de partes.")
        return _p("lista", "No encontrada", metodo, "No se encontró una lista de partes (encabezados Ítem, Cant., Componente, Descripción).",
                  cantidad=0, unidad="filas", faltante=["no se leyó una lista de partes"])
    filas = [f for t in listas for f in t["filas"]]
    items = [f.get("item") for f in filas if f.get("item")]
    sin_item = sum(1 for f in filas if f.get("_sin_item"))
    sin_titulo = sum(1 for t in listas for k in t["claves"] if k.startswith("sin_titulo"))
    # ítems en orden natural y en serie («1-33», «24A-24J», «6, 6A, 6B»): una lista de 30 a 40 ítems se lee de un vistazo
    detalle = f"{_plural(len(listas), 'lista')}, {_plural(len(filas), 'fila')}; ítems leídos: {lista_numeros(items) or 'ninguno'}."
    faltante = []
    if sin_item:
        detalle += f" {_plural(sin_item, 'fila')} sin número de ítem legible."
        faltante.append(f"{_plural(sin_item, 'fila')} sin número de ítem")
    # la cantidad solo se espera si la lista tiene esa columna
    sin_cantidad = [f.get("item") or "?" for t in listas if "cantidad" in t.get("claves", [])
                    for f in t["filas"] if not str(f.get("cantidad") or "").strip()]
    if sin_cantidad:
        detalle += f" Sin cantidad legible: {serie(sin_cantidad)}."
        faltante.append(f"{_plural(len(sin_cantidad), 'fila')} sin cantidad ({serie(sin_cantidad)})")
    if sin_titulo:
        detalle += f" {_plural(sin_titulo, 'columna')} con el encabezado sin leer."
        faltante.append(f"{_plural(sin_titulo, 'columna')} sin encabezado")
    titulo = next((t.get("titulo") for t in listas if t.get("titulo")), "")
    if titulo:
        detalle += f" Título: «{titulo}»."
    estado = "Leída con dudas" if sin_item or sin_titulo or sin_cantidad else "Leída"
    idx = idx or Origenes(hoja)
    origen = resumen_origen([idx.de_caja(f.get("_caja")) for f in filas]) or idx.de_caja(listas[0].get("caja"))
    return _p("lista", estado, metodo, detalle, union([t.get("caja") for t in listas]), len(filas),
              "fila" if len(filas) == 1 else "filas", origen, faltante)


def _tablas(hoja, metodo, idx=None):
    """Tablas que no son la de revisiones ni la lista de partes (lista de planos, tablas de valores, leyendas)."""
    otras = [x for x in hoja.tablas if x["tipo"] not in ("revisiones", "lista_partes")]
    if not otras:
        return None
    idx = idx or Origenes(hoja)
    textos, faltante = [], []
    for t in otras:
        nombre = t.get("titulo") or TIPOS_TABLA.get(t["tipo"], t["tipo"])
        textos.append(f"«{nombre}» ({TIPOS_TABLA.get(t['tipo'], t['tipo'])}, {_plural(len(t.get('filas', [])), 'fila')}, "
                      f"{_plural(len(t.get('columnas', [])), 'columna')}: {', '.join(t.get('columnas', [])[:8])})")
        sin_titulo = sum(1 for k in t.get("claves", []) if str(k).startswith("sin_titulo"))
        if sin_titulo:
            faltante.append(f"«{nombre}»: {_plural(sin_titulo, 'columna')} sin encabezado")
    filas = sum(len(t.get("filas", [])) for t in otras)
    detalle = f"{_plural(len(otras), 'tabla')}, {_plural(filas, 'fila')}: " + "; ".join(textos) + "."
    return _p("tablas", "Leída con dudas" if faltante else "Leída", metodo, detalle, union([t.get("caja") for t in otras]),
              len(otras), "tabla" if len(otras) == 1 else "tablas", resumen_origen([idx.de_caja(t.get("caja")) for t in otras]),
              faltante)


def _notas(hoja, metodo, idx=None):
    bloques = [n for n in hoja.notas if not (n.get("caja") and n["caja"][0] >= 1.0)]
    if not bloques:
        return _p("notas", "No encontrada", metodo, "No se encontró un bloque de notas con su encabezado (Notas generales).",
                  cantidad=0, unidad="notas", faltante=["no se leyó un bloque de notas"])
    idx = idx or Origenes(hoja)
    partes, faltante, origenes = [], [], []
    total = subtotal = 0
    for n in bloques:
        numeros = [i["numero"] for i in n["items"]]
        subnotas = [s["numero"] for i in n["items"] for s in i.get("subnotas", [])]
        inferidas = [i["numero"] for i in n["items"] if i.get("inferido")]
        total += len(numeros)
        subtotal += len(subnotas)
        texto = f"«{n['titulo']}»: {_plural(len(numeros), 'nota')}" + (f" ({serie(map(str, numeros))})" if numeros else "")
        if subnotas:
            texto += f" y {_plural(len(subnotas), 'subnota')} ({', '.join(map(str, subnotas[:12]))}{' …' if len(subnotas) > 12 else ''})"
        partes.append(texto)
        if inferidas:
            partes.append(f"el número de la nota {', '.join(map(str, inferidas))} no se leyó y se dedujo por el orden")
            faltante.append(f"número de la nota {', '.join(map(str, inferidas))} sin leer (deducido por el orden)")
        for i in n["items"]:
            origenes.append(DEDUCIDO if i.get("inferido") else idx.de_caja(i.get("caja")))
            origenes += [idx.de_caja(s.get("caja")) for s in i.get("subnotas", [])]
    unidad = ("nota" if total == 1 else "notas") + (f" y {_plural(subtotal, 'subnota')}" if subtotal else "")
    return _p("notas", "Leída con dudas" if faltante else "Leída", metodo, "; ".join(partes) + ".",
              union([n.get("caja") for n in bloques]), total, unidad, resumen_origen(origenes), faltante)


def _tolerancias(hoja, metodo, idx=None):
    t = hoja.tolerancias
    if not t:
        return _p("tolerancias", "No encontrada", metodo, "No se encontró la tolerancia general (bloque de tolerancias o ISO 2768).",
                  faltante=["no se leyó la tolerancia general"])
    partes = [f"{k} decimal(es) ±{v}" for k, v in sorted(t.get("decimales", {}).items())]
    if t.get("fracciones"):
        partes.append(f"fracciones ±{t['fracciones']}")
    if t.get("angulos"):
        partes.append(f"ángulos ±{t['angulos']}")
    if t.get("iso2768"):
        partes.append(f"ISO 2768-{t['iso2768']}")
    elif "2768" in t.get("texto", ""):
        partes.append("ISO 2768 (clase sin leer)")
    dudas = "2768" in t.get("texto", "") and not t.get("iso2768")
    return _p("tolerancias", "Leída con dudas" if dudas else "Leída", metodo,
              f"«{t.get('texto', '')[:120]}»" + (": " + ", ".join(partes) if partes else "") + ".", t.get("caja"), 1, "bloque",
              (idx or Origenes(hoja)).de_caja(t.get("caja")), ["clase de ISO 2768 sin leer"] if dudas else [])


def nombre_vista(v):
    return (v.get("etiqueta") or [v.get("nombre", "")])[0]


# número de pieza (ítem de la lista) delante del título de una vista, seguido de punto: «24C. BASE DEL CILINDRO»,
# «6A. y 7A. POSTE», «2. BARANDAL CORTO» (formato ACP 2025 e Inventor). Sin el punto no cuenta: «2 X ⌀12», «3 TON».
_PIEZA = r"\d{1,3}[A-Z]{0,2}"
PIEZAS_EN_TITULO = re.compile(rf"^\s*({_PIEZA}\.(?:\s*(?:,|Y|E|AND|&)\s*{_PIEZA}\.)*)\s+[A-Z]")


def pieza_de_vista(v):
    """Pieza o piezas que muestra una vista según el número escrito delante de su título («24C. BASE DEL CILINDRO» →
    «24C»; «6A. y 7A. POSTE» → «6A y 7A»), o "". Lo dice el título: no se deduce de nada más."""
    from .documento import normalizar
    m = PIEZAS_EN_TITULO.match(normalizar(str(nombre_vista(v) or "")))
    return " y ".join(re.findall(_PIEZA, m.group(1))) if m else ""


def numero_vista(v):
    """Lo que identifica una vista: la letra o el número de su título o su círculo («A», «3») y, si el título empieza
    con el número de la pieza que muestra y no es el mismo, esa pieza («24C», «C · pieza 24C»)."""
    ident = str(v.get("identificador") or "")
    pieza = v["pieza"] if "pieza" in v else pieza_de_vista(v)  # análisis anteriores: del título guardado
    if pieza and pieza != ident:
        return f"{ident} · pieza {pieza}" if ident else pieza
    return ident


def tipo_vista(v):
    """«sección», «vista (planta)»: el tipo con la clase que dice el título."""
    tipo = TIPOS_VISTA.get(v.get("tipo", "vista"), v.get("tipo", "vista"))
    sub = SUBTIPOS_VISTA.get(v.get("subtipo") or "", v.get("subtipo") or "")
    return f"{tipo} ({sub})" if sub else tipo


def origen_vista(v, idx):
    if v.get("origen") == "idw":
        return CAD
    return idx.de_caja(v.get("caja_etiqueta") or v.get("caja"))


def _vistas(hoja, metodo, idx=None):
    vs = [v for v in hoja.vistas if not v.get("fuera")]
    if not vs:
        return _p("vistas", "No encontrada", metodo, "No se reconoció ninguna vista (título con su escala).", cantidad=0,
                  unidad="vistas", faltante=["no se reconoció ninguna vista"])
    idx = idx or Origenes(hoja)
    tipos = Counter(tipo_vista(v) for v in vs)
    nombres = []
    for v in vs:
        escala = v.get("escala_texto") or ""
        if escala == "(ilegible)":  # sin paréntesis dobles: «VISTA LATERAL (escala ilegible)»
            escala = "escala ilegible"
        elif escala and escala_equivalente(v):  # «3/4"=1' = 1:16»: la escala arquitectónica con su razón
            escala += f" = {escala_equivalente(v)}"
        datos = [x for x in (f"n.º {numero_vista(v)}" if numero_vista(v) else "",
                             f"ref. {v['referencia']}" if v.get("referencia") else "", escala) if x]
        nombres.append(nombre_vista(v) + (f" ({'; '.join(datos)})" if datos else ""))
    ilegibles = [nombre_vista(v) for v in vs if v.get("escala_texto") == "(ilegible)"]
    sin_escala = [nombre_vista(v) for v in vs if not v.get("escala_texto") and not v.get("sin_escala")]
    detalle = f"{_plural(len(vs), 'vista')} ({', '.join(f'{n} {t}' for t, n in tipos.items())}): {'; '.join(nombres[:12])}" + \
        (f" y {len(nombres) - 12} más" if len(nombres) > 12 else "") + "."
    faltante = []
    if sin_escala:
        detalle += f" Sin escala: {', '.join(sin_escala)}."
        faltante.append(f"sin escala: {', '.join(sin_escala)}")
    if ilegibles:
        detalle += f" Escala ilegible: {', '.join(ilegibles)}."
        faltante.append(f"escala ilegible: {', '.join(ilegibles)}")
    # la razón se dedujo de una lectura dudosa del OCR («SCALE: 1.100» → 1:100): se confirma en el plano
    inferidas = [nombre_vista(v) for v in vs if v.get("escala_inferida")]
    if inferidas:
        detalle += f" Escala deducida de una lectura dudosa del OCR: {', '.join(inferidas)}."
    lectura = metodo if hoja.anotaciones else metodo + " (vistas reconocidas por su título)"
    return _p("vistas", "Leída con dudas" if ilegibles or inferidas else "Leída", lectura, detalle,
              union([v.get("caja") or v.get("caja_etiqueta") for v in vs]), len(vs), "vista" if len(vs) == 1 else "vistas",
              resumen_origen([origen_vista(v, idx) for v in vs]), faltante)


def origen_cota(hoja, c, idx):
    if hoja.anotaciones:
        return CAD
    return idx.de_caja(c.get("caja"))


def _cotas(hoja, metodo, escaneo, idx=None):
    if not hoja.cotas:
        return _p("cotas", "No encontrada", metodo, "No se reconocieron cotas.", cantidad=0, unidad="cotas",
                  faltante=["no se reconocieron cotas"])
    idx = idx or Origenes(hoja)
    muestra = ", ".join(c["texto"] for c in hoja.cotas[:10]) + (" …" if len(hoja.cotas) > 10 else "")
    detalle = f"{_plural(len(hoja.cotas), 'cota')}: {muestra}."
    con_tol = sum(1 for c in hoja.cotas if c["tol_sup"] or c.get("limites"))
    if con_tol:
        detalle += f" {con_tol} con tolerancia propia."
    dibujo = [(c.get("geometria") or {}).get("estado") for c in hoja.cotas]
    if "coincide" in dibujo or "distinta" in dibujo:
        detalle += (f" Comparadas con lo dibujado: {dibujo.count('coincide')} coinciden, {dibujo.count('distinta')} no coinciden"
                    f" y {dibujo.count('no_medible')} no se comparan (radios, ángulos, notas o cotas con una flecha).")
    if escaneo:
        girados = hoja.lectura.get("textos_girados", 0)
        detalle += (" Son textos con forma de cota leídos con OCR" + (f" ({girados} verticales, leídos con la hoja girada)" if girados else "")
                    + "; la aplicación no mide sobre la imagen.")
    return _p("cotas", "Leída con dudas" if escaneo else "Leída", metodo, detalle, cantidad=len(hoja.cotas),
              unidad="cota" if len(hoja.cotas) == 1 else "cotas",
              origen=resumen_origen([origen_cota(hoja, c, idx) for c in hoja.cotas]))


def origen_globo(g, idx):
    if g.get("origen") in ORIGEN_OBJETO and g.get("origen") != "vector":
        return ORIGEN_OBJETO[g["origen"]]
    return idx.de_caja(g.get("caja"))


# número de ítem dentro de un globo: «7», «24A», «6B», «A1» (formato ACP 2025: ítems alfanuméricos)
NUMERO_GLOBO = r"[A-Z]{0,2}\d{1,3}[A-Z]{0,2}"


def numero_de_globo(s):
    """Número escrito dentro de un globo del detector («24A»: el texto del PDF o del OCR que cae en su círculo), o "" si
    lo que tiene dentro no parece un número de ítem."""
    for x in str(s.get("texto") or "").split():
        x = x.strip(".,;:()")
        if re.fullmatch(NUMERO_GLOBO, x.upper()):
            return x
    return ""


def globo_en_lista(s, globos, margen=0.004):
    """Un globo del detector que ya está entre los globos leídos: el centro de uno cae en la caja del otro."""
    c = s.get("caja")
    if not c:
        return False
    cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
    for g in globos:
        k = g.get("caja")
        if not k:
            continue
        gx, gy = (k[0] + k[2]) / 2, (k[1] + k[3]) / 2
        if (k[0] - margen <= cx <= k[2] + margen and k[1] - margen <= cy <= k[3] + margen) or \
                (c[0] - margen <= gx <= c[2] + margen and c[1] - margen <= gy <= c[3] + margen):
            return True
    return False


def globos_del_detector(hoja, tipo_plano=""):
    """Globos que ubicó el detector y que no están entre los leídos (hoja.globos), con el número escrito dentro o "":
    [(símbolo, número)]. En un PDF vectorial el detector encuentra globos que la lectura de círculos no ve (el óvalo de
    «24G»); su número es texto del archivo, pero que sea un globo lo dice la visión. Fuera de un ensamble no cuentan:
    un círculo sin número es otro símbolo (válvula, manómetro en un hidráulico)."""
    if hoja.anotaciones or (tipo_plano and tipo_plano != "E"):
        return []
    # en un escaneo el número dentro del círculo ya pasó por la lectura de globos (globos_detectados): si quedó fuera de
    # hoja.globos, lo que leyó el OCR ahí no es un número de ítem confiable
    return [(s, numero_de_globo(s) if hoja.texto_vectorial else "") for s in hoja.simbolos
            if s["tipo"] == "globo" and s.get("origen") == "detector" and not globo_en_lista(s, hoja.globos)]


def _globos(hoja, tipo_plano, idx=None):
    sueltos = globos_del_detector(hoja, tipo_plano)
    if not hoja.globos and not sueltos:
        if tipo_plano and tipo_plano != "E":
            return _p("globos", "No aplica", "—", "El tipo de plano no lleva globos.")
        return _p("globos", "No encontrada", "—", "No se encontraron globos.", cantidad=0, unidad="globos",
                  faltante=["no se encontraron globos"])
    idx = idx or Origenes(hoja)
    numeros = [g["numero"] for g in hoja.globos]
    con_ref = [f"{g['numero']} ({g['referencia']})" for g in hoja.globos if g.get("referencia")]
    origenes = [origen_globo(g, idx) for g in hoja.globos] + [VISION] * len(sueltos)
    if hoja.anotaciones:
        detalle = f"{_plural(len(hoja.globos), 'globo')}: {lista_numeros(numeros)}."
        if con_ref:
            detalle += f" Con plano de referencia: {', '.join(con_ref)}."
        return _p("globos", "Leída", "Objetos de Inventor (.idw)", detalle, union([g["caja"] for g in hoja.globos]),
                  len(hoja.globos), "globo" if len(hoja.globos) == 1 else "globos", resumen_origen(origenes))
    del_detector = [n for _, n in sueltos if n]
    sin_numero = sum(1 for _, n in sueltos if not n)
    total = len(hoja.globos) + len(sueltos)
    detalle = f"{_plural(total, 'globo')}; números leídos: {lista_numeros(numeros) or 'ninguno'}"
    if del_detector:
        detalle += f"; ubicados por el detector, con el número escrito dentro: {lista_numeros(del_detector)}"
    detalle += "."
    if con_ref:
        detalle += f" Con plano de referencia: {', '.join(con_ref)}."
    faltante = []
    if sin_numero:
        detalle += f" {sin_numero} sin número legible."
        faltante.append(f"{_plural(sin_numero, 'globo')} sin número legible")
    # con el detector (globos sueltos o leídos con OCR dentro del círculo) la lectura se confirma en el plano
    por_detector = bool(sueltos) or any(g.get("origen") == "detector" for g in hoja.globos)
    if not hoja.texto_vectorial:
        lectura = "Detector de símbolos y OCR del interior del globo"
    else:
        lectura = "Círculos del PDF y su texto" + (" y detector de símbolos" if sueltos else "")
    return _p("globos", "Leída con dudas" if por_detector else "Leída", lectura, detalle,
              union([s["caja"] for s, _ in sueltos] + [g["caja"] for g in hoja.globos]), total,
              "globo" if total == 1 else "globos", resumen_origen(origenes) or VISION, faltante)


def nombre_simbolo(tipo, n=2):
    """Nombre legible de una clase de símbolo («identificador_vista» → «identificadores de vista»)."""
    from .simbolos import TIPOS_OBJETO
    if n == 1:
        nombre = TIPOS_OBJETO.get(tipo) or {"proyeccion": "símbolo de proyección"}.get(tipo) or tipo.replace("_", " ")
        return nombre.lower().replace("gd&t", "GD&T")
    return NOMBRES_SIMBOLO.get(tipo) or tipo.replace("_", " ")


def origen_simbolo(s, idx=None):
    """Origen de un símbolo. Uno reconocido por su texto («THIRD ANGLE PROJECTION», «-A-») tiene el origen de ese texto:
    en una hoja leída con OCR es inferido, no escrito."""
    if s.get("origen") in ("texto", "vector") and idx is not None and idx.base == OCR:
        return idx.de_caja(s.get("caja")) if s.get("origen") == "texto" else VISION
    return ORIGEN_OBJETO.get(s.get("origen"), VISION if s.get("origen") else "")


def _simbolos(hoja, idx=None):
    proy = next((s for s in hoja.simbolos if s["tipo"] == "proyeccion"), None)
    conteo = Counter(s["tipo"] for s in hoja.simbolos if s["tipo"] not in ("proyeccion", "globo"))
    partes = []
    if proy:
        partes.append(f"proyección en {proy.get('angulo') or 'ángulo no determinado'} ángulo ({proy.get('origen')})")
    partes += [f"{n} {nombre_simbolo(t, n)}" for t, n in conteo.items()]
    if not partes:
        return _p("simbolos", "No encontrada", "—", "No se reconocieron símbolos (proyección, GD&T, dato, soldadura).",
                  cantidad=0, unidad="símbolos", faltante=["no se reconocieron símbolos"])
    del_detector = any(s.get("origen") == "detector" for s in hoja.simbolos)
    lectura = "Detector de símbolos entrenado" if del_detector else ("Objetos de Inventor (.idw)" if hoja.anotaciones
                                                                      else "Geometría y texto del PDF")
    estado = "Leída con dudas" if del_detector or (proy and not proy.get("angulo")) else "Leída"
    texto = "; ".join(partes)
    usados = [s for s in hoja.simbolos if s["tipo"] != "globo"]
    faltante = ["ángulo de proyección no determinado"] if proy and not proy.get("angulo") else []
    idx = idx or Origenes(hoja)
    return _p("simbolos", estado, lectura, texto[:1].upper() + texto[1:] + ".", proy["caja"] if proy and not conteo else None,
              len(usados), "símbolo" if len(usados) == 1 else "símbolos",
              resumen_origen([origen_simbolo(s, idx) for s in usados]), faltante)


def _unidades(hoja, unidad=None, origen=""):
    unidad, origen = unidades_de(hoja, unidad, origen)
    if not unidad:
        return _p("unidades", "No encontrada", "Nota de unidades, escala gráfica, cotas y texto del plano",
                  "Unidades sin determinar: no se encontró la nota de unidades, una escala gráfica con su unidad ni "
                  "cotas o textos que las indiquen.", faltante=["unidades sin determinar"], texto_cantidad="sin determinar")
    escritas = origen in ("nota de unidades", "escala gráfica") or "geometr" in origen
    detalle = f"{UNIDADES.get(unidad, unidad).capitalize()}, {segun(origen) or 'según la lectura del plano'}."
    faltante = [] if escritas else ["no se encontró la nota de unidades: la unidad se dedujo"]
    return _p("unidades", "Leída" if escritas else "Leída con dudas", origen or "—", detalle, cantidad=1,
              origen=origen_unidades(hoja, origen), faltante=faltante, texto_cantidad=UNIDADES.get(unidad, unidad))


def _orientacion(hoja):
    lectura = hoja.lectura or {}
    giro = lectura.get("orientacion") or 0
    puntajes = lectura.get("orientacion_puntajes") or {}
    if giro:
        detalle = (f"El dibujo está girado dentro de la hoja: se leyó girándola {giro}° en sentido horario. La imagen y "
                   "las ubicaciones del informe están en esa orientación.")
    else:
        detalle = "El dibujo está derecho en la hoja: se leyó sin girarla."
    dudas = False
    try:  # orientación dudosa: otra orientación reconoció casi tanto texto como la elegida
        valores = sorted((float(v if not isinstance(v, (list, tuple)) else v[0]) for v in puntajes.values()), reverse=True)
        dudas = len(valores) > 1 and valores[0] > 0 and valores[1] >= 0.8 * valores[0]
    except (TypeError, ValueError):
        pass
    if puntajes:
        detalle += " Se probó con muestras del OCR en cada orientación."
    return _p("orientacion", "Leída con dudas" if dudas else "Leída", "Muestras del OCR en cada orientación", detalle,
              origen=VISION, faltante=["la orientación elegida no se distingue bien de otra"] if dudas else [],
              texto_cantidad=f"girada {giro}°" if giro else "derecha")
