"""Analizar planos: se arrastran los planos o una carpeta completa y se analizan todos de una vez.

Cada plano queda con sus hallazgos (pantalla Hallazgos); con varios planos se revisa además el juego completo (lista de
planos, materiales, referencias cruzadas y revisiones).
"""
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QGroupBox, QHBoxLayout, QListWidget, QListWidgetItem,
                               QPlainTextEdit, QProgressBar, QVBoxLayout, QWidget)

from ..documento import EXTENSIONES
from .comunes import boton, encabezado, error, etiqueta, fila_botones
from .trabajador import TrabajoAnalisis


class ListaArchivos(QListWidget):
    cambiada = Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("zonaArchivos")
        self.setAcceptDrops(True)
        self.setSelectionMode(QListWidget.ExtendedSelection)
        self.setMinimumHeight(220)

    def agregar(self, rutas):
        existentes = {self.item(i).data(Qt.UserRole) for i in range(self.count())}
        for ruta in rutas:
            p = Path(ruta)
            candidatos = [x for x in p.rglob("*") if x.suffix.lower() in EXTENSIONES] if p.is_dir() else [p]
            for c in sorted(candidatos):
                if c.suffix.lower() in EXTENSIONES and str(c) not in existentes:
                    item = QListWidgetItem(f"{c.name}    —    {c.parent}")
                    item.setData(Qt.UserRole, str(c))
                    self.addItem(item)
                    existentes.add(str(c))
        self.cambiada.emit()

    def rutas(self):
        return [self.item(i).data(Qt.UserRole) for i in range(self.count())]

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        self.agregar([u.toLocalFile() for u in e.mimeData().urls()])
        e.acceptProposedAction()


class PaginaAnalizar(QWidget):
    terminado = Signal(list)  # ids de los análisis hechos (el del juego primero, si lo hubo)

    def __init__(self, ventana):
        super().__init__()
        self.ventana = ventana
        self.trabajo = None
        self.listos, self.errores, self.juego_id = [], [], None
        capa = QVBoxLayout(self)
        capa.setContentsMargins(20, 16, 20, 16)
        capa.setSpacing(12)
        capa.addWidget(encabezado("Analizar planos", "Arrastre aquí los planos o una carpeta completa (Inventor .idw, PDF, "
                                                     "imágenes o DXF) y pulse Analizar. Al terminar se abren los hallazgos de "
                                                     "cada plano para validarlos."))
        grupo = QGroupBox("Planos")
        g = QVBoxLayout(grupo)
        self.archivos = ListaArchivos()
        self.archivos.cambiada.connect(self._actualizar_estado)
        g.addWidget(self.archivos, 1)
        g.addWidget(fila_botones(boton("Agregar planos", self._agregar_archivos), boton("Agregar carpeta", self._agregar_carpeta),
                                 "estirar", boton("Quitar seleccionados", self._quitar), boton("Limpiar", self._limpiar)))
        capa.addWidget(grupo, 1)

        opciones = QHBoxLayout()
        opciones.addWidget(etiqueta("Lista de verificación"))
        self.lista = QComboBox()
        self.lista.setMinimumWidth(300)
        self.lista.setToolTip("«Guía ACP 2025» para planos nuevos; «Planos históricos» no exige las prácticas que no regían "
                              "cuando se dibujó el plano y conserva los requisitos técnicos.")
        opciones.addWidget(self.lista)
        opciones.addSpacing(16)
        self.juego = QCheckBox("Revisar también el juego completo (cruces entre los planos)")
        self.juego.setChecked(True)
        self.juego.setToolTip("Con varios planos: lista de planos contra planos incluidos, materiales, referencias y "
                              "revisiones (M-01 a M-08).")
        opciones.addWidget(self.juego)
        opciones.addStretch(1)
        capa.addLayout(opciones)

        self.barra = QProgressBar()
        self.barra.setValue(0)
        self.b_cancelar = boton("Cancelar", self._cancelar, "peligro")
        self.b_cancelar.setEnabled(False)
        self.b_analizar = boton("Analizar", self._analizar, "primario")
        self.b_analizar.setMinimumWidth(220)
        capa.addWidget(fila_botones(self.barra, self.b_cancelar, self.b_analizar))
        self.estado = etiqueta("Agregue los planos que quiere revisar.", "subtitulo")
        capa.addWidget(self.estado)
        self.registro = QPlainTextEdit()
        self.registro.setReadOnly(True)
        self.registro.setMaximumHeight(120)
        self.registro.setPlaceholderText("Resultado de cada plano analizado")
        capa.addWidget(self.registro)

    def recargar(self):
        actual = self.lista.currentData()
        self.lista.clear()
        for l in self.ventana.db.listas(solo_activas=True):
            self.lista.addItem(l["nombre"], l["id"])
        predeterminada = next((l["id"] for l in self.ventana.db.listas(solo_activas=True) if l["predeterminada"]), None)
        self.lista.setCurrentIndex(max(0, self.lista.findData(actual or predeterminada)))
        self._actualizar_estado()

    def _actualizar_estado(self):
        n = self.archivos.count()
        ocupado = self.trabajo is not None and self.trabajo.isRunning()
        self.juego.setEnabled(n > 1 and not ocupado)
        self.b_analizar.setEnabled(n > 0 and not ocupado)
        self.b_analizar.setText(f"Analizar los {n} planos" if n > 1 else "Analizar")
        if not ocupado:
            self.estado.setText(f"{n} plano(s) listos para analizar." if n else "Agregue los planos que quiere revisar.")

    def _agregar_archivos(self):
        filtro = "Planos (" + " ".join(f"*{e}" for e in sorted(EXTENSIONES)) + ")"
        rutas, _ = QFileDialog.getOpenFileNames(self, "Seleccionar planos", "", filtro)
        self.archivos.agregar(rutas)

    def _agregar_carpeta(self):
        carpeta = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta con planos")
        if carpeta:
            self.archivos.agregar([carpeta])

    def _quitar(self):
        for item in self.archivos.selectedItems():
            self.archivos.takeItem(self.archivos.row(item))
        self._actualizar_estado()

    def _limpiar(self):
        self.archivos.clear()
        self._actualizar_estado()

    def _analizar(self):
        rutas = self.archivos.rutas()
        if not rutas:
            return
        faltan = [r for r in rutas if not Path(r).exists()]
        if faltan:
            error(self, "No se encuentran los archivos:\n" + "\n".join(faltan))
            return
        varios = len(rutas) > 1
        opciones = {"proyecto_id": None, "lista_id": self.lista.currentData(), "disciplina": "Diseño de Máquinas",
                    "numero": "", "revision": "", "notas": "", "usar_ia": False,
                    "lote": self.ventana.db.nuevo_codigo().replace("RVP", "LOTE") if varios else ""}
        self.listos, self.errores, self.juego_id = [], [], None
        self.registro.clear()
        self.trabajo = TrabajoAnalisis(self.ventana.config, rutas, opciones, juego=varios and self.juego.isChecked())
        self.trabajo.progreso.connect(self._progreso)
        self.trabajo.archivo_listo.connect(self._listo)
        self.trabajo.archivo_error.connect(self._error)
        self.trabajo.juego_listo.connect(self._juego_listo)
        self.trabajo.finished.connect(self._fin)
        self.b_cancelar.setEnabled(True)
        self.trabajo.start()
        self._actualizar_estado()

    def _cancelar(self):
        if self.trabajo:
            self.trabajo.cancelar()
            self.estado.setText("Cancelando al terminar el paso actual…")

    def _progreso(self, texto, avance):
        self.estado.setText(texto)
        self.barra.setValue(avance)

    def _resumen(self, a):
        return (f"{a.get('altas') or 0} de prioridad alta, {a.get('medias') or 0} media y {a.get('bajas') or 0} baja; "
                f"{a['no_verificables']} no verificables")

    def _listo(self, aid, nombre):
        self.listos.append(aid)
        self.registro.appendPlainText(f"✔ {nombre}: {self._resumen(self.ventana.db.obtener_analisis(aid))}.")

    def _juego_listo(self, jid):
        self.juego_id = jid
        a = self.ventana.db.obtener_analisis(jid)
        self.registro.appendPlainText(f"✔ {a['archivo_nombre']}: {self._resumen(a)}.")

    def _error(self, nombre, detalle):
        self.errores.append(nombre)
        self.registro.appendPlainText(f"✖ {nombre}: {detalle}")

    def _fin(self):
        self.b_cancelar.setEnabled(False)
        self.trabajo = None
        self.barra.setValue(0)
        if self.errores and not self.listos:
            self._actualizar_estado()
            error(self, "No fue posible analizar los planos. Revise el registro.")
            return
        self.archivos.clear()
        self._actualizar_estado()
        self.estado.setText(f"Se analizaron {len(self.listos)} plano(s)" + (f"; {len(self.errores)} con error" if self.errores else "")
                            + ". Los hallazgos están en la pantalla Hallazgos.")
        self.terminado.emit(([self.juego_id] if self.juego_id else []) + self.listos)
