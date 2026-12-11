import sys
print("start", flush=True)
import types
sys.modules['FreeCADGui'] = types.ModuleType('FreeCADGui')
import Import as _Imp
sys.modules['ImportGui'] = _Imp
print("import ok", flush=True)
from PySide.QtGui import QMessageBox
print("qmb ok", QMessageBox, flush=True)
sys.path.insert(0, r'D:\project_pasamanos\tools\InventorLoader')
import importerUtils
print("utils ok", flush=True)
import Import_IPT
print("ipt ok", flush=True)
