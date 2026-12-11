# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Pregrabado del mapa base, para trabajar sin conexion.

Descarga UNA vez el corredor por el que pasan los transitos cargados y lo deja
en disco. A partir de ahi la aplicacion puede trabajar en modo local: no pide
nada a la red mientras se usa el mapa.

Se pregraba el CORREDOR de la ruta y no el rectangulo que la contiene. El
Canal es una linea de unos 80 km y menos de uno de ancho: su rectangulo
envolvente es casi todo tierra y mar que nadie va a mirar. Medido sobre un
transito real, niveles 12 a 17:

    rectangulo del Canal ... 65 038 teselas  (~1.4 GB)
    corredor de la ruta ....  4 665 teselas  (~103 MB)   el 7 %

El trabajo va en un hilo aparte y se puede cancelar. Lo que ya este descargado
no se vuelve a pedir, asi que repetirlo despues de una interrupcion continua
donde se quedo.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from mapview import teselas
from processing import fondo as mod_fondo
from processing import mapa_local

from .. import theme


class _Trabajador(QtCore.QThread):

    avance = QtCore.Signal(int, int, str)
    terminado = QtCore.Signal(bool, str)

    def __init__(self, pregrabador, padre=None):
        super().__init__(padre)
        self.pregrabador = pregrabador
        self._cancelar = False

    def cancelar(self):
        self._cancelar = True

    def run(self):
        try:
            completo = self.pregrabador.ejecutar(
                progreso=lambda h, t, m: self.avance.emit(h, t, m),
                cancelado=lambda: self._cancelar)
        except Exception as err:                               # noqa: BLE001
            self.terminado.emit(False, u"%s: %s" % (type(err).__name__, err))
            return
        self.terminado.emit(completo, self.pregrabador.resumen())


class DialogoMapaLocal(QtWidgets.QDialog):

    def __init__(self, padre, puntos, nombre_servicio):
        super().__init__(padre)
        self.setWindowTitle(u"Mapa local — pregrabar el área")
        self.setMinimumWidth(620)
        self.puntos = puntos or []
        self.nombre_servicio = nombre_servicio
        self.trabajador = None

        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setSpacing(10)

        texto = QtWidgets.QLabel(
            u"Descarga una vez el corredor por el que pasan los tránsitos "
            u"cargados y lo guarda en disco. Después, con «Mapa local» "
            u"activado, la aplicación no pide nada a la red mientras usas el "
            u"mapa.")
        texto.setWordWrap(True)
        raiz.addWidget(texto)

        formulario = QtWidgets.QFormLayout()
        self.combo_servicio = QtWidgets.QComboBox()
        for nombre in teselas.nombres():
            servicio, _, _ = mod_fondo.servicio_de(nombre)
            if servicio and servicio != 'Local_Map':
                self.combo_servicio.addItem(nombre, servicio)
        if self.nombre_servicio:
            i = self.combo_servicio.findText(self.nombre_servicio)
            if i >= 0:
                self.combo_servicio.setCurrentIndex(i)
        formulario.addRow(u"Mapa base:", self.combo_servicio)

        self.spin_min = QtWidgets.QSpinBox()
        self.spin_min.setRange(10, 19)
        self.spin_min.setValue(mapa_local.ZOOM_MINIMO)
        self.spin_max = QtWidgets.QSpinBox()
        self.spin_max.setRange(10, 19)
        self.spin_max.setValue(mapa_local.ZOOM_MAXIMO)
        niveles = QtWidgets.QHBoxLayout()
        niveles.addWidget(self.spin_min)
        niveles.addWidget(QtWidgets.QLabel(u"a"))
        niveles.addWidget(self.spin_max)
        niveles.addStretch(1)
        formulario.addRow(u"Niveles de acercamiento:", niveles)
        raiz.addLayout(formulario)

        self.lbl_presupuesto = QtWidgets.QLabel()
        self.lbl_presupuesto.setWordWrap(True)
        self.lbl_presupuesto.setStyleSheet(
            "color: %s; font-weight: 600;" % theme.AZUL_PROFUNDO)
        raiz.addWidget(self.lbl_presupuesto)

        self.barra = QtWidgets.QProgressBar()
        self.barra.setVisible(False)
        raiz.addWidget(self.barra)
        self.lbl_estado = QtWidgets.QLabel()
        self.lbl_estado.setWordWrap(True)
        raiz.addWidget(self.lbl_estado)

        botones = QtWidgets.QHBoxLayout()
        self.btn_calcular = QtWidgets.QPushButton(u"Calcular")
        self.btn_descargar = QtWidgets.QPushButton(u"Pregrabar")
        self.btn_descargar.setObjectName("azul")
        self.btn_cancelar = QtWidgets.QPushButton(u"Cancelar")
        self.btn_cancelar.setVisible(False)
        self.btn_cerrar = QtWidgets.QPushButton(u"Cerrar")
        botones.addWidget(self.btn_calcular)
        botones.addStretch(1)
        botones.addWidget(self.btn_cancelar)
        botones.addWidget(self.btn_descargar)
        botones.addWidget(self.btn_cerrar)
        raiz.addLayout(botones)

        self.btn_calcular.clicked.connect(self._calcular)
        self.btn_descargar.clicked.connect(self._descargar)
        self.btn_cancelar.clicked.connect(self._cancelar)
        self.btn_cerrar.clicked.connect(self.reject)
        self.spin_min.valueChanged.connect(self._calcular)
        self.spin_max.valueChanged.connect(self._calcular)
        self._calcular()

    # ------------------------------------------------------------------

    def _pregrabador(self):
        servicio = self.combo_servicio.currentData()
        z0 = min(self.spin_min.value(), self.spin_max.value())
        z1 = max(self.spin_min.value(), self.spin_max.value())
        return mapa_local.Pregrabador(servicio, z_min=z0, z_max=z1,
                                      ruta=self.puntos or None)

    def _calcular(self):
        if not self.puntos:
            self.lbl_presupuesto.setText(
                u"No hay ningún tránsito cargado. Se pregrabaría el rectángulo "
                u"completo del Canal, que es mucho más pesado: procesa primero "
                u"un archivo para pregrabar sólo su corredor.")
        pg = self._pregrabador()
        plan = pg.plan()
        mb = len(plan) * mapa_local.BYTES_POR_TESELA / 1e6
        ya = 0
        import os
        base = mod_fondo.carpeta_cache()
        marca = pg.servicio.replace("/", "_")
        for z, x, y in plan:
            ruta = os.path.join(base, marca, str(z), str(y), "%d.img" % x)
            if os.path.isfile(ruta) and os.path.getsize(ruta) > 0:
                ya += 1
        faltan = len(plan) - ya
        self.lbl_presupuesto.setText(
            u"%d teselas en total, de las que %d ya están guardadas. "
            u"Faltan %d, unos %.0f MB de descarga."
            % (len(plan), ya, faltan,
               faltan * mapa_local.BYTES_POR_TESELA / 1e6))
        self.btn_descargar.setEnabled(faltan > 0)
        if faltan == 0:
            self.lbl_estado.setText(
                u"El área ya está pregrabada: puedes activar «Mapa local».")

    def _descargar(self):
        self.trabajador = _Trabajador(self._pregrabador(), self)
        self.trabajador.avance.connect(self._avance)
        self.trabajador.terminado.connect(self._fin)
        self.barra.setVisible(True)
        self.btn_cancelar.setVisible(True)
        self.btn_descargar.setEnabled(False)
        self.btn_calcular.setEnabled(False)
        self.trabajador.start()

    def _cancelar(self):
        if self.trabajador is not None:
            self.btn_cancelar.setEnabled(False)
            self.lbl_estado.setText(u"Cancelando…")
            self.trabajador.cancelar()

    @QtCore.Slot(int, int, str)
    def _avance(self, hechas, total, mensaje):
        self.barra.setMaximum(max(1, total))
        self.barra.setValue(hechas)
        self.lbl_estado.setText(mensaje)

    @QtCore.Slot(bool, str)
    def _fin(self, completo, resumen):
        self.barra.setVisible(False)
        self.btn_cancelar.setVisible(False)
        self.btn_cancelar.setEnabled(True)
        self.btn_calcular.setEnabled(True)
        self.lbl_estado.setText(
            (u"Pregrabado terminado. " if completo
             else u"Pregrabado interrumpido. ") + resumen)
        self._calcular()

    def closeEvent(self, evento):
        if self.trabajador is not None and self.trabajador.isRunning():
            self.trabajador.cancelar()
            self.trabajador.wait(3000)
        super().closeEvent(evento)
