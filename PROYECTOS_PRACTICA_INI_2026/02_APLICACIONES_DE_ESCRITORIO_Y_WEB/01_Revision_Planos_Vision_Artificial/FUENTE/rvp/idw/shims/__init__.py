# -*- coding: utf-8 -*-
"""Módulos sustitutos (shims) de FreeCAD, Qt (PySide) y xlrd/xlutils para InventorLoader.

rvp/idw/__init__.py los registra en sys.modules con su nombre original ('FreeCAD', 'Part',
'PySide.QtCore', ...) solo si ese nombre no está ya cargado. Este paquete no se añade a sys.path.
"""
