# -*- coding: utf-8 -*-
"""
Utilidades numéricas y de trazabilidad.

- Estadística robusta (MAD, IRLS de Tukey/Huber), RANSAC de plano.
- Regresión lineal por tramos continua y robusta con selección de quiebres por BIC.
- Estadísticos por grupo sobre rejillas (conteo, suma, máximo, argmax, percentiles) con numpy.
- Formato de estaciones (0+000.000 / 0K+000.000), registro de mensajes y JSON.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import json
import math
import os
import time

import numpy as np


# --------------------------------------------------------------------------------------
# Registro de ejecución (consola + archivo UTF-8)
# --------------------------------------------------------------------------------------
class Logger:
    def __init__(self, path: str | None = None, mode: str = "a"):
        self.t0 = time.time()
        self.path = path
        self._fh = open(path, mode, encoding="utf-8") if path else None

    def __call__(self, msg: str = ""):
        line = f"[{time.time() - self.t0:8.1f} s] {msg}"
        try:
            print(line, flush=True)
        except UnicodeEncodeError:
            print(line.encode("ascii", "replace").decode("ascii"), flush=True)
        if self._fh:
            self._fh.write(line + "\n")
            self._fh.flush()

    def close(self):
        if self._fh:
            self._fh.close()


def dump_json(obj, path: str):
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            v = float(o)
            return None if not math.isfinite(v) else v
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, float) and not math.isfinite(o):
            return None
        return str(o)

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, float) and not math.isfinite(o):
            return None
        if isinstance(o, np.floating) and not math.isfinite(float(o)):
            return None
        return o
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(clean(obj), fh, indent=2, ensure_ascii=False, default=conv)


# --------------------------------------------------------------------------------------
# Estadística robusta
# --------------------------------------------------------------------------------------
def mad_sigma(v: np.ndarray) -> float:
    v = np.asarray(v, dtype=np.float64)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return float("nan")
    return float(1.4826 * np.median(np.abs(v - np.median(v))))


def tukey_weights(r: np.ndarray, c: float) -> np.ndarray:
    u = r / c
    w = (1.0 - u * u) ** 2
    w[np.abs(u) >= 1.0] = 0.0
    return w


def huber_weights(r: np.ndarray, k: float) -> np.ndarray:
    a = np.abs(r)
    w = np.ones_like(a)
    m = a > k
    w[m] = k / a[m]
    return w


def irls_plane(P: np.ndarray, n0: np.ndarray | None = None, c_sigma: float = 4.685,
               iters: int = 30, sigma_floor: float = 5e-4, init_mask: np.ndarray | None = None):
    """Ajuste robusto de plano (IRLS con pesos de Tukey sobre distancias ortogonales).

    P: (n,3) puntos (idealmente centrados).  Devuelve (n, d, sigma, w) con n·p = d.
    Las protuberancias (residuos > c·sigma) reciben peso nulo y no deforman el plano.
    """
    P = np.asarray(P, dtype=np.float64)
    w = np.ones(len(P)) if init_mask is None else init_mask.astype(np.float64)
    n = None
    d = 0.0
    sigma = float("nan")
    for _ in range(iters):
        sw = w.sum()
        if sw <= 3:
            break
        c = (P * w[:, None]).sum(0) / sw
        Q = (P - c) * np.sqrt(w)[:, None]
        cov = Q.T @ Q
        evals, evecs = np.linalg.eigh(cov)
        n_new = evecs[:, 0]
        if n0 is not None and np.dot(n_new, n0) < 0:
            n_new = -n_new
        d_new = float(np.dot(n_new, c))
        r = P @ n_new - d_new
        sig = mad_sigma(r[w > 0]) if (w > 0).sum() > 10 else mad_sigma(r)
        sig = max(sig, sigma_floor)
        w = tukey_weights(r, c_sigma * sig)
        if n is not None and np.linalg.norm(n_new - n) < 1e-10 and abs(d_new - d) < 1e-9:
            n, d, sigma = n_new, d_new, sig
            break
        n, d, sigma = n_new, d_new, sig
    return n, d, sigma, w


def ransac_plane(P: np.ndarray, thresh: float, iters: int = 400, rng=None,
                 normal_hint: np.ndarray | None = None, max_angle_deg: float | None = None):
    """RANSAC de plano. Devuelve (n, d, inlier_mask)."""
    rng = np.random.default_rng(0) if rng is None else rng
    best = (None, None, None, -1)
    N = len(P)
    if N < 3:
        return None, None, np.zeros(N, bool)
    for _ in range(iters):
        i = rng.choice(N, 3, replace=False)
        a, b, c = P[i]
        n = np.cross(b - a, c - a)
        nn = np.linalg.norm(n)
        if nn < 1e-12:
            continue
        n /= nn
        if normal_hint is not None:
            if np.dot(n, normal_hint) < 0:
                n = -n
            if max_angle_deg is not None:
                if np.degrees(np.arccos(np.clip(np.dot(n, normal_hint), -1, 1))) > max_angle_deg:
                    continue
        d = np.dot(n, a)
        inl = np.abs(P @ n - d) < thresh
        k = int(inl.sum())
        if k > best[3]:
            best = (n, d, inl, k)
    return best[0], best[1], best[2]


# --------------------------------------------------------------------------------------
# Regresión lineal por tramos, continua y robusta (quiebres elegidos por BIC)
# --------------------------------------------------------------------------------------
def _pwl_design(x: np.ndarray, knots: list) -> np.ndarray:
    cols = [np.ones_like(x), x]
    for k in knots:
        cols.append(np.maximum(x - k, 0.0))
    return np.column_stack(cols)


def _robust_lstsq(A: np.ndarray, y: np.ndarray, k_huber: float | None = None, iters: int = 20):
    w = np.ones(len(y))
    beta = np.linalg.lstsq(A, y, rcond=None)[0]
    for _ in range(iters):
        r = y - A @ beta
        s = max(mad_sigma(r), 1e-6)
        k = (1.345 * s) if k_huber is None else k_huber
        w = huber_weights(r, k)
        sw = np.sqrt(w)
        beta_new = np.linalg.lstsq(A * sw[:, None], y * sw, rcond=None)[0]
        if np.allclose(beta_new, beta, atol=1e-10):
            beta = beta_new
            break
        beta = beta_new
    r = y - A @ beta
    return beta, r, w


def fit_piecewise_linear(x: np.ndarray, y: np.ndarray, max_knots: int = 3, min_seg: float = 30.0,
                         grid_step: float = 2.0):
    """Ajuste continuo por tramos con 0..max_knots quiebres. Búsqueda en rejilla + BIC robusto.

    Devuelve dict(knots, beta, predict(xq), sigma, bic_table, x_range).
    """
    x = np.asarray(x, np.float64)
    y = np.asarray(y, np.float64)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    n = len(x)
    lo, hi = x.min(), x.max()
    cand = np.arange(lo + min_seg, hi - min_seg + 1e-9, grid_step)
    table = []

    def score(knots):
        A = _pwl_design(x, knots)
        beta, r, w = _robust_lstsq(A, y)
        s = max(mad_sigma(r), 1e-6)
        rr = np.minimum(np.abs(r) / s, 3.0)
        rss = float(np.sum((rr * s) ** 2))
        k = A.shape[1]
        bic = n * math.log(max(rss / n, 1e-12)) + k * math.log(n)
        return bic, beta, s

    bic0, beta0, s0 = score([])
    table.append((0, [], bic0))
    best = (bic0, [], beta0, s0)
    current = []
    for m in range(1, max_knots + 1):
        best_m = None
        for c in cand:
            if any(abs(c - k) < min_seg for k in current):
                continue
            kn = sorted(current + [float(c)])
            b, beta, s = score(kn)
            if best_m is None or b < best_m[0]:
                best_m = (b, kn, beta, s)
        if best_m is None:
            break
        kn = list(best_m[1])
        for _ in range(2):
            for j in range(len(kn)):
                trial = np.arange(kn[j] - grid_step, kn[j] + grid_step + 1e-9, grid_step / 8.0)
                bb = None
                for t in trial:
                    k2 = kn.copy()
                    k2[j] = float(t)
                    k2 = sorted(k2)
                    if min(np.diff([lo] + k2 + [hi])) < min_seg * 0.5:
                        continue
                    b, beta, s = score(k2)
                    if bb is None or b < bb[0]:
                        bb = (b, k2, beta, s)
                if bb is not None:
                    kn = bb[1]
        b, beta, s = score(kn)
        table.append((m, kn, b))
        current = kn
        if b < best[0] - 10.0:   # exigir mejora clara (evita sobreajuste)
            best = (b, kn, beta, s)
        else:
            break
    bic, kn, beta, s = best

    def predict(xq):
        xq = np.asarray(xq, np.float64)
        return _pwl_design(xq, kn) @ beta

    return {"knots": kn, "beta": beta, "sigma": s, "predict": predict, "bic_table": table,
            "x_range": (float(lo), float(hi))}


# --------------------------------------------------------------------------------------
# Estadísticos por grupo (rejillas)
# --------------------------------------------------------------------------------------
def group_count(keys: np.ndarray, n: int) -> np.ndarray:
    return np.bincount(keys, minlength=n)


def group_sum(keys: np.ndarray, vals: np.ndarray, n: int) -> np.ndarray:
    return np.bincount(keys, weights=vals, minlength=n)


def group_max(keys: np.ndarray, vals: np.ndarray, n: int, fill=np.nan) -> np.ndarray:
    out = np.full(n, -np.inf)
    np.maximum.at(out, keys, vals)
    out[~np.isfinite(out)] = fill
    return out


def group_min(keys: np.ndarray, vals: np.ndarray, n: int, fill=np.nan) -> np.ndarray:
    out = np.full(n, np.inf)
    np.minimum.at(out, keys, vals)
    out[~np.isfinite(out)] = fill
    return out


def group_argmax(keys: np.ndarray, vals: np.ndarray, n: int) -> np.ndarray:
    """Índice (en el arreglo de entrada) del valor máximo de cada grupo; -1 si vacío."""
    order = np.lexsort((vals, keys))
    k_sorted = keys[order]
    last = np.r_[np.flatnonzero(np.diff(k_sorted)), len(k_sorted) - 1] if len(k_sorted) else np.array([], int)
    out = np.full(n, -1, dtype=np.int64)
    out[k_sorted[last]] = order[last]
    return out


def group_percentile(keys: np.ndarray, vals: np.ndarray, n: int, q: float) -> np.ndarray:
    """Percentil q (0-100, interpolación 'lower') de cada grupo."""
    out = np.full(n, np.nan)
    if len(keys) == 0:
        return out
    order = np.lexsort((vals, keys))
    ks = keys[order]
    vs = vals[order]
    starts = np.r_[0, np.flatnonzero(np.diff(ks)) + 1]
    ends = np.r_[starts[1:], len(ks)]
    cnt = ends - starts
    idx = starts + np.floor((cnt - 1) * q / 100.0).astype(np.int64)
    out[ks[starts]] = vs[idx]
    return out


def group_median(keys, vals, n):
    return group_percentile(keys, vals, n, 50.0)


# --------------------------------------------------------------------------------------
# Estaciones
# --------------------------------------------------------------------------------------
STATION_STYLE = "plus"      # "plus" -> 0+005 ; "k" -> 0K+005


def fmt_station(y: float, origin: float = 0.0, decimals: int = 0) -> str:
    """Formato km+m: 0+005, 0+028.317, 7+660 (o 7K+660 con STATION_STYLE = 'k')."""
    s = y + origin
    sign = "-" if s < 0 else ""
    s = abs(s)
    km = int(s // 1000.0)
    m = s - km * 1000.0
    sep = "K+" if STATION_STYLE == "k" else "+"
    if decimals == 0:
        m_r = int(round(m))
        if m_r == 1000:
            km += 1
            m_r = 0
        return f"{sign}{km}{sep}{m_r:03d}"
    m_str = f"{m:0{4 + decimals}.{decimals}f}"
    if float(m_str) >= 1000.0:
        km += 1
        m_str = f"{0.0:0{4 + decimals}.{decimals}f}"
    return f"{sign}{km}{sep}{m_str}"


def ensure_dir(p: str) -> str:
    os.makedirs(p, exist_ok=True)
    return p


def human_bytes(n: float) -> str:
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {u}"
        n /= 1024.0
    return f"{n:.1f} PB"
