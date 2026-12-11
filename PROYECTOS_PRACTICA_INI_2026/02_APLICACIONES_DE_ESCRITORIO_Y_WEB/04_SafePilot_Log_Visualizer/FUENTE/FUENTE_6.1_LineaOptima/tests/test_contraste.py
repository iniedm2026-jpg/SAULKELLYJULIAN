# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).
"""
Contraste real de los pares fondo/texto de la interfaz.

Por qué hace falta: el fallo del desplegable de velocidades no se veía leyendo
la hoja de estilo, porque el problema era una HERENCIA —el popup del
`QComboBox` tomaba `color: white` de la barra oscura mientras su fondo lo
ponía el tema general en blanco—. Aquí se pintan los widgets de verdad y se
mide el color que acaba en pantalla.

El umbral es 4,5:1, el mínimo de WCAG para texto normal.

    python tests/test_contraste.py
"""

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6 import QtCore, QtGui, QtWidgets                   # noqa: E402

from app import diseno, theme                                  # noqa: E402

MINIMO = 4.5

fallos = []


def _luminancia(color):
    def canal(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (0.2126 * canal(color.red()) + 0.7152 * canal(color.green())
            + 0.0722 * canal(color.blue()))


def contraste(a, b):
    la, lb = _luminancia(a), _luminancia(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def comprobar(nombre, c, detalle=""):
    ok = c >= MINIMO
    if not ok:
        fallos.append(nombre)
    print(u"  %-6s %-50s %5.2f:1  %s"
          % ("OK" if ok else "FALLA", nombre, c, detalle))


app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
theme.aplicar(app)
# La hoja de diseno se aplica como lo hace la aplicacion real: si no, la
# prueba no veria el `color:white` de la barra oscura, que es justo lo que
# provocaba el fallo.
for nombre in ("aplicar", "aplicar_estilos", "instalar"):
    f = getattr(diseno, nombre, None)
    if callable(f):
        try:
            f()
            break
        except TypeError:
            try:
                f(app)
                break
            except Exception:                                  # noqa: BLE001
                pass
else:
    if hasattr(diseno, "CSS"):
        app.setStyleSheet((app.styleSheet() or "") + diseno.CSS)
print(u"hoja de estilo aplicada: %d caracteres" % len(app.styleSheet() or ""))

print(u"Contraste de los pares fondo/texto (mínimo %.1f:1)" % MINIMO)

# --- el desplegable de la barra de reproducción ---------------------------
marco = QtWidgets.QFrame()
marco.setObjectName("reproduccion")
disposicion = QtWidgets.QHBoxLayout(marco)
combo = QtWidgets.QComboBox()
combo.addItems(["1x", "10x", "30x", "100x"])
disposicion.addWidget(combo)
marco.resize(320, 60)
marco.show()
app.processEvents()

vista = combo.view()
pal_vista = vista.palette()
comprobar(u"popup del desplegable: texto sobre su fondo",
          contraste(pal_vista.color(QtGui.QPalette.Text),
                    pal_vista.color(QtGui.QPalette.Base)),
          u"texto %s sobre %s"
          % (pal_vista.color(QtGui.QPalette.Text).name(),
             pal_vista.color(QtGui.QPalette.Base).name()))
comprobar(u"popup del desplegable: elemento resaltado",
          contraste(pal_vista.color(QtGui.QPalette.HighlightedText),
                    pal_vista.color(QtGui.QPalette.Highlight)),
          u"texto %s sobre %s"
          % (pal_vista.color(QtGui.QPalette.HighlightedText).name(),
             pal_vista.color(QtGui.QPalette.Highlight).name()))

# El par del popup tiene que estar declarado EXPLICITAMENTE en la hoja: es lo
# unico que impide que una herencia futura vuelva a dejarlo blanco sobre
# blanco, que fue el fallo original.
hoja_final = app.styleSheet() or ""
declarado = ("QFrame#reproduccion QComboBox QAbstractItemView" in hoja_final)
comprobar(u"el popup declara su par fondo/texto, no lo hereda",
          MINIMO if declarado else 1.0,
          u"regla presente" if declarado else u"NO esta en la hoja")

# --- casillas de la lista de embarcaciones --------------------------------
lista = QtWidgets.QListWidget()
for texto in ("JAG AANCHAL", "CERRO PANDO", "CERRO JEFE"):
    e = QtWidgets.QListWidgetItem(texto)
    e.setFlags(e.flags() | QtCore.Qt.ItemIsUserCheckable)
    e.setCheckState(QtCore.Qt.Unchecked)
    lista.addItem(e)
lista.item(0).setCheckState(QtCore.Qt.Checked)
lista.resize(240, 140)
lista.show()
app.processEvents()
imagen2 = QtGui.QImage(lista.size(), QtGui.QImage.Format_ARGB32)
imagen2.fill(QtGui.QColor("#ffffff"))
lista.render(imagen2)

# La zona de la casilla del primer elemento, marcada, y la del segundo, sin
# marcar: tienen que distinguirse. Antes las dos salian como un cuadro negro.
def zona(img, fila):
    y = 12 + fila * 44
    cuenta = {}
    for dy in range(-6, 7):
        for dx in range(2, 20):
            yy = min(img.height() - 1, max(0, y + dy))
            c = img.pixelColor(dx, yy)
            cuenta[c.name()] = cuenta.get(c.name(), 0) + 1
    return cuenta

marcada = zona(imagen2, 0)
sin_marcar = zona(imagen2, 1)
negro_marcada = sum(n for c, n in marcada.items() if c in ("#000000",))
negro_sin = sum(n for c, n in sin_marcar.items() if c in ("#000000",))
total = sum(marcada.values())
comprobar(u"la casilla marcada no es un cuadro negro",
          MINIMO if negro_marcada < total * 0.3 else 1.0,
          u"%d%% de pixeles negros" % (100 * negro_marcada // max(total, 1)))
comprobar(u"la casilla sin marcar no es un cuadro negro",
          MINIMO if negro_sin < total * 0.3 else 1.0,
          u"%d%% de pixeles negros" % (100 * negro_sin // max(total, 1)))
comprobar(u"marcada y sin marcar se distinguen",
          MINIMO if marcada != sin_marcar else 1.0)

print()
print(u"%d fallos" % len(fallos))
sys.exit(1 if fallos else 0)
