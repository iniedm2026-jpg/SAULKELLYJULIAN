# -*- coding: utf-8 -*-
"""Compara, fila por fila, el correo diario de Get_Teams_TimeCards_INI-PY con el Excel final del AUTO INI-PY (List_rows_present_in_a_table_1)."""
import json, os, re, sys, html, unicodedata
from collections import defaultdict
from datetime import datetime, timedelta
sys.stdout.reconfigure(encoding="utf-8")
D = os.path.dirname(os.path.abspath(__file__))
def norm(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()
def ser2dt(v):
    try: return datetime(1899, 12, 30) + timedelta(days=float(v))
    except (TypeError, ValueError): return None
def hhmm(v):
    d = ser2dt(v)
    if d is None: return str(v).strip() or "--"
    d = d + timedelta(seconds=30); return f"{d:%H:%M}"
res = json.load(open(os.path.join(D, "diario", "_resumen.json"), encoding="utf-8"))
correo = defaultdict(list)  # fecha -> filas
for r in res:
    p = os.path.join(D, "diario", r["run"] + ".correo.json")
    if not os.path.exists(p): continue
    t = open(p, encoding="utf-8").read()
    try: t = json.loads(t)
    except Exception: pass
    for tr in re.findall(r"<tr>(.*?)</tr>", str(t), re.S):
        tds = [html.unescape(re.sub(r"\s+", " ", x)).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(tds) == 6: correo[r["fecha"]].append(tds)
SEM = {"08584067764856855240572665419CU04": "9-15/11", "08584061716850379359809364921CU26": "16-22/11", "08584055668846526182299389184CU04": "23-29/11"}
excel = defaultdict(list)
for run in SEM:
    for row in json.load(open(os.path.join(D, "sem_" + run, "List_rows_present_in_a_table_1.outputsLink.json"), encoding="utf-8"))["body"]["value"]:
        d = ser2dt(row.get("Date"))
        if d: excel[f"{d:%Y-%m-%d}"].append(row)
fechas = sorted(f for f in set(correo) | set(excel) if "2026-11-09" <= f <= "2026-11-29")
tot = defaultdict(int)
for f in fechas:
    c, e = correo.get(f, []), list(excel.get(f, []))
    dif = []
    usados = set()
    for nom, ent, sal, bi, bf, nota in c:
        cand = [i for i, r in enumerate(e) if i not in usados and norm(r["Employee Name"]) == norm(nom) and hhmm(r["Clock In Time"]) == ent]
        if not cand:
            cand = [i for i, r in enumerate(e) if i not in usados and norm(r["Employee Name"]) == norm(nom)]
        if not cand: dif.append(f"   SOLO EN CORREO: {nom} {ent}-{sal} break {bi}/{bf}"); tot["solo_correo"] += 1; continue
        i = cand[0]; usados.add(i); r = e[i]
        xs = {"entrada": (ent, hhmm(r["Clock In Time"])), "salida": (sal, hhmm(r["Clock Out Time"]) if r["Clock Out Time"] != "" else "--"),
              "inicio break": (bi, hhmm(r["Break Start Time"]) if r["Break Start Time"] != "" else "--"),
              "fin break": (bf, hhmm(r["Break End Time"]) if r["Break End Time"] != "" else "--"),
              "notas": (nota, r.get("Notes") or "--")}
        d2 = [f"{k}: correo {a} / Excel {b}" for k, (a, b) in xs.items() if a.replace(" ", "") != b.replace(" ", "")]
        if d2:
            dif.append(f"   {nom.split(' - ')[0]} ({ent}): " + "; ".join(d2))
            for k, (a, b) in xs.items():
                if a.replace(" ", "") != b.replace(" ", ""): tot[k] += 1
        else: tot["iguales"] += 1
    for i, r in enumerate(e):
        if i not in usados:
            dif.append(f"   SOLO EN EXCEL: {r['Employee Name']} {hhmm(r['Clock In Time'])}-{hhmm(r['Clock Out Time']) if r['Clock Out Time']!='' else '--'}"); tot["solo_excel"] += 1
    print(f"{f}  correo {len(c) if f in correo else 'NO HUBO'}  Excel {len(e)}")
    for x in dif: print(x)
print("\nTOTALES:", dict(tot))
