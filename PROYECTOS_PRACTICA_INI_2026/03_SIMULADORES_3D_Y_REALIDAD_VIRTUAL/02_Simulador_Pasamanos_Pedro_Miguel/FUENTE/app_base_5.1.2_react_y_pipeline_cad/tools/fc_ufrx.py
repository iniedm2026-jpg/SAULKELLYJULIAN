import sys, os
sys.path.insert(0, r'D:\project_pasamanos\tools\InventorLoader')
import FreeCAD
import olefile
import importerUFRxDoc as U
fn = sys.argv[-1]
f = olefile.OleFileIO(fn)
data = f.openstream('UFRxDoc').read()
doc = U.read(data)
print(type(doc), [a for a in dir(doc) if not a.startswith('__')])
for k in dir(doc):
    if k.startswith('__'): continue
    v = getattr(doc, k)
    s = repr(v)
    print('==', k, type(v).__name__, s[:1500])
