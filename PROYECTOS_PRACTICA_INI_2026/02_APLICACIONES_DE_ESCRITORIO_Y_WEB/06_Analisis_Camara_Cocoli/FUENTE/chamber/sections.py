# -*- coding: utf-8 -*-
"""
Secciones transversales cada N m y secciones críticas (secciones 11–14 y 39 del requerimiento).

Cada imagen contiene:
  panel superior : sección completa (perfil real de ambas paredes, planos ideales, plano central,
                   cota ideal 55.000 m, ancho real y ancho mínimo en la sección, elevaciones).
  panel inferior : detalle de cada pared (desviación hacia el interior, tolerancia, protuberancias
                   con ID, flecha, punto de máxima intrusión y magnitud) y perfil W(Z).
Etiquetas distribuidas sin superposición. Si hay más de `max_labels` protuberancias en una pared
se genera además una versión ampliada (*_ZOOM.png) con todas las etiquetas.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.gridspec import GridSpec

from .util import fmt_station

# clases de desviación (mm) solicitadas + extremos (sección 8)
DEV_BOUNDS_MM = [-1000, -250, -100, -50, -25, -10, -5, 5, 10, 25, 50, 100, 250, 500, 3000]
DEV_COLORS = ["#08306b", "#1f5fa8", "#4a90c8", "#86bddb", "#b8d8ea", "#dfeef6", "#f2f2f2",
              "#fde0c5", "#fbb77f", "#f78a4a", "#e8552c", "#c1271f", "#8b0f18", "#4d0a10"]
DEV_CMAP = ListedColormap(DEV_COLORS)
DEV_NORM = BoundaryNorm(DEV_BOUNDS_MM, DEV_CMAP.N)
REAL_COLOR = "#16a34a"
IDEAL_COLOR = "#dc2626"
CENTER_COLOR = "#2563eb"
CONF_COLORS = {"HIGH": "#111827", "MEDIUM": "#374151", "LOW": "#6b7280"}


class SectionContext:
    """Índices y datos auxiliares para extraer rápidamente ventanas de sección."""

    def __init__(self, WP, PR, G, CL, geo, P):
        self.P = P
        self.h = P.ideal_width / 2.0
        self.geo = geo
        self.G = G
        self.CL = CL
        self.walls = {}
        for side in (-1, +1):
            wp = WP[side]
            inr = wp.extra["in_range"]
            Y = wp.extra["Yf"]
            order = np.argsort(Y)
            prot_of = np.full(len(Y), -1, np.int64)
            prots = PR[side]["prots"]
            for i, p in enumerate(prots):
                prot_of[p["points"]] = i
            clu_of = np.full(len(Y), -1, np.int64)
            for i, c in enumerate(PR[side]["clusters"]):
                clu_of[c["points"]] = i
            ex = wp.extra.get("fender_excl")
            if ex is not None:                 # SOLO CONCRETO: los puntos de elementos omitidos no se dibujan
                inr = inr & ~ex
            self.walls[side] = {"Y": Y, "order": order, "Ys": Y[order], "X": wp.extra["Xf"], "Z": wp.Z,
                                "d": wp.extra["d"], "keep": ~wp.extra["isolated"], "inr": inr,
                                "prot_of": prot_of, "prots": prots, "clu_of": clu_of,
                                "clusters": PR[side]["clusters"]}
        self.crest = {s: float(np.nanmedian(geo["tracks"][s]["deck_z"])) for s in (-1, +1)}

    def window(self, side, y0, y1):
        w = self.walls[side]
        a = np.searchsorted(w["Ys"], y0)
        b = np.searchsorted(w["Ys"], y1)
        ii = w["order"][a:b]
        return ii[w["inr"][ii]]


def auto_half_thickness(noise: dict) -> float:
    """Semiancho de ventana según densidad en las caras (sección 12)."""
    sp = max(noise[-1]["nn_p50_m"], noise[+1]["nn_p50_m"])
    dens = 1.0 / max(sp, 1e-3) ** 2
    return 0.10 if dens >= 500 else 0.25


def _profile(Z, X, side, zbin=0.04):
    """Perfil real: por franja de Z, el punto más intrusivo (X máximo en la izquierda, mínimo en la derecha)."""
    if len(Z) == 0:
        return np.array([]), np.array([])
    z0 = math.floor(Z.min() / zbin) * zbin
    k = ((Z - z0) / zbin).astype(np.int64)
    nb = int(k.max()) + 1
    xv = np.full(nb, np.nan)
    if side == -1:
        tmp = np.full(nb, -np.inf)
        np.maximum.at(tmp, k, X)
    else:
        tmp = np.full(nb, np.inf)
        np.minimum.at(tmp, k, X)
    ok = np.isfinite(tmp)
    xv[ok] = tmp[ok]
    zc = z0 + (np.arange(nb) + 0.5) * zbin
    return zc, xv


def _spread_labels(targets, zlo, zhi, gap):
    """Distribuye posiciones verticales de etiquetas evitando superposición (orden preservado)."""
    n = len(targets)
    if n == 0:
        return []
    order = np.argsort(targets)
    pos = np.array(targets, float)[order]
    for _ in range(200):
        moved = False
        for i in range(1, n):
            if pos[i] - pos[i - 1] < gap:
                mid = 0.5 * (pos[i] + pos[i - 1])
                pos[i - 1] = mid - gap / 2
                pos[i] = mid + gap / 2
                moved = True
        if pos[0] < zlo:
            pos += zlo - pos[0]
            moved = True
        if pos[-1] > zhi:
            pos -= pos[-1] - zhi
            moved = True
        if not moved:
            break
    out = np.empty(n)
    out[order] = pos
    return out.tolist()


def _items_in_window(ctx, side, ii):
    """Protuberancias (y cúmulos) con puntos en la ventana: máximo LOCAL de cada una en la sección."""
    w = ctx.walls[side]
    items = []
    po = w["prot_of"][ii]
    for pidx in np.unique(po[po >= 0]):
        jj = ii[po == pidx]
        j = jj[np.argmax(w["d"][jj])]
        p = w["prots"][pidx]
        items.append({"ID": p["ID"], "kind": p["kind"], "element": p.get("element", p["kind"]),
                      "conf": p["confidence"], "d_local": float(w["d"][j]),
                      "X": float(w["X"][j]), "Z": float(w["Z"][j]), "Y": float(w["Y"][j]),
                      "d_global": p["dev_max"], "Y_global": p["max_Y"]})
    co = w["clu_of"][ii]
    for cidx in np.unique(co[co >= 0]):
        jj = ii[co == cidx]
        j = jj[np.argmax(w["d"][jj])]
        c = w["clusters"][cidx]
        if not c["intrudes"]:
            continue
        items.append({"ID": c["ID"], "kind": "CUMULO", "element": "CÚMULO", "conf": "LOW", "d_local": float(w["d"][j]),
                      "X": float(w["X"][j]), "Z": float(w["Z"][j]), "Y": float(w["Y"][j]),
                      "d_global": c["dev_max"], "Y_global": c["max_Y"]})
    items.sort(key=lambda it: -it["d_local"])
    return items


def _w_rows(ctx, y0, y1, variant="W"):
    grid = ctx.G["grid"]
    if variant not in ctx.CL["C"]:
        return grid.zc, np.full(grid.nz, np.nan), None, 0
    W2 = grid.to2d(ctx.CL["C"][variant])
    iy0 = max(0, int(math.floor((y0 - grid.y0) / grid.cell)))
    iy1 = min(grid.ny, int(math.ceil((y1 - grid.y0) / grid.cell)))
    sub = W2[:, iy0:iy1]
    with np.errstate(all="ignore"):
        wr = np.nanmin(sub, axis=1) if sub.shape[1] else np.full(grid.nz, np.nan)
    return grid.zc, wr, sub, iy0


ELEMENT_TAG = {"SALIENTE": "", "PARAMENTO": " [paramento]", "CÚMULO": " [cúmulo desconectado]",
               "DEFENSA FIJA": " [defensa fija]", "LÍNEA DE AGUA": " [línea de agua]",
               "ELEMENTO HORIZONTAL": " [elem. horizontal]", "ELEMENTO VERTICAL": " [elem. vertical]"}


def _label_text(it, P):
    kind = ELEMENT_TAG.get(it.get("element", it["kind"]), "")
    s = f"{it['ID']}{kind}\nIntrusión = {it['d_local']:.3f} m ({it['d_local']*1000:.0f} mm)"
    if abs(it["d_global"] - it["d_local"]) > 0.005 and it["kind"] != "CUMULO":
        s += f"\nmáx. {it['d_global']:.3f} m en Y={it['Y_global']:.2f}"
    return s + f"  [{it['conf']}]"


def _draw_wall_detail(ax, ctx, side, ii, items, zlim, max_labels, tol_med, label_fs=7.2):
    w = ctx.walls[side]
    h = ctx.h
    X, Z, d, keep = w["X"][ii], w["Z"][ii], w["d"][ii], w["keep"][ii]
    ideal = -h if side == -1 else h
    dmax = float(np.nanmax(d)) if len(d) else 0.3
    span_in = max(0.9, min(dmax, 2.5) + 0.25)
    if side == -1:
        xl, xr = ideal - 1.25, ideal + span_in
    else:
        xl, xr = ideal - span_in, ideal + 1.25
    # tolerancia (franja) y plano ideal
    if side == -1:
        ax.axvspan(ideal, ideal + tol_med, color="#fee2e2", alpha=0.8, lw=0, zorder=0)
    else:
        ax.axvspan(ideal - tol_med, ideal, color="#fee2e2", alpha=0.8, lw=0, zorder=0)
    ax.axvline(ideal, color=IDEAL_COLOR, lw=1.6, zorder=3, label="Plano ideal")
    if len(ii):
        sc = ax.scatter(X[keep], Z[keep], c=d[keep] * 1000, cmap=DEV_CMAP, norm=DEV_NORM, s=2.2, lw=0,
                        rasterized=True, zorder=2)
        if (~keep).any():
            ax.scatter(X[~keep], Z[~keep], marker="x", c="#9ca3af", s=6, lw=0.6, zorder=2,
                       label="RAW excluido (aislado/cúmulo)")
        zc, xv = _profile(Z[keep], X[keep], side)
        ax.plot(xv, zc, color=REAL_COLOR, lw=1.3, zorder=4, label="Perfil real (punto más intrusivo)")
    else:
        ax.text(0.5, 0.5, "NO DATA\n(sin puntos de pared en la ventana)", transform=ax.transAxes,
                ha="center", va="center", fontsize=12, color="#9ca3af")
    ax.set_xlim(xl, xr)
    ax.set_ylim(*zlim)
    ax.grid(True, color="#e5e7eb", lw=0.6)
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Elevación Z (m)")
    nm = "IZQUIERDA" if side == -1 else "DERECHA"
    ax.set_title(f"Pared {nm}: detalle (+ = hacia el interior)", fontsize=10)
    shown = items[:max_labels]
    if shown:
        zlo, zhi = zlim
        gap = (zhi - zlo) * 0.075
        targets = [it["Z"] for it in shown]
        ys = _spread_labels(targets, zlo + gap * 0.6, zhi - gap * 0.6, gap)
        xlab = xl + 0.04 * (xr - xl) if side == -1 else xr - 0.04 * (xr - xl)
        ha = "left" if side == -1 else "right"
        for it, yl in zip(shown, ys):
            col = CONF_COLORS.get(it["conf"], "#111827")
            ax.plot(it["X"], it["Z"], marker="v" if side == -1 else "v", ms=5, color="#7c3aed", zorder=6)
            ax.annotate(_label_text(it, ctx.P), xy=(it["X"], it["Z"]), xytext=(xlab, yl),
                        fontsize=label_fs, color=col, ha=ha, va="center", zorder=7,
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#c4b5fd", lw=0.6, alpha=0.92),
                        arrowprops=dict(arrowstyle="->", color="#7c3aed", lw=0.8, shrinkA=0, shrinkB=2))
    return len(items) > max_labels


def render_section(ctx, y_st: float, half: float, out_path: str, title_prefix: str = "SECCIÓN",
                   max_labels: int = 12, critical_note: str = ""):
    P = ctx.P
    h = ctx.h
    y0, y1 = y_st - half, y_st + half
    iiL = ctx.window(-1, y0, y1)
    iiR = ctx.window(+1, y0, y1)
    wl, wr_ = ctx.walls[-1], ctx.walls[+1]
    zc_g, wrow, subW, iy0 = _w_rows(ctx, y0, y1)
    zall = np.r_[wl["Z"][iiL], wr_["Z"][iiR]]
    crest = max(ctx.crest.values())
    zmin_d = float(np.min(zall)) if len(zall) else ctx.G["grid"].z0
    zmax_d = float(np.max(zall)) if len(zall) else crest
    zlim = (math.floor(zmin_d) - 1.0, max(crest, zmax_d) + 1.8)
    itemsL = _items_in_window(ctx, -1, iiL)
    itemsR = _items_in_window(ctx, +1, iiR)
    tolL = float(np.median(ctx.G[-1]["tol"]["tol_cell"][np.isfinite(ctx.G[-1]["rast"]["dmax"])]))
    tolR = float(np.median(ctx.G[+1]["tol"]["tol_cell"][np.isfinite(ctx.G[+1]["rast"]["dmax"])]))

    fig = plt.figure(figsize=(18, 11.5), dpi=110)
    gs = GridSpec(2, 3, figure=fig, height_ratios=[1.0, 1.35], width_ratios=[1.25, 0.62, 1.25],
                  hspace=0.28, wspace=0.22, left=0.05, right=0.985, top=0.9, bottom=0.06)
    ax0 = fig.add_subplot(gs[0, :])
    # --- sección completa
    for side, ii in ((-1, iiL), (+1, iiR)):
        w = ctx.walls[side]
        if len(ii):
            k = w["keep"][ii]
            ax0.scatter(w["X"][ii][k], w["Z"][ii][k], s=0.6, c="#6b7280", lw=0, rasterized=True, zorder=2)
            zc, xv = _profile(w["Z"][ii][k], w["X"][ii][k], side)
            ax0.plot(xv, zc, color=REAL_COLOR, lw=1.6, zorder=4)
        cz = ctx.crest[side]
        xo = (-h - 6.0) if side == -1 else (h + 6.0)
        ax0.plot([side * h, xo], [cz, cz], color="#9ca3af", lw=1.2, zorder=1)
    for s_ in (-1, 1):
        ax0.plot([s_ * h, s_ * h], [zmin_d, crest], color=IDEAL_COLOR, lw=1.8, zorder=3)
        ax0.plot([s_ * h, s_ * h], [zlim[0], zmin_d], color=IDEAL_COLOR, lw=1.0, ls=(0, (4, 4)), zorder=3)
    ax0.axvline(0.0, color=CENTER_COLOR, lw=1.0, ls=(0, (8, 3, 2, 3)), zorder=1)
    ax0.axhspan(zlim[0], zmin_d, color="#f3f4f6", zorder=0)
    ax0.text(-13.0, 0.5 * (zlim[0] + zmin_d), f"SIN DATOS bajo Z ≈ {zmin_d:.2f} m (lámina de agua / no escaneado)",
             ha="center", va="center", fontsize=8.5, color="#6b7280")
    # cota ideal
    zi = crest + 1.05
    ax0.annotate("", xy=(-h, zi), xytext=(h, zi), arrowprops=dict(arrowstyle="<->", color=IDEAL_COLOR, lw=1.1))
    ax0.text(0.0, zi + 0.12, f"{P.ideal_width:.3f} m (ideal)", ha="center", va="bottom", color=IDEAL_COLOR, fontsize=10)
    wmin_txt = "W mín: NO DATA"
    if np.isfinite(wrow).any():
        kz = int(np.nanargmin(wrow))
        zmin_w = float(zc_g[kz])
        wmin = float(wrow[kz])
        col = int(np.nanargmin(subW[kz]))
        gk = kz * ctx.G["grid"].ny + iy0 + col
        dL = float(ctx.G[-1]["rast"]["dmax"][gk])
        dR = float(ctx.G[+1]["rast"]["dmax"][gk])
        xL, xR = -h + dL, h - dR
        ax0.annotate("", xy=(xL, zmin_w), xytext=(xR, zmin_w), arrowprops=dict(arrowstyle="<->", color=REAL_COLOR, lw=1.2))
        ax0.text(0.0, zmin_w + 0.12, f"W mín = {wmin:.3f} m (Z = {zmin_w:.2f})", ha="center", va="bottom",
                 color="#166534", fontsize=10, fontweight="bold")
        wmin_txt = f"W mín sección = {wmin:.3f} m a Z = {zmin_w:.2f} m"
        # ancho a media altura de la zona de cara lisa más alta (representativo del paramento)
        zones = ctx.geo["planes_final"][-1].get("face_zones") or []
        if zones:
            za, zb = max(zones, key=lambda ab: ab[1] - ab[0])
            zz = 0.5 * (za + zb)
            kf = int(np.argmin(np.abs(zc_g - zz)))
            if np.isfinite(wrow[kf]) and abs(kf - kz) > 3:
                colf = int(np.nanargmin(subW[kf]))
                gkf = kf * ctx.G["grid"].ny + iy0 + colf
                xLf = -h + float(ctx.G[-1]["rast"]["dmax"][gkf])
                xRf = h - float(ctx.G[+1]["rast"]["dmax"][gkf])
                ax0.annotate("", xy=(xLf, zc_g[kf]), xytext=(xRf, zc_g[kf]),
                             arrowprops=dict(arrowstyle="<->", color="#15803d", lw=0.9, ls="--"))
                ax0.text(0.0, zc_g[kf] - 0.12, f"W = {wrow[kf]:.3f} m (Z = {zc_g[kf]:.2f}, cara lisa)",
                         ha="center", va="top", color="#15803d", fontsize=9)
    ax0.set_xlim(-h - 6.0, h + 6.0)
    ax0.set_ylim(*zlim)
    ax0.set_xticks(np.arange(-30, 31, 5))
    ax0.grid(True, color="#d1d5db", lw=0.6)
    ax0.set_xlabel("X transversal (m) — plano central X = 0")
    ax0.set_ylabel("Elevación Z (m)")
    ax0.text(-h, zlim[1] - 0.25, "PARED IZQUIERDA", ha="center", va="top", fontsize=9, color="#374151")
    ax0.text(h, zlim[1] - 0.25, "PARED DERECHA", ha="center", va="top", fontsize=9, color="#374151")
    ax0.text(0.4, 0.5 * (zlim[0] + zmin_d), "Plano central (X = 0)", color=CENTER_COLOR, fontsize=8, va="center")
    st = fmt_station(y_st, P.station_origin, decimals=3 if abs(y_st - round(y_st)) > 1e-6 else 0)
    ttl = (f"{title_prefix} {st}   (Y = {y_st:.3f} m; ventana ±{half:.2f} m; "
           f"puntos izq. {len(iiL):,} / der. {len(iiR):,})")
    if critical_note:
        note = critical_note if len(critical_note) <= 170 else critical_note[:167] + "…"
        fig.suptitle(ttl + "\n" + note, fontsize=11.5, fontweight="bold", y=0.995)
    else:
        fig.suptitle(ttl, fontsize=13, fontweight="bold")
    fig.text(0.05, 0.915, f"Rojo: planos ideales (separación {P.ideal_width:.3f} m) · Verde: perfil real medido "
             f"(punto más intrusivo por franja de 4 cm) · Azul: plano central · {wmin_txt} · "
             + ("Geometría con corrección de registro entre márgenes (ver reporte)." if ctx.geo["registration"].get("applied")
                else ("Solo concreto: defensas y elementos adosados omitidos." if getattr(P, "concrete_only", False)
                      else "Defensas y elementos rotulados por tipo (ver reporte).")), fontsize=8.3, color="#374151")
    # --- detalles
    axL = fig.add_subplot(gs[1, 0])
    axW = fig.add_subplot(gs[1, 1])
    axR = fig.add_subplot(gs[1, 2])
    zl2 = (zmin_d - 0.4, max(crest, zmax_d) + 0.3)
    moreL = _draw_wall_detail(axL, ctx, -1, iiL, itemsL, zl2, max_labels, tolL)
    moreR = _draw_wall_detail(axR, ctx, +1, iiR, itemsR, zl2, max_labels, tolR)
    # W(Z)
    ok = np.isfinite(wrow)
    lo_all = [P.ideal_width - 0.2]
    for var, col, ls, lab in (("W_conc", "#6b7280", ":", "entre paramentos"), ("W_fixed", "#2563eb", "--", "sin línea de agua")):
        _, wv, _, _ = _w_rows(ctx, y0, y1, var)
        if np.isfinite(wv).any():
            axW.plot(wv, zc_g, color=col, lw=1.0, ls=ls, label=lab)
            lo_all.append(float(np.nanmin(wv)) - 0.1)
    if ok.any():
        axW.plot(wrow, zc_g, color=REAL_COLOR, lw=1.3,
                 label="entre paramentos de concreto" if getattr(P, "concrete_only", False) else "operable (todo)")
        kz = int(np.nanargmin(wrow))
        axW.plot(wrow[kz], zc_g[kz], "o", color="#166534", ms=5)
        axW.annotate(f"{wrow[kz]:.3f} m", xy=(wrow[kz], zc_g[kz]), xytext=(8, 0), textcoords="offset points",
                     fontsize=8, color="#166534", va="center")
        lo = min([np.nanmin(wrow) - 0.1] + lo_all)
        axW.set_xlim(lo, P.ideal_width + 0.15)
        axW.legend(fontsize=6.5, loc="lower left")
    axW.tick_params(axis="x", labelsize=7)
    axW.axvline(P.ideal_width, color=IDEAL_COLOR, lw=1.4)
    axW.set_ylim(*zl2)
    axW.grid(True, color="#e5e7eb", lw=0.6)
    axW.set_xlabel("W(Z) (m)")
    axW.set_title("Ancho libre enfrentado W(Z)\n= 55 − d_izq − d_der (mín. en la ventana)", fontsize=9)
    # leyenda de colores
    cax = fig.add_axes([0.40, 0.012, 0.22, 0.012])
    sm = plt.cm.ScalarMappable(norm=DEV_NORM, cmap=DEV_CMAP)
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal", ticks=DEV_BOUNDS_MM[1:-1])
    cb.ax.tick_params(labelsize=6.5)
    cb.set_label("Desviación respecto del plano ideal (mm, + = invasión del interior)", fontsize=7.5)
    fig.text(0.985, 0.005, "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2) · Uso interno ACP",
             ha="right", fontsize=6.5, color="#6b7280")
    fig.savefig(out_path, dpi=110)
    plt.close(fig)
    zoom = None
    if moreL or moreR:
        zoom = out_path.replace(".png", "_ZOOM.png")
        nmax = max(len(itemsL), len(itemsR))
        fig = plt.figure(figsize=(18, max(10, 0.55 * nmax + 3)), dpi=100)
        gs2 = GridSpec(1, 2, figure=fig, wspace=0.12, left=0.05, right=0.985, top=0.94, bottom=0.05)
        a1 = fig.add_subplot(gs2[0, 0])
        a2 = fig.add_subplot(gs2[0, 1])
        _draw_wall_detail(a1, ctx, -1, iiL, itemsL, zl2, 10_000, tolL, label_fs=7.0)
        _draw_wall_detail(a2, ctx, +1, iiR, itemsR, zl2, 10_000, tolR, label_fs=7.0)
        fig.suptitle(f"{title_prefix} {st} — VERSIÓN AMPLIADA con todas las protuberancias "
                     f"({len(itemsL)} izq. / {len(itemsR)} der.)", fontsize=12, fontweight="bold")
        fig.text(0.985, 0.005, "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)", ha="right",
                 fontsize=6.5, color="#6b7280")
        fig.savefig(zoom, dpi=100)
        plt.close(fig)
    return {"file": os.path.basename(out_path), "zoom": os.path.basename(zoom) if zoom else "",
            "Y": y_st, "n_left": int(len(iiL)), "n_right": int(len(iiR)),
            "n_prot_left": len(itemsL), "n_prot_right": len(itemsR),
            "W_min_section": float(np.nanmin(wrow)) if ok.any() else None,
            "Z_W_min": float(zc_g[int(np.nanargmin(wrow))]) if ok.any() else None,
            "status": "OK" if (len(iiL) and len(iiR)) else ("NO DATA" if not (len(iiL) or len(iiR)) else "PARCIAL (una pared sin datos)")}


def plan_sections(geo, PR, CL, P, half: float, extra=None) -> tuple:
    """Estaciones regulares y secciones críticas. En modo BARRIDO COMPLETO no hay estaciones regulares (la
    sección de barrido las reemplaza) y `extra` agrega las Y de los máximos que definen la luz de barrido."""
    L = geo["length"]
    s = P.station_spacing
    stations = [] if getattr(P, "sweep", False) else [i * s for i in range(int(math.floor(L / s + 1e-9)) + 1)]
    crit = list(extra or [])
    g = CL["gmin"]
    if g.get("status") == "OK":
        crit.append((g["Y"], "MÍNIMO GLOBAL DE ANCHO " + ("(entre paramentos de concreto)" if getattr(P, "concrete_only", False)
                                                          else "(operable)")))
    for v, lab in (("W_fixed", "MÍNIMO GLOBAL SIN ELEMENTOS EN LÍNEA DE AGUA"), ("W_conc", "MÍNIMO GLOBAL ENTRE PARAMENTOS")):
        gv = (CL.get("gvar") or {}).get(v, {})
        if gv.get("status") == "OK":
            crit.append((gv["Y"], lab))
    for side, nm in ((-1, "izquierda"), (+1, "derecha")):
        pr = [p for p in PR[side]["prots"]]
        if pr:
            top = max(pr, key=lambda p: p["dev_max"])
            crit.append((top["max_Y"], f"MÁXIMA INTRUSIÓN PARED {nm.upper()} ({top['ID']})"))
            by_el = {}
            for p in pr:
                el = p.get("element", p["kind"])
                if el not in by_el or p["dev_max"] > by_el[el]["dev_max"]:
                    by_el[el] = p
            for el, p in by_el.items():
                crit.append((p["max_Y"], f"MÁXIMA INTRUSIÓN {el} pared {nm} ({p['ID']})"))
            # mayores irregularidades (salientes que NO son parte del sistema de defensas)
            for p in sorted([p for p in pr if p["confidence"] in ("HIGH", "MEDIUM") and
                             p.get("element", "SALIENTE") in ("SALIENTE", "PARAMENTO")],
                            key=lambda p: -p["dev_max"])[:8]:
                crit.append((p["max_Y"], f"máximo de {p['ID']} ({p.get('element', p['kind']).lower()})"))
    for r in CL["rows"]:
        if r.get("Minimum_Clearance_Y") is not None:
            crit.append((r["Minimum_Clearance_Y"], f"mínimo del tramo {r['Segment_ID']}"))
    rg = g.get("raw_global")
    if rg:
        crit.append((rg["Y"], "mínimo con nube RAW (validación)"))
    # deduplicar: no repetir si ya existe una sección a menos de `half`
    taken = list(stations)
    out = []
    for y, why in crit:
        if any(abs(y - t) <= half for t in taken):
            # si coincide con otra crítica, sumar la razón
            for o in out:
                if abs(o["Y"] - y) <= half:
                    if why not in o["why"]:
                        o["why"].append(why)
            continue
        taken.append(y)
        out.append({"Y": y, "why": [why]})
    out.sort(key=lambda o: o["Y"])
    if len(out) > P.max_critical_sections:
        # prioridad: global, máximos de pared, luego mínimos de tramo por severidad
        pri = [o for o in out if any("GLOBAL" in w or "MÁXIMA" in w or "RAW" in w or "máximo de" in w or "BARRIDO" in w for w in o["why"])]
        rest = [o for o in out if o not in pri]
        out = sorted(pri + rest[:max(0, P.max_critical_sections - len(pri))], key=lambda o: o["Y"])
    return stations, out
