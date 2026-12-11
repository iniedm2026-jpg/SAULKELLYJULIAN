# -*- coding: utf-8 -*-
"""Hojas de prueba de los símbolos estándar (PP-12). Uso: py -I hoja.py <salida_dir>
  grande.html : cada símbolo a 90 px (para comparar con la imagen de referencia)
  plano.html  : a tamaño real (48 a 2 px) sobre un plano con líneas negras, sin zoom
  zoom.html   : los de 8, 4 y 2 px ampliados como vector (x12, x24, x48)
"""
import sys
import urllib.parse

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import SIMBOLOS, dibujar  # noqa: E402

OUT = sys.argv[1]


def svg(w, h, cuerpo, vb=None, fondo=""):
    vb = vb or f"0 0 {w} {h}"
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='{vb}'>" + fondo + cuerpo + "</svg>")


def img(s):
    return "<img src=\"data:image/svg+xml;utf8," + urllib.parse.quote(s, safe="") + "\">"


css = ("<style>body{font:12px Segoe UI;margin:8px;background:#fff} td{padding:2px 6px;vertical-align:middle} "
       "img{display:block;image-rendering:auto} .n{width:190px}</style>")

# 1) grande
filas = []
for clave, cat, nom, gira, d in SIMBOLOS:
    filas.append(f"<tr><td class=n>{cat}<br><b>{nom}</b></td><td>"
                 + img(svg(170, 130, dibujar(d, 70, 65, 90, 90))) + "</td></tr>")
open(f"{OUT}/grande.html", "w", encoding="utf-8").write(
    "<html><head>" + css + "</head><body><table>" + "".join(filas[:11]) + "</table><table style='position:absolute;left:420px;top:8px'>"
    + "".join(filas[11:]) + "</table></body></html>")

# 2) plano: celda de 70 x 60 con líneas negras de plano (muro grueso, líneas finas y diagonal) y el símbolo encima
TAM = [48, 24, 16, 12, 8, 4, 2]


def plano(w, h):
    return (f"<rect width='{w}' height='{h}' fill='#fff'/>"
            f"<path d='M0 {h // 2 + 0.5}H{w}M{w // 2 + 0.5} 0V{h}' stroke='#000' stroke-width='3'/>"
            f"<path d='M0 0L{w} {h}M0 {h // 2 - 8.5}H{w}M{w // 2 + 7.5} 0V{h}' stroke='#000' stroke-width='1'/>")


filas = []
for clave, cat, nom, gira, d in SIMBOLOS:
    celdas = "".join("<td>" + img(svg(78, 64, dibujar(d, 34, 32, t, t), fondo=plano(78, 64))) + "</td>" for t in TAM)
    filas.append(f"<tr><td class=n>{nom}</td>{celdas}</tr>")
open(f"{OUT}/plano.html", "w", encoding="utf-8").write(
    "<html><head>" + css + "</head><body><table><tr><td></td>" + "".join(f"<td>{t} px</td>" for t in TAM) + "</tr>"
    + "".join(filas) + "</table></body></html>")

# 3) zoom vectorial: el mismo dibujo de 8, 4 y 2 px visto de cerca (como al acercar el editor o el PDF)
filas = []
for clave, cat, nom, gira, d in SIMBOLOS:
    celdas = ""
    for t, z in ((8, 12), (4, 24), (2, 48)):
        caja = t * 2.2
        celdas += "<td>" + img(svg(int(caja * z), int(caja * z), dibujar(d, 20, 20, t, t),
                                   vb=f"{20 - caja / 2} {20 - caja / 2} {caja} {caja}",
                                   fondo="<rect x='0' y='0' width='40' height='40' fill='#fff'/>"
                                   f"<path d='M0 {20 + t * 0.3}H40' stroke='#000' stroke-width='{t * 0.08}'/>")) + "</td>"
    filas.append(f"<tr><td class=n>{nom}</td>{celdas}</tr>")
open(f"{OUT}/zoom.html", "w", encoding="utf-8").write(
    "<html><head>" + css + "</head><body><table><tr><td></td><td>8 px x12</td><td>4 px x24</td><td>2 px x48</td></tr>"
    + "".join(filas) + "</table></body></html>")
print("ok")
