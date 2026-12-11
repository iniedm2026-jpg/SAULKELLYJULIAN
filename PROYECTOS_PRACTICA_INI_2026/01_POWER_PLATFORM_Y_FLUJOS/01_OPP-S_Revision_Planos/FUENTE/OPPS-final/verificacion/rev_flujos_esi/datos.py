import json, sys
sys.stdout.reconfigure(encoding="utf-8")
p = r"D:\FLUJOS OPPS\backup final\sharepoint\listas\OPPSproyectos\elementos.json"
d = json.load(open(p, encoding="utf-8"))
items = d if isinstance(d, list) else d.get("value", d)
print(type(items), len(items))
print(json.dumps(items[0], ensure_ascii=False)[:3000])
for it in items:
    def g(k):
        v = it.get(k)
        return v
    print(it.get("ID"), "|", g("No"), "|", g("Estado"), "|", repr(g("Dias_Faltantes")), "|", g("Fecha_vencimiento"), "|", g("Recibido_OPPS"), "|", g("Created"), "|", g("Supervisor_OPPSId"), g("Encargado_OPPSId"), g("Encargado_INIId"))
