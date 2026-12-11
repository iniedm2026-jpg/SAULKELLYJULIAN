# -*- coding: utf-8 -*-
"""
inv_ole.py - Lectura de bajo nivel de archivos Autodesk Inventor (.ipt/.iam/.ipn)
sin Autodesk Inventor instalado.

Los archivos Inventor son contenedores OLE2. Este modulo expone:
  - segmentos RSe (RSeStorage/M* = metadatos, RSeStorage/B* = datos zlib)
  - UFRxDoc (referencias a archivos y descripciones de ocurrencias)
  - la cache grafica OGS (CacheGraphics/OGSCache/.../streams, bzip2)
"""
import bz2
import re
import struct
import zlib

import olefile

UTF16_RE = re.compile(rb'(?:[\x20-\x7e\xa0-\xff]\x00){2,}')


def utf16_strings(data, min_len=2):
    out = []
    for m in UTF16_RE.finditer(data):
        s = m.group().decode('utf-16le', 'replace')
        if len(s) >= min_len:
            out.append((m.start(), s))
    return out


class InventorFile(object):
    def __init__(self, path):
        self.path = path
        self.ole = olefile.OleFileIO(path)
        self._segments = None

    def close(self):
        self.ole.close()

    def streams(self):
        return ['/'.join(e) for e in self.ole.listdir(streams=True, storages=False)]

    def read(self, name):
        return self.ole.openstream(name).read()

    def exists(self, name):
        return self.ole.exists(name)

    # ---------------------------------------------------------------- RSe
    def segments(self):
        """dict nombre_segmento -> bytes descomprimidos"""
        if self._segments is not None:
            return self._segments
        segs = {}
        for p in self.streams():
            if not p.startswith('RSeStorage/M'):
                continue
            m = self.read(p)
            i = 0
            n = struct.unpack_from('<I', m, i)[0]; i += 4 + n
            i += 2 + 16
            n = struct.unpack_from('<I', m, i)[0]; i += 4
            name = m[i:i + 2 * n].decode('utf-16le', 'replace')
            b = 'RSeStorage/B' + p[len('RSeStorage/M'):]
            if not self.exists(b):
                continue
            raw = self.read(b)
            try:
                segs[name] = zlib.decompress(raw[18:])
            except zlib.error:
                segs[name] = b''
        self._segments = segs
        return segs

    # ------------------------------------------------------------- UFRx
    def ufrx_strings(self):
        if not self.exists('UFRxDoc'):
            return []
        return [s for _, s in utf16_strings(self.read('UFRxDoc'), 3)]

    def referenced_files(self):
        """Nombres de archivo (sin ruta) referenciados por el documento."""
        refs = []
        for s in self.ufrx_strings():
            m = re.search(r'([^\\/]+\.(ipt|iam))x$', s, re.I)
            if m:
                rel = s
                # ruta relativa respecto a la carpeta del pack&go (sin datos personales)
                k = rel.lower().find('pack&gov2\\')
                rel = rel[k + len('pack&gov2\\'):] if k >= 0 else m.group(1)
                refs.append(rel[:-1])  # quita la 'x' final
        seen, out = set(), []
        for r in refs:
            if r not in seen:
                seen.add(r); out.append(r)
        return out

    def ufrx_table(self):
        """Tabla de archivos y ocurrencias del UFRxDoc.

        files: [{key, file, guid}]
        occurrences: [{id, index, n, fileKey, file, partNumber, description, fileGuid}]
        (formato obtenido por analisis binario; ver 08_logs/inventor.log)
        """
        if not self.exists('UFRxDoc'):
            return {'files': [], 'occurrences': []}
        d = self.read('UFRxDoc')
        bs = '\\'
        files = []
        starts = []
        # cadenas Text16 con prefijo de longitud u32 que terminan en .iam/.ipt
        for ext in ('.iam', '.ipt', '.IAM', '.IPT'):
            for m in re.finditer(re.escape(ext.encode('utf-16le')), d):
                end = m.end()
                for nchars in range(5, 600):
                    s = end - 2 * nchars - 4
                    if s < 0:
                        break
                    if struct.unpack_from('<I', d, s)[0] == nchars:
                        path = d[s + 4:end].decode('utf-16le', 'replace')
                        if bs in path or '/' in path:
                            starts.append((s, nchars, path))
                        break
        starts.sort()
        for s, n, path in starts[1:]:  # la primera ruta es el propio documento
            e = s + 4 + 2 * n
            # tras la ruta: bloque de ceros y dos GUID; luego la clave de archivo
            # u16, 8 bytes, Text16 opcional (nombre Content Center), 8 bytes, GUID, GUID, clave
            ln = struct.unpack_from('<I', d, e + 10)[0]
            cc_name = d[e + 14:e + 14 + 2 * ln].decode('utf-16le', 'replace') if 0 < ln < 300 else None
            j = e + 14 + (2 * ln if 0 < ln < 300 else 0) + 8
            guid = d[j:j + 16].hex()
            key = struct.unpack_from('<I', d, j + 32)[0]
            rel = path
            k = rel.lower().find('pack&gov2' + bs)
            rel = rel[k + len('pack&gov2' + bs):] if k >= 0 else rel.split(bs)[-1]
            files.append({'key': key, 'file': rel.replace(bs, '/'), 'guid': guid, 'contentCenter': cc_name})
        by_key = {f['key']: f for f in files}
        by_guid = {f['guid']: f for f in files}

        # cabeceras de ocurrencia: FF FF FF FF + 9 ceros + (fileKey, id, index, n)
        sep = b'\xff\xff\xff\xff' + b'\x00' * 9
        all_heads = [m.end() for m in re.finditer(re.escape(sep), d)]
        # inicio de la seccion de ocurrencias: u32 count, u32 0, (fileKey, id, 1, n) seguido de
        # la marca 00 00 80 20 a 24 bytes (misma estructura que el resto de registros)
        def plausible(h):
            fk, oid, idx, n = struct.unpack_from('<4I', d, h)
            return 1 <= idx < 100000 and 0 < oid < 100000 and n < 100000 and fk < 100000
        valid = [h for h in all_heads if plausible(h)]
        heads = list(valid)
        if valid:
            # el primer registro no lleva separador: va tras (u32 count, u32 0)
            for p in range(valid[0] - 24, max(0, valid[0] - 6000), -1):
                cnt, zero = struct.unpack_from('<2I', d, p)
                if zero == 0 and 0 < cnt <= len(valid) + 1 and plausible(p + 8) \
                        and struct.unpack_from('<I', d, p + 16)[0] == 1:
                    heads = [p + 8] + [h for h in valid if h > p + 8][:cnt - 1]
                    break
            ids = set()
            uniq = []
            for h in heads:  # descartar duplicados por id
                oid = struct.unpack_from('<I', d, h + 4)[0]
                if oid not in ids:
                    ids.add(oid); uniq.append(h)
            heads = uniq
        occs = []
        for k, h in enumerate(heads):
            fk, oid, idx, n = struct.unpack_from('<4I', d, h)
            end = heads[k + 1] if k + 1 < len(heads) else min(len(d), h + 4000)
            body = d[h + 16:end]
            item = {}
            for t in (0x03, 0x02, 0x13):
                m = re.search(bytes([1, t, 1, 0, 0, 0, t]) + b'(.{16})', body, re.S)
                if m:
                    item[t] = m.group(1).hex()
            for t in (0x05, 0x1e):
                m = re.search(bytes([1, t, 1, 0, 0, 0, t]), body)
                if m:
                    j = m.end()
                    ln = struct.unpack_from('<I', body, j)[0]
                    if 0 <= ln < 400:
                        item[t] = body[j + 4:j + 4 + 2 * ln].decode('utf-16le', 'replace')
            f = by_key.get(fk) or by_guid.get(item.get(0x03, ''))
            occs.append({'id': oid, 'index': idx, 'n': n, 'fileKey': fk,
                         'file': f['file'] if f else None,
                         'fileGuidMatch': bool(f and item.get(0x03) == f['guid']),
                         'partNumber': item.get(0x05), 'description': item.get(0x1e)})
        return {'files': files, 'occurrences': occs}

    # ---------------------------------------------------------- Browser
    def browser_entries(self):
        """Lista (nombre, tipo) de entradas del navegador de ensamblaje."""
        seg = self.segments().get('AmBrowserSegment')
        if not seg:
            return []
        strs = utf16_strings(seg, 2)
        out = []
        for k, (_, s) in enumerate(strs):
            if s in ('AmAssmInstEntry', 'AmPartInstEntry', 'AmMateEntry', 'AmFlushEntry',
                     'AmAngleEntry', 'AmInsertEntry', 'AmTangentEntry', 'AmTransitionalEntry',
                     'AmSymmetryEntry', 'AmJointEntry', 'AmRigidJointEntry', 'AmRotationalJointEntry',
                     'AmSliderJointEntry', 'AmCylindricalJointEntry', 'AmPlanarJointEntry',
                     'AmBallJointEntry', 'AmMotionEntry', 'AmTransitionEntry'):
                prev = strs[k - 1][1] if k > 0 else ''
                name = prev if (':' in prev and not prev.startswith('Am')) else None
                out.append((name, s))
        return out

    # -------------------------------------------------------------- OGS
    def ogs_scene(self):
        """dict nombre -> bytes de la cache OGS DefaultScene (o None)."""
        p = 'CacheGraphics/OGSCache/OGS/DefaultScene/streams'
        if not self.exists(p):
            return None
        d = bz2.decompress(self.read(p))
        o, ents = 0, {}
        while o < len(d):
            n = struct.unpack_from('<I', d, o)[0]; o += 4
            name = d[o:o + n].decode('utf-16le'); o += n
            sz = struct.unpack_from('<Q', d, o)[0]; o += 8
            ents[name] = d[o:o + sz]; o += sz
        return ents
