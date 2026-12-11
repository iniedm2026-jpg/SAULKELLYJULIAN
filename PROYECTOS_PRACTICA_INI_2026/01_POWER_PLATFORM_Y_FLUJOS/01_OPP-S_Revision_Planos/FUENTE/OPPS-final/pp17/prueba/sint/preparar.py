# -*- coding: utf-8 -*-
"""Archivo de prueba con los 3 símbolos oficiales de prueba (grupo «Sistema de alarma contra incendio», convertidos por
la pantalla Símbolos) a 48, 24, 12, 8, 4 y 2 px, girado el que gira, junto a estándar y de siempre, con la leyenda;
sobre un plano. Fórmulas reales del editor PP-17 (PfxRun); colSimEst = 22 estándar + los oficiales de la lista."""
import json, sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import SIMBOLOS, codigo  # noqa: E402
B = "D:/ClaudeTemp/OPPS-final/pp17/prueba/sint"
f = json.load(open("D:/ClaudeTemp/OPPS-final/pp17/prueba/corpus/f_nuevo.json", encoding="utf-8"))
conv = json.load(open("D:/ClaudeTemp/OPPS-final/pp17/prueba/conv_salida.json", encoding="utf-8"))
OFI = [("s|e:o51||#000000|e", "Estación manual de alarma", conv["estacion_manual_incendio.svg"][3:]),
       ("s|e:o52||#000000|e", "Detector de humo", conv["detector_humo.svg"][3:]),
       ("s|e:o53||#000000|e", "Sirena de incendio", conv["sirena_incendio.svg"][3:])]
f["simest"] = ([{"CodE": codigo(c), "Cat": cat, "Nom": nom, "Dib": dib} for c, cat, nom, g, dib in SIMBOLOS]
               + [{"CodE": c, "Cat": "Sistema de alarma contra incendio", "Nom": n, "Dib": d} for c, n, d in OFI])
lineas = [f"<path d='M0 {y}H1000' stroke='#000' stroke-width='4'/>" for y in (60, 160, 260, 360)]
lineas += [f"<path d='M{x} 0V420' stroke='#000' stroke-width='{2 if x % 20 == 0 else 1}'/>" for x in (200, 300, 380, 440, 490, 530)]
open(f"{B}/plano.svg", "w", encoding="utf-8").write("<svg xmlns='http://www.w3.org/2000/svg' width='1000' height='420' viewBox='0 0 1000 420'>"
                                                   "<rect width='1000' height='420' fill='#FFFFFF'/>" + "".join(lineas) + "</svg>")
formas = []


def forma(tipo, x, y, w, h, texto, ang=0, op=100, color="#000000"):
    formas.append(f'{{Id:{len(formas) + 1},Tipo:"{tipo}",X:{x},Y:{y},W:{w},H:{h},Color:"{color}",Grosor:8,Opacidad:{op},'
                  f'Texto:"{texto}",Num:0,Tam:56,Ang:{ang}}}')


for fila, (c, n, d) in enumerate(OFI):
    for t, x in zip([48, 24, 12, 8, 4, 2], [200, 300, 380, 440, 490, 530]):
        forma(c, x, 60 + fila * 100, t, t, n)
forma(OFI[2][0], 620, 60, 40, 40, OFI[2][1], ang=90)
forma(OFI[1][0], 620, 160, 40, 40, OFI[1][1], op=50)
forma(codigo("sirena"), 620, 260, 40, 40, "Sirena / bocina")
forma("lector", 620, 360, 30, 30, "Lector de acceso (Prox.)", color="#FFD700")
forma("leyenda", 760, 20, 230, 380, "Leyenda")
f["despues"] = "ClearCollect(colFormas, Table(" + ",".join(formas) + f")); Set(gblContador, {len(formas)}); Set(gblVerLeyenda, true)"
json.dump(f, open(f"{B}/f_sint.json", "w", encoding="utf-8"), ensure_ascii=False)
open(f"{B}/pares.txt", "w", encoding="utf-8").write(f"{B}/plano.svg|{B}/s1.svg|{B}/s1.json\n")
g = dict(f); g.pop("despues")
json.dump(g, open(f"{B}/f_rt.json", "w", encoding="utf-8"), ensure_ascii=False)
open(f"{B}/pares_rt.txt", "w", encoding="utf-8").write(f"{B}/s1.svg|{B}/s1_rt.svg|{B}/s1_rt.json\n")
print(len(formas), "formas")
