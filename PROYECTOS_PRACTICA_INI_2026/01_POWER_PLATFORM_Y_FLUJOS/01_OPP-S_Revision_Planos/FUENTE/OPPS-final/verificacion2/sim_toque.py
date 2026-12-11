"""Simula la detección de la forma tocada de btnCelda_mv3 (rama "mover") con datos de prueba."""
import math

CAJAS = ["rect", "ellipse", "line", "arrow"]


def toque(formas, px, py, tol):
    s = [f for f in formas if f["Tipo"] not in CAJAS and (
        (abs(f["X"] - px) <= f["Tam"] + tol and abs(f["Y"] - py) <= f["Tam"] / 2 + tol)
        if f["Tipo"] in ["text", "number"] else
        (abs(f["X"] - px) <= abs(f["W"]) / 2 + tol and abs(f["Y"] - py) <= abs(f["H"]) / 2 + tol))]
    if s:
        return s[-1]["Id"]

    def cerca(f):
        fx, fy, fw, fh, ft = f["X"], f["Y"], f["W"], f["H"], f["Tipo"]
        m = tol + f["Grosor"] / 2
        if ft == "rect":
            return (min(fx, fx + fw) - m <= px <= max(fx, fx + fw) + m and
                    min(fy, fy + fh) - m <= py <= max(fy, fy + fh) + m and
                    not (min(fx, fx + fw) + m < px < max(fx, fx + fw) - m and
                         min(fy, fy + fh) + m < py < max(fy, fy + fh) - m))
        if ft == "ellipse":
            r = math.sqrt(((px - fx - fw / 2) / max(abs(fw) / 2, 1)) ** 2 +
                          ((py - fy - fh / 2) / max(abs(fh) / 2, 1)) ** 2)
            return abs(r - 1) * max(min(abs(fw), abs(fh)) / 2, 1) <= m
        t = max(0, min(1, ((px - fx) * fw + (py - fy) * fh) / max(fw * fw + fh * fh, 1)))
        return math.sqrt((px - fx - t * fw) ** 2 + (py - fy - t * fh) ** 2) <= m

    c = [f for f in formas if f["Tipo"] in CAJAS and cerca(f)]
    return c[-1]["Id"] if c else None


formas = [
    {"Id": 1, "Tipo": "rect", "X": 100, "Y": 100, "W": 400, "H": 300, "Grosor": 8, "Tam": 56},
    {"Id": 2, "Tipo": "lector", "X": 300, "Y": 250, "W": 27, "H": 27, "Grosor": 8, "Tam": 56},
    {"Id": 3, "Tipo": "ellipse", "X": 600, "Y": 100, "W": 200, "H": -100, "Grosor": 8, "Tam": 56},
    {"Id": 4, "Tipo": "line", "X": 900, "Y": 500, "W": -300, "H": 200, "Grosor": 8, "Tam": 56},
    {"Id": 5, "Tipo": "number", "X": 120, "Y": 120, "W": 0, "H": 0, "Grosor": 8, "Tam": 56},
]
tol = 13
casos = [
    ("centro del rect (vacío)", 200, 300, None),
    ("borde izq. del rect", 103, 300, 1),
    ("símbolo dentro del rect", 305, 255, 2),
    ("número sobre la esquina del rect", 120, 120, 5),
    ("contorno elipse (derecha)", 798, 50, 3),
    ("centro elipse", 700, 50, None),
    ("sobre la línea (punto medio)", 750, 600, 4),
    ("lejos de la línea", 750, 650, None),
    ("extremo final de la línea", 600, 700, 4),
]
for nombre, x, y, esperado in casos:
    r = toque(formas, x, y, tol)
    print(f"{nombre:38s} -> {r}  {'OK' if r == esperado else 'DISTINTO (esperado ' + str(esperado) + ')'}")
