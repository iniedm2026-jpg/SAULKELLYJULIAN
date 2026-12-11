"""Solo lectura: imprime propiedades completas de controles: props.py pantalla.pa.yaml Control1,Control2 [Prop1,Prop2]"""
import sys, yaml
sys.stdout.reconfigure(encoding="utf-8")
yaml.SafeLoader.add_constructor("tag:yaml.org,2002:value", lambda l, n: l.construct_scalar(n))
doc = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
quiero = set(sys.argv[2].split(","))
props = sys.argv[3].split(",") if len(sys.argv) > 3 else None
def rec(lista):
    for item in lista or []:
        for nombre, c in item.items():
            if nombre in quiero:
                print(f"===== {nombre}")
                for k, v in (c.get("Properties") or {}).items():
                    if props is None or k in props:
                        print(f"--- {k}:\n{v}")
            rec(c.get("Children"))
for pant, c in doc["Screens"].items():
    rec(c.get("Children"))
