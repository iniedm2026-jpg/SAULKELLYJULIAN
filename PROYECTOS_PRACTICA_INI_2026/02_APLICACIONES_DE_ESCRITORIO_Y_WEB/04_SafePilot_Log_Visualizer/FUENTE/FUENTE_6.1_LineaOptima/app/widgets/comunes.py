# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""Piezas reutilizables: tarjetas, iconos dibujados y utilidades de formato."""

from PySide6 import QtCore, QtGui, QtWidgets

from .. import theme


class Tarjeta(QtWidgets.QGroupBox):
    """Bloque blanco con borde redondeado y titulo numerado."""

    def __init__(self, titulo="", padre=None):
        super().__init__(titulo, padre)
        self.setObjectName("tarjeta")
        self.cuerpo = QtWidgets.QVBoxLayout(self)
        self.cuerpo.setContentsMargins(12, 10, 12, 12)
        self.cuerpo.setSpacing(8)


class Panel(QtWidgets.QFrame):
    """Bloque blanco sin titulo."""

    def __init__(self, padre=None, margenes=(10, 10, 10, 10), espacio=8):
        super().__init__(padre)
        self.setObjectName("tarjeta")
        self.cuerpo = QtWidgets.QVBoxLayout(self)
        self.cuerpo.setContentsMargins(*margenes)
        self.cuerpo.setSpacing(espacio)


def etiqueta(texto, color=theme.TEXTO, tamano=9, negrita=False, padre=None):
    lbl = QtWidgets.QLabel(texto, padre)
    fuente = QtGui.QFont(theme.FUENTE, tamano)
    fuente.setBold(negrita)
    lbl.setFont(fuente)
    lbl.setStyleSheet("color: %s; background: transparent;" % color)
    return lbl


def separador_vertical():
    linea = QtWidgets.QFrame()
    linea.setFrameShape(QtWidgets.QFrame.VLine)
    linea.setStyleSheet("color: %s;" % theme.BORDE)
    return linea


# ---------------------------------------------------------------------------
# Iconos dibujados en codigo: no dependen de archivos sueltos ni de fuentes
# de simbolos que puedan faltar en otro equipo.
# ---------------------------------------------------------------------------

def _lienzo(lado, color):
    imagen = QtGui.QPixmap(lado, lado)
    imagen.fill(QtCore.Qt.transparent)
    pintor = QtGui.QPainter(imagen)
    pintor.setRenderHint(QtGui.QPainter.Antialiasing, True)
    pintor.setPen(QtGui.QPen(QtGui.QColor(color), 1.7,
                             QtCore.Qt.SolidLine, QtCore.Qt.RoundCap,
                             QtCore.Qt.RoundJoin))
    return imagen, pintor


def icono(nombre, color=theme.TEXTO_SEC, lado=18):
    """Devuelve un QIcon dibujado para 'nombre'."""
    imagen, p = _lienzo(lado, color)
    u = lado / 24.0          # las formas estan definidas sobre una rejilla 24

    def P(x, y):
        return QtCore.QPointF(x * u, y * u)

    if nombre == "archivo":
        p.drawPolyline([P(6, 3), P(14, 3), P(19, 8), P(19, 21), P(6, 21), P(6, 3)])
        p.drawPolyline([P(14, 3), P(14, 8), P(19, 8)])
    elif nombre == "carpeta":
        p.drawPolyline([P(3, 7), P(10, 7), P(12, 10), P(21, 10), P(21, 19),
                        P(3, 19), P(3, 7)])
    elif nombre == "papelera":
        p.drawLine(P(4, 7), P(20, 7))
        p.drawPolyline([P(6, 7), P(7, 21), P(17, 21), P(18, 7)])
        p.drawPolyline([P(9, 7), P(9, 4), P(15, 4), P(15, 7)])
        p.drawLine(P(10, 11), P(10, 18))
        p.drawLine(P(14, 11), P(14, 18))
    elif nombre == "play":
        p.setBrush(QtGui.QBrush(QtGui.QColor(color)))
        p.drawPolygon(QtGui.QPolygonF([P(8, 5), P(19, 12), P(8, 19)]))
    elif nombre == "pausa":
        p.setBrush(QtGui.QBrush(QtGui.QColor(color)))
        p.drawRect(QtCore.QRectF(7 * u, 5 * u, 3.6 * u, 14 * u))
        p.drawRect(QtCore.QRectF(13.4 * u, 5 * u, 3.6 * u, 14 * u))
    elif nombre == "stop":
        p.setBrush(QtGui.QBrush(QtGui.QColor(color)))
        p.drawRect(QtCore.QRectF(6.5 * u, 6.5 * u, 11 * u, 11 * u))
    elif nombre == "inicio":
        p.setBrush(QtGui.QBrush(QtGui.QColor(color)))
        p.drawRect(QtCore.QRectF(6 * u, 5 * u, 2.4 * u, 14 * u))
        p.drawPolygon(QtGui.QPolygonF([P(19, 5), P(19, 19), P(9.5, 12)]))
    elif nombre == "fin":
        p.setBrush(QtGui.QBrush(QtGui.QColor(color)))
        p.drawRect(QtCore.QRectF(15.6 * u, 5 * u, 2.4 * u, 14 * u))
        p.drawPolygon(QtGui.QPolygonF([P(5, 5), P(5, 19), P(14.5, 12)]))
    elif nombre == "exportar":
        p.drawPolyline([P(12, 3), P(12, 15)])
        p.drawPolyline([P(7, 10), P(12, 15), P(17, 10)])
        p.drawPolyline([P(4, 19), P(20, 19)])
    elif nombre == "buscar":
        p.drawEllipse(QtCore.QRectF(4 * u, 4 * u, 12 * u, 12 * u))
        p.drawLine(P(15, 15), P(20, 20))
    elif nombre == "limpiar":
        p.drawLine(P(5, 5), P(19, 19))
        p.drawLine(P(19, 5), P(5, 19))
    elif nombre == "video":
        p.drawRoundedRect(QtCore.QRectF(3 * u, 7 * u, 13 * u, 10 * u),
                          2 * u, 2 * u)
        p.drawPolygon(QtGui.QPolygonF([P(16, 11), P(21, 8), P(21, 16), P(16, 13)]))
    elif nombre == "guardar":
        p.drawPolyline([P(4, 4), P(17, 4), P(20, 7), P(20, 20), P(4, 20), P(4, 4)])
        p.drawRect(QtCore.QRectF(8 * u, 4 * u, 8 * u, 6 * u))
        p.drawRect(QtCore.QRectF(7 * u, 13 * u, 10 * u, 7 * u))
    elif nombre == "ayuda":
        p.drawEllipse(QtCore.QRectF(3 * u, 3 * u, 18 * u, 18 * u))
        p.drawArc(QtCore.QRectF(9 * u, 7 * u, 6 * u, 6 * u), 200 * 16, -250 * 16)
        p.drawLine(P(12, 13), P(12, 15))
        p.drawPoint(P(12, 18))
    elif nombre == "config":
        import math
        # engranaje: corona dentada dibujada como poligono, mas legible a
        # tamano pequeno que unos radios sueltos
        dientes = []
        for k in range(24):
            a = math.radians(k * 15.0)
            r = 10.6 if (k // 2) % 2 == 0 else 8.2
            dientes.append(P(12 + r * math.cos(a), 12 + r * math.sin(a)))
        p.drawPolygon(QtGui.QPolygonF(dientes))
        p.drawEllipse(QtCore.QRectF(9.2 * u, 9.2 * u, 5.6 * u, 5.6 * u))
    elif nombre == "buque":
        p.drawPolyline([P(3, 16), P(21, 16), P(18, 21), P(6, 21), P(3, 16)])
        p.drawLine(P(12, 4), P(12, 16))
        p.drawPolyline([P(12, 6), P(18, 12), P(12, 12)])
    elif nombre == "mapa":
        p.drawPolyline([P(3, 6), P(9, 4), P(15, 7), P(21, 5), P(21, 18),
                        P(15, 20), P(9, 17), P(3, 19), P(3, 6)])
        p.drawLine(P(9, 4), P(9, 17))
        p.drawLine(P(15, 7), P(15, 20))
    elif nombre == "tabla":
        p.drawRect(QtCore.QRectF(3.5 * u, 4.5 * u, 17 * u, 15 * u))
        p.drawLine(P(3.5, 9.5), P(20.5, 9.5))
        p.drawLine(P(9, 4.5), P(9, 19.5))
    elif nombre == "antena":
        p.drawEllipse(QtCore.QRectF(10 * u, 10 * u, 4 * u, 4 * u))
        p.drawArc(QtCore.QRectF(6 * u, 6 * u, 12 * u, 12 * u), 40 * 16, 100 * 16)
        p.drawArc(QtCore.QRectF(6 * u, 6 * u, 12 * u, 12 * u), 220 * 16, 100 * 16)
        p.drawArc(QtCore.QRectF(2.5 * u, 2.5 * u, 19 * u, 19 * u), 40 * 16, 100 * 16)
        p.drawArc(QtCore.QRectF(2.5 * u, 2.5 * u, 19 * u, 19 * u), 220 * 16, 100 * 16)
    elif nombre == "estadistica":
        p.drawLine(P(4, 20), P(20, 20))
        p.drawRect(QtCore.QRectF(6 * u, 12 * u, 3 * u, 8 * u))
        p.drawRect(QtCore.QRectF(11 * u, 7 * u, 3 * u, 13 * u))
        p.drawRect(QtCore.QRectF(16 * u, 15 * u, 3 * u, 5 * u))
    elif nombre == "brujula":
        p.drawEllipse(QtCore.QRectF(3 * u, 3 * u, 18 * u, 18 * u))
        p.drawPolyline([P(9, 15), P(12, 8), P(15, 15), P(12, 13), P(9, 15)])
    elif nombre == "bitacora":
        p.drawRect(QtCore.QRectF(5 * u, 3 * u, 14 * u, 18 * u))
        for y in (8, 12, 16):
            p.drawLine(P(8, y), P(16, y))
    p.end()
    return QtGui.QIcon(imagen)


def formato_miles(valor):
    try:
        return "{:,}".format(int(valor)).replace(",", ",")
    except (TypeError, ValueError):
        return str(valor)
