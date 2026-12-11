"""Fase 7: validación independiente de los 3MF generados contra los STL originales y el 3MF ensamblado."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
from matplotlib.path import Path as MPath

sys.path.insert(0, str(Path(__file__).parent))
from analyze import read_stl  # noqa: E402
from layout import BED_X, BED_Y, plate_origin  # noqa: E402
from paint import load_model  # noqa: E402
from plan import footprint_loops  # noqa: E402

WORK = Path(sys.argv[1])
OUT = WORK / "out"
SRC = WORK / "3mf_in"


def parse_tf(s):
    m = [float(x) for x in s.split()]
    M = np.array([[m[0], m[3], m[6]], [m[1], m[4], m[7]], [m[2], m[5], m[8]]])  # columna: p' = M p + t
    return M, np.array(m[9:12])


def kabsch(P, Q):
    cp, cq = P.mean(0), Q.mean(0)
    H = (P - cp).T @ (Q - cq)
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1, 1, d]) @ U.T
    return R, cq - R @ cp


def sha(b):
    return hashlib.sha256(b).hexdigest()


def check_3mf(path, stls, src_paint):
    z = zipfile.ZipFile(path)
    names = set(z.namelist())
    root = z.read("3D/3dmodel.model").decode()
    sett = z.read("Metadata/model_settings.config").decode()
    proj = json.loads(z.read("Metadata/project_settings.config"))
    comps = dict(re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)"', root))
    items = re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', root)
    objname = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"', sett))
    plates = re.findall(r'<metadata key="plater_id" value="(\d+)"/>.*?<metadata key="object_id" value="(\d+)"/>', sett, re.S)
    plate_of = {oid: int(pid) - 1 for pid, oid in plates}
    n_pl = len(plates)
    rows = []
    for oid, tf in items:
        name = objname[oid]
        mpath = comps[oid].lstrip("/")
        raw = z.read(mpath)
        same_file = sha(raw) == sha((SRC / mpath).read_bytes())
        v, t, paints = load_model(raw)
        M, tr = parse_tf(tf)
        sv = np.linalg.svd(M, compute_uv=False)
        w = v @ M.T + tr - plate_origin(plate_of[oid], n_pl)
        stl = stls[name]
        fin = w[t]  # (n,3,3) en el mismo orden de triángulos que el STL
        R, tt = kabsch(stl.reshape(-1, 3), fin.reshape(-1, 3))
        back = (fin.reshape(-1, 3) - tt) @ R  # pieza final devuelta al marco del STL
        dev = np.linalg.norm(back - stl.reshape(-1, 3), axis=1)
        d_stl = stl.reshape(-1, 3).ptp(0)
        d_fin = back.ptp(0)
        k = plate_of[oid]
        tx, ty = float(proj["wipe_tower_x"][k]), float(proj["wipe_tower_y"][k])
        loops, _ = footprint_loops(w, t)
        # la torre (60x60 + 3 mm de brim) no debe tocar la huella de la pieza
        gx, gy = np.meshgrid(np.arange(tx - 3, tx + 63, 0.5), np.arange(ty - 3, ty + 63, 0.5))
        pts = np.c_[gx.ravel(), gy.ravel()]
        inside = np.zeros(len(pts), bool)
        for lp in loops:
            inside ^= MPath(lp).contains_points(pts)
        tower_ok = (not inside.any()) and tx - 3 >= 0 and ty - 3 >= 0 and tx + 63 <= BED_X and ty + 63 <= BED_Y
        painted = sum(p is not None for p in paints)
        same_paint = paints == src_paint[mpath]
        rows.append(dict(
            pieza=name, objeto_3mf=f"id {oid} ({mpath.split('/')[-1]})", placa=k + 1,
            dim_original=[round(float(x), 3) for x in d_stl], dim_final=[round(float(x), 3) for x in d_fin],
            desv_max_mm=float(dev.max()), desv_rms_mm=float(np.sqrt((dev ** 2).mean())),
            escala=[round(float(x), 9) for x in sv], det=round(float(np.linalg.det(M)), 9),
            z_min=float(w[:, 2].min()), x_rango=[float(w[:, 0].min()), float(w[:, 0].max())],
            y_rango=[float(w[:, 1].min()), float(w[:, 1].max())],
            malla_identica=same_file, pintado_identico=bool(same_paint), triangulos_pintados=painted,
            triangulos=len(t), torre_libre=bool(tower_ok), giro_z=round(float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), 2),
        ))
    return rows, n_pl, sorted(names)


def fit_check(stls):
    """Encaje en el marco original de los STL: solape y separación mínima entre piezas vecinas."""
    res = []
    loops = {}
    for n, tri in stls.items():
        pts = tri.reshape(-1, 3)
        uniq, inv = np.unique(np.round(pts, 5), axis=0, return_inverse=True)
        loops[n], _ = footprint_loops(uniq, inv.reshape(-1, 3))
    key = lambda n: tuple(int(x) for x in re.findall(r"\d+", n))
    for a in stls:
        ca, ra = key(a)
        for b in stls:
            cb, rb = key(b)
            if (cb, rb) not in ((ca + 1, ra), (ca, ra + 1)):
                continue
            A, B = np.vstack(loops[a]), np.vstack(loops[b])
            lo = np.maximum(A.min(0), B.min(0)) - 1
            hi = np.minimum(A.max(0), B.max(0)) + 1
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0], 0.1), np.arange(lo[1], hi[1], 0.1))
            pts = np.c_[gx.ravel(), gy.ravel()]
            ia = np.zeros(len(pts), bool)
            ib = np.zeros(len(pts), bool)
            for lp in loops[a]:
                ia ^= MPath(lp).contains_points(pts)
            for lp in loops[b]:
                ib ^= MPath(lp).contains_points(pts)
            overlap = (ia & ib).sum() * 0.01
            # separación mínima entre contornos
            from itertools import islice  # noqa: F401
            d = np.inf
            for i in range(0, len(A), 2000):
                dd = np.sqrt(((A[i:i + 2000, None, :] - B[None, :, :]) ** 2).sum(-1)).min()
                d = min(d, dd)
            res.append(dict(par=f"{a} / {b}", solape_mm2=round(float(overlap), 2), separacion_min_mm=round(float(d), 3)))
    return res


def main():
    stls = {p.stem: read_stl(p) for p in sorted((WORK / "zip_in").glob("*.stl"))}
    src_paint = {}
    for p in (SRC / "3D/Objects").glob("*.model"):
        src_paint[f"3D/Objects/{p.name}"] = load_model(p.read_bytes())[2]
    report = {}
    rows, n_pl, files = check_3mf(OUT / "MAQUETA_1930_DESARMADA_PINTADA_FINAL.3mf", stls, src_paint)
    report["principal"] = dict(placas=n_pl, piezas=len(rows), filas=rows, archivos=files)
    print("principal:", n_pl, "placas,", len(rows), "piezas")
    indiv = []
    for p in sorted((OUT / "MAQUETA_1930_PIEZAS_PINTADAS").glob("*.3mf")):
        r, npl, _ = check_3mf(p, stls, src_paint)
        assert len(r) == 1 and npl == 1 and r[0]["pieza"] == p.stem, p
        indiv.append(dict(archivo=p.name, **r[0]))
    report["individuales"] = indiv
    report["encaje"] = fit_check(stls)
    json.dump(report, open(OUT / "validacion.json", "w"), indent=1, ensure_ascii=False)
    allr = rows + indiv
    print("max desviación:", max(r["desv_max_mm"] for r in allr))
    print("z_min rango:", min(r["z_min"] for r in allr), max(r["z_min"] for r in allr))
    print("dentro de placa:", all(r["x_rango"][0] >= 0 and r["x_rango"][1] <= BED_X and r["y_rango"][0] >= 0 and r["y_rango"][1] <= BED_Y for r in allr))
    print("escala 1:", all(abs(s - 1) < 1e-6 for r in allr for s in r["escala"]), "det+1:", all(abs(r["det"] - 1) < 1e-6 for r in allr))
    print("malla idéntica:", all(r["malla_identica"] for r in allr), "pintado idéntico:", all(r["pintado_identico"] for r in allr))
    print("torre libre:", sum(r["torre_libre"] for r in rows), "/", len(rows))
    print("piezas únicas:", len({r["pieza"] for r in rows}), "individuales:", len(indiv))
    for e in report["encaje"]:
        print(e)


if __name__ == "__main__":
    main()
