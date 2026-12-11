# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Empaquetado final v3: crea el ZIP nuevo (la entrega v2 ya quedo conservada como *_v2_anterior.zip) y actualiza
# la carpeta extraida que el usuario usa con Bambu Studio. Si la carpeta no se puede renombrar (abierta en otro
# programa), se actualiza en el sitio: solo se retiran archivos que procedan de la entrega v2 SIN modificar
# (su SHA-256 coincide con el del ZIP v2, donde siguen disponibles) y se escriben los de la v3.
import os, zipfile, hashlib, json, collections

BASE = os.path.abspath('..')
ZIP = os.path.join(BASE, 'MAQUETA_1906_MULTICOLOR_FINAL.zip')
OLDZIP = os.path.join(BASE, 'MAQUETA_1906_MULTICOLOR_FINAL_v2_anterior.zip')
EXT = os.path.join(BASE, 'MAQUETA_1906_MULTICOLOR_FINAL')
OLDEXT = os.path.join(BASE, 'MAQUETA_1906_MULTICOLOR_FINAL_v2_anterior')
root = 'MAQUETA_1906_MULTICOLOR_FINAL'
src = 'deliver3'
order = ['LEEME', 'STL_ORIGINALES', '3MF_POR_PIEZA', 'ENSAMBLAJE', 'COMPARATIVAS', 'TABLAS', 'VALIDACION']
sha = lambda b: hashlib.sha256(b).hexdigest()
log = []
if os.path.exists(ZIP) and not os.path.exists(OLDZIP):
    os.rename(ZIP, OLDZIP); log.append('ZIP v2 conservado como ' + OLDZIP)
# 1) ZIP nuevo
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
log.append('ZIP nuevo: %s, entradas %d, %.1f MB, testzip=%s' % (ZIP, len(z.namelist()), os.path.getsize(ZIP) / 1e6, z.testzip()))
hs = {h['pieza']: h['sha256_zip'] for h in json.load(open('cache/hashes.json'))}
log.append('STL dentro del ZIP identicos al ZIP original: %s' % all(sha(z.read('%s/STL_ORIGINALES/%s.stl' % (root, n))) == h for n, h in hs.items()))
log.append('por carpeta: %s' % dict(collections.Counter(n.split('/')[1] for n in z.namelist())))
# 2) carpeta extraida
renamed = False
if os.path.exists(EXT) and not os.path.exists(OLDEXT):
    try:
        os.rename(EXT, OLDEXT); renamed = True; log.append('carpeta v2 conservada como ' + OLDEXT)
    except OSError as e:
        log.append('no se pudo renombrar la carpeta v2 (%s): se actualiza en el sitio' % e.__class__.__name__)
new_names = set(n for n in z.namelist() if not n.endswith('/'))
if os.path.exists(EXT) and not renamed:
    old = zipfile.ZipFile(OLDZIP)
    removed = kept = 0
    for n in old.namelist():
        if n.endswith('/') or n in new_names:
            continue
        p = os.path.join(EXT, n.replace('/', os.sep))
        if os.path.isfile(p):
            if sha(open(p, 'rb').read()) == sha(old.read(n)):
                os.remove(p); removed += 1
            else:
                kept += 1
    # carpetas vacias que solo existian en la v2
    for dp, dn, fn in sorted(os.walk(EXT), key=lambda t: -len(t[0])):
        if not dn and not fn and dp != EXT:
            try: os.rmdir(dp)
            except OSError: pass
    log.append('archivos solo de la v2 retirados (sin modificar, siguen en el ZIP v2): %d; conservados por estar modificados: %d' % (removed, kept))
os.makedirs(EXT, exist_ok=True)
z.extractall(EXT)
ok = all(sha(z.read(n)) == sha(open(os.path.join(EXT, n.replace('/', os.sep)), 'rb').read()) for n in new_names)
extra = []
for dp, dn, fn in os.walk(os.path.join(EXT, root)):
    for f in fn:
        rel = os.path.relpath(os.path.join(dp, f), EXT).replace(os.sep, '/')
        if rel not in new_names: extra.append(rel)
log.append('extraido en %s; todos los archivos identicos al ZIP nuevo: %s; archivos ajenos a la v3 en la carpeta: %d %s' % (EXT, ok, len(extra), extra[:10]))
open('out_finalize.txt', 'w', encoding='utf-8').write('\n'.join(log) + '\n')
