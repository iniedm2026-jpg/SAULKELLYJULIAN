"""Base común para capturas sueltas: ventana 6.5 oculta y función guardar() con árbol de widgets."""
import json
import os
import sys

sys.path.insert(0, r"D:\SafePilot_Documentacion\herramientas_capturas")
import entorno as E  # noqa: E402
from PySide6 import QtCore, QtWidgets  # noqa: E402

SAL = r"D:\SafePilot_Documentacion\fuentes_manual\capturas"


class Ocultar(QtCore.QObject):
    def eventFilter(self, obj, ev):
        if isinstance(obj, QtWidgets.QWidget) and obj.isWindow():
            if ev.type() in (QtCore.QEvent.Polish, QtCore.QEvent.Show):
                obj.setAttribute(QtCore.Qt.WA_DontShowOnScreen, True)
            if ev.type() == QtCore.QEvent.Show and isinstance(obj, QtWidgets.QMessageBox):
                QtCore.QTimer.singleShot(500, obj.accept)
        return False


_oc = Ocultar()
E.app.installEventFilter(_oc)


def guardar(nombre, raiz, rect=None):
    rect = rect or QtCore.QRect(0, 0, raiz.width(), raiz.height())
    raiz.grab(rect).save(os.path.join(SAL, nombre + ".png"))
    filas = []
    for f in E.arbol(raiz):
        f["x"] -= rect.x()
        f["y"] -= rect.y()
        if f["x"] + f["w"] > 0 and f["y"] + f["h"] > 0 and f["x"] < rect.width() and f["y"] < rect.height():
            filas.append(f)
    json.dump(dict(w=rect.width(), h=rect.height(), widgets=filas),
              open(os.path.join(SAL, nombre + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("captura", nombre, rect.width(), "x", rect.height(), flush=True)


v = E.ventana(1500, 880)
E.esperar(1000)
