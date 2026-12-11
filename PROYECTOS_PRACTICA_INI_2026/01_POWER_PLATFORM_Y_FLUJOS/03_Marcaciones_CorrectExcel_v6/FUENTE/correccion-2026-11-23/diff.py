import json, glob, os, sys
sys.stdout.reconfigure(encoding="utf-8")
def diff(a, b, p, out):
    if type(a) != type(b): out.append((p, a, b)); return
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a: out.append((p + "/" + k, "<nuevo>", "…")); continue
            if k not in b: out.append((p + "/" + k, "…", "<borrado>")); continue
            diff(a[k], b[k], p + "/" + k, out)
    elif isinstance(a, list):
        if len(a) != len(b): out.append((p, f"len {len(a)}", f"len {len(b)}")); return
        for i, (x, y) in enumerate(zip(a, b)): diff(x, y, p + f"[{i}]", out)
    elif a != b: out.append((p, a, b))
def bal(s):
    d = 0; q = False
    for ch in s:
        if ch == "'": q = not q
        elif not q and ch == "(": d += 1
        elif not q and ch == ")": d -= 1
        if d < 0: return False
    return d == 0 and not q
resumen = {}
for f in sorted(glob.glob("original/*.json")):
    sec = os.path.basename(f)[:-5]
    o = json.load(open(f, encoding="utf-8")); m = json.load(open(f"modificado/{sec}.json", encoding="utf-8"))
    out = []; diff(o, m, "", out)
    malos = [p for p, x, y in out if isinstance(y, str) and y.startswith("@") and not bal(y)]
    import re
    claves = sorted({re.sub(r"\[\d+\]", "[]", "/".join(s for s in p.split("/") if s not in ("actions", "definition", "else", "inputs", "parameters", "item", "expression")))[-90:] for p, _, _ in out})
    resumen[sec] = (len(out), malos)
    if sec == "INIE-SUPERVISORES" or malos:
        for c in claves: print("   ", c)
    print(f"{sec:18} cambios={len(out)} expresiones_desbalanceadas={malos}")
