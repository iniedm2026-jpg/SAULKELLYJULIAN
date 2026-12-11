# -*- coding: utf-8 -*-
"""Maqueta de galSimbolos_3 y galEditadas_3 con las medidas del archivo (antes: publicada; después: PP-13)."""
import sys, urllib.parse
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import CATEGORIAS, SIMBOLOS, dibujar  # noqa: E402

VIEJOS = [("Lector de acceso (Prox.)", "<rect x='7' y='7' width='30' height='30' fill='#FFD700' stroke='#000000' stroke-width='2'/>"),
          ("Contacto magnético", "<rect x='7' y='7' width='30' height='30' fill='#22B14C' stroke='#000000' stroke-width='2'/>"),
          ("Cámara fija", "<polygon points='22,8 36,34 8,34' fill='#D13438' stroke='#000000' stroke-width='2'/>"),
          ("Cámara PTZ", "<circle cx='22' cy='22' r='13' fill='#D13438' stroke='#000000' stroke-width='2'/>"),
          ("Teclado de alarma", "<circle cx='22' cy='22' r='13' fill='#0078D4' stroke='#000000' stroke-width='2'/>"),
          ("Sirena de Puerta de Emergencia", "<polygon points='22,6 26,17 37,17 28,24 31,35 22,29 13,35 16,24 7,17 18,17' fill='#8B2FC9' stroke='#000000' stroke-width='2'/>"),
          ("Sensor de presencia", "<circle cx='22' cy='22' r='12' fill='none' stroke='#FFFFFF' stroke-width='7'/><circle cx='22' cy='22' r='15' fill='none' stroke='#000000' stroke-width='2'/><circle cx='22' cy='22' r='8' fill='none' stroke='#000000' stroke-width='2'/>"),
          ("Lector biométrico", "<rect x='7' y='7' width='30' height='30' fill='#FF69B4' stroke='#000000' stroke-width='2'/><text x='22' y='23' font-family='Segoe UI, Arial, sans-serif' font-size='20' font-weight='bold' fill='#000000' text-anchor='middle' dominant-baseline='central'>B</text>")]


def uri(icono):
    s = "<svg xmlns='http://www.w3.org/2000/svg' width='44' height='44' viewBox='0 0 44 44'>" + icono + "</svg>"
    return "data:image/svg+xml;utf8," + urllib.parse.quote(s, safe="")


def panel(abiertas, nuevo, ancho=330):
    tw = ancho - 2 - 17  # borde y barra
    filas = []
    cats = {c: [(nom, dibujar(d, 20, 22, 28, 28)) for clave, cat, nom, g, d in SIMBOLOS if cat == c] for c in CATEGORIAS}
    cats["Otros símbolos"] = VIEJOS
    for c, items in cats.items():
        flecha = "▼" if c in abiertas else "▶"
        filas.append(f"<div class='fila'><div class='car'>{flecha}&nbsp;&nbsp;&nbsp;{c} ({len(items)})</div></div>")
        if c in abiertas:
            for nom, ico in items:
                if nuevo:   # imgSimIcono_3 X 4, W 46; lblSimNom_3 X 1, PaddingLeft 58, W tw - 2
                    img = f"<img src=\"{uri(ico)}\" style='left:4px;width:46px'>"
                    lbl = f"<span style='left:1px;width:{tw - 2 - 58}px;padding-left:58px'>{nom}</span>"
                else:       # publicada: imgSimIcono_3 X 0, W 33; lblSimNom_3 X 1, PaddingLeft 6
                    img = f"<img src=\"{uri(ico)}\" style='left:0;width:33px'>"
                    lbl = f"<span style='left:1px;width:{tw - 52 - 6}px;padding-left:6px'>{nom}</span>"
                filas.append(f"<div class='fila'>{img}{lbl}</div>")
    return f"<div class='gal' style='width:{ancho}px'>" + "".join(filas) + "</div>"


PAPELERA = ("<svg viewBox='0 0 24 24' width='30' height='30'><path fill='none' stroke='#B80000' stroke-width='1.6' "
            "d='M4 6h16M9 6V4h6v2M6 6l1 14h10l1-14M10 10v7M14 10v7'/></svg>")


def editadas(nuevo, ancho=300):
    tw = ancho - 2
    nombres = ["PA Sist_img2-2026-11-26-12-41-07.svg"]
    filas = []
    for n in nombres:
        if nuevo:
            filas.append(f"<div class='fila2'><span style='left:1px;width:{tw - 4 - 40}px;padding-left:40px'>{n}</span>"
                         f"<div class='ico' style='left:4px;top:11px' title='Borrar este registro'>{PAPELERA}</div></div>")
        else:
            filas.append(f"<div class='fila2'><span style='left:1px;width:{tw - 112 - 6}px;padding-left:6px'>{n}</span></div>")
    return f"<div class='gal2' style='width:{ancho}px'>" + "".join(filas) + "</div>"


css = """<style>body{margin:10px;font-family:'Segoe UI';background:#fff;display:flex;gap:22px;align-items:flex-start}
.tit{color:#003054;font-weight:600;font-size:14pt;height:26px;margin-bottom:6px}
.gal,.gal2{border:1px solid #dcdcdc;background:#fafafa}
.fila{height:46px;position:relative;margin-bottom:2px}.fila2{height:52px;position:relative;margin-bottom:2px}
.fila img{position:absolute;top:0;height:46px;object-fit:contain}
.fila span,.fila2 span{position:absolute;top:2px;height:44px;display:flex;align-items:center;font-size:9pt;color:#323130}
.fila span{font-weight:600}.fila2 span{top:4px}
.ico{position:absolute;width:30px;height:30px}
.car{position:absolute;left:0;top:3px;width:100%;height:40px;background:#e8eff6;color:#003054;font-size:11pt;font-weight:600;
display:flex;align-items:center;padding-left:10px;box-sizing:border-box}</style>"""
html = ("<html><head><meta charset='utf-8'>" + css + "</head><body>"
        "<div><div class='tit'>Antes (publicada)</div>" + panel(["Control de acceso"], False) + "<br><div class='tit'>Editadas en esta sesión (1)</div>" + editadas(False) + "</div>"
        "<div><div class='tit'>Ahora: Control de acceso</div>" + panel(["Control de acceso"], True) + "<br><div class='tit'>Editadas en esta sesión (1)</div>" + editadas(True) + "</div>"
        "<div><div class='tit'>Ahora: Otros símbolos</div>" + panel(["Otros símbolos", "Video"], True) + "</div>"
        "</body></html>")
open("D:/ClaudeTemp/OPPS-final/pp13/prueba/panel.html", "w", encoding="utf-8").write(html)
print("ok")
