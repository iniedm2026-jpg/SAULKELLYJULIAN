# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Validacion v3 con Bambu Studio CLI (02.08.02.61):
#  reopen: re-guardar cada 3MF; comparar pintura, geometria, rangos y ajustes; conservar el render propio de Bambu.
#  slice : laminar las piezas que caben; capas con rojo = tabla; rojo fuera de franja; otros colores dentro de franja;
#          vista laminada frente a lo previsto. El G-code es solo para validar y se borra.
import sys, os, json, subprocess, shutil, pickle, re, zipfile, collections
import numpy as np
sys.path.insert(0, 'scripts')
from validate_cli import compare_resaved
from produce3 import names, CACHE
from colormodel import RED_BANDS

BS = r'C:\Program Files\Bambu Studio\bambu-studio.exe'
OUT = os.path.abspath('valid3_tmp')
D = 'deliver3'
# El disco C: del equipo esta lleno: los temporales de Bambu Studio se redirigen a D: (no se toca nada en C:).
TMPD = os.path.abspath('tmp_bambu'); os.makedirs(TMPD, exist_ok=True)
ENV = dict(os.environ); ENV['TEMP'] = TMPD; ENV['TMP'] = TMPD


def ranges_xml(p):
    try:
        x = zipfile.ZipFile(p).read('Metadata/layer_config_ranges.xml').decode()
    except KeyError:
        return None
    return sorted((float(a), float(b), e) for a, b, e in re.findall(r'min_z="([^"]+)" max_z="([^"]+)">\s*<option opt_key="extruder">(\d+)', x))


def settings(p, keys=('top_color_penetration_layers', 'bottom_color_penetration_layers', 'mmu_segmented_region_max_width',
                      'enable_prime_tower', 'layer_height', 'initial_layer_print_height', 'filament_colour')):
    d = json.loads(zipfile.ZipFile(p).read('Metadata/project_settings.config').decode())
    return {k: d.get(k) for k in keys}


def stray(g):
    tool = 0; layer = -1; feat = ''; x = y = 0.0
    tot = collections.Counter(); red_out = collections.Counter(); other_in = collections.Counter(); red_in = collections.Counter()
    for line in open(g, errors='ignore'):
        c0 = line[0]
        if c0 == ';':
            if line.startswith('; CHANGE_LAYER'): layer += 1
            elif line.startswith('; FEATURE:'): feat = line[10:].strip()
            continue
        if c0 == 'T':
            t = line[1:].split()[0] if len(line) > 1 else ''
            if t.isdigit() and int(t) < 255: tool = int(t)
            continue
        if c0 == 'G' and line[1] in '0123':
            nx, ny, e = x, y, None
            for tk in line.split(';')[0].split()[1:]:
                try:
                    if tk[0] == 'X': nx = float(tk[1:])
                    elif tk[0] == 'Y': ny = float(tk[1:])
                    elif tk[0] == 'E': e = float(tk[1:])
                except ValueError:
                    pass
            if e and e > 0 and layer >= 0 and feat not in ('Flush', 'Prime tower', 'Custom'):
                d = float(np.hypot(nx - x, ny - y)); k = layer + 1
                inb = any(a <= 0.2 * k - 0.1 < b for a, b in RED_BANDS)
                tot[k] += d
                if tool == 1 and not inb: red_out[k] += d
                if tool != 1 and inb: other_in[k] += d
                if tool == 1 and inb: red_in[k] += d
            x, y = nx, ny
    band_layers = sorted(k for k in tot if any(a <= 0.2 * k - 0.1 < b for a, b in RED_BANDS))
    frac = [red_in[k] / tot[k] for k in band_layers if tot[k] > 0]
    return dict(n_layers=max(tot) if tot else 0, band_layers=band_layers,
                red_layers=sorted(k for k in red_in if red_in[k] > 0) + sorted(k for k in red_out if red_out[k] > 0),
                red_outside_mm=round(sum(red_out.values()), 2), other_inside_mm=round(sum(other_in.values()), 2),
                red_fraction_in_band_min=round(min(frac), 6) if frac else None,
                red_fraction_in_band_mean=round(float(np.mean(frac)), 6) if frac else None)


if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    if mode == 'reopen':
        res = {}
        os.makedirs('an/bambu_render', exist_ok=True)
        targets = [('%s/3MF_POR_PIEZA/%s.3mf' % (D, n), n) for n in names()] + [('%s/ENSAMBLAJE/MAQUETA_1906_ENSAMBLADA.3mf' % D, 'ENSAMBLAJE')]
        for path, n in targets:
            od = os.path.join(OUT, 'reopen'); os.makedirs(od, exist_ok=True)
            rp = os.path.join(od, n + '_resaved.3mf')
            r = subprocess.run([BS, '--outputdir', od, '--export-3mf', n + '_resaved.3mf', os.path.abspath(path)], capture_output=True, env=ENV)
            if r.returncode != 0 or not os.path.exists(rp):
                res[n] = dict(ok=False, code=r.returncode); print(n, 'FALLA', r.returncode, flush=True); continue
            cmp = compare_resaved(n, path, rp)
            ro, rr = ranges_xml(path), ranges_xml(rp)
            so, sr = settings(path), settings(rp)
            zf = zipfile.ZipFile(rp)
            for img in ('Metadata/plate_1.png', 'Metadata/top_1.png'):
                if img in zf.namelist():
                    open('an/bambu_render/%s_%s' % (n, os.path.basename(img)), 'wb').write(zf.read(img))
            ok = len(cmp) == (30 if n == 'ENSAMBLAJE' else 1) and all(c['ok'] for c in cmp) and ro == rr and ro is not None and so == sr
            res[n] = dict(ok=ok, objects=cmp, rangos_iguales=ro == rr, n_rangos=len(rr or []), ajustes_iguales=so == sr, ajustes=sr)
            print(n, 'ok' if ok else 'DIFERENCIA', 'rangos', ro == rr, len(rr or []), 'ajustes', so == sr,
                  'pintura difs', sum(c.get('paint_mismatch', 0) for c in cmp), 'max dev %.1e' % max(c.get('max_vertex_dev_mm', 0) for c in cmp), flush=True)
        json.dump(res, open('valid3_reopen.json', 'w'), indent=1)
    elif mode == 'slice':
        res = {}
        for n in names():
            rec = pickle.load(open('%s/%s.pkl' % (CACHE, n), 'rb'))
            if rec['margin'] < 0:
                res[n] = dict(sliced=False, reason='no cabe en 340x320 (exceso %.1f mm)' % -rec['margin']); print(n, 'no cabe', flush=True)
                json.dump(res, open('valid3_slice.json', 'w'), indent=1); continue
            od = os.path.join(OUT, 'slice_' + n); shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
            r = subprocess.run([BS, '--slice', '1', '--outputdir', od, os.path.abspath('%s/3MF_POR_PIEZA/%s.3mf' % (D, n))], capture_output=True, env=ENV)
            g = os.path.join(od, 'plate_1.gcode')
            if r.returncode != 0 or not os.path.exists(g):
                res[n] = dict(sliced=False, code=r.returncode); print(n, 'FALLA laminado', r.returncode, flush=True); continue
            out = dict(sliced=True)
            rj = json.load(open(os.path.join(od, 'result.json')))
            out['filaments_g'] = {f['id']: round(f['total_used_g'], 2) for f in rj['sliced_plates'][0]['filaments']}
            out.update(stray(g))
            exp = sorted(k for k in range(1, out['n_layers'] + 1) if any(a <= 0.2 * k - 0.1 < b for a, b in RED_BANDS))
            out['red_layers_expected'] = exp
            out['red_layers_match'] = out['red_layers'] == exp
            subprocess.run(['py', 'scripts/sliced_view.py', g], capture_output=True)
            subprocess.run(['py', 'scripts/compare_top.py', g, n], capture_output=True)
            if os.path.exists(g + '.cmp.json'):
                out['sliced_vs_intended'] = json.load(open(g + '.cmp.json'))
            if os.path.exists(g + '.top.png'):
                os.makedirs('an/sliced3', exist_ok=True); shutil.copy(g + '.top.png', 'an/sliced3/vista_laminada_%s.png' % n)
            os.remove(g)
            res[n] = out
            print(n, 'capas rojas = tabla:', out['red_layers_match'], 'rojo fuera %.1f mm' % out['red_outside_mm'], 'otros dentro %.1f mm' % out['other_inside_mm'],
                  'min frac rojo %.4f' % (out['red_fraction_in_band_min'] or -1), 'coincidencia', out.get('sliced_vs_intended', {}).get('agree'), flush=True)
            json.dump(res, open('valid3_slice.json', 'w'), indent=1)
