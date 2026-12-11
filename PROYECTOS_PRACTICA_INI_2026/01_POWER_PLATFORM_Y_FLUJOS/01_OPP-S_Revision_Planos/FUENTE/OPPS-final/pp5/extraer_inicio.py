# -*- coding: utf-8 -*-
"""Extrae a JSON las fórmulas nuevas de scrInicio para pfx_inicio (y la lista de IDs del informe de revisión)."""
import json
import re
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

doc = u.cargar(open(sys.argv[1], encoding="utf-8").read())
f = {f"{c}.{p}": v for c, p, v in u.formulas(doc)
     if (c, p) in {("Gallery2", "Items"), ("btnEliminarInicio", "Visible"), ("HtmlText1", "HtmlText"), ("Button3_1", "OnSelect")}}
# La lista de comentarios que recibe el informe de revisión: el argumento Concat(...) de OPPSinformeAdjunto.Run.
m = re.search(r'"revision",\s*(Concat\(.*?\n\s*","\s*\n\s*\)),\s*\n\s*Text\(varIDproySeleccionado\)', f["Button3_1.OnSelect"], re.S)
f["revision.ids"] = m.group(1)
json.dump(f, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
print(list(f))
