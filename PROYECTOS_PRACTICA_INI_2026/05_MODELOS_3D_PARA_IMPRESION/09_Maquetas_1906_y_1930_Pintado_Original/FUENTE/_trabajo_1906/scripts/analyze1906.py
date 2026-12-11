"""Fase 1-2 (1906): correspondencia exacta triángulo a triángulo entre los 32 objetos del 3MF y los 30 STL."""
import json
import pickle
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from analyze import read_stl  # noqa: E402
from mesh1906 import load_model_full  # noqa: E402

WORK = Path(sys.argv[1])
TOL = 2e-3


def stl_index(tri):
    pts = tri.reshape(-1, 3)
    uniq, inv = np.unique(pts, axis=0, return_inverse=True)
    faces = inv.reshape(-1, 3)
    return uniq, faces


def map_vertices(src, uniq, lut):
    """Vértice de malla -> índice de vértice único del STL (o -1)."""
    out = np.full(len(src), -1)
    keys = np.round(src, 3)
    miss = []
    for i, k in enumerate(map(tuple, keys)):
        j = lut.get(k)
        if j is not None and np.abs(uniq[j] - src[i]).max() < TOL:
            out[i] = j
        else:
            miss.append(i)
    if miss:
        for i in miss:
            d = np.abs(uniq - src[i]).max(1)
            j = int(d.argmin())
            if d[j] < TOL:
                out[i] = j
    return out


def _frac(world, t, n, stls_idx, sample=None):
    uniq, faces, lut = stls_idx[n]
    w = world if sample is None else world[sample]
    return (map_vertices(w + t, uniq, lut) >= 0).mean()


def find_translation(world, stls_idx, names_order, known_shifts):
    """Busca STL y traslación: 1) desplazamientos ya hallados en otras piezas, 2) alineación de cajas."""
    sample = np.linspace(0, len(world) - 1, min(len(world), 200)).astype(int)
    best = None
    tries = []
    for n in names_order:
        uniq = stls_idx[n][0]
        for t in known_shifts:
            tries.append((n, t))
        tries.append((n, uniq.min(0) - world.min(0)))
    for n, t in tries:
        f = _frac(world, t, n, stls_idx, sample)
        if f > 0.99:
            uniq = stls_idx[n][0]
            mv = map_vertices(world + t, uniq, stls_idx[n][2])
            ok = mv >= 0
            t = np.median(uniq[mv[ok]] - world[ok], axis=0)  # afinado
            f = _frac(world, t, n, stls_idx)
            if best is None or f > best[2]:
                best = (n, t, f)
            if f == 1.0:
                return best
    return best


def main():
    stls = {p.stem: read_stl(p) for p in sorted((WORK / "zip_in").glob("*.stl"))}
    stls_idx = {}
    for n, tri in stls.items():
        uniq, faces = stl_index(tri)
        lut = {tuple(k): i for i, k in enumerate(np.round(uniq, 3))}
        stls_idx[n] = (uniq, faces, lut)
    root = (WORK / "3mf_in/3D/3dmodel.model").read_text(encoding="utf-8")
    found = re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)"[^>]*transform="([^"]+)"', root)
    assert len(found) == len(re.findall(r"<component ", root))  # un componente por objeto
    comp = {m[0]: m[1] for m in found}
    ctf = {m[0]: m[2] for m in found}
    build = dict(re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', root))
    objs = {}
    for oid, path in comp.items():
        assert ctf[oid] == "1 0 0 0 1 0 0 0 1 0 0 0", (oid, ctf[oid])
        m = [float(x) for x in build[oid].split()]
        assert m[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1], (oid, m)
        v, t, attrs, paints = load_model_full((WORK / "3mf_in" / path.lstrip("/")).read_bytes())
        objs[oid] = dict(path=path, v=v, t=t, attrs=attrs, paints=paints, world=v + np.array(m[9:12]))
    res = []
    per_stl = {n: [] for n in stls}
    order_names = list(stls)
    known = []
    def coverage(n, oids):
        uniq, faces, lut = stls_idx[n]
        skey = {}
        for i, f in enumerate(faces):
            skey.setdefault(tuple(sorted(f)), []).append(i)
        covered = np.zeros(len(faces), int)
        extra = []
        for oid in oids:
            o = objs[oid]
            for ti, f in enumerate(o["vmap"][o["t"]]):
                lst = skey.get(tuple(sorted(f)))
                if -1 in f or not lst:
                    extra.append((oid, ti))
                    continue
                for si in lst:  # primer triángulo STL libre con esa clave
                    if covered[si] == 0:
                        covered[si] = 1
                        break
                else:
                    extra.append((oid, ti))
        return covered, extra

    def assign(oid, n, t, frac, how):
        o = objs[oid]
        uniq, faces, lut = stls_idx[n]
        o.update(stl=n, shift=t, vmap=map_vertices(o["world"] + t, uniq, lut))
        per_stl[n].append(oid)
        painted = sum(p is not None for p in o["paints"])
        res.append(dict(object_id=oid, path=o["path"], stl=n, vert_frac=float(frac), faces=len(o["t"]), painted=painted,
                        dims=[round(float(x), 3) for x in o["world"].ptp(0)], shift=[float(x) for x in t], metodo=how))
        print(f'obj {oid:>3} {o["path"]:<28} -> {n:<13} vértices={frac:.4f} caras={len(o["t"]):>6} pintadas={painted:>6} ({how})', flush=True)

    pending = []
    # 1) objetos grandes: desplazamiento común o alineación de cajas
    for oid in sorted(objs, key=lambda k: (-len(objs[k]["t"]), int(k))):
        o = objs[oid]
        if len(o["t"]) < 1000:
            pending.append(oid)
            continue
        dims = o["world"].ptp(0)
        cand = sorted(order_names, key=lambda n: np.abs(stls[n].reshape(-1, 3).ptp(0) - dims).sum())
        found = find_translation(o["world"], stls_idx, cand, known)
        if found is None:
            raise SystemExit(f"objeto {oid}: sin correspondencia")
        n, t, frac = found
        if not any(np.abs(t - k).max() < 1e-3 for k in known):
            known.append(t)
        assign(oid, n, t, frac, "pieza principal")
    # 2) fragmentos: se alinean con los triángulos del STL que la pieza principal no cubre
    for oid in pending:
        o = objs[oid]
        hit = None
        for n in order_names:
            covered, _ = coverage(n, per_stl[n])
            free = np.nonzero(covered == 0)[0]
            if len(free) == 0:
                continue
            uniq, faces, lut = stls_idx[n]
            fv = uniq[np.unique(faces[free])]
            t = fv.min(0) - o["world"].min(0)
            f = _frac(o["world"], t, n, stls_idx)
            if f == 1.0:
                mv = map_vertices(o["world"] + t, uniq, lut)
                t = np.median(uniq[mv] - o["world"], axis=0)
                hit = (n, t, _frac(o["world"], t, n, stls_idx))
                break
        if hit is None:
            raise SystemExit(f"fragmento {oid}: sin correspondencia")
        assign(oid, *hit, "fragmento (isla separada de la pieza)")
    # comparación por pieza: multiconjunto de triángulos (índices de vértices únicos del STL, sin orden)
    summary = {}
    for n, oids in per_stl.items():
        uniq, faces, lut = stls_idx[n]
        covered, extra = coverage(n, oids)
        missing = np.nonzero(covered == 0)[0].tolist()
        summary[n] = dict(objects=oids, stl_faces=len(faces), mesh_faces=int(sum(len(objs[o]["t"]) for o in oids)),
                          missing=missing, extra=[list(map(int, e)) if False else [e[0], int(e[1])] for e in extra])
        print(f'{n:<13} objetos={oids} STL={len(faces)} malla={summary[n]["mesh_faces"]} faltan={len(missing)} sobran={len(extra)}')
    json.dump(dict(objects=res, pieces=summary), open(WORK / "out/match1906.json", "w"), indent=1)
    pickle.dump({oid: dict(stl=o["stl"], shift=o["shift"], vmap=o["vmap"]) for oid, o in objs.items()},
                open(WORK / "out/match1906.pkl", "wb"))


if __name__ == "__main__":
    main()
