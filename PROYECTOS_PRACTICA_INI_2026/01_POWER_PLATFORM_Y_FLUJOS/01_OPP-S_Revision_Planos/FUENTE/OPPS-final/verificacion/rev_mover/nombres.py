import re, sys, json, glob
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
mov = u.cargar(open("D:/ClaudeTemp/OPPS-final/borradores/scrEditorImagenMover.pa.yaml", encoding="utf-8").read())
propios = {n for n, _, _ in u.controles(mov)}
otros = glob.glob("D:/ClaudeTemp/OPPS-final/borradores/*.pa.yaml") + glob.glob("D:/FLUJOS OPPS/backup final/app/pantallas_version_20261026T175905Z/*.pa.yaml")
textos = {}
for r in otros:
    if r.endswith("scrEditorImagenMover.pa.yaml"): continue
    t = open(r, encoding="utf-8").read()
    textos[r] = t
    d = u.cargar(t)
    if not d or "Screens" not in d:
        print("sin Screens:", r); continue
    ns = {n for n, _, _ in u.controles(d)}
    rep = propios & ns
    print(r.split("/")[-1], len(ns), "controles; repetidos:", sorted(rep))
# variables globales y colecciones en toda la app
todo = "\n".join(textos.values()) + open("D:/ClaudeTemp/OPPS-final/borradores/scrEditorImagenMover.pa.yaml", encoding="utf-8").read()
glob_vars = set(re.findall(r"\bSet\(\s*([A-Za-z_][A-Za-z0-9_]*)", todo))
cols = set(re.findall(r"\b(?:ClearCollect|Collect)\(\s*([A-Za-z_][A-Za-z0-9_]*)", todo))
print("Choques control-variable:", sorted(propios & glob_vars))
print("Choques control-coleccion:", sorted(propios & cols))
nuevos = ["gblMovArrastre","gblMovPrevX","gblMovPrevY","gblPulsoMov","inicioTimerMov","varTimerRecargarIMGMov"]
todos_ctrl = set()
for r,t in textos.items():
    d = u.cargar(t)
    if d and "Screens" in d:
        todos_ctrl |= {n for n,_,_ in u.controles(d)}
todos_ctrl |= propios
print("Variables nuevas que chocan con controles:", [v for v in nuevos if v in todos_ctrl])
for v in nuevos:
    fuera = [r.split('/')[-1] for r,t in textos.items() if re.search(r"(?<![A-Za-z0-9_])"+v+r"(?![A-Za-z0-9_])", t)]
    print(v, "usado fuera de la copia en:", fuera)
