import sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
A = "D:/ClaudeTemp/OPPS-final/app_actual/20261126T171441Z/Src/scrEditorImagenFinal_2.pa.yaml"
B = "D:/ClaudeTemp/OPPS-final/pp13/borradores/scrEditorImagenFinal_2.pa.yaml"
Fa = {(c, p): v for c, p, v in u.formulas(u.cargar(open(A, encoding="utf-8").read()))}
Fb = {(c, p): v for c, p, v in u.formulas(u.cargar(open(B, encoding="utf-8").read()))}
norm = lambda s: "\n".join(l.strip() for l in s.split("\n"))
for k in sorted(set(Fa) | set(Fb), key=str):
    a, b = Fa.get(k), Fb.get(k)
    if a == b: continue
    if a is not None and b is not None and norm(a) == norm(b):
        print("SOLO SANGRÍA", k); continue
    if k == ("btnCelda_3", "OnSelect"):
        na, nb = norm(a).split("\n"), norm(b).split("\n")
        d = [(x, y) for x, y in zip(na, nb) if x != y]
        print("CAMBIO", k, "líneas distintas (sin sangría):", d, len(na) == len(nb)); continue
    if k[1] == "OnVisible":
        import difflib
        print("CAMBIO", k)
        for l in difflib.unified_diff(a.split("\n"), b.split("\n"), lineterm="", n=0):
            print("   ", l[:260])
        continue
    print("CAMBIO", k, repr(a)[:120], "=>", repr(b)[:200])
