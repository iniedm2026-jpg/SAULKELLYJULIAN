"""Analiza base de impresión y encaje en placa (rotación sólo en Z) de cada STL."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from analyze import read_stl  # noqa: E402

WORK = Path(sys.argv[1])
BED_X, BED_Y = float(sys.argv[2]), float(sys.argv[3])
MARGIN = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0


def convex_hull(pts):
    pts = np.unique(np.round(pts, 4), axis=0)
    pts = pts[np.lexsort((pts[:, 1], pts[:, 0]))]

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(tuple(p))
    for p in pts[::-1]:
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(tuple(p))
    return np.array(lower[:-1] + upper[:-1])


def main():
    out = {}
    for p in sorted((WORK / "zip_in").glob("*.stl")):
        tri = read_stl(p)
        pts = tri.reshape(-1, 3)
        zmin = pts[:, 2].min()
        e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
        cr = np.cross(e1, e2)
        area = np.linalg.norm(cr, axis=1) / 2
        nz = cr[:, 2] / np.maximum(np.linalg.norm(cr, axis=1), 1e-12)
        on_base = np.all(np.abs(tri[:, :, 2] - zmin) < 1e-3, axis=1)
        base_area = area[on_base & (nz < -0.999)].sum()
        down_area = area[nz < -0.01].sum()
        foot_area = np.abs(cr[:, 2]).sum() / 4  # área proyectada (superficie cerrada => mitad del total)
        hull = convex_hull(pts[:, :2])
        best = None
        for ang in np.arange(0, 180, 0.25):
            a = np.radians(ang)
            r = hull @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
            w, h = r.max(0) - r.min(0)
            slack = min(BED_X - MARGIN - w, BED_Y - MARGIN - h)
            if best is None or slack > best[0]:
                best = (slack, ang, w, h)
        out[p.stem] = dict(zmin=float(zmin), base_area=float(base_area), down_area=float(down_area),
                           foot_area=float(foot_area), best_slack=float(best[0]), best_angle=float(best[1]),
                           rot_w=float(best[2]), rot_h=float(best[3]))
        print(f"{p.stem:<13} base_plana={base_area:9.0f} mm2  huella={foot_area:9.0f}  caras_abajo={down_area:9.0f}  "
              f"mejor_ang={best[1]:6.2f}  w={best[2]:7.2f} h={best[3]:7.2f}  holgura={best[0]:7.2f}")
    json.dump(out, open(WORK / "out/fit.json", "w"), indent=1)


if __name__ == "__main__":
    main()
