# -*- coding: utf-8 -*-
"""Compara, por corrida semanal de INI-PY, las personas en cada etapa (HTTP, Parse JSON, perfil, filas agregadas, Excel) con la imagen."""
import json, os, sys, unicodedata
from collections import defaultdict, Counter
from datetime import datetime, timedelta
D = os.path.dirname(os.path.abspath(__file__))
mapa = json.load(open(os.path.join(D, "mapa_usuarios.json"), encoding="utf-8"))
def norm(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()
IMG = {norm(v): v for v in mapa.values()}
def J(p):
    try: return json.load(open(p, encoding="utf-8"))
    except FileNotFoundError: return None
def loc(s): return (datetime.fromisoformat(s.replace("Z", "+00:00")) - timedelta(hours=5)) if s else None
for run in sys.argv[1:]:
    d = os.path.join(D, "sem_" + run)
    print("\n" + "=" * 100 + f"\nCORRIDA {run}\n" + "=" * 100)
    print("acciones:", json.dumps(J(os.path.join(d, "_resumen.json")), ensure_ascii=False))
    # nombres por userId según Get_user_profile de esta corrida
    nom = dict(mapa)
    for ac in ("Get_user_profile_(V2)", "Get_user_profile_(V2)_1"):
        for r in J(os.path.join(d, ac + ".repeticiones.json")) or []:
            uid = (r.get("inputsLink") or {}).get("parameters", {}).get("id")
            dn = ((r.get("outputsLink") or {}).get("body") or {}).get("displayName")
            if uid and dn: nom.setdefault(uid, dn)
    def quien(uid): return nom.get(uid, "¿" + uid + "?")
    etapas = {}
    for ac in ("HTTP_TimeCards", "Parse_JSON_TimeCards", "HTTP_Shifts", "Parse_JSON_Shifts"):
        i, o = J(os.path.join(d, ac + ".inputsLink.json")), J(os.path.join(d, ac + ".outputsLink.json"))
        if o is None: print(f"- {ac}: sin datos"); continue
        b = o.get("body", o); v = b.get("value", [])
        if ac.startswith("HTTP"):
            print(f"- {ac}: HTTP {o.get('statusCode')} · {len(v)} registros · nextLink={b.get('@odata.nextLink')}")
            print(f"    URL: {i.get('uri')}")
        else:
            print(f"- {ac}: {len(v)} registros")
        etapas[ac] = v
    tc = etapas.get("Parse_JSON_TimeCards") or etapas.get("HTTP_TimeCards") or []
    porTC = defaultdict(list)
    for t in tc:
        ci = loc(t["clockInEvent"]["dateTime"]); co = loc((t.get("clockOutEvent") or {}).get("dateTime"))
        porTC[t["userId"]].append(f"{ci:%a %d %H:%M}" + ("" if co else " (SIN SALIDA)"))
    sh = etapas.get("Parse_JSON_Shifts") or etapas.get("HTTP_Shifts") or []
    porSH = Counter(s.get("userId") for s in sh)
    # Do_until HTTP_Shifts_1
    for r in J(os.path.join(d, "HTTP_Shifts_1.repeticiones.json")) or []:
        b = (r.get("outputsLink") or {}).get("body") or {}
        print(f"- HTTP_Shifts_1 [{r['indice']}]: {len(b.get('value', []))} turnos · {(r.get('inputsLink') or {}).get('uri')}")
    # perfiles
    perf = defaultdict(list)
    for ac in ("Get_user_profile_(V2)", "Get_user_profile_(V2)_1"):
        for r in J(os.path.join(d, ac + ".repeticiones.json")) or []:
            uid = (r.get("inputsLink") or {}).get("parameters", {}).get("id"); perf[uid].append(r["status"])
    # filas agregadas
    filas = defaultdict(list)
    for ac in ("Add_a_row_into_a_table", "Add_a_row_into_a_table_1"):
        for r in J(os.path.join(d, ac + ".repeticiones.json")) or []:
            p = (r.get("inputsLink") or {}).get("parameters", {})
            item = p.get("item") or {k[5:]: v for k, v in p.items() if k.startswith("item/")}
            n = item.get("Employee Name") or item.get("Employee_x0020_Name") or "?"
            filas[norm(n)].append(r["status"])
    # Excel final leído por el flujo
    ex = defaultdict(int)
    lr = J(os.path.join(d, "List_rows_present_in_a_table_1.outputsLink.json"))
    if lr:
        for row in lr.get("body", {}).get("value", []): ex[norm(row.get("Employee Name", ""))] += 1
        print(f"- Excel (List_rows_present_in_a_table_1): {sum(ex.values())} filas, {len(ex)} personas")
    print(f"\n  {'Persona de la imagen':42} {'TimeCards':>9} {'Turnos':>6} {'Perfil':>6} {'Filas+':>6} {'Excel':>5}  Observación")
    for k in sorted(IMG):
        uid = next((u for u, n in mapa.items() if norm(n) == k), None)
        a, s, pf, fa, e = len(porTC.get(uid, [])), porSH.get(uid, 0), len(perf.get(uid, [])), len(filas.get(k, [])), ex.get(k, 0)
        obs = []
        if a == 0: obs.append("no viene en el HTTP de TimeCards")
        if any("SIN SALIDA" in x for x in porTC.get(uid, [])): obs.append("marcación sin salida: " + ", ".join(x for x in porTC[uid] if "SIN SALIDA" in x))
        if a and e != a: obs.append(f"Excel {e} vs marcaciones {a}")
        if any(st != "Succeeded" for st in perf.get(uid, [])): obs.append("perfil con error")
        print(f"  {IMG[k][:42]:42} {a:>9} {s:>6} {pf:>6} {fa:>6} {e:>5}  {'; '.join(obs)}")
    otros = [u for u in porTC if u not in mapa]
    if otros:
        print("  Marcaciones de personas que NO están en la imagen:")
        for u in otros: print("   ", quien(u), porTC[u])
    otrosEx = [k for k in ex if k not in IMG]
    if otrosEx: print("  En el Excel y no en la imagen:", otrosEx)
