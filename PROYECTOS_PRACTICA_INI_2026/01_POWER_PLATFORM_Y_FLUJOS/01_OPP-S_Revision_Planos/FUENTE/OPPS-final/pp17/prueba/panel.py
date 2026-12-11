# -*- coding: utf-8 -*-
"""Vista previa (maqueta con el mismo dibujo del editor): panel «Símbolos» del editor con el grupo nuevo abierto y los
3 símbolos de prueba sobre un plano a 8, 16, 32 y 64 px."""
import json, sys, urllib.parse
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import CATEGORIAS, SIMBOLOS, dibujar  # noqa: E402
conv = json.load(open("conv_salida.json", encoding="utf-8"))
NUEVOS = [("Estación manual de alarma", conv["estacion_manual_incendio.svg"][3:]), ("Detector de humo", conv["detector_humo.svg"][3:]),
          ("Sirena de incendio", conv["sirena_incendio.svg"][3:])]


def icono(d):
    s = "<svg xmlns='http://www.w3.org/2000/svg' width='44' height='44' viewBox='0 0 44 44'>" + dibujar(d, 22, 22, 28, 28) + "</svg>"
    return "data:image/svg+xml;utf8," + urllib.parse.quote(s, safe="")


filas = []
grupos = [(c, [(n, d) for k, cat, n, g, d in SIMBOLOS if cat == c]) for c in CATEGORIAS] + [("Sistema de alarma contra incendio", NUEVOS), ("Otros símbolos", [])]
for c, simb in grupos:
    abierto = c == "Sistema de alarma contra incendio"
    filas.append(f"<div class='fila'><div class='car'>{'▼' if abierto else '▶'}&nbsp;&nbsp;&nbsp;{c} ({len(simb) if simb else 8})</div></div>")
    if abierto:
        for n, d in simb:
            filas.append(f"<div class='fila'><img src=\"{icono(d)}\"><span>{n}</span></div>")
plano = ("<svg xmlns='http://www.w3.org/2000/svg' width='420' height='300'><rect width='420' height='300' fill='#fff'/>"
         "<path d='M0 50H420M0 150H420M0 250H420M70 0V300M150 0V300M260 0V300' stroke='#000' stroke-width='1.5'/>")
for i, (n, d) in enumerate(NUEVOS):
    y = 50 + i * 100
    plano += dibujar(d, 30, y, 8, 8) + dibujar(d, 70, y, 16, 16) + dibujar(d, 150, y, 32, 32) + dibujar(d, 300, y, 64, 64)
plano += "</svg>"
css = """<style>body{margin:12px;font-family:'Segoe UI';background:#fff;display:flex;gap:28px;align-items:flex-start}
.tit{color:#003054;font-weight:600;font-size:14pt;height:28px;margin-bottom:6px}
.gal{width:330px;border:1px solid #dcdcdc;background:#fafafa}
.fila{height:46px;position:relative;margin-bottom:2px}
.fila img{position:absolute;left:1px;top:1px;width:44px;height:44px}
.fila span{position:absolute;left:0;top:0;width:328px;height:46px;display:flex;align-items:center;padding-left:58px;box-sizing:border-box;font-size:9pt;font-weight:600;color:#323130}
.car{position:absolute;left:0;top:3px;width:100%;height:40px;background:#e8eff6;color:#003054;font-size:11pt;font-weight:600;display:flex;align-items:center;padding-left:10px;box-sizing:border-box}</style>"""
html = ("<html><head><meta charset='utf-8'>" + css + "</head><body>"
        "<div><div class='tit'>Panel «Símbolos» del editor</div><div class='gal'>" + "".join(filas) + "</div></div>"
        "<div><div class='tit'>Sobre un plano: 8, 16, 32 y 64 px</div>" + plano + "</div></body></html>")
open("panel.html", "w", encoding="utf-8").write(html)
print("ok")
