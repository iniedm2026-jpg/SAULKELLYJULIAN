"""Captura la franja superior con la barra de progreso durante un procesamiento real."""
import json
import sys
import time

sys.path.insert(0, r"D:\SafePilot_Documentacion\herramientas_capturas")
import capturas_base as B  # noqa: E402

v = B.v
v.zona_archivos.agregar([sys.argv[1]])
B.E.esperar(300)
v.procesar()
t0 = time.time()
mejor = None
i = 0
while v.worker is not None or not v.resultados:
    B.E.esperar(700)
    texto = v.lbl_progreso.text() if v.lbl_progreso.isVisible() else ""
    if texto and mejor is None and "%" in texto and time.time() - t0 > 2:
        B.guardar("p03_procesando", v, B.QtCore.QRect(0, 68, v.width(), 128))
        mejor = texto
    i += 1
print("procesado en %.1f s; capturado: %s" % (time.time() - t0, mejor))
