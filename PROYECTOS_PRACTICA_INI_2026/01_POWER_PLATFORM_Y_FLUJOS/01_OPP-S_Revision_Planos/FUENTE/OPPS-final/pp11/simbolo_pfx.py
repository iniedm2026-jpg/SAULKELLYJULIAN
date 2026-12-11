# -*- coding: utf-8 -*-
"""Piezas Power Fx compartidas por el editor (scrEditorImagenFinal_2) y la pantalla nueva scrSimbolos.

Un símbolo creado en scrSimbolos se guarda en colFormas.Tipo con el código "s|forma|letra|color de letra|marca".
El código describe el dibujo: cualquier pantalla lo dibuja sin consultar la lista OPPSsimbolos, así que un archivo ya
editado se sigue viendo igual aunque el símbolo cambie, se desactive o se borre de la lista.
"""

# Formas base que ofrece scrSimbolos (código interno, nombre visible). Las que giran con el deslizador de rotación:
FORMAS = [
    ("cuadrado", "Cuadrado"),
    ("circulo", "Círculo"),
    ("triangulo", "Triángulo"),
    ("rombo", "Rombo"),
    ("pentagono", "Pentágono"),
    ("hexagono", "Hexágono"),
    ("estrella", "Estrella"),
    ("anillo", "Anillo"),
]
GIRAN = ["triangulo", "rombo", "pentagono", "hexagono", "estrella"]


def N(e):
    # Número con un decimal y punto (SVG): los símbolos de pocos px no se deforman al redondear a enteros.
    return f'Text({e}, "0.0", "en-US")'


# Vértices de cada polígono en una figura de 2 x 2 con centro en 0,0 (x a la derecha, y hacia abajo). Se escalan a
# s x sh y se giran: cuadrado, triángulo como el lector y la cámara; estrella con radio interior 38 % (como la sirena).
VERTICES = {
    "cuadrado": "-1,-1 1,-1 1,1 -1,1",
    "triangulo": "0,-1 1,1 -1,1",
    "rombo": "0,-1 1,0 0,1 -1,0",
    "pentagono": "0,-1 0.951,-0.309 0.588,0.809 -0.588,0.809 -0.951,-0.309",
    "hexagono": "0,-1 0.866,-0.5 0.866,0.5 0,1 -0.866,0.5 -0.866,-0.5",
    "estrella": "0,-1 0.223,-0.307 0.951,-0.309 0.361,0.117 0.588,0.809 0,0.38 -0.588,0.809 -0.361,0.117 -0.951,-0.309 -0.223,-0.307",
}

PLANTILLA = open("D:/ClaudeTemp/OPPS-final/pp11/generico.pfx", encoding="utf-8").read().rstrip("\n")


def generico(tp, x, y, s, sh, rot, col, op, bw):
    """Expresión compacta que devuelve el SVG de un símbolo "s|forma|letra|color de letra|marca": centro (x, y),
    tamaño s x sh, giro rot (grados), color de relleno col, opacidad op (texto) y borde negro bw (proporcional al
    tamaño). Círculo y anillo (como el teclado y el sensor de presencia) son círculos; las demás formas, polígonos."""
    t = PLANTILLA
    for k, v in (("<<VERTICES>>", ", ".join(f'"{k}", "{v}"' for k, v in VERTICES.items())),
                 ("<<TP>>", tp), ("<<X>>", x), ("<<Y>>", y), ("<<SH>>", sh), ("<<S>>", s), ("<<ROT>>", rot),
                 ("<<COL>>", col), ("<<OP>>", op), ("<<BW>>", bw)):
        t = t.replace(k, v)
    return t


def sangrar(texto, n, primera=True):
    lineas = texto.split("\n")
    out = []
    for i, l in enumerate(lineas):
        if i == 0 and not primera:
            out.append(l)
        else:
            out.append((" " * n + l) if l else l)
    return "\n".join(out)


def borde(s):
    # Borde negro proporcional al tamaño, igual que los símbolos del editor (bw en lblSvg_3).
    return f'If({s} < 8, Text(Max({s}, 2) / 8, "0.00", "en-US"), Text(Max(Round({s} / 12, 0), 1), "0", "en-US"))'
