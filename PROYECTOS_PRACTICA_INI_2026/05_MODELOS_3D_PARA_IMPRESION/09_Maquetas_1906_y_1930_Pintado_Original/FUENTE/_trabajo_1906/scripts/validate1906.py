"""Fase 7 (1906): valida los 3MF generados contra los STL del ZIP y contra el 3MF ensamblado ORIGINAL."""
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
from mesh1906 import load_model_full  # noqa: E402
from plan import footprint_loops  # noqa: E402
from validate import fit_check, parse_tf  # noqa: E402

WORK = Path(sys.argv[1])
OUT = WORK / "out"
ORIG = WORK / "3mf_in"
FIL_KEYS = ["filament_colour", "filament_type", "filament_settings_id", "printer_settings_id", "print_settings_id",
            "nozzle_diameter", "layer_height", "printer_model", "flush_volumes_matrix"]

match = {m["stl_match"]: m for m in json.load(open(OUT / "match.json"))}
orig_root = (ORIG / "3D/3dmodel.model").read_text(encoding="utf-8")
orig_paths = dict(re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)"', orig_root))
orig_proj = json.loads((ORIG / "Metadata/project_settings.config").read_text(encoding="utf-8"))
m1906 = json.load(open(OUT / "match1906.json"))


def stl_frame(name):
    tri = read_stl(WORK / "zip_in" / f"{name}.stl")
    uniq, inv = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    return tri, uniq, inv.reshape(-1, 3), {tuple(k): i for i, k in enumerate(np.round(uniq, 3))}


def vmap(pts, uniq, lut, tol=2e-3):
    out = np.full(len(pts), -1)
    for i, k in enumerate(map(tuple, np.round(pts, 3))):
        j = lut.get(k)
        if j is None or np.abs(uniq[j] - pts[i]).max() >= tol:
            d = np.abs(uniq - pts[i]).max(1)
            j = int(d.argmin())
            if d[j] >= tol:
                continue
        out[i] = j
    return out


def expected_attrs(name):
    """Atributos de triángulo esperados = objetos originales del 3MF ensamblado, en el orden de fusión."""
    m = match[name]
    attrs = []
    for src in m["sources"]:
        oid = next(k for k, p in orig_paths.items() if p.endswith("/" + src))
        attrs += load_model_full((ORIG / orig_paths[oid].lstrip("/")).read_bytes())[2]
    return attrs


def check_3mf(path):
    z = zipfile.ZipFile(path)
    root = z.read("3D/3dmodel.model").decode()
    sett = z.read("Metadata/model_settings.config").decode()
    proj = json.loads(z.read("Metadata/project_settings.config"))
    comps = dict(re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)"', root))
    items = re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', root)
    objname = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"', sett))
    plates = re.findall(r'<metadata key="plater_id" value="(\d+)"/>.*?<metadata key="object_id" value="(\d+)"/>', sett, re.S)
    plate_of = {oid: int(pid) - 1 for pid, oid in plates}
    n_pl = len(plates)
    fil_ok = all(proj.get(k) == orig_proj.get(k) for k in FIL_KEYS)
    rows = []
    for oid, tf in items:
        name = objname[oid]
        raw = z.read(comps[oid].lstrip("/"))
        v, t, attrs, paints = load_model_full(raw)
        M, tr = parse_tf(tf)
        sv = np.linalg.svd(M, compute_uv=False)
        k = plate_of[oid]
        w = v @ M.T + tr - plate_origin(k, n_pl)
        # devolver al marco del STL: inversa de la colocación + desplazamiento local->STL
        local = (w - tr + plate_origin(k, n_pl)) @ np.linalg.inv(M).T
        back = local + np.array(match[name]["shift"])
        tri, uniq, F, lut = stl_frame(name)
        mv = vmap(back, uniq, lut)
        dev = np.abs(back[mv >= 0] - uniq[mv[mv >= 0]]).max() if (mv >= 0).any() else np.inf
        skey = {}
        for i, f in enumerate(F):
            skey.setdefault(tuple(sorted(f)), []).append(i)
        used = np.zeros(len(F), bool)
        extra = 0
        for f in mv[t]:
            lst = skey.get(tuple(sorted(f)))
            free = [i for i in (lst or []) if not used[i]] if -1 not in f else []
            if free:
                used[free[0]] = True
            else:
                extra += 1
        missing = int((~used).sum())
        exp = expected_attrs(name)
        n_exp = len(exp)
        attrs_ok = attrs[:n_exp] == exp
        restored = len(attrs) - n_exp
        loops, _ = footprint_loops(w, t)
        tx, ty = float(proj["wipe_tower_x"][k]), float(proj["wipe_tower_y"][k])
        gx, gy = np.meshgrid(np.arange(tx - 3, tx + 63, 0.5), np.arange(ty - 3, ty + 63, 0.5))
        pts = np.c_[gx.ravel(), gy.ravel()]
        ins = np.zeros(len(pts), bool)
        for lp in loops:
            ins ^= MPath(lp).contains_points(pts)
        tower_ok = (not ins.any()) and tx - 3 >= 0 and ty - 3 >= 0 and tx + 63 <= BED_X and ty + 63 <= BED_Y
        inside = w[:, 0].min() >= -1e-6 and w[:, 0].max() <= BED_X + 1e-6 and w[:, 1].min() >= -1e-6 and w[:, 1].max() <= BED_Y + 1e-6
        rows.append(dict(
            pieza=name, objetos_origen=match[name]["sources"], placa=k + 1,
            dim_original=[round(float(x), 3) for x in tri.reshape(-1, 3).ptp(0)],
            dim_final=[round(float(x), 3) for x in back.ptp(0)],
            tri_origen_3mf=match[name]["faces_src"], tri_stl=len(tri), tri_final=len(t),
            faltan=missing, sobran=extra, desv_max_mm=float(dev),
            escala=[round(float(x), 9) for x in sv], det=round(float(np.linalg.det(M)), 9),
            z_min=float(w[:, 2].min()), x_rango=[float(w[:, 0].min()), float(w[:, 0].max())],
            y_rango=[float(w[:, 1].min()), float(w[:, 1].max())], dentro_placa=bool(inside),
            atributos_identicos=bool(attrs_ok), tri_restaurados=int(restored),
            tri_pintados=int(sum(p is not None for p in paints)), torre_libre=bool(tower_ok),
            giro_z=round(float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), 2)))
    return rows, n_pl, fil_ok


def main():
    stls = {p.stem: read_stl(p) for p in sorted((WORK / "zip_in").glob("*.stl"))}
    rep = {}
    rows, npl, fil = check_3mf(OUT / "MAQUETA_1906_DESARMADA_PINTADA_FINAL.3mf")
    rep["principal"] = dict(placas=npl, piezas=len(rows), filamentos_originales=fil, filas=rows)
    ind = []
    for p in sorted((OUT / "MAQUETA_1906_PIEZAS_PINTADAS").glob("*.3mf")):
        r, n1, f1 = check_3mf(p)
        assert len(r) == 1 and n1 == 1 and r[0]["pieza"] == p.stem
        ind.append(dict(archivo=p.name, filamentos_originales=f1, **r[0]))
    rep["individuales"] = ind
    rep["encaje"] = fit_check(stls)
    rep["fragmentos"] = [o for o in m1906["objects"] if o["faces"] < 1000]
    json.dump(rep, open(OUT / "validacion.json", "w"), indent=1, ensure_ascii=False)
    allr = rows + ind
    print("placas", npl, "piezas", len(rows), "individuales", len(ind), "únicas", len({r["pieza"] for r in rows}))
    print("filamentos/config originales:", fil, all(r["filamentos_originales"] for r in ind))
    print("faltan/sobran:", sum(r["faltan"] for r in allr), sum(r["sobran"] for r in allr))
    print("desv máx:", max(r["desv_max_mm"] for r in allr))
    print("dims iguales:", all(max(abs(a - b) for a, b in zip(r["dim_original"], r["dim_final"])) <= 1.0001e-3 for r in allr))
    print("tri final == STL:", all(r["tri_final"] == r["tri_stl"] for r in allr))
    print("atributos idénticos:", all(r["atributos_identicos"] for r in allr), "restaurados:", {r["pieza"]: r["tri_restaurados"] for r in rows if r["tri_restaurados"]})
    print("escala/det:", all(abs(s - 1) < 1e-6 for r in allr for s in r["escala"]), all(abs(r["det"] - 1) < 1e-6 for r in allr))
    print("z_min:", min(r["z_min"] for r in allr), max(r["z_min"] for r in allr))
    print("fuera de placa:", sorted({r["pieza"] for r in allr if not r["dentro_placa"]}))
    print("torre libre:", sum(r["torre_libre"] for r in rows), "/", len(rows))
    print("encaje: solape máx", max(e["solape_mm2"] for e in rep["encaje"]), "mm2; pares", len(rep["encaje"]))


if __name__ == "__main__":
    main()
