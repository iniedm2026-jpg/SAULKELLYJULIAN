# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Vista laminada: color de la extrusion mas alta por celda XY (lo que se ve desde arriba en la pieza impresa),
# comparado con el color previsto evaluado sobre la malla pintada. Solo validacion.
import sys, json
import numpy as np, cv2
sys.path.insert(0, 'scripts')


def top_colors(path, cell=0.25, bed=(340, 320)):
    nx, ny = int(bed[0] / cell) + 2, int(bed[1] / cell) + 2
    top_layer = np.full((ny, nx), -1, np.int32); top_tool = np.zeros((ny, nx), np.int8)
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
            if e and e > 0 and layer >= 0 and feat not in ('Flush', 'Prime tower', 'Custom'):
                L = max(1, int(np.hypot(nxv - x, nyv - y) / (cell * 0.5)))
                xs = np.linspace(x, nxv, L + 1); ys = np.linspace(y, nyv, L + 1)
                ix = np.clip((xs / cell).astype(int), 0, nx - 1); iy = np.clip((ys / cell).astype(int), 0, ny - 1)
                upd = layer >= top_layer[iy, ix]
                top_layer[iy[upd], ix[upd]] = layer; top_tool[iy[upd], ix[upd]] = tool
            x, y = nxv, nyv
    return top_layer, top_tool


if __name__ == '__main__':
    g = sys.argv[1]
    tl, tt = top_colors(g)
    np.savez_compressed(g + '.top.npz', layer=tl, tool=tt)
    pal = np.array([[0xC6, 0xE3, 0xF2], [0x1A, 0x00, 0xC6], [0xA8, 0x4E, 0x00], [0x3E, 0x8B, 0x2E]], np.uint8)
    img = np.full(tl.shape + (3,), 255, np.uint8)
    m = tl >= 0
    img[m] = pal[np.clip(tt[m], 0, 3)]
    cv2.imwrite(g + '.top.png', img[::-1])
    print('celdas impresas', int(m.sum()), {int(k + 1): int((tt[m] == k).sum()) for k in range(4)})
