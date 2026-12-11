"""Extrae como .pyc los módulos (no estándar) del PYZ de un .exe PyInstaller.

Uso: py -3 -I extraer_pyz.py <exe> <carpeta_destino>
Solo lee el .exe; escribe .pyc con cabecera válida para CPython 3.12.
"""
import importlib.util
import marshal
import os
import struct
import sys
import zlib

exe, destino = sys.argv[1], sys.argv[2]
data = open(exe, "rb").read()
MAGIC = b"MEI\014\013\012\013\016"
pos = data.rfind(MAGIC)
_, pkglen, toc, toclen, pyvers = struct.unpack("!8sIIII", data[pos:pos + 24])
pkg_start = pos + 24 + 64 - pkglen
p, fin = pkg_start + toc, pkg_start + toc + toclen
entradas = []
while p < fin:
    elen, = struct.unpack("!i", data[p:p + 4])
    epos, clen, ulen, cflag, typ = struct.unpack("!IIIBc", data[p + 4:p + 18])
    nombre = data[p + 18:p + elen].rstrip(b"\0").decode("utf-8", "replace")
    entradas.append((nombre, pkg_start + epos, clen, ulen, cflag, typ))
    p += elen

print("python del exe:", pyvers, "| scripts:", [e[0] for e in entradas if e[5] == b"s"])
nombre, epos, clen, *_ = [e for e in entradas if e[5] == b"z"][0]
blob = data[epos:epos + clen]
tocpos, = struct.unpack("!i", blob[8:12])
toc_obj = marshal.loads(blob[tocpos:])
items = list(toc_obj.items()) if isinstance(toc_obj, dict) else toc_obj

cabecera = importlib.util.MAGIC_NUMBER + b"\0" * 12  # flags=0, mtime=0, tamaño=0 (sin fuente: no se valida)
estandar = set(sys.stdlib_module_names)
n = 0
for mod, info in items:
    if mod.split(".")[0] in estandar:
        continue
    es_paquete, mpos, mlen = info[0], info[1], info[2]
    raw = zlib.decompress(blob[mpos:mpos + mlen])
    partes = mod.split(".")
    if es_paquete:
        ruta = os.path.join(destino, *partes, "__init__.pyc")
    else:
        ruta = os.path.join(destino, *partes[:-1], partes[-1] + ".pyc")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "wb") as fh:
        fh.write(cabecera + raw)
    n += 1
print("módulos extraídos:", n)
