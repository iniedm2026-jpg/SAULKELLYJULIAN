"""Hallazgos del análisis completo (lista de la Guía ACP) sobre los PDF reales de pruebas/reales, para revisarlos.

No es una prueba con aprobado o falla: vuelca cada hallazgo (criterio, resultado, certeza, evidencia y ubicación) para
compararlo con lo que dice el plano y con su verdad (pruebas/verdad/*.json). Sirve para encontrar hallazgos falsos
(una regla que se dispara por una mala lectura o que no se aplica a ese tipo de plano) y hallazgos que faltan.
Uso: py -3.12 pruebas\\hallazgos_reales.py [filtro] [--todos] [--json salida.json]
  --todos   incluye los «Cumple» y «No aplica» (por defecto solo los que piden corrección o revisión)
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
from rvp.datos import BaseDatos  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

REALES = RAIZ / "pruebas" / "reales"
SIN_PROBLEMA = ("Cumple", "No aplica")


def main():
    todos = "--todos" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    salida_json = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if salida_json in args:
        args.remove(salida_json)
    filtro = (args[0] if args else "").lower()
    tmp = Path(tempfile.mkdtemp(prefix="rvp_hallazgos_"))
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config.update({"carpeta_datos": str(tmp / "datos"), "dpi_render": 150})
    db = BaseDatos(tmp / "datos")
    lista = next(l["id"] for l in db.listas() if "Guía" in l["nombre"])
    informe, cuenta = {}, Counter()
    for ruta in sorted(REALES.glob("*.pdf")):
        if filtro not in ruta.stem.lower():
            continue
        inicio = time.time()
        aid = motor.ejecutar(db, config, ruta, {"lista_id": lista})
        a = db.obtener_analisis(aid)
        hallazgos = db.hallazgos(aid)
        print(f"\n=== {ruta.name}  (tipo {a.get('tipo_plano', '')}, {time.time() - inicio:.0f} s, {len(hallazgos)} hallazgos)")
        informe[ruta.name] = []
        for h in hallazgos:
            fila = {k: h.get(k, "") for k in ("criterio_codigo", "resultado", "certeza", "prioridad", "criterio",
                                               "evidencia", "ubicacion", "zona", "origen")}
            informe[ruta.name].append(fila)
            cuenta[(h["criterio_codigo"], h["resultado"])] += 1
            if not todos and h["resultado"] in SIN_PROBLEMA:
                continue
            evidencia = " ".join(str(h.get("evidencia") or "").split())
            print(f"  {h['criterio_codigo']:6} {h['resultado'][:22]:22} {h.get('certeza', '')[:11]:11} "
                  f"{(h.get('zona') or '')[:6]:6} {evidencia[:220]}")
    print("\nResumen (criterio, resultado: veces):")
    for (codigo, resultado), veces in sorted(cuenta.items()):
        if todos or resultado not in SIN_PROBLEMA:
            print(f"  {codigo:6} {resultado[:24]:24} {veces}")
    if salida_json:
        Path(salida_json).write_text(json.dumps(informe, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
