# -*- coding: utf-8 -*-
"""Lectura de planos Autodesk Inventor (.idw) sin FreeCAD.

Usa una copia de InventorLoader (jmplonka, GPL-2.0; ver inventorloader/ORIGEN.txt) con módulos
sustitutos de FreeCAD/Qt (carpeta shims/). La función pública es::

    leer_segmentos(ruta_idw) -> {segmento: {indice: {'t': tipo, 'p': props, 'size': n, 'rest': hex}}}

y devuelve exactamente lo mismo que conversor_idw/fc_idw_dump.py escribía en JSON (las claves de
los nodos ya son cadenas, como tras json.load). Es segura entre hilos (las lecturas se serializan
con un cerrojo) y se puede llamar muchas veces en el mismo proceso: el estado global de
InventorLoader se restaura antes y después de cada archivo.
"""
from __future__ import annotations

# --- Biblioteca estándar que usa InventorLoader. Se importa aquí de forma explícita para que
# --- PyInstaller la empaquete (los módulos de inventorloader/ se incluyen como datos y no se analizan).
import __future__  # noqa: F401  (from __future__ import unicode_literals en Acis/importerSegment)
import codecs
import copy
import datetime  # noqa: F401
import importlib
import io  # noqa: F401
import json  # noqa: F401
import logging
import math  # noqa: F401
import os
import re  # noqa: F401
import shutil
import struct  # noqa: F401
import sys
import tempfile
import threading
import traceback
import types
import uuid  # noqa: F401
import zlib  # noqa: F401
import encodings.cp1252  # noqa: F401  (Acis: texto de SAT)
import encodings.utf_8  # noqa: F401
import encodings.utf_16_le  # noqa: F401
try:
    import encodings.mbcs  # noqa: F401  ('ansi' en importerUtils.getText8, solo Windows)
except ImportError:
    pass

import olefile

from .shims import FreeCAD as _sh_FreeCAD
from .shims import FreeCADGui as _sh_FreeCADGui
from .shims import Part as _sh_Part
from .shims import Draft as _sh_Draft
from .shims import Sketcher as _sh_Sketcher
from .shims import Mesh as _sh_Mesh
from .shims import ImportGui as _sh_ImportGui
from .shims import importerFreeCAD as _sh_importerFreeCAD
from .shims import PySide as _sh_PySide
from .shims.PySide import QtCore as _sh_QtCore
from .shims.PySide import QtGui as _sh_QtGui
from .shims import xlrd as _sh_xlrd
from .shims.xlrd import book as _sh_xlrd_book
from .shims import xlutils as _sh_xlutils
from .shims.xlutils import copy as _sh_xlutils_copy

__all__ = ['leer_segmentos', 'ErrorLecturaIdw']

_log = logging.getLogger(__name__)
_CERROJO = threading.Lock()
_estado = None          # instantánea del estado global de InventorLoader tras la inicialización
_mods = None            # módulos de InventorLoader ya importados y parcheados

# Módulos de InventorLoader que se importan (en este orden) y cuyo estado se restaura.
_MODULOS_IL = (
    'importerConstants', 'importerUtils', 'importerClasses', 'importerTransformation',
    'importerSegNode', 'Acis', 'Acis2Step', 'importerSAT', 'importerSegment', 'importer_NameTable',
    'importer_Style', 'importerEeData', 'importerEeScene', 'importerApp', 'importerBRep',
    'importerBrowser', 'importerDC', 'importerDirectory', 'importerDesignView',
    'importerFBAttribute', 'importerGraphics', 'importerNotebook', 'importerResults',
    'importerSheetDC', 'importerSheetDL', 'importerSheetSM', 'importerOle10Nateive',
    'importerUFRxDoc', 'importerReader', 'Import_IPT',
)


class ErrorLecturaIdw(Exception):
    """No se pudo leer ningún segmento del archivo .idw."""


# ----------------------------------------------------------------------------- inicialización
def _carpeta_inventorloader():
    candidatas = [os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inventorloader')]
    meipass = getattr(sys, '_MEIPASS', None)
    if meipass:   # PyInstaller: la carpeta va como datos en <_MEIPASS>/rvp/idw/inventorloader
        candidatas.append(os.path.join(meipass, 'rvp', 'idw', 'inventorloader'))
    for c in candidatas:
        if os.path.isfile(os.path.join(c, 'importerReader.py')):
            return c
    raise ImportError("No se encuentra la copia de InventorLoader (rvp/idw/inventorloader).")


def _registrar(nombre, modulo, temporales=None):
    """Pone un shim en sys.modules solo si el nombre no está ya cargado."""
    if nombre not in sys.modules:
        sys.modules[nombre] = modulo
        if temporales is not None:
            temporales.append((nombre, modulo))


def _instalar_shims():
    """Registra los shims. Devuelve los que solo deben estar mientras se importa InventorLoader.

    - FreeCAD, FreeCADGui, Part, Draft, Sketcher, Mesh, ImportGui, importerFreeCAD y PySide (el
      envoltorio de Qt de FreeCAD, no PySide6) son nombres que solo existen dentro de FreeCAD:
      se quedan en sys.modules.
    - xlrd y xlutils son paquetes reales de PyPI: sus shims solo se registran durante la
      importación de InventorLoader (que guarda sus propias referencias) y luego se retiran, para
      que la aplicación pueda importar los reales si los tiene. Si ya estaban cargados, se usan esos.
    """
    for nombre, mod in (('FreeCAD', _sh_FreeCAD), ('FreeCADGui', _sh_FreeCADGui), ('Part', _sh_Part),
                        ('Draft', _sh_Draft), ('Sketcher', _sh_Sketcher), ('Mesh', _sh_Mesh),
                        ('ImportGui', _sh_ImportGui), ('importerFreeCAD', _sh_importerFreeCAD)):
        _registrar(nombre, mod)
    if 'PySide' not in sys.modules:
        _registrar('PySide.QtCore', _sh_QtCore)
        _registrar('PySide.QtGui', _sh_QtGui)
        _registrar('PySide', _sh_PySide)
    temporales = []
    for nombre, mod, subs in (('xlrd', _sh_xlrd, (('xlrd.book', _sh_xlrd_book),)),
                              ('xlutils', _sh_xlutils, (('xlutils.copy', _sh_xlutils_copy),))):
        if nombre not in sys.modules:
            for sub, smod in subs:
                _registrar(sub, smod, temporales)
            _registrar(nombre, mod, temporales)
    return temporales


class _EscritorNulo(object):
    """Sustituye a los volcados <segmento>.log de InventorLoader.

    Al construir el árbol de nodos, InventorLoader escribe en ese archivo el texto de cada nodo y
    esa conversión a texto tiene efectos secundarios (p. ej. AbstractData.getName fija 'name').
    Para obtener exactamente los mismos datos que la referencia se evalúa y codifica igual
    (UTF-8 estricto, como codecs.open(..., 'utf8')), pero no se escribe nada en disco.
    """

    def write(self, texto):
        codecs.utf_8_encode(texto, 'strict')

    def close(self):
        pass


def _abrir_volcado(*args, **kwargs):
    return _EscritorNulo()


class _TracebackLigero(object):
    """Sustituye al módulo traceback dentro de InventorLoader.

    InventorLoader hace logError(traceback.format_exc()) por cada nodo que no sabe leer (miles por
    archivo). Ese texto solo va a la consola de FreeCAD, que aquí se descarta, y formatearlo se
    llevaba ~30 % del tiempo de lectura. Si se activa la consola del shim
    (FreeCAD.destino_consola), se formatea como siempre. No afecta a los datos leídos.
    """

    def __getattr__(self, nombre):
        return getattr(traceback, nombre)

    @staticmethod
    def format_exc(*args, **kwargs):
        if getattr(sys.modules.get('FreeCAD'), 'destino_consola', True) is None:
            return '(traza omitida)'
        return traceback.format_exc(*args, **kwargs)


def _importar_inventorloader():
    carpeta = _carpeta_inventorloader()
    if carpeta not in sys.path:
        sys.path.append(carpeta)
    temporales = _instalar_shims()
    mods = {}
    try:
        for nombre in _MODULOS_IL:
            mods[nombre] = importlib.import_module(nombre)
    finally:
        for nombre, mod in temporales:
            if sys.modules.get(nombre) is mod:
                del sys.modules[nombre]
    # Comprobar que no se ha colado otro módulo con el mismo nombre desde otra ruta.
    raiz = os.path.normcase(os.path.abspath(carpeta))
    for nombre, mod in mods.items():
        archivo = getattr(mod, '__file__', None) or ''
        if os.path.normcase(os.path.dirname(os.path.abspath(archivo))) != raiz:
            raise ImportError("El módulo %r no viene de %s (viene de %r)." % (nombre, carpeta, archivo))

    utils, reader, ipt = mods['importerUtils'], mods['importerReader'], mods['Import_IPT']
    # Mismos parches que conversor_idw/fc_idw_dump.py:
    reader.writeThumbnail = lambda v: v
    utils.writeThumbnail = lambda v: v
    ipt.chooseImportStrategy = lambda *a, **k: utils.setStrategy(2)
    # Volcados que no hacen falta y que escribirían archivos con nombres tomados del .idw:
    ipt.ReadWorkbook = reader.ReadWorkbook = lambda data, name, stream: len(data)
    ipt.ReadOle10Native = reader.ReadOle10Native = lambda stream, fnames: None
    # Los <segmento>.log se evalúan igual pero no se escriben (ver _EscritorNulo).
    reader.codecs = types.SimpleNamespace(open=_abrir_volcado)
    # Trazas de error solo para la consola descartada (ver _TracebackLigero).
    ligero = _TracebackLigero()
    for mod in mods.values():
        if getattr(mod, 'traceback', None) is traceback:
            mod.traceback = ligero
    return mods


# --------------------------------------------------------------- instantánea del estado global
_NADA = object()
_TIPOS_CONTENEDOR = (dict, list, set)


def _tipos_geometria():
    fc = sys.modules.get('FreeCAD')
    return tuple(getattr(fc, n) for n in ('Vector', 'Matrix', 'Rotation', 'Placement')
                 if isinstance(getattr(fc, n, None), type))


def _tomar_instantanea(mods):
    """Guarda globales de módulo, contenedores (copia profunda), vectores y atributos de clase."""
    geom = _tipos_geometria()
    estado = []
    for mod in mods.values():
        globales = dict(vars(mod))
        profundos, geometria, clases = {}, {}, {}
        for k, v in globales.items():
            if k.startswith('__'):        # __builtins__ (dict compartido), __spec__, ...
                continue
            if type(v) in _TIPOS_CONTENEDOR:
                try:
                    profundos[k] = copy.deepcopy(v)
                except Exception:
                    pass
            elif geom and isinstance(v, geom):
                geometria[k] = copy.copy(v)
            elif isinstance(v, type) and v.__module__ == mod.__name__:
                clases[v] = dict(vars(v))
        estado.append((mod, globales, profundos, geometria, clases))
    return estado


def _copiar_slots(destino, origen):
    for cls in type(origen).__mro__:
        for s in getattr(cls, '__slots__', ()):
            if hasattr(origen, s):
                object.__setattr__(destino, s, copy.copy(getattr(origen, s)))


def _restaurar(estado):
    """Deja InventorLoader como recién importado (y parcheado)."""
    for mod, globales, profundos, geometria, clases in estado:
        d = vars(mod)
        for k in [k for k in d if k not in globales]:
            del d[k]
        for k, v in globales.items():
            if d.get(k, _NADA) is not v:
                d[k] = v
        for k, guardado in profundos.items():
            obj = globales[k]
            if type(obj) is dict:
                obj.clear()
                obj.update(copy.deepcopy(guardado))
            elif type(obj) is list:
                obj[:] = copy.deepcopy(guardado)
            else:
                obj.clear()
                obj.update(copy.deepcopy(guardado))
        for k, guardado in geometria.items():   # p. ej. CENTER/DIR_X... si algo los modificó in situ
            _copiar_slots(globales[k], guardado)
        for cls, attrs in clases.items():
            actual = vars(cls)
            for k in [k for k in actual if k not in attrs]:
                delattr(cls, k)      # p. ej. Read_XXXX = Read_Dummy añadido por HandleBlock
            for k, v in attrs.items():
                if actual.get(k, _NADA) is not v:
                    setattr(cls, k, v)


def _inicializar():
    global _estado, _mods
    if _estado is None:
        _mods = _importar_inventorloader()
        _estado = _tomar_instantanea(_mods)


# ---------------------------------------------------------------------------- serialización
try:
    from json.decoder import NaN as _NAN   # el mismo objeto NaN que devuelve json.load
except ImportError:
    _NAN = float('nan')


def _f(x):
    return _NAN if (type(x) is float and x != x) else x


def _serializador(Vector):
    """ser() de conversor_idw/fc_idw_dump.py.

    Única diferencia: los NaN se devuelven como el objeto NaN de json.decoder, igual que tras
    json.dump/json.load, para que el resultado sea == al JSON de referencia cargado con json.load.
    """
    def ser(v, depth=0):
        if depth > 6: return str(v)
        if v is None or isinstance(v, (bool, int, str)): return v
        if isinstance(v, float): return _NAN if v != v else v
        if isinstance(v, Vector): return [_f(v.x), _f(v.y), _f(v.z)]
        cn = v.__class__.__name__
        if cn in ('NodeRef',) or (hasattr(v, 'index') and hasattr(v, 'attrName')):
            return {'ref': v.index}
        if cn.startswith('Transformation'):
            return {'mat': [[_f(x) for x in r] for r in v.m]}
        if hasattr(v, 'getRefText') and hasattr(v, 'index'):
            return {'ref': v.index}
        if isinstance(v, dict): return {str(k): ser(x, depth+1) for k, x in v.items()}
        if isinstance(v, (list, tuple)): return [ser(x, depth+1) for x in v]
        if cn == 'Color': return str(v)
        if hasattr(v, 'red') and hasattr(v, 'green'): return [_f(v.red), _f(v.green), _f(v.blue)]
        return str(v)
    return ser


def _serializar(modelo, ser):
    res = {}
    for name, seg in modelo.RSeMetaData.items():
        nodes = {}
        for idx, n in getattr(seg, 'elementNodes', {}).items():
            props = {}
            for k, (val, cls) in n.properties.items():
                try: props[k] = ser(val)
                except Exception as e: props[k] = 'ERR %s' % e
            rest = n.data if isinstance(n.data, (bytes, bytearray)) else b''
            nodes[str(idx)] = {'t': n.typeName, 'p': props, 'size': getattr(n, 'size', 0), 'rest': rest.hex()}
        res[str(name)] = nodes
    return res


# ----------------------------------------------------------------------------------- lectura
def leer_segmentos(ruta_idw) -> dict:
    """Lee un .idw y devuelve sus segmentos con la estructura del JSON de fc_idw_dump.py.

    No escribe nada junto al .idw ni en el directorio actual (los volcados de InventorLoader van a
    una carpeta temporal que se borra) ni imprime en consola.
    Lanza OSError/IOError si el archivo no existe y ErrorLecturaIdw si no es un archivo OLE de
    Inventor o no se pudo leer ningún segmento.
    """
    ruta = os.path.abspath(os.fspath(ruta_idw))
    if not os.path.isfile(ruta):
        raise FileNotFoundError(ruta)
    with _CERROJO:
        _inicializar()
        mods = _mods
        _restaurar(_estado)
        utils, ipt, clases = mods['importerUtils'], mods['Import_IPT'], mods['importerClasses']
        carpeta_tmp = tempfile.mkdtemp(prefix='rvp_idw_')
        try:
            # Equivale a setInventorFile()/setDumpFolder() de fc_idw_dump.py, pero el volcado va a
            # la carpeta temporal en lugar de <plano>_idw junto al archivo.
            utils._inventor_file = ruta
            utils._dump_folder = carpeta_tmp
            try:
                ole = olefile.OleFileIO(ruta)
            except Exception as ex:
                raise ErrorLecturaIdw("No es un archivo OLE de Inventor: %s (%s)" % (ruta, ex)) from ex
            error = None
            try:
                ipt.read(ole)
            except Exception as ex:   # como fc_idw_dump.py: se conserva lo leído hasta el fallo
                error = ex
                _log.debug("InventorLoader falló leyendo %s:\n%s", ruta, traceback.format_exc())
            finally:
                try:
                    ole.close()
                except Exception:
                    pass
            modelo = clases.getModel()
            res = _serializar(modelo, _serializador(utils.VEC)) if modelo is not None else {}
            if error is not None:
                if not res:
                    raise ErrorLecturaIdw("No se pudo leer %s: %s" % (ruta, error)) from error
                _log.warning("Lectura parcial de %s (%s: %s)", os.path.basename(ruta),
                             type(error).__name__, error)
            return res
        finally:
            _restaurar(_estado)   # libera el modelo leído y deja el estado limpio
            shutil.rmtree(carpeta_tmp, ignore_errors=True)
