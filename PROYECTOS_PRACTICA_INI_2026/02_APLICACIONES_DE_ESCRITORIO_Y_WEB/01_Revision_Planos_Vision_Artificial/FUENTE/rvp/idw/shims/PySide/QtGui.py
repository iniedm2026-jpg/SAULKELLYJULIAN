# -*- coding: utf-8 -*-
"""Shim de PySide.QtGui para InventorLoader (ver PySide/__init__.py)."""
from .._faltante import clase as _clase, getattr_modulo as _getattr_modulo

__all__ = ['QMessageBox', 'QPushButton', 'QPixmap', 'QApplication']


class QMessageBox(object):
    """QMessageBox sin interfaz: no muestra nada y responde siempre 'Sí'."""
    Yes = 0x4000
    No = 0x10000
    Ok = 0x400
    Cancel = 0x400000
    Question = 4
    ActionRole = 3
    RejectRole = 1

    @staticmethod
    def critical(*args, **kwargs):
        return QMessageBox.Ok

    @staticmethod
    def warning(*args, **kwargs):
        return QMessageBox.Ok

    @staticmethod
    def information(*args, **kwargs):
        return QMessageBox.Ok

    @staticmethod
    def question(*args, **kwargs):
        return QMessageBox.Yes


QPushButton = _clase(__name__, 'QPushButton')
QPixmap = _clase(__name__, 'QPixmap')
QApplication = _clase(__name__, 'QApplication')

__getattr__ = _getattr_modulo(__name__, globals())
