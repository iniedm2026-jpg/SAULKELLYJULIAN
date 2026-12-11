import json, sys, os
B = r"D:\FLUJOS OPPS\backup final\flujos"
D = r"D:\ClaudeTemp\OPPS-final\borradores\flujos"
def walk(a, b, path, out):
    if type(a) != type(b):
        out.append((path, a, b)); return
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a: out.append((path + "/" + k, "<ausente>", b[k]))
            elif k not in b: out.append((path + "/" + k, a[k], "<ausente>"))
            else: walk(a[k], b[k], path + "/" + k, out)
    elif isinstance(a, list):
        if len(a) != len(b): out.append((path, a, b)); return
        for i, (x, y) in enumerate(zip(a, b)): walk(x, y, f"{path}[{i}]", out)
    else:
        if a != b: out.append((path, a, b))
for f in sorted(os.listdir(D)):
    if not f.endswith(".json") or f.startswith("_") or "nuevo" in f: continue
    a = json.load(open(os.path.join(B, f), encoding="utf-8"))
    b = json.load(open(os.path.join(D, f), encoding="utf-8"))
    out = []
    walk(a, b, "", out)
    print("=" * 30, f, len(out))
    for p, x, y in out:
        xs = json.dumps(x, ensure_ascii=False); ys = json.dumps(y, ensure_ascii=False)
        if len(xs) > 300 or len(ys) > 300:
            print(p, "-> (largo)", len(xs), len(ys))
        else:
            print(p, "\n   ANTES:", xs, "\n   DESPUES:", ys)
