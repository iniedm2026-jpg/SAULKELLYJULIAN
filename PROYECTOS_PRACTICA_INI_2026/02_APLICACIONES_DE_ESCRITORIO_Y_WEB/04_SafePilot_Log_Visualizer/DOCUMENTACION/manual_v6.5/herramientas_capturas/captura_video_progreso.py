"""Captura la página de progreso de «Generar video» y prueba «Cancelar generación»."""
import glob
import os
import sys
import time

sys.path.insert(0, r"D:\SafePilot_Documentacion\herramientas_capturas")
import capturas_base as B  # noqa: E402
from PySide6 import QtCore, QtWidgets  # noqa: E402

E, v = B.E, B.v
LOG = r"D:\entrega_6_5\SafePilot Files\2026-10-16 05-34 (ARCOLA) 2h32m.log"
CARPETA = os.path.join(os.environ["LOCALAPPDATA"], "SafePilotLogVisualizer")
antes = set(glob.glob(os.path.join(CARPETA, "*.mp4")))

v.zona_archivos.agregar([LOG])
v.procesar()
E.esperar(500)
E.esperar_hasta(lambda: v.worker is None and v.resultados)
E.esperar(1500)


def cb():
    d = QtWidgets.QApplication.activeModalWidget()
    try:
        d.btn_generar.click()  # todo el tránsito, 1920 × 1080
        t0 = time.time()
        while time.time() - t0 < 4:
            E.esperar(200)
        B.guardar("p25b_video_progreso", d)
        cancelar = [b for b in d.findChildren(QtWidgets.QPushButton) if b.isVisibleTo(d) and "Cancelar" in b.text()]
        print("botones cancelar:", [b.text() for b in cancelar], flush=True)
        if cancelar:
            cancelar[0].click()
        E.esperar(3000)
        print("tras cancelar:", [w.text() for w in d.findChildren(QtWidgets.QLabel) if w.isVisibleTo(d) and w.text()][:6], flush=True)
    finally:
        d.close()


QtCore.QTimer.singleShot(900, cb)
v.barra_replay.btn_video.click()
E.esperar(2000)
nuevos = set(glob.glob(os.path.join(CARPETA, "*.mp4"))) - antes
print("mp4 nuevos tras cancelar:", [(os.path.basename(f), os.path.getsize(f)) for f in nuevos], flush=True)
for f in nuevos:  # la prueba no deja archivos en la carpeta de trabajo de la aplicación
    os.remove(f)
v.mapa.detener()
