# -*- coding: utf-8 -*-
"""
Detección e inventario de protuberancias (secciones 7, 9, 10, 32 y 37 del requerimiento).

Definición (respecto del PLANO IDEAL, d > 0 = invasión del interior):
  Tipo SALIENTE   : puntos con d > tol_local  Y  relieve (d − base de la pared) > tol_local.
                    Elementos que sobresalen de la superficie de la pared (bandas, defensas,
                    relieves locales).
  Tipo PARAMENTO  : celdas donde la propia superficie base de la pared (mediana de la celda) está
                    dentro del plano ideal más que la tolerancia (d_mediana > tol y base > tol).
                    Zonas de invasión general del paramento (no salientes locales).

Segmentación de salientes: componentes conexas (8 vecinos) sobre la rejilla y separación por
prominencia: dos máximos se tratan como salientes DISTINTOS si el collado entre ellos desciende al
menos max(tol_local, split_ratio × altura del menor). Una protuberancia requiere al menos
`min_points` puntos medidos sobre tolerancia (soporte espacial; umbral justificado en el reporte).

Todas las protuberancias se conservan con su nivel de confianza (HIGH / MEDIUM / LOW).

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math

import numpy as np

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None

from .util import fmt_station


# --------------------------------------------------------------------------------------
# Segmentación por prominencia (union-find en orden descendente de valor)
# --------------------------------------------------------------------------------------
def prominence_segmentation(values: np.ndarray, mask: np.ndarray, split_abs: np.ndarray,
                            split_ratio: float, ny: int, nz: int, nodata_mask=None) -> np.ndarray:
    """values, mask, split_abs: arreglos planos (nz*ny). Devuelve etiqueta por celda (−1 fuera)."""
    idx = np.flatnonzero(mask)
    lab = np.full(values.shape, -1, dtype=np.int64)
    if len(idx) == 0:
        return lab
    order = idx[np.argsort(-values[idx], kind="stable")]
    parent = []
    peak = []

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    offs = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    # enlaces a distancia 2 permitidos SOLO a través de celdas sin datos (no observadas): une
    # fragmentos de un mismo elemento separados por huecos de medición, nunca a través de
    # superficie visible (donde un valle observado separa salientes distintos).
    gap_offs = []
    for dz in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            if max(abs(dz), abs(dy)) != 2:
                continue
            mids = set()
            for fz in ((dz // 2,) if abs(dz) == 2 else ((0, dz) if dz != 0 else (0,))):
                for fy in ((dy // 2,) if abs(dy) == 2 else ((0, dy) if dy != 0 else (0,))):
                    if (fz, fy) != (0, 0) and (fz, fy) != (dz, dy):
                        mids.add((fz, fy))
            gap_offs.append((dz, dy, tuple(mids)))
    nodata = nodata_mask if nodata_mask is not None else np.zeros(values.shape, bool)
    for p in order.tolist():
        iz, iy = divmod(p, ny)
        roots = set()
        for dz, dy in offs:
            jz, jy = iz + dz, iy + dy
            if 0 <= jz < nz and 0 <= jy < ny:
                q = jz * ny + jy
                lq = lab[q]
                if lq >= 0:
                    roots.add(find(lq))
        for dz, dy, mids in gap_offs:
            jz, jy = iz + dz, iy + dy
            if 0 <= jz < nz and 0 <= jy < ny:
                q = jz * ny + jy
                lq = lab[q]
                if lq >= 0 and mids and all(
                        0 <= iz + mz < nz and 0 <= iy + my < ny and nodata[(iz + mz) * ny + iy + my]
                        for mz, my in mids):
                    roots.add(find(lq))
        v = values[p]
        if not roots:
            c = len(parent)
            parent.append(c)
            peak.append(v)
            lab[p] = c
            continue
        rs = sorted(roots, key=lambda r: -peak[r])
        r0 = rs[0]
        for r in rs[1:]:
            prom = peak[r] - v
            if prom < max(split_abs[p], split_ratio * max(peak[r], 0.0)):
                parent[r] = r0
        lab[p] = r0
    out = lab.copy()
    sel = out >= 0
    out[sel] = np.array([find(a) for a in out[sel].tolist()], dtype=np.int64)
    # renumerar 0..K-1
    u, inv = np.unique(out[sel], return_inverse=True)
    out[sel] = inv
    return out


def _neighbors_labels(lab2d: np.ndarray, cells_iz: np.ndarray, cells_iy: np.ndarray, own: int):
    nz, ny = lab2d.shape
    found = {}
    for dz in (-1, 0, 1):
        for dy in (-1, 0, 1):
            jz = np.clip(cells_iz + dz, 0, nz - 1)
            jy = np.clip(cells_iy + dy, 0, ny - 1)
            l = lab2d[jz, jy]
            for v in l[(l >= 0) & (l != own)].tolist():
                found[v] = found.get(v, 0) + 1
    return found


# --------------------------------------------------------------------------------------
# Detección por pared
# --------------------------------------------------------------------------------------
def detect_wall(side: int, grid, rast: dict, base: dict, tol: dict, pts: dict, P, log,
                extra_ctx: dict, cell_class=None) -> tuple:
    """pts: dict con arreglos por punto: X, Y, Z (marco final), d, keep, key, in_grid, idx (original),
    E, N (coordenadas originales medidas), Ec, Nc (corregidas), d_raw_all (= d).
    cell_class: clase de elemento por celda (fenders.py); si se da, cada clase se segmenta por separado
    (p. ej. un elemento vertical que toca una defensa no se fusiona con ella).
    Devuelve (lista de protuberancias, etiqueta por celda (salientes), etiqueta por celda (paramento))."""
    ny, nz, n = grid.ny, grid.nz, grid.n
    cell = grid.cell
    B = base["B"]
    tolc = tol["tol_cell"]
    sigc = tol["sigma_cell"]
    dmax = rast["dmax"]
    dmed = rast["dmed"]
    valid = np.isfinite(dmax)
    R = np.where(valid, dmax - B, np.nan)
    maskA = valid & (R > tolc) & (dmax > tolc)
    vals = np.where(maskA, R, -np.inf)
    if cell_class is None:
        cls_cell = np.zeros(n, np.int8)
        labA = prominence_segmentation(vals, maskA, tolc, P.split_ratio, ny, nz, nodata_mask=~valid)
    else:
        # irregularidades (clase 0): segmentación por prominencia (no unir salientes distintos);
        # elementos del sistema de defensas (clases 1–4): un objeto por tramo continuo del elemento
        # (componentes conexas tras un cierre morfológico que une franjas delgadas o dispersas del mismo
        # elemento; huecos ≥ ~0.3 m a lo largo del elemento lo separan en piezas).
        cls_cell = np.where(cell_class >= 0, cell_class, 0).astype(np.int8)
        labA = np.full(n, -1, np.int64)
        off = 0
        bh = max(3, 2 * int(round(0.15 / cell)) + 1)
        bz = max(3, 2 * int(round(0.05 / cell)) + 1)
        for c in np.unique(cls_cell[maskA]).tolist():
            mc = maskA & (cls_cell == c)
            if c == 0 or cv2 is None:
                lc = prominence_segmentation(np.where(mc, R, -np.inf), mc, tolc, P.split_ratio, ny, nz, nodata_mask=~valid)
            else:
                ker = np.ones((bh, bz) if c == 4 else (bz, bh), np.uint8)
                m2 = mc.reshape(nz, ny).astype(np.uint8)
                closed = cv2.morphologyEx(m2, cv2.MORPH_CLOSE, ker)
                _, lab2 = cv2.connectedComponents(closed, connectivity=8)
                lc = np.where(m2.ravel() > 0, lab2.ravel().astype(np.int64) - 1, -1)
                u_, inv_ = np.unique(lc[lc >= 0], return_inverse=True)
                lc[lc >= 0] = inv_
            sel_ = lc >= 0
            labA[sel_] = lc[sel_] + off
            off += int(lc.max()) + 1 if sel_.any() else 0
    sig_real = tol.get("sigma_cell_real", sigc)
    kA = int(labA.max()) + 1 if (labA >= 0).any() else 0

    # --- puntos de cada saliente: sobre tolerancia (ideal y relieve) dentro de sus celdas
    key, ing, keep = pts["key"], pts["in_grid"], pts["keep"]
    raw_ok = pts.get("raw_ok")
    d = pts["d"]
    kk = np.where(ing, key, 0)
    tol_pt = np.where(ing, tolc[kk], np.nan)
    B_pt = np.where(ing, B[kk], np.nan)
    R_pt = d - B_pt
    lab_pt = np.where(ing, labA[kk], -1)
    selA = (lab_pt >= 0) & keep & (d > tol_pt) & (R_pt > tol_pt)

    counts = np.bincount(lab_pt[selA], minlength=kA) if kA else np.zeros(0, np.int64)
    # regiones sin soporte suficiente: fusionar con vecina (si es parte de otra) o descartar
    lab2d = labA.reshape(nz, ny).copy()
    dropped_small = 0
    cells_of = {}
    if kA:
        cs = np.flatnonzero(labA >= 0)
        o = np.argsort(labA[cs], kind="stable")
        cs = cs[o]
        lv = labA[cs]
        cut = np.r_[0, np.flatnonzero(np.diff(lv)) + 1, len(cs)]
        for a, b in zip(cut[:-1], cut[1:]):
            cells_of[int(lv[a])] = cs[a:b]
    changed = True
    it = 0
    while changed and it < 5:
        changed = False
        it += 1
        for r in list(cells_of.keys()):
            if r not in cells_of:
                continue
            if counts[r] >= P.min_points:
                continue
            cz, cy = np.divmod(cells_of[r], ny)
            nb = _neighbors_labels(lab2d, cz, cy, r)
            own_cls = int(cls_cell[cells_of[r][0]])
            nb = {k_: v_ for k_, v_ in nb.items() if k_ in cells_of and int(cls_cell[cells_of[k_][0]]) == own_cls}
            if nb:
                tgt = max(nb.items(), key=lambda kv: kv[1])[0]
                lab2d[cz, cy] = tgt
                cells_of[tgt] = np.r_[cells_of[tgt], cells_of[r]]
                counts[tgt] += counts[r]
                del cells_of[r]
                changed = True
            else:
                lab2d[cz, cy] = -1
                del cells_of[r]
                dropped_small += 1
                changed = True
    labA = lab2d.ravel()
    lab_pt = np.where(ing, labA[kk], -1)
    selA = (lab_pt >= 0) & keep & (d > tol_pt) & (R_pt > tol_pt)

    # --- zonas de invasión del paramento (tipo PARAMENTO): intervalos continuos a lo largo de Y
    #     donde al menos la mitad de las celdas de cara (|d_mediana − base| < 12 cm) está dentro del
    #     plano ideal más que la tolerancia (huecos ≤ 2 m se puentean: nichos, bandas, sin datos).
    face_cell = np.isfinite(dmed) & (np.abs(dmed - B) < 0.12) & (labA < 0) & (rast["cnt"] >= 2)
    inv_cell = face_cell & (dmed > tolc) & (B > tolc)
    col = np.arange(n) % ny
    n_face = np.bincount(col[face_cell], minlength=ny)
    n_inv = np.bincount(col[inv_cell], minlength=ny)
    col_inv = (n_face >= 5) & (n_inv >= 0.5 * n_face)
    labB = np.full(n, -1, np.int64)
    cols = np.flatnonzero(col_inv)
    zones_cols = []
    if len(cols):
        gap = max(1, int(round(2.0 / cell)))
        runs = np.split(cols, np.flatnonzero(np.diff(cols) > gap) + 1)
        zones_cols = [(int(r[0]), int(r[-1])) for r in runs]
        colzone = np.full(ny, -1, np.int64)
        for zi, (c0, c1) in enumerate(zones_cols):
            colzone[c0:c1 + 1] = zi
        cz_ = colzone[col]
        labB = np.where(inv_cell & (cz_ >= 0), cz_, -1)
    kB = len(zones_cols)
    labB_pt = np.where(ing, labB[kk], -1)
    selB = (labB_pt >= 0) & keep & (d > tol_pt) & (np.abs(R_pt) < 0.12)
    min_area_B = 0.05     # m²
    prots = []

    def groups(lab_arr):
        """índices agrupados por etiqueta (una sola ordenación)."""
        ii = np.flatnonzero(lab_arr >= 0)
        o = np.argsort(lab_arr[ii], kind="stable")
        ii = ii[o]
        lv = lab_arr[ii]
        cut = np.r_[0, np.flatnonzero(np.diff(lv)) + 1, len(ii)]
        return {int(lv[a]): ii[a:b] for a, b in zip(cut[:-1], cut[1:]) if b > a}

    gA_cells, gA_pts = groups(labA), groups(lab_pt)
    gB_cells, gB_pts = groups(labB), groups(labB_pt)
    cum_data = np.cumsum(np.isfinite(rast["dmax"]).reshape(nz, ny), axis=0).astype(np.int64)

    def build(kind, r, gcells, gpts, sel_points):
        cells = gcells.get(r)
        if cells is None or len(cells) == 0:
            return None
        allp = gpts.get(r, np.zeros(0, np.int64))        # todos los puntos (RAW) en sus celdas
        pi = allp[sel_points[allp]]
        if len(pi) < P.min_points:
            return None
        area = len(cells) * cell * cell
        if kind == "PARAMENTO" and (area < min_area_B or len(pi) < 20):
            return None
        cz, cy = np.divmod(cells, ny)
        Yc = grid.y0 + (cy + 0.5) * cell
        Zc = grid.z0 + (cz + 0.5) * cell
        dv = d[pi]
        j = pi[np.argmax(dv)]
        # validación RAW: máximo con TODOS los puntos (incluidos aislados) en las mismas celdas; en modo solo
        # concreto, `raw_ok` excluye los puntos de elementos omitidos (no son concreto)
        raw_sel = allp if raw_ok is None else allp[raw_ok[allp]]
        raw_max = float(np.max(d[raw_sel])) if len(raw_sel) else float("nan")
        j_raw = raw_sel[np.argmax(d[raw_sel])] if len(raw_sel) else -1
        kmax = int(kk[j])
        sig_l = float(sig_real[kmax])          # σ local real (sin acotar) para la confianza
        tol_l = float(tolc[kmax])
        relief = float(np.max(R_pt[pi]))
        # cobertura (continuidad): fracción de celdas con datos dentro de la huella de la protuberancia,
        # por columna Y entre su Z mínima y máxima (no penaliza elementos largos y delgados)
        uc, invc = np.unique(cy, return_inverse=True)
        zlo_c = np.full(len(uc), nz, np.int64)
        zhi_c = np.full(len(uc), -1, np.int64)
        np.minimum.at(zlo_c, invc, cz)
        np.maximum.at(zhi_c, invc, cz)
        span_tot = int((zhi_c - zlo_c + 1).sum())
        cnt_in = cum_data[zhi_c, uc] - np.where(zlo_c > 0, cum_data[np.maximum(zlo_c - 1, 0), uc], 0)
        cover = float(cnt_in.sum() / max(span_tot, 1))
        dens = len(pi) / max(area, 1e-9)
        # área 3D aproximada con la superficie mediana de las celdas (triángulos entre celdas)
        dm2 = rast["dmed"].reshape(nz, ny)
        inreg = np.zeros((nz, ny), bool)
        inreg[cz, cy] = True
        a3 = 0.0
        zz0, yy0 = cz, cy
        ok1 = (yy0 + 1 < ny) & (zz0 + 1 < nz)
        zq, yq = zz0[ok1], yy0[ok1]
        v00 = dm2[zq, yq]
        v01 = dm2[zq, np.minimum(yq + 1, ny - 1)]
        v10 = dm2[np.minimum(zq + 1, nz - 1), yq]
        v11 = dm2[np.minimum(zq + 1, nz - 1), np.minimum(yq + 1, ny - 1)]
        okq = np.isfinite(v00) & np.isfinite(v01) & np.isfinite(v10) & np.isfinite(v11)
        if okq.any():
            gy1 = (v01 - v00)[okq] / cell
            gz1 = (v10 - v00)[okq] / cell
            gy2 = (v11 - v10)[okq] / cell
            gz2 = (v11 - v01)[okq] / cell
            a3 = float(np.sum(0.5 * cell * cell * (np.sqrt(1 + gy1 ** 2 + gz1 ** 2) + np.sqrt(1 + gy2 ** 2 + gz2 ** 2))))
            a3 += (len(cells) - okq.sum()) * cell * cell
        else:
            a3 = area
        vol = float(np.nansum(np.clip(dm2[cz, cy], 0, None)) * cell * cell)
        # truncamiento por límites de datos (NO DATA vecino, borde del tramo)
        m_nd = ~np.isfinite(rast["dmax"].reshape(nz, ny))
        touch_nd = False
        for dz_, dy_ in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            jz = np.clip(cz + dz_, 0, nz - 1)
            jy = np.clip(cy + dy_, 0, ny - 1)
            if m_nd[jz, jy].any():
                touch_nd = True
                break
        touch_end = bool((cy.min() == 0) or (cy.max() == ny - 1))
        snr = relief / sig_l if (kind == "SALIENTE" and sig_l > 0) else (float(np.max(dv)) / sig_l if sig_l > 0 else float("nan"))
        return {
            "kind": kind, "cells": cells, "points": pi, "n_points": int(len(pi)),
            "Y_start": float(np.min(pts["Y"][pi])), "Y_end": float(np.max(pts["Y"][pi])),
            "Y_center": float(np.mean(Yc)), "Z_min": float(np.min(pts["Z"][pi])),
            "Z_max": float(np.max(pts["Z"][pi])), "Z_center": float(np.mean(Zc)),
            "X_center": float(np.mean(pts["X"][pi])),
            "Width_X": float(np.max(pts["X"][pi]) - np.min(pts["X"][pi])),
            "Area": area, "Area_3D": a3, "Volume": vol,
            "dev_min": float(np.min(dv)), "dev_mean": float(np.mean(dv)), "dev_median": float(np.median(dv)),
            "dev_p95": float(np.percentile(dv, 95)), "dev_max": float(np.max(dv)),
            "relief_max": relief, "relief_median": float(np.median(R_pt[pi])), "base_at_max": float(B_pt[j]),
            "max_idx_local": int(j), "max_X": float(pts["X"][j]), "max_Y": float(pts["Y"][j]), "max_Z": float(pts["Z"][j]),
            "max_orig_index": int(pts["idx"][j]), "max_E": float(pts["E"][j]), "max_N": float(pts["N"][j]),
            "max_Ec": float(pts["Ec"][j]), "max_Nc": float(pts["Nc"][j]),
            "raw_max": raw_max, "raw_max_idx_local": int(j_raw),
            "raw_minus_filtered_mm": (raw_max - float(np.max(dv))) * 1000.0,
            "sigma_local": sig_l, "tol_local": tol_l, "snr": float(snr),
            "density_pts_m2": dens, "coverage": cover, "touch_nodata": touch_nd, "touch_end": touch_end,
            "registration_dX_at_max": float(pts["dX"][j]),
        }

    for r in sorted(cells_of.keys()):
        pr = build("SALIENTE", r, gA_cells, gA_pts, selA)
        if pr is not None:
            pr["_label"] = ("A", r)
            prots.append(pr)
    for r in range(kB):
        pr = build("PARAMENTO", r, gB_cells, gB_pts, selB)
        if pr is not None:
            pr["_label"] = ("B", r)
            prots.append(pr)
    # confianza
    reg_unc = extra_ctx.get("registration_uncertainty_m", 0.0)
    for pr in prots:
        n_, snr, cov = pr["n_points"], pr["snr"], pr["coverage"]
        if n_ >= 30 and snr >= 8 and cov >= 0.5:
            conf = "HIGH"
        elif n_ >= 10 and snr >= 5:
            conf = "MEDIUM"
        else:
            conf = "LOW"
        notes = []
        if pr["kind"] == "PARAMENTO" and pr["dev_median"] < 2 * reg_unc + pr["tol_local"]:
            conf = "LOW" if conf != "HIGH" else "MEDIUM"
            notes.append("intrusión mediana comparable a la incertidumbre residual de la corrección de registro")
        if abs(pr["raw_minus_filtered_mm"]) > 3 * pr["sigma_local"] * 1000:
            notes.append(f"máximo RAW difiere {pr['raw_minus_filtered_mm']:+.1f} mm (punto aislado excluido por el filtro)")
        if pr["touch_nodata"]:
            notes.append("colinda con NO DATA: extensión/altura pueden estar truncadas")
        if pr["touch_end"]:
            notes.append("toca el extremo del tramo analizado")
        pr["confidence"] = conf
        pr["notes"] = "; ".join(notes)
    log(f"  Pared {'izquierda' if side == -1 else 'derecha'}: {sum(p_['kind'] == 'SALIENTE' for p_ in prots)} salientes, "
        f"{sum(p_['kind'] == 'PARAMENTO' for p_ in prots)} zonas de paramento; "
        f"{dropped_small} candidatos aislados < {P.min_points} puntos descartados como ruido")
    return prots, labA, labB, {"dropped_small": dropped_small, "tol_pt": tol_pt, "B_pt": B_pt, "R_pt": R_pt}


def assign_ids(prots: list, side: int, station_origin: float):
    code = "L" if side == -1 else "R"
    prots.sort(key=lambda p: (p["Y_center"], p["Z_center"]))
    for i, p in enumerate(prots, 1):
        p["ID"] = f"{code}-P{i:03d}" if len(prots) < 1000 else f"{code}-P{i:04d}"
        p["Wall"] = "Izquierda" if side == -1 else "Derecha"
        p["Station"] = fmt_station(p["Y_center"], station_origin, decimals=3)
    return prots
