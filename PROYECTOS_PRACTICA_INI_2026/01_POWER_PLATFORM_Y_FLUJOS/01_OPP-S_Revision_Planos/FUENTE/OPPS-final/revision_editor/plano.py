import sys, yaml
sys.stdout.reconfigure(encoding="utf-8")
class L(yaml.SafeLoader): pass
L.add_constructor("tag:yaml.org,2002:value", lambda l, n: l.construct_scalar(n))
d = yaml.load(open(sys.argv[1], encoding="utf-8"), Loader=L)
out = open(sys.argv[2], "w", encoding="utf-8")
def rec(nombre, nodo, padre):
    tipo = nodo.get("Control", "")
    for p, v in (nodo.get("Properties") or {}).items():
        out.write(f"\n###### {nombre}.{p}  [{tipo}] (padre {padre})\n{v}\n")
    for h in nodo.get("Children") or []:
        for k, n in h.items(): rec(k, n, nombre)
for k, n in d["Screens"].items(): rec(k, n, "-")
