# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import json, sys, numpy as np
meta = json.load(open('clitest/splitN_meta.json'))


def yint(tri, z):
    pts = []
    for (y1, z1), (y2, z2) in zip(tri, tri[1:] + tri[:1]):
        if (z1 - z) * (z2 - z) <= 0 and z1 != z2:
            t = (z - z1) / (z2 - z1); pts.append(y1 + t * (y2 - y1))
    return (min(pts), max(pts)) if pts else None


tool = 0; layer = -1; zs = []; x = y = 0; feat = ''
red = {m[0]: {} for m in meta}
for line in open(sys.argv[1] if len(sys.argv) > 1 else 'clitest/out_splitN/plate_1.gcode', errors='ignore'):
    if line.startswith('; CHANGE_LAYER'): layer += 1; continue
    if line.startswith('; Z_HEIGHT:'): zs.append(float(line[11:])); continue
    if line.startswith('; FEATURE:'): feat = line[10:].strip(); continue
    if line[0] == 'T':
        t = line[1:].split()[0]
        if t.isdigit() and int(t) < 255: tool = int(t)
        continue
    if line[:2] in ('G1', 'G0'):
        nx, ny, e = x, y, None
        for tk in line.split(';')[0].split()[1:]:
            try:
                if tk[0] == 'X': nx = float(tk[1:])
                elif tk[0] == 'Y': ny = float(tk[1:])
                elif tk[0] == 'E': e = float(tk[1:])
            except ValueError: pass
        if e and e > 0 and tool == 1 and feat == 'Outer wall':
            for nm, (tx, ty, tz), _ in meta:
                if abs(nx - (tx + 10)) < 0.6 and abs(x - (tx + 10)) < 0.6 and abs(ny - ty) < 11:
                    red[nm].setdefault(layer, []).extend([y - ty, ny - ty])
        x, y = nx, ny
allok = True
for nm, _, pred in meta:
    pred = [tuple(p) for p in pred]
    errs = []; miss = 0
    for Lr in range(len(zs)):
        z = zs[Lr] - 0.1; p = yint(pred, z); obs = red[nm].get(Lr)
        if p and p[1] - p[0] > 0.8:
            if obs: errs.append(max(abs(min(obs) - p[0]), abs(max(obs) - p[1])))
            else: miss += 1
    extra = sum(1 for Lr in red[nm] if not (lambda p: (p and p[1] - p[0] > 0.3))(yint(pred, zs[Lr] - 0.1)))
    med = np.median(errs) if errs else 99
    ok = med < 0.8 and miss <= 2 and extra <= 2
    allok &= ok
    print('%-14s capas %3d  error mediano %.2f  max %.2f  previstas sin rojo %d  rojo no previsto %d  %s' % (nm, len(red[nm]), med, max(errs) if errs else -1, miss, extra, 'OK' if ok else 'FALLA'))
print('TODAS OK' if allok else 'HAY FALLAS')
