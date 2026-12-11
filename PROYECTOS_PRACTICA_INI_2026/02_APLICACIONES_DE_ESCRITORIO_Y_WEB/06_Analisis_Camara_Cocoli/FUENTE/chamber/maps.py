# -*- coding: utf-8 -*-
"""
Mapas y figuras (secciones 17, 22, 23, 24 y 34 del requerimiento).

- WALL_LEFT/RIGHT_DEVIATION_MAP.png : vista desarrollada (Y vs Z), color = desviación (mm).
- LEFT/RIGHT_WALL_PROTRUSIONS.png   : plano de protuberancias en su posición real (+ teselas con
                                      todos los ID).
- TOP_VIEW.png                      : vista superior 1:1 y con desviaciones exageradas (indicado).
- REGISTRATION_CHECK.png            : diagnóstico y corrección del registro entre márgenes.
- NOISE_TOLERANCE_MAP.png           : ruido local y tolerancia de detección.
- CLEARANCE_MAP_W.png / CLEARANCE_5M.png : ancho libre enfrentado.
- VALIDATION_3D_*.png               : superposición nube RAW + malla + plano ideal.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

from .sections import DEV_BOUNDS_MM, DEV_CMAP, DEV_NORM, IDEAL_COLOR, REAL_COLOR, CENTER_COLOR
from .util import fmt_station

AI_NOTE = "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2) · Uso interno ACP"
NODATA_COLOR = "#d4d4d4"


def _cmap_with_bad():
    cm = ListedColormap(DEV_CMAP.colors)
    cm.set_bad(NODATA_COLOR)
    return cm


def _rows(L, max_row=150.0):
    n = max(1, int(math.ceil(L / max_row)))
    step = L / n
    return [(i * step, (i + 1) * step) for i in range(n)]


HIDDEN_COLOR = "#a5b4fc"     # cara cubierta por un elemento omitido (modo solo concreto)


def _hidden_layer(ax, grid, hidden, extent, i0=None, i1=None, aspect="equal"):
    if hidden is None:
        return
    Hm = grid.to2d(hidden).astype(float)
    if i0 is not None:
        Hm = Hm[:, i0:i1]
    Hm[Hm == 0] = np.nan
    ax.imshow(np.ma.masked_invalid(Hm), origin="lower", cmap=ListedColormap([HIDDEN_COLOR]), extent=extent,
              aspect=aspect, interpolation="nearest")


def deviation_map(grid, rast, side, L, out_path, title_extra="", hidden=None):
    nm = "IZQUIERDA" if side == -1 else "DERECHA"
    D = grid.to2d(rast["dmed"]) * 1000.0
    rows = _rows(L)
    ext = grid.extent()
    zr = ext[3] - ext[2]
    fig_h = 1.1 + len(rows) * (0.42 + zr * 0.2)
    fig, axs = plt.subplots(len(rows), 1, figsize=(26, fig_h), dpi=140, squeeze=False)
    cm = _cmap_with_bad()
    for ax, (a, b) in zip(axs[:, 0], rows):
        i0 = int(a / grid.cell)
        i1 = int(math.ceil(b / grid.cell))
        e_ = [grid.y0 + i0 * grid.cell, grid.y0 + i1 * grid.cell, ext[2], ext[3]]
        im = ax.imshow(np.ma.masked_invalid(D[:, i0:i1]), origin="lower", cmap=cm, norm=DEV_NORM, extent=e_,
                       aspect="equal", interpolation="nearest")
        _hidden_layer(ax, grid, hidden, e_, i0, i1)
        ax.set_xlim(a, b)
        ax.set_ylabel("Z (m)")
        ax.grid(True, color="white", lw=0.3, alpha=0.6)
        ax.set_xticks(np.arange(math.ceil(a / 5) * 5, b + 0.01, 5))
        ax.tick_params(axis="x", labelsize=6.5, rotation=90)
        sec_ticks = ax.secondary_xaxis("top")
        sec_ticks.set_xticks(np.arange(math.ceil(a / 25) * 25, b + 0.01, 25))
        sec_ticks.set_xticklabels([fmt_station(v) for v in np.arange(math.ceil(a / 25) * 25, b + 0.01, 25)], fontsize=7)
    axs[-1, 0].set_xlabel("Y longitudinal (m) — estación local 0+000 en el inicio del tramo analizado (ver coordinate_system.txt)")
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=DEV_NORM, cmap=DEV_CMAP), ax=axs[:, 0].tolist(), fraction=0.015, pad=0.01,
                      ticks=DEV_BOUNDS_MM[1:-1])
    cb.set_label("Desviación respecto del plano ideal (mm) · + = hacia el interior (invasión)")
    fig.suptitle(f"PARED {nm} — MAPA DE DESVIACIONES (mediana por celda de {grid.cell*100:.1f} cm; gris = NO DATA"
                 + ("; lila = cara cubierta por una defensa o elemento omitido" if hidden is not None else "")
                 + f") {title_extra}", fontsize=14, fontweight="bold")
    fig.text(0.99, 0.003, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)


FENDER_ELEMENTS = ("DEFENSA FIJA", "LÍNEA DE AGUA", "ELEMENTO HORIZONTAL", "ELEMENTO VERTICAL")


def protrusion_label_image(grid, prots, only_irregular=False):
    """Imagen (por celda) con la intrusión máxima (mm) de la protuberancia a la que pertenece."""
    img = np.full(grid.n, np.nan)
    for p in prots:
        if only_irregular and p.get("element") in FENDER_ELEMENTS:
            continue
        img[p["cells"]] = p["dev_max"] * 1000.0
    return grid.to2d(img)


def fender_class_image(grid, prots):
    """Imagen (por celda) con la clase de elemento del sistema de defensas (NaN fuera)."""
    from .fenders import CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT
    img = np.full(grid.n, np.nan)
    for p in prots:
        c = p.get("element_cls", -1)
        if c in (CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT):
            img[p["cells"]] = c
    return grid.to2d(img)


def omitted_map(grid, g, pr, fs, side, L, out_path):
    """SOLO CONCRETO: vista desarrollada de lo OMITIDO (no es concreto): cara de concreto conservada (gris), celdas
    del sistema de defensas por tipo y elementos adosados (magenta) con su ID."""
    from .fenders import ELEMENT_COLORS, CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT
    nm = "IZQUIERDA" if side == -1 else "DERECHA"
    conc = grid.to2d(np.isfinite(g["rast"]["dmax"]).astype(float))
    conc[conc == 0] = np.nan
    cls = np.full(grid.n, np.nan)
    if fs:
        cc = fs["cell_class"]
        m = np.isin(cc, (CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT))
        cls[m] = cc[m]
    for p in pr.get("prots_full", []):
        c = p.get("element_cls", -1)
        if c in (CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT):
            cls[p["cells"]] = c
    att = g.get("attach_cells")
    if att is not None:
        cls[att] = 5
    img = grid.to2d(cls)
    cm = ListedColormap([ELEMENT_COLORS[CLS_FIXED], ELEMENT_COLORS[CLS_WATER], ELEMENT_COLORS[CLS_HORIZ],
                         ELEMENT_COLORS[CLS_VERT], "#db2777"])
    rows = _rows(L)
    ext = grid.extent()
    zr = ext[3] - ext[2]
    fig, axs = plt.subplots(len(rows), 1, figsize=(26, 1.6 + len(rows) * (0.55 + zr * 0.2)), dpi=130, squeeze=False)
    atts = pr.get("attachments", []) or []
    for ax, (a, b) in zip(axs[:, 0], rows):
        ax.imshow(conc, origin="lower", cmap=ListedColormap(["#d1d5db"]), extent=ext, aspect="equal", interpolation="nearest")
        ax.imshow(np.ma.masked_invalid(img), origin="lower", cmap=cm, vmin=0.5, vmax=5.5, extent=ext, aspect="equal",
                  interpolation="nearest")
        big = [t for t in atts if a <= 0.5 * (t["Y_start"] + t["Y_end"]) < b and (t["height"] >= 0.5 or t["R_max"] >= 0.15)]
        for k, t in enumerate(sorted(big, key=lambda t: t["Y_start"])):
            ax.annotate(t["ID"].split("-")[1], xy=(0.5 * (t["Y_start"] + t["Y_end"]), t["Z_max"]), xytext=(0, 4 + 7 * (k % 2)),
                        textcoords="offset points", fontsize=5.5, ha="center", color="#831843", rotation=90)
        for ln in (fs or {}).get("lines", []):
            if ln["long"] and ln["Y0"] < b and ln["Y1"] > a:
                ax.text(max(a, ln["Y0"]) + 0.5, ln["Zc"], f" {ln['ID']} ", fontsize=6.5, va="center", ha="left",
                        color="white" if ln["cls"] == CLS_FIXED else "#0f172a",
                        bbox=dict(boxstyle="round,pad=0.1", fc=ELEMENT_COLORS[ln["cls"]], ec="none", alpha=0.85))
        ax.set_xlim(a, b)
        ax.set_ylabel("Z (m)")
        ax.set_xticks(np.arange(math.ceil(a / 5) * 5, b + 0.01, 5))
        ax.tick_params(axis="x", labelsize=6.5, rotation=90)
        ax.grid(True, color="#9ca3af", lw=0.3, alpha=0.6)
    axs[-1, 0].set_xlabel("Y longitudinal (m) — estación local")
    handles = [Patch(color="#d1d5db", label="cara de concreto conservada"),
               Patch(color=ELEMENT_COLORS[CLS_FIXED], label="defensa fija (omitida)"),
               Patch(color=ELEMENT_COLORS[CLS_WATER], label="elemento en la línea de agua / defensa flotante (omitido)"),
               Patch(color=ELEMENT_COLORS[CLS_HORIZ], label="elemento horizontal (omitido)"),
               Patch(color=ELEMENT_COLORS[CLS_VERT], label="elemento vertical (omitido)"),
               Patch(color="#db2777", label="otro elemento adosado: guía, anclaje, herraje (omitido; rótulo = EA###)")]
    fig.legend(handles=handles, loc="lower center", fontsize=8, ncol=6, framealpha=0.95, bbox_to_anchor=(0.5, -0.01))
    fig.suptitle(f"PARED {nm} — ELEMENTOS OMITIDOS EN EL ANÁLISIS SOLO CONCRETO (no son paramento de concreto; "
                 f"interpretación geométrica por confirmar)", fontsize=13, fontweight="bold")
    fig.text(0.99, 0.003, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.savefig(out_path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def fender_map(grid, rast, prots, FS_side, side, L, out_path):
    """Vista desarrollada del sistema de defensas: celdas por tipo de elemento, líneas identificadas
    (ID y cota), huecos (cara visible sin elemento) y NO DATA."""
    from .fenders import ELEMENT_COLORS, ELEMENT_NAMES, CLS_SALIENT, CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT
    nm = "IZQUIERDA" if side == -1 else "DERECHA"
    cover = grid.to2d(np.isfinite(rast["dmax"]).astype(float))
    cover[cover == 0] = np.nan
    cls_img = np.full(grid.n, np.nan)
    for p in prots:
        c = p.get("element_cls", -1)
        if c == -1:
            continue
        cls_img[p["cells"]] = c
    cls_img = grid.to2d(cls_img)
    order = [CLS_SALIENT, CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT]
    cm = ListedColormap([ELEMENT_COLORS[c] for c in order])
    rows = _rows(L)
    ext = grid.extent()
    zr = ext[3] - ext[2]
    fig_h = 1.6 + len(rows) * (0.55 + zr * 0.2)
    fig, axs = plt.subplots(len(rows), 1, figsize=(26, fig_h), dpi=130, squeeze=False)
    for ax, (a, b) in zip(axs[:, 0], rows):
        ax.imshow(cover, origin="lower", cmap=ListedColormap(["#e5e7eb"]), extent=ext, aspect="equal",
                  interpolation="nearest")
        ax.imshow(np.ma.masked_invalid(cls_img), origin="lower", cmap=cm, vmin=-0.5, vmax=4.5, extent=ext,
                  aspect="equal", interpolation="nearest")
        for ln in FS_side["lines"]:
            if ln["cls"] == CLS_FIXED or (ln["long"] and ln["length_m"] >= 20):
                for g in ln.get("gaps", []):
                    if g["Y1"] < a or g["Y0"] > b:
                        continue
                    ax.plot([g["Y0"], g["Y1"]], [ln["Z_hi"] + 0.12] * 2, color="#dc2626", lw=2.2, solid_capstyle="butt")
                for an in ln.get("anomalies", []):
                    if a <= an["Y_at"] <= b:
                        ax.plot(an["Y_at"], an["Z_at"] + 0.35, marker="v" if an["kind"] == "SOBRESALE" else "^",
                                ms=6, color="#db2777" if an["kind"] == "SOBRESALE" else "#111827", zorder=6)
                if ln["length_m"] >= 20 and ln["Y0"] < b and ln["Y1"] > a:
                    ya = max(a, ln["Y0"]) + 0.5 + (ln.get("index", 0) % 5) * 0.035 * (b - a)
                    ax.text(ya, ln["Zc"], f" {ln['ID']} ", fontsize=6.5, va="center", ha="left",
                            color="white" if ln["cls"] == CLS_FIXED else "#0f172a",
                            bbox=dict(boxstyle="round,pad=0.1", fc=ELEMENT_COLORS[ln["cls"]], ec="none", alpha=0.85))
        ax.set_xlim(a, b)
        ax.set_ylim(ext[2], ext[3])
        ax.set_ylabel("Z (m)")
        ax.set_xticks(np.arange(math.ceil(a / 5) * 5, b + 0.01, 5))
        ax.tick_params(axis="x", labelsize=6.5, rotation=90)
        ax.grid(True, color="#cbd5e1", lw=0.3)
    axs[-1, 0].set_xlabel("Y longitudinal (m)")
    handles = [Patch(color=ELEMENT_COLORS[c], label=ELEMENT_NAMES[c] if c != CLS_SALIENT else "Saliente / irregularidad")
               for c in order]
    handles += [Patch(color="#e5e7eb", label="Pared observada (sin protuberancia)"),
                Patch(color="#dc2626", label="Hueco ≥ 0.5 m en una línea (cara visible sin elemento)"),
                Patch(color="#db2777", label="▼ defensa fija que sobresale > 150 mm"),
                Patch(color="#111827", label="▲ defensa fija retraída > 100 mm")]
    axs[0, 0].legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, 1.45), ncol=5, fontsize=8, frameon=False)
    nfix = sum(l_["cls"] == CLS_FIXED for l_ in FS_side["lines"])
    nwat = sum(l_["cls"] == CLS_WATER for l_ in FS_side["lines"])
    fig.suptitle(f"PARED {nm} — SISTEMA DE DEFENSAS Y ELEMENTOS ASOCIADOS (interpretación geométrica, por confirmar): "
                 f"{nfix} línea(s) de defensa fija, {nwat} línea(s) en la línea de agua, {len(FS_side['verts'])} elementos verticales",
                 fontsize=12.5, fontweight="bold", y=0.995)
    fig.text(0.99, 0.003, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.savefig(out_path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def protrusion_plan(grid, rast, prots, clusters, side, L, out_path, tiles_dir, tile_len=25.0, hidden=None):
    nm = "IZQUIERDA" if side == -1 else "DERECHA"
    from .fenders import ELEMENT_COLORS, CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT
    cover = grid.to2d(np.isfinite(rast["dmax"]).astype(float))
    cover[cover == 0] = np.nan
    img = protrusion_label_image(grid, prots, only_irregular=True)
    fimg = fender_class_image(grid, prots)
    fcm = ListedColormap([ELEMENT_COLORS[c] for c in (CLS_FIXED, CLS_WATER, CLS_HORIZ, CLS_VERT)])
    rows = _rows(L)
    ext = grid.extent()
    zr = ext[3] - ext[2]
    fig_h = 1.3 + len(rows) * (0.5 + zr * 0.2)
    fig, axs = plt.subplots(len(rows), 1, figsize=(26, fig_h), dpi=140, squeeze=False)
    cm = _cmap_with_bad()
    big = sorted([p for p in prots if p["confidence"] in ("HIGH", "MEDIUM") and p.get("element") not in FENDER_ELEMENTS],
                 key=lambda p: -p["dev_max"])
    label_set = set(p["ID"] for p in big if p["dev_max"] >= 0.1)
    for ax, (a, b) in zip(axs[:, 0], rows):
        ax.imshow(cover, origin="lower", cmap=ListedColormap(["#eef2f7"]), extent=ext, aspect="equal",
                  interpolation="nearest")
        _hidden_layer(ax, grid, hidden, ext)
        ax.imshow(np.ma.masked_invalid(fimg), origin="lower", cmap=fcm, vmin=0.5, vmax=4.5, extent=ext, aspect="equal",
                  interpolation="nearest", alpha=0.45)
        ax.imshow(np.ma.masked_invalid(img), origin="lower", cmap=cm, norm=DEV_NORM, extent=ext, aspect="equal",
                  interpolation="nearest")
        sel = [p for p in prots if a <= p["max_Y"] < b]
        ax.scatter([p["max_Y"] for p in sel], [p["max_Z"] for p in sel], s=4, marker="v", c="#111827", lw=0)
        cs = [c for c in clusters if a <= c["max_Y"] < b and c["intrudes"]]
        ax.scatter([c["max_Y"] for c in cs], [c["max_Z"] for c in cs], s=6, marker="x", c="#7c3aed", lw=0.5)
        last = {}
        for p in sorted(sel, key=lambda p: p["max_Y"]):
            if p["ID"] not in label_set:
                continue
            zkey = round(p["Z_center"] * 2) / 2
            if zkey in last and p["max_Y"] - last[zkey] < 3.0:
                continue
            last[zkey] = p["max_Y"]
            ax.annotate(p["ID"].split("-")[1], xy=(p["max_Y"], p["max_Z"]), xytext=(0, 7), textcoords="offset points",
                        fontsize=5.5, ha="center", color="#111827", rotation=90)
        ax.set_xlim(a, b)
        ax.set_ylim(ext[2], ext[3])
        ax.set_ylabel("Z (m)")
        ax.set_xticks(np.arange(math.ceil(a / 5) * 5, b + 0.01, 5))
        ax.tick_params(axis="x", labelsize=6.5, rotation=90)
        ax.grid(True, color="#cbd5e1", lw=0.3)
    axs[-1, 0].set_xlabel("Y longitudinal (m)")
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=DEV_NORM, cmap=DEV_CMAP), ax=axs[:, 0].tolist(), fraction=0.015, pad=0.01,
                      ticks=DEV_BOUNDS_MM[1:-1])
    cb.set_label("Intrusión máxima de la protuberancia (mm) — salientes e invasión de paramento")
    nfs = sum(1 for p in prots if p.get("element") in FENDER_ELEMENTS)
    if hidden is not None:
        fig.suptitle(f"PARED {nm} — PLANO DE PROTUBERANCIAS DEL CONCRETO ({len(prots)} protuberancias; defensas y elementos "
                     f"adosados OMITIDOS; lila = cara cubierta por un elemento omitido; ▼ = máximo; × = cúmulo; rótulo = ID de "
                     f"salientes HIGH/MEDIUM ≥ 100 mm; todas las ID en las teselas)", fontsize=11.5, fontweight="bold")
    else:
        fig.suptitle(f"PARED {nm} — PLANO DE PROTUBERANCIAS ({len(prots)} protuberancias, de ellas {nfs} del sistema de defensas "
                     f"en colores tenues: azul = defensa fija, cian = línea de agua, violeta = elemento vertical; ▼ = máximo; "
                     f"× = cúmulo; rótulo = ID de salientes HIGH/MEDIUM ≥ 100 mm; todas las ID en las teselas)",
                     fontsize=11.5, fontweight="bold")
    fig.text(0.99, 0.003, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    # teselas con TODAS las ID
    os.makedirs(tiles_dir, exist_ok=True)
    code = "LEFT" if side == -1 else "RIGHT"
    files = []
    zdat = np.flatnonzero(np.isfinite(cover).any(1))
    z_lo = ext[2] + (zdat.min() if len(zdat) else 0) * grid.cell - 0.3
    z_hi = ext[2] + (zdat.max() + 1 if len(zdat) else grid.nz) * grid.cell + 0.3
    for a in np.arange(0.0, L, tile_len):
        b = min(a + tile_len, L)
        sel = [p for p in prots if a <= p["max_Y"] < b]
        fig, ax = plt.subplots(figsize=(24, 8.5), dpi=120)
        ax.imshow(cover, origin="lower", cmap=ListedColormap(["#eef2f7"]), extent=ext, aspect="auto",
                  interpolation="nearest")
        _hidden_layer(ax, grid, hidden, ext, aspect="auto")
        ax.imshow(np.ma.masked_invalid(fimg), origin="lower", cmap=fcm, vmin=0.5, vmax=4.5, extent=ext, aspect="auto",
                  interpolation="nearest", alpha=0.45)
        ax.imshow(np.ma.masked_invalid(img), origin="lower", cmap=cm, norm=DEV_NORM, extent=ext, aspect="auto",
                  interpolation="nearest")
        ax.scatter([p["max_Y"] for p in sel], [p["max_Z"] for p in sel], s=10, marker="v", c="#111827", lw=0)
        cs = [c for c in clusters if a <= c["max_Y"] < b and c["intrudes"]]
        ax.scatter([c["max_Y"] for c in cs], [c["max_Z"] for c in cs], s=14, marker="x", c="#7c3aed", lw=0.7)
        for c in cs:
            ax.annotate(c["ID"], xy=(c["max_Y"], c["max_Z"]), xytext=(3, -6), textcoords="offset points",
                        fontsize=5, color="#7c3aed")
        # rótulos alternando desplazamientos para reducir superposición
        for k, p in enumerate(sorted(sel, key=lambda p: (p["max_Y"], p["max_Z"]))):
            dy = [8, 16, -10, -18][k % 4]
            tag = {"DEFENSA FIJA": " DF", "LÍNEA DE AGUA": " LA", "ELEMENTO HORIZONTAL": " EH",
                   "ELEMENTO VERTICAL": " EV", "PARAMENTO": " PAR"}.get(p.get("element"), "")
            ax.annotate(f"{p['ID']}{tag}\n{p['dev_max']*1000:.0f} mm", xy=(p["max_Y"], p["max_Z"]), xytext=(0, dy),
                        textcoords="offset points", fontsize=5.2, ha="center",
                        color={"HIGH": "#111827", "MEDIUM": "#374151", "LOW": "#6b7280"}[p["confidence"]],
                        arrowprops=dict(arrowstyle="-", color="#9ca3af", lw=0.3))
        ax.set_xlim(a, b)
        ax.set_ylim(z_lo, z_hi)
        ax.set_xlabel("Y longitudinal (m)")
        ax.set_ylabel("Z (m)")
        ax.grid(True, color="#cbd5e1", lw=0.3)
        ax.set_title(f"PARED {nm} — protuberancias Y {a:.0f}–{b:.0f} m ({fmt_station(a)} a {fmt_station(b)}): "
                     f"{len(sel)} protuberancias (escala vertical exagerada para legibilidad; "
                     + ("solo concreto: defensas omitidas, lila = cara cubierta; PAR = paramento)" if hidden is not None else
                        "DF = defensa fija, LA = línea de agua, EV = elemento vertical, EH = elemento horizontal, PAR = paramento)"),
                     fontsize=10.5)
        fig.text(0.99, 0.003, AI_NOTE, ha="right", fontsize=6.5, color="#6b7280")
        fn = os.path.join(tiles_dir, f"{code}_WALL_PROTRUSIONS_Y{int(a):03d}-{int(round(b)):03d}.png")
        fig.savefig(fn, dpi=120, bbox_inches="tight")
        plt.close(fig)
        files.append(os.path.basename(fn))
    return files


def top_view(grid, G, PR, CL, geo, P, out_path, exag=20.0):
    h = P.ideal_width / 2.0
    L = geo["length"]
    yb = np.arange(0.0, L + 1e-9, 0.5)
    env = {}
    face = {}
    for side in (-1, +1):
        D = grid.to2d(G[side]["rast"]["dmax"])
        Dm = grid.to2d(G[side]["rast"]["dmed"])
        B = grid.to2d(G[side]["base"]["B"])
        k = (np.arange(grid.ny) * grid.cell) // 0.5
        e = np.full(len(yb), np.nan)
        f = np.full(len(yb), np.nan)
        with np.errstate(all="ignore"):
            colmax = np.nanmax(D, axis=0)
            colbase = np.nanmedian(np.where(np.isfinite(Dm), B, np.nan), axis=0)
        for i in range(len(yb)):
            m = k == i
            if m.any():
                v = colmax[m]
                e[i] = np.nanmax(v) if np.isfinite(v).any() else np.nan
                vb = colbase[m]
                f[i] = np.nanmedian(vb) if np.isfinite(vb).any() else np.nan
        env[side], face[side] = e, f
    fig, axs = plt.subplots(1, 2, figsize=(16, 26), dpi=110)
    for ax, fac, ttl in ((axs[0], 1.0, "PLANTA A ESCALA REAL 1:1"),
                         (axs[1], exag, f"PLANTA CON DESVIACIONES EXAGERADAS ×{exag:.0f} (EXAGERACIÓN VISUAL — NO USAR PARA MEDIR)")):
        for side in (-1, +1):
            ideal = side * h
            xe = ideal - side * fac * env[side]
            xf = ideal - side * fac * face[side]
            ax.plot([ideal, ideal], [0, L], color=IDEAL_COLOR, lw=1.8, label="Pared ideal" if side == -1 else None)
            ax.plot(xf, yb, color=REAL_COLOR, lw=0.9, label="Pared real (cara/base)" if side == -1 else None)
            ax.plot(xe, yb, color="#b45309", lw=0.7, label=("Envolvente real (punto más intrusivo, cualquier Z; " +
                    ("solo concreto)" if getattr(P, "concrete_only", False) else "incluye defensas)")) if side == -1 else None)
            inv = np.where(np.isfinite(env[side]) & (env[side] > 0), xe, ideal)
            ax.fill_betweenx(yb, ideal, inv, color="#f97316", alpha=0.18, lw=0,
                             label=("Invasión de la recámara por el concreto" if getattr(P, "concrete_only", False) else
                                    "Invasión de la recámara (incluye defensas y elementos continuos)") if side == -1 else None)
            invf = np.where(np.isfinite(face[side]) & (face[side] > 0), xf, ideal)
            ax.fill_betweenx(yb, ideal, invf, color="#dc2626", alpha=0.35, lw=0,
                             label="Invasión de la cara/base del paramento" if side == -1 else None)
        ax.axvline(0.0, color=CENTER_COLOR, lw=1.0, ls=(0, (8, 3, 2, 3)), label="Eje / plano central")
        ax.annotate("", xy=(-h, L + 4), xytext=(h, L + 4), arrowprops=dict(arrowstyle="<->", color=IDEAL_COLOR))
        ax.text(0, L + 5, f"{P.ideal_width:.3f} m (ideal)", ha="center", color=IDEAL_COLOR, fontsize=11)
        g = CL["gmin"]
        if g.get("status") == "OK":
            xl = -h + fac * g["dL"]
            xr = h - fac * g["dR"]
            ax.annotate("", xy=(xl, g["Y"]), xytext=(xr, g["Y"]), arrowprops=dict(arrowstyle="<->", color="#166534", lw=1.3))
            ax.text(0, g["Y"] + 2.0, f"W mín = {g['W_min']:.3f} m\nY = {g['Y']:.3f} ({g['Station']}), Z = {g['Z']:.2f}",
                    ha="center", fontsize=9, color="#166534", fontweight="bold")
        from .sections import _spread_labels
        for side in (-1, +1):
            prots = PR[side]["prots"]
            if prots:
                irr = sorted([p for p in prots if p.get("element") not in FENDER_ELEMENTS], key=lambda p: -p["dev_max"])[:4]
                fen = sorted([p for p in prots if p.get("element") in FENDER_ELEMENTS], key=lambda p: -p["dev_max"])[:1]
                top = irr + fen
                ys = _spread_labels([p["max_Y"] for p in top], 5.0, L - 5.0, 9.0)
                for p, yl in zip(top, ys):
                    xx = side * h - side * fac * p["dev_max"]
                    ax.plot(xx, p["max_Y"], "v", color="#7c3aed", ms=4)
                    el = "" if p.get("element") in (None, "SALIENTE") else f" {p['element'].lower()}"
                    ax.annotate(f"{p['ID']}{el} ({p['dev_max']:.3f} m)", xy=(xx, p["max_Y"]), xytext=(side * (h - 12.0), yl),
                                fontsize=6.5, ha="left" if side == -1 else "right", va="center", color="#4c1d95",
                                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8),
                                arrowprops=dict(arrowstyle="-", color="#a78bfa", lw=0.5))
        ax.set_xlim(-h - 8, h + 8)
        ax.set_ylim(-3, L + 9)
        ax.set_aspect("equal")
        ax.set_xlabel("X transversal (m)")
        ax.set_ylabel("Y longitudinal (m)")
        ax.grid(True, color="#e5e7eb", lw=0.5)
        ax.set_title(ttl, fontsize=11, fontweight="bold")
        ax.legend(loc="lower center", fontsize=7.5, ncol=1)
        ax.text(-h, L + 1.0, "PARED\nIZQUIERDA", ha="center", fontsize=8)
        ax.text(h, L + 1.0, "PARED\nDERECHA", ha="center", fontsize=8)
    # flecha norte (dirección real del norte en el marco local)
    ff = geo["frame_final"]
    phi = ff.phi
    nvec = np.array([-math.cos(phi), math.sin(phi)])
    for ax in axs:
        x0, y0 = h + 1.5, 45.0
        ln = 24.0
        tip = (x0 + ln * nvec[0], y0 + ln * nvec[1])
        ax.annotate("", xy=tip, xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color="black", lw=1.8,
                                                                 mutation_scale=18))
        ax.text(tip[0] + 2.0 * nvec[0], tip[1] + 2.0 * nvec[1] - 3.0, "N", fontsize=13, fontweight="bold",
                ha="center", va="center")
    from .report import compass
    fig.suptitle(f"VISTA SUPERIOR — recámara (Y = 0 en el extremo {compass((ff.azimuth_y_deg() + 180) % 360)}; "
                 f"+Y hacia azimut {ff.azimuth_y_deg():.2f}°)",
                 fontsize=13, fontweight="bold")
    fig.text(0.99, 0.004, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.tight_layout(rect=(0, 0.01, 1, 0.985))
    fig.savefig(out_path, dpi=110)
    plt.close(fig)


def registration_figure(reg, tracks, yr, out_path, ideal_width):
    h = ideal_width / 2.0
    yc = reg["yc"]
    fig, axs = plt.subplots(4, 1, figsize=(18, 17), dpi=100)
    L, R = tracks[-1], tracks[+1]
    ax = axs[0]
    ax.plot(yc, L["face"] + h, "b.", ms=3, label="cara izquierda (medida desde margen derecho)")
    ax.plot(yc, L["deck_edge_x"] + h, "c+", ms=4, label="borde plataforma izquierda (margen izquierdo)")
    ax.plot(yc, R["face"] - h, "r.", ms=3, label="cara derecha (medida desde margen izquierdo)")
    ax.plot(yc, R["deck_edge_x"] - h, "m+", ms=4, label="borde plataforma derecha (margen derecho)")
    ax.set_title("1) Líneas de referencia en el marco de trabajo (X − ±W/2): las líneas de un mismo margen de "
                 "estaciones derivan juntas", fontsize=10)
    ax.set_ylabel("m")
    ax.legend(fontsize=8, ncol=2)
    ax2 = axs[1]
    ax2.plot(yc, reg["t_left"], "b.", ms=3, label="amarre pared izq.: borde plataforma − tope de cara")
    ax2.plot(yc, reg["t_right"], "r.", ms=3, label="amarre pared der.: tope de cara − borde plataforma")
    b_ = reg.get("b_edge_bias_m", 0.0) or 0.0
    if "D_fit" in reg:
        ax2.plot(yc, reg["D_fit"] - b_, "k-", lw=1.2, label="ajuste lineal por tramos")
        for k in reg.get("D_knots", []):
            ax2.axvline(k, color="#9ca3af", ls=":", lw=0.8)
    if "w_face_resid" in reg:
        ax2.plot(yc, reg["w_face_resid"] - b_, "g.", ms=3, alpha=0.7,
                 label="residuo del ancho cara a cara (independiente; debe seguir al ajuste si el desfase es de registro)")
    rb = reg.get("reference_block")
    if rb:
        ax2.axvspan(rb["y0"], rb["y1"], color="#dcfce7", alpha=0.6, label="bloque de referencia (amarre plano)")
    inr = (yc >= yr[0]) & (yc <= yr[1])
    vals = np.r_[reg["t_left"][inr], reg["t_right"][inr]]
    vals = vals[np.isfinite(vals)]
    if len(vals):
        lo, hi = np.percentile(vals, [1, 99])
        pad = max(0.05, 0.3 * (hi - lo))
        ax2.set_ylim(lo - pad, hi + pad)
    corr = reg.get("corroboration") or {}
    ctext = ""
    if "median_abs_mismatch_m" in corr:
        ctext = (f" — corroboración cara a cara: discrepancia mediana {corr['median_abs_mismatch_m']*1000:.0f} mm "
                 f"(límite {corr['limit_m']*1000:.0f} mm) -> {'CORROBORADO' if corr['corroborated'] else 'NO CORROBORADO'}")
    ax2.set_title("2) Amarre entre márgenes por la arista de coronación: si el registro fuese consistente sería "
                  "constante" + ctext, fontsize=10)
    ax2.set_ylabel("m")
    ax2.legend(fontsize=8)
    ax3 = axs[2]
    if reg.get("applied"):
        ax3.plot(yc, reg["left_struct"], "b.", ms=2, label="residuo común estructuras pared izq.")
        ax3.plot(yc, reg["right_struct"], "r.", ms=2, label="residuo común estructuras pared der.")
        ax3.plot(yc, reg["m_fit"], "k-", lw=1.2, label="modo común ajustado (supuesto de paredes rectas)")
        ax3.set_title("3) Modo común tras la corrección relativa (atribuido al registro bajo el supuesto A2)", fontsize=10)
        ax3.legend(fontsize=8)
    else:
        zc_ = reg.get("z_check") or {}
        L_, R_ = tracks[-1], tracks[+1]
        ax3.plot(yc, L_["deck_z"] - L_["face_top_z"], "b.", ms=3, label="pared izq.: plataforma (cadena izq.) − tope de cara (cadena der.)")
        ax3.plot(yc, R_["deck_z"] - R_["face_top_z"], "r.", ms=3, label="pared der.: plataforma (cadena der.) − tope de cara (cadena izq.)")
        ax3.set_title("3) Consistencia VERTICAL entre cadenas: con coronaciones iguales ambas series coincidirían; "
                      f"δz = {zc_.get('dz_arris_m', float('nan'))*1000:+.0f} mm ({zc_.get('status', '—')}; diagnóstico, no se corrige)",
                      fontsize=10)
        v3 = np.r_[(L_["deck_z"] - L_["face_top_z"])[inr], (R_["deck_z"] - R_["face_top_z"])[inr]]
        v3 = v3[np.isfinite(v3)]
        if len(v3):
            lo, hi = np.percentile(v3, [1, 99])
            ax3.set_ylim(lo - 0.1, hi + 0.1)
        ax3.legend(fontsize=8)
    ax3.set_ylabel("m")
    ax4 = axs[3]
    if reg.get("applied"):
        ax4.plot(yc, reg["dX_left_bins"], "b-", lw=1.2, label="ΔX aplicado a la pared izquierda")
        ax4.plot(yc, reg["dX_right_bins"], "r-", lw=1.2, label="ΔX aplicado a la pared derecha")
        tl = reg["t_left"] + reg["b_edge_bias_m"] - (reg["D_fit"])
        tr = reg["t_right"] + reg["b_edge_bias_m"] - (reg["D_fit"])
        ax4.plot(yc, tl, "b.", ms=2, alpha=0.5, label="amarre residual izq. tras corregir")
        ax4.plot(yc, tr, "r.", ms=2, alpha=0.5, label="amarre residual der. tras corregir")
        ax4.set_ylim(min(-0.3, np.nanmin(reg["dX_left_bins"]) - 0.2), max(0.3, np.nanmax(reg["dX_right_bins"]) + 0.2))
        ax4.set_title("4) Corrección aplicada por pared y residuo del amarre después de corregir", fontsize=10)
    else:
        ax4.text(0.5, 0.5, f"Sin corrección de registro (estado: {reg.get('status')}; modo {reg.get('mode')}).\n"
                           "Las coordenadas de ambas paredes se usan tal como están en la nube.",
                 transform=ax4.transAxes, ha="center", va="center", fontsize=12, color="#374151")
        ax4.set_title("4) Corrección aplicada", fontsize=10)
    ax4.set_ylabel("m")
    ax4.set_xlabel("Y del marco de trabajo (m)")
    if reg.get("applied"):
        ax4.legend(fontsize=8)
    for a in axs:
        a.grid(True, color="#e5e7eb")
        a.axvline(yr[0], color="#374151", lw=0.8)
        a.axvline(yr[1], color="#374151", lw=0.8)
    fig.suptitle(f"DIAGNÓSTICO DE REGISTRO ENTRE MÁRGENES — estado: {reg.get('status')}  "
                 f"(|D| máx = {reg.get('D_max_abs_m', float('nan')):.3f} m)", fontsize=13, fontweight="bold")
    fig.text(0.99, 0.004, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.tight_layout(rect=(0, 0.01, 1, 0.975))
    fig.savefig(out_path, dpi=100)
    plt.close(fig)


def noise_map(grid, G, L, out_path):
    fig, axs = plt.subplots(4, 1, figsize=(24, 12), dpi=110)
    ext = grid.extent()
    for k, side in enumerate((-1, +1)):
        nm = "izquierda" if side == -1 else "derecha"
        s = grid.to2d(G[side]["tol"]["sigma_cell_real"]) * 1000
        t = grid.to2d(G[side]["tol"]["tol_cell"]) * 1000
        occ = grid.to2d(np.isfinite(G[side]["rast"]["dmax"]))
        s = np.where(occ, s, np.nan)
        t = np.where(occ, t, np.nan)
        im1 = axs[2 * k].imshow(s, origin="lower", extent=ext, aspect="auto", cmap="magma_r", vmin=0, vmax=25,
                                interpolation="nearest")
        axs[2 * k].set_title(f"Pared {nm}: σ local del ruido (mm) — parches de cara lisa de 25 cm, bloques 2×1 m", fontsize=10)
        plt.colorbar(im1, ax=axs[2 * k], fraction=0.02, pad=0.005)
        im2 = axs[2 * k + 1].imshow(t, origin="lower", extent=ext, aspect="auto", cmap="viridis", vmin=0, vmax=30,
                                    interpolation="nearest")
        axs[2 * k + 1].set_title(f"Pared {nm}: tolerancia de detección aplicada (mm) = 3σ acotada [piso, σ global de la pared]",
                                 fontsize=10)
        plt.colorbar(im2, ax=axs[2 * k + 1], fraction=0.02, pad=0.005)
    for a in axs:
        a.set_ylabel("Z (m)")
        a.set_xlim(0, L)
    axs[-1].set_xlabel("Y (m)")
    fig.text(0.99, 0.004, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.tight_layout(rect=(0, 0.01, 1, 1))
    fig.savefig(out_path, dpi=110)
    plt.close(fig)


def clearance_maps(grid, CL, P, L, out_map, out_seg):
    W = grid.to2d(CL["C"]["W"])
    ext = grid.extent()
    g = CL["gmin"]
    fig, axs = plt.subplots(len(_rows(L)), 1, figsize=(26, 3.2 * len(_rows(L))), dpi=120, squeeze=False)
    cm = plt.get_cmap("viridis").copy()
    cm.set_bad(NODATA_COLOR)
    vmin = float(np.nanpercentile(W, 0.5)) if np.isfinite(W).any() else P.ideal_width - 1
    for ax, (a, b) in zip(axs[:, 0], _rows(L)):
        im = ax.imshow(np.ma.masked_invalid(W), origin="lower", extent=ext, aspect="auto", cmap=cm,
                       vmin=min(vmin, g.get("W_min", vmin)), vmax=P.ideal_width + 0.1, interpolation="nearest")
        ax.set_xlim(a, b)
        ax.set_ylabel("Z (m)")
        if g.get("status") == "OK" and a <= g["Y"] <= b:
            ax.plot(g["Y"], g["Z"], "r*", ms=14)
            ax.annotate(f"W mín {g['W_min']:.3f} m", (g["Y"], g["Z"]), xytext=(8, 8), textcoords="offset points",
                        color="red", fontsize=9, fontweight="bold")
    axs[-1, 0].set_xlabel("Y (m)")
    fig.colorbar(im, ax=axs[:, 0].tolist(), fraction=0.015, pad=0.01).set_label("W(Y,Z) ancho libre enfrentado (m)")
    if getattr(P, "concrete_only", False):
        fig.suptitle("ANCHO LIBRE ENFRENTADO ENTRE PAREDES DE CONCRETO W(Y,Z) = 55 − d_izq − d_der (defensas y elementos "
                     "adosados omitidos; celdas de ambas paredes con datos; gris = NO DATA)", fontsize=13, fontweight="bold")
    else:
        fig.suptitle("ANCHO LIBRE OPERABLE ENFRENTADO W(Y,Z) = 55 − d_izq − d_der (todos los elementos observados, incluidas las "
                     "defensas; celdas de ambas paredes con datos; gris = NO DATA)", fontsize=13, fontweight="bold")
    fig.text(0.99, 0.003, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.savefig(out_map, dpi=120, bbox_inches="tight")
    plt.close(fig)
    if out_seg is None:                 # modo barrido completo: la figura por tramos se reemplaza por CLEARANCE_BARRIDO.png
        return
    rows = CL["rows"]
    yc = [0.5 * (r["Y_Start"] + r["Y_End"]) for r in rows]
    fig, ax = plt.subplots(figsize=(20, 6.5), dpi=110)
    mn = [r["Minimum_Clear_Width"] if r["Minimum_Clear_Width"] is not None else np.nan for r in rows]
    av = [r["Average_Clear_Width"] if r["Average_Clear_Width"] is not None else np.nan for r in rows]
    en = [r.get("Envelope_Clear_Width") if r.get("Envelope_Clear_Width") is not None else np.nan for r in rows]
    asis = [r.get("Minimum_Clear_Width_AsIs") if r.get("Minimum_Clear_Width_AsIs") is not None else np.nan for r in rows]
    fx = [r.get("Minimum_Clear_Width_FixedFenders") if r.get("Minimum_Clear_Width_FixedFenders") is not None else np.nan
          for r in rows]
    cc = [r.get("Minimum_Clear_Width_Concrete") if r.get("Minimum_Clear_Width_Concrete") is not None else np.nan
          for r in rows]
    ax.step(yc, av, where="mid", color="#2563eb", lw=0.9, label="Ancho real promedio del tramo (operable)")
    ax.step(yc, cc, where="mid", color="#6b7280", lw=1.2, label="Mínimo entre paramentos de concreto (sin sistema de defensas)")
    ax.step(yc, fx, where="mid", color="#0891b2", lw=1.2, ls="--", label="Mínimo sin elementos en la línea de agua (con defensas fijas)")
    ax.step(yc, mn, where="mid", color="#16a34a", lw=2, label="Mínimo OPERABLE (todos los elementos observados)")
    ax.step(yc, en, where="mid", color="#f59e0b", lw=1, ls="--", label="Envolvente del tramo (complementario)")
    if any(np.isfinite(a_) and np.isfinite(m_) and abs(a_ - m_) > 1e-6 for a_, m_ in zip(asis, mn)):
        ax.step(yc, asis, where="mid", color="#9ca3af", lw=1, ls=":", label="Mínimo SIN corrección de registro (tal cual)")
    ax.axhline(P.ideal_width, color=IDEAL_COLOR, lw=1.5, label=f"Ideal {P.ideal_width:.3f} m")
    for r, x in zip(rows, yc):
        if r.get("Status", "").startswith("LOW") or r.get("Status") == "NO DATA":
            ax.axvspan(r["Y_Start"], r["Y_End"], color="#fee2e2", alpha=0.5, lw=0)
    ax.set_xlabel("Y (m)")
    ax.set_ylabel("Ancho (m)")
    ax.grid(True, color="#e5e7eb")
    ax.legend(fontsize=8.5, loc="lower right")
    ax.set_title(f"ANCHO POR TRAMOS DE {P.station_spacing:g} m (rosado = LOW CONFIDENCE / NO DATA)", fontsize=12, fontweight="bold")
    fig.text(0.99, 0.004, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.tight_layout(rect=(0, 0.01, 1, 1))
    fig.savefig(out_seg, dpi=110)
    plt.close(fig)


def deviation_classes_figure(stats, out_path):
    fig, axs = plt.subplots(1, 2, figsize=(16, 6), dpi=110)
    for ax, side in zip(axs, (-1, +1)):
        s = stats[side]
        labels = [c["label"] for c in s["classes"]]
        vals = [c["area_m2"] for c in s["classes"]]
        cols = [c["color"] for c in s["classes"]]
        ax.barh(labels, vals, color=cols, edgecolor="#374151", lw=0.4)
        for i, (v, c) in enumerate(zip(vals, s["classes"])):
            ax.text(v, i, f" {v:,.1f} m² ({c['pct']:.1f} %)", va="center", fontsize=7.5)
        ax.set_title(f"Pared {'izquierda' if side == -1 else 'derecha'}: área por clase de desviación "
                     f"(mediana por celda)", fontsize=10)
        ax.set_xlabel("Área (m²)")
        ax.invert_yaxis()
        ax.grid(True, axis="x", color="#e5e7eb")
    fig.text(0.99, 0.004, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(out_path, dpi=110)
    plt.close(fig)


def validation_3d(WP, G, geo, CL, PR, P, out_dir):
    """Capturas de validación visual: nube RAW + malla reconstruida + plano ideal (sección 34)."""
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    h = P.ideal_width / 2.0
    grid = G["grid"]
    files = []
    targets = []
    g = CL["gmin"]
    if g.get("status") == "OK":
        targets.append(("GLOBAL_MIN", g["Y"], g["Z"], "Mínimo global de ancho"))
    for side, nm in ((-1, "MAX_LEFT"), (+1, "MAX_RIGHT")):
        pr = PR[side]["prots"]
        if pr:
            p = max(pr, key=lambda p: p["dev_max"])
            targets.append((nm, p["max_Y"], p["max_Z"], f"Máxima intrusión {p['ID']}"))
    for name, yt, zt, ttl in targets:
        sides = (-1, +1) if name == "GLOBAL_MIN" else ((-1,) if name == "MAX_LEFT" else (+1,))
        fig = plt.figure(figsize=(9 * len(sides) + 2, 9), dpi=110)
        for k_ax, side in enumerate(sides):
            ax = fig.add_subplot(1, len(sides), k_ax + 1, projection="3d")
            wp = WP[side]
            Y = wp.extra["Yf"]
            m = (np.abs(Y - yt) < 2.0) & (np.abs(wp.Z - zt) < 3.0)
            if wp.extra.get("fender_excl") is not None:          # solo concreto: sin puntos de elementos omitidos
                m &= ~wp.extra["fender_excl"]
            ii = np.flatnonzero(m)
            keep = ~wp.extra["isolated"][ii]
            sub = ii[keep]
            if len(sub) > 25000:
                sub = sub[np.linspace(0, len(sub) - 1, 25000).astype(int)]
            ax.scatter(wp.extra["Xf"][sub], Y[sub], wp.Z[sub], s=0.4, c="#374151", alpha=0.6, depthshade=False)
            bad = ii[~keep]
            if len(bad):
                ax.scatter(wp.extra["Xf"][bad], Y[bad], wp.Z[bad], s=8, c="#dc2626", marker="x", depthshade=False)
            # malla (mediana por celda) en la ventana
            D = grid.to2d(G[side]["rast"]["dmed"])
            iy0 = max(0, int((yt - 2.0) / grid.cell))
            iy1 = min(grid.ny - 1, int((yt + 2.0) / grid.cell))
            iz0 = max(0, int((zt - 3.0 - grid.z0) / grid.cell))
            iz1 = min(grid.nz - 1, int((zt + 3.0 - grid.z0) / grid.cell))
            step = 2
            polys = []
            for iz in range(iz0, iz1 - step, step):
                for iy in range(iy0, iy1 - step, step):
                    q = [D[iz, iy], D[iz, iy + step], D[iz + step, iy + step], D[iz + step, iy]]
                    if not np.all(np.isfinite(q)):
                        continue
                    ys = [grid.yc[iy], grid.yc[iy + step], grid.yc[iy + step], grid.yc[iy]]
                    zs = [grid.zc[iz], grid.zc[iz], grid.zc[iz + step], grid.zc[iz + step]]
                    xs = [(-h + v) if side == -1 else (h - v) for v in q]
                    polys.append(list(zip(xs, ys, zs)))
            if polys:
                pc = Poly3DCollection(polys, facecolor="#86efac", edgecolor="#16a34a", lw=0.1, alpha=0.35)
                ax.add_collection3d(pc)
            # plano ideal
            yy = [yt - 2, yt + 2, yt + 2, yt - 2]
            zz = [zt - 3, zt - 3, zt + 3, zt + 3]
            ax.add_collection3d(Poly3DCollection([list(zip([side * h] * 4, yy, zz))], facecolor="#fca5a5",
                                                 edgecolor=IDEAL_COLOR, alpha=0.25))
            ax.set_xlim(side * h - 1.5, side * h + 1.5)
            ax.set_ylim(yt - 2, yt + 2)
            ax.set_zlim(zt - 3, zt + 3)
            ax.set_box_aspect((3.0, 4.0, 6.0))
            ax.set_xlabel("X (m)")
            ax.set_ylabel("Y (m)")
            ax.set_zlabel("Z (m)")
            ax.view_init(elev=15, azim=(-35 if side == -1 else -145))
            ax.set_title(f"Pared {'izquierda' if side == -1 else 'derecha'} (X = {side * h:+.1f} ± 1.5 m)", fontsize=10)
        fig.suptitle(f"VALIDACIÓN VISUAL — {ttl} (Y={yt:.3f}, Z={zt:.2f}): puntos RAW usados (gris), excluidos (× rojo), "
                     f"malla reconstruida (verde), plano ideal (rojo)", fontsize=11)
        fn = os.path.join(out_dir, f"VALIDATION_3D_{name}.png")
        fig.text(0.99, 0.004, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
        fig.savefig(fn, dpi=110)
        plt.close(fig)
        files.append(os.path.basename(fn))
    # vista general (submuestreada)
    fig = plt.figure(figsize=(20, 8), dpi=110)
    ax = fig.add_subplot(111, projection="3d")
    for side in (-1, +1):
        wp = WP[side]
        ii = np.flatnonzero(wp.extra["in_range"] & ~wp.extra["isolated"])
        sub = ii[np.linspace(0, len(ii) - 1, min(len(ii), 80000)).astype(int)]
        ax.scatter(wp.extra["Xf"][sub], wp.extra["Yf"][sub], wp.Z[sub], s=0.3, c=wp.extra["d"][sub] * 1000,
                   cmap=DEV_CMAP, norm=DEV_NORM, depthshade=False)
        L = geo["length"]
        z0, z1 = float(np.percentile(wp.Z, 1)), float(np.percentile(wp.Z, 99.5))
        ax.add_collection3d(Poly3DCollection([[(side * h, 0, z0), (side * h, L, z0), (side * h, L, z1), (side * h, 0, z1)]],
                                             facecolor="#fca5a5", edgecolor=IDEAL_COLOR, alpha=0.15))
    ax.set_box_aspect((55, geo["length"], 10))
    ax.view_init(elev=25, azim=-35)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.set_title("VALIDACIÓN VISUAL — vista general: paredes reales (color = desviación) y planos ideales (rojo)", fontsize=11)
    fn = os.path.join(out_dir, "VALIDATION_3D_OVERVIEW.png")
    fig.text(0.99, 0.004, AI_NOTE, ha="right", fontsize=7, color="#6b7280")
    fig.savefig(fn, dpi=110)
    plt.close(fig)
    files.append(os.path.basename(fn))
    return files
