import json, glob, os, re
def walk(a, path=""):
    for k, v in (a or {}).items():
        yield k, v, path
        for sub in ("actions",):
            if isinstance(v.get(sub), dict): yield from walk(v[sub], path + "/" + k)
        if isinstance(v.get("else"), dict): yield from walk(v["else"].get("actions"), path + "/" + k + "(else)")
        for cn, c in (v.get("cases") or {}).items(): yield from walk(c.get("actions"), path + f"/{k}[{cn}]")
        if isinstance(v.get("default"), dict): yield from walk(v["default"].get("actions"), path + "/" + k + "(default)")
for p in sorted(glob.glob("original/*.json")):
    d = json.load(open(p, encoding="utf-8"))
    acts = list(walk(d["definition"]["actions"]))
    s = json.dumps(d["definition"])
    for k, v, path in acts:
        inp = v.get("inputs") if isinstance(v.get("inputs"), dict) else {}
        h = inp.get("host") if isinstance(inp.get("host"), dict) else {}
        if h.get("operationId") == "SendEmailV2":
            prm = inp["parameters"]
            refs = len(re.findall(r"(?:outputs|body|actions)\('%s'\)" % re.escape(k), s))
            dep = [kk for kk, vv, _ in acts if k in (vv.get("runAfter") or {})]
            ra = [kk for kk, vv, _ in acts if k in (vv.get("runAfter") or {}) and any(x != "Succeeded" for x in vv["runAfter"][k])]
            print(f"{d['displayName']} :: {k} (en {path or 'raíz'}) conn={h.get('connectionName')} params={sorted(prm)} refs_salida={refs} dependientes={dep} runAfter_no_ok={ra}")
            for kk in prm:
                if kk not in ("emailMessage/To", "emailMessage/Subject", "emailMessage/Body", "emailMessage/Cc"):
                    print("      ", kk, "=", json.dumps(prm[kk], ensure_ascii=False)[:250])
    print(d["displayName"], "connRefs:", {k: v.get("connectionName") for k, v in d["connectionReferences"].items() if "office365" == v.get("apiName") or k.startswith("shared_office365") and "users" not in k})
