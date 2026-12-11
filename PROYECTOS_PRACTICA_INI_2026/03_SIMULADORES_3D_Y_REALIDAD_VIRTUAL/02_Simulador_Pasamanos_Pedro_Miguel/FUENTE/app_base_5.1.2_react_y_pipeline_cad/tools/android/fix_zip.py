# -*- coding: utf-8 -*-
"""fix_zip.py - reescribe el APK sin firmar con rutas internas normalizadas ('/' en lugar de '\\').

En Windows, aapt2 guarda los assets con separadores '\\' (p. ej. 'assets/site\\models\\x.glb'); Android
no los encontraria. Se copia cada entrada conservando su compresion (los GLB y resources.arsc quedan
guardados sin comprimir, requisito para alinear y para targetSdk >= 30).
Uso: py fix_zip.py entrada.apk salida.apk
"""
import sys
import zipfile

src, dst = sys.argv[1], sys.argv[2]
fixed = 0
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(dst, 'w') as zo:
    seen = set()
    for info in zi.infolist():
        # zipfile ya normaliza 'filename' al leer; el nombre original (con '\\') esta en orig_filename
        name = info.filename.replace('\\', '/')
        if name != info.orig_filename:
            fixed += 1
        if name in seen:
            raise SystemExit('entrada duplicada: ' + name)
        seen.add(name)
        data = zi.read(info)
        ni = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
        ni.compress_type = info.compress_type
        ni.external_attr = 0o644 << 16
        zo.writestr(ni, data, compress_type=info.compress_type)
print('entradas', len(seen), 'rutas corregidas', fixed)
