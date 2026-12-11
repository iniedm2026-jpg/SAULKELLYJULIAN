"""Utilidades de texto posicionado comunes a tablas, notas, vistas y cotas: filas, renglones, bloques bajo un título,
escalas y fracciones."""
from __future__ import annotations

import re
from fractions import Fraction
from statistics import median

from .documento import normalizar
from .modelos import Texto
from .vision import union


# ------------------------------------------------------------------ utilidades
NUM = r"(?:\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)"


def _alto(t):
    return max(1e-4, t.caja[3] - t.caja[1])


def agrupar_filas(textos, factor=0.6):
    """Agrupa textos horizontales en filas por su centro vertical."""
    filas = []
    for t in sorted(textos, key=lambda t: t.cy):
        if filas and abs(t.cy - filas[-1]["cy"]) <= factor * min(_alto(t), filas[-1]["h"]):
            fila = filas[-1]
            fila["textos"].append(t)
            n = len(fila["textos"])
            fila["cy"] = (fila["cy"] * (n - 1) + t.cy) / n
        else:
            filas.append({"cy": t.cy, "h": _alto(t), "textos": [t]})
    for f in filas:
        f["textos"].sort(key=lambda t: t.caja[0])
    return filas


def horizontal(t):
    return t.rotacion in (0, 0.0, 360) or abs(((t.rotacion + 180) % 360) - 180) < 3


def renglones_texto(textos):
    """Une en un renglón los textos horizontales contiguos de una misma fila: el OCR parte un título en varios textos
    («Sección» «típica» «de mecanismo de funcionamiento»)."""
    salida = []
    for fila in agrupar_filas([t for t in textos if horizontal(t)]):
        grupo = [fila["textos"][0]]
        for a, b in zip(fila["textos"], fila["textos"][1:]):
            if b.caja[0] - a.caja[2] > 1.5 * max(_alto(a), _alto(b)):
                salida.append(_unir(grupo))
                grupo = []
            grupo.append(b)
        salida.append(_unir(grupo))
    return salida


def _unir(grupo):
    if len(grupo) == 1:
        return grupo[0]
    texto = " ".join(t.texto for t in grupo)
    return Texto(texto=texto, caja=union([t.caja for t in grupo]), altura_mm=max(t.altura_mm for t in grupo),
                 origen=grupo[0].origen, norm=normalizar(texto), fuente=grupo[0].fuente)


def del_grupo(hoja, grupo):
    return [t for t in hoja.textos if t.grupo == grupo]


def valor_escala(texto):
    """Escala numérica de un texto («1/2», «1:20», «2:1», «HALF», «FULL SIZE»). None si no se reconoce."""
    t = (texto or "").upper().replace(" ", "")
    if not t:
        return None
    if t in ("FULL", "FULLSIZE", "NATURAL", "1:1", "1/1"):
        return 1.0
    if t == "HALF":
        return 0.5
    m = re.fullmatch(r"(\d+(?:\.\d+)?)[:/](\d+(?:\.\d+)?)", t)
    if m and float(m.group(2)):
        return float(m.group(1)) / float(m.group(2))
    return None


SIN_ESCALA = r"\b(NOT\s+TO\s+SCALE|N\.?T\.?S\.?|SIN\s+ESCALA|S/E|NONE|NO\s+SCALE)\b"


def _solapa(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


# ------------------------------------------------------------------ bloques de texto (notas y tolerancias)
def bloque_bajo(hoja, cabecera, maximo_hueco=2.4):
    """Textos que siguen a una cabecera, alineados a su izquierda, sin huecos grandes."""
    if cabecera.grupo.startswith("SM"):
        grupo = [t for t in del_grupo(hoja, cabecera.grupo) if horizontal(t)]
        return sorted(grupo, key=lambda t: (round(t.cy, 4), t.caja[0]))
    h = _alto(cabecera)
    candidatos = [t for t in hoja.textos if t is not cabecera and horizontal(t) and t.cy > cabecera.cy
                  and cabecera.caja[0] - 2 * h <= t.caja[0] <= cabecera.caja[0] + 25 * h]
    bloque, previo = [cabecera], cabecera
    for fila in agrupar_filas(candidatos):
        # bajo un título subrayado suele quedar más espacio que entre renglones
        if fila["cy"] - previo.cy > (maximo_hueco + (1.2 if previo is cabecera else 0)) * max(h, fila["h"]):
            break
        bloque += fila["textos"]
        previo = fila["textos"][0]
    return bloque


def altura_tipica(textos):
    alturas = [t.altura_mm for t in textos if t.altura_mm]
    return median(alturas) if alturas else 0


def fraccion(texto):
    """Valor de «9 7/16», «1/2» o «2.500». None si no es número."""
    t = texto.strip().replace('"', "")
    try:
        m = re.fullmatch(r"(\d+)\s+(\d+)/(\d+)", t)
        if m:
            return int(m.group(1)) + Fraction(int(m.group(2)), int(m.group(3)))
        m = re.fullmatch(r"(\d+)/(\d+)", t)
        if m:
            return Fraction(int(m.group(1)), int(m.group(2)))
        return float(t)
    except (ValueError, ZeroDivisionError):
        return None
