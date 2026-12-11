"""Cotas: lectura completa de cada cota y sus comprobaciones.

Lectura (con objetos de Inventor la cota trae sus textos agrupados; en PDF y escaneos se lee de un texto):
- valor principal, prefijo (⌀, R, SR, ⌴⌀, ↧), cantidad («4X», «4 AGUJEROS ⌀12»), rosca («5/8-11 UNC - 2B»), notas
  («MIN.», «TÍP.», «CORE DRILL DEPTH») y unidad escrita con su equivalente («145.00mm [5.71]»);
- tolerancias apiladas a la derecha con su signo («77.750 +.000/-.015»), simétricas («±.062») o cotas límite
  (dos valores apilados sin signo, o en un renglón: «15.00/15.50»);
- la variable de una tabla del plano en lugar del valor («"A"», «L1 - 80.00 REF»).
Comprobaciones de cada cota: formato del valor y de la tolerancia (ASME Y14.5 §4.3, §5.3), símbolo de diámetro y de
grado y, con un .idw, si el valor coincide con la longitud dibujada.

Comparación con lo dibujado (solo .idw): la distancia entre las puntas de flecha de una cota lineal o de diámetro,
dividida entre la escala real de la vista, debe dar el valor escrito con la precisión con que está escrito. Si no
coincide, la cota pudo sobrescribirse a mano o la geometría quedó desactualizada (ASME Y14.5 §4.4.9: una cota fuera de
escala se subraya). Son datos extraídos del CAD, no medidas tomadas de una imagen: en escaneos no se mide nada.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

NUM = r"(?:\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)"
# medida en pies y pulgadas de los planos en pulgadas: «5'-2 1/4"», «29' 3/4"», «2'-4"», «12'»; con el guion la marca de
# pulgadas puede faltar («5'-2 1/4», como se escribe a veces o la pierde el OCR)
PIES = r"\d+'(?:\s*-\s*(?:\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)\"?|\s*(?:\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)\")?"
SIGNOS = {"+", "-", "±", "−", "+/-"}
PREFIJOS = ("S⌀", "SØ", "SR", "Ø", "⌀", "R", "□", "⌴", "⌵", "↧", "CR")
# «1 1/2"»: con la marca de pulgadas; «5'-2 1/4"»: en pies y pulgadas
RE_NUMERO = re.compile(rf"[+\-±−]?\s*(?:{PIES}|{NUM}(?:\s*°(?:\s*\d+')?|\")?)")
RE_CANTIDAD = re.compile(r"^(\d+)\s*[X×]\b")
# notas que pueden seguir al valor en el mismo texto («1.0 X 45° CHAMFER TYP», «C5.0 ALL AROUND»): empiezan con letra
_NOTAS = r"(?:(?:[,;]\s*|\s+(?=[^\d\s]))(?P<resto>.+))?$"
CHAFLAN = re.compile(r"^(?:(?P<cant>\d+)X\s+)?(?P<val>" + NUM + r")\s*\"?\s*[X×]\s*(?P<ang>\d+(?:\.\d+)?)\s*°$", re.I)
CHAFLAN_NOTAS = re.compile(r"^(?:(?P<cant>\d+)\s*X\s+)?(?P<val>" + NUM + r")\s*(?:MM)?\"?\s*[X×]\s*(?P<ang>\d+(?:\.\d+)?)\s*°"
                           + _NOTAS, re.I)
# chaflán a 45° con la letra C (ISO 13715, ASME Y14.5): «C3.0 TYP»; un «C3» suelto puede ser una zona del marco. Con
# un valor entero la nota tiene que ser de chaflán («C2 TYP», «C1 ALL AROUND», «C2 (2X)»): «C4 AND D5» (zonas),
# «C1 CYLINDER» (rótulo de un componente) o «C10 X 15.3» (perfil canal) no son chaflanes
_NOTA_CHAFLAN = r"(?:TYP|T[IÍ]P|ALL\b|BOTH|AMB[OA]S|TOD[OA]S?|M[AÁ]X|M[IÍ]N|REF|EQ|\()"
CHAFLAN_C = re.compile(r"^(?:(?P<cant>\d+)\s*X\s+)?C\s?(?P<val>\d+\.\d+|\d+(?=\s+" + _NOTA_CHAFLAN + r"))" + _NOTAS, re.I)
RADIO_SIN_VALOR = re.compile(r"^(?P<cant>\d+)X\s+(?P<pre>S?R)$", re.I)
RE_ROSCA = re.compile(r"\b\d+(?:\s+\d+/\d+|/\d+|\.\d+)?\s*-\s*\d+\s*(?:UNC|UNF|UNEF|UNS|UN|NPTF?|NPS|BSPT?)\b(?:\s*-\s*\d[AB])?"
                      r"|\bM\d+(?:\.\d+)?(?:\s*[X×]\s*\d+(?:\.\d+)?)?\b", re.I)


def rosca_ocr(s):
    """Clase de una rosca en pulgadas leída por el OCR con «8» en lugar de «B»: «5/8-11 UNC-28» es 2B (las clases van
    de 1A a 3B)."""
    return re.sub(r"(\b(?:UNC|UNF|UNEF|UNS|UN)\s*-\s*[123])8\b", r"\1B", s, flags=re.I)


# una designación de rosca seguida del largo y de palabras de tornillería es la descripción de un tornillo o de una
# tuerca (nota con flecha), no la cota de un agujero: «M12 x 1.75 x 35mm LONG SOCKET HEAD CAP SCREW»
TORNILLERIA = re.compile(r"\b(SCREWS?|BOLTS?|NUTS?|WASHERS?|STUDS?|RIVETS?|PLUGS?|ANCHORS?|LONG|LG|HEX|SOCKET|SOC|"
                         r"TORNILLOS?|PERNOS?|TUERCAS?|ARANDELAS?|ESP[AÁ]RRAGOS?|REMACHES?|TAPONES?|ANCLAS?|LARGO|"
                         r"HEXAGONAL|INSTALL\w*|TORQUE|TIGHTEN\w*|INSTAL\w*|APRIET\w*|APRET\w*)\b", re.I)
# clase de ajuste ISO 286 después del valor («⌀25H7», «⌀25 g6», «⌀25 H7/g6»): letras de desviación (sin I, L, O, Q, W)
# y grado IT; con mayúscula el agujero, con minúscula el eje
_LETRA_AGUJERO = r"(?:JS|CD|EF|FG|Z[ABC]|[A-HJKMNPR-VX-Z])\d{1,2}"
AJUSTE = rf"(?-i:{_LETRA_AGUJERO}(?:\s*/\s*{_LETRA_AGUJERO.lower()})?|{_LETRA_AGUJERO.lower()})(?![\w.])"
# desviaciones: «+0.2/-0.1», «+.015 +.001» y, en mm, la nula escrita «0» sin signo (ASME Y14.5 §5.3.1): «+0.2/0»,
# «0/-0.02»; pueden ir entre paréntesis después del ajuste («⌀25H7 (+0.021/0)»)
_CERO = r"0(?:\.0+)?(?![\d.])"  # separado por un espacio o la barra: en «3/4-10 UNC» el «0» es parte del «10»
# la tolerancia de un ángulo lleva grados o minutos («30° ±0.5°», «45° ±30'»)
_DESV = rf"{NUM}(?:\s*°(?:\s*\d+(?:\.\d+)?')?|')?"
_DESVIOS = (rf"(?P<s1>[+\-])\s*(?P<t1>{_DESV})(?![\d.])\s*/?\s*(?:(?P<s2>[+\-])\s*(?P<t2>{_DESV})|(?<=[\s/])(?P<z2>{_CERO}°?))"
            rf"|(?<=[\s(])(?P<z1>{_CERO}°?)\s*/?\s*(?P<s3>[+\-])\s*(?P<t3>{_DESV})")
# un solo texto (PDF o escaneo): «2X ⌀12 ±0.1», «R5», «45°», «⌀25 +0.2/-0.1», cotas límite en un renglón
# («15.00/15.50», «125.000\125.050», «1.250-1.255») y la unidad escrita con su equivalente entre corchetes
# («145.00mm [5.71]»)
_COTA = (rf"^(?:(?P<cant>\d+)\s*[X×]\s+)?(?P<pre>[⌴⌵][⌀Ø]|S⌀|SØ|SR|Ø|⌀|R|□)?\s*(?P<val>{PIES}|{NUM}(?:\s*°(?:\s*\d+')?)?)"
         rf"(?:\s*[/\\]\s*(?P<lim>{NUM})|-(?P<lim_guion>\d*\.\d+))?(?:\s*(?P<ajuste>{AJUSTE}))?"
         rf"(?:\s*(?P<par>\()?\s*(?:(?P<pm>±|\+/-)\s*(?P<tol>{_DESV})|{_DESVIOS})\s*(?(par)\)))?"
         # «IN» solo es unidad pegada al valor o al final («⌀3.000In»), no la palabra de «IN LINE»
         r"(?:(?P<unidad>MM|IN|\")|\s+(?P<unidad_mm>MM)\b|\s+(?P<unidad_in>IN|\")(?=\s*(?:\[|$)))?"
         rf"(?:\s*\[\s*(?P<alt>{NUM})\s*(?:MM|IN|\")?\s*\])?")
# las notas cortas en inglés o en español, con tilde o sin ella («MIN.», «MÍN.», «TIP.», «TÍP.»)
RE_COTA_TEXTO = re.compile(_COTA + r"\s*(?P<resto>(?:\(?REF\.?\)?|TYP\.?|T[IÍ]P\.?|M[IÍ]N\.?|M[AÁ]X\.?)?)$", re.I)
RE_COTA_NOTAS = re.compile(_COTA + _NOTAS, re.I)
# cota escrita con la variable de una tabla del plano («L1 - 80.00 REF»): el valor sale de la tabla. El signo va entre
# espacios y el número lleva decimales o dos cifras: «B-4» es una referencia de zona, no una cota
RE_EXPRESION = re.compile(r"^(?P<val>[A-Z]\d{0,2}\s+[-+]\s+(?:\d*\.\d+|\d{2,})|\"[A-Z]\d{0,2}\")\s*"
                          r"(?P<resto>\(?REF\.?\)?|TYP\.?|T[IÍ]P\.?|M[IÍ]N\.?|M[AÁ]X\.?)?$")  # también la variable sola: «"A"»
# cantidad escrita con una palabra antes de la cota: «4 AGUJEROS ⌀12 PASANTES», «(6) HOLES ⌀.500 THRU»
CANTIDAD_PALABRA = re.compile(r"^\(?(?P<cant>\d+)\)?\s*(?P<palabra>AGUJEROS?|TALADROS?|ROSCAS?|HOLES?)\b[\s,:]*(?P<resto>.+)$",
                              re.I)
# cantidad y ángulo («4X 90°», «8X 45° TYP»: el «X» de las repeticiones va pegado a la cantidad y seguido de un
# espacio), no un chaflán («2 X 45°», «1X45°», «2X 45° CHAMFER»)
CANTIDAD_ANGULO = re.compile(r"^(?P<cant>\d+)[X×]\s+\d+(?:\.\d+)?\s*°(?:\s*\d+')?(?P<resto>\s.*)?$", re.I)
# cota de referencia entre paréntesis (ASME Y14.5 §4.4.6): «(25)», «(⌀1.250)»; no «(=90°)», el total de una repetida
REFERENCIA = re.compile(r"^\(\s*(?P<dentro>[^()=]+?)\s*\)$")
# cota de nivel (marca de elevación) con su valor en metros: «EL 28.7», «EL -3.20», «EL 28.7M», «NIV. +3.50», «N.P.T. +0.15».
# La palabra completa («ELEVATION 28.7M UPPER WS BASIN») es un rótulo, no una marca. Sin decimales ni signo («EL 5») no
# se toma: en español puede ser el artículo de una frase
NIVEL = re.compile(r"^(?P<pre>EL|ELEV|NIV|N\.\s?P\.\s?T)\.?\s*(?P<val>[+\-−±]?\s*\d+\.\d+|[+\-−±]\s*\d+)\s*(?P<unidad>MTS?\.?|M)?$",
                   re.I)
# el OCR pierde a veces el punto decimal de una marca de nivel: «EL -11 55» es EL -11.55 (un nivel no lleva fracciones)
NIVEL_SIN_PUNTO = re.compile(r"^((?:EL|ELEV|NIV)\.?\s*[+\-−±]?\s*\d+)\s(\d{1,3}\s*(?:M|MTS?\.?)?)$", re.I)
# el «]» que cierra el equivalente en la otra unidad leído por el OCR como «1», «l» o «|»: «68.58mm [2.701» es [2.70]
CORCHETE_OCR = re.compile(r"\[\s*(\d*\.\d+?|\d+?)[1lI|](?=\s|$)(?![^\[]*\])")


def numero(valor):
    """Valor numérico de «9 7/16», «1/2», «.500», «45°» o «30°15'». None si no es número."""
    t = (valor or "").strip().replace('"', "").lstrip("+±").strip()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*°(?:\s*(\d+)')?", t)
    if m:
        return float(m.group(1)) + (int(m.group(2)) / 60 if m.group(2) else 0)
    m = re.fullmatch(r"(\d+)'(?:\s*-?\s*(.+))?", t)
    if m:  # pies y pulgadas: el valor en pulgadas («5'-2 1/4"» → 62.25)
        pulgadas = numero(m.group(2)) if m.group(2) else 0.0
        return None if pulgadas is None else 12 * int(m.group(1)) + pulgadas
    try:
        m = re.fullmatch(r"(\d+)\s+(\d+)/(\d+)", t)
        if m:
            return float(int(m.group(1)) + Fraction(int(m.group(2)), int(m.group(3))))
        m = re.fullmatch(r"(\d+)/(\d+)", t)
        if m:
            return float(Fraction(int(m.group(1)), int(m.group(2))))
        return float(t) if re.fullmatch(r"\d*\.?\d+", t) else None
    except (ValueError, ZeroDivisionError):
        return None


def denominador(valor):
    # «1 1/2"»: la marca de pulgadas escrita con el valor (Inventor) no cambia la fracción ni su precisión
    m = re.search(r"/(\d+)\s*\"?\s*$", (valor or "").strip())
    return int(m.group(1)) if m else 0


def decimales(valor):
    m = re.search(r"\.(\d+)", valor or "")
    return len(m.group(1)) if m else 0


def precision(valor, denominador_hoja=0):
    """Media unidad del último dígito escrito: «2.500» → 0.0005; «17 1/2» con fracciones de 1/16 → 1/32."""
    den = denominador(valor)
    if den or (denominador_hoja and "." not in valor):
        base = max(den, denominador_hoja, 16)
        return 0.5 / base
    d = decimales(valor)
    return 0.5 * 10 ** -d if d else 0.5


# ------------------------------------------------------------------ lectura
def _ejes(textos, hoja_mm):
    """Posición de cada texto en los ejes de la cota (u a lo largo del texto, v hacia el renglón siguiente), en mm."""
    W, H = hoja_mm
    rot = next((t.rotacion for t in textos if RE_NUMERO.fullmatch(t.texto.strip())), textos[0].rotacion if textos else 0)
    a = math.radians(rot or 0)
    cos, sen = math.cos(a), math.sin(a)
    salida = {}
    for t in textos:
        esquinas = [(x * W, y * H) for x in (t.caja[0], t.caja[2]) for y in (t.caja[1], t.caja[3])]
        us = [x * cos - y * sen for x, y in esquinas]
        vs = [x * sen + y * cos for x, y in esquinas]
        alto = t.altura_mm or (max(vs) - min(vs))
        u0, u1 = min(us), max(us)
        c, s = abs(math.cos(math.radians(t.rotacion or 0))), abs(math.sin(math.radians(t.rotacion or 0)))
        if c > 0.02 and s > 0.02 and t.altura_mm:  # inclinado: la caja abarca el renglón girado; se usa su largo real
            grueso = 1.38 * t.altura_mm
            ancho, alto_caja = esquinas[3][0] - esquinas[0][0], esquinas[3][1] - esquinas[0][1]
            largo = max(grueso, (ancho - grueso * s) / c if c >= s else (alto_caja - grueso * c) / s)
            uc = (u0 + u1) / 2
            u0, u1 = uc - largo / 2, uc + largo / 2
        salida[id(t)] = {"u0": u0, "u1": u1, "v": (min(vs) + max(vs)) / 2, "h": max(0.3, alto)}
    return salida


def _signo(n, textos, ej):
    s = n.texto.strip()
    if s[:1] in "+-±−":
        return "-" if s[0] == "−" else s[0]
    a = ej[id(n)]
    for t in textos:
        if t.texto.strip() in SIGNOS and t is not n:
            b = ej[id(t)]
            if a["u0"] - 1.3 * a["h"] <= b["u1"] <= a["u0"] + 0.3 * a["h"] and abs(b["v"] - a["v"]) < 0.6 * a["h"]:
                return "-" if t.texto.strip() == "−" else ("±" if t.texto.strip() == "+/-" else t.texto.strip())
    return ""


def _sin_prefijo(s):
    """«20X ⌀.781» → «.781»: cantidad y prefijo escritos en el mismo texto que el valor (PDF)."""
    return re.sub(r"^(?:\d+\s*[X×]\s+)?(?:⌴⌀|⌵⌀|S⌀|SØ|SR|Ø|⌀|R|↧|⌴|⌵)?\s*", "", s.strip())


def _sin_signo(t):
    return t.texto.strip().lstrip("+-±−").strip()


def _desviacion(n, textos, ej, omision):
    """Desviación apilada con su signo; sin signo escrito se toma el de su lugar (+ arriba, − abajo), salvo la nula en
    mm, que se escribe «0» sin signo (ASME Y14.5 §5.3.1) y queda así."""
    signo = _signo(n, textos, ej)
    if not signo and re.fullmatch(r"0(?:\.0+)?", _sin_signo(n)):
        return _sin_signo(n)
    return (signo or omision) + _sin_signo(n)


def armar(tipo, textos, caja, ident="", hoja_mm=(1000.0, 1000.0), flechas=None):
    """Cota a partir de los textos de un objeto (o de un solo texto). Devuelve el diccionario de la cota."""
    textos = [t for t in textos if t.texto.strip()]
    if len(textos) == 1 and not textos[0].grupo:
        simple = de_texto(textos[0], tipo, caja, ident)
        if simple:
            return simple
    ej = _ejes(textos, hoja_mm)
    numeros = [t for t in textos if RE_NUMERO.fullmatch(_sin_prefijo(t.texto)) and t.texto.strip() not in SIGNOS]

    def alineados(a, b, h):  # a la izquierda, al centro o a la derecha (dos límites de anchos distintos)
        return min(abs(a["u0"] - b["u0"]), abs(a["u1"] - b["u1"]), abs(a["u0"] + a["u1"] - b["u0"] - b["u1"]) / 2) < 0.6 * h

    def apilado(n):
        a = ej[id(n)]
        return any(m is not n and alineados(ej[id(m)], a, a["h"]) and 0.5 * a["h"] < abs(ej[id(m)]["v"] - a["v"])
                   < 1.8 * a["h"] for m in numeros)

    libres = [n for n in numeros if not _signo(n, textos, ej) and not apilado(n)]
    limites = None
    if libres:
        principal = max(libres, key=lambda t: (round(ej[id(t)]["h"], 1), -ej[id(t)]["u0"]))
    else:
        pares = [n for n in numeros if apilado(n) and not _signo(n, textos, ej)]
        if len(pares) >= 2:
            arriba, abajo = sorted(pares, key=lambda t: ej[id(t)]["v"])[:2]
            principal, limites = arriba, (arriba, abajo)
        else:
            principal = numeros[0] if numeros else None
    p = ej[id(principal)] if principal else None
    tol_sup = tol_inf = ""
    tols = []
    if principal and not limites:
        tols = [n for n in numeros if n is not principal and ej[id(n)]["u0"] >= p["u1"] - 0.5 * p["h"]
                and abs(ej[id(n)]["v"] - p["v"]) < 1.3 * p["h"] and (_signo(n, textos, ej) or apilado(n))]
        if len(tols) >= 2:
            arriba, abajo = sorted(tols, key=lambda t: ej[id(t)]["v"])[:2]
            tols = [arriba, abajo]
            tol_sup = _desviacion(arriba, textos, ej, "+")
            tol_inf = _desviacion(abajo, textos, ej, "-")
        elif len(tols) == 1:
            tol_sup = (_signo(tols[0], textos, ej) or "±") + _sin_signo(tols[0])
    usados = {id(x) for x in tols} | ({id(limites[1])} if limites else set())  # el principal escribe los dos límites
    signos = [t for t in textos if t.texto.strip() in SIGNOS]
    prefijo = ""
    pegados = set()  # prefijos («⌀») escritos aparte, junto al valor; a media altura si la cota es límite
    if principal:
        pegados = {id(t) for t in textos if t.texto.strip() in PREFIJOS + ("⌴⌀", "⌵⌀")
                   and ej[id(t)]["u1"] <= p["u0"] + 0.6 * p["h"] and abs(ej[id(t)]["v"] - p["v"]) < 0.8 * p["h"]}
        prefijo = "".join(t.texto.strip() for t in textos if id(t) in pegados)
    valor = principal.texto.strip() if principal else ""
    valor = re.sub(r"^\d+\s*[X×]\s+", "", valor)  # «20X ⌀.781» en un solo texto (PDF)
    m = re.match(r"^(⌴⌀|⌵⌀|S⌀|SØ|SR|Ø|⌀|R|↧|⌴|⌵)\s*(?=\d|\.)", valor)
    if m and tipo not in ("chaflan",):
        prefijo, valor = prefijo or m.group(1), valor[m.end():]
    unidad = "in" if re.search(r"\d\s*\"$", valor) or re.match(PIES, valor) else ""
    if unidad and valor.endswith('"') and "'" not in valor:
        # «1 1/2"»: la marca de pulgadas es la unidad, como en de_texto; el valor es el número. En pies y pulgadas
        # («5'-2 1/4"») el valor queda como está escrito, también como en de_texto
        valor = valor[:-1].rstrip()
    cantidad, rosca = "", ""
    for t in textos:
        mc = RE_CANTIDAD.match(t.texto.strip())
        if mc and not cantidad:
            cantidad = mc.group(1)
        mr = RE_ROSCA.search(t.texto)
        if mr and not rosca:
            rosca = mr.group(0).strip()
    if not principal and rosca:
        valor = rosca
    # texto completo en orden de lectura, con las tolerancias juntas después del valor
    tolerancia = f"{tol_sup}/{tol_inf}" if tol_inf else tol_sup
    piezas = []
    # renglón de cada texto respecto del valor principal (el «⌀» que está medio renglón más arriba va antes del valor)
    ref_v, ref_h = (p["v"], p["h"]) if p else (0.0, 1.0)

    def renglon(t):
        return 0 if id(t) in pegados else round((ej[id(t)]["v"] - ref_v) / (1.2 * ref_h))

    for t in sorted([t for t in textos if id(t) not in usados and t not in signos], key=lambda t: (renglon(t), ej[id(t)]["u0"])):
        s = t.texto.strip()
        if t is principal:
            # cota límite: los dos valores en el orden en que se leen (arriba primero), como están impresos
            s = (f"{limites[0].texto.strip()} {limites[1].texto.strip()}" if limites else s) + (f" {tolerancia}" if tolerancia else "")
        if piezas and piezas[-1] in PREFIJOS and re.match(r"[\d.]", s):
            piezas[-1] += s
            continue
        piezas.append(s)
    texto = re.sub(r"(?<=[⌀Ø↧⌴⌵□])\s+(?=[\d.])", "", " ".join(piezas))
    texto = re.sub(r"(?<=[⌴⌵])\s+(?=[⌀Ø])", "", texto)
    texto = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", texto))
    otros = [t.texto.strip() for t in textos if t is not principal and id(t) not in usados and t not in signos
             and t.texto.strip() not in PREFIJOS]
    c = _cota(ident, tipo, valor, prefijo, tol_sup, tol_inf, cantidad, otros, texto, caja,
              max((t.altura_mm for t in textos), default=0), rosca=rosca, flechas=flechas,
              limites=(limites[0].texto.strip(), limites[1].texto.strip()) if limites else None)
    if unidad:
        c["unidad"] = unidad
    return c


def de_texto(t, tipo="cota", caja=None, ident="", notas=False):
    """Cota escrita en un solo texto (PDF o escaneo). None si el texto no tiene forma de cota.

    Con notas=True se aceptan palabras después del valor («25.0 MAX. ADJUSTMENT», «3.0 X 45° CHAMFER TYP»): van en
    «otros». Quien llama decide si ese texto es una cota o un renglón de una nota (acotado.py). Lo que sigue al valor
    tiene que tener letras o números: «341 ' /» es ruido del OCR, no una cota con su nota.
    La coma decimal («⌀12,7») se lee como punto en el valor y el texto queda como está escrito; leída por el OCR, la
    coma es casi siempre el punto mal leído y se corrige también en el texto. «1,500» no se lee: puede ser 1.5 o 1500."""
    escrito = t.texto.strip()
    lectura, comas = _coma_decimal(escrito)
    if lectura is None:
        return None
    if not comas:
        return _de_texto(t, tipo, caja, ident, notas)
    c = _de_texto(type(t)(texto=lectura, caja=t.caja, altura_mm=t.altura_mm, origen=t.origen), tipo, caja, ident, notas)
    if c and t.origen == "ocr":
        c["corregida"] = True
    elif c:
        for punto, coma in comas:  # el texto como está escrito
            c["texto"] = c["texto"].replace(punto, coma, 1)
        c["coma_decimal"] = True
    return c


def _coma_decimal(s):
    """(texto con punto decimal, [(«12.7», «12,7»)]) o (None, []) si una coma separa grupos de tres cifras («1,500»)."""
    comas = []

    def cambio(m):
        if len(m.group(2)) == 3 and m.group(1) != "0":
            return m.group(0)
        comas.append((f"{m.group(1)}.{m.group(2)}", m.group(0)))
        return comas[-1][0]

    lectura = re.sub(r"(?<![\d.,])(\d+),(\d+)(?![\d.,])", cambio, s)
    if re.search(r"\d,\d", lectura):
        return None, []
    return lectura, comas


def _de_texto(t, tipo="cota", caja=None, ident="", notas=False):
    s = re.sub(r"([⌴⌵])\s+(?=[⌀Ø])", r"\1", t.texto.strip())  # «⌴ ⌀1 1/2»: los dos símbolos van juntos
    if t.origen == "ocr":  # confusiones del OCR que se corrigen antes de leer: el punto de un nivel y el «]» final
        corregido = _corchete_ocr(NIVEL_SIN_PUNTO.sub(r"\1.\2", s))
        if corregido != s:
            c = _de_texto(type(t)(texto=corregido, caja=t.caja, altura_mm=t.altura_mm, origen=t.origen), tipo, caja, ident, notas)
            if c:
                c["corregida"] = True
            return c
    m = NIVEL.match(s)
    if m:  # marca de nivel: el valor con su signo, en metros (las reglas de formato en mm no se le aplican)
        valor = re.sub(r"\s+", "", m.group("val")).replace("−", "-")
        c = _cota(ident, "cota_nivel", valor, "", "", "", "", [m.group("unidad")] if m.group("unidad") else [], s,
                  caja or t.caja, t.altura_mm)
        c.update(numero=float(valor.lstrip("+±")), nivel=True)
        if m.group("unidad"):
            c["unidad"] = "m"
        return c
    m = REFERENCIA.match(s)
    if m:  # «(25)»: cota de referencia; «(2)» solo es más bien una cantidad o un número de nota
        c = _de_texto(type(t)(texto=m.group("dentro"), caja=t.caja, altura_mm=t.altura_mm, origen=t.origen), tipo, caja, ident)
        if not c or re.fullmatch(r"\d", c["valor"]) and not (c["prefijo"] or c["cantidad"] or c["tol_sup"]):
            return None
        c.update(texto=s, referencia=True, caja=caja or t.caja)
        return c
    m = CANTIDAD_PALABRA.match(s) if notas else None
    if m:  # «4 AGUJEROS ⌀12 PASANTES»: la cota es lo que sigue, con su cantidad
        c = de_texto(type(t)(texto=m.group("resto"), caja=t.caja, altura_mm=t.altura_mm, origen=t.origen), tipo, caja,
                     ident, notas=True)
        if not c or c["cantidad"] or not c["prefijo"]:
            return None  # sin «⌀» o «R» después de la palabra es un renglón de nota («4 HOLES 12 MM APART»)
        c.update(cantidad=m.group("cant"), texto=s, caja=caja or t.caja)
        c["otros"].insert(0, m.group("palabra"))
        return c
    escrito = s
    if t.origen == "ocr":  # el «°» de un chaflán leído como cero: «1/8 x 450» es 1/8 X 45°, «1/16 x 650» es 1/16 X 65°. Si
        # el primer número es entero puede ser una cantidad («2 X 100», «4 X 300» son repeticiones): ahí solo 45°
        m = re.match(r"^((?:\d+\s*[X×]\s+)?(" + NUM + r")\s*[X×]\s*)([1-8]\d)0$", s, re.I)
        if m and (m.group(3) == "45" or not m.group(2).isdigit()):
            s = m.group(1) + m.group(3) + "°"
    m = CANTIDAD_ANGULO.match(s)
    repetido = bool(m) and int(m.group("cant")) > 1 and not re.search(r"CHAM|CHAF", m.group("resto") or "", re.I)
    m = None if repetido else CHAFLAN.match(s) or (CHAFLAN_NOTAS.match(s) if notas else None)
    if m and not _resto_valido(m):
        return None
    if m:  # «1/16 X 45°», «2X 1/8 X 45°»
        resto = m.groupdict().get("resto")
        return _cota(ident, "chaflan", f"{m.group('val')} X {m.group('ang')}°", "", "", "", m.group("cant") or "",
                     [resto] if resto else [], s, caja or t.caja, t.altura_mm, corregida=s != escrito)
    s = escrito
    m = CHAFLAN_C.match(s) if notas else None
    if m and not _resto_valido(m):
        return None
    if m:  # «C3.0 TYP»: chaflán de 3.0 a 45°
        return _cota(ident, "chaflan", f"{m.group('val')} X 45°", "C", "", "", m.group("cant") or "",
                     [m.group("resto")] if m.group("resto") else [], s, caja or t.caja, t.altura_mm)
    m = RADIO_SIN_VALOR.match(s)
    if m:  # «16X R»: radio sin valor numérico
        return _cota(ident, "cota_radio", "", m.group("pre").upper(), "", "", m.group("cant"), [], s, caja or t.caja, t.altura_mm)
    s = leido = re.sub(r"^(\d+) X ", r"\1X ", s)  # «2 X ⌀12»: la cantidad; en «⌵⌀20 X 90°» la «X» es de la nota
    if t.origen == "ocr":  # el OCR lee ⌀ como «@», «ø», «0» («01 1/2», «0130»: un valor no empieza con cero y otra
        # cifra) o comillas («"85 7/8»: la marca de pulgadas va después del valor, nunca antes), la «x» de la cantidad en
        # minúscula, la R de un radio seguida de una I en lugar del 1 («RI/4», «RI 1/8»), ° como «o», «º», «*» o «'», y
        # la nota «TYP.» al final como «WP.» (la T y la Y juntas parecen una W)
        s = leido = re.sub(r"^(\d+)x\s+", r"\1X ", s)  # no es una corrección de símbolo: la cota no queda con dudas
        s = re.sub(r"^(\d+X\s+)?(?:[@øΦφ\"]\s*(?=\d|\.)|0(?=[1-9]))", lambda m: (m.group(1) or "") + "⌀", s)
        s = re.sub(r"^(\d+X\s+)?(S?R)[Il|](?=\s*\d|/)", r"\1\g<2>1", s)
        s = re.sub(r"^(\d{1,3}(?:\.\d+)?)\s*[oº*']$", r"\1°", s)
        s = re.sub(r"(?<=[\d\"])\s+[Ww]\s?[Pp]\.?$", " TYP.", s)
    m = RE_COTA_TEXTO.match(s) or (RE_COTA_NOTAS.match(s) if notas else None)
    e = RE_EXPRESION.match(s) if notas and not m else None
    if e:  # «L1 - 80.00 REF»: sin valor numérico propio
        return _cota(ident, "cota", e.group("val"), "", "", "", "", [e.group("resto")] if e.group("resto") else [], s,
                     caja or t.caja, t.altura_mm)
    if not m or not _resto_valido(m):
        return None
    valor = m.group("val").strip()
    if "/" in valor and numero(valor) is None:
        return None  # «4/0» de un símbolo de soldadura
    if any(re.match(r"0\d", m.group(k) or "") for k in ("tol", "t1", "t2", "t3")):
        return None  # «2011-09-08»: una fecha, no una cota con desviaciones «-09» y «-08»
    tol_sup = tol_inf = ""
    if m.group("tol"):
        tol_sup = "±" + m.group("tol")
    elif m.group("t1"):  # la desviación nula sin signo queda como está escrita («+0.2/0»)
        tol_sup, tol_inf = m.group("s1") + m.group("t1"), (m.group("s2") or "") + (m.group("t2") or m.group("z2"))
    elif m.group("t3"):  # «0/-0.02»
        tol_sup, tol_inf = m.group("z1"), m.group("s3") + m.group("t3")
    prefijo = (m.group("pre") or "").replace("Ø", "⌀")
    tipo_c = tipo if tipo != "cota" else ("cota_diametro" if "⌀" in prefijo else "cota_radio" if prefijo in ("R", "SR")
                                          else "cota_angular" if "°" in valor else "cota")
    ajuste = m.group("ajuste") if m.group("ajuste") and "°" not in valor else ""
    if m.group("ajuste") and not ajuste:
        return None  # «45° C2»: un ángulo no lleva clase de ajuste
    if ajuste.startswith("M") and "⌀" not in prefijo:
        return None  # «4 M6»: sin «⌀» es la cantidad y una rosca métrica (nota de agujero), no el ajuste M6
    unidad = m.group("unidad") or m.group("unidad_mm") or m.group("unidad_in")
    otros = [x for x in (unidad, f"[{m.group('alt')}]" if m.group("alt") else "", m.group("resto")) if x]
    # cota límite en un renglón («15.00/15.50»): los dos valores en el orden escrito; dos números muy distintos o una
    # fracción con otro número («12/03/2010») no son los límites de una medida
    limite = m.group("lim") or m.group("lim_guion")
    limites = (valor, limite.strip()) if limite else None
    if limites and not _limites_verosimiles(*limites):
        return None
    if m.group("lim_guion") and decimales(valor) != decimales(limite):
        return None  # con guion solo dos límites con los mismos decimales («1.250-1.255»), no «25-0.5»
    c = _cota(ident, tipo_c, valor, prefijo, tol_sup, tol_inf, m.group("cant") or "", otros, s, caja or t.caja,
              t.altura_mm, limites=limites, corregida=s != leido)  # solo los símbolos que corrigió la lectura del OCR
    if limites:
        c["limites_en_renglon"] = True
    if unidad:
        c["unidad"] = "mm" if unidad.upper() == "MM" else "in"
    elif re.match(PIES, valor):  # «5'-2 1/4"»: pies y pulgadas
        c["unidad"] = "in"
    if ajuste:
        c["ajuste"] = re.sub(r"\s+", "", ajuste)
    return c


def _corchete_ocr(s):
    """«68.58mm [2.701» → «68.58mm [2.70]»: el «]» que cierra el equivalente, leído por el OCR como «1», «l», «I» o
    «|». Un «1» puede ser también la última cifra con el «]» perdido («145.00mm [5.71»): si el valor principal trae su
    unidad, se corrige solo si así el equivalente queda más cerca de la conversión (145.00 mm son 5.709 in)."""
    m = CORCHETE_OCR.search(s)
    if not m:
        return s
    corregido = s[:m.start()] + f"[{m.group(1)}]" + s[m.end():]
    p = re.search(rf"({NUM})\s*(MM|IN|\")\s*\[$", s[:m.start() + 1], re.I)
    if m.group(0)[-1] != "1" or not p or numero(p.group(1)) is None:
        return corregido
    equivalente = numero(p.group(1)) / 25.4 if p.group(2).upper() == "MM" else numero(p.group(1)) * 25.4
    con, sin = numero(m.group(1)), numero(m.group(1) + "1")
    if con is None or sin is None:
        return corregido
    return corregido if abs(con - equivalente) <= abs(sin - equivalente) else s


def _limites_verosimiles(a, b):
    """Los dos límites de una cota escritos en un renglón son decimales y difieren poco (la tolerancia)."""
    x, y = numero(a), numero(b)
    if "/" in a or "/" in b or x is None or y is None or not max(x, y):
        return False
    return abs(x - y) <= 0.2 * max(x, y)


def _resto_valido(m):
    """Lo que sigue al valor («CHAMFER TYP», «@», «[5.71]») tiene letras, números o un símbolo con sentido; solo
    rayas, comillas y barras («' /») son ruido del OCR. «1 : 5» es una escala, no una cota con su nota."""
    resto = m.groupdict().get("resto")
    if resto and re.match(r":\s*\d", resto):
        return False
    return not resto or bool(re.search(r"[A-Za-z0-9ÁÉÍÓÚÑáéíóúñ@&#%(\[⌀Ø±°]", resto))


def _cota(ident, tipo, valor, prefijo, tol_sup, tol_inf, cantidad, otros, texto, caja, altura_mm, rosca="", flechas=None,
          limites=None, corregida=False):
    return {"id": ident, "tipo": tipo, "valor": valor, "numero": numero(valor), "prefijo": prefijo, "tol_sup": tol_sup,
            "tol_inf": tol_inf, "limites": list(limites) if limites else None, "cantidad": cantidad, "rosca": rosca,
            "otros": otros, "texto": texto, "caja": caja, "altura_mm": altura_mm,
            "referencia": bool(re.match(r"^\(.*\)$", texto.strip())) or bool(re.search(r"\bREF\b", texto.upper())),
            "flechas": [list(p) for p in flechas] if flechas else [], "corregida": corregida}


# ------------------------------------------------------------------ comparación con lo dibujado (.idw)
def _distancia_caja(caja, x, y, W, H):
    dx = max(caja[0] - x, 0, x - caja[2]) * W
    dy = max(caja[1] - y, 0, y - caja[3]) * H
    return math.hypot(dx, dy)


def medir(hoja, unidades=None):
    """Compara cada cota lineal o de diámetro de un .idw con la distancia entre sus puntas de flecha a la escala de
    la vista. Completa c["geometria"] y devuelve las unidades que explican lo dibujado («in», «mm» o None)."""
    W, H = hoja.ancho_mm or 0, hoja.alto_mm or 0
    vistas = [v for v in hoja.vistas if v.get("escala") and v.get("caja") and not v.get("fuera")]
    if not W or not vistas:
        return None
    den = max((denominador(c["valor"]) for c in hoja.cotas), default=0)
    medibles = []
    for c in hoja.cotas:
        if c["tipo"] not in ("cota_lineal", "cota_diametro") or c.get("numero") is None or "°" in c["valor"]:
            c["geometria"] = {"estado": "no_medible", "motivo": "radio, ángulo o nota" if c["tipo"] not in ("cota_lineal", "cota_diametro")
                              else "sin valor numérico"}
            continue
        if c.get("fuera"):
            c["geometria"] = {"estado": "no_medible", "motivo": "la cota está fuera de la hoja"}
            continue
        if len(c.get("flechas") or []) != 2:
            c["geometria"] = {"estado": "no_medible", "motivo": "la cota no tiene dos flechas"}
            continue
        (x0, y0), (x1, y1) = c["flechas"]
        largo = math.hypot((x1 - x0) * W, (y1 - y0) * H)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        orden = sorted(vistas, key=lambda v: _distancia_caja(v["caja"], mx, my, W, H))
        cercanas = [v for v in orden if _distancia_caja(v["caja"], mx, my, W, H) <= 50] or orden[:1]
        medibles.append((c, largo, cercanas))
    if not medibles:
        return None

    def valor_dibujado(largo, v, u):
        return largo / v["escala"] / (25.4 if u == "in" else 1.0)

    def coincide(c, largo, v, u):
        tol = precision(c["valor"], den) + 0.002 * c["numero"] + 1e-3
        return abs(valor_dibujado(largo, v, u) - c["numero"]) <= tol

    aciertos = {u: sum(1 for c, largo, vs in medibles if any(coincide(c, largo, v, u) for v in vs)) for u in ("in", "mm")}
    unidad = unidades if unidades in aciertos else max(aciertos, key=aciertos.get)
    if not unidades and aciertos[unidad] < 0.5 * len(medibles):
        unidad = None
    for c, largo, vs in medibles:
        if not unidad:
            c["geometria"] = {"estado": "no_medible", "motivo": "no se determinaron las unidades del plano"}
            continue
        v = next((v for v in vs if coincide(c, largo, v, unidad)), None)
        if v:
            c["geometria"] = {"estado": "coincide", "vista": v.get("nombre", ""), "escala": v["escala"],
                              "medido": round(valor_dibujado(largo, v, unidad), 4), "unidad": unidad}
        else:
            v = vs[0]
            medido = valor_dibujado(largo, v, unidad)
            c["geometria"] = {"estado": "distinta", "vista": v.get("nombre", ""), "escala": v["escala"],
                              "medido": round(medido, 4), "unidad": unidad, "diferencia": round(medido - c["numero"], 4)}
    return max(aciertos, key=aciertos.get) if max(aciertos.values()) >= 0.5 * len(medibles) else None


def formato_medido(c):
    """«1.250» con los decimales del valor escrito (o fracción de 1/64 si la cota está en fracciones)."""
    g = c.get("geometria") or {}
    if "medido" not in g:
        return ""
    if "/" in c["valor"] or (c["valor"].isdigit() and denominador(c["valor"]) == 0 and g.get("unidad") == "in"):
        f = Fraction(g["medido"]).limit_denominator(64)
        entero, resto = divmod(f, 1)
        return (f"{entero} " if entero else "") + (f"{resto.numerator}/{resto.denominator}" if resto else "") or "0"
    return f"{g['medido']:.{max(decimales(c['valor']), 1)}f}"


# ------------------------------------------------------------------ comprobaciones de cada cota
def revisar(c, unidades=None):
    """Comprobaciones de una cota: [(nombre, estado, detalle, código)] con estado «Correcto», «Revisar» o «No verificable»."""
    salida = []
    v = c["valor"].strip()
    if c.get("nivel"):  # en metros: el formato de las cotas en mm o en pulgadas no se le aplica
        return [("Nivel", "No verificable", f"«{c['texto']}»: cota de nivel en metros; no se revisa con el formato de las "
                 "cotas en mm o pulgadas", "")]
    es_numero = c.get("numero") is not None
    if es_numero and "°" not in v and "/" not in v and not c.get("rosca"):
        # en una cota límite los dos valores llevan los mismos decimales, con ceros si hace falta (§5.3.1): «90.000 89.850»
        limite = bool(c.get("limites"))
        if unidades == "mm":
            if re.fullmatch(r"\.\d+", v):
                salida.append(("Formato", "Revisar", f"«{v}»: en mm lleva cero antes del punto (0{v})", "E-04"))
            elif re.fullmatch(r"\d+\.0+", v) and not limite:
                salida.append(("Formato", "Revisar", f"«{v}»: un entero en mm se escribe sin punto ni ceros", "E-04"))
            elif re.fullmatch(r"\d+\.\d*[1-9]0+", v) and not c["tol_sup"] and not limite:
                salida.append(("Formato", "Revisar", f"«{v}»: sobran ceros a la derecha", "E-04"))
            else:
                salida.append(("Formato", "Correcto", "formato métrico", "E-04"))
        elif unidades == "in":
            if re.fullmatch(r"0\.\d+", v):
                salida.append(("Formato", "Revisar", f"«{v}»: en pulgadas se escribe sin cero ({v[1:]})", "E-05"))
            else:
                salida.append(("Formato", "Correcto", "formato en pulgadas", "E-05"))
    tols = [x for x in (c["tol_sup"], c["tol_inf"]) if x]
    if c.get("limites"):
        sup, inf = (numero(x) for x in c["limites"])
        if sup is not None and inf is not None and sup < inf and not c.get("limites_en_renglon"):
            salida.append(("Tolerancia", "Revisar", f"cota límite {c['limites'][0]}/{c['limites'][1]}: el límite superior va arriba",
                           "F-04" if unidades == "mm" else "F-05"))
        elif decimales(c["limites"][0]) != decimales(c["limites"][1]):
            salida.append(("Tolerancia", "Revisar", "los dos límites deben tener los mismos decimales", "F-05"))
        else:
            salida.append(("Tolerancia", "Correcto", f"cota límite {c['limites'][0]}/{c['limites'][1]}", "F-05"))
    elif tols and "/" not in v:
        problema = ""
        if unidades == "in":
            if any(decimales(t) != decimales(v) and not re.fullmatch(r"[+\-±]?0", t) for t in tols):
                problema = "en pulgadas la tolerancia lleva los mismos decimales que la cota (§5.3.2)"
            elif any(re.fullmatch(r"[+\-]?0", t) for t in tols):
                problema = "en pulgadas el cero de una tolerancia unilateral lleva signo y decimales (+.000)"
        elif unidades == "mm":
            if any(re.fullmatch(r"[+\-]0(\.0+)?", t) for t in tols):
                problema = "en mm la tolerancia unilateral nula se escribe «0» sin signo (§5.3.1)"
            elif (len(tols) == 2 and not any(re.fullmatch(r"0(\.0+)?", t) for t in tols)
                  and decimales(tols[0]) != decimales(tols[1])):  # la nula «0» no lleva decimales
                problema = "en mm las dos tolerancias llevan los mismos decimales (§5.3.1)"
        if len(tols) == 2 and not problema:
            a, b = numero(tols[0]), numero(tols[1])
            sa, sb = tols[0][0], tols[1][0]
            if a is not None and b is not None and (sa if sa in "+-" else "+") == "-" and (sb if sb in "+-" else "-") == "+":
                problema = "la tolerancia superior va arriba (+) y la inferior abajo (−)"
        codigo = "F-05" if unidades == "in" else "F-04"
        salida.append(("Tolerancia", "Revisar" if problema else "Correcto",
                       problema or f"{'/'.join(tols)} con el formato de {'pulgadas' if unidades == 'in' else 'mm'}"
                       if unidades else "/".join(tols), codigo))
    if c["tipo"] == "cota_diametro" and not c.get("rosca") and not re.search(r"[Ø⌀]", c["prefijo"] + c["texto"]):
        salida.append(("Símbolo", "Revisar", "diámetro sin el símbolo ⌀", "E-12"))
    if c["tipo"] == "cota_radio":
        con_r = "R" in c["prefijo"] or re.search(r"(?<![A-Z])S?R(?=\s*[\d.]|\s*$)", c["texto"])
        if not es_numero:
            salida.append(("Valor", "Con dudas", f"«{c['texto']}»: radio sin valor numérico; confirme en el plano", ""))
        else:
            salida.append(("Símbolo", "Correcto" if con_r else "Revisar",
                           "radio con «R»" if con_r else "radio sin «R» antes del valor (ASME Y14.5 §4.5.3)", ""))
    if c["tipo"] == "cota_angular" and not re.search(r"[⌒^]", c["texto"]):
        salida.append(("Símbolo", "Correcto" if "°" in c["texto"] else "Revisar",
                       "ángulo con símbolo de grado" if "°" in c["texto"] else "ángulo sin el símbolo de grado", "E-13"))
    if re.search(r"\bREF\b", c["texto"].upper()):
        salida.append(("Referencia", "Revisar", "cota de referencia con «REF»: ASME Y14.5-2018 usa paréntesis", "E-08"))
    g = c.get("geometria") or {}
    if g.get("estado") == "coincide":
        salida.append(("Dibujo", "Correcto", f"coincide con lo dibujado a escala {escala_corta(g['escala'])}", "E-14"))
    elif g.get("estado") == "distinta":
        salida.append(("Dibujo", "Revisar", f"lo dibujado a escala {escala_corta(g['escala'])} equivale a {formato_medido(c)}, "
                       f"no a {v}: cota sobrescrita o geometría desactualizada", "E-14"))
    return salida


def escala_corta(e):
    if not e:
        return "?"
    if e >= 1:
        return f"{e:g}:1"
    inv = 1 / e
    return f"1:{round(inv):g}" if abs(inv - round(inv)) < 0.02 else f"1:{inv:.3g}"


def estado(comprobaciones):
    estados = {x[1] for x in comprobaciones}
    return "Revisar" if "Revisar" in estados else ("Correcto" if "Correcto" in estados else "Sin comprobaciones")


NOMBRES_TIPO = {"cota_lineal": "Lineal", "cota_diametro": "Diámetro", "cota_radio": "Radio", "cota_angular": "Ángulo",
                "chaflan": "Chaflán", "nota_agujero": "Nota de agujero", "cota": "Cota", "cota_nivel": "Nivel"}
