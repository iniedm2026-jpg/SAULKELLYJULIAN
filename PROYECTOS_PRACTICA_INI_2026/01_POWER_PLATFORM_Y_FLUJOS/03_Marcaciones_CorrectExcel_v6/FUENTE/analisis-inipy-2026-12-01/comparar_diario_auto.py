# -*- coding: utf-8 -*-
"""Compara por fecha: HTTP del flujo diario Get_Teams_TimeCards_INI-PY vs HTTP y Excel final del AUTO INI-PY semanal."""
import json, os, sys, unicodedata
from collections import defaultdict
from datetime import datetime, timedelta
sys.stdout.reconfigure(encoding="utf-8")
D = os.path.dirname(os.path.abspath(__file__))
mapa = json.load(open(os.path.join(D, "mapa_usuarios.json"), encoding="utf-8"))
def norm(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()
def corto(uid): return mapa.get(uid, "¿" + uid[:8] + "?").split(" - ")[0]
def loc(s): return datetime.fromisoformat(s.replace("Z", "+00:00")) - timedelta(hours=5)
def utcdia(s): return s[:10]
res = json.load(open(os.path.join(D, "diario", "_resumen.json"), encoding="utf-8"))
diario = {}  # fecha -> {id: tc}
for r in res:
    p = os.path.join(D, "diario", r["run"] + ".http.json")
    if os.path.exists(p): diario[r["fecha"]] = {t["id"]: t for t in json.load(open(p, encoding="utf-8"))["body"]["value"]}
SEM = ["08584067764856855240572665419CU04", "08584061716850379359809364921CU26", "08584055668846526182299389184CU04"]
auto = defaultdict(dict); excel = defaultdict(lambda: defaultdict(int))
for run in SEM:
    d = os.path.join(D, "sem_" + run)
    for t in json.load(open(os.path.join(d, "HTTP_TimeCards.outputsLink.json"), encoding="utf-8"))["body"]["value"]:
        auto[utcdia(t["clockInEvent"]["dateTime"])][t["id"]] = t
    for row in json.load(open(os.path.join(d, "List_rows_present_in_a_table_1.outputsLink.json"), encoding="utf-8"))["body"]["value"]:
        if not row.get("Date"): continue
        f = (datetime(1899, 12, 30) + timedelta(days=float(row["Date"]))).strftime("%Y-%m-%d")
        excel[f][norm(row["Employee Name"])] += 1
fechas = sorted(set(auto) | {f for f in diario if "2026-11-09" <= f <= "2026-11-29"})
print(f"{'Fecha':10} {'Diario':>6} {'AUTO':>5} {'Excel':>5}  Diferencias")
for f in fechas:
    a, dd = auto.get(f, {}), diario.get(f)
    ex = sum(excel[f].values())
    obs = []
    if dd is None: obs.append("sin corrida diaria (fin de semana)")
    else:
        solo_d = [dd[i] for i in dd if i not in a]; solo_a = [a[i] for i in a if i not in dd]
        if solo_d: obs.append("solo en DIARIO: " + ", ".join(f"{corto(t['userId'])} {loc(t['clockInEvent']['dateTime']):%H:%M}" for t in solo_d))
        if solo_a: obs.append("solo en AUTO: " + ", ".join(f"{corto(t['userId'])} {loc(t['clockInEvent']['dateTime']):%H:%M}" for t in solo_a))
        cambios = []
        for i in set(a) & set(dd):
            x, y = dd[i], a[i]
            co_d = (x.get("clockOutEvent") or {}).get("dateTime"); co_a = (y.get("clockOutEvent") or {}).get("dateTime")
            if co_d != co_a or len(x.get("breaks") or []) != len(y.get("breaks") or []) or x["clockInEvent"]["dateTime"] != y["clockInEvent"]["dateTime"]:
                cambios.append(f"{corto(x['userId'])}: salida {loc(co_d):%a %d %H:%M}" if co_d else f"{corto(x['userId'])}: salida (vacía)")
                cambios[-1] += f" → {loc(co_a):%a %d %H:%M}" if co_a else " → (vacía)"
        if cambios: obs.append("cambió entre diario y AUTO: " + "; ".join(cambios))
    falt = [corto(u) for u in mapa if u not in {t["userId"] for t in a.values()}]
    obs.append(f"de la imagen sin marcación ese día ({len(falt)}): " + (", ".join(falt) if len(falt) < 22 else "todos"))
    print(f"{f:10} {len(dd) if dd is not None else '-':>6} {len(a):>5} {ex:>5}  " + " | ".join(obs))
# Rafael Díaz en todo lo descargado
rd = next(u for u, n in mapa.items() if "RDiaz" in n)
print("\nRDiaz en el flujo diario:")
for f in sorted(diario):
    ts = [t for t in diario[f].values() if t["userId"] == rd]
    print(f"  {f}: " + (", ".join(f"{loc(t['clockInEvent']['dateTime']):%H:%M}→" + (f"{loc(t['clockOutEvent']['dateTime']):%H:%M}" if t.get('clockOutEvent') else 'sin salida') + f" ({t['state']})" for t in ts) if ts else "—"))
# personas fuera de la imagen
otros = {t["userId"] for v in list(diario.values()) + list(auto.values()) for t in v.values()} - set(mapa)
print("\nMarcaciones de personas que no están en la imagen:", otros or "ninguna")
