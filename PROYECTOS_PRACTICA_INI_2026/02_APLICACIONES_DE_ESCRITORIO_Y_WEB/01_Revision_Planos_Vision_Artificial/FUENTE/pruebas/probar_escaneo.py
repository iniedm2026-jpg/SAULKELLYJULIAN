"""Lectura de escaneos frente al .idw del mismo plano (juego 5029).

Cada PDF de Planos/PDF se convierte en un escaneo simulado (imagen a 200 ppp con desenfoque, ruido y JPEG, como en
probar_detector.py) y se analiza con OCR. El .idw del mismo plano es la referencia exacta. Se mide qué campos del
cajetín se leen igual, si la fecha resulta real y cuántas cotas del .idw aparecen en el escaneo.
Uso: py -3.12 pruebas\\probar_escaneo.py [carpeta con .idw] [--todos] [--detalle]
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
from probar_detector import escanear  # noqa: E402
from probar_dm import carpeta_idw  # noqa: E402

PDF = RAIZ / "Planos" / "PDF"
MUESTRA = ("5029-203", "5029-206", "5029-207", "5029-211", "5029-214", "5029-218", "5029-221", "5029-229")
CAMPOS = ("numero_plano", "escala", "fecha", "dibujado", "disenado", "verificado")
MINIMOS = {"campos": 0.9, "titulo": 0.8, "cotas": 0.4}  # 2026-11-02: campos 98 %, título 90 %, cotas 42 %


def _n(v):
    return re.sub(r"[^A-Z0-9/.:-]", "", normalizar(v or ""))


def _palabras(v):
    return set(re.findall(r"[A-Z0-9]{2,}", normalizar(v or "")))


def leer(db, aid):
    a = db.obtener_analisis(aid)
    d = (a["datos_rotulo"] or {}).get("1", {})
    b10 = next((h for h in db.hallazgos(aid) if h["criterio_codigo"] == "B-10"), None)
    return {"campos": {k: _n(d.get("campos", {}).get(k)) for k in CAMPOS}, "titulo": d.get("campos", {}).get("titulo", ""),
            "cotas": Counter(_n(c["cota"]) for c in (d.get("verificacion") or {}).get("cotas", [])),
            "b10": b10["resultado"] if b10 else ""}


def main():
    detalle = "--detalle" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    origen = carpeta_idw(args[0] if args else "")
    tmp = Path(tempfile.mkdtemp(prefix="rvp_esc_"))
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config.update({"carpeta_datos": str(tmp / "datos"), "dpi_render": 150})
    db = BaseDatos(tmp / "datos")
    lista = next(l["id"] for l in db.listas() if "históricos" in l["nombre"])
    tot = Counter()
    for ruta in sorted(origen.glob("5029-*.idw")):
        if "--todos" not in sys.argv and not ruta.name.startswith(MUESTRA):
            continue
        pdf = PDF / (ruta.stem + ".pdf")
        if not pdf.exists():
            continue
        escaneo = tmp / f"{ruta.stem} escaneado.pdf"
        escanear(pdf, escaneo, dpi=200, semilla=len(ruta.stem))
        ref = leer(db, motor.ejecutar(db, config, ruta, {"lista_id": lista}))
        lei = leer(db, motor.ejecutar(db, config, escaneo, {"lista_id": lista}))
        mal = [k for k in CAMPOS if ref["campos"][k] and ref["campos"][k] != lei["campos"][k]]
        n = sum(1 for k in CAMPOS if ref["campos"][k])
        tot["campos"] += n
        tot["campos_ok"] += n - len(mal)
        pr, pl = _palabras(ref["titulo"]), _palabras(lei["titulo"])
        tot["titulo"] += len(pr)
        tot["titulo_ok"] += len(pr & pl)
        acierto = sum((ref["cotas"] & lei["cotas"]).values())
        tot["cotas"] += sum(ref["cotas"].values())
        tot["cotas_ok"] += acierto
        tot["cotas_leidas"] += sum(lei["cotas"].values())
        tot["fechas"] += 1
        tot["fechas_ok"] += lei["b10"] == "Cumple"
        print(f"{ruta.stem[:30]:30} campos {n - len(mal)}/{n}  título {len(pr & pl)}/{len(pr)}  cotas {acierto}/"
              f"{sum(ref['cotas'].values())} (leídas {sum(lei['cotas'].values())})  B-10 {lei['b10']}", flush=True)
        if detalle:
            for k in mal:
                print(f"      {k}: .idw {ref['campos'][k]!r} · escaneo {lei['campos'][k]!r}")
            if pr - pl:
                print(f"      título sin leer: {sorted(pr - pl)}  escaneo: {lei['titulo']!r}")
            faltan, sobran = ref["cotas"] - lei["cotas"], lei["cotas"] - ref["cotas"]
            print(f"      cotas que faltan: {sorted(faltan.elements())[:15]}  sobran: {sorted(sobran.elements())[:15]}")
    r = {"campos": tot["campos_ok"] / max(1, tot["campos"]), "titulo": tot["titulo_ok"] / max(1, tot["titulo"]),
         "cotas": tot["cotas_ok"] / max(1, tot["cotas"])}
    print(f"\nCampos del cajetín iguales al .idw: {tot['campos_ok']}/{tot['campos']} ({r['campos']:.0%})")
    print(f"Palabras del título leídas: {tot['titulo_ok']}/{tot['titulo']} ({r['titulo']:.0%})")
    print(f"Fechas reales (B-10 Cumple): {tot['fechas_ok']}/{tot['fechas']}")
    print(f"Cotas del .idw leídas igual: {tot['cotas_ok']}/{tot['cotas']} ({r['cotas']:.0%}); el escaneo leyó {tot['cotas_leidas']}")
    ok = all(r[k] >= MINIMOS[k] for k in MINIMOS)
    print("OK" if ok else "FALLA (mínimos: " + ", ".join(f"{k} {v:.0%}" for k, v in MINIMOS.items()) + ")")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
