#
# Volcado de segmentos RSe de un .iam/.ipt con InventorLoader (FreeCAD headless)
import sys, os, traceback, types
print("start", flush=True)
sys.modules['FreeCADGui'] = types.ModuleType('FreeCADGui')
import Import as _Imp
sys.modules['ImportGui'] = _Imp
import PySide.QtGui as _qg
class _QMB(object):
    Yes = 1; No = 0
    @staticmethod
    def critical(*a, **k): print('QMessageBox.critical', a[1:], flush=True)
    @staticmethod
    def question(*a, **k): return 1
_qg.QMessageBox = _QMB
sys.path.insert(0, r'D:\project_pasamanos\tools\InventorLoader')
import FreeCAD, olefile
import importerUtils, Import_IPT
Import_IPT.QMessageBox = _QMB
fn = os.environ['INV_FILE']
if hasattr(importerUtils, 'setInventorFile'):
    importerUtils.setInventorFile(fn)
importerUtils.setDumpFolder(fn)
print("dump", importerUtils.getDumpFolder(), flush=True)
ole = olefile.OleFileIO(fn)
try:
    r = Import_IPT.read(ole)
    print('READ', r, flush=True)
except BaseException:
    traceback.print_exc()
sys.stdout.flush()
