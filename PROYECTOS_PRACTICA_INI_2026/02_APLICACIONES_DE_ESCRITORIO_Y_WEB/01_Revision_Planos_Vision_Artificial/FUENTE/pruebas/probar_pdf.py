"""Lectura de PDF vectoriales frente al .idw del mismo plano (juego 5029, 30 planos).

Los PDF de Planos/PDF se generaron desde los .idw: el .idw (objetos de Inventor) sirve de referencia exacta. Para cada
plano se analizan los dos con la lista «Planos históricos» y se comparan los datos que lee la aplicación (campos del
cajetín, fecha, tablas, notas, tolerancias, vistas y cotas) y el resultado de cada punto de la lista.
Por defecto usa una muestra de 10 planos; con --todos, los 30 (unos 11 minutos).
Uso: py -3.12 pruebas\\probar_pdf.py [carpeta con .idw] [--todos] [--detalle]
"""
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import motor  # noqa: E402
from rvp.datos import BaseDatos  # noqa: E402
from rvp.documento import normalizar  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402
from probar_dm import carpeta_idw  # noqa: E402

PDF = RAIZ / "Planos" / "PDF"
MUESTRA = ("5029-200", "5029-202", "5029-203", "5029-206", "5029-207", "5029-211", "5029-216", "5029-218", "5029-223", "5029-229")
# puntos que son distintos por diseño: E-14 compara cotas con la geometría solo en .idw; L-03 compara con la revisión
# anterior y aquí el PDF encuentra como «anterior» el análisis del .idw del mismo plano
DISTINTOS_POR_DISENO = {"E-14", "L-03"}
CAMPOS = ("numero_plano", "titulo", "escala", "fecha", "dibujado", "disenado", "verificado", "aprobado", "hoja")
# mínimos aceptados (2026-11-02): campos del cajetín, puntos con el mismo resultado y cotas leídas
MINIMOS = {"campos": 0.95, "puntos": 0.93, "cotas": 0.85}


def _n(v):
    return re.sub(r"\s+", "", normalizar(v or ""))


def resumen(db, aid):
    a = db.obtener_analisis(aid)
    d = (a["datos_rotulo"] or {}).get("1", {})
    puntos = {}
    for h in db.hallazgos(aid):
        if h["hoja"] in (0, 1):
            puntos.setdefault(h["criterio_codigo"], set()).add(h["resultado"])
    cotas = Counter(_n(c["cota"]) for c in (d.get("verificacion") or {}).get("cotas", []))
    return {"campos": {k: _n(d.get("campos", {}).get(k)) for k in CAMPOS},
            "notas": sum(len(n["items"]) for n in d.get("notas", [])),
            "tablas": sorted((t["tipo"], len(t["filas"])) for t in d.get("tablas", [])),
            "tolerancia": bool(d.get("tolerancias")), "vistas": len(d.get("vistas", [])),
            "cotas": cotas, "puntos": {k: "/".join(sorted(v)) for k, v in puntos.items()}}


def main():
    detalle = "--detalle" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    origen = carpeta_idw(args[0] if args else "")
    datos = Path(tempfile.mkdtemp(prefix="rvp_pdf_"))
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config.update({"carpeta_datos": str(datos), "dpi_render": 110})
    db = BaseDatos(datos)
    lista = next(l["id"] for l in db.listas() if "históricos" in l["nombre"])
    tot = Counter()
    for ruta in sorted(origen.glob("5029-*.idw")):
        if "--todos" not in sys.argv and not ruta.name.startswith(MUESTRA):
            continue
        pdf = PDF / (ruta.stem + ".pdf")
        if not pdf.exists():
            continue
        ref = resumen(db, motor.ejecutar(db, config, ruta, {"lista_id": lista}))
        lei = resumen(db, motor.ejecutar(db, config, pdf, {"lista_id": lista}))
        campos_mal = [k for k in CAMPOS if ref["campos"][k] != lei["campos"][k]]
        tot["campos"] += len(CAMPOS)
        tot["campos_ok"] += len(CAMPOS) - len(campos_mal)
        comunes = (set(ref["puntos"]) & set(lei["puntos"])) - DISTINTOS_POR_DISENO
        puntos_mal = sorted(k for k in comunes if ref["puntos"][k] != lei["puntos"][k])
        tot["puntos"] += len(comunes)
        tot["puntos_ok"] += len(comunes) - len(puntos_mal)
        acierto = sum((ref["cotas"] & lei["cotas"]).values())
        tot["cotas_ref"] += sum(ref["cotas"].values())
        tot["cotas_ok"] += acierto
        tot["cotas_pdf"] += sum(lei["cotas"].values())
        otros = [x for x in ("notas", "tablas", "tolerancia", "vistas") if ref[x] != lei[x]]
        tot["estructura"] += 4
        tot["estructura_ok"] += 4 - len(otros)
        print(f"{ruta.stem[:30]:30} campos {len(CAMPOS) - len(campos_mal)}/{len(CAMPOS)}  puntos {len(comunes) - len(puntos_mal)}/"
              f"{len(comunes)}  cotas {acierto}/{sum(ref['cotas'].values())} (PDF {sum(lei['cotas'].values())})"
              + (f"  distinto: {', '.join(otros)}" if otros else ""), flush=True)
        if detalle:
            for k in campos_mal:
                print(f"      {k}: .idw {ref['campos'][k]!r} · PDF {lei['campos'][k]!r}")
            for k in puntos_mal:
                print(f"      {k}: .idw {ref['puntos'][k]} · PDF {lei['puntos'][k]}")
            for x in otros:
                print(f"      {x}: .idw {ref[x]} · PDF {lei[x]}")
            faltan, sobran = ref["cotas"] - lei["cotas"], lei["cotas"] - ref["cotas"]
            if faltan or sobran:
                print(f"      cotas que faltan: {sorted(faltan.elements())[:12]}  sobran: {sorted(sobran.elements())[:12]}")
    r = {"campos": tot["campos_ok"] / max(1, tot["campos"]), "puntos": tot["puntos_ok"] / max(1, tot["puntos"]),
         "cotas": tot["cotas_ok"] / max(1, tot["cotas_ref"])}
    print(f"\nCampos del cajetín iguales al .idw: {tot['campos_ok']}/{tot['campos']} ({r['campos']:.0%})")
    print(f"Puntos de la lista con el mismo resultado: {tot['puntos_ok']}/{tot['puntos']} ({r['puntos']:.0%})")
    print(f"Cotas del .idw leídas igual en el PDF: {tot['cotas_ok']}/{tot['cotas_ref']} ({r['cotas']:.0%}); el PDF leyó {tot['cotas_pdf']}")
    print(f"Tablas, notas, tolerancias y vistas iguales: {tot['estructura_ok']}/{tot['estructura']}")
    ok = all(r[k] >= MINIMOS[k] for k in MINIMOS)
    print("OK" if ok else "FALLA (mínimos: " + ", ".join(f"{k} {v:.0%}" for k, v in MINIMOS.items()) + ")")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
