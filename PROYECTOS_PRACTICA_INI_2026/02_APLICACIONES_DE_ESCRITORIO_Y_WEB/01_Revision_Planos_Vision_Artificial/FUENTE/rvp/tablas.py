"""Tablas del plano a partir del texto posicionado, las líneas y las celdas: lista de partes, lista de planos,
revisiones y otras tablas con título.

- Tablas con encabezado conocido (Ítem, Cant., Rev., Fecha, Descripción…): se ubica la fila de encabezado y se toman
  las filas de encima o de debajo. Cuando hay celdas cerradas por líneas (hoja.celdas), los renglones de una misma
  celda forman una sola fila: nombres apilados en la tabla de revisiones, descripciones de varios renglones, la
  revisión sobre su fecha en la plantilla de la ACP en español («Rev. / Fecha»). Sin celdas, los renglones sin clave
  entre el encabezado y la primera fila van con ella (revisión centrada en su celda). Un PDF de Inventor trae cada
  palabra por separado: las de un mismo rótulo («PART» «NUMBER») se unen y el final de una descripción larga se busca
  más allá del rótulo de su columna. Los rótulos del cajetín pegado a la tabla («VERIFICADO:») no son columnas.
- Dos tablas pegadas lado a lado (una lista larga partida en secciones, cada una con su encabezado) se separan donde
  vuelve a empezar la secuencia de rótulos: una tabla tiene una sola columna de ítem o de revisión. Con los bordes de
  la tabla dibujados (PDF, .idw), lo que empieza al otro lado de un borde no es de la tabla (la tabla vecina, el título
  de una vista, la letra de zona), salvo el texto que desborda una celda sin una línea de por medio. Tampoco lo es un
  renglón más allá de la línea que cierra la tabla, por donde ya no pasan sus bordes ni sus líneas de columna, aunque
  empiece con un número («24. MARCO DE SOPORTE LARGO», el título de una vista sobre la lista); entre las líneas de
  columna sí es de la tabla aunque no lo cierre una línea (revisiones escritas en el área abierta de la tabla de
  revisiones). Sin líneas entre dos columnas, el corte va en el hueco que dejan sus datos (los rótulos van centrados y
  los datos a la izquierda).
- El título partido en varios textos («LISTA DE PARTES DE …» bajo el encabezado) es el renglón junto al encabezado o
  junto a la última fila; una observación que nombra otra lista («VER LISTA DE PARTES DEL PLANO …») no lo es.
- En la tabla de revisiones, cada fila trae además «_responsables»: los nombres de las columnas de personas
  (DESIGNED/CHECKED, REVIEWED/APPROVED, SUBMITTED; Dibujado/Verificado, Aprobado), uno por renglón de cada celda. Una
  revisión leída con OCR corrige I y O por 1 y 0 («ABI» → «AB1»).
- Otras tablas dibujadas como cuadrícula («TABLE 1: …», «CONDUIT VALVE LINK ROD LENGTH»): filas de celdas con los
  mismos bordes de columna, una fila de encabezado con rótulos y, si lo hay, el título encima o debajo. Una leyenda
  («LEGENDS», «LEYENDA») no tiene encabezado: todas sus filas son datos (símbolo o código y descripción).
- Si el dibujo está girado dentro de la hoja (texto a 90° o 270°), o una tabla sola lo está, las tablas se buscan
  también en ese sistema y sus cajas se devuelven en el de la hoja.
- Cada tabla deja en «celdas» las cajas de sus celdas (o de sus textos, sin líneas): sus números no son cotas.
- En una lista leída con OCR, la fila cuyo ítem no se leyó («_sin_item») entre los ítems n-1 y n+1 lleva
  «_item_probable» = n: es una inferencia y el ítem sigue vacío.
"""
from __future__ import annotations

import re
from bisect import bisect_left, bisect_right
from dataclasses import replace

from .base_texto import _alto, _unir, agrupar_filas, horizontal, renglones_texto, del_grupo, _solapa
from .documento import normalizar
from .extraccion import CAMPOS as CAMPOS_CAJETIN, PATRON_FECHA
from .modelos import Texto
from .vision import PALABRAS_ROTULO, coincide, contiene, expandir, union


# ------------------------------------------------------------------ tablas
COLUMNAS = {  # con variantes que deja el OCR cuando pierde la «p» o la «t» («Descri ción», «Com onente», «Íte»)
    "item": r"^(ITEM|ITEM\s*(N.?\.?|#)|N.?\s*ITEM|ITEMS?|ITE\s?M?|FIND\s*N.?\.?)$",
    "cantidad": r"^(Q['’]?TY\.?|CANT\.?|CANTIDAD|QUANTITY|CANTI|Q['’]?TY\.?\s*REQ['’]?D\.?|CANT\.?\s*REQ\.?|"
                r"(Q['’]?TY\.?|CANT\.?|CANTIDAD)\s*(PER|POR|/)\s*(ASSY|ASSEMBLY|CONJUNTO|ENSAMBLE|UNIT|UNIDAD)\.?)$",
    "parte": r"^(PART\s*(NUMBER|NO\.?|N.|#|NAME)?|PART|P/N|COMPONENTES?|COM\s?ONENTE|PARTE|DENOMINACION|"
             r"(N.?\.?|NUMERO)\s*DE\s*PARTE|NOMBRE\s*DE\s*(LA\s*)?PARTE|DWG\.?\s*N.?|PLANO\s*N.?|"
             r"N.?\s*DE\s*PLANO|DRAWING\s*(NO\.?|NUMBER))$",
    # la de una tabla de revisiones puede decir de qué es («DESCRIPCIÓN DEL CAMBIO», «DESCRIPTION OF CHANGE»)
    "descripcion": r"^((DESCRIPTION|DESCRIPCION|DESCRI\s?CION)(\s+(OF|DEL?|DE\s+LA)\s+(CHANGES?|CAMBIOS?|REVISION))?|"
                   r"REVISION\s+DESCRIPTION)$",
    "material": r"^MATERIAL(ES)?$",
    "especificacion": r"^(SPECIFICATIONS?|ESPECIFICACION(ES)?|NORMA)$",
    "stock": r"^(ACP\s*STOCK\s*N.?|STOCK\s*N.?|N.?\s*DE\s*INVENTARIO|INVENTARIO)$",
    "observaciones": r"^(REMARKS|OBSERVACION(ES)?|COMMENTS?)$",
    "peso": r"^(((UNIT|TOTAL)\s*)?(WEIGHT|WT\.?)|PESO(\s*(UNITARIO|TOTAL))?)$",
    "revision": r"^(REV\.?|REVISION)$",
    "fecha": r"^(FECHA|DATE)$",
    # personas de la tabla de revisiones, con los mismos nombres que los campos del cajetín (extraccion.CAMPOS)
    "disenado": r"^(DISENADO|DESIGNED)$",
    "dibujado": r"^(DIBUJADO|DIS\./VER\.?|DIB\./VER\.?|DRAWN|DRN\.?|DIB\.?|DIS\.)$",
    "verificado": r"^(VERIFICADO|CHECKED|CHK['’]?D?\.?|CKD\.?|VER\.?)$",
    "revisado": r"^(REVISADO|REVIEWED)$",
    "presentado": r"^(PRESENTADO|SUBMITTED)$",
    "aprobado": r"^(APROBADO|APROB\w{0,2}\.?|APPROVED|APPR\.?|APP['’]?D\.?|APVD\.?|PRES\.|PRES\./APROB\.?)$",
    "torque": r"^TORQUE.*",
    "diametro": r"^DIAMETER.*",
    "ubicacion": r"^(LOCATION|UBICACION)$",
}
PERSONAS = ("disenado", "dibujado", "verificado", "revisado", "presentado", "aprobado")
# «LISTADO DE PARTES DE LA BASE A» (AutoCAD, palabra por palabra bajo el encabezado) también es el título de la lista
TITULO_LISTA = r"\b(LISTA(?:DO)?\s+DE\s+PARTES|PARTS\s+LIST|BILL\s+OF\s+MATERIALS?|LISTA(?:DO)?\s+DE\s+MATERIALES)\b"


# la fila de una tabla de torques o de ajustes puede citar varios ítems («1H, 2F», «1K,2I»)
CLAVE_FILA = {"revision": r"^[A-Z0-9]{1,3}$", "item": r"^\d{1,3}[A-Z]?(\s*[,;]\s*\d{1,3}[A-Z]?)*$"}


def _revision_ocr(valor):
    """Revisión leída con OCR: las letras I y O no se usan como revisión (ASME Y14.35) y el OCR las confunde con 1 y 0
    («ABI» o «ABl» → «AB1», «O» → «0»), como en el cajetín. Solo un código corto (con o sin punto al final): una
    celda con fecha no se toca."""
    v = (valor or "").strip().rstrip(".")
    if not re.fullmatch(r"[A-Za-z0-9|]{1,3}", v):
        return valor
    return v.translate(str.maketrans("l|", "11")).upper().translate(str.maketrans("IO", "10"))


def clave_columna(texto_norm):
    """Clave de un rótulo de columna. Un rótulo doble en un solo texto («DESIGNED/CHECKED») toma la de su primera parte;
    la barra suelta al final («DESIGNED/» sobre «CHECKED») no cuenta."""
    claves = _claves_rotulo(texto_norm)
    return claves[0] if claves else None


def _claves_rotulo(texto_norm):
    """Claves de un rótulo: la del texto entero o, si no la tiene, la de cada parte de un rótulo doble («DESIGNED/CHECKED»
    da disenado y verificado: la columna tiene las dos personas). Todas las partes deben ser rótulos: un dato con barra
    («SPRING/TORQUE ARM», «HUB/MATERIAL») en la primera fila no es un encabezado apilado."""
    t = texto_norm.strip(" :/")
    clave = _clave_simple(t)
    if clave:
        return [clave]
    salida = []
    for parte in (re.split(r"\s*/\s*", t) if "/" in t else []):
        clave = _clave_simple(parte)
        if clave is None:
            return []
        if clave not in salida:
            salida.append(clave)
    return salida


def _clave_simple(t):
    """Clave de un rótulo sin barras. El de una persona puede llevar «BY» o «POR» («APPROVED BY», «DIBUJADO POR»)."""
    for clave, patron in COLUMNAS.items():
        if re.match(patron, t):
            return clave
    m = re.fullmatch(r"(.+?)\s+(BY|POR)", t)
    if m:
        return next((c for c in PERSONAS if re.match(COLUMNAS[c], m.group(1).strip(" :"))), None)
    m = re.fullmatch(r"(.+?)\s*\([A-Z ./\-]{1,12}\)", t)  # con la unidad o una aclaración corta: «QTY (EA)», «PESO (KG)»
    if m:
        return _clave_simple(m.group(1).strip(" :"))
    return None


def _firmas_del_cajetin(tabla):
    """Fila de firmas del cajetín tomada por el encabezado de una tabla («REVISADO: ING. CARLOS JAEN … APROBADO: ING.
    RAÚL R. ROJAS» junto a «PESO APROX.: 18.56 kg» en la Draga AAZ, hoja 4): un rótulo de persona con dos puntos
    seguido, en la misma fila, del nombre (que no es otro rótulo de columna). Una tabla no lleva el valor junto a su
    rótulo; tomarla quitaría al cajetín casi todos sus datos."""
    if tabla.get("tipo") != "tabla":
        return False
    columnas = tabla.get("columnas") or []
    return any(c.rstrip().endswith(":") and clave_columna(normalizar(c)) in PERSONAS
               and clave_columna(normalizar(columnas[i + 1])) is None for i, c in enumerate(columnas[:-1]))


def _solo_personas(claves):
    """Encabezado con rótulos de personas y fechas y ninguna otra columna conocida (ni en los rótulos apilados): son
    los del cajetín («DISEÑADO DIBUJADO REVISADO»), no una tabla."""
    return not (set(claves) - {None, "fecha"} - set(PERSONAS))


class _Lineas:
    """Rectas horizontales y verticales ordenadas por su posición: buscar las que pasan junto a un renglón o entre dos
    columnas no recorre todas las líneas de la hoja (un PDF de Inventor trae cientos de miles de trazos)."""

    def __init__(self, lineas=()):
        h, v = [], []
        for ln in lineas:
            if isinstance(ln[0], str):
                continue
            if abs(ln[1] - ln[3]) < 1e-4:
                h.append((ln[1], min(ln[0], ln[2]), max(ln[0], ln[2])))
            if abs(ln[0] - ln[2]) <= 1e-4:
                v.append((ln[0], min(ln[1], ln[3]), max(ln[1], ln[3])))
        self.h, self.v = sorted(h), sorted(v)
        self.hy, self.vx = [x[0] for x in self.h], [x[0] for x in self.v]

    def horizontales(self, ya, yb):
        """(y, x0, x1) de las horizontales con ya <= y <= yb."""
        return self.h[bisect_left(self.hy, ya):bisect_right(self.hy, yb)]

    def verticales(self, xa, xb):
        """(x, y0, y1) de las verticales con xa <= x <= xb."""
        return self.v[bisect_left(self.vx, xa):bisect_right(self.vx, xb)]


def _indice(lineas):
    return lineas if isinstance(lineas, _Lineas) else _Lineas(lineas)


def _encabezado(fila, lineas=()):
    """Textos de encabezado de una misma tabla dentro de una fila (descarta textos ajenos a la misma altura).

    Con líneas: los que quedan bajo el mismo borde horizontal de la tabla. Sin líneas: grupos sin huecos grandes.
    """
    textos = fila["textos"]
    h = fila["h"]
    y0, y1 = min(t.caja[1] for t in textos), max(t.caja[3] for t in textos)
    tramos = [(a, b, round(y, 3)) for y, a, b in _indice(lineas).horizontales(y0 - 1.5 * h, y1 + 1.5 * h)
              if y0 - 1.5 * h <= y <= y0 + 0.2 * h or y1 - 0.2 * h <= y <= y1 + 1.5 * h]
    # en un escaneo la línea del borde sale cortada; en un PDF viene entera o en tramos que se tocan, y un hueco es el
    # que separa dos tablas vecinas (la lista de partes junto a la tabla de revisiones del cajetín)
    hueco = 0.01 if all(t.origen == "ocr" for t in textos) else 0.002
    unidos = []
    for a, b, y in sorted(tramos, key=lambda x: (x[2], x[0])):
        if unidos and unidos[-1][2] == y and a <= unidos[-1][1] + hueco:
            unidos[-1][1] = max(unidos[-1][1], b)
        else:
            unidos.append([a, b, y])
    mejor, puntos, borde = None, (1, 0), None
    for a, b, _ in unidos:
        grupo = [t for t in textos if a <= t.cx <= b]
        n = sum(1 for t in grupo if clave_columna(t.norm))
        if (n, -(b - a)) > puntos:
            mejor, puntos, borde = grupo, (n, -(b - a)), (a, b)
    if mejor and puntos[0] >= 2:
        # encabezados vecinos que quedaron fuera del borde (tramos sin unir). En un PDF o un .idw las líneas vienen
        # enteras: un encabezado bajo otro borde, separado del de esta tabla, es de la tabla de al lado («LOCATION» de la
        # tabla de largos junto a la lista de partes)
        ajenos = [] if all(t.origen == "ocr" for t in mejor) else \
            [(a, b) for a, b, _ in unidos if b < borde[0] - 0.002 or a > borde[1] + 0.002]
        x0, x1 = min(t.caja[0] for t in mejor), max(t.caja[2] for t in mejor)
        vecinos = [t for t in textos if t not in mejor and clave_columna(t.norm)
                   and min(abs(t.caja[0] - x1), abs(x0 - t.caja[2])) < 25 * h and not any(a <= t.cx <= b for a, b in ajenos)]
        de_revision = any(clave_columna(t.norm) in PERSONAS + ("revision",) for t in mejor) or any(
            clave_columna(t.norm) == "revision" for t in vecinos)
        mejor += [t for t in vecinos if not _rotulo_de_campo(t, de_revision)]
        return _recortar(_una_tabla(sorted(mejor, key=lambda t: t.caja[0]), lineas))
    grupos, actual = [], [textos[0]]
    for a, b in zip(textos, textos[1:]):
        if b.caja[0] - a.caja[2] > 25 * h:
            grupos.append(actual)
            actual = []
        actual.append(b)
    grupos.append(actual)
    return _recortar(_una_tabla(max(grupos, key=lambda g: sum(1 for t in g if clave_columna(t.norm))), lineas))


IDENTIDAD = ("item", "revision")  # columnas que identifican cada fila: una tabla tiene una sola


def _rotulo_entero(t, grupo, lineas):
    """Clave del rótulo entero al que pertenece una palabra: con las palabras pegadas a ella en su renglón, sin una
    línea de por medio (un PDF de Inventor trae «ÍTEM» «DE» «INVENTARIO» por separado: ese «ÍTEM» no es otra columna
    de ítem)."""
    h = _alto(t)
    fila = sorted((u for u in grupo if abs(u.cy - t.cy) < 0.5 * h), key=lambda u: u.caja[0])
    a = b = fila.index(t)

    def pegadas(p, q):
        return -0.3 * h <= q.caja[0] - p.caja[2] <= 0.8 * h and not _linea_entre(lineas, p, q)

    while a > 0 and pegadas(fila[a - 1], fila[a]):
        a -= 1
    while b < len(fila) - 1 and pegadas(fila[b], fila[b + 1]):
        b += 1
    return clave_columna(normalizar(" ".join(u.texto for u in fila[a:b + 1])))


def _una_tabla(grupo, lineas=()):
    """Rótulos de una sola tabla. Dos tablas lado a lado con el encabezado a la misma altura (una lista de partes larga
    partida en secciones, cada una con sus rótulos) quedan bajo un mismo borde si están pegadas o casi: como una tabla
    no repite la columna que identifica sus filas (ítem o revisión), se parte donde la secuencia de rótulos vuelve a
    empezar y queda la parte con más rótulos; la otra se lee después, con los textos que sobran."""
    claves = [clave_columna(t.norm) for t in grupo]
    clave = next((k for k in IDENTIDAD if claves.count(k) >= 2), None)
    if clave is None:
        return grupo
    lineas = _indice(lineas)
    pos = [i for i, c in enumerate(claves) if c == clave and _rotulo_entero(grupo[i], grupo, lineas) == clave]
    if len(pos) < 2:
        return grupo
    primera = next(c for c in claves if c)
    # con el ítem a la derecha («DESCRIPCIÓN … ÍTEM | DESCRIPCIÓN … ÍTEM») el corte va antes de la primera columna
    cortes = [next((m for m in range(i + 1, j + 1) if claves[m] == primera), j) for i, j in zip(pos, pos[1:])]
    partes = [grupo[a:b] for a, b in zip([0] + cortes, cortes + [len(grupo)])]
    return max(partes, key=lambda g: sum(1 for t in g if clave_columna(t.norm)))


def _rotulo_de_campo(t, de_revision):
    """Rótulo vecino que es un campo del cajetín y no una columna más: termina en dos puntos («VERIFICADO:», «FECHA:»,
    seguido de su valor) o es de una persona o una fecha junto a una tabla sin columnas de personas ni de revisión (la
    lista de partes pegada al cajetín: sus rótulos quedan a la altura del encabezado de la lista)."""
    if t.texto.rstrip().endswith(":"):
        return True
    return not de_revision and clave_columna(t.norm) in PERSONAS + ("fecha",)


def _recortar(grupo):
    """En un escaneo, el borde de la tabla puede seguir más allá (marco, cajetín): los textos de los extremos que no son
    encabezados conocidos (letras de zona, rótulos vecinos) no son columnas de la tabla.

    En la tabla de revisiones del formato ACP 2025 (Anexos 32-33, Draga AAZ) el encabezado «REV. · DESCRIPCIÓN · DIS. ·
    PRES.» comparte fila y borde con las casillas «HOJA» y «TAMAÑO:» del cajetín, que llevan su valor debajo («1 DE 5»,
    «A3»): los rótulos de campos del cajetín sin clave de columna en los extremos no son columnas de la tabla (si lo
    fueran, el cajetín perdería la hoja y el tamaño). Solo en una tabla de revisiones: en una lista de planos «SHEET»
    sí es una columna."""
    if not grupo:
        return grupo
    claves = [i for i, t in enumerate(grupo) if clave_columna(t.norm)]
    if not claves:
        return grupo
    if all(t.origen == "ocr" for t in grupo):
        return grupo[claves[0]:claves[-1] + 1]
    tipos = {clave_columna(t.norm) for t in grupo}
    if "revision" not in tipos or tipos & {"item", "cantidad", "parte"}:
        return grupo
    a, b = 0, len(grupo)
    while a < claves[0] and coincide(grupo[a].norm, ROTULOS_CAJETIN):
        a += 1
    while b - 1 > claves[-1] and coincide(grupo[b - 1].norm, ROTULOS_CAJETIN):
        b -= 1
    return grupo[a:b]


PRIORIDAD_CLAVE = ("item", "revision", "cantidad", "parte", "descripcion")


def _limites_columnas(lineas, x0, x1, y0, y1):
    """Abscisas de las líneas verticales que cruzan la fila de encabezado."""
    ym = (y0 + y1) / 2
    xs = sorted(x for x, ya, yb in _indice(lineas).verticales(x0 - 0.004, x1 + 0.004) if ya <= ym <= yb)
    unicos = []
    for x in xs:
        if not unicos or x - unicos[-1] > 0.0015:
            unicos.append(x)
    return unicos


def _borde_exterior(lineas, cab, y0, y1, lado):
    """Línea del borde derecho (lado=1) o izquierdo (-1) de la tabla cuando queda lejos del rótulo del extremo (la
    columna ancha de las descripciones, con el rótulo centrado): la primera vertical que cruza el encabezado más allá
    del rótulo, si en ella terminan las líneas horizontales del encabezado (una línea de una vista vecina no). None si
    no la hay."""
    lineas = _indice(lineas)
    h, ym = y1 - y0, (y0 + y1) / 2
    x = max(t.caja[2] for t in cab) if lado > 0 else min(t.caja[0] for t in cab)
    xs = sorted((v for v, ya, yb in lineas.verticales(x, x + 0.25) if ya <= ym <= yb) if lado > 0 else
                (v for v, ya, yb in lineas.verticales(x - 0.25, x) if ya <= ym <= yb), reverse=lado < 0)
    if not xs:
        return None
    for _, a, b in lineas.horizontales(y0 - 1.5 * h, y1 + 1.5 * h):
        if a <= x <= b and abs((b if lado > 0 else a) - xs[0]) <= 0.003:
            return xs[0]
    return None


# palabras de enlace: un rótulo no termina en ellas ni las tiene solas («N° DE» «PARTE», «# OF» «VALVES», «PESO» «POR»)
ENLACE = r"(DE|DEL|LA|LAS|LOS|EL|POR|PARA|Y|EN|OF|THE|PER|FOR|AND|IN|ON|TO|&|/)"


def _unir_palabras(cab, lineas):
    """Rótulos de varias palabras que el PDF trae por separado (Inventor: «PART» «NUMBER», «ACP» «STOCK» «N°»): las
    palabras de una misma celda del encabezado, a un espacio y sin una línea entre ellas, forman un solo rótulo. Solo en
    un encabezado con líneas de columna (sin ellas, la celda no se distingue del hueco entre columnas). Una palabra que
    ya es rótulo solo se une si juntas forman otro («PART» «NUMBER», «APPROVED» «BY») o si las une una palabra de enlace
    («N°» «DE» «PARTE», «DESCRIPCIÓN» «DEL» «CAMBIO»): «REV.» «FECHA» siguen separadas aunque falte la línea entre
    ellas."""
    if len(cab) < 2:
        return cab
    y0, y1 = min(t.caja[1] for t in cab), max(t.caja[3] for t in cab)
    if not _limites_columnas(lineas, min(t.caja[0] for t in cab), max(t.caja[2] for t in cab), y0, y1):
        return cab
    grupos = [[cab[0]]]
    for a, b in zip(cab, cab[1:]):
        h = max(_alto(a), _alto(b))
        junto = -0.3 * h <= b.caja[0] - a.caja[2] <= 0.8 * h and abs(a.cy - b.cy) < 0.5 * h
        sueltas = not clave_columna(_unir(grupos[-1]).norm) and not clave_columna(b.norm)
        enlace = re.search(rf"(^|\s){ENLACE}$", _unir(grupos[-1]).norm) or re.fullmatch(ENLACE, b.norm.strip(" ."))
        if junto and not _linea_entre(lineas, a, b) and (sueltas or enlace or clave_columna(_unir(grupos[-1] + [b]).norm)):
            grupos[-1].append(b)
        else:
            grupos.append([b])
    return [g[0] if len(g) == 1 else _unir(g) for g in grupos]


def _celda_de(celdas, x, y):
    """La celda más chica que contiene el punto."""
    mejor, area = None, None
    for c in celdas:
        if c[0] <= x <= c[2] and c[1] <= y <= c[3]:
            a = (c[2] - c[0]) * (c[3] - c[1])
            if area is None or a < area:
                mejor, area = c, a
    return mejor


def _linea_entre(lineas, a, b):
    """Hay una línea vertical entre dos textos de un mismo renglón (borde de celda o de tabla)."""
    izq, der = (a, b) if a.cx <= b.cx else (b, a)
    xa, xb = izq.caja[2], der.caja[0]
    y = (a.cy + b.cy) / 2
    return any(ya <= y <= yb for _, ya, yb in lineas.verticales(min(xa, xb) - 1e-4, max(xa, xb) + 1e-4))


def _en_frase(t, renglon, lineas):
    """El texto es una palabra de una frase de su celda: lo sigue o lo precede, a un espacio y sin una línea entre
    ellos, una palabra que no es rótulo. En un PDF que trae cada palabra por separado (Inventor), el «VER» de «VER PLANO
    5807-431.» en la fila pegada al encabezado no es un rótulo apilado («VER.» de verificado)."""
    h = _alto(t)
    for u in renglon:
        if u is t or clave_columna(u.norm):
            continue
        hueco = u.caja[0] - t.caja[2] if u.cx > t.cx else t.caja[0] - u.caja[2]
        if -0.3 * h <= hueco <= 0.8 * h and not _linea_entre(lineas, t, u) \
                and not clave_columna(_unir(sorted([t, u], key=lambda x: x.cx)).norm):  # «DRAWN» «BY» sí es un rótulo
            return True
    return False


def _con_desbordes(renglon, dentro, lineas):
    """Textos del renglón pegados a uno de la tabla, sin una línea vertical entre ellos: una celda puede seguir más allá
    del encabezado (descripción larga que el OCR partió en dos: «Cabeza cilíndrica, 3/16" -» «24 UNC de …»)."""
    tomados = {id(t) for t in dentro}
    salida = list(dentro)
    cambio = True
    while cambio:
        cambio = False
        for t in renglon:
            if id(t) in tomados:
                continue
            for d in salida:
                h = max(_alto(t), _alto(d))
                hueco = t.caja[0] - d.caja[2] if t.cx > d.cx else d.caja[0] - t.caja[2]
                if -0.5 * h <= hueco <= 1.5 * h and not _linea_entre(lineas, d, t):
                    salida.append(t)
                    tomados.add(id(t))
                    cambio = True
                    break
    return sorted(salida, key=lambda t: t.caja[0])


def _unir_por_celdas(candidatas, celda_de, clave_fila, k_clave, columna_de, banda=None):
    """Une los renglones de una misma fila de la tabla: cada renglón sin clave (ítem o revisión) va con la fila cuya
    celda de la clave (celda_de(texto)) lo abarca (nombres apilados en «DESIGNED/CHECKED», descripciones de varios
    renglones). banda(celda, alto) alarga la celda de la clave hasta el fondo de la fila: en la plantilla de la ACP en
    español la revisión y la fecha van en dos celdas, una sobre otra, junto a la descripción que abarca las dos. Un
    renglón con un valor que no es clave en esa columna (la fecha bajo la revisión) también se une.

    Si la celda de una clave abarca otra clave (falta la línea entre dos filas en un escaneo), no se usa. En un escaneo,
    un renglón con cantidad o fecha propias tampoco se une a una fila que ya tiene la suya: es otra fila cuyo ítem no
    leyó el OCR y la línea entre las dos se perdió (queda como fila sin ítem). Las filas con celda guardan su caja
    («celda») para saber si siguen pegadas al encabezado aunque sean altas.
    """
    patron = CLAVE_FILA[clave_fila]
    con_clave = []
    for d in candidatas:
        t = next((t for t in d["textos"] if columna_de(t) == k_clave), None)
        if t is not None and re.fullmatch(patron, d["celdas"].get(clave_fila, "").strip(" .")):
            con_clave.append((d, t))
    tramos = {}
    for d, t in con_clave:
        c = celda_de(t)
        if c is None or c[3] - c[1] > 8 * d["h"]:
            continue
        for caja in ([banda(c, d["h"])] if banda else []) + [c]:
            if not any(o is not d and caja[1] <= ot.cy <= caja[3] for o, ot in con_clave):
                tramos[id(d)] = caja
                break
    if not tramos:
        return candidatas
    duenos = {id(d): d for d, _ in con_clave if id(d) in tramos}
    extras = {}
    for u in candidatas:
        if re.fullmatch(patron, u["celdas"].get(clave_fila, "").strip(" .")):
            continue
        quien = [k for k, c in tramos.items() if c[1] < u["cy"] < c[3]]
        if len(quien) != 1:
            continue
        if all(t.origen == "ocr" for t in u["textos"]) and {"cantidad", "fecha"} & set(u["celdas"]) & set(
                duenos[quien[0]]["celdas"]):
            continue
        extras.setdefault(quien[0], []).append(u)
    unidos = {id(u) for lista in extras.values() for u in lista}
    salida = []
    for d in candidatas:
        if id(d) in unidos:
            continue
        if id(d) in duenos:
            d = dict(_unir_renglones([d] + extras.get(id(d), [])), celda=tramos[id(d)])
        salida.append(d)
    return salida


def _separar_fecha(celdas_f):
    """Revisión y fecha en la misma celda («Rev. / Fecha» de la plantilla en español: «A» sobre «16-Nov-2016»): la
    fecha pasa a su columna."""
    m = re.fullmatch(r"([A-Z0-9]{1,3})\s+(.+)", celdas_f.get("revision", "").strip())
    if m and not celdas_f.get("fecha") and re.fullmatch(rf"\s*({PATRON_FECHA})\s*", normalizar(m.group(2))):
        celdas_f["revision"], celdas_f["fecha"] = m.group(1), m.group(2).strip()


def _unir_renglones(grupo):
    """Renglones de una misma fila en uno solo (el primero, el de la clave, da su altura y su posición): el texto de
    cada celda en orden de lectura, de arriba hacia abajo."""
    orden = sorted(grupo, key=lambda r: r["cy"])
    celdas_f = {}
    for r in orden:
        for k, v in r["celdas"].items():
            celdas_f[k] = (celdas_f.get(k, "") + " " + v).strip()
    return dict(grupo[0], celdas=celdas_f, cajas=[c for r in orden for c in r["cajas"]],
                textos=[t for r in orden for t in r["textos"]])


def _tipo(claves, todas, columnas, titulo):
    """Tipo de tabla por sus columnas y su título."""
    tipo = "tabla"
    titulo_lista = re.search(r"\b(LISTA(?:DO)?\s+DE\s+PARTES|PARTS\s+LIST|BILL\s+OF\s+MATERIALS?)\b", normalizar(titulo))
    if ("item" in claves and (("parte" in claves and ("cantidad" in claves or "descripcion" in claves))
                              or {"cantidad", "descripcion"} <= set(claves))) \
            or {"cantidad", "parte", "descripcion"} <= set(claves) or (titulo_lista and len(claves) >= 2):
        tipo = "lista_partes"  # sin la columna «Parte» o «Ítem» cuando el OCR no la leyó: por las otras o por su título
    if any(re.search(r"DWG|PLANO|DRAWING", t.norm) for t, c in columnas if c == "parte") and "material" in claves:
        tipo = "lista_planos"
    # sin «Descripción» cuando el OCR no la leyó: Rev. con fecha y firmas. Con ítem o cantidad es una lista con la
    # revisión de cada parte o plano (columna «REV» de una lista de partes), no la tabla de revisiones
    if "revision" in todas and not {"item", "cantidad"} & set(todas) and (
            "descripcion" in todas or ("fecha" in todas and todas & set(PERSONAS))):
        tipo = "revisiones"
    return tipo


def _responsables(textos, claves, columna_de):
    """Nombres de las columnas de personas de una fila de revisión, uno por renglón de cada celda: en una celda
    «DESIGNED/CHECKED» van dos nombres apilados («J. PÉREZ» sobre «A. GÓMEZ»)."""
    por_columna = {}
    for t in textos:
        i = columna_de(t)
        if claves[i] in PERSONAS:
            por_columna.setdefault(i, []).append(t)
    return [" ".join(t.texto for t in f["textos"]) for i in sorted(por_columna) for f in agrupar_filas(por_columna[i])]


def _cuerpo(filas, i_enc, x0, x1):
    """Textos de las filas seguidas del encabezado en el ancho de sus rótulos, del lado con más filas: el cuerpo de una
    tabla sin líneas (del otro lado puede ir su título, que cruza las columnas)."""
    lados = []
    for paso in (-1, 1):
        tomadas, previa, i = [], filas[i_enc], i_enc + paso
        while 0 <= i < len(filas):
            f = filas[i]
            dentro = [t for t in f["textos"] if x0 - 0.01 <= t.cx <= x1 + 0.01]
            if dentro:
                if abs(f["cy"] - previa["cy"]) > 2.6 * max(f["h"], previa["h"]):
                    break
                tomadas.append(dentro)
                previa = f
            i += paso
        lados.append(tomadas)
    return [t for fila in max(lados, key=len) for t in fila]


def _hueco_entre(cuerpo, a, b, h):
    """Corte entre dos columnas sin una línea entre ellas: el mayor hueco que dejan los textos del cuerpo entre los
    centros de sus rótulos a y b, entre dos textos y de media letra o más. Los rótulos suelen ir centrados y los datos
    alineados a la izquierda: el punto medio entre rótulos puede caer dentro de una celda (el «BUJE» de una descripción
    bajo «CANTIDAD»). Sin hueco, el punto medio entre los rótulos."""
    xa, xb = a.cx, b.cx
    tramos = sorted((max(t.caja[0], xa), min(t.caja[2], xb)) for t in cuerpo if t.caja[2] > xa and t.caja[0] < xb)
    mejor, ancho, fin = None, 0.6 * h, None
    for p, q in tramos:
        if fin is not None and p - fin > ancho:
            mejor, ancho = (fin + p) / 2, p - fin
        fin = q if fin is None else max(fin, q)
    return mejor if mejor is not None else (a.caja[2] + b.caja[0]) / 2


def _tabla_de_textos(textos, lineas=(), estricta=False, celdas=()):
    textos = [t for t in textos if horizontal(t)]
    if not textos:
        return None
    lineas = _indice(lineas)
    filas = agrupar_filas(textos)
    mejor, puntos = None, 0
    for i, f in enumerate(filas):
        if sum(1 for t in f["textos"] if clave_columna(t.norm)) <= max(puntos, 1):
            continue  # no puede superar al mejor encabezado: se evita buscar sus bordes
        n = sum(1 for t in _encabezado(f, lineas) if clave_columna(t.norm))
        if n > puntos:
            mejor, puntos = i, n
    if mejor is None or puntos < 2:
        return None
    fila_enc = filas[mejor]
    cab = _unir_palabras(_encabezado(fila_enc, lineas), lineas)
    x0, x1 = min(t.caja[0] for t in cab), max(t.caja[2] for t in cab)
    # encabezados apilados en dos líneas (p. ej. «DIBUJADO» sobre «VERIFICADO») en filas vecinas
    apilados = [t for f in filas if f is not fila_enc and abs(f["cy"] - fila_enc["cy"])
                <= (2.2 if all(t.origen == "ocr" for t in f["textos"]) else 1.8) * fila_enc["h"]
                for t in f["textos"] if clave_columna(t.norm) and x0 - 0.02 <= t.cx <= x1 + 0.02
                and not _en_frase(t, f["textos"], lineas)]
    if apilados:
        cab = sorted(cab + apilados, key=lambda t: t.caja[0])
    excluidos = {id(t) for t in apilados}
    y0, y1 = min(t.caja[1] for t in cab), max(t.caja[3] for t in cab)
    bordes = _limites_columnas(lineas, x0 - 0.03, x1 + 0.03, y0, y1)
    if bordes:  # el borde exterior de una columna ancha puede quedar lejos de su rótulo
        if any(t.cx > bordes[-1] for t in cab) and (v := _borde_exterior(lineas, cab, y0, y1, 1)) is not None:
            bordes.append(v)
        if any(t.cx < bordes[0] for t in cab) and (v := _borde_exterior(lineas, cab, y0, y1, -1)) is not None:
            bordes.insert(0, v)
    lineas_reales = set(bordes)  # las que se agregan abajo con el extremo de los rótulos no son líneas
    columnas = []
    for t in cab:
        clave = clave_columna(t.norm) or re.sub(r"\W+", "_", t.norm.lower()).strip("_")
        previo = next((c for c in columnas if min(c[0].caja[2], t.caja[2]) - max(c[0].caja[0], t.caja[0])
                       > 0.5 * min(c[0].caja[2] - c[0].caja[0], t.caja[2] - t.caja[0])), None)
        if previo is not None:  # misma columna, otra línea del encabezado («Rev.» sobre «Fecha»)
            previo[2].append((t.cy, t.texto))
            if clave_columna(t.norm):
                previo[3].update(_claves_rotulo(t.norm))
                if previo[1] not in COLUMNAS or (clave in PRIORIDAD_CLAVE and (
                        previo[1] not in PRIORIDAD_CLAVE or PRIORIDAD_CLAVE.index(clave) < PRIORIDAD_CLAVE.index(previo[1]))):
                    previo[1] = clave  # la revisión o el ítem identifican la fila: son la clave de la columna
            continue
        columnas.append([t, clave, [(t.cy, t.texto)], {clave, *_claves_rotulo(t.norm)}])
    # rótulo de dos líneas en un solo nombre («DESIGNED/» sobre «CHECKED»: «DESIGNED / CHECKED»)
    nombres = {id(t): " / ".join(p for p in (x.strip().rstrip("/").strip() for _, x in sorted(n)) if p)
               for t, _, n, _ in columnas}
    claves_todas = set().union(*(c[3] for c in columnas)) if columnas else set()
    columnas = [(t, c) for t, c, _, _ in columnas]
    limites = None
    if bordes:
        # el borde exterior puede no cruzar el encabezado: se completa con el extremo de los textos
        if any(t.cx < bordes[0] for t in cab):
            bordes.insert(0, x0 - 0.001)
        if any(t.cx > bordes[-1] for t in cab):
            bordes.append(x1 + 0.001)
    cuerpo = None
    if len(bordes) >= 2:
        intervalos = list(zip(bordes, bordes[1:]))
        nuevas, nuevos_limites = [], []
        por_ocr = all(t.origen == "ocr" for t in cab)
        for k, (a, b) in enumerate(intervalos):
            dentro = [(t, c) for t, c in columnas if a <= t.cx <= b]
            if not dentro and por_ocr and 0 < k < len(intervalos) - 1 and b - a > 0.01:
                # columna entre otras cuyo encabezado no leyó el OCR: se conserva sin nombre para no mezclar su texto
                hueco = Texto(texto="(sin título)", caja=(a, y0, b, y1), origen="ocr", norm="(SIN TITULO)")
                nombres[id(hueco)] = "(sin título)"
                nuevas.append((hueco, f"sin_titulo_{k}"))
                nuevos_limites.append((a, b))
                continue
            if not dentro:
                continue
            # varios encabezados en un mismo intervalo (falta la línea entre ellos): se parte por el hueco de los datos
            if len(dentro) > 1 and cuerpo is None:
                cuerpo = _cuerpo(filas, mejor, x0, x1)
            cortes = [a] + [_hueco_entre(cuerpo, p, q, fila_enc["h"]) for (p, _), (q, _) in zip(dentro, dentro[1:])] + [b]
            nuevas += dentro
            nuevos_limites += list(zip(cortes, cortes[1:]))
        if len(nuevas) >= 2:
            columnas, limites = nuevas, nuevos_limites
            x0, x1 = min(x0, limites[0][0]), max(x1, limites[-1][1])
    if limites is None:
        # sin líneas: el corte entre dos columnas va en el hueco que dejan sus datos o, si no lo hay, en el punto medio
        # entre los rótulos
        cuerpo = cuerpo if cuerpo is not None else _cuerpo(filas, mejor, x0, x1)
        cortes = [x0 - 1] + [_hueco_entre(cuerpo, a, b, fila_enc["h"]) for (a, _), (b, _) in zip(columnas, columnas[1:])] \
            + [x1 + 1]
        limites = list(zip(cortes, cortes[1:]))
    claves = [c for _, c in columnas]
    # una segunda columna de ítem o de revisión en la misma tabla («STOCK» «ITEM» que no formó un rótulo) lleva sufijo:
    # sus celdas no se juntan con las de la clave de la fila
    claves = [c + "_2" if c in IDENTIDAD and c in claves[:i] else c for i, c in enumerate(claves)]
    margen = 0.01
    # bordes exteriores dibujados con líneas (PDF o .idw): un texto que empieza al otro lado no es de la tabla (otra tabla
    # pegada al lado, el título de una vista junto al borde); lo que desborda una celda lo recupera _con_desbordes
    por_ocr = bool(cab) and all(t.origen == "ocr" for t in cab)
    borde_izq = limites[0][0] if not por_ocr and limites[0][0] in lineas_reales else None
    borde_der = limites[-1][1] if not por_ocr and limites[-1][1] in lineas_reales else None

    def izquierda_de(t):
        return t.caja[0] + min(0.002, (t.caja[2] - t.caja[0]) / 4)

    def en_la_tabla(t):
        if not x0 - margen <= t.cx <= x1 + margen:
            return False
        izquierda = izquierda_de(t)
        return not ((borde_izq is not None and izquierda < borde_izq) or (borde_der is not None and izquierda >= borde_der))

    def columna_de(t):
        izquierda = izquierda_de(t)
        for i, (a, b) in enumerate(limites):
            if a <= izquierda < b:
                return i
        distancias = [abs(t.cx - (a + b) / 2) for a, b in limites]
        return distancias.index(min(distancias))

    titulos = []
    candidatas = []
    for i, f in enumerate(filas):
        if i == mejor:
            continue
        dentro_x = [t for t in f["textos"] if en_la_tabla(t) and id(t) not in excluidos]
        if not dentro_x:
            continue
        unico = dentro_x[0] if len(dentro_x) == 1 else None
        if unico and re.search(r"\b(LIST|LISTA|TABLE|TABLA|PARTS|PARTES|ITEMS)\b", unico.norm):
            titulos.append(unico)
            continue
        dentro_x = _con_desbordes([t for t in f["textos"] if id(t) not in excluidos], dentro_x, lineas)
        celdas_f = {}
        for t in dentro_x:
            clave = claves[columna_de(t)]
            celdas_f[clave] = (celdas_f.get(clave, "") + " " + t.texto).strip()
        if "revision" in celdas_f and all(t.origen == "ocr" for t in dentro_x if claves[columna_de(t)] == "revision"):
            celdas_f["revision"] = _revision_ocr(celdas_f["revision"])
        candidatas.append({"cy": f["cy"], "h": f["h"], "celdas": celdas_f, "cajas": [t.caja for t in dentro_x],
                           "textos": dentro_x})
    clave_fila = next((k for k in ("item", "revision") if k in claves), None)
    def celda_de(t):
        """Celda de un texto: la cerrada por líneas (hoja.celdas) o, si falta, la franja entre las horizontales más
        cercanas que cruzan el texto (tabla con líneas cuyas celdas no se cerraron, celda perdida en un escaneo)."""
        c = _celda_de(celdas, t.cx, t.cy) if celdas else None
        if c is not None:
            return c
        h = _alto(t)
        arriba = [y for y, a, b in lineas.horizontales(t.cy - 10 * h, t.caja[1] + 0.2 * h) if a <= t.cx <= b]
        abajo = [y for y, a, b in lineas.horizontales(t.caja[3] - 0.2 * h, t.cy + 10 * h) if a <= t.cx <= b]
        if not arriba or not abajo:
            return None
        a, b = limites[columna_de(t)]
        return (a, max(arriba), b, min(abajo))

    def banda(c, h):
        """Fondo de la fila de una clave: el de la celda más alta de la tabla que empieza a su misma altura."""
        fondo = c[3]
        for o in celdas:
            if abs(o[1] - c[1]) <= 0.3 * h and fondo < o[3] <= o[1] + 8 * h \
                    and x0 - margen <= (o[0] + o[2]) / 2 <= x1 + margen:
                fondo = o[3]
        return (c[0], c[1], c[2], fondo)

    celda_enc = None
    if clave_fila:
        candidatas = _unir_por_celdas(candidatas, celda_de, clave_fila, claves.index(clave_fila), columna_de, banda)
        if clave_fila == "revision":
            for d in candidatas:
                _separar_fecha(d["celdas"])
        # celda del rótulo de la clave; con rótulos apilados («Rev.» sobre «Fecha»), las dos juntas
        k_enc = claves.index(clave_fila)
        celdas_enc = [c for c in (celda_de(t) for t in cab if columna_de(t) == k_enc) if c]
        celda_enc = union(celdas_enc) if celdas_enc else None

    def valida(d):
        if not clave_fila:
            return True
        return re.fullmatch(CLAVE_FILA[clave_fila], d["celdas"].get(clave_fila, "").strip(" .")) is not None

    cortes = [b for _, b in limites[:-1]]

    def cruza(d):
        """Renglón de un solo texto que pasa por encima del borde entre dos columnas: no es la continuación de una
        celda sino un título de sección o una nota bajo la tabla."""
        if len(d["textos"]) != 1:
            return False
        t = d["textos"][0]
        return any(t.caja[0] < c - 0.5 * _alto(t) and t.caja[2] > c + 0.5 * _alto(t) for c in cortes)

    def abarca(d):
        """Los textos del renglón pasan por encima del borde entre dos columnas (un título centrado sobre la tabla, en un
        PDF de Inventor palabra por palabra); el segundo renglón de una observación queda en su columna."""
        a, b = min(t.caja[0] for t in d["textos"]), max(t.caja[2] for t in d["textos"])
        return any(a < c - 0.5 * d["h"] and b > c + 0.5 * d["h"] for c in cortes)

    def apilado(d):
        """Renglón sin clave que puede ser otro renglón de la fila siguiente (nombres apilados con la revisión centrada en
        la celda): no trae cantidad ni fecha propias, que serían de una fila cuya clave no se leyó, y no es la segunda
        línea de los rótulos: lo separa del encabezado una línea horizontal o, sin líneas, más de un renglón y medio."""
        if d["celdas"].get(clave_fila) or {"cantidad", "fecha"} & set(d["celdas"]) or cruza(d):
            return False
        ya, yb = sorted((fila_enc["cy"], d["cy"]))
        if any(a < x1 and b > x0 for _, a, b in lineas.horizontales(ya, yb)):
            return True
        return abs(d["cy"] - fila_enc["cy"]) > 1.5 * max(d["h"], fila_enc["h"])

    # líneas de columna dibujadas entre los bordes (PDF o .idw): un renglón por el que siguen pasando es de la tabla
    internas = [] if por_ocr else [b for _, b in limites[:-1] if b in lineas_reales]

    def entre_columnas(d):
        """El renglón queda entre las líneas de columna de la tabla, que siguen por donde no hay filas cerradas (el área
        abierta sobre la primera fila de una tabla de revisiones): es de la tabla aunque no lo cierre una línea."""
        return bool(internas) and all(any(ya <= d["cy"] <= yb for _, ya, yb in lineas.verticales(x - 0.001, x + 0.001))
                                      for x in internas)

    def entre_bordes(d):
        """Los bordes izquierdo y derecho de la tabla pasan por el renglón: está dentro de su marco aunque el cuerpo no
        tenga líneas entre filas ni de columna."""
        return all(any(ya <= d["cy"] <= yb for _, ya, yb in lineas.verticales(x - 0.001, x + 0.001))
                   for x in (borde_izq, borde_der))

    def fuera_del_borde(d, previa_cy):
        """Renglón al otro lado del borde de la tabla: lo separa de la fila anterior una línea de lado a lado de la
        tabla, no pasan por él sus bordes ni sus líneas de columna y del otro lado no tiene una línea de la tabla (que
        termina en sus bordes; la del marco de la hoja o la de una vista no): no está en una fila de la tabla. En un PDF
        la segunda línea de una celda no cruza una línea: es el título de una vista o la letra de zona pegados a la
        lista, no la continuación de la fila, y un número delante no la vuelve una fila («24. MARCO DE SOPORTE LARGO»
        sobre la lista). En un escaneo puede ser una fila cuyo ítem no leyó el OCR: no se aplica."""
        if any(t.origen == "ocr" for t in d["textos"]) or borde_izq is None or borde_der is None \
                or entre_columnas(d) or entre_bordes(d):
            return False
        tol = 0.003
        if not any(a <= borde_izq + tol and b >= borde_der - tol
                   for _, a, b in lineas.horizontales(*sorted((previa_cy, d["cy"])))):
            return False
        lejos = (min(t.caja[1] for t in d["textos"]) - 1.5 * d["h"], d["cy"]) if d["cy"] < previa_cy else \
            (d["cy"], max(t.caja[3] for t in d["textos"]) + 1.5 * d["h"])
        return not any(abs(a - borde_izq) <= tol and abs(b - borde_der) <= tol for _, a, b in lineas.horizontales(*lejos))

    mejores, puntos_mejores = [], (0, 0)
    for direccion in (-1, 1):  # filas por encima (-1) o por debajo (+1) del encabezado
        lado = sorted([d for d in candidatas if (d["cy"] - fila_enc["cy"]) * direccion > 0],
                      key=lambda d: abs(d["cy"] - fila_enc["cy"]))
        tomadas, previa_cy, previa_celda = [], fila_enc["cy"], celda_enc
        pendientes = []  # renglones sin clave entre el encabezado y la primera fila
        saltados = 0
        for d in lado:
            hueco = abs(d["cy"] - previa_cy)
            # celdas pegadas (una fila alta de varios renglones sigue a la anterior aunque su centro quede lejos). Entre
            # las dos queda el grueso de la línea, que bajo el encabezado puede ser doble: hasta el alto de una letra
            pegada = previa_celda is not None and d.get("celda") is not None and min(
                abs(d["celda"][1] - previa_celda[3]),
                abs(previa_celda[1] - d["celda"][3])) <= max(d["h"], fila_enc["h"])
            # entre las líneas de columna de una tabla con ítem o revisión la distancia no la corta (filas escritas en
            # el área abierta de la tabla de revisiones): solo se toman filas con clave y los renglones que las acompañan
            if not pegada and hueco > (3.2 if not tomadas else 2.6) * max(d["h"], fila_enc["h"]) \
                    and not (estricta and clave_fila and entre_columnas(d)):
                break
            if estricta and clave_fila:
                if valida(d):
                    if fuera_del_borde(d, previa_cy):
                        break  # la tabla terminó en su borde: lo que sigue es de una vista o del marco
                    if pendientes and hueco <= 1.8 * max(d["h"], pendientes[-1]["h"]):
                        # sin celdas que los junten: los renglones de esta fila más cerca del encabezado que su clave
                        d = _unir_renglones([d] + pendientes)
                    pendientes = []
                    tomadas.append(d)
                elif not tomadas and apilado(d) and len(pendientes) < 3:
                    pendientes.append(d)
                    saltados += 1
                elif tomadas and clave_fila == "item" and not d["celdas"].get(clave_fila) and cruza(d):
                    # título de sección en medio de la lista («UNDERWATER FASTENERS AND HARDWARE»): las filas que siguen
                    # son otra tabla con las mismas columnas. Si no siguen filas, era una nota bajo la tabla. Una tabla
                    # de revisiones no tiene secciones: ahí es el segundo renglón de una descripción larga.
                    tomadas.append(dict(d, seccion=True))
                elif tomadas and not d["celdas"].get(clave_fila) and hueco <= 1.8 * d["h"]:
                    if fuera_del_borde(d, previa_cy) or (abarca(d) and re.search(TITULO_LISTA, normalizar(
                            " ".join(t.texto for t in d["textos"])))):
                        continue  # fuera de la tabla o su título: ni sigue la fila anterior ni corta la tabla
                    tomadas.append(d)  # continuación de la fila anterior
                elif tomadas and not d["celdas"].get(clave_fila) and entre_columnas(d) and len(pendientes) < 3:
                    # lejos de la fila anterior pero entre las líneas de columna, sin líneas que cierren su fila: otro
                    # renglón de la fila siguiente (nombres apilados sobre y bajo su revisión en el área abierta)
                    pendientes.append(d)
                else:
                    break
            else:
                tomadas.append(d)
            previa_cy = d["cy"]
            if not (pendientes and pendientes[-1] is d):  # un renglón suelto junto al encabezado no corta las celdas
                previa_celda = d.get("celda")
        # una «sección» sin filas con clave debajo era una nota bajo la tabla (con su segundo renglón): no es de la tabla
        while True:
            k = max((i for i, d in enumerate(tomadas) if d.get("seccion")), default=None)
            if k is None or any(valida(d) for d in tomadas[k + 1:]):
                break
            tomadas = tomadas[:k]
        # con las mismas filas a cada lado vale el que no salta renglones sueltos antes de la primera fila: un número
        # encima del borde de una lista de una sola fila no es otra fila
        puntos = (sum(1 for d in tomadas if valida(d)), -saltados)
        if puntos > puntos_mejores:
            mejores, puntos_mejores = tomadas, puntos
    # filas de continuación (sin ítem) se unen a la anterior. En un escaneo se recorren de arriba hacia abajo (la
    # segunda línea de una celda va debajo de la primera) y una fila con cantidad pero sin ítem es otra fila cuyo número
    # no leyó el OCR, no una continuación.
    por_ocr = bool(cab) and all(t.origen == "ocr" for t in cab)
    hacia_arriba = bool(mejores) and mejores[0]["cy"] < fila_enc["cy"]
    secciones = [[]]
    for d in mejores:
        if d.get("seccion"):
            secciones.append([d])
        else:
            secciones[-1].append(d)

    def armar(grupo):
        filas_finales = []
        for d in (sorted(grupo, key=lambda d: d["cy"]) if por_ocr else grupo):
            if por_ocr and clave_fila == "item" and not d["celdas"].get("item") and d["celdas"].get("cantidad"):
                d["celdas"]["_sin_item"] = "sí"
                filas_finales.append(d)
                continue
            if por_ocr and clave_fila and not d["celdas"].get(clave_fila) and not filas_finales:
                continue  # texto encima de la primera fila (título de una vista, escala): no es parte de la tabla
            if filas_finales and clave_fila and not d["celdas"].get(clave_fila):
                # continuación de la fila anterior; sobre el encabezado queda encima de ella: el texto de cada celda va
                # en orden de lectura («J. PÉREZ» sobre «A. GÓMEZ»)
                filas_finales[-1] = _unir_renglones([filas_finales[-1], d])
            else:
                filas_finales.append(d)
        # una fila cuyo ítem no leyó el OCR entre los ítems n-1 y n+1 es probablemente la n: queda aparte, como
        # inferencia («_item_probable»), y la fila sigue sin ítem leído
        for previa, d, siguiente in zip(filas_finales, filas_finales[1:], filas_finales[2:]):
            a, b = previa["celdas"].get("item", ""), siguiente["celdas"].get("item", "")
            if d["celdas"].get("_sin_item") and a.isdigit() and b.isdigit() and abs(int(a) - int(b)) == 2:
                d["celdas"]["_item_probable"] = str((int(a) + int(b)) // 2)
        if por_ocr and hacia_arriba:
            filas_finales.reverse()  # se conserva el orden desde el encabezado (H-08 lo usa)
        return filas_finales

    filas_finales = armar(secciones[0])
    extremos = [fila_enc["cy"]] + [d["cy"] for d in filas_finales]
    titulo = next((t.texto for t in sorted(titulos, key=lambda t: min(abs(t.cy - y) for y in extremos))
                   if min(abs(t.cy - y) for y in extremos) <= 3.5 * fila_enc["h"]), "")
    if not titulo:
        # título partido en varios textos (OCR, Inventor): el renglón junto al encabezado o junto a la última fila que no
        # es el de una fila con clave («VER LISTA DE PARTES DEL PLANO …» en una observación no es el título)
        extremos = [fila_enc["cy"]] + [d["cy"] for d in filas_finales[-1:]]
        propios = {id(t) for d in filas_finales if valida(d) for t in d.get("textos", [])
                   if abs(t.cy - d["cy"]) < 0.5 * d["h"]}
        for f in filas:
            dentro = [t for t in f["textos"] if en_la_tabla(t)]
            unido = " ".join(t.texto for t in dentro)
            if dentro and not any(id(t) in propios for t in dentro) and re.search(TITULO_LISTA, normalizar(unido)) \
                    and min(abs(f["cy"] - y) for y in extremos) <= 3.5 * fila_enc["h"]:
                titulo = unido
                filas_finales = [d for d in filas_finales if abs(d["cy"] - f["cy"]) > 0.3 * f["h"]]
                break
    todas = set(claves) | claves_todas
    tipo = _tipo(claves, todas, columnas, titulo)
    cajas = [t.caja for t in cab] + [c for d in filas_finales for c in d["cajas"]]
    nombres_columnas = [nombres.get(id(t), t.texto) for t, _ in columnas]

    def fila_final(d):
        fila = dict(d["celdas"], _caja=union(d["cajas"]))
        if tipo == "revisiones":  # los nombres de cada revisión, separados aunque compartan celda
            personas = _responsables(d.get("textos", []), claves, columna_de)
            if personas:
                fila["_responsables"] = personas
        return fila

    def cajas_celdas(textos):
        """Celda de cada texto de la tabla (la cerrada por líneas o la franja entre horizontales; sin líneas, la caja
        del texto): acotado.py no toma por cotas los números de una celda. Sin líneas de columna la franja llega hasta
        el borde de la hoja: se recorta a la tabla."""
        borde = expandir(union([t.caja for t in textos]), 0.01)
        salida = []
        for t in textos:
            c = celda_de(t) or t.caja
            c = (max(c[0], borde[0]), max(c[1], borde[1]), min(c[2], borde[2]), min(c[3], borde[3]))
            if c[0] < c[2] and c[1] < c[3] and c not in salida:
                salida.append(c)
        return salida

    tabla = {
        "tipo": tipo, "titulo": titulo, "columnas": nombres_columnas, "claves": claves,
        "claves_todas": sorted(todas & set(COLUMNAS)),  # también las de encabezados apilados («Rev. / Fecha»)
        "filas": [fila_final(d) for d in filas_finales],
        "caja": union(cajas), "encabezado_caja": union([t.caja for t in cab]), "limites": limites,
        "celdas": cajas_celdas(cab + [t for d in filas_finales for t in d.get("textos", [])]),
    }
    # cada sección siguiente es otra tabla con las mismas columnas, sin encabezado propio (como en el .idw)
    tabla["_secciones"] = []
    for grupo in secciones[1:]:
        filas_s = armar(grupo[1:])
        if filas_s:
            tabla["_secciones"].append({
                "tipo": tipo, "titulo": grupo[0]["textos"][0].texto, "columnas": nombres_columnas, "claves": claves,
                "claves_todas": tabla["claves_todas"], "filas": [fila_final(d) for d in filas_s],
                "caja": union(grupo[0]["cajas"] + [c for d in filas_s for c in d["cajas"]]), "encabezado_caja": None,
                "limites": limites, "continua": titulo,
                "celdas": cajas_celdas(grupo[0]["textos"] + [t for d in filas_s for t in d.get("textos", [])])})
    return tabla


def _continuacion(textos, plantilla):
    """Tabla sin encabezado que continúa otra (mismas columnas): filas con los límites de la plantilla."""
    textos = [t for t in textos if horizontal(t)]
    limites, claves = plantilla["limites"], plantilla["claves"]
    filas = agrupar_filas(textos)
    titulo = ""
    datos = []
    for f in filas:
        if len(f["textos"]) == 1 and not titulo and not re.match(r"^\d", f["textos"][0].texto):
            titulo = f["textos"][0].texto
            continue
        celdas = {}
        for t in f["textos"]:
            izquierda = t.caja[0] + 0.001
            k = next((i for i, (a, b) in enumerate(limites) if a <= izquierda < b), None)
            if k is None:
                continue
            celdas[claves[k]] = (celdas.get(claves[k], "") + " " + t.texto).strip()
        if not celdas:
            continue
        if datos and "item" in claves and not celdas.get("item"):
            for k, v in celdas.items():
                datos[-1][k] = (datos[-1].get(k, "") + " " + v).strip()
            datos[-1]["_caja"] = union([datos[-1]["_caja"], union([t.caja for t in f["textos"]])])
        else:
            datos.append(dict(celdas, _caja=union([t.caja for t in f["textos"]])))
    if not datos:
        return None
    return {"tipo": plantilla["tipo"], "titulo": titulo, "columnas": plantilla["columnas"], "claves": claves, "filas": datos,
            "caja": union([t.caja for t in textos]), "encabezado_caja": None, "limites": limites,
            "continua": plantilla.get("titulo", ""), "celdas": [t.caja for t in textos]}


# ------------------------------------------------------------------ tablas dibujadas como cuadrícula
NUMERICO = r"[\d\s.,:/xX×±+\-⌀Ø()]+"
TITULO_TABLA = r"^(TABLE|TABLA|CUADRO)\b"
GDT = r"[ⓂⓁⓈⓅⒻⓊⓉ⌖⏥⌭⌯⌒⌓⟂∥∠⏊↗⌰]"  # símbolos de un marco de tolerancia geométrica
LEYENDA = r"\b(LEGENDS?|LEYENDAS?|SIMBOLOGIA|NOMENCLATURA|ABBREVIATIONS?|ABREVIATURAS?)\b"
# rótulos de una leyenda que sí trae fila de encabezado («SYMBOL | DESCRIPTION»)
ROTULO_LEYENDA = (r"(SYMBOLS?|SIMBOLOS?|CODES?|CODIGOS?|ABBREVIATIONS?|ABREVIATURAS?|SIGLAS?|DESCRIPTION|DESCRIPCION|"
                  r"MEANING|SIGNIFICADO)\s*:?")
ROTULOS_CAJETIN = [p for c in CAMPOS_CAJETIN.values() for p in c["etiquetas"]]  # etiquetas de los campos del cajetín


def _filas_de_celdas(celdas, tol_x, tol_y):
    """Celdas agrupadas en tramos de una misma fila (mismo borde de arriba y de abajo, sin huecos entre celdas), de
    arriba hacia abajo: [(x0, y0, x1, y1, [celdas])]."""
    filas = []
    for c in sorted(celdas, key=lambda c: (c[1], c[0])):
        f = next((f for f in filas if abs(f[0] - c[1]) <= tol_y and abs(f[1] - c[3]) <= tol_y), None)
        if f:
            f[2].append(c)
        else:
            filas.append([c[1], c[3], [c]])
    tramos = []
    for y0, y1, cs in filas:
        cs.sort(key=lambda c: c[0])
        actual = [cs[0]]
        for a, b in zip(cs, cs[1:]):
            if b[0] - a[2] > tol_x:
                tramos.append(actual)
                actual = []
            actual.append(b)
        tramos.append(actual)
    return sorted([(min(c[0] for c in t), min(c[1] for c in t), max(c[2] for c in t), max(c[3] for c in t), t)
                   for t in tramos], key=lambda t: (t[1], t[0]))


def _mismas_columnas(a, b, tol_x):
    return len(a[4]) == len(b[4]) and all(abs(p[0] - q[0]) <= tol_x and abs(p[2] - q[2]) <= tol_x for p, q in zip(a[4], b[4]))


def _texto_celda(textos):
    """Texto de una celda en orden de lectura (renglón por renglón)."""
    return " ".join(t.texto for f in agrupar_filas(textos) for t in f["textos"]).strip()


def _titulo_cuadricula(tramos, primera, caja, textos, por_celda, tol_x, tol_y):
    """Título de una cuadrícula: celda única de todo el ancho pegada encima, o un renglón «TABLE …» o centrado junto a
    ella. Devuelve (título, caja del título)."""
    sobre = [s for s in tramos if 0 <= primera[1] - s[3] <= 2 * tol_y and len(s[4]) == 1
             and abs(s[0] - primera[0]) <= tol_x and abs(s[2] - primera[2]) <= tol_x]
    if sobre and por_celda.get(sobre[0][4][0]):
        return _texto_celda(por_celda[sobre[0][4][0]]), sobre[0][4][0]
    h = max((_alto(t) for c in primera[4] for t in por_celda.get(c, [])), default=0.01)
    for renglon in renglones_texto([t for t in textos if t.caja[0] >= caja[0] - 2 * h and t.caja[2] <= caja[2] + 2 * h
                                    and not contiene(caja, t.cx, t.cy)]):
        arriba = 0 <= caja[1] - renglon.caja[3] <= 2.5 * h
        abajo = 0 <= renglon.caja[1] - caja[3] <= 2.5 * h
        centrado = abs(renglon.cx - (caja[0] + caja[2]) / 2) <= 0.25 * (caja[2] - caja[0])
        if (arriba or abajo) and (re.match(TITULO_TABLA, renglon.norm) or re.match(LEYENDA, renglon.norm)
                                  or (arriba and centrado)):
            return renglon.texto, renglon.caja
    return "", None


def _claves_leyenda(n):
    """Claves de una leyenda sin encabezado: el símbolo o código, su significado y las columnas del medio."""
    if n == 1:
        return ["descripcion"]
    return ["simbolo"] + [f"columna_{i + 1}" for i in range(1, n - 1)] + ["descripcion"]


def _tablas_de_celdas(hoja, libres, ocupadas):
    """Otras tablas dibujadas como cuadrícula: filas de celdas con los mismos bordes de columna, una fila de encabezado
    con rótulos (no números) y al menos dos filas de datos, o una con título («TABLE 1: …» o una celda que abarca
    todo el ancho encima del encabezado). No se toman las cuadrículas con rótulos del cajetín (DATE, SCALE, DRAWN…).
    Una leyenda («LEGENDS», «LEYENDA», «ABREVIATURAS») no tiene fila de encabezado: todas sus filas son datos."""
    if len(hoja.celdas) < 6 or not hoja.ancho_mm or not hoja.alto_mm:
        return []
    tol_x, tol_y = 1.2 / hoja.ancho_mm, 1.2 / hoja.alto_mm  # bordes a menos de 1,2 mm: la misma línea
    textos = [t for t in libres if horizontal(t) and not t.fuera]
    por_celda = {}
    for t in textos:
        c = _celda_de(hoja.celdas, t.cx, t.cy)
        if c is not None:
            por_celda.setdefault(c, []).append(t)
    tramos = _filas_de_celdas(hoja.celdas, tol_x, tol_y)

    def debajo(r):
        return [s for s in tramos if 0 <= s[1] - r[3] <= 2 * tol_y and min(s[2], r[2]) - max(s[0], r[0]) > 0]

    salida, tomados = [], set()
    for k, r in enumerate(tramos):
        if k in tomados or len(r[4]) < 2:
            continue
        arriba = [s for s in tramos if 0 <= r[1] - s[3] <= 2 * tol_y and _mismas_columnas(s, r, tol_x)]
        if arriba:
            continue  # no es la primera fila de la cuadrícula
        grilla = [r]
        while True:
            sig = [s for s in debajo(grilla[-1]) if _mismas_columnas(s, r, tol_x)]
            if len(sig) != 1:
                break
            grilla.append(sig[0])
        if len(grilla) < 2:
            continue
        caja = (r[0], r[1], r[2], grilla[-1][3])
        if any(o and _solapa(expandir(caja, -0.001), o) for o in ocupadas):
            continue
        primera = [_texto_celda(por_celda.get(c, [])) for c in r[4]]
        titulo, caja_titulo = _titulo_cuadricula(tramos, r, caja, textos, por_celda, tol_x, tol_y)
        leyenda = bool(re.search(LEYENDA, normalizar(titulo))) and not any(
            re.fullmatch(ROTULO_LEYENDA, normalizar(x)) for x in primera if x)
        if leyenda:
            encabezado, datos, nombres = None, grilla, []
            claves = _claves_leyenda(len(r[4]))
        else:
            encabezado, datos, nombres = r, grilla[1:], primera
            # la primera celda del encabezado puede quedar vacía sobre la columna de los nombres de fila («| MIN | MAX»)
            if not all(nombres[1:]) or (not nombres[0] and len(nombres) < 3) \
                    or any(re.fullmatch(NUMERICO, normalizar(x)) for x in nombres if x):
                continue
            if not any(re.search(r"[A-Z]{3,}", normalizar(x)) for x in nombres) or any(re.search(GDT, x) for x in nombres):
                continue  # sin rótulos: marco de tolerancia geométrica (⌀ .020 Ⓜ | A) u otra cuadrícula de símbolos
            if any(coincide(normalizar(x), PALABRAS_ROTULO) or clave_columna(normalizar(x)) in PERSONAS for x in nombres):
                continue  # cuadrícula del cajetín o de firmas (DESIGNED, SUBMITTED…): la leen cajetin.py y las revisiones
            # una tabla de una sola fila necesita título y, si sus rótulos son de campos del cajetín («DRAWING NUMBER |
            # SIZE»), que sea «TABLE …»: si no, es parte del cajetín aunque tenga una celda de todo el ancho encima
            if len(datos) < 2 and (not titulo or not re.match(TITULO_TABLA, normalizar(titulo)) and any(
                    coincide(normalizar(x), ROTULOS_CAJETIN) for x in nombres)):
                continue
            claves = []
            for x in nombres:
                clave = clave_columna(normalizar(x)) or re.sub(r"\W+", "_", normalizar(x).lower()).strip("_") or "columna"
                while clave in claves:
                    clave += "_2"
                claves.append(clave)
        valores = [[_texto_celda(por_celda.get(c, [])) for c in d[4]] for d in datos]
        if sum(1 for fila in valores for v in fila if v) < 0.5 * len(valores) * len(r[4]):
            continue
        cab = [Texto(texto=x, caja=c, origen=(por_celda[c][0].origen if por_celda.get(c) else "pdf"), norm=normalizar(x))
               for x, c in zip(nombres, r[4])]
        columnas = list(zip(cab, claves))
        filas = [dict({claves[i]: v for i, v in enumerate(fila) if v}, _caja=tuple(d[:4]))
                 for fila, d in zip(valores, datos) if any(fila)]
        todas = set(claves)
        tabla = {
            "tipo": "tabla" if leyenda else _tipo(claves, todas, columnas, titulo), "titulo": titulo, "columnas": nombres,
            "claves": claves, "claves_todas": sorted(todas & set(COLUMNAS)), "filas": filas, "caja": union([caja, caja_titulo]),
            "encabezado_caja": encabezado[:4] if encabezado else None, "limites": [(c[0], c[2]) for c in r[4]],
            "origen": "celdas", "celdas": [c for fila in grilla for c in fila[4]] + ([caja_titulo] if caja_titulo else [])}
        if leyenda:
            tabla["leyenda"] = True
        salida.append(tabla)
        ocupadas = list(ocupadas) + [tabla["caja"]]
        tomados.update(i for i, s in enumerate(tramos) if any(s is g for g in grilla))
    return salida


# ------------------------------------------------------------------ dibujo girado dentro de la hoja
def _girar_caja(caja, giro):
    """Caja de la hoja en el sistema del dibujo girado (giro = rotación del texto: 90 o 270) o al revés (-giro)."""
    x0, y0, x1, y1 = caja[:4]
    if giro == 270:  # texto de arriba hacia abajo: la hoja se gira 90° antihorario
        return (y0, 1 - x1, y1, 1 - x0)
    if giro == 90:  # texto de abajo hacia arriba: la hoja se gira 90° horario
        return (1 - y1, x0, 1 - y0, x1)
    if giro == -270:
        return (1 - y1, x0, 1 - y0, x1)
    return (y0, 1 - x1, y1, 1 - x0)  # -90


def _girar_linea(ln, giro):
    xa, ya, xb, yb = ln[:4]
    if giro == 270:
        return (ya, 1 - xa, yb, 1 - xb) + tuple(ln[4:])
    return (1 - ya, xa, 1 - yb, xb) + tuple(ln[4:])


def _girar_tabla(t, giro):
    """Cajas de una tabla leída en el sistema del dibujo, de vuelta en el de la hoja."""
    def g(c):
        return _girar_caja(c, -giro) if c else c
    t = dict(t, caja=g(t.get("caja")), encabezado_caja=g(t.get("encabezado_caja")), filas=[
        dict(f, _caja=g(f.get("_caja"))) for f in t.get("filas", [])], celdas=[g(c) for c in t.get("celdas", [])], giro=giro)
    t["limites"] = None  # los límites de columna valen en el sistema del dibujo
    return t


class _HojaGirada:
    """Vista de la hoja en el sistema del dibujo girado: textos, líneas y celdas girados (la hoja no se modifica)."""

    def __init__(self, hoja, giro):
        self.textos = [replace(t, caja=_girar_caja(t.caja, giro), rotacion=0.0) if abs(((t.rotacion - giro + 180) % 360) - 180) < 3
                       else replace(t, caja=_girar_caja(t.caja, giro), rotacion=(t.rotacion - giro) % 360) for t in hoja.textos]
        self.lineas = [_girar_linea(ln, giro) for ln in hoja.lineas if not isinstance(ln[0], str)]
        self.celdas = [_girar_caja(c, giro) for c in hoja.celdas]
        self.ancho_mm, self.alto_mm = hoja.alto_mm, hoja.ancho_mm
        self.anotaciones = []


def _giro_del_dibujo(hoja):
    """90 o 270 si la mayor parte del texto de la hoja está girado así (dibujo girado dentro de la hoja), si no None."""
    if hoja.anotaciones:
        return None
    giros = [round(t.rotacion) % 360 for t in hoja.textos if not t.fuera]
    for giro in (90, 270):
        n = sum(1 for g in giros if abs(((g - giro + 180) % 360) - 180) < 3)
        if n >= 8 and n >= 0.3 * len(giros):
            return giro
    return None


# ------------------------------------------------------------------ todas las tablas de la hoja
def _seguidos(filas):
    """Texto siguiente y anterior de cada texto en su renglón cuando están a un espacio: palabras de una misma frase."""
    siguiente, anterior = {}, {}
    for f in filas:
        for a, b in zip(f["textos"], f["textos"][1:]):
            h = max(_alto(a), _alto(b))
            if -0.5 * h <= b.caja[0] - a.caja[2] <= 1.5 * h:
                siguiente[id(a)] = b
                anterior[id(b)] = a
    return siguiente, anterior


def _tablas_orientadas(hoja):
    salida, usados = [], set()
    rectas = [ln for ln in hoja.lineas if not isinstance(ln[0], str)]
    indice = _Lineas(rectas)
    celdas = hoja.celdas or []
    pendientes = []
    for a in hoja.anotaciones:
        if a.get("tipo") in ("lista_partes", "tabla"):
            textos = del_grupo(hoja, a["id"])
            t = _tabla_de_textos(textos, [ln for ln in rectas if len(ln) > 5 and ln[5] == a["id"]], celdas=celdas)
            if t:
                t.pop("_secciones", None)  # en el .idw cada tabla es su propio objeto
                t["origen"] = a.get("origen", "idw")
                t["id"] = a["id"]
                salida.append(t)
                usados.update(id(x) for x in textos)
            elif textos:
                pendientes.append((a, textos))
    for a, textos in pendientes:
        caja = union([t.caja for t in textos])
        plantilla = next((t for t in salida if t.get("limites") and caja and
                          min(caja[2], t["caja"][2]) - max(caja[0], t["caja"][0]) > 0.7 * (caja[2] - caja[0])), None)
        if plantilla:
            t = _continuacion(textos, plantilla)
            if t:
                t["origen"] = a.get("origen", "idw")
                t["id"] = a["id"]
                salida.append(t)
                usados.update(id(x) for x in textos)
    # tablas dibujadas como texto suelto (PDF, OCR o el formato de hoja del .idw)
    libres = [t for t in hoja.textos if id(t) not in usados and horizontal(t)]
    filas_libres = agrupar_filas(libres)
    siguiente, anterior = _seguidos(filas_libres)
    for fila in filas_libres:
        # puede haber dos tablas lado a lado con el encabezado a la misma altura (listas de partes de dos conjuntos)
        apartados = set()  # rótulos de esta región que no abren la tabla de esta fila
        tipos_fila = set()  # tipos de las tablas ya leídas con el encabezado en esta fila
        while True:
            restantes = [t for t in fila["textos"] if id(t) not in usados and id(t) not in apartados]
            if len({clave_columna(t.norm) for t in restantes} - {None}) < 3:
                break
            cab = _encabezado(dict(fila, textos=restantes), indice)
            if len({clave_columna(t.norm) for t in cab} - {None}) < 3:
                break
            x0 = min(t.caja[0] for t in cab) - 0.03
            x1 = max(t.caja[2] for t in cab) + 0.03
            # también los textos que empiezan dentro y siguen más allá (celdas largas de la última columna)
            region = [t for t in libres if (x0 <= t.cx <= x1 or (t.caja[0] <= x1 and t.caja[2] >= x0))
                      and abs(t.cy - fila["cy"]) < fila["h"] * 80 and id(t) not in usados and id(t) not in apartados]
            # y las palabras que siguen a esos textos en su renglón: en un PDF que trae cada palabra por separado
            # (Inventor), el final de una descripción larga queda lejos del rótulo de su columna. _tabla_de_textos
            # decide si son de la celda (sin una línea entre ellas, _con_desbordes)
            ids = {id(x) for x in region}
            for x in list(region):
                for vecino in (siguiente, anterior):
                    y = vecino.get(id(x))
                    while y is not None and id(y) not in ids and id(y) not in usados and id(y) not in apartados:
                        region.append(y)
                        ids.add(id(y))
                        y = vecino.get(id(y))
            t = _tabla_de_textos(region, indice, estricta=True, celdas=celdas)
            if not t:
                break
            enc = expandir(t["encabezado_caja"], 0.001)
            if _solo_personas(t["claves_todas"]) or _firmas_del_cajetin(t) or not any(contiene(enc, x.cx, x.cy) for x in cab):
                # rótulos del cajetín («DESIGNED: … DRAWN: … CHECKED:») o el encabezado de otra fila con más rótulos (la
                # tabla de revisiones bajo la lista de partes), que con el ancho de esta fila saldría recortada y se lee
                # desde su propia fila: se apartan y se busca otra vez la tabla de esta fila
                apartados.update(id(x) for x in region if contiene(enc, x.cx, x.cy))
                continue
            if any(_solapa(t["encabezado_caja"], o["encabezado_caja"] or o["caja"]) for o in salida):
                break
            if not t["filas"] and t["tipo"] in tipos_fila:
                # otra tabla del mismo tipo y sin filas al lado de una ya leída: son rótulos que sobraron de esa tabla (en
                # un escaneo su encabezado puede quedarse con el de la vecina), no una tabla más
                break
            tipos_fila.add(t["tipo"])
            secciones = t.pop("_secciones", [])
            t["origen"] = "texto"
            salida.append(t)
            for s in secciones:
                s["origen"] = "texto"
                salida.append(s)
            # filas y encabezado quedan usados: otra tabla vecina (revisiones bajo la lista de partes) no los vuelve a tomar
            antes = len(usados)
            usados.update(id(x) for x in region if any(c.get("_caja") and contiene(c["_caja"], x.cx, x.cy)
                                                       for o in [t] + secciones for c in o["filas"])
                          or any(contiene(expandir(o["caja"], 0.001), x.cx, x.cy) for o in secciones)
                          or contiene(expandir(t["encabezado_caja"], 0.001), x.cx, x.cy))
            if len(usados) == antes:
                break
    # otras tablas: cuadrículas de celdas con encabezado y título
    salida += _tablas_de_celdas(hoja, [t for t in libres if id(t) not in usados], [o["caja"] for o in salida])
    return salida


def _giros_con_tablas(hoja):
    """Giros en los que se buscan tablas además de la hoja derecha: el del dibujo girado dentro de la hoja o, si no, el
    de una tabla girada sola (tres rótulos de columna distintos o más con ese giro, como un cuadro de revisiones a lo
    largo del margen)."""
    giro = _giro_del_dibujo(hoja)
    if giro or hoja.anotaciones:
        return [giro] if giro else []
    salida = []
    for giro in (90, 270):
        rotulos = {clave_columna(t.norm) for t in hoja.textos
                   if not t.fuera and abs(((round(t.rotacion) - giro + 180) % 360) - 180) < 3}
        if len(rotulos - {None}) >= 3:
            salida.append(giro)
    return salida


def tablas(hoja):
    salida = _tablas_orientadas(hoja)
    for giro in _giros_con_tablas(hoja):  # las tablas giradas se leen con el texto derecho
        for t in _tablas_orientadas(_HojaGirada(hoja, giro)):
            t = _girar_tabla(t, giro)
            if not any(o.get("caja") and t.get("caja") and _solapa(o["caja"], t["caja"]) for o in salida):
                salida.append(t)
    return salida
