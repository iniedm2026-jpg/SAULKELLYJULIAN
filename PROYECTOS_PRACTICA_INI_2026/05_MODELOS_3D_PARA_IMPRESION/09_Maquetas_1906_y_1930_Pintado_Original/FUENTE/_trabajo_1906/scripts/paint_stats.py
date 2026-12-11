"""Estadística de pintado por objeto: área por filamento (estado) y consumo exacto de la cadena."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from paint import leaf_states_area, load_model  # noqa: E402


def stats_for(model_bytes):
    v, t, paints = load_model(model_bytes)
    tri = v[t]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    acc = {}
    nibbles = 0
    painted = 0
    for i, code in enumerate(paints):
        if code is None:
            acc[0] = acc.get(0, 0.0) + area[i]
            continue
        painted += 1
        nibbles += len(code)
        for st, f in leaf_states_area(code).items():
            acc[st] = acc.get(st, 0.0) + f * area[i]
    return dict(triangles=len(t), painted=painted, nibbles=nibbles,
                area_by_state={int(k): round(float(x), 3) for k, x in sorted(acc.items())})


if __name__ == "__main__":
    root = Path(sys.argv[1])
    res = {}
    for p in sorted((root / "3D/Objects").glob("object_*.model"), key=lambda p: int(p.stem.split("_")[1])):
        res[p.name] = stats_for(p.read_bytes())
        print(p.name, res[p.name])
    json.dump(res, open(sys.argv[2], "w"), indent=1)
