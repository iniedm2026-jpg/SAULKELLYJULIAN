# -*- coding: utf-8 -*-
"""
Luz libre entre paredes enfrentadas (secciones 15, 16 y 38 del requerimiento).

W(Y,Z) = X_derecha(Y,Z) − X_izquierda(Y,Z) = W_ideal − d_izq,max(Y,Z) − d_der,max(Y,Z)

calculada celda a celda sobre una rejilla (Y,Z) COMÚN a ambas paredes, usando en cada celda el
punto medido más intrusivo de cada pared (no promedios): no se usa "55 − mayor protuberancia
izquierda − mayor protuberancia derecha" salvo como indicador complementario de envolvente.
Donde alguna pared no tiene datos: NO DATA (sin interpolación).

Variantes (el sistema de defensas se toma en cuenta explícitamente):
  W        luz libre OPERABLE: todos los elementos observados (defensas fijas, elementos en la línea
           de agua, elementos verticales, salientes y paramento). Es el valor principal.
  W_fixed  sin los elementos en la línea de agua (su cota depende del nivel del agua al escanear).
  W_conc   entre PARAMENTOS de concreto: sin ningún elemento del sistema de defensas (fijas, línea de
           agua, horizontales y verticales). Detrás de una defensa la cara no es visible: NO DATA.
El elemento responsable de cada mínimo se identifica por el PUNTO medido que lo produce.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math

import numpy as np

from .util import fmt_station, group_max, group_argmax

VARIANTS = {"W": "operable (todos los elementos observados)",
            "W_fixed": "sin elementos en la línea de agua (defensas fijas incluidas)",
            "W_conc": "entre paramentos de concreto (sin sistema de defensas)"}


def rasterize_max(grid, key, ok, d, sel):
    """Máximo de d por celda y el índice del punto que lo produce, sobre los puntos `sel`."""
    m = ok & sel
    k = key[m]
    idx = np.flatnonzero(m)
    dmax = group_max(k, d[m], grid.n)
    am = group_argmax(k, d[m], grid.n)
    imax = np.where(am >= 0, idx[np.clip(am, 0, None)], -1)
    return dmax, imax


def clearance_grid(grid, rastL: dict, rastR: dict, ideal_width: float, variants: dict | None = None) -> dict:
    dL, dR = rastL["dmax"], rastR["dmax"]
    both = np.isfinite(dL) & np.isfinite(dR)
    W = np.where(both, ideal_width - dL - dR, np.nan)
    Wraw = np.where(np.isfinite(rastL["dmax_raw"]) & np.isfinite(rastR["dmax_raw"]),
                    ideal_width - rastL["dmax_raw"] - rastR["dmax_raw"], np.nan)
    Wasis = np.where(both & np.isfinite(rastL.get("dmax_asis", dL)) & np.isfinite(rastR.get("dmax_asis", dR)),
                     ideal_width - rastL.get("dmax_asis", dL) - rastR.get("dmax_asis", dR), np.nan)
    out = {"W": W, "W_raw": Wraw, "W_asis": Wasis, "both": both,
           "dL": {"W": dL}, "dR": {"W": dR}, "iL": {"W": rastL["imax"]}, "iR": {"W": rastR["imax"]}}
    for name, v in (variants or {}).items():
        a, b = v["L"][0], v["R"][0]
        ok = np.isfinite(a) & np.isfinite(b)
        out[name] = np.where(ok, ideal_width - a - b, np.nan)
        out["dL"][name], out["dR"][name] = a, b
        out["iL"][name], out["iR"][name] = v["L"][1], v["R"][1]
    return out


def _point_xyz(pts, j):
    if j is None or j < 0:
        return (np.nan, np.nan, np.nan)
    return (float(pts["X"][j]), float(pts["Y"][j]), float(pts["Z"][j]))


def owner_of(own: dict, j: int):
    """(ID, elemento) de la protuberancia (o cúmulo) a la que pertenece el punto j; '' si es cara."""
    if j is None or j < 0:
        return "", ""
    i = int(own["prot_of"][j])
    if i >= 0:
        p = own["prots"][i]
        return p["ID"], p.get("element", p["kind"])
    return "", "CARA"


def segment_table(grid, C: dict, rastL, rastR, ptsL, ptsR, owners: dict, P, length: float,
                  reg_unc: float) -> list:
    """Tabla por tramos de station_spacing (sección 16/26)."""
    Yc, Zc = grid.centers_flat()
    W, Wraw, Wasis, both = C["W"], C["W_raw"], C["W_asis"], C["both"]
    rows = []
    s = P.station_spacing
    nseg = int(math.floor(length / s + 1e-9))
    tail = length - nseg * s
    bounds = [(i * s, (i + 1) * s) for i in range(nseg)]
    if tail > 0.5 * s or nseg == 0:
        bounds.append((nseg * s, length))            # tramo final parcial (se reporta como tal)
    elif tail > 1e-9 and bounds:
        bounds[-1] = (bounds[-1][0], length)         # cola < 50 % del tramo: se integra al último
    for i, (y0, y1) in enumerate(bounds):
        inseg = (Yc >= y0) & (Yc < y1)
        cells = np.flatnonzero(inseg & both)
        anyL = inseg & np.isfinite(rastL["dmax"])
        anyR = inseg & np.isfinite(rastR["dmax"])
        row = {"Segment_ID": f"S{i + 1:03d}", "Y_Start": y0, "Y_End": y1,
               "Station_Start": fmt_station(y0, P.station_origin, 3 if abs(y0 - round(y0)) > 1e-6 else 0),
               "Station_End": fmt_station(y1, P.station_origin, 3 if abs(y1 - round(y1)) > 1e-6 else 0),
               "Ideal_Width": P.ideal_width}
        # variantes (defensas)
        for name, tag in (("W_fixed", "FixedFenders"), ("W_conc", "Concrete")):
            if name not in C:
                continue
            Wv = C[name]
            cv = np.flatnonzero(inseg & np.isfinite(Wv))
            if len(cv):
                kv = cv[np.argmin(Wv[cv])]
                row[f"Minimum_Clear_Width_{tag}"] = float(Wv[kv])
                row[f"Minimum_{tag}_Y"] = float(Yc[kv])
                row[f"Minimum_{tag}_Z"] = float(Zc[kv])
                row[f"Average_Clear_Width_{tag}"] = float(np.mean(Wv[cv]))
                row[f"Cells_{tag}"] = int(len(cv))
            else:
                row[f"Minimum_Clear_Width_{tag}"] = None
                row[f"Cells_{tag}"] = 0
        if len(cells) == 0:
            row.update({"Average_Clear_Width": None, "Minimum_Clear_Width": None, "Minimum_Clearance_Y": None,
                        "Minimum_Clearance_Z": None, "Left_Protrusion_ID": "", "Right_Protrusion_ID": "",
                        "Left_Intrusion": None, "Right_Intrusion": None, "Status": "NO DATA",
                        "Paired_Cells": 0, "Cells_Left_with_data": int(anyL.sum()),
                        "Cells_Right_with_data": int(anyR.sum())})
            rows.append(row)
            continue
        wv = W[cells]
        k = cells[np.argmin(wv)]
        jL = int(rastL["imax"][k])
        jR = int(rastR["imax"][k])
        xl = _point_xyz(ptsL, jL)
        xr = _point_xyz(ptsR, jR)
        idL, elL = owner_of(owners[-1], jL)
        idR, elR = owner_of(owners[+1], jR)
        iy0 = int(math.floor((y0 - grid.y0) / grid.cell))
        iy1 = int(math.ceil((y1 - grid.y0) / grid.cell))
        dL2 = grid.to2d(rastL["dmax"])[:, iy0:iy1]
        dR2 = grid.to2d(rastR["dmax"])[:, iy0:iy1]
        with np.errstate(all="ignore"):
            envL = np.nanmax(dL2, axis=1)
            envR = np.nanmax(dR2, axis=1)
        env = P.ideal_width - envL - envR
        env_ok = np.isfinite(env)
        W_env = float(np.nanmin(env)) if env_ok.any() else None
        Z_env = float(grid.zc[np.nanargmin(np.where(env_ok, env, np.inf))]) if env_ok.any() else None
        iz, iy = divmod(int(k), grid.ny)
        z0_, z1_ = max(0, iz - 2), min(grid.nz, iz + 3)
        y0_, y1_ = max(0, iy - 2), min(grid.ny, iy + 3)
        sub_raw = grid.to2d(Wraw)[z0_:z1_, y0_:y1_]
        Wr_local = float(np.nanmin(sub_raw)) if np.isfinite(sub_raw).any() else None
        n_exp = int((anyL | anyR).sum())
        cov = 100.0 * len(cells) / max(n_exp, 1)
        status = "OK" if cov >= 50 else ("LOW CONFIDENCE" if cov >= 10 else "LOW CONFIDENCE (cobertura muy baja)")
        row.update({
            "Average_Clear_Width": float(np.mean(wv)),
            "Minimum_Clear_Width": float(W[k]),
            "Minimum_Clearance_Y": float(Yc[k]), "Minimum_Clearance_Z": float(Zc[k]),
            "Minimum_Clearance_Station": fmt_station(float(Yc[k]), P.station_origin, decimals=3),
            "Left_Protrusion_ID": idL, "Right_Protrusion_ID": idR,
            "Left_Element": elL, "Right_Element": elR,
            "Left_Intrusion": float(rastL["dmax"][k]), "Right_Intrusion": float(rastR["dmax"][k]),
            "Left_Point_X": xl[0], "Left_Point_Y": xl[1], "Left_Point_Z": xl[2],
            "Right_Point_X": xr[0], "Right_Point_Y": xr[1], "Right_Point_Z": xr[2],
            "Minimum_Clear_Width_RAW_local": Wr_local,
            "Minimum_Clear_Width_AsIs": float(np.nanmin(Wasis[cells])) if np.isfinite(Wasis[cells]).any() else None,
            "Average_Clear_Width_AsIs": float(np.nanmean(Wasis[cells])) if np.isfinite(Wasis[cells]).any() else None,
            "Envelope_Clear_Width": W_env, "Envelope_Z": Z_env,
            "Paired_Cells": int(len(cells)), "Coverage_pct": cov,
            "Z_min_data": float(Zc[cells].min()), "Z_max_data": float(Zc[cells].max()),
            "Uncertainty_registration_m": reg_unc, "Status": status,
        })
        rows.append(row)
    return rows


def global_minimum(grid, C: dict, rastL, rastR, ptsL, ptsR, owners: dict, P, reg_unc: float,
                   variant: str = "W") -> dict:
    W = C[variant]
    ok = np.isfinite(W)
    if not ok.any():
        return {"status": "NO DATA", "variant": variant}
    k = int(np.flatnonzero(ok)[np.argmin(W[ok])])
    Yc, Zc = grid.centers_flat()
    dLv, dRv = C["dL"][variant], C["dR"][variant]
    jL = int(C["iL"][variant][k])
    jR = int(C["iR"][variant][k])
    iz, iy = divmod(k, grid.ny)
    z0_, z1_ = max(0, iz - 2), min(grid.nz, iz + 3)
    y0_, y1_ = max(0, iy - 2), min(grid.ny, iy + 3)
    wr = grid.to2d(C["W_raw"])[z0_:z1_, y0_:y1_]
    idL, elL = owner_of(owners[-1], jL)
    idR, elR = owner_of(owners[+1], jR)
    return {
        "status": "OK", "variant": variant, "variant_label": VARIANTS.get(variant, variant),
        "W_min": float(W[k]), "Y": float(Yc[k]), "Z": float(Zc[k]),
        "Station": fmt_station(float(Yc[k]), P.station_origin, decimals=3),
        "X_left": float(ptsL["X"][jL]) if jL >= 0 else None, "X_right": float(ptsR["X"][jR]) if jR >= 0 else None,
        "left_point": _point_xyz(ptsL, jL), "right_point": _point_xyz(ptsR, jR),
        "left_orig_index": int(ptsL["idx"][jL]) if jL >= 0 else None,
        "right_orig_index": int(ptsR["idx"][jR]) if jR >= 0 else None,
        "dL": float(dLv[k]), "dR": float(dRv[k]),
        "reduction_mm": (P.ideal_width - float(W[k])) * 1000.0,
        "left_id": idL, "right_id": idR, "left_element": elL, "right_element": elR,
        "W_raw_local_min": float(np.nanmin(wr)) if (variant == "W" and np.isfinite(wr).any()) else None,
        "W_asis_at_cell": float(C["W_asis"][k]) if (variant == "W" and np.isfinite(C["W_asis"][k])) else None,
        "W_asis_global_min": float(np.nanmin(C["W_asis"])) if (variant == "W" and np.isfinite(C["W_asis"]).any()) else None,
        "uncertainty_registration_m": reg_unc,
        "cell": k,
    }


def _row_max(D2, I2):
    """Por fila: máximo, columna e índice de punto (NaN/-1 en filas sin datos)."""
    ok = np.isfinite(D2)
    has = ok.any(1)
    col = np.argmax(np.where(ok, D2, -np.inf), axis=1)
    rows = np.arange(D2.shape[0])
    v = np.where(has, D2[rows, col], np.nan)
    j = np.where(has, I2[rows, col], -1)
    return v, col, j, has


def sweep_profiles(grid, C: dict, rastL, rastR, ptsL, ptsR, owners: dict, P, dz_lr: float = 0.0) -> dict:
    """BARRIDO COMPLETO: toda la recámara como un solo bloque.

    Para cada franja de cota Z (fila de la rejilla) y cada variante:
      envolvente de cada pared  e(Z) = máximo de d a lo largo de TODO el tramo (punto medido más intrusivo a
                                       cualquier Y), con su punto, su Y y la protuberancia responsable;
      luz de barrido            W_env(Z) = W_ideal − e_izq(Z) − e_der(Z)  (lo que limita a un cuerpo que recorre
                                       toda la recámara a esa cota);
      mínimo enfrentado         min_Y W(Y,Z) (misma Y y Z), su Y; ancho medio y nº de columnas pareadas.
    Además: envolvente con la nube RAW (validación) y sensibilidad al desfase vertical entre cadenas
    (pared derecha desplazada −dz_lr en Z)."""
    nz, ny = grid.nz, grid.ny
    zc = grid.zc
    out = {"zc": zc, "variants": {}}
    for v in ("W", "W_fixed", "W_conc"):
        if v not in C:
            continue
        dL2, dR2 = grid.to2d(C["dL"][v]), grid.to2d(C["dR"][v])
        iL2, iR2 = grid.to2d(C["iL"][v]), grid.to2d(C["iR"][v])
        eL, cL, jL, hL = _row_max(dL2, iL2)
        eR, cR, jR, hR = _row_max(dR2, iR2)
        Wenv = np.where(hL & hR, P.ideal_width - eL - eR, np.nan)
        W2 = grid.to2d(C[v])
        okW = np.isfinite(W2)
        hasW = okW.any(1)
        fcol = np.argmin(np.where(okW, W2, np.inf), axis=1)
        fmin = np.where(hasW, W2[np.arange(nz), fcol], np.nan)
        npair = okW.sum(1)
        with np.errstate(all="ignore"):
            fmean = np.where(hasW, np.nansum(np.where(okW, W2, 0.0), axis=1) / np.maximum(npair, 1), np.nan)
        # coordenadas EXACTAS del punto medido que define la envolvente (no el centro de celda)
        def _pt(pts, j, has, key):
            return np.where(has & (j >= 0), np.asarray(pts[key])[np.clip(j, 0, None)], np.nan)
        rowsd = {"eL": eL, "eR": eR, "jL": jL, "jR": jR,
                 "YL": _pt(ptsL, jL, hL, "Y"), "YR": _pt(ptsR, jR, hR, "Y"),
                 "XL": _pt(ptsL, jL, hL, "X"), "XR": _pt(ptsR, jR, hR, "X"),
                 "ZL": _pt(ptsL, jL, hL, "Z"), "ZR": _pt(ptsR, jR, hR, "Z"),
                 "W_env": Wenv, "W_face_min": fmin,
                 "Y_face_min": np.where(hasW, grid.yc[fcol], np.nan), "W_mean": fmean, "n_pair": npair,
                 "coverage_pct": 100.0 * npair / max(ny, 1)}
        idL = [owner_of(owners[-1], int(j)) if j >= 0 else ("", "") for j in jL]
        idR = [owner_of(owners[+1], int(j)) if j >= 0 else ("", "") for j in jR]
        rowsd["idL"] = [a for a, _ in idL]
        rowsd["elL"] = [b for _, b in idL]
        rowsd["idR"] = [a for a, _ in idR]
        rowsd["elR"] = [b for _, b in idR]
        g = {"status": "NO DATA"}
        if np.isfinite(Wenv).any():
            k = int(np.nanargmin(Wenv))
            pl, pr = _point_xyz(ptsL, int(jL[k])), _point_xyz(ptsR, int(jR[k]))
            g = {"status": "OK", "W_env_min": float(Wenv[k]), "Z_row": float(zc[k]), "row": k,
                 "dL": float(eL[k]), "dR": float(eR[k]), "left_point": pl, "right_point": pr,
                 "Y_left": pl[1], "Y_right": pr[1], "Z_left": pl[2], "Z_right": pr[2],
                 "Station_left": fmt_station(pl[1], P.station_origin, 3) if np.isfinite(pl[1]) else "",
                 "Station_right": fmt_station(pr[1], P.station_origin, 3) if np.isfinite(pr[1]) else "",
                 "left_id": idL[k][0], "left_element": idL[k][1], "right_id": idR[k][0], "right_element": idR[k][1],
                 "left_orig_index": int(ptsL["idx"][jL[k]]) if jL[k] >= 0 else None,
                 "right_orig_index": int(ptsR["idx"][jR[k]]) if jR[k] >= 0 else None,
                 "reduction_mm": (P.ideal_width - float(Wenv[k])) * 1000.0}
        if np.isfinite(fmin).any():
            kf = int(np.nanargmin(fmin))
            g.update({"W_face_min": float(fmin[kf]), "Z_face_min": float(zc[kf]), "Y_face_min": float(rowsd["Y_face_min"][kf])})
        if np.isfinite(fmean).any():
            w_ = np.where(np.isfinite(fmean), fmean * npair, 0.0)
            g["W_mean_block"] = float(w_.sum() / max(npair[np.isfinite(fmean)].sum(), 1))
        # sensibilidad: pared derecha desplazada −dz_lr en Z (alinear con el datum de la izquierda)
        if dz_lr and np.isfinite(eR).sum() > 2:
            okr = np.isfinite(eR)
            eRs = np.interp(zc, zc[okr] - dz_lr, eR[okr], left=np.nan, right=np.nan)
            Ws = np.where(np.isfinite(eL) & np.isfinite(eRs), P.ideal_width - eL - eRs, np.nan)
            if np.isfinite(Ws).any():
                ks = int(np.nanargmin(Ws))
                g["sensitivity_dz"] = {"dz_m": float(dz_lr), "W_env_min": float(Ws[ks]), "Z_row": float(zc[ks])}
        out["variants"][v] = {"rows": rowsd, "min": g}
    # envolvente RAW (todos los puntos, incluidos aislados y cúmulos) para la variante operable
    dLr, dRr = grid.to2d(rastL["dmax_raw"]), grid.to2d(rastR["dmax_raw"])
    eLr, _, _, hLr = _row_max(dLr, np.zeros(dLr.shape, np.int64))
    eRr, _, _, hRr = _row_max(dRr, np.zeros(dRr.shape, np.int64))
    Wr = np.where(hLr & hRr, P.ideal_width - eLr - eRr, np.nan)
    out["raw"] = {"W_env": Wr, "eL": eLr, "eR": eRr}
    if np.isfinite(Wr).any():
        kr = int(np.nanargmin(Wr))
        out["raw"]["min"] = {"W_env_min": float(Wr[kr]), "Z_row": float(zc[kr]), "dL": float(eLr[kr]), "dR": float(eRr[kr])}
    return out


def envelope_global(grid, rastL, rastR, P) -> dict:
    """Indicador complementario: por nivel Z, W_ideal − max_Y d_izq − max_Y d_der (todo el tramo)."""
    dL2 = grid.to2d(rastL["dmax"])
    dR2 = grid.to2d(rastR["dmax"])
    with np.errstate(all="ignore"):
        eL = np.nanmax(dL2, axis=1)
        eR = np.nanmax(dR2, axis=1)
    env = P.ideal_width - eL - eR
    ok = np.isfinite(env)
    if not ok.any():
        return {"status": "NO DATA"}
    i = int(np.nanargmin(np.where(ok, env, np.inf)))
    return {"status": "OK", "W_env_min": float(env[i]), "Z": float(grid.zc[i]), "per_z": env, "zc": grid.zc}
