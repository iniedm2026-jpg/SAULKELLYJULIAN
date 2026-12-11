# -*- mode: python ; coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Receta de PyInstaller para SafePilot Log Visualizer.

Produce una carpeta portable: dist/SafePilot_Completo_5/

Todo viaja dentro: la interfaz (PySide6), el motor de proceso, Pillow, el
logo, el icono y el binario de FFmpeg. En el equipo de destino no hace falta
instalar Python, pip, librerias ni FFmpeg.

Se usa PyInstaller y no Nuitka porque aqui el peso esta en las DLL de Qt y en
FFmpeg -que ambos tendrian que empaquetar igual-, mientras que PyInstaller
resuelve solo los datos de PySide6 y de imageio-ffmpeg con sus hooks, y su
modo onedir evita extraer las DLL de Qt y FFmpeg en cada arranque.
"""

import os
import sys

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

RAIZ = os.path.abspath(os.getcwd())
NOMBRE = "SafePilot_Log_Visualizer"
if os.environ.get('SAFEPILOT_BUILD_CONSOLE') == '1':
    NOMBRE += '_Debug'

# --- FFmpeg -----------------------------------------------------------------
# imageio-ffmpeg trae un binario estatico. Se copia dentro del ejecutable en
# la misma ruta relativa en que lo busca la libreria, para que funcione tal
# cual desde el .exe.
binarios = []
try:
    import imageio_ffmpeg
    _exe_ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    if _exe_ffmpeg and os.path.isfile(_exe_ffmpeg):
        binarios.append((_exe_ffmpeg, os.path.join("imageio_ffmpeg", "binaries")))
except Exception as err:          # pragma: no cover
    print("AVISO: no se pudo localizar FFmpeg (%s). El .exe saldra sin video."
          % err)

# --- Recursos propios --------------------------------------------------------
datos = [
    (os.path.join(RAIZ, "assets", "canal_logo.png"), "assets"),
    (os.path.join(RAIZ, "assets", "safepilot.ico"), "assets"),
]
for _fuente in ('parser.py', 'mqtt.py', 'nmea.py', 'buques.py', 'cache.py'):
    datos.append((os.path.join(RAIZ, 'processing', _fuente), 'processing'))
datos.append((os.path.join(RAIZ,'assets','maps'),'assets/maps'))  # incluye canal_panama.mbtiles y esclusas.json
datos.append((os.path.join(RAIZ,'assets','licencias'),'assets/licencias'))
_mapas = os.path.join(RAIZ, 'mapas')
if os.path.isdir(_mapas):
    datos.append((_mapas, 'mapas'))
_ref = os.path.join(RAIZ, "assets", "referencia_diseno.png")
if os.path.isfile(_ref):
    datos.append((_ref, "assets"))

ocultos = collect_submodules("processing") + collect_submodules("mapview")

a = Analysis(
    ["main.py"],
    pathex=[RAIZ],
    binaries=binarios,
    datas=datos,
    hiddenimports=ocultos + ["psutil", "imageio_ffmpeg", "PIL.Image", "PIL.ImageQt",
                             # se importan dentro de una funcion, al
                             # pulsar los botones de comprobacion
                             "mapview.pruebas_orientacion",
                             "mapview.pruebas_suavizado",
                             "processing.mqtt",
                             "processing.telemetria",
                             "processing.carga",
                             "mapview.puente"],
    hookspath=[],
    runtime_hooks=[],
    excludes=[
        # nada de esto se usa y abulta mucho
        "tkinter", "matplotlib", "pandas", "numpy.f2py", "scipy",
        "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets",
        "PySide6.QtQuick", "PySide6.QtQml", "PySide6.Qt3DCore",
        "PySide6.QtMultimedia", "PySide6.QtCharts", "PySide6.QtDataVisualization",
        "PySide6.QtBluetooth", "PySide6.QtNfc", "PySide6.QtPositioning",
        "PySide6.QtSerialPort", "PySide6.QtTest", "PySide6.QtSql",
        "PySide6.QtDesigner", "PySide6.QtHelp", "PySide6.QtOpenGL",
        "PySide6.QtOpenGLWidgets", "PySide6.QtPdf", "PySide6.QtPdfWidgets",
        "PySide6.QtSpatialAudio", "PySide6.QtTextToSpeech",
        "cv2", "IPython", "jupyter", "notebook", "pytest",
    ],
    noarchive=False,
    optimize=0,
)

# Qt para Windows usa las funciones ICU que proporciona Windows. El PATH
# del entorno de construccion puede contener la ICU de Poppler, cuyos
# simbolos llevan sufijo _78 y son incompatibles con Qt. No empaquetarla.
if os.name == 'nt':
    a.binaries = [b for b in a.binaries
                  if os.path.basename(b[0]).lower() not in ('icuuc.dll', 'icuin.dll', 'icudt78.dll')]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=NOMBRE,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=os.environ.get('SAFEPILOT_BUILD_CONSOLE') == '1',
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(RAIZ, "assets", "safepilot.ico"),
)

coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False,
               name=NOMBRE)

