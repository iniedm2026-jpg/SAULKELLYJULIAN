# -*- coding: utf-8 -*-
"""Pasa los SVG generados por DxfASvg por el convertidor REAL de la pantalla (intérprete Power Fx) y arma una hoja de vista previa."""
import glob, os, sys, html
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp17/prueba")
os.chdir("D:/ClaudeTemp/OPPS-final/pp17/prueba")
import conv  # noqa
archivos = sorted(glob.glob("D:/ClaudeTemp/OPPS-final/pp18/svg/*.svg"))
textos = [(os.path.basename(f)[:-4], open(f, encoding="utf-8").read()) for f in archivos]
res = conv.convertir(textos)
filas = ""
for nombre, original in textos:
    r = res.get(nombre, "SIN RESULTADO")
    ok = r.startswith("OK|")
    print(nombre, "=>", "OK" if ok else r[:300], "| largo", len(r))
    dib = r[3:] if ok else ""
    # vista del símbolo como lo dibuja el editor: {k}=negro, {t}=grosor de letra
    sub = lambda k, t, n: dib.replace("{k}", k).replace("{t}", t).replace("{n}", n)
    vista = (f"<g fill='#FFFFFF' stroke='#FFFFFF' stroke-width='7'>{sub('#FFFFFF', '3', '7')}</g>"
             f"<g fill='#FFFFFF' stroke='#000000' stroke-width='4'>{sub('#000000', '0', '4')}</g>")
    filas += (f"<tr><td>{html.escape(nombre)}</td><td style='width:220px'>{original.replace('<svg ', '<svg width=200 height=200 ')}</td>"
              f"<td style='width:220px;background:#d9d9d9'><svg width='200' height='200' viewBox='-50 -50 100 100'><path d='M-50 0 H50 M0 -50 V50' stroke='#555' stroke-width='1.5'/>{vista}</svg></td>"
              f"<td>{'acepta' if ok else html.escape(r[:200])}</td></tr>")
open("D:/ClaudeTemp/OPPS-final/pp18/vista.html", "w", encoding="utf-8").write(
    "<html><body style='font-family:Segoe UI'><table border=1 cellpadding=6><tr><th>DXF</th><th>SVG del script</th><th>Tras el convertidor de la app</th><th>Resultado</th></tr>"
    + filas + "</table></body></html>")
