# -*- coding: utf-8 -*-
"""Shim de xlrd para InventorLoader: solo se usa si xlrd no está instalado.

InventorLoader lo usa para volcar libros de Excel incrustados (no afecta a los segmentos).
"""
from . import book  # noqa: F401

__version__ = '0-shim'


class XLRDError(Exception):
    pass


def open_workbook(*args, **kwargs):
    raise XLRDError("xlrd no está disponible (shim de rvp.idw)")
