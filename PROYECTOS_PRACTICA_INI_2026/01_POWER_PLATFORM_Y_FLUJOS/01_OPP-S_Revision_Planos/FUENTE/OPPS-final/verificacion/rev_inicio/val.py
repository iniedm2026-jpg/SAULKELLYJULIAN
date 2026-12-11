import sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
for ruta in ["D:/ClaudeTemp/OPPS-final/borradores/scrInicio.pa.yaml", "D:/FLUJOS OPPS/backup final/app/pantallas_version_20261026T175905Z/scrInicio.pa.yaml"]:
    t = open(ruta, encoding="utf-8").read()
    doc, ctr, prob = u.validar(t, ruta)
    prob += u.validar_esquema(doc)
    print(ruta, len(ctr), "controles", len(prob), "problemas")
    for p in prob: print("  -", p)
