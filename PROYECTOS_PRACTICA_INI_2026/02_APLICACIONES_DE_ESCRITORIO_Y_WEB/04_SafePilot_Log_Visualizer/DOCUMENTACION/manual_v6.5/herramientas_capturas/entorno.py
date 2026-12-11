"""Prepara el entorno para ejecutar los módulos reales de SafePilot 6.5 (extraídos del .exe) sin mostrar ventanas."""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
RUNTIME = r"D:\SafePilot_Documentacion\trabajo\runtime65"
sys.path.insert(0, RUNTIME)
os.chdir(RUNTIME)
# El mosaico satelital de la entrega "Satelite" (primera raíz de búsqueda de mapas).
os.environ.setdefault("SAFEPILOT_MAP_DIR", r"D:\SafePilot_Satelite\SafePilot_Portable\mapas")
os.environ["SAFEPILOT_MEMORY_GB"] = "0"

from PySide6 import QtCore, QtGui, QtWidgets  # noqa: E402

QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_DontCreateNativeWidgetSiblings, True)
QtGui.QGuiApplication.setHighDpiScaleFactorRoundingPolicy(QtCore.Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
app = QtWidgets.QApplication([sys.argv[0]])
app.setApplicationName("SafePilot Log Visualizer")
# Organización distinta: no se tocan las preferencias reales del usuario.
app.setOrganizationName("SafePilot-Documentacion")
app.setApplicationVersion("6.0")

from app import recursos, registro, theme  # noqa: E402

registro.iniciar()
if os.path.isfile(recursos.icono()):
    app.setWindowIcon(QtGui.QIcon(recursos.icono()))
theme.aplicar(app)


def ventana(ancho=1500, alto=880):
    from app.main_window import VentanaPrincipal
    v = VentanaPrincipal()
    v.setAttribute(QtCore.Qt.WA_DontShowOnScreen, True)
    v.resize(ancho, alto)
    v.show()
    return v


def esperar(ms):
    fin = QtCore.QElapsedTimer()
    fin.start()
    while fin.elapsed() < ms:
        app.processEvents(QtCore.QEventLoop.AllEvents, 50)


def esperar_hasta(cond, limite_ms=600000, paso=50):
    t = QtCore.QElapsedTimer()
    t.start()
    while not cond():
        if t.elapsed() > limite_ms:
            raise TimeoutError("tiempo agotado")
        app.processEvents(QtCore.QEventLoop.AllEvents, paso)


def arbol(raiz, ref=None):
    """Lista de widgets visibles con clase, nombre de atributo, texto y rectángulo relativo a ref."""
    ref = ref or raiz
    nombres = {}
    for obj in (raiz, ) + tuple(raiz.findChildren(QtCore.QObject)):
        for k, val in list(getattr(obj, "__dict__", {}).items()):
            if isinstance(val, QtWidgets.QWidget):
                nombres.setdefault(id(val), f"{type(obj).__name__}.{k}")
    filas = []
    for w in raiz.findChildren(QtWidgets.QWidget):
        if not w.isVisibleTo(ref):
            continue
        p = w.mapTo(ref, QtCore.QPoint(0, 0))
        texto = ""
        for attr in ("text", "placeholderText", "currentText", "title", "windowTitle"):
            f = getattr(w, attr, None)
            if callable(f):
                try:
                    t = f()
                except Exception:
                    t = ""
                if isinstance(t, str) and t:
                    texto = t
                    break
        filas.append(dict(cls=type(w).__name__, attr=nombres.get(id(w), ""), obj=w.objectName(), texto=texto[:80],
                          x=p.x(), y=p.y(), w=w.width(), h=w.height(), tip=(w.toolTip() or "")[:80]))
    return filas
