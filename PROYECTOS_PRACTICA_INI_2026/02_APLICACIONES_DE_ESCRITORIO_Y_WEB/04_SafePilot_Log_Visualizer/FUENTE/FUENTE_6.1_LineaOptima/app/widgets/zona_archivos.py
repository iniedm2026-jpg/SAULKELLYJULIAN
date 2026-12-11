# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Zona de archivos con arrastrar y soltar.

Acepta archivos sueltos y carpetas completas arrastradas desde el Explorador
de Windows. Al arrastrar algo encima, el area muestra el aviso de soltar.
Ignora lo que no sea compatible, evita duplicados y permite quitar lo que se
haya agregado.
"""

import os

from PySide6 import QtCore, QtGui, QtWidgets

from .. import theme
from .comunes import icono

EXTENSIONES = (".log", ".txt", ".nmea")
MAX_PROFUNDIDAD = 4          # al arrastrar una carpeta, hasta donde se busca


def _compatible(ruta):
    return os.path.isfile(ruta) and ruta.lower().endswith(EXTENSIONES)


def buscar_en_carpeta(carpeta, profundidad=MAX_PROFUNDIDAD):
    """Archivos compatibles dentro de una carpeta, recorriendola por niveles."""
    encontrados = []
    raiz = os.path.abspath(carpeta)
    base = raiz.rstrip(os.sep).count(os.sep)
    for actual, subcarpetas, archivos in os.walk(raiz):
        if actual.rstrip(os.sep).count(os.sep) - base >= profundidad:
            subcarpetas[:] = []
        for nombre in sorted(archivos):
            if nombre.lower().endswith(EXTENSIONES):
                encontrados.append(os.path.join(actual, nombre))
    return encontrados


class ListaArchivos(QtWidgets.QListWidget):
    """Lista con soporte de arrastrar y soltar."""

    archivos_soltados = QtCore.Signal(list)
    arrastre_activo = QtCore.Signal(bool)

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setAcceptDrops(True)
        self.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.setAlternatingRowColors(False)
        self.setUniformItemSizes(True)
        self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)

    # -- arrastrar y soltar ----------------------------------------------

    def _tiene_algo_util(self, evento):
        datos = evento.mimeData()
        if not datos.hasUrls():
            return False
        for url in datos.urls():
            ruta = url.toLocalFile()
            if not ruta:
                continue
            if os.path.isdir(ruta) or _compatible(ruta):
                return True
        return False

    def dragEnterEvent(self, evento):
        if self._tiene_algo_util(evento):
            evento.acceptProposedAction()
            self.arrastre_activo.emit(True)
        else:
            evento.ignore()

    def dragMoveEvent(self, evento):
        if self._tiene_algo_util(evento):
            evento.acceptProposedAction()
        else:
            evento.ignore()

    def dragLeaveEvent(self, evento):
        self.arrastre_activo.emit(False)
        super().dragLeaveEvent(evento)

    def dropEvent(self, evento):
        self.arrastre_activo.emit(False)
        rutas = []
        for url in evento.mimeData().urls():
            ruta = url.toLocalFile()
            if not ruta:
                continue
            if os.path.isdir(ruta):
                rutas.extend(buscar_en_carpeta(ruta))
            elif _compatible(ruta):
                rutas.append(ruta)
        evento.acceptProposedAction()
        if rutas:
            self.archivos_soltados.emit(rutas)


class ZonaArchivos(QtWidgets.QWidget):
    """Lista + botones + cartel de soltar."""

    cambio = QtCore.Signal()
    aviso = QtCore.Signal(str)

    def __init__(self, padre=None):
        super().__init__(padre)
        self._rutas = []

        raiz = QtWidgets.QHBoxLayout(self)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(12)

        # --- pila: lista y cartel de soltar, superpuestos ---
        self._pila = QtWidgets.QStackedLayout()
        self._pila.setStackingMode(QtWidgets.QStackedLayout.StackAll)

        contenedor = QtWidgets.QWidget(self)
        contenedor.setLayout(self._pila)

        self.lista = ListaArchivos(contenedor)
        self.lista.archivos_soltados.connect(self.agregar)
        self.lista.arrastre_activo.connect(self._mostrar_cartel)
        self._pila.addWidget(self.lista)

        self.cartel = _CartelSoltar(contenedor)
        self.cartel.hide()
        self._pila.addWidget(self.cartel)

        raiz.addWidget(contenedor, 1)

        # --- botones ---
        columna = QtWidgets.QVBoxLayout()
        columna.setSpacing(6)
        self.btn_archivos = QtWidgets.QPushButton("  Agregar archivos…")
        self.btn_archivos.setIcon(icono("archivo"))
        self.btn_archivos.clicked.connect(self.elegir_archivos)

        self.btn_carpeta = QtWidgets.QPushButton("  Agregar carpeta…")
        self.btn_carpeta.setIcon(icono("carpeta"))
        self.btn_carpeta.clicked.connect(self.elegir_carpeta)

        self.btn_quitar = QtWidgets.QPushButton("  Quitar selección")
        self.btn_quitar.setIcon(icono("limpiar"))
        self.btn_quitar.clicked.connect(self.quitar_seleccion)

        self.btn_limpiar = QtWidgets.QPushButton("  Limpiar lista")
        self.btn_limpiar.setObjectName("peligro")
        self.btn_limpiar.setIcon(icono("papelera", theme.ROJO))
        self.btn_limpiar.clicked.connect(self.limpiar)

        for boton in (self.btn_archivos, self.btn_carpeta, self.btn_quitar,
                      self.btn_limpiar):
            boton.setMinimumWidth(180)
            boton.setCursor(QtCore.Qt.PointingHandCursor)
            columna.addWidget(boton)
        columna.addStretch(1)
        raiz.addLayout(columna)

        self.setMinimumHeight(132)
        self._actualizar_botones()

    # -- API --------------------------------------------------------------

    def rutas(self):
        return list(self._rutas)

    def agregar(self, rutas):
        nuevos, repetidos, descartados = 0, 0, 0
        for ruta in rutas:
            ruta = os.path.abspath(ruta)
            if not _compatible(ruta):
                descartados += 1
                continue
            if ruta in self._rutas:
                repetidos += 1
                continue
            self._rutas.append(ruta)
            elemento = QtWidgets.QListWidgetItem(icono("archivo"),
                                                 os.path.basename(ruta))
            elemento.setToolTip(ruta)
            elemento.setData(QtCore.Qt.UserRole, ruta)
            self.lista.addItem(elemento)
            nuevos += 1

        partes = []
        if nuevos:
            partes.append("%d archivo(s) agregado(s)" % nuevos)
        if repetidos:
            partes.append("%d repetido(s) omitido(s)" % repetidos)
        if descartados:
            partes.append("%d incompatible(s) ignorado(s)" % descartados)
        if partes:
            self.aviso.emit("; ".join(partes) + ".")
        self._actualizar_botones()
        self.cambio.emit()

    def elegir_archivos(self):
        rutas, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self, "Seleccionar logs de SafePilot", "",
            "Logs SafePilot (*.log *.txt *.nmea);;Todos los archivos (*.*)")
        if rutas:
            self.agregar(rutas)

    def elegir_carpeta(self):
        carpeta = QtWidgets.QFileDialog.getExistingDirectory(
            self, "Seleccionar una carpeta con logs")
        if not carpeta:
            return
        encontrados = buscar_en_carpeta(carpeta)
        if not encontrados:
            self.aviso.emit("La carpeta no contiene archivos .log, .txt ni .nmea.")
            return
        self.agregar(encontrados)

    def quitar_seleccion(self):
        for elemento in self.lista.selectedItems():
            ruta = elemento.data(QtCore.Qt.UserRole)
            if ruta in self._rutas:
                self._rutas.remove(ruta)
            self.lista.takeItem(self.lista.row(elemento))
        self._actualizar_botones()
        self.cambio.emit()

    def limpiar(self):
        self._rutas = []
        self.lista.clear()
        self._actualizar_botones()
        self.cambio.emit()

    # -- interno ----------------------------------------------------------

    def _mostrar_cartel(self, visible):
        self.cartel.setVisible(visible)
        if visible:
            self.cartel.raise_()

    def _actualizar_botones(self):
        hay = bool(self._rutas)
        self.btn_quitar.setEnabled(hay)
        self.btn_limpiar.setEnabled(hay)
        self.lista.setProperty("vacia", not hay)


class _CartelSoltar(QtWidgets.QWidget):
    """Aviso que aparece mientras se arrastra algo sobre la lista."""

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)

    def paintEvent(self, _evento):
        pintor = QtGui.QPainter(self)
        pintor.setRenderHint(QtGui.QPainter.Antialiasing, True)
        rect = self.rect().adjusted(2, 2, -3, -3)

        pintor.setBrush(QtGui.QColor(232, 242, 252, 242))
        pluma = QtGui.QPen(QtGui.QColor(theme.AZUL), 2, QtCore.Qt.DashLine)
        pintor.setPen(pluma)
        pintor.drawRoundedRect(rect, 8, 8)

        centro = rect.center()
        pintor.setPen(QtGui.QPen(QtGui.QColor(theme.AZUL), 2,
                                 QtCore.Qt.SolidLine, QtCore.Qt.RoundCap,
                                 QtCore.Qt.RoundJoin))
        pintor.setBrush(QtCore.Qt.NoBrush)
        cx, cy = centro.x(), centro.y() - 16
        pintor.drawPolyline(QtGui.QPolygonF([
            QtCore.QPointF(cx - 11, cy - 15), QtCore.QPointF(cx + 4, cy - 15),
            QtCore.QPointF(cx + 11, cy - 8), QtCore.QPointF(cx + 11, cy + 15),
            QtCore.QPointF(cx - 11, cy + 15), QtCore.QPointF(cx - 11, cy - 15),
        ]))
        pintor.drawPolyline(QtGui.QPolygonF([
            QtCore.QPointF(cx + 4, cy - 15), QtCore.QPointF(cx + 4, cy - 8),
            QtCore.QPointF(cx + 11, cy - 8)]))

        fuente = QtGui.QFont(theme.FUENTE, 12, QtGui.QFont.Bold)
        pintor.setFont(fuente)
        pintor.setPen(QtGui.QColor(theme.AZUL_PROFUNDO))
        pintor.drawText(QtCore.QRect(rect.x(), centro.y() + 10,
                                     rect.width(), 24),
                        QtCore.Qt.AlignHCenter,
                        "Suelta tus archivos aquí")

        pintor.setFont(QtGui.QFont(theme.FUENTE, 9))
        pintor.setPen(QtGui.QColor(theme.TEXTO_SEC))
        pintor.drawText(QtCore.QRect(rect.x(), centro.y() + 34,
                                     rect.width(), 20),
                        QtCore.Qt.AlignHCenter,
                        ".log  ·  .txt  ·  .nmea  ·  o una carpeta completa")
        pintor.end()
