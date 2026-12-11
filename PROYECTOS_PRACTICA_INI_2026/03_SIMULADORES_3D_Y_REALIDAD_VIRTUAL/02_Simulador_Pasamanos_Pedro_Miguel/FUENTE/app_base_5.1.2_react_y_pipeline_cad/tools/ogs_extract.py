# -*- coding: utf-8 -*-
"""
ogs_extract.py - Extrae la geometria ORIGINAL teselada por Autodesk Inventor desde la
cache grafica OGS (CacheGraphics/OGSCache/OGS/DefaultScene) de un .iam.

La cache contiene exactamente las mallas que Inventor muestra en pantalla, con la
transformacion de cada ocurrencia y su clave de ruta (IDs internos de ocurrencia).
No se inventa ni simplifica geometria: se leen los buffers de vertices/indices tal cual.

Formato (obtenido por analisis binario, ver 08_logs/cad_export.log):
  objeto  = u32 n + UTF16 nombre_clase + [u32 m + UTF16 id]   (un byte 01 precede a objetos incrustados)
  RenderNode/LOD/SubRenderNode : 01 + 16 float32 (matriz column-major)
  RenderItem                   : 16 float32 (matriz mundo del dibujo)
  SimpleMesh (nuevo)           : 6 float32 bbox + VertexFormat + u32 topologia + VertexBuffer [+ AIndexBuffer]
  VertexFormat (nuevo)         : u32 nAttr + nAttr*(u32 tipo, u32 semantica, u32 offsetFloats, 12 bytes)
  VertexBuffer                 : ... u32 1, u32 0, u32 offset, u32 bytes, u32 tieneIndices
  AIndexBuffer (nuevo)         : u32 0, u8 tipo, u32 offset, u32 bytes, u32 1 (uint16 salvo que no alcance)
"""
import json
import os
import re
import struct
import sys

import numpy as np

CLASSES = ['ARenderList', 'OGSInventorRenderNode', 'SMxCSNBIWrapper', 'InventorOGSLODNode', 'InvLODFacesStart',
           'InvLODEdgesStart', 'OGSBridge::SubRenderNodeCell', 'OGSBridge::SubRenderNode', 'OGSBridge::NestedSubNode',
           'RenderItem', 'SimpleMesh', 'VertexFormat', 'VertexBuffer', 'AIndexBuffer', 'AdvancedMaterialEffectInstance',
           'InventorAdvancedEffectInstance', 'InvLODNodeSrlEM', 'InvRNSrlEM', 'InvSNCSrlEM', 'InvNSNSrlEM',
           'OGSSimpleLODNode', 'InvSimLODNodeSrlEM', 'ARefCounted', 'ASamplerState', 'GRxTextureInstance',
           'OGS.Devices.ASimpleTexture']
TYPE_FLOATS = {1: 2, 2: 3, 3: 4, 0: 1}


def _headers(w):
    pat = b'|'.join(re.escape(struct.pack('<I', len(c)) + c.encode('utf-16le'))
                    for c in sorted(CLASSES, key=len, reverse=True))
    out = []
    for m in re.finditer(pat, w):
        n = struct.unpack_from('<I', w, m.start())[0]
        out.append((m.start(), m.end(), w[m.start() + 4:m.start() + 4 + 2 * n].decode('utf-16le')))
    return out


def _split_id(body):
    if len(body) >= 4:
        n = struct.unpack_from('<I', body, 0)[0]
        if 0 < n <= 24 and len(body) >= 4 + 2 * n:
            s = body[4:4 + 2 * n]
            try:
                t = s.decode('utf-16le')
                if re.fullmatch(r'[0-9A-F]{16}', t):
                    return t, body[4 + 2 * n:]
            except UnicodeDecodeError:
                pass
    return None, body


def _mat(b, off=0):
    return list(struct.unpack_from('<16f', b, off))


def _parse_material(body):
    """Parametros de material OGS: nombre + u32 tipo + u32 0 + valor.
    tipo 7 = RGB (3 float), 12 = RGBA (4 float), 5 = float, 2 = booleano (1 byte)."""
    out = {}
    for name in ('DiffuseColor', 'SpecularColor', 'EmissiveColor', 'AmbientColor', 'SpecularGlossiness',
                 'SpecularLevel', 'DiffuseLevel', 'specularIsMetal', 'physicallyBasedDiffuse'):
        key = struct.pack('<I', len(name)) + name.encode('utf-16le')
        i = body.find(key)
        if i < 0 or i + len(key) + 8 > len(body):
            continue
        j = i + len(key)
        t = struct.unpack_from('<I', body, j)[0]
        v = j + 8
        try:
            if t == 7:
                out[name] = [round(x, 5) for x in struct.unpack_from('<3f', body, v)]
            elif t == 12:
                out[name] = [round(x, 5) for x in struct.unpack_from('<4f', body, v)]
            elif t == 5:
                out[name] = round(struct.unpack_from('<f', body, v)[0], 5)
            elif t == 2:
                out[name] = bool(body[v])
        except struct.error:
            pass
    return out


def parse(world, mesh_blob):
    hdr = _headers(world)
    vformats = {}   # id -> (stride, attrs)
    vbuffers = {}   # id -> (offset, size, formatId)
    ibuffers = {}   # id -> (offset, size)
    meshes = {}     # id -> dict
    materials = {}  # id -> props
    items = []      # dibujos (instancias)

    cur_node = None
    mode = 'faces'
    cur_mesh = None
    ctx_prev = None
    pending_item_matrix = None
    sub_matrix = None
    last_vb = None
    for k, (s, e, cls) in enumerate(hdr):
        nxt = hdr[k + 1][0] if k + 1 < len(hdr) else len(world)
        oid, body = _split_id(world[e:nxt])
        if cls == 'OGSInventorRenderNode':
            cur_node = {'id': oid, 'matrix': _mat(body, 1) if len(body) >= 65 and body[0] == 1 else None,
                        'key': None, 'bbox': None}
            mode = 'faces'
        elif cls == 'SMxCSNBIWrapper' and cur_node is not None:
            if len(body) >= 8:
                a, b = struct.unpack_from('<2I', body, 0)
                if a == b and 0 < a < 64 and len(body) >= 8 + 2 * a:
                    try:
                        key = body[8:8 + 2 * a].decode('utf-16le')
                        if re.fullmatch(r'\d+(:\d+)*', key) and cur_node['key'] is None:
                            cur_node['key'] = key
                    except UnicodeDecodeError:
                        pass
                elif len(body) >= 48 and cur_node['bbox'] is None:
                    cur_node['bbox'] = list(struct.unpack_from('<6d', body, 0))
        elif cls == 'InvLODFacesStart':
            mode = 'faces'
        elif cls == 'InvLODEdgesStart':
            mode = 'edges'
        elif cls in ('OGSBridge::SubRenderNode', 'OGSBridge::SubRenderNodeCell', 'OGSBridge::NestedSubNode'):
            if len(body) >= 65 and body[0] == 1:
                sub_matrix = _mat(body, 1)
        elif cls == 'RenderItem':
            pending_item_matrix = _mat(body, 0) if len(body) >= 64 else sub_matrix
        elif cls == 'SimpleMesh':
            if oid in meshes:
                cur_mesh = meshes[oid]
            else:
                bb = list(struct.unpack_from('<6f', body, 0)) if len(body) >= 24 else None
                cur_mesh = {'id': oid, 'bbox': bb, 'topology': None, 'vb': None, 'ib': None}
                meshes[oid] = cur_mesh
            items.append({'node': cur_node, 'mode': mode, 'mesh': oid, 'matrix': pending_item_matrix,
                          'material': None})
            ctx_prev = 'mesh'
        elif cls == 'VertexFormat':
            rest = body
            if oid not in vformats and len(rest) >= 4:
                n = struct.unpack_from('<I', rest, 0)[0]
                if 0 < n <= 8 and len(rest) >= 4 + 24 * n:
                    attrs = []
                    stride = 0
                    for a in range(n):
                        t, sem, offf = struct.unpack_from('<3I', rest, 4 + 24 * a)
                        attrs.append((t, sem, offf))
                        stride = max(stride, 4 * (offf + TYPE_FLOATS.get(t, 3)))
                    vformats[oid] = (stride, attrs)
                    rest = rest[4 + 24 * n:]
            if ctx_prev == 'mesh' and cur_mesh is not None:
                if len(rest) >= 4 and cur_mesh['topology'] is None:
                    cur_mesh['topology'] = struct.unpack_from('<I', rest, 0)[0]
                cur_mesh['format'] = oid
            elif ctx_prev == 'vb' and last_vb is not None:
                if len(rest) >= 20:
                    one, zero, off, size, has_idx = struct.unpack_from('<5I', rest, 0)
                    vbuffers[last_vb] = (off, size, oid)
            ctx_prev = None
        elif cls == 'VertexBuffer':
            last_vb = oid
            if cur_mesh is not None and cur_mesh['vb'] is None:
                cur_mesh['vb'] = oid
            ctx_prev = 'vb' if oid not in vbuffers else None
        elif cls == 'AIndexBuffer':
            if oid not in ibuffers and len(body) >= 18:
                itype = body[4]
                off, size = struct.unpack_from('<2I', body, 5)
                ibuffers[oid] = (off, size, itype)
            if cur_mesh is not None and cur_mesh['ib'] is None:
                cur_mesh['ib'] = oid
        elif cls in ('AdvancedMaterialEffectInstance', 'InventorAdvancedEffectInstance'):
            if oid and oid not in materials:
                materials[oid] = _parse_material(body)
                materials[oid]['class'] = cls
            if items and items[-1]['material'] is None:
                items[-1]['material'] = oid
    return {'vformats': vformats, 'vbuffers': vbuffers, 'ibuffers': ibuffers, 'meshes': meshes,
            'materials': materials, 'items': items}


def mesh_arrays(res, mesh_blob, mesh_id):
    m = res['meshes'][mesh_id]
    vb = res['vbuffers'].get(m['vb'])
    if vb is None:
        return None
    off, size, fmt = vb
    stride, attrs = res['vformats'].get(fmt, (None, None))
    if not stride:
        return None
    nv = size // stride
    raw = np.frombuffer(mesh_blob, dtype='<f4', count=size // 4, offset=off).reshape(nv, stride // 4)
    pos = None
    nor = None
    for t, sem, offf in attrs:
        if sem == 0:
            pos = raw[:, offf:offf + 3]
        elif sem == 1 and t == 2:
            nor = raw[:, offf:offf + 3]
    idx = None
    if m['ib'] and m['ib'] in res['ibuffers']:
        ioff, isize, itype = res['ibuffers'][m['ib']]
        if nv <= 65535:
            idx = np.frombuffer(mesh_blob, dtype='<u2', count=isize // 2, offset=ioff).astype(np.uint32)
        else:
            idx = np.frombuffer(mesh_blob, dtype='<u4', count=isize // 4, offset=ioff)
        if idx.size and idx.max() >= nv:
            # probar el otro ancho de indice
            alt = np.frombuffer(mesh_blob, dtype='<u4', count=isize // 4, offset=ioff)
            if alt.size and alt.max() < nv:
                idx = alt
    return {'positions': np.array(pos, dtype=np.float32), 'normals': None if nor is None else np.array(nor, dtype=np.float32),
            'indices': idx, 'topology': m['topology']}


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from inv_ole import InventorFile
    f = InventorFile(sys.argv[1])
    sc = f.ogs_scene()
    res = parse(sc['world'], sc['stream_mesh_000'])
    faces = [it for it in res['items'] if it['mode'] == 'faces']
    print('items', len(res['items']), 'faces', len(faces), 'meshes', len(res['meshes']),
          'vb', len(res['vbuffers']), 'ib', len(res['ibuffers']), 'materials', len(res['materials']))
    bad = 0
    for mid in list({it['mesh'] for it in faces})[:4000]:
        a = mesh_arrays(res, sc['stream_mesh_000'], mid)
        if a is None or a['indices'] is None or a['topology'] != 4:
            bad += 1
    print('face meshes sin datos validos:', bad)
