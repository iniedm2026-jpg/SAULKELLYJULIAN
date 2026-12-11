# -*- coding: utf-8 -*-
"""Prueba el decodificador REAL (pfx/base64.pfx) con los SVG de prueba codificados en base64 (como los da JSON con
IncludeBinaryData). El intérprete no tiene ParseJSON: se compara el texto JSON que arma (decodificado en Python)."""
import base64, glob, json, os, re, subprocess, sys
exec(open("conv.py", encoding="utf-8").read().split("def declaraciones")[0])
B = open("D:/ClaudeTemp/OPPS-final/pp17/pfx/base64.pfx", encoding="utf-8").read()
f = sin_coment(B)
f = f.replace("IfError(         Text(             ParseJSON(", "IfError(         Text(             (")
i = B.index("ClearCollect(\n    colOfiBy,")
tipo = sin_coment(arg_de(B, i))
lin = ['@gblOfiB64=""', f"@colOfiBy=Filter({tipo}, false)", '@gblOfiSvgTexto=""']
arch = sorted(glob.glob("D:/ClaudeTemp/OPPS-final/pp17/svg_prueba/*.svg"))
for a in arch:
    raw = open(a, "rb").read()
    if a.endswith("detector_humo.svg"):
        raw = b"\xef\xbb\xbf" + raw.replace(b"Capa 1", "Capa 1 – señal".encode("utf-8"))  # BOM y acentos
    uri = json.dumps("data:image/svg+xml;base64," + base64.b64encode(raw).decode())
    lin.append(f.replace("ZURI", '"' + uri.replace('"', '""') + '"', 1) + f'; "{os.path.basename(a)}" & "=>" & gblOfiSvgTexto')
open("b64.txt", "w", encoding="utf-8").write("\n".join(lin) + "\n")
r = subprocess.run(["dotnet", MUT, "b64.txt"], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "MAXDEPTH": "50"})
for l in r.stdout.splitlines():
    m = re.match(r'OK  => "(\S+?)=>(.*)" \|\| LOG:', l, re.S)
    if not m:
        print(l[:300]); continue
    nombre, js = m.group(1), m.group(2).replace('""', '"')
    texto = json.loads(js)
    raw = open("D:/ClaudeTemp/OPPS-final/pp17/svg_prueba/" + nombre, "rb").read()
    esperado = raw.decode("utf-8")
    if nombre == "detector_humo.svg":
        esperado = "\ufeff" + esperado.replace("Capa 1", "Capa 1 – señal")
    print(nombre, "idéntico:", texto == esperado, len(texto))
