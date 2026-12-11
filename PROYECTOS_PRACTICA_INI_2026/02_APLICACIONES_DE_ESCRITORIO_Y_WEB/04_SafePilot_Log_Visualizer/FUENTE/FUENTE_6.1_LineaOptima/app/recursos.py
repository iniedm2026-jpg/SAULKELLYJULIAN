# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Acceso a los recursos (logo, iconos, ffmpeg) tanto en desarrollo como dentro
del ejecutable.

PyInstaller descomprime los recursos en una carpeta temporal y deja su ruta en
``sys._MEIPASS``. Todo el codigo debe pedir los archivos por aqui: asi la
aplicacion funciona igual desde el codigo fuente que desde el .exe, sin
depender de rutas del equipo donde se compilo.
"""

import os
import sys


def base() -> str:
    """Carpeta raiz de los recursos empaquetados."""
    interna = getattr(sys, "_MEIPASS", None)
    if interna:
        return interna
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ruta(*partes) -> str:
    """Ruta a un recurso, p. ej. ruta('assets', 'canal_logo.png')."""
    return os.path.join(base(), *partes)


def logo() -> str:
    return ruta("assets", "canal_logo.png")


def icono() -> str:
    return ruta("assets", "safepilot.ico")


def existe(*partes) -> bool:
    return os.path.isfile(ruta(*partes))


def carpeta_datos() -> str:
    """
    Carpeta de trabajo del usuario: registro de errores y cache de teselas.
    Nunca se escribe junto al .exe, que puede estar en un sitio sin permisos.
    """
    raiz = (os.environ.get("LOCALAPPDATA") or os.environ.get("TEMP")
            or os.path.expanduser("~"))
    destino = os.path.join(raiz, "SafePilotLogVisualizer")
    try:
        os.makedirs(destino, exist_ok=True)
    except OSError:
        pass
    return destino


def carpeta_salida_por_defecto() -> str:
    documentos = os.path.join(os.path.expanduser("~"), "Documents")
    if not os.path.isdir(documentos):
        documentos = os.path.expanduser("~")
    return os.path.join(documentos, "SafePilot_CSV")


def ffmpeg() -> str:
    """
    Ruta al ejecutable de FFmpeg.

    Se busca en este orden:
      1. el binario empaquetado por imageio-ffmpeg (viaja dentro del .exe),
      2. una copia en assets/ffmpeg.exe,
      3. el ffmpeg que hubiera instalado en el sistema.

    Devuelve "" si no hay ninguno; en ese caso la generacion de video avisa
    al usuario en vez de fallar sin explicacion.
    """
    try:
        import imageio_ffmpeg
        candidato = imageio_ffmpeg.get_ffmpeg_exe()
        if candidato and os.path.isfile(candidato):
            return candidato
    except Exception:
        pass

    propio = ruta("assets", "ffmpeg.exe")
    if os.path.isfile(propio):
        return propio

    from shutil import which
    return which("ffmpeg") or ""
