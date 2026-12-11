import json, sys, os, difflib
sys.stdout.reconfigure(encoding="utf-8")
B = r"D:\FLUJOS OPPS\backup final\flujos"
D = r"D:\ClaudeTemp\OPPS-final\borradores\flujos"
def emails(acts, ruta, out):
    for n, a in (acts or {}).items():
        p = (a.get("inputs") or {}).get("parameters") if isinstance(a.get("inputs"), dict) else None
        if isinstance(a.get("inputs"), dict) and (a["inputs"].get("host") or {}).get("operationId") == "SendEmailV2":
            out[ruta + n] = p
        emails(a.get("actions"), ruta + n + "/", out)
        if a.get("else"): emails(a["else"].get("actions"), ruta + n + "(no)/", out)
        for c, v in (a.get("cases") or {}).items(): emails(v.get("actions"), ruta + n + "[" + c + "]/", out)
        if a.get("default"): emails(a["default"].get("actions"), ruta + n + "[pred]/", out)
for f in sorted(os.listdir(D)):
    if not f.endswith(".json") or f.startswith("_") or "nuevo" in f or "SupEnc" in f: continue
    a = json.load(open(os.path.join(B, f), encoding="utf-8"))
    b = json.load(open(os.path.join(D, f), encoding="utf-8"))
    ea, eb = {}, {}
    emails(a["definition"]["actions"], "", ea); emails(b["definition"]["actions"], "", eb)
    for k in eb:
        print("=" * 20, f, k)
        for kk in eb[k]:
            if kk != "emailMessage/Body": print("  ", kk, "=", json.dumps(eb[k][kk], ensure_ascii=False))
        d = difflib.unified_diff(ea[k]["emailMessage/Body"].splitlines(), eb[k]["emailMessage/Body"].splitlines(), lineterm="", n=2)
        print("\n".join(d))
