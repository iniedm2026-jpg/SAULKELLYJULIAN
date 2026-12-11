# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Empaqueta los entregables y verifica el ZIP final.
import zipfile, os, hashlib, json, collections

src = 'deliver3'
dst = '../MAQUETA_1906_MULTICOLOR_FINAL.zip'
root = 'MAQUETA_1906_MULTICOLOR_FINAL'
order = ['LEEME', 'STL_ORIGINALES', '3MF_POR_PIEZA', 'ENSAMBLAJE', 'COMPARATIVAS', 'TABLAS', 'VALIDACION']
with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for d in order:
        for dp, dn, fn in os.walk(os.path.join(src, d)):
            dn.sort()
            for f in sorted(fn):
                p = os.path.join(dp, f)
                arc = root + '/' + os.path.relpath(p, src).replace(os.sep, '/')
                ct = zipfile.ZIP_STORED if f.lower().endswith(('.3mf', '.jpg', '.png')) else zipfile.ZIP_DEFLATED
                z.write(p, arc, compress_type=ct)
z = zipfile.ZipFile(dst)
print('testzip:', z.testzip(), 'entradas', len(z.namelist()), 'MB', round(os.path.getsize(dst) / 1e6, 1))
hs = {h['pieza']: h['sha256_zip'] for h in json.load(open('cache/hashes.json'))}
ok = all(hashlib.sha256(z.read('%s/STL_ORIGINALES/%s.stl' % (root, n))).hexdigest() == h for n, h in hs.items())
print('STL dentro del ZIP final identicos al ZIP original:', ok)
print(collections.Counter(n.split('/')[1] for n in z.namelist()))
