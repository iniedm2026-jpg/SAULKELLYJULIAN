# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Controles de reproduccion del transito, debajo del mapa.

Inicio, reproducir/pausa, fin, detener, velocidad, estela, reloj y una barra
temporal que se puede arrastrar. A la derecha, el boton de generar video.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from .. import theme
from .comunes import icono

VELOCIDADES = [1, 2, 5, 10, 20, 30, 50, 100, 200, 500]
ESTELAS = [("Sin estela", 0), ("1 min", 60), ("5 min", 300),
           ("10 min", 600), ("30 min", 1800), ("Completa", None)]


class BarraReproduccion(QtWidgets.QFrame):

    reproducir = QtCore.Signal()
    pausar = QtCore.Signal()
    detener = QtCore.Signal()
    ir_al_inicio = QtCore.Signal()
    ir_al_final = QtCore.Signal()
    fraccion_pedida = QtCore.Signal(float)
    velocidad_cambiada = QtCore.Signal(int)
    estela_cambiada = QtCore.Signal(object)
    video_pedido = QtCore.Signal()

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setObjectName("tarjeta")
        self._reproduciendo = False
        self._ajustando = False

        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(12, 8, 12, 10)
        raiz.setSpacing(6)

        titulo = QtWidgets.QLabel("Reproducción del tránsito")
        titulo.setStyleSheet("color: %s; font-weight: 700; font-size: 11px;"
                             % theme.AZUL_PROFUNDO)
        raiz.addWidget(titulo)

        fila = QtWidgets.QHBoxLayout()
        fila.setSpacing(7)

        self.btn_inicio = self._boton("inicio", "Ir al inicio",
                                      self.ir_al_inicio.emit)
        fila.addWidget(self.btn_inicio)

        self.btn_play = QtWidgets.QToolButton()
        self.btn_play.setIcon(icono("play", "#FFFFFF", 22))
        self.btn_play.setIconSize(QtCore.QSize(22, 22))
        self.btn_play.setFixedSize(38, 38)
        self.btn_play.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_play.setToolTip("Reproducir / pausar (barra espaciadora)")
        self.btn_play.setStyleSheet(
            "QToolButton { background: %s; border: none; border-radius: 19px; }"
            "QToolButton:hover { background: %s; }"
            "QToolButton:disabled { background: #A8C4DD; }"
            % (theme.AZUL, theme.AZUL_HOVER))
        self.btn_play.clicked.connect(self._alternar)
        fila.addWidget(self.btn_play)

        self.btn_stop = self._boton("stop", "Detener y volver al inicio",
                                    self.detener.emit)
        fila.addWidget(self.btn_stop)

        self.btn_fin = self._boton("fin", "Ir al final", self.ir_al_final.emit)
        fila.addWidget(self.btn_fin)

        fila.addSpacing(10)
        fila.addWidget(QtWidgets.QLabel("Velocidad:"))
        self.combo_velocidad = QtWidgets.QComboBox()
        for v in VELOCIDADES:
            self.combo_velocidad.addItem("%dx" % v, v)
        self.combo_velocidad.setCurrentIndex(VELOCIDADES.index(30))
        self.combo_velocidad.setFixedWidth(78)
        self.combo_velocidad.currentIndexChanged.connect(
            lambda _: self.velocidad_cambiada.emit(self.velocidad()))
        fila.addWidget(self.combo_velocidad)

        fila.addSpacing(6)
        fila.addWidget(QtWidgets.QLabel("Estela:"))
        self.combo_estela = QtWidgets.QComboBox()
        for etiqueta, segundos in ESTELAS:
            self.combo_estela.addItem(etiqueta, segundos)
        self.combo_estela.setCurrentIndex(2)
        self.combo_estela.setFixedWidth(102)
        self.combo_estela.currentIndexChanged.connect(
            lambda _: self.estela_cambiada.emit(self.estela()))
        fila.addWidget(self.combo_estela)

        fila.addSpacing(10)
        self.reloj = QtWidgets.QLabel("—")
        self.reloj.setFont(QtGui.QFont("Consolas", 10, QtGui.QFont.Bold))
        self.reloj.setStyleSheet("color: %s;" % theme.AZUL_PROFUNDO)
        self.reloj.setMinimumWidth(155)
        fila.addWidget(self.reloj)

        self.barra = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.barra.setRange(0, 1000)
        self.barra.setValue(1000)
        self.barra.sliderPressed.connect(lambda: self.pausar.emit())
        self.barra.valueChanged.connect(self._barra_movida)
        fila.addWidget(self.barra, 1)

        self.btn_video = QtWidgets.QPushButton("  GENERAR VIDEO")
        self.btn_video.setObjectName("primario")
        self.btn_video.setIcon(icono("video", "#FFFFFF"))
        self.btn_video.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_video.setToolTip("Exportar la reproducción a un archivo MP4")
        self.btn_video.clicked.connect(self.video_pedido)
        fila.addWidget(self.btn_video)

        raiz.addLayout(fila)
        self.habilitar(False)

    # -- API ---------------------------------------------------------------

    def _boton(self, nombre, ayuda, accion):
        boton = QtWidgets.QToolButton()
        boton.setIcon(icono(nombre, theme.AZUL_PROFUNDO, 18))
        boton.setIconSize(QtCore.QSize(18, 18))
        boton.setFixedSize(30, 30)
        boton.setToolTip(ayuda)
        boton.setCursor(QtCore.Qt.PointingHandCursor)
        boton.setStyleSheet(
            "QToolButton { border: 1px solid %s; border-radius: 6px;"
            " background: #FFFFFF; }"
            "QToolButton:hover { background: %s; }"
            "QToolButton:disabled { background: #F6F8FA; }"
            % (theme.BORDE, theme.AZUL_MUY_CLARO))
        boton.clicked.connect(accion)
        return boton

    def velocidad(self):
        return self.combo_velocidad.currentData()

    def estela(self):
        return self.combo_estela.currentData()

    def habilitar(self, activo):
        for w in (self.btn_inicio, self.btn_play, self.btn_stop, self.btn_fin,
                  self.barra, self.btn_video):
            w.setEnabled(activo)
        if not activo:
            self.reloj.setText("—")

    def poner_estado(self, reproduciendo):
        self._reproduciendo = reproduciendo
        self.btn_play.setIcon(icono("pausa" if reproduciendo else "play",
                                    "#FFFFFF", 22))

    def poner_reloj(self, momento):
        compact = self.width()<730
        self.reloj.setText(momento.strftime("%H:%M:%S" if compact else "%Y-%m-%d  %H:%M:%S") if momento else "—")
        self.reloj.setToolTip(momento.strftime('%Y-%m-%d %H:%M:%S') if momento else '')

    def poner_fraccion(self, fraccion):
        self._ajustando = True
        self.barra.setValue(int(max(0.0, min(1.0, fraccion)) * 1000))
        self._ajustando = False

    # -- interno -----------------------------------------------------------

    def _alternar(self):
        self.pausar.emit() if self._reproduciendo else self.reproducir.emit()

    def _barra_movida(self, valor):
        if self._ajustando:
            return
        self.fraccion_pedida.emit(valor / 1000.0)
