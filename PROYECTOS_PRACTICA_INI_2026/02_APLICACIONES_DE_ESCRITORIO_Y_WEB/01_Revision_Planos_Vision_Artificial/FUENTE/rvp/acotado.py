"""Cotas de la hoja: con .idw, una por objeto de Inventor; en PDF y escaneos, textos con forma de cota agrupados con su
tolerancia, cantidad, prefijo y notas («4X ⌀.781 +.062/-.000»). La lectura de cada cota está en cotas.py.

Sin objetos de Inventor, una cota es un texto con forma de cota y lo que la acompaña, en cualquier giro:
- en el mismo renglón: cantidad, prefijo, tolerancias apiladas y notas («2X», «⌀», «+.000», «TYP.»);
- en los renglones siguientes del mismo texto de varios renglones: «REF», «NOM FLATS», «CORE DRILL / DEPTH», y la
  profundidad o la caja de un agujero («4X ⌴⌀1 9/16» / «↧1/4»);
- los dos valores apilados de una cota límite («55.00» sobre «54.75»), con el «⌀» a media altura, y el «⌒» de una
  longitud de arco escrito sobre el valor;
- la variable de una tabla del plano («"A"», «L1 - 80.00 REF») y el radio sin valor («16X R»).
No son cotas: valores de rugosidad sobre su símbolo, el contenido de un símbolo (globo, dato, soldadura o marco de
tolerancia, también el que el detector no marcó pero está dibujado), el tamaño de una soldadura (apilado, con la cola
«Típ.» o junto al filete o la V dibujados), números de tablas sin líneas, la escala gráfica («0 100 200 mm»), rótulos
grandes (globos, vistas), renglones de un párrafo de nota, el número que sigue a una palabra («NOTE 4», «PL. 1/2»), la
fila de una tabla de tolerancias generales («+/- 1°»), la designación de un tornillo («M12 x 1.75 x 35mm LONG SOCKET
HEAD CAP SCREW») ni la rosca de algo que se describe («M36 x 4.0 REXROTH POSITION INDICATOR CONNECTION»). Un número con
su línea de cota (que lo atraviesa o corre justo debajo) es una cota aunque otro número quede apilado como en un símbolo
de soldadura."""
from __future__ import annotations

import math
import re
from bisect import bisect_left, bisect_right
from dataclasses import replace
from statistics import median

from . import cotas as lectura_cotas
from .base_texto import NUM, _alto, horizontal, del_grupo
from .documento import normalizar
from .vision import contiene, expandir, union


# ------------------------------------------------------------------ cotas y globos
COTA = re.compile(r"^(?:\d+X\s+)?(?:R|Ø|⌀|SR|S⌀|@|ø|⌴⌀|⌵⌀|⌴|⌵|↧)?\s*(?:" + lectura_cotas.PIES + "|" + NUM
                  + r"(?:\s*(?:°(?:\s*\d+(?:\.\d+)?')?|'|\"|IN|MM|O|º|\*))?)(?:\s*(?:±|\+/-)\s*" + NUM + r")?$")


ESCALA_ANTES = re.compile(r"\b(SCALE|ESCALA)\s*:?\s*$", re.I)


TIPICO = re.compile(r"^(T[IÍ]P|TYP)\.?$", re.I)


# una palabra que califica la cota antes del valor con prefijo o unidad: «ROUND R3.0 TYP», «APPROX. 120mm»
CALIFICADOR = re.compile(r"^(?P<palabra>[A-ZÁÉÍÓÚÑ]{3,}\.?)\s+(?P<resto>.+)$", re.I)
APROXIMADO = re.compile(r"(APPROX|APROX|APPROXIMATELY|APROXIMADAMENTE|ABOUT|NOM|NOMINAL)\.?", re.I)
# serie preferente de rugosidad Ra (ISO 1302, ASME Y14.36): µm y µin
SERIE_RA = {0.025, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 6.3, 12.5, 25, 50, 1, 2, 4, 8, 16, 32, 63, 125, 250, 500, 1000}
# fecha con el mismo separador («08-SEP-2011», «12/03/2010», «2011-09-08»); «1 9/16» es una fracción, no una fecha
FECHA = re.compile(r"\b\d{1,2}([-/.])\d{1,2}\1\d{2,4}\b|\b\d{1,2}([-/. ])[A-Z]{3,4}\.?\2\d{2,4}\b"
                   r"|\b\d{4}([-/.])\d{1,2}\3\d{1,2}\b")
PROFUNDIDAD = re.compile(r"\b(DEEP|DP|DEPTH|THRU|PROF\w*|PASANTE)\b|↧", re.I)
ILEGIBLE = chr(0xFFFD)  # carácter de un PDF sin mapa Unicode: el texto está pero no se puede leer
# palabra al final de un renglón que pide que la frase siga en el renglón de abajo
CONTINUA = re.compile(r"\b(ON|TO|OF|AT|FOR|WITH|AND|OR|IN|BY|FROM|EN|DE|DEL|A|AL|CON|Y|O|PARA|POR|SOBRE|DESDE|HASTA)$", re.I)
# magnitudes que se nombran sobre una cota con su variable («LENGTH L1», «CARRERA C»)
MAGNITUD = re.compile(r"\b(?:LENGTH|WIDTH|HEIGHT|DEPTH|THICKNESS|DIAMETER|DIA|RADIUS|STROKE|TRAVEL|DISTANCE|SPAN|GAP|"
                      r"CLEARANCE|OPENING|PITCH|LONGITUD|LARGO|ANCHO|ALTURA|ALTO|PROFUNDIDAD|ESPESOR|DI[AÁ]METRO|RADIO|"
                      r"CARRERA|RECORRIDO|DISTANCIA|LUZ|HOLGURA|ABERTURA|APERTURA|PASO)\b")
# unidades de otras magnitudes: «2.5 KG», «20.7 MPa», «250.0 N·m» o «3.5 GPM» son datos de una nota, no cotas
OTRA_MAGNITUD = re.compile(r"(?:KGF?|KGS|LBF?|LBS|OZ|TON|KN|N[·.\-]?M|KN[·.\-]?M|LBF?[·.\-]?(?:FT|IN)|(?:FT|IN)[·.\-]?LBF?S?|"
                           r"PSIG?|KSI|K?PA|MPA|GPA|BAR|GPM|LPM|L/MIN|RPM|HP|KW|VAC|VDC|HZ|GAL|LITR[OE]S?|LITERS?|KG/CM2?)\b",
                           re.I)


def cotas(hoja):
    """Cotas con valor, prefijo, tolerancias y cantidad (cotas.py). Con .idw se agrupan por objeto; si no, por texto."""
    salida = []
    hoja_mm = (hoja.ancho_mm or 1000.0, hoja.alto_mm or 1000.0)
    for a in hoja.anotaciones:
        if a.get("tipo") not in ("cota_lineal", "cota_diametro", "cota_radio", "cota_angular", "chaflan", "nota_agujero"):
            continue
        textos = [t for t in del_grupo(hoja, a["id"])]
        if not textos:
            continue
        c = lectura_cotas.armar(a["tipo"], textos, a["caja"], a["id"], hoja_mm, a.get("flechas"))
        c["fuera"] = bool(a.get("fuera"))
        salida.append(c)
    if salida or hoja.anotaciones:
        return salida
    # sin objetos: textos con forma de cota fuera de tablas, notas, cajetín, títulos de vista, símbolos y margen
    grafica = escala_grafica(hoja.textos)["ids"]
    libres, corregidos = _normalizar_ocr(_mixtos_ocr(_unir_palabras(_libres(hoja), hoja_mm, set(grafica)), hoja_mm),
                                         pulgadas=not hoja.texto_vectorial and _nota_en_pulgadas(hoja))
    libres = _ajuste_entre_parentesis(libres, hoja_mm)  # «⌀8.68 H11 (+.01/-.00)» de Inventor 2025, en un texto
    candidatos = [t for t in libres if _es_candidato(t)]
    # «SCALE: 1/1» de una vista: la fracción que sigue al rótulo de escala no es una cota
    escalas = {id(t) for t in candidatos if any(
        ESCALA_ANTES.search(o.texto) and abs(o.cy - t.cy) < 0.5 * _alto(t) and 0 <= t.caja[0] - o.caja[2] < 4 * _alto(t)
        for o in hoja.textos if o is not t)}
    lineas = _Lineas(hoja, hoja_mm)
    # el valor de un marco de tolerancia que el detector no marcó («⏤ | .50» dibujado con trazos)
    en_marco = {id(t) for t in candidatos if re.fullmatch(NUM, t.texto.strip()) and lineas.compartimiento(t)}
    descartes = (_de_soldadura(hoja, candidatos, lineas, hoja_mm, libres) | _rotulos_de_zona(candidatos) | escalas
                 | set(grafica) | _rugosidad(hoja, candidatos, hoja_mm)
                 | _tabla_de_numeros(candidatos, hoja_mm) | _rotulos_grandes(candidatos) | _ruido_ocr(candidatos, hoja.textos)
                 | _frases(libres, candidatos, hoja_mm)
                 | _filas_con_fecha(libres, candidatos) | _tolerancias_sueltas(libres, candidatos, hoja_mm)
                 | _numeracion(candidatos, hoja_mm) | en_marco)
    simbolo = _en_simbolos(hoja, libres, hoja_mm)
    grupos = [g for g in _agrupar_cotas([t for t in candidatos if id(t) not in descartes], hoja_mm)
              if not all(id(t) in simbolo for t in g)]  # el contenido de un símbolo no es una cota
    en_grupo = {id(t) for g in grupos for t in g}
    renglones = _Renglones(hoja_mm, lineas)
    for g in grupos:  # «SEE NOTE 1» suelto no es un valor: es un renglón que acompaña a una cota
        renglones.agregar(g, any(_con_valor(t) for t in g) and not all(NOTA_ABAJO.match(t.texto.strip()) for t in g))
    for t in libres:  # renglones de palabras que pueden seguir a una cota («FULL THREAD», «DEPTH»)
        if (id(t) not in en_grupo and id(t) not in descartes and id(t) not in simbolo
                and re.search("[A-Za-zÁÉÍÓÚÑáéíóúñ" + ILEGIBLE + "]", t.texto)):
            renglones.agregar([t], False)  # un texto ilegible (U+FFFD) también corta la cadena de renglones
    con_numero = sorted((u for u in renglones.unidades if u["valor"]), key=lambda u: (round(u["cy"], 3), u["cx"]))
    esquema = _sin_escala(hoja) and not _con_lineas_de_cota(grupos, lineas)
    tomados = set()
    seguidos = {}
    for u in con_numero:
        if id(u) not in tomados:  # una cota que continúa el renglón de otra («… SPACED ON» + «⌀140.00 BC») ya está tomada
            seguidos[id(u)] = renglones.seguir(u, tomados)
    previos = {id(u): renglones.previo(u, tomados) for u in con_numero if id(u) in seguidos}
    for u in con_numero:
        if id(u) not in seguidos or id(u) in tomados:
            continue
        if not any(_con_valor(t) for t in u["textos"]):
            continue  # un «⌀» o un «TYP.» sueltos no son cotas
        if not previos[id(u)] and renglones.en_parrafo(u, tomados):
            continue  # renglón de una nota que empieza con un número («90° INTO ROD GROOVES.»)
        c = _componer(u["textos"], hoja_mm)
        if not c or not (c.get("valor") or c["tipo"] == "cota_radio"):
            continue  # «16X R» es un radio sin valor (cotas.revisar lo deja con dudas)
        if any(id(t) in corregidos for t in u["textos"]):
            c["corregida"] = True  # la lectura del OCR se corrigió (la cota queda con dudas)
        if c["texto"].count("(") > c["texto"].count(")"):
            c = _con_cierre(c, u, hoja.textos, hoja_mm)
        extra = seguidos[id(u)]
        if extra:
            c = _con_renglones(c, extra, hoja_mm=hoja_mm)
        if previos[id(u)]:
            c = _con_renglones(c, [previos[id(u)]], antes=True, hoja_mm=hoja_mm)
        if not _es_cota(c):
            continue
        if u["base"].origen == "ocr" and MES_ANNO.fullmatch(c["texto"].strip()):
            continue  # «07.2016» (mes y año) que el OCR leyó con el cero como «⌀»: una fecha, no un diámetro
        if (esquema and re.fullmatch(NUM, c["texto"].strip())
                and not any(lineas.atraviesa(t) or lineas.debajo(t) for t in u["textos"])):
            continue  # en un esquema sin escala, un número solo sin línea de cota es el rótulo de un equipo o una marca
        salida.append(c)
    return salida


# mes y año («07.2016», «7/2016»), con el cero inicial leído por el OCR como «⌀»
MES_ANNO = re.compile(r"[⌀Ø0]?(?:0?[1-9]|1[0-2])[./-](?:19[5-9]\d|20[0-4]\d)")
# escala del cajetín que dice que el plano no está a escala
SIN_ESCALA_ROTULO = re.compile(r"^(?:N/?A|NONE|N\.?T\.?S\.?|NOT\s+TO\s+SCALE|NO\s+SCALE|SIN\s+ESCALA|S/E)$", re.I)


def _sin_escala(hoja):
    """La hoja no tiene ninguna vista a escala: es un esquema o un diagrama (todas sus vistas dicen «SIN ESCALA», o no
    hay vistas y el cajetín dice que no hay escala). Ahí los números del dibujo suelen ser rótulos de equipos, presiones
    o marcas, no cotas."""
    vistas = [v for v in hoja.vistas if not v.get("fuera")]
    if any(v.get("escala") or (not v.get("sin_escala") and re.search(r"\d", v.get("escala_texto") or "")) for v in vistas):
        return False
    escala = ((hoja.datos_rotulo or {}).get("escala") or {}).get("valor") or ""
    rotulo_sin_escala = bool(SIN_ESCALA_ROTULO.match(escala.strip()))
    if vistas:  # una vista sin escala escrita cuenta como sin escala si el cajetín dice que no hay («SCALE N/A»)
        return all(v.get("sin_escala") or (rotulo_sin_escala and not (v.get("escala_texto") or "").strip())
                   for v in vistas)
    return rotulo_sin_escala


def _con_lineas_de_cota(grupos, lineas, minimo=3):
    """Tres o más números solos con su línea de cota (que los atraviesa o corre justo debajo): la hoja está acotada
    aunque las vistas reconocidas digan todas «SIN ESCALA» (las vistas en 3D) porque no se reconocieron las otras. En
    un esquema los números son rótulos sin línea de cota."""
    n = 0
    for g in grupos:
        for t in g:
            if re.fullmatch(NUM, t.texto.strip()) and (lineas.atraviesa(t) or lineas.debajo(t)):
                n += 1
                if n >= minimo:
                    return True
    return False


def _con_cierre(c, u, textos, hoja_mm):
    """«4X 3.250 (= 9.750»: el «)» que cierra el total quedó fuera de los textos libres (dentro de la caja de otra
    zona, como la de las notas). Se busca en el renglón, justo a la derecha del último texto de la cota."""
    W, H = hoja_mm
    base = u["base"]
    fin = max(_marco(t, W, H, base)[1] for t in u["textos"])
    for t in textos:
        if t.texto.strip() != ")" or not _mismo_giro(t, base) or any(t is x for x in u["textos"]):
            continue
        u0, _, v, _ = _marco(t, W, H, base)
        if abs(v) <= 0.45 * u["grueso"] and -0.3 * u["grueso"] <= u0 - fin <= 0.9 * u["grueso"]:
            c["texto"] = c["texto"] + ")"
            c["caja"] = union([c["caja"], t.caja])
            c["otros"] = list(c["otros"]) + [")"]
            break
    return c


def _con_valor(t):
    """El texto trae un valor: una cifra o la variable de una tabla del plano («"A"», «L1 - 80.00»)."""
    return bool(re.search(r"\d", t.texto) or lectura_cotas.RE_EXPRESION.match(t.texto.strip()))


def _libres(hoja):
    """Textos del dibujo: fuera de tablas, notas, tolerancias, cajetín, títulos de vista, símbolos, globos y margen."""
    excluidas = [x["caja"] for x in hoja.tablas] + [n["caja"] for n in hoja.notas if n.get("caja")]
    if hoja.tolerancias.get("caja"):
        excluidas.append(hoja.tolerancias["caja"])
    excluidas += _cajetin(hoja)
    excluidas += [v.get("caja_etiqueta") for v in hoja.vistas]
    salida = []
    for t in hoja.textos:
        if hoja.marco and not contiene(hoja.marco, t.cx, t.cy):
            continue  # rótulos de zona del margen
        if any(contiene(expandir(c, 0.003), t.cx, t.cy) for c in excluidas if c):
            continue
        if any(g["numero"] == t.texto.strip() and contiene(expandir(g["caja"], g["caja"][2] - g["caja"][0]), t.cx, t.cy)
               for g in hoja.globos if g.get("caja")):
            continue  # el número de un globo leído también fuera de su recuadro (globos dobles «8 7»)
        if t.fuera:
            continue
        salida.append(t)
    return salida


def _cajetin(hoja):
    """Zonas del cajetín donde no hay cotas: el recuadro del rótulo. En una hoja vectorial ese recuadro está cerrado
    por líneas a la izquierda y arriba; si no lo está, abarca también parte del dibujo (se le sumó un dato leído lejos,
    como el número de otro plano citado en una nota) y se excluyen solo sus celdas y las cajas de los datos leídos."""
    if not hoja.rotulo:
        return []
    if not (hoja.texto_vectorial and hoja.lineas and hoja.ancho_mm and hoja.alto_mm):
        return [hoja.rotulo]
    try:
        import numpy as np
    except ImportError:
        return [hoja.rotulo]
    W, H = hoja.ancho_mm, hoja.alto_mm
    segs = np.array([l[:4] for l in hoja.lineas if len(l) >= 4 and not isinstance(l[0], str)], dtype=float)
    if not len(segs):
        return [hoja.rotulo]
    segs[:, [0, 2]] *= W
    segs[:, [1, 3]] *= H
    x0, y0, x1, y1 = hoja.rotulo
    if _cubierto(np, segs, x0 * W, y0 * H, y1 * H, False) >= 0.5 and _cubierto(np, segs, y0 * H, x0 * W, x1 * W, True) >= 0.5:
        return [hoja.rotulo]
    celdas = [b for b in list(hoja.bloques) + list(hoja.celdas) if contiene(hoja.rotulo, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2)]
    datos = [d["caja"] for d in (hoja.datos_rotulo or {}).values() if d and d.get("valor") and d.get("caja")]
    return celdas + datos


def _cubierto(np, segs, fijo, a, b, horizontal, tol=1.0):
    """Parte del borde recto de a a b (mm) en la coordenada fija «fijo», horizontal o vertical, que cubren los trazos
    del archivo a menos de tol mm."""
    i, j = (1, 0) if horizontal else (0, 1)  # coordenada fija y coordenada a lo largo del borde
    sel = (np.abs(segs[:, i + 2] - segs[:, i]) < 0.2) & (np.abs((segs[:, i] + segs[:, i + 2]) / 2 - fijo) < tol)
    s = segs[sel]
    inicio = np.clip(np.minimum(s[:, j], s[:, j + 2]), a, b)
    final = np.clip(np.maximum(s[:, j], s[:, j + 2]), a, b)
    total, fin = 0.0, a
    for p, q in sorted(zip(inicio.tolist(), final.tolist())):
        if q > fin:
            total, fin = total + q - max(p, fin), q
    return total / max(1e-9, b - a)


def _nota_en_pulgadas(hoja):
    """La nota de unidades del plano dice que está en pulgadas («ALL DIMENSIONS ARE IN INCHES»)."""
    from . import unidades  # unidades usa la escala gráfica de este módulo: se importa aquí
    return (unidades._por_nota(unidades._texto_notas(hoja)) or unidades._por_nota(unidades._texto_hoja(hoja))) == "in"


def _normalizar_ocr(textos, pulgadas=False):
    """Confusiones del OCR en los números de las cotas, que se corrigen antes de leerlas (la cota queda con dudas):
    - la tolerancia con espacios o con coma en lugar del punto («+ ,015», «+. 000», «+ .001» son +.015, +.000, +.001) y
      la raya baja suelta después del valor («.469 _»: un trazo de la tolerancia apilada que el OCR no leyó);
    - ceros leídos como la letra O en un decimal («1.OOO» es 1.000);
    - el número mixto sin el espacio («61/2» es 6 1/2: en pulgadas la fracción es propia y su denominador, potencia de
      2), solo si se parte de una sola manera («115/16» puede ser 1 15/16 u 11 5/16 y no se toca);
    - el total de una cota repetida con «=» leído como raya («7X 5.000 (-35.000)» es 7X 5.000 (= 35.000): 7 × 5 = 35);
    - en un plano en pulgadas (por su nota de unidades), el ángulo entre N elementos repartidos en una vuelta con el «°»
      leído como cero: «12X 300» es 12X 30° (12 × 30 = 360); en mm, «12X 300» puede ser una cota repetida de 300.
    ([textos], {ids de los textos corregidos})."""
    salida, corregidos = [], set()
    for t in textos:
        if t.origen != "ocr":
            salida.append(t)
            continue
        x = re.sub(r"^(\d+)x\s+", r"\1X ", t.texto.strip())  # la «x» de la cantidad en minúscula («4x 8.126»)
        s = re.sub(r"^([+\-±−])\s*[.,]\s*(\d+)$", r"\1.\2", x)
        s = re.sub(r"^([+\-±−])\s+(?=[\d.])", r"\1", s)
        s = re.sub(r"(?<=\d)\s*_+$", "", s)
        s = re.sub(r"(?<![\w.])[+\-±]?[\dO]*\.[\dO]+(?![\w.])", lambda m: m.group(0).replace("O", "0")
                   if re.search(r"\d", m.group(0)) else m.group(0), s)
        s = re.sub(r"(?<![\d./])(\d{2,})/(2|4|8|16|32|64)(?![\d/])", _fraccion_propia, s)
        m = re.fullmatch(r"(\d+)X\s+(" + NUM + r")\s*\(?\s*[-–]\s*(" + NUM + r")\s*\)?", s)
        if m and lectura_cotas.numero(m.group(2)) and abs((lectura_cotas.numero(m.group(3)) or 0)
                                                            - int(m.group(1)) * lectura_cotas.numero(m.group(2))) < 1e-3:
            s = f"{m.group(1)}X {m.group(2)} (= {m.group(3)})"
        m = re.fullmatch(r"(\d+)X\s+(\d{1,2})0", s) if pulgadas else None
        if m and int(m.group(1)) >= 3 and abs(int(m.group(1)) * int(m.group(2)) - 360) <= int(m.group(1)) / 2:
            s = f"{m.group(1)}X {m.group(2)}°"
        if s != t.texto.strip():
            t = replace(t, texto=s, norm=normalizar(s))
            if s != x:
                corregidos.add(id(t))
        salida.append(t)
    return salida, corregidos


def _fraccion_propia(m):
    """«61/2» → «6 1/2»: la fracción impropia de un número mixto sin su espacio. El numerador de una fracción en
    pulgadas reducida es impar y menor que el denominador; si hay dos maneras de partir, se deja como está."""
    cifras, den = m.group(1), int(m.group(2))
    if int(cifras) < den:
        return m.group(0)
    partes = [(cifras[:-k], cifras[-k:]) for k in (1, 2) if len(cifras) > k and cifras[-k] != "0"
              and int(cifras[-k:]) < den and int(cifras[-k:]) % 2 == 1]
    return f"{partes[0][0]} {partes[0][1]}/{den}" if len(partes) == 1 else m.group(0)


def _mixtos_ocr(textos, hoja_mm):
    """Junta el número mixto que el OCR partió en dos textos: el entero y, pegada a su derecha en el mismo renglón, la
    fracción propia («17» «1/2» → «17 1/2»). La fracción suele salir con una caja más alta que el entero (las cifras
    van apiladas o más chicas), por eso no se compara el alto como en _unir_palabras."""
    W, H = hoja_mm
    ocr = [t for t in textos if t.origen == "ocr" and not t.fuera]
    enteros = [t for t in ocr if re.fullmatch(r"(?:S?[⌀Ø]|S?R)?\d{1,3}", t.texto.strip())]
    fracciones = []
    for t in ocr:
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})\"?", t.texto.strip())
        if m and 0 < int(m.group(1)) < int(m.group(2)):
            fracciones.append(t)
    if not enteros or not fracciones:
        return textos
    unidos, usados = {}, set()
    for a in enteros:
        ga = _forma(a, W, H)[3]
        mejor = None
        for b in fracciones:
            if id(b) in usados or not _mismo_giro(a, b):
                continue
            gb = _forma(b, W, H)[3]
            if max(ga, gb) > 1.6 * min(ga, gb):
                continue
            u0, _, v, _ = _marco(b, W, H, a)
            hueco = u0 - _marco(a, W, H, a)[1]
            if abs(v) <= 0.35 * max(ga, gb) and -0.3 * ga <= hueco <= 0.8 * ga and (mejor is None or hueco < mejor[0]):
                mejor = (hueco, b)
        if mejor:
            b = mejor[1]
            usados.add(id(b))
            texto = f"{a.texto.strip()} {b.texto.strip()}"
            unidos[id(a)] = replace(a, texto=texto, caja=union([a.caja, b.caja]), norm=normalizar(texto),
                                    altura_mm=max(a.altura_mm or 0, b.altura_mm or 0))
    if not unidos:
        return textos
    return [unidos.get(id(t), t) for t in textos if id(t) not in usados]


def _unir_palabras(textos, hoja_mm, excluir=()):
    """Junta en un texto las palabras de un mismo renglón que el PDF escribe por separado: algunos CAD (Inventor)
    escriben cada palabra en su propio tramo («4» «X» «1/2-13» «UNC» «-» «2B», «5'-2» «1/4"», «63» «1/8», «PL.» «9/16»).
    Solo textos del archivo (el OCR ya entrega renglones), del mismo giro y la misma letra, separados por un espacio
    (menos de media letra): dos cotas vecinas quedan más lejos. El «⌀» de otra fuente y las tolerancias de letra menor
    se juntan después, al agrupar la cota."""
    W, H = hoja_mm
    por_giro = {}
    for t in textos:
        if t.origen != "pdf" or id(t) in excluir or not t.texto.strip():
            continue
        a = math.radians(t.rotacion or 0)
        cx, cy, largo, grueso = _forma(t, W, H)
        uc, v = cx * math.cos(a) - cy * math.sin(a), cx * math.sin(a) + cy * math.cos(a)
        por_giro.setdefault(round((t.rotacion or 0) % 360), []).append((v, uc - largo / 2, uc + largo / 2, grueso, t))
    derecha, izquierda = {}, {}  # vecino de cada texto en el renglón, a un espacio de distancia
    for datos in por_giro.values():
        datos.sort(key=lambda d: d[0])
        vs = [d[0] for d in datos]
        for v, u0, u1, g, t in datos:
            letra = t.altura_mm or g / 1.38
            for v_o, o0, o1, g_o, o in datos[bisect_left(vs, v - 0.25 * g):bisect_right(vs, v + 0.25 * g)]:
                hueco = o0 - u1  # las cajas de las letras de dos tramos seguidos pueden solaparse un poco
                if o is t or abs(g_o - g) > 0.1 * max(g, g_o) or not -0.3 * letra <= hueco <= 0.5 * letra:
                    continue
                if not _se_juntan(t.texto.strip(), o.texto.strip()):
                    continue
                if id(t) in derecha and derecha[id(t)][0] <= hueco:
                    continue
                if id(o) in izquierda and izquierda[id(o)][0] <= hueco:
                    continue
                if id(t) in derecha:  # el vecino anterior de t queda sin vecino a la izquierda
                    izquierda.pop(id(derecha[id(t)][1]), None)
                if id(o) in izquierda:
                    derecha.pop(id(izquierda[id(o)][1]), None)
                derecha[id(t)], izquierda[id(o)] = (hueco, o), (hueco, t)
    if not derecha:
        return textos
    unidos = {}
    for datos in por_giro.values():
        for v, u0, u1, g, t in datos:
            if id(t) in izquierda or id(t) not in derecha:
                continue  # cada renglón se arma desde su primera palabra
            cadena = [t]
            while id(cadena[-1]) in derecha and len(cadena) < 40:
                cadena.append(derecha[id(cadena[-1])][1])
            texto = _juntar([x.texto.strip() for x in cadena])
            nuevo = replace(t, texto=texto, caja=union([x.caja for x in cadena]), norm=normalizar(texto),
                            altura_mm=max(x.altura_mm for x in cadena))
            for x in cadena:
                unidos[id(x)] = nuevo
    salida, puestos = [], set()
    for t in textos:
        n = unidos.get(id(t), t)
        if id(n) not in puestos:
            puestos.add(id(n))
            salida.append(n)
    return salida


# número escrito solo, con su prefijo («⌀1», «R2») o la marca de pulgadas («1/4"»); entero o fracción
_SOLO_NUMERO = re.compile(r"(?:S?[⌀Ø]|S?R)?\s*(?P<num>\d+/\d+|\d*\.\d+|\d+)\"?")
# valor completo escrito solo: entero, fracción, número mixto, decimal o pies y pulgadas («3 1/8», «5'-2 1/4"»)
_VALOR_SOLO = re.compile(r"(?:S?[⌀Ø]|S?R)?\s*(?:" + lectura_cotas.PIES + "|" + NUM + r")\"?")
_PIES_ABIERTO = re.compile(r"\d+'\s*-?\s*(?P<pulg>\d*)")  # pies que siguen en el texto de al lado: «5'-2», «29'», «10'-»


def _se_juntan(izq, der):
    """Dos números vecinos en un renglón son una sola medida solo si forman un número mixto («63» «1/8») o pies y
    pulgadas («5'-2» «1/4"», «29'» «3/4"», «10'» «2» «1/4"»); si no, son dos textos («PL. 3/4» y la cota «12» que
    quedó al lado) o dos cotas («2» y «3 1/8»)."""
    a, b = _SOLO_NUMERO.fullmatch(izq), _SOLO_NUMERO.fullmatch(der)
    if a and b:
        return "/" in b.group("num") and a.group("num").isdigit()
    p = _PIES_ABIERTO.fullmatch(izq)
    if p and "'" not in der and not re.match(r"S?[⌀Ø]|S?R", der) and _VALOR_SOLO.fullmatch(der):
        # las pulgadas que siguen a los pies: la fracción después de «5'-2»; cualquier valor después de «29'» o «10'-»
        return bool(re.fullmatch(r"\d+/\d+\"?", der)) or not p.group("pulg")
    if _VALOR_SOLO.fullmatch(izq) and _VALOR_SOLO.fullmatch(der):
        return False  # dos valores completos: dos cotas
    return True


# una desviación de las que van apiladas entre paréntesis: con signo («+.01», «- .00») o la nula sin signo («0»)
_DESVIACION = re.compile(r"[+\-−]\s*(?:\d*\.\d+|\d+)|0(?:\.0+)?")
# piezas del renglón que precede al paréntesis: la clase de ajuste («H11»), el valor (con su ajuste en el mismo tramo:
# «8.68 H11») y el prefijo escrito aparte («⌀», de la fuente AIGDT)
_PIEZA_AJUSTE = re.compile(lectura_cotas.AJUSTE)
_PIEZA_VALOR = re.compile(r"(?:\d+\s*[X×]\s+)?(?:S?[⌀Ø]|S?R)?\s*" + NUM + r"(?:\s+" + lectura_cotas.AJUSTE + r")?")


def _ajuste_entre_parentesis(textos, hoja_mm):
    """Inventor 2025 (formato «Canal de Panamá») escribe las desviaciones de un ajuste apiladas entre dos paréntesis
    del alto de los dos renglones, cada pieza en su propio tramo: «⌀» «8.68» «H11» «(» «+» «.01» «- .00» «)». Se juntan
    en un texto «⌀8.68 H11 (+.01/-.00)», que cotas.py lee como valor, ajuste y desviaciones; separadas, las desviaciones
    quedaban como otra cota («+ .01) - .00») y el diámetro sin su tolerancia. Se pide: un «(» y un «)» del mismo alto, de
    casi dos renglones, enfrentados en la misma altura; entre ellos, un renglón arriba y otro abajo, cada uno una
    desviación; y a la izquierda del «(», en el renglón del medio, el valor (con su ajuste y su prefijo, si los hay).
    Solo textos horizontales del archivo."""
    W, H = hoja_mm
    hor = [t for t in textos if t.origen == "pdf" and horizontal(t) and t.texto.strip()]
    abre = [t for t in hor if t.texto.strip() == "("]
    if not abre:
        return textos
    nuevos, quitar = {}, set()
    for p in abre:
        if id(p) in quitar:
            continue
        x0, y0, x1, y1 = p.caja[0] * W, p.caja[1] * H, p.caja[2] * W, p.caja[3] * H
        alto, medio = y1 - y0, (y0 + y1) / 2
        letra = alto / 2  # el paréntesis abarca los dos renglones de las desviaciones
        cierres = [c for c in hor if c.texto.strip() == ")" and id(c) not in quitar
                   and abs((c.caja[3] - c.caja[1]) * H - alto) <= 0.2 * alto
                   and abs((c.caja[1] + c.caja[3]) / 2 * H - medio) <= 0.2 * alto
                   and 0 < c.caja[0] * W - x1 <= 6 * letra]
        if not cierres:
            continue
        c = min(cierres, key=lambda o: o.caja[0])
        x_cierre = c.caja[0] * W
        dentro = [t for t in hor if t is not p and t is not c and x1 - 0.3 * letra <= t.cx * W <= x_cierre + 0.3 * letra
                  and y0 <= t.cy * H <= y1 and (t.caja[3] - t.caja[1]) * H <= 0.7 * alto]
        arriba = sorted((t for t in dentro if t.cy * H < medio), key=lambda t: t.caja[0])
        abajo = sorted((t for t in dentro if t.cy * H >= medio), key=lambda t: t.caja[0])
        superior = re.sub(r"\s+", "", "".join(t.texto for t in arriba)).replace("−", "-")
        inferior = re.sub(r"\s+", "", "".join(t.texto for t in abajo)).replace("−", "-")
        if not (arriba and abajo and _DESVIACION.fullmatch(superior) and _DESVIACION.fullmatch(inferior)):
            continue
        # hacia la izquierda del «(»: ajuste, valor y prefijo, cada uno a menos de un espacio ancho del siguiente
        piezas, borde, buscado = [], x0, ("ajuste", "valor")
        while buscado:
            vecinos = [t for t in hor if t is not p and id(t) not in quitar and all(t is not x for x in piezas + dentro)
                       and abs(t.cy * H - medio) <= 0.5 * letra and -0.3 * letra <= borde - t.caja[2] * W <= 1.2 * letra]
            t = max(vecinos, key=lambda o: o.caja[2], default=None)
            if t is None:
                break
            x = t.texto.strip()
            if "ajuste" in buscado and _PIEZA_AJUSTE.fullmatch(x):
                buscado = ("valor",)
            elif "valor" in buscado and _PIEZA_VALOR.fullmatch(x):
                buscado = ("prefijo",) if not re.match(r"(?:\d+\s*[X×]\s+)?(?:S?[⌀Ø]|S?R)", x) else ()
            elif "prefijo" in buscado and x in ("⌀", "Ø", "S⌀", "R", "SR"):
                buscado = ()
            else:
                break
            piezas.insert(0, t)
            borde = t.caja[0] * W
        if not any(_PIEZA_VALOR.fullmatch(t.texto.strip()) for t in piezas):
            continue
        texto = _juntar([t.texto.strip() for t in piezas]) + f" ({superior}/{inferior})"
        todas = piezas + [p] + dentro + [c]
        valor = next(t for t in piezas if _PIEZA_VALOR.fullmatch(t.texto.strip()))
        nuevos[id(valor)] = replace(valor, texto=texto, norm=normalizar(texto), caja=union([t.caja for t in todas]))
        quitar.update(id(t) for t in todas if t is not valor)
    if not nuevos:
        return textos
    return [nuevos.get(id(t), t) for t in textos if id(t) not in quitar]


def _juntar(piezas):
    """Texto de las palabras de un renglón con un espacio entre ellas, salvo junto a los signos que van pegados: el
    prefijo y su valor («⌀» «90.000», «R» «1/2»), los paréntesis y corchetes («(=» «9.750» «)»)."""
    texto = piezas[0]
    for p in piezas[1:]:
        pegado = re.search(r"(?:^|\s)(?:S?[⌀Ø]|S?R|[⌴⌵]⌀?|↧|□)$|[(\[]$", texto) or re.match(r"[)\],;]", p)
        texto += ("" if pegado else " ") + p
    return texto


def _en_simbolos(hoja, textos, hoja_mm=(1000.0, 1000.0)):
    """Textos dentro de un símbolo (globo, marco de tolerancia, dato, soldadura): números y signos, no renglones con
    palabras («BASIC THREAD OD», «R50.0 TYP» quedan aunque el detector haya marcado ahí un marco). Solo forman cota
    si se juntan con un valor de afuera (la tolerancia «- .000» de una cota tapada por la caja del marco de abajo).
    Está dentro el texto que cae casi entero en la caja: la cota que Inventor escribe justo encima de su marco de
    tolerancia («4X 7.064» sobre «⌖ .015Ⓜ B C») queda afuera. Un número solo, centrado en un recuadro ajustado, es una
    cota básica (ASME Y14.5 §7.2.2.2) aunque el detector lo haya tomado por un marco de tolerancia."""
    W, H = hoja_mm
    cajas = [s for s in hoja.simbolos if s["tipo"] != "proyeccion"]
    salida = set()
    for t in textos:
        if re.search(r"[A-Za-z]{3}", t.texto):
            continue
        h = _alto_mm(t, W, H)
        for s in cajas:
            if not _cabe_en(s["tipo"], t.texto.strip()):
                continue  # un globo lleva un número de ítem y un dato una letra: «⌀14» o «5» no son eso
            caja = expandir(s["caja"], 0.25 * h / W, 0.25 * h / H)  # un cuarto de letra: la caja del detector es aproximada
            if _fraccion_dentro(t.caja, caja) < 0.6:
                continue
            if s["tipo"] == "marco_gdt" and _cota_basica(t, s["caja"], textos, W, H):
                continue
            salida.add(id(t))
            break
    return salida


def _cabe_en(tipo, texto):
    """El texto puede ser el contenido de un símbolo de ese tipo."""
    if tipo == "globo":
        return bool(re.fullmatch(r"\d{1,3}[A-Z]?", texto))
    if tipo == "simbolo_dato":
        return bool(re.fullmatch(r"-?[A-Z]{1,2}-?", texto))
    return True


def _fraccion_dentro(caja, otra):
    """Parte del área de caja que queda dentro de otra."""
    ancho = min(caja[2], otra[2]) - max(caja[0], otra[0])
    alto = min(caja[3], otra[3]) - max(caja[1], otra[1])
    area = max(1e-12, (caja[2] - caja[0]) * (caja[3] - caja[1]))
    return max(0.0, ancho) * max(0.0, alto) / area


def _cota_basica(t, caja, textos, W, H):
    """El recuadro solo tiene una cota («47.875», «4X 90°») centrada y ajustada: es una cota básica. Un marco de
    tolerancia tiene además el compartimiento del símbolo (dibujado aparte), y su valor queda corrido a un lado."""
    dentro = [o for o in textos if contiene(caja, o.cx, o.cy)]
    if not any(o is t for o in dentro) or not all(_mismo_giro(o, t) for o in dentro):
        return False
    if not all(re.fullmatch(r"(?:\d+\s*X\s+)?(?:R|SR|S?[⌀Ø])?\s*" + NUM + r"\s*°?|\d+\s*X|S?[⌀Ø]|S?R", o.texto.strip())
               for o in dentro):
        return False
    giro = round((t.rotacion or 0) / 90) % 4
    if abs((t.rotacion or 0) - 90 * round((t.rotacion or 0) / 90)) > 3:
        return False  # inclinado: no se sabe
    grupo = union([o.caja for o in dentro])
    a, b, escala = (0, 2, W) if giro in (0, 2) else (1, 3, H)  # eje del renglón
    h = _alto_mm(t, W, H)
    holgura = ((caja[b] - caja[a]) - (grupo[b] - grupo[a])) * escala
    corrido = abs((caja[a] + caja[b]) - (grupo[a] + grupo[b])) / 2 * escala
    return holgura <= 2.0 * h and corrido <= 0.5 * h


def _alto_mm(t, W, H):
    """Grueso del renglón en mm (alto de la caja si es horizontal, ancho si es vertical)."""
    return _forma(t, W, H)[3]


def _es_candidato(t):
    """Texto con forma de cota completa, de parte de una cota o de cota seguida de sus notas."""
    x = _junto(t.texto.strip())
    sin_nota = re.sub(r"\s+(TYP|T[IÍ]P|M[IÍ]N|M[AÁ]X|\(?REF\)?)\.?$", "", x.upper())  # «R1/2 TYP.», «1 MIN.», «2 MÍN.»
    if (COTA.match(sin_nota.replace(" X ", "X ")) or PARTE_COTA.match(x) or lectura_cotas.CHAFLAN.match(x)
            or lectura_cotas.RADIO_SIN_VALOR.match(x)
            or (lectura_cotas.RE_ROSCA.search(x) and re.match(r"^(\d+X\s+)?[⌀Ø]?\s*(M\d|\d|\.\d)", x))):  # «4X 5/8-11 UNC - 2B»
        return True
    c = lectura_cotas.de_texto(t, notas=True)
    if c and _forma_de_cota(c):
        return True
    return _calificada(t) is not None


def _calificada(t):
    """Cota precedida por una palabra que la califica: un radio o diámetro («ROUND R3.0 TYP», «BORE ⌀50») o una medida
    con unidad aproximada («APPROX. 490MM SHOT PEENING»), seguida a lo más de una nota corta. None si no lo es: «WITH
    50MM ROD» es el renglón de en medio de una nota y «Placa 12.7 mm», un rótulo."""
    m = CALIFICADOR.match(t.texto.strip())
    if not m or CONTINUA.fullmatch(m.group("palabra")):
        return None
    c = lectura_cotas.de_texto(type(t)(texto=m.group("resto"), caja=t.caja, altura_mm=t.altura_mm, origen=t.origen), notas=True)
    if not c:
        return None
    palabras = " ".join(x for x in c["otros"] if re.search(r"[A-Za-z]{2}", x) and not re.fullmatch(r"MM|IN", x, re.I))
    if len(palabras.split()) > 3:
        return None
    if not (c["prefijo"] or (c.get("unidad") and APROXIMADO.fullmatch(m.group("palabra")))):
        return None
    c["texto"] = t.texto.strip()
    c["otros"].insert(0, m.group("palabra"))
    return c


def _forma_de_cota(c):
    """Un valor seguido de palabras es cota si el valor tiene forma de medida: decimales, prefijo, grados, unidad,
    tolerancia, límites, cantidad o chaflán. «2 PLACES» o «243 AND TORQUE» son renglones de una nota."""
    if any(OTRA_MAGNITUD.match(x) for x in c["otros"]):
        return False  # «20.7 MPa», «2.5 KG»: el valor de otra magnitud, no una medida
    palabras = [x for x in c["otros"] if re.search(r"[A-Za-z]{2}", x) and not re.fullmatch(r"MM|IN", x, re.I)]
    if not palabras:
        return True
    if len(" ".join(palabras).split()) > 8:
        return False
    if any(re.match(r"(?:TO|A|HASTA)\s+[\d.]", x, re.I) for x in c["otros"]):
        return False  # «0.20 TO 0.30», «2 A 4»: un intervalo de una tabla o una nota, no una cota
    return bool(c["tipo"] == "chaflan" or c["prefijo"] or c["cantidad"] or c["tol_sup"] or c["limites"] or c.get("unidad")
                or "°" in c["valor"] or re.search(r"\d\.\d", c["valor"]) or any(x.startswith("[") for x in c["otros"]))


def _es_cota(c):
    """Últimos descartes sobre la cota ya leída: valor cero, notas de varias oraciones y designaciones de tornillos."""
    if c.get("nivel"):
        return True  # marca de nivel («EL ±0.00» es el nivel de referencia)
    if c.get("numero") == 0 and not (c["tol_sup"] or c.get("limites")):
        return False  # «0» de una escala gráfica o de una fila de revisiones: una cota no mide cero
    texto = c["texto"]
    if len(texto.split()) >= 10 and re.search(r"\b[A-Z]{4,}\.\s+[A-Z(]", texto, re.I):
        return False  # «M36 x 4.0 TAPPED HOLES. (4) HOLES @ (4) LOCATIONS. SEE NOTE 8 FOR …»: es una nota
    if (c["tipo"] == "cota_angular" and not (c["cantidad"] or c["tol_sup"] or c["prefijo"])
            and len(re.findall(r"[A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ'’]+", texto.upper())) >= 5):
        return False  # un ángulo solo con una explicación larga es una nota con flecha («45° C'SINK SHARP THREAD …»)
    if (c["tipo"] not in ("chaflan", "nota_agujero") and not c.get("rosca") and not PROFUNDIDAD.search(texto)
            and TAMANO_PIEZA.match(texto)):
        return False  # «⌀130 x 35», «25 X 25 X 3»: el tamaño de una pieza o un perfil en una nota, no una cota
    rosca = c.get("rosca") or (lectura_cotas.RE_ROSCA.search(texto) and re.match(r"^(\d+\s*X\s+)?M\d", texto, re.I))
    if rosca:
        if lectura_cotas.TORNILLERIA.search(texto):
            return False
        # diámetro x paso x largo sin profundidad: es un tornillo («8X M30 x 4.0 x 160mm»), no un agujero roscado
        if re.search(r"\bM\d+(?:\.\d+)?\s*[X×]\s*\d+(?:\.\d+)?\s*[X×]\s*\d", texto, re.I) and not PROFUNDIDAD.search(texto):
            return False
        if len(_ajenas_al_agujero(texto)) >= 2:
            return False  # la rosca de algo que se describe («M36 x 4.0 REXROTH POSITION INDICATOR CONNECTION»)
    return True


# medida de una pieza: diámetro por largo («⌀130 x 35») o perfil de tres medidas («25 X 25 X 3»). El «X 90°» de un
# avellanado y el «2 X 45°» de un chaflán sí son cotas, y «2X 100» es una cota repetida
TAMANO_PIEZA = re.compile(r"^(?:\d+[X×]\s+)?(?:[⌀Ø]\s*" + NUM + r"\s*(?:MM|IN|\")?\s*[X×]\s*" + NUM + r"(?![\d./]|\s*°)|"
                          + NUM + r"\s+[X×]\s+" + NUM + r"\s+[X×]\s+" + NUM + ")", re.I)


# palabras de la llamada de un agujero o de una rosca (ASME Y14.5, ISO 129 y las notas de agujero de los CAD)
PALABRAS_AGUJERO = set("""
THRU THROUGH DEEP DP DEPTH DRILL DRL TAP TAPPED CBORE C'BORE COUNTERBORE CSK C'SINK CSINK COUNTERSINK SPOTFACE SF
S'FACE HOLE HOLES PLACES PLCS PL EQUALLY EQUAL EQ SPACED SP ON BC BCD PCD PITCH CLASS METRIC THREAD THREADS THD THDS
FULL MIN MAX MINOR MAJOR TYP TYPICAL REF NOM NOMINAL AS SHOWN BOTH SIDE SIDES END ENDS FAR NEAR INDEX TO BORE AND OF
FOR LH RH LEFT RIGHT HAND INTERNAL INT EXTERNAL EXT MM IN SEE NOTE NOTES DETAIL VIEW ALL AROUND EACH EA THIS ONLY
APPROX BASIC DIA DIAM DIAMETER CHAMFER CHAM ENTRANCE CORE FIRST COMPLETE OD ID PER UNC UNF UNEF UNS NPT NPTF BSP BSPT
PASANTE PASANTES PROF PROFUNDIDAD ROSCA ROSCAS ROSCADO ROSCADOS AGUJERO AGUJEROS TALADRO TALADROS TALADRADO
PERFORACION PERFORACIÓN PERFORACIONES HUECO HUECOS AVELLANADO CAJEADO
ABOCARDADO LUGARES IGUALMENTE ESPACIADOS EQUIDISTANTES SOBRE EN TIP TÍP TÍPICO TIPICO AMBOS LADO LADOS EXTREMO
EXTREMOS COMO SE MUESTRA INDICA DIÁMETRO DIAMETRO CADA CERCANO LEJANO MÍN MÁX MÉTRICA METRICA CLASE HILOS POR PULGADA
VER NOTA NOTAS DETALLE DE DEL Y LA EL LOS LAS A AL
""".split())


def _ajenas_al_agujero(texto):
    """Palabras de una llamada de rosca que no son de agujeros ni de roscas: si hay varias, el texto describe otra
    cosa (una conexión, un acabado) y es una nota con flecha, no una cota."""
    palabras = re.findall(r"[A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ'’]+", texto.upper().replace("’", "'"))
    return [p for p in palabras if p not in PALABRAS_AGUJERO and not re.fullmatch(r"M\d*|X", p)]


# partes de una cota escritas como textos separados en un PDF: tolerancias («+.000», «- .015»), signos, cantidad («4X»),
# prefijos («⌀», «R») y notas («TYP.», «MIN.»)
PARTE_COTA = re.compile(r"^(?:[+\-±−]\s*" + NUM + r"\"?|\d+\s?[X×]|⌀|Ø|R|SR|S⌀|↧|⌴|⌵|⌴⌀|⌵⌀|□|⌒|[+\-±]|(?:TYP|T[IÍ]P|M[IÍ]N|M[AÁ]X)\.?|"
                        r"\(?REF\.?\)?|\d+X\s+" + NUM + r"\s*°?\s*\(\s*=|\(\s*=|\(\s*=\s*" + NUM + r"\s*°?\s*\)|\)|"
                        r"\d*\.\d+\s*°?\s*\)|(?:SEE|VER)\s+NOT[EA]S?\s+\d+)$", re.I)
# «(=90°)»: el total de una cota repetida; «.000)»: el final de «(= 20.000)» partido en dos textos


def _junto(s):
    """«⌴ ⌀1 1/2» → «⌴⌀1 1/2»: el símbolo de caja o avellanado va pegado al de diámetro."""
    return re.sub(r"([⌴⌵])\s+(?=[⌀Ø])", r"\1", s)


NOTA_ABAJO = re.compile(r"^(SEE|VER)\s+NOT[EA]S?\s+\d+$", re.I)  # «SEE NOTE 8» bajo una rosca


def _componer(grupo, hoja_mm):
    """Cota de un grupo de textos vecinos. Si un texto ya es una cota completa («2.063 ±.010», «⌀.656 ±.062»), se lee
    ese texto y se le suman la cantidad («4X»), el prefijo («⌀») y las notas («TYP.») de los demás."""
    leidos = [replace(t, texto=lectura_cotas.rosca_ocr(t.texto)) if t.origen == "ocr" else t for t in grupo]
    if any(a.texto != b.texto for a, b in zip(leidos, grupo)):  # la clase de rosca que el OCR leyó «28» es 2B
        c = _componer(leidos, hoja_mm)
        if c:
            c["corregida"] = True
        return c
    if len(grupo) == 1:
        t = grupo[0]
        if lectura_cotas.RE_ROSCA.search(t.texto) and not lectura_cotas.de_texto(t):
            return lectura_cotas.armar("nota_agujero", [t], t.caja, "", hoja_mm)
        return lectura_cotas.de_texto(t, notas=True) or _calificada(t)  # «ROUND R3.0 TYP»: con la palabra
    # la cantidad escrita aparte («2 X», con la «X» separada) no es una cota completa aunque lleve un número
    completos = [t for t in grupo if lectura_cotas.de_texto(t, notas=True) and not re.fullmatch(r"\d+\s*[X×]", t.texto.strip())]
    resto = [t for t in grupo if t not in completos]
    if len(completos) == 1 and all(not re.search(r"\d", t.texto) or re.fullmatch(r"\d+\s*[X×]", t.texto.strip())
                                   or NOTA_ABAJO.match(t.texto.strip()) for t in resto):
        c = lectura_cotas.de_texto(completos[0], notas=True)
        for t in resto:
            x = t.texto.strip()
            if re.fullmatch(r"\d+\s*[X×]", x):
                c["cantidad"] = c["cantidad"] or re.match(r"\d+", x).group(0)
            elif x in lectura_cotas.PREFIJOS or x in ("⌴⌀", "⌵⌀"):
                c["prefijo"] = c["prefijo"] or x
            elif x == "⌒":  # longitud de arco
                c["prefijo"] = "⌒" + c["prefijo"]
            else:
                c["otros"].append(x)
        piezas = []
        giro = round((completos[0].rotacion or 0) / 90) % 4
        orden = {1: lambda t: -t.caja[3], 3: lambda t: t.caja[1]}.get(giro, lambda t: t.caja[0])  # orden de lectura
        W, H = hoja_mm
        g = _forma(completos[0], W, H)[3]

        def renglon(t):  # «SEE NOTE 5» en el renglón de abajo va después aunque empiece antes
            v = _marco(t, W, H, completos[0])[2]
            return 0 if abs(v) < 0.75 * g else (1 if v > 0 else -1)

        for t in sorted(grupo, key=lambda t: (t.texto.strip() != "⌒", renglon(t), orden(t))):  # el «⌒» de arriba va primero
            x = _junto(t.texto.strip())
            if piezas and piezas[-1] in lectura_cotas.PREFIJOS + ("⌴⌀", "⌵⌀"):
                piezas[-1] += x
            else:
                piezas.append(x)
        c["texto"] = " ".join(piezas)
        c["caja"] = union([t.caja for t in grupo])
        c["referencia"] = c["referencia"] or bool(re.search(r"\bREF\b", c["texto"].upper()))
    else:
        c = lectura_cotas.armar("cota", grupo, union([t.caja for t in grupo]), "", hoja_mm)
    prefijo = c["prefijo"]
    if c["tipo"] == "cota":
        c["tipo"] = ("cota_diametro" if "⌀" in prefijo or "Ø" in prefijo else "cota_radio" if prefijo in ("R", "SR")
                     else "cota_angular" if "°" in c["valor"] else "cota")
    return c


def _con_renglones(c, extra, antes=False, hoja_mm=(1000.0, 1000.0)):
    """Suma a la cota los renglones que la siguen (notas de la cota escritas debajo del valor) o el que la precede
    («ROUND» sobre «R3.0 TYP», «SEE NOTE 1» sobre «⌀85.00 BASIC CORE DRILL»), cada uno en su orden de lectura."""
    W, H = hoja_mm
    lineas = [" ".join(t.texto.strip() for t in sorted(u["todos"], key=lambda t: _marco(t, W, H, u["base"])[0]))
              for u in extra]
    c["texto"] = " ".join(lineas + [c["texto"]] if antes else [c["texto"]] + lineas)
    c["otros"] = lineas + list(c["otros"]) if antes else list(c["otros"]) + lineas
    c["caja"] = union([c["caja"]] + [t.caja for u in extra for t in u["textos"]])
    c["referencia"] = c["referencia"] or bool(re.search(r"\bREF\b", c["texto"].upper()))
    return c


# ------------------------------------------------------------------ geometría de los textos en cualquier giro
def _forma(t, W, H):
    """(centro x, centro y, largo, grueso) en mm de un renglón de texto. Sirve para cualquier giro («R25.0 TYP» a 40°):
    inclinado, la caja abarca el renglón girado y el grueso sale de la altura de la letra."""
    a = math.radians(t.rotacion or 0)
    c, s = abs(math.cos(a)), abs(math.sin(a))
    x0, y0, x1, y1 = t.caja[0] * W, t.caja[1] * H, t.caja[2] * W, t.caja[3] * H
    ancho, alto = x1 - x0, y1 - y0
    if s < 0.02 or c < 0.02:  # horizontal o vertical: la caja es el renglón
        largo, grueso = (ancho, alto) if c >= s else (alto, ancho)
    else:
        grueso = (t.altura_mm or 2.5) * 1.38
        largo = max(grueso, (ancho - grueso * s) / c if c >= s else (alto - grueso * c) / s)
    return (x0 + x1) / 2, (y0 + y1) / 2, largo, max(grueso, 0.3)


def _marco(t, W, H, ref=None):
    """(u0, u1, v, grueso) en mm de t en el sistema del texto ref (por omisión, el propio): u a lo largo del renglón,
    v hacia el renglón siguiente, con origen en el centro de ref. Así dos textos de giros casi iguales (7.9° y 7.5°)
    se comparan en un mismo sistema."""
    ref = ref or t
    a = math.radians(ref.rotacion or 0)
    ux, uy, vx, vy = math.cos(a), -math.sin(a), math.sin(a), math.cos(a)
    ox, oy, _, _ = _forma(ref, W, H)
    cx, cy, largo, grueso = _forma(t, W, H)
    uc, v = (cx - ox) * ux + (cy - oy) * uy, (cx - ox) * vx + (cy - oy) * vy
    return uc - largo / 2, uc + largo / 2, v, grueso


def _mismo_giro(a, b):
    return abs(((a.rotacion or 0) - (b.rotacion or 0) + 180) % 360 - 180) <= 3


class _Renglones:
    """Renglones del dibujo (grupos de cota y textos de palabras) para seguir una cota a sus renglones siguientes y
    reconocer el renglón de un párrafo, en el giro de cada texto."""

    def __init__(self, hoja_mm, lineas=None):
        self.W, self.H = hoja_mm
        self.unidades = []
        self.lineas = lineas

    def agregar(self, textos, valor):
        base = next((t for t in textos if re.search(r"\d", t.texto)), textos[0])
        if not any(_mismo_giro(t, base) for t in textos):
            return
        _, _, _, grueso = _forma(base, self.W, self.H)
        self.unidades.append({"textos": [t for t in textos if _mismo_giro(t, base)], "todos": textos, "base": base,
                              "valor": valor, "grueso": grueso, "cx": base.cx, "cy": base.cy})

    def _extremos(self, u, ref):
        """(u0, u1, v arriba, v abajo) de la unidad u en el sistema del texto ref."""
        marcos = [_marco(t, self.W, self.H, ref) for t in u["textos"]]
        return min(m[0] for m in marcos), max(m[1] for m in marcos), min(m[2] for m in marcos), max(m[2] for m in marcos)

    def _vecino(self, u, sentido, excluir=(), hasta=1.8):
        """Renglón inmediato debajo (sentido 1) o encima (sentido -1) de u: mismo giro y alto, alineado o solapado, a
        un interlineado de distancia (hasta «hasta» veces el grueso del renglón)."""
        return self._vecino_a(u, sentido, excluir, hasta)[0]

    def _vecino_a(self, u, sentido, excluir=(), hasta=1.8):
        """(renglón vecino, distancia entre centros en gruesos de renglón) o (None, None)."""
        g = u["grueso"]
        ref = u["base"]
        u0, u1, v_ar, v_ab = self._extremos(u, ref)
        mejor, dmin = None, None
        for o in self.unidades:
            if o is u or id(o) in excluir:
                continue
            if abs(o["cx"] - u["cx"]) * self.W > 60 * g or abs(o["cy"] - u["cy"]) * self.H > 60 * g:
                continue  # lejos: no hace falta medir
            if not _mismo_giro(o["base"], ref) or abs(o["grueso"] - g) > 0.25 * max(g, o["grueso"]):
                continue
            o0, o1, o_ar, o_ab = self._extremos(o, ref)
            d = (o_ar - v_ab) if sentido > 0 else (v_ar - o_ab)
            if not 0.85 * g <= d <= hasta * g:
                continue
            solape = min(u1, o1) - max(u0, o0)
            corto = min(u1 - u0, o1 - o0)
            if solape < 0.4 * corto and abs(u0 - o0) > g:
                continue
            if dmin is None or d < dmin:
                mejor, dmin = o, d
        return mejor, (dmin / g if mejor else None)

    def seguir(self, u, tomados):
        """Renglones de palabras que siguen a la cota u (hasta seis: una cota explicada en renglones cortos, «370.0 MIN.
        / STROKE LIMIT / WITH 50MM ROD / …»); quedan tomados para otras cotas. Un renglón con valor solo sigue si el
        anterior termina en una palabra que pide continuación («… EQUALLY SPACED ON»)."""
        extra, actual = [], u
        for _ in range(6):
            # la profundidad, la caja o el avellanado siguen a la llamada de un agujero en el renglón de abajo, a veces
            # con más interlineado («4X ⌴⌀1 9/16» / «↧1/4»); y la nota escrita al otro lado de la línea de cota («6450 REF»
            # sobre la línea, «CONDUIT VALVE HEIGHT» debajo) queda a casi dos renglones y medio
            o, d = self._vecino_a(actual, 1, hasta=2.5)
            if o is None or (d > 1.8 and not ((d <= 2.3 and self._de_agujero(o)) or self._linea_entre(actual, o))):
                break  # con el interlineado mayor solo sigue un renglón de agujero o el del otro lado de la línea
            if id(o) in tomados or not _renglon_de_cota(o):
                break
            if o["valor"] and not (self._de_agujero(o) or CONTINUA.search(" ".join(t.texto for t in actual["todos"]).strip())):
                break
            extra.append(o)
            tomados.add(id(o))
            actual = o
        return extra

    def _linea_entre(self, u, o):
        """Una línea de cota corre entre el renglón u y el renglón o de abajo, a lo largo de los dos: el valor va sobre la
        línea y su nota debajo («6000 TYP» / «CONDUIT OPENING»)."""
        if self.lineas is None:
            return False
        ref = u["base"]
        u0, u1, _, v_ab = self._extremos(u, ref)
        o0, o1, o_ar, _ = self._extremos(o, ref)
        g = u["grueso"]
        a, b = max(u0, o0), min(u1, o1)
        return b > a and self.lineas.paralela(ref, v_ab + 0.3 * g, o_ar - 0.3 * g, a, b)

    def _de_agujero(self, o):
        """El renglón empieza con la profundidad, la caja o el avellanado de un agujero («↧1/4», «⌴ ⌀.88»)."""
        primero = min(o["textos"], key=lambda t: _marco(t, self.W, self.H, o["base"])[0])
        return bool(re.match(r"[↧⌴⌵]", primero.texto.strip()))

    def previo(self, u, tomados):
        """Renglón justo encima de la cota, alineado a su izquierda o centrado con ella, que la califica: una sola
        palabra («ROUND» sobre «R3.0 TYP»), «SEE NOTE n» o el nombre de la medida con su variable («LENGTH L1» sobre
        «5780mm MAX»); None si no hay."""
        o = self._vecino(u, -1)
        if o is None or o["valor"] or id(o) in tomados:
            return None
        texto = " ".join(t.texto.strip() for t in o["todos"])
        # el nombre de una magnitud y su variable; «DETAIL A», «REV B» o «SIDE A» no nombran la medida de abajo
        nombre = re.fullmatch(r"(?:[A-ZÁÉÍÓÚÑ]{3,12}\s+){1,2}[A-Z]\d{0,2}", texto) and MAGNITUD.search(texto)
        if not (NOTA_ABAJO.match(texto) or nombre or re.fullmatch(r"[A-ZÁÉÍÓÚÑ]{3,12}", texto)):
            return None
        if not (NOTA_ABAJO.match(texto) or nombre
                or re.match(r"(?:\d+\s*X\s+)?(?:R|⌀|Ø|SR|S⌀)\s*[\d.]", u["base"].texto.strip())):
            return None  # una palabra sola califica solo a un radio o un diámetro («ROUND», «FILLET», «BORE»)
        u0, u1, _, _ = self._extremos(u, u["base"])
        o0, o1, _, _ = self._extremos(o, u["base"])
        if min(abs(u0 - o0), abs((u0 + u1) - (o0 + o1)) / 2) > u["grueso"]:
            return None
        tomados.add(id(o))
        return o

    def en_parrafo(self, u, tomados):
        """La cota es un renglón de un párrafo si encima tiene, alineado, un renglón de frase que no es de otra cota;
        también el segundo renglón de una nota con flecha que nombra una pieza («CLAMPED ANODE» / «⌀130 x 35»,
        «HEX. NUT» / «M6 SUS316L»): ahí bastan dos palabras si el valor no tiene su línea de cota (un rótulo corto
        encima de una cota, como «ASSY (REF)» bajo un globo, no la vuelve nota)."""
        o = self._vecino(u, -1)
        if o is None or o["valor"] or id(o) in tomados:
            return False
        texto = " ".join(t.texto for t in o["textos"])
        if ILEGIBLE in texto:
            return False  # renglón ilegible: no se sabe si es una frase
        if len(texto.split()) >= 3 or len(texto) >= 18:
            return True
        palabras = re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]{2,}", texto)
        if len(palabras) < 2 or max(map(len, palabras)) < 3:
            return False
        base = u["base"]
        return not (self.lineas and (self.lineas.atraviesa(base) or self.lineas.debajo(base)))


def _renglon_de_cota(u):
    """Un renglón que puede ser nota de una cota: corto y sin forma de párrafo ni de otra cota. El marco de tolerancia
    que va debajo de una cota («⌖ .020Ⓟ1.000 D C A») no es parte de su texto."""
    texto = " ".join(t.texto.strip() for t in u["textos"])
    return (len(texto) <= 48 and len(texto.split()) <= 8 and ILEGIBLE not in texto
            and not re.match(r"^[+\-±]?\s*\d+(?:\.\d+)?\s*$", texto) and not SIMBOLO_GDT.search(texto))


# características de tolerancia geométrica (ASME Y14.5 / ISO 1101) y modificadores; «⌒» no, porque también es el
# símbolo de longitud de arco
SIMBOLO_GDT = re.compile("[⏤⏥○⌭⌓⊥∠∥⫽◎⌖⌯↗⌰ⓂⓁⓅⓈⓉⓊⒻ]")


# ------------------------------------------------------------------ textos que no son cotas
def _rotulos_de_zona(textos):
    """Letras y números de las zonas del marco (una fila o columna de 3 o más rótulos de un carácter junto al borde):
    no son cotas aunque el marco detectado los deje dentro. Junto al borde izquierdo o derecho se mira la columna y
    junto al de arriba o abajo, la fila; y los rótulos se reparten a lo largo de la hoja (uno por zona). Una fila de
    cotas de una cifra que empieza junto al borde («3» «3» «7» «2» de una vista larga) no es eso: está a lo ancho del
    dibujo, no en el margen, y sus valores van más juntos."""
    cortos = [t for t in textos if re.fullmatch(r"[A-K]|\d{1,2}", t.texto.strip())]
    salida = set()
    for t in cortos:
        ejes = ([("cx", "cy")] if not 0.08 < t.cx < 0.92 else []) + ([("cy", "cx")] if not 0.08 < t.cy < 0.92 else [])
        for eje, largo in ejes:  # misma columna (o fila), en orden a lo largo de ella
            fila = sorted((x for x in cortos if abs(getattr(x, eje) - getattr(t, eje)) < 0.006), key=lambda x: getattr(x, largo))
            if len({x.texto.strip() for x in fila}) >= 3 and _zonas_seguidas(fila, largo):
                salida.update(id(x) for x in fila)
    return salida


def _zonas_seguidas(fila, largo):
    """Rótulos de zona: en orden a lo largo del borde van seguidos (A B C D, 1 2 3 4 o al revés; una lectura repetida
    no corta la serie) y separados por el ancho de una zona (3.5 % de la hoja o más)."""
    valor = [ord(x.texto.strip()) if x.texto.strip().isalpha() else int(x.texto.strip()) for x in fila]
    mejor = 1
    for paso in (1, -1):
        serie = 1
        for a, b in zip(valor, valor[1:]):
            serie = serie + 1 if b - a == paso else (serie if b == a else 1)
            mejor = max(mejor, serie)
    distintos = [x for i, x in enumerate(fila) if i == 0 or valor[i] != valor[i - 1]]
    pasos = [getattr(b, largo) - getattr(a, largo) for a, b in zip(distintos, distintos[1:])]
    # zonas de 50 mm en un A0 (ISO 5457) son 4.2 % del ancho; en ANSI y ARCH, 1/8 de la hoja o más
    return mejor >= 3 and bool(pasos) and median(pasos) >= 0.035


def escala_grafica(textos):
    """Escala gráfica («0 100 200 mm»): una fila de 3 o más números crecientes que empieza en 0, con pasos iguales en
    valor y en distancia, y la unidad al final; o solo los extremos con la unidad escrita («0 … 5000 mm»). Sin la
    unidad no se toma: una fila así también puede ser de cotas en ordenadas.
    {"ids": textos de la escala, "unidad": «mm», «m», «in», «ft» o ""}."""
    numeros = []
    for t in textos:
        if t.fuera or not horizontal(t):
            continue
        m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(MM|CM|M|IN|FT|\"|')?", t.texto.strip(), re.I)
        if m:
            numeros.append((t, float(m.group(1)), (m.group(2) or "").lower()))
    for t0, v0, u0 in numeros:
        if v0 != 0:
            continue
        h = _alto(t0)
        derecha = sorted((x for x in numeros if x[0] is not t0 and abs(x[0].cy - t0.cy) < 0.5 * h and x[0].cx >= t0.cx
                          and abs(_alto(x[0]) - h) < 0.3 * h), key=lambda x: x[0].cx)
        # la escala sigue desde el «0» mientras los pasos se repiten en valor y en distancia, y termina en la unidad:
        # otros números del mismo renglón más a la derecha («SHEET 1 OF 2») no son parte de ella
        fila = [(t0, v0, u0)]
        for x in derecha:
            paso_v, paso_x = x[1] - fila[-1][1], x[0].cx - fila[-1][0].cx
            if fila[-1][2] or paso_v <= 0:
                break
            if len(fila) >= 2:
                v1, x1 = fila[1][1] - fila[0][1], fila[1][0].cx - fila[0][0].cx
                if abs(paso_v - v1) > 0.01 * v1 or not x1 / 1.6 <= paso_x <= 1.6 * x1:
                    break
            fila.append(x)
        if len(fila) < 2:
            continue
        unidad = fila[-1][2]
        if not unidad:  # la unidad escrita aparte, a la derecha del último número
            ultimo = fila[-1][0]
            vecino = next((o for o in textos if o is not ultimo and abs(o.cy - ultimo.cy) < 0.5 * h
                           and 0 <= o.caja[0] - ultimo.caja[2] < 3 * h
                           and re.fullmatch(r"(MM|CM|M|IN|INCH(ES)?|FT|FEET|PIES|PULG\.?|MIL[IÍ]METROS)", o.texto.strip(), re.I)), None)
            unidad = vecino.texto.strip().lower() if vecino else ""
        if not unidad or (len(fila) == 2 and fila[1][0].caja[0] - t0.caja[2] > 40 * h):
            continue  # sin la unidad pueden ser cotas en ordenadas («0 50 100 150»); «0» y otro número, solo si están cerca
        unidad = {"inch": "in", "inches": "in", "pulg": "in", "pulg.": "in", '"': "in", "feet": "ft", "pies": "ft", "'": "ft",
                  "milímetros": "mm", "milimetros": "mm"}.get(unidad, unidad)
        return {"ids": [id(x[0]) for x in fila], "unidad": unidad}
    return {"ids": [], "unidad": ""}


def _numero_suelto(t):
    """Valor de un número escrito solo («3.2», «48»); None si el texto trae algo más."""
    m = re.fullmatch(r"\d+(?:\.\d+)?|\.\d+", t.texto.strip())
    return float(m.group(0)) if m else None


def _rugosidad(hoja, candidatos, hoja_mm):
    """Valores de rugosidad (serie Ra) junto a su símbolo: una «V» de dos trazos que salen de un vértice, con un ángulo
    agudo entre 50° y 85° y un lado bastante más largo que el otro. Son datos del símbolo, no cotas."""
    numeros = [t for t in candidatos if (v := _numero_suelto(t)) is not None and any(abs(v - s) < 1e-6 for s in SERIE_RA)]
    if not numeros or not hoja.lineas:
        return set()
    try:
        import numpy as np
    except ImportError:
        return set()
    W, H = hoja_mm
    seg = np.array([[l[0] * W, l[1] * H, l[2] * W, l[3] * H] for l in hoja.lineas], dtype=float)
    largo = np.hypot(seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1])
    salida = set()
    for t in numeros:
        h = t.altura_mm or _alto(t) * H / 1.38
        cx, cy = t.cx * W, t.cy * H
        cerca = np.minimum(np.hypot(seg[:, 0] - cx, seg[:, 1] - cy), np.hypot(seg[:, 2] - cx, seg[:, 3] - cy)) < 7 * h
        idx = np.where(cerca & (largo > 0.8 * h) & (largo < 7 * h))[0]
        puntas = []
        for i in idx:
            x0, y0, x1, y1 = seg[i]
            puntas.append(((x0, y0), (x1, y1), largo[i]))
            puntas.append(((x1, y1), (x0, y0), largo[i]))
        hallado = False
        for i, (p, q, la) in enumerate(puntas):
            if math.dist(p, (cx, cy)) > 3.5 * h:
                continue
            for p2, q2, lb in puntas[i + 1:]:
                if math.dist(p, p2) > 0.25 or q2 == p:
                    continue
                corto, lado = min(la, lb), max(la, lb)
                if not (0.8 * h <= corto <= 2.5 * h and 2 * h <= lado <= 7 * h and 1.8 <= lado / corto <= 4.5):
                    continue
                va, vb = (q[0] - p[0], q[1] - p[1]), (q2[0] - p2[0], q2[1] - p2[1])
                cos = (va[0] * vb[0] + va[1] * vb[1]) / (la * lb)
                if 50 <= math.degrees(math.acos(max(-1.0, min(1.0, cos)))) <= 85:
                    hallado = True
                    break
            if hallado:
                break
        if hallado:
            salida.add(id(t))
    return salida


def _tabla_de_numeros(candidatos, hoja_mm):
    """Números de una tabla que la lectura de tablas no reconoció: 3 o más filas de 3 o más números alineados en
    columnas, o 4 o más filas de 2 («654 5/8  569 3/4»). Cotas apiladas así, en las mismas columnas, no se dan."""
    W, H = hoja_mm
    numeros = [t for t in candidatos if horizontal(t) and re.fullmatch(NUM, t.texto.strip())]
    filas = []
    for t in sorted(numeros, key=lambda t: t.cy):
        h = _alto(t)
        fila = next((f for f in filas if abs(f[0].cy - t.cy) < 0.4 * h), None)
        if fila is None:
            filas.append([t])
        else:
            fila.append(t)
    filas = [f for f in filas if len(f) >= 2]

    def columnas_comunes(a, b):
        h = _alto(a[0])
        return sum(1 for t in a if any(abs(t.cx - o.cx) < h * H / W or abs(t.caja[2] - o.caja[2]) < 0.8 * h * H / W for o in b))

    salida = set()
    for f in filas:
        anchas = len(f) >= 3
        alineadas = [g for g in filas if g is not f and columnas_comunes(f, g) >= (3 if anchas else 2)]
        if len(alineadas) >= (2 if anchas else 3):
            salida.update(id(t) for t in f)
    return salida


def _rotulos_grandes(candidatos):
    """Números enteros sueltos escritos bastante más grandes que las cotas de la hoja (globos, identificadores de vista)."""
    alturas = [t.altura_mm for t in candidatos if t.altura_mm and t.origen == "pdf"]
    if len(alturas) < 5:
        return set()
    tipica = median(alturas)
    return {id(t) for t in candidatos if t.origen == "pdf" and re.fullmatch(r"\d{1,3}", t.texto.strip())
            and (t.altura_mm or 0) > 1.6 * tipica}


def _ruido_ocr(candidatos, textos):
    """Números leídos por el OCR con menos de media letra de la hoja: el OCR leyó como cifras trazos del dibujo (tres
    líneas paralelas como «111», una tuerca como «8»), no un texto. Una cifra sola es la lectura más expuesta (una
    tuerca de lado se lee «8», un círculo «0»): se descarta ya con menos de 4/5 del alto típico de las cotas de la hoja
    (los candidatos de dos cifras o más), porque las cotas de un plano se escriben todas con la misma letra. Los
    números de los globos no sirven de referencia: suelen ir más grandes."""
    alturas = [t.altura_mm for t in textos if t.altura_mm and t.origen == "ocr" and not t.fuera]
    if len(alturas) < 10:
        return set()
    tipica = median(alturas)
    de_cota = [t.altura_mm for t in candidatos if t.altura_mm and t.origen == "ocr" and len(re.findall(r"\d", t.texto)) >= 2]
    tipica_cota = median(de_cota) if de_cota else 0
    return {id(t) for t in candidatos if t.origen == "ocr" and re.fullmatch(NUM, t.texto.strip())
            and (0 < (t.altura_mm or 0) < 0.55 * tipica
                 or re.fullmatch(r"\d", t.texto.strip()) and 0 < (t.altura_mm or 0) < 0.8 * tipica_cota)}


def _frases(libres, candidatos, hoja_mm=(1000.0, 1000.0)):
    """Número que sigue a una palabra en el mismo renglón («NOTE 4», «Anexo 32», «SHEET 2»): es parte de una frase.
    También una fracción o un decimal: el espesor de una nota de material («PL. 1/2», «ESPESOR 3/4») escrito aparte."""
    W, H = hoja_mm
    salida = set()
    for t in candidatos:
        if not re.fullmatch(r"\d{1,3}|\d+(?:\s+\d+)?/\d+|\d*\.\d+", t.texto.strip()) or not horizontal(t):
            continue
        h = _alto(t)
        for o in libres:
            if o is t or not horizontal(o) or abs(o.cy - t.cy) > 0.35 * h:
                continue
            if abs(_alto(o) - h) > 0.25 * h or not 0 <= (t.caja[0] - o.caja[2]) * W < 0.9 * h * H:
                continue
            if re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]{2,}\.?$", o.texto.strip()) and not PARTE_COTA.match(o.texto.strip()):
                salida.add(id(t))
                break
    return salida


def _tolerancias_sueltas(libres, candidatos, hoja_mm=(1000.0, 1000.0)):
    """Valor escrito justo después de un «±» o «+/-» suelto, sin otro valor antes en el renglón: es una fila de la tabla
    de tolerancias generales («FRACCIONES:  +/-  1/64», «ÁNGULOS:  +/-  1°»), no una cota; una cota con su tolerancia
    lleva el valor antes del signo («43.0 ± 0.5»)."""
    W, H = hoja_mm
    signos = [o for o in libres if re.fullmatch(r"±|\+\s*/\s*[-−]", o.texto.strip()) and horizontal(o)]
    salida = set()
    for t in candidatos:
        if not signos or not horizontal(t) or not re.fullmatch(NUM + r"\s*[°\"']?", t.texto.strip()):
            continue
        h = _alto(t) * H
        for s in signos:
            if abs(s.cy - t.cy) * H > 0.4 * h or not 0 <= (t.caja[0] - s.caja[2]) * W < 1.5 * h:
                continue
            if not any(o is not s and o is not t and abs(o.cy - t.cy) * H <= 0.4 * h and re.search(r"\d", o.texto)
                       and 0 <= (s.caja[0] - o.caja[2]) * W < 1.5 * h for o in libres):
                salida.add(id(t))
                break
    return salida


def _numeracion(candidatos, hoja_mm=(1000.0, 1000.0)):
    """Numeración de una lista o tabla que la lectura de tablas no reconoció (ítems, hojas de una lista de planos): una
    columna de cuatro o más enteros seguidos (1 2 3 4…), alineados y con el mismo paso entre renglones. Las cotas de una
    vista no forman una serie así."""
    W, H = hoja_mm
    enteros = [t for t in candidatos if horizontal(t) and re.fullmatch(r"\d{1,3}", t.texto.strip())]
    salida = set()
    for t in enteros:
        h = _alto(t) * H
        columna = sorted((o for o in enteros if min(abs(o.caja[0] - t.caja[0]), abs(o.caja[2] - t.caja[2]),
                                                    abs(o.cx - t.cx)) * W <= 0.6 * h), key=lambda o: o.cy)
        valores = [int(o.texto.strip()) for o in columna]
        for paso in (1, -1):  # la serie más larga de valores seguidos, de arriba abajo
            inicio = 0
            for i in range(1, len(columna) + 1):
                if i < len(columna) and valores[i] - valores[i - 1] == paso:
                    continue
                serie = columna[inicio:i]
                if len(serie) >= 4:
                    pasos = [(b.cy - a.cy) * H for a, b in zip(serie, serie[1:])]
                    if max(pasos) <= 1.3 * min(pasos) and min(pasos) > 0.9 * h:
                        salida.update(id(o) for o in serie)
                inicio = i
    return salida


def _filas_con_fecha(libres, candidatos):
    """Número suelto en el renglón de una fecha (fila de revisiones sin tabla reconocida): no es una cota."""
    fechas = [o for o in libres if horizontal(o) and FECHA.search(o.norm or o.texto.upper())]
    if not fechas:
        return set()
    salida = set()
    for t in candidatos:
        if not re.fullmatch(r"\d{1,3}|[A-Z]", t.texto.strip()) or not horizontal(t):
            continue
        h = _alto(t)
        if any(abs(f.cy - t.cy) < 0.4 * h and abs(f.cx - t.cx) < 25 * h for f in fechas):
            salida.add(id(t))
    return salida


def _agrupar_cotas(textos, hoja_mm=(1000.0, 1000.0)):
    """Junta en una cota los textos vecinos de un mismo renglón (cantidad, prefijo, valor y notas), las tolerancias
    apiladas a la derecha del valor, los dos valores apilados de una cota límite con su «⌀» a media altura y el «⌒»
    escrito sobre una longitud de arco. Distancias en mm, en el sistema del texto (cualquier giro). Cada grupo se lee
    luego con cotas.armar()."""
    W, H = hoja_mm
    padre = list(range(len(textos)))

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i

    def numero(t):  # «1 1/2"» con la marca de pulgadas también, y en pies y pulgadas («5'-2 1/4"»)
        return bool(re.fullmatch(r"[+\-±−]?\s*(?:" + lectura_cotas.PIES + "|" + NUM + r"(?:\s*°|\")?)", t.texto.strip()))

    def tolerancia(t):  # «+.015», «.000», «0», «+1/16»; una fracción sin signo («1/8») es otra cota, no una desviación
        return bool(re.fullmatch(r"[+\-±−]?\s*(?:0|0?\.\d+)\"?|[+\-±−]\s*\d+/\d+\"?", t.texto.strip()))

    def con_signo(t):
        return t.texto.strip()[:1] in "+-±−"

    def con_cantidad(t):  # el valor con su cantidad o su prefijo en el mismo texto («4X 8.126», «20x ⌀.781» del OCR)
        return bool(re.fullmatch(r"(?:\d+\s*[Xx×]\s+)?(?:[⌴⌵]?[⌀Ø]|S?R)?\s*" + NUM, t.texto.strip()))

    def valor(t):  # valor completo de una cota (dos valores vecinos son dos cotas, no una)
        return numero(t) and not con_signo(t)

    def nota(t):  # «TYP.», «REF.», «MIN.», «MÍN.»: pueden quedar algo más lejos del valor
        return bool(re.fullmatch(r"(?:TYP|T[IÍ]P|M[IÍ]N|M[AÁ]X)\.?|\(?REF\.?\)?", t.texto.strip(), re.I))

    def prefijo(t):  # «⌀» escrito aparte
        return t.texto.strip() in ("⌀", "Ø", "R", "SR", "S⌀", "□", "⌴⌀", "⌵⌀")

    def decimales(t):
        m = re.search(r"\.(\d+)", t.texto)
        return len(m.group(1)) if m else 0

    formas = [_forma(t, W, H) for t in textos]
    for i, a in enumerate(textos):
        for j in range(i + 1, len(textos)):
            b = textos[j]
            if not _mismo_giro(a, b):
                continue
            fa, fb = formas[i], formas[j]
            if abs(fa[0] - fb[0]) > fa[2] + fb[2] + 6 * fa[3] or abs(fa[1] - fb[1]) > fa[2] + fb[2] + 6 * fa[3]:
                continue  # lejos: no hace falta medir
            ea, eb = _marco(a, W, H, a), _marco(b, W, H, a)  # los dos en el sistema de a
            h = max(ea[3], eb[3])
            (izq, ei), (der, ed) = sorted(((a, ea), (b, eb)), key=lambda x: x[1][0])
            hueco = ed[0] - ei[1]
            dy = abs(ea[2] - eb[2])
            a_x1, b_x1 = ea[1], eb[1]
            limite = 1.6 * h if nota(a) or nota(b) else 0.9 * h
            mismo_renglon = dy <= 0.45 * h and -0.3 * h <= hueco <= limite and not (valor(a) and valor(b))
            # tolerancia apilada: número a la derecha del valor (con su signo en medio), medio renglón arriba o abajo;
            # su letra no es más grande que la del valor (Inventor la escribe a veces un poco más alta: 2.55 y 2.40).
            # Tiene forma de tolerancia (signo, decimal menor que 1, cero o fracción): «3 1/8» al lado de «2» es otra cota
            apilada = ((numero(izq) or con_cantidad(izq)) and numero(der) and (tolerancia(der) or con_signo(der))
                       and -0.3 * h <= hueco <= 1.6 * h and 0.2 * h <= dy <= 0.9 * h and ed[3] <= 1.2 * ei[3])
            # las dos tolerancias de una cota, una sobre otra y alineadas a la derecha («+.015» sobre «+.001»)
            par = (tolerancia(a) and tolerancia(b) and (con_signo(a) or con_signo(b)) and abs(a_x1 - b_x1) <= 0.8 * h
                   and 0.6 * h <= dy <= 1.6 * h)
            # «SEE NOTE 8» en el renglón de abajo, alineado a la izquierda con la rosca
            (arriba, e_ar), (abajo, e_ab) = sorted(((a, ea), (b, eb)), key=lambda x: x[1][2])
            debajo = (NOTA_ABAJO.match(abajo.texto.strip()) and not NOTA_ABAJO.match(arriba.texto.strip())
                      and 0.6 * h <= dy <= 1.8 * h and abs(e_ar[0] - e_ab[0]) <= 1.0 * h)
            # cota límite: dos valores con los mismos decimales, uno sobre otro y alineados (izquierda, centro o derecha)
            alineados = min(abs(ea[0] - eb[0]), abs(ea[1] - eb[1]), abs(ea[0] + ea[1] - eb[0] - eb[1]) / 2) <= 0.6 * h
            limite_apilado = (valor(a) and valor(b) and decimales(a) == decimales(b) > 0 and alineados
                              and 0.7 * h <= dy <= 1.35 * h and abs(ea[3] - eb[3]) <= 0.15 * h)
            # «⌀» a media altura a la izquierda de una cota límite
            prefijo_medio = ((prefijo(izq) and valor(der)) and -0.3 * h <= hueco <= 1.0 * h and dy <= 0.9 * h)
            # «⌒» de una longitud de arco, escrito sobre el valor (ASME Y14.5 §4.5.4)
            arco = (arriba.texto.strip() == "⌒" and numero(abajo) and e_ar[0] < e_ab[1] and e_ar[1] > e_ab[0]
                    and dy <= 1.0 * h)
            if mismo_renglon or apilada or par or debajo or limite_apilado or prefijo_medio or arco:
                padre[raiz(i)] = raiz(j)
    grupos = {}
    for i, t in enumerate(textos):
        grupos.setdefault(raiz(i), []).append(t)
    return list(grupos.values())


def _de_soldadura(hoja, candidatos, lineas=None, hoja_mm=(1000.0, 1000.0), textos=None):
    """Números cortos de un símbolo de soldadura (no son cotas): tamaños apilados a ambos lados de la línea de
    referencia («6» sobre «6»), separados de «Típ.» por el símbolo o con el filete o la V dibujados a su derecha
    (_Lineas.soldadura_al_lado). Dos cotas apiladas («13» sobre «6») no lo son: cada número tiene su línea de cota, que
    lo atraviesa por el medio o corre justo debajo del de abajo; y «13 TYP.», con un espacio entre el número y la nota,
    es una cota."""
    W, H = hoja_mm
    textos = hoja.textos if textos is None else textos  # con las palabras del renglón ya juntas («1 3/4» no es «1»)
    ids = {id(t) for t in candidatos}
    con_trazos = bool(lineas and lineas.seg is not None and lineas.completas)
    # tamaños: «6», «1/4» y con la garganta efectiva «1/2(3/8)»; el compañero de arriba o abajo puede no ser candidato
    tamanos = [t for t in textos if not t.fuera and horizontal(t) and re.fullmatch(
        r"(?:\d{1,2}|\d+/\d+)(?:\s*\(\s*(?:\d{1,2}|\d+/\d+)\s*\))?", t.texto.strip())]
    salida = set()
    tipicos = [x for x in textos if TIPICO.match(x.texto.strip()) and horizontal(x)]
    for i, a in enumerate(tamanos):
        h = max(_alto(a), 1e-4) * H
        for b in tamanos[i + 1:]:
            if id(a) not in ids and id(b) not in ids:
                continue
            arriba, abajo = sorted((a, b), key=lambda t: t.cy)
            # alineados al centro, o también a un lado si hay trazos con que distinguir dos cotas apiladas o si uno es
            # un «4/0» imposible (el OCR junta el tamaño y la abertura de raíz de la soldadura)
            imposible = any(re.fullmatch(r"\d+/0+", x.texto.strip()) for x in (a, b))
            bordes = (abs(a.cx - b.cx),) + ((abs(a.caja[0] - b.caja[0]), abs(a.caja[2] - b.caja[2]))
                                            if con_trazos or imposible else ())
            if not (min(bordes) * W < h and 0.6 * h < (abajo.cy - arriba.cy) * H < 2.4 * h):
                continue
            # la cola «Típ.» a la altura de la línea de referencia, entre los dos tamaños: es una soldadura aunque
            # otro trazo del dibujo pase junto a un tamaño; y esa «Típ.» es de la soldadura, no de una cota vecina
            # («20 TÍP. >—◺ 1/4 / 1/4»: el «20» es una cota sin nota)
            cola = _cola_de_soldadura(arriba, abajo, tipicos, textos, W, H, h)
            if cola is not None:
                salida.update(x for x in (id(a), id(b), id(cola)) if x in ids)
                continue
            if lineas and (lineas.atraviesa(a) or lineas.atraviesa(b) or lineas.debajo(abajo)):
                continue
            salida.update(x for x in (id(a), id(b)) if x in ids)
    # tamaño de una soldadura con su cola «Típ.» a un lado (a la derecha o a la izquierda, según hacia dónde va la
    # línea de referencia), separados por el símbolo: «3/8 ◺—< TÍP.», «(1/4) 0 ‖—< TÍP.», «TÍP. >—◺ 1/4 2-6». Entre los
    # dos solo hay dibujo o datos de la misma soldadura (abertura de raíz, paso, ángulo); una «Típ.» con otro número
    # pegado al otro lado es la nota de esa cota («6 TÍP.»)
    for a in candidatos:
        if (not horizontal(a) or not re.fullmatch(r"\(?(?:\d{1,2}|\d+/\d+)\)?", a.texto.strip())
                or (lineas and lineas.atraviesa(a))):
            continue
        h = max(_alto(a), 1e-4) * H
        for x in textos:
            if not TIPICO.match(x.texto.strip()) or abs(x.cy - a.cy) * H >= 1.5 * h:
                continue
            if 0.8 * h < (x.caja[0] - a.caja[2]) * W < 10 * h:
                tramo = (a.caja[2], x.caja[0])
            elif 0.8 * h < (a.caja[0] - x.caja[2]) * W < 10 * h:
                tramo = (x.caja[2], a.caja[0])
            else:
                continue
            en_medio = [o for o in textos if o is not a and o is not x and abs(o.cy - a.cy) * H < 0.6 * h
                        and o.caja[0] >= tramo[0] - 1e-6 and o.caja[2] <= tramo[1] + 1e-6]
            if any(not DATO_SOLDADURA.fullmatch(o.texto.strip()) for o in en_medio):
                continue  # otro texto en medio: otra cota
            if any(o is not a and abs(o.cy - x.cy) * H < 0.6 * h and re.search(r"\d", o.texto)
                   and 0 <= (x.caja[0] - o.caja[2]) * W < 0.8 * h for o in textos):
                continue  # la «Típ.» va pegada a otro número: es la nota de esa cota
            salida.add(id(a))
            break
    # tamaño de un filete con su símbolo dibujado al lado, aunque no lleve la cola «Típ.» ni tamaño del otro lado de la
    # línea de referencia («1/4 ◺——»). El triángulo basta: un trazo del dibujo que pase cerca no lo vuelve cota
    if con_trazos:
        for a in candidatos:
            if (id(a) not in salida and horizontal(a) and TAMANO_SOLDADURA.fullmatch(a.texto.strip())
                    and lineas.soldadura_al_lado(a)):
                salida.add(id(a))
    return salida


# tamaño de una soldadura: entero corto, fracción o número mixto, entre paréntesis si es la garganta efectiva
TAMANO_SOLDADURA = re.compile(r"\(?(?:\d{1,2}|\d+/\d+|\d+\s+\d+/\d+)\)?")


# datos de una soldadura escritos junto al tamaño: abertura de raíz («0»), paso («2-6»), ángulo («60°»), garganta
DATO_SOLDADURA = re.compile(r"\(?\d+(?:/\d+)?\)?|\d+(?:/\d+)?\s*-\s*\d+(?:/\d+)?|\d+(?:\.\d+)?\s*°")


def _cola_de_soldadura(arriba, abajo, tipicos, textos, W, H, h):
    """La «Típ.» de la cola de una soldadura con tamaños a los dos lados de la línea de referencia: a un lado de los dos
    tamaños apilados, a la altura de la línea (entre ellos) y separada solo por el dibujo del símbolo. None si no hay."""
    medio = (arriba.cy + abajo.cy) / 2
    x0, x1 = min(arriba.caja[0], abajo.caja[0]), max(arriba.caja[2], abajo.caja[2])
    for x in tipicos:
        if abs(x.cy - medio) * H > 0.35 * h:
            continue
        if 0.8 * h < (x0 - x.caja[2]) * W < 10 * h:
            tramo = (x.caja[2], x0)
        elif 0.8 * h < (x.caja[0] - x1) * W < 10 * h:
            tramo = (x1, x.caja[0])
        else:
            continue
        if any(o is not x and o is not arriba and o is not abajo and abs(o.cy - medio) * H < 0.6 * h
               and o.caja[0] >= tramo[0] - 1e-6 and o.caja[2] <= tramo[1] + 1e-6
               and not DATO_SOLDADURA.fullmatch(o.texto.strip()) for o in textos):
            continue  # otro texto en medio: no es la cola de este símbolo
        return x
    return None


class _Lineas:
    """Trazos rectos de la hoja en mm (del PDF o detectados en el escaneo) para reconocer la línea de cota de un
    número: la que se corta para dejarle lugar y lo atraviesa por el medio («— 13 —») o la que corre justo debajo
    («13» sobre la línea). Solo se mira si la línea está; no se mide nada con ella."""

    def __init__(self, hoja, hoja_mm):
        self.W, self.H = hoja_mm
        self.seg = None
        segs = [l[:4] for l in (hoja.lineas or []) if len(l) >= 4]
        # trazos del archivo (todos) o del escaneo (solo los largos que encontró la segunda lectura)
        self.completas = bool(segs) and (hoja.texto_vectorial or len(segs) >= 1000)
        if not segs:
            return
        try:
            import numpy as np
        except ImportError:
            return
        a = np.array(segs, dtype=float)
        a[:, [0, 2]] *= self.W
        a[:, [1, 3]] *= self.H
        self.np, self.seg = np, a
        # recuadro de cada trazo, para elegir rápido los que quedan cerca de un texto
        self.xmin, self.xmax = np.minimum(a[:, 0], a[:, 2]), np.maximum(a[:, 0], a[:, 2])
        self.ymin, self.ymax = np.minimum(a[:, 1], a[:, 3]), np.maximum(a[:, 1], a[:, 3])

    def _cerca(self, t, perpendiculares=False):
        """Trazos paralelos al renglón de t cerca de él, en el sistema del texto: (u0, u1, v0, v1) con u a lo largo
        del renglón y v hacia el renglón siguiente, origen en el centro del texto; y el (largo, grueso) del texto.
        Con perpendiculares=True devuelve además los trazos que cruzan el renglón: (u, v0, v1)."""
        if self.seg is None:
            return None, None
        np = self.np
        cx, cy, largo, grueso = _forma(t, self.W, self.H)
        radio = largo / 2 + 3 * grueso
        cerca = ((self.xmin <= cx + radio) & (self.xmax >= cx - radio) & (self.ymin <= cy + radio) & (self.ymax >= cy - radio))
        s = self.seg[cerca]
        a = math.radians(t.rotacion or 0)
        ux, uy, vx, vy = math.cos(a), -math.sin(a), math.sin(a), math.cos(a)
        u0 = (s[:, 0] - cx) * ux + (s[:, 1] - cy) * uy
        v0 = (s[:, 0] - cx) * vx + (s[:, 1] - cy) * vy
        u1 = (s[:, 2] - cx) * ux + (s[:, 3] - cy) * uy
        v1 = (s[:, 2] - cx) * vx + (s[:, 3] - cy) * vy
        paralelos = (np.abs(v1 - v0) <= 0.1 * np.abs(u1 - u0)) & (np.abs(u1 - u0) >= 0.5 * grueso)
        par = np.stack([np.minimum(u0, u1), np.maximum(u0, u1), v0, v1], axis=1)[paralelos]
        if not perpendiculares:
            return par, (largo, grueso)
        cruzan = (np.abs(u1 - u0) <= 0.1 * np.abs(v1 - v0)) & (np.abs(v1 - v0) >= 0.5 * grueso)
        perp = np.stack([(u0 + u1) / 2, np.minimum(v0, v1), np.maximum(v0, v1)], axis=1)[cruzan]
        return (par, perp), (largo, grueso)

    def compartimiento(self, t):
        """El número está encerrado en el compartimiento de un marco de tolerancia («⏤ | .50»): líneas arriba, abajo
        y a los lados, ajustadas, y las de arriba y abajo siguen a la izquierda (el compartimiento del símbolo,
        dibujado con trazos). Una cota básica también va en un recuadro, pero solo, sin otro compartimiento."""
        if self.seg is None or not self.completas:
            return False
        (par, perp), (largo, g) = self._cerca(t, perpendiculares=True)
        np, mitad = self.np, largo / 2
        cubren = (par[:, 0] <= -mitad + 0.1 * g) & (par[:, 1] >= mitad - 0.1 * g)
        v_min, v_max = np.minimum(par[:, 2], par[:, 3]), np.maximum(par[:, 2], par[:, 3])
        arriba = par[cubren & (v_max <= -0.4 * g) & (v_min >= -1.3 * g)]
        abajo = par[cubren & (v_min >= 0.4 * g) & (v_max <= 1.3 * g)]
        lados = perp[(perp[:, 1] <= -0.4 * g) & (perp[:, 2] >= 0.4 * g)]
        izquierda = lados[(lados[:, 0] <= -mitad + 0.1 * g) & (lados[:, 0] >= -mitad - 1.0 * g)]
        derecha = lados[(lados[:, 0] >= mitad - 0.1 * g) & (lados[:, 0] <= mitad + 1.0 * g)]
        if not (len(arriba) and len(abajo) and len(izquierda) and len(derecha)):
            return False
        division = izquierda[:, 0].max()
        return bool((arriba[:, 0] <= division - 0.8 * g).any() and (abajo[:, 0] <= division - 0.8 * g).any())

    def soldadura_al_lado(self, t):
        """El número es el tamaño de una soldadura: su símbolo está dibujado justo a la derecha (AWS A2.4: el tamaño va
        a la izquierda del símbolo), sobre la línea de referencia a la altura del pie del número (soldadura del lado de
        la flecha) o de su cabeza (del otro lado). Se reconocen el filete, un triángulo rectángulo con el cateto vertical
        del lado del número y la hipotenusa que vuelve a la línea a unos 45°, y la ranura en V, dos trazos que se abren
        desde un vértice en la línea; cada trazo de una a tres letras de largo. El bisel («|\\», el cateto y el trazo
        inclinado salen del mismo punto de la línea) tiene la forma del filete medida desde la otra línea posible, y se
        reconoce igual. Solo con los trazos del archivo: en un escaneo los trazos cortos no están."""
        if self.seg is None or not self.completas or abs(((t.rotacion or 0) + 180) % 360 - 180) > 2:
            return False
        np = self.np
        x0, y0, x1, y1 = t.caja[0] * self.W, t.caja[1] * self.H, t.caja[2] * self.W, t.caja[3] * self.H
        letra = t.altura_mm or (y1 - y0) / 1.38
        tol = 0.12 * letra
        cerca = ((self.xmin <= x1 + 6 * letra) & (self.xmax >= x1 - letra) & (self.ymin <= y1 + 4 * letra)
                 & (self.ymax >= y0 - 4 * letra))
        s = self.seg[cerca]
        if not len(s):
            return False
        dx, dy = s[:, 2] - s[:, 0], s[:, 3] - s[:, 1]
        largo = np.hypot(dx, dy)
        corto = (largo >= 0.8 * letra) & (largo <= 3.2 * letra)
        # líneas de referencia posibles: al pie del número (el símbolo sube desde ella) o sobre su cabeza (baja)
        for y_texto, sentido in ((y1, -1), (y0, 1)):
            # extremos de los trazos cortos que tocan la línea de referencia, a la derecha del número
            for p, q in ((s[:, 0:2], s[:, 2:4]), (s[:, 2:4], s[:, 0:2])):
                en_linea = corto & (p[:, 0] - x1 >= -0.3 * letra) & (p[:, 0] - x1 <= 3.5 * letra)
                hacia = (q[:, 1] - p[:, 1]) * sentido  # el otro extremo se aleja de la línea hacia el lado del número
                desfase = (p[:, 1] - y_texto) * -sentido  # la línea va del pie hacia abajo o de la cabeza hacia arriba
                en_linea &= (hacia >= 0.6 * letra) & (desfase >= -0.5 * letra) & (desfase <= 0.8 * letra)
                for i in np.where(en_linea)[0]:
                    base, px = p[i, 1], p[i, 0]
                    vertical = abs(q[i, 0] - px) <= 0.03 * largo[i]
                    if vertical and px - x1 <= 1.5 * letra:  # filete: la hipotenusa de la punta del cateto a la línea
                        lado = abs(q[i, 1] - base)
                        for a, b in ((s[:, 0:2], s[:, 2:4]), (s[:, 2:4], s[:, 0:2])):
                            if ((np.abs(a[:, 0] - px) <= tol) & (np.abs(a[:, 1] - q[i, 1]) <= tol)
                                    & (np.abs(b[:, 1] - base) <= tol) & (b[:, 0] - px >= 0.6 * lado)
                                    & (b[:, 0] - px <= 1.6 * lado)).any():
                                return True
                    inclinado = 0.35 * largo[i] <= abs(q[i, 0] - px) <= 0.95 * largo[i]
                    if inclinado and px - x1 >= 0.3 * letra:  # ranura en V: el otro trazo sale del mismo vértice
                        otro = (corto & (np.hypot(p[:, 0] - px, p[:, 1] - base) <= tol)
                                & ((q[:, 0] - px) * (q[i, 0] - px) < 0) & ((q[:, 1] - base) * sentido >= 0.6 * letra))
                        otro |= (corto & (np.hypot(q[:, 0] - px, q[:, 1] - base) <= tol)
                                 & ((p[:, 0] - px) * (q[i, 0] - px) < 0) & ((p[:, 1] - base) * sentido >= 0.6 * letra))
                        if otro.any():
                            return True
        return False

    def paralela(self, t, v0, v1, u0, u1):
        """Hay un trazo paralelo al renglón de t entre v0 y v1 (mm, en el sistema de t) que cubre casi todo el tramo
        [u0, u1] del renglón."""
        s, _ = self._cerca(t)
        if s is None or not len(s) or v1 <= v0:
            return False
        np = self.np
        v = (s[:, 2] + s[:, 3]) / 2
        cubre = np.minimum(s[:, 1], u1) - np.maximum(s[:, 0], u0)
        return bool(((v > v0) & (v < v1) & (cubre >= 0.8 * (u1 - u0))).any())

    def atraviesa(self, t):
        """Una línea de cota pasa por el medio del texto y se corta a su lado: el valor va dentro de la línea."""
        s, forma = self._cerca(t)
        if s is None or not len(s):
            return False
        largo, g = forma
        np = self.np
        medio = (np.abs(s[:, 2]) <= 0.3 * g) & (np.abs(s[:, 3]) <= 0.3 * g)
        izquierda = medio & (s[:, 1] <= -largo / 2 + 0.2 * g) & (s[:, 1] >= -largo / 2 - 1.5 * g)
        derecha = medio & (s[:, 0] >= largo / 2 - 0.2 * g) & (s[:, 0] <= largo / 2 + 1.5 * g)
        return bool(izquierda.any() or derecha.any())

    def debajo(self, t):
        """Una línea corre justo debajo del texto (a menos de un renglón) y lo abarca casi entero."""
        s, forma = self._cerca(t)
        if s is None or not len(s):
            return False
        largo, g = forma
        np = self.np
        bajo = (s[:, 2] >= 0.35 * g) & (s[:, 2] <= 1.1 * g) & (s[:, 3] >= 0.35 * g) & (s[:, 3] <= 1.1 * g)
        solape = np.minimum(s[:, 1], largo / 2) - np.maximum(s[:, 0], -largo / 2)
        return bool((bajo & (solape >= 0.8 * largo)).any())
