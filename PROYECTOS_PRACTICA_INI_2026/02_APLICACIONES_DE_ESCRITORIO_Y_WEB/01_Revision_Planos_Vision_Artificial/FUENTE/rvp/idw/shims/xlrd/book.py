# -*- coding: utf-8 -*-
"""Shim de xlrd.book (ver xlrd/__init__.py)."""


def open_workbook_xls(*args, **kwargs):
    from . import XLRDError
    raise XLRDError("xlrd no está disponible (shim de rvp.idw)")
