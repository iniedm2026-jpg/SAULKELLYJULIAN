# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Empaquetado final v3: conserva la entrega anterior (v2) renombrada, crea el ZIP nuevo y lo extrae
# en la misma carpeta que el usuario uso para abrir los proyectos en Bambu Studio.
import os, zipfile, hashlib, json, collections, shutil

BASE = os.path.abspath('..')                                   # D:\1906
ZIP = os.path.join(BASE, 'MAQUETA_1906_MULTICOLOR_FINAL.zip')
OLDZIP = os.path.join(BASE, 'MAQUETA_1906_MULTICOLOR_FINAL_v2_anterior.zip')
EXT = os.path.join(BASE, 'MAQUETA_1906_MULTICOLOR_FINAL')     # carpeta extraida por el usuario
OLDEXT = os.path.join(BASE, 'MAQUETA_1906_MULTICOLOR_FINAL_v2_anterior')
root = 'MAQUETA_1906_MULTICOLOR_FINAL'
src = 'deliver3'
order = ['LEEME', 'STL_ORIGINALES', '3MF_POR_PIEZA', 'ENSAMBLAJE', 'COMPARATIVAS', 'TABLAS', 'VALIDACION']
log = []
# 1) conservar la entrega anterior
if os.path.exists(ZIP) and not os.path.exists(OLDZIP):
    os.rename(ZIP, OLDZIP); log.append('ZIP v2 conservado como ' + OLDZIP)
if os.path.exists(EXT) and not os.path.exists(OLDEXT):
    os.rename(EXT, OLDEXT); log.append('carpeta v2 conservada como ' + OLDEXT)
# 2) ZIP nuevo
with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for d in order:
        for dp, dn, fn in os.walk(os.path.join(src, d)):
            dn.sort()
            for f in sorted(fn):
                p = os.path.join(dp, f)
                arc = root + '/' + os.path.relpath(p, src).replace(os.sep, '/')
                ct = zipfile.ZIP_STORED if f.lower().endswith(('.3mf', '.jpg', '.png')) else zipfile.ZIP_DEFLATED
                z.write(p, arc, compress_type=ct)
z = zipfile.ZipFile(ZIP)
bad = z.testzip()
log.append('ZIP nuevo: %s, entradas %d, %.1f MB, testzip=%s' % (ZIP, len(z.namelist()), os.path.getsize(ZIP) / 1e6, bad))
hs = {h['pieza']: h['sha256_zip'] for h in json.load(open('cache/hashes.json'))}
ok = all(hashlib.sha256(z.read('%s/STL_ORIGINALES/%s.stl' % (root, n))).hexdigest() == h for n, h in hs.items())
log.append('STL dentro del ZIP identicos al ZIP original: %s' % ok)
log.append('por carpeta: %s' % dict(collections.Counter(n.split('/')[1] for n in z.namelist())))
# 3) extraer en la carpeta que usa el usuario
os.makedirs(EXT, exist_ok=True)
z.extractall(EXT)
same = all(hashlib.sha256(z.read(n)).hexdigest() == hashlib.sha256(open(os.path.join(EXT, n.replace('/', os.sep)), 'rb').read()).hexdigest()
           for n in z.namelist() if n.endswith(('.3mf', '.stl')))
log.append('extraido en %s; 3MF/STL extraidos identicos al ZIP: %s' % (EXT, same))
open('out_finalize.txt', 'w', encoding='utf-8').write('\n'.join(log) + '\n')
