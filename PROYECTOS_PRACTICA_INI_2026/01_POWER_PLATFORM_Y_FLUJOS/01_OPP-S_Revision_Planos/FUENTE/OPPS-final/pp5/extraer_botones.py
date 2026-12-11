# -*- coding: utf-8 -*-
"""Extrae a JSON los OnSelect de btnConfEnviar_2 y Button1 de una pantalla del editor (para pfx_botones)."""
import json
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

doc = u.cargar(open(sys.argv[1], encoding="utf-8").read())
f = {c: v for c, p, v in u.formulas(doc) if p == "OnSelect" and c in ("btnConfEnviar_2", "Button1")}
json.dump(f, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
print(list(f))
