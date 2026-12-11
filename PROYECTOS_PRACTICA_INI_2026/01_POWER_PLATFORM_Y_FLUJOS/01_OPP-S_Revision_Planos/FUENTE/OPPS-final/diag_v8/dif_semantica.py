import sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import editor_unico as e
base = e.leer_archivo(sys.argv[1])
for app in sys.argv[2:]:
    a = e.leer_archivo(app)
    norm = lambda v: " ".join(str(v).split())
    difs = [(c, p) for (c, p) in sorted(set(base) | set(a)) if norm(base.get((c, p))) != norm(a.get((c, p)))]
    print("==", app, len(difs), "diferencias")
    for c, p in difs[:40]:
        print(f"  {c}.{p}: {str(base.get((c, p)))[:150]!r} -> {str(a.get((c, p)))[:150]!r}")
