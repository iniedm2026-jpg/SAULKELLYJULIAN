"""Convierte todos los .idw de una carpeta a PDF vectorial, sin Inventor ni FreeCAD (lector de la aplicación, rvp.idw).

Uso: py -3.12 conversor_idw\\convertir.py <carpeta_con_idw> <carpeta_salida_pdf> [--combinado "Nombre del juego"]
Genera un PDF por plano con su nombre original y, con --combinado, un PDF con todos y marcadores.
Los archivos «Copy of …» se omiten.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fitz  # noqa: E402

from rvp import inventor  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("origen")
    ap.add_argument("salida")
    ap.add_argument("--combinado", default="")
    a = ap.parse_args()
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    combinado, indice = fitz.open(), []
    errores = 0
    for ruta in sorted(Path(a.origen).glob("*.idw")):
        if ruta.name.lower().startswith("copy of"):
            continue
        destino = salida / f"{ruta.stem}.pdf"
        try:
            modelos, _ = inventor.convertir(ruta, destino)
        except Exception as exc:
            errores += 1
            print(f"FALLO {ruta.name}: {exc}")
            continue
        avisos = sum(len(m["avisos"]) for m in modelos)
        print(f"{ruta.stem}: {len(modelos)} hoja(s), {destino.stat().st_size // 1024} KB" + (f", {avisos} aviso(s)" if avisos else ""))
        if a.combinado:
            with fitz.open(str(destino)) as doc:
                indice.append([1, ruta.stem, combinado.page_count + 1])
                combinado.insert_pdf(doc)
    if a.combinado and combinado.page_count:
        combinado.set_toc(indice)
        combinado.set_metadata({"title": a.combinado, "creator": "Revisión de Planos (lector .idw)"})
        destino = salida / f"{a.combinado} ({len(indice)} planos).pdf"
        combinado.save(str(destino), garbage=3, deflate=True)
        print("Combinado:", destino.name)
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
