# Lee un .idw con InventorLoader (freecadcmd) y vuelca los nodos de los segmentos a JSON
import sys, os, json, traceback, types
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
import importerUtils, Import_IPT, importerClasses, importerReader
importerReader.writeThumbnail = lambda v: v
importerUtils.writeThumbnail = lambda v: v
Import_IPT.QMessageBox = _QMB
Import_IPT.chooseImportStrategy = lambda *a, **k: importerUtils.setStrategy(2)

def ser(v, depth=0):
    if depth > 6: return str(v)
    if v is None or isinstance(v, (bool, int, float, str)): return v
    if isinstance(v, FreeCAD.Vector): return [v.x, v.y, v.z]
    cn = v.__class__.__name__
    if cn in ('NodeRef',) or (hasattr(v, 'index') and hasattr(v, 'attrName')):
        return {'ref': v.index}
    if cn.startswith('Transformation'):
        return {'mat': [list(r) for r in v.m]}
    if hasattr(v, 'getRefText') and hasattr(v, 'index'):
        return {'ref': v.index}
    if isinstance(v, dict): return {str(k): ser(x, depth+1) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [ser(x, depth+1) for x in v]
    if cn == 'Color': return str(v)
    if hasattr(v, 'red') and hasattr(v, 'green'): return [v.red, v.green, v.blue]
    return str(v)

fn = os.environ['INV_FILE']; out = os.environ['OUT_JSON']
importerUtils.setInventorFile(fn)
importerUtils.setDumpFolder(fn)
ole = olefile.OleFileIO(fn)
try:
    Import_IPT.read(ole)
except BaseException:
    traceback.print_exc()
m = importerClasses.getModel()
res = {}
for name, seg in m.RSeMetaData.items():
    nodes = {}
    for idx, n in getattr(seg, 'elementNodes', {}).items():
        props = {}
        for k, (val, cls) in n.properties.items():
            try: props[k] = ser(val)
            except Exception as e: props[k] = 'ERR %s' % e
        rest = n.data if isinstance(n.data, (bytes, bytearray)) else b''
        nodes[idx] = {'t': n.typeName, 'p': props, 'size': getattr(n, 'size', 0), 'rest': rest.hex()}
    res[str(name)] = nodes
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('OK', out, {k: len(v) for k, v in res.items()}, flush=True)
