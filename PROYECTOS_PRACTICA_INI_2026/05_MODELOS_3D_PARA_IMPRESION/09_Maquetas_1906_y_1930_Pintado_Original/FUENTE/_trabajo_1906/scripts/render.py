"""Vista previa: render ortogonal cenital de las piezas con el pintado real decodificado."""
import numpy as np
from matplotlib.collections import PolyCollection

from paint import _split, load_model

COLORS = {0: "#EED39D", 1: "#EED39D", 2: "#E10000", 3: "#0086D6", 4: "#276943", 5: "#004188", 6: "#04D5EC"}
RGB = {k: np.array([int(v[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for k, v in COLORS.items()}
LIGHT = np.array([-0.45, 0.55, 0.70])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def _hist(nibbles, pos, area, acc):
    n = nibbles[pos]
    pos += 1
    sides = n & 3
    if sides == 0:
        st = n >> 2
        if st == 3:
            st = nibbles[pos] + 3
            pos += 1
        acc[st] = acc.get(st, 0.0) + area
        return pos
    fr = {1: [0.5, 0.5], 2: [0.5, 0.25, 0.25], 3: [0.25] * 4}[sides]
    for i in range(len(fr) - 1, -1, -1):
        pos = _hist(nibbles, pos, area * fr[i], acc)
    return pos


def _leaves(nibbles, pos, a, b, c, thr2, out):
    if max(((a - b) ** 2).sum(), ((b - c) ** 2).sum(), ((c - a) ** 2).sum()) < thr2:
        acc = {}
        pos = _hist(nibbles, pos, 1.0, acc)
        out.append((a, b, c, max(acc, key=acc.get)))
        return pos
    n = nibbles[pos]
    pos += 1
    sides = n & 3
    if sides == 0:
        st = n >> 2
        if st == 3:
            st = nibbles[pos] + 3
            pos += 1
        out.append((a, b, c, st))
        return pos
    kids = _split(a, b, c, sides, n >> 2)
    for i in range(len(kids) - 1, -1, -1):
        pos = _leaves(nibbles, pos, *kids[i], thr2, out)
    return pos


def piece_polys(model_bytes, R, t, leaf_mm=0.8):
    """Triángulos visibles desde arriba ya transformados (R 3x3, t 3) con su color sombreado."""
    v, tris, paints = load_model(model_bytes)
    w = v @ R.T + t
    T = w[tris]
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    up = nrm[:, 2] > 0.02
    polys, cols, zs = [], [], []
    thr2 = leaf_mm ** 2
    for i in np.nonzero(up)[0]:
        shade = 0.35 + 0.65 * max(0.0, float(nrm[i] @ LIGHT))
        code = paints[i]
        if code is None:
            polys.append(T[i, :, :2]); cols.append(RGB[0] * shade); zs.append(T[i, :, 2].mean())
            continue
        nib = [int(ch, 16) for ch in reversed(code.decode())]
        out = []
        _leaves(nib, 0, T[i, 0], T[i, 1], T[i, 2], thr2, out)
        for a, b, c, st in out:
            polys.append(np.array([a[:2], b[:2], c[:2]]))
            cols.append(RGB.get(st, RGB[0]) * shade)
            zs.append((a[2] + b[2] + c[2]) / 3)
    order = np.argsort(zs)
    return np.array(polys)[order], np.clip(np.array(cols)[order], 0, 1)


def draw(ax, polys, cols):
    pc = PolyCollection(polys, facecolors=cols, edgecolors=cols, linewidths=0.15, antialiased=False)
    ax.add_collection(pc)
