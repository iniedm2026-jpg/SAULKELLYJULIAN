# -*- coding: utf-8 -*-
"""Shim de PySide (el envoltorio de Qt que trae FreeCAD) para InventorLoader.

No es Qt: los lectores de segmentos no crean ventanas ni objetos Qt. Solo existen los nombres
que InventorLoader evalúa al importar (clase base de TableModel, QModelIndex() en argumentos por
defecto) y QMessageBox silencioso. No interfiere con PySide6 de la aplicación (nombre distinto).
"""
from . import QtCore, QtGui  # noqa: F401
