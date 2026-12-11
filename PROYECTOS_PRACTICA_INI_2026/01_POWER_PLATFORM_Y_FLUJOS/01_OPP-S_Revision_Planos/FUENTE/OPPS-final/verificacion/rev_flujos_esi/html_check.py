import json, sys, os, re
from html.parser import HTMLParser
sys.stdout.reconfigure(encoding="utf-8")
D = r"D:\ClaudeTemp\OPPS-final\borradores\flujos"
VOID = {"br", "img", "hr", "meta", "input", "col", "link"}
def strip_expr(s):
    out = []; i = 0
    while i < len(s):
        if s.startswith("@{", i):
            depth = 0; j = i + 1; inq = False
            while j < len(s):
                c = s[j]
                if inq:
                    if c == "'":
                        if j + 1 < len(s) and s[j+1] == "'": j += 2; continue
                        inq = False
                elif c == "'": inq = True
                elif c == "{": depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0: break
                j += 1
            out.append("EXPR"); i = j + 1
        else:
            out.append(s[i]); i += 1
    return "".join(out)
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.err = []; s.amp = []
    def handle_starttag(s, t, a):
        if t not in VOID: s.st.append(t)
        for k, v in a:
            if k == "href" and v and "apps.powerapps.com" in v: s.amp.append(v)
    def handle_endtag(s, t):
        if t in VOID: return
        if s.st and s.st[-1] == t: s.st.pop()
        else: s.err.append(f"cierre </{t}> con pila {s.st[-4:]}")

def check(name, html):
    h = strip_expr(html)
    p = P(); p.feed(h); p.close()
    raw_amp = [m.start() for m in re.finditer(r"&(?!amp;|lt;|gt;|nbsp;|quot;|#)", h)]
    print(f"  {name}: pila final={p.st} errores={p.err[:5]} enlaces={len(p.amp)} &crudos={len(raw_amp)} '&lt;'={h.count('&lt;')}")
    for v in p.amp:
        ok = v == "https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&sourcetime=1793037381608"
        if not ok: print("    ENLACE DISTINTO:", v)
def walk(acts, ruta):
    for n, a in (acts or {}).items():
        inp = a.get("inputs")
        if isinstance(inp, dict) and (inp.get("host") or {}).get("operationId") == "SendEmailV2":
            p = inp["parameters"]
            print("  asunto:", p.get("emailMessage/Subject")[:70].replace("\r\n", " "))
            check(ruta + n, p["emailMessage/Body"])
        if a.get("type") == "Compose" and isinstance(inp, str) and "<" in inp:
            check(ruta + n + " (Compose)", inp)
        walk(a.get("actions"), ruta + n + "/")
        if a.get("else"): walk(a["else"].get("actions"), ruta + n + "(no)/")
for f in sorted(os.listdir(D)):
    if not f.endswith(".json") or f.startswith("_"): continue
    d = json.load(open(os.path.join(D, f), encoding="utf-8"))
    print("==", f)
    walk(d["definition"]["actions"], "")
