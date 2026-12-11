import json, sys
sys.stdout.reconfigure(encoding="utf-8")
for lista in sys.argv[1:]:
    p = rf"D:\FLUJOS OPPS\backup final\sharepoint\listas\{lista}\esquema_campos.json"
    d = json.load(open(p, encoding="utf-8"))
    campos = d if isinstance(d, list) else d.get("value", d.get("d", {}).get("results", d))
    print("=====", lista, type(campos), len(campos))
    for c in campos:
        if c.get("Hidden") or c.get("FromBaseType") and c.get("InternalName") not in ("Title","Created","Modified","ID"): continue
        print(c.get("InternalName"), "|", c.get("Title"), "|", c.get("TypeAsString"), "| req:", c.get("Required"), "| choices:", c.get("Choices"), "| fmt:", c.get("DisplayFormat"), "| lookupList:", c.get("LookupList"), "| lookupField:", c.get("LookupField"), "| primary:", c.get("PrimaryFieldId"), "| default:", c.get("DefaultValue"))
