# -*- coding: utf-8 -*-
"""Ejecuta con el intérprete de Power Fx (con Collect/ClearCollect) las fórmulas REALES del editor PP-14: ClearCollect y
Collect de colSimOtros, colSimFilas, colSimbolos y galSimbolos_3.Items, con varias listas OPPSsimbolos de ejemplo.
Compara «Otros símbolos» con la PP-13 (lista con los 8) y con colSimBase de la PP-11 (lista vacía)."""
import re
import subprocess
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

PP13 = "D:/ClaudeTemp/OPPS-final/pp14/pub194.yaml"
PP14 = "D:/ClaudeTemp/OPPS-final/pp14/borradores/scrEditorImagenFinal_2.pa.yaml"
P11 = "D:/ClaudeTemp/OPPS-final/pp12/respaldo_26-11-2026/app/OPP-S/pantallas_publicada_20261124T221611Z/scrEditorImagenFinal_2.pa.yaml"
MUT = "D:/ClaudeTemp/OPPS-final/pp14/prueba/pfx_mut/bin/Release/net8.0/PfxMut.dll"
src = open("D:/ClaudeTemp/OPPS-final/pp13/prueba/eval/catalogo.py", encoding="utf-8").read()
exec(src[src.index("def arg_de"):src.index("est = sin_coment")])  # arg_de, sin_coment
LISTAS = {}
exec(src[src.index("LISTAS = {"):src.index("lineas = []")])


def form(path):
    F = {(c, p): v for c, p, v in u.formulas(u.cargar(open(path, encoding="utf-8").read()))}
    return F[("scrEditorImagenFinal_2", "OnVisible")], F[("galSimbolos_3", "Items")][1:]


def llamada(texto, inicio):
    """Texto completo de la llamada que empieza en 'inicio'."""
    i = texto.index("(", inicio) + 1
    depth, j = 1, i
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
        j += 1
    return sin_coment(texto[inicio:j])


V = '{ID:%d,Title:"%s",Codigo:"%s",Forma:"%s",Color:"%s",Letra:"%s",ColorLetra:"",Orden:%d,Estado:"%s"}'
LISTAS["solo_nuevos"] = "Table(" + ",".join([V % (30, "Puerta", "s|cuadrado|P|#000000|1", "cuadrado", "#00FF00", "P", 1, "Activo"),
                                             V % (31, "Rombo azul", "s|rombo||#000000|2", "rombo", "#0000FF", "", 2, "")]) + ")"
LISTAS["viejos_inactivos"] = "Table(" + ",".join(
    [V % (i + 1, "Viejo %d" % i, c, "cuadrado", "", "", i + 1, "Inactivo") for i, c in enumerate(
        ["lector", "contacto", "camara", "camaraI", "teclado", "sirena", "presencia", "biometrico"])]
    + [V % (40, "Puerta", "s|cuadrado|P|#000000|1", "cuadrado", "#00FF00", "P", 9, "Activo")]) + ")"
LISTAS["editados"] = "Table(" + ",".join([V % (1, "Lector editado", "s|cuadrado|L|#000000|1", "cuadrado", "#FFD700", "L", 1, "Activo"),
                                          V % (2, "Contacto magnético", "contacto", "cuadrado", "#22B14C", "", 2, "Activo")]) + ")"

ov14, it14 = form(PP14)
ov13, it13 = form(PP13)
cc = llamada(ov14, ov14.index("ClearCollect(colSimOtros,"))
co = llamada(ov14, ov14.index("Collect(\n    colSimOtros,"))
est = sin_coment(arg_de(ov14, ov14.index("ClearCollect(\n    colSimEst,")))
f14 = "Table(" + sin_coment(arg_de(ov14, ov14.index("ClearCollect(\n    colSimFilas,"))) + ")"
m14 = "Table(" + sin_coment(arg_de(ov14, ov14.index("ClearCollect(\n    colSimbolos,"))) + ")"
f13 = "Table(" + sin_coment(arg_de(ov13, ov13.index("ClearCollect(\n    colSimFilas,"))) + ")"
ov11 = {(c, p): v for c, p, v in u.formulas(u.cargar(open(P11, encoding="utf-8").read()))}[("scrEditorImagenFinal_2", "OnVisible")][1:]
base11 = sin_coment(arg_de(ov11, ov11.index("ClearCollect(\n    colSimBase,")))
OTR = 'Concat(Filter(colSimFilas, Cat = "Otros símbolos"), Ord & "|" & Nom & "|" & Cod & "|" & Col & "|" & Icono, " ## ")'
lineas = []
for nombre, lista in LISTAS.items():
    lineas += ["@colSimLista=" + lista, "@colSimOtros=Filter(" + lista + ", false)"]
    lineas.append(f'{cc}; {co}; With({{colSimEst: {est}}}, With({{colSimFilas: {f14}}}, With({{colSimbolos: {m14}, gblSimAbiertas: "|Otros símbolos|"}}, '
                  f'"MENU {nombre} => " & Concat({sin_coment(it14)}, If(EsCat, "CARPETA " & Nom, Nom & " [" & Cod & "] " & Col), " ## "))))')
    lineas.append(f'{cc}; {co}; With({{colSimEst: {est}}}, With({{colSimFilas: {f14}}}, "P14 {nombre} => " & {OTR}))')
    lineas.append(f'With({{colSimEst: {est}}}, With({{colSimFilas: {f13}}}, "P13 {nombre} => " & {OTR}))')
lineas.append(f'"B11 vacia => " & Concat({base11}, Nom & "|" & Cod & "|" & Col & "|" & Icono, " ## ")')
open("catalogo.txt", "w", encoding="utf-8").write("\n".join(lineas) + "\n")
r = subprocess.run(["dotnet", MUT, "catalogo.txt"], capture_output=True, text=True, encoding="utf-8")
res = {}
for l in r.stdout.splitlines():
    if l.startswith("ERR") or "ERROR" in l:
        print(l[:500])
    m = re.search(r'=> "(MENU|P14|P13|B11) (\w+) => (.*)"$', l)
    if m:
        res[(m.group(1), m.group(2))] = [x for x in m.group(3).split(" ## ") if x]
for nombre in LISTAS:
    print("=====", nombre)
    for x in res[("MENU", nombre)]:
        print("   ", x[:150])
    p14 = [x.split("|", 1)[1] for x in res[("P14", nombre)]]
    p13 = [x.split("|", 1)[1] for x in res.get(("P13", nombre), [])]
    print("  Otros: PP-14", len(p14), "filas; PP-13", len(p13), "; iguales a PP-13:", p14 == p13,
          "; los 8 de siempre presentes:", all(any(("|" + c + "|") in ("|" + x) for x in p14) for c in
                                               ["lector", "contacto", "camara", "camaraI", "teclado", "sirena", "presencia", "biometrico"]))
b11 = res[("B11", "vacia")]
p14v = [x.split("|", 1)[1] for x in res[("P14", "vacia")]]
print("lista vacía: PP-14 «Otros» (Nom|Cod|Col|Icono) igual a colSimBase de la PP-11:", p14v == b11)
for a, b in zip(p14v, b11):
    if a != b:
        print("  P14", a[:200]); print("  B11", b[:200])
