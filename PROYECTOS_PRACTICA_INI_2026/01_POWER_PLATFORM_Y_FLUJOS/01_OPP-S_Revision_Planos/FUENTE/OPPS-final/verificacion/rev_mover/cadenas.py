import re, sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
t = open("D:/ClaudeTemp/OPPS-final/borradores/scrEditorImagenMover.pa.yaml", encoding="utf-8").read()
doc = u.cargar(t)
for c, p, v in u.formulas(doc):
    if not isinstance(v, str): continue
    # extraer cadenas "..."
    for m in re.finditer(r'"((?:[^"]|"")*)"', v):
        s = m.group(1)
        if "_mv" in s or "Mov" in s:
            print(c, p, repr(s[:120]))
