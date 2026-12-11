# -*- coding: utf-8 -*-
"""Piezas Power Fx de los símbolos estándar (PP-12) para el editor scrEditorImagenFinal_2.

estandar(...) devuelve la expresión que dibuja un símbolo estándar con el mismo cálculo que estandar.dibujar (Python).
tabla_est() devuelve la tabla colSimEst (CodE, Cat, Nom, Dib) que se carga en OnVisible.
"""
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import SIMBOLOS, codigo  # noqa: E402

NL = "\n"
Q = '"'


def T(e, fmt="0.0"):
    return f'Text({e}, "{fmt}", "en-US")'


def estandar(dib, x, y, s, sh, rot, op):
    """dib: expresión con la plantilla; x, y: centro; s, sh: ancho y alto (px); rot: grados (número entero);
    op: opacidad como texto ("1" o "0.xx"). Cálculo: estandar.dibujar."""
    cab = (f"With({{ zd: {dib}, zm: Min({s}, {sh}) }}, With({{ zp: Max(Min(1, zm * 8 / 100), Round(zm / 25, 0)), "
           f"zn: Max(Min(1, zm * 5 / 100), Round(zm / 25, 0)) }}, With({{ zq: 100 / (zm - zp) }}, "
           f"With({{ zw: zp * zq, zv: zn * zq, zu: 2 * Max(Min(1, zm / 4), zm * 3 / 100) * zq }},")
    grupo = ("    \"<g transform='translate(\" & " + T(f"Round({x} - {s} / 2, 0) + {s} / 2") + " & \",\" & "
             + T(f"Round({y} - {sh} / 2, 0) + {sh} / 2") + f" & \") rotate(\" & {rot} & \") scale(\" & "
             + T(f"({s} - zp) / 100", "0.0000") + " & \",\" & " + T(f"({sh} - zp) / 100", "0.0000")
             + " & \")' stroke-linejoin='round' stroke-linecap='round' font-family='Segoe UI, Arial, sans-serif' "
             + f"text-anchor='middle'\" & If({op} = \"1\", \"\", \" opacity='\" & {op} & \"'\") & \">\" &")
    halo = ("    \"<g fill='#FFFFFF' stroke='#FFFFFF' stroke-width='\" & " + T("zw + zu") + " & \"'>\" & "
            "Substitute(Substitute(Substitute(zd, \"{k}\", \"#FFFFFF\"), \"{t}\", " + T("zu") + "), \"{n}\", "
            + T("zv + zu") + ") & \"</g>\" &")
    tinta = ("    \"<g fill='#FFFFFF' stroke='#000000' stroke-width='\" & " + T("zw") + " & \"'>\" & "
             "Substitute(Substitute(Substitute(zd, \"{k}\", \"#000000\"), \"{t}\", \"0\"), \"{n}\", " + T("zv")
             + ") & \"</g></g>\"")
    return NL.join([cab, grupo, halo, tinta, "))))"])


def tabla_est():
    filas = []
    for clave, cat, nom, gira, d in SIMBOLOS:
        assert Q not in d and Q not in nom
        filas.append(f'{{ CodE: "{codigo(clave)}", Cat: "{cat}", Nom: "{nom}", Dib: "{d}" }}')
    return "Table(\n    " + ",\n    ".join(filas) + "\n)"
