"""Configuración: lo mínimo para analizar (quién revisa, dónde se guardan los datos y el OCR)."""
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QFormLayout, QGroupBox, QHBoxLayout, QLineEdit, QVBoxLayout,
                               QWidget)

from .. import detector
from ..rutas import CARPETA_BASE, guardar_config
from .comunes import boton, encabezado, etiqueta, fila_botones, informar


class PaginaConfiguracion(QWidget):
    def __init__(self, ventana):
        super().__init__()
        self.ventana = ventana
        capa = QVBoxLayout(self)
        capa.setContentsMargins(20, 16, 20, 16)
        capa.setSpacing(12)
        capa.addWidget(encabezado("Configuración", "Quién revisa, dónde se guardan los análisis y cómo se lee el texto."))

        general = QGroupBox("General")
        f = QFormLayout(general)
        self.usuario = QLineEdit()
        self.usuario.setPlaceholderText("Nombre que se registra en las validaciones y los reportes")
        self.carpeta = QLineEdit()
        fila = QHBoxLayout()
        fila.addWidget(self.carpeta, 1)
        fila.addWidget(boton("Examinar…", self._elegir_carpeta))
        f.addRow("Usuario revisor", self.usuario)
        f.addRow("Carpeta de datos", fila)
        f.addRow("", etiqueta("El cambio de carpeta de datos se aplica al reiniciar la aplicación.", "subtitulo"))
        capa.addWidget(general)

        lectura = QGroupBox("Lectura del plano")
        f = QFormLayout(lectura)
        self.ocr = QCheckBox("Leer con OCR las hojas escaneadas o sin texto vectorial")
        self.contraste = QCheckBox("Comparar cada dato de los PDF vectoriales con lo que el OCR lee impreso")
        self.contraste.setToolTip("Lee también con OCR la hoja impresa de cada PDF vectorial y compara cada dato con lo que se "
                                  "ve; lee el texto dibujado con trazos que no está en la capa de texto. Suma unos segundos "
                                  "por hoja.")
        self.ocr.toggled.connect(self.contraste.setEnabled)
        self.idioma = QComboBox()
        self.idioma.setEditable(True)
        self.idioma.addItems(["es-MX", "es-ES", "en-US"])
        self.detector = QCheckBox("Buscar globos, marcos GD&&T, símbolos de dato, soldaduras y símbolo de proyección en "
                                  "escaneos y PDF (detector propio)")
        f.addRow("", self.ocr)
        f.addRow("", self.contraste)
        f.addRow("Idioma del OCR", self.idioma)
        f.addRow("", self.detector)
        f.addRow("", etiqueta("El OCR de Windows y el detector se ejecutan en este equipo; no se envía nada fuera de él.",
                              "subtitulo", True))
        capa.addWidget(lectura)
        capa.addWidget(fila_botones("estirar", boton("Guardar configuración", self._guardar, "primario")))
        capa.addStretch(1)

    def recargar(self):
        c = self.ventana.config
        self.usuario.setText(c.get("usuario", ""))
        self.carpeta.setText(c.get("carpeta_datos", ""))
        self.ocr.setChecked(bool(c.get("ocr_activo", True)))
        self.contraste.setChecked(bool(c.get("ocr_contraste", True)))
        self.contraste.setEnabled(self.ocr.isChecked())
        self.idioma.setCurrentText(c.get("ocr_idioma", "es-MX"))
        self.detector.setChecked(bool(c.get("detector_simbolos", True)) and detector.disponible())
        self.detector.setEnabled(detector.disponible())

    def _elegir_carpeta(self):
        carpeta = QFileDialog.getExistingDirectory(self, "Carpeta de datos", self.carpeta.text())
        if carpeta:
            self.carpeta.setText(carpeta)

    def _guardar(self):
        c = self.ventana.config
        c.update({"usuario": self.usuario.text().strip(), "carpeta_datos": self.carpeta.text().strip() or str(CARPETA_BASE / "datos"),
                  "ocr_activo": self.ocr.isChecked(), "ocr_contraste": self.contraste.isChecked(),
                  "ocr_idioma": self.idioma.currentText().strip() or "es-MX"})
        if detector.disponible():
            c["detector_simbolos"] = self.detector.isChecked()
        guardar_config(c)
        self.recargar()
        self.ventana.config_cambiada()
        informar(self, "Configuración guardada.")
