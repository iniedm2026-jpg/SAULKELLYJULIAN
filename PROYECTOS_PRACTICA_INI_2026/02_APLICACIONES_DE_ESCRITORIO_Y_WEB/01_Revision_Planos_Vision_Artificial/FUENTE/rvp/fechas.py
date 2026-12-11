"""Fechas del plano: lectura tolerante a errores del OCR, validación y comparación.

Formatos que reconoce:
- día, mes en letras y año, en español o inglés: «27-Ago-2024», «16 NOV 2016», «25 de junio de 2012», «24-JUN-09»,
  «25 - JUNIO - 2012» (con espacios y guiones, también la raya «–»), «1ST MAY 2015»;
- mes en letras, día y año: «AUG. 27, 2009», «June 24 2009», «Junio 25 de 2012»;
- numéricos: «27/08/2024», «27.08.24», «2024-08-27»;
- mes y año: «Agosto 2024», «AUG 2009» (la fecha queda con precisión de mes).
El OCR confunde cifras y letras («2O24», «l6-Nov-2016», «27-480-2024» por 27-AGO-2024). Se corrigen solo dentro de algo
con forma de fecha y solo si la lectura corregida es una fecha real.
En las fechas numéricas el orden día/mes se decide por la propia fecha (un valor de 13 o más es el día), por las otras
fechas de la hoja o, si no, se usa día/mes (costumbre en Panamá) y la fecha queda marcada como ambigua.
"""
from __future__ import annotations

import datetime as dt
import difflib
import re
import unicodedata
from dataclasses import dataclass

NOMBRES_MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
               "noviembre", "diciembre"]
ABREVIATURA_MES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
MESES = {}
for _n, _claves in enumerate((
        "ENE ENERO JAN JANUARY", "FEB FEBRERO FEBRUARY", "MAR MARZO MARCH", "ABR ABRIL APR APRIL", "MAY MAYO",
        "JUN JUNIO JUNE", "JUL JULIO JULY", "AGO AGOSTO AUG AUGUST", "SEP SEPT SET SEPTIEMBRE SETIEMBRE SEPTEMBER",
        "OCT OCTUBRE OCTOBER", "NOV NOVIEMBRE NOVEMBER", "DIC DICIEMBRE DEC DECEMBER"), 1):
    for _c in _claves.split():
        MESES[_c] = _n
COMPLETOS = [c for c in MESES if len(c) >= 5]

# Patrón estricto sobre texto normalizado (mayúsculas sin tildes): lo usan el cajetín y las tablas para ubicar la fecha
MES = (r"(?:ENE(?:RO)?|FEB(?:RERO|RUARY)?|MAR(?:ZO|CH)?|ABR(?:IL)?|APR(?:IL)?|MAY(?:O)?|JUN(?:IO|E)?|JUL(?:IO|Y)?|"
       r"AGO(?:STO)?|AUG(?:UST)?|SEPT?(?:IEMBRE|EMBER)?|SET(?:IEMBRE)?|OCT(?:UBRE|OBER)?|NOV(?:IEMBRE|EMBER)?|"
       r"DIC(?:IEMBRE)?|DEC(?:EMBER)?|JAN(?:UARY)?)")
# Separadores: guion (también la raya «–» o «—» de algunos CAD y fuentes), barra, punto, coma o espacios; el día puede
# llevar su ordinal en inglés («1ST MAY 2015») y el mes ir delante del día también en español («JUNIO 25 DE 2012»)
PATRON = (r"\b\d{1,2}\s*[/\-–—.]\s*\d{1,2}\s*[/\-–—.]\s*\d{2,4}\b|\b\d{4}\s*[/\-–—.]\s*\d{1,2}\s*[/\-–—.]\s*\d{1,2}\b"
          rf"|\b\d{{1,2}}(?:ST|ND|RD|TH)?(?:\s*[-–—/.,]\s*|\s+)(?:DE\s+)?{MES}\.?(?:\s*[-–—/.,]\s*|\s+)(?:DEL?\s+)?\d{{2,4}}\b"
          rf"|\b{MES}\.?\s+\d{{1,2}}(?:ST|ND|RD|TH)?\s*,?\s*(?:DEL?\s+)?\d{{4}}\b"
          rf"|\b{MES}\.?\s*(?:DE\s+|[-–—/]\s*|\s+)\d{{4}}\b")

# Lectura tolerante (texto original, sin distinguir mayúsculas): cifras que el OCR confunde con letras
_C = r"[0-9OoIl|iSsBZzDQ]"
_PALABRA_MES = r"[A-Za-zÁÉÍÓÚáéíóúÑñ0-9]{3,11}"
_SEP = r"(?:\s*[-–—/.,]\s*(?:de\s+)?|\s+(?:de\s+)?)"
_SEP_ANIO = r"(?:\s*[-–—/.,]\s*(?:del?\s+)?|\s+(?:del?\s+)?)"
_PATRONES = [
    ("dma", re.compile(rf"(?<![A-Za-z0-9])({_C}{{1,2}})(?:st|nd|rd|th)?{_SEP}({_PALABRA_MES})\.?{_SEP_ANIO}({_C}{{2,4}})(?![A-Za-z0-9])",
                       re.I)),
    ("mda", re.compile(rf"(?<![A-Za-z0-9])([A-Za-z]{{3,10}})\.?\s+({_C}{{1,2}})(?:st|nd|rd|th)?\s*,?\s*(?:del?\s+)?({_C}{{4}})"
                       r"(?![A-Za-z0-9])", re.I)),
    ("num", re.compile(rf"(?<![A-Za-z0-9.])({_C}{{1,4}})\s*([-–—/.])\s*({_C}{{1,2}})\s*\2\s*({_C}{{2,4}})(?![A-Za-z0-9])", re.I)),
    ("ma", re.compile(rf"(?<![A-Za-z0-9])([A-Za-z]{{3,10}})\.?\s*(?:de\s+|[-–—/]\s*|\s+)({_C}{{4}})(?![A-Za-z0-9])", re.I)),
]
_CIFRAS = str.maketrans({"O": "0", "o": "0", "D": "0", "Q": "0", "I": "1", "l": "1", "|": "1", "i": "1", "S": "5", "s": "5",
                         "B": "8", "Z": "2", "z": "2"})
_LETRAS_DE_CIFRA = {"0": "O", "1": "IL", "2": "Z", "3": "B", "4": "A", "5": "S", "6": "G", "7": "T", "8": "BG"}


@dataclass
class Fecha:
    texto: str  # como se leyó
    inicio: int
    fin: int
    dia: int | None
    mes: int
    anio: int
    formato: str  # «DD-MMM-AAAA», «MMM DD, AAAA», «DD/MM/AAAA», «AAAA-MM-DD», «MMMM AAAA»
    corregida: str = ""  # lectura corregida cuando el OCR cambió cifras o letras
    ambigua: bool = False  # numérica con día y mes intercambiables
    anio_corto: bool = False
    problema: str = ""  # vacío si la fecha existe en el calendario y el año es razonable

    @property
    def valida(self):
        return not self.problema

    @property
    def fecha(self):
        if self.problema:
            return None
        return dt.date(self.anio, self.mes, self.dia or 1)

    def legible(self):
        if self.dia:
            return f"{self.dia} de {NOMBRES_MES[self.mes - 1]} de {self.anio}"
        return f"{NOMBRES_MES[self.mes - 1]} de {self.anio}"

    def corta(self):
        """«27-Ago-2024», como en los Anexos 32-33."""
        return (f"{self.dia:02d}-" if self.dia else "") + f"{ABREVIATURA_MES[self.mes - 1]}-{self.anio}"


def _sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).upper()


def _cifras(s):
    """Grupo numérico con las confusiones del OCR corregidas; None si no queda un número."""
    limpio = s.translate(_CIFRAS)
    return limpio if limpio.isdigit() else None


def mes_de(palabra, tolerante=True):
    """Número del mes de una palabra («AGO», «August», «Agosto»). Con ``tolerante``, también lecturas del OCR
    con cifras («480» por AGO) o una letra cambiada («AGOSTQ»). (mes, corregido) o (None, False)."""
    p = _sin_tildes(palabra).rstrip(".")
    if p in MESES:
        return MESES[p], False
    if not tolerante:
        return None, False
    opciones = [""]
    for c in p:
        opciones = [o + x for o in opciones for x in (_LETRAS_DE_CIFRA.get(c, "") + (c if c.isalpha() else ""))]
        if len(opciones) > 64:
            break
    meses = {MESES[o] for o in opciones if o in MESES}
    if len(meses) == 1 and any(c.isdigit() for c in p):
        return meses.pop(), True
    if len(p) >= 5 and p.isalpha():
        cercanos = {MESES[c] for c in difflib.get_close_matches(p, COMPLETOS, n=3, cutoff=0.8)}
        if len(cercanos) == 1:
            return cercanos.pop(), True
    return None, False


def _anio(s):
    n = int(s)
    if len(s) == 4:
        return n, False
    if len(s) == 2:
        hoy = dt.date.today().year % 100
        return (2000 + n if n <= hoy + 1 else 1900 + n), True
    return None, False


def _problema(dia, mes, anio):
    if anio is None or not 1900 <= anio <= dt.date.today().year + 5:
        return f"año {anio} fuera de rango" if anio is not None else "año ilegible"
    if not 1 <= mes <= 12:
        return f"mes {mes} inexistente"
    if dia is not None:
        try:
            dt.date(anio, mes, dia)
        except ValueError:
            return f"el día {dia} no existe en {NOMBRES_MES[mes - 1]} de {anio}"
    return ""


def _armar(m, tipo, orden):
    """Fecha a partir de una coincidencia; None si no tiene forma de fecha."""
    original = m.group(0)
    corregida = False
    if tipo == "dma":
        dia_s, mes_s, anio_s = m.group(1), m.group(2), m.group(3)
        mes, c_mes = mes_de(mes_s)
        if not mes or (mes_s.isdigit() and len(mes_s) != 3):
            return None
        dia_c, anio_c = _cifras(dia_s), _cifras(anio_s)
        if not dia_c or not anio_c:
            return None
        corregida = c_mes or dia_c != dia_s or anio_c != anio_s
        anio, corto = _anio(anio_c)
        dia, formato = int(dia_c), "DD-MMM-AAAA"
    elif tipo == "mda":
        mes, c_mes = mes_de(m.group(1), tolerante=False)
        dia_c, anio_c = _cifras(m.group(2)), _cifras(m.group(3))
        if not mes or not dia_c or not anio_c:
            return None
        corregida = dia_c != m.group(2) or anio_c != m.group(3)
        anio, corto = _anio(anio_c)
        dia, formato = int(dia_c), "MMM DD, AAAA"
    elif tipo == "ma":
        mes, _ = mes_de(m.group(1), tolerante=False)
        anio_c = _cifras(m.group(2))
        if not mes or not anio_c or len(_sin_tildes(m.group(1))) < 3:
            return None
        corregida = anio_c != m.group(2)
        anio, corto = _anio(anio_c)
        dia, formato = None, "MMMM AAAA"
    else:
        a_s, sep, b_s, c_s = m.group(1), m.group(2), m.group(3), m.group(4)
        a, b, c = _cifras(a_s), _cifras(b_s), _cifras(c_s)
        if not a or not b or not c:
            return None
        if sum(ch.isdigit() for ch in original) < 4:
            return None  # «I-O-II»: demasiadas letras para ser una fecha
        corregida = (a, b, c) != (a_s, b_s, c_s)
        if len(a) == 4:
            if len(c) > 2:
                return None
            anio, mes, dia, corto, formato = int(a), int(b), int(c), False, f"AAAA{sep}MM{sep}DD"
        elif len(a) <= 2:
            x, y = int(a), int(b)
            anio, corto = _anio(c)
            if anio is None:
                return None
            if x > 12 >= y:
                dia, mes, formato = x, y, f"DD{sep}MM{sep}AAAA"
            elif y > 12 >= x:
                dia, mes, formato = y, x, f"MM{sep}DD{sep}AAAA"
            elif orden == "MDA":
                dia, mes, formato = y, x, f"MM{sep}DD{sep}AAAA"
            else:
                dia, mes, formato = x, y, f"DD{sep}MM{sep}AAAA"
            f = Fecha(original, m.start(), m.end(), dia, mes, anio, formato, ambigua=x != y and x <= 12 and y <= 12,
                      anio_corto=corto)
            f.problema = _problema(dia, mes, anio)
            if corregida:
                f.corregida = f"{a}{sep}{b}{sep}{c}"
            return f
        else:
            return None
    if anio is None:
        return None
    f = Fecha(original, m.start(), m.end(), dia, mes, anio, formato, anio_corto=corto)
    f.problema = _problema(dia, mes, anio)
    if corregida:
        f.corregida = _reescribir(m, tipo, mes)
    return f


def _reescribir(m, tipo, mes):
    """Texto de la fecha con las cifras y el mes corregidos, conservando separadores y estilo."""
    texto = m.group(0)
    partes = []
    previo = m.start()
    for g in range(1, (m.lastindex or 0) + 1):
        if m.start(g) < 0 or (tipo == "num" and g == 2):
            continue
        valor = m.group(g)
        es_mes = (tipo == "dma" and g == 2) or (tipo in ("mda", "ma") and g == 1)
        if es_mes:
            if not _sin_tildes(valor).rstrip(".") in MESES:
                nombre = NOMBRES_MES[mes - 1].title() if len(valor) >= 5 else ABREVIATURA_MES[mes - 1]
                nuevo = nombre.upper() if valor.isupper() and not valor.isdigit() else nombre
            else:
                nuevo = valor
        else:
            nuevo = valor.translate(_CIFRAS)
        partes.append(texto[previo - m.start():m.start(g) - m.start()] + nuevo)
        previo = m.end(g)
    partes.append(texto[previo - m.start():])
    return "".join(partes)


def buscar(texto, orden=None):
    """Todas las fechas del texto, sin solaparse, en orden. ``orden``: «DMA» o «MDA» para las numéricas ambiguas."""
    texto = texto or ""
    encontradas = []
    for tipo, patron in _PATRONES:
        pos = 0
        while True:
            m = patron.search(texto, pos)
            if not m:
                break
            f = None if any(m.start() < x.fin and x.inicio < m.end() for x in encontradas) else _armar(m, tipo, orden)
            if f:
                encontradas.append(f)
                pos = m.end()
            else:  # «15 del 26 de Enero de 1959»: la fecha puede empezar más adelante
                pos = m.start() + 1
    return sorted(encontradas, key=lambda f: f.inicio)


def leer(texto, orden=None):
    """La primera fecha del texto o None."""
    fechas = buscar(texto, orden)
    return fechas[0] if fechas else None


def corregir(texto):
    """Texto con las fechas mal leídas por el OCR corregidas («27-480-2024» → «27-Ago-2024»). Solo cambia lo que,
    corregido, es una fecha real."""
    salida, previo = [], 0
    for f in buscar(texto):
        if f.corregida and f.valida:
            salida.append(texto[previo:f.inicio] + f.corregida)
            previo = f.fin
    return "".join(salida) + texto[previo:] if salida else texto


def orden_de(textos):
    """«DMA» o «MDA» según las fechas numéricas sin ambigüedad de la hoja; None si no hay evidencia o se contradicen."""
    votos = set()
    for t in textos:
        for f in buscar(t):
            if f.formato.startswith("DD") and "MMM" not in f.formato and not f.ambigua and f.dia and f.dia > 12:
                votos.add("DMA")
            elif f.formato.startswith("MM") and "MMM" not in f.formato and not f.ambigua and f.dia and f.dia > 12:
                votos.add("MDA")
    return votos.pop() if len(votos) == 1 else None


def estilo(f):
    """Estilo comparable de una fecha para detectar formatos mezclados: «DD-MMM-AAAA», «DD/MM/AAAA»…"""
    return re.sub(r"[-–—/.]", "-", f.formato) if f else ""
