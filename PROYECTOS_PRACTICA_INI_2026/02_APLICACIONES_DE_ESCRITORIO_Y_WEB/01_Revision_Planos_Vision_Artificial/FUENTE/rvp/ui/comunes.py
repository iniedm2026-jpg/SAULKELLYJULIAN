"""Componentes reutilizables de la interfaz."""
import os
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QFont
from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QHeaderView, QLabel, QMessageBox, QPushButton,
                               QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)


def boton(texto, al_clic=None, tipo="", tooltip=""):
    b = QPushButton(texto)
    if tipo:
        b.setProperty("tipo", tipo)
    if tooltip:
        b.setToolTip(tooltip)
    if al_clic:
        b.clicked.connect(al_clic)
    b.setCursor(Qt.PointingHandCursor)
    return b


def etiqueta(texto="", nombre="", envolver=False):
    e = QLabel(texto)
    if nombre:
        e.setObjectName(nombre)
    e.setWordWrap(envolver)
    return e


def encabezado(titulo, subtitulo=""):
    caja = QWidget()
    capa = QVBoxLayout(caja)
    capa.setContentsMargins(0, 0, 0, 4)
    capa.setSpacing(2)
    capa.addWidget(etiqueta(titulo, "titulo"))
    if subtitulo:
        capa.addWidget(etiqueta(subtitulo, "subtitulo", True))
    return caja


def fila_botones(*widgets, alinear_derecha=False):
    caja = QWidget()
    capa = QHBoxLayout(caja)
    capa.setContentsMargins(0, 0, 0, 0)
    capa.setSpacing(8)
    if alinear_derecha:
        capa.addStretch(1)
    for w in widgets:
        if w == "estirar":
            capa.addStretch(1)
        else:
            capa.addWidget(w)
    return caja


def tabla(columnas, anchos=None, estirar=None):
    t = QTableWidget(0, len(columnas))
    t.setHorizontalHeaderLabels(columnas)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.setAlternatingRowColors(True)
    t.verticalHeader().setVisible(False)
    t.setWordWrap(True)
    cab = t.horizontalHeader()
    cab.setHighlightSections(False)
    for i, ancho in enumerate(anchos or []):
        t.setColumnWidth(i, ancho)
    if estirar is not None:
        cab.setSectionResizeMode(estirar, QHeaderView.Stretch)
    return t


def celda(texto, color=None, negrita=False, dato=None, centrar=False):
    item = QTableWidgetItem("" if texto is None else str(texto))
    if color:
        item.setForeground(QBrush(QColor(color)))
    if negrita:
        f = QFont()
        f.setBold(True)
        item.setFont(f)
    if dato is not None:
        item.setData(Qt.UserRole, dato)
    if centrar:
        item.setTextAlignment(Qt.AlignCenter)
    item.setToolTip(item.text())
    return item


def llenar(t, filas, ajustar_filas=True):
    t.setSortingEnabled(False)
    t.setRowCount(len(filas))
    for r, fila in enumerate(filas):
        for c, valor in enumerate(fila):
            t.setItem(r, c, valor if isinstance(valor, QTableWidgetItem) else celda(valor))
    if ajustar_filas:
        t.resizeRowsToContents()


def dato_fila(t, columna=0):
    fila = t.currentRow()
    if fila < 0 or not t.item(fila, columna):
        return None
    return t.item(fila, columna).data(Qt.UserRole)


def informar(padre, texto, titulo="Revisión de Planos"):
    QMessageBox.information(padre, titulo, texto)


def error(padre, texto, titulo="Revisión de Planos"):
    QMessageBox.critical(padre, titulo, texto)


def confirmar(padre, texto, titulo="Revisión de Planos"):
    return QMessageBox.question(padre, titulo, texto, QMessageBox.Yes | QMessageBox.No, QMessageBox.No) == QMessageBox.Yes


def abrir(ruta):
    if ruta and Path(ruta).exists():
        os.startfile(str(ruta))
        return True
    return False
