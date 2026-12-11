"""Datos de ingeniería mecánica para revisar las cotas: grados de tolerancia ISO 286 y espesores de plancha.

- ISO 286-1:2010, Tabla 1: valores de los grados IT5 a IT16 (µm) por rango de tamaño nominal hasta 3150 mm. Con ellos se
  comprueban las desviaciones escritas de un ajuste: agujero «H» (inferior 0, superior +IT), eje «h» (superior 0,
  inferior −IT) y «JS»/«js» (±IT/2). Las demás letras necesitan la desviación fundamental de la Tabla 2/3 y no se
  comprueban. En un plano en pulgadas el tamaño se pasa a mm para buscar el grado y la desviación vuelve a pulgadas
  (el plano modelo 25119 escribe «⌀8.68 H11 (+.01/-.00)»: 8.68 in = 220.5 mm, IT11 = 290 µm = .0114 in).
- Espesores de la lista de partes: «Plancha de 3" A36», «PL 3/4», «Placa de 12.7 mm», «PLATE 1/2"».
"""
from __future__ import annotations

import re

MM_POR_PULGADA = 25.4
# límite superior (mm) de cada rango de tamaño nominal de ISO 286-1 Tabla 1 («hasta 3», «más de 3 hasta 6», …)
RANGOS_MM = (3, 6, 10, 18, 30, 50, 80, 120, 180, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150)
GRADOS_IT = {  # µm
    5: (4, 5, 6, 8, 9, 11, 13, 15, 18, 20, 23, 25, 27, 32, 36, 40, 47, 55, 65, 78, 96),
    6: (6, 8, 9, 11, 13, 16, 19, 22, 25, 29, 32, 36, 40, 44, 50, 56, 66, 78, 92, 110, 135),
    7: (10, 12, 15, 18, 21, 25, 30, 35, 40, 46, 52, 57, 63, 70, 80, 90, 105, 125, 150, 175, 210),
    8: (14, 18, 22, 27, 33, 39, 46, 54, 63, 72, 81, 89, 97, 110, 125, 140, 165, 195, 230, 280, 330),
    9: (25, 30, 36, 43, 52, 62, 74, 87, 100, 115, 130, 140, 155, 175, 200, 230, 260, 310, 370, 440, 540),
    10: (40, 48, 58, 70, 84, 100, 120, 140, 160, 185, 210, 230, 250, 280, 320, 360, 420, 500, 600, 700, 860),
    11: (60, 75, 90, 110, 130, 160, 190, 220, 250, 290, 320, 360, 400, 440, 500, 560, 660, 780, 920, 1100, 1350),
    12: (100, 120, 150, 180, 210, 250, 300, 350, 400, 460, 520, 570, 630, 700, 800, 900, 1050, 1250, 1500, 1750, 2100),
    13: (140, 180, 220, 270, 330, 390, 460, 540, 630, 720, 810, 890, 970, 1100, 1250, 1400, 1650, 1950, 2300, 2800, 3300),
    14: (250, 300, 360, 430, 520, 620, 740, 870, 1000, 1150, 1300, 1400, 1550, 1750, 2000, 2300, 2600, 3100, 3700, 4400, 5400),
    15: (400, 480, 580, 700, 840, 1000, 1200, 1400, 1600, 1850, 2100, 2300, 2500, 2800, 3200, 3600, 4200, 5000, 6000, 7000, 8600),
    16: (600, 750, 900, 1100, 1300, 1600, 1900, 2200, 2500, 2900, 3200, 3600, 4000, 4400, 5000, 5600, 6600, 7800, 9200, 11000,
         13500),
}
CLASE = re.compile(r"^(H|h|JS|js)(\d{1,2})$")


def grado_it(nominal_mm, grado):
    """Valor del grado IT (µm) para el tamaño nominal (mm), o None fuera de la tabla."""
    if grado not in GRADOS_IT or not 0 < nominal_mm <= RANGOS_MM[-1]:
        return None
    i = next(i for i, tope in enumerate(RANGOS_MM) if nominal_mm <= tope)
    return GRADOS_IT[grado][i]


def desviaciones_iso286(nominal_mm, clase):
    """(superior, inferior, IT) en mm de la clase de ajuste («H11», «h6», «JS7») para el tamaño nominal, o None si la
    letra no se comprueba (solo H, h, JS y js) o el tamaño está fuera de la tabla."""
    m = CLASE.match(clase or "")
    if not m:
        return None
    it = grado_it(nominal_mm, int(m.group(2)))
    if it is None:
        return None
    it_mm = it / 1000
    letra = m.group(1)
    if letra == "H":
        return it_mm, 0.0, it
    if letra == "h":
        return 0.0, -it_mm, it
    return it_mm / 2, -it_mm / 2, it  # JS / js


def numero(texto):
    """«3», «.50», «1/4», «1 3/4», «12,7» → float, o None."""
    t = (texto or "").strip().replace(",", ".")
    m = re.fullmatch(r"(?:(\d+)\s+)?(\d+)/(\d+)", t)
    if m:
        return int(m.group(1) or 0) + int(m.group(2)) / int(m.group(3)) if int(m.group(3)) else None
    try:
        return float(t)
    except ValueError:
        return None


def decimales(texto):
    m = re.search(r"\.(\d+)", texto or "")
    return len(m.group(1)) if m else 0


def desviacion_escrita(texto):
    """«+.01» → 0.01, «-.00» → -0.0, «0» → 0.0; None si no es un número con signo o cero."""
    t = (texto or "").replace(" ", "").replace("−", "-")
    m = re.fullmatch(r"([+\-±]?)(\d*\.?\d+)", t)
    if not m:
        return None
    v = float(m.group(2))
    return -v if m.group(1) == "-" else v


# espesor de una plancha o placa en la descripción de la lista de partes
ESPESOR = re.compile(r"\b(?:PLANCHAS?|PLACAS?|PL\.?|PLATES?|LAMINAS?|LÁMINAS?|SHEET|CHAPA)\s*(?:DE\s+|OF\s+)?"
                     r"(\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)\s*(\"|”|''|IN\b|PULG\w*|MM\b)?", re.I)


def espesor(texto):
    """(valor, unidad «in»/«mm»/«») del espesor de plancha escrito en un texto, o None."""
    m = ESPESOR.search(texto or "")
    if not m:
        return None
    valor = numero(m.group(1))
    if not valor:
        return None
    marca = (m.group(2) or "").upper()
    unidad = "mm" if marca == "MM" else "in" if marca else ""
    return valor, unidad
