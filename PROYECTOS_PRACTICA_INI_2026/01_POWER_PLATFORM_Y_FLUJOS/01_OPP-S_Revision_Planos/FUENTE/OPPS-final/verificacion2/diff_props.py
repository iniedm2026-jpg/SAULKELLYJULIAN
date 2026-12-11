"""Compara dos pantallas .pa.yaml a nivel de controles y propiedades (solo lectura)."""
import sys
sys.path.insert(0, r"D:\ClaudeTemp\OPPS-final\scripts")
import difflib
import yaml_utils as yu


def indice(doc):
    props = {}
    info = {}
    def rec(nodos, padre):
        for item in nodos or []:
            for nombre, cuerpo in item.items():
                cuerpo = cuerpo or {}
                info[nombre] = (cuerpo.get("Control"), padre, cuerpo.get("Variant"), cuerpo.get("Layout"))
                for p, v in (cuerpo.get("Properties") or {}).items():
                    props[(nombre, p)] = v
                rec(cuerpo.get("Children"), nombre)
    for pantalla, cuerpo in (doc.get("Screens") or {}).items():
        info[pantalla] = ("Screen", None, None, None)
        for p, v in (cuerpo.get("Properties") or {}).items():
            props[(pantalla, p)] = v
        rec(cuerpo.get("Children"), pantalla)
    return props, info


def main(a, b, renombre=None):
    da = yu.cargar(open(a, encoding="utf-8").read())
    db = yu.cargar(open(b, encoding="utf-8").read())
    pa, ia = indice(da)
    pb, ib = indice(db)
    if renombre:
        # renombre: sufijo viejo->nuevo, ej "_3:_mv3"
        viejo, nuevo = renombre.split(":")
        def ren(n):
            return n[: -len(viejo)] + nuevo if n.endswith(viejo) else n
        pa = {(ren(c), p): v for (c, p), v in pa.items()}
        ia = {ren(c): v for c, v in ia.items()}
    print("== Controles solo en A:", sorted(set(ia) - set(ib)))
    print("== Controles solo en B:", sorted(set(ib) - set(ia)))
    for c in sorted(set(ia) & set(ib)):
        if ia[c] != ib[c]:
            print(f"== Control cambiado {c}: {ia[c]} -> {ib[c]}")
    for k in sorted(set(pa) | set(pb), key=str):
        va, vb = pa.get(k), pb.get(k)
        if va != vb:
            print(f"\n######## {k[0]}.{k[1]}")
            if va is None:
                print("  (nuevo)")
                print(vb)
            elif vb is None:
                print("  (eliminado)")
                print(va)
            else:
                for l in difflib.unified_diff(str(va).splitlines(), str(vb).splitlines(), lineterm="", n=2):
                    print(l)


if __name__ == "__main__":
    main(*sys.argv[1:])
