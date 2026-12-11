# Ocurrencias de un ensamblaje (.iam): nombre del navegador, número de ocurrencia y matriz (segmento AmRx, cm).
# -*- coding: utf-8 -*-
# Se ejecuta con freecadcmd (FreeCAD 1.1.3) y el complemento InventorLoader (ver LEEME.txt).
# Variables de entorno: INVENTORLOADER (carpeta del complemento), INV_FILE (archivo de Inventor), SALIDA.
import sys, os, types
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
sys.path.insert(0, os.environ['INVENTORLOADER'])
import FreeCAD, olefile
import importerUtils, Import_IPT
Import_IPT.QMessageBox = _QMB
import importerReader
import importerUtils as _U
# sin diálogos: conversión ACIS -> STEP y sin miniatura (Qt sin ventana)
_U.setStrategy(int(os.environ.get('ESTRATEGIA', '2')))
for _m in list(sys.modules.values()):
    if getattr(_m, '__file__', '') and 'InventorLoader' in (_m.__file__ or '') and hasattr(_m, 'chooseImportStrategy'): _m.chooseImportStrategy = lambda *a, **k: _U.getStrategy()
for _m in (importerUtils, importerReader, Import_IPT):
    if hasattr(_m, 'writeThumbnail'): _m.writeThumbnail = lambda *a, **k: None
fn = os.environ['INV_FILE']
if hasattr(importerUtils, 'setInventorFile'): importerUtils.setInventorFile(fn)
importerUtils.setDumpFolder(fn)
ole = olefile.OleFileIO(fn)
import json
Import_IPT.read(ole)
from importerClasses import getModel
mod = getModel()
segs = list(mod.RSeMetaData.values())
B = [x for x in segs if x.isBrowser()]
def nodes(seg):
    d = {}
    for dct in (seg.elementNodes, seg.indexNodes):
        for k, n in dct.items():
            d[n.index] = n
    return d
# matriz de cada ocurrencia (nodos 232792BC del segmento AmRx, en cm) por su número de ocurrencia; el navegador
# (nodos 767A2031) da el nombre y ese mismo número, incluidas las ocurrencias de los patrones
RX = [x for x in segs if 'Rx' in str(x.name) and not x.isBrowser() and not x.isGraphics()]
rx = {}
for seg in RX:
    for i, n in nodes(seg).items():
        if n.typeName == '232792BC':
            t = n.get('transformation')
            if t is not None: rx[n.get('u32_1')] = [list(map(float, row)) for row in t.m]
bn = nodes(B[0]) if B else {}
occ = []
for i, n in sorted(bn.items()):
    if n.typeName != '767A2031': continue
    nm = n.name if hasattr(n, 'name') else None
    num = n.get('u32_2'); txt = n.get('txt_1')
    occ.append({'name': str(nm), 'num': num, 'tipo': str(txt), 'm': rx.get(num)})
json.dump({'archivo': fn, 'ocurrencias': occ, 'rx': len(rx), 'segmentos': [str(x.name) for x in segs]}, open(os.environ['SALIDA'], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('OK', len(occ), len(rx), flush=True)
