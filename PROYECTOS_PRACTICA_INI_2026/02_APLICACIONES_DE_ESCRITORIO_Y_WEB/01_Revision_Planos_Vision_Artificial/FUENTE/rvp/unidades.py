"""Unidades de medida del plano: «in», «mm» o None si no se pueden determinar.

Se buscan en este orden; la primera fuente que decide gana (unidades_y_origen() dice cuál fue):
1. la nota de unidades («ALL DIMENSIONS ARE IN MILLIMETERS», «Todas las medidas están en milímetros», «Acotaciones en
   mm», «UNITS: MM», «Sistema de unidades: métrico»), primero en las notas y después en el resto de la hoja (cajetín
   incluido);
2. la escala gráfica con su unidad («0 100 200 mm»);
3. las cotas: la unidad escrita junto al valor («145.00mm [5.71]»: la principal es la de afuera de los corchetes; «5'-2
   1/4"» en pies y pulgadas) y las cotas en fracciones (pulgadas); si no, dos o más cotas de 1000 o más sin fracciones,
   pies ni pulgadas («23540 REF»): en pulgadas pasarían de 25 m y se escribirían en pies, así que el plano está en mm.
   Las cotas de nivel («EL 28.7») van en metros y no cuentan;
4. los indicios del texto del plano, solo si casi todos apuntan a lo mismo: roscas métricas («M12 x 1.75») o en
   pulgadas («5/8-11 UNC»), medidas escritas con su unidad en las notas («35mm», «1/2"», «20 PIES»), par (N·m o lb-ft),
   presión y esfuerzo (MPa, N/mm² o psi, ksi). Una rosca o un tornillo comprado puede estar en la otra unidad, por eso
   este es el último recurso. En un .idw se omite: la geometría de las cotas (cotas.medir) es mejor dato.
El sistema métrico (mm, cm, m) se informa como «mm».
"""
from __future__ import annotations

import re

from .acotado import escala_grafica
from .documento import normalizar

# «ALL DIMENSIONS ARE IN …», «Acotaciones en …» y el rótulo «UNITS: …», «Sistema de unidades: …». Entre la palabra y la
# unidad no hay cifras: «DIMENSIONS OF THE 1/2 INCH PLATE» habla de una medida, no de las unidades del plano
_SOBRE = r"\b(?:DIMENSIONS?|DIMS?|MEDIDAS|DIMENSIONES|COTAS|ACOTACION(?:ES)?|ACOTADO|DIMENSIONADO)\b[^\d]{0,60}?"
_ROTULO = (r"\b(?:UNITS?|UNIDAD(?:ES)?|SISTEMA(?:\s+DE\s+UNIDADES)?)\s*"
           r"(?::|=|(?:ARE\s+)?IN\b|ARE\b|(?:ESTAN\s+|SON\s+)?EN\b|SON\b)\s*")
# el «IN» de «UNITS ARE IN MILLIMETERS» es la preposición, no la unidad
_METRICA = r"(?:MILLIMET\w*|MILIMETR\w*|MM|METERS?|METRES?|METROS?|CENTIMET\w*|CM|METRIC\w*)\b"
NOTA_PULGADAS = re.compile(_SOBRE + r"\b(?:INCH|INCHES|PULGADAS?|FEET|PIES)\b"
                           "|" + _ROTULO + r"(?:INCH\w*|PULGADAS?|IN\b(?!\s*" + _METRICA + r")|\"|IMPERIAL\w*|ENGLISH|INGLES\w*)")
NOTA_MM = re.compile(_SOBRE + r"\b(?:MILLIMET\w*|MILIMETR\w*|MM|METERS?|METRES?|METROS?|CENTIMET\w*|CM)\b"
                     "|" + _ROTULO + r"(?:MILLIMET\w*|MILIMETR\w*|MM\b|METRIC\w*|SI\b)")
# indicios en el texto normalizado (mayúsculas sin tildes; «°» queda como «O»)
INDICIOS_MM = (
    re.compile(r"\bM\d+(?:\.\d+)?\s*[X×]\s*\d+(?:\.\d+)?\b"),  # rosca métrica con paso
    re.compile(r"\d\s*(?:MM|CM)\b"),  # medida escrita en mm
    re.compile(r"\d\s*(?:N\s*[·.-]?\s*M|NM|KN\s*[·.-]?\s*M)\b"),  # par en N·m
    re.compile(r"\d\s*(?:MPA|KPA|N/MM2?|N/MM×|KG/CM2?)\b"),  # presión o esfuerzo métrico
)
INDICIOS_IN = (
    re.compile(r"\b\d+(?:\s+\d+/\d+|/\d+|\.\d+)?\s*\"?\s*-\s*\d+\s*(?:UNC|UNF|UNEF|UNS|NPTF?|NPS)\b"),  # rosca en pulgadas
    re.compile(r"\d(?:\"|''|\s*IN\.?$|IN\b|\s+INCH(?:ES)?\b|\s+PULG\w*)"),  # medida escrita en pulgadas
    re.compile(r"\d\s*(?:FT|FEET|PIES?)\b"),  # pies
    re.compile(r"\d\s*(?:LB|LBS|LB-?FT|FT-?LBS?|IN-?LBS?)\b"),  # fuerza o par en libras
    re.compile(r"\d\s*(?:PSI|KSI)\b"),  # presión o esfuerzo en psi
)
METRICAS = {"mm": "mm", "cm": "mm", "m": "mm", "in": "in", "ft": "in"}


def _texto_notas(hoja):
    """Texto de las notas con sus subnotas («2.1 ALL DIMENSIONS ARE IN MILLIMETERS» puede ser una subnota)."""
    partes = []
    for n in hoja.notas:
        if n.get("caja") and n["caja"][0] >= 1.0:
            continue
        items = n.get("items") or []
        textos = [n.get("titulo") or ""] + [i.get("texto") or "" for i in items]
        textos += [s.get("texto") or "" for i in items for s in (i.get("subnotas") or [])]
        partes.append(" ".join(normalizar(x) for x in textos))
    return " ".join(partes)


def _texto_hoja(hoja):
    return " ".join(t.norm for t in hoja.textos if not t.fuera)


def _por_nota(texto):
    pulgadas, mm = NOTA_PULGADAS.search(texto), NOTA_MM.search(texto)
    if pulgadas and mm:  # las dos: decide la unidad que se escribe primero («DIMENSIONS IN MM [INCHES]», «UNITS: INCH [MM]»)
        return "in" if pulgadas.end() < mm.end() else "mm"
    return "in" if pulgadas else "mm" if mm else None


def _por_cotas(hoja):
    """Unidad escrita junto al valor de las cotas («145.00mm», «5'-2 1/4"») y cotas en fracciones (las roscas no
    cuentan: «1/2-13 UNC»). Las cotas de nivel van en metros y no cuentan."""
    cotas = [c for c in hoja.cotas if not c.get("nivel")]
    escritas = {"mm": 0, "in": 0}
    for c in cotas:
        if c.get("unidad") in escritas:
            escritas[c["unidad"]] += 1
    fracciones = sum(1 for c in cotas if re.search(r"\d/\d", c["valor"]) and not c.get("rosca")
                     and not c.get("limites_en_renglon") and c.get("unidad") != "in")
    escritas["in"] += fracciones
    if escritas["mm"] and escritas["mm"] >= 3 * escritas["in"]:
        return "mm"
    if escritas["in"] and escritas["in"] >= 3 * escritas["mm"]:
        return "in"
    return None


def _por_magnitud(hoja):
    """Dos o más cotas de 1000 o más sin unidad, sin fracciones ni pies («23540 REF», «4X 2210.0 LENGTH») y ninguna en
    pulgadas (las roscas no cuentan): en pulgadas pasarían de 25 m y se escribirían en pies y pulgadas; el plano está
    en mm."""
    grandes = 0
    for c in hoja.cotas:
        if c.get("unidad") == "in" and not c.get("rosca"):
            return None  # una cota escrita en pulgadas («1/2"», «5'-2 1/4"»): no se decide por el tamaño
        if c.get("nivel") or c.get("rosca") or c.get("unidad"):
            continue
        if re.search(r"\d/\d|'|\"", c["valor"]):
            return None  # fracciones, pies o pulgadas: no se decide por el tamaño
        if re.fullmatch(r"\d+(?:\.\d+)?", c["valor"].strip()) and (c.get("numero") or 0) >= 1000:
            grandes += 1
    return "mm" if grandes >= 2 else None


def _por_indicios(hoja):
    """Mayoría clara (4 a 1) de indicios en el texto de la hoja, con al menos dos."""
    mm = pulgadas = 0
    for t in hoja.textos:
        if t.fuera:
            continue
        texto = t.norm or normalizar(t.texto)
        mm += sum(len(r.findall(texto)) for r in INDICIOS_MM)
        pulgadas += sum(len(r.findall(texto)) for r in INDICIOS_IN)
    if mm >= 2 and mm >= 4 * pulgadas:
        return "mm"
    if pulgadas >= 2 and pulgadas >= 4 * mm:
        return "in"
    return None


def unidades_y_origen(hoja):
    """(unidad, origen): la unidad del plano y de dónde sale, para decir «según la …» («nota de unidades», «escala
    gráfica», «unidad de las cotas», «evidencia del texto: roscas y medidas con unidad»); (None, "") si no se
    determina."""
    u = _por_nota(_texto_notas(hoja)) or _por_nota(_texto_hoja(hoja))
    if u:
        return u, "nota de unidades"
    u = METRICAS.get(escala_grafica(hoja.textos)["unidad"])
    if u:
        return u, "escala gráfica"
    u = _por_cotas(hoja)
    if u:
        return u, "unidad de las cotas"
    u = _por_magnitud(hoja)
    if u:
        return u, "magnitud de las cotas (valores de 1000 o más, sin pies ni pulgadas)"
    if not hoja.anotaciones:
        u = _por_indicios(hoja)
        if u:
            return u, "evidencia del texto: roscas y medidas con unidad"
    return None, ""


def unidades(hoja):
    """«in», «mm» o None, según la nota de unidades, la escala gráfica, las cotas o los indicios del texto."""
    return unidades_y_origen(hoja)[0]
