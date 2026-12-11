# -*- coding: utf-8 -*-
"""Evalúa con el intérprete de Power Fx las fórmulas REALES del catálogo (OnVisible) y de galSimbolos_3.Items del
editor generado, con listas OPPSsimbolos de ejemplo y distintas carpetas abiertas."""
import subprocess
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

N = "D:/ClaudeTemp/OPPS-final/pp13/borradores/scrEditorImagenFinal_2.pa.yaml"
F = {(c, p): v for c, p, v in u.formulas(u.cargar(open(N, encoding="utf-8").read()))}
ov = F[("scrEditorImagenFinal_2", "OnVisible")]
items = F[("galSimbolos_3", "Items")][1:]


def arg_de(texto, inicio):
    """Texto del 2.º argumento de la llamada ClearCollect que empieza en 'inicio' (sin el nombre de la colección)."""
    i = texto.index("(", inicio) + 1
    depth, j, coma, s = 1, i, None, None
    while depth:
        ch = texto[j]
        if ch == '"':
            j = texto.index('"', j + 1)
            while texto[j + 1:j + 2] == '"':
                j = texto.index('"', j + 2)
        elif texto.startswith("//", j):
            j = texto.index("\n", j)
        elif ch in "({[":
            depth += 1
        elif ch in ")}]":
            depth -= 1
        elif ch == "," and depth == 1 and coma is None:
            coma = j
        j += 1
    return texto[coma + 1:j - 1]


def sin_coment(t):
    out, i = [], 0
    while i < len(t):
        if t[i] == '"':
            j = t.index('"', i + 1)
            while t[j + 1:j + 2] == '"':
                j = t.index('"', j + 2)
            out.append(t[i:j + 1]); i = j + 1
        elif t.startswith("//", i):
            i = t.index("\n", i)
        else:
            out.append(t[i]); i += 1
    return "".join(out).replace("\n", " ")


est = sin_coment(arg_de(ov, ov.index("ClearCollect(\n    colSimEst,")))
filas = "Table(" + sin_coment(arg_de(ov, ov.index("ClearCollect(\n    colSimFilas,"))) + ")"
menu = "Table(" + sin_coment(arg_de(ov, ov.index("ClearCollect(\n    colSimbolos,"))) + ")"
it = sin_coment(items)

LISTAS = {
    "vacia": 'Filter(Table({ID:0,Title:"x",Codigo:"x",Forma:"x",Color:"x",Letra:"x",ColorLetra:"x",Orden:0,Estado:"x"}), false)',
    "csv_8": 'Table({ID:1,Title:"Lector de acceso (Prox.)",Codigo:"lector",Forma:"cuadrado",Color:"#FFD700",Letra:"",ColorLetra:"#000000",Orden:1,Estado:"Activo"},{ID:2,Title:"Contacto magnético",Codigo:"contacto",Forma:"cuadrado",Color:"#22B14C",Letra:"",ColorLetra:"#000000",Orden:2,Estado:"Activo"},{ID:3,Title:"Cámara fija",Codigo:"camara",Forma:"triangulo",Color:"#D13438",Letra:"",ColorLetra:"#000000",Orden:3,Estado:"Activo"},{ID:4,Title:"Cámara PTZ",Codigo:"camaraI",Forma:"circulo",Color:"#D13438",Letra:"",ColorLetra:"#000000",Orden:4,Estado:"Activo"},{ID:5,Title:"Teclado de alarma",Codigo:"teclado",Forma:"circulo",Color:"#0078D4",Letra:"",ColorLetra:"#000000",Orden:5,Estado:"Activo"},{ID:6,Title:"Sirena de Puerta de Emergencia",Codigo:"sirena",Forma:"estrella",Color:"#8B2FC9",Letra:"",ColorLetra:"#000000",Orden:6,Estado:"Activo"},{ID:7,Title:"Sensor de presencia",Codigo:"presencia",Forma:"anillo",Color:"#FFFFFF",Letra:"",ColorLetra:"#000000",Orden:7,Estado:"Activo"},{ID:8,Title:"Lector biométrico",Codigo:"biometrico",Forma:"cuadrado",Color:"#FF69B4",Letra:"B",ColorLetra:"#000000",Orden:8,Estado:"Activo"})',
    "mixta": 'Table({ID:1,Title:"Lector de acceso (Prox.)",Codigo:"lector",Forma:"cuadrado",Color:"#FFD700",Letra:"",ColorLetra:"#000000",Orden:1,Estado:"Activo"},{ID:2,Title:"Contacto magnético",Codigo:"contacto",Forma:"cuadrado",Color:"#22B14C",Letra:"",ColorLetra:"#000000",Orden:2,Estado:"Activo"},{ID:3,Title:"Cámara fija",Codigo:"camara",Forma:"triangulo",Color:"#D13438",Letra:"",ColorLetra:"#000000",Orden:3,Estado:"Activo"},{ID:4,Title:"Cámara PTZ",Codigo:"camaraI",Forma:"circulo",Color:"#D13438",Letra:"",ColorLetra:"#000000",Orden:4,Estado:"Activo"},{ID:5,Title:"Teclado de alarma",Codigo:"teclado",Forma:"circulo",Color:"#0078D4",Letra:"",ColorLetra:"#000000",Orden:5,Estado:"Activo"},{ID:6,Title:"Sirena de Puerta de Emergencia",Codigo:"sirena",Forma:"estrella",Color:"#8B2FC9",Letra:"",ColorLetra:"#000000",Orden:6,Estado:"Activo"},{ID:7,Title:"Sensor de presencia",Codigo:"presencia",Forma:"anillo",Color:"#FFFFFF",Letra:"",ColorLetra:"#000000",Orden:7,Estado:"Activo"},{ID:8,Title:"Lector biométrico",Codigo:"biometrico",Forma:"cuadrado",Color:"#FF69B4",Letra:"B",ColorLetra:"#000000",Orden:8,Estado:"Activo"},{ID:20,Title:"Nuevo hex",Codigo:"s|hexagono|H|#000000|1",Forma:"hexagono",Color:"#FFD700",Letra:"H",ColorLetra:"",Orden:0,Estado:"Activo"},'
             '{ID:21,Title:"Manual",Codigo:"",Forma:"rombo",Color:"#004E8C",Letra:"",ColorLetra:"",Orden:10,Estado:""},'
             '{ID:22,Title:"Viejo",Codigo:"s|circulo||#000000|1",Forma:"circulo",Color:"#000000",Letra:"",ColorLetra:"",Orden:11,Estado:"Inactivo"},'
             '{ID:23,Title:"Teclado sin color",Codigo:"teclado",Forma:"circulo",Color:"",Letra:"",ColorLetra:"",Orden:12,Estado:"Activo"},'
             '{ID:24,Title:"Presencia azul",Codigo:"presencia",Forma:"anillo",Color:"#0000FF",Letra:"",ColorLetra:"",Orden:13,Estado:"Activo"},'
             '{ID:25,Title:"Sirena inactiva",Codigo:"sirena",Forma:"estrella",Color:"#8B2FC9",Letra:"",ColorLetra:"",Orden:14,Estado:"Inactivo"})',
}
lineas = []
for nombre, lista in LISTAS.items():
    for abiertas in ('"|"', '"|Otros símbolos|"'):
        lineas.append(
            f"With({{colSimEst: {est}, colSimLista: {lista}}}, With({{colSimFilas: {filas}}}, With({{colSimbolos: {menu}, "
            f"gblSimAbiertas: {abiertas}}}, \"{nombre} {abiertas[1:-1]} => \" & Concat({it}, Ord & \"|\" & If(EsCat, \"CARPETA \", \"\") & Nom & "
            f"If(EsCat, \"\", \" [\" & Cod & \"] \" & Col & \" icono \" & Icono), \" ## \"))))")
open("catalogo.txt", "w", encoding="utf-8").write("\n".join(lineas) + "\n")
r = subprocess.run(["dotnet", "D:/ClaudeTemp/OPPS-final/pfx_eval/bin/Release/net8.0/PfxEval.dll", "catalogo.txt"],
                   capture_output=True, text=True, encoding="utf-8")
for l in r.stdout.splitlines():
    if l.startswith("ERR"):
        print(l[:400])
    elif " => " in l:
        res = l.split(" => ", 1)[1]
        print(res.replace(" ## ", "\n      ")[:4000])
        print()
