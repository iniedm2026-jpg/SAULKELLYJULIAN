# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Validacion con Bambu Studio CLI: (1) re-guardar cada 3MF y comparar pintura/geometria; (2) laminar piezas que caben
# y medir espesor del rojo y vista laminada. El G-code se usa solo para validar y se borra; no es entregable.
import sys, os, json, subprocess, glob, pickle, shutil
import numpy as np
sys.path.insert(0, 'scripts')
from write3mf import read_project
from produce import names

BS = r'C:\Program Files\Bambu Studio\bambu-studio.exe'
OUT = 'valid_tmp'


def world_tris(path):
    objs, items, comps, nm, z = read_project(path)
    byid = {o['id']: o for o in objs}
    res = []
    for oid, M in items:
        # componente -> objeto malla (en linea o en 3D/Objects)
        c = [cc for cc in comps if int(cc[0]) == oid]
        from write3mf import parse_tr12
        for cid, pth, mid, tr in c:
            C = parse_tr12(tr)
            o = [x for x in objs if x['id'] == int(mid) and ((pth and x['file'].endswith(pth.lstrip('/'))) or (not pth))][0]
            T = M @ C
            V = (T[:3, :3] @ o['V'].T).T + T[:3, 3]
            res.append((nm.get(oid, str(oid)), V[o['F']], o['paint']))
    return res


def compare_resaved(name, orig, resaved):
    a = world_tris(orig); b = world_tris(resaved)
    out = []
    for (na, ta, pa), (nb, tb, pb) in zip(a, b):
        if len(ta) != len(tb):
            out.append(dict(name=na, ok=False, reason='face count %d vs %d' % (len(ta), len(tb)))); continue
        # emparejar triangulos por centroide redondeado (Bambu puede reordenar vertices pero conserva caras)
        ka = np.round(ta.mean(1), 3); kb = np.round(tb.mean(1), 3)
        ia = np.lexsort(ka.T[::-1]); ib = np.lexsort(kb.T[::-1])
        same_order = np.allclose(ta, tb, atol=1e-3)
        if same_order:
            dmax = float(np.abs(ta - tb).max()); pm = sum(1 for x, y in zip(pa, pb) if x != y)
        else:
            dmax = float(np.abs(np.sort(ta[ia], 1) - np.sort(tb[ib], 1)).max())
            pm = sum(1 for x, y in zip([pa[i] for i in ia], [pb[i] for i in ib]) if x != y)
        out.append(dict(name=na, ok=(pm == 0 and dmax < 1e-3), faces=int(len(ta)), max_vertex_dev_mm=dmax,
                        paint_mismatch=int(pm), painted=int(sum(1 for x in pa if x)), same_order=bool(same_order)))
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    mode = sys.argv[1]
    results = {}
    if mode == 'reopen':
        targets = [('deliver/3MF_POR_PIEZA/%s.3mf' % n, n) for n in names()] + [('deliver/ENSAMBLAJE/MAQUETA_1906_ENSAMBLADA.3mf', 'ENSAMBLAJE')]
        for path, n in targets:
            od = os.path.abspath(os.path.join(OUT, 'reopen'))
            os.makedirs(od, exist_ok=True)
            r = subprocess.run([BS, '--outputdir', od, '--export-3mf', n + '_resaved.3mf', os.path.abspath(path)], capture_output=True)
            rp = os.path.join(od, n + '_resaved.3mf')
            if r.returncode != 0 or not os.path.exists(rp):
                results[n] = dict(ok=False, code=r.returncode); print(n, 'FAIL', r.returncode, flush=True); continue
            cmp = compare_resaved(n, path, rp)
            import zipfile as _z
            def _rng(p):
                try: return _z.ZipFile(p).read('Metadata/layer_config_ranges.xml').decode()
                except KeyError: return None
            import re as _re
            ro_, rr_ = _rng(path), _rng(rp)
            norm = lambda x: sorted(_re.findall(r'min_z="([^"]+)" max_z="([^"]+)">\s*<option opt_key="extruder">(\d+)', x or ''))
            rng_ok = ro_ is not None and rr_ is not None and [(float(a), float(b), e) for a, b, e in norm(ro_)] == [(float(a), float(b), e) for a, b, e in norm(rr_)]
            results[n] = dict(code=r.returncode, objects=cmp, rangos_conservados=rng_ok, n_rangos=len(norm(rr_)),
                              ok=all(c['ok'] for c in cmp) and len(cmp) > 0 and rng_ok)
            print(n, 'ok' if results[n]['ok'] else 'MISMATCH', 'rangos', results[n]['rangos_conservados'], results[n]['n_rangos'], [(c.get('max_vertex_dev_mm'), c.get('paint_mismatch')) for c in cmp][:2], flush=True)
        json.dump(results, open('deliver_valid_reopen.json', 'w'), indent=1)
    elif mode == 'slice':
        import subprocess as sp
        for n in names():
            rec = pickle.load(open('cache/%s.pkl' % n, 'rb'))
            if rec['margin'] < 0:
                results[n] = dict(sliced=False, reason='no cabe en 340x320 (margen %.1f mm)' % rec['margin']); print(n, 'no cabe', flush=True); continue
            od = os.path.abspath(os.path.join(OUT, 'slice_' + n))
            shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
            r = sp.run([BS, '--slice', '1', '--outputdir', od, os.path.abspath('deliver/3MF_POR_PIEZA/%s.3mf' % n)], capture_output=True)
            g = os.path.join(od, 'plate_1.gcode')
            if r.returncode != 0 or not os.path.exists(g):
                results[n] = dict(sliced=False, code=r.returncode); print(n, 'slice FAIL', r.returncode, flush=True); continue
            res = dict(sliced=True, code=0)
            rj = json.load(open(os.path.join(od, 'result.json')))
            res['filaments_g'] = {f['id']: round(f['total_used_g'], 2) for f in rj['sliced_plates'][0]['filaments']}
            res['layer_height'] = rj.get('layer_height')
            sp.run(['py', 'scripts/layer_fraction.py', g, g + '.frac.json'], capture_output=True)
            sp.run(['py', 'scripts/sliced_view.py', g], capture_output=True)
            sp.run(['py', 'scripts/compare_top.py', g, n], capture_output=True)
            sp.run(['py', 'scripts/gcode_layers.py', g, g + '.layers.json'], capture_output=True)
            for suf, key in (('.frac.json', 'layer_fraction'), ('.cmp.json', 'sliced_vs_intended'), ('.layers.json', 'layers')):
                if os.path.exists(g + suf):
                    res[key] = json.load(open(g + suf))
            if 'layers' in res:
                res['layers'] = {k: v for k, v in res['layers'].items() if k != 'z_top'} | {'n_layers': res['layers']['layers']}
            # vista laminada como imagen de evidencia
            if os.path.exists(g + '.top.png'):
                shutil.copy(g + '.top.png', 'an/sliced_views_%s.png' % n)
            os.remove(g)   # el G-code no se conserva ni se entrega
            results[n] = res
            # capas rojas esperadas por la tabla maestra (capa k cubre [0.2(k-1), 0.2k]) limitadas a la altura de la pieza
            from colormodel import RED_BANDS
            nl = res['layers']['n_layers']
            exp = sorted({k for a, b in RED_BANDS for k in range(1, nl + 1) if a <= 0.2 * k - 0.1 < b})
            fr = res.get('layer_fraction', {})
            got = sorted(int(k) for k, v in fr.items() if v.get('F2', 0) > 0)
            share = [fr[str(k)].get('F2', 0) for k in exp if str(k) in fr]
            res['rojo_capas_esperadas'] = exp; res['rojo_capas_laminadas'] = got
            res['rojo_capas_coinciden'] = exp == got
            res['rojo_fraccion_min_en_capa'] = round(min(share), 4) if share else None
            res['rojo_fraccion_media_en_capa'] = round(float(np.mean(share)), 4) if share else None
            res.pop('layer_fraction', None)
            json.dump(results | {n: res}, open('deliver_valid_slice.json', 'w'), indent=1)
            print(n, 'capas rojas coinciden', res['rojo_capas_coinciden'], 'min frac', res['rojo_fraccion_min_en_capa'], 'agree', res.get('sliced_vs_intended', {}).get('agree'), flush=True)
            json.dump(results, open('deliver_valid_slice.json', 'w'), indent=1)
