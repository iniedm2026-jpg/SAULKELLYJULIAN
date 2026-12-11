import json, glob, os, sys
sys.stdout.reconfigure(encoding="utf-8")
def find(acts, name, path=""):
    for k, v in (acts or {}).items():
        p = path + "/" + k
        if k == name: yield p, v
        for sub in ("actions",):
            if sub in v: yield from find(v[sub], name, p)
        if "else" in v: yield from find(v["else"].get("actions"), name, p + "/else")
        if "cases" in v:
            for c, cv in v["cases"].items(): yield from find(cv.get("actions"), name, p + "/" + c)
        if "default" in v: yield from find((v["default"] or {}).get("actions"), name, p + "/default")
for f in sorted(glob.glob("original/*.json")):
    d = json.load(open(f, encoding="utf-8")); a = d["definition"]["actions"]
    sec = os.path.basename(f)[:-5]
    gi = a["Get_items"]["inputs"]["parameters"]
    c5 = list(find(a, "Condition_5"))
    fe = a.get("For_each")
    print(f"== {sec}: Get_items filter={gi.get('$filter')} top={gi.get('$top')} | For_each top-level: {bool(fe)} {fe and fe.get('foreach')}")
    for p, v in c5:
        print("   Condition_5 at", p, "runAfter", v.get("runAfter"), "expr", json.dumps(v["expression"], ensure_ascii=False))
    for nm in ("Set_variable_varEmailSup", "Set_variable_varFechaProgramada"):
        for p, v in find(a, nm):
            print("  ", nm, "at", p, "=", v["inputs"]["value"])
    ci = a["Condition_InicioFlujo_12"]
    print("   InicioFlujo runAfter", ci.get("runAfter"))
    sv = [ (p, v["inputs"]["variables"][0].get("value")) for p, v in find(a, "Initialize_variable_sección")]
    print("   sección", sv)
