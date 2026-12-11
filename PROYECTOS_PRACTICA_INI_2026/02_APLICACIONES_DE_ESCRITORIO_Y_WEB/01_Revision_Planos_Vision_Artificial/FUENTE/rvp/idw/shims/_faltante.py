# -*- coding: utf-8 -*-
"""Marcadores para APIs de FreeCAD/Qt que no existen sin FreeCAD.

Los lectores de segmentos no las usan; solo se nombran al importar (isinstance, clases base,
valores por defecto). Si algún código intenta usarlas de verdad, se lanza NotImplementedError.
"""


class Faltante(object):
    """Clase base de los marcadores: no se puede instanciar."""

    def __init__(self, *args, **kwargs):
        raise NotImplementedError("%s.%s no está disponible sin FreeCAD"
                                  % (type(self).__module__, type(self).__name__))


def clase(modulo, nombre, base=Faltante):
    return type(nombre, (base,), {'__module__': modulo, '__doc__': 'Marcador de %s.%s' % (modulo, nombre)})


def funcion(modulo, nombre):
    def _f(*args, **kwargs):
        raise NotImplementedError("%s.%s() no está disponible sin FreeCAD" % (modulo, nombre))
    _f.__name__ = nombre
    _f.__qualname__ = nombre
    _f.__module__ = modulo
    return _f


def getattr_modulo(nombre_modulo, espacio):
    """__getattr__ de módulo (PEP 562): crea y memoriza un marcador para cualquier nombre público."""
    def __getattr__(nombre):
        if nombre.startswith('_'):
            raise AttributeError("module %r has no attribute %r" % (nombre_modulo, nombre))
        obj = funcion(nombre_modulo, nombre) if nombre[:1].islower() else clase(nombre_modulo, nombre)
        espacio[nombre] = obj
        return obj
    return __getattr__
