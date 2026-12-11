# -*- coding: utf-8 -*-
"""Archivo de prueba con los 22 símbolos estándar (48 a 2 px, giro, opacidad, tamaño no cuadrado), algunos de siempre
y de scrSimbolos, y la leyenda; sobre un plano con líneas negras. Se arma con las fórmulas reales del editor (PfxRun):
s1.svg = archivo guardado; s1_rt.svg = el mismo archivo abierto otra vez y guardado (debe ser idéntico)."""
import json
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import SIMBOLOS, codigo  # noqa: E402

B = "D:/ClaudeTemp/OPPS-final/pp12/prueba/sint"
f = json.load(open("D:/ClaudeTemp/OPPS-final/pp12/prueba/corpus/f_nuevo.json", encoding="utf-8"))

# Plano: muros (4 px), tabiques (2 px), ejes finos (1 px) y una diagonal.
lineas = []
for y in range(60, 1200, 100):
    lineas.append(f"<path d='M0 {y}H1600' stroke='#000' stroke-width='4'/>")
for x in (200, 300, 380, 440, 490, 530, 1000, 1100, 1180, 1240, 1290, 1330):
    lineas.append(f"<path d='M{x} 0V1200' stroke='#000' stroke-width='{2 if x % 20 == 0 else 1}'/>")
lineas.append("<path d='M0 0L1600 1200' stroke='#000' stroke-width='2'/>")
open(f"{B}/plano.svg", "w", encoding="utf-8").write(
    "<svg xmlns='http://www.w3.org/2000/svg' width='1600' height='1200' viewBox='0 0 1600 1200'>"
    "<rect width='1600' height='1200' fill='#FFFFFF'/>" + "".join(lineas) + "</svg>")

TAM = [48, 24, 12, 8, 4, 2]
XS = [200, 300, 380, 440, 490, 530]
formas = []


def forma(tipo, x, y, w, h, texto, ang=0, op=100, color="#000000"):
    formas.append(f'{{Id:{len(formas) + 1},Tipo:"{tipo}",X:{x},Y:{y},W:{w},H:{h},Color:"{color}",Grosor:8,Opacidad:{op},'
                  f'Texto:"{texto}",Num:0,Tam:56,Ang:{ang}}}')


for i, (clave, cat, nom, gira, d) in enumerate(SIMBOLOS):
    lado, fila = divmod(i, 11)
    y = 60 + fila * 100
    for t, x in zip(TAM, XS):
        forma(codigo(clave), x + lado * 800, y, t, t, nom)
# Giro, opacidad y tamaño no cuadrado.
forma(codigo("cctv"), 640, 60, 40, 40, "Cámara CCTV", ang=45)
forma(codigo("sirena"), 700, 160, 40, 40, "Sirena / bocina", ang=90)
forma(codigo("lectorTarjeta"), 640, 160, 40, 40, "Lector de tarjeta", op=50)
forma(codigo("barrera"), 650, 260, 70, 35, "Barrera vehicular")
# De siempre y de scrSimbolos (siguen igual).
forma("lector", 640, 360, 30, 30, "Lector de acceso (Prox.)", color="#FFD700")
forma("camara", 700, 360, 30, 30, "Cámara fija", ang=30, color="#D13438")
forma("s|hexagono|H|#000000|t5", 640, 460, 30, 30, "Prueba hexágono", color="#00B7C3")
forma("leyenda", 1400, 40, 190, 1120, "Leyenda")
f["despues"] = ("ClearCollect(colFormas, Table(" + ",".join(formas) + f")); Set(gblContador, {len(formas)}); Set(gblVerLeyenda, true)")
json.dump(f, open(f"{B}/f_sint.json", "w", encoding="utf-8"), ensure_ascii=False)
open(f"{B}/pares.txt", "w", encoding="utf-8").write(f"{B}/plano.svg|{B}/s1.svg|{B}/s1.json\n")
g = dict(f)
g.pop("despues")
json.dump(g, open(f"{B}/f_rt.json", "w", encoding="utf-8"), ensure_ascii=False)
open(f"{B}/pares_rt.txt", "w", encoding="utf-8").write(f"{B}/s1.svg|{B}/s1_rt.svg|{B}/s1_rt.json\n")
print(len(formas), "formas")
