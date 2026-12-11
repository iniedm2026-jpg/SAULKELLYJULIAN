"""Lectura del cajetín (cuadro de rótulo): campos con su etiqueta, número de plano y título.

Mejora la lectura de la versión 1 para los planos de Diseño de Máquinas (formatos ACP en inglés y en español):
- descarta como etiquetas los encabezados de tablas (p. ej. «DIBUJADO» en la tabla de revisiones);
- empareja la etiqueta con el valor a su derecha (aunque esté un poco más abajo, sobre la línea de firma) o debajo de
  ella; dentro de la misma celda, también con el nombre impreso bajo la línea de firma («APPROVED: ____ / R. REIS») o
  encima del rótulo («V.GAJERA / REVIEWED»);
- cada texto es el valor de un solo campo: si dos rótulos quieren el mismo, se lo queda el más cercano;
- un rótulo con varios campos separados por barras se parte con su valor («AUTHOR/CHECKED/REVIEWED  FR/NB/GL»);
- si un campo de persona tiene varios rótulos (dos «CHECKED»), datos[campo]["valores"] lleva todos los nombres;
- si el número de plano o el título no tienen etiqueta, los toma del texto más grande del cajetín (también con varios
  prefijos de letras, «A-I-M-1000-3810», o con barras, «G83/CICFRD-E1121»); el título es la celda con los textos más
  altos (entre alturas parecidas, la de más renglones), sin logotipos (en un escaneo, también los textos pegados al
  nombre de la empresa: «HYUNDAI» sobre «SAMHO HEAVY INDUSTRIES CO., LTD.»), direcciones, nombres de empresa ni sellos;
  el renglón del proyecto («THIRD SET OF LOCKS PROJECT», «PROYECTO DE …») va al campo proyecto;
- en una revisión leída con OCR, I y O son 1 y 0 («ABI» → «AB1»): esas letras no se usan como revisión;
- la hoja («1/4») y el tamaño («A3») sin etiqueta se toman de su celda del cajetín;
- un encabezado de columna («Fecha») puede tener el valor varias filas más abajo si no hay nada en medio;
- sin casilla de revisión, la revisión vigente es la fila más reciente de la tabla de revisiones;
- en escaneos, el cajetín es el grupo de celdas con más etiquetas (relectura.py); en hojas vectoriales, las celdas de
  los datos leídos y las que tienen encima o debajo con el mismo ancho (tabla de revisiones, logotipos);
- las palabras sueltas de un renglón se unen (PDF de Inventor 2023, que escribe cada palabra aparte); un rótulo solo se
  une con las palabras que lo completan («DRAWN» «BY», «REVISADO» «POR:», «SHEET» «SIZE»), no con el comienzo de su
  valor («SCALE:» «AS SHOWN», «DRAWN:» «JY KIM»);
- una tabla vecina (lista de partes pegada al cajetín) se mide por el ancho de su encabezado: lo que sus filas tomaron
  del cajetín («DISEÑADO:», «ESCALA: INDICADA») vuelve al cajetín;
- un rótulo que cita otro plano en una nota («SEE DWG. NO. …», «VER PLANO No. …») no es el del cajetín;
- con un nombre escrito sobre la línea de firma y otro impreso bajo ella (uno encima del otro, junto al rótulo), el
  valor es el de la línea (texto del archivo), sea cual sea el largo de cada uno; con OCR, el nombre que se repite en
  la hoja corrige una letra mal leída («CC. SHIN» → «CG. SHIN») y un guion suelto dentro de una fecha devuelve sus
  separadores («25 - JUNIO - 2012»);
- una casilla vacía queda vacía: su rótulo no toma el texto de la casilla de otro rótulo («DISEÑADO:» sin nombre no se
  lleva el de «REVISADO») ni, si el campo tiene rótulo dentro del cajetín, el valor de un rótulo de fuera («ESCALA 3"=1'»
  bajo una vista);
- en hojas vectoriales, el cajetín se busca con sus recuadros grandes (título y firmas de más de 40 mm), que no están en
  hoja.celdas y lo partirían en grupos sueltos;
- el renglón que continúa un cargo o un encabezado partido («INGENIERÍA MECÁNICA Y» / «ELÉCTRICA») tampoco es título.
"""
from __future__ import annotations

import re

from . import estructura, vision
from .documento import normalizar
from .extraccion import CAMPOS, PATRON_FECHA, PATRON_PERSONA, bloque_revisiones, orden_revision
from .modelos import Texto
from .vision import contiene, expandir, union

# «5029-201», «4005-0040-M-0001», «SK-55-17» (croquis), «E101-3», «5806-A-I-M-3828», «A-I-M-1000-3810» (varios prefijos)
PATRON_NUMERO = r"^(?:[A-Z]{1,3}\s*[-–]\s*){0,4}[A-Z]{0,3}\d{2,5}\s*[-–]\s*[A-Z0-9]{1,6}(?:\s*[-–]\s*[A-Z0-9]{1,6}){0,3}$"
# código de plano con barras o guiones bajos («G83/CICFRD-E1121»): solo con letras, un grupo de 3 cifras o más y 8
# caracteres o más, para no tomar fracciones («1/4») ni la hoja («1/2»)
CODIGO_PLANO = r"^[A-Z0-9]{1,8}(?:\s*[-–/_]\s*[A-Z0-9]{1,8}){1,5}$"
INSTITUCIONAL = (r"\b(AUTORIDAD|DEPARTAMENTO|DIVISION|EDIFICIO|REPUBLICA|GERENTE|VICEPRESIDENTE|VICEPRESIDENCIA|INGENIERIA|"
                 r"MECANICA|ELECTRICA|SUPERVISOR|CANAL\s+DE\s+PANAMA)\b")
# Renglón del encabezado institucional o del cargo bajo una firma, que no es parte del título («AUTORIDAD DEL CANAL DE
# PANAMÁ», «VICEPRESIDENCIA DE INGENIERÍA Y SERVICIOS», «DIVISIÓN DE INGENIERÍA», «EDIFICIO 721, COROZAL OESTE…»,
# «PANAMA CANAL AUTHORITY»). «MECÁNICA» o «ELÉCTRICA» sueltas sí pueden ser del título («DETALLE DE LA CAJA ELÉCTRICA»).
ENCABEZADO = (r"\b(AUTORIDAD|DEPARTAMENTO|DIVISION|EDIFICIO|REPUBLICA|GERENTE|VICEPRESIDENTE|VICEPRESIDENCIA|SUPERVISOR|"
              r"CANAL\s+DE\s+PANAMA|PANAMA\s+CANAL\s+AUTHORITY|DE\s+INGENIERIA)\b|^INGENIERIA\b")
# Cargo o dependencia escritos bajo el nombre de quien firma («SUPERVISOR, EQUIPO DE DISEÑO DE MÁQUINAS», «GERENTE
# INTERINO DE INGENIERÍA», «PROJECT MANAGER»): el cargo no es un nombre
_CARGOS = (r"GERENTE|SUBGERENTE|VICEPRESIDENTE|PRESIDENTE|SUPERVISORA?|JEF[EA]|SUBJEF[EA]|DIRECTORA?|SUBDIRECTORA?|"
           r"COORDINADORA?|ESPECIALISTA|ADMINISTRADORA?|ASESORA?|ANALISTA|INGENIER[OA]|ARQUITECT[OA]|DIBUJANTE|"
           r"PROYECTISTA|INSPECTORA?|MANAGER|ENGINEER|SUPERINTENDENT|CHIEF|DESIGNER|DRAFTSMAN|DRAFTER|CHECKER|"
           r"SPECIALIST|COORDINATOR|ADVISOR|CONSULTANT|REPRESENTATIVE|OFFICER|LEADER")
CARGO = (rf"\b({_CARGOS}|ENCARGAD[OA]|INTERIN[OA]|TECNIC[OA]|EQUIPO\s+DE|SECCION\s+DE|UNIDAD\s+DE|OFICINA\s+DE)\b")
# un renglón que empieza por un cargo es el de una firma, no del título («GERENTE INTERINO, DIVISIÓN DE INGENIERÍA»);
# «UNIDAD DE POTENCIA» o «EQUIPO DE BOMBEO» sí pueden ser el título
CARGO_INICIO = rf"^({_CARGOS})\b"
# empresa, dirección o teléfono de un logotipo («ENGINEERS INC.», «400 112th Avenue NE», «425-635-1000»); «GRUPO» solo
# si va suelto (logotipo «GRUPO UPC»): «GRUPO HIDRÁULICO» o «GRUPO MOTOBOMBA» son nombres de equipos
EMPRESA = (r"\b(INC|LTD|LLC|CORP|CORPORATION|COMPANY|ENGINEERS|INGENIEROS|CONSULTORES|CONSULTANTS|CONSTRUCTORA|"
           r"SUITE|AVENUE|AVENIDA|STREET|CALLE|TEL|FAX)\b|\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b|^(GRUPO|GROUP)$")
# sello de estado del plano o marca de agua de la copia («SIN FIRMA», «SOLO REFERENCIA»), no su título. «DRAFT» suelto no:
# «DRAFT TUBE» es una pieza
ESTADO = (r"\b(RELEASED|LIBERADO|PRELIMINAR[YE]?|FOR\s+CONSTRUCTION|PARA\s+CONSTRUCCION|NOT\s+FOR\s+CONSTRUCTION|AS[-\s]BUILT|"
          r"FOR\s+(REVIEW|APPROVAL|BID|INFORMATION)|PARA\s+(REVISION|APROBACION|LICITACION)|SIN\s+FIRMA|"
          r"SOLO\s+(PARA\s+)?REFERENCIA|(FOR\s+)?REFERENCE\s+ONLY|COPIA\s+NO\s+CONTROLADA|UNCONTROLLED\s+COPY|BORRADOR)\b")
# renglón del título que nombra el proyecto: «THIRD SET OF LOCKS PROJECT», «PROYECTO DE ELEVACIÓN DEL …»
PROYECTO_EN_TITULO = r"^(PROYECTO|PROJECT)\b|\b(PROYECTO|PROJECT)$"
CONECTOR = r"(DE|DEL|LA|LAS|LOS|EL|Y|E|EN|PARA|CON|OF|THE|AND|FOR|TO|AT|IN)"
TAMANOS = r"(A[0-4]|ARCH\s*[A-E]1?|ANSI\s*[A-E]|B2|TABLOIDE|TABLOID|CARTA|LETTER)"
FIRMA = "(firma manuscrita)"  # valor de un campo de persona firmado a mano en un escaneo
# Recuadro del sello profesional (Anexo 33). Sin «SEAL»: en inglés es también el nombre de una pieza («CYLINDER SEAL»).
SELLO_PROFESIONAL = [r"\bSELLO\b", r"\bIDONEIDAD\b", r"\bLICENCIA\b", r"\bLIC\.\s*\d", r"\bJ\.?\s?T\.?\s?I\.?\s?A\b", r"\bFIRMA\b",
                     r"\bLEY\s+\d+", r"\bJUNTA\s+TECNICA\b"]
HOJA_SIN_ETIQUETA = r"(\d{1,3})\s*(?:/|DE|OF)\s*(\d{1,3})"
# un rótulo precedido de estas palabras cita otro plano en una nota («SEE DWG. NO. 5806-…», «VER PLANO No. 5184-…»)
# un rótulo dentro de una remisión no es un campo de este plano: «SEE SHEET 2», y también «VER PLANO 5807-420 HOJA 2
# DE 3.» en la observación de una lista de partes pegada al cajetín (la hoja es la del otro plano)
REFERENCIA_ANTES = (r"\b(SEE|VER|REFER(ENCE)?(\s+TO)?|REF\.?|SEGUN|PER|USE|USAR)\b[\s.,:]*$"
                    r"|\b(SEE|VER|REFER(ENCE)?(\s+TO)?|SEGUN|PER)\b[\s.,:]*(PLANO|DWG\.?|DRAWING|DIBUJO)\b[^;]*$")
TOLERANCIA_MM = 3.0  # separación máxima entre celdas vecinas del cajetín


def _alto(t):
    return max(1e-4, t.caja[3] - t.caja[1])


# palabra que sigue a un rótulo y es parte de él («DRAWN BY:», «REVISADO POR:», «PLANO N°», «REV. NO.»)
SIGUE_ROTULO = r"(BY|POR|NO|NUM|NUMERO|NR)"


def _rotulo_de(norm):
    """Campo del que el texto es solo el rótulo («CHECKED», «Fecha:», «SHEET», «REVISADO POR:»); None si no es un
    rótulo."""
    for clave, c in CAMPOS.items():
        for p in c["etiquetas"]:
            m = re.search(p, norm)
            if not m:
                continue
            resto = (norm[:m.start()] + norm[m.end():]).strip(" :.-#=/")
            if len(resto) <= 2 or re.fullmatch(SIGUE_ROTULO + r"[\s:.#]*", resto):
                return clave
    return None


def _es_etiqueta(t):
    """Solo un rótulo, o varios separados por barras («DESIGNED/CHECKED», «AUTHOR/CHECKED/REVIEWED»)."""
    if _rotulo_de(t.norm) is not None:
        return True
    partes = [p.strip() for p in t.norm.split("/")]
    return len(partes) > 1 and all(partes) and all(_rotulo_de(p) for p in partes)


def _es_codigo_plano(norm):
    return bool(re.fullmatch(CODIGO_PLANO, norm) and re.search(r"[A-Z]", norm) and re.search(r"\d{3}", norm)
                and len(norm) >= 8)


def _revision_ocr(valor):
    """Revisión leída con OCR: las letras I y O no se usan como revisión (se confunden con 1 y 0), así que son las cifras
    mal leídas («ABI» → «AB1», «O» → «0»)."""
    return valor.translate(str.maketrans("IO", "10"))


def caja_tabla(tabla, textos, celdas):
    """Caja de una tabla que no es de revisiones, recortada a lo ancho de las celdas de su encabezado. Las celdas del
    encabezado están alineadas (mismo borde de arriba y de abajo); un texto del encabezado en una celda de otro alto es
    de un recuadro vecino. Una lista de partes pegada al cajetín puede llevarse en sus renglones los rótulos del cajetín
    («DISEÑADO:», «VERIFICADO:», «ESCALA: INDICADA») y su caja entraría en él."""
    caja, enc = tabla.get("caja"), tabla.get("encabezado_caja")
    if not caja or not enc or not celdas or tabla.get("tipo") == "revisiones":
        return caja
    propias = [c for u in textos if contiene(expandir(enc, 0.001), u.cx, u.cy)
               and (c := _celda(u, celdas)) and c[2] - c[0] < 0.6 * (caja[2] - caja[0])]
    if len(propias) < 2:
        return caja
    arriba, abajo = sorted(c[1] for c in propias), sorted(c[3] for c in propias)
    arriba, abajo = arriba[len(arriba) // 2], abajo[len(abajo) // 2]
    tol = 0.25 * (abajo - arriba)
    alineadas = [c for c in propias if abs(c[1] - arriba) <= tol and abs(c[3] - abajo) <= tol]
    if len(alineadas) < 2:
        return caja
    x0, x1 = min(c[0] for c in alineadas), max(c[2] for c in alineadas)
    return (max(caja[0], x0 - 0.001), caja[1], min(caja[2], x1 + 0.001), caja[3])


def _excluidas(hoja, textos=(), celdas=()):
    """Cajas donde no se buscan etiquetas: (filas, bloques). Filas: [(caja, ancho de su tabla)] de los encabezados y
    las filas de las tablas; bloques: cada recuadro de las notas (una nota puede ocupar varias columnas: n["cajas"]) y
    la tolerancia general."""
    filas = []
    for t in hoja.tablas:
        ancho = caja_tabla(t, textos, celdas) or (0.0, 0.0, 1.0, 1.0)
        filas += [(c, ancho) for c in [t.get("encabezado_caja")] + [f.get("_caja") for f in t.get("filas", [])] if c]
    bloques = [c for n in hoja.notas for c in (n.get("cajas") or [n.get("caja")])]
    if hoja.tolerancias.get("caja"):
        bloques.append(hoja.tolerancias["caja"])
    return filas, [c for c in bloques if c]


def _libres(textos, filas, bloques):
    """Textos que no son de una tabla, una nota ni la tolerancia: los que se usan como etiquetas y valores del cajetín.
    Un texto de una fila de tabla que queda fuera del ancho de la tabla (caja_tabla) es del cajetín vecino."""
    salida = []
    for t in textos:
        if any(contiene(expandir(c, 0.001), t.cx, t.cy) for c in bloques):
            continue
        if any(contiene(expandir(c, 0.001), t.cx, t.cy) and a[0] <= t.cx <= a[2] for c, a in filas):
            continue
        salida.append(t)
    return salida


HUECO_PALABRA = 0.35  # hueco máximo entre dos palabras de un mismo texto, en altos de su caja (Inventor: 0,15 a 0,2)


def _horizontal(t):
    return abs(((t.rotacion or 0) + 180) % 360 - 180) < 3


def _continua_rotulo(actual, b, junto):
    """La palabra b es parte del rótulo «actual» y no el comienzo de su valor: puntuación («:», «#»), una palabra de
    rótulo (SIGUE_ROTULO: «DRAWN» «BY», «PLANO» «N°») o el resto de un rótulo de varias palabras («SHEET» «SIZE»). Una
    palabra corta del valor deja el rótulo igual de corto («SCALE: AS», «DRAWN: JY») y no por eso es del rótulo."""
    siguiente = b.norm.strip(" .:#")
    if not siguiente or re.fullmatch(SIGUE_ROTULO, siguiente):
        return True
    largo = len(actual.norm.rstrip(" .:#"))
    return any((m := re.search(p, junto.norm)) and m.end() > largo + 1 for c in CAMPOS.values() for p in c["etiquetas"])


def unir_palabras(textos, celdas=()):
    """Une en un texto las palabras sueltas de un mismo renglón. Algunos PDF escriben cada palabra como un texto aparte
    (Inventor 2023) y el cajetín perdería los valores de varias palabras («OMAR» «ORTEGA»), el título y los rótulos
    («VER PLANO 5184-1265» de una nota daría el rótulo «PLANO»). Solo se unen palabras horizontales de la misma altura,
    separadas como mucho por un espacio (HUECO_PALABRA) y en la misma celda; un rótulo («DISEÑADO:») no se une con el
    valor que lo sigue, salvo que juntos formen un rótulo («PLANO» «N°»). Los textos que ya traen la frase entera
    quedan igual."""
    horizontales = sorted((t for t in textos if _horizontal(t)), key=lambda t: (t.cy, t.caja[0]))
    resto = [t for t in textos if not _horizontal(t)]
    celda_de = {}

    def celda(t):
        if id(t) not in celda_de:
            celda_de[id(t)] = _celda(t, celdas) if celdas else None
        return celda_de[id(t)]

    filas = []
    for t in horizontales:  # renglones: centros a menos de un cuarto de alto
        fila = next((f for f in reversed(filas[-6:]) if abs(f[0].cy - t.cy) <= 0.25 * min(_alto(f[0]), _alto(t))), None)
        if fila is None:
            filas.append([t])
        else:
            fila.append(t)
    salida = list(resto)
    for fila in filas:
        fila.sort(key=lambda t: t.caja[0])
        actual = fila[0]
        for b in fila[1:]:
            ha, hb = _alto(actual), _alto(b)
            hueco = b.caja[0] - actual.caja[2]
            # un espacio mide unos 0,3 em: HUECO_PALABRA de alto si la caja es la de la fuente, o 0,6 del ancho medio de
            # una letra si la caja es más baja (solo las mayúsculas)
            letra = (actual.caja[2] - actual.caja[0] + b.caja[2] - b.caja[0]) / max(1, len(actual.texto) + len(b.texto))
            unir = (abs(ha - hb) <= 0.2 * max(ha, hb)
                    and -0.2 * min(ha, hb) <= hueco <= max(HUECO_PALABRA * max(ha, hb), 0.6 * letra)
                    and (not celda(actual) or not celda(b) or celda(actual) == celda(b)))
            if unir:
                texto = actual.texto.rstrip() + " " + b.texto.lstrip()
                junto = Texto(texto=texto, caja=union([actual.caja, b.caja]),
                              altura_mm=max(actual.altura_mm or 0, b.altura_mm or 0), origen=actual.origen,
                              norm=normalizar(texto), fuente=actual.fuente, rotacion=actual.rotacion,
                              grupo=actual.grupo if actual.grupo == b.grupo else "",
                              vista=actual.vista if actual.vista == b.vista else "")
                if _es_etiqueta(actual) and not (_es_etiqueta(junto) and _continua_rotulo(actual, b, junto)):
                    # un rótulo seguido de su valor («DISEÑADO:» «OMAR», «SHEET» «1», «SCALE:» «AS» de «AS SHOWN»):
                    # sí «VER» «PLANO», «SIN» «ESCALA», «DRAWN» «BY», «SHEET» «SIZE»
                    unir = False
            if unir:
                celda_de[id(junto)] = celda(actual) or celda(b)
                actual = junto
            else:
                salida.append(actual)
                actual = b
        salida.append(actual)
    return salida


def _area(c):
    return max(0.0, c[2] - c[0]) * max(0.0, c[3] - c[1])


def _celda(t, celdas):
    """Celda más pequeña que contiene el centro del texto y es más grande que él (None si no está en una celda)."""
    area_t = _area(t.caja)
    dentro = [c for c in celdas if contiene(c, t.cx, t.cy) and _area(c) > 1.2 * area_t]
    return min(dentro, key=_area) if dentro else None


def _solapa_x(a, b):
    return min(a.caja[2], b.caja[2]) > max(a.caja[0], b.caja[0])


def _valor_de_otro(c, etq, rotulos, celdas):
    """El texto es el valor de otro rótulo: lo tiene a su izquierda, en su mismo renglón, cerca y en la misma celda
    («CHECKED:  M.CARNEY» no es el nombre de «DESIGNED:», que tiene encima con su casilla vacía). Si el rótulo del
    campo está en ese renglón, solo cuenta otro rótulo que quede entre los dos («DATE: 12-AUG-2011  SCALE: 1:5»: «1:5»
    sigue siendo de SCALE)."""
    en_renglon = abs(etq.cy - c.cy) <= 0.6 * max(_alto(etq), _alto(c)) and etq.caja[2] <= c.caja[0] + _alto(etq)
    for o in rotulos:
        if o is etq:
            continue
        ho = _alto(o)
        if abs(o.cy - c.cy) > 0.6 * max(ho, _alto(c)) or not -ho <= c.caja[0] - o.caja[2] <= 12 * ho:
            continue
        if en_renglon and o.caja[0] < etq.caja[2]:
            continue  # el rótulo del campo está entre ese otro rótulo y el texto
        if not celdas or _celda(o, celdas) == _celda(c, celdas):
            return True
    return False


def _candidatos(etq, textos, patron, persona=False, celdas=(), celdas_rotulo=(), rotulos=()):
    """Valores posibles de una etiqueta, de más a menos probable: [(costo, texto, valor leído)].

    El costo crece con la distancia y con lo raro de la posición: a la derecha en el mismo renglón; debajo y alineado a
    la izquierda; en la misma celda, a la derecha y más abajo (nombre impreso bajo la línea de firma); en la misma celda
    y encima del rótulo (nombre sobre la línea de firma con el rótulo debajo); un encabezado de columna con el valor
    varias filas más abajo y nada en medio. Con la casilla del rótulo vacía, el valor queda vacío: no se toma el texto
    de otra celda que tiene su propio rótulo (``celdas_rotulo``: «DISEÑADO:» sin nombre no toma el de la casilla
    «REVISADO» de al lado), ni el valor de otro rótulo de su mismo renglón (``rotulos``), ni, para un nombre, el texto
    de una celda mucho más alta que la del rótulo (el recuadro del título junto a la fila «Diseñado | Fecha | Nombre»)."""
    h = _alto(etq)
    celda = _celda(etq, celdas) if celdas else None
    salida = []
    for c in textos:
        if c is etq:
            continue
        dx = c.caja[0] - etq.caja[2]
        dy = c.cy - etq.cy
        if abs(dy) > 8 * h or dx > 31 * h or c.caja[2] < etq.caja[0] - 2 * h:
            continue  # lejos de la etiqueta en cualquier dirección
        if _es_etiqueta(c) or re.fullmatch(r"[_\-\s.]+", c.texto):
            continue
        if persona and (re.search(INSTITUCIONAL, c.norm) or re.search(CARGO, c.norm) or re.search(PATRON_FECHA, c.norm)):
            continue  # cargo, dependencia o fecha, no nombre
        misma = celda is not None and contiene(celda, c.cx, c.cy)
        if celda is not None and not misma and celdas:
            otra = _celda(c, celdas)
            if otra is not None and otra != celda and (
                    otra in celdas_rotulo or (persona and otra[3] - otra[1] > 2.5 * (celda[3] - celda[1]))):
                continue  # casilla de otro rótulo, o recuadro alto (título) junto a la casilla de un nombre
        if rotulos and _valor_de_otro(c, etq, rotulos, celdas):
            continue
        if -0.5 * h <= dx <= 30 * h and abs(dy) <= 1.8 * h:
            costo = dx + abs(dy) * 4
        elif 0 < dy <= 3.2 * h and -2 * h <= c.caja[0] - etq.caja[0] <= 12 * h:
            costo = 40 * h + dy * 3 + abs(c.caja[0] - etq.caja[0])
        elif misma and 0 < dy <= 4.5 * h and dx >= -0.5 * h:
            costo = 50 * h + dx + dy * 4  # bajo la línea de firma, a la derecha del rótulo
        elif misma and -5 * h <= dy < 0 and _solapa_x(c, etq):
            costo = 70 * h + abs(dy) * 3  # sobre la línea de firma, con el rótulo centrado debajo
        elif not persona and 0 < dy <= 7 * h and _solapa_x(c, etq) and not any(
                o is not c and o is not etq and etq.cy < o.cy < c.cy and _solapa_x(o, etq) for o in textos):
            # encabezado de columna con el valor más abajo, sin nada en medio (fecha en una celda que ocupa dos filas)
            costo = 80 * h + dy * 3
        else:
            continue
        m = re.search(patron, c.norm.strip(" .:-"))
        if m:
            salida.append((costo, c, m.group(0)))
    salida.sort(key=lambda x: x[0])
    if persona and salida and salida[0][1].cy > etq.cy and salida[0][0] < 40 * h:
        # nombre escrito sobre la línea de firma y nombre de la plantilla impreso bajo ella, los dos junto al rótulo y
        # uno encima del otro («REVISADO  A. D. MEDINA» / «ING. ALEX D. MEDINA»): el valor es el escrito en la casilla,
        # como en las demás casillas. Los dos van centrados en la línea: se comparan por su posición, no por la
        # distancia de su borde izquierdo, que cambia con el largo del nombre («A. LI» quedaría más lejos que el impreso).
        # El de abajo es el valor cuando la línea lleva una firma manuscrita o nada; por eso solo con texto del archivo:
        # con OCR, lo leído sobre la línea puede ser la firma
        t1 = salida[0][1]
        encima = next((i for i, (c2, t2, _) in enumerate(salida[1:], 1)
                       if c2 < 40 * h and t2.cy < etq.cy and _solapa_x(t1, t2) and t2.origen != "ocr"
                       and (t2.altura_mm or _alto(t2)) >= (t1.altura_mm or _alto(t1))
                       and (celda is None or contiene(celda, t2.cx, t2.cy) == contiene(celda, t1.cx, t1.cy))), None)
        if encima:
            salida.insert(0, salida.pop(encima))
    return salida


def _valor(etq, textos, patron, completo, persona=False, celdas=()):
    """Valor más probable de una etiqueta: {valor, caja} o None."""
    candidatos = _candidatos(etq, textos, patron, persona, celdas)
    if not candidatos:
        return None
    _, c, v = candidatos[0]
    return {"valor": c.texto.strip() if completo else _como_en_plano(c.texto, v.strip()), "caja": c.caja}


def _como_en_plano(original, valor):
    """El valor con las mayúsculas del plano («27-Ago-2024», no «27-AGO-2024») si aparece tal cual en el texto."""
    m = re.search(re.escape(valor).replace(r"\ ", r"\s+"), original, re.I)
    return m.group(0) if m else valor


PERSONAS = ("dibujado", "disenado", "verificado", "revisado", "presentado", "aprobado")


def _es_persona(d, datos):
    return any(datos.get(k) is d for k in PERSONAS)


def _nombre_ocr(valor, original):
    """Nombre de persona leído con OCR, corregido: (valor, es una firma). ``original``: el texto tal como se leyó."""
    letras = [c for c in original if c.isalpha()]
    if len(letras) >= 3 and all(c.islower() for c in letras):
        return FIRMA, True  # el OCR leyó la firma manuscrita como letras minúsculas
    # «N.R.Barsa110»: el OCR confunde «l» y «o» con «1» y «0» al final de un apellido
    valor = re.sub(r"(?<=[A-Za-z]{3})[01]{1,3}\b", lambda m: m.group(0).translate(str.maketrans("10", "lo")), valor)
    # «R,Rojas», «D, AVILA»: el punto de la inicial leído como coma
    return re.sub(r"(?<![A-Za-z])([A-Z]),(?=\s*[A-Z])", r"\1.", valor), False


# pares de caracteres que el OCR confunde en letras mayúsculas («CG. SHIN» leído «CC. SHIN»)
CONFUSIONES_OCR = {frozenset(p) for p in ("CG", "OD", "OQ", "O0", "D0", "I1", "IL", "L1", "S5", "B8", "Z2", "UV", "EF")}


def _letras(valor):
    """[(posición en el valor, carácter normalizado)] de las letras y cifras del valor (sin tildes, en mayúsculas)."""
    salida = []
    for i, c in enumerate(valor):
        n = normalizar(c)[:1]
        if n.isalnum():
            salida.append((i, n))
    return salida


def _consenso(valor, cuentas):
    """El nombre con la lectura más repetida en la hoja si otra lectura difiere en un solo carácter que el OCR suele
    confundir y aparece más veces («CC. SHIN» una vez, «CG SHIN» y «CG. SHIN» tres: «CG. SHIN»). Una letra no se cambia
    por una cifra: un nombre no lleva cifras, y la lectura original del OCR («D. Avil0») desharía la corrección de
    _nombre_ocr, que no aparece escrita en ningún texto."""
    letras = _letras(valor)
    clave = "".join(c for _, c in letras)
    if len(clave) < 4:
        return valor
    mejor, veces = None, cuentas.get(clave, 0)
    for otra, n in cuentas.items():
        if n > veces and len(otra) == len(clave):
            dif = [i for i, (a, b) in enumerate(zip(clave, otra)) if a != b]
            if len(dif) == 1 and frozenset((clave[dif[0]], otra[dif[0]])) in CONFUSIONES_OCR \
                    and not (otra[dif[0]].isdigit() and clave[dif[0]].isalpha()):
                mejor, veces = (dif[0], otra[dif[0]]), n
    if mejor is None:
        return valor
    i = letras[mejor[0]][0]
    return valor[:i] + mejor[1] + valor[i + 1:]


def _consenso_nombres(datos, textos):
    """Nombres de personas leídos con OCR: un mismo nombre suele repetirse en la hoja (otra casilla del cajetín, la tabla
    de revisiones) y el OCR no se equivoca igual en todas; se toma la lectura más repetida (_consenso)."""
    cuentas = {}
    for t in textos:
        letras = "".join(c for _, c in _letras(t.texto))
        cuentas[letras] = cuentas.get(letras, 0) + 1
    for campo in PERSONAS:
        d = datos.get(campo)
        if not d or not d.get("valor") or d.get("firma"):
            continue
        d["valor"] = _consenso(d["valor"], cuentas)
        if d.get("valores"):
            valores = list(dict.fromkeys(_consenso(v, cuentas) for v in d["valores"]))
            if len(valores) > 1:
                d["valores"] = valores
            else:  # las lecturas eran el mismo nombre con una letra mal leída
                d.pop("valores")


def _separadores_fecha(valor, caja, textos):
    """«25 JUNIO 2012» con un guion suelto dentro de su caja: «25 - JUNIO - 2012». El OCR lee aparte, o pierde, los
    guiones finos de una fecha con el mes en letras; los dos separadores de una fecha son iguales."""
    m = re.fullmatch(r"(\d{1,2})\s+([^\W\d_]{3,10}\.?)\s+(\d{2,4})", (valor or "").strip())
    if not m or not caja:
        return valor
    alto = caja[3] - caja[1]
    for t in textos:
        s = t.texto.strip()
        if s in ("-", "–", "—", "/") and caja[0] < t.cx < caja[2] and caja[1] - 0.3 * alto < t.cy < caja[3] + 0.3 * alto:
            sep = "/" if s == "/" else "-"
            return f"{m.group(1)} {sep} {m.group(2)} {sep} {m.group(3)}"
    return valor


def _es_rotulo(t):
    """Texto con un rótulo del cuadro de títulos (en inglés o en español)."""
    return vision.coincide(t.norm, vision.PALABRAS_ROTULO) or any(re.search(p, t.norm) for c in CAMPOS.values()
                                                                    for p in c["etiquetas"])


def rotulo_por_bloques(hoja, textos, grandes=None):
    """El grupo de celdas (relectura.py en escaneos, estructura.py en hojas vectoriales) con más etiquetas del cuadro de
    títulos. None si no hay. En una hoja vectorial, cada grupo se junta con los grupos y los recuadros grandes
    (``grandes``: estructura.celdas_grandes) que tiene encima o debajo con su mismo ancho: un recuadro de más de 40 mm (el
    del título o el de las firmas en el formato ACP 2025) no está en hoja.celdas y parte el cajetín en grupos sueltos; si
    no, ganaría el de la tabla de revisiones por los rótulos de sus columnas."""
    listas = [c for t in hoja.tablas if t["tipo"] in ("lista_partes", "lista_planos")
              and (c := caja_tabla(t, textos, hoja.celdas))]

    def ajena(c):
        return any(contiene(expandir(l, 0.002), (c[0] + c[2]) / 2, (c[1] + c[3]) / 2) for l in listas)
    piezas = []
    if hoja.texto_vectorial:
        if grandes is None:
            grandes = estructura.celdas_grandes(hoja)
        piezas = [c for c in list(hoja.bloques) + list(grandes) if not ajena(c)]
    mejor, puntos = None, 0
    for b in hoja.bloques:
        # la lista de partes suele tocar el cajetín y forma con él un mismo grupo de celdas: se separa
        propias = [c for c in hoja.celdas if contiene(b, (c[0] + c[2]) / 2, (c[1] + c[3]) / 2) and not ajena(c)]
        zona = union(propias) or b
        for _ in range(4 if piezas else 0):
            ampliada = union([zona] + _celdas_del_cajetin([zona], piezas, hoja, alineadas_solo=True))
            if ampliada == zona:
                break
            zona = ampliada
        n = sum(1 for t in textos if contiene(zona, t.cx, t.cy) and _es_rotulo(t))
        if n > puntos:
            mejor, puntos = zona, n
    return (mejor, min(95, 60 + puntos * 5)) if puntos >= 3 else None


# rótulo con dos puntos dentro de un renglón: «ESCALA: AS SHOWN  FECHA: 24-JUN-2009», «DIS.: O.ORTEGA  DIB.: F.DRI»
ROTULO_EN_RENGLON = re.compile(r"(?<![A-Z0-9])(ESCALA|SCALE|FECHA|DATE|DIS|DIB|VERIF|DISENADO|DIBUJADO|VERIFICADO|REVISADO|"
                               r"PRESENTADO|APROBADO|DRAWN|CHECKED|APPROVED|HOJA|SHEET|TAMANO|SIZE|PLANO\s+N[O.]*)\s*\.?\s*:")


def partir_rotulos(t):
    """Un renglón con varios campos del cajetín (lo junta el OCR o el PDF) se parte en un texto por campo, con la caja
    repartida según la posición de cada carácter. Si tiene uno solo, queda igual."""
    if t.origen not in ("ocr", "pdf") or len(t.norm) != len(t.texto):
        return [t]
    cortes = [m.start() for m in ROTULO_EN_RENGLON.finditer(t.norm)]
    if len(cortes) < 2 and not (cortes and cortes[0] > 2):
        return [t]
    cortes = ([0] if cortes[0] > 2 else []) + cortes + [len(t.texto)]
    ancho = t.caja[2] - t.caja[0]
    salida = []
    for a, b in zip(cortes, cortes[1:]):
        parte = t.texto[a:b].strip()
        if not parte:
            continue
        caja = (t.caja[0] + ancho * a / len(t.texto), t.caja[1], t.caja[0] + ancho * b / len(t.texto), t.caja[3])
        salida.append(Texto(texto=parte, caja=caja, altura_mm=t.altura_mm, origen=t.origen, norm=normalizar(parte),
                            fuente=t.fuente, rotacion=t.rotacion))
    return salida or [t]


def rotulos_compuestos(libres):
    """Rótulo con varios campos separados por barras y su valor con el mismo número de partes, a la derecha o debajo:
    «AUTHOR/CHECKED/REVIEWED  FR/NB/GL», «DIS./DIB.  R.R./F.D.». Cada parte del valor es el dato del campo de la misma
    posición. Un rótulo bilingüe («FECHA/DATE») nombra dos veces el mismo campo y no se parte.
    Devuelve ({clave: dato}, [textos usados])."""
    datos, usados = {}, []
    for t in libres:
        partes = [p.strip() for p in t.norm.split("/")]
        if len(partes) < 2 or not all(partes) or any(t is u for u in usados):
            continue
        claves = []
        for p in partes:  # se corta en la primera parte que no es un rótulo (las fracciones «1/2» de las cotas)
            claves.append(_rotulo_de(p))
            if claves[-1] is None:
                break
        if None in claves or len(set(claves)) != len(claves):
            continue
        h = _alto(t)
        mejor = None
        for c in libres:
            if c is t or any(c is u for u in usados) or _es_etiqueta(c):
                continue
            valores = [v.strip() for v in c.texto.split("/")]
            if len(valores) != len(partes) or not all(valores) or not all(
                    re.search(CAMPOS[k]["valor"], normalizar(v)) for k, v in zip(claves, valores)):
                continue
            dx, dy = c.caja[0] - t.caja[2], c.cy - t.cy
            if -0.5 * h <= dx <= 30 * h and abs(dy) <= 1.8 * h:
                costo = dx + 4 * abs(dy)  # a la derecha, en el mismo renglón
            elif 0 < dy <= 3.2 * h and _solapa_x(c, t):
                costo = 40 * h + 3 * dy  # debajo
            else:
                continue
            if mejor is None or costo < mejor[0]:
                mejor = (costo, c, valores)
        if mejor is None:
            continue
        _, c, valores = mejor
        for clave, valor in zip(claves, valores):
            datos[clave] = {"valor": valor, "etiqueta": t.texto, "caja_etiqueta": t.caja, "caja": union([t.caja, c.caja]),
                            "compuesto": True}
        usados += [t, c]
    return datos, usados


def _logotipos(textos, hoja, celdas=()):
    """id() de los textos de un logotipo: el nombre de una empresa, su dirección o su teléfono («ENGINEERS INC.», «SAMHO
    HEAVY INDUSTRIES CO.,LTD.», «GRUPO») y los textos pegados a ellos encima, debajo o al lado («HYUNDAI», «UPC», «UNIDOS
    POR EL CANAL»). En un escaneo el OCR lee esos logotipos como texto y el más grande parecería el título. Si los dos
    textos tienen celda, deben estar en la misma."""
    mm_x, mm_y = hoja.ancho_mm or 1000.0, hoja.alto_mm or 1000.0

    def alto_mm(t):
        return t.altura_mm or _alto(t) * mm_y
    semillas = [t for t in textos if re.search(EMPRESA, t.norm)]
    ids = {id(t) for t in semillas}
    celda_de = {id(t): _celda(t, celdas) for t in textos} if celdas else {}
    pendientes = list(semillas)
    while pendientes:
        a = pendientes.pop()
        for b in textos:
            if id(b) in ids:
                continue
            ca, cb = celda_de.get(id(a)), celda_de.get(id(b))
            if ca and cb and ca != cb:
                continue
            h = max(alto_mm(a), alto_mm(b))
            gx = (max(a.caja[0], b.caja[0]) - min(a.caja[2], b.caja[2])) * mm_x  # < 0: se solapan en x
            gy = (max(a.caja[1], b.caja[1]) - min(a.caja[3], b.caja[3])) * mm_y  # < 0: se solapan en y
            if (gx < 0 and gy <= 0.8 * h) or (gy < 0 and gx <= 1.5 * h):
                ids.add(id(b))
                pendientes.append(b)
    return ids


# ------------------------------------------------------------------ rótulos y valores
def _opciones(libres, zona, celdas, ajenas=()):
    """Para cada campo, sus pares (etiqueta, valor) posibles en orden de preferencia: primero las etiquetas dentro del
    cajetín y hacia la esquina inferior derecha; para cada etiqueta, el valor escrito en ella o los textos vecinos.
    Si el campo tiene un rótulo dentro del cajetín, los de fuera no cuentan, ni los del título de una vista (``ajenas``)
    si hay otro: con la casilla vacía, el valor no se toma del rótulo de una vista («SCALE: 1:5» bajo un detalle
    junto al cajetín, «ESCALA 3"=1'») ni de una nota."""
    opciones, primeras = {}, {}
    rotulos = [t for t in libres if _es_etiqueta(t)]
    celdas_rotulo = {c for t in rotulos if (c := _celda(t, celdas))} if celdas else set()
    for clave, conf in CAMPOS.items():
        etiquetas = []
        for t in libres:
            for p in conf["etiquetas"]:
                m = re.search(p, t.norm)
                if m and not re.search(REFERENCIA_ANTES, t.norm[:m.start()]):
                    etiquetas.append((t, m))
                    break
        if zona and any(contiene(zona, t.cx, t.cy) for t, _ in etiquetas):
            etiquetas = [(t, m) for t, m in etiquetas if contiene(zona, t.cx, t.cy)]
        de_vista = [e for e in etiquetas if any(contiene(c, e[0].cx, e[0].cy) for c in ajenas)]
        if de_vista and len(de_vista) < len(etiquetas):
            etiquetas = [e for e in etiquetas if all(e is not v for v in de_vista)]
        if not etiquetas:
            continue
        etiquetas.sort(key=lambda e: (0 if zona and contiene(zona, e[0].cx, e[0].cy) else 1, -(e[0].cx + e[0].cy)))
        primeras[clave] = etiquetas[0][0]
        lista = []
        persona = conf["valor"] == PATRON_PERSONA
        for t, m in etiquetas:
            # «DRAWN BY: JY KIM», «REVISADO POR: J. PÉREZ»: la palabra que cierra el rótulo no es el comienzo del valor
            resto = re.sub(r"^(POR|BY)\b[\s:.\-#=]*", "", t.norm[m.end():].strip(" :.-#="))
            # lo que sigue al rótulo puede ser otro rótulo («DESIGNED/CHECKED»): entonces no es el valor
            if resto and not _rotulo_de(resto.strip(" /")):
                v = re.search(conf.get("valor_en_linea", conf["valor"]), resto)
                if v and not re.fullmatch(r"(POR|DE|NO|BY)", v.group(0)):
                    # con las mayúsculas del plano («Presentado: Raúl Rojas» → «Raúl Rojas», no «RAUL ROJAS»)
                    inicio = t.norm.find(resto, m.end())
                    original = t.texto[inicio:inicio + len(resto)] if len(t.norm) == len(t.texto) and inicio >= 0 else resto
                    valor = (original if conf.get("valor_completo") else _como_en_plano(t.texto, v.group(0))).strip()
                    lista.append({"costo": 0.0, "etiqueta": t, "texto": None, "valor": valor, "original": original})
                    continue
            for costo, c, v in _candidatos(t, libres, conf["valor"], persona, celdas, celdas_rotulo, rotulos):
                valor = c.texto.strip() if conf.get("valor_completo") else _como_en_plano(c.texto, v.strip())
                lista.append({"costo": costo, "etiqueta": t, "texto": c, "valor": valor, "original": valor})
        opciones[clave] = lista
    return opciones, primeras


def _asignar(opciones):
    """Reparte los textos entre los campos: cada texto es el valor de un solo campo. Si dos campos quieren el mismo, se
    lo queda el par más cercano (menor costo) y el otro pasa a su siguiente opción («CHECKED:» no se lleva el nombre de
    «DESIGNED:» que tiene encima)."""
    eleccion = {k: 0 for k in opciones}
    dueno = {}
    pendientes = list(opciones)
    while pendientes:
        k = pendientes.pop(0)
        while eleccion[k] < len(opciones[k]):
            op = opciones[k][eleccion[k]]
            if op["texto"] is None:  # valor escrito en la misma etiqueta («SCALE: 1:5»)
                break
            otro = dueno.get(id(op["texto"]))
            if otro is None:
                dueno[id(op["texto"])] = k
                break
            if op["costo"] < opciones[otro][eleccion[otro]]["costo"]:
                dueno[id(op["texto"])] = k
                eleccion[otro] += 1
                pendientes.append(otro)
                break
            eleccion[k] += 1
    return {k: opciones[k][i] for k, i in eleccion.items() if i < len(opciones[k])}


def _varios_verifican(datos, opciones, elegidas, zona):
    """Varias personas en un mismo campo («DESIGNED: … CHECKED: …» y «DRAWN: … CHECKED: …»): datos[clave]["valores"]
    lleva todos los nombres en orden de lectura; «valor» sigue siendo el elegido. Cada rótulo del cajetín aporta su valor
    más cercano que no sea el dato de otro campo."""
    duenos = {id(op["texto"]) for op in elegidas.values() if op.get("texto") is not None}
    for clave in PERSONAS:
        d, elegida = datos.get(clave), elegidas.get(clave)
        if not d or not d.get("valor") or elegida is None:
            continue
        tomados, otros = set(duenos), {}
        for op in opciones.get(clave, []):
            etq = op["etiqueta"]
            if etq is elegida["etiqueta"] or id(etq) in otros or (zona and not contiene(zona, etq.cx, etq.cy)):
                continue
            if op["texto"] is not None and id(op["texto"]) in tomados:
                continue
            otros[id(etq)] = (etq, op)
            if op["texto"] is not None:
                tomados.add(id(op["texto"]))
        if not otros:
            continue
        lista = [(elegida["etiqueta"], d["valor"])] + [(e, op["valor"]) for e, op in otros.values()]
        valores = list(dict.fromkeys(v for _, v in sorted(lista, key=lambda x: (round(x[0].cy, 2), x[0].cx)) if v))
        if len(valores) > 1:
            d["valores"] = valores


# ------------------------------------------------------------------ título y proyecto
def _celdas_del_cajetin(usadas, celdas, hoja, alineadas_solo=False):
    """Celdas dentro del rectángulo de las celdas usadas o pegadas a él y alineadas con su ancho o su alto."""
    caja = union(usadas)
    if not caja:
        return []
    tx = TOLERANCIA_MM / (hoja.ancho_mm or 1000)
    ty = TOLERANCIA_MM / (hoja.alto_mm or 1000)
    salida = []
    for c in celdas:
        if contiene(expandir(caja, tx, ty), (c[0] + c[2]) / 2, (c[1] + c[3]) / 2):
            salida.append(c)
            continue
        en_x = c[0] >= caja[0] - tx and c[2] <= caja[2] + tx
        en_y = c[1] >= caja[1] - ty and c[3] <= caja[3] + ty
        pegada_v = c[3] >= caja[1] - ty and c[1] <= caja[3] + ty
        pegada_h = c[2] >= caja[0] - tx and c[0] <= caja[2] + tx
        if (en_x and pegada_v) or (not alineadas_solo and en_y and pegada_h):
            salida.append(c)
    return salida


# título de una tabla junto al cajetín («LISTA DE PARTES DE MARCO DE SOPORTE LARGO»); lejos de las tablas, «LISTA DE
# PLANOS» puede ser el título de la hoja
TITULO_TABLA = r"\b(LISTA\s+DE\s+(PARTES|PLANOS|MATERIALES)|PARTS\s+LIST|BILL\s+OF\s+MATERIALS?|DRAWING\s+LIST)\b"


def _titulo_posible(t, numero, valores, zona_sello, patron_numero, tablas=()):
    """El texto puede ser parte del título: no es un rótulo, un valor de otro campo, el número, una fecha, un nombre,
    un dato institucional o un cargo, una empresa o dirección de un logotipo, un sello, un estado del plano ni el título
    de una tabla (``tablas``: sus cajas; sin tablas leídas, todo «LISTA DE PARTES…» se toma como título de tabla)."""
    if re.search(TITULO_TABLA, t.norm) and (not tablas or any(contiene(expandir(c, 0.015), t.cx, t.cy) for c in tablas)):
        return False
    return (not _es_etiqueta(t) and not any(z and contiene(z, t.cx, t.cy) for z in zona_sello)
            and not re.search(ENCABEZADO, t.norm) and not re.match(CARGO_INICIO, t.norm)
            and not re.search(EMPRESA, t.norm) and not re.search(ESTADO, t.norm)
            and t.texto != numero and t.texto not in valores and not re.fullmatch(patron_numero, t.norm)
            and not re.search(r"\d{1,2}[-/]\w{2,3}[-/]\d{2,4}", t.norm) and not re.fullmatch(r"[_\-\s.]+", t.texto)
            and len(t.norm) > 3 and not re.fullmatch(r"(?:[A-Z]\.\s?)+[A-Z]+", t.norm)
            and not re.search(r"\b(ESCALA|SCALE)\b", t.norm)
            and not re.search(r"\b(ING|ARQ|LIC|DR|SR)\.\s*[A-Z]{2,}", t.norm)  # «ING. LUIS ALFARO»: nombre bajo una firma
            and not any(re.match(p, t.norm) for c in CAMPOS.values() for p in c["etiquetas"] if not p.startswith("^")))


def _continuaciones(excluidos, textos):
    """id() de los textos que continúan, en el renglón de abajo, un renglón excluido del título que termina en conector:
    un cargo bajo una firma o un encabezado partido en renglones («GERENTE DE» / «INGENIERÍA MECÁNICA Y» / «ELÉCTRICA»).
    El renglón siguiente tiene la misma letra y va centrado o alineado con el anterior."""
    def sigue(t):
        return re.search(r"\b" + CONECTOR + r"$", t.norm.strip(" ,.;:"))
    ids, pendientes = set(), [t for t in excluidos if sigue(t)]
    while pendientes:
        a = pendientes.pop()
        ha = _alto(a)
        for b in textos:
            if id(b) in ids or not 0 < b.cy - a.cy <= 2.2 * ha or abs(_alto(b) - ha) > 0.3 * ha:
                continue
            if abs(b.cx - a.cx) <= 0.25 * (a.caja[2] - a.caja[0]) or abs(b.caja[0] - a.caja[0]) <= 2 * ha:
                ids.add(id(b))
                if sigue(b):
                    pendientes.append(b)
    return ids


def _n_renglones(textos):
    """Renglones distintos que ocupan los textos (dos textos a la misma altura son un renglón)."""
    filas = []
    for t in sorted(textos, key=lambda t: t.cy):
        if not filas or t.cy - filas[-1] > 0.5 * _alto(t):
            filas.append(t.cy)
    return len(filas)


def _grandes(textos, factor):
    """Los textos más altos de un grupo, en orden de lectura."""
    if not textos:
        return []
    mayor = max(t.altura_mm or _alto(t) for t in textos)
    return sorted([t for t in textos if (t.altura_mm or _alto(t)) >= factor * mayor], key=lambda t: (round(t.cy, 3), t.cx))


def _centrados(textos, celda):
    """Sin los textos apartados a un lado de la celda que comparten renglón con otro: el lugar y el país a los costados
    del título («ALL LOCKS … PANAMÁ», «TODAS LAS ESCLUSAS … PANAMÁ»). Un título alineado a la izquierda, solo en su
    renglón, se conserva."""
    centro, ancho = (celda[0] + celda[2]) / 2, max(1e-6, celda[2] - celda[0])
    salida = []
    for t in textos:
        apartado = abs(t.cx - centro) > 0.2 * ancho
        acompanado = any(u is not t and abs(u.cy - t.cy) < 0.6 * max(_alto(u), _alto(t)) for u in textos)
        if not (apartado and acompanado):
            salida.append(t)
    return salida


def _separar_proyecto(renglones):
    """(renglones del proyecto, renglones del título). El proyecto es el renglón que lo nombra más los que lo continúan
    («… OPERATIVO» / «DEL LAGO GATÚN»); el título, lo que sigue (lo de antes, como el programa al que pertenece el
    proyecto, va de lo general a lo particular y no es el título del plano)."""
    for i, t in enumerate(renglones):
        if re.search(PROYECTO_EN_TITULO, t.norm.strip(" .:")):
            j = i + 1
            while j < len(renglones) and (re.search(r"\b" + CONECTOR + r"$", renglones[j - 1].norm)
                                          or re.match(CONECTOR + r"\b", renglones[j].norm)):
                j += 1
            return renglones[i:j], renglones[j:] or renglones[:i]
    return [], renglones


# ------------------------------------------------------------------ lectura
def leer(hoja, img=None, patron_numero=PATRON_NUMERO):
    """Completa hoja.rotulo, hoja.rotulo_confianza y hoja.datos_rotulo."""
    textos = [t for t in hoja.textos if not t.fuera]
    marcos = None
    if hoja.texto_vectorial:
        from .marco import marco_lineas
        marcos = marco_lineas(hoja)
    grandes = estructura.celdas_grandes(hoja) if hoja.texto_vectorial else []
    if img is not None:
        # en escaneos el marco ya viene de las líneas de la imagen (relectura.py); en hojas vectoriales, de las del archivo
        hoja.marco = hoja.marco or (marcos[0] if marcos else None) or vision.detectar_marco(img)
        hoja.rotulo, hoja.rotulo_confianza = rotulo_por_bloques(hoja, textos, grandes) or vision.detectar_rotulo(img, textos)
    celdas = list(hoja.celdas) + grandes
    filas, bloques = _excluidas(hoja, textos, celdas)
    libres = _libres(textos, filas, bloques)
    libres = [x for t in unir_palabras(libres, celdas) for x in partir_rotulos(t)]
    zona = expandir(hoja.rotulo, 0.03) if hoja.rotulo else None
    compuestos, en_compuestos = rotulos_compuestos(libres)  # «AUTHOR/CHECKED/REVIEWED  FR/NB/GL»
    libres_simples = [t for t in libres if not any(t is u for u in en_compuestos)]
    opciones, primeras = _opciones(libres_simples, zona, celdas, _titulos_de_vistas(hoja, celdas))
    elegidas = _asignar(opciones)
    datos, usados = {}, {}
    for clave, etq in primeras.items():
        op = elegidas.get(clave)
        if op is None:  # rótulo sin valor
            datos[clave] = {"valor": "", "etiqueta": etq.texto, "caja_etiqueta": etq.caja, "caja": etq.caja}
            usados[clave] = [etq]
            continue
        t = op["etiqueta"]
        caja = union([t.caja, op["texto"].caja]) if op["texto"] is not None else t.caja
        valor = op["valor"]
        if clave == "fecha" and not hoja.texto_vectorial:
            valor = _separadores_fecha(valor, (op["texto"] or t).caja, textos)
        datos[clave] = {"valor": valor, "etiqueta": t.texto, "caja_etiqueta": t.caja, "caja": caja,
                        "_original": op["original"]}
        usados[clave] = [t] + ([op["texto"]] if op["texto"] is not None else [])
    for clave, d in compuestos.items():
        if not datos.get(clave, {}).get("valor"):
            datos[clave] = dict(d, _original=d["valor"])
            usados[clave] = [u for u in en_compuestos if contiene(expandir(d["caja"], 0.0005), u.cx, u.cy)]
    _varios_verifican(datos, opciones, elegidas, zona)
    # número de plano sin etiqueta: el texto con forma de número más grande del cajetín o hacia la esquina inferior
    # derecha; los códigos con barras («G83/CICFRD-E1121») solo si no hay ninguno con la forma habitual
    if not datos.get("numero_plano", {}).get("valor"):
        cerca = [t for t in libres if ((t.cx > 0.4 and t.cy > 0.5) or (zona and contiene(zona, t.cx, t.cy)))
                 and not re.search(PATRON_FECHA, t.norm)]
        candidatos = [t for t in cerca if re.fullmatch(patron_numero, t.norm)]
        if not candidatos and patron_numero == PATRON_NUMERO:
            candidatos = [t for t in cerca if _es_codigo_plano(t.norm)]
        if candidatos:
            t = max(candidatos, key=lambda t: (t.altura_mm or _alto(t), t.cx + t.cy))
            datos["numero_plano"] = {"valor": t.texto, "etiqueta": "", "caja_etiqueta": t.caja, "caja": t.caja, "sin_etiqueta": True}
            usados["numero_plano"] = [t]
    # hoja «1/4» y tamaño «A3» sin etiqueta, dentro del cajetín; la hoja, además, en una celda: una cota en fracción
    # de pulgada junto al cajetín («1/16») no es la hoja
    if zona and not datos.get("hoja", {}).get("valor"):
        for t in libres:
            m = re.fullmatch(HOJA_SIN_ETIQUETA, t.norm.strip(" ."))
            if m and contiene(expandir(hoja.rotulo, 0.004), t.cx, t.cy) and 0 < int(m.group(1)) <= int(m.group(2)) <= 200 \
                    and (not celdas or ((c := _celda(t, celdas)) and _area(c) < 0.03)):
                datos["hoja"] = {"valor": t.texto, "etiqueta": "", "caja_etiqueta": t.caja, "caja": t.caja, "sin_etiqueta": True}
                usados["hoja"] = [t]
                break
    if zona and not datos.get("tamano", {}).get("valor"):
        t = next((t for t in libres if re.fullmatch(TAMANOS, t.norm.strip(" .")) and contiene(zona, t.cx, t.cy)), None)
        if t:
            datos["tamano"] = {"valor": t.texto, "etiqueta": "", "caja_etiqueta": t.caja, "caja": t.caja, "sin_etiqueta": True}
            usados["tamano"] = [t]
    for d in datos.values():
        original = d.pop("_original", "") if d else ""
        if not hoja.texto_vectorial and d and d.get("valor") and d.get("etiqueta") and _es_persona(d, datos):
            d["valor"], firma = _nombre_ocr(d["valor"], original)
            if firma:
                d["firma"] = True
            if d.get("valores"):  # los demás nombres del campo, con las mismas correcciones
                valores = list(dict.fromkeys(_nombre_ocr(v, v)[0] for v in d["valores"]))
                if len(valores) > 1:
                    d["valores"] = valores
                else:
                    d.pop("valores")
    if not hoja.texto_vectorial:
        _consenso_nombres(datos, textos)
    # escaneos: una firma manuscrita no se lee con OCR, pero deja tinta junto a la etiqueta
    if img is not None and not hoja.texto_vectorial:
        for clave in ("dibujado", "disenado", "verificado", "revisado", "presentado", "aprobado"):
            d = datos.get(clave)
            if d and not d.get("valor") and d.get("caja_etiqueta"):
                e = d["caja_etiqueta"]
                h = e[3] - e[1]
                caja = (e[2] + 0.2 * h, e[1] - 1.2 * h, min(1.0, e[2] + 22 * h), e[3] + 0.6 * h)
                if hoja.rotulo:
                    caja = (caja[0], max(caja[1], hoja.rotulo[1]), min(caja[2], hoja.rotulo[2]), min(caja[3], hoja.rotulo[3]))
                if caja[2] - caja[0] > h and vision.densidad_tinta(img, caja, excluir=[t.caja for t in textos]) > 0.025:
                    d.update({"valor": FIRMA, "firma": True, "caja": union([e, caja])})
    if hoja.texto_vectorial:
        _nombres_partidos(datos, textos)
    _revision_de_tabla(hoja, datos, textos, usados)
    rev = datos.get("revision")
    if rev and rev.get("valor") and not hoja.texto_vectorial:
        rev["valor"] = _revision_ocr(rev["valor"])
    # celdas de los datos leídos: el cajetín propiamente dicho (sin el número, que suele ir fuera del marco)
    usadas = []
    for clave, ts in usados.items():
        if clave != "numero_plano" and datos.get(clave, {}).get("valor"):
            usadas += [c for c in (_celda(t, celdas) for t in ts) if c and _area(c) < 0.03]
    usadas = list(dict.fromkeys(usadas))
    # región del cajetín: la detectada en la imagen más los campos encontrados
    region = union([hoja.rotulo] + [d.get("caja") for d in datos.values() if d.get("valor")])
    if region and not hoja.rotulo:
        hoja.rotulo, hoja.rotulo_confianza = region, 60
    celda_titulo = _titulo(hoja, datos, libres_simples, region, usadas, celdas, patron_numero)
    if hoja.texto_vectorial and len(usadas) >= 3:
        hoja.rotulo = _rotulo_por_celdas(hoja, usadas + ([celda_titulo] if celda_titulo else []), datos, textos,
                                         hoja.celdas) or hoja.rotulo
    hoja.datos_rotulo = datos
    return datos


def _nombres_partidos(datos, textos):
    """Nombre de una firma partido en dos renglones por el ancho de la casilla («PRESENTADO: ING. EMERSON» / «BARAHONA» en
    el formato ACP 2025 de la Draga AAZ): el renglón siguiente empieza bajo el rótulo, no es un rótulo ni un cargo
    («GERENTE ENCARGADO, …») y no cabía en el primer renglón antes del texto de la derecha (otro rótulo). Un nombre
    impreso bajo la línea de firma («ING. ALEX D. MEDINA», centrado bajo «ALEX D. MEDINA») no empieza bajo el rótulo."""
    for clave in PERSONAS:
        d = datos.get(clave)
        if not d or not d.get("valor") or not d.get("caja_etiqueta") or d.get("valores") or d.get("firma"):
            continue
        e, caja = d["caja_etiqueta"], d["caja"]
        h = max(1e-4, e[3] - e[1])
        if abs(caja[1] - e[1]) > 0.3 * h or caja[2] <= e[2]:
            continue  # el valor va a la derecha del rótulo, en su mismo renglón
        renglon = sorted((t for t in textos if 0.8 * h <= t.caja[1] - e[1] <= 1.6 * h and t.caja[0] >= e[0] - 0.5 * h
                          and t.caja[0] <= caja[2]), key=lambda t: t.caja[0])
        if not renglon or abs(renglon[0].caja[0] - e[0]) > 0.5 * h:
            continue
        partes = [renglon[0]]
        for t in renglon[1:]:  # palabras seguidas del mismo renglón
            if t.caja[0] - partes[-1].caja[2] > 0.8 * h:
                break
            partes.append(t)
        resto = " ".join(t.texto for t in partes)
        norm = normalizar(resto)
        if (_rotulo_de(norm) is not None or re.search(CARGO, norm) or re.search(INSTITUCIONAL, norm)
                or not re.fullmatch(r"[A-Z][A-Z.\s'\-]*", norm) or len(norm) < 3):
            continue
        ancho = partes[-1].caja[2] - partes[0].caja[0]
        derecha = [t.caja[0] for t in textos if t.caja[0] > caja[2] and t.caja[1] < caja[3] + 1.6 * h and t.caja[3] > caja[1]]
        if min(derecha, default=1.0) - caja[2] > ancho + h:
            continue  # cabía en el primer renglón: el de abajo es otro dato
        d["valor"] = f"{d['valor']} {resto}"
        d["caja"] = union([caja] + [t.caja for t in partes])


def _revision_de_tabla(hoja, datos, textos, usados):
    """Sin casilla de revisión en el cajetín, la revisión vigente es la fila más reciente de la tabla de revisiones.
    Si el cajetín tiene su propia casilla y quedó vacía (sin llenar o sin leer), no se completa con la tabla: ocultaría
    la casilla vacía (B-03) y la comparación del cajetín con la tabla (B-11) coincidiría por fuerza."""
    previo = datos.get("revision") or {}
    if previo.get("valor"):
        return
    tabla = next((t for t in hoja.tablas if t["tipo"] == "revisiones" and t.get("filas")), None)
    caja_tabla = (tabla or {}).get("caja")
    filas = [{"revision": f.get("revision", ""), "caja": f.get("_caja")} for f in (tabla or {}).get("filas", [])]
    if not filas:  # la tabla no se leyó por filas (filas sobre el encabezado): se lee por la columna REV
        bloque = bloque_revisiones(textos, hoja)
        caja_tabla = (bloque or {}).get("caja") or caja_tabla
        filas = [{"revision": f["revision"], "caja": f["caja"]} for f in (bloque or {}).get("filas", [])]
    filas = [f for f in filas if re.fullmatch(r"[A-Z0-9]{1,3}", (f["revision"] or "").strip(" .-"))]
    if not filas:
        return
    e = previo.get("caja_etiqueta")
    if e and not (caja_tabla and contiene(expandir(caja_tabla, 0.005), (e[0] + e[2]) / 2, (e[1] + e[3]) / 2)):
        return  # el rótulo «REV» es de una casilla del cajetín, no el encabezado de la tabla
    ultima = max(filas, key=lambda f: orden_revision(f["revision"]))
    datos["revision"] = {"valor": ultima["revision"].strip(" .-"), "etiqueta": previo.get("etiqueta", ""),
                         "caja_etiqueta": previo.get("caja_etiqueta") or ultima["caja"], "caja": ultima["caja"],
                         "sin_etiqueta": not previo, "origen": "tabla de revisiones"}
    usados.pop("revision", None)


def _titulos_de_vistas(hoja, celdas):
    """Cajas de los títulos de las vistas con escala o identificador («UPPER ROD END ASSEMBLY / SCALE: 1:5»). El título
    de una vista dentro de una celda chica no cuenta: puede ser el propio título del plano tomado por una vista
    («VISTAS Y PARTES»)."""
    cajas = []
    for v in hoja.vistas:
        c = v.get("caja_etiqueta")
        if not c or v.get("origen") == "idw" or not (v.get("escala_texto") or v.get("sin_escala") or v.get("identificador")):
            continue
        centro = Texto(texto="", caja=c)
        celda = _celda(centro, celdas) if celdas else None
        if celda is None or _area(celda) >= 0.03:
            cajas.append(expandir(c, 0.002))
    return cajas


def _cajas_ajenas_al_titulo(hoja, celdas):
    """(vistas, imágenes): cajas cuyos textos no son del título del plano aunque estén junto al cajetín. Vistas: los
    títulos de las vistas cercanas («UPPER ROD END ASSEMBLY», con su escala). Imágenes: las chicas pegadas en la hoja
    (hasta un 2 %: logotipos como «HYUNDAI», sellos y firmas escaneados, no el dibujo); de ellas solo se descarta lo
    leído con OCR, porque un texto del archivo escrito encima de una imagen es del plano."""
    imagenes = [c for c in (hoja.lectura or {}).get("imagenes") or [] if _area(c) < 0.02]
    return _titulos_de_vistas(hoja, celdas), imagenes


def _titulo(hoja, datos, libres, region, usadas, celdas, patron_numero):
    """Título (y proyecto) sin etiqueta. Devuelve la celda del título si se encontró por celdas."""
    if datos.get("titulo", {}).get("valor") or not region:
        return None
    numero = datos.get("numero_plano", {}).get("valor", "")
    valores = {d.get("valor") for d in datos.values()}
    # recuadro del sello profesional (nombre, «INGENIERA MECÁNICA», «LICENCIA No.», «FIRMA», «Ley 15 de 1959»): no es título
    sellos = [t for t in libres if vision.coincide(t.norm, SELLO_PROFESIONAL)]
    zona_sello = [expandir(union([s.caja for s in sellos if abs(s.cx - c.cx) < 0.06]), 0.004, 0.025) for c in sellos]
    # logotipos de las empresas (en un escaneo el OCR los lee: «HYUNDAI» sería el texto más alto del cajetín)
    cerca = [t for t in libres if contiene(expandir(region, 0.02), t.cx, t.cy)]
    logos = _logotipos(cerca, hoja, celdas)
    vistas_cerca, imagenes = _cajas_ajenas_al_titulo(hoja, celdas)
    tablas = [t["caja"] for t in hoja.tablas if t.get("caja")]
    posibles = [t for t in libres if _titulo_posible(t, numero, valores, zona_sello, patron_numero, tablas)
                and id(t) not in logos
                and not any(contiene(c, t.cx, t.cy) for c in vistas_cerca)
                and not (t.origen == "ocr" and any(contiene(c, t.cx, t.cy) for c in imagenes))]
    excluidos = [t for t in libres if re.search(ENCABEZADO, t.norm) or re.match(CARGO_INICIO, t.norm)]
    continuan = _continuaciones(excluidos, posibles)
    posibles = [t for t in posibles if id(t) not in continuan]
    celda_titulo, renglones = None, []
    if len(usadas) >= 2:
        # celda del título: la del cajetín (o pegada a él) con el texto más alto; entre celdas con textos de alto
        # parecido (con OCR la altura varía con las letras), la de más renglones: el título suele ocupar varios y la
        # celda vecina con el tipo de plano («FUNCTIONAL REQUIREMENT DIAGRAM») uno solo
        opciones = []
        for c in _celdas_del_cajetin(usadas, celdas, hoja):
            dentro = [t for t in posibles if contiene(c, t.cx, t.cy)]
            alto = max((t.altura_mm or _alto(t) for t in dentro), default=0.0)
            if alto > 0:
                opciones.append((alto, _n_renglones(dentro), c, dentro))
        if opciones:
            mayor = max(o[0] for o in opciones)
            _, _, celda_titulo, renglones = max((o for o in opciones if o[0] >= 0.8 * mayor), key=lambda o: (o[1], o[0]))
    if renglones:
        # en la celda del título caben renglones más chicos que el mayor («Entrenamiento de Pasacables en el Atlántico»)
        grandes = _grandes(_centrados(renglones, celda_titulo), 0.45)
    else:  # sin celdas: los textos grandes de la región del cajetín (con OCR la altura varía más con las letras)
        celda_titulo = None
        grandes = _grandes([t for t in posibles if contiene(expandir(region, 0.005), t.cx, t.cy)],
                           0.55 if hoja.texto_vectorial else 0.7)
    proyecto, titulo = _separar_proyecto(grandes)
    if proyecto and not datos.get("proyecto", {}).get("valor"):
        datos["proyecto"] = {"valor": " ".join(t.texto for t in proyecto), "etiqueta": "", "caja_etiqueta": proyecto[0].caja,
                             "caja": union([t.caja for t in proyecto]), "sin_etiqueta": True}
    elif proyecto:
        titulo = grandes
    if titulo:
        datos["titulo"] = {"valor": " / ".join(t.texto for t in titulo), "etiqueta": "", "caja_etiqueta": titulo[0].caja,
                           "caja": union([t.caja for t in titulo]), "sin_etiqueta": True}
    return celda_titulo


def _rotulo_por_celdas(hoja, usadas, datos, textos=(), celdas=()):
    """Cajetín de una hoja vectorial: las celdas de los datos leídos y del título, más los grupos de celdas que tienen
    encima o debajo con el mismo ancho (tabla de revisiones, logotipos) y el número de plano. No se extiende a los
    recuadros vecinos de otro ancho (sello del ingeniero, representante autorizado), que dejarían dentro del cajetín
    los títulos de las vistas cercanas, ni a las otras tablas (con su ancho real: caja_tabla)."""
    otras_tablas = [c for t in hoja.tablas if t["tipo"] != "revisiones" and (c := caja_tabla(t, textos, celdas))]
    caja = union(usadas)
    for _ in range(4):
        nuevas = [b for b in _celdas_del_cajetin([caja], hoja.bloques, hoja, alineadas_solo=True)
                  if not any(min(b[2], t[2]) > max(b[0], t[0]) and min(b[3], t[3]) > max(b[1], t[1]) for t in otras_tablas)]
        ampliada = union([caja] + nuevas)
        if ampliada == caja:
            break
        caja = ampliada
    numero = datos.get("numero_plano", {})
    if numero.get("valor") and numero.get("caja"):
        caja = union([caja, numero["caja"]])
    return caja
