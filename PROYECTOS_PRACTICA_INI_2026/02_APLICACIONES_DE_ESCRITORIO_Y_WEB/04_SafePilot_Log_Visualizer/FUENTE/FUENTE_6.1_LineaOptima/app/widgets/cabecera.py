# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Cabecera institucional: logo del Canal de Panama, nombre de la aplicacion y
accesos a Ayuda y Configuracion.

El logo se usa TAL CUAL viene en assets/canal_logo.png: solo se escala de
forma proporcional a la altura de la cabecera. No se recorta, no se reencuadra
y no se le cambia el color.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from .. import recursos, theme
from .comunes import icono

ALTO = 74


class Cabecera(QtWidgets.QFrame):

    ayuda_pedida = QtCore.Signal()
    config_pedida = QtCore.Signal()

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setObjectName("cabecera")
        self.setFixedHeight(ALTO)
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)

        fila = QtWidgets.QHBoxLayout(self)
        fila.setContentsMargins(20, 0, 18, 0)
        fila.setSpacing(16)

        self._logo = QtWidgets.QLabel(self)
        self._logo.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        self._poner_logo()
        fila.addWidget(self._logo, 0, QtCore.Qt.AlignVCenter)

        barra = QtWidgets.QLabel("│", self)
        barra.setObjectName("separadorCabecera")
        fila.addWidget(barra, 0, QtCore.Qt.AlignVCenter)

        textos = QtWidgets.QVBoxLayout()
        textos.setSpacing(1)
        textos.setContentsMargins(0, 0, 0, 0)
        titulo = QtWidgets.QLabel("SafePilot Log Visualizer", self)
        titulo.setObjectName("tituloApp")
        subtitulo = QtWidgets.QLabel(
            "Visualización y análisis de tránsito marítimo", self)
        subtitulo.setObjectName("subtituloApp")
        textos.addWidget(titulo)
        textos.addWidget(subtitulo)
        fila.addLayout(textos)

        fila.addStretch(1)

        self.btn_ayuda = self._accion("ayuda", "Ayuda (F1)")
        self.btn_ayuda.clicked.connect(self.ayuda_pedida)
        fila.addWidget(self.btn_ayuda)

        self.btn_config = self._accion("config", "Configuración")
        self.btn_config.clicked.connect(self.config_pedida)
        fila.addWidget(self.btn_config)

    def _accion(self, nombre, ayuda):
        boton = QtWidgets.QToolButton(self)
        boton.setObjectName("accionCabecera")
        boton.setIcon(icono(nombre, "#CFE0F0", 22))
        boton.setIconSize(QtCore.QSize(22, 22))
        boton.setToolTip(ayuda)
        boton.setCursor(QtCore.Qt.PointingHandCursor)
        boton.setFixedSize(34, 34)
        return boton

    def _poner_logo(self):
        ruta = recursos.logo()
        imagen = QtGui.QPixmap(ruta)
        if imagen.isNull():
            self._logo.setText("CANAL DE PANAMÁ")
            self._logo.setStyleSheet(
                "color: #FFFFFF; font-size: 15px; font-weight: 700;")
            return
        # el logo original trae su propio fondo azul marino, el mismo de la
        # cabecera, asi que encaja sin retocarlo
        alto = ALTO - 18
        self._logo.setPixmap(imagen.scaledToHeight(
            alto, QtCore.Qt.SmoothTransformation))

    def paintEvent(self, evento):
        """Fondo azul con el destello diagonal de la referencia."""
        pintor = QtGui.QPainter(self)
        pintor.setRenderHint(QtGui.QPainter.Antialiasing, True)
        rect = self.rect()
        pintor.fillRect(rect, QtGui.QColor(theme.AZUL_PROFUNDO))

        # marca de agua: una estrella tenue a la derecha
        ancho = rect.width()
        pintor.setPen(QtCore.Qt.NoPen)
        pintor.setBrush(QtGui.QColor(255, 255, 255, 12))
        pintor.drawPolygon(QtGui.QPolygonF([
            QtCore.QPointF(ancho - 360, rect.height()),
            QtCore.QPointF(ancho - 250, 0),
            QtCore.QPointF(ancho - 170, 0),
            QtCore.QPointF(ancho - 280, rect.height()),
        ]))

        # Franjas institucionales. Se dejan a la izquierda de los botones de
        # Ayuda y Configuracion, con holgura: encima de las franjas los iconos
        # no se leian.
        for desplazamiento, color in ((0, QtGui.QColor("#B21A38")),
                                      (16, QtGui.QColor("#FFFFFF")),
                                      (30, QtGui.QColor("#1266B5"))):
            pintor.setBrush(color)
            x = ancho - 258 + desplazamiento
            pintor.drawPolygon(QtGui.QPolygonF([
                QtCore.QPointF(x, rect.height()),
                QtCore.QPointF(x + 44, 0),
                QtCore.QPointF(x + 56, 0),
                QtCore.QPointF(x + 12, rect.height()),
            ]))
        pintor.end()
        super().paintEvent(evento)
