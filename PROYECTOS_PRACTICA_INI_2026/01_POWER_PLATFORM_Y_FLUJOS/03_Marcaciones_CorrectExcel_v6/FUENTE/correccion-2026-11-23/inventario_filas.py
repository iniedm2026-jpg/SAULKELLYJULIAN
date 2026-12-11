import json, glob, os, sys, re, collections
sys.stdout.reconfigure(encoding="utf-8")
FUN = re.compile(r"\b(int|float|dayOfWeek|formatDateTime|addDays|convertFromUtc|div|mul|sub|add|split|substring|length|ticks)\(")
uniq = collections.defaultdict(set)   # (loop, action, campo) -> secciones
def strings(o, path):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in ("actions", "else", "cases", "default", "runAfter", "metadata"): continue
            yield from strings(v, path + "." + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from strings(v, path + f"[{i}]")
def walk(acts, loop, sec):
    for k, v in (acts or {}).items():
        lp = k if v.get("type") == "Foreach" and k in ("Apply_to_each_1", "Apply_to_each") else loop
        if lp in ("Apply_to_each_1", "Apply_to_each"):
            for p, s in strings({kk: vv for kk, vv in v.items() if kk in ("expression", "inputs", "foreach")}, ""):
                if FUN.search(s) and "items('Apply_to_each" in s:
                    uniq[(lp, k, p, s)].add(sec)
        if "actions" in v: walk(v["actions"], lp, sec)
        if "else" in v: walk(v["else"].get("actions"), lp, sec)
        for c, cv in (v.get("cases") or {}).items(): walk(cv.get("actions"), lp, sec)
        if v.get("default"): walk(v["default"].get("actions"), lp, sec)
for f in sorted(glob.glob("original/*.json")):
    sec = os.path.basename(f)[:-5]
    walk(json.load(open(f, encoding="utf-8"))["definition"]["actions"], None, sec)
todas = 16
for (lp, k, p, s), secs in sorted(uniq.items()):
    tag = "TODAS" if len(secs) == todas else ",".join(sorted(secs))
    print(f"[{lp}] {k}{p}  <{tag}>\n    {s.strip()[:400]}")
