import sys, subprocess
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import SIMBOLOS, dibujar
from estandar_pfx import estandar
casos = []
for i, (clave, cat, nom, gira, d) in enumerate(SIMBOLOS):
    for s, sh, rot, op, x, y in ((2, 2, 0, "1", 101, 57), (4, 4, 30, "0.50", 10, 10), (7, 7, 0, "1", 33, 44), (12, 12, 355, "1", 500, 300),
                                 (13, 13, 0, "0.05", 1, 1), (25, 25, 90, "1", 77, 78), (48, 30, 0, "1", 640, 480), (100, 100, 180, "1", 50, 51)):
        lit = '"' + d.replace('"', '""') + '"'
        e = estandar(lit, x, y, s, sh, rot, f'"{op}"').replace("\n", " ")
        casos.append((e, dibujar(d, x, y, s, sh, rot, op)))
open("casos.txt", "w", encoding="utf-8").write("\n".join(e for e, _ in casos) + "\n")
r = subprocess.run(["dotnet", "D:/ClaudeTemp/OPPS-final/pfx_eval/bin/Release/net8.0/PfxEval.dll", "casos.txt"], capture_output=True, text=True, encoding="utf-8")
salidas = [l for l in r.stdout.splitlines() if l.startswith(("OK", "ERR"))]
mal = 0
for (e, esperado), l in zip(casos, salidas):
    got = l.split(" => ", 1)[1]
    if got != '"' + esperado + '"':
        mal += 1
        if mal <= 3: print("DIFERENTE\n", got[:400], "\n", esperado[:400])
print(f"casos {len(casos)}, salidas {len(salidas)}, diferentes {mal}")
print(r.stderr[:500])
