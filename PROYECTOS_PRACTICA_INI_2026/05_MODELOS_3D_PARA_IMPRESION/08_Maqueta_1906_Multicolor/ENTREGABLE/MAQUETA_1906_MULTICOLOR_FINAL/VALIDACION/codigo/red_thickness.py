# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Mide, en el G-code de validacion, el espesor vertical del filamento indicado por celda XY.
import sys, json
import numpy as np


def columns(path, tool_sel=1, cell=1.0, outer_only=False, bed=(340, 320)):
    nx, ny = int(bed[0] / cell) + 2, int(bed[1] / cell) + 2
    first = np.full((ny, nx), 10 ** 6, np.int32); last = np.full((ny, nx), -1, np.int32)
    cnt = np.zeros((ny, nx, 400), np.bool_)
    tool = 0; layer = -1; feat = ''; x = y = 0.0
    for line in open(path, errors='ignore'):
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
            nxv, nyv, e = x, y, None
            for tk in line.split(';')[0].split()[1:]:
                try:
                    if tk[0] == 'X': nxv = float(tk[1:])
                    elif tk[0] == 'Y': nyv = float(tk[1:])
                    elif tk[0] == 'E': e = float(tk[1:])
                except ValueError:
                    pass
            if (tool == tool_sel and e and e > 0 and layer >= 0 and feat not in ('Flush', 'Prime tower', 'Custom')
                    and (not outer_only or feat == 'Outer wall')):
                L = max(1, int(np.hypot(nxv - x, nyv - y) / (cell * 0.5)))
                xs = np.linspace(x, nxv, L + 1); ys = np.linspace(y, nyv, L + 1)
                ix = (xs / cell).astype(int); iy = (ys / cell).astype(int)
                cnt[iy, ix, layer] = True
            x, y = nxv, nyv
    return cnt


def stats(cnt, lh=0.2):
    occ = cnt.any(2)
    th = []
    for iy, ix in zip(*np.where(occ)):
        ls = np.where(cnt[iy, ix])[0]
        # longest contiguous run of layers in this column
        best = run = 1
        for a, b in zip(ls[:-1], ls[1:]):
            run = run + 1 if b == a + 1 else 1
            best = max(best, run)
        th.append(best * lh)
    th = np.array(th)
    return th


if __name__ == '__main__':
    cnt = columns(sys.argv[1], tool_sel=int(sys.argv[2]) if len(sys.argv) > 2 else 1,
                  outer_only=len(sys.argv) > 3 and sys.argv[3] == 'outer')
    th = stats(cnt)
    print('celdas', len(th), 'espesor (mm) p50 %.2f p90 %.2f p99 %.2f max %.2f' % tuple(np.percentile(th, [50, 90, 99]).tolist() + [th.max()]))
    vals, counts = np.unique(np.round(th, 2), return_counts=True)
    print(dict(zip(vals.tolist(), counts.tolist())))
