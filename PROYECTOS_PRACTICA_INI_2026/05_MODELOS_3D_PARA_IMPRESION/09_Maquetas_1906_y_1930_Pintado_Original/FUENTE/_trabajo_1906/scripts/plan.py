"""Fase 2/5: decide rotación (sólo eje Z) y posición de cada pieza en su placa.

Una pieza por placa (las piezas miden 220-290 x 283-356 mm y la placa H2S es 340 x 320 mm).
Criterios: cabe con margen; se prefiere el giro de 0/90/180/270 grados; se maximiza el hueco
cuadrado libre para la torre de purga.
"""
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib.path import Path as MPath

sys.path.insert(0, str(Path(__file__).parent))
from paint import load_model  # noqa: E402

WORK = Path(sys.argv[1])
BED_X, BED_Y = 340.0, 320.0
EDGE = 3.0        # margen pieza-borde de placa
CLEAR = 6.0       # separación pieza-torre (incluye borde/brim de la torre)
RES = 1.0         # resolución de la rejilla (mm)


def footprint_loops(v, t):
    tri = v[t]
    zmin = v[:, 2].min()
    base = np.all(np.abs(tri[:, :, 2] - zmin) < 2e-3, axis=1)
    edges = {}
    for a, b, c in t[base]:
        for e in ((a, b), (b, c), (c, a)):
            k = (min(e), max(e))
            edges[k] = edges.get(k, 0) + 1
    bnd = [k for k, n in edges.items() if n == 1]
    adj = {}
    for a, b in bnd:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    loops, seen = [], set()
    for start in adj:
        if start in seen:
            continue
        loop, prev, cur = [start], None, start
        seen.add(start)
        while True:
            nxt = [n for n in adj[cur] if n != prev and (n not in seen or (n == start and len(loop) > 2))]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            if cur == start:
                break
            loop.append(cur)
            seen.add(cur)
        loops.append(v[loop][:, :2])
    return loops, float(zmin)


def rasterize(loops, ang, ox, oy):
    """Máscara de ocupación en la rejilla de la placa para la huella girada `ang` y desplazada (ox, oy)."""
    a = np.radians(ang)
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    xs = np.arange(RES / 2, BED_X, RES)
    ys = np.arange(RES / 2, BED_Y, RES)
    gx, gy = np.meshgrid(xs, ys)
    pts = np.c_[gx.ravel(), gy.ravel()]
    mask = np.zeros(len(pts), bool)
    for lp in loops:
        p = lp @ R.T + [ox, oy]
        mask ^= MPath(p).contains_points(pts)  # XOR para huecos interiores
    return mask.reshape(gy.shape)


def dilate(mask, r):
    n = int(np.ceil(r / RES))
    out = mask.copy()
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            if dx * dx + dy * dy <= n * n:
                out |= np.roll(np.roll(mask, dy, 0), dx, 1) & _valid(mask.shape, dx, dy)
    return out


def _valid(shape, dx, dy):
    v = np.ones(shape, bool)
    if dy > 0: v[:dy, :] = False
    if dy < 0: v[dy:, :] = False
    if dx > 0: v[:, :dx] = False
    if dx < 0: v[:, dx:] = False
    return v


def max_free_square(occ):
    """Mayor cuadrado libre (DP). Devuelve lado en mm y esquina inferior-izquierda (x, y)."""
    I = np.zeros((occ.shape[0] + 1, occ.shape[1] + 1), np.int64)
    I[1:, 1:] = occ.astype(np.int64).cumsum(0).cumsum(1)

    def find(s):
        win = I[s:, s:] - I[:-s, s:] - I[s:, :-s] + I[:-s, :-s]
        idx = np.argwhere(win == 0)
        return idx[0] if len(idx) else None

    lo, hi, pos = 0, min(occ.shape), (0, 0)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        r = find(mid)
        if r is not None:
            lo, pos = mid, (int(r[1]), int(r[0]))
        else:
            hi = mid - 1
    return lo * RES, (pos[0] * RES, pos[1] * RES)


def hull_extent(loops, ang):
    a = np.radians(ang)
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    p = np.vstack(loops) @ R.T
    return p.min(0), p.max(0)


def main():
    match = json.load(open(WORK / "out/match.json"))
    plans = []
    for m in match:
        v, t, _ = load_model((WORK / "3mf_src" / m["model_path"].lstrip("/")).read_bytes())
        loops, zmin = footprint_loops(v, t)
        allc = []
        for ang in np.arange(0, 360, 0.25):
            lo, hi = hull_extent(loops, ang)
            w, h = hi - lo
            allc.append((float(ang), lo, hi, BED_X - w, BED_Y - h))
        axis = [c for c in allc if c[0] % 90 == 0 and min(c[3], c[4]) >= 2 * EDGE]
        if axis:
            cands = axis  # si cabe alineada a ejes, no se usan giros oblicuos
        else:
            top = max(min(c[3], c[4]) for c in allc)
            cands = [c for c in allc if min(c[3], c[4]) >= top - 0.01]
        best = None
        for ang, lo, hi, sx, sy in cands:
            ex, ey = min(EDGE, sx / 2), min(EDGE, sy / 2)
            # cuatro esquinas: pegar la pieza a cada esquina deja el hueco en la opuesta
            for fx in (0, 1):
                for fy in (0, 1):
                    ox = ex - lo[0] + fx * (sx - 2 * ex)
                    oy = ey - lo[1] + fy * (sy - 2 * ey)
                    occ = rasterize(loops, ang, ox, oy)
                    occ = dilate(occ, CLEAR)
                    edge = int(EDGE / RES)
                    occ[:edge, :] = occ[-edge:, :] = True
                    occ[:, :edge] = occ[:, -edge:] = True
                    side, pos = max_free_square(occ)
                    if best is None or side > best["tower_side"]:
                        best = dict(angle=ang, ox=float(ox), oy=float(oy), tower_side=float(side),
                                    tower_xy=[float(pos[0]), float(pos[1])],
                                    edge_margin=[float(ex), float(ey)], slack=[float(sx), float(sy)])
        best.update(name=m["stl_match"], object_id=m["object_id"], zmin_local=zmin, axis_aligned=bool(axis))
        plans.append(best)
        print(f'{best["name"]:<13} ang={best["angle"]:6.1f} hueco_torre={best["tower_side"]:5.1f} mm en {best["tower_xy"]} '
              f'margen_borde={best["edge_margin"]}')
    json.dump(plans, open(WORK / "out/plan.json", "w"), indent=1)


if __name__ == "__main__":
    main()
