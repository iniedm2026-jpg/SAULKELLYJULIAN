"""Cotas (rvp/cotas.py): lectura completa y comparación con lo dibujado en los 30 planos .idw del juego 5029.

1. Cotas de un solo texto (PDF o escaneo), con las confusiones del OCR (⌀ leído «@», ° leído «o»).
2. Cotas de objetos de Inventor del 5029-203: tolerancias apiladas con signo, simétricas, cantidad y roscas.
3. En los 30 planos, cada cota lineal o de diámetro con dos flechas se compara con la distancia entre flechas a la
   escala de su vista. Resultado conocido (2026-11-02, sin revisión del senior): 318 coinciden y 3 no coinciden
   (5029-206 «1 5/8» dibujada 1 1/4; 5029-207 «1 3/4» dibujada 1 3/8; 5029-210 «2 3/8» dibujada 2 1/2).
Uso: py -3.12 pruebas\\probar_cotas.py [carpeta con .idw]   (sin argumento usa Planos/Planos.zip)
"""
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import cotas, documento, zonas  # noqa: E402
from rvp.modelos import Texto  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402
from probar_dm import carpeta_idw  # noqa: E402

SIMPLES = [  # (texto, origen, valor, prefijo, tol_sup, tol_inf, cantidad, tipo)
    ("2X ⌀12 ±0.1", "pdf", "12", "⌀", "±0.1", "", "2", "cota_diametro"),
    ("R5", "pdf", "5", "R", "", "", "", "cota_radio"),
    ("45°", "pdf", "45°", "", "", "", "", "cota_angular"),
    ("⌀25 +0.2/-0.1", "pdf", "25", "⌀", "+0.2", "-0.1", "", "cota_diametro"),
    ("@25", "ocr", "25", "⌀", "", "", "", "cota_diametro"),
    ("98o", "ocr", "98°", "", "", "", "", "cota_angular"),
    ("12.7", "ocr", "12.7", "", "", "", "", "cota"),
]
NO_SON_COTA = [("4/0", "ocr"), ("Típ.", "pdf"), ("Escala 1:20", "pdf")]
IDW_203 = [  # texto completo esperado → (valor, tol_sup, tol_inf, cantidad, rosca)
    ("4X 8.126 +.015/+.001", ("8.126", "+.015", "+.001", "4", "")),
    ("⌀77.750 +.000/-.015", ("77.750", "+.000", "-.015", "", "")),
    ("40X ⌀.656 ±.062", (".656", "±.062", "", "40", "")),
    ("20X ⌀.781 +.062/-.000", (".781", "+.062", "-.000", "20", "")),
    ("12X 1.125-7 UNC - 2B ↧3.00", ("3.00", "", "", "12", "1.125-7 UNC - 2B")),
    ("4X 5/8-11 UNC - 2B SEE NOTE 8", ("5/8-11 UNC - 2B", "", "", "4", "5/8-11 UNC - 2B")),
]
DISTINTAS = {("5029-206", "1 5/8"), ("5029-207", "1 3/4"), ("5029-210", "2 3/8")}


def main():
    fallos = 0
    for texto, origen, valor, prefijo, ts, ti, cant, tipo in SIMPLES:
        c = cotas.de_texto(Texto(texto=texto, caja=(0, 0, 0.01, 0.01), origen=origen))
        obtenido = (c["valor"], c["prefijo"], c["tol_sup"], c["tol_inf"], c["cantidad"], c["tipo"]) if c else None
        ok = obtenido == (valor, prefijo, ts, ti, cant, tipo)
        fallos += not ok
        print(f"{'OK   ' if ok else 'FALLA'} texto {texto!r:18} → {obtenido}")
    for texto, origen in NO_SON_COTA:
        c = cotas.de_texto(Texto(texto=texto, caja=(0, 0, 0.01, 0.01), origen=origen))
        fallos += c is not None
        print(f"{'OK   ' if c is None else 'FALLA'} texto {texto!r:18} no es cota")

    origen = carpeta_idw(sys.argv[1] if len(sys.argv) > 1 else "")
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    total = Counter()
    distintas = set()
    for ruta in sorted(origen.glob("5029-*.idw")):
        doc = documento.cargar(ruta, Path(tempfile.mkdtemp(prefix="rvp_cotas_")), config, lambda t: None)
        for hoja in doc.hojas:
            hoja.cotas = zonas.cotas(hoja)
            cotas.medir(hoja)
            for c in hoja.cotas:
                estado = (c.get("geometria") or {}).get("estado")
                total[estado] += 1
                if estado == "distinta":
                    distintas.add((ruta.name[:8], c["valor"]))
            if ruta.name.startswith("5029-203"):
                por_texto = {c["texto"]: c for c in hoja.cotas}
                for texto, esperado in IDW_203:
                    c = por_texto.get(texto)
                    obtenido = (c["valor"], c["tol_sup"], c["tol_inf"], c["cantidad"], c["rosca"]) if c else None
                    ok = obtenido == esperado
                    fallos += not ok
                    print(f"{'OK   ' if ok else 'FALLA'} 5029-203 {texto!r:32} → {obtenido}")
    ok = distintas == DISTINTAS and total["coincide"] >= 300
    fallos += not ok
    print(f"{'OK   ' if ok else 'FALLA'} frente a lo dibujado: {total['coincide']} coinciden, {total['distinta']} no coinciden "
          f"({', '.join(f'{p} «{v}»' for p, v in sorted(distintas))}), {total['no_medible']} no se comparan")
    print("OK" if not fallos else f"FALLA ({fallos})")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
