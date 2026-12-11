"""Distribución en placas (convención de Bambu Studio) y transformaciones rígidas de cada pieza."""
import json
import math
import re
from pathlib import Path

import numpy as np

BED_X, BED_Y = 340.0, 320.0
PLATE_GAP = 1.0 / 5.0  # LOGICAL_PART_PLATE_GAP de Bambu Studio


def plate_cols(n):
    v = math.sqrt(n)
    r = round(v)
    return r + 1 if v > r else r


def plate_origin(i, n):
    cols = plate_cols(n)
    return np.array([(i % cols) * BED_X * (1 + PLATE_GAP), -(i // cols) * BED_Y * (1 + PLATE_GAP), 0.0])


def name_key(name):
    c, r = re.match(r"piece_c(\d+)_r(\d+)", name).groups()
    return int(c), int(r)


def load_layout(work):
    work = Path(work)
    plans = {p["name"]: p for p in json.load(open(work / "out/plan.json"))}
    match = {m["stl_match"]: m for m in json.load(open(work / "out/match.json"))}
    names = sorted(plans, key=name_key)
    items = []
    for i, n in enumerate(names):
        p, m = plans[n], match[n]
        a = math.radians(p["angle"])
        R = np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]])
        t_plate = np.array([p["ox"], p["oy"], -p["zmin_local"]])
        items.append(dict(name=n, plate=i, object_id=m["object_id"], model_path=m["model_path"], R=R,
                          t_plate=t_plate, angle=p["angle"], tower_xy=p["tower_xy"], tower_side=p["tower_side"],
                          stl_shift=np.array(m["shift"])))
    return items


def tmf_transform(R, t):
    """Matriz 3MF (vector fila): x' = x*m00 + y*m10 + z*m20 + m30."""
    m = [R[0, 0], R[1, 0], R[2, 0], R[0, 1], R[1, 1], R[2, 1], R[0, 2], R[1, 2], R[2, 2], t[0], t[1], t[2]]
    return " ".join(f"{x:.9g}" if abs(x) > 1e-12 else "0" for x in m)
