# -*- coding: utf-8 -*-
"""Sustituto de importerFreeCAD.py de InventorLoader.

El original (≈180 KB) construye el modelo 3D en un documento de FreeCAD (Part, Draft, Sketcher,
InventorViewProviders...). Import_IPT.py solo lo importa; para leer los segmentos de un .idw
no se usa, así que no se copia y se sustituye por este módulo.
"""
from ._faltante import clase as _clase, funcion as _funcion

FreeCADImporter = _clase(__name__, 'FreeCADImporter')
createGroup = _funcion(__name__, 'createGroup')
