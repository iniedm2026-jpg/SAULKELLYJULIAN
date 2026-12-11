"""Todas las pruebas de lectura en un solo comando, con un resumen corto de cada una.

  py -3.12 pruebas\\regresion.py            fechas, marcas de los hallazgos, cotas, juego 5029, Anexos, PDF reales, motor,
                                           comparación de revisiones, interfaz, contraste OCR, detector de símbolos y PDF y
                                           escaneos frente al .idw
  py -3.12 pruebas\\regresion.py --rapido   sin las pruebas largas (interfaz, contraste OCR, detector y frente al .idw)

Cada prueba corre en su propio proceso; se muestran sus últimas líneas y si pasó. Termina con 1 si alguna falló.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PRUEBAS = [
    ("fechas", ["pruebas/probar_fechas.py"], 1, False),
    ("marcas de los hallazgos sobre la hoja", ["pruebas/probar_marcas.py"], 1, False),
    ("títulos del cajetín y de la lista de partes", ["pruebas/probar_titulos.py"], 1, False),
    ("número y espacio de las revisiones (6 formatos)", ["pruebas/probar_revisiones.py"], 1, False),
    ("cotas (30 .idw)", ["pruebas/probar_cotas.py"], 2, False),
    ("comprobación de fracción en las cotas (E-06)", ["pruebas/probar_fracciones.py"], 1, False),
    ("juego 5029 (11 hallazgos)", ["pruebas/probar_dm.py"], 2, False),
    ("Yoke Panquiaco (Inventor 2025, 2 hojas)", ["pruebas/probar_yoke.py"], 1, False),
    ("ingeniería y ortografía (ISO 286, espesores, tildes)", ["pruebas/probar_ingenieria.py"], 1, False),
    ("Anexos 32-34 (45 comprobaciones)", ["pruebas/probar_partes.py"], 1, False),
    ("PDF reales frente a su verdad", ["pruebas/probar_reales.py"], 17, False),
    ("motor de punta a punta (muestras)", ["pruebas/probar_motor.py"], 2, False),
    ("comparación de revisiones (L-03)", ["pruebas/probar_comparacion.py"], 1, False),
    ("interfaz (capturas offscreen)", ["pruebas/probar_interfaz.py"], 1, True),
    ("lectura OCR de contraste (control 5184)",
     ["pruebas/probar_contraste.py", "--reales", "entrenamiento/control/reales", "--minimo", "95"], 1, True),
    ("detector de símbolos", ["pruebas/probar_detector.py"], 2, True),
    ("PDF frente al .idw (10 planos)", ["pruebas/probar_pdf.py"], 6, True),
    ("escaneos frente al .idw (8 planos)", ["pruebas/probar_escaneo.py"], 6, True),
]


def main():
    rapido = "--rapido" in sys.argv
    entorno = dict(os.environ, PYTHONIOENCODING="utf-8")
    tmp = RAIZ / "entrenamiento" / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    entorno["TEMP"] = entorno["TMP"] = str(tmp)
    entorno.setdefault("QT_QPA_PLATFORM", "offscreen")  # la prueba de la interfaz no abre ventanas
    fallos = []
    for nombre, args, lineas, largo in PRUEBAS:
        if rapido and largo:
            continue
        inicio = time.time()
        r = subprocess.run([sys.executable] + args, cwd=RAIZ, env=entorno, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        salida = [l for l in r.stdout.splitlines() if l.strip() and "Warning" not in l]
        ok = r.returncode == 0
        print(f"{'PASA ' if ok else 'FALLA'} {nombre} ({time.time() - inicio:.0f} s)")
        for l in salida[-lineas:]:
            print(f"      {l}")
        if not ok:
            fallos.append(nombre)
            for l in (r.stderr or "").splitlines()[-8:]:
                print(f"      ! {l}")
    print("TODO PASA" if not fallos else f"FALLAN: {', '.join(fallos)}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
