# -*- coding: utf-8 -*-
"""Miniatura, código y color de los 8 de siempre (y de los demás de la lista): PP-11 publicada vs PP-13 («Otros símbolos»)."""
import subprocess, sys, re
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
exec(open("catalogo.py", encoding="utf-8").read().split("LISTAS = {")[0])   # arg_de, sin_coment, F (PP-13)
F13 = F
filas13 = "Table(" + sin_coment(arg_de(ov, ov.index("ClearCollect(\n    colSimFilas,"))) + ")"
est13 = sin_coment(arg_de(ov, ov.index("ClearCollect(\n    colSimEst,")))
P11 = "D:/ClaudeTemp/OPPS-final/pp12/respaldo_26-11-2026/app/OPP-S/pantallas_publicada_20261124T221611Z/scrEditorImagenFinal_2.pa.yaml"
ov11 = {(c, p): v for c, p, v in u.formulas(u.cargar(open(P11, encoding="utf-8").read()))}[("scrEditorImagenFinal_2", "OnVisible")][1:]
base11 = sin_coment(arg_de(ov11, ov11.index("ClearCollect(\n    colSimBase,")))
sim11 = sin_coment(arg_de(ov11, ov11.index("ClearCollect(\n    colSimbolos,")))
exec(open("catalogo.py", encoding="utf-8").read().split("LISTAS = {")[1].split("lineas = []")[0].join(["LISTAS = {", ""]))
lineas = []
for nombre in ("csv_8", "mixta"):
    lista = LISTAS[nombre]
    lineas.append(f'With({{colSimBase: {base11}, colSimLista: {lista}}}, "P11 {nombre} => " & Concat({sim11}, Cod & "|" & Col & "|" & Icono, " ## "))')
    lineas.append(f'With({{colSimEst: {est13}, colSimLista: {lista}}}, With({{colSimFilas: {filas13}}}, "P13 {nombre} => " & Concat(Filter(colSimFilas, Cat = "Otros símbolos"), Cod & "|" & Col & "|" & Icono, " ## ")))')
open("comparar.txt", "w", encoding="utf-8").write("\n".join(lineas) + "\n")
r = subprocess.run(["dotnet", "D:/ClaudeTemp/OPPS-final/pfx_eval/bin/Release/net8.0/PfxEval.dll", "comparar.txt"], capture_output=True, text=True, encoding="utf-8")
res = {}
for l in r.stdout.splitlines():
    if l.startswith("ERR"): print(l[:300])
    m = re.search(r'(P1[13]) (\w+) => (.*)"?$', l)
    if m: res[(m.group(1), m.group(2))] = m.group(3).rstrip('"').split(" ## ")
for nombre in ("csv_8", "mixta"):
    a, b = res[("P11", nombre)], res[("P13", nombre)]
    print(nombre, "filas PP-11:", len(a), "PP-13:", len(b), "| iguales en orden:", a == b)
    for x, y in zip(a, b):
        if x != y: print("  P11", x[:200]); print("  P13", y[:200])
