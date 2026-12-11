# -*- coding: utf-8 -*-
"""Ejecuta el convertidor REAL (pfx/convertir.pfx, por pasos) con el intérprete de Power Fx sobre los SVG de prueba."""
import glob, json, os, re, subprocess, sys
src = open("D:/ClaudeTemp/OPPS-final/pp13/prueba/eval/catalogo.py", encoding="utf-8").read()
exec(src[src.index("def arg_de"):src.index("est = sin_coment")])
CONV = open("D:/ClaudeTemp/OPPS-final/pp17/pfx/convertir.pfx", encoding="utf-8").read()
MUT = "D:/ClaudeTemp/OPPS-final/pp16/prueba/mut/bin/Release/net8.0/PfxMut16.dll"


def literal(texto):
    partes = texto.replace("\r", "").split("\n")
    return "(" + " & Char(10) & ".join('"' + p.replace('"', '""') + '"' for p in partes) + ")"


def declaraciones(conv):
    """Variables y colecciones del convertidor, con su tipo (la misma expresión sobre un texto vacío)."""
    d = ['@gblOfiS1=""']
    for nombre, es_col in (("colOfiTk", True), ("colOfiTk2", True), ("gblOfiCaja", False), ("colOfiTk3", True)):
        i = conv.index(("ClearCollect(\n    " if es_col else "Set(\n    ") + nombre + ",")
        e = sin_coment(arg_de(conv, i))
        d.append(f"@{nombre}=" + (f"Filter({e}, false)" if es_col else e))
    d.append('@gblOfiRes=""')
    return d


def convertir(textos):
    f = sin_coment(CONV)
    lineas = declaraciones(CONV)
    for nombre, svg in textos:
        lineas.append(f.replace("ZSVG", literal(svg), 1) + f'; "{nombre} => " & gblOfiRes')
    open("conv.txt", "w", encoding="utf-8").write("\n".join(lineas) + "\n")
    r = subprocess.run(["dotnet", MUT, "conv.txt"], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "MAXDEPTH": "50"})
    res = {}
    for l in r.stdout.splitlines():
        m = re.match(r'OK  => "(\S+) => (.*)" \|\| LOG:', l)
        if m:
            res[m.group(1)] = m.group(2).replace('""', '"')
        else:
            print(l[:700])
    return res


if __name__ == "__main__":
    arch = sorted(glob.glob("D:/ClaudeTemp/OPPS-final/pp17/svg_prueba/*.svg"))
    res = convertir([(os.path.basename(a), open(a, encoding="utf-8").read()) for a in arch])
    json.dump(res, open("conv_salida.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in res.items():
        print("==", k, len(v))
        print(v[:1600])
