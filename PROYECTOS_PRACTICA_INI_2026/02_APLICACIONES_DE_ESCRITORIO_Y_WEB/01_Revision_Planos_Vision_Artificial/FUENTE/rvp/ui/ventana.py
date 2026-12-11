"""Ventana principal: Analizar planos y Hallazgos (más la configuración)."""
from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QMainWindow, QMessageBox, QStackedWidget,
                               QStyle, QVBoxLayout, QWidget)

from .. import NOMBRE_APP, NOMBRE_COMPLETO, VERSION
from ..datos import BaseDatos
from ..rutas import carpeta_datos, recurso, usuario_actual
from .analizar import PaginaAnalizar
from .configuracion import PaginaConfiguracion
from .hallazgos import PaginaHallazgos

ANALIZAR, HALLAZGOS, CONFIGURACION = range(3)


class VentanaPrincipal(QMainWindow):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.db = BaseDatos(carpeta_datos(config))
        self.setWindowTitle(f"{NOMBRE_COMPLETO} {VERSION}")
        icono = recurso("rvp.ico")
        if icono.exists():
            self.setWindowIcon(QIcon(str(icono)))
        self.resize(1440, 900)
        self.setMinimumSize(1100, 700)

        central = QWidget()
        capa = QHBoxLayout(central)
        capa.setContentsMargins(0, 0, 0, 0)
        capa.setSpacing(0)
        lateral = QWidget()
        lateral.setFixedWidth(180)
        lateral.setStyleSheet("background:#003E6C;")
        cl = QVBoxLayout(lateral)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)
        marca = QLabel(NOMBRE_APP)
        marca.setObjectName("marca")
        sub = QLabel("Planos de Diseño de Máquinas")
        sub.setObjectName("marcaSub")
        cl.addWidget(marca)
        cl.addWidget(sub)
        self.navegacion = QListWidget()
        self.navegacion.setObjectName("navegacion")
        self.navegacion.setIconSize(QSize(18, 18))
        cl.addWidget(self.navegacion, 1)
        version = QLabel(f"  Versión {VERSION}")
        version.setStyleSheet("color:#7F9FBF;padding:8px;font-size:8pt;")
        version.setToolTip("Lector .idw basado en InventorLoader (GPL-2.0). Los hallazgos son apoyo al revisor; la aplicación "
                           "no certifica planos.")
        cl.addWidget(version)
        capa.addWidget(lateral)

        self.paginas = QStackedWidget()
        capa.addWidget(self.paginas, 1)
        self.setCentralWidget(central)

        self.analizar = PaginaAnalizar(self)
        self.hallazgos = PaginaHallazgos(self)
        self.configuracion = PaginaConfiguracion(self)
        estilo = self.style()
        for texto, pagina, icono_std in (("Analizar planos", self.analizar, QStyle.SP_FileDialogNewFolder),
                                         ("Hallazgos", self.hallazgos, QStyle.SP_FileDialogContentsView),
                                         ("Configuración", self.configuracion, QStyle.SP_FileDialogInfoView)):
            self.navegacion.addItem(QListWidgetItem(estilo.standardIcon(icono_std), texto))
            self.paginas.addWidget(pagina)
        self.navegacion.currentRowChanged.connect(self._navegar)
        self.analizar.terminado.connect(self._analisis_terminado)
        self.hallazgos.analizar_mas.connect(lambda: self.navegacion.setCurrentRow(ANALIZAR))
        self._actualizar_estado()
        # con análisis guardados se abre en sus hallazgos; si no, en analizar
        self.navegacion.setCurrentRow(HALLAZGOS if self.db.analisis() else ANALIZAR)

    def _navegar(self, fila):
        if fila == ANALIZAR:
            self.analizar.recargar()
        elif fila == HALLAZGOS:
            self.hallazgos.refrescar_planos()
        elif fila == CONFIGURACION:
            self.configuracion.recargar()
        self.paginas.setCurrentIndex(fila)

    def mostrar_analisis(self, aid):
        """Abre los hallazgos de un análisis."""
        self.navegacion.blockSignals(True)
        self.navegacion.setCurrentRow(HALLAZGOS)
        self.navegacion.blockSignals(False)
        self.paginas.setCurrentIndex(HALLAZGOS)
        self.hallazgos.buscar.blockSignals(True)
        self.hallazgos.buscar.clear()
        self.hallazgos.buscar.blockSignals(False)
        self.hallazgos.refrescar_planos(seleccionar=aid)

    def _analisis_terminado(self, ids):
        if ids:
            self.mostrar_analisis(ids[0])

    def config_cambiada(self):
        self._actualizar_estado()

    def _actualizar_estado(self):
        self.statusBar().showMessage(f"Usuario: {usuario_actual(self.config)}    ·    Datos: {self.db.ruta.parent}")

    def closeEvent(self, evento):
        for trabajo in (self.analizar.trabajo, self.hallazgos.trabajo):
            if trabajo is not None and trabajo.isRunning():
                if QMessageBox.question(self, NOMBRE_APP, "Hay un análisis en curso. ¿Desea cancelarlo y salir?") != QMessageBox.Yes:
                    evento.ignore()
                    return
                trabajo.cancelar()
                trabajo.wait(15000)
        evento.accept()
