# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Analiza un G-code de VALIDACION (no entregable): extrusiones por filamento y capa.
import sys, re, json
import numpy as np


def parse(path, grid=1.0, bed=(340, 320)):
    """Devuelve dict: layers [(z_top, layer_height)], y por filamento: set de capas, y mapas XY de primera/ultima capa."""
    tool = 0
    z = 0.0; lh = 0.0
    layer = -1
    x = y = 0.0
    e_abs = False
    feature = ''
    layers = []
    per = {}
    nx, ny = int(bed[0] / grid) + 1, int(bed[1] / grid) + 1
    with open(path, 'r', errors='ignore') as f:
        for line in f:
            if line.startswith(';'):
                if line.startswith('; CHANGE_LAYER'):
                    layer += 1
                elif line.startswith('; Z_HEIGHT:'):
                    z = float(line.split(':')[1]); layers.append([z, None])
                elif line.startswith('; LAYER_HEIGHT:'):
                    lh = float(line.split(':')[1]); layers[-1][1] = lh
                elif line.startswith('; FEATURE:'):
                    feature = line.split(':', 1)[1].strip()
                continue
            if line[0] == 'T':
                m = re.match(r'T(\d+)', line)
                if m and int(m.group(1)) < 255:
                    tool = int(m.group(1))
                continue
            if line.startswith('G1') or line.startswith('G0') or line.startswith('G2') or line.startswith('G3'):
                c = line.split(';')[0].split()
                nxv, nyv, ev = x, y, None
                for t in c[1:]:
                    try:
                        if t[0] == 'X': nxv = float(t[1:])
                        elif t[0] == 'Y': nyv = float(t[1:])
                        elif t[0] == 'E': ev = float(t[1:])
                    except ValueError:
                        pass
                if ev is not None and ev > 0 and layer >= 0 and feature not in ('Prime tower', 'Flush', 'Custom', 'Wipe tower'):
                    d = per.setdefault(tool, dict(layers=set(), first=np.full((ny, nx), 10 ** 6, np.int32),
                                                   last=np.full((ny, nx), -1, np.int32), count=np.zeros((ny, nx), np.int32)))
                    d['layers'].add(layer)
                    # muestrear segmento
                    L = max(1, int(np.hypot(nxv - x, nyv - y) / (grid * 0.5)))
                    xs = np.linspace(x, nxv, L + 1); ys = np.linspace(y, nyv, L + 1)
                    ix = np.clip((xs / grid).astype(int), 0, nx - 1); iy = np.clip((ys / grid).astype(int), 0, ny - 1)
                    d['first'][iy, ix] = np.minimum(d['first'][iy, ix], layer)
                    d['last'][iy, ix] = np.maximum(d['last'][iy, ix], layer)
                    d['count'][iy, ix] += 1
                x, y = nxv, nyv
    return layers, per


if __name__ == '__main__':
    layers, per = parse(sys.argv[1])
    zt = np.array([l[0] for l in layers])
    print('capas', len(layers), 'primera', layers[0], 'ultima', layers[-1])
    print('alturas de capa distintas', sorted(set(round(l[1], 4) for l in layers if l[1])))
    for t, d in sorted(per.items()):
        ls = sorted(d['layers'])
        # agrupar capas consecutivas
        runs = []
        for l in ls:
            if runs and l == runs[-1][1] + 1: runs[-1][1] = l
            else: runs.append([l, l])
        print('filamento', t + 1, 'capas usadas', len(ls), 'tramos (capa ini-fin -> z_bottom..z_top):',
              [(a + 1, b + 1, round(zt[a] - layers[a][1], 3), round(zt[b], 3)) for a, b in runs][:40])
