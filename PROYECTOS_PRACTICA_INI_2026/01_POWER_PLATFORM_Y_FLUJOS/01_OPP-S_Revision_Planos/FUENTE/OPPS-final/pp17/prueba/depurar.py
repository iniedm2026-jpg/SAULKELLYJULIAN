# -*- coding: utf-8 -*-
import subprocess, sys
exec(open("conv.py", encoding="utf-8").read().split('if __name__')[0])
svg = open("D:/ClaudeTemp/OPPS-final/pp17/svg_prueba/" + sys.argv[1], encoding="utf-8").read()
partes = [p.strip() for p in sin_coment(CONV).replace("ZSVG", literal(svg), 1).split(");\n")] if False else None
f = sin_coment(CONV).replace("ZSVG", literal(svg), 1)
# Partir por sentencias de primer nivel (';' fuera de paréntesis y cadenas).
st, depth, cur, i = [], 0, "", 0
while i < len(f):
    ch = f[i]
    if ch == '"':
        j = f.index('"', i + 1)
        while f[j + 1:j + 2] == '"':
            j = f.index('"', j + 2)
        cur += f[i:j + 1]; i = j + 1; continue
    if ch in "([{": depth += 1
    if ch in ")]}": depth -= 1
    if ch == ";" and depth == 0:
        st.append(cur); cur = ""; i += 1; continue
    cur += ch; i += 1
st.append(cur)
lin = declaraciones(CONV)
pruebas = ["Len(gblOfiS1)", "CountRows(colOfiTk) & \" \" & Concat(FirstN(colOfiTk, 6), Nom & \":\" & D, \",\")",
           "CountRows(colOfiTk2) & \" \" & Concat(Filter(colOfiTk2, Tag && !Cierra), Nom & \"[\" & DA & \"|\" & Fill & \"|\" & AVb & \"]\", \",\")",
           "gblOfiCaja.F & \" \" & gblOfiCaja.TX & \" \" & gblOfiCaja.TY & \" \" & gblOfiCaja.W",
           "Concat(colOfiTk3, Out)", "gblOfiRes"]
for k, s in enumerate(st):
    lin.append(s + "; " + pruebas[k])
open("dep.txt", "w", encoding="utf-8").write("\n".join(lin) + "\n")
r = subprocess.run(["dotnet", MUT, "dep.txt"], capture_output=True, text=True, encoding="utf-8", env={**__import__("os").environ, "MAXDEPTH": "50"})
for l in r.stdout.splitlines():
    print(l[:900])
