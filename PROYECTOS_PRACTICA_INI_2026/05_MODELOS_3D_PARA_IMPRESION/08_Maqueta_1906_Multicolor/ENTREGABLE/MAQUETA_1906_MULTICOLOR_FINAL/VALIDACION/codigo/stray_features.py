# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Para cada capa fuera de franja con rojo: longitud roja por tipo de extrusion (visible = 'Outer wall' / 'Top surface').
import sys, json, collections, numpy as np
from colormodel import RED_BANDS
g = sys.argv[1]
tool = 0; layer = -1; feat = ''; x = y = 0.0
acc = collections.defaultdict(lambda: collections.Counter())
tot = collections.Counter()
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
            except ValueError: pass
        if e and e > 0 and layer >= 0 and feat not in ('Flush', 'Prime tower', 'Custom'):
            d = np.hypot(nx - x, ny - y); tot[layer] += d
            k = layer + 1
            inband = any(a <= 0.2 * k - 0.1 < b for a, b in RED_BANDS)
            if (tool == 1 and not inband) or (tool != 1 and inband):
                acc[k][('F%d' % (tool + 1), feat)] += d
        x, y = nx, ny
vis = 0.0; hid = 0.0
for k in sorted(acc):
    for (f, ft), d in acc[k].items():
        if ft in ('Outer wall', 'Top surface', 'Ironing'): vis += d
        else: hid += d
print('longitud de extrusion fuera de su sitio: visible (pared exterior/superficie superior) %.1f mm, interior %.1f mm' % (vis, hid))
for k in sorted(acc):
    print(k, {('%s|%s' % kk): round(v, 1) for kk, v in acc[k].most_common(6)})
