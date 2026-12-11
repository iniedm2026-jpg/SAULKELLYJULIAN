"""Vistas del plano: tipo, identificador, letra, escala declarada, plano de referencia y si el título está subrayado.

Con un .idw las vistas vienen de los objetos de Inventor (escala real y etiqueta). En un PDF o un escaneo se reconocen
por su título, juntando varias señales: palabras de vista al comienzo («SECTION A-A», «DETAIL 'B'», «VISTA DE PLANTA»,
«ISO VIEW»), la escala escrita en el renglón de abajo aunque empiece por otro texto («M-3810    SCALE: 1:5»), el
subrayado, la letra más grande que la del resto de la hoja y el círculo con el número o la letra de la vista a la
izquierda del título (o, como en los planos de la Guía ACP, al final del subrayado, partido con la hoja de referencia
abajo; ahí la descripción en letra menor sobre el título es el nombre de la vista). En las etiquetas de Inventor del
formato ACP 2025 cada renglón del título va subrayado aparte: la pieza y su nombre, el tipo de vista y, en letra menor,
el plano de referencia, la escala («ESCALA 3/4"=1'», «SIN ESCALA») y una leyenda («PESO APROXIMADO: 150 LB»). El título
del cajetín, las tablas y las notas (también el último renglón de una nota que el bloque de notas no abarcó) no son
vistas, ni un texto de varios renglones que el PDF entrega como uno solo. Con OCR se corrigen las palabras de vista que
el OCR suele leer mal («DETAL A»).
"""
from __future__ import annotations

import re
from bisect import bisect_left, bisect_right
from dataclasses import replace

from .base_texto import _alto, _unir, agrupar_filas, altura_tipica, horizontal, valor_escala
from .documento import normalizar
from .extraccion import TODAS_ETIQUETAS
from .globos import identificadores_vista
from .vision import contiene, expandir, union


# ------------------------------------------------------------------ etiquetas de vista
_C = r"['\"‘’“”]?"  # comillas de la letra: «DETAIL 'A'», «SECTION "B-B"»
_NUM = r"\d+(?:[.,]\d+)?"
_FIN = r"(?=\s*(?:$|[(\[,:]|SCALE\b|ESCALA\b|ESC\b))"  # tras la letra solo viene la escala o nada («DETAIL OF …» no)
# «A-A» sin palabra de vista: la sección de Inventor, pero también «C-C» (centro a centro); sin la escala al lado
# necesita otra señal (escala debajo, subrayado, letra grande o círculo)
LETRAS_SECCION = rf"^{_C}([A-Z]{{1,2}}){_C}\s*-\s*{_C}\1{_C}(?=\s*(?:$|\())"
ETIQUETA_VISTA = [
    # con la letra de la vista
    ("seccion", rf"^(?:HALF\s+)?(?:SECTION|SECCION|CORTE)\s+{_C}([A-Z]{{1,2}}){_C}\s*-\s*{_C}([A-Z]{{1,2}}){_C}(?![A-Z])"),
    ("detalle", rf"^(?:DETAIL|DETALLE)\s+{_C}([A-Z]{{1,2}}){_C}{_FIN}"),
    ("vista", rf"^(?:VIEW|VISTA)\s+{_C}([A-Z]{{1,2}}){_C}(?:\s*-\s*{_C}([A-Z]{{1,2}}){_C})?{_FIN}"),
    # etiqueta de Inventor: «A-A ( 1 : 2 )» (sección) y «B ( 2 : 1 )» (detalle)
    ("seccion", LETRAS_SECCION),
    ("detalle", rf"^{_C}([A-Z]{{1,2}}){_C}\s*\(\s*{_NUM}\s*:\s*{_NUM}\s*\)$"),
    # sin letra
    ("isometrico", r"\b(ISOMETRIC|ISOMETRIC[OA]|ISO\s+VIEW|MODELO\s+3D|3D\s+MODEL|3D\s+VIEW|VISTA\s+(?:EN\s+)?3D)\b"),
    # «EXPLOSION PROOF MOTOR», «A PRUEBA DE EXPLOSIÓN»: equipos de planos hidráulicos y eléctricos, no vistas
    ("explosion", r"\b(EXPLODED|EXPLOSIONAD[OA]|(?<!PRUEBA DE )(?<!ANTI-)(?<!ANTI )EXPLOSION(?![\s-]*PROOF))\b"),
    # «TOP VIEW», «LEFT SIDE VIEW», «VISTA DE PLANTA», «ELEVACIÓN FRONTAL»
    ("vista", r"\b(?:(?:LEFT|RIGHT)\s+)?(TOP|FRONT|SIDE|BOTTOM|RIGHT|LEFT|REAR|BACK|END|PLAN|GENERAL|AUXILIARY)\s+"
              r"(VIEW|ELEVATION)\b|^VISTA\s+(FRONTAL|SUPERIOR|LATERAL|INFERIOR|POSTERIOR|EN\s+PLANTA|DE\s+PLANTA|"
              r"GENERAL|AUXILIAR)\b|^ELEVACION\s+(FRONTAL|LATERAL|POSTERIOR|PRINCIPAL)\b"),
    # una sola palabra que también nombra otra cosa («PLANTA ELÉCTRICA»): necesita subrayado, letra grande o escala
    ("vista", r"^(PLANTA|ELEVACION|ELEVATION)\b(?!\s*[:=]?\s*[+-]?\s*\d)"),  # «ELEVATION 28.7M» es una cota de nivel
    ("seccion", r"\b(SECTION|SECCION|CORTE)\b"),
    ("detalle", r"\b(DETAIL|DETALLE)\b"),
]
_CON_LETRA = 5  # las primeras traen la letra de la vista
_ESTRICTAS = 8  # al comienzo del título bastan para reconocer la vista (isométrico y explosión, en cualquier lugar)
# palabra de vista al comienzo: con subrayado, letra grande o círculo es un título («DETAIL - KEEPER PLATE»)
PALABRA_VISTA = (r"^(?:HALF\s+|TYPICAL\s+|TOP\s+|FRONT\s+|SIDE\s+)?(SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW\d*|VISTA\d*|"
                 r"ELEVATION|ELEVACION|PLAN|PLANTA|ISOMETRIC\w*|ESQUEMA|SCHEMATIC|DIAGRAM\w*)\b")  # «VIEW1»: Inventor
NIVEL = r"^(?:EL|ELEV|ELEVATION|ELEVACION|NIVEL|LEVEL|N\.?P\.?T)\.?\s*[:=]?\s*[+-]?\s*\d"  # «EL. 28.7 M»: cota de nivel
# palabra de vista en cualquier lugar: en letra grande es un título («C.V. CYLINDER ASSEMBLY SECTION»)
PALABRA_EN_TITULO = r"\b(SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW|VISTA|ELEVATION|ELEVACION|ISOMETRIC\w*|ISOMETRIC[OA])\b"
SUBTIPO = [  # clase de vista que dice el título, además del tipo (las reglas siguen usando «tipo»)
    ("planta", r"\b(TOP|PLAN)\s+(VIEW|ELEVATION)\b|^PLAN\b|\bPLANTA\b|\bVISTA\s+SUPERIOR\b"),
    ("elevacion", r"\bELEVATION\b|\bELEVACION\b|\b(FRONT|SIDE|REAR|RIGHT|LEFT|END)\s+VIEW\b|\bVISTA\s+(FRONTAL|LATERAL|POSTERIOR)\b"),
    ("esquema", r"\b(SCHEMATIC|DIAGRAM|ESQUEMA|DIAGRAMA)\b"),
]

# ------------------------------------------------------------------ escala escrita
_PULG = r"(?:\"|''|”|″|IN\b\.?)"
_PIE = r"(?:'|’|′|FT\b\.?)"
_FRACCION = r"(?:\d+\s+)?\d+(?:/\d+)?"  # «3», «3/4», «1 1/2»
# primero pulgada por pulgada: el OCR escribe la pulgada con dos apóstrofos («1/4''=1''»), que la forma con pies
# tomaría por «1/4''=1'» (un pie)
VALOR_ESCALA = (rf"{_FRACCION}\s*{_PULG}\s*=\s*{_FRACCION}\s*{_PULG}"  # 1"=1", 1/4"=1": pulgadas del papel por pulgada
                rf"|{_FRACCION}\s*{_PULG}\s*=\s*\d+\s*{_PIE}\s*-?\s*(?:{_FRACCION}\s*{_PULG}?)?"  # 1/4"=1'-0"
                rf"|{_NUM}\s*[:/]\s*{_NUM}|FULL(?:\s+SIZE)?|HALF(?:\s+SIZE)?|NATURAL")
ESCALA = re.compile(rf"\b(?:SCALE|ESCALA|ESC\b\.?)\s*[:=]?\s*({VALOR_ESCALA})")
ESCALA_PARENTESIS = re.compile(rf"\(\s*({_NUM}\s*:\s*{_NUM})\s*\)")  # Inventor: «A-A ( 1 : 2 )»
# lecturas del OCR que pierden los dos puntos de la razón: «SCALE: 1.100» o «1;100» por «1:100», y «Escala : 10» por
# «Escala 1 : 10» (el «1» angosto junto a los dos puntos se pierde); la escala que se deduce queda como inferida
ESCALA_PUNTO_OCR = re.compile(r"\b(?:SCALE|ESCALA|ESC\b\.?)\s*[:=]?\s*(\d{1,3})\s*[.;,]\s*(\d{1,4})\b(?![.,:/]?\d)")
ESCALA_SIN_UNO_OCR = re.compile(r"\b(?:SCALE|ESCALA|ESC\b\.?)\s*:\s*(\d{1,4})\b(?![.,:/]?\d)")
SIN_ESCALA_VISTA = re.compile(r"\b(?:SCALE|ESCALA)\s*:?\s*(NONE|NINGUNA)\b|\b(NOT\s+TO\s+SCALE|NO\s+SCALE|N\.?\s?T\.?\s?S\b\.?|"
                              r"SIN\s+ESCALA|S\s?/\s?E\b)")
ESCALA_ILEGIBLE = "(ilegible)"
# número de otro plano junto a la escala («M-3810», «M-3830, M-3828», «5806-A-I-M-3828», «SK-55-17»): tres cifras
# seguidas o tres grupos; una rosca («4-40»), una fracción («2-1/2») o un material («A-36») no son planos
CODIGO_PLANO = r"\b(?=[A-Z0-9-]*\d)(?=[A-Z0-9-]*\d{3}|[A-Z0-9]+(?:-[A-Z0-9]+){2})[A-Z0-9]+(?:-[A-Z0-9]+)+\b"


def _limpiar_escala(texto):
    return re.sub(r"\s+", " ", re.sub(r"\s*([=:/'\"-])\s*", r"\1", texto)).strip()


def _numero(texto):
    """«1 1/2», «1/4», «3» → número."""
    m = re.fullmatch(r"(?:(\d+)\s+)?(\d+)/(\d+)", texto.strip())
    if m:
        return (int(m.group(1) or 0) + int(m.group(2)) / int(m.group(3))) if int(m.group(3)) else None
    try:
        return float(texto)
    except ValueError:
        return None


def _valor(texto):
    """Escala numérica: «1:5», «1/12», «FULL SIZE» y la de arquitecto «1/4"=1'-0"» o «1/4"=1"» (pulgadas del papel por
    pulgada real)."""
    v = valor_escala(texto.replace(",", "."))
    if v is not None:
        return v
    # pulgada por pulgada antes que pulgada por pie (ver VALOR_ESCALA); si los dos lados no son números, es la otra
    m = re.fullmatch(rf"(.+?)\s*{_PULG}\s*=\s*(.+?)\s*{_PULG}", texto)
    if m:
        papel, real = _numero(m.group(1)), _numero(m.group(2))
        if papel and real:
            return papel / real
    m = re.fullmatch(rf"(.+?)\s*{_PULG}\s*=\s*(\d+)\s*{_PIE}\s*-?\s*(.*?)\s*{_PULG}?", texto)
    if m:
        papel = _numero(m.group(1))
        real = int(m.group(2)) * 12 + ((_numero(m.group(3)) or 0) if m.group(3) else 0)
        if papel and real:
            return papel / real
    return None


def _buscar_escala(n, inferir=True):
    """(texto, valor, sin_escala, inicio, fin, entre_parentesis, inferida) de la escala escrita en un texto normalizado, o
    None. entre_parentesis: solo «(1:2)», sin la palabra SCALE; así se escribe también una pendiente o una razón
    («SLOPE (1:12)»), y basta como señal de vista solo junto a una palabra o letra de vista. inferida: la razón se dedujo
    de una lectura del OCR que perdió los dos puntos o el «1» («SCALE: 1.100», «Escala : 10»). Con «inferir» en falso (el
    texto viene del archivo, no del OCR: «SCALE 1.5» está escrito así) esa deducción no se hace y la escala queda
    ilegible."""
    m = SIN_ESCALA_VISTA.search(n)
    if m:
        return re.sub(r"\s+", " ", m.group(1) or m.group(2)), None, True, m.start(), m.end(), False, False
    m = ESCALA.search(n)
    parentesis = not m
    m = m or ESCALA_PARENTESIS.search(n)
    if m:
        texto = _limpiar_escala(m.group(1))
        return texto, _valor(texto), False, m.start(), m.end(), parentesis, False
    m = ESCALA_PUNTO_OCR.search(n) if inferir else None
    if m and int(m.group(1)) and int(m.group(2)):
        texto = f"{int(m.group(1))}:{int(m.group(2))}"
        return texto, _valor(texto), False, m.start(), m.end(), False, True
    m = ESCALA_SIN_UNO_OCR.search(n) if inferir else None
    if m and int(m.group(1)) >= 2:
        texto = f"1:{int(m.group(1))}"
        return texto, _valor(texto), False, m.start(), m.end(), False, True
    m = re.search(r"\b(SCALE|ESCALA)\b\D{0,4}\d", n)  # la escala está escrita pero el OCR perdió una cifra
    if m:
        return ESCALA_ILEGIBLE, None, False, m.start(), len(n), False, False
    return None


def _escala_en(lineas):
    """(texto, valor, sin_escala) de la escala escrita en las líneas de una etiqueta."""
    textos = [t if isinstance(t, str) else t.norm for t in lineas]
    # «SCALE:» en una línea y su valor en la siguiente («SCALE:» / «1/20» en una etiqueta de Inventor)
    textos += [a + " " + b for a, b in zip(textos, textos[1:]) if re.search(r"\b(SCALE|ESCALA|ESC)\.?\s*:?\s*$", a)]
    encontradas = [e for e in (_buscar_escala(t, inferir=False) for t in textos) if e]  # etiqueta del .idw: texto exacto
    mejor = next((e for e in encontradas if e[0] != ESCALA_ILEGIBLE), encontradas[0] if encontradas else None)
    return mejor[:3] if mejor else ("", None, False)


# palabras cortas que no son la letra de una vista cuando cierran el renglón: «DETAIL OF» / «VALVE SEAL», «DETALLE DE» /
# «ANCLAJE» (el título sigue abajo); con la escala detrás («DETAIL AL (2:1)») o en pareja («SECTION AL-AL») sí son letras
NO_LETRA = {"OF", "AT", "IN", "ON", "TO", "BY", "DE", "EN", "LA", "EL", "AL"}


def _letra(titulo):
    """(tipo, letra, identificador) si el título es «SECTION A-A», «DETAIL 'B'», «VIEW C-C», «VIEW D», «A-A (1 : 2)» o
    «B (2 : 1)». «VIEW D» (flecha de vista con una sola letra) tiene identificador pero no letra: la letra es la de una
    línea de corte, y las reglas buscan sus dos letras en la hoja (reglas_dm.v_cortes)."""
    for tipo, patron in ETIQUETA_VISTA[:_CON_LETRA]:
        m = re.search(patron, titulo)
        if m:
            letra = next(g for g in m.groups() if g)
            pareja = len(m.groups()) > 1 and bool(m.group(2))
            if letra in NO_LETRA and tipo != "seccion" and not pareja and not titulo[m.end(1):].strip():
                continue
            flecha = tipo == "vista" and not pareja
            return tipo, "" if flecha else letra, letra
    return None, "", ""


def _clasificar_etiqueta(lineas):
    """(tipo, letra) de la etiqueta de una vista; la letra sale de la primera línea."""
    texto = " ".join(lineas)
    tipo = next((tp for tp, patron in ETIQUETA_VISTA if re.search(patron, texto)), "vista")
    primera = re.sub(r"\s+", " ", lineas[0]).strip() if lineas else ""
    return tipo, _letra(primera)[1]


def _subtipo(titulo, tipo=""):
    if tipo in ("isometrico", "explosion"):
        return ""  # «ISOMETRIC TOP VIEW» no es una planta
    return next((s for s, patron in SUBTIPO if re.search(patron, titulo)), "")


def _referencias(texto):
    """Planos de referencia escritos junto a la escala («M-3830, M-3828, M-3829») o bajo el título («VER NUMERACIÓN EN
    PLANOS 5184-0002-M-0001 Y 5184-0002-M-0002»): los números de plano con la «Y» o la coma que los une en el plano."""
    salida, vistos, previo = "", set(), None
    for m in re.finditer(CODIGO_PLANO, texto):
        if m.group() in vistos:
            continue
        if previo is not None:
            union_escrita = re.fullmatch(r"\s*(,|;|/|&|Y|E|AND|O|OR)\s*", texto[previo:m.start()])
            salida += (" " + union_escrita.group(1) + " ") if union_escrita and union_escrita.group(1) not in ",;" else ", "
        salida += m.group()
        vistos.add(m.group())
        previo = m.end()
    return salida


def _sin_escala(n):
    """El texto sin la escala escrita (para buscar el plano de referencia en el mismo renglón)."""
    e = _buscar_escala(n)
    return (n[:e[3]] + " " + n[e[4]:]) if e else n


# palabras de vista que el OCR lee sin la «I» angosta o con «1», «L» o «|» en su lugar («DETAL A» por «DETAIL A»)
OCR_PALABRAS = [(r"\bDETA[1L|]?L\b", "DETAIL"), (r"\bSECT[1L|]?ON\b", "SECTION"), (r"\bV[1L|]?EW\b", "VIEW"),
                (r"\bSECC[1L|]?ON\b", "SECCION"), (r"\bISOMETR[1L|]?C\b", "ISOMETRIC")]


def _corregir_ocr(n):
    for patron, palabra in OCR_PALABRAS:
        n = re.sub(patron, palabra, n)
    return n


def _con_ocr_corregido(t):
    """Copia del texto leído con OCR con las palabras de vista corregidas; los textos de la hoja no se tocan."""
    if t.origen != "ocr":
        return t
    n = _corregir_ocr(t.norm)
    return replace(t, norm=n) if n != t.norm else t


def _texto_original(t):
    """Texto original para el título; si lo leyó el OCR, con la palabra de vista corregida como en la clasificación
    («DOWEL PIN DETAL» → «DOWEL PIN DETAIL»), para que el título que se muestra diga lo mismo que su tipo."""
    texto = re.sub(r"\s+", " ", t.texto).strip()
    if t.origen == "ocr":
        for patron, palabra in OCR_PALABRAS:
            texto = re.sub(patron, palabra, texto, flags=re.I)
    return texto


LETRA_SUELTA = r"['\"‘’“”]?[A-Z]{1,2}['\"‘’“”]?(?:\s*-\s*['\"‘’“”]?[A-Z]{1,2}['\"‘’“”]?)?"  # «A-A», «'B'»
NUMERACION = r"\(?(?:\d{1,2}|[A-Z])\s*[.)]\s*-?\)?"  # «2.-», «1.», «(3)», «A)» antes del título (no una cota «12» suelta)
# título que empieza con el número de la pieza: «1. Refuerzo 1», «2.- C.V. BODY», «24D. ESPACIADOR», «6A. y 7A. POSTE»
NUMERADO = r"^(\d{1,2}[A-Z]?|[A-Z])[.)]-?\s+(?:(Y|AND|E|&)\s+(\d{1,2}[A-Z]?)[.)]-?\s+)?\S"


def _pieza(numerado, t):
    """Identificador de la pieza que numera el título («24D», «6A y 7A»), con el conector escrito en el plano."""
    if not numerado:
        return ""
    if not numerado.group(3):
        return numerado.group(1)
    conector = re.search(rf"\s({numerado.group(2)})\s", t.texto, re.I)
    return f"{numerado.group(1)} {conector.group(1) if conector else numerado.group(2).lower()} {numerado.group(3)}"


# número de pieza dentro del título, seguido de su nombre: «EXPLOSIÓN DEL 2. BARANDAL CORTO Y 3. BARANDAL LARGO»
PIEZA_EN_TITULO = r"(?<![\w.,/])(\d{1,2}[A-Z]?)\.\s+(?=[A-Z]{2})"


def _piezas_en_titulo(n, texto):
    """Piezas que nombra por su número un título que no empieza con él (la explosión de un conjunto): «36», o «2 Y 3»
    con la conjunción escrita entre las dos últimas («Y», «AND»)."""
    marcas = list(re.finditer(PIEZA_EN_TITULO, n))
    numeros = list(dict.fromkeys(m.group(1) for m in marcas))
    if len(numeros) < 2:
        return numeros[0] if numeros else ""
    antes = n[marcas[-2].end():marcas[-1].start()].split()
    if not antes or antes[-1] not in ("Y", "E", "AND", "&"):
        return ", ".join(numeros)
    escrita = re.search(rf"\s({re.escape(antes[-1])})\s+{re.escape(numeros[-1])}\.", texto, re.I)
    return f"{', '.join(numeros[:-1])} {escrita.group(1) if escrita else antes[-1]} {numeros[-1]}"


MEDIDA = r"[⌀Ø]?\d*[.,]\d+|[⌀Ø]?\d+(?:\s+\d+)?/\d+"  # «1.25», «2 1/2»: una cota, no la numeración de la vista
PALABRA_INICIAL = r"^(?:HALF\s+)?(?:SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW|VISTA)\b"
# Inventor 2025 (formato «Canal de Panamá»): el nombre de la pieza antes de la vista, separado por dos puntos («Yoke
# Plate B: Vista Lateral», «Bearing Plate: Vista Frontal»). No es un dato con su valor («PESO: 60 LB»): lo que sigue a
# los dos puntos es una vista
PIEZA_Y_VISTA = re.compile(r"^(?P<pieza>[A-Z0-9][A-Z0-9 .()/-]{1,40}?)\s*:\s*(?P<vista>(?:HALF\s+)?(?:SECTION|SECCION|CORTE|"
                           r"DETAIL|DETALLE|VIEW|VISTA|ELEVATION|ELEVACION|PLANTA|PLAN|ISOMETRIC\w*)\b.*)$")


def _renglones(textos, subrayada=None):
    """Une los textos contiguos de una fila (como base_texto.renglones_texto). Con alturas exactas (PDF vectorial) no
    une letras de tamaño distinto: el título y la leyenda menor que lo sigue («UPPER ADJUSTABLE ROD» y «(144) STEMS
    REQUIRED») o la cota vecina («1.25» y «DETAIL C») son renglones distintos, salvo la letra de la vista más grande
    («SECTION» «A-A»). Tampoco une un texto subrayado con el vecino sin subrayar, salvo la numeración que lo precede
    («2.- C.V. BODY ASSEMBLY») o la letra que lo sigue: el subrayado abarca un solo título («C.V. GENERAL ASSEMBLY»
    junto a «C.V. GENERAL ASSEMBLY-»). Con OCR la altura varía con las letras de cada palabra y no se compara (tampoco
    entre dos textos de OCR de una hoja casi toda vectorial, ni con un texto sin altura)."""
    def exacta(t):
        return t.origen != "ocr" and t.altura_mm > 0

    exactas = sum(1 for t in textos if exacta(t)) >= 0.8 * len(textos)
    salida = []
    for fila in agrupar_filas(textos):
        grupo = [fila["textos"][0]]
        for a, b in zip(fila["textos"], fila["textos"][1:]):
            separar = b.caja[0] - a.caja[2] > 1.5 * max(_alto(a), _alto(b)) or \
                bool(re.fullmatch(MEDIDA, a.norm) and re.match(PALABRA_INICIAL, b.norm))
            if not separar:
                letra = re.search(r"\b(SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW|VISTA)$", a.norm) and \
                    re.fullmatch(LETRA_SUELTA, b.norm)
                otro_tamano = exactas and exacta(a) and exacta(b) and \
                    max(a.altura_mm, b.altura_mm) > 1.3 * min(a.altura_mm, b.altura_mm)
                otro_subrayado = bool(subrayada) and not letra and not re.fullmatch(NUMERACION, a.norm) and \
                    subrayada(a) != subrayada(b)
                separar = (otro_tamano and not letra) or otro_subrayado
            if separar:
                salida.append(_unir(grupo))
                grupo = []
            grupo.append(b)
        salida.append(_unir(grupo))
    return salida


# ------------------------------------------------------------------ subrayado
class _Indice:
    """Segmentos horizontales de la hoja ordenados por altura, para buscar el subrayado de muchos títulos."""

    def __init__(self, hoja):
        self.segmentos = []
        for ln in hoja.lineas:
            a, ya, b, yb = ln[0], ln[1], ln[2], ln[3]
            if isinstance(a, str) or abs(ya - yb) > 0.004:
                continue
            self.segmentos.append(((ya + yb) / 2, min(a, b), max(a, b), abs(ya - yb)))
        self.segmentos.sort()
        self.ys = [s[0] for s in self.segmentos]


def _dentro_caja(t):
    """Cuánto de la caja del texto (fracción de su alto, desde abajo) puede ocupar el subrayado. La caja de un texto del
    PDF incluye el espacio de los trazos que bajan de la línea (g, p, la «Ó» de Inventor): el subrayado queda dentro de
    ella, poco arriba del borde; la caja del OCR termina en la tinta."""
    return 0.3 if getattr(t, "origen", "") == "pdf" else 0.1


def _subrayada(hoja, caja_texto, indice=None, dentro=0.1):
    if not caja_texto:
        return None
    if not hoja.lineas:
        return None
    indice = indice or _Indice(hoja)
    x0, y0, x1, y1 = caja_texto
    alto = y1 - y0
    desde, hasta = bisect_left(indice.ys, y1 - alto * dentro), bisect_right(indice.ys, y1 + alto * 0.9)
    for _, izquierda, derecha, desnivel in indice.segmentos[desde:hasta]:
        if desnivel <= alto * 0.05 and min(derecha, x1) - max(izquierda, x0) >= 0.5 * (x1 - x0):
            return True
    return False


def _linea_bajo(indice, caja_texto, dentro=0.1):
    """(y, izquierda, derecha) normalizados del subrayado del texto (el que llega más a la derecha), o None."""
    x0, y0, x1, y1 = caja_texto
    alto = y1 - y0
    desde, hasta = bisect_left(indice.ys, y1 - alto * dentro), bisect_right(indice.ys, y1 + alto * 0.9)
    lineas = [(y, a, b) for y, a, b, desnivel in indice.segmentos[desde:hasta]
              if desnivel <= alto * 0.05 and min(b, x1) - max(a, x0) >= 0.5 * (x1 - x0)]
    return max(lineas, key=lambda s: s[2], default=None)


# ------------------------------------------------------------------ vistas
def vistas(hoja):
    """Vistas de la hoja: tipo, letra, identificador, escala declarada, plano de referencia y título subrayado."""
    if hoja.vistas:  # .idw: vistas con su escala real y su etiqueta
        return _vistas_idw(hoja)
    # círculos del archivo con el número de la vista junto a su título (los mismos que globos.py no cuenta como globos)
    ids = identificadores_vista(hoja)
    # PDF u OCR: las vistas se reconocen por su título, también si está girado (dibujo girado dentro de la hoja)
    principal = _Lector(hoja, ids)
    salida = principal.leer()
    for giro in (90, 270, 180):
        if sum(1 for t in hoja.textos if not t.fuera and _con_giro(t, giro)) >= 3:
            girada = _HojaGirada(hoja, giro)
            ids_girados = [dict(i, caja=_girar_caja(i["caja"], giro)) for i in ids if i.get("caja")]
            salida += [girada.devolver(v) for v in _Lector(girada, ids_girados).leer()]
    if not salida:
        # esquema o diagrama sin vistas rotuladas: su título único, subrayado y en letra mayor, sin palabra de vista ni
        # escala («ROLLING GATES AND VALVES NUMBERING»)
        salida = principal.titulos_de_esquema()
    return salida


def _con_giro(t, giro):
    return abs(((t.rotacion - giro + 180) % 360) - 180) < 3


def _girar_punto(x, y, giro):
    """Punto normalizado de la hoja en el marco donde los textos con ese giro (antihorario) se leen horizontales."""
    if giro == 90:
        return 1 - y, x
    if giro == 270:
        return y, 1 - x
    return 1 - x, 1 - y


def _girar_caja(c, giro):
    a, b = _girar_punto(c[0], c[1], giro), _girar_punto(c[2], c[3], giro)
    return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])


class _HojaGirada:
    """La hoja vista con un giro: sus textos de ese giro quedan horizontales y las líneas, círculos, celdas, tablas y
    notas se giran con ellos. Lleva solo lo que usa _Lector; devolver() pone las cajas de una vista en la hoja."""

    def __init__(self, hoja, giro):
        self.giro = giro
        cruzado = giro in (90, 270)
        self.ancho_mm, self.alto_mm = (hoja.alto_mm, hoja.ancho_mm) if cruzado else (hoja.ancho_mm, hoja.alto_mm)
        self.ancho_px, self.alto_px = (hoja.alto_px, hoja.ancho_px) if cruzado else (hoja.ancho_px, hoja.alto_px)
        self.textos = [replace(t, caja=_girar_caja(t.caja, giro), rotacion=0.0) for t in hoja.textos
                       if not t.fuera and _con_giro(t, giro)]
        self.lineas = [_girar_punto(l[0], l[1], giro) + _girar_punto(l[2], l[3], giro) for l in hoja.lineas
                       if not isinstance(l[0], str)]
        ancho = hoja.ancho_mm or hoja.ancho_px or 1.0
        nuevo_ancho = self.ancho_mm or self.ancho_px or 1.0
        self.circulos = [_girar_punto(c[0], c[1], giro) + (c[2] * ancho / nuevo_ancho,) for c in hoja.circulos
                         if not isinstance(c[0], str)]  # el radio va en fracciones del ancho
        self.detecciones = [dict(d, caja=_girar_caja(d["caja"], giro)) for d in hoja.detecciones or [] if d.get("caja")]
        self.tablas = [{"caja": _girar_caja(x["caja"], giro)} for x in hoja.tablas if x.get("caja")]
        self.notas = [{"caja": _girar_caja(x["caja"], giro), "cajas": [_girar_caja(c, giro) for c in x.get("cajas") or [] if c]}
                      for x in hoja.notas if x.get("caja")]
        caja = hoja.tolerancias.get("caja")
        self.tolerancias = {"caja": _girar_caja(caja, giro)} if caja else {}
        self.celdas = [_girar_caja(c, giro) for c in hoja.celdas]

    def devolver(self, v):
        inverso = {90: 270, 270: 90}.get(self.giro, self.giro)
        for clave in ("caja_etiqueta", "caja_identificador"):
            if v.get(clave):
                v[clave] = _girar_caja(v[clave], inverso)
        v["cajas_etiqueta"] = [_girar_caja(c, inverso) for c in v.get("cajas_etiqueta", []) if c]
        v["rotacion"] = self.giro
        return v


def _vistas_idw(hoja):
    salida = []
    indice = _Indice(hoja)
    for v in hoja.vistas:
        etiqueta = [normalizar(x) for x in v.get("etiqueta", [])]
        tipo, letra = _clasificar_etiqueta(etiqueta) if etiqueta else ("vista", "")
        if not etiqueta and re.fullmatch(r"[A-Z]{1,2}", (v.get("nombre") or "").strip()):
            letra = v["nombre"].strip()
        escala_texto, escala_declarada, sin_escala = _escala_en(etiqueta)
        primera = next((t for t in hoja.textos if t.vista == v.get("nombre") and etiqueta
                        and t.norm == etiqueta[0].upper()), None)
        # «2.-» en su propia línea y el nombre en la siguiente: el título es «2.- C.V. BODY ASSEMBLY» y la vista, la 2
        crudas = v.get("etiqueta") or [""]
        i = next((i for i, x in enumerate(etiqueta[:-1]) if re.fullmatch(r"\(?\d{1,2}\s*(?:[.)]\s*-?|\))", x.strip())), None)
        titulo = f"{crudas[i].strip()} {crudas[i + 1].strip()}" if i is not None else crudas[0]
        numero = re.search(r"\d+", etiqueta[i]).group() if i is not None else ""
        ident = _letra(re.sub(r"\s+", " ", etiqueta[0]).strip())[2] if etiqueta else ""
        salida.append(dict(v, tipo=tipo, letra=letra, escala_texto=escala_texto, escala_declarada=escala_declarada,
                           sin_escala=sin_escala, subrayada=_subrayada(hoja, primera.caja, indice) if primera else None,
                           titulo=titulo, identificador=letra or ident or numero,
                           subtipo=_subtipo(etiqueta[0], tipo) if etiqueta else "",
                           referencia=_referencias(" ".join(_sin_escala(x) for x in etiqueta[1:]))))
    return salida


class _Lector:
    """Reconoce los títulos de vista en el texto horizontal de una hoja (PDF vectorial u OCR)."""

    def __init__(self, hoja, ids=()):
        self.hoja = hoja
        self.W = hoja.ancho_mm or hoja.ancho_px or 1.0
        self.H = hoja.alto_mm or hoja.alto_px or 1.0
        textos = [_con_ocr_corregido(t) for t in hoja.textos if not t.fuera and horizontal(t)]
        # un texto mucho más alto que su letra no es un renglón: varios renglones que el PDF entrega como un solo texto
        # («FLUJO DE AIRE» / «LOSA O ESTRUCTURA…») o las letras del marco unidas en uno; no es título ni escala, y su
        # caja, que cubre media hoja, quitaría las cotas de esa zona (acotado no lee cotas dentro de un título)
        textos = [t for t in textos if t.origen == "ocr" or not t.altura_mm or self.alto(t) <= 2.5 * t.altura_mm]
        self.circulos, en_circulo = self._circulos(textos)
        self.forzados = self._con_identificadores(ids, textos, en_circulo)
        self.indice = _Indice(hoja)
        # el número del círculo no es parte del título aunque quede en su renglón («(1) VALVE ROD END ASSEMBLY»)
        renglones = _renglones([t for t in textos if id(t) not in en_circulo], self.subrayada)
        self.renglones = sorted((_con_ocr_corregido(t) for t in renglones), key=lambda t: (t.cy, t.cx))
        self.cys = [t.cy for t in self.renglones]
        self.tipica = altura_tipica(textos) or 0
        # cada columna de un bloque de notas: la caja del bloque puede ser solo la de su primera columna
        ocupadas = [x["caja"] for x in hoja.tablas] + [c for n in hoja.notas for c in (n.get("cajas") or [n.get("caja")])]
        if hoja.tolerancias.get("caja"):
            ocupadas.append(hoja.tolerancias["caja"])
        self.en_bloque = {id(t) for t in self.renglones if any(contiene(expandir(c, 0.002), t.cx, t.cy) for c in ocupadas if c)}
        self.usados = set()

    # -------------------------------------------------------------- medidas en mm (o px si la hoja no tiene tamaño)
    def caja_mm(self, c):
        return c[0] * self.W, c[1] * self.H, c[2] * self.W, c[3] * self.H

    def alto(self, t):
        return max(1e-6, (t.caja[3] - t.caja[1]) * self.H)

    def altura(self, t):
        return t.altura_mm or self.alto(t)

    # -------------------------------------------------------------- círculo con el número o la letra de la vista
    def _circulos(self, textos):
        circulos = [(c[0] * self.W, c[1] * self.H, c[2] * self.W) for c in self.hoja.circulos if not isinstance(c[0], str)]
        for d in self.hoja.detecciones or []:  # escaneos: globos del detector
            if d.get("clase") == "globo":
                x0, y0, x1, y1 = self.caja_mm(d["caja"])
                circulos.append(((x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2))
        cortos = [t for t in textos if re.fullmatch(r"[A-Z0-9]{1,3}", t.norm)]
        salida, en_circulo = [], set()
        for cx, cy, r in circulos:
            if r <= 0 or r > 0.05 * max(self.W, self.H):
                continue
            dentro = [t for t in cortos if abs(t.cx * self.W - cx) <= 0.6 * r and abs(t.cy * self.H - cy) <= 0.6 * r]
            if len(dentro) == 1:
                salida.append((cx, cy, r, dentro[0]))
                en_circulo.add(id(dentro[0]))
        return salida, en_circulo

    def _con_identificadores(self, ids, textos, en_circulo):
        """Círculos de globos.identificadores_vista (número de la vista con su título a la derecha): se agregan a los
        círculos si faltan y quedan unidos a su título, {id(círculo): título normalizado}."""
        forzados = {}
        for i in ids:
            c = i.get("caja")
            if not c or not i.get("titulo"):
                continue
            cx, cy = (c[0] + c[2]) / 2 * self.W, (c[1] + c[3]) / 2 * self.H
            r = max((c[2] - c[0]) * self.W, (c[3] - c[1]) * self.H) / 2
            circulo = next((x for x in self.circulos if abs(x[0] - cx) <= 0.3 * r and abs(x[1] - cy) <= 0.3 * r), None)
            if circulo is None:
                numero = next((t for t in textos if t.norm == normalizar(str(i.get("numero", "")))
                               and abs(t.cx * self.W - cx) <= 0.6 * r and abs(t.cy * self.H - cy) <= 0.6 * r), None)
                if numero is None:
                    continue
                circulo = (cx, cy, r, numero)
                self.circulos.append(circulo)
                en_circulo.add(id(numero))
            forzados[id(circulo)] = normalizar(i["titulo"])
        return forzados

    def circulo_junto(self, t):
        """Círculo con número o letra pegado a la izquierda del título, a la altura del título o de su subrayado. Si no
        lo hay, el que cierra el subrayado por la derecha (planos de la Guía ACP: «DETALLE» subrayado hasta el círculo
        partido con el número arriba y la hoja de referencia abajo, «1 / S-0002»). Primero, el que globos.py ya unió a
        este título (identificadores_vista), aunque su tamaño o su altura no sean los de siempre."""
        x0, y0, x1, y1 = self.caja_mm(t.caja)
        h = y1 - y0
        for c in self.circulos:
            titulo = self.forzados.get(id(c))
            if titulo and id(c) not in self.usados and titulo in t.norm and c[0] < x0 + h and abs(c[1] - (y0 + y1) / 2) <= 2 * c[2]:
                return c
        mejor = None
        for c in self.circulos:
            cx, cy, r, _ = c
            if id(c) in self.usados or not 0.4 * h <= r <= 2.2 * h:
                continue
            # el círculo se apoya en el renglón o en su subrayado; uno más arriba es un símbolo vecino (el «Ⓗ» de un
            # aparato junto al nombre subrayado de un recinto)
            if -0.5 * h <= x0 - (cx + r) <= 2.5 * h and y1 - 0.6 * h <= cy <= y1 + 0.9 * h:
                if mejor is None or abs(x0 - cx) < abs(x0 - mejor[0]):
                    mejor = c
        linea = None if mejor or not self.circulos or not self.hoja.lineas else _linea_bajo(self.indice, t.caja,
                                                                                               _dentro_caja(t))
        if linea:
            y_linea, fin = linea[0] * self.H, linea[2] * self.W
            for c in self.circulos:
                cx, cy, r, _ = c
                if id(c) in self.usados or not 0.4 * h <= r <= 2.2 * h:
                    continue
                if x1 - 0.5 * h <= cx - r <= fin + 0.5 * h and abs(cy - y_linea) <= 0.6 * r:
                    if mejor is None or cx < mejor[0]:
                        mejor = c
        return mejor

    def referencia_en_circulo(self, circulo):
        """Hoja o plano escrito en la mitad de abajo del círculo partido («S-0002», «M0001»)."""
        cx, cy, r, numero = circulo
        dentro = [x for x in self.entre((cy - r) / self.H, (cy + r) / self.H) if x is not numero
                  and id(x) not in self.usados and abs(x.cx * self.W - cx) <= r and x.cy * self.H > cy - 0.2 * r]
        return [x for x in dentro if re.fullmatch(rf"{CODIGO_PLANO}|[A-Z]{{1,3}}\d{{3,}}", x.norm)][:1]

    # -------------------------------------------------------------- renglones vecinos
    def ocupado(self, t):
        """El renglón está en una tabla, en las notas o en la tolerancia general."""
        return id(t) in self.en_bloque

    def en_celda(self, t):
        return any(contiene(c, t.cx, t.cy) for c in self.hoja.celdas)

    def subrayada(self, t):
        return _subrayada(self.hoja, t.caja, self.indice, _dentro_caja(t))

    def en_parrafo(self, t):
        """El renglón continúa un párrafo: justo encima hay otro del mismo tamaño, alineado a la izquierda, que no
        termina la frase (una nota que el bloque de notas no abarcó)."""
        h = self.alto(t)
        for x in self.entre(t.cy - 2.5 * h / self.H, t.cy):
            if x is t or x.cy >= t.cy or re.search(r"[.:;!?]$", x.norm):
                continue
            hueco = (t.caja[1] - x.caja[3]) * self.H
            if -0.3 * h <= hueco <= 0.8 * h and abs(x.caja[0] - t.caja[0]) * self.W <= 0.5 * h \
                    and abs(self.alto(x) - h) <= 0.25 * h and len(x.norm) > len(t.norm):
                return True
        return False

    def entre(self, desde, hasta):
        """Renglones con el centro entre dos alturas (normalizadas)."""
        return self.renglones[bisect_left(self.cys, desde):bisect_right(self.cys, hasta)]

    def columna(self, t):
        """Límites (x normalizada) de lo que cuelga del título: otro título de su tamaño en la misma fila es otra vista
        («SECTION A-A» y «SECTION B-B» lado a lado) y lo que empieza bajo ese otro título es suyo, no de este."""
        h = self.alto(t)
        izq, der = 0.0, 1.0
        for x in self.entre(t.cy - 0.6 * h / self.H, t.cy + 0.6 * h / self.H):
            if x is t or abs(self.alto(x) - h) > 0.3 * h or not (_letra(x.norm)[0] or re.search(r"[A-Z]{3,}", x.norm)):
                continue
            e = _buscar_escala(x.norm)
            if e and e[3] == 0:
                continue  # la escala a la derecha del título, en su misma letra («TOP VIEW    SCALE 1:5»)
            if x.caja[0] >= t.caja[2]:
                der = min(der, x.caja[0])
            elif x.caja[2] <= t.caja[0]:
                izq = max(izq, x.caja[2])
        return izq, der

    def filas_debajo(self, t):
        """Filas de renglones bajo el título que empiezan dentro de su ancho (escala, plano de referencia); no las de
        un bloque vecino que apenas toca su borde derecho (tolerancias, notas) ni las de otro título de la fila."""
        x0, _, x1, _ = self.caja_mm(t.caja)
        h = self.alto(t)
        izq, der = self.columna(t)
        filas = []
        for x in self.entre(t.cy, t.cy + 3.2 * h / self.H):
            if x is t or x.cy <= t.cy or id(x) in self.usados or self.ocupado(x):
                continue
            if not x0 - 3 * h <= x.caja[0] * self.W <= x1 + 3 * h or not izq <= x.caja[0] < der:
                continue
            if filas and abs(x.cy - filas[-1][-1].cy) * self.H <= 0.6 * min(self.alto(x), self.alto(filas[-1][-1])):
                filas[-1].append(x)
            else:
                filas.append([x])
        # la fila cuenta si empieza bajo el título (la escala puede seguir a la derecha, tras los planos de referencia)
        filas = [sorted(f, key=lambda x: x.caja[0]) for f in filas]
        return [f for f in filas if f[0].caja[0] * self.W <= x0 + 0.75 * (x1 - x0)]

    def continuacion(self, t):
        """Renglón de abajo que sigue el título partido en dos, alineado a la izquierda o centrado («OPERATOR SUPPORT
        STRUCTURE,» / «GENERAL ARRANGEMENT»; «C.V. GENERAL ASSEMBLY-» / «HALF SECTION-VALVE IN CLOSED POSITION»). En las
        etiquetas de Inventor cada renglón del título va subrayado aparte («24D. ESPACIADOR DEL CILINDRO» / «VISTA
        FRONTAL», «SECCIÓN C-C» / «24C. BASE DEL CILINDRO»): dos renglones subrayados de la misma letra, uno bajo el
        otro, son un solo título aunque su letra no sea mayor que la de la hoja."""
        grande = bool(self.tipica) and self.altura(t) >= 1.3 * self.tipica
        subrayado = self.subrayada(t)
        if not grande and not subrayado:
            return None  # solo en títulos más grandes que el texto de la hoja o subrayados
        h = self.alto(t)
        x0, _, x1, _ = self.caja_mm(t.caja)
        debajo = [x for x in self.entre(t.cy, t.cy + 2.5 * h / self.H) if x is not t and x.cy > t.cy
                  and id(x) not in self.usados and x.caja[0] * self.W < x1 and x.caja[2] * self.W > x0]
        if not debajo:
            return None
        x = min(debajo, key=lambda o: o.cy)
        if any(o is not x and abs(o.cy - x.cy) * self.H <= 0.6 * min(self.alto(o), self.alto(x)) for o in debajo):
            return None  # varios textos en la fila de abajo: cotas o leyendas, no la segunda línea del título
        alineado = abs(x.caja[0] - t.caja[0]) * self.W <= 1.5 * h or abs(x.cx - t.cx) * self.W <= 1.5 * h
        if abs(self.alto(x) - h) > 0.25 * h or not alineado:
            return None
        if (x.caja[1] - t.caja[3]) * self.H > 0.6 * h or self.ocupado(x) or _buscar_escala(x.norm):
            return None
        corte = re.search(r"[,\-–/&+]$|\b(AND|OF|FOR|WITH|THE|Y|DE|DEL|PARA|CON|LA|EL|LOS|LAS)$", t.norm)
        abajo_subrayado = self.subrayada(x)
        if grande and (corte or (abajo_subrayado and not subrayado)):
            return x
        return x if subrayado and abajo_subrayado else None

    def titulo_mayor_debajo(self, t):
        """Título de vista en letra mayor justo debajo de t, quizá tras otros renglones de la letra de t (la descripción
        en dos renglones): (título, renglones intermedios), o (None, []). La descripción empieza donde el título o más a
        la izquierda; un rótulo con flecha del dibujo que queda encima del título empieza más a la derecha («CAPA BASE»)."""
        actual, intermedios = t, []
        for _ in range(3):
            h = self.alto(actual)
            x0, _, x1, y1 = self.caja_mm(actual.caja)
            debajo = [x for x in self.entre(actual.cy, actual.cy + 5 * h / self.H)
                      if x is not actual and x.cy > actual.cy and id(x) not in self.usados and not self.ocupado(x)
                      and x.caja[0] * self.W < x1 and x.caja[2] * self.W > x0
                      and -0.2 * h <= x.caja[1] * self.H - y1 <= max(1.6 * h, 0.8 * self.alto(x))]
            if not debajo:
                break
            x = min(debajo, key=lambda o: o.cy)
            if self.altura(x) >= 1.3 * self.altura(t) and (_letra(x.norm)[0] or re.match(PALABRA_VISTA, x.norm)):
                alineada = (actual.caja[0] - x.caja[0]) * self.W <= 0.5 * self.alto(x)
                return (x, intermedios) if alineada else (None, [])
            if abs(self.alto(x) - self.alto(t)) > 0.25 * self.alto(t) or _buscar_escala(x.norm):
                break
            intermedios.append(x)
            actual = x
        return None, []

    def con_descripcion(self, v, lineas):
        """La vista del título grande con estos renglones de arriba como su nombre («DETALLE COLGADOR DE DUCTO» sobre
        «DETALLE ③ SIN ESCALA»); el título grande queda en la etiqueta."""
        nombre = " ".join(_texto_original(x) for x in lineas)
        self.usados.update(id(x) for x in lineas)
        v["etiqueta"] = [nombre] + v["etiqueta"]
        v["nombre"] = v["titulo"] = nombre
        v["caja_etiqueta"] = union([v["caja_etiqueta"]] + [x.caja for x in lineas])
        v["cajas_etiqueta"] = [x.caja for x in lineas] + v.get("cajas_etiqueta", [])
        n = " ".join(x.norm for x in lineas)
        v["subtipo"] = v["subtipo"] or _subtipo(n, v["tipo"])
        if v["tipo"] == "vista":  # «VISTA» grande: la descripción dice qué vista es («CORTE TÍPICO DE …»)
            v["tipo"] = _clasificar_etiqueta([n])[0]
        return v

    # -------------------------------------------------------------- título
    @staticmethod
    def parece_titulo(n):
        if len(n) > 70 or not re.search(r"[A-Z]{3,}", n) or n.endswith(":") or re.match(NIVEL, n):
            return False
        if re.match(r"^[A-Z][A-Z0-9 .()/-]{2,40}:\s*\S", n) and not PIEZA_Y_VISTA.match(n):
            return False  # «ESTIMATED WEIGHT: 60LB.», «MATERIAL: SEE NOTE 4.»: un dato bajo el título, no un título
        return not re.match(r"^\(?\s*(SEE|VER|REF|NOTE|NOTA|TYP|TIP)\b", n)

    def leer(self):
        salida = []
        for t in self.renglones:
            if id(t) not in self.usados and not self.ocupado(t):
                v = self.vista(t)
                if v:
                    salida.append(v)
        return salida

    # palabras de un rótulo que no es título de vista aunque esté subrayado y en letra mayor
    NO_ESQUEMA = (r"\b(NOTES?|NOTAS?|LEGENDS?|LEYENDAS?|TABLES?|TABLAS?|LISTS?|LISTAS?|REVISIONS?|REVISION(ES)?|"
                  r"REFERENCES?|REFERENCIAS?|ABBREVIATIONS?|ABREVIATURAS?|SYMBOLS?|SIMBOLOS?|INDEX|INDICE|DRAWINGS|PLANOS)\b")

    def titulos_de_esquema(self):
        """Títulos de una hoja sin vistas rotuladas (esquema, diagrama o plano de ubicación): renglones subrayados en
        letra mayor que la de la hoja, de al menos dos palabras, fuera de tablas, notas, celdas y cajetín. Una hoja con
        lista de planos no es un esquema: su título es el de la lista."""
        if any(x.get("tipo") == "lista_planos" for x in getattr(self.hoja, "tablas", [])):
            return []
        salida = []
        for t in self.renglones:
            if id(t) in self.usados or self.ocupado(t) or self.en_celda(t):
                continue
            if len(re.findall(r"[A-Z]{3,}", t.norm)) < 2 or re.search(self.NO_ESQUEMA, t.norm):
                continue
            v = self.vista(t, esquema=True)
            if v:
                v["subtipo"] = v["subtipo"] or "esquema"  # título del diagrama, no de una vista proyectada
                salida.append(v)
        return salida

    def escala_debajo(self, ultima, filas):
        """Fila con la escala bajo el título, pasando por leyendas en letra menor («ESTIMATED WEIGHT: 60LB.»). Si no
        hay, la escala escrita a la derecha en la misma línea, en letra menor («DETAIL B  (2:1)»)."""
        for fila in filas[:3]:
            e = _buscar_escala(" ".join(x.norm for x in fila), any(x.origen == "ocr" for x in fila))
            if e and (e[0] or e[2]) and self.altura(ultima) >= 0.9 * min(self.altura(x) for x in fila):
                return fila, e  # un título no es más chico que la escala que lleva debajo
            if any(self.altura(x) >= 0.95 * self.altura(ultima) for x in fila):
                break  # otro título del mismo tamaño: la escala de más abajo es suya
        x0, y0, x1, y1 = self.caja_mm(ultima.caja)
        h = y1 - y0
        der = self.columna(ultima)[1]
        for x in self.entre(ultima.cy - h / self.H, ultima.cy + h / self.H):
            if x is ultima or id(x) in self.usados or x.caja[0] >= der:
                continue
            a0, b0, a1, b1 = self.caja_mm(x.caja)
            if 0 <= a0 - x1 <= 3 * h and abs(b1 - y1) <= 0.35 * h and self.altura(x) <= self.altura(ultima):
                e = _buscar_escala(x.norm, x.origen == "ocr")
                if e and (e[0] or e[2]):
                    return [x], e
        return [], None

    @staticmethod
    def filas_referencia(filas, fila_escala):
        """Textos con el número de otro plano en los renglones entre el título y su escala («VER NUMERACIÓN EN PLANOS
        5184-0002-M-0001 Y 5184-0002-M-0002» sobre «SIN ESCALA»): el plano de referencia de la vista."""
        hasta = next((i for i, f in enumerate(filas) if fila_escala and any(x is fila_escala[0] for x in f)), 0)
        return [x for f in filas[:hasta] for x in f if re.search(CODIGO_PLANO, x.norm)]

    def filas_leyenda(self, t, filas, fila_escala):
        """Renglones de la leyenda que sigue a la escala, al ras del título y en la letra de la escala («PESO APROXIMADO:
        150 LB», «ACERO ASTM A36»): son parte del rótulo de la vista, no cotas ni notas."""
        desde = next((i for i, f in enumerate(filas) if fila_escala and any(x is fila_escala[0] for x in f)), None)
        if desde is None:
            return []
        altura = max(self.altura(x) for x in fila_escala)
        x_titulo = min(x.caja[0] for x in [t] + fila_escala)
        salida, previa = [], filas[desde]
        for fila in filas[desde + 1:desde + 3]:
            alto = max(self.alto(x) for x in previa)
            # al ras del título y al paso de renglón: una llamada del dibujo cercana no está alineada con el rótulo
            if (fila[0].cy - previa[0].cy) * self.H > 1.8 * alto or abs(fila[0].caja[0] - x_titulo) * self.W > 0.6 * alto:
                break
            texto = " ".join(x.norm for x in fila)
            # una leyenda corta con palabras; no una cota o llamada («4 X 1/2-13 UNC», «⌀1 TÍP.»), otra escala, una nota
            # numerada ni un párrafo
            if any(self.altura(x) > 1.1 * altura for x in fila) or not re.search(r"[A-Z]{3,}", texto) or len(texto) > 70 \
                    or _buscar_escala(texto) or re.match(r"\d{1,2}\s*[.)]\s", texto) or self.ocupado(fila[0]) \
                    or re.search(r"[⌀Ø±]|\+/-|\b\d+\s*X\b|\bX\s*\d|\bUN[CF]\b|\bNPT\b|\bTYP\b|\bTIP\b", texto):
                break
            salida.append(fila)
            previa = fila
        return salida

    def vista(self, t, esquema=False):
        """La vista cuyo título empieza en el renglón t, o None. «esquema»: en una hoja sin vistas rotuladas basta que el
        título esté subrayado y en letra mayor (titulos_de_esquema)."""
        n = t.norm
        propia = _buscar_escala(n, t.origen == "ocr")  # la razón sin dos puntos solo se deduce en lo leído por OCR
        pieza_vista = PIEZA_Y_VISTA.match(n)  # «YOKE PLATE B: VISTA LATERAL»: la vista se clasifica por lo que sigue
        n_vista = n[pieza_vista.start("vista"):] if pieza_vista else n
        tipo_letra = _letra(n_vista)[0]  # «SECTION A-A», «B (2 : 1)»
        # «DETAIL B SCALE 2:1», «VISTA FRONTAL ESC. 1:10»: la escala en el mismo renglón no es parte del título
        titulo_n = n[:propia[3]].strip(" -–:,;(") if propia else n
        if not tipo_letra and (not re.search(r"[A-Z]{3,}", titulo_n) or not self.parece_titulo(titulo_n)):
            return None  # el renglón es solo la escala o el plano de referencia, o no parece un título
        # último renglón de una nota («… ON DRAWING 5029-201, ASSEMBLY 1,» / «GENERAL VIEW.»); «SECTION A-A» bajo el
        # nombre de la pieza sí es título si lo confirma su escala, su subrayado, su tamaño o su círculo (más abajo)
        parrafo = self.en_parrafo(t)
        if parrafo and not tipo_letra:
            return None
        lineas = [t]
        while len(lineas) < 4:  # «DETALLE A» / «VISTA TÍPICA - TUBO GUÍA …» / «PIEZA 24C NO MOSTRADA»
            x = self.continuacion(lineas[-1])
            if not x:
                break
            lineas.append(x)
        ultima = lineas[-1]
        titulo_n = " ".join([titulo_n] + [x.norm for x in lineas[1:]])
        filas = self.filas_debajo(ultima)
        fila_escala, escala = ([], propia) if propia else self.escala_debajo(ultima, filas)
        circulo = self.circulo_junto(ultima) or (self.circulo_junto(t) if len(lineas) > 1 else None)
        subrayado = self.subrayada(ultima)
        grande = bool(self.tipica) and self.altura(t) >= 1.4 * self.tipica
        if not escala and not circulo and subrayado:
            # Guía ACP: la descripción subrayada en letra menor sobre el título grande con su círculo y su escala
            # («DETALLE COLGADOR DE DUCTO» sobre «DETALLE ③ SIN ESCALA») es el nombre de esa vista, no otra vista
            mayor, intermedios = self.titulo_mayor_debajo(ultima)
            v = self.vista(mayor) if mayor is not None else None
            if v:
                return self.con_descripcion(v, lineas + intermedios)
        if tipo_letra and (parrafo or (re.match(LETRAS_SECCION, n) and not propia)) and \
                not (escala or subrayado or grande or circulo):
            return None  # «… FOR DETAILS SEE» / «SECTION A-A.» al final de una nota; «C-C» (centro a centro) suelto
        clase_n = titulo_n[pieza_vista.start("vista"):] if pieza_vista else titulo_n  # sin «PIEZA:» delante
        estricta = tipo_letra
        for tp, patron in ETIQUETA_VISTA[_CON_LETRA:_ESTRICTAS]:
            m = re.search(patron, clase_n)
            if not estricta and m and (m.start() == 0 or (tp in ("isometrico", "explosion") and (
                    len(clase_n.split()) <= 4 or escala or subrayado or grande or circulo))):
                estricta = tp  # «… SEE ISOMETRIC …» en medio de un texto largo no es un título
        if not estricta:
            # «Escala» sin valor legible bajo un título subrayado (escaneos)
            sin_valor = (not escala and subrayado and filas and re.match(r"^(SCALE|ESCALA)\b\s*:?$", filas[0][0].norm))
            palabra = re.match(PALABRA_VISTA, clase_n)
            # «SLOPE (1:12)», «GEAR RATIO (3:1)»: una razón entre paréntesis sola no hace de un texto un título de vista
            debil = bool(escala) and escala[5] and not (palabra or subrayado or grande or circulo)
            senal = ((escala and not debil) or sin_valor or (circulo and (subrayado or grande))
                     or (palabra and (subrayado or grande))
                     or (grande and re.search(PALABRA_EN_TITULO, titulo_n))
                     or (esquema and subrayado and grande))
            if not senal or self.en_celda(t) or not self.parece_titulo(titulo_n):
                return None
            if any(re.search(p, titulo_n) for p in TODAS_ETIQUETAS):
                return None  # rótulos del cajetín («Verificado / Escala»)
            if sin_valor:
                fila_escala = filas[0][:1]
        # «B (2 : 1)» de Inventor se clasifica con la escala, que es lo que la distingue de una letra suelta; en un título
        # de varios renglones la letra es la del primero («SECCIÓN C-C» / «24C. BASE DEL CILINDRO»)
        renglones_n = [n_vista] + [x.norm for x in lineas[1:]] if tipo_letra else [clase_n]
        tipo, letra = _clasificar_etiqueta(renglones_n)
        titulo = " ".join([_texto_titulo(t, propia if len(titulo_n) > 2 else None)] + [_texto_original(x) for x in lineas[1:]])
        numerado = re.match(NUMERADO, titulo_n)  # «1. Refuerzo 1», «2.- C.V. BODY», «24D. ESPACIADOR»: la pieza 1, 2, 24D
        # «DETALLE 2», «CORTE 1-1», «DETAIL NO. 3»: el número identifica la vista (la «letra» queda para las letras)
        numero = re.match(rf"^(?:HALF\s+)?(?:SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW|VISTA)\s+(?:N[O°º]?\.?\s*)?{_C}"
                          rf"(\d{{1,2}}){_C}(?:\s*-\s*{_C}\1{_C})?{_FIN}", titulo_n)
        identificador = circulo[3].norm if circulo else (  # normalizado: el OCR puede leer la letra en minúscula
            _letra(renglones_n[0])[2] or (numero.group(1) if numero else "") or _pieza(numerado, t)
            or _piezas_en_titulo(titulo_n, titulo))
        if circulo and not letra and re.fullmatch(r"[A-Z]{1,2}", identificador):
            letra = identificador  # «Ⓐ SECTION - OPERATOR BEAM»: la letra del círculo es la de la sección
        escala_texto, escala_declarada, sin_escala = escala[:3] if escala else ("", None, False)
        # etiqueta: el título y, de la fila de abajo, la escala y los planos de referencia (no las cotas vecinas)
        etiqueta_escala = [x for x in fila_escala if _buscar_escala(x.norm) or re.search(CODIGO_PLANO, x.norm)] or fila_escala
        referencia = _referencias(" ".join(_sin_escala(x.norm) for x in etiqueta_escala))
        if not referencia and not fila_escala and not propia and filas and \
                all(re.fullmatch(rf"(?:{CODIGO_PLANO}[\s,;]*)+", x.norm) for x in filas[0]):
            etiqueta_escala = filas[0]  # «M-3810» bajo un título sin escala
            referencia = _referencias(" ".join(x.norm for x in etiqueta_escala))
        # entre el título y su escala, el renglón con otro plano («VER NUMERACIÓN EN PLANOS 5184-0002-M-0001 Y …»)
        etiqueta_ref = self.filas_referencia(filas, fila_escala)
        if etiqueta_ref and not referencia:
            referencia = _referencias(" ".join(x.norm for x in etiqueta_ref))
        en_circulo = self.referencia_en_circulo(circulo) if circulo and not referencia else []
        if en_circulo:
            referencia = en_circulo[0].norm
        # bajo la escala, la leyenda de la vista en la misma letra («PESO APROXIMADO: 150 LB», «ACERO ASTM A36»)
        leyenda = self.filas_leyenda(ultima, filas, fila_escala)
        en_leyenda = [x for f in leyenda for x in f]
        self.usados.update(id(x) for x in lineas + etiqueta_ref + etiqueta_escala + en_circulo + en_leyenda)
        caja_circulo = None
        if circulo:
            self.usados.add(id(circulo))
            cx, cy, r, _ = circulo
            caja_circulo = (max(0.0, (cx - r) / self.W), max(0.0, (cy - r) / self.H), min(1.0, (cx + r) / self.W),
                            min(1.0, (cy + r) / self.H))
        etiqueta = [titulo] + [" ".join(x.texto for x in fila) for fila in (etiqueta_ref, etiqueta_escala) if fila]
        cajas = [x.caja for x in lineas + etiqueta_ref + etiqueta_escala + en_leyenda] + ([caja_circulo] if caja_circulo else [])
        return {"nombre": titulo, "titulo": titulo, "tipo": tipo, "subtipo": _subtipo(titulo_n, tipo), "letra": letra,
                "identificador": identificador, "referencia": referencia, "escala": None, "escala_texto": escala_texto,
                "escala_declarada": escala_declarada, "sin_escala": sin_escala, "etiqueta": etiqueta, "caja": None,
                "leyenda": " / ".join(" ".join(x.texto for x in f) for f in leyenda),
                "caja_etiqueta": union(cajas),
                # cada renglón del rótulo por separado: la unión de un título de varios renglones de largo distinto
                # abarca también lo que queda al lado del renglón corto (una cota junto a «DETALLE A»)
                "cajas_etiqueta": cajas,
                "caja_identificador": caja_circulo, "subrayada": subrayado, "rotacion": 0, "origen": "texto",
                # la razón se dedujo de una lectura del OCR («SCALE: 1.100» → 1:100): es inferencia, no lo escrito
                "escala_inferida": bool(escala and len(escala) > 6 and escala[6])}


def _texto_titulo(t, escala=None):
    """Texto original del título; sin la escala si venía en el mismo renglón («DETAIL B SCALE 2:1» → «DETAIL B»)."""
    texto = _texto_original(t)
    if not escala:
        return texto
    corte = texto[:escala[3]]
    if normalizar(corte) != t.norm[:escala[3]].strip():  # normalizar quita el espacio final del corte
        corte = t.norm[:escala[3]]  # el texto original no se alinea con el normalizado
    return corte.strip(" -–:,;(")
