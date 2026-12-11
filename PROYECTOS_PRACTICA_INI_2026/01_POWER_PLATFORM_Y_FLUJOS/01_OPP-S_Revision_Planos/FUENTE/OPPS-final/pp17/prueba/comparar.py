# -*- coding: utf-8 -*-
"""Original (SVG tal cual, ajustado al cuadro) frente a la plantilla convertida dibujada como el editor (dos pasadas:
halo blanco y tinta negra) a 200 px y a 8, 16, 32 y 64 px sobre líneas de plano."""
import json, sys, urllib.parse, os
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import dibujar  # noqa: E402
res = json.load(open("conv_salida.json", encoding="utf-8"))
filas = []
for nombre, r in res.items():
    if not r.startswith("OK|"):
        filas.append(f"<tr><td>{nombre}</td><td colspan=3 style='color:#a00'>{r}</td></tr>")
        continue
    d = r[3:]
    orig = open("D:/ClaudeTemp/OPPS-final/pp17/svg_prueba/" + nombre, encoding="utf-8").read()
    uri = "data:image/svg+xml;utf8," + urllib.parse.quote(orig)
    grande = "<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'>" + dibujar(d, 110, 110, 200, 200) + "</svg>"
    plano = ("<svg xmlns='http://www.w3.org/2000/svg' width='330' height='90'><rect width='330' height='90' fill='#fff'/>"
             "<path d='M0 45H330M60 0V90M150 0V90M250 0V90' stroke='#000' stroke-width='1'/>"
             + dibujar(d, 20, 45, 8, 8) + dibujar(d, 60, 45, 16, 16) + dibujar(d, 120, 45, 32, 32) + dibujar(d, 220, 45, 64, 64) + "</svg>")
    filas.append(f"<tr><td>{nombre}</td><td><img src=\"{uri}\" style='width:200px;height:200px;object-fit:contain;border:1px dashed #bbb'></td>"
                 f"<td>{grande}</td><td>{plano}</td></tr>")
html = ("<html><head><meta charset='utf-8'><style>body{font-family:Segoe UI;margin:8px} td{padding:6px;vertical-align:middle;border-bottom:1px solid #ddd}</style></head><body>"
        "<table><tr><th>archivo</th><th>SVG original</th><th>convertido (editor, 200 px)</th><th>convertido a 8, 16, 32 y 64 px sobre un plano</th></tr>"
        + "".join(filas) + "</table></body></html>")
open("comparar.html", "w", encoding="utf-8").write(html)
print("ok")
