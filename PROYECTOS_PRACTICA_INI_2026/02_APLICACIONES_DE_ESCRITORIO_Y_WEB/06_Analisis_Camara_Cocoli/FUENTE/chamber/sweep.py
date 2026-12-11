# -*- coding: utf-8 -*-
"""
BARRIDO COMPLETO de la recámara: toda la recámara como un solo bloque.

En lugar de secciones y tramos cada N m, se analiza el tramo completo (0+000 al final) a la vez:
  * Sección de barrido: proyección sobre el plano X–Z de TODOS los puntos de pared filtrados del tramo,
    con la ENVOLVENTE real de cada pared (punto medido más intrusivo a cualquier Y, por franja de cota
    de la rejilla), la cara típica (mediana a lo largo de Y), los planos ideales, el plano central, la
    cota ideal de 55.000 m, la luz de barrido mínima y el mínimo enfrentado. Las protuberancias que
    definen la envolvente se rotulan con su ID, intrusión y la Y donde está su máximo.
  * Luz de barrido W_env(Z) = 55 − máx_Y d_izq(Z) − máx_Y d_der(Z): lo que limita a un cuerpo que recorre
    TODA la recámara a esa cota. Se compara con el mínimo enfrentado min_Y W(Y,Z) (misma Y y Z).
  * Tabla por cota (BARRIDO_POR_COTA) con los responsables de cada máximo, para las tres variantes
    (operable, sin elementos en la línea de agua, entre paramentos) y la envolvente RAW.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math
import os
import warnings

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from .sections import IDEAL_COLOR, REAL_COLOR, CENTER_COLOR, CONF_COLORS, _spread_labels
from .util import fmt_station

AI_NOTE = "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2) · Uso interno ACP"
TAGS = {"DEFENSA FIJA": " [defensa fija]", "LÍNEA DE AGUA": " [línea de agua]", "ELEMENTO HORIZONTAL": " [elem. horizontal]",
        "ELEMENTO VERTICAL": " [elem. vertical]", "PARAMENTO": " [paramento]", "SALIENTE": ""}


def envelope_groups(SWv: dict, side: int):
    """Protuberancias que definen la envolvente de una pared (en al menos una franja de cota); por
    protuberancia se conserva la franja de mayor intrusión. Ordenadas de mayor a menor intrusión."""
    rows = SWv["rows"]
    ids = rows["idL"] if side == -1 else rows["idR"]
    els = rows["elL"] if side == -1 else rows["elR"]
    e = rows["eL"] if side == -1 else rows["eR"]
    jj = rows["jL"] if side == -1 else rows["jR"]
    best = {}
    for k in range(len(e)):
        if not np.isfinite(e[k]) or not ids[k] or jj[k] < 0:
            continue
        b = best.get(ids[k])
        if b is None:
            best[ids[k]] = {"ID": ids[k], "element": els[k], "d": float(e[k]), "k": k, "j": int(jj[k]), "n_rows": 1}
        else:
            b["n_rows"] += 1
            if e[k] > b["d"]:
                b.update(d=float(e[k]), k=k, j=int(jj[k]))
    return sorted(best.values(), key=lambda g: -g["d"])


def row_stats(G, side):
    """Por franja de cota: mediana a lo largo de Y de la superficie de celda (cara típica) y percentil 99."""
    grid = G["grid"]
    Dm = grid.to2d(G[side]["rast"]["dmed"])
    Dx = grid.to2d(G[side]["rast"]["dmax"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        med = np.nanmedian(Dm, axis=1)
        p99 = np.nanpercentile(Dx, 99, axis=1)
    return med, p99


def _draw_wall(ax, ctx, side, groups, max_labels, label_fs=7.0):
    w = ctx.walls[side]
    h = ctx.h
    SW = ctx.CL["sweep"]
    zc = SW["zc"]
    rows = SW["variants"]["W"]["rows"]
    e = rows["eL"] if side == -1 else rows["eR"]
    med, p99 = row_stats(ctx.G, side)
    ideal = -h if side == -1 else h
    emax = float(np.nanmax(e)) if np.isfinite(e).any() else 0.3
    span_in = max(0.9, min(emax, 2.5) + 0.25)
    xl, xr = (ideal - 1.25, ideal + span_in) if side == -1 else (ideal - span_in, ideal + 1.25)
    ii = np.flatnonzero(w["inr"] & w["keep"])
    X, Z = w["X"][ii], w["Z"][ii]
    m = (X >= xl) & (X <= xr)
    fin = np.isfinite(e)
    zlo = (float(np.min(zc[fin])) - 0.4) if fin.any() else float(np.min(Z))
    zhi = max(ctx.crest.values()) + 0.3
    xb = np.arange(xl, xr + 1e-9, 0.005)
    zb = np.arange(zlo, zhi + 1e-9, 0.02)
    Hh = np.histogram2d(X[m], Z[m], bins=[xb, zb])[0]
    ax.imshow(np.log10(Hh.T + 1), origin="lower", extent=[xb[0], xb[-1], zb[0], zb[-1]], aspect="auto", cmap="Greys",
              vmin=0, vmax=max(1e-6, np.log10(Hh.max() + 1)), interpolation="nearest", zorder=0)
    tolm = float(np.median(ctx.G[side]["tol"]["tol_cell"][np.isfinite(ctx.G[side]["rast"]["dmax"])]))
    if side == -1:
        ax.axvspan(ideal, ideal + tolm, color="#fee2e2", alpha=0.6, lw=0, zorder=1)
    else:
        ax.axvspan(ideal - tolm, ideal, color="#fee2e2", alpha=0.6, lw=0, zorder=1)
    ax.axvline(ideal, color=IDEAL_COLOR, lw=1.6, zorder=3)
    sgn = 1 if side == -1 else -1
    ax.plot(ideal + sgn * e, zc, color=REAL_COLOR, lw=1.4, zorder=4, label="Envolvente real (máx. a cualquier Y)")
    ax.plot(ideal + sgn * med, zc, color="#065f46", lw=1.0, ls="--", zorder=4, label="Cara típica (mediana a lo largo de Y)")
    ax.plot(ideal + sgn * p99, zc, color="#d97706", lw=0.8, ls=":", zorder=4, label="Percentil 99 a lo largo de Y")
    ax.set_xlim(xl, xr)
    ax.set_ylim(zlo, zhi)
    ax.grid(True, color="#e5e7eb", lw=0.5)
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Elevación Z (m)")
    nm = "IZQUIERDA" if side == -1 else "DERECHA"
    ax.set_title(f"Pared {nm}: barrido completo (+ = hacia el interior)", fontsize=10)
    ax.legend(fontsize=6.5, loc="lower right" if side == -1 else "lower left")
    pid = {p["ID"]: p for p in w["prots"]}
    shown = groups[:max_labels]
    if shown:
        n = len(shown)
        gap = (zhi - zlo) * (0.075 if n <= 14 else max(0.012, 0.95 / n))
        targets = [float(w["Z"][g_["j"]]) for g_ in shown]
        ys = _spread_labels(targets, zlo + gap * 0.6, zhi - gap * 0.6, gap)
        xlab = xl + 0.04 * (xr - xl) if side == -1 else xr - 0.04 * (xr - xl)
        ha = "left" if side == -1 else "right"
        for g_, yl in zip(shown, ys):
            j = g_["j"]
            p = pid.get(g_["ID"], {})
            conf = p.get("confidence", "")
            yj = float(w["Y"][j])
            txt = (f"{g_['ID']}{TAGS.get(g_['element'], '')}\nIntrusión = {g_['d']:.3f} m ({g_['d']*1000:.0f} mm)\n"
                   f"Y = {yj:.3f} m ({fmt_station(yj, ctx.P.station_origin, 3)})" + (f"  [{conf}]" if conf else ""))
            ax.plot(float(w["X"][j]), float(w["Z"][j]), marker="v", ms=5, color="#7c3aed", zorder=6)
            ax.annotate(txt, xy=(float(w["X"][j]), float(w["Z"][j])), xytext=(xlab, yl), fontsize=label_fs,
                        color=CONF_COLORS.get(conf, "#111827"), ha=ha, va="center", zorder=7,
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#c4b5fd", lw=0.6, alpha=0.93),
                        arrowprops=dict(arrowstyle="->", color="#7c3aed", lw=0.8, shrinkA=0, shrinkB=2))
    return (zlo, zhi)


def render_sweep_section(ctx, out_path, max_labels=14) -> dict:
    """Sección única de BARRIDO COMPLETO (más una versión ampliada por pared con todas las etiquetas)."""
    P, h = ctx.P, ctx.h
    L = ctx.geo["length"]
    SW = ctx.CL["sweep"]
    zc = SW["zc"]
    V = SW["variants"]
    rowsW, mW = V["W"]["rows"], V["W"]["min"]
    walls = ctx.walls
    ii = {s: np.flatnonzero(walls[s]["inr"] & walls[s]["keep"]) for s in (-1, +1)}
    crest = max(ctx.crest.values())
    # límites robustos de los datos (percentiles 0.01 % / 99.99 %: un punto atípico no fija el límite)
    zmin_d = min(float(np.percentile(walls[s]["Z"][ii[s]], 0.01)) for s in (-1, +1))
    zmax_d = max(float(np.percentile(walls[s]["Z"][ii[s]], 99.99)) for s in (-1, +1))
    zlim = (math.floor(zmin_d) - 1.0, max(crest, zmax_d) + 1.8)
    gL, gR = envelope_groups(V["W"], -1), envelope_groups(V["W"], +1)
    fig = plt.figure(figsize=(18, 12.8), dpi=110)
    gs = GridSpec(2, 3, figure=fig, height_ratios=[1.0, 1.5], width_ratios=[1.25, 0.62, 1.25],
                  hspace=0.25, wspace=0.22, left=0.05, right=0.985, top=0.875, bottom=0.07)
    ax0 = fig.add_subplot(gs[0, :])
    xb = np.arange(-h - 6.0, h + 6.0 + 1e-9, 0.04)
    zb = np.arange(zlim[0], zlim[1] + 1e-9, 0.02)
    Hh = sum(np.histogram2d(walls[s]["X"][ii[s]], walls[s]["Z"][ii[s]], bins=[xb, zb])[0] for s in (-1, +1))
    ax0.imshow(np.log10(Hh.T + 1), origin="lower", extent=[xb[0], xb[-1], zb[0], zb[-1]], aspect="auto", cmap="Greys",
               vmin=0, vmax=max(1e-6, np.log10(Hh.max() + 1)), interpolation="nearest", zorder=0)
    for s_ in (-1, +1):
        e = rowsW["eL"] if s_ == -1 else rowsW["eR"]
        med, _ = row_stats(ctx.G, s_)
        ax0.plot(s_ * h - s_ * e, zc, color=REAL_COLOR, lw=1.6, zorder=4)
        ax0.plot(s_ * h - s_ * med, zc, color="#065f46", lw=0.9, ls="--", zorder=4)
        cz = ctx.crest[s_]
        ax0.plot([s_ * h, s_ * (h + 6.0)], [cz, cz], color="#9ca3af", lw=1.2, zorder=1)
        ax0.plot([s_ * h, s_ * h], [zmin_d, crest], color=IDEAL_COLOR, lw=1.8, zorder=3)
        ax0.plot([s_ * h, s_ * h], [zlim[0], zmin_d], color=IDEAL_COLOR, lw=1.0, ls=(0, (4, 4)), zorder=3)
    ax0.axvline(0.0, color=CENTER_COLOR, lw=1.0, ls=(0, (8, 3, 2, 3)), zorder=1)
    ax0.axhspan(zlim[0], zmin_d, color="#f3f4f6", zorder=0)
    ax0.text(-13.0, 0.5 * (zlim[0] + zmin_d), f"SIN DATOS bajo Z ≈ {zmin_d:.2f} m (lámina de agua / no escaneado)",
             ha="center", va="center", fontsize=8.5, color="#6b7280")
    ax0.text(0.4, 0.5 * (zlim[0] + zmin_d), "Plano central (X = 0)", color=CENTER_COLOR, fontsize=8, va="center")
    zi = crest + 1.05
    ax0.annotate("", xy=(-h, zi), xytext=(h, zi), arrowprops=dict(arrowstyle="<->", color=IDEAL_COLOR, lw=1.1))
    ax0.text(0.0, zi + 0.12, f"{P.ideal_width:.3f} m (ideal)", ha="center", va="bottom", color=IDEAL_COLOR, fontsize=10)
    if mW.get("status") == "OK":
        zr = float(zc[mW["row"]])
        ax0.annotate("", xy=(-h + mW["dL"], zr), xytext=(h - mW["dR"], zr),
                     arrowprops=dict(arrowstyle="<->", color="#166534", lw=1.4))
        ax0.text(0.0, zr + 0.12, f"Luz de barrido mínima = {mW['W_env_min']:.3f} m (Z = {zr:.2f}; máximo izq. en "
                 f"Y = {mW['Y_left']:.2f}, der. en Y = {mW['Y_right']:.2f})", ha="center", va="bottom", color="#166534",
                 fontsize=10, fontweight="bold")
    g = ctx.CL["gmin"]
    if g.get("status") == "OK":
        zf = g["Z"]
        close = mW.get("status") == "OK" and abs(zf - float(zc[mW["row"]])) < 0.6
        ax0.annotate("", xy=(-h + g["dL"], zf), xytext=(h - g["dR"], zf),
                     arrowprops=dict(arrowstyle="<->", color="#0f766e", lw=1.0, ls="--"))
        ax0.text(0.0, zf + (-0.14 if close else 0.12), f"W mínimo enfrentado (misma Y y Z) = {g['W_min']:.3f} m "
                 f"(Y = {g['Y']:.3f}, Z = {zf:.2f})", ha="center", va="top" if close else "bottom", color="#0f766e",
                 fontsize=9)
    ax0.set_xlim(-h - 6.0, h + 6.0)
    ax0.set_ylim(*zlim)
    ax0.set_xticks(np.arange(-30, 31, 5))
    ax0.grid(True, color="#d1d5db", lw=0.6)
    ax0.set_xlabel("X transversal (m) — plano central X = 0")
    ax0.set_ylabel("Elevación Z (m)")
    ax0.text(-h, zlim[1] - 0.25, "PARED IZQUIERDA", ha="center", va="top", fontsize=9, color="#374151")
    ax0.text(h, zlim[1] - 0.25, "PARED DERECHA", ha="center", va="top", fontsize=9, color="#374151")
    nL, nR = len(ii[-1]), len(ii[+1])
    fig.suptitle(f"SECCIÓN DE BARRIDO COMPLETO — toda la recámara como un solo bloque: Y = 0.000 a {L:.3f} m "
                 f"(0+000 a {fmt_station(L, P.station_origin, 3)})\nProyección sobre el plano X–Z de TODOS los puntos "
                 + ("de CONCRETO filtrados — defensas y elementos adosados omitidos" if getattr(P, "concrete_only", False)
                    else "de pared filtrados") + f" (izq. {nL:,} / der. {nR:,})", fontsize=12, fontweight="bold", y=0.995)
    fig.text(0.05, 0.915, "Rojo: planos ideales (separación 55.000 m) · Verde: envolvente real = punto medido más intrusivo "
             "a CUALQUIER Y por franja de cota de la rejilla · Verde discontinuo: cara típica (mediana a lo largo de Y)\n"
             "Gris: densidad de puntos (escala logarítmica) · Azul: plano central · Las etiquetas indican la Y (y la estación) "
             "donde está cada máximo.", fontsize=8.3, color="#374151", va="top")
    axL = fig.add_subplot(gs[1, 0])
    axW = fig.add_subplot(gs[1, 1])
    axR = fig.add_subplot(gs[1, 2])
    zr2 = _draw_wall(axL, ctx, -1, gL, max_labels)
    _draw_wall(axR, ctx, +1, gR, max_labels)
    for v, col, ls, lw, lab in (("W", REAL_COLOR, "-", 1.6, "barrido entre paramentos de concreto" if getattr(P, "concrete_only", False)
                                 else "barrido operable (envolvente)"),
                                ("W_fixed", "#2563eb", "--", 1.0, "barrido sin línea de agua"),
                                ("W_conc", "#6b7280", ":", 1.1, "barrido entre paramentos")):
        if v in V:
            axW.plot(V[v]["rows"]["W_env"], zc, color=col, ls=ls, lw=lw, label=lab)
    axW.plot(rowsW["W_face_min"], zc, color="#0f766e", lw=0.8, ls="-.", label="mínimo enfrentado (misma Y)")
    if mW.get("status") == "OK":
        k = mW["row"]
        axW.plot(mW["W_env_min"], zc[k], "o", color="#166534", ms=5)
        axW.annotate(f"{mW['W_env_min']:.3f} m", xy=(mW["W_env_min"], zc[k]), xytext=(8, 0), textcoords="offset points",
                     fontsize=8, color="#166534", va="center")
    axW.axvline(P.ideal_width, color=IDEAL_COLOR, lw=1.4)
    vals = np.concatenate([V[v]["rows"]["W_env"] for v in V] + [rowsW["W_face_min"]])
    vals = vals[np.isfinite(vals)]
    if len(vals):
        axW.set_xlim(min(vals.min() - 0.1, P.ideal_width - 0.2), P.ideal_width + 0.15)
    axW.set_ylim(*zr2)
    axW.grid(True, color="#e5e7eb", lw=0.6)
    axW.set_xlabel("W(Z) (m)")
    axW.tick_params(axis="x", labelsize=7)
    axW.set_title("Ancho por cota en TODA la recámara\nbarrido = 55 − máx_Y d_izq − máx_Y d_der", fontsize=9)
    axW.legend(fontsize=6.3, loc="lower left")
    fig.text(0.985, 0.005, AI_NOTE, ha="right", fontsize=6.5, color="#6b7280")
    fig.savefig(out_path, dpi=110)
    plt.close(fig)
    zooms = []
    for side, gg, nm in ((-1, gL, "IZQUIERDA"), (+1, gR, "DERECHA")):
        zp = out_path.replace(".png", f"_ZOOM_{nm}.png")
        n = len(gg)
        fig = plt.figure(figsize=(16, max(11.0, 0.40 * n + 4.0)), dpi=100)
        ax = fig.add_axes([0.06, 0.04, 0.9, 0.88])
        _draw_wall(ax, ctx, side, gg, 10_000, label_fs=6.6)
        fig.suptitle(f"BARRIDO COMPLETO — PARED {nm}: las {n} protuberancias que definen la envolvente\n"
                     f"(punto más intrusivo a cualquier Y en alguna franja de cota), con la Y de su máximo",
                     fontsize=11.5, fontweight="bold", y=0.995)
        fig.text(0.985, 0.005, AI_NOTE, ha="right", fontsize=6.5, color="#6b7280")
        fig.savefig(zp, dpi=100)
        plt.close(fig)
        zooms.append(os.path.basename(zp))
    return {"file": os.path.basename(out_path), "zoom": " · ".join(zooms), "zoom_files": zooms, "Y": L / 2.0,
            "n_left": int(nL), "n_right": int(nR), "n_prot_left": len(gL), "n_prot_right": len(gR),
            "W_min_section": mW.get("W_env_min"), "Z_W_min": mW.get("Z_row"), "status": "OK",
            "groups": {-1: gL, +1: gR}}


def sweep_rows(CL, P) -> list:
    """Tabla BARRIDO_POR_COTA: una fila por franja de cota con datos en alguna pared."""
    SW = CL["sweep"]
    zc = SW["zc"]
    V = SW["variants"]
    out = []
    for k in range(len(zc)):
        r = {"Z_Center": float(zc[k])}
        anyd = False
        for v, tag in (("W", ""), ("W_fixed", "_FixedFenders"), ("W_conc", "_Concrete")):
            if v not in V:
                continue
            rw = V[v]["rows"]
            for kk in ("eL", "eR"):
                if np.isfinite(rw[kk][k]):
                    anyd = True
            r[f"W_Sweep{tag}_m"] = float(rw["W_env"][k]) if np.isfinite(rw["W_env"][k]) else None
            r[f"W_Facing_Min{tag}_m"] = float(rw["W_face_min"][k]) if np.isfinite(rw["W_face_min"][k]) else None
            if v == "W":
                r.update({
                    "Left_Envelope_mm": float(rw["eL"][k] * 1000) if np.isfinite(rw["eL"][k]) else None,
                    "Left_Envelope_ID": rw["idL"][k], "Left_Envelope_Element": rw["elL"][k],
                    "Left_Envelope_Y": float(rw["YL"][k]) if np.isfinite(rw["YL"][k]) else None,
                    "Left_Envelope_Station": fmt_station(float(rw["YL"][k]), P.station_origin, 3) if np.isfinite(rw["YL"][k]) else "",
                    "Left_Envelope_X": float(rw["XL"][k]) if np.isfinite(rw["XL"][k]) else None,
                    "Left_Envelope_Z": float(rw["ZL"][k]) if np.isfinite(rw["ZL"][k]) else None,
                    "Right_Envelope_X": float(rw["XR"][k]) if np.isfinite(rw["XR"][k]) else None,
                    "Right_Envelope_Z": float(rw["ZR"][k]) if np.isfinite(rw["ZR"][k]) else None,
                    "Right_Envelope_mm": float(rw["eR"][k] * 1000) if np.isfinite(rw["eR"][k]) else None,
                    "Right_Envelope_ID": rw["idR"][k], "Right_Envelope_Element": rw["elR"][k],
                    "Right_Envelope_Y": float(rw["YR"][k]) if np.isfinite(rw["YR"][k]) else None,
                    "Right_Envelope_Station": fmt_station(float(rw["YR"][k]), P.station_origin, 3) if np.isfinite(rw["YR"][k]) else "",
                    "Y_Facing_Min": float(rw["Y_face_min"][k]) if np.isfinite(rw["Y_face_min"][k]) else None,
                    "W_Mean_m": float(rw["W_mean"][k]) if np.isfinite(rw["W_mean"][k]) else None,
                    "Paired_Columns": int(rw["n_pair"][k]), "Paired_Coverage_pct": float(rw["coverage_pct"][k])})
        raw = SW.get("raw", {}).get("W_env")
        r["W_Sweep_RAW_m"] = float(raw[k]) if raw is not None and np.isfinite(raw[k]) else None
        if anyd:
            out.append(r)
    return out


SWEEP_HEADER = ["Z_Center", "W_Sweep_m", "W_Facing_Min_m", "Y_Facing_Min", "W_Mean_m", "Left_Envelope_mm",
                "Left_Envelope_ID", "Left_Envelope_Element", "Left_Envelope_X", "Left_Envelope_Y", "Left_Envelope_Z",
                "Left_Envelope_Station", "Right_Envelope_mm", "Right_Envelope_ID", "Right_Envelope_Element",
                "Right_Envelope_X", "Right_Envelope_Y", "Right_Envelope_Z", "Right_Envelope_Station",
                "W_Sweep_FixedFenders_m", "W_Facing_Min_FixedFenders_m",
                "W_Sweep_Concrete_m", "W_Facing_Min_Concrete_m", "W_Sweep_RAW_m", "Paired_Columns", "Paired_Coverage_pct"]
SWEEP_DEC = {k: 4 for k in SWEEP_HEADER}
SWEEP_DEC.update({"Z_Center": 4, "Left_Envelope_mm": 1, "Right_Envelope_mm": 1, "Paired_Coverage_pct": 1,
                  "Left_Envelope_Y": 3, "Right_Envelope_Y": 3, "Y_Facing_Min": 3, "Left_Envelope_X": 3,
                  "Right_Envelope_X": 3, "Left_Envelope_Z": 3, "Right_Envelope_Z": 3})


def sweep_clearance_figure(CL, P, L, out_path):
    """CLEARANCE_BARRIDO.png: envolventes por pared, luz de barrido por variante y cobertura, vs cota."""
    from .fenders import ELEMENT_COLORS, CLS_SALIENT, CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT
    elc = {"SALIENTE": ELEMENT_COLORS[CLS_SALIENT], "DEFENSA FIJA": ELEMENT_COLORS[CLS_FIXED],
           "LÍNEA DE AGUA": ELEMENT_COLORS[CLS_WATER], "ELEMENTO HORIZONTAL": ELEMENT_COLORS[CLS_HORIZ],
           "ELEMENTO VERTICAL": ELEMENT_COLORS[CLS_VERT], "PARAMENTO": "#dc2626", "CARA": "#9ca3af", "": "#9ca3af"}
    SW = CL["sweep"]
    zc = SW["zc"]
    V = SW["variants"]
    rw = V["W"]["rows"]
    conc = bool(getattr(P, "concrete_only", False))
    fig, axs = plt.subplots(1, 3, figsize=(20, 10), dpi=110, gridspec_kw={"width_ratios": [1.3, 1.3, 0.6]})
    ax = axs[0]
    for side, key, idk, nm, mk in ((-1, "eL", "elL", "izquierda", "o"), (+1, "eR", "elR", "derecha", "s")):
        e = rw[key] * 1000
        cols = [elc.get(x, "#9ca3af") for x in rw[idk]]
        ax.plot(e, zc, color="#374151" if side == -1 else "#9ca3af", lw=0.8, label=f"envolvente pared {nm}")
        ax.scatter(e, zc, c=cols, s=8, marker=mk, zorder=3)
    for nm_, c_ in elc.items():
        if nm_ in ("", "CARA"):
            continue
        ax.scatter([], [], c=c_, s=20, label=nm_.lower())
    ax.set_xlabel("Intrusión máxima a lo largo de TODA la recámara (mm)")
    ax.set_ylabel("Elevación Z (m)")
    ax.grid(True, color="#e5e7eb")
    ax.legend(fontsize=7.5, loc="lower right")
    ax.set_title("Envolvente de cada pared por cota" + (" (concreto)" if conc else " (color = tipo de elemento responsable)"),
                 fontsize=10)
    ax = axs[1]
    for v, col, ls, lw, lab in (("W", "#16a34a", "-", 2.0, "Luz de barrido ENTRE PAREDES DE CONCRETO (sin defensas)" if conc
                                 else "Luz de barrido OPERABLE (todos los elementos)"),
                                ("W_fixed", "#2563eb", "--", 1.2, "Luz de barrido sin elementos en la línea de agua"),
                                ("W_conc", "#6b7280", ":", 1.4, "Luz de barrido entre paramentos de concreto")):
        if v in V:
            ax.plot(V[v]["rows"]["W_env"], zc, color=col, ls=ls, lw=lw, label=lab)
            m_ = V[v]["min"]
            if m_.get("status") == "OK":
                ax.plot(m_["W_env_min"], zc[m_["row"]], "o", color=col, ms=6)
                ax.annotate(f"{m_['W_env_min']:.3f} m (Z={zc[m_['row']]:.2f})", xy=(m_["W_env_min"], zc[m_["row"]]),
                            xytext=(10, -12 if v != "W" else 10), textcoords="offset points", fontsize=8.5, color=col)
    ax.plot(rw["W_face_min"], zc, color="#0f766e", lw=0.9, ls="-.",
            label="Mínimo enfrentado (misma Y y Z)" + ("" if conc else ", operable"))
    raw = SW.get("raw", {}).get("W_env")
    if raw is not None:
        ax.plot(raw, zc, color="#f59e0b", lw=0.7, alpha=0.8, label="Luz de barrido con nube RAW (incluye aislados/cúmulos)")
    ax.axvline(P.ideal_width, color=IDEAL_COLOR, lw=1.5, label=f"Ideal {P.ideal_width:.3f} m")
    ax.set_xlabel("Ancho (m)")
    ax.grid(True, color="#e5e7eb")
    ax.legend(fontsize=7.5, loc="lower left")
    ax.set_title("Luz de barrido por cota: W_env(Z) = 55 − máx_Y d_izq − máx_Y d_der", fontsize=10)
    ax = axs[2]
    ax.plot(rw["coverage_pct"], zc, color="#7c3aed")
    ax.set_xlabel("Columnas Y con datos en ambas paredes (%)")
    ax.grid(True, color="#e5e7eb")
    ax.set_xlim(0, 100)
    ax.set_title("Cobertura pareada por cota", fontsize=10)
    for a in axs:
        a.set_ylim(np.nanmin(zc[np.isfinite(rw['eL']) | np.isfinite(rw['eR'])]) - 0.2, np.nanmax(zc) + 0.1)
    fig.suptitle(f"BARRIDO COMPLETO — toda la recámara como un solo bloque (Y 0.000–{L:.3f} m): envolventes y luz de barrido "
                 f"por cota" + (" — SOLO PARED DE CONCRETO" if conc else ""), fontsize=13, fontweight="bold")
    fig.text(0.99, 0.004, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.tight_layout(rect=(0, 0.01, 1, 0.96))
    fig.savefig(out_path, dpi=110)
    plt.close(fig)
