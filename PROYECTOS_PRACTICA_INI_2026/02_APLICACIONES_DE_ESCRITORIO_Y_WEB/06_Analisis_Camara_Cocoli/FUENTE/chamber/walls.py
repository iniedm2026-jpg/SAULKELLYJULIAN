# -*- coding: utf-8 -*-
"""
Paredes de la recámara (secciones 4, 5, 6, 8 y 36 del requerimiento).

Flujo:
  pasada 1 (submuestreada)  -> seguimiento de la cara de cada pared por tramos de Y (por continuidad),
                               líneas de coronación (plataforma, borde, labio) y puntos del interior
                               (para detectar compuertas/estructuras transversales).
  pasada 2 (resolución completa) -> puntos de pared en una banda alrededor de la cara seguida.
  ajuste robusto de planos (RANSAC + IRLS Tukey) sobre zonas de cara lisa, plano ideal a ±W/2.
  límites verticales de la cara, puntos aislados, cúmulos desconectados, ruido.

Convención: side = -1 (pared izquierda, X<0) y side = +1 (derecha, X>0).
Desviación d: distancia perpendicular firmada al plano ideal, POSITIVA hacia el interior.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .util import (mad_sigma, irls_plane, ransac_plane, group_sum, group_median)

WALL_NAMES = {-1: "izquierda", +1: "derecha"}
WALL_CODES = {-1: "L", +1: "R"}


# --------------------------------------------------------------------------------------
# Pasada 1
# --------------------------------------------------------------------------------------
def pass1_collect(pc, frame, ideal_width: float, log, band: float = 8.0, step: int = 4,
                  chunk: int = 10_000_000):
    """Puntos submuestreados en bandas de ±band alrededor de X = ±W/2 y del interior de la recámara."""
    h = ideal_width / 2.0
    out = {-1: [], +1: [], 0: []}
    for a0, a1 in pc.chunks(chunk):
        E = pc["x"][a0:a1:step]
        N = pc["y"][a0:a1:step]
        X, Y = frame.to_local(E, N)
        Z = np.asarray(pc["z"][a0:a1:step], np.float64)
        nz = np.asarray(pc["nz"][a0:a1:step], np.float32)
        for side in (-1, +1):
            m = np.abs(X - side * h) < band
            out[side].append(np.c_[X[m], Y[m], Z[m], nz[m]])
        m = np.abs(X) < h - 1.5
        out[0].append(np.c_[X[m], Y[m], Z[m], nz[m]])
    res = {s: np.vstack(v) for s, v in out.items()}
    log(f"  Pasada 1 (1 de cada {step}): {len(res[-1]):,} pts banda izquierda, {len(res[+1]):,} derecha, "
        f"{len(res[0]):,} interior")
    return res


def chamber_ends(P1: dict, ideal_width: float, log, ybin: float = 0.5, occ_thr: float = 0.5,
                 margin: float = 1.0):
    """Extremos de la recámara: estructuras transversales (compuertas) que ocupan > occ_thr del ancho
    interior. La recámara es el tramo libre más largo entre ellas. Devuelve (y0, y1, info) o None."""
    A = P1[0]
    if len(A) == 0:
        return None
    X, Y = A[:, 0], A[:, 1]
    half = ideal_width / 2.0 - 1.5
    yb = np.arange(np.floor(Y.min()), np.ceil(Y.max()) + ybin, ybin)
    ky = np.clip(((Y - yb[0]) / ybin).astype(np.int64), 0, len(yb) - 1)
    kx = np.clip(((X + half) / 1.0).astype(np.int64), 0, int(2 * half))
    nxb = int(2 * half) + 1
    occ = np.zeros((len(yb), nxb), bool)
    occ[ky, kx] = True
    frac = occ.sum(1) / nxb
    blocked = frac > occ_thr
    idx = np.flatnonzero(blocked)
    info = {"blocked_y": (yb[idx] + ybin / 2).tolist()}
    if len(idx) == 0:
        log("  No se detectaron estructuras transversales (compuertas) en el interior.")
        return None
    edges = np.r_[-1, idx, len(yb)]
    best = None
    for a, b in zip(edges[:-1], edges[1:]):
        if b - a > 1:
            y_lo = yb[a] + ybin if a >= 0 else yb[0]
            y_hi = yb[b] if b < len(yb) else yb[-1] + ybin
            if best is None or (y_hi - y_lo) > (best[1] - best[0]):
                best = (y_lo, y_hi, a >= 0, b < len(yb))
    y_lo, y_hi, has_lo, has_hi = best
    groups = np.split(idx, np.flatnonzero(np.diff(idx) > 2) + 1)
    info["structures"] = [(float(yb[g[0]]), float(yb[g[-1]] + ybin)) for g in groups]
    info["free_span"] = (float(y_lo), float(y_hi))
    info["bounded"] = (bool(has_lo), bool(has_hi))
    y0 = y_lo + margin if has_lo else None
    y1 = y_hi - margin if has_hi else None
    log(f"  Estructuras transversales en el interior (Y): "
        f"{', '.join(f'{a:.1f}–{b:.1f}' for a, b in info['structures'])}; tramo libre {y_lo:.1f}–{y_hi:.1f} m")
    return y0, y1, info


def _mode_center(v: np.ndarray, lo: float, hi: float, binw: float = 0.005, win: float = 0.015):
    if len(v) == 0:
        return np.nan, 0
    e = np.arange(lo, hi + binw, binw)
    hcnt, _ = np.histogram(v, e)
    k = int(np.argmax(hcnt))
    c = e[k] + binw / 2
    sel = np.abs(v - c) < win
    return (float(np.median(v[sel])) if sel.sum() else float(c)), int(hcnt[k])


def track_faces(P1: dict, ideal_width: float, log, ystep: float = 2.0, min_pts: int = 25,
                search: float = 7.0, win: float = 0.35, reacquire_after: float = 16.0):
    """Posición de la cara dominante de cada pared por tramo de Y, siguiéndola por CONTINUIDAD.

    La cara puede derivar varios metros respecto del marco inicial (p. ej. por errores de registro):
    se parte de varias semillas y se avanza en ambos sentidos buscando el modo de X de superficies
    verticales en una ventana alrededor de la predicción (recta robusta local, Theil–Sen). Se elige la
    traza larga, con extensión vertical ≥ 1 m (descarta defensas/bandas) y la MÁS INTERIOR.
    Nichos y huecos quedan como NaN.
    """
    h = ideal_width / 2.0
    tracks = {}
    Yall = np.r_[P1[-1][:, 1], P1[+1][:, 1]]
    ymin = np.floor(Yall.min() / ystep) * ystep
    ymax = np.ceil(Yall.max() / ystep) * ystep
    yb = np.arange(ymin, ymax, ystep)
    yc = yb + ystep / 2
    nb = len(yb)
    for side in (-1, +1):
        A = P1[side]
        X, Y, Z, NZ = A[:, 0], A[:, 1], A[:, 2], A[:, 3]
        key = np.clip(((Y - ymin) / ystep).astype(np.int64), 0, nb - 1)
        order = np.argsort(key, kind="stable")
        ks = key[order]
        cut = np.searchsorted(ks, np.arange(nb + 1))
        vert = np.abs(NZ) < 0.3
        bins_pts = []
        for i in range(nb):
            ii = order[cut[i]:cut[i + 1]]
            bins_pts.append(ii[vert[ii]])

        def mode_in(i, center, w):
            ii = bins_pts[i]
            if len(ii) < min_pts:
                return np.nan, 0
            v = X[ii]
            v = v[np.abs(v - center) < w]
            if len(v) < min_pts:
                return np.nan, 0
            return _mode_center(v, center - w, center + w, binw=0.01, win=0.02)

        def theil_sen(hh):
            hh = np.asarray(hh, float)
            if len(hh) < 3:
                return 0.0
            ii, cc = hh[:, 0], hh[:, 1]
            di = ii[None, :] - ii[:, None]
            dc = cc[None, :] - cc[:, None]
            m = di > 0
            return float(np.median(dc[m] / di[m])) if m.any() else 0.0

        def run_track(i0, c0, k0):
            face = np.full(nb, np.nan)
            nmode = np.zeros(nb, np.int64)
            face[i0], nmode[i0] = c0, k0
            for direction in (+1, -1):
                last_i, last_c = i0, c0
                hist = [(i0, c0, k0)]
                i = i0 + direction
                while 0 <= i < nb:
                    sl = theil_sen([(a, b) for a, b, _ in hist[-12:]])
                    hh = np.array(hist[-12:], float)
                    base = np.median(hh[:, 1] - sl * hh[:, 0]) if len(hh) >= 3 else last_c - sl * last_i
                    pred = base + sl * i
                    gap = abs(i - last_i) * ystep
                    w = win if gap <= reacquire_after else min(search, win + 0.05 * gap)
                    c, k = mode_in(i, pred, w)
                    if not np.isfinite(c):
                        kref = np.median([k_ for _, _, k_ in hist[-10:]])
                        c2, k2 = mode_in(i, pred, 2.5 * w)
                        if np.isfinite(c2) and k2 >= 0.3 * kref:
                            c, k = c2, k2
                    if np.isfinite(c):
                        face[i], nmode[i] = c, k
                        last_i, last_c = i, c
                        hist.append((i, c, k))
                    i += direction
            return face, nmode

        cand = []
        for i in range(nb):
            c, k = mode_in(i, side * h, search)
            if np.isfinite(c):
                cand.append((k, i, c))
        if not cand:
            raise RuntimeError(f"Pared {WALL_NAMES[side]}: no se encontró la cara.")
        cand.sort(reverse=True)
        kthr = np.percentile([c_[0] for c_ in cand], 50)
        seeds = []
        for k, i, c in cand:
            if k < kthr:
                break
            if all(abs(i - j) * ystep >= 20.0 for _, j, _ in seeds):
                seeds.append((k, i, c))
            if len(seeds) >= 10:
                break

        def z_extent(f_):
            ext = []
            for i in np.flatnonzero(np.isfinite(f_))[::3]:
                ii = bins_pts[i]
                zz = Z[ii][np.abs(X[ii] - f_[i]) < 0.02]
                if len(zz) >= 10:
                    ext.append(np.percentile(zz, 95) - np.percentile(zz, 5))
            return float(np.median(ext)) if ext else 0.0

        tracks_c = []
        for k, i, c in seeds:
            f_, n_ = run_track(i, c, k)
            ok_ = np.isfinite(f_)
            if ok_.sum() < 5:
                continue
            tracks_c.append({"face": f_, "nmode": n_, "len": int(ok_.sum()),
                             "score": ok_.sum() * float(np.median(n_[ok_])),
                             "zext": z_extent(f_), "inner": float(-side * np.nanmedian(f_))})
        if not tracks_c:
            raise RuntimeError(f"Pared {WALL_NAMES[side]}: no se pudo seguir la cara.")
        Lmax = max(t_["len"] for t_ in tracks_c)
        good = [t_ for t_ in tracks_c if t_["len"] >= 0.6 * Lmax and t_["zext"] >= 1.0]
        if good:
            chosen = max(good, key=lambda t_: (round(t_["inner"] / 0.2), t_["score"]))
        else:
            chosen = max(tracks_c, key=lambda t_: t_["score"])
        face, nmode = chosen["face"], chosen["nmode"]
        alt = sorted({round(-side * t_["inner"], 2) for t_ in tracks_c})
        log(f"    semillas {len(seeds)}; trazas candidatas en X≈{alt}; elegida X≈{-side * chosen['inner']:+.2f} "
            f"(long. {chosen['len']} tramos, extensión vertical {chosen['zext']:.2f} m)")
        # refinamiento: curva guía suavizada (mediana móvil de 9 tramos) y modo dentro de ±0.2 m
        okg = np.isfinite(face)
        guide = np.full(nb, np.nan)
        vi = np.flatnonzero(okg)
        for j in vi:
            guide[j] = np.nanmedian(face[max(0, j - 4): j + 5])
        guide = np.interp(np.arange(nb), vi, guide[vi])
        face2 = np.full(nb, np.nan)
        nmode2 = np.zeros(nb, np.int64)
        for j in range(vi.min(), vi.max() + 1):
            c, k = mode_in(j, guide[j], 0.2)
            if np.isfinite(c):
                face2[j], nmode2[j] = c, k
        face, nmode = face2, nmode2
        # limpieza: rechazo de saltos (nichos) respecto de la mediana local de 11 tramos (sin el propio)
        fs = face.copy()
        for _ in range(2):
            ref_ = fs.copy()
            for i in np.flatnonzero(np.isfinite(ref_)):
                wv = np.r_[ref_[max(0, i - 5): i], ref_[i + 1: i + 6]]
                wv = wv[np.isfinite(wv)]
                if len(wv) >= 4 and abs(ref_[i] - np.median(wv)) > 0.12:
                    fs[i] = np.nan
        tracks[side] = {"yc": yc, "face_raw": face, "face": fs, "nmode": nmode,
                        "_order": order, "_cut": cut}
        okv = np.isfinite(fs)
        log(f"  Cara {WALL_NAMES[side]}: {okv.sum()} tramos de {ystep} m con cara identificada "
            f"(Y {yc[okv].min():.1f} a {yc[okv].max():.1f}); deriva de X en el marco inicial "
            f"{np.nanmin(fs):+.3f} a {np.nanmax(fs):+.3f} m")
    return tracks


def coping_lines(P1: dict, tracks: dict, log):
    """Líneas de coronación por tramo: cota de plataforma, borde de plataforma (vista desde el mismo
    margen) y labio/tope de cara (vista desde el margen opuesto). Permiten el amarre entre cadenas."""
    for side in (-1, +1):
        A = P1[side]
        X, Y, Z, NZ = A[:, 0], A[:, 1], A[:, 2], A[:, 3]
        t = tracks[side]
        yc, face = t["yc"], t["face"]
        nb = len(yc)
        order, cut = t["_order"], t["_cut"]
        okf = np.isfinite(face)
        fx = np.interp(Y, yc[okf], face[okf])
        dd = -side * (X - fx)
        deck_z = np.full(nb, np.nan)
        deck_edge = np.full(nb, np.nan)
        lip = np.full(nb, np.nan)
        face_top_z = np.full(nb, np.nan)
        hor = NZ > 0.9
        for i in range(nb):
            ii = order[cut[i]:cut[i + 1]]
            if len(ii) < 50 or not np.isfinite(face[i]):
                continue
            jj = ii[hor[ii] & (dd[ii] < -0.3) & (dd[ii] > -4.5)]
            if len(jj) < 50:
                continue
            zc, _ = _mode_center(Z[jj], np.percentile(Z[jj], 1) - 0.1, np.percentile(Z[jj], 99) + 0.1,
                                 binw=0.01, win=0.03)
            deck_z[i] = zc
        okz = np.isfinite(deck_z)
        if okz.sum() > 3:
            dzs = deck_z.copy()
            for i in np.flatnonzero(okz):
                dzs[i] = np.nanmedian(deck_z[max(0, i - 3): i + 4])
            deck_z = dzs
        for i in range(nb):
            ii = order[cut[i]:cut[i + 1]]
            if len(ii) < 50 or not (np.isfinite(face[i]) and np.isfinite(deck_z[i])):
                continue
            jj = ii[(NZ[ii] > 0.8) & (np.abs(Z[ii] - deck_z[i]) < 0.12) & (dd[ii] > -4.5) & (dd[ii] < 4.0)]
            if len(jj) > 100:
                deck_edge[i] = float(np.percentile(dd[jj], 99.7))
            jj = ii[(np.abs(NZ[ii]) < 0.3) & (Z[ii] > deck_z[i] - 0.45) & (Z[ii] < deck_z[i] - 0.05) &
                    (np.abs(dd[ii]) < 0.8)]
            if len(jj) > 15:
                c, _ = _mode_center(dd[jj], -0.8, 0.8, binw=0.005, win=0.015)
                lip[i] = c
            jj = ii[(np.abs(NZ[ii]) < 0.3) & (np.abs(dd[ii]) < 0.3)]
            if len(jj) > 15:
                face_top_z[i] = float(np.percentile(Z[jj], 99.5))
        t["deck_z"] = deck_z
        t["deck_edge_x"] = np.where(np.isfinite(deck_edge), face - side * deck_edge, np.nan)
        t["lip_x"] = np.where(np.isfinite(lip), face - side * lip, np.nan)
        t["face_top_z"] = face_top_z
        log(f"  Coronación {WALL_NAMES[side]}: plataforma Z mediana {np.nanmedian(deck_z):.3f} m; "
            f"{np.isfinite(t['deck_edge_x']).sum()} tramos con borde, {np.isfinite(t['lip_x']).sum()} con labio")
    return tracks


def analysis_y_range(tracks: dict, ends=None, max_gap: float = 12.0):
    """Extensión longitudinal analizada: tramo libre entre estructuras transversales (si existen),
    recortado a donde al menos una pared tiene cara identificada (no se extrapola)."""
    rngs = []
    step = float(np.median(np.diff(tracks[-1]["yc"])))
    for side in (-1, +1):
        t = tracks[side]
        yc, f = t["yc"], t["face"]
        ok = np.isfinite(f)
        if ok.sum() < 5:
            raise RuntimeError(f"Pared {WALL_NAMES[side]}: no se identificó la cara (datos insuficientes).")
        ys = yc[ok]
        if ends is not None:
            lo = ends[0] if ends[0] is not None else -np.inf
            hi = ends[1] if ends[1] is not None else np.inf
            ys = ys[(ys >= lo - step) & (ys <= hi + step)]
        cuts = np.flatnonzero(np.diff(ys) > max_gap)
        segs = np.split(ys, cuts + 1)
        seg = max(segs, key=lambda s_: s_[-1] - s_[0])
        rngs.append((float(seg[0] - step / 2), float(seg[-1] + step / 2)))
    y0 = min(rngs[0][0], rngs[1][0])
    y1 = max(rngs[0][1], rngs[1][1])
    if ends is not None:
        if ends[0] is not None:
            y0 = max(y0, ends[0])
        if ends[1] is not None:
            y1 = min(y1, ends[1])
    return float(y0), float(y1), rngs


# --------------------------------------------------------------------------------------
# Pasada 2: puntos de pared a resolución completa
# --------------------------------------------------------------------------------------
@dataclass
class WallPoints:
    side: int
    idx: np.ndarray            # índice del punto en la nube original (0 = primera línea de datos)
    X: np.ndarray              # marco de trabajo (sin corrección)
    Y: np.ndarray
    Z: np.ndarray
    nz: np.ndarray
    rgb: np.ndarray | None = None
    intensity: np.ndarray | None = None
    extra: dict = field(default_factory=dict)


def pass2_extract(pc, frame, tracks: dict, y_range: tuple, log, out_band: float = 1.0,
                  in_band: float = 2.5, chunk: int = 10_000_000):
    """TODOS los puntos (resolución completa) en [−out_band, +in_band] respecto de la cara seguida de
    cada pared, dentro del tramo analizado (± 1 m); excluye la superficie horizontal de plataforma."""
    y0, y1 = y_range
    parts = {-1: [], +1: []}
    interp = {}
    excluded_deck = {-1: 0, +1: 0}
    for side in (-1, +1):
        t = tracks[side]
        ok = np.isfinite(t["face"])
        okz = np.isfinite(t["deck_z"])
        interp[side] = (t["yc"][ok], t["face"][ok], t["yc"][okz], t["deck_z"][okz])
    for a0, a1 in pc.chunks(chunk):
        E = pc["x"][a0:a1]
        N = pc["y"][a0:a1]
        X, Y = frame.to_local(E, N)
        inY = (Y > y0 - 1.0) & (Y < y1 + 1.0)
        zc_all = None
        nz_all = None
        for side in (-1, +1):
            yc, fc, ycz, dz = interp[side]
            cand = inY & (np.abs(X - side * (np.abs(fc).mean())) < 8.0)
            ii = np.flatnonzero(cand)
            if len(ii) == 0:
                continue
            fx = np.interp(Y[ii], yc, fc)
            dd = -side * (X[ii] - fx)
            m = (dd > -out_band) & (dd < in_band)
            ii = ii[m]
            dd = dd[m]
            if zc_all is None:
                zc_all = np.asarray(pc["z"][a0:a1])
                nz_all = np.asarray(pc["nz"][a0:a1])
            zz = zc_all[ii]
            nzz = nz_all[ii]
            deckz = np.interp(Y[ii], ycz, dz)
            deck = (nzz > 0.9) & (dd < -0.03) & (zz > deckz - 0.08)
            excluded_deck[side] += int(deck.sum())
            keep = ~deck
            parts[side].append(np.c_[ii[keep] + a0, X[ii[keep]], Y[ii[keep]], dd[keep]])
    res = {}
    for side in (-1, +1):
        A = np.vstack(parts[side])
        idx = A[:, 0].astype(np.int64)
        o = np.argsort(idx)
        A = A[o]
        idx = idx[o]
        Z = np.asarray(pc["z"][idx], np.float64)
        nz = np.asarray(pc["nz"][idx], np.float32)
        rgb = np.c_[pc["r"][idx], pc["g"][idx], pc["b"][idx]].astype(np.uint8) if pc.has("r") else None
        inten = np.asarray(pc["intensity"][idx]).astype(np.int32) if pc.has("intensity") else None
        res[side] = WallPoints(side=side, idx=idx, X=A[:, 1].copy(), Y=A[:, 2].copy(), Z=Z, nz=nz,
                               rgb=rgb, intensity=inten)
        res[side].extra["excluded_deck_points"] = excluded_deck[side]
        res[side].extra["d_track"] = A[:, 3].copy()
        log(f"  Pasada 2: pared {WALL_NAMES[side]}: {len(idx):,} puntos a resolución completa en la banda "
            f"[−{out_band}, +{in_band}] m respecto de la cara (excluidos {excluded_deck[side]:,} de plataforma)")
    return res


# --------------------------------------------------------------------------------------
# Límites verticales, filtro de aislados, cúmulos desconectados y ruido
# --------------------------------------------------------------------------------------
def crest_limit(tracks: dict, side: int, Yw: np.ndarray, margin: float = 0.015):
    """Límite superior de la cara: cota de la plataforma de coronación (interpolada) − margen."""
    t = tracks[side]
    ok = np.isfinite(t["deck_z"])
    return np.interp(Yw, t["yc"][ok], t["deck_z"][ok]) - margin


def voxel_isolation_filter(X, Y, Z, voxel: float, min_neighbors: int = 2):
    """Filtro de radio NO agresivo: un punto se marca aislado solo si en su bloque de 3×3×3 vóxeles
    (lado 3·voxel) hay menos de `min_neighbors` puntos además de él."""
    kx = np.floor((X - X.min()) / voxel).astype(np.int64)
    ky = np.floor((Y - Y.min()) / voxel).astype(np.int64)
    kz = np.floor((Z - Z.min()) / voxel).astype(np.int64)
    key = (kx << 42) | (ky << 21) | kz
    uk, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    block = np.zeros(len(uk), np.int64)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = uk + (dx << 42) + (dy << 21) + dz
                p = np.searchsorted(uk, q)
                p[p >= len(uk)] = len(uk) - 1
                hit = uk[p] == q
                block[hit] += cnt[p[hit]]
    others = block[inv] - 1
    return others < min_neighbors, others


def voxel_components(X, Y, Z, voxel: float):
    """Componentes conexas 3D de vóxeles ocupados (26 vecinos), union-find vectorizado."""
    kx = np.floor((X - X.min()) / voxel).astype(np.int64)
    ky = np.floor((Y - Y.min()) / voxel).astype(np.int64)
    kz = np.floor((Z - Z.min()) / voxel).astype(np.int64)
    key = (kx << 42) | (ky << 21) | kz
    uk, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    M = len(uk)
    I, J = [], []
    offs = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
            if (dx, dy, dz) > (0, 0, 0)]
    for dx, dy, dz in offs:
        q = uk + (dx << 42) + (dy << 21) + dz
        p = np.searchsorted(uk, q)
        p[p >= M] = M - 1
        hit = uk[p] == q
        I.append(np.flatnonzero(hit))
        J.append(p[hit])
    I = np.concatenate(I)
    J = np.concatenate(J)
    lab = np.arange(M)
    for _ in range(200):
        li, lj = lab[I], lab[J]
        mn = np.minimum(li, lj)
        before = lab.copy()
        np.minimum.at(lab, li, mn)
        np.minimum.at(lab, lj, mn)
        while True:
            l2 = lab[lab]
            if np.array_equal(l2, lab):
                break
            lab = l2
        if np.array_equal(lab, before):
            break
    _, lab_c = np.unique(lab, return_inverse=True)
    size_pts = np.bincount(lab_c, weights=cnt).astype(np.int64)
    return lab_c[inv], size_pts


def detached_clusters(X, Y, Z, d, voxel: float, max_points: int = 30, max_extent: float = 0.5):
    """Cúmulos pequeños SIN continuidad con la superficie de la pared. No se eliminan del registro:
    se marcan, se reportan y se excluyen del cálculo principal de luz libre."""
    lab, size = voxel_components(X, Y, Z, voxel)
    small = size[lab] <= max_points
    idx = np.flatnonzero(small)
    clusters = []
    flag = np.zeros(len(X), bool)
    if len(idx):
        o = np.argsort(lab[idx], kind="stable")
        idx = idx[o]
        lv = lab[idx]
        cut = np.r_[0, np.flatnonzero(np.diff(lv)) + 1, len(idx)]
        for a, b in zip(cut[:-1], cut[1:]):
            ii = idx[a:b]
            ext = max(np.ptp(X[ii]), np.ptp(Y[ii]), np.ptp(Z[ii]))
            if ext <= max_extent:
                flag[ii] = True
                clusters.append(ii)
    return flag, clusters


def nn_spacing_on_wall(Y, Z, d, rng, n_patches: int = 300, patch: float = 0.3):
    """Distancia al vecino más cercano (3D en el marco de la pared) en parches aleatorios."""
    idx = rng.choice(len(Y), size=min(n_patches, len(Y)), replace=False)
    out = []
    order = np.argsort(Y)
    Ys = Y[order]
    for i in idx:
        y0 = Y[i]
        a = np.searchsorted(Ys, y0 - patch / 2)
        b = np.searchsorted(Ys, y0 + patch / 2)
        jj = order[a:b]
        jj = jj[np.abs(Z[jj] - Z[i]) < patch / 2]
        if len(jj) < 5:
            continue
        if len(jj) > 2500:
            jj = rng.choice(jj, 2500, replace=False)
        P = np.c_[Y[jj], Z[jj], d[jj]]
        D = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
        np.fill_diagonal(D, np.inf)
        out.append(D.min(1))
    return np.concatenate(out) if out else np.array([np.nan])


def local_plane_noise(Y, Z, d, patch: float = 0.25, min_pts: int = 25, plain_band: float = 0.05):
    """Ruido local: σ robusta de residuos a un plano ajustado por parche (Y,Z) de lado `patch`; solo
    se consideran 'lisos' los parches con |mediana| ≤ plain_band respecto del plano de pared."""
    ky = np.floor((Y - Y.min()) / patch).astype(np.int64)
    kz = np.floor((Z - Z.min()) / patch).astype(np.int64)
    nkz = int(kz.max()) + 1
    key = ky * nkz + kz
    uk, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    n = len(uk)
    yc = group_sum(inv, Y, n) / cnt
    zc = group_sum(inv, Z, n) / cnt
    u = Y - yc[inv]
    v = Z - zc[inv]
    Suu = group_sum(inv, u * u, n)
    Svv = group_sum(inv, v * v, n)
    Suv = group_sum(inv, u * v, n)
    Sd = group_sum(inv, d, n)
    Sud = group_sum(inv, u * d, n)
    Svd = group_sum(inv, v * d, n)
    det = Suu * Svv - Suv ** 2
    with np.errstate(all="ignore"):
        b = (Sud * Svv - Svd * Suv) / det
        c = (Svd * Suu - Sud * Suv) / det
    a = Sd / cnt
    ok = (cnt >= min_pts) & np.isfinite(b) & np.isfinite(c) & (np.abs(det) > 1e-12)
    r = d - (a[inv] + np.nan_to_num(b)[inv] * u + np.nan_to_num(c)[inv] * v)
    med_abs = group_median(inv, np.abs(r), n)
    sig = 1.4826 * med_abs
    dmed = group_median(inv, d, n)
    plain = ok & (np.abs(dmed) <= plain_band)
    return {"sigma": sig, "count": cnt, "ok": ok, "plain": plain, "d_median": dmed,
            "yc": yc, "zc": zc, "inv": inv, "resid": r}


# --------------------------------------------------------------------------------------
# Planos de pared
# --------------------------------------------------------------------------------------
def fit_wall_plane(X, Y, Z, side: int, zlo: float, zhi: float, log, rng=None, max_pts: int = 3_000_000):
    """RANSAC (semilla) + IRLS de Tukey sobre distancias ortogonales. Las protuberancias (defensas,
    salientes) quedan con peso nulo y no deforman el plano principal."""
    rng = np.random.default_rng(1) if rng is None else rng
    m = (Z > zlo) & (Z < zhi)
    ii = np.flatnonzero(m)
    if len(ii) > max_pts:
        ii = np.sort(rng.choice(ii, max_pts, replace=False))
    P = np.c_[X[ii], Y[ii], Z[ii]]
    c0 = P.mean(0)
    Q = P - c0
    hint = np.array([-side, 0.0, 0.0])
    sub = Q[rng.choice(len(Q), min(len(Q), 200_000), replace=False)]
    n_r, d_r, inl = ransac_plane(sub, thresh=0.02, iters=600, rng=rng, normal_hint=hint, max_angle_deg=10.0)
    r0 = Q @ n_r - d_r
    init = np.abs(r0) < 0.05
    n, d, sigma, w = irls_plane(Q, n0=hint, init_mask=init)
    r = Q @ n - d
    inl = w > 0
    res = {"normal": n, "d": d + float(np.dot(n, c0)), "centroid": c0, "sigma": sigma,
           "n_used": int(len(Q)), "n_inliers": int(inl.sum()),
           "tilt_from_vertical_deg": float(np.degrees(np.arcsin(abs(n[2])))),
           "normal_z": float(n[2]), "rms_inliers": float(np.sqrt(np.mean(r[inl] ** 2)))}
    log(f"  Plano {WALL_NAMES[side]}: normal ({n[0]:+.6f}, {n[1]:+.6f}, {n[2]:+.6f}); σ robusto "
        f"{sigma*1000:.1f} mm; inliers {res['n_inliers']:,}/{res['n_used']:,}; "
        f"inclinación {res['tilt_from_vertical_deg']:.4f}°")
    return res


def face_zone_mask(Z: np.ndarray, d_track: np.ndarray, zbin: float = 0.05, near: float = 0.05,
                   min_frac: float = 0.5, min_count: int = 500):
    """Elevaciones donde la superficie dominante es la cara lisa (no defensas, biseles ni rebajes)."""
    z0 = np.floor(Z.min() / zbin) * zbin
    k = ((Z - z0) / zbin).astype(np.int64)
    nb = int(k.max()) + 1
    tot = np.bincount(k, minlength=nb)
    nearc = np.bincount(k[np.abs(d_track) < near], minlength=nb)
    frac = nearc / np.maximum(tot, 1)
    good = (frac >= min_frac) & (tot >= min_count)
    zones = []
    idx = np.flatnonzero(good)
    if len(idx):
        runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
        zones = [(float(z0 + r[0] * zbin), float(z0 + (r[-1] + 1) * zbin)) for r in runs]
    return good[k], zones


def plane_to_frame(normal: np.ndarray, d: float, rig) -> tuple:
    """Transforma analíticamente un plano n·p = d del marco de trabajo al marco final (Rigid2D)."""
    c, s = math.cos(rig.alpha), math.sin(rig.alpha)
    nx, ny, nz = normal
    n2 = np.array([nx * c + ny * s, -nx * s + ny * c, nz])
    d2 = d - nx * rig.dx - ny * rig.dy
    return n2, float(d2)


def ideal_from_planes(pl_left: dict, pl_right: dict):
    """Plano central vertical = bisectriz (en planta) de los planos de pared ajustados."""
    ang = []
    for pl in (pl_left, pl_right):
        n = pl["normal"]
        nh = np.array([n[0], n[1]])
        nh /= np.linalg.norm(nh)
        t = np.array([-nh[1], nh[0]])
        if t[1] < 0:
            t = -t
        ang.append(math.atan2(t[0], t[1]))
    alpha = -0.5 * (ang[0] + ang[1])
    return alpha, ang
