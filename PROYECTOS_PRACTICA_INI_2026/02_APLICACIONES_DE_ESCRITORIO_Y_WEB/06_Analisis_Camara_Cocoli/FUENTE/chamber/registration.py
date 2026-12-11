# -*- coding: utf-8 -*-
"""
Diagnóstico y corrección (opcional) del registro relativo entre márgenes.

Fundamento geométrico
---------------------
En una recámara con agua, la cara de cada pared solo es visible desde las estaciones del margen
OPUESTO, mientras que la plataforma de coronación de cada margen se mide sobre todo desde las
estaciones del PROPIO margen. La arista superior de la cara (labio de coronación) y el borde de la
plataforma son el mismo elemento físico. Por lo tanto:

    borde de plataforma (cadena del margen)  ==  tope de la cara (cadena del margen opuesto)

Si las dos cadenas de estaciones están bien registradas, el "amarre" t(Y) es constante (solo refleja
el sesgo b del estimador de borde). Si t(Y) varía a lo largo de Y, existe un error de registro
relativo D(Y) entre cadenas, y cualquier ancho medido de cara a cara queda afectado por D(Y).

Modelo de corrección (supuestos explícitos, se reportan):
  A1. El borde de plataforma y el labio de la cara son la misma arista; el sesgo b del estimador es
      constante y se calibra en el bloque donde el amarre es plano (ambas cadenas coinciden).
  A2. Las paredes son rectas en planta (diseño): cualquier quiebre COMÚN en planta de las líneas de
      referencia se atribuye al registro. Un quiebre real de la obra a escala > 50 m no sería
      distinguible con estos datos.
  A3. No se corrige el desplazamiento longitudinal (Y) asociado a la rotación; se reporta su orden.

La corrección se aplica en X (dirección transversal) como funciones lineales por tramos de Y:
  pared izquierda (medida por la cadena del margen derecho):  ΔX_L(Y) = D(Y) − m(Y)
  pared derecha   (medida por la cadena del margen izquierdo): ΔX_R(Y) = − m(Y)

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math

import numpy as np

from .util import fit_piecewise_linear, mad_sigma


def _nanmed(*arrs):
    A = np.vstack(arrs)
    with np.errstate(all="ignore"):
        return np.nanmedian(A, axis=0)


def _flat_block(yc, t, fit, min_len=40.0, slope_tol=3e-4):
    """Tramo más largo del ajuste por tramos con pendiente ~0 (amarre plano)."""
    lo, hi = fit["x_range"]
    knots = [lo] + list(fit["knots"]) + [hi]
    best = None
    for a, b in zip(knots[:-1], knots[1:]):
        ys = np.linspace(a, b, 5)
        v = fit["predict"](ys)
        slope = (v[-1] - v[0]) / max(b - a, 1e-9)
        if abs(slope) < slope_tol and (b - a) >= min_len:
            if best is None or (b - a) > (best[1] - best[0]):
                best = (a, b, slope)
    return best


def z_consistency(tracks: dict, inr: np.ndarray, log, thr: float = 0.03) -> dict:
    """Consistencia VERTICAL entre cadenas (diagnóstico; no se corrige el datum).

    Si la cadena del margen izquierdo (plataforma izquierda y cara derecha) estuviera desplazada δ en Z
    respecto de la del margen derecho (plataforma derecha y cara izquierda), con coronaciones de igual
    geometría en ambos muros:
        (plataforma − tope de cara)_izq = T + δ ;  (plataforma − tope de cara)_der = T − δ
        ⇒ δ_arista = [ (plat − tope)_izq − (plat − tope)_der ] / 2
        δ_plataforma = plataforma_izq − plataforma_der            (si ambas tienen igual cota de diseño)
    La cota de las defensas fijas (si existen a la misma cota de diseño en ambos muros) da un tercer
    estimador independiente (se agrega en la etapa de defensas)."""
    L, R = tracks[-1], tracks[+1]
    a = L["deck_z"] - L["face_top_z"]
    b = R["deck_z"] - R["face_top_z"]
    ma = inr & np.isfinite(a)
    mb = inr & np.isfinite(b)
    res = {"evaluated": False}
    if ma.sum() >= 10 and mb.sum() >= 10:
        da, db = float(np.median(a[ma])), float(np.median(b[mb]))
        d_arris = 0.5 * (da - db)
        unc = 0.5 * math.sqrt((mad_sigma(a[ma]) ** 2) / ma.sum() + (mad_sigma(b[mb]) ** 2) / mb.sum())
        dl, dr = L["deck_z"][inr], R["deck_z"][inr]
        d_deck = float(np.nanmedian(dl) - np.nanmedian(dr))
        agree = abs(d_arris - d_deck) <= 0.04
        sig = abs(d_arris) > max(thr, 3 * unc)
        res = {"evaluated": True, "dz_arris_m": d_arris, "dz_arris_unc_m": unc, "dz_deck_m": d_deck,
               "deck_minus_top_left_m": da, "deck_minus_top_right_m": db, "estimators_agree": bool(agree),
               "dz_lr_m": d_arris if (sig and agree) else 0.0,
               "status": ("DESFASE VERTICAL ENTRE CADENAS" if (sig and agree) else
                          ("INDICIO NO CONCLUYENTE" if sig else "CONSISTENTE"))}
        # perfil a lo largo de Y (un desfase que varía indica también una inclinación relativa entre cadenas)
        dzb = 0.5 * (a - b)
        mb2 = inr & np.isfinite(dzb)
        if mb2.sum() >= 10:
            yv = L["yc"][mb2]
            vv = dzb[mb2]
            q = np.quantile(yv, [0.2, 0.4, 0.6, 0.8])
            res["dz_profile"] = {"y_work": yv.tolist(), "dz_m": vv.tolist()}
            res["dz_start_m"] = float(np.median(vv[yv <= q[0]]))
            res["dz_mid_m"] = float(np.median(vv[(yv >= q[1]) & (yv <= q[2])]))
            res["dz_end_m"] = float(np.median(vv[yv >= q[3]]))
            res["dz_p10_m"], res["dz_p90_m"] = (float(v_) for v_ in np.percentile(vv, [10, 90]))
            sl = float(np.polyfit(yv, vv, 1)[0])
            res["dz_slope_mm_per_100m"] = sl * 1e5
        log(f"  Consistencia vertical entre cadenas: δz (arista) = {d_arris*1000:+.0f} ± {unc*1000:.0f} mm; "
            f"δz (plataformas) = {d_deck*1000:+.0f} mm -> {res['status']} (diagnóstico; el datum no se modifica)"
            + (f"; a lo largo del tramo: inicio {res['dz_start_m']*1000:+.0f}, centro {res['dz_mid_m']*1000:+.0f}, "
               f"final {res['dz_end_m']*1000:+.0f} mm" if "dz_start_m" in res else ""))
    return res


def diagnose_and_correct(tracks: dict, y_range: tuple, log, mode: str = "auto",
                         thr_floor: float = 0.02) -> dict:
    """Calcula el amarre entre cadenas, decide y (si procede) estima la corrección.

    mode: 'auto' (corrige solo si la inconsistencia es significativa), 'none' (nunca corrige),
          'force' (corrige siempre).
    """
    L, R = tracks[-1], tracks[+1]
    yc = L["yc"]
    assert np.allclose(yc, R["yc"]) or len(yc) == len(R["yc"]), "Tramos de Y distintos entre paredes"
    y0, y1 = y_range
    inr = (yc >= y0) & (yc <= y1)
    zc = z_consistency(tracks, inr, log)

    X_DL, X_LpL, X_FL = L["deck_edge_x"], L["lip_x"], L["face"]      # DL: cadena L; LpL, FL: cadena R
    X_DR, X_LpR, X_FR = R["deck_edge_x"], R["lip_x"], R["face"]      # DR: cadena R; LpR, FR: cadena L
    t_l = X_DL - X_LpL
    t_r = X_LpR - X_DR
    t = _nanmed(t_l, t_r)
    ok = inr & np.isfinite(t)
    out = {"yc": yc, "t_left": t_l, "t_right": t_r, "t": t, "mode": mode, "applied": False, "z_check": zc}
    if ok.sum() < 10:
        log("  Registro: datos de coronación insuficientes para el amarre; no se evalúa ni corrige.")
        out.update({"status": "NO EVALUADO", "reason": "sin líneas de coronación suficientes"})
        return out

    # consistencia izquierda/derecha del amarre (ambas paredes deben ver el mismo D)
    both = ok & np.isfinite(t_l) & np.isfinite(t_r)
    lr_diff = t_l[both] - t_r[both]
    out["lr_consistency"] = {"median_mm": float(np.median(lr_diff) * 1000),
                             "sigma_mm": float(mad_sigma(lr_diff) * 1000), "n": int(both.sum())}

    fit_t = fit_piecewise_linear(yc[ok], t[ok], max_knots=3, min_seg=30.0)
    resid_t = t[ok] - fit_t["predict"](yc[ok])
    sig_t = mad_sigma(resid_t)
    block = _flat_block(yc, t, fit_t)
    if block is not None:
        ref = ok & (yc >= block[0]) & (yc <= block[1])
        b = -float(np.median(t[ref]))
        out["reference_block"] = {"y0": float(block[0]), "y1": float(block[1]), "slope": float(block[2])}
        calib_note = (f"b calibrado en el bloque Y={block[0]:.1f}–{block[1]:.1f} m (amarre plano: ambas "
                      f"cadenas coinciden)")
    else:
        ref = ok
        b = -float(np.median(t[ok]))
        out["reference_block"] = None
        calib_note = "no se encontró bloque de amarre plano: b calibrado con la mediana global (supuesto débil)"
    out["b_edge_bias_m"] = b
    out["b_uncertainty_m"] = float(mad_sigma(t[ref]) / max(np.sqrt(ref.sum()), 1.0)) if ref.sum() > 1 else float("nan")
    D = t + b
    Dfit_t = fit_t["predict"](yc) + b
    span = float(np.nanmax(np.abs(Dfit_t[inr]))) if inr.any() else 0.0
    thr = max(thr_floor, 4.0 * sig_t)
    out.update({"D_raw": D, "D_fit": Dfit_t, "D_knots": list(fit_t["knots"]), "D_sigma_bin_m": float(sig_t),
                "D_max_abs_m": span, "threshold_m": thr, "calibration": calib_note})
    inconsistent = span > thr

    # --- corroboración independiente: un desfase D entre cadenas también cambia el ancho medido cara a
    #     cara (cara izquierda: cadena R; cara derecha: cadena L) en la MISMA magnitud y signo. Si el
    #     ancho cara a cara no sigue a D, la variación del amarre es geometría local de la coronación
    #     (p. ej. junto a las compuertas) y no un error de registro.
    w = X_FR - X_FL
    okw = inr & np.isfinite(w)
    refw = okw & ref
    if refw.sum() >= 10:
        pw = np.polyfit(yc[refw], w[refw], 1)
    elif okw.sum() >= 10:
        pw = np.polyfit(yc[okw], w[okw], 1)
    else:
        pw = None
    corr = {"evaluated": False}
    if pw is not None:
        w_res = w - np.polyval(pw, yc)
        out["w_face_resid"] = w_res
        dep = okw & np.isfinite(Dfit_t) & (np.abs(Dfit_t) > thr)
        if dep.sum() >= 3:
            x = Dfit_t[dep]
            yv = w_res[dep]
            mis = float(np.median(np.abs(yv - x)))
            lim = max(thr, 0.5 * float(np.median(np.abs(x))))
            slope_c = float(np.sum(x * yv) / max(np.sum(x * x), 1e-12))
            corr = {"evaluated": True, "n_bins": int(dep.sum()), "median_abs_mismatch_m": mis, "limit_m": lim,
                    "regression_slope": slope_c, "corroborated": bool(mis <= lim and 0.5 <= slope_c <= 1.5),
                    "w_trend": [float(pw[0]), float(pw[1])]}
        else:
            corr = {"evaluated": True, "n_bins": int(dep.sum()), "corroborated": inconsistent is False,
                    "w_trend": [float(pw[0]), float(pw[1])]}
    out["corroboration"] = corr
    if not inconsistent:
        out["status"] = "CONSISTENTE"
    elif corr.get("corroborated", True):
        out["status"] = "INCONSISTENTE"
    else:
        out["status"] = "INCONSISTENCIA LOCAL NO CORROBORADA"
    log(f"  Registro entre márgenes: amarre t(Y) con {len(fit_t['knots'])} quiebre(s) {['%.1f' % k for k in fit_t['knots']]}; "
        f"|D| máx = {span:.3f} m (umbral {thr:.3f} m) -> {out['status']}")
    if corr.get("evaluated") and "median_abs_mismatch_m" in corr:
        log(f"    corroboración con el ancho cara a cara en {corr['n_bins']} tramos con |D| > umbral: discrepancia mediana "
            f"{corr['median_abs_mismatch_m']*1000:.0f} mm (límite {corr['limit_m']*1000:.0f} mm), pendiente "
            f"{corr['regression_slope']:+.2f} (esperada ≈ +1) -> {'CORROBORADO' if corr['corroborated'] else 'NO corroborado'}")

    do = (mode == "force") or (mode == "auto" and inconsistent and corr.get("corroborated", True))
    if not do:
        out["dX_left"] = lambda y: np.zeros_like(np.asarray(y, float))
        out["dX_right"] = lambda y: np.zeros_like(np.asarray(y, float))
        return out

    # --- modo común (A2): líneas en el marco de la cadena L tras aplicar D a la cadena R
    Dfun = fit_t["predict"]
    Dy = Dfun(yc) + b
    lines = {"deck_izq(L)": X_DL, "labio_der(L)": X_LpR, "cara_der(L)": X_FR,
             "deck_der(R)": X_DR + Dy, "labio_izq(R)": X_LpL + Dy, "cara_izq(R)": X_FL + Dy}
    # pendiente de referencia y ordenadas en el bloque de referencia
    slopes, resid = [], {}
    for k, v in lines.items():
        mm = ref & np.isfinite(v)
        if mm.sum() < 5:
            continue
        p = np.polyfit(yc[mm], v[mm], 1)
        slopes.append(p[0])
    s_ref = float(np.median(slopes))
    for k, v in lines.items():
        mm = ref & np.isfinite(v)
        if mm.sum() < 5:
            resid[k] = np.full_like(yc, np.nan)
            continue
        a = float(np.median(v[mm] - s_ref * yc[mm]))
        resid[k] = v - (a + s_ref * yc)
    left_struct = _nanmed(resid["deck_izq(L)"], resid["labio_izq(R)"], resid["cara_izq(R)"])
    right_struct = _nanmed(resid["labio_der(L)"], resid["cara_der(L)"], resid["deck_der(R)"])
    with np.errstate(all="ignore"):
        m_raw = np.nanmean(np.vstack([left_struct, right_struct]), axis=0)
    okm = inr & np.isfinite(m_raw)
    fit_m = fit_piecewise_linear(yc[okm], m_raw[okm], max_knots=3, min_seg=30.0)
    mfun = fit_m["predict"]
    # anclar el modo común a 0 en el bloque de referencia (calibre)
    m_ref = float(np.median(mfun(yc[ref]))) if ref.any() else 0.0

    def m_of(y):
        return mfun(np.asarray(y, float)) - m_ref

    def dX_left(y):
        y = np.asarray(y, float)
        return (Dfun(y) + b) - m_of(y)

    def dX_right(y):
        y = np.asarray(y, float)
        return -m_of(y)

    # validación: amarre tras corregir y rectitud tras corregir
    tl_c = t_l + b - (Dfun(yc) + b)
    tr_c = t_r + b - (Dfun(yc) + b)
    val = np.r_[tl_c[inr & np.isfinite(tl_c)], tr_c[inr & np.isfinite(tr_c)]]
    straight_res = {}
    for k, v in resid.items():
        rr = v - m_of(yc)
        rr = rr[inr & np.isfinite(rr)]
        if len(rr):
            straight_res[k] = {"rms_mm": float(np.sqrt(np.mean(rr ** 2)) * 1000),
                               "robust_sigma_mm": float(mad_sigma(rr) * 1000),
                               "p95_abs_mm": float(np.percentile(np.abs(rr), 95) * 1000)}
    out.update({
        "applied": True,
        "m_raw": m_raw, "m_fit": m_of(yc), "m_knots": list(fit_m["knots"]), "s_ref": s_ref,
        "dX_left": dX_left, "dX_right": dX_right,
        "dX_left_bins": dX_left(yc), "dX_right_bins": dX_right(yc),
        "lines_resid": resid, "left_struct": left_struct, "right_struct": right_struct,
        "tie_after_correction": {"robust_sigma_mm": float(mad_sigma(val) * 1000),
                                 "p95_abs_mm": float(np.percentile(np.abs(val), 95) * 1000),
                                 "max_abs_mm": float(np.max(np.abs(val)) * 1000)},
        "straightness_after_correction": straight_res,
    })
    rot_rel = np.degrees(np.arctan(np.gradient(Dfun(yc), yc)))
    out["relative_rotation_deg_range"] = (float(np.nanmin(rot_rel[inr])), float(np.nanmax(rot_rel[inr])))
    out["longitudinal_shift_order_m"] = float(np.nanmax(np.abs(np.gradient(Dfun(yc), yc)[inr])) * 55.0)
    log(f"  Corrección aplicada: ΔX_izq ∈ [{np.nanmin(out['dX_left_bins'][inr]):+.3f}, {np.nanmax(out['dX_left_bins'][inr]):+.3f}] m, "
        f"ΔX_der ∈ [{np.nanmin(out['dX_right_bins'][inr]):+.3f}, {np.nanmax(out['dX_right_bins'][inr]):+.3f}] m; "
        f"amarre residual σ={out['tie_after_correction']['robust_sigma_mm']:.1f} mm, "
        f"p95={out['tie_after_correction']['p95_abs_mm']:.1f} mm")
    return out
