"""Fase 1: relaciona geométricamente cada objeto del 3MF ensamblado con su STL original."""
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np

WORK = Path(sys.argv[1])
ZIP_DIR = WORK / "zip_in"
TMF_DIR = WORK / "3mf_in"

VERT_RE = re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"\s*/>')
TRI_RE = re.compile(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^/]*)/>')


def read_stl(path):
    data = path.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    if 84 + 50 * n != len(data):
        raise ValueError(f"{path.name}: STL no binario o truncado")
    rec = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n, offset=84)
    return rec["v"].astype(np.float64)  # (n,3,3)


def read_model(path):
    data = path.read_bytes()
    verts = np.array([[float(a), float(b), float(c)] for a, b, c in VERT_RE.findall(data)])
    tris, painted = [], 0
    for m in TRI_RE.finditer(data):
        tris.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
        if b"paint_color" in m.group(4):
            painted += 1
    return verts, np.array(tris), painted


def tri_key(tris_xyz, decimals=3):
    """Huella de un triángulo independiente del orden de vértices."""
    t = np.round(tris_xyz, decimals)
    keys = []
    for tri in t:
        keys.append(tuple(sorted(tuple(p) for p in tri)))
    return keys


def main():
    stls = {}
    for p in sorted(ZIP_DIR.glob("*.stl")):
        stls[p.stem] = read_stl(p)

    root = (TMF_DIR / "3D/3dmodel.model").read_text(encoding="utf-8")
    comp = dict(re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)"', root))
    build = {m[0]: [float(x) for x in m[1].split()] for m in re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', root)}
    settings = (TMF_DIR / "Metadata/model_settings.config").read_text(encoding="utf-8")
    names = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"', settings))
    offsets = {}
    for oid, block in re.findall(r'<object id="(\d+)">(.*?)</object>', settings, re.S):
        o = [float(re.search(rf'source_offset_{a}" value="([^"]+)"', block).group(1)) for a in "xyz"]
        offsets[oid] = np.array(o)

    models = {}
    for oid, path in comp.items():
        v, t, painted = read_model(TMF_DIR / path.lstrip("/"))
        models[oid] = dict(path=path, v=v, t=t, painted=painted)

    # Firmas: nº de triángulos y dimensiones de la caja envolvente
    def sig_stl(tri):
        pts = tri.reshape(-1, 3)
        return len(tri), pts.max(0) - pts.min(0), pts.min(0)

    def sig_model(m):
        return len(m["t"]), m["v"].max(0) - m["v"].min(0), m["v"].min(0)

    results = []
    for oid, m in sorted(models.items(), key=lambda kv: int(kv[0])):
        nm, dm, mn_m = sig_model(m)
        mesh_tris = m["v"][m["t"]]
        cands = []
        for name, tri in stls.items():
            ns, ds, mn_s = sig_stl(tri)
            score = abs(ns - nm) * 1.0 + np.abs(ds - dm).sum()
            cands.append((score, name))
        cands.sort()
        best_score, best = cands[0]
        second = cands[1]
        tri = stls[best]
        # traslación que lleva malla del 3MF -> STL
        shift = sig_stl(tri)[2] - mn_m
        # comparación exacta triángulo a triángulo (como conjunto)
        ks = set(tri_key(tri))
        km = tri_key(mesh_tris + shift)
        matched = sum(1 for k in km if k in ks)
        # distancia máxima de vértices tras la traslación (por orden de triángulos, si coincide)
        same_order = len(tri) == len(mesh_tris)
        maxdev = None
        if same_order:
            a = np.sort(np.round(mesh_tris + shift, 4).reshape(len(tri), -1), axis=0)
            maxdev = float(np.abs((mesh_tris + shift) - tri).max())
        results.append(dict(
            object_id=oid, model_path=m["path"], name_in_3mf=names.get(oid), stl_match=best,
            score=round(float(best_score), 6), second=second[1], second_score=round(float(second[0]), 3),
            faces_3mf=int(nm), faces_stl=int(len(tri)), painted_tris=m["painted"],
            dims_3mf=[round(float(x), 4) for x in dm], dims_stl=[round(float(x), 4) for x in sig_stl(tri)[1]],
            shift=[round(float(x), 5) for x in shift], source_offset=[float(x) for x in offsets[oid]],
            tris_matched=matched, ordered_maxdev=maxdev, build=build[oid],
        ))
    json.dump(results, open(WORK / "out/match.json", "w"), indent=1)
    for r in results:
        print(f'{r["object_id"]:>3} {r["model_path"]:<28} name={r["name_in_3mf"]:<13} stl={r["stl_match"]:<13} '
              f'score={r["score"]:<9} 2nd={r["second"]}({r["second_score"]}) faces={r["faces_3mf"]}/{r["faces_stl"]} '
              f'match={r["tris_matched"]} ordDev={r["ordered_maxdev"]} painted={r["painted_tris"]} dims={r["dims_stl"]} '
              f'shift={r["shift"]} off={r["source_offset"]}')


if __name__ == "__main__":
    main()
