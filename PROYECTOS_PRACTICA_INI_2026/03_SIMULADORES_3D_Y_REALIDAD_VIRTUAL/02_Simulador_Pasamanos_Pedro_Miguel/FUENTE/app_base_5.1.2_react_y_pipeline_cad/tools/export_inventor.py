# -*- coding: utf-8 -*-
"""
export_inventor.py - FASE 3 + FASE 6 (sin Autodesk Inventor instalado).

Estrategia de conversion elegida (ver README):
  Autodesk Inventor no esta instalado -> no hay COM/API ni traductores STEP/OBJ.
  Cada .iam guarda la teselacion que Inventor muestra (cache OGS). Se extrae de ahi la
  geometria ORIGINAL (mismos triangulos y normales que Inventor), con la transformacion
  mundial de cada ocurrencia. La jerarquia/nombres se reconstruyen desde UFRxDoc.

Salidas:
  02_cad_export/meshes/mesh_NNNN.bin  (float32 pos[n,3], float32 normal[n,3], uint32 idx[m])
  02_cad_export/meshes.json           indice de mallas unicas
  02_cad_export/materials.json        materiales (colores OGS)
  03_metadata/assembly_tree.json      arbol de ocurrencias con transformaciones
  03_metadata/component_map.json      ocurrencia -> mallas -> (objeto Blender, se completa luego)
  08_logs/cad_export.log
"""
import collections
import json
import os
import re
import sys
import time
import traceback

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from inv_ole import InventorFile  # noqa: E402
import ogs_extract as OGS  # noqa: E402

ORIG = os.path.join(ROOT, '00_original', 'Saul')
EXPORT = os.path.join(ROOT, '02_cad_export')
META = os.path.join(ROOT, '03_metadata')
LOGS = os.path.join(ROOT, '08_logs')
ROOT_ASM = 'PasamanoMoves Assem BP V5.iam'

_log = []


def log(msg):
    line = '%s %s' % (time.strftime('%H:%M:%S'), msg)
    _log.append(line)
    print(line, flush=True)


def M(m):
    return np.array(m, dtype=np.float64).reshape(4, 4).T  # column-major -> matriz fila/columna


def slug(s):
    s = (s or 'pieza').lower()
    s = s.replace('ñ', 'n')
    s = re.sub(r'[áàä]', 'a', s); s = re.sub(r'[éèë]', 'e', s); s = re.sub(r'[íìï]', 'i', s)
    s = re.sub(r'[óòö]', 'o', s); s = re.sub(r'[úùü]', 'u', s)
    s = re.sub(r'[^a-z0-9]+', '_', s).strip('_')
    return s[:48] or 'pieza'


class Resolver(object):
    """Cache de tablas UFRx y escenas OGS por archivo."""

    def __init__(self):
        self.tables = {}
        self.scenes = {}
        self.files_lower = {}
        for dp, dn, fn in os.walk(ORIG):
            for f in fn:
                if f.lower().endswith(('.iam', '.ipt')):
                    rel = os.path.relpath(os.path.join(dp, f), ORIG).replace('\\', '/')
                    self.files_lower.setdefault(f.lower(), rel)

    def locate(self, ref):
        if ref is None:
            return None
        p = os.path.join(ORIG, ref)
        if os.path.exists(p):
            return ref
        return self.files_lower.get(os.path.basename(ref).lower())

    def table(self, rel):
        if rel not in self.tables:
            f = InventorFile(os.path.join(ORIG, rel))
            self.tables[rel] = f.ufrx_table()
            f.close()
        return self.tables[rel]

    def scene(self, rel):
        if rel not in self.scenes:
            f = InventorFile(os.path.join(ORIG, rel))
            sc = f.ogs_scene()
            f.close()
            self.scenes[rel] = None if sc is None else (sc, OGS.parse(sc['world'], sc['stream_mesh_000']))
        return self.scenes[rel]


def build_tree(res, rel, path, depth=0):
    """Arbol de ocurrencias por IDs internos (claves 'a:b:c')."""
    nodes = []
    t = res.table(rel)
    for o in t['occurrences']:
        if o['id'] > 100000:  # registro espurio
            continue
        key = ':'.join(str(x) for x in path + [o['id']])
        child_rel = res.locate(o['file'])
        pn = o['partNumber'] or (os.path.splitext(os.path.basename(o['file']))[0] if o['file'] else 'Pieza')
        node = {'key': key, 'id': o['id'], 'name': '%s:%d' % (pn, o['n']), 'partNumber': pn,
                'description': o['description'], 'file': child_rel, 'type': 'part', 'children': []}
        if child_rel and child_rel.lower().endswith('.iam') and depth < 12:
            node['type'] = 'assembly'
            node['children'] = build_tree(res, child_rel, path + [o['id']], depth + 1)
        nodes.append(node)
    return nodes


def main():
    t0 = time.time()
    res = Resolver()
    os.makedirs(os.path.join(EXPORT, 'meshes'), exist_ok=True)
    log('ensamblaje raiz: %s' % ROOT_ASM)
    tree = build_tree(res, ROOT_ASM, [])
    index = {}

    def walk(ns, parent=None):
        for n in ns:
            n['parent'] = parent
            index[n['key']] = n
            walk(n['children'], n['key'])
    walk(tree)
    log('ocurrencias en arbol UFRx: %d (partes %d, subensamblajes %d)' % (
        len(index), sum(1 for n in index.values() if n['type'] == 'part'),
        sum(1 for n in index.values() if n['type'] == 'assembly')))

    # ------------------------------------------------ geometria (cache OGS del raiz)
    sc, scene = res.scene(ROOT_ASM)
    blob = sc['stream_mesh_000']
    draws = collections.defaultdict(list)
    skipped = collections.Counter()
    mesh_ids = {}
    mesh_info = []
    for it in scene['items']:
        if it['mode'] != 'faces':
            skipped['edges'] += 1
            continue
        m = scene['meshes'][it['mesh']]
        if m['topology'] != 4:
            skipped['topologia_%s' % m['topology']] += 1
            continue
        key = it['node']['key'] if it['node'] else None
        if not key:
            skipped['sin_clave'] += 1
            continue
        if it['mesh'] not in mesh_ids:
            a = OGS.mesh_arrays(scene, blob, it['mesh'])
            if a is None or a['indices'] is None or len(a['indices']) < 3:
                if a is not None and a['indices'] is None and len(a['positions']) >= 3:
                    a['indices'] = np.arange(len(a['positions']) // 3 * 3, dtype=np.uint32)
                else:
                    skipped['sin_datos'] += 1
                    continue
            pos = a['positions']
            ext = pos.max(0) - pos.min(0)
            if (ext < 1e-6).sum() >= 2:
                skipped['degenerada'] += 1
                continue
            nor = a['normals']
            if nor is not None:
                ln = np.linalg.norm(nor, axis=1, keepdims=True)
                ln[ln == 0] = 1
                nor = (nor / ln).astype(np.float32)
            idx = a['indices'].astype(np.uint32)
            mid = len(mesh_info) + 1
            fn = 'mesh_%04d.bin' % mid
            with open(os.path.join(EXPORT, 'meshes', fn), 'wb') as fh:
                fh.write(pos.astype(np.float32).tobytes())
                fh.write((nor if nor is not None else np.zeros_like(pos)).astype(np.float32).tobytes())
                fh.write(idx.tobytes())
            mesh_ids[it['mesh']] = mid
            mesh_info.append({'id': mid, 'file': 'meshes/' + fn, 'ogs': it['mesh'], 'vertices': int(len(pos)),
                              'triangles': int(len(idx) // 3), 'bboxMin': pos.min(0).round(4).tolist(),
                              'bboxMax': pos.max(0).round(4).tolist(), 'hasNormals': nor is not None})
        draws[key].append({'mesh': mesh_ids[it['mesh']], 'matrix': it['matrix'], 'material': it['material']})
    log('mallas unicas exportadas: %d, dibujos: %d, omitidos: %s' % (
        len(mesh_info), sum(len(v) for v in draws.values()), dict(skipped)))

    # materiales
    mats = {}
    for mid, props in scene['materials'].items():
        col = props.get('DiffuseColor')
        mats[mid] = {'diffuse': col, 'specular': props.get('SpecularColor'),
                     'glossiness': props.get('SpecularGlossiness'), 'metal': props.get('specularIsMetal'),
                     'class': props.get('class')}
    with open(os.path.join(EXPORT, 'materials.json'), 'w', encoding='utf-8') as fh:
        json.dump(mats, fh, indent=1)
    with open(os.path.join(EXPORT, 'meshes.json'), 'w', encoding='utf-8') as fh:
        json.dump(mesh_info, fh, indent=1)

    # ------------------------------------------ transformaciones de ocurrencias
    # hoja: matriz mas frecuente de sus dibujos (mundo, cm)
    unknown_keys = [k for k in draws if k not in index]
    for k in unknown_keys:
        # clave de ocurrencia no listada en UFRx (p.ej. patron): crear nodo
        parent = ':'.join(k.split(':')[:-1]) or None
        n = {'key': k, 'id': int(k.split(':')[-1]), 'name': 'Ocurrencia %s' % k, 'partNumber': None,
             'description': None, 'file': None, 'type': 'part', 'children': [], 'parent': parent}
        index[k] = n
        if parent in index:
            index[parent]['children'].append(n)
        else:
            tree.append(n)
    if unknown_keys:
        log('claves OGS sin registro UFRx: %d -> %s' % (len(unknown_keys), unknown_keys[:10]))

    for k, lst in draws.items():
        c = collections.Counter(tuple(np.round(d['matrix'], 5)) for d in lst)
        best = c.most_common(1)[0][0]
        W = M(best)
        index[k]['transform'] = W.round(6).tolist()
        Winv = np.linalg.inv(W)
        out = []
        for d in lst:
            rel = Winv @ M(d['matrix'])
            out.append({'mesh': d['mesh'], 'material': d['material'],
                        'local': None if np.allclose(rel, np.eye(4), atol=1e-5) else rel.round(6).tolist()})
        index[k]['draws'] = out

    # subensamblajes: T_S = T_hoja_mundo * inv(T_hoja_en_S), usando la cache OGS del propio .iam
    consistency = []
    for k, n in sorted(index.items(), key=lambda kv: -len(kv[0])):
        if n['type'] != 'assembly' or not n['file']:
            continue
        sub = res.scene(n['file'])
        cands = []
        if sub is not None:
            _, subscene = sub
            local = {}
            for it in subscene['items']:
                if it['mode'] == 'faces' and it['node'] and it['node']['key'] and it['matrix']:
                    local.setdefault(it['node']['key'], it['matrix'])
            for lk, lm in local.items():
                wk = k + ':' + lk
                if wk in index and index[wk].get('transform') is not None:
                    cands.append(np.array(index[wk]['transform']) @ np.linalg.inv(M(lm)))
        if not cands:
            # sin cache: usar hijos ya resueltos (misma logica recursiva)
            for ch in n['children']:
                if ch.get('transform') is not None and ch.get('_local') is not None:
                    cands.append(np.array(ch['transform']) @ np.linalg.inv(ch['_local']))
        if cands:
            T = cands[0]
            dev = max(float(np.abs(c - T)[:3, 3].max()) for c in cands)
            rdev = max(float(np.abs(c - T)[:3, :3].max()) for c in cands)
            n['transform'] = T.round(6).tolist()
            n['transformSource'] = 'ogs_subassembly_cache'
            consistency.append({'key': k, 'name': n['name'], 'samples': len(cands),
                                'maxTranslationDeviation_cm': round(dev, 4), 'maxRotationDeviation': round(rdev, 5)})
        else:
            n['transform'] = None
    flex = [c for c in consistency if c['maxTranslationDeviation_cm'] > 0.05 or c['maxRotationDeviation'] > 1e-3]
    log('subensamblajes con transformacion resuelta: %d; con posiciones relativas distintas a su archivo '
        '(flexibles/representacion posicional): %d' % (len(consistency), len(flex)))
    for c in flex:
        log('   flexible? %s dev=%.3f cm rot=%.4f (%d muestras)' % (c['name'], c['maxTranslationDeviation_cm'],
                                                                   c['maxRotationDeviation'], c['samples']))

    # deteccion de geometria duplicada: misma geometria de pieza en la misma posicion mundial
    groups = collections.defaultdict(list)
    for k, n in index.items():
        if n.get('draws') and n.get('transform'):
            sig = tuple(sorted(d['mesh'] for d in n['draws']))
            pos = tuple(np.round(np.array(n['transform'])[:3, :].ravel(), 3))
            groups[(sig, pos)].append(k)
    dups = [{'keys': v, 'names': [index[x]['name'] for x in v], 'files': sorted({index[x]['file'] or '' for x in v})}
            for v in groups.values() if len(v) > 1]
    with open(os.path.join(META, 'duplicates.json'), 'w', encoding='utf-8') as fh:
        json.dump({'method': 'misma firma de mallas y misma matriz mundial (redondeo 1e-3 cm)', 'count': len(dups),
                   'duplicates': dups}, fh, indent=1, ensure_ascii=False)
    log('geometria duplicada (ocurrencias coincidentes): %d grupos%s' % (
        len(dups), (' -> ' + '; '.join(', '.join(d['names']) for d in dups[:5])) if dups else ''))

    def clean(n):
        o = {k: v for k, v in n.items() if k not in ('children', '_local')}
        o['visibleInCache'] = k_has_geometry(n)
        o['children'] = [clean(c) for c in n['children']]
        return o

    def k_has_geometry(n):
        return bool(n.get('draws')) or any(k_has_geometry(c) for c in n['children'])

    out_tree = {
        'assembly': os.path.splitext(ROOT_ASM)[0],
        'file': ROOT_ASM,
        'project': 'PASAMANOS BP3.ipj',
        'source': 'UFRxDoc (ocurrencias) + CacheGraphics/OGS (geometria y transformaciones)',
        'units': 'cm (unidad interna de Inventor)',
        'upAxis': 'Y (Inventor). Blender: rotacion +90 grados en X y escala 0.01',
        'counts': {'occurrences': len(index), 'parts': sum(1 for n in index.values() if n['type'] == 'part'),
                   'assemblies': sum(1 for n in index.values() if n['type'] == 'assembly'),
                   'partsWithGeometry': sum(1 for n in index.values() if n.get('draws')),
                   'uniqueMeshes': len(mesh_info),
                   'drawCalls': sum(len(v) for v in draws.values()),
                   'trianglesUnique': int(sum(m['triangles'] for m in mesh_info)),
                   'trianglesInstanced': int(sum(mesh_info[d['mesh'] - 1]['triangles'] for v in draws.values() for d in v))},
        'subassemblyConsistency': consistency,
        'components': [clean(n) for n in tree],
    }
    with open(os.path.join(META, 'assembly_tree.json'), 'w', encoding='utf-8') as fh:
        json.dump(out_tree, fh, indent=1, ensure_ascii=False)

    cmap = []
    for k, n in index.items():
        if n.get('draws'):
            cmap.append({'key': k, 'inventorName': n['name'], 'file': n['file'],
                         'exportedMeshes': sorted({'meshes/mesh_%04d.bin' % d['mesh'] for d in n['draws']}),
                         'blenderObject': None})
    with open(os.path.join(META, 'component_map.json'), 'w', encoding='utf-8') as fh:
        json.dump(cmap, fh, indent=1, ensure_ascii=False)
    log('assembly_tree.json y component_map.json escritos (%.1fs)' % (time.time() - t0))
    log('conteos: %s' % json.dumps(out_tree['counts']))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        log('ERROR FATAL\n' + traceback.format_exc())
        raise
    finally:
        with open(os.path.join(LOGS, 'cad_export.log'), 'a', encoding='utf-8') as fh:
            fh.write('\n'.join(_log) + '\n')
