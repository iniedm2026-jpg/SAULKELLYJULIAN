import json, glob, os, re
def hojas(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from hojas(v, f"{p}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from hojas(v, f"{p}[{i}]")
    else: yield p, x
def balance(s):
    # cuenta paréntesis fuera de literales '...'
    n = 0; q = False; i = 0
    for m in re.finditer(r"@\{|@", s): pass
    for ch in s:
        if ch == "'": q = not q
        elif not q and ch == "(": n += 1
        elif not q and ch == ")": n -= 1
    return n
def exprs(v):
    if not isinstance(v, str): return []
    if v.startswith("@") and not v.startswith("@{"): return [v[1:]]
    out = []; i = 0
    while True:
        i = v.find("@{", i)
        if i < 0: return out
        d = 0; q = False
        for j in range(i + 2, len(v)):
            c = v[j]
            if c == "'": q = not q
            elif not q and c == "{": d += 1
            elif not q and c == "}":
                if d == 0: out.append(v[i + 2:j]); i = j; break
                d -= 1
        else: out.append("SIN CERRAR " + v[i:i+80]); return out
for f in sorted(glob.glob("modificado/*.json")):
    a = dict(hojas(json.load(open("original/" + os.path.basename(f), encoding="utf-8"))))
    b = dict(hojas(json.load(open(f, encoding="utf-8"))))
    cambios = [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
    malos = [(k, e) for k, _, v in cambios for e in exprs(v) if balance(e) != 0 or e.startswith("SIN CERRAR")]
    print(f"== {os.path.basename(f)}: {len(cambios)} hojas cambiadas; expresiones desbalanceadas: {len(malos)}")
    for k, e in malos: print("   !!", k, e[:200])
    for k, x, y in cambios:
        if k.endswith(("request/subject", "/select", "/Url", "request/files", "request/filenames")) or "Enlaces_informes" in k or "/runAfter" in k:
            print("   ", k.split("/actions/")[-1][:90], "=>", str(y)[:260])
