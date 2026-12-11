# Fórmulas para pfx_run desde una pantalla .pa.yaml: "timer" = el montaje del lienzo (desde v7, la parte de
# Timer3.OnTimerStart que sigue a la descarga; antes, Timer3.OnTimerEnd) y "svg" = lblSvg_3.Text.
# Uso: python formulas_de.py <pantalla.pa.yaml> <salida.json>
import json
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as yu  # noqa: E402

d = yu.cargar(open(sys.argv[1], encoding="utf-8").read())
F = {(c, p): v for c, p, v in yu.formulas(d)}
if ("Timer3", "OnTimerEnd") in F:
    timer = F[("Timer3", "OnTimerEnd")]
else:
    s = F[("Timer3", "OnTimerStart")]
    timer = "=" + s[s.index("// ---- Montaje del lienzo"):]
json.dump({"timer": timer, "svg": F[("lblSvg_3", "Text")]}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
print(sys.argv[2], len(timer))
