"""Lee las opciones reales de los desplegables y prueba la generación de un vídeo corto (capturas del progreso y del final)."""
import glob
import json
import os
import sys
import time

sys.path.insert(0, r"D:\SafePilot_Documentacion\herramientas_capturas")
import capturas_base as B  # noqa: E402
from PySide6 import QtCore, QtWidgets  # noqa: E402

E, v = B.E, B.v
LOG = r"D:\entrega_6_5\SafePilot Files\2026-10-16 05-34 (ARCOLA) 2h32m.log"
datos = {}


def combos(raiz, clave):
    for c in raiz.findChildren(QtWidgets.QComboBox):
        etiqueta = c.objectName() or c.toolTip()[:40] or c.currentText()
        datos.setdefault(clave, []).append(dict(actual=c.currentText(), items=[c.itemText(i) for i in range(c.count())],
                                                 pista=etiqueta))


def modal(accion, al_abrir, espera=900):
    def cb():
        d = QtWidgets.QApplication.activePopupWidget() or QtWidgets.QApplication.activeModalWidget()
        if d is None:
            cands = [w for w in QtWidgets.QApplication.topLevelWidgets()
                     if w.isVisible() and w is not v and isinstance(w, (QtWidgets.QDialog, QtWidgets.QMenu))]
            d = cands[-1] if cands else None
        try:
            if d is not None:
                al_abrir(d)
            else:
                print("sin ventana", flush=True)
        finally:
            if d is not None and d.isVisible():
                d.close()
    QtCore.QTimer.singleShot(espera, cb)
    accion()
    E.esperar(espera + 500)


v.zona_archivos.agregar([LOG])
v.procesar()
E.esperar(500)
E.esperar_hasta(lambda: v.worker is None and v.resultados)
E.esperar(1500)
combos(v.barra_replay, "barra_reproduccion")
btn_ajustes = [b for b in v.findChildren(QtWidgets.QAbstractButton) if b.text() == "Ajustes"][0]
modal(btn_ajustes.click, lambda d: combos(d, "ajustes"))
modal(v.cabecera.btn_config.click, lambda d: combos(d, "configuracion"))
modal(v.btn_panel_datos.click, lambda d: combos(d, "archivos_filtros"))
modal(v.cabecera.btn_ayuda.click,
      lambda d: datos.__setitem__("ayuda_botones", [b.text() for b in d.findChildren(QtWidgets.QPushButton) if b.isVisibleTo(d)]))
modal(lambda: v.panel_escala.btn_opciones_mapa.showMenu(),
      lambda d: datos.__setitem__("capas", [(a.text(), a.isChecked(), a.toolTip()) for a in d.actions() if a.text()]))
datos["tooltips"] = {b.text() or b.toolTip(): b.toolTip() for b in v.findChildren(QtWidgets.QAbstractButton) if b.toolTip()}


# ---------- Vídeo corto: 07:00 a 07:03 a 30x, 1280x720 ----------
def video(d):
    combos(d, "video")
    d.rb_manual.setChecked(True)
    d.desde.setDateTime(QtCore.QDateTime.fromString("2026-10-16 07:00:00", "yyyy-MM-dd HH:mm:ss"))
    d.hasta.setDateTime(QtCore.QDateTime.fromString("2026-10-16 07:03:00", "yyyy-MM-dd HH:mm:ss"))
    for i in range(d.combo_resolucion.count()):
        if d.combo_resolucion.itemText(i).startswith("1280"):
            d.combo_resolucion.setCurrentIndex(i)
    E.esperar(500)
    datos["video_estimacion"] = d.lbl_estimacion.text()
    antes = set(glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "SafePilotLogVisualizer", "*.mp4")))
    t0 = time.time()
    d.btn_generar.click()
    progreso = False
    while time.time() - t0 < 600:
        E.esperar(700)
        textos = [w.text() for w in d.findChildren(QtWidgets.QPushButton) if w.isVisibleTo(d)]
        if not progreso and time.time() - t0 > 3:
            B.guardar("p25b_video_progreso", d)
            progreso = True
        if any("Reproducir" in t for t in textos):
            break
    datos["video_segundos"] = round(time.time() - t0, 1)
    E.esperar(800)
    B.guardar("p25c_video_final", d)
    nuevos = sorted(set(glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "SafePilotLogVisualizer", "*.mp4"))) - antes)
    datos["video_archivos"] = [(os.path.basename(f), os.path.getsize(f)) for f in nuevos]
    datos["video_textos_final"] = [w.text() for w in d.findChildren(QtWidgets.QLabel) if w.isVisibleTo(d) and w.text()]
    for f in nuevos:  # la prueba no deja archivos en la carpeta de trabajo de la aplicación
        import shutil; shutil.move(f, os.path.join(r"D:\SafePilot_Documentacion\ejemplos", "video_prueba.mp4"))


modal(v.barra_replay.btn_video.click, video)
json.dump(datos, open(r"D:\SafePilot_Documentacion\fuentes_manual\capturas\datos_ui.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
v.mapa.detener()
