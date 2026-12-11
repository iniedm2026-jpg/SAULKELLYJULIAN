import json, sys
sys.stdout.reconfigure(encoding="utf-8")
lista = sys.argv[1]
p = rf"D:\FLUJOS OPPS\backup final\sharepoint\listas\{lista}\esquema_campos.json"
d = json.load(open(p, encoding="utf-8"))
for c in d:
    if c.get("InternalName") in sys.argv[2:]:
        print(json.dumps({k: v for k, v in c.items() if k in ("InternalName","TypeAsString","DisplayFormat","SchemaXml","FillInChoice","DateTimeCalendarType","FriendlyDisplayFormat","Indexed","EnforceUniqueValues")}, ensure_ascii=False, indent=1))
