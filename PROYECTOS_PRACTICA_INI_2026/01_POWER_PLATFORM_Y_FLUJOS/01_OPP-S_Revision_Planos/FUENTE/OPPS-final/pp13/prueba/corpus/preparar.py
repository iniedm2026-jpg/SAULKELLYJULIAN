import json, sys, subprocess
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
from estandar import SIMBOLOS, codigo
B = "D:/ClaudeTemp/OPPS-final/pp13"
PUB = "D:/ClaudeTemp/OPPS-final/app_actual/20261126T171441Z/Src/scrEditorImagenFinal_2.pa.yaml"
NEW = f"{B}/borradores/scrEditorImagenFinal_2.pa.yaml"
FD = "D:/ClaudeTemp/OPPS-final/diag_v7/formulas_de.py"
subprocess.run(["py", "-I", FD, PUB, f"{B}/prueba/corpus/f_pub.json"], check=True)
subprocess.run(["py", "-I", FD, NEW, f"{B}/prueba/corpus/f_nuevo.json"], check=True)
for fj in ("f_pub", "f_nuevo"):
    d = json.load(open(f"{B}/prueba/corpus/{fj}.json", encoding="utf-8"))
    d["simest"] = [{"CodE": codigo(c), "Cat": cat, "Nom": nom, "Dib": dib} for c, cat, nom, g, dib in SIMBOLOS]
    json.dump(d, open(f"{B}/prueba/corpus/{fj}.json", "w", encoding="utf-8"), ensure_ascii=False)
entradas = [l.split("|")[0] for l in open("D:/ClaudeTemp/OPPS-final/pp11/prueba/pares_viejo.txt", encoding="utf-8").read().split("\n") if l.strip()]
for dest in ("pub", "nuevo"):
    with open(f"{B}/prueba/corpus/pares_{dest}.txt", "w", encoding="utf-8") as f:
        for e in entradas:
            n = e.split("/")[-1][:-4]
            f.write(f"{e}|{B}/prueba/corpus/{dest}/{n}.svg|{B}/prueba/corpus/{dest}/{n}.json\n")
with open(f"{B}/prueba/corpus/pares_rt.txt", "w", encoding="utf-8") as f:
    for e in entradas:
        n = e.split("/")[-1][:-4]
        f.write(f"{B}/prueba/corpus/nuevo/{n}.svg|{B}/prueba/corpus/rt/{n}.svg|{B}/prueba/corpus/rt/{n}.json\n")
print(len(entradas), "archivos")
