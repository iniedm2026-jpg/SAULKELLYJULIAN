# -*- mode: python ; coding: utf-8 -*-
# Especificación de PyInstaller: ejecutable de ventana en una carpeta (dist/RevisionPlanos).
from PyInstaller.utils.hooks import collect_submodules

ocultos = ["rvp.ui.ventana", "rvp.ui.analizar", "rvp.ui.hallazgos", "rvp.idw", "rvp.reglas_dm", "rvp.juego", "rvp.aprendizaje", "rvp.relectura", "rvp.partes", "rvp.fechas", "rvp.cotas", "rvp.verificacion"]
# lectura por partes (v2.4): módulos que zonas.py reexporta y los que se importan dentro de funciones
ocultos += ["rvp.base_texto", "rvp.tablas", "rvp.notas", "rvp.vistas", "rvp.acotado", "rvp.globos", "rvp.estructura",
            "rvp.marco", "rvp.unidades", "rvp.orientacion", "rvp.ocr", "rvp.simbolos", "rvp.detector", "rvp.fuentes"]
# v2.5: marcas de los hallazgos (visor y reporte) y lectura OCR de contraste
ocultos += ["rvp.marcas", "rvp.contraste", "rvp.ortografia"]
ocultos += collect_submodules("rvp.idw.shims")
ocultos += collect_submodules("fontTools.ttLib.tables")  # la copia Unicode de AIGDT se genera en cada equipo
ocultos += ["fontTools.ttLib", "olefile", "openpyxl.worksheet.datavalidation"]

a = Analysis(
    ["RevisionPlanos.py"],
    pathex=[],
    binaries=[],
    datas=[("rvp/recursos", "rvp/recursos"),
           ("rvp/idw/inventorloader", "rvp/idw/inventorloader")],  # InventorLoader (GPL-2.0) como fuente .py con su LICENSE
    hiddenimports=ocultos,
    hookspath=[],
    runtime_hooks=[],
    excludes=["PyQt6", "PyQt5", "PySide2", "tkinter", "matplotlib", "scipy", "pandas", "IPython", "jupyter",
              "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.Qt3DCore", "PySide6.QtQuick",
              "PySide6.QtQml", "PySide6.QtMultimedia", "PySide6.QtCharts", "PySide6.QtDataVisualization"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="RevisionPlanos",
    debug=False,
    strip=False,
    upx=False,
    console=False,
    icon="rvp/recursos/rvp.ico",
    version="instalador/version_info.txt",
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="RevisionPlanos")
