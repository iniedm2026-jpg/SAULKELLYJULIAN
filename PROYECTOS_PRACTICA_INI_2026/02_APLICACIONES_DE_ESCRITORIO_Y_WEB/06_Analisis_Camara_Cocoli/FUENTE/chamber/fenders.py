# -*- coding: utf-8 -*-
"""
Sistema de defensas contra los barcos y elementos asociados a las paredes (sección 6 del requerimiento,
actualizada: "el archivo probablemente tiene las defensas en contra los barcos; toma todo en cuenta").

Objetivo
--------
Las defensas son elementos que sobresalen de la cara de concreto POR DISEÑO. Hay que:
  1) evitar que deformen el plano de la cara (el plano se ajusta solo en zonas de cara lisa);
  2) identificarlas y segmentarlas como objetos propios, separados de las irregularidades;
  3) inventariarlas (líneas, piezas, huecos/faltantes) y
  4) calcular la luz libre con ellas y sin ellas (paramento de concreto).

Identificación (solo con los datos; sin dimensiones de diseño)
--------------------------------------------------------------
Sobre la rejilla (Y,Z) de cada pared se toman las celdas SALIENTES (d > tol y relieve sobre la base
de la pared > tol) y se separan por morfología:
  * estructuras HORIZONTALES: corridas a lo largo de Y de ≥ 1 m (apertura morfológica con un
    elemento lineal horizontal; los huecos NO DATA de ≤ 0.3 m no cortan la corrida);
  * estructuras VERTICALES esbeltas: corridas en Z de ≥ 1 m y ancho en Y ≤ 0.6 m;
  * el resto son salientes genéricos (irregularidades, relieves locales).
Las piezas horizontales se agrupan en LÍNEAS (misma cota ±0.15 m y relieve similar) y cada línea se
clasifica con reglas explícitas:
  LÍNEA DE AGUA (probable defensa/elemento flotante): su borde inferior coincide con el límite
      inferior de los datos (bajo ella no hay pared observada) en ≥ 50 % de su longitud, o su cota
      varía a lo largo de Y (pendiente > 1 mm/m o dispersión p5–p95 > 0.25 m): sigue el nivel del agua
      en el momento de cada escaneo.
  DEFENSA FIJA (probable): cota estable, la pared se observa bajo ella y existe una línea estable a la
      misma cota (±0.10 m) en la pared opuesta (disposición simétrica típica de una recámara).
  Línea estable sin contraparte: LÍNEA DE AGUA si su relieve coincide con el de las líneas de agua ya
      identificadas (similitud de sección) o, si no, ELEMENTO HORIZONTAL (tipo por confirmar).
Las clases son INTERPRETACIONES (c) a partir de la geometría: la función real de cada elemento debe
confirmarla el rol competente. {{tipo y espesor de diseño de las defensas · Ingeniería/Mantenimiento ACP}}

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math

import numpy as np

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None

CLS_SALIENT = 0
CLS_FIXED = 1
CLS_WATER = 2
CLS_HORIZ = 3
CLS_VERT = 4
ELEMENT_NAMES = {CLS_SALIENT: "SALIENTE", CLS_FIXED: "DEFENSA FIJA", CLS_WATER: "LÍNEA DE AGUA",
                 CLS_HORIZ: "ELEMENTO HORIZONTAL", CLS_VERT: "ELEMENTO VERTICAL"}
ELEMENT_LONG = {CLS_SALIENT: "Saliente / irregularidad local",
                CLS_FIXED: "Defensa fija (probable): banda horizontal a cota constante en ambas paredes",
                CLS_WATER: "Elemento en la línea de agua (probable defensa o elemento flotante; cota según nivel del agua al escanear)",
                CLS_HORIZ: "Elemento horizontal continuo (tipo por confirmar)",
                CLS_VERT: "Elemento vertical esbelto (probable escala, guía o cadena)"}
ELEMENT_COLORS = {CLS_SALIENT: "#f97316", CLS_FIXED: "#2563eb", CLS_WATER: "#06b6d4", CLS_HORIZ: "#a16207",
                  CLS_VERT: "#7c3aed"}
FENDER_CLASSES = (CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT)
LINE_CODES = {CLS_FIXED: "DF", CLS_WATER: "LA", CLS_HORIZ: "EH"}


def _morph(mask2d: np.ndarray, op, kshape):
    k = np.ones(kshape, np.uint8)
    return cv2.morphologyEx(mask2d.astype(np.uint8), op, k) > 0


def _runs(flags: np.ndarray):
    """Corridas de valores iguales: lista (valor, i0, i1) con i1 exclusivo."""
    if len(flags) == 0:
        return []
    cut = np.r_[0, np.flatnonzero(flags[1:] != flags[:-1]) + 1, len(flags)]
    return [(flags[a], int(a), int(b)) for a, b in zip(cut[:-1], cut[1:])]


def _group_cells(lab2d: np.ndarray):
    flat = lab2d.ravel()
    idx = np.flatnonzero(flat > 0)
    if len(idx) == 0:
        return {}
    o = np.argsort(flat[idx], kind="stable")
    idx = idx[o]
    lv = flat[idx]
    cut = np.r_[0, np.flatnonzero(np.diff(lv)) + 1, len(idx)]
    return {int(lv[a]): idx[a:b] for a, b in zip(cut[:-1], cut[1:])}


def _robust_slope(x, y, max_n=400, rng=None):
    """Pendiente de Theil–Sen (submuestreada) de y(x)."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    if len(x) < 3 or np.ptp(x) <= 0:
        return 0.0
    if len(x) > max_n:
        rng = np.random.default_rng(3) if rng is None else rng
        k = np.sort(rng.choice(len(x), max_n, replace=False))
        x, y = x[k], y[k]
    dx = x[None, :] - x[:, None]
    dy = y[None, :] - y[:, None]
    m = dx > 0
    return float(np.median(dy[m] / dx[m])) if m.any() else 0.0


# --------------------------------------------------------------------------------------
# Piezas horizontales y verticales por pared
# --------------------------------------------------------------------------------------
def _piece_from_cells(grid, cells, R2, D2):
    nz, ny = grid.nz, grid.ny
    cell = grid.cell
    rz, cy = np.divmod(cells, ny)
    uc, inv = np.unique(cy, return_inverse=True)
    rmin = np.full(len(uc), nz, np.int64)
    rmax = np.full(len(uc), -1, np.int64)
    np.minimum.at(rmin, inv, rz)
    np.maximum.at(rmax, inv, rz)
    rmean = np.bincount(inv, weights=rz) / np.bincount(inv)
    rel = R2.ravel()[cells]
    return {"cells": cells, "cols": uc, "rmin": rmin, "rmax": rmax, "rmean": rmean,
            "Y0": grid.y0 + uc.min() * cell, "Y1": grid.y0 + (uc.max() + 1) * cell,
            "length": float((uc.max() - uc.min() + 1) * cell),
            "thick": float(np.median(rmax - rmin + 1)) * cell,
            "Zc": float(grid.z0 + (np.median(rmean) + 0.5) * cell),
            "Zbot": float(grid.z0 + np.median(rmin) * cell), "Ztop": float(grid.z0 + (np.median(rmax) + 1) * cell),
            "R_med": float(np.median(rel)), "R_p95": float(np.percentile(rel, 95)),
            "d_max": float(np.max(D2.ravel()[cells]))}


def wall_structures(grid, rast: dict, base: dict, tol: dict, block_y: float = 2.0, frac_thr: float = 0.15,
                    smooth_rows: int = 3, min_h_len: float = 1.0, max_h_thick: float = 1.2,
                    min_line_relief: float = 0.10, bridge: float = 0.5, min_v_len: float = 1.0,
                    max_v_width: float = 0.4, min_vert_relief: float = 0.05, min_v_fill: float = 0.5):
    """Piezas horizontales (candidatas a líneas de defensa) y elementos verticales esbeltos.

    Horizontales — perfil de ocupación por fila en bloques de `block_y` m: en cada bloque se calcula,
    para cada fila Z, la fracción de columnas con celda saliente (suavizada en `smooth_rows` filas). Las
    corridas de filas con fracción ≥ `frac_thr` son segmentos de banda (las bandas a distinta cota
    quedan separadas por los valles del perfil; las franjas delgadas, onduladas o dispersas se detectan
    por su ocupación). Se descartan segmentos de espesor > `max_h_thick` (bloques compactos) o con
    relieve mediano < `min_line_relief` (irregularidades menores). Los segmentos de bloques contiguos
    con cotas solapadas y relieve similar se enlazan en piezas.
    Verticales — cierre morfológico vertical de `bridge` m (une interrupciones cortas) y apertura
    con un elemento de `min_v_len` m; ancho ≤ `max_v_width`, relieve mediano ≥ `min_vert_relief` y
    ocupación de filas ≥ `min_v_fill`.
    Las piezas solo contienen celdas salientes REALES (ni el suavizado ni el cierre crean datos)."""
    if cv2 is None:
        raise RuntimeError("opencv-python es necesario para identificar el sistema de defensas.")
    nz, ny = grid.nz, grid.ny
    cell = grid.cell
    dmax = rast["dmax"]
    valid = np.isfinite(dmax)
    B = base["B"]
    tolc = tol["tol_cell"]
    R = np.where(valid, dmax - B, np.nan)
    sal = valid & (R > tolc) & (dmax > tolc)
    S2 = sal.reshape(nz, ny)
    R2 = R.reshape(nz, ny)
    D2 = dmax.reshape(nz, ny)
    # ---------------- segmentos de banda por bloque
    cpb = max(1, int(round(block_y / cell)))
    nb = int(math.ceil(ny / cpb))
    pad = nb * cpb - ny
    Sp = np.pad(S2, ((0, 0), (0, pad))).reshape(nz, nb, cpb)
    ncols = np.full(nb, cpb, np.float64)
    ncols[-1] = cpb - pad
    frac = Sp.sum(axis=2) / ncols[None, :]
    if smooth_rows > 1:
        k = np.ones(smooth_rows) / smooth_rows
        frac_s = np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), 0, frac)
    else:
        frac_s = frac
    band = frac_s >= frac_thr
    segs = []
    for b in range(nb):
        c0, c1 = b * cpb, min(ny, (b + 1) * cpb)
        for v, a, e in _runs(band[:, b]):
            if not v:
                continue
            rows = np.flatnonzero(frac[a:e, b] >= 0.5 * frac_thr) + a
            if len(rows) == 0:
                continue
            r0, r1 = int(rows.min()), int(rows.max()) + 1
            # relieve mediano por fila; se parte la corrida donde el relieve cambia de nivel (dos
            # elementos superpuestos en cota sin valle entre ellos, p. ej. un elemento flotante bajo la defensa)
            Ssub = S2[r0:r1, c0:c1]
            Rsub = np.where(Ssub, R2[r0:r1, c0:c1], np.nan)
            nrow = Ssub.sum(1)
            with np.errstate(all="ignore"):
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    rmed = np.nanmedian(Rsub, axis=1)
            rmed[nrow < 3] = np.nan
            if np.isfinite(rmed).sum() >= 3:
                rs = rmed.copy()
                for i in range(len(rmed)):
                    w_ = rmed[max(0, i - 1): i + 2]
                    w_ = w_[np.isfinite(w_)]
                    rs[i] = np.median(w_) if len(w_) else np.nan
                cuts = [0]
                last = None
                for i in range(len(rs)):
                    if not np.isfinite(rs[i]):
                        continue
                    if last is not None and abs(rs[i] - rs[last]) > max(0.06, 0.2 * max(rs[i], rs[last])):
                        cuts.append(i)
                    last = i
                cuts.append(len(rs))
            else:
                cuts = [0, r1 - r0]
            for q0, q1 in zip(cuts[:-1], cuts[1:]):
                sub = Ssub[q0:q1]
                rr, cc = np.nonzero(sub)
                if len(rr) < 0.2 * (c1 - c0):
                    continue
                cells = (rr + r0 + q0) * ny + (cc + c0)
                rel = R2.ravel()[cells]
                thick = (rr.max() - rr.min() + 1) * cell
                Rm = float(np.median(rel))
                if thick > max_h_thick or Rm < min_line_relief:
                    continue
                segs.append({"b": b, "r0": int(r0 + q0 + rr.min()), "r1": int(r0 + q0 + rr.max() + 1),
                             "cells": cells, "R_med": Rm})
    # ---------------- enlace de segmentos de bloques contiguos (misma cota, relieve similar)
    n = len(segs)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    by_block = {}
    for i, s_ in enumerate(segs):
        by_block.setdefault(s_["b"], []).append(i)
    for i, s_ in enumerate(segs):
        for j in by_block.get(s_["b"] + 1, []):
            t_ = segs[j]
            overlap = min(s_["r1"], t_["r1"]) - max(s_["r0"], t_["r0"])
            if overlap >= -1 and abs(s_["R_med"] - t_["R_med"]) <= max(0.05, 0.2 * max(s_["R_med"], t_["R_med"])):
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    pieces = []
    keepH = np.zeros(nz * ny, bool)
    for members in groups.values():
        cells = np.unique(np.concatenate([segs[i]["cells"] for i in members]))
        pc = _piece_from_cells(grid, cells, R2, D2)
        if pc["length"] < min_h_len:
            continue
        keepH[cells] = True
        pieces.append(pc)
    # ---------------- piezas verticales esbeltas
    Sv = S2 & ~keepH.reshape(nz, ny)
    kb = max(3, 2 * int(round(bridge / cell / 2.0)) + 1)
    kv = max(3, int(round(min_v_len / cell)))
    Vc = _morph(_morph(Sv, cv2.MORPH_CLOSE, (kb, 3)), cv2.MORPH_OPEN, (kv, 1))
    nV, labV = cv2.connectedComponents(Vc.astype(np.uint8), connectivity=8)
    labV = np.where(Sv, labV, 0)
    verts = []
    keepV = np.zeros(nz * ny, bool)
    for lab, cells in _group_cells(labV).items():
        rz, cy = np.divmod(cells, ny)
        width = (cy.max() - cy.min() + 1) * cell
        nrows = rz.max() - rz.min() + 1
        height = nrows * cell
        fill = len(np.unique(rz)) / nrows
        if width > max_v_width or height < min_v_len or fill < min_v_fill or \
                np.median(R2.ravel()[cells]) < min_vert_relief:
            continue
        keepV[cells] = True
        verts.append({"cells": cells, "Yc": float(grid.y0 + (cy.mean() + 0.5) * cell), "width": float(width),
                      "Z0": float(grid.z0 + rz.min() * cell), "Z1": float(grid.z0 + (rz.max() + 1) * cell),
                      "fill": float(fill), "R_med": float(np.median(R2.ravel()[cells])),
                      "d_max": float(np.max(D2.ravel()[cells]))})
    return {"sal": sal, "valid": valid, "R": R, "D": dmax, "pieces": pieces, "verts": verts, "H": keepH, "V": keepV,
            "params": {"block_y": block_y, "frac_thr": frac_thr, "smooth_rows": smooth_rows, "min_h_len": min_h_len,
                       "max_h_thick": max_h_thick, "min_line_relief": min_line_relief, "bridge": bridge,
                       "min_v_len": min_v_len, "max_v_width": max_v_width, "min_vert_relief": min_vert_relief,
                       "min_v_fill": min_v_fill}}


def _thin_components(mask_flat: np.ndarray, grid, max_thick: float = 0.8, min_len: float = 0.0):
    """Celdas de `mask_flat` que pertenecen a componentes (tras un cierre morfológico corto) delgadas en Z
    POR COLUMNA (espesor mediano ≤ max_thick, admite líneas inclinadas) y de longitud en Y ≥ min_len."""
    nz, ny = grid.nz, grid.ny
    if not mask_flat.any():
        return np.zeros_like(mask_flat)
    m2 = mask_flat.reshape(nz, ny).astype(np.uint8)
    kz = max(3, 2 * int(round(0.05 / grid.cell)) + 1)
    ky = max(3, 2 * int(round(0.15 / grid.cell)) + 1)
    closed = cv2.morphologyEx(m2, cv2.MORPH_CLOSE, np.ones((kz, ky), np.uint8))
    nc, lab, stats, _ = cv2.connectedComponentsWithStats(closed, connectivity=8)
    labf = np.where(mask_flat, lab.ravel(), 0)
    idx = np.flatnonzero(labf > 0)
    rz, cy = np.divmod(idx, ny)
    lv = labf[idx].astype(np.int64)
    key = lv * ny + cy
    uk, inv = np.unique(key, return_inverse=True)
    rmin = np.full(len(uk), nz, np.int64)
    rmax = np.full(len(uk), -1, np.int64)
    np.minimum.at(rmin, inv, rz)
    np.maximum.at(rmax, inv, rz)
    th = (rmax - rmin + 1) * grid.cell
    lab_of_key = uk // ny
    ul, li = np.unique(lab_of_key, return_inverse=True)
    med = np.zeros(len(ul))
    order = np.argsort(li, kind="stable")
    cut = np.r_[0, np.flatnonzero(np.diff(li[order])) + 1, len(order)]
    for a, b in zip(cut[:-1], cut[1:]):
        med[li[order[a]]] = np.median(th[order[a:b]])
    good = np.zeros(nc, bool)
    width = stats[:, cv2.CC_STAT_WIDTH] * grid.cell
    good[ul] = (med <= max_thick) & (width[ul] >= min_len)
    return good[labf] & mask_flat


def _grow(cls_mask: np.ndarray, cand: np.ndarray, grid, iters: int = 2):
    """Crecimiento por vecindad 3×3: celdas candidatas contiguas a la clase (bordes del mismo elemento)."""
    nz, ny = grid.nz, grid.ny
    cur = cls_mask.copy()
    add = np.zeros_like(cls_mask)
    for _ in range(iters):
        dil = cv2.dilate(cur.reshape(nz, ny).astype(np.uint8), np.ones((3, 3), np.uint8)).ravel() > 0
        new = dil & cand & ~cur
        if not new.any():
            break
        cur |= new
        add |= new
    return add


def fixed_anomalies(grid, st, ln, li, cell_class, cell_line, up: float = 0.15, down: float = 0.10, min_len_low: float = 0.5):
    """Anomalías de una defensa fija: tramos donde el frente sobresale > `up` m sobre el relieve típico de la
    línea (posible panel desplazado, extremo levantado o accesorio) o queda retraído > `down` m en ≥
    `min_len_low` m (posible desgaste o panel dañado). Por columna Y: relieve máximo / mediano."""
    nz, ny = grid.nz, grid.ny
    cell = grid.cell
    sel = np.flatnonzero((cell_class == CLS_FIXED) & (cell_line == li))
    if len(sel) == 0:
        return []
    rz, cy = np.divmod(sel, ny)
    R = st["R"][sel]
    uc, inv = np.unique(cy, return_inverse=True)
    cmax = np.full(len(uc), -np.inf)
    np.maximum.at(cmax, inv, R)
    o = np.lexsort((R, inv))
    cnt = np.bincount(inv)
    starts = np.r_[0, np.cumsum(cnt)[:-1]]
    cmed = R[o][starts + (cnt - 1) // 2]
    from .util import group_argmax
    am = group_argmax(inv, R, len(uc))
    zmax = grid.z0 + (rz[np.clip(am, 0, None)] + 0.5) * cell
    out = []
    for kind, flag in (("SOBRESALE", cmax - ln["R_med"] > up), ("RETRAÍDO", cmed < ln["R_med"] - down)):
        cols = uc[flag]
        if len(cols) == 0:
            continue
        runs = np.split(np.arange(len(cols)), np.flatnonzero(np.diff(cols) > 2) + 1)
        for r_ in runs:
            c0, c1 = cols[r_[0]], cols[r_[-1]]
            L_ = (c1 - c0 + 1) * cell
            if kind == "RETRAÍDO" and L_ < min_len_low:
                continue
            if kind == "SOBRESALE" and len(r_) < 2:
                continue                     # una sola columna (2.5 cm): no distinguible de un punto ruidoso
            ii = np.flatnonzero(flag)[r_]
            j = ii[np.argmax(cmax[ii])] if kind == "SOBRESALE" else ii[np.argmin(cmed[ii])]
            out.append({"kind": kind, "Y0": float(grid.y0 + c0 * cell), "Y1": float(grid.y0 + (c1 + 1) * cell),
                        "length_m": float(L_), "R_extreme": float(cmax[j] if kind == "SOBRESALE" else cmed[j]),
                        "dR_mm": float(((cmax[j] if kind == "SOBRESALE" else cmed[j]) - ln["R_med"]) * 1000.0),
                        "Y_at": float(grid.y0 + (uc[j] + 0.5) * cell), "Z_at": float(zmax[j])})
    out.sort(key=lambda a: a["Y0"])
    return out


def _group_lines(pieces, dz=0.15, rel_tol=0.2, abs_tol=0.05):
    """Agrupa piezas horizontales en líneas: misma cota (±dz) y relieve similar (enlace simple)."""
    n = len(pieces)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    if n:
        Zc = np.array([p["Zc"] for p in pieces])
        Rm = np.array([p["R_med"] for p in pieces])
        for i in range(n):
            j = np.flatnonzero((np.abs(Zc - Zc[i]) <= dz) &
                               (np.abs(Rm - Rm[i]) <= np.maximum(abs_tol, rel_tol * np.maximum(Rm, Rm[i]))))
            for k in j.tolist():
                ri, rk = find(i), find(k)
                if ri != rk:
                    parent[rk] = ri
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


def _line_stats(grid, st, members, analyzed_len):
    nz, ny = grid.nz, grid.ny
    cell = grid.cell
    pcs = [st["pieces"][i] for i in members]
    cols = np.concatenate([p["cols"] for p in pcs])
    rmin = np.concatenate([p["rmin"] for p in pcs])
    rmax = np.concatenate([p["rmax"] for p in pcs])
    rmean = np.concatenate([p["rmean"] for p in pcs])
    o = np.argsort(cols, kind="stable")
    cols, rmin, rmax, rmean = cols[o], rmin[o], rmax[o], rmean[o]
    # una entrada por columna (si dos piezas comparten columna, se toma la de menor fila inferior)
    uc, first = np.unique(cols, return_index=True)
    bot = np.minimum.reduceat(rmin, first)
    top = np.maximum.reduceat(rmax, first)
    cen = np.add.reduceat(rmean, first) / np.diff(np.r_[first, len(cols)])
    Yc = grid.y0 + (uc + 0.5) * cell
    Zcen = grid.z0 + (cen + 0.5) * cell
    slope = _robust_slope(Yc, Zcen)
    spread = float(np.percentile(Zcen, 95) - np.percentile(Zcen, 5)) if len(Zcen) > 2 else 0.0
    # ¿hay CARA de pared observada bajo la línea? (celdas con datos y SIN saliente en la ventana de
    # 0.15–0.80 m bajo su borde inferior; un elemento flotante debajo no cuenta como cara)
    V2 = (st["valid"] & ~st["sal"]).reshape(nz, ny)
    cumv = np.cumsum(V2, axis=0)
    r1 = np.clip(bot - int(round(0.15 / cell)), -1, nz - 1)
    r0 = np.clip(bot - int(round(0.80 / cell)), 0, nz - 1)
    cnt_below = np.where(r1 >= 0, cumv[np.maximum(r1, 0), uc] - np.where(r0 > 0, cumv[np.maximum(r0 - 1, 0), uc], 0), 0)
    f_lb = float(np.mean(cnt_below == 0)) if len(uc) else 0.0
    cells = np.concatenate([p["cells"] for p in pcs])
    rel = st["R"][cells]
    return {"members": members, "cols": uc, "bot": bot, "top": top, "Zcen_col": Zcen,
            "Zc": float(np.median(Zcen)), "Z_lo": float(grid.z0 + np.percentile(bot, 10) * cell),
            "Z_hi": float(grid.z0 + (np.percentile(top, 90) + 1) * cell),
            "Y0": float(Yc.min() - cell / 2), "Y1": float(Yc.max() + cell / 2),
            "length_m": float(len(uc) * cell), "coverage": float(len(uc) * cell / max(analyzed_len, 1e-9)),
            "slope_m_per_m": float(slope), "z_spread_m": spread, "f_lower_boundary": f_lb,
            "R_med": float(np.median(rel)), "R_p95": float(np.percentile(rel, 95)),
            "R_max": float(np.max(rel)), "D_med": float(np.median(st["D"][cells])),
            "D_max": float(np.max(st["D"][cells])), "n_pieces": len(pcs), "cells": cells}


# --------------------------------------------------------------------------------------
# Análisis conjunto de ambas paredes
# --------------------------------------------------------------------------------------
def analyze_fender_system(grid, G: dict, analyzed_len: float, log, dz_lr: float = 0.0, ztol: float = 0.10,
                          min_line_relief: float = 0.10) -> dict:
    """dz_lr: desfase vertical estimado entre cadenas (datos de la pared derecha − datos de la izquierda,
    ver registration.z_consistency); se usa SOLO para comparar cotas entre paredes."""
    out = {"dz_lr_used_m": float(dz_lr)}
    for side in (-1, +1):
        st = wall_structures(grid, G[side]["rast"], G[side]["base"], G[side]["tol"], min_line_relief=min_line_relief)
        lines = [_line_stats(grid, st, m, analyzed_len) for m in _group_lines(st["pieces"])]
        out[side] = {"st": st, "lines": lines}
    # ---------------- clasificación de líneas
    #   (la estabilidad de cota solo se evalúa en líneas de ≥ 10 m de extensión; en tramos cortos la
    #    pendiente no es significativa)
    for side in (-1, +1):
        for ln in out[side]["lines"]:
            ext = ln["Y1"] - ln["Y0"]
            ln["long"] = ln["length_m"] >= 10.0                       # longitud CUBIERTA por el elemento
            testable = ext >= 10.0 and ln["length_m"] >= 5.0
            ln["stable"] = (not testable) or ((ln["z_spread_m"] <= 0.25) and (abs(ln["slope_m_per_m"]) <= 1e-3))
            ln["at_water"] = ln["f_lower_boundary"] >= 0.5
    for side in (-1, +1):
        other = [o for o in out[-side]["lines"] if o["long"]]
        for ln in out[side]["lines"]:
            why = []
            if ln["at_water"] or not ln["stable"]:
                ln["cls"] = CLS_WATER
                if ln["at_water"]:
                    why.append(f"bajo su borde inferior no hay pared observada en el {ln['f_lower_boundary']*100:.0f} % de su "
                               "longitud (límite inferior de datos = superficie del agua)")
                if not ln["stable"]:
                    why.append(f"su cota varía a lo largo de Y (pendiente {ln['slope_m_per_m']*1000:.2f} mm/m, dispersión "
                               f"p5–p95 {ln['z_spread_m']:.2f} m): sigue el nivel del agua")
            else:
                # cota de la otra pared expresada en el datum de esta pared (corrige el desfase entre cadenas):
                # pared izquierda: Z_der − dz ; pared derecha: Z_izq + dz
                cp = [o for o in other if o["stable"] and not o["at_water"]
                      and abs(o["Zc"] + side * dz_lr - ln["Zc"]) <= ztol
                      and abs(o["R_med"] - ln["R_med"]) <= max(0.06, 0.25 * max(o["R_med"], ln["R_med"]))]
                if cp:
                    ln["cls"] = CLS_FIXED
                    why.append(f"cota estable (dispersión {ln['z_spread_m']:.2f} m), pared observada bajo ella y línea a la "
                               f"misma cota en la pared opuesta (Z {cp[0]['Zc']:.2f} m"
                               + (f"; comparación corregida por el desfase vertical entre cadenas {dz_lr*1000:+.0f} mm" if dz_lr else "")
                               + ")")
                else:
                    ln["cls"] = None
            ln["why"] = why
    def family_relief(cls):
        """Relieve típico de una familia: mediana ponderada por celdas (dominan las líneas largas)."""
        vals = [out[s]["st"]["R"][ln["cells"]] for s in (-1, +1) for ln in out[s]["lines"]
                if ln.get("cls") == cls and ln["long"]]
        return float(np.median(np.concatenate(vals))) if vals else None
    rw = family_relief(CLS_WATER)
    rf = family_relief(CLS_FIXED)
    out["family_relief_m"] = {"LÍNEA DE AGUA": rw, "DEFENSA FIJA": rf}
    for side in (-1, +1):
        for ln in out[side]["lines"]:
            if ln.get("cls") is not None:
                continue
            if rw is not None and abs(ln["R_med"] - rw) <= max(0.05, 0.15 * rw) and \
                    (rf is None or abs(ln["R_med"] - rf) > abs(ln["R_med"] - rw)):
                ln["cls"] = CLS_WATER
                ln["why"].append(f"cota estable sin contraparte en la pared opuesta; relieve {ln['R_med']*1000:.0f} mm igual al de "
                                 f"los elementos en la línea de agua ({rw*1000:.0f} mm): misma sección, observada a otro nivel del agua")
            else:
                ln["cls"] = CLS_HORIZ
                ln["why"].append("cota estable, sin contraparte en la pared opuesta ni similitud con las líneas de agua: "
                                 "tipo por confirmar")
    # tercer estimador del desfase vertical entre cadenas: cotas de las defensas fijas largas
    fl = [l_ for l_ in out[-1]["lines"] if l_.get("cls") == CLS_FIXED and l_["long"]]
    fr = [l_ for l_ in out[+1]["lines"] if l_.get("cls") == CLS_FIXED and l_["long"]]
    if fl and fr:
        a = max(fl, key=lambda l_: l_["length_m"])
        b = min(fr, key=lambda l_: abs(l_["Zc"] - dz_lr - a["Zc"]))
        out["dz_fender_m"] = float(b["Zc"] - a["Zc"])
        log(f"  Desfase vertical entre cadenas según las defensas fijas: {out['dz_fender_m']*1000:+.0f} mm "
            f"({a['Zc']:.3f} m izq. / {b['Zc']:.3f} m der.)")
    # piezas cortas (< 5 m) dentro de la banda de una defensa fija larga de la misma pared: son paneles,
    # bordes o tramos desgastados de esa misma defensa -> se integran a su línea
    for side in (-1, +1):
        mains = [l_ for l_ in out[side]["lines"] if l_.get("cls") == CLS_FIXED and l_["long"]]
        keep_lines = []
        for ln in out[side]["lines"]:
            tgt = None
            if ln not in mains and ln["length_m"] < 5.0 and ln.get("cls") in (CLS_FIXED, CLS_HORIZ):
                for m_ in mains:
                    if m_["Z_lo"] - 0.05 <= ln["Zc"] <= m_["Z_hi"] + 0.05:
                        tgt = m_
                        break
            if tgt is None:
                keep_lines.append(ln)
                continue
            tgt["cells"] = np.concatenate([tgt["cells"], ln["cells"]])
            tgt["n_pieces"] += ln["n_pieces"]
            tgt["merged_short_pieces"] = tgt.get("merged_short_pieces", 0) + ln["n_pieces"]
            cols = np.unique(np.r_[tgt["cols"], ln["cols"]])
            tgt["length_m"] = float(len(cols) * grid.cell)
            tgt["coverage"] = float(tgt["length_m"] / max(analyzed_len, 1e-9))
            tgt["cols"] = cols
        out[side]["lines"] = keep_lines
    # ---------------- identificadores de línea, clases por celda y huecos
    for side in (-1, +1):
        code = "L" if side == -1 else "R"
        st = out[side]["st"]
        n = grid.n
        cell_class = np.full(n, -1, np.int8)
        cell_class[st["sal"]] = CLS_SALIENT
        cell_line = np.full(n, -1, np.int32)
        lines = sorted(out[side]["lines"], key=lambda l_: (l_["cls"], -l_["length_m"]))
        cnt = {}
        for li, ln in enumerate(lines):
            cnt[ln["cls"]] = cnt.get(ln["cls"], 0) + 1
            ln["ID"] = f"{code}-{LINE_CODES[ln['cls']]}{cnt[ln['cls']]:02d}"
            ln["index"] = li
            ln["element"] = ELEMENT_NAMES[ln["cls"]]
            cell_class[ln["cells"]] = ln["cls"]
            cell_line[ln["cells"]] = li
        cell_class[st["V"]] = CLS_VERT
        # firma de sección a nivel de CELDA: fragmentos dispersos del mismo elemento que no alcanzaron la
        # ocupación de banda (p. ej. franjas de un elemento flotante a niveles intermedios del agua)
        fam = out.get("family_relief_m", {})
        rf, rw = fam.get("DEFENSA FIJA"), fam.get("LÍNEA DE AGUA")
        Rr = np.nan_to_num(st["R"], nan=-1.0)
        free = st["sal"] & (cell_class == CLS_SALIENT)
        n_sig = {"DEFENSA FIJA": 0, "LÍNEA DE AGUA": 0}
        zc_cells = np.repeat(grid.zc, grid.ny)
        if rf:
            for li, ln in enumerate(lines):
                if ln["cls"] != CLS_FIXED or not ln["long"]:
                    continue
                band = (zc_cells >= ln["Z_lo"] - 0.10) & (zc_cells <= ln["Z_hi"] + 0.10)
                m = free & band & (Rr >= 0.6 * rf) & (Rr <= 1.4 * rf)
                m |= _grow(m | ((cell_class == CLS_FIXED) & (cell_line == li)), free & band & (Rr >= 0.3 * rf), grid)
                cell_class[m] = CLS_FIXED
                cell_line[m] = li
                free &= ~m
                n_sig["DEFENSA FIJA"] += int(m.sum())
        if rf and rw:
            # celdas de una defensa fija con relieve muy superior al de la defensa y propio de la línea de
            # agua, en componentes horizontales ALARGADAS (≥ 1 m): elemento flotante adosado bajo la
            # defensa. Un objeto corto que sobresale de la defensa sigue siendo parte de ella (anomalía).
            hi = (cell_class == CLS_FIXED) & (Rr > 1.4 * rf) & (Rr >= 0.7 * rw) & (Rr <= 1.4 * rw)
            hi = _thin_components(hi, grid, max_thick=0.8, min_len=1.0)
            cell_class[hi] = CLS_WATER
            cell_line[hi] = -1
            n_sig["LÍNEA DE AGUA"] += int(hi.sum())
        if rw:
            # umbral de firma: 0.7·rw dentro de las bandas de defensa fija (no confundir con la defensa) y
            # 0.5·rw fuera de ellas
            in_fx = np.zeros_like(free)
            for ln in lines:
                if ln["cls"] == CLS_FIXED and ln["long"]:
                    in_fx |= (zc_cells >= ln["Z_lo"] - 0.10) & (zc_cells <= ln["Z_hi"] + 0.10)
            lo = np.where(in_fx, 0.7 * rw, 0.5 * rw)
            m = free & (Rr >= lo) & (Rr <= 1.4 * rw)
            m = _thin_components(m, grid, max_thick=0.8, min_len=0.0)
            m |= _grow(m | (cell_class == CLS_WATER), free & ~m & (Rr >= 0.3 * rw), grid)
            cell_class[m] = CLS_WATER
            free &= ~m
            n_sig["LÍNEA DE AGUA"] += int(m.sum())
            # bordes del elemento flotante junto a la superficie del agua: piezas delgadas (≤ 0.3 m) con
            # relieve ≥ 0.3·rw a menos de 0.4 m sobre la celda observada más baja de su columna
            V2 = st["valid"].reshape(grid.nz, grid.ny)
            has = V2.any(0)
            low_row = np.where(has, np.argmax(V2, axis=0), grid.nz)
            row_of = np.repeat(np.arange(grid.nz), grid.ny)
            col_of = np.tile(np.arange(grid.ny), grid.nz)
            near_bottom = (row_of - low_row[col_of]) * grid.cell <= 0.4
            m2 = free & ~in_fx & near_bottom & (Rr >= 0.3 * rw) & (Rr <= 1.4 * rw)
            m2 = _thin_components(m2, grid, max_thick=0.3, min_len=0.0)
            cell_class[m2] = CLS_WATER
            free &= ~m2
            n_sig["LÍNEA DE AGUA"] += int(m2.sum())
        out[side]["signature_cells"] = n_sig
        for li, ln in enumerate(lines):
            ln["anomalies"] = fixed_anomalies(grid, st, ln, li, cell_class, cell_line) \
                if (ln["cls"] == CLS_FIXED and ln["long"]) else []
        verts = sorted(st["verts"], key=lambda v: v["Yc"])
        for k, v in enumerate(verts):
            mates = [w for w in verts if w is not v and 1.0 <= abs(w["Yc"] - v["Yc"]) <= 2.5 and
                     min(v["Z1"], w["Z1"]) - max(v["Z0"], w["Z0"]) >= 0.5 * min(v["Z1"] - v["Z0"], w["Z1"] - w["Z0"])]
            v["pair_dY"] = float(min(abs(w["Yc"] - v["Yc"]) for w in mates)) if mates else None
        out[side]["lines"] = lines
        out[side]["verts"] = verts
        out[side]["cell_class"] = cell_class
        out[side]["cell_line"] = cell_line
        for ln in lines:
            # huecos: defensas fijas a lo largo de TODO el tramo; líneas horizontales largas dentro de su extensión
            if ln["cls"] == CLS_FIXED and ln["long"]:
                ln["gaps"], ln["joints"], ln["status_counts"] = _line_gaps(grid, st, ln, cell_class, cell_line)
            elif ln["cls"] == CLS_HORIZ and ln["long"]:
                ln["gaps"], ln["joints"], ln["status_counts"] = _line_gaps(grid, st, ln, cell_class, cell_line,
                                                                           within_extent=True)
            else:
                ln["gaps"], ln["joints"], ln["status_counts"] = [], 0, {}
        nfix = sum(l_["cls"] == CLS_FIXED for l_ in lines)
        nwat = sum(l_["cls"] == CLS_WATER for l_ in lines)
        nh = sum(l_["cls"] == CLS_HORIZ for l_ in lines)
        ns = out[side].get("signature_cells", {})
        log(f"  Sistema de defensas, pared {'izquierda' if side == -1 else 'derecha'}: {len(st['pieces'])} piezas horizontales "
            f"en {len(lines)} líneas (defensa fija {nfix}, línea de agua {nwat}, horizontal por confirmar {nh}); "
            f"{len(verts)} elementos verticales esbeltos; celdas añadidas por firma de sección: defensa fija "
            f"{ns.get('DEFENSA FIJA', 0):,}, línea de agua {ns.get('LÍNEA DE AGUA', 0):,}")
        for ln in lines:
            log(f"    {ln['ID']} {ln['element']}: Z {ln['Z_lo']:.2f}–{ln['Z_hi']:.2f} (centro {ln['Zc']:.2f}); relieve mediano "
                f"{ln['R_med']*1000:.0f} mm; longitud con elemento {ln['length_m']:.1f} m ({ln['coverage']*100:.0f} % del tramo); "
                f"{ln['n_pieces']} piezas" + (f"; huecos ≥ 0.5 m: {len(ln['gaps'])}" if ln["cls"] != CLS_WATER else "")
                + (f"; anomalías: {sum(a_['kind'] == 'SOBRESALE' for a_ in ln['anomalies'])} sobresalen, "
                   f"{sum(a_['kind'] == 'RETRAÍDO' for a_ in ln['anomalies'])} retraídas" if ln.get("anomalies") else ""))
    return out


def _line_gaps(grid, st, ln, cell_class, cell_line, min_gap=0.5, within_extent=False):
    """Estado por columna dentro de la banda de la línea: E = elemento, F = cara visible sin elemento
    (hueco/faltante), O = otro saliente, N = sin datos. Devuelve huecos F ≥ min_gap y nº de juntas."""
    nz, ny = grid.nz, grid.ny
    cell = grid.cell
    r0 = max(0, int(math.floor((ln["Z_lo"] - grid.z0) / cell)))
    r1 = min(nz, int(math.ceil((ln["Z_hi"] - grid.z0) / cell)))
    if r1 <= r0:
        return [], 0, {}
    li = ln["index"]
    CL = cell_class.reshape(nz, ny)[r0:r1]
    LN = cell_line.reshape(nz, ny)[r0:r1]
    V2 = st["valid"].reshape(nz, ny)[r0:r1]
    has_el = (LN == li).any(0)
    n_valid = V2.sum(0)
    other_sal = ((CL >= 0) & (LN != li)).any(0)
    band = r1 - r0
    status = np.full(ny, "N", dtype="<U1")
    status[(n_valid >= 0.5 * band) & ~other_sal] = "F"
    status[other_sal] = "O"
    status[has_el] = "E"
    gaps = []
    joints = 0
    c0 = int(math.floor((ln["Y0"] - grid.y0) / cell))
    c1 = int(math.ceil((ln["Y1"] - grid.y0) / cell))
    if within_extent:
        status[:max(0, c0)] = "N"
        status[min(ny, c1):] = "N"
    runs = _runs(status)
    for k, (v, a, b) in enumerate(runs):
        if v != "F":
            continue
        L_ = (b - a) * cell
        inside = a >= c0 and b <= c1
        if L_ >= min_gap:
            gaps.append({"Y0": grid.y0 + a * cell, "Y1": grid.y0 + b * cell, "length_m": L_,
                         "between_elements": bool(inside and k > 0 and k < len(runs) - 1 and runs[k - 1][0] == "E"
                                                  and runs[k + 1][0] == "E")})
        elif inside:
            joints += 1
    counts = {s: float((status == s).sum() * cell) for s in ("E", "F", "O", "N")}
    return gaps, joints, counts


def classify_protrusion(p: dict, cell_class: np.ndarray, cell_line: np.ndarray, lines: list, verts: list,
                        family: dict | None = None):
    """Asigna a la protuberancia su clase de elemento (la de sus celdas) y su línea.

    Firma de sección (fragmentos dispersos que no alcanzaron a formar banda): un saliente genérico se
    reclasifica como
      DEFENSA FIJA   si está dentro de la banda de cota de una defensa fija larga de la misma pared
                     (±0.10 m) y su relieve mediano es 0.6–1.4 veces el de la familia de defensas fijas;
      LÍNEA DE AGUA  si su relieve mediano es 0.7–1.4 veces el de la familia de elementos en la línea de
                     agua y su altura es ≤ 0.8 m (un abombamiento del concreto de esa magnitud y forma no
                     es plausible).
    Las celdas reclasificadas se marcan en cell_class (para las variantes de luz libre y los mapas)."""
    cc = cell_class[p["cells"]]
    cc = cc[cc >= 0]
    if len(cc) == 0:
        cls = CLS_SALIENT
    else:
        vals, cnt = np.unique(cc, return_counts=True)
        cls = int(vals[np.argmax(cnt)])
    p["fender_line"] = ""
    p["front_vs_line_mm"] = float("nan")
    fam = family or {}
    if cls == CLS_SALIENT and p["kind"] == "SALIENTE":
        rf, rw = fam.get("DEFENSA FIJA"), fam.get("LÍNEA DE AGUA")
        rm = p.get("relief_median", 0.0)
        hgt = p["Z_max"] - p["Z_min"]
        new, why, tgt = None, "", None
        if rf:
            for ln in lines:
                if ln["cls"] == CLS_FIXED and ln["long"] and p["Z_min"] >= ln["Z_lo"] - 0.10 and \
                        p["Z_max"] <= ln["Z_hi"] + 0.10 and 0.6 * rf <= rm <= 1.4 * rf:
                    new, tgt = CLS_FIXED, ln
                    why = (f"fragmento en la banda de {ln['ID']} con relieve {rm*1000:.0f} mm (familia de defensas fijas "
                           f"{rf*1000:.0f} mm)")
                    break
        if new is None and rw and 0.7 * rw <= rm <= 1.4 * rw and hgt <= 0.8:
            new = CLS_WATER
            cand = [ln for ln in lines if ln["cls"] == CLS_WATER and ln["long"] and abs(ln["Zc"] - p["Z_center"]) <= 0.5]
            tgt = min(cand, key=lambda ln: abs(ln["Zc"] - p["Z_center"])) if cand else None
            why = (f"fragmento con relieve {rm*1000:.0f} mm, igual a la sección de los elementos en la línea de agua "
                   f"({rw*1000:.0f} mm), y altura {hgt:.2f} m")
        if new is not None:
            cls = new
            cell_class[p["cells"]] = new
            p["notes"] = ((p.get("notes") or "") + ("; " if p.get("notes") else "") + "clasificado por firma de sección: " + why)
            if tgt is not None:
                p["fender_line"] = tgt["ID"]
                p["front_vs_line_mm"] = (rm - tgt["R_med"]) * 1000.0
                tgt.setdefault("protrusion_ids", []).append(p.get("ID"))
    p["element_cls"] = cls
    p["element"] = ELEMENT_NAMES[cls]
    if p["fender_line"]:
        return p
    if cls in (CLS_FIXED, CLS_WATER, CLS_HORIZ):
        ll = cell_line[p["cells"]]
        ll = ll[ll >= 0]
        if len(ll):
            v, c = np.unique(ll, return_counts=True)
            ln = lines[int(v[np.argmax(c)])]
            p["fender_line"] = ln["ID"]
            p["front_vs_line_mm"] = (p["relief_median"] - ln["R_med"]) * 1000.0
            ln.setdefault("protrusion_ids", []).append(p["ID"] if "ID" in p else None)
    elif cls == CLS_VERT:
        best = None
        for v in verts:
            if abs(v["Yc"] - p["Y_center"]) < 0.5:
                if best is None or abs(v["Yc"] - p["Y_center"]) < abs(best["Yc"] - p["Y_center"]):
                    best = v
        if best is not None and best.get("pair_dY"):
            p["notes"] = ((p.get("notes") or "") + ("; " if p.get("notes") else "") +
                          f"forma par con otro elemento vertical a {best['pair_dY']:.2f} m")
    return p
