# -*- coding: utf-8 -*-
"""Shim de PySide.QtCore para InventorLoader (ver PySide/__init__.py)."""
from .._faltante import Faltante, getattr_modulo as _getattr_modulo

__all__ = ['Qt', 'QAbstractTableModel', 'QModelIndex', 'QByteArray']


class Qt(object):
    """Constantes de Qt que InventorLoader nombra (los valores no se usan al leer)."""
    DisplayRole = 0
    EditRole = 2
    CheckStateRole = 10
    Unchecked = 0
    Checked = 2
    Horizontal = 1
    Vertical = 2
    NoItemFlags = 0
    ItemIsSelectable = 1
    ItemIsEditable = 2
    ItemIsUserCheckable = 16
    ItemIsEnabled = 32
    ArrowCursor = 0
    WaitCursor = 3


class QModelIndex(object):
    """Índice inválido (se usa como valor por defecto de argumentos)."""

    def isValid(self):
        return False

    def row(self):
        return -1

    def column(self):
        return -1


class QAbstractTableModel(Faltante):
    """Clase base de importerClasses.TableModel (solo se usa en la GUI de FreeCAD)."""


class QByteArray(bytes):
    pass


__getattr__ = _getattr_modulo(__name__, globals())
