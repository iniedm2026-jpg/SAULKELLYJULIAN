"""Busca definiciones de propiedades en las plantillas de controles del .msapp (solo lectura)."""
import json
import sys

ruta = r"D:\ClaudeTemp\OPPS-final\analisis\F_aux\msapp_20261026\References\Templates.json"
d = json.load(open(ruta, encoding="utf-8"))
ts = d.get("UsedTemplates") or d
controles = sys.argv[1].split(",")
props = sys.argv[2].split(",")
for t in ts:
    if t.get("Name") in controles:
        tpl = t.get("Template", "")
        print("==", t.get("Name"), t.get("Version"), len(tpl))
        for p in props:
            clave = 'name="' + p + '"'
            i = tpl.find(clave)
            if i < 0:
                print("   ", p, "NO")
            else:
                print("   ", p, tpl[max(0, i - 40): i + 300].replace("\n", " "))
