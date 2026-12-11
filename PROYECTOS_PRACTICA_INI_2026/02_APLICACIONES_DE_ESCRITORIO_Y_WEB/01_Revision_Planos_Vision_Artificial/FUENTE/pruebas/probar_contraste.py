"""Lectura OCR de contraste (contraste.py) sobre los PDF reales: cuánto de lo leído del PDF lee igual el OCR en la hoja
impresa, parte por parte, y qué datos difieren.

No es una prueba con aprobado o falla: en estos PDF el texto de la capa es el que se ve impreso, así que «Difiere» es
casi siempre una mala lectura del OCR y sirve para calibrar los umbrales (debe quedar en muy pocos datos). Con --minimo N
falla si menos del N % de los datos comparados coincide o se parece.
Uso: py -3.12 pruebas\\probar_contraste.py [filtro] [--reales carpeta] [--minimo 90] [--todos]
"""
import json
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import motor  # noqa: E402
from rvp.contraste import ESTADOS  # noqa: E402
from rvp.datos import BaseDatos  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402


def items(d):
    """(parte, valor, ocr) de cada dato con contraste en lo guardado de una hoja."""
    for k, c in (d.get("cajetin") or {}).items():
        yield "cajetin", f"{k}: {c.get('valor')}", c.get("ocr")
    for c in (d.get("verificacion") or {}).get("cotas", []):
        yield "cotas", c.get("cota"), c.get("ocr")
    for r in d.get("revisiones", []):
        yield "revisiones", f"{r.get('revision')} {r.get('fecha')} {r.get('descripcion')}", r.get("ocr")
    for v in d.get("vistas", []):
        yield "vistas", v.get("rotulo") or v.get("nombre"), v.get("ocr")
    for t in d.get("tablas", []):
        for f in t.get("filas", []):
            yield "tablas", " ".join(str(x) for k, x in f.items() if not k.startswith("_") and x), f.get("_ocr")
    for n in d.get("notas", []):
        for i in n.get("items", []):
            yield "notas", i.get("texto"), i.get("ocr")
            for s in i.get("subnotas", []):
                yield "notas", s.get("texto"), s.get("ocr")
    for g in d.get("globos_lista", []):
        if not g.get("detector"):
            yield "globos", g.get("numero"), g.get("ocr")
    tol = d.get("tolerancias") or {}
    if tol.get("texto"):
        yield "tolerancias", tol.get("texto"), tol.get("ocr")


def main():
    args = sys.argv[1:]
    reales = Path(args[args.index("--reales") + 1]) if "--reales" in args else RAIZ / "pruebas" / "reales"
    minimo = float(args[args.index("--minimo") + 1]) if "--minimo" in args else None
    todos = "--todos" in args
    libres = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in ("--reales", "--minimo"))]
    filtro = (libres[0] if libres else "").lower()
    tmp = Path(tempfile.mkdtemp(prefix="rvp_contraste_"))
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config.update({"carpeta_datos": str(tmp / "datos"), "dpi_render": 150})
    db = BaseDatos(tmp / "datos")
    lista = next(l["id"] for l in db.listas() if "Guía" in l["nombre"])
    total, por_parte = Counter(), {}
    for ruta in sorted(reales.glob("*.pdf")):
        if filtro not in ruta.stem.lower():
            continue
        inicio = time.time()
        aid = motor.ejecutar(db, config, ruta, {"lista_id": lista})
        a = db.obtener_analisis(aid)
        for n, d in (a["datos_rotulo"] or {}).items():
            c = d.get("contraste") or {}
            if not c.get("hecho"):
                print(f"\n=== {ruta.name} hoja {n}: sin contraste ({c.get('motivo', '')}); {time.time() - inicio:.0f} s")
                continue
            acuerdo = c.get("acuerdo") or {}
            print(f"\n=== {ruta.name} hoja {n}: {time.time() - inicio:.0f} s (OCR {c.get('segundos', '?')} s, {c.get('ppp')} ppp)  "
                  + "  ".join(f"{e} {c['total'][e]}" for e in ESTADOS)
                  + f"  | capa: {acuerdo.get('Coincide', 0) + acuerdo.get('Parecido', 0)}/{acuerdo.get('comparados', 0)} textos"
                  + f" | sin capa: {c.get('sin_capa', 0)}" + (f" (agregados {c['complemento']})" if c.get("complemento") else ""))
            if c.get("sin_capa_ejemplos"):
                print("  sin capa: " + " | ".join(c["sin_capa_ejemplos"]))
            for parte, valor, x in items(d):
                if not x:
                    continue
                total[x["estado"]] += 1
                por_parte.setdefault(parte, Counter())[x["estado"]] += 1
                if todos or x["estado"] in ("Difiere", "Parecido"):
                    print(f"  {x['estado'][:8]:8} {parte[:8]:8} {x['parecido']:.2f}  PDF «{str(valor)[:70]}»  OCR «{x['texto'][:70]}»")
    n = sum(total.values())
    print("\nTOTAL por parte (datos comparados):")
    for parte, c in sorted(por_parte.items()):
        m = sum(c.values())
        print(f"  {parte:12} {m:5}  " + "  ".join(f"{e} {c[e]} ({100 * c[e] / m:.0f} %)" for e in ESTADOS))
    if n:
        bien = 100 * (total["Coincide"] + total["Parecido"]) / n
        print(f"  {'todo':12} {n:5}  " + "  ".join(f"{e} {total[e]} ({100 * total[e] / n:.0f} %)" for e in ESTADOS)
              + f"  → coincide o se parece {bien:.1f} %")
        if minimo is not None and bien < minimo:
            print(f"FALLA: {bien:.1f} % < {minimo} %")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
