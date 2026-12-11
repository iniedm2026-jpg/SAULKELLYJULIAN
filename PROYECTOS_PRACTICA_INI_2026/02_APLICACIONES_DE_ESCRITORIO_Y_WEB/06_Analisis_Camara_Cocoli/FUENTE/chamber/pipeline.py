# -*- coding: utf-8 -*-
"""
Orquestación del análisis de la recámara.

Etapas (cada una deja trazas en el log y resultados intermedios en disco):
  1. Lectura/caché del .PTS y validación de la nube.
  2. Orientación, extremos (compuertas), seguimiento de caras, diagnóstico de registro.
  3. Puntos de pared a resolución completa, corrección (si procede), planos robustos, marco final.
  4. Filtrado no agresivo, ruido del escáner y tolerancia de detección.
  5. Rejillas de desviación, protuberancias, luz libre, secciones, mapas, modelos 3D, visor, reportes.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import math
import os
import pickle
import time

import numpy as np

from . import walls as W
from .frame import Frame, Rigid2D, initial_orientation
from .io_pts import PointCache, cache_is_valid, convert_pts_to_cache, file_fingerprint, sniff_pts
from .registration import diagnose_and_correct
from .util import dump_json, ensure_dir, mad_sigma, fmt_station
from .validation import run_validation


class Params:
    """Parámetros de ejecución (todos modificables por línea de comandos)."""

    def __init__(self, **kw):
        self.ideal_width = 55.0
        self.station_spacing = 5.0
        self.slice_thickness = None        # semiancho (±) de la ventana de sección; None = automático
        self.output = "./RESULTADOS_RECAMARA"
        self.station_origin = 0.0          # suma a Y para expresar estaciones oficiales (m)
        self.y_direction = "S"             # sentido de +Y (S, N, E, W); por defecto según el croquis
        self.registration = "auto"         # auto | none | force
        self.in_band = 2.5                 # m hacia el interior considerados parte de la pared
        self.out_band = 1.0                # m hacia el exterior (nichos/rebajes)
        self.cell = None                   # tamaño de celda de rejilla (m); None = automático
        self.k_sigma = 3.0                 # tolerancia = k·σ_ruido
        self.min_points = 3                # puntos mínimos sobre tolerancia por protuberancia
        self.split_ratio = 0.30            # prominencia relativa para separar salientes
        self.relief_factors = (5.0, 10.0)
        self.revalidate = False
        self.max_critical_sections = 40
        self.fender_min_relief = 0.10      # relieve mínimo (m) de una banda horizontal del sistema de defensas
        self.fender_ztol = 0.10            # tolerancia de cota (m) para emparejar líneas de defensa entre paredes
        self.sweep = False                 # BARRIDO COMPLETO: toda la recámara como un solo bloque (sin tramos de 5 m)
        self.concrete_only = False         # SOLO CONCRETO: se omiten las defensas y elementos asociados (no son paramento)
        self.attach_relief = 0.10          # solo concreto: relieve (m) de los núcleos de elementos adosados
        self.attach_relief_lo = 0.05       # solo concreto: relieve (m) de histéresis (bordes/herrajes conectados)
        self.attach_relief_big = 0.15      # solo concreto: relieve (m) ajeno al concreto (población de los elementos)
        self.attach_margin = 0.05          # solo concreto: franja (m) alrededor de cada elemento omitido (sus bordes)
        self.seed = 0
        for k, v in kw.items():
            if v is not None:
                setattr(self, k, v)

    def as_dict(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith("_")}


def output_dirs(root: str, sweep: bool = False) -> dict:
    names = {"val": "00_VALIDACION", "cloud": "01_NUBE_PROCESADA",
             "sec": "02_SECCION_BARRIDO_COMPLETO" if sweep else "02_SECCIONES_5M",
             "prot": "03_PROTUBERANCIAS", "clr": "04_CLEARANCE", "maps": "05_MAPAS",
             "m3d": "06_MODELOS_3D", "rep": "07_REPORTE"}
    return {k: ensure_dir(os.path.join(root, v)) for k, v in names.items()}


# --------------------------------------------------------------------------------------
# Etapa 1
# --------------------------------------------------------------------------------------
def stage_load(pts_path: str, P: Params, D: dict, log) -> PointCache:
    fp = file_fingerprint(pts_path)
    if cache_is_valid(D["cloud"], fp):
        log(f"Caché binaria válida en {D['cloud']} (huella SHA-256 coincide); no se relee el ASCII.")
    else:
        log("Convirtiendo el .PTS a caché binaria columnar (el archivo original no se modifica)...")
        lay, _ = sniff_pts(pts_path)
        for note in lay.notes:
            log(f"  {note}")
        convert_pts_to_cache(pts_path, D["cloud"], lay, log=log)
    return PointCache(D["cloud"])


def stage_validate(pc, P: Params, D: dict, log) -> dict:
    p = os.path.join(D["val"], "point_cloud_validation.json")
    if os.path.exists(p) and not P.revalidate:
        import json
        with open(p, "r", encoding="utf-8") as fh:
            res = json.load(fh)
        if res.get("file", {}).get("sha256_head_tail_16MB") == pc.meta["fingerprint"]["sha256_head_tail_16MB"]:
            log("Validación previa encontrada para este archivo (use --revalidate para recalcular).")
            return res
    return run_validation(pc, D["val"], log)


# --------------------------------------------------------------------------------------
# Etapas 2–4: geometría
# --------------------------------------------------------------------------------------
def stage_geometry(pc, P: Params, D: dict, log) -> dict:
    h = P.ideal_width / 2.0
    rng = np.random.default_rng(P.seed)
    log("Orientación inicial de la recámara (sin suponer el sistema de coordenadas)...")
    ori = initial_orientation(pc, P.ideal_width, log, y_direction=P.y_direction)
    fw = ori["frame"]
    P1 = W.pass1_collect(pc, fw, P.ideal_width, log)
    ends = W.chamber_ends(P1, P.ideal_width, log)
    tracks = W.track_faces(P1, P.ideal_width, log)
    tracks = W.coping_lines(P1, tracks, log)
    yr = W.analysis_y_range(tracks, ends[:2] if ends else None)
    y0w, y1w = yr[0], yr[1]
    log(f"Tramo analizado (marco de trabajo): Y = {y0w:.2f} a {y1w:.2f} m ({y1w - y0w:.2f} m)")
    reg = diagnose_and_correct(tracks, (y0w, y1w), log, mode=P.registration)
    interior_pts = P1[0]
    del P1

    WP = W.pass2_extract(pc, fw, tracks, (y0w, y1w), log, out_band=P.out_band, in_band=P.in_band)

    # ------------------------------------------------ corrección (marco de trabajo) y límites
    for side in (-1, +1):
        wp = WP[side]
        f = reg["dX_left"] if side == -1 else reg["dX_right"]
        dX = np.asarray(f(wp.Y), np.float64) if callable(f) else np.zeros_like(wp.Y)
        wp.extra["dX"] = dX
        wp.extra["Xc"] = wp.X + dX
        ztop = W.crest_limit(tracks, side, wp.Y)
        keep = (wp.Z <= ztop) & (wp.Y >= y0w - 0.5) & (wp.Y <= y1w + 0.5)
        wp.extra["above_crest"] = int((~keep).sum())
        for k in ("idx", "X", "Y", "Z", "nz"):
            setattr(wp, k, getattr(wp, k)[keep])
        if wp.rgb is not None:
            wp.rgb = wp.rgb[keep]
        if wp.intensity is not None:
            wp.intensity = wp.intensity[keep]
        for k in ("dX", "Xc", "d_track"):
            wp.extra[k] = wp.extra[k][keep]
        wp.extra["ztop"] = ztop[keep]
        log(f"  Pared {W.WALL_NAMES[side]}: {len(wp.idx):,} puntos bajo la coronación "
            f"({wp.extra['above_crest']:,} sobre coronación excluidos: barandas, bolardos, plataforma)")

    # ------------------------------------------------ planos robustos sobre datos corregidos
    zc_med = {s: float(np.nanmedian(tracks[s]["deck_z"])) for s in (-1, +1)}
    planes = {}
    for side in (-1, +1):
        wp = WP[side]
        inr_w = (wp.Y >= y0w) & (wp.Y <= y1w)
        fz, zones = W.face_zone_mask(wp.Z[inr_w], wp.extra["d_track"][inr_w])
        zmask = np.zeros(len(wp.Z), bool)
        zmask[np.flatnonzero(inr_w)[fz]] = True
        log(f"  Zonas de cara lisa (pared {W.WALL_NAMES[side]}): "
            + ", ".join(f"Z {a:.2f}–{b:.2f}" for a, b in zones))
        zlo = float(min(a for a, b in zones)) if zones else float(np.percentile(wp.Z, 0.5))
        zhi = float(max(b for a, b in zones)) if zones else zc_med[side] - 0.6
        Zsel = np.where(zmask, wp.Z, np.nan)
        planes[side] = W.fit_wall_plane(wp.extra["Xc"], wp.Y, Zsel, side, zlo - 1e-6, zhi + 1e-6, log, rng=rng)
        planes[side]["zlo"], planes[side]["zhi"] = zlo, zhi
        planes[side]["face_zones"] = zones
    alpha, thetas = W.ideal_from_planes(planes[-1], planes[+1])
    ym = 0.5 * (y0w + y1w)
    zm = 0.5 * (planes[-1]["zlo"] + planes[-1]["zhi"])

    def plane_x_at(pl, y, z):
        n, d = pl["normal"], pl["d"]
        return (d - n[1] * y - n[2] * z) / n[0]

    ca, sa = math.cos(alpha), math.sin(alpha)
    xl, xr = plane_x_at(planes[-1], ym, zm), plane_x_at(planes[+1], ym, zm)
    xc_w = 0.5 * (xl + xr)
    Xc1 = xc_w * ca + ym * sa
    # inicio del tramo: punto del eje central en Y_trabajo = y0w
    xs_w = 0.5 * (plane_x_at(planes[-1], y0w, zm) + plane_x_at(planes[+1], y0w, zm))
    Y1s = -xs_w * sa + y0w * ca
    dx = Xc1 * ca - Y1s * sa
    dy = Xc1 * sa + Y1s * ca
    rig = Rigid2D(alpha=alpha, dx=dx, dy=dy)
    ff = fw.compose(alpha, dx, dy)
    # longitud analizada en el marco final
    _, Yend = rig.forward(xs_w, y1w)
    xe_w = 0.5 * (plane_x_at(planes[-1], y1w, zm) + plane_x_at(planes[+1], y1w, zm))
    _, Yend = rig.forward(xe_w, y1w)
    L = float(Yend)
    log(f"Marco final: rotación adicional {math.degrees(alpha)*3600:.2f}\" ({math.degrees(alpha):.6f}°); "
        f"azimut +Y {ff.azimuth_y_deg():.6f}°; longitud analizada {L:.3f} m")

    # ------------------------------------------------ coordenadas finales y desviaciones
    for side in (-1, +1):
        wp = WP[side]
        Xf, Yf = rig.forward(wp.extra["Xc"], wp.Y)
        Xa, _ = rig.forward(wp.X, wp.Y)
        wp.extra["Xf"], wp.extra["Yf"] = Xf, Yf
        wp.extra["d"] = (Xf + h) if side == -1 else (h - Xf)
        wp.extra["d_asis"] = (Xa + h) if side == -1 else (h - Xa)
        inr = (Yf >= 0.0) & (Yf <= L)
        wp.extra["in_range"] = inr

    # planos de pared en el marco final: transformación ANALÍTICA del plano robusto (sin reajuste)
    fits_final = {}
    for side in (-1, +1):
        pl = planes[side]
        n2, d2 = W.plane_to_frame(pl["normal"], pl["d"], rig)
        a = (d2 - n2[2] * zm) / n2[0]
        b = -n2[1] / n2[0]
        c = -n2[2] / n2[0]
        x_mid = a + b * L / 2.0
        off_mid = (x_mid + h) if side == -1 else (h - x_mid)     # + = plano real hacia el interior
        fits_final[side] = {"a": float(a), "b": float(b), "c": float(c), "z_ref": zm,
                            "normal": n2.tolist(), "d": d2,
                            "sigma": float(pl["sigma"]), "n": int(pl["n_used"]), "n_inl": int(pl["n_inliers"]),
                            "yaw_deg": float(math.degrees(math.atan(b))),
                            "tilt_deg": float(math.degrees(math.atan(c))),
                            "tilt_from_vertical_deg": float(pl["tilt_from_vertical_deg"]),
                            "offset_from_ideal_mid_mm": float(off_mid * 1000.0),
                            "face_zones": pl.get("face_zones")}
    # ancho entre planos ajustados en el centro del tramo
    wfit = (fits_final[+1]["a"] + fits_final[+1]["b"] * L / 2) - (fits_final[-1]["a"] + fits_final[-1]["b"] * L / 2)
    log(f"Planos de pared (marco final): izquierda X = {fits_final[-1]['a']:+.4f} {fits_final[-1]['b']:+.2e}·Y "
        f"{fits_final[-1]['c']:+.2e}·(Z−{zm:.2f}); derecha X = {fits_final[+1]['a']:+.4f} {fits_final[+1]['b']:+.2e}·Y "
        f"{fits_final[+1]['c']:+.2e}·(Z−{zm:.2f}); ancho entre planos ajustados (Y={L/2:.1f}) = {wfit:.4f} m")

    geo = {"frame_work": fw, "rigid": rig, "frame_final": ff, "alpha": alpha, "thetas": thetas,
           "orientation": {k: v for k, v in ori.items() if k not in ("frame", "hist_az", "nvec")},
           "ends": ends, "tracks": {s: {k: v for k, v in tracks[s].items() if not k.startswith("_")}
                                    for s in tracks},
           "y_range_work": (y0w, y1w), "length": L, "z_mid": zm,
           "registration": {k: v for k, v in reg.items() if not callable(v)},
           "planes_work": planes, "planes_final": fits_final, "width_fit_mid": float(wfit),
           "crest_z": zc_med, "interior_pts": interior_pts}
    return geo, WP


def stage_noise(WP: dict, geo: dict, P: Params, log) -> dict:
    """Filtrado no agresivo y estimación del ruido / tolerancia (secciones 4 y 8)."""
    rng = np.random.default_rng(P.seed + 7)
    out = {}
    for side in (-1, +1):
        wp = WP[side]
        Yf, Z, d = wp.extra["Yf"], wp.Z, wp.extra["d"]
        nn = W.nn_spacing_on_wall(Yf, Z, d, rng)
        sp50, sp90 = float(np.nanpercentile(nn, 50)), float(np.nanpercentile(nn, 90))
        voxel = float(np.clip(3.0 * sp90, 0.03, 0.15))
        iso, others = W.voxel_isolation_filter(wp.extra["Xf"], Yf, Z, voxel, min_neighbors=2)
        det, clusters = W.detached_clusters(wp.extra["Xf"], Yf, Z, d, voxel, max_points=30, max_extent=0.5)
        det = det & ~iso
        wp.extra["isolated_only"] = iso
        wp.extra["detached"] = det
        wp.extra["isolated"] = iso | det          # excluidos del conjunto FILTRADO (se conservan en RAW)
        wp.extra["neighbors"] = others
        wp.extra["detached_clusters"] = [c for c in clusters if det[c].any()]
        keep = ~(iso | det)
        # ruido: planos locales sobre puntos filtrados; "cara lisa" = parches a ≤ 5 cm del plano ajustado
        pf = geo["planes_final"][side]
        h = geo_h(P)
        x_plane = pf["a"] + pf["b"] * Yf + pf["c"] * (Z - pf["z_ref"])
        d_rel = d - ((x_plane + h) if side == -1 else (h - x_plane))
        wp.extra["d_rel_plane"] = d_rel
        nz = W.local_plane_noise(Yf[keep], Z[keep], d_rel[keep], patch=0.25, min_pts=25, plain_band=0.05)
        sig = nz["sigma"][nz["plain"]]
        sig = sig[np.isfinite(sig)]
        out[side] = {"nn_p50_m": sp50, "nn_p90_m": sp90, "nn_p10_m": float(np.nanpercentile(nn, 10)),
                     "voxel_m": voxel, "isolated": int(iso.sum()), "isolated_frac": float(iso.mean()),
                     "detached_points": int(det.sum()), "detached_clusters": len(wp.extra["detached_clusters"]),
                     "patch_sigma_p10_mm": float(np.percentile(sig, 10) * 1000),
                     "patch_sigma_p50_mm": float(np.percentile(sig, 50) * 1000),
                     "patch_sigma_p90_mm": float(np.percentile(sig, 90) * 1000),
                     "n_plain_patches": int(len(sig)), "patch_m": 0.25,
                     "_patch": nz, "_keepmask": keep}
        log(f"  Pared {W.WALL_NAMES[side]}: espaciado vecino p10/p50/p90 = {out[side]['nn_p10_m']*1000:.1f}/"
            f"{sp50*1000:.1f}/{sp90*1000:.1f} mm; aislados {iso.sum():,} ({iso.mean()*100:.3f} %) con vóxel {voxel*100:.1f} cm; "
            f"cúmulos desconectados {len(wp.extra['detached_clusters'])} ({det.sum():,} pts); "
            f"σ local (parches 25 cm, cara lisa, n={len(sig)}) p10/p50/p90 = {out[side]['patch_sigma_p10_mm']:.2f}/"
            f"{out[side]['patch_sigma_p50_mm']:.2f}/{out[side]['patch_sigma_p90_mm']:.2f} mm")
        # dispersión punto a punto (pares en celdas de 2 cm): ruido de corto alcance
        ky = np.floor(Yf[keep] / 0.02).astype(np.int64)
        kz = np.floor((Z[keep] - Z.min()) / 0.02).astype(np.int64)
        kk = ky * 1_000_000 + kz
        dk = d[keep]
        o = np.lexsort((dk, kk))
        same = kk[o][1:] == kk[o][:-1]
        dd = (dk[o][1:] - dk[o][:-1])[same]
        out[side]["pp_sigma_mm"] = float(mad_sigma(dd) / math.sqrt(2) * 1000) if len(dd) > 100 else float("nan")
        out[side]["pp_pairs"] = int(same.sum())
        log(f"    dispersión punto a punto (pares en celdas de 2 cm, n={same.sum():,}): σ = {out[side]['pp_sigma_mm']:.2f} mm")
    sig_q = 0.001 / math.sqrt(12.0)
    allsig = np.concatenate([out[s]["_patch"]["sigma"][out[s]["_patch"]["plain"]] for s in (-1, +1)])
    allsig = allsig[np.isfinite(allsig)]
    sig_floor = max(sig_q, float(np.percentile(allsig, 5)))
    out["sigma_quant_m"] = sig_q
    out["sigma_floor_m"] = sig_floor
    out["sigma_global_median_m"] = float(np.median(allsig))
    out["k_sigma"] = P.k_sigma
    log(f"Ruido: σ piso (p5 de parches lisos, ≥ cuantización {sig_q*1000:.2f} mm) = {sig_floor*1000:.2f} mm; "
        f"σ mediana global = {out['sigma_global_median_m']*1000:.2f} mm")
    return out


def choose_cell(noise: dict, P: Params) -> float:
    if P.cell:
        return float(P.cell)
    sp = max(noise[-1]["nn_p50_m"], noise[+1]["nn_p50_m"])
    c = min(max(round(2.2 * sp / 0.005) * 0.005, 0.02), 0.10)
    return float(c)


def stage_grids(WP: dict, geo: dict, noise: dict, P: Params, log) -> dict:
    from .grid import Grid2D, rasterize_wall, plane_d_at, base_surface, tolerance_map
    h = P.ideal_width / 2.0
    L = geo["length"]
    cell = choose_cell(noise, P)
    zlo = min(float(np.percentile(WP[s].Z[WP[s].extra["in_range"]], 0.01)) for s in (-1, +1))
    zhi = max(float(np.max(WP[s].Z[WP[s].extra["in_range"]])) for s in (-1, +1))
    z0 = math.floor(zlo / cell) * cell
    z1 = math.ceil(zhi / cell) * cell + cell
    grid = Grid2D(0.0, L, z0, z1, cell)
    log(f"Rejilla (Y,Z) común: celda {cell*100:.1f} cm, {grid.ny:,} × {grid.nz:,} celdas "
        f"(Y 0–{L:.2f} m, Z {z0:.2f}–{z1:.2f} m)")
    G = {"grid": grid, "cell": cell}
    for side in (-1, +1):
        wp = WP[side]
        keep = (~wp.extra["isolated"]) & wp.extra["in_range"]
        rast = rasterize_wall(grid, wp.extra["Yf"], wp.Z, wp.extra["d"], keep,
                              d_rel=wp.extra["d_rel_plane"], d_asis=wp.extra["d_asis"])
        pd_ = plane_d_at(grid, geo["planes_final"][side], side, h)
        base = base_surface(grid, rast, pd_)
        sig_cap = noise[side]["patch_sigma_p50_mm"] / 1000.0
        tol = tolerance_map(grid, noise[side]["_patch"], P.k_sigma, noise["sigma_floor_m"], sig_cap)
        tol["tol_global"] = P.k_sigma * sig_cap
        tol["sigma_cap"] = sig_cap
        occ = np.isfinite(rast["dmax"])
        tv = tol["tol_cell"][occ]
        log(f"  Pared {W.WALL_NAMES[side]}: {occ.sum():,} celdas con datos; tolerancia local "
            f"p10/p50/p90 = {np.percentile(tv, 10)*1000:.1f}/{np.percentile(tv, 50)*1000:.1f}/"
            f"{np.percentile(tv, 90)*1000:.1f} mm")
        G[side] = {"rast": rast, "plane_d": pd_, "base": base, "tol": tol, "keep": keep}
    return G


def wall_point_dict(wp, geo, keep) -> dict:
    """Arreglos por punto para detección/inventario (marco final + coordenadas originales)."""
    fw, ff = geo["frame_work"], geo["frame_final"]
    Ec, Nc = ff.to_original(wp.extra["Xf"], wp.extra["Yf"])
    E, N = fw.to_original(wp.X, wp.Y)
    return {"X": wp.extra["Xf"], "Y": wp.extra["Yf"], "Z": wp.Z, "d": wp.extra["d"], "keep": keep,
            "idx": wp.idx, "E": E, "N": N, "Ec": Ec, "Nc": Nc, "dX": wp.extra["dX"]}


def stage_protrusions(WP, geo, G, P, log) -> dict:
    from .protrusions import detect_wall, assign_ids
    from . import fenders as FD
    grid = G["grid"]
    reg = geo["registration"]
    reg_unc = (reg.get("tie_after_correction", {}) or {}).get("robust_sigma_mm", 0.0) / 1000.0 if reg.get("applied") else 0.0
    out = {"registration_uncertainty_m": reg_unc}
    log("Sistema de defensas: identificación de líneas horizontales, elementos verticales y salientes (sección 6)...")
    zchk = geo["registration"].get("z_check") or {}
    FS = FD.analyze_fender_system(grid, G, geo["length"], log, dz_lr=float(zchk.get("dz_lr_m", 0.0) or 0.0),
                                  ztol=P.fender_ztol, min_line_relief=P.fender_min_relief)
    if FS.get("dz_fender_m") is not None and zchk.get("evaluated"):
        zchk["dz_fender_m"] = FS["dz_fender_m"]
    out["fenders"] = FS
    for side in (-1, +1):
        wp = WP[side]
        g = G[side]
        key, ing = grid.index(wp.extra["Yf"], wp.Z)
        pts = wall_point_dict(wp, geo, g["keep"])
        pts["key"], pts["in_grid"] = key, ing & wp.extra["in_range"]
        prots, labA, labB, aux = detect_wall(side, grid, g["rast"], g["base"], g["tol"], pts, P, log,
                                             {"registration_uncertainty_m": reg_unc},
                                             cell_class=FS[side]["cell_class"])
        prots = assign_ids(prots, side, P.station_origin)
        fs = FS[side]
        for p in prots:
            if p["kind"] == "SALIENTE":
                FD.classify_protrusion(p, fs["cell_class"], fs["cell_line"], fs["lines"], fs["verts"],
                                       family=FS.get("family_relief_m"))
            else:
                p.update({"element_cls": -1, "element": "PARAMENTO", "fender_line": "", "front_vs_line_mm": float("nan")})
        cnt_el = {}
        for p in prots:
            cnt_el[p["element"]] = cnt_el.get(p["element"], 0) + 1
        log(f"  Pared {W.WALL_NAMES[side]}: protuberancias por elemento: "
            + ", ".join(f"{k} {v}" for k, v in sorted(cnt_el.items(), key=lambda kv: -kv[1])))
        id_map = {p["_label"]: p["ID"] for p in prots}
        prot_of = np.full(len(pts["d"]), -1, np.int64)
        for i, p in enumerate(prots):
            prot_of[p["points"]] = i
        # cúmulos desconectados (no son superficie continua): serie propia L-C### / R-C###
        clusters = []
        g = G[side]
        tolc = g["tol"]["tol_cell"]
        dsurf = g["rast"]["dmax"]
        for ii in wp.extra.get("detached_clusters", []):
            ii = ii[wp.extra["in_range"][ii]]
            if len(ii) == 0:
                continue
            j = ii[np.argmax(wp.extra["d"][ii])]
            kc, okc = grid.index(np.array([wp.extra["Yf"][j]]), np.array([wp.Z[j]]))
            kc = int(kc[0]) if okc[0] else -1
            surf = float(dsurf[kc]) if kc >= 0 and np.isfinite(dsurf[kc]) else float("nan")
            tl = float(tolc[kc]) if kc >= 0 else float("nan")
            clusters.append({"n_points": int(len(ii)), "Y_center": float(np.mean(wp.extra["Yf"][ii])),
                             "Z_center": float(np.mean(wp.Z[ii])), "X_center": float(np.mean(wp.extra["Xf"][ii])),
                             "Y_start": float(np.min(wp.extra["Yf"][ii])), "Y_end": float(np.max(wp.extra["Yf"][ii])),
                             "Z_min": float(np.min(wp.Z[ii])), "Z_max": float(np.max(wp.Z[ii])),
                             "dev_max": float(wp.extra["d"][j]), "max_X": float(wp.extra["Xf"][j]),
                             "max_Y": float(wp.extra["Yf"][j]), "max_Z": float(wp.Z[j]),
                             "max_orig_index": int(wp.idx[j]), "surface_d_below": surf,
                             "gap_to_surface_m": float(wp.extra["d"][j] - surf) if np.isfinite(surf) else float("nan"),
                             "intrudes": bool(np.isfinite(tl) and wp.extra["d"][j] > tl),
                             "cell": kc, "points": ii})
        clusters.sort(key=lambda c: (c["Y_center"], c["Z_center"]))
        code = "L" if side == -1 else "R"
        for i, c in enumerate(clusters, 1):
            c["ID"] = f"{code}-C{i:03d}" if len(clusters) < 1000 else f"{code}-C{i:04d}"
            c["Station"] = fmt_station(c["Y_center"], P.station_origin, decimals=3)
        n_intr = sum(c["intrudes"] for c in clusters)
        log(f"  Pared {W.WALL_NAMES[side]}: {len(clusters)} cúmulos desconectados en el tramo "
            f"({n_intr} con d > tolerancia), excluidos del cálculo principal de luz libre y reportados aparte")
        out[side] = {"prots": prots, "labA": labA, "labB": labB, "pts": pts, "aux": aux, "id_map": id_map,
                     "clusters": clusters, "prot_of": prot_of}
    return out


def stage_concrete_only(WP, geo, G, PR, P, log) -> dict:
    """SOLO PARED DE CONCRETO (concrete.py): omite el sistema de defensas y los demás elementos adosados no
    de concreto, recalcula la rejilla y la superficie base solo con puntos de concreto y vuelve a detectar
    las protuberancias del paramento. Los elementos omitidos se conservan aparte (trazabilidad)."""
    from .grid import rasterize_wall, base_surface
    from .protrusions import detect_wall, assign_ids
    from .fenders import FENDER_CLASSES
    from . import concrete as CO
    FS = PR.get("fenders") or {}
    grid = G["grid"]
    reg_unc = PR.get("registration_uncertainty_m", 0.0)
    margin = float(getattr(P, "attach_margin", 0.05))
    r_att = float(getattr(P, "attach_relief", 0.10))
    r_lo = float(getattr(P, "attach_relief_lo", 0.05))
    r_big = float(getattr(P, "attach_relief_big", 0.15))
    summ = {"r_att_m": r_att, "r_lo_m": r_lo, "r_big_m": r_big, "margin_m": margin}
    log(f"SOLO PARED DE CONCRETO: se omiten el sistema de defensas y los elementos adosados (núcleos con relieve ≥ "
        f"{r_att*1000:.0f} mm verticales, ≥ {r_big*1000:.0f} mm o junto a las defensas; bordes/herrajes conectados ≥ "
        f"{r_lo*1000:.0f} mm; franja de bordes {margin*100:.0f} cm)...")
    for side in (-1, +1):
        wp, g, pr = WP[side], G[side], PR[side]
        pts, aux = pr["pts"], pr["aux"]
        n = len(pts["d"])
        inr = wp.extra["in_range"]
        ing = pts["in_grid"]
        kk = np.where(ing, pts["key"], 0)
        Rp = np.nan_to_num(aux["R_pt"], nan=-1.0)
        above = ing & (Rp > np.nan_to_num(aux["tol_pt"], nan=np.inf))
        Yf, Z, d = wp.extra["Yf"], wp.Z, wp.extra["d"]
        # 1) sistema de defensas: piezas clasificadas + puntos sobre la tolerancia en sus celdas (con franja)
        fc = CO.fender_cells(PR, side, FS, grid)
        fc_m = CO._dilate(fc, grid, margin)
        ex_f = np.zeros(n, bool)
        old = pr["prots"]
        for p in old:
            if p.get("element_cls", -1) in FENDER_CLASSES:
                ex_f[p["points"]] = True
        ex_f |= above & fc_m[kk]
        ex_f &= inr
        # 2) otros elementos adosados, sobre el relieve que queda sin el sistema de defensas
        r1 = rasterize_wall(grid, Yf, Z, d, g["keep"] & ~ex_f)
        # relieve robusto: sobre la superficie base Y sobre el plano ajustado de la pared (junto a nichos o rebajes la
        # base puede quedar baja y exagerar el relieve de la cara de concreto)
        # banda de cada defensa fija continua (Z_lo − 5 cm a Z_hi + 30 cm): herrajes, tapas y respaldo donde el panel
        # falta o está dañado; dentro de ella el relieve se mide sobre la superficie base
        zc_cells = np.repeat(grid.zc, grid.ny)
        band = np.zeros(grid.n, bool)
        for ln in (FS.get(side) or {}).get("lines", []):
            if ln.get("cls") == 1 and ln.get("long"):
                band |= (zc_cells >= ln["Z_lo"] - 0.05) & (zc_cells <= ln["Z_hi"] + 0.30)
        R1 = np.where(band, r1["dmax"] - g["base"]["B"], r1["dmax"] - np.maximum(g["base"]["B"], g["plane_d"]))
        v1 = np.isfinite(r1["dmax"])
        hist = CO.relief_histogram(R1, v1, ~fc_m)
        AT = CO.attachment_components(grid, R1, v1, fc, r_att=r_att, r_lo=r_lo, r_big=r_big, band=band)
        att_m = CO._dilate(AT["att"], grid, margin)
        ex_a = above & att_m[kk] & inr & ~ex_f
        ex = ex_f | ex_a
        # 3) concreto: rejilla, superficie base y protuberancias de nuevo
        keep_c = g["keep"] & ~ex
        rast_c = rasterize_wall(grid, Yf, Z, d, keep_c, d_rel=wp.extra["d_rel_plane"], d_asis=wp.extra["d_asis"],
                                raw_sel=inr & ~ex)
        base_c = base_surface(grid, rast_c, g["plane_d"])
        pts_c = dict(pts)
        pts_c["keep"] = keep_c
        pts_c["raw_ok"] = inr & ~ex
        prots, labA, labB, aux_c = detect_wall(side, grid, rast_c, base_c, g["tol"], pts_c, P, log,
                                               {"registration_uncertainty_m": reg_unc}, cell_class=None)
        prots = assign_ids(prots, side, P.station_origin)
        old_of = pr["prot_of"]
        for p in prots:
            o = int(old_of[p["max_idx_local"]])
            p.update({"element_cls": -1, "element": "PARAMENTO" if p["kind"] == "PARAMENTO" else "SALIENTE",
                      "fender_line": "", "front_vs_line_mm": float("nan"),
                      "full_inventory_id": old[o]["ID"] if o >= 0 else ""})
        # componente adosado de cada celda (las celdas de la franja de bordes toman el componente vecino)
        comp_of = np.full(grid.n, -1, np.int64)
        for ci, cp in enumerate(AT["comps"]):
            if cp["attachment"]:
                comp_of[cp["cells"]] = ci
        cur = comp_of.reshape(grid.nz, grid.ny).copy()
        for _ in range(max(1, int(round(margin / grid.cell))) + 1):
            nb = cur.copy()
            for ax_, s_ in ((0, 1), (0, -1), (1, 1), (1, -1)):
                sh = np.roll(cur, s_, axis=ax_)
                fill = (nb < 0) & (sh >= 0)
                nb[fill] = sh[fill]
            cur = nb
        comp_of_m = cur.ravel()
        # elementos omitidos (trazabilidad): piezas del inventario completo cuyo máximo quedó fuera del concreto
        omitted, att_pieces = [], {}
        for p in old:
            j = p["max_idx_local"]
            if p.get("element_cls", -1) in FENDER_CLASSES:
                el, why = p["element"], "sistema de defensas"
            elif ex[j]:
                ci = int(comp_of_m[kk[j]]) if ing[j] else -1
                el = CO.ATT
                why = AT["comps"][ci]["reason"] if ci >= 0 else "en la franja de un elemento omitido"
                if ci >= 0:
                    att_pieces.setdefault(ci, []).append(p["ID"])
            else:
                continue
            omitted.append({"ID": p["ID"], "element": el, "reason": why, "kind": p["kind"], "Y_start": p["Y_start"],
                            "Y_end": p["Y_end"], "Z_min": p["Z_min"], "Z_max": p["Z_max"], "max_X": p["max_X"],
                            "max_Y": p["max_Y"], "max_Z": p["max_Z"], "dev_max": p["dev_max"],
                            "relief_max": p["relief_max"], "n_points": p["n_points"], "Station": p["Station"],
                            "fender_line": p.get("fender_line", ""), "confidence": p["confidence"]})
        code = "L" if side == -1 else "R"
        att_list = []
        for ci, cp in enumerate(AT["comps"]):
            if not cp["attachment"]:
                continue
            pcs = att_pieces.get(ci, [])
            att_list.append({"ID": f"{code}-EA{len(att_list) + 1:03d}", "Y_start": cp["Y0"], "Y_end": cp["Y1"],
                             "Z_min": cp["Z0"], "Z_max": cp["Z1"], "height": cp["height"], "width": cp["width"],
                             "R_med": cp["R_med"], "R_max": cp["R_max"], "n_cells": cp["n_cells"], "reason": cp["reason"],
                             "Station": fmt_station(0.5 * (cp["Y0"] + cp["Y1"]), P.station_origin, decimals=3),
                             "pieces": ", ".join(pcs[:12]) + (" …" if len(pcs) > 12 else "")})
        kept_hi = [cp for cp in AT["comps"] if not cp["attachment"]]
        prot_of = np.full(n, -1, np.int64)
        for i, p in enumerate(prots):
            prot_of[p["points"]] = i
        # cúmulos desconectados que pertenecen a elementos omitidos (≥ 50 % de sus puntos)
        clusters = [c for c in pr["clusters"] if ex[c["points"]].mean() < 0.5]
        n_clu_om = len(pr["clusters"]) - len(clusters)
        hidden = np.isfinite(g["rast"]["dmax"]) & ~np.isfinite(rast_c["dmax"])
        G[side].update({"keep_all": g["keep"], "rast_all": g["rast"], "base_all": g["base"],
                        "keep": keep_c, "rast": rast_c, "base": base_c, "hidden_by_elements": hidden,
                        "fender_cells": fc, "attach_cells": AT["att"]})
        wp.extra["fender_excl"] = ex
        wp.extra["fender_excl_system"] = ex_f
        PR[side].update({"prots_full": old, "prots": prots, "labA": labA, "labB": labB, "aux": aux_c, "pts": pts_c,
                         "prot_of": prot_of, "id_map": {p["_label"]: p["ID"] for p in prots}, "omitted": omitted,
                         "attachments": att_list, "clusters_full": pr["clusters"], "clusters": clusters,
                         "relief_hist": hist, "kept_high_relief": kept_hi})
        by_el = {}
        for o_ in omitted:
            by_el[o_["element"]] = by_el.get(o_["element"], 0) + 1
        hi_rel = [p for p in prots if p["relief_max"] >= r_att]
        summ[side] = {"omitted_pieces": len(omitted), "omitted_by_element": by_el, "omitted_points": int(ex.sum()),
                      "omitted_points_fender_system": int(ex_f.sum()), "omitted_points_attachments": int(ex_a.sum()),
                      "attachment_components": len(att_list),
                      "attachment_by_reason": {k: sum(a_["reason"] == k for a_ in att_list)
                                               for k in sorted({a_["reason"] for a_ in att_list})},
                      "kept_high_relief_components": len(kept_hi), "concrete_protrusions": len(prots),
                      "concrete_protrusions_relief_ge_r_att": len(hi_rel),
                      "cells_hidden_by_elements": int(hidden.sum()), "cells_concrete": int(np.isfinite(rast_c["dmax"]).sum()),
                      "clusters_in_omitted_elements": n_clu_om, "relief_hist": hist}
        log(f"  Pared {W.WALL_NAMES[side]}: histograma de relieve fuera del sistema de defensas (celdas, mm): "
            + ", ".join(f"{a_}–{b_}: {c_:,}" for a_, b_, c_ in hist))
        log(f"  Pared {W.WALL_NAMES[side]}: omitidos {int(ex.sum()):,} puntos (sistema de defensas {int(ex_f.sum()):,}; "
            f"elementos adosados {int(ex_a.sum()):,} en {len(att_list)} componentes: "
            + ", ".join(f"{k} {v}" for k, v in summ[side]["attachment_by_reason"].items())
            + f"); {len(omitted)} piezas del inventario completo omitidas ("
            + ", ".join(f"{k.lower()} {v}" for k, v in sorted(by_el.items())) + ")")
        log(f"  Pared {W.WALL_NAMES[side]}: CONCRETO: {len(prots)} protuberancias ({sum(p['kind'] == 'SALIENTE' for p in prots)} "
            f"salientes, {sum(p['kind'] == 'PARAMENTO' for p in prots)} zonas de paramento); {len(hi_rel)} con relieve ≥ "
            f"{r_att*1000:.0f} mm; {len(kept_hi)} componentes de alto relieve conservados como concreto (compactos, aislados); "
            f"{int(hidden.sum()):,} celdas cubiertas solo por elementos (cara oculta: NO DATA); {n_clu_om} cúmulos "
            f"desconectados pertenecen a elementos omitidos")
    PR["concrete_only"] = summ
    return summ


def stage_clearance(G, PR, geo, P, log) -> dict:
    from .clearance import clearance_grid, segment_table, global_minimum, envelope_global, rasterize_max
    from .fenders import CLS_WATER, FENDER_CLASSES
    grid = G["grid"]
    # variantes con/sin elementos del sistema de defensas (exclusión por PUNTO, sin rellenar huecos).
    # En modo SOLO CONCRETO los elementos ya fueron omitidos: la luz libre principal ES entre paramentos.
    variants = {} if getattr(P, "concrete_only", False) else {"W_fixed": {}, "W_conc": {}}
    FS = PR.get("fenders") or {}
    for side, tag in (((-1, "L"), (+1, "R")) if variants else ()):
        pts = PR[side]["pts"]
        ex_w = np.zeros(len(pts["d"]), bool)
        ex_f = np.zeros(len(pts["d"]), bool)
        for p in PR[side]["prots"]:
            c = p.get("element_cls", -1)
            if c == CLS_WATER:
                ex_w[p["points"]] = True
            if c in FENDER_CLASSES:
                ex_f[p["points"]] = True
        # además, por CELDA: puntos sobre la tolerancia (relieve) en celdas del sistema de defensas, aunque
        # no hayan formado una protuberancia (fragmentos dispersos de < min_points)
        if side in FS:
            from .fenders import CLS_FIXED
            cc = FS[side]["cell_class"]
            aux = PR[side]["aux"]
            fam = FS.get("family_relief_m") or {}
            kk = np.where(pts["in_grid"], pts["key"], 0)
            cls_pt = np.where(pts["in_grid"], cc[kk], -1)
            Rp = np.nan_to_num(aux["R_pt"], nan=-1.0)
            above = Rp > np.nan_to_num(aux["tol_pt"], nan=np.inf)
            # punto del ELEMENTO (no de la cara visible en la misma celda): relieve ≥ 50 % del relieve típico
            thr_w = 0.5 * (fam.get("LÍNEA DE AGUA") or 0.0)
            thr_f = 0.5 * (fam.get("DEFENSA FIJA") or 0.0)
            el_w = above & (cls_pt == CLS_WATER) & (Rp >= thr_w)
            el_f = above & (cls_pt == CLS_FIXED) & (Rp >= thr_f)
            el_o = above & np.isin(cls_pt, [c for c in FENDER_CLASSES if c not in (CLS_WATER, CLS_FIXED)])
            ex_w |= el_w
            ex_f |= el_w | el_f | el_o
        PR[side]["excl_water"] = ex_w
        PR[side]["excl_fender"] = ex_f
        variants["W_fixed"][tag] = rasterize_max(grid, pts["key"], pts["in_grid"], pts["d"], pts["keep"] & ~ex_w)
        variants["W_conc"][tag] = rasterize_max(grid, pts["key"], pts["in_grid"], pts["d"], pts["keep"] & ~ex_f)
    C = clearance_grid(grid, G[-1]["rast"], G[+1]["rast"], P.ideal_width, variants)
    # ancho entre SUPERFICIES BASE de los paramentos (cara de concreto modelada a escala ≥ 1 m; no depende de la
    # clasificación de elementos). Solo donde ambas paredes tienen datos.
    okb = np.isfinite(G[-1]["rast"]["dmed"]) & np.isfinite(G[+1]["rast"]["dmed"])
    Wb = np.where(okb, P.ideal_width - G[-1]["base"]["B"] - G[+1]["base"]["B"], np.nan)
    base_width = {"status": "NO DATA"}
    if np.isfinite(Wb).any():
        kb = int(np.nanargmin(Wb))
        Ycb, Zcb = grid.centers_flat()
        vb = Wb[np.isfinite(Wb)]
        base_width = {"status": "OK", "W_min": float(Wb[kb]), "Y": float(Ycb[kb]), "Z": float(Zcb[kb]),
                      "Station": fmt_station(float(Ycb[kb]), P.station_origin, decimals=3),
                      "W_p1": float(np.percentile(vb, 1)), "W_p50": float(np.median(vb)), "W_p99": float(np.percentile(vb, 99)),
                      "dL": float(G[-1]["base"]["B"][kb]), "dR": float(G[+1]["base"]["B"][kb])}
        log(f"  Ancho entre superficies base de los paramentos (escala ≥ 1 m): mínimo {base_width['W_min']:.3f} m en "
            f"Y={base_width['Y']:.3f} ({base_width['Station']}), Z={base_width['Z']:.3f}; p1/p50/p99 = "
            f"{base_width['W_p1']:.3f}/{base_width['W_p50']:.3f}/{base_width['W_p99']:.3f} m")
    C["W_base"] = Wb
    labs = {"L_A": PR[-1]["labA"], "L_B": PR[-1]["labB"], "R_A": PR[+1]["labA"], "R_B": PR[+1]["labB"]}
    id_maps = {"L": PR[-1]["id_map"], "R": PR[+1]["id_map"]}
    owners = {s: {"prot_of": PR[s]["prot_of"], "prots": PR[s]["prots"]} for s in (-1, +1)}
    reg_unc = PR["registration_uncertainty_m"]
    # modo BARRIDO COMPLETO: un solo tramo = toda la recámara (0 → L) en lugar de tramos de station_spacing
    import copy
    Pseg = copy.copy(P)
    if getattr(P, "sweep", False):
        Pseg.station_spacing = geo["length"]
    rows = segment_table(grid, C, G[-1]["rast"], G[+1]["rast"], PR[-1]["pts"], PR[+1]["pts"], owners,
                         Pseg, geo["length"], reg_unc)
    from .clearance import sweep_profiles
    zchk = geo["registration"].get("z_check") or {}
    SW = sweep_profiles(grid, C, G[-1]["rast"], G[+1]["rast"], PR[-1]["pts"], PR[+1]["pts"], owners, P,
                        dz_lr=float(zchk.get("dz_lr_m", 0.0) or 0.0))
    conc = bool(getattr(P, "concrete_only", False))
    lab_w = "entre paramentos de concreto, sin defensas" if conc else "operable"
    for v, lab in (("W", lab_w), ("W_fixed", "sin elementos en línea de agua"), ("W_conc", "entre paramentos")):
        m_ = SW["variants"].get(v, {}).get("min", {})
        if m_.get("status") == "OK":
            log(f"  Barrido completo ({lab}): luz de barrido (envolvente de toda la recámara) {m_['W_env_min']:.3f} m a "
                f"Z={m_['Z_row']:.3f}; izq. {m_['left_id'] or 'cara'} [{m_['left_element']}] {m_['dL']*1000:.1f} mm en "
                f"Y={m_['Y_left']:.3f}; der. {m_['right_id'] or 'cara'} [{m_['right_element']}] {m_['dR']*1000:.1f} mm en "
                f"Y={m_['Y_right']:.3f}; mínimo enfrentado {m_.get('W_face_min', float('nan')):.3f} m")
    gmin = global_minimum(grid, C, G[-1]["rast"], G[+1]["rast"], PR[-1]["pts"], PR[+1]["pts"], owners, P, reg_unc)
    gvar = {v: global_minimum(grid, C, G[-1]["rast"], G[+1]["rast"], PR[-1]["pts"], PR[+1]["pts"], owners, P,
                              reg_unc, variant=v) for v in ("W_fixed", "W_conc") if v in C}
    for v, gv in gvar.items():
        if gv.get("status") == "OK":
            log(f"  Luz libre {gv['variant_label']}: {gv['W_min']:.3f} m en Y={gv['Y']:.3f} ({gv['Station']}), "
                f"Z={gv['Z']:.3f}; izq. {gv['left_id'] or 'cara'} [{gv['left_element']}] {gv['dL']*1000:.1f} mm, "
                f"der. {gv['right_id'] or 'cara'} [{gv['right_element']}] {gv['dR']*1000:.1f} mm")
        else:
            log(f"  Luz libre {v}: NO DATA")
    env = envelope_global(grid, G[-1]["rast"], G[+1]["rast"], P)
    # mínimo con la nube RAW completa (incluye puntos aislados y cúmulos desconectados) y su causa
    Wr = C["W_raw"]
    if np.isfinite(Wr).any():
        kr = int(np.nanargmin(Wr))
        Yc, Zc = grid.centers_flat()
        cause = {}
        for side, nm in ((-1, "left"), (+1, "right")):
            j = int(G[side]["rast"]["imax_raw"][kr])
            wp_ex = PR[side]["pts"]
            txt = "superficie continua"
            if j >= 0:
                cid = ""
                for c in PR[side]["clusters"]:
                    if j in set(c["points"].tolist()):
                        cid = c["ID"]
                        break
                if cid:
                    txt = f"cúmulo desconectado {cid}"
                elif not wp_ex["keep"][j]:
                    txt = "punto aislado (filtrado)"
            cause[nm] = txt
        gmin["raw_global"] = {"W": float(Wr[kr]), "Y": float(Yc[kr]), "Z": float(Zc[kr]),
                              "Station": fmt_station(float(Yc[kr]), P.station_origin, decimals=3),
                              "dL_raw": float(G[-1]["rast"]["dmax_raw"][kr]), "dR_raw": float(G[+1]["rast"]["dmax_raw"][kr]),
                              "cause_left": cause["left"], "cause_right": cause["right"]}
        log(f"Mínimo con nube RAW: {Wr[kr]:.3f} m en Y={Yc[kr]:.3f}, Z={Zc[kr]:.3f} "
            f"(izquierda: {cause['left']}; derecha: {cause['right']})")
    if gmin.get("status") == "OK":
        log(f"Ancho mínimo real {'ENTRE PARAMENTOS DE CONCRETO (sin defensas)' if conc else 'OPERABLE (todos los elementos)'}: "
            f"{gmin['W_min']:.3f} m en Y={gmin['Y']:.3f} m "
            f"({gmin['Station']}), Z={gmin['Z']:.3f} m; izquierda {gmin['left_id'] or '—'} [{gmin['left_element']}] "
            f"({gmin['dL']*1000:.1f} mm), derecha {gmin['right_id'] or '—'} [{gmin['right_element']}] ({gmin['dR']*1000:.1f} mm); "
            f"reducción {gmin['reduction_mm']:.1f} mm")
    return {"C": C, "rows": rows, "gmin": gmin, "gvar": gvar, "env": env, "labs": labs, "id_maps": id_maps,
            "owners": owners, "base_width": base_width, "sweep": SW}


def geo_h(P: Params) -> float:
    return P.ideal_width / 2.0


def save_state(path: str, obj):
    with open(path, "wb") as fh:
        pickle.dump(obj, fh, protocol=pickle.HIGHEST_PROTOCOL)


def load_state(path: str):
    with open(path, "rb") as fh:
        return pickle.load(fh)
