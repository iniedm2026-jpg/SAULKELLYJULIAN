# -*- coding: utf-8 -*-
"""Maqueta del panel "Símbolos" (galSimbolos_3) con las medidas de la app: filas de 46 px, icono 33 x 46 en X = 14 con
lienzo 44 x 44, nombre en X = 50 (Segoe UI 9 semibold), carpetas con Fill RGBA(232, 239, 246) (Segoe UI 11 semibold)."""
import sys
import urllib.parse

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import CATEGORIAS, SIMBOLOS, dibujar  # noqa: E402


def icono(d):
    s = ("<svg xmlns='http://www.w3.org/2000/svg' width='44' height='44' viewBox='0 0 44 44'>" + dibujar(d, 20, 22, 28, 28)
         + "</svg>")
    return "data:image/svg+xml;utf8," + urllib.parse.quote(s, safe="")


def panel(abiertas, sel=None):
    filas = []
    for c in CATEGORIAS:
        n = sum(1 for x in SIMBOLOS if x[1] == c)
        flecha = "▼" if c in abiertas else "▶"
        filas.append(f"<div class='fila'><div class='car'>{flecha}&nbsp;&nbsp;&nbsp;{c} ({n})</div></div>")
        if c in abiertas:
            for clave, cat, nom, g, d in SIMBOLOS:
                if cat == c:
                    fondo = " sel" if clave == sel else ""
                    filas.append(f"<div class='fila{fondo}'><img src=\"{icono(d)}\"><span>{nom}</span></div>")
    return "<div class='gal'>" + "".join(filas) + "</div>"


css = """<style>body{margin:10px;font-family:'Segoe UI';background:#fff;display:flex;gap:18px;align-items:flex-start}
.tit{color:#003054;font-weight:600;font-size:14pt;height:26px;margin-bottom:6px}
.gal{width:320px;border:1px solid #dcdcdc;background:#fafafa;max-height:none}
.fila{height:46px;position:relative;margin-bottom:2px}
.fila.sel{background:rgba(0,62,108,0.16)}
.fila img{position:absolute;left:14px;top:0;width:33px;height:46px;object-fit:contain}
.fila span{position:absolute;left:56px;top:2px;height:44px;display:flex;align-items:center;font-size:9pt;font-weight:600;color:#323130}
.car{position:absolute;left:0;top:3px;width:100%;height:40px;background:#e8eff6;color:#003054;font-size:11pt;font-weight:600;
display:flex;align-items:center;padding-left:10px;box-sizing:border-box}</style>"""
html = ("<html><head><meta charset='utf-8'>" + css + "</head><body>"
        "<div><div class='tit'>Símbolos (al abrir el editor)</div>" + panel([]) + "</div>"
        "<div><div class='tit'>Control de acceso y Video abiertos</div>" + panel(["Control de acceso", "Video"], sel="lectorBio") + "</div>"
        "<div><div class='tit'>Alarma abierta</div>" + panel(["Alarma"], sel="panico") + "</div>"
        "</body></html>")
open("D:/ClaudeTemp/OPPS-final/pp12/prueba/panel.html", "w", encoding="utf-8").write(html)
print("ok")
