# -*- coding: utf-8 -*-
"""Shim de xlutils.copy (ver xlutils/__init__.py)."""


def copy(*args, **kwargs):
    raise NotImplementedError("xlutils no está disponible (shim de rvp.idw)")
