# -*- coding: utf-8 -*-
"""Shim de ImportGui (FreeCAD): los lectores de InventorLoader no lo usan para leer .idw.

Cualquier atributo público devuelve un marcador que lanza NotImplementedError al usarse.
"""
from ._faltante import getattr_modulo as _getattr_modulo

__getattr__ = _getattr_modulo('ImportGui', globals())
