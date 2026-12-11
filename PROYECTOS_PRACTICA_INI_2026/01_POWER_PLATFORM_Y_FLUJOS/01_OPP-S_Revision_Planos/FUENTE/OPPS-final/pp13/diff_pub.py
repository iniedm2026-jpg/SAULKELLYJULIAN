import sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
a_path, b_path = sys.argv[1], sys.argv[2]
pub = open(a_path, encoding="utf-8").read()
mine = open(b_path, encoding="utf-8").read()
print(len(pub), len(mine))
Fp = {(c, p): v for c, p, v in u.formulas(u.cargar(pub))}
Fm = {(c, p): v for c, p, v in u.formulas(u.cargar(mine))}
n = 0
for k in sorted(set(Fp) | set(Fm)):
    a, b = Fp.get(k), Fm.get(k)
    if a != b:
        n += 1
        print("DIFF", k, repr((a or "")[:300]), "|||", repr((b or "")[:300]))
print("total diffs", n, "props", len(Fp), len(Fm))
