"""Comparación de revisiones (L-03): se crea una revisión «B» del 5029-211 cambiando una cota y se analizan las dos.

La segunda revisión debe encontrar la anterior por su número de plano, marcar la zona cambiada con el texto antes y
después, y señalar que la tabla de revisiones no registra el cambio.
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import fitz

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import motor  # noqa: E402
from rvp.datos import BaseDatos  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

ORIGEN = RAIZ / "Planos" / "PDF" / "5029-211 - STEM PIN.pdf"


def revision_b(destino):
    doc = fitz.open(str(ORIGEN))
    pagina = doc[0]
    zonas = pagina.search_for("9 7/16")
    if not zonas:
        raise SystemExit("No se encontró la cota «9 7/16» para modificar.")
    zona = zonas[0]
    pagina.add_redact_annot(zona, fill=(1, 1, 1))
    pagina.apply_redactions()
    pagina.insert_text((zona.x0, zona.y1 - 1), "9 1/2", fontsize=zona.height * 0.8, fontname="helv")
    doc.save(str(destino))
    return zona


def main():
    tmp = Path(tempfile.mkdtemp(prefix="rvp_cmp_"))
    a_ruta = tmp / "5029-211 - STEM PIN - A.pdf"
    b_ruta = tmp / "5029-211 - STEM PIN - B.pdf"
    shutil.copy2(ORIGEN, a_ruta)
    revision_b(b_ruta)
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config.update({"carpeta_datos": str(tmp / "datos"), "dpi_render": 130})
    db = BaseDatos(tmp / "datos")
    lista = next(l["id"] for l in db.listas() if "históricos" in l["nombre"])
    motor.ejecutar(db, config, a_ruta, {"lista_id": lista})
    bid = motor.ejecutar(db, config, b_ruta, {"lista_id": lista})
    b = db.obtener_analisis(bid)
    print("Revisión anterior encontrada:", bool(b["anterior_id"]), "| número:", b["numero_plano"])
    l03 = [h for h in db.hallazgos(bid) if h["criterio_codigo"] == "L-03"]
    for h in l03:
        print(f"  {h['resultado']:14} [{h['certeza']}] {h['evidencia'][:200]}")
    ok = b["anterior_id"] and any("9 1/2" in h["evidencia"] and h["resultado"] == "Hallazgo" for h in l03)
    imagen = Path(b["carpeta"]) / "comparacion" / "hoja_001.png"
    print("Imagen de comparación:", imagen if imagen.exists() else "no generada")
    print("OK" if ok else "FALLA")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
