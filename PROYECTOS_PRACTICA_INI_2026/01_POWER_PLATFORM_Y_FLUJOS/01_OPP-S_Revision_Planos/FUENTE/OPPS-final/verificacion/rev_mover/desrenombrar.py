import re, sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import mover_cambios as m
t, mapa = m.construir()
inv = {v: k for k, v in mapa.items()}
assert len(inv) == len(mapa)
s = t
for nuevo in sorted(inv, key=len, reverse=True):
    s = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(nuevo)}(?![A-Za-z0-9_])", inv[nuevo], s)
s = s.replace("inicioTimerMov", "inicioTimer").replace("varTimerRecargarIMGMov", "varTimerRecargarIMG")
s = s.replace("  scrEditorImagenMover:\n", "  scrEditorImagenFinal_2:\n")
open("D:/ClaudeTemp/OPPS-final/verificacion/rev_mover/mover_desrenombrado.pa.yaml", "w", encoding="utf-8", newline="\n").write(s)
for k in sorted(mapa): print(k, "->", mapa[k])
