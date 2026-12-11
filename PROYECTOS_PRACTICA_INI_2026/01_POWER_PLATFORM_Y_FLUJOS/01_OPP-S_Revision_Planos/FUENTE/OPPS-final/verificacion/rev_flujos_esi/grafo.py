import json, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
D = r"D:\ClaudeTemp\OPPS-final\borradores\flujos"
def scopes(acts, ruta, out):
    out.append((ruta, acts))
    for n, a in acts.items():
        if a.get("actions") is not None: scopes(a["actions"], ruta + n + "/", out)
        if a.get("else") and a["else"].get("actions") is not None: scopes(a["else"]["actions"], ruta + n + "(no)/", out)
        for c, v in (a.get("cases") or {}).items(): scopes(v.get("actions", {}), ruta + n + f"[{c}]/", out)
        if a.get("default"): scopes(a["default"].get("actions", {}), ruta + n + "[pred]/", out)
def all_names(acts, out, chain):
    for n, a in acts.items():
        out[n] = chain
        sub = dict(a.get("actions") or {})
        if a.get("actions") is not None: all_names(a["actions"], out, chain + [n])
        if a.get("else") and a["else"].get("actions"): all_names(a["else"]["actions"], out, chain + [n])
for f in sorted(os.listdir(D)):
    if not f.endswith(".json") or f.startswith("_"): continue
    d = json.load(open(os.path.join(D, f), encoding="utf-8"))
    acts = d["definition"]["actions"]
    sc = []; scopes(acts, "", sc)
    problemas = []
    for ruta, s in sc:
        if not s: continue
        nombres = set(s)
        raices = [n for n, a in s.items() if not a.get("runAfter")]
        if not raices: problemas.append(f"{ruta}: sin acción inicial")
        for n, a in s.items():
            for dep in (a.get("runAfter") or {}):
                if dep not in nombres: problemas.append(f"{ruta}{n}: runAfter a '{dep}' fuera del ámbito")
        # ciclos
        def visita(n, pila):
            if n in pila: problemas.append(f"{ruta}: ciclo {pila+[n]}"); return
            for dep in (s[n].get("runAfter") or {}):
                if dep in s: visita(dep, pila + [n])
        for n in s: visita(n, [])
    # referencias outputs('X')/body('X')/actions('X')/items('X') a acciones inexistentes
    nombres_glob = {}; all_names(acts, nombres_glob, [])
    texto = json.dumps(d["definition"], ensure_ascii=False)
    refs = set(re.findall(r"(?:outputs|body|actions|items)\('([^']+)'\)", texto))
    falt = [r for r in refs if r not in nombres_glob and r not in d["definition"].get("triggers", {})]
    print(f"== {f}: ámbitos={len(sc)} problemas={problemas} refs_inexistentes={falt}")
