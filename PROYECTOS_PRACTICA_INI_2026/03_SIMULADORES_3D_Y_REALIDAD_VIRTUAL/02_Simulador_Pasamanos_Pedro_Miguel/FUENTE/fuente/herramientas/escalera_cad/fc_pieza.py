# Malla de una pieza (.ipt): B-rep ACIS -> STEP (corregido) -> teselado cara a cara con OpenCASCADE (mm).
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
import json, struct, re
Import_IPT.read(ole)
from importerClasses import getModel
from Acis import setReader, getReader
from importerSAT import resolveNodes
from Acis2Step import export
import Part
out = os.environ['SALIDA']
brep = getModel().getBRep()
P = []; I = []; info = []
for k, asm in enumerate(brep.AcisList):
    setReader(asm.SAT); acis = getReader(); bodies = resolveNodes(acis)
    if not bodies: info.append({'k': k, 'cuerpos': 0}); continue
    step = export('cuerpo_%d' % k, acis.header, bodies)
    # InventorLoader escribe dos parámetros de más en la parte B_SPLINE_*_WITH_KNOTS de las entidades complejas (B-spline
    # racionales) y el lector STEP de OpenCASCADE se cae; se corrigen antes de leer
    t = open(step, encoding='utf-8').read()
    t = re.sub(r"\) B_SPLINE_CURVE_WITH_KNOTS\('',\.[TF]\.,", ") B_SPLINE_CURVE_WITH_KNOTS(", t)
    t = re.sub(r"\) B_SPLINE_SURFACE_WITH_KNOTS\('',\.[TF]\.,", ") B_SPLINE_SURFACE_WITH_KNOTS(", t)
    cols = re.findall(r"COLOUR_RGB\('[^']*',([-\d.eE]+),([-\d.eE]+),([-\d.eE]+)\)", t)
    open(step, 'w', encoding='utf-8').write(t)
    sh = Part.Shape(); sh.read(step)
    bb = sh.BoundBox
    tol = float(os.environ.get('TOL', '0.4'))
    sh.tessellate(tol)
    nt = 0
    for f in sh.Faces:
        try: pts, fcs = f.tessellate(tol)
        except Exception: continue
        if not fcs: continue
        b0 = len(P) // 3
        for q in pts: P.extend((q.x, q.y, q.z))
        for t in fcs:
            I.extend((t[0] + b0, t[1] + b0, t[2] + b0))
        nt += len(fcs)
    info.append({'k': k, 'cuerpos': len(bodies), 'caras': len(sh.Faces), 'caja': [bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax], 'tri': nt, 'colores': sorted(set(cols))[:6], 'escala': getattr(acis.header, 'scale', None)})
with open(out, 'wb') as fh:
    fh.write(struct.pack('<II', len(P) // 3, len(I) // 3))
    fh.write(struct.pack('<%df' % len(P), *P))
    fh.write(struct.pack('<%dI' % len(I), *I))
json.dump({'archivo': fn, 'acis': info, 'v': len(P) // 3, 't': len(I) // 3}, open(out + '.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('OK', len(P) // 3, len(I) // 3, flush=True)
