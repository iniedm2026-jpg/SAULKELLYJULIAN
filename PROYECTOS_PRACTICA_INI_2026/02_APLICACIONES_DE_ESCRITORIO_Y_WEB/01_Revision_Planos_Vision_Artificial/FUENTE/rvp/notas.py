"""Notas generales numeradas y tolerancias generales (bloque de tolerancias o «ISO 2768» del cajetín).

Las notas se buscan en este orden:
1. Bloques con cabecera: «NOTES:», «GENERAL NOTES», «NOTAS GENERALES», «NOTES FOR …», «NOTAS DE PINTURA»…; «NOTE:»,
   «WELDING NOTES:» o «NOTAS ESPECÍFICAS» solo cuando las siguen notas numeradas (una «NOTE:» suelta suele ser un
   párrafo sin número, y si la siguen notas que no empiezan en la 1 es un párrafo entre las notas de otro bloque). Las
   cabeceras de notas se leen antes que esas, para que una «NOTE:» que venga antes en el archivo no se quede con las
   notas del bloque. La cabecera es el renglón entero: hay PDF que entregan cada palabra como un texto aparte («NOTAS»
   «GENERALES»).
2. Listas numeradas fuera de esos bloques: la que hace de notas generales en una hoja sin cabecera de notas
   («VALVE INSTALLATION:» con 1., 1.1., 2. …) y los procedimientos con su título («Preparación de superficie» 1, 2, 3;
   «OPERACIÓN» / «A. ELEVACIÓN …» 1, 2, 3). Cada lista es un bloque con su numeración propia: donde la numeración
   vuelve a empezar en 1 bajo otro título empieza otra lista.
3. Notas sueltas numeradas bajo una vista: «NOTE 1: SHOP MUST …».
Cada nota une todos sus renglones. El número y el texto pueden ser textos distintos (AutoCAD y el OCR los separan); los
renglones siguientes van con sangría o al ras del número; una lista larga sigue arriba de la columna de al lado. Los
subpuntos («1.1.», «2.10.») van en la clave «subnotas» de su nota, así «numero» sigue siendo entero para las reglas.
"""
from __future__ import annotations

import re
from dataclasses import replace
from statistics import median

from .base_texto import _alto, _unir, agrupar_filas, horizontal, bloque_bajo
from .documento import normalizar
from .vision import contiene, union


ENCABEZADO_NOTAS = r"^(GENERAL\s+NOTES|NOTAS\s+GENERALES|NOTES|NOTAS|NOTES\s+FOR\b.*|NOTAS\s+(DE|PARA)\b.*)\s*:?$"
# cabeceras que forman bloque solo si las siguen notas numeradas: «NOTE:», «WELDING NOTES», y en español el calificativo
# va detrás («NOTAS ESPECÍFICAS», «NOTAS ADICIONALES»)
ENCABEZADO_SI_NUMERADO = (r"^(NOTE|NOTA|(GENERAL\s+NOTES|NOTAS\s+GENERALES)\b.+|(?!(SEE|VER|REFER)\b)(?!.*\bAND\b)[A-Z]+"
                          r"(\s+[A-Z]+)?\s+NOTES(\s*\(.*\))?|NOTAS\s+(?!(VER|DEL?|EN|PARA|Y)\b)[A-Z]+(\s+[A-Z]+)?(\s*\(.*\))?)"
                          r"\s*:?$")
NOTA_SUELTA = re.compile(r"^\s*(NOTE|NOTA)\s*(\d{1,2})\s*(?:\.-|[:.)\-])\s*(?=\S)", re.IGNORECASE)
# cabecera «NOTE:» / «NOTA:» sola: dentro de un bloque suele anunciar un párrafo entre notas, no una lista propia
NOTA_SOLA = r"^(NOTE|NOTA)\s*:?$"
GARABATO = re.compile(r"[\s\ufffd]*\ufffd[\s\ufffd]*")  # renglón de una fuente sin decodificar (solo caracteres U+FFFD)
# número que va como texto aparte del renglón: «1.», «1.1.», «2.10.», «3)», «[4]»
SOLO_NUMERO = re.compile(r"\s*(?:\[(\d{1,2})\]|(\d{1,2}(?:\.\d{1,2})?)\s*(\.-|[.)\-,»;])?)\s*")
# «[4]» leído por el OCR: el corchete de cierre sale como «1», «l», «I», «|» o «!» («[41 METALLIZED») o se pierde, y a
# veces se pierde el número («[ ] IN PREPARATION»)
CORCHETE_OCR = re.compile(r"\s*\[\s*(\d{0,2})\s*([\]1lI|!)])?\s+(.*)$")
# renglón de una lista de definiciones («Típ: Típico», «VT: Inspección visual», «PL. = PLACA»): la sigla y su sentido
DEFINICION = re.compile(r"^[A-ZÁÉÍÓÚÑa-záéíóúñ][\w.+/&-]{0,9}\s*[:=]\s*\S")
# después de un número sin punto, una unidad o una cantidad no empieza una nota («2 TRAMOS», «4 X 30MM»)
UNIDAD = r"(?:MM|CM|M|IN|INCH(?:ES)?|FT|X|PL|PLACES?|EA|EACH|HOLES?|PCS|TYP|DEG|KG|LB|NM|TRAMOS?|PIES|VECES)\b"


def _numero(texto):
    """Número con que empieza un renglón de nota: (número, resto, con_signo) o None.

    «1.», «1)», «1-», «1.-», «[1]», «1.1.», «2.10.»; el OCR lee «6,» o «6»» por «6.». Sin signo («4 MATERIAL», o el OCR
    que pierde el punto: «1 PARA …») el número solo vale si lo confirma la numeración (ver _items).
    """
    m = re.match(r"\s*\[(\d{1,2})\]\s*(.*)$", texto)
    if m:
        return m.group(1), m.group(2), True
    m = re.match(r"\s*(\d{1,2}(?:\.\d{1,2})?)\s*(?:\.-|[.)\-,»;])(?=\s|$|[A-Za-z(\"'])\s*(.*)$", texto)
    if m:
        return m.group(1), m.group(2), True
    m = re.match(r"\s*(\d{1,2}(?:\.\d{1,2})?)\s+(?=[A-ZÁÉÍÓÚÑ(\"'])(?!" + UNIDAD + r")(.*)$", texto)
    if m:
        return m.group(1), m.group(2), False
    return None


def _texto_de(textos):
    return " ".join(t.texto.strip() for t in textos).strip()


def _numero_fila(fila):
    """(número, texto, x donde empieza el texto, con_signo) de un renglón (textos de izquierda a derecha)."""
    m = SOLO_NUMERO.fullmatch(fila[0].texto)
    if m and len(fila) > 1:
        return m.group(1) or m.group(2), _texto_de(fila[1:]), fila[1].caja[0], bool(m.group(1) or m.group(3))
    r = _numero(_texto_de(fila))
    if r:  # número y texto en el mismo texto: no se sabe dónde empieza el texto, se toma al ras del número
        return r[0], r[1], fila[0].caja[0], r[2]
    return None, _texto_de(fila), fila[0].caja[0], False


def _relacion(hoja):
    """Factor que pasa una altura (fracción del alto de la hoja) a fracción del ancho, para medir huecos en x."""
    if hoja.ancho_mm and hoja.alto_mm:
        return hoja.alto_mm / hoja.ancho_mm
    if hoja.ancho_px and hoja.alto_px:
        return hoja.alto_px / hoja.ancho_px
    return 1.0


def _es_cabecera(texto_norm):
    return bool(re.match(ENCABEZADO_NOTAS, texto_norm) or re.match(ENCABEZADO_SI_NUMERADO, texto_norm))


def _candidatos(hoja):
    """Textos que pueden ser de una nota: horizontales, legibles y dentro del marco (los rótulos de zona del margen
    quedan al lado de los renglones)."""
    return [t for t in hoja.textos if horizontal(t) and not GARABATO.fullmatch(t.texto)
            and not (hoja.marco and not contiene(hoja.marco, t.cx, t.cy))]


def _seguidos(primero, textos, relacion):
    """«primero» y los textos que lo siguen en su renglón sin un hueco grande: más allá empieza otra columna o el
    dibujo. Los mucho más altos (rótulos de zona del margen, números de globo) no son del renglón."""
    fila = [primero]
    for x in textos:
        if x.caja[0] <= primero.caja[0] or x is primero or _alto(x) > 2 * _alto(primero):
            continue
        if x.caja[0] - fila[-1].caja[2] > 3 * _alto(fila[-1]) * relacion:
            break
        fila.append(x)
    return fila


def _fila_desde(t, candidatos, relacion):
    """El texto «t» y los que lo siguen en su renglón (ver _seguidos)."""
    return _seguidos(t, sorted((x for x in candidatos if abs(x.cy - t.cy) <= 0.5 * _alto(t)), key=lambda x: x.caja[0]),
                     relacion)


def _columna(candidatos, izq, arriba, h, relacion, usados, primer_hueco=3.6, hueco=2.4):
    """Renglones de una columna de notas de «arriba» hacia abajo.

    Un renglón es de la columna si empieza entre 2 alturas a la izquierda de «izq» y 12 a la derecha (sangría de
    números y subnúmeros). La columna termina en un hueco grande (salvo que después siga la numeración), en otra
    cabecera de notas o donde el texto se achica (tabla de revisiones, cajetín). De cada renglón quedan los textos
    seguidos y los que empiezan antes del borde derecho de la columna (valores tabulados dentro de una nota:
    «CARBON (%)   3.25 TO 3.35»); lo que empieza más a la derecha es otra columna o el dibujo.
    """
    hx = h * relacion
    debajo = [t for t in candidatos if t.cy > arriba and id(t) not in usados and t.caja[0] >= izq - 2 * hx]
    filas, completas, alturas, previo, numerados = [], [], [], arriba, 0
    for f in agrupar_filas(debajo, 0.5):
        textos = f["textos"]
        if textos[0].caja[0] > izq + 12 * hx:
            continue
        fila = _seguidos(textos[0], textos, relacion)
        cy = sum(t.cy for t in fila) / len(fila)
        alto = max(_alto(t) for t in fila)
        limite = (hueco if filas else primer_hueco) * max(h, alto)
        numero, _, _, con_signo = _numero_fila(fila)
        # una nota separada por un blanco doble sigue la lista si trae el número que toca («2.15.» después de «2.14.»)
        if cy - previo > limite and not (filas and cy - previo <= 2 * limite
                                         and numero in _siguientes(_items([filas], relacion)[0])):
            break
        if filas and (_es_cabecera(normalizar(_texto_de(fila))) or (len(alturas) > 2 and alto < 0.6 * median(alturas))):
            break
        # la numeración vuelve a empezar en 1 bajo un título propio: otra lista («Preparación de superficie» 1, 2, 3 /
        # «Aplicación de pintura» 1, 2); la columna termina antes de ese título, que queda para la lista siguiente
        if numero == "1" and con_signo and numerados >= 2:
            titulo = _titulo_al_final(filas, relacion)
            if titulo:
                del filas[-titulo:], completas[-titulo:], alturas[-titulo:]
                break
        numerados += numero is not None
        filas.append(fila)
        completas.append(textos)
        alturas.append(alto)
        previo = cy
    if filas:
        borde = max(t.caja[2] for f in filas for t in f)
        for fila, textos in zip(filas, completas):
            fila += [t for t in textos if t.caja[0] > fila[-1].caja[2] and t.caja[0] < borde - hx
                     and _alto(t) <= 2 * _alto(fila[0])]
    return filas


def _titulo_al_final(filas, relacion):
    """Cuántos renglones del final de la columna (0, 1 o 2) son el título de la lista que empieza justo debajo en 1: sin
    número, al ras de los números o a su izquierda (no con la sangría de la nota) y separados de la nota anterior por un
    blanco mayor que el paso entre renglones. Sin ese título, un «1.» suelto puede ser un número mal leído por el OCR y
    la columna sigue."""
    ys = [sum(t.cy for t in f) / len(f) for f in filas]
    pasos = sorted(b - a for a, b in zip(ys, ys[1:]) if b > a)
    numeros = [f[0].caja[0] for f in filas if _numero_fila(f)[0] is not None]
    if not pasos or not numeros:
        return 0
    paso, x_num = pasos[len(pasos) // 4], min(numeros)  # paso entre renglones de una misma nota
    for k in (1, 2):
        if k >= len(filas):
            break
        titulo = filas[-k:]
        hx = max(_alto(t) for t in titulo[0]) * relacion
        if any(_numero_fila(f)[0] is not None or f[0].caja[0] > x_num + 1.5 * hx for f in titulo):
            break
        if k == 2 and ys[-1] - ys[-2] > 1.4 * paso:
            break  # dos renglones del título van al paso de renglón
        if ys[-k] - ys[-k - 1] > 1.4 * paso:
            return k
    return 0


def _siguientes(items):
    """Números que pueden seguir a la última nota leída: su subpunto siguiente o la nota siguiente."""
    if not items:
        return set()
    u = items[-1]
    return {f"{u['numero']}.{len(u['subnotas']) + 1}", str(u["numero"] + 1)}


def _continuacion(candidatos, columna, arriba, h, relacion, esperados, usados):
    """Columna de al lado donde sigue la numeración (notas largas en varias columnas): a la derecha de la columna
    actual, empieza cerca de la altura de la cabecera con el número que sigue («5.2.» después de «5.1.»)."""
    x_izq = min(f[0].caja[0] for f in columna)
    x_der = max(t.caja[2] for f in columna for t in f)
    hx = h * relacion
    alcance = max(x_der - x_izq, 30 * hx)  # la columna siguiente empieza a menos de un ancho de columna
    opciones = []
    for t in candidatos:
        if id(t) in usados or not (x_der + hx < t.caja[0] <= x_der + alcance):
            continue
        if not (arriba - 2 * h <= t.caja[1] <= arriba + 8 * h):
            continue
        numero, _, _, con_signo = _numero_fila(_fila_desde(t, candidatos, relacion))
        if not (con_signo and numero in esperados):
            continue
        # con notas numeradas encima, en la misma columna, es otro bloque que trae su propia nota con ese número
        # («WELDING NOTES:» 1., 2., 4.); una cabecera «NOTES (CONT.)» encima sí es la continuación
        if any(x is not t and arriba - 2 * h <= x.caja[1] and x.cy < t.caja[1] and abs(x.caja[0] - t.caja[0]) <= 2 * hx
               and _numero_fila(_fila_desde(x, candidatos, relacion))[0] is not None for x in candidatos):
            continue
        opciones.append(t)
    if not opciones:
        return []
    t = min(opciones, key=lambda t: (t.caja[1], t.caja[0]))
    return _columna(candidatos, t.caja[0], t.caja[1], h, relacion, usados, primer_hueco=99)


def _con_sangria(columnas, relacion):
    """¿Los renglones que siguen a una nota van alineados con su texto (sangría francesa) o al ras del número? Vota el
    renglón siguiente de cada nota cuyo número es un texto aparte; el hueco tras el número no basta para saberlo."""
    votos = [0, 0]
    for columna in columnas:
        for fila, siguiente in zip(columna, columna[1:]):
            numero, _, x_texto, _ = _numero_fila(fila)
            hx = max(_alto(t) for t in fila) * relacion
            if numero is None or x_texto - fila[0].caja[0] <= 0.5 * hx or _numero_fila(siguiente)[0] is not None:
                continue
            votos[siguiente[0].caja[0] >= x_texto - 0.5 * hx] += 1
    return votos[1] > votos[0]


def _items(columnas, relacion, ocr=False):
    """Reparte los renglones de un bloque en notas numeradas.

    Devuelve (notas, previas): las notas con sus subnotas y los renglones anteriores a la primera nota. Un renglón sin
    número sigue a la nota abierta salvo que sea un subtítulo o un texto suelto: más alto que las notas o, si las notas
    van con sangría francesa, empezado a la izquierda del texto de la nota («MATERIAL REQUIREMENTS:», «NOTE: …» entre
    notas). Desde ahí, los renglones sin número no son de ninguna nota hasta el número siguiente.
    """
    alturas = [max(_alto(t) for t in f) for c in columnas for f in c]
    tipica = median(alturas) if alturas else 0
    con_sangria = _con_sangria(columnas, relacion)
    items, previas, actual, cerrada, ultimo_con_signo = [], [], None, False, True
    for columna in columnas:
        col_num = None  # x de los números de las notas en esta columna
        pasos = [b[0].cy - a[0].cy for a, b in zip(columna, columna[1:]) if b[0].cy > a[0].cy]
        paso = median(pasos) if pasos else 0  # distancia típica entre renglones de la columna
        previa = None
        for fila in columna:
            anterior, previa = previa, fila
            h = max(_alto(t) for t in fila)
            hx = h * relacion
            numero, resto, x_texto, con_signo = _numero_fila(fila)
            x0 = fila[0].caja[0]
            cajas = [t.caja for t in fila]
            principal = items[-1] if items else None
            nueva = None
            # un número sin signo («4 MATERIAL», o el OCR que pierde el punto) solo abre nota al empezar un párrafo: el
            # renglón anterior cerró su frase, queda más espacio que entre renglones o las notas ya van sin signo; si
            # no, es la frase que sigue («… SHALL RECEIVE» / «2 COATS OF PRIMER …»)
            parrafo = con_signo or anterior is None or not ultimo_con_signo or bool(
                re.search(r"[.:;]\s*$", _texto_de(anterior))) or bool(paso and fila[0].cy - anterior[0].cy > 1.35 * paso)
            if numero is not None and "." in numero:  # subpunto «1.1»
                padre, sub = (int(x) for x in numero.split("."))
                if principal is not None and principal["numero"] == padre and (
                        con_signo or (sub == len(principal["subnotas"]) + 1 and parrafo)):
                    nueva = {"numero": numero, "texto": resto, "cajas": cajas, "x_num": x0, "x_texto": x_texto}
                    principal["subnotas"].append(nueva)
                elif con_signo and principal is None or (principal is not None and padre == principal["numero"] + 1
                                                         and con_signo and sub == 1):
                    # lista que empieza en el subpunto («1.1.» sin «1.»): la nota principal queda sin texto propio
                    principal = {"numero": padre, "texto": "", "cajas": [], "subnotas": [], "x_num": x0, "x_texto": x0}
                    items.append(principal)
                    nueva = {"numero": numero, "texto": resto, "cajas": cajas, "x_num": x0, "x_texto": x_texto}
                    principal["subnotas"].append(nueva)
            elif numero is not None:
                n = int(numero)
                en_columna = col_num is None or x0 <= col_num + 1.5 * hx
                esperado = n == (principal["numero"] + 1 if principal else 1)
                # sin signo, el número vale si es el que sigue y está donde van los números (no a media frase)
                if en_columna and (con_signo or (esperado and (principal is None or (col_num is not None and parrafo)))):
                    nueva = {"numero": n, "texto": resto, "cajas": cajas, "subnotas": [], "x_num": x0, "x_texto": x_texto}
                    items.append(nueva)
                    col_num = x0 if col_num is None else min(col_num, x0)
            elif ocr and parrafo and (col_num is None or x0 <= col_num + 1.5 * hx) and CORCHETE_OCR.match(_texto_de(fila)):
                # «[n]» mal leído («[41 …» por «[4] …», «[ ] …»): vale si una de sus lecturas es el número que toca; sin
                # número legible, se deduce del orden y queda como inferido
                m = CORCHETE_OCR.match(_texto_de(fila))
                d, cierre = m.group(1), m.group(2)
                esperado = principal["numero"] + 1 if principal else 1
                lecturas = {d, d[:-1]} if len(d) == 2 and d.endswith("1") and not cierre else {d}
                if str(esperado) in lecturas or (not d and cierre):
                    nueva = {"numero": esperado, "texto": m.group(3), "cajas": cajas, "subnotas": [], "x_num": x0,
                             "x_texto": x0, "inferido": not d}
                    items.append(nueva)
                    col_num = x0 if col_num is None else min(col_num, x0)
                    con_signo = True  # numeración con corchetes: las notas siguientes llevan signo
            if nueva is not None:
                actual, cerrada, ultimo_con_signo = nueva, False, con_signo
                continue
            texto = _texto_de(fila)
            if actual is None:
                previas.append(fila)
                continue
            if cerrada:
                continue
            # más alto que las notas: un subtítulo; se mide el texto más bajo del renglón, porque una fracción apilada
            # o un símbolo de otra fuente agrandan la caja de uno solo
            alto_distinto = tipica and min(_alto(t) for t in fila) > (1.6 if ocr else 1.25) * tipica
            sangria = con_sangria and actual["x_texto"] - actual["x_num"] > hx
            # la lista que anuncia la nota («6. Abreviaturas:» y debajo «Típ: Típico», «VT: Inspección visual»): sus
            # renglones son de la nota aunque empiecen al ras del número, como un subtítulo
            definicion = (actual["texto"].rstrip().endswith(":") or actual.get("lista")) and DEFINICION.match(texto)
            if definicion:
                actual["lista"] = True
            elif alto_distinto or (sangria and x0 < actual["x_texto"] - hx):
                cerrada = True
                continue
            actual["texto"] = (actual["texto"] + " " + texto).strip()
            actual["cajas"] += cajas
    return items, previas


def _salida_items(items):
    salida = []
    for i in items:
        subnotas = [{"numero": s["numero"], "texto": s["texto"], "caja": union(s["cajas"])} for s in i["subnotas"]]
        salida.append({"numero": i["numero"], "texto": i["texto"], "inferido": i.get("inferido", False),
                       "caja": union(i["cajas"]) or union([s["caja"] for s in subnotas]), "subnotas": subnotas})
    return salida


def _caja_bloque(hoja, cab, columnas):
    """Caja del bloque. Con varias columnas, la unión puede tapar otra cosa (el cajetín bajo la última columna): se usa
    entonces la caja de la primera columna, que es la de la cabecera."""
    cajas = [union([cab.caja] + [t.caja for f in columnas[0] for t in f])]
    cajas += [union([t.caja for f in c for t in f]) for c in columnas[1:] if c]
    total = union(cajas)
    if len(cajas) > 1:
        propios = {id(t) for c in columnas for f in c for t in f} | {id(cab)}
        if any(id(t) not in propios and contiene(total, t.cx, t.cy) and not any(contiene(c, t.cx, t.cy) for c in cajas)
               for t in hoja.textos):
            return cajas[0], cajas
    return total, cajas


def _filas_grupo(hoja, cab):
    """Objeto de Inventor: el bloque son los renglones de su grupo, hasta la siguiente cabecera del mismo grupo (una
    nota de Inventor puede traer «GENERAL NOTES» y «NOTES FOR METALLIZING» juntas)."""
    h = _alto(cab)
    grupo = [t for t in bloque_bajo(hoja, cab) if t is not cab and not GARABATO.fullmatch(t.texto)]
    fin = min((t.cy for t in grupo if t.cy > cab.cy + 0.5 * h and _es_cabecera(t.norm)), default=2.0)
    lineas = [t for t in grupo if cab.cy + 0.5 * h < t.cy < fin]
    return [f["textos"] for f in agrupar_filas(lineas, 0.5)]


def _bloque(hoja, cab, candidatos, usados, relacion, titulo=None, exigir_numeros=False, desde_nota=False):
    """Bloque de notas bajo la cabecera «cab», bajo el título de una lista sin cabecera o, con «desde_nota», desde la
    propia nota 1 de una lista sin título."""
    ocr = cab.origen == "ocr"
    h = _alto(cab)
    if cab.grupo.startswith("SM") and not desde_nota:
        columnas = [_filas_grupo(hoja, cab)]
    else:
        if desde_nota:
            columnas = [_columna(candidatos, cab.caja[0], cab.caja[1], h, relacion, usados, primer_hueco=99)]
        else:
            columnas = [_columna(candidatos, cab.caja[0], cab.cy + 0.5 * h, h, relacion, usados)]
        while columnas[-1] and len(columnas) < 4:
            esperados = _siguientes(_items(columnas, relacion, ocr)[0])
            propios = usados | {id(t) for c in columnas for f in c for t in f}
            otra = _continuacion(candidatos, columnas[-1], cab.caja[1], h, relacion, esperados, propios)
            if not otra:
                break
            columnas.append(otra)
    items, previas = _items(columnas, relacion, ocr)
    if items and items[0]["numero"] == 2 and previas and ocr:
        # el OCR no leyó el «1.» de la primera nota: el texto que precede a la nota 2 es la nota 1
        items.insert(0, {"numero": 1, "texto": " ".join(_texto_de(f) for f in previas), "subnotas": [],
                         "cajas": [t.caja for f in previas for t in f], "inferido": True})
    lineas = [t for c in columnas for f in c for t in f if not re.fullmatch(r":", t.texto)]
    if (exigir_numeros and not items) or (not items and not lineas):
        return None
    if re.match(NOTA_SOLA, cab.norm) and items and items[0]["numero"] != 1:
        return None  # «NOTE:» entre las notas 2 y 3 de otro bloque: lo que sigue no es una lista propia
    usados.update(id(t) for t in lineas)
    usados.add(id(cab))
    caja, cajas = _caja_bloque(hoja, cab, columnas)
    return {"titulo": (titulo if titulo is not None else cab.texto).rstrip(" :"), "items": _salida_items(items),
            "texto": " ".join(t.texto for t in lineas), "caja": caja, "cajas": cajas, "caja_titulo": cab.caja}


def _en_caja(caja, otra):
    return bool(caja and otra) and contiene(caja, (otra[0] + otra[2]) / 2, (otra[1] + otra[3]) / 2)


# subtítulo con letra sobre la nota 1: «A. ELEVACIÓN …», «B) DESCENSO …» (el OCR lee el punto como «,» o «»»)
SUBTITULO_LETRA = r"^\(?[A-Z]\s*[.,)»:;]\s+\S"


def _titulo_lista(candidatos, t0, relacion, usados=frozenset()):
    """Título de una lista numerada sin cabecera de notas: (texto donde empieza el título, título) o None.

    Se sube desde la nota 1 por renglones seguidos de la misma columna (puede haber un párrafo entre ambos) hasta un
    blanco grande. El renglón de arriba es el título si es más alto que las notas o termina en «:» («VALVE
    INSTALLATION:», «OPERACIÓN»); si justo encima de la nota 1 hay además un subtítulo con letra o con «:» («A.
    ELEVACIÓN DEL CONJUNTO …»), el título es «OPERACIÓN / A. ELEVACIÓN …». Si el de arriba no lo es, el título es el
    renglón suelto justo encima de la nota 1, al ras de los números o a su izquierda («Preparación de superficie»,
    «Colores:»), con el rótulo de arriba delante si su letra es mayor («Procedimiento de Pintura / Preparación de
    superficie»). Un renglón de otra lista o numerado no es subtítulo."""
    h, hx = _alto(t0), _alto(t0) * relacion
    arriba = [t for t in candidatos if t.cy < t0.cy - 0.5 * h and t0.caja[0] - 3 * hx <= t.caja[0] <= t0.caja[0] + 12 * hx]
    filas, previo = [], t0.cy  # primer texto de cada renglón, de la nota 1 hacia arriba
    for f in agrupar_filas(arriba, 0.5)[::-1]:
        primero = f["textos"][0]
        if previo - primero.cy > 3 * max(h, _alto(primero)):  # entre el párrafo previo y la nota 1 suele haber un blanco
            break
        filas.append(primero)
        previo = primero.cy
    if not filas:
        return None

    def texto(t):
        return _texto_de(_fila_desde(t, candidatos, relacion)).strip()

    tope, cerca = filas[-1], filas[0]
    # el renglón de encima es título si empieza al ras de los números o a su izquierda: la columna de la lista se lee
    # desde el título, y un rótulo centrado o con sangría la dejaría sin sus números
    if id(cerca) in usados or _numero_fila(_fila_desde(cerca, candidatos, relacion))[0] is not None or \
            len(texto(cerca)) > 90 or cerca.caja[0] > t0.caja[0] + 1.5 * hx:
        cerca = None
    subtitulo = cerca is not None and bool(re.match(SUBTITULO_LETRA, normalizar(texto(cerca)))
                                           or texto(cerca).endswith((":", ";")))
    if id(tope) not in usados and (_alto(tope) >= 1.2 * h or texto(tope).endswith(":")):
        if subtitulo and cerca is not tope:
            return cerca, f"{texto(tope).rstrip(' :')} / {texto(cerca)}"
        return tope, texto(tope)
    if cerca is None:
        return None
    # renglón suelto: más lejos del renglón de arriba que de la nota 1
    suelto = len(filas) == 1 or filas[0].cy - filas[1].cy > 1.5 * (t0.cy - filas[0].cy)
    if not (subtitulo or suelto):
        return None
    seccion = tope is not cerca and id(tope) not in usados and _alto(tope) >= 1.1 * h
    return cerca, (f"{texto(tope).rstrip(' :')} / " if seccion else "") + texto(cerca)


def _listas_sin_cabecera(hoja, candidatos, usados, relacion, exigir_titulo=False):
    """Listas numeradas fuera de los bloques con cabecera: la que hace de notas generales en una hoja sin cabecera de
    notas y los procedimientos con su título («Preparación de superficie» 1, 2, 3). Se exige una columna con al menos
    dos notas seguidas desde la 1, para no tomar títulos de vista numerados («1. Refuerzo 1»), ni las filas de una tabla
    (lista de partes). Con «exigir_titulo» (la hoja ya tiene notas con cabecera) la lista necesita su título; sin él, una
    lista a la que no se llega desde su título se lee desde la nota 1, como una lista sin título."""
    tablas = [x["caja"] for x in hoja.tablas if x.get("caja")]

    def es_lista(bloque):
        # las notas 1 y 2 seguidas en la misma columna: dos títulos de vista «1. …» y «2. …» lado a lado no son lista
        numeros = [i["numero"] for i in bloque["items"]] if bloque else []
        return numeros[:2] == [1, 2] and _en_caja(bloque["cajas"][0], bloque["items"][1]["caja"])

    salida = []
    for t in sorted(candidatos, key=lambda t: (t.cy, t.cx)):
        # «1.», «1)», «[1]» y las lecturas del OCR «1,» o «1;» (las mismas que acepta _numero)
        if id(t) in usados or not re.match(r"\s*(?:\[\s*1\s*\]|1\s*[.)\-,»;])", t.texto) or \
                any(contiene(c, t.cx, t.cy) for c in tablas):
            continue
        numero, resto, _, con_signo = _numero_fila(_fila_desde(t, candidatos, relacion))
        if numero != "1" or not con_signo or not resto:
            continue
        titulo = _titulo_lista(candidatos, t, relacion, usados)
        if titulo is None and exigir_titulo:
            continue
        bloque, prueba = None, set(usados)  # una lista descartada no deja sus textos usados
        if titulo is not None:
            cab, nombre = titulo
            bloque = _bloque(hoja, cab, candidatos, prueba, relacion, exigir_numeros=True, titulo=nombre)
            if es_lista(bloque):
                prueba.update(id(x) for x in _fila_desde(cab, candidatos, relacion))
            elif exigir_titulo:
                continue
            else:  # desde el título no se llega a la lista: se lee desde la nota 1, como una lista sin título
                bloque, prueba = None, set(usados)
        if bloque is None:
            bloque = _bloque(hoja, t, candidatos, prueba, relacion, titulo="", exigir_numeros=True, desde_nota=True)
        if not es_lista(bloque):
            continue
        usados |= prueba
        salida.append(bloque)
    return salida


def _notas_sueltas(hoja, candidatos, usados, relacion):
    """«NOTE 1: SHOP MUST …» bajo una vista: nota numerada sin bloque, con los renglones que la siguen al ras. La misma
    nota repetida en dos detalles se lee una vez."""
    items, vistas, titulo, cajas = [], set(), None, []
    for t in sorted(candidatos, key=lambda t: (t.cy, t.cx)):
        if id(t) in usados or not t.norm.startswith(("NOTE", "NOTA")):
            continue
        fila = _fila_desde(t, candidatos, relacion)  # «NOTE», «1:» y el texto pueden ser textos aparte
        primera = _texto_de(fila)
        m = NOTA_SUELTA.match(primera)
        if not m:
            continue
        h, hx = _alto(t), _alto(t) * relacion
        # la nota empieza su renglón: con un texto pegado a la izquierda es una referencia partida («SEE» «NOTE 2. …»)
        if any(x is not t and abs(x.cy - t.cy) <= 0.5 * h and x.caja[0] < t.caja[0] and -hx <= t.caja[0] - x.caja[2] <= 2 * hx
               for x in candidatos):
            continue
        filas = [fila]
        for f in _columna(candidatos, t.caja[0], t.cy + 0.5 * h, h, relacion, usados | {id(x) for x in fila},
                          primer_hueco=2.0, hueco=2.0):
            al_ras = t.caja[0] - hx <= f[0].caja[0] <= t.caja[0] + 3 * hx
            if not al_ras or _numero_fila(f)[0] or NOTA_SUELTA.match(_texto_de(f)):
                break
            filas.append(f)
        texto = " ".join([primera[m.end():]] + [_texto_de(f) for f in filas[1:]])
        texto = re.sub(r"\s+", " ", texto).strip()
        clave = (int(m.group(2)), re.sub(r"\W", "", normalizar(texto)))
        usados.update(id(x) for f in filas for x in f)
        if clave in vistas:
            continue
        vistas.add(clave)
        titulo = titulo or m.group(1)
        caja = union([x.caja for f in filas for x in f])
        cajas.append(caja)
        items.append({"numero": clave[0], "texto": texto, "caja": caja, "inferido": False, "subnotas": []})
    if not items:
        return None
    # notas en distintos lugares: la caja del bloque es la de la primera (la unión taparía el dibujo entre ellas)
    caja = union(cajas) if len(cajas) == 1 else cajas[0]
    items.sort(key=lambda i: i["numero"])
    return {"titulo": titulo.upper(), "items": items, "texto": " ".join(i["texto"] for i in items), "caja": caja,
            "cajas": cajas, "caja_titulo": cajas[0]}


def _vecino_izquierdo(t, candidatos, relacion):
    """Texto pegado a la izquierda de t en su renglón (la palabra anterior, separada por un espacio), o None."""
    h = _alto(t)
    return min((x for x in candidatos if x is not t and abs(x.cy - t.cy) <= 0.5 * h and x.caja[2] <= t.caja[0] + 0.2 * h * relacion
                and t.caja[0] - x.caja[2] <= 1.2 * h * relacion), key=lambda x: t.caja[0] - x.caja[2], default=None)


def _frase(t, candidatos, relacion):
    """t y las palabras que lo siguen en su renglón separadas por un espacio (no un texto lejano del mismo renglón)."""
    h = _alto(t)
    fila = [t]
    for x in sorted((x for x in candidatos if x is not t and abs(x.cy - t.cy) <= 0.5 * h and x.caja[0] > t.caja[0]),
                    key=lambda x: x.caja[0]):
        if x.caja[0] - fila[-1].caja[2] > 1.2 * h * relacion:
            break
        fila.append(x)
    return fila


# palabra que, justo antes de «NOTES»/«NOTAS», hace de la cabecera una referencia dentro de una frase
ANTES_DE_REFERENCIA = r"\b(SEE|VER|REFER|PER|SEGUN|IN|EN|AND|Y|THE|LAS|LOS|TO|A)$"


def _cabeceras(hoja, candidatos, relacion):
    """Cabeceras de notas: [(índice, cabecera, textos del renglón)]. La cabecera es el renglón entero, porque hay PDF que
    entregan cada palabra como un texto («NOTAS» «GENERALES», «GENERAL» «NOTES»): se une la frase desde la palabra
    pegada a la izquierda de «NOTES»/«NOTAS» (hasta dos) hasta la última palabra seguida, o hasta esa palabra si la
    frase sigue con otra cosa («NOTES: SEE SHEET 2»). Una cabecera precedida por «SEE», «VER»… es una referencia en una
    frase («… SEE GENERAL NOTES», «VER NOTAS GENERALES»), no una cabecera."""
    salida = []
    for i, t in enumerate(hoja.textos):
        if not horizontal(t) or not re.search(r"\bNOT(?:E|A)S?\b", t.norm):
            continue
        izquierda = []
        while len(izquierda) < 2:
            x = _vecino_izquierdo(izquierda[0] if izquierda else t, candidatos, relacion)
            if x is None:
                break
            izquierda.insert(0, x)
        derecha = _frase(t, candidatos, relacion)
        opciones = [f for f in (izquierda + derecha, izquierda + [t], izquierda[-1:] + derecha, izquierda[-1:] + [t])
                    if len(f) > 1] + [[t]]
        fila = next((f for f in opciones if _es_cabecera(t.norm if len(f) == 1 else normalizar(_texto_de(f)))), None)
        if fila is None:
            continue
        # la palabra de antes se mira en la frase que forma cabecera: en «SEE GENERAL NOTES» la cabecera sería «GENERAL
        # NOTES» y lo que la precede es «SEE»
        antes = _vecino_izquierdo(fila[0], candidatos, relacion)
        if antes is not None and re.search(ANTES_DE_REFERENCIA, antes.norm):
            continue
        salida.append((i, t if len(fila) == 1 else replace(_unir(fila), grupo=t.grupo), fila))
    return salida


def notas(hoja):
    """Bloques de notas numeradas: [{titulo, items: [{numero, texto, caja, inferido, subnotas}], texto, caja, cajas,
    caja_titulo}]. «numero» es entero; los subpuntos van en «subnotas» con su número escrito («1.1»)."""
    relacion = _relacion(hoja)
    candidatos = _candidatos(hoja)
    usados, encontrados = set(), []
    cabeceras = _cabeceras(hoja, candidatos, relacion)
    # primero las cabeceras de notas («NOTES:», «NOTAS GENERALES»): así una «NOTE:» suelta o un «X NOTES» que venga
    # antes en el archivo no se queda con las notas del bloque principal
    for i, cab, fila in sorted(cabeceras, key=lambda x: not re.match(ENCABEZADO_NOTAS, x[1].norm)):
        if any(id(x) in usados for x in fila):
            continue
        bloque = _bloque(hoja, cab, candidatos, usados, relacion, exigir_numeros=not re.match(ENCABEZADO_NOTAS, cab.norm))
        if bloque:
            usados.update(id(x) for x in fila)
            encontrados.append((i, bloque))
    salida = [b for _, b in sorted(encontrados, key=lambda x: x[0])]  # en el orden de la hoja, como antes
    # listas numeradas fuera de esos bloques: sin notas bajo una cabecera (o solo un rótulo «NOTES» vacío del cajetín),
    # la lista que hace de notas generales; si no, solo procedimientos con su título
    salida += _listas_sin_cabecera(hoja, candidatos, usados, relacion, exigir_titulo=any(b["items"] for b in salida))
    sueltas = _notas_sueltas(hoja, candidatos, usados, relacion)
    if sueltas:
        salida.append(sueltas)
    return salida


PALABRAS_NUM = {"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "UN": 1, "UNA": 1, "DOS": 2, "TRES": 3, "CUATRO": 4}


ISO2768 = r"(?:ISO\s*)?2768(?:\s*[-:]?\s*-?\s*([FMCV])\s*([HKL])?\b)?"


def _restituir_iso(texto, textos):
    """«2768» en la tolerancia general es la norma ISO 2768. El OCR de Windows pierde «ISO» en la letra de los cajetines
    escaneados («Tol. Gen. 2768: -mK») o la lee «IS0»: se escribe la norma completa. En un PDF con texto se deja lo
    escrito. Devuelve (texto, restituido)."""
    if not textos or any(t.origen != "ocr" for t in textos) or re.search(r"\b(ISO|DIN|EN|UNE)\s*-?\s*2?2768", normalizar(texto)):
        return texto, False
    nuevo = re.sub(r"(?:\b[Il1|]S[O0]\s*)?(?<![\dA-Za-z])2768(?!\d)", "ISO 2768", texto, count=1)
    return nuevo, nuevo != texto


def _tolerancia_cajetin(hoja):
    """Tolerancia general en una celda del cajetín: «Tol. Gen. ISO 2768: -mK» o «Tolerancia | Gen. ISO 2768: -mK».

    El OCR suele partirla en varios textos y a veces pierde «ISO»: se acepta «2768» con «TOL», «GEN» o «ISO» al lado.
    """
    for t in hoja.textos:
        m = re.search(ISO2768, t.norm)
        if not m or not horizontal(t):
            continue
        h = _alto(t)
        # textos inmediatamente a la izquierda, encadenados sin huecos grandes («Tol. Gen.» antes de «2768: -mK»)
        vecinos, borde = [], t
        while True:
            x = min((x for x in hoja.textos if x is not borde and x not in vecinos and abs(x.cy - t.cy) <= 0.8 * h
                     and -1 * h <= borde.caja[0] - x.caja[2] <= 3 * h), key=lambda x: borde.caja[0] - x.caja[2], default=None)
            if x is None or len(vecinos) >= 3:
                break
            vecinos.append(x)
            borde = x
        contexto = " ".join(x.norm for x in sorted(vecinos, key=lambda x: x.caja[0])) + " " + t.norm[:m.start()]
        if not re.search(r"\b(TOL\w*|GEN\w*|ISO)\b", contexto) and "ISO" not in m.group(0):
            continue
        original = re.search(r"2768\s*[-:]?\s*-?\s*([FMCVfmcv])\s*([HKLhkl])?", t.texto)
        clase = (original.group(1) + (original.group(2) or "")) if original else (m.group(1) or "") + (m.group(2) or "")
        if not clase:  # «Gen. ISO 2768:» con la clase en el texto siguiente o sin leer
            siguiente = next((x for x in sorted(hoja.textos, key=lambda x: x.caja[0]) if abs(x.cy - t.cy) <= 0.8 * h
                              and 0 <= x.caja[0] - t.caja[2] <= 4 * h), None)
            c = re.match(r"\s*-?\s*([FMCVfmcv])([HKLhkl])?\b", siguiente.texto) if siguiente else None
            clase = (c.group(1) + (c.group(2) or "")) if c else ""
            vecinos += [siguiente] if c else []
        textos = sorted(vecinos + [t], key=lambda x: x.caja[0])
        texto, restituido = _restituir_iso(" ".join(x.texto for x in textos), textos)
        return {"texto": texto, "filas": [" ".join(x.norm for x in textos)], "decimales": {},
                "fracciones": "", "angulos": "", "iso2768": clase, "caja": union([x.caja for x in textos]), "fundicion": False,
                "iso_restituido": restituido}
    return {}


# «UNLESS OTHERWISE SPECIFIED…», «A MENOS QUE SE INDIQUE LO CONTRARIO, LAS TOLERANCIAS…», «EXCEPTO DONDE SE INDIQUE…»,
# «TOLERANCIAS GENERALES», «TOLERANCIAS DIMENSIONALES»
CABECERA_TOLERANCIA = (r"^(UNLESS\s+OTHERWISE|SALVO\s|A\s+MENOS\s+QUE|EXCEPTO\s+(DONDE|QUE|LO)\b|"
                       r"TOLERANCIAS?\s+(GENERALES|DIMENSIONALES|NO\s+INDICADAS)|GENERAL\s+TOLERANCES?)")


def _cabeceras_tolerancia(hoja):
    """Textos que pueden encabezar el bloque de tolerancias: [(cabecera, textos de su renglón)]. Si el PDF entrega cada
    palabra como un texto («A» «MENOS» «QUE» …), la cabecera es el renglón unido desde su primera palabra."""
    relacion = _relacion(hoja)
    horizontales = [t for t in hoja.textos if horizontal(t)]
    for t in hoja.textos:
        if re.match(CABECERA_TOLERANCIA, t.norm) or re.search(r"ISO\s*2768", t.norm):
            yield t, [t]
            continue
        if not horizontal(t) or not re.fullmatch(r"UNLESS|SALVO|A|EXCEPTO|TOLERANCIAS?|GENERAL", t.norm):
            continue
        if _vecino_izquierdo(t, horizontales, relacion) is not None:
            continue  # la palabra no empieza su renglón
        fila = _frase(t, horizontales, relacion)
        if len(fila) > 1 and re.match(CABECERA_TOLERANCIA, normalizar(_texto_de(fila))):
            yield replace(_unir(fila), grupo=t.grupo), fila


def tolerancias(hoja):
    """Bloque de tolerancias generales: {texto, decimales {n: valor}, fracciones, angulos, iso2768, caja}."""
    # un renglón dentro de una nota numerada («… EN PULGADAS» / «A MENOS QUE SE INDIQUE …») no encabeza un bloque
    en_notas = [i["caja"] for b in hoja.notas for i in b.get("items", []) if i.get("caja")]
    for cab, fila in _cabeceras_tolerancia(hoja):
        if len(fila) > 1 and any(contiene(c, cab.cx, cab.cy) for c in en_notas):
            continue
        # bajo «TOLERANCES ARE AS FOLLOWS:» suele quedar un renglón en blanco
        bloque = [t for t in bloque_bajo(hoja, cab, 2.4) if t is cab or not any(t is x for x in fila)]
        if not cab.grupo.startswith("SM") and hoja.ancho_mm and hoja.alto_mm:
            # sin objeto de Inventor: el bloque llega hasta el ancho de su cabecera; a la derecha suele empezar el cajetín,
            # con textos en los mismos renglones («REV.», «ESCALA:»)
            h_x = _alto(cab) * hoja.alto_mm / hoja.ancho_mm
            alineados = [t for t in bloque if abs(t.caja[0] - cab.caja[0]) <= 1.5 * h_x]
            limite = max(t.caja[2] for t in alineados) + 2 * h_x
            bloque = [t for t in bloque if t.caja[2] <= limite]
        texto = " ".join(t.norm for t in bloque)
        if not re.search(r"TOLERANC|ISO\s*2768|DECIMAL|±|\+/-", texto):
            continue
        filas = [" ".join(t.norm for t in f["textos"]) for f in agrupar_filas([t for t in bloque if horizontal(t)])]
        valores = {}
        for fila in filas:
            m = re.search(r"\b(ONE|TWO|THREE|FOUR|UN|UNA|DOS|TRES|CUATRO|\d)\s+(DECIMAL(ES)?)\b.*?(±|\+/-|\+-)\s*([\d.]+)", fila)
            if m:
                clave = m.group(1)
                valores.setdefault(int(clave) if clave.isdigit() else PALABRAS_NUM[clave], m.group(5))
            m = re.search(r"\bX\.(X{1,4})\s*(±|\+/-)\s*([\d.]+)", fila)
            if m:
                valores.setdefault(len(m.group(1)), m.group(3))
        unido = " ".join(filas)
        # «FRACTIONS ±1/64», «FRACCIONES:   +/- 1/64» (el valor tabulado a la derecha del rótulo con dos puntos)
        fracciones = re.search(r"(FRACCION(ES)?|FRACTIONS?)\b\s*:?\s*(±|\+/-)\s*(\d+/\d+)", unido)
        angulos = re.search(r"(ANGLES?|ANGULOS?|ANGULAR\s+DIMENSIONS?)\b\s*:?\s*(±|\+/-)\s*([\d.]+\s*O?)", unido)
        iso = re.search(r"ISO\s*2768\s*[-:]?\s*-?\s*([FMCV][HKL]?)\b", unido)
        return {"texto": " ".join(t.texto for t in bloque), "filas": filas, "decimales": valores,
                "fracciones": fracciones.group(4) if fracciones else "",
                "angulos": angulos.group(3).replace("O", "°").strip() if angulos else "",
                "iso2768": iso.group(1) if iso else "", "caja": union([t.caja for t in bloque]),
                "fundicion": bool(re.search(r"CASTING\s+TOLERANCES|TOLERANCIAS\s+DE\s+FUNDICION", unido))}
    return _tolerancia_cajetin(hoja)
