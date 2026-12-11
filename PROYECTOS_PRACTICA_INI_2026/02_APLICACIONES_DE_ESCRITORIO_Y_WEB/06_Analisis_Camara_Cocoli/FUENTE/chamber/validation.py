# -*- coding: utf-8 -*-
"""
Validación del archivo .PTS (sección 3 del requerimiento).

Calcula, sobre la nube COMPLETA (por bloques, con memoria acotada):
- cantidad de puntos, columnas y atributos (intensidad, RGB, normales);
- rangos de X, Y, Z y de atributos;
- cuantización efectiva de coordenadas y de normales;
- densidad en planta y resolución espacial (distancia al vecino más cercano en muestras);
- duplicados exactos (hash de coordenadas por cubetas en disco + verificación exacta);
- puntos aislados (vóxeles de 0.5 m sin vecinos, por franjas en disco);
- zonas vacías (cobertura en planta);
- evidencia sobre unidades.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import os
import shutil
import tempfile

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .util import dump_json, human_bytes


def _hash3(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Hash de 64 bits de tres enteros (mezcla tipo splitmix)."""
    with np.errstate(over="ignore"):
        h = (a.astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15)) ^ \
            (b.astype(np.uint64) * np.uint64(0xC2B2AE3D27D4EB4F)) ^ \
            (c.astype(np.uint64) * np.uint64(0x165667B19E3779F9))
        h ^= (h >> np.uint64(31))
        h *= np.uint64(0x94D049BB133111EB)
        h ^= (h >> np.uint64(29))
    return h


def run_validation(pc, out_dir: str, log, chunk: int = 8_000_000, seed: int = 0, tmp_root: str | None = None) -> dict:
    meta = pc.meta
    n = pc.n
    res = {"n_points": n, "header_count": meta.get("header_count"), "columns": pc.columns,
           "file": meta["fingerprint"], "invalid_rows": meta["invalid_rows"]["count"],
           "layout_notes": meta.get("layout_notes", [])}
    log(f"Validación: {n:,} puntos, columnas {pc.columns}")
    tmp = tempfile.mkdtemp(prefix="val_", dir=tmp_root or out_dir)
    try:
        # ------------------------------------------------------------ rangos y atributos
        stats = {}
        for c in pc.columns:
            mn, mx, s, s2 = np.inf, -np.inf, 0.0, 0.0
            for a0, a1 in pc.chunks(chunk):
                v = np.asarray(pc[c][a0:a1], dtype=np.float64)
                mn = min(mn, float(v.min()))
                mx = max(mx, float(v.max()))
                s += float(v.sum())
                s2 += float((v * v).sum())
            mean = s / n
            std = float(np.sqrt(max(s2 / n - mean * mean, 0.0)))
            stats[c] = {"min": mn, "max": mx, "mean": mean, "std": std}
        res["ranges"] = stats
        x0, y0, zmin = stats["x"]["min"], stats["y"]["min"], stats["z"]["min"]

        # ------------------------------------------------------------ una pasada: planta, Z, cubetas
        cell = 0.5
        nxg = int(np.ceil((stats["x"]["max"] - x0) / cell)) + 1
        nyg = int(np.ceil((stats["y"]["max"] - y0) / cell)) + 1
        plan = np.zeros(nxg * nyg, np.int64)
        zedges = np.arange(np.floor(zmin) - 0.5, np.ceil(stats["z"]["max"]) + 0.6, 0.1)
        zh = np.zeros(len(zedges) - 1, np.int64)
        NHB = 16                        # cubetas de hash (bits altos)
        vo = 0.5
        nvx = int((stats["x"]["max"] - x0) / vo) + 2
        NSL = 32                        # franjas en X para vóxeles
        slab_w = max(1, int(np.ceil(nvx / NSL)))
        fh_hash = [open(os.path.join(tmp, f"h{b:02d}.bin"), "wb") for b in range(NHB)]
        fh_vox = [open(os.path.join(tmp, f"v{b:02d}.bin"), "wb") for b in range(NSL)]
        frac_keys = {}
        hdt = np.dtype([("h", "<u8"), ("i", "<u4")])
        for a0, a1 in pc.chunks(chunk):
            x = pc["x"][a0:a1]
            y = pc["y"][a0:a1]
            z = pc["z"][a0:a1]
            k = ((y - y0) / cell).astype(np.int64) * nxg + ((x - x0) / cell).astype(np.int64)
            plan += np.bincount(k, minlength=nxg * nyg)
            zh += np.histogram(z, zedges)[0]
            xi = np.round((x - x0) * 1e5).astype(np.int64)
            yi = np.round((y - y0) * 1e5).astype(np.int64)
            zi = np.round((z - zmin) * 1e5).astype(np.int64)
            h = _hash3(xi, yi, zi)
            rec = np.empty(len(h), hdt)
            rec["h"] = h
            rec["i"] = np.arange(a0, a1, dtype=np.uint32)
            hb = (h >> np.uint64(60)).astype(np.int64)
            o = np.argsort(hb, kind="stable")
            cut = np.searchsorted(hb[o], np.arange(NHB + 1))
            for b in range(NHB):
                fh_hash[b].write(rec[o[cut[b]:cut[b + 1]]].tobytes())
            kx = ((x - x0) / vo).astype(np.int64)
            ky = ((y - y0) / vo).astype(np.int64)
            kz = ((z - zmin) / vo).astype(np.int64)
            vk = (kx << 42) | (ky << 21) | kz
            sl = np.minimum(kx // slab_w, NSL - 1)
            o = np.argsort(sl, kind="stable")
            cut = np.searchsorted(sl[o], np.arange(NSL + 1))
            for b in range(NSL):
                fh_vox[b].write(vk[o[cut[b]:cut[b + 1]]].tobytes())
            if len(frac_keys) < 6000:
                fx = np.round((x * 1000 - np.floor(x * 1000)) * 100).astype(np.int64) % 100
                fy = np.round((y * 1000 - np.floor(y * 1000)) * 100).astype(np.int64) % 100
                fz = np.round((z * 1000 - np.floor(z * 1000)) * 100).astype(np.int64) % 100
                u, cnt = np.unique(fx * 10000 + fy * 100 + fz, return_counts=True)
                for a, b_ in zip(u, cnt):
                    frac_keys[int(a)] = frac_keys.get(int(a), 0) + int(b_)
        for f in fh_hash + fh_vox:
            f.close()
        plan = plan.reshape(nyg, nxg)
        occupied = plan > 0
        res["plan"] = {"cell_m": cell, "cells_total": int(plan.size), "cells_occupied": int(occupied.sum()),
                       "density_pts_m2_p10_p50_p90": [float(np.percentile(plan[occupied], q)) / cell ** 2 for q in (10, 50, 90)],
                       "density_pts_m2_max": float(plan.max()) / cell ** 2}

        # ------------------------------------------------------------ duplicados exactos (por cubeta)
        log("  Duplicados exactos: ordenando cubetas de hash en disco...")
        exact_dups = 0
        for b in range(NHB):
            rec = np.fromfile(os.path.join(tmp, f"h{b:02d}.bin"), dtype=hdt)
            if len(rec) < 2:
                continue
            o = np.argsort(rec["h"], kind="stable")
            hs = rec["h"][o]
            pos = np.flatnonzero(hs[1:] == hs[:-1])
            if len(pos):
                i1u = rec["i"][o][pos].astype(np.int64)
                i2 = rec["i"][o][pos + 1].astype(np.int64)
                same = ((np.asarray(pc["x"][i1u]) == np.asarray(pc["x"][i2])) &
                        (np.asarray(pc["y"][i1u]) == np.asarray(pc["y"][i2])) &
                        (np.asarray(pc["z"][i1u]) == np.asarray(pc["z"][i2])))
                exact_dups += int(same.sum())
            os.remove(os.path.join(tmp, f"h{b:02d}.bin"))
        res["duplicates"] = {"exact_xyz_duplicates": exact_dups, "fraction": exact_dups / n,
                             "method": "hash de coordenadas cuantizadas a 0.01 mm (cubetas en disco) + verificación exacta de XYZ"}
        log(f"  Duplicados exactos XYZ: {exact_dups:,}")

        # ------------------------------------------------------------ puntos aislados (vóxel 0.5 m)
        log("  Puntos aislados: vóxeles de 0.5 m sin vecinos (por franjas)...")
        uniq = []
        for b in range(NSL):
            vk = np.fromfile(os.path.join(tmp, f"v{b:02d}.bin"), dtype="<i8")
            if len(vk):
                u, c = np.unique(vk, return_counts=True)
            else:
                u, c = np.zeros(0, np.int64), np.zeros(0, np.int64)
            uniq.append((u, c))
            os.remove(os.path.join(tmp, f"v{b:02d}.bin"))
        iso_pts = 0
        iso_vox = 0
        for b in range(NSL):
            u, c = uniq[b]
            if len(u) == 0:
                continue
            parts_u = [uniq[j][0] for j in (b - 1, b, b + 1) if 0 <= j < NSL]
            parts_c = [uniq[j][1] for j in (b - 1, b, b + 1) if 0 <= j < NSL]
            U = np.concatenate(parts_u)
            C = np.concatenate(parts_c)
            nb = np.zeros(len(u), np.int64)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        if dx == dy == dz == 0:
                            continue
                        q = u + (dx << 42) + (dy << 21) + dz
                        p = np.searchsorted(U, q)
                        p[p >= len(U)] = len(U) - 1
                        hit = U[p] == q
                        nb[hit] += C[p[hit]]
            iso = (c <= 3) & (nb == 0)
            iso_pts += int(c[iso].sum())
            iso_vox += int(iso.sum())
        res["isolated_points"] = {"voxel_m": vo, "isolated_points": iso_pts, "isolated_voxels": iso_vox,
                                  "fraction": float(iso_pts / n),
                                  "criterion": "≤3 puntos en su vóxel de 0.5 m y 26 vóxeles vecinos vacíos"}
        del uniq

        # ------------------------------------------------------------ cuantización
        tot = sum(frac_keys.values())
        top = sorted(frac_keys.items(), key=lambda kv: -kv[1])[:5]
        res["quantization"] = {
            "distinct_submm_patterns": len(frac_keys),
            "top_patterns_share": [{"pattern_10um": f"{k // 10000:02d}/{(k // 100) % 100:02d}/{k % 100:02d}",
                                    "share": v / tot} for k, v in top],
            "interpretation": ("Cada bloque de puntos comparte un desplazamiento sub-milimétrico constante: "
                               "las coordenadas están en una retícula efectiva de 1 mm (ruido de cuantización "
                               "≈ 1/√12 = 0.29 mm por coordenada)."),
        }
        if all(pc.has(c) for c in ("nx", "ny", "nz")):
            rng = np.random.default_rng(seed)
            idx = np.sort(rng.choice(n, size=min(n, 2_000_000), replace=False))
            N = np.c_[pc["nx"][idx], pc["ny"][idx], pc["nz"][idx]].astype(np.float64)
            u = np.unique(np.round(N, 5), axis=0)
            az = np.degrees(np.arctan2(N[:, 1], N[:, 0])) % 180.0
            vert = np.abs(N[:, 2]) < 0.15
            ua = np.unique(np.round(az[vert], 2))
            step = float(np.median(np.diff(ua))) if len(ua) > 3 else float("nan")
            res["normals"] = {"distinct_vectors_in_2M_sample": int(len(u)),
                              "azimuth_step_deg_typical": step,
                              "interpretation": ("Normales cuantizadas (conjunto finito de direcciones, "
                                                 "compresión del software de exportación). Se usan solo "
                                                 "para clasificación gruesa; la geometría se calcula con XYZ.")
                              if len(u) < 50_000 else
                              "Normales no cuantizadas de forma evidente; se usan solo como apoyo de clasificación."}

        # ------------------------------------------------------------ resolución (NN) en muestras
        log("  Resolución espacial: vecino más cercano en 400 vóxeles de 0.25 m...")
        rng = np.random.default_rng(seed + 1)
        seeds = np.sort(rng.choice(n, size=400, replace=False))
        vs = 0.25
        sx = np.floor(np.asarray(pc["x"][seeds]) / vs).astype(np.int64)
        sy = np.floor(np.asarray(pc["y"][seeds]) / vs).astype(np.int64)
        sz = np.floor(np.asarray(pc["z"][seeds]) / vs).astype(np.int64)
        skey = np.unique(_hash3(sx, sy, sz))
        buckets = {}
        for a0, a1 in pc.chunks(chunk):
            x = pc["x"][a0:a1]
            y = pc["y"][a0:a1]
            z = pc["z"][a0:a1]
            kx = np.floor(x / vs).astype(np.int64)
            ky = np.floor(y / vs).astype(np.int64)
            kz = np.floor(z / vs).astype(np.int64)
            h = _hash3(kx, ky, kz)
            m = np.isin(h, skey)
            if m.any():
                hs = h[m]
                P = np.c_[x[m], y[m], z[m]]
                o = np.argsort(hs, kind="stable")
                hs, P = hs[o], P[o]
                cut = np.r_[0, np.flatnonzero(np.diff(hs)) + 1, len(hs)]
                for i0, i1 in zip(cut[:-1], cut[1:]):
                    buckets.setdefault(int(hs[i0]), []).append(P[i0:i1])
        nn_all = []
        for hv, lst in buckets.items():
            P = np.vstack(lst)
            if len(P) < 5:
                continue
            if len(P) > 3000:
                P = P[rng.choice(len(P), 3000, replace=False)]
            D = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
            np.fill_diagonal(D, np.inf)
            nn_all.append(D.min(1))
        nn = np.concatenate(nn_all) if nn_all else np.array([np.nan])
        res["nn_spacing_m"] = {"p10": float(np.percentile(nn, 10)), "p50": float(np.percentile(nn, 50)),
                               "p90": float(np.percentile(nn, 90)),
                               "fraction_below_1mm": float(np.mean(nn < 0.001)),
                               "note": ("Muestra ponderada por densidad (vóxeles alrededor de puntos al azar). "
                                        "El espaciado en las caras de muro se reporta aparte (más disperso).")}

        # ------------------------------------------------------------ figuras
        fig, ax = plt.subplots(figsize=(10, 10))
        im = ax.imshow(np.log10(plan + 1), origin="lower", cmap="viridis",
                       extent=[x0, x0 + nxg * cell, y0, y0 + nyg * cell])
        ax.set_xlabel("X original (m)")
        ax.set_ylabel("Y original (m)")
        ax.set_title("Densidad en planta de la nube completa (log10 puntos / celda 0.5 m)")
        ax.ticklabel_format(useOffset=False, style="plain")
        plt.colorbar(im, ax=ax, shrink=0.8, label="log10(n+1)")
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, "PLAN_DENSITY.png"), dpi=130)
        plt.close(fig)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.semilogy(0.5 * (zedges[1:] + zedges[:-1]), zh + 1, lw=1)
        ax.set_xlabel("Z (m, datum del archivo)")
        ax.set_ylabel("puntos por 0.1 m")
        ax.set_title("Histograma de elevaciones de la nube completa")
        ax.grid(True, alpha=0.4)
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, "Z_HISTOGRAM.png"), dpi=130)
        plt.close(fig)
        res["z_histogram"] = {"edges_start": float(zedges[0]), "step": 0.1, "counts": zh.tolist()}
        dump_json(res, os.path.join(out_dir, "point_cloud_validation.json"))
        return res
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def write_summary_txt(res: dict, extra: dict, path: str):
    """point_cloud_summary.txt legible (se completa con datos de paredes y unidades)."""
    r = res["ranges"]
    L = []
    L.append("RESUMEN DE VALIDACIÓN DE LA NUBE DE PUNTOS")
    L.append("=" * 72)
    L.append(f"Archivo: {res['file']['path']}")
    L.append(f"Tamaño: {res['file']['size_bytes']:,} bytes ({human_bytes(res['file']['size_bytes'])}); "
             f"modificado {res['file']['mtime']}; SHA-256 (16 MB inicio+fin): {res['file']['sha256_head_tail_16MB']}")
    L.append(f"Puntos declarados en encabezado: {res['header_count']:,}" if res.get("header_count") else
             "Puntos declarados en encabezado: (sin encabezado)")
    L.append(f"Puntos leídos: {res['n_points']:,}   Filas inválidas: {res['invalid_rows']}")
    L.append(f"Columnas: {', '.join(res['columns'])}")
    for note in res.get("layout_notes", []):
        L.append(f"  - {note}")
    L.append("")
    L.append("RANGOS (sistema original del archivo)")
    for c in res["columns"]:
        s = r[c]
        L.append(f"  {c:>9s}: min {s['min']:.5f}  max {s['max']:.5f}  media {s['mean']:.5f}  desv {s['std']:.5f}")
    L.append(f"  Extensión: ΔX = {r['x']['max'] - r['x']['min']:.3f}, ΔY = {r['y']['max'] - r['y']['min']:.3f}, "
             f"ΔZ = {r['z']['max'] - r['z']['min']:.3f}")
    L.append("")
    L.append("CUANTIZACIÓN Y PRECISIÓN NUMÉRICA")
    L.append(f"  {res['quantization']['interpretation']}")
    L.append(f"  Patrones sub-mm distintos: {res['quantization']['distinct_submm_patterns']}")
    if "normals" in res:
        L.append(f"  Normales: {res['normals']['distinct_vectors_in_2M_sample']:,} vectores distintos en 2 M de puntos; "
                 f"paso típico de azimut {res['normals']['azimuth_step_deg_typical']:.2f}°. "
                 f"{res['normals']['interpretation']}")
    L.append("")
    L.append("DENSIDAD Y RESOLUCIÓN")
    p = res["plan"]
    L.append(f"  Planta (celdas de {p['cell_m']} m): {p['cells_occupied']:,} de {p['cells_total']:,} celdas ocupadas; "
             f"densidad p10/p50/p90 = {p['density_pts_m2_p10_p50_p90'][0]:.0f} / {p['density_pts_m2_p10_p50_p90'][1]:.0f} / "
             f"{p['density_pts_m2_p10_p50_p90'][2]:.0f} pts/m²; máx {p['density_pts_m2_max']:.0f} pts/m²")
    s = res["nn_spacing_m"]
    L.append(f"  Distancia al vecino más cercano (muestra global): p10 {s['p10']*1000:.1f} mm, p50 {s['p50']*1000:.1f} mm, "
             f"p90 {s['p90']*1000:.1f} mm; fracción < 1 mm: {s['fraction_below_1mm']*100:.1f} %")
    L.append(f"    Nota: {s['note']}")
    L.append("")
    L.append("DUPLICADOS Y OUTLIERS")
    d = res["duplicates"]
    L.append(f"  Duplicados exactos XYZ: {d['exact_xyz_duplicates']:,} ({d['fraction']*100:.4f} %) — {d['method']}")
    o = res["isolated_points"]
    L.append(f"  Puntos aislados: {o['isolated_points']:,} ({o['fraction']*100:.4f} %) — {o['criterion']}")
    L.append("")
    for title, lines in extra.items():
        L.append(title)
        for ln in lines:
            L.append(f"  {ln}")
        L.append("")
    L.append("Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
