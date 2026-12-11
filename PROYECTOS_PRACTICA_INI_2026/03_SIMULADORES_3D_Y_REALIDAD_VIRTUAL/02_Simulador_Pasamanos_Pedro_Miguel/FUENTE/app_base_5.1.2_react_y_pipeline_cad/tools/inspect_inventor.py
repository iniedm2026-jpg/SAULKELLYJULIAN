# -*- coding: utf-8 -*-
"""
inspect_inventor.py - FASE 2/3: inventario de archivos y deteccion del ensamblaje raiz.

Autodesk Inventor NO esta instalado en esta estacion (sin COM "Inventor.Application"),
por lo que los archivos se leen directamente como contenedores OLE2 (ver inv_ole.py).

Salidas:
  03_metadata/files_inventory.json
  03_metadata/reference_graph.json
  08_logs/inventor.log
"""
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from inv_ole import InventorFile  # noqa: E402

ORIG = os.path.join(ROOT, '00_original', 'Saul')
META = os.path.join(ROOT, '03_metadata')
LOGS = os.path.join(ROOT, '08_logs')

EXT = {'.ipj': 'projects', '.iam': 'assemblies', '.ipt': 'parts', '.idw': 'drawings',
       '.ipn': 'presentations', '.dwg': 'dwg'}

log_lines = []


def log(msg):
    line = '%s %s' % (time.strftime('%H:%M:%S'), msg)
    log_lines.append(line)
    print(line)


def main():
    inv = {k: [] for k in ('projects', 'assemblies', 'parts', 'drawings', 'presentations', 'dwg')}
    for dp, dn, fn in os.walk(ORIG):
        rel_dir = os.path.relpath(dp, ORIG)
        # Design Data / Templates / OldVersions son bibliotecas o historicos, no modelo
        top = rel_dir.split(os.sep)[0]
        for f in fn:
            ext = os.path.splitext(f)[1].lower()
            if ext in EXT:
                rel = os.path.normpath(os.path.join(rel_dir, f)).replace('\\', '/')
                inv[EXT[ext]].append({
                    'file': rel,
                    'size': os.path.getsize(os.path.join(dp, f)),
                    'library': top in ('Design Data', 'Templates', 'OldVersions'),
                })
    for k in inv:
        inv[k].sort(key=lambda x: x['file'].lower())
    with open(os.path.join(META, 'files_inventory.json'), 'w', encoding='utf-8') as fh:
        json.dump(inv, fh, indent=2, ensure_ascii=False)
    log('inventario: ' + ', '.join('%s=%d' % (k, len(v)) for k, v in inv.items()))

    # ---------------- grafo de referencias entre ensamblajes ----------------
    graph = {}
    for a in inv['assemblies']:
        if a['library']:
            continue
        path = os.path.join(ORIG, a['file'])
        try:
            f = InventorFile(path)
            refs = f.referenced_files()
            entries = f.browser_entries()
            occ = [n for n, t in entries if t in ('AmAssmInstEntry', 'AmPartInstEntry') and n]
            cons = {}
            for n, t in entries:
                if t not in ('AmAssmInstEntry', 'AmPartInstEntry'):
                    cons[t] = cons.get(t, 0) + 1
            has_ogs = f.exists('CacheGraphics/OGSCache/OGS/DefaultScene/streams')
            f.close()
            graph[a['file']] = {'references': refs, 'occurrences': len(occ),
                                'constraint_entries': cons, 'ogs_cache': has_ogs}
        except Exception as e:  # registrar y seguir
            log('ERROR leyendo %s: %s' % (a['file'], e))
            log(traceback.format_exc())
    referenced = set()
    for k, v in graph.items():
        for r in v['references']:
            referenced.add(os.path.basename(r).lower())
    roots = [k for k in graph if os.path.basename(k).lower() not in referenced]

    def count_leaves(asm, seen=()):
        n = 0
        for r in graph.get(asm, {}).get('references', []):
            key = next((k for k in graph if os.path.basename(k).lower() == os.path.basename(r).lower()), None)
            if key and key not in seen:
                n += 1 + count_leaves(key, seen + (key,))
            else:
                n += 1
        return n

    ranking = sorted(roots, key=lambda k: (-count_leaves(k), k))
    out = {'assemblies': graph, 'root_candidates': [
        {'file': k, 'direct_refs': len(graph[k]['references']), 'transitive_refs': count_leaves(k),
         'occurrences': graph[k]['occurrences'], 'ogs_cache': graph[k]['ogs_cache'],
         'constraints': graph[k]['constraint_entries']} for k in ranking]}
    with open(os.path.join(META, 'reference_graph.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    for c in out['root_candidates'][:12]:
        log('raiz candidata: %-45s refs=%3d trans=%4d occ=%3d ogs=%s cons=%s' % (
            c['file'], c['direct_refs'], c['transitive_refs'], c['occurrences'], c['ogs_cache'], c['constraints']))
    with open(os.path.join(LOGS, 'inventor.log'), 'a', encoding='utf-8') as fh:
        fh.write('\n'.join(log_lines) + '\n')


if __name__ == '__main__':
    main()
