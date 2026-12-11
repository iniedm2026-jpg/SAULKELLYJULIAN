# -*- coding: utf-8 -*-
"""
SOLO PARED DE CONCRETO (modo --solo-concreto).

El usuario pidió omitir las defensas y tomar SOLO la pared de concreto. Aquí se separa, punto por punto,
la cara de concreto de todo lo que está adosado a ella:

  1) Sistema de defensas (fenders.py): defensa fija, elementos en la línea de agua (defensas flotantes),
     elementos horizontales por confirmar y elementos verticales esbeltos. Se omiten (a) todos los puntos
     de las protuberancias clasificadas como esos elementos y (b) en las celdas de esos elementos
     (ampliadas `margin_m` para cubrir sus bordes), todos los puntos sobre la tolerancia: en esas celdas
     solo se conserva la cara visible (puntos dentro de la tolerancia de la superficie base).
  2) Otros ELEMENTOS ADOSADOS no de concreto que el sistema de defensas no recogió completos (tramos de
     guías/escaleras interrumpidos por las defensas, sus anclajes sobre la defensa fija, fragmentos y
     herrajes en los bordes de las defensas). Sobre el relieve que queda (puntos de 1 eliminados):
       núcleos (relieve ≥ `r_att`, cierre morfológico vertical y componentes conexas): (i) vertical y esbelto
       (alto ≥ 0.5 m, ancho en Y ≤ 1.5 m, alto ≥ 2 × ancho), (ii) alto relieve ≥ `r_big` (población de los
       elementos, ajena al concreto) o (iii) a ≤ 0.30 m del sistema de defensas; luego, fragmentos de alto
       relieve a ≤ 0.30 m de un núcleo;
       histéresis (relieve ≥ `r_lo`): componentes conectados o a ≤ 0.30 m de un núcleo o de las defensas
       (bordes y herrajes) o alineados en Y con un elemento vertical (|ΔY| ≤ 0.15 m y separación en Z ≤ 1.5 m:
       tramos y anclajes del mismo elemento interrumpidos por las defensas); un componente pequeño o delgado
       se omite entero, uno grande (abultamiento del concreto) solo en la franja que toca al elemento;
       banda de cada defensa fija continua (Z_lo − 0.05 a Z_hi + 0.30 m): relieve ≥ `r_lo` sobre la superficie
       base = herraje, tapa o respaldo de la defensa (donde el panel falta o está dañado).
     El relieve se mide sobre max(superficie base, plano ajustado): junto a nichos y rebajes la base local puede
     quedar baja y exagerar el relieve de la cara de concreto.
     Los demás componentes de alto relieve se CONSERVAN como concreto (compactos y aislados) y se listan.
     Umbrales por defecto r_lo = 0.05, r_att = 0.10 y r_big = 0.15 m: el relieve de las celdas fuera de las
     defensas tiene dos poblaciones (irregularidades del concreto ≈ 10–50 mm; elementos adosados ≈ 150–250 mm)
     con el valle en 75–100 mm; el histograma se registra en el log y en el reporte.

Con los puntos de concreto se recalculan la rejilla (las celdas cubiertas por un elemento quedan NO DATA:
la cara oculta nunca se inventa), la superficie base y la detección de protuberancias. Los elementos
omitidos se conservan aparte (ID del inventario completo, tipo, ubicación) para trazabilidad.
Las clases son INTERPRETACIONES geométricas: {{tipo de cada elemento adosado · Ingeniería/Mantenimiento ACP}}.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import numpy as np

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None

from .fenders import FENDER_CLASSES

ATT = "ELEMENTO ADOSADO"
REL_EDGES_MM = [5, 10, 20, 30, 50, 75, 100, 125, 150, 200, 250, 300, 400, 600, 1000, 3000]


def _dilate(mask_flat, grid, radius_m):
    r = max(1, int(round(radius_m / grid.cell)))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return cv2.dilate(mask_flat.reshape(grid.nz, grid.ny).astype(np.uint8), k).ravel() > 0


def fender_cells(PR, side, FS, grid):
    """Celdas del sistema de defensas: celdas clasificadas + celdas de las piezas clasificadas como elemento."""
    m = np.zeros(grid.n, bool)
    if side in FS:
        m |= np.isin(FS[side]["cell_class"], FENDER_CLASSES)
    for p in PR[side]["prots"]:
        if p.get("element_cls", -1) in FENDER_CLASSES:
            m[p["cells"]] = True
    return m


REASONS = {1: "vertical esbelto", 2: "alto relieve (≥ 150 mm)", 3: "junto al sistema de defensas",
           4: "alineado con un elemento vertical", 5: "fragmento junto a un elemento adosado",
           6: "borde o herraje conectado a un elemento", 7: "en la banda de la defensa fija (herraje o respaldo)"}


def _components(mask_flat, grid, kv=3, kh=3):
    """Componentes conexas (8) de `mask_flat` tras un cierre kv×kh; devuelve lista de arreglos de celdas."""
    nz, ny = grid.nz, grid.ny
    m2 = mask_flat.reshape(nz, ny).astype(np.uint8)
    closed = m2
    if kv > 1:
        closed = cv2.morphologyEx(closed, cv2.MORPH_CLOSE, np.ones((kv, 3), np.uint8))
    if kh > 1:
        closed = cv2.morphologyEx(closed, cv2.MORPH_CLOSE, np.ones((3, kh), np.uint8))
    _, lab = cv2.connectedComponents(closed, connectivity=8)
    labf = np.where(mask_flat, lab.ravel(), 0)
    idx = np.flatnonzero(labf > 0)
    if len(idx) == 0:
        return []
    o = np.argsort(labf[idx], kind="stable")
    idx = idx[o]
    lv = labf[idx]
    cut = np.r_[0, np.flatnonzero(np.diff(lv)) + 1, len(idx)]
    return [idx[a:b] for a, b in zip(cut[:-1], cut[1:])]


def _desc(cells, R, grid):
    ny, c = grid.ny, grid.cell
    rz, cy = np.divmod(cells, ny)
    rr = R[cells]
    return {"cells": cells, "Y0": grid.y0 + cy.min() * c, "Y1": grid.y0 + (cy.max() + 1) * c,
            "Z0": grid.z0 + rz.min() * c, "Z1": grid.z0 + (rz.max() + 1) * c,
            "height": float((rz.max() - rz.min() + 1) * c), "width": float((cy.max() - cy.min() + 1) * c),
            "n_cells": int(len(cells)), "R_med": float(np.median(rr)), "R_max": float(np.max(rr))}


def attachment_components(grid, R, valid, fcells, r_att=0.10, r_lo=0.05, r_big=0.15, near_m=0.30, min_vert_h=0.5,
                          max_vert_w=1.5, join_v=0.30, join_h=0.05, align_dy=0.15, align_dz=1.5, band=None,
                          small_m=1.0, thin_m=0.30):
    """Elementos adosados no de concreto sobre el relieve R (sin el sistema de defensas). Ver docstring del módulo.

    Núcleos (relieve ≥ r_att): vertical esbelto, alto relieve (≥ r_big) o junto al sistema de defensas (≤ near_m);
    luego fragmentos de alto relieve junto a un núcleo. Histéresis (relieve ≥ r_lo): componentes conectados o a
    ≤ near_m de un núcleo o de las defensas (bordes, herrajes) o alineados en Y con un elemento vertical
    (|ΔY| ≤ align_dy, separación en Z ≤ align_dz: tramos y anclajes del mismo elemento interrumpidos por las
    defensas). `band`: celdas de la banda de la defensa fija (herrajes y respaldo donde falta el panel), que cuentan
    como vecindad de las defensas. Un componente de histéresis pequeño (≤ small_m) o delgado (≤ thin_m) se omite
    entero; uno grande (p. ej. un abultamiento del concreto junto a una defensa) solo en la franja que la toca.
    Devuelve la máscara final y un componente por elemento con su motivo principal."""
    nz, ny, c = grid.nz, grid.ny, grid.cell
    Rn = np.nan_to_num(R, nan=-1.0)
    hi = valid & (Rn >= r_att)
    lo = valid & (Rn >= r_lo)
    out = {"att": np.zeros(grid.n, bool), "comps": [], "hi_cells": int(hi.sum()), "lo_cells": int(lo.sum())}
    if not lo.any():
        return out
    kv = max(3, 2 * int(round(join_v / 2 / c)) + 1)
    kh = max(3, 2 * int(round(join_h / 2 / c)) + 1)
    near_f = _dilate(fcells, grid, near_m)
    bandm = band if band is not None else np.zeros(grid.n, bool)
    code = np.zeros(grid.n, np.int8)            # motivo por celda (menor = más fuerte)
    hic = [_desc(cc, R, grid) for cc in _components(hi, grid, kv, kh)]
    verts = []
    for cp in hic:
        cp["vertical"] = bool(cp["height"] >= min_vert_h and cp["width"] <= max_vert_w and cp["height"] >= 2.0 * cp["width"])
        cp["big"] = cp["R_max"] >= r_big
        cp["near_fender"] = bool(near_f[cp["cells"]].any())
        cp["in_band"] = bool(bandm[cp["cells"]].any())
        k = 1 if cp["vertical"] else 2 if cp["big"] else 3 if cp["near_fender"] else 7 if cp["in_band"] else 0
        if k:
            code[cp["cells"]] = k
        if cp["vertical"]:
            verts.append(cp)
    for _ in range(3):
        near_a = _dilate(code > 0, grid, near_m)
        changed = False
        for cp in hic:
            if not code[cp["cells"][0]] and near_a[cp["cells"]].any():
                code[cp["cells"]] = 5
                changed = True
        if not changed:
            break
    seed = code > 0
    near_s = _dilate(seed, grid, near_m)
    for cells in _components(lo & ~seed, grid, 3, 3):
        d_ = _desc(cells, R, grid)
        whole = min(d_["height"], d_["width"]) <= thin_m or max(d_["height"], d_["width"]) <= small_m
        t_el = near_s[cells] | near_f[cells]
        t_bd = bandm[cells]
        if t_el.any() or t_bd.any():
            if whole:
                code[cells] = 6 if t_el.any() else 7
            else:
                code[cells[t_el]] = 6
                code[cells[t_bd & ~t_el]] = 7
            continue
        if not whole:
            continue
        for v in verts:
            if d_["Y1"] >= v["Y0"] - align_dy and d_["Y0"] <= v["Y1"] + align_dy and \
                    max(v["Z0"] - d_["Z1"], d_["Z0"] - v["Z1"], 0.0) <= align_dz:
                code[cells] = 4
                break
    att = code > 0
    comps = []
    for cells in _components(att, grid, kv, kh):
        d_ = _desc(cells, R, grid)
        k = int(code[cells][code[cells] > 0].min())
        d_.update({"attachment": True, "reason": REASONS[k], "code": k})
        comps.append(d_)
    kept = []
    for cp in hic:
        if not att[cp["cells"]].any():
            cp.update({"attachment": False, "reason": ""})
            kept.append(cp)
    out.update({"att": att, "comps": comps + kept, "codes": code})
    return out


def relief_histogram(R, valid, mask=None):
    """Histograma de relieve (mm) de las celdas con datos (para documentar el umbral r_att)."""
    sel = valid & np.isfinite(R) & (R * 1000 >= REL_EDGES_MM[0])
    if mask is not None:
        sel &= mask
    h, _ = np.histogram(R[sel] * 1000, bins=REL_EDGES_MM)
    return [(REL_EDGES_MM[i], REL_EDGES_MM[i + 1], int(h[i])) for i in range(len(h))]
