"""Regresión con el juego real 5029 (Cylindrical Valves CV2010, 30 planos .idw de Inventor).

Analiza los planos de Planos/Planos.zip con la lista «Planos históricos», ejecuta el análisis del juego y comprueba
que se siguen detectando los hallazgos conocidos (candidatos sin validar por el senior, encontrados en el piloto):
  - 5029-200 / 5029-218: la lista de planos dice ASTM D2001 y el plano D2000 (M-02) y autoincrementos (M-06);
  - 5029-211 y otros 13: «DIMESIONAL» en el bloque de tolerancias (N-01 / M-08);
  - 5029-202: dos bloques de notas generales, uno fuera de la hoja (N-05; desde 2.7.4 no se opina del material);
  - 5029-208: nota «3.WELD ?????» sin terminar (N-02);
  - 5029-200: «REVISAR PLANO» en la lista de fijaciones (N-02);
  - 5029-229: el cajetín dice «CYLINDRICAL VALVES 2010» sin «CV» (M-05);
  - 5029-201: dibujado y verificado por la misma persona (N-04).
Uso: py -3.12 pruebas\\probar_dm.py [carpeta con .idw]   (sin argumento usa Planos/Planos.zip)
"""
import json
import sys
import tempfile
import time
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import motor, reporte  # noqa: E402
from rvp.datos import BaseDatos  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

ESPERADOS = [
    ("juego", "M-02", "D2001"),
    ("juego", "M-06", "D2001"),
    ("juego", "M-06", "90-61"),
    ("juego", "M-05", "CV2010"),
    ("juego", "M-08", "DIMESIONAL"),
    ("5029-211", "N-01", "DIMESIONAL"),
    ("5029-202", "N-05", "bloques"),  # 2.7.4: el bloque duplicado; las notas ya no se juzgan por el material
    ("5029-208", "N-02", "?????"),
    ("5029-200", "N-02", "REVISAR"),
    ("5029-201", "N-04", "misma persona"),
    ("5029-218", "B-04", "tolerancia general"),
]


def carpeta_idw(argumento):
    if argumento:
        return Path(argumento)
    destino = Path(tempfile.mkdtemp(prefix="rvp_5029_"))
    with zipfile.ZipFile(RAIZ / "Planos" / "Planos.zip") as z:
        z.extractall(destino)
    return next(p.parent for p in destino.rglob("*.idw"))


def main():
    origen = carpeta_idw(sys.argv[1] if len(sys.argv) > 1 else "")
    datos = Path(tempfile.mkdtemp(prefix="rvp_dm_"))
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config.update({"carpeta_datos": str(datos), "dpi_render": 110})
    db = BaseDatos(datos)
    lista = next(l["id"] for l in db.listas() if "históricos" in l["nombre"])
    lote = db.nuevo_codigo("LOTE")
    analisis = {}
    inicio = time.time()
    for ruta in sorted(origen.glob("*.idw")):
        if ruta.name.lower().startswith("copy of"):
            continue
        t = time.time()
        aid = motor.ejecutar(db, config, ruta, {"lista_id": lista, "lote": lote})
        a = db.obtener_analisis(aid)
        analisis[a["numero_plano"] or ruta.stem] = aid
        print(f"{ruta.name[:36]:36} {a['resultado']:32} A{a['altas']:>2} M{a['medias']:>2} B{a['bajas']:>2} "
              f"NV{a['no_verificables']:>3} {time.time() - t:5.1f} s")
    jid = motor.ejecutar_juego(db, config, lote, {"lista_id": lista})
    analisis["juego"] = jid
    j = db.obtener_analisis(jid)
    print(f"\nJuego: {j['archivo_nombre']} · {j['resultado']} · alta {j['altas']}, media {j['medias']}, baja {j['bajas']}")
    print(f"Tiempo total: {time.time() - inicio:.0f} s")
    fallos = 0
    for plano, codigo, texto in ESPERADOS:
        aid = analisis.get(plano)
        hallazgos = db.hallazgos(aid) if aid else []
        ok = any(h["criterio_codigo"] == codigo and h["resultado"] == "Hallazgo" and texto.lower() in h["evidencia"].lower()
                 for h in hallazgos)
        fallos += not ok
        print(f"  {'OK ' if ok else 'FALLA'} {plano} {codigo} «{texto}»")
    for nombre, aid in (("5029-218", analisis.get("5029-218")), ("juego", jid)):
        if aid:
            base = datos / f"Revision_{nombre}"
            reporte.generar_pdf(db, aid, base.with_suffix(".pdf"))
            reporte.generar_markdown(db, aid, base.with_suffix(".md"))
    print(f"\n{len(ESPERADOS) - fallos}/{len(ESPERADOS)} hallazgos esperados detectados. Datos en {datos}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
