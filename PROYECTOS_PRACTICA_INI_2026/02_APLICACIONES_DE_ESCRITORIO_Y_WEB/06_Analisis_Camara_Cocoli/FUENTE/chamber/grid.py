# -*- coding: utf-8 -*-
"""
Rejillas (Y, Z) sobre el plano de cada pared (vista desarrollada).

Cada celda guarda estadísticos de la desviación d (+ hacia el interior) de los puntos medidos que
caen en ella, SIN interpolar: una celda sin puntos es NO DATA.

- dmax / imax      : máxima intrusión (puntos filtrados) y el índice del punto que la produce.
- dmax_raw         : máxima intrusión con TODOS los puntos (RAW), para validación.
- dmed             : mediana (superficie robusta de la celda).
- cnt / cnt_raw    : puntos filtrados / RAW.
- base (B)         : superficie base de la pared = plano ajustado + desplazamiento lento b(Y)
                     estimado con celdas de cara lisa (excluye bandas, rebajes y nichos).
- tol              : tolerancia local = k·σ_ruido local (parches de cara lisa vecinos), con piso.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math

import numpy as np

from .util import group_argmax, group_count, group_max, group_median, group_percentile


class Grid2D:
    def __init__(self, y0: float, y1: float, z0: float, z1: float, cell: float):
        self.cell = float(cell)
        self.y0 = float(y0)
        self.z0 = float(z0)
        self.ny = int(math.ceil((y1 - y0) / cell))
        self.nz = int(math.ceil((z1 - z0) / cell))
        self.n = self.ny * self.nz

    def index(self, Y, Z):
        iy = np.floor((np.asarray(Y) - self.y0) / self.cell).astype(np.int64)
        iz = np.floor((np.asarray(Z) - self.z0) / self.cell).astype(np.int64)
        ok = (iy >= 0) & (iy < self.ny) & (iz >= 0) & (iz < self.nz)
        return iz * self.ny + iy, ok

    @property
    def yc(self):
        return self.y0 + (np.arange(self.ny) + 0.5) * self.cell

    @property
    def zc(self):
        return self.z0 + (np.arange(self.nz) + 0.5) * self.cell

    def centers_flat(self):
        Yc = np.tile(self.yc, self.nz)
        Zc = np.repeat(self.zc, self.ny)
        return Yc, Zc

    def to2d(self, a):
        return np.asarray(a).reshape(self.nz, self.ny)

    def extent(self):
        return [self.y0, self.y0 + self.ny * self.cell, self.z0, self.z0 + self.nz * self.cell]

    def as_dict(self):
        return {"cell": self.cell, "y0": self.y0, "z0": self.z0, "ny": self.ny, "nz": self.nz}


def rasterize_wall(grid: Grid2D, Y, Z, d, keep, d_rel=None, d_asis=None, raw_sel=None) -> dict:
    """Estadísticos por celda. `keep` = puntos filtrados (no aislados). `raw_sel` (opcional) restringe el
    conjunto RAW (p. ej. en modo solo concreto, RAW = todos los puntos de concreto, incluidos aislados)."""
    key, ok = grid.index(Y, Z)
    n = grid.n
    r = {}
    okr = ok if raw_sel is None else (ok & raw_sel)
    kr = key[okr]
    r["cnt_raw"] = group_count(kr, n)
    idx_ok = np.flatnonzero(okr)
    r["dmax_raw"] = group_max(kr, d[okr], n)
    am = group_argmax(kr, d[okr], n)
    r["imax_raw"] = np.where(am >= 0, idx_ok[np.clip(am, 0, None)], -1)
    okf = ok & keep
    kf = key[okf]
    idx_f = np.flatnonzero(okf)
    r["cnt"] = group_count(kf, n)
    r["dmax"] = group_max(kf, d[okf], n)
    am = group_argmax(kf, d[okf], n)
    r["imax"] = np.where(am >= 0, idx_f[np.clip(am, 0, None)], -1)
    r["dmed"] = group_median(kf, d[okf], n)
    r["dp90"] = group_percentile(kf, d[okf], n, 90.0)
    r["dmin"] = -group_max(kf, -d[okf], n)
    if d_rel is not None:
        r["dmed_rel"] = group_median(kf, d_rel[okf], n)
    if d_asis is not None:
        r["dmax_asis"] = group_max(kf, d_asis[okf], n)
    r["key"] = key
    r["in_grid"] = ok
    return r


def plane_d_at(grid: Grid2D, plane: dict, side: int, half_width: float):
    """Valor de d del plano de pared ajustado en el centro de cada celda."""
    Yc, Zc = grid.centers_flat()
    x = plane["a"] + plane["b"] * Yc + plane["c"] * (Zc - plane["z_ref"])
    return (x + half_width) if side == -1 else (half_width - x)


def base_surface(grid: Grid2D, rast: dict, plane_d: np.ndarray, block_y: float = 1.0,
                 block_z: float = 1.0, plain_band: float = 0.12, min_cells: int = 10):
    """Superficie base de la pared B(Y,Z) = plano ajustado + b(Y,Z).

    b(Y,Z) = mediana, por bloque de block_y × block_z, de las celdas de CARA LISA
    (|d − plano| ≤ plain_band: excluye bandas, rebajes y nichos), suavizada con la mediana de los
    3×3 bloques vecinos e interpolada bilinealmente entre centros de bloque. Así las ondulaciones
    del paramento de escala ≥ ~1 m forman parte de la base (y se reportan como invasión de
    paramento si superan la tolerancia), y los salientes quedan como relieve sobre ella.
    Donde un bloque no tiene cara lisa se toma el bloque más cercano: es un modelo de referencia,
    NO una superficie medida (la superficie medida nunca se interpola)."""
    Yc, Zc = grid.centers_flat()
    dm = rast["dmed"]
    rel = dm - plane_d
    plain = np.isfinite(rel) & (np.abs(rel) <= plain_band) & (rast["cnt"] >= 2)
    nby = int(math.ceil(grid.ny * grid.cell / block_y))
    nbz = int(math.ceil(grid.nz * grid.cell / block_z))
    iy = np.clip(((Yc - grid.y0) / block_y).astype(np.int64), 0, nby - 1)
    iz = np.clip(((Zc - grid.z0) / block_z).astype(np.int64), 0, nbz - 1)
    kb = iz * nby + iy
    bmed = group_median(kb[plain], rel[plain], nby * nbz).reshape(nbz, nby)
    cnt = group_count(kb[plain], nby * nbz).reshape(nbz, nby)
    bmed[cnt < min_cells] = np.nan
    # suavizado: mediana de los 3×3 bloques vecinos disponibles
    pad = np.pad(bmed, 1, constant_values=np.nan)
    stack = np.stack([pad[1 + dz:1 + dz + nbz, 1 + dy:1 + dy + nby] for dz in (-1, 0, 1) for dy in (-1, 0, 1)])
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            sm = np.nanmedian(stack, axis=0)
    # relleno del MODELO: vecino más cercano en Y por fila; filas vacías toman la fila más cercana
    xs = np.arange(nby)
    for r in range(nbz):
        ok = np.isfinite(sm[r])
        if ok.any() and not ok.all():
            idx = np.flatnonzero(ok)
            pos = np.searchsorted(idx, xs)
            left = idx[np.clip(pos - 1, 0, len(idx) - 1)]
            right = idx[np.clip(pos, 0, len(idx) - 1)]
            near = np.where(np.abs(xs - left) <= np.abs(right - xs), left, right)
            sm[r] = sm[r][near]
    rows_ok = np.flatnonzero(np.isfinite(sm).all(1))
    if len(rows_ok) == 0:
        sm[:] = 0.0
    else:
        for r in range(nbz):
            if not np.isfinite(sm[r]).all():
                sm[r] = sm[rows_ok[np.argmin(np.abs(rows_ok - r))]]
    # interpolación bilineal entre centros de bloque
    yb = grid.y0 + (np.arange(nby) + 0.5) * block_y
    zb = grid.z0 + (np.arange(nbz) + 0.5) * block_z
    fy = np.clip((Yc - yb[0]) / block_y, 0, nby - 1)
    fz = np.clip((Zc - zb[0]) / block_z, 0, nbz - 1)
    y0i = np.floor(fy).astype(np.int64)
    z0i = np.floor(fz).astype(np.int64)
    y1i = np.minimum(y0i + 1, nby - 1)
    z1i = np.minimum(z0i + 1, nbz - 1)
    ty = fy - y0i
    tz = fz - z0i
    b_cell = ((1 - ty) * (1 - tz) * sm[z0i, y0i] + ty * (1 - tz) * sm[z0i, y1i] +
              (1 - ty) * tz * sm[z1i, y0i] + ty * tz * sm[z1i, y1i])
    B = plane_d + b_cell
    return {"B": B, "b_blocks": sm, "b_blocks_raw": bmed, "block_y": block_y, "block_z": block_z,
            "yb": yb, "zb": zb, "plain_cells": plain}


CLASS_EDGES_MM = [-np.inf, -100, -50, -25, -10, -5, 5, 10, 25, 50, 100, 250, 500, np.inf]
CLASS_LABELS = ["≤ −100 mm (depresión)", "−100 a −50", "−50 a −25", "−25 a −10", "−10 a −5",
                "−5 a +5 (≈ ideal)", "+5 a +10", "+10 a +25", "+25 a +50", "+50 a +100", "+100 a +250",
                "+250 a +500", "> +500 mm (invasión)"]
CLASS_COLORS = ["#08306b", "#4a90c8", "#86bddb", "#b8d8ea", "#dfeef6", "#f2f2f2", "#fde0c5", "#fbb77f",
                "#f78a4a", "#e8552c", "#c1271f", "#8b0f18", "#4d0a10"]


def deviation_class_stats(grid: Grid2D, rast: dict, d_points: np.ndarray, keep: np.ndarray) -> dict:
    """Área (celdas, por la mediana de cada celda) y puntos por clase de desviación (sección 8)."""
    dm = rast["dmed"]
    ok = np.isfinite(dm)
    area_cell = grid.cell ** 2
    tot_area = ok.sum() * area_cell
    dmm = dm[ok] * 1000.0
    pm = d_points[keep] * 1000.0
    out = []
    for i, lab in enumerate(CLASS_LABELS):
        lo, hi = CLASS_EDGES_MM[i], CLASS_EDGES_MM[i + 1]
        a = float(((dmm > lo) & (dmm <= hi)).sum() * area_cell)
        n = int(((pm > lo) & (pm <= hi)).sum())
        out.append({"label": lab, "lo_mm": lo, "hi_mm": hi, "area_m2": a,
                    "pct": 100.0 * a / tot_area if tot_area > 0 else 0.0, "points": n,
                    "points_pct": 100.0 * n / max(len(pm), 1), "color": CLASS_COLORS[i]})
    return {"classes": out, "total_area_m2": float(tot_area), "n_points": int(len(pm)),
            "median_points_per_cell": float(np.median(rast["cnt"][ok])) if ok.any() else 0.0}


def tolerance_map(grid: Grid2D, patch: dict, k: float, sigma_floor: float, sigma_cap: float,
                  block_y: float = 2.0, block_z: float = 1.0):
    """Tolerancia local: k·σ, con σ = mediana de σ robusta de parches de CARA LISA en bloques de
    block_y × block_z; bloques sin parches lisos toman el valor del bloque más cercano (en Y y
    luego en Z). σ se acota a [sigma_floor, sigma_cap] (sigma_cap = σ mediana de la pared): la
    tolerancia local nunca es más laxa que la global de la pared, pero aprovecha zonas limpias."""
    sig = patch["sigma"]
    use = patch["plain"] & np.isfinite(sig)
    nby = int(math.ceil(grid.ny * grid.cell / block_y))
    nbz = int(math.ceil(grid.nz * grid.cell / block_z))
    iy = np.clip(((patch["yc"][use] - grid.y0) / block_y).astype(np.int64), 0, nby - 1)
    iz = np.clip(((patch["zc"][use] - grid.z0) / block_z).astype(np.int64), 0, nbz - 1)
    kb = iz * nby + iy
    smap = group_median(kb, sig[use], nby * nbz).reshape(nbz, nby)
    cmap = group_count(kb, nby * nbz).reshape(nbz, nby)
    smap[cmap < 3] = np.nan
    filled = smap.copy()
    xs = np.arange(nby)
    for r in range(nbz):
        ok = np.isfinite(filled[r])
        if ok.sum() >= 1:
            # vecino más cercano a lo largo de Y
            idx = np.flatnonzero(ok)
            pos = np.searchsorted(idx, xs)
            left = idx[np.clip(pos - 1, 0, len(idx) - 1)]
            right = idx[np.clip(pos, 0, len(idx) - 1)]
            nearest = np.where(np.abs(xs - left) <= np.abs(right - xs), left, right)
            filled[r] = filled[r][nearest]
    rows_ok = np.flatnonzero(np.isfinite(filled).any(1))
    if len(rows_ok) == 0:
        filled[:] = sigma_floor
    else:
        for r in range(nbz):
            if not np.isfinite(filled[r]).any():
                rr = rows_ok[np.argmin(np.abs(rows_ok - r))]
                filled[r] = filled[rr]
    raw = np.nan_to_num(filled, nan=sigma_cap)
    # σ local "real" (para la confianza/SNR): con piso y un límite de cordura de 5× la σ de la pared
    real = np.clip(raw, sigma_floor, 5.0 * max(sigma_cap, sigma_floor))
    # σ para la TOLERANCIA: además acotada por la σ de la pared (nunca más laxa que la global)
    filled = np.clip(raw, sigma_floor, max(sigma_cap, sigma_floor))
    Yc, Zc = grid.centers_flat()
    by = np.clip(((Yc - grid.y0) / block_y).astype(np.int64), 0, nby - 1)
    bz = np.clip(((Zc - grid.z0) / block_z).astype(np.int64), 0, nbz - 1)
    sigma_cell = filled[bz, by]
    return {"sigma_cell": sigma_cell, "sigma_cell_real": real[bz, by], "tol_cell": k * sigma_cell,
            "sigma_blocks": filled, "sigma_blocks_real": real, "sigma_blocks_raw": smap,
            "block_y": block_y, "block_z": block_z}
