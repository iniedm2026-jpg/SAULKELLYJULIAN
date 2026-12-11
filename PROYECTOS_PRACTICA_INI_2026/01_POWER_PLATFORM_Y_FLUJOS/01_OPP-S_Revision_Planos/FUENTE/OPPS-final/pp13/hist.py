import sys, glob, os
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
C = ["imgEditada_3", "lblNombreEditada_3", "icoQuitarEditada_3", "imgSimIcono_3", "lblSimNom_3"]
fs = sorted(glob.glob("D:/ClaudeTemp/OPPS-final/app_actual/*/Src/scrEditorImagenFinal_2.pa.yaml")) + sorted(glob.glob("D:/ClaudeTemp/OPPS-final/pp12/respaldo_26-11-2026/app/OPP-S/pantallas_*/scrEditorImagenFinal_2.pa.yaml"))
for f in fs:
    F = {(c, p): v for c, p, v in u.formulas(u.cargar(open(f, encoding="utf-8").read()))}
    print(f.split("/")[-3][:40], " | ".join(f"{c[:-2]} X{F.get((c,'X'),'-')} W{F.get((c,'Width'),'-')}" for c in C))
