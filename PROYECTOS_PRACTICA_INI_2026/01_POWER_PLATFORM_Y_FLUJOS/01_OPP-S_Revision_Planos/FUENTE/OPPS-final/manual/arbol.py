"""Solo lectura: imprime el árbol de controles de una pantalla (nombre, tipo, Text/Visible/OnSelect abreviados)."""
import sys
import yaml

sys.stdout.reconfigure(encoding="utf-8")
ruta = sys.argv[1]
yaml.SafeLoader.add_constructor("tag:yaml.org,2002:value", lambda l, n: l.construct_scalar(n))
doc = yaml.safe_load(open(ruta, encoding="utf-8"))
PROPS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["Text", "Visible", "OnSelect", "Items", "HintText", "Icon", "Tooltip"]


def corto(v, n=160):
    s = str(v).replace("\n", " ")
    while "  " in s:
        s = s.replace("  ", " ")
    return s if len(s) <= n else s[:n] + "…"


def rec(lista, nivel):
    for item in lista or []:
        for nombre, c in item.items():
            p = c.get("Properties", {}) or {}
            extra = " | ".join(f"{k}: {corto(p[k])}" for k in PROPS if k in p)
            print("  " * nivel + f"{nombre} [{c.get('Control', '')}] {extra}")
            rec(c.get("Children"), nivel + 1)


for pant, c in doc["Screens"].items():
    print(f"== {pant}")
    rec(c.get("Children"), 1)
