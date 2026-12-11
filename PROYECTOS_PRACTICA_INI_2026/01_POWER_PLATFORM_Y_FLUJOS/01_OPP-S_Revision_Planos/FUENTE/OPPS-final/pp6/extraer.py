# -*- coding: utf-8 -*-
"""Extrae a JSON las fórmulas nuevas de PP-6 (scrInicio y scrTrazabilidad) para el arnés pfx_pp6."""
import json
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

B = "D:/ClaudeTemp/OPPS-final/pp6/borradores"
f = {}
ini = u.cargar(open(f"{B}/scrInicio.pa.yaml", encoding="utf-8").read())
for c, p, v in u.formulas(ini):
    if (c, p) in {("lblMsgEliminar", "Text"), ("btnEliminarInicio", "OnSelect"), ("btnConfirmarEliminar", "OnSelect"),
                  ("btnCancelarEliminar", "OnSelect"), ("btnConfirmarEliminar", "Text"), ("btnEliminarInicio", "Visible")}:
        f[f"{c}.{p}"] = v
    if p == "Image" and "Informe edición " in v:
        f["miniatura"] = v
tr = u.cargar(open(f"{B}/scrTrazabilidad.pa.yaml", encoding="utf-8").read())
for c, p, v in u.formulas(tr):
    if (c, p) in {("htmlInfTraza", "HtmlText"), ("galAdjTraza", "Items")}:
        f[f"{c}.{p}"] = v
json.dump(f, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
print(list(f))
