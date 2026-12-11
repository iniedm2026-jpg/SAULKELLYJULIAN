# -*- coding: utf-8 -*-
"""PP-15 (26/11/2026) sobre la publicada 20261126T201812Z (PP-14). Solo cambia scrEditorImagenFinal_2:
al pegar la PP-14, Studio dejó en 1 el ancho de imgSimIcono_3 (miniaturas de los símbolos) y de icoQuitarEditada_3
(papelera de «Editadas»). Se devuelven el ancho y la X de la PP-13 (que se vio bien). El ancho no pasa del ancho de la
fila (Min con Parent.TemplateWidth), igual que los anchos que Studio nunca cambió."""
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

PUB = "D:/ClaudeTemp/OPPS-final/app_actual/20261126T201812Z/Src/scrEditorImagenFinal_2.pa.yaml"
OUT = "D:/ClaudeTemp/OPPS-final/pp15/borradores/scrEditorImagenFinal_2.pa.yaml"
NL = chr(10)

t = open(PUB, encoding="utf-8").read()
t = NL.join(l for l in t.split(NL) if not l.startswith("#")).lstrip(NL)


def rep(t, a, b, n=1):
    c = t.count(a)
    if c != n:
        raise SystemExit(f"se esperaban {n} y hay {c}: {a[:100]}")
    return t.replace(a, b)


def bloque(t, control):
    """(inicio, fin) del bloque YAML del control."""
    a = t.index(f"- {control}:" + NL)
    ind = a - t.rindex(NL, 0, a) - 1
    p = t.index(NL, a) + 1
    while p < len(t):
        fin = t.find(NL, p)
        fin = len(t) if fin < 0 else fin
        ln = t[p:fin]
        if ln.strip() and len(ln) - len(ln.lstrip(" ")) <= ind:
            break
        p = fin + 1
    return a, p


def en_control(t, control, viejo, nuevo):
    a, b = bloque(t, control)
    s = t[a:b]
    if s.count(viejo) != 1:
        raise SystemExit(f"{control}: se esperaba 1 y hay {s.count(viejo)}: {viejo[:100]}")
    return t[:a] + s.replace(viejo, nuevo) + t[b:]


P10 = " " * 42  # sangría de las propiedades de los controles de la plantilla de las galerías


t = en_control(t, "imgSimIcono_3", P10 + "Width: =1" + NL,
               P10 + "Width: =Min(Parent.TemplateHeight, Parent.TemplateWidth - 4)" + NL + P10 + "X: =4" + NL)
t = en_control(t, "icoQuitarEditada_3", P10 + "Width: =1" + NL,
               P10 + "Width: =Min(Self.Height, Parent.TemplateWidth - 4)" + NL + P10 + "X: =4" + NL)

_, ctr, prob = u.validar(t, "scrEditorImagenFinal_2")
errs = u.validar_esquema(u.cargar(t))
print(f"scrEditorImagenFinal_2: {len(ctr)} controles, {len(prob)} problemas, {len(errs)} errores de esquema")
for p in prob + errs:
    print("   -", p)
if prob or errs:
    raise SystemExit(1)
open(OUT, "w", encoding="utf-8", newline="").write(t)
print("bytes", len(t.encode("utf-8")), "chars", len(t))
