# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Registro interno de la aplicacion (SafePilot.log) y captura de errores.

Todo lo que la aplicacion no puede resolver sola queda escrito con fecha,
hora, nivel, modulo, mensaje y traza. Asi un problema en el equipo de otra
persona se puede diagnosticar sin reproducirlo.

El archivo vive en %LOCALAPPDATA%\\SafePilotLogVisualizer\\SafePilot.log, no
junto al ejecutable: el .exe puede estar en una carpeta sin permisos de
escritura.
"""

import logging
import logging.handlers
import os
import sys
import traceback

from . import recursos

_ARCHIVO = None


def iniciar(nivel=logging.INFO):
    """Prepara el registro. Se llama una sola vez, al arrancar."""
    global _ARCHIVO
    if _ARCHIVO is not None:
        return _ARCHIVO

    _ARCHIVO = os.path.join(recursos.carpeta_datos(), "SafePilot.log")
    formato = logging.Formatter(
        "%(asctime)s  %(levelname)-8s  %(name)-28s  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S")

    raiz = logging.getLogger()
    raiz.setLevel(nivel)
    for viejo in list(raiz.handlers):
        raiz.removeHandler(viejo)

    try:
        # rotacion: 5 archivos de 2 MB, para que no crezca sin control
        manejador = logging.handlers.RotatingFileHandler(
            _ARCHIVO, maxBytes=2 * 1024 * 1024, backupCount=5,
            encoding="utf-8")
        manejador.setFormatter(formato)
        raiz.addHandler(manejador)
    except OSError:
        pass

    if sys.stderr is not None:
        consola = logging.StreamHandler(sys.stderr)
        consola.setFormatter(formato)
        raiz.addHandler(consola)

    logging.getLogger("SafePilot").info(
        "Inicio de la aplicacion. Registro en %s", _ARCHIVO)
    return _ARCHIVO


def archivo():
    return _ARCHIVO or os.path.join(recursos.carpeta_datos(), "SafePilot.log")


def obtener(nombre):
    return logging.getLogger(nombre)


def instalar_captura_global(al_fallar=None):
    """
    Evita que una excepcion no prevista cierre la ventana sin decir nada.
    'al_fallar' recibe (titulo, detalle) para mostrarselo al usuario.
    """
    anterior = sys.excepthook

    def gancho(tipo, valor, traza):
        if issubclass(tipo, KeyboardInterrupt):
            anterior(tipo, valor, traza)
            return
        detalle = "".join(traceback.format_exception(tipo, valor, traza))
        logging.getLogger("SafePilot").critical("Error no controlado:\n%s",
                                                detalle)
        if al_fallar is not None:
            try:
                al_fallar("Error inesperado", detalle)
            except Exception:
                pass

    sys.excepthook = gancho
