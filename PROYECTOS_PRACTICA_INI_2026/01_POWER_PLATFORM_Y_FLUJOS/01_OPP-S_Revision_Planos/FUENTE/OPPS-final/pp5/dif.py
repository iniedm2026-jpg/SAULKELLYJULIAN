# Lista las propiedades que cambian entre la pantalla publicada y la nueva (controles nuevos, quitados y cambiados).
import sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
B = "D:/ClaudeTemp/OPPS-final/app_actual/20261112T160133Z/Src"
N = "D:/ClaudeTemp/OPPS-final/pp5/borradores"
for p in ("srcCrear", "scrInicio", "scrEditorImagenFinal_2"):
    a = u.cargar(open(f"{B}/{p}.pa.yaml", encoding="utf-8").read()); b = u.cargar(open(f"{N}/{p}.pa.yaml", encoding="utf-8").read())
    fa = {(c, k): v for c, k, v in u.formulas(a)}; fb = {(c, k): v for c, k, v in u.formulas(b)}
    ca = {n: (t, "/".join(r[:-1])) for n, t, r in u.controles(a)}; cb = {n: (t, "/".join(r[:-1])) for n, t, r in u.controles(b)}
    print(f"===== {p}")
    for n in sorted(set(cb) - set(ca)): print("  + control", n, cb[n])
    for n in sorted(set(ca) - set(cb)): print("  - control", n)
    for n in sorted(set(ca) & set(cb)):
        if ca[n] != cb[n]: print("  ~ ubicación", n, ca[n], "->", cb[n])
    for k in sorted(set(fa) | set(fb)):
        if k[0] in set(cb) - set(ca): continue
        if fa.get(k) != fb.get(k): print("  * propiedad", k[0] + "." + k[1])
