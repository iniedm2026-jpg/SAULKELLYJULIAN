# -*- coding: utf-8 -*-
"""
Reporte técnico HTML (y PDF) y resumen global (secciones 27 y 42 del requerimiento).

Todos los textos interpretativos se construyen a partir de los resultados (cotas, estados, conteos):
nada se copia de corridas anteriores ni de las imágenes de referencia.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import datetime as _dt
import html as _h
import math
import os
import shutil
import subprocess
import tempfile

import numpy as np

from .report import AI, DISCLAIMER
from .util import fmt_station

FENDER_ELEMENTS = ("DEFENSA FIJA", "LÍNEA DE AGUA", "ELEMENTO HORIZONTAL", "ELEMENTO VERTICAL")


def _e(s):
    return _h.escape(str(s))


def _n(v, nd=3, unit=""):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return "NO DATA"
    return f"{v:,.{nd}f}{unit}"


def _top(prots, pred=None):
    pp = [p for p in prots if (pred is None or pred(p))]
    return max(pp, key=lambda p: p["dev_max"]) if pp else None


def _is_irregular(p):
    return p.get("element", "SALIENTE") not in FENDER_ELEMENTS


def data_facts(geo, PR, G) -> dict:
    """Hechos de los datos usados por los textos (cotas de datos, coronación, líneas de defensa)."""
    grid = G["grid"]
    f = {"crest": {s: float(np.nanmedian(geo["tracks"][s]["deck_z"])) for s in (-1, +1)}}
    for s in (-1, +1):
        occ = grid.to2d(np.isfinite(G[s]["rast"]["dmax"]))
        rows = np.flatnonzero(occ.any(1))
        cols = occ.any(0)
        zlow = []
        for c in np.flatnonzero(cols)[::20]:
            r = np.flatnonzero(occ[:, c])
            zlow.append(grid.zc[r.min()])
        f[s] = {"z_data_min": float(grid.zc[rows.min()]) if len(rows) else float("nan"),
                "z_data_max": float(grid.zc[rows.max()]) if len(rows) else float("nan"),
                "z_low_p10": float(np.percentile(zlow, 10)) if zlow else float("nan"),
                "z_low_p50": float(np.percentile(zlow, 50)) if zlow else float("nan"),
                "z_low_p90": float(np.percentile(zlow, 90)) if zlow else float("nan"),
                "cols_with_data_pct": float(100.0 * cols.mean())}
    FS = PR.get("fenders") or {}
    f["fixed"] = {s: [l_ for l_ in FS.get(s, {}).get("lines", []) if l_["cls"] == 1 and l_["long"]] for s in (-1, +1)}
    f["water"] = {s: [l_ for l_ in FS.get(s, {}).get("lines", []) if l_["cls"] == 2 and l_["long"]] for s in (-1, +1)}
    f["verts"] = {s: FS.get(s, {}).get("verts", []) for s in (-1, +1)}
    wl = [l_ for s in (-1, +1) for l_ in f["water"][s]]
    f["water_z_range"] = (min(l_["Z_lo"] for l_ in wl), max(l_["Z_hi"] for l_ in wl)) if wl else None
    f["family_relief"] = FS.get("family_relief_m", {})
    return f


# --------------------------------------------------------------------------------------
# Resumen global (formato de la sección 27)
# --------------------------------------------------------------------------------------
def sweep_definer_note(PR, CL, P) -> str:
    """Advertencia sobre las protuberancias que definen la luz de barrido mínima cuando son abultamientos amplios
    y suaves de la cara (área ≥ 2 m², relieve mediano < 30 mm): pueden ser deformación real del paramento o un
    desajuste local de registro entre escaneos (interpretación; requiere verificación)."""
    m_ = ((CL.get("sweep") or {}).get("variants", {}).get("W", {}) or {}).get("min", {})
    if m_.get("status") != "OK":
        return ""
    out = []
    for side, key in ((-1, "left_id"), (+1, "right_id")):
        pid = m_.get(key)
        p = next((q for q in PR[side]["prots"] if q["ID"] == pid), None) if pid else None
        if not p:
            continue
        wall = "izq." if side == -1 else "der."
        zone = next((q for q in PR[side]["prots"] if q["kind"] == "PARAMENTO" and q is not p and
                     q["Y_start"] <= p["max_Y"] <= q["Y_end"]), None)
        if p["Area"] >= 2.0 and p.get("relief_median", 1.0) < 0.030:
            out.append(f"{p['ID']} ({wall}, Y {p['Y_start']:.1f}–{p['Y_end']:.1f} m, área {p['Area']:.1f} m², relieve mediano "
                       f"{p['relief_median']*1000:.0f} mm, intrusión máx. {p['dev_max']*1000:.0f} mm)")
        elif zone is not None:
            out.append(f"{p['ID']} ({wall}, intrusión máx. {p['dev_max']*1000:.0f} mm, relieve local "
                       f"{p['relief_max']*1000:.0f} mm) sobre la zona de invasión del paramento {zone['ID']} "
                       f"(Y {zone['Y_start']:.1f}–{zone['Y_end']:.1f} m: la cara completa está adelantada)")
    if not out:
        return ""
    return ("Los máximos que definen la luz de barrido son abultamientos AMPLIOS y suaves de la cara: " + "; ".join(out)
            + ". Pueden ser deformación real del paramento o un desajuste local de registro entre escaneos (la nube fusionada "
              "tiene desalineaciones residuales de algunos milímetros a centímetros); verificar en campo o con el registro de "
              "estaciones. {{verificación de abultamientos del paramento · Topografía/Ingeniería ACP}}")


def concrete_summary(geo, PR, CL, P, noise, G=None) -> str:
    """Resumen global en modo SOLO CONCRETO (barrido completo de la pared de concreto, defensas omitidas)."""
    L = geo["length"]
    pl, pr_ = PR[-1]["prots"], PR[+1]["prots"]
    allp = pl + pr_
    g = CL["gmin"]
    SW = CL.get("sweep") or {}
    CO = PR.get("concrete_only") or {}
    S = ["RESUMEN GLOBAL — BARRIDO COMPLETO DE LA PARED DE CONCRETO (SIN DEFENSAS)", "=" * 60,
         "ALCANCE:",
         "Solo la cara de CONCRETO de ambas paredes. Se OMITEN el sistema de defensas (defensa fija, defensas/elementos en",
         "la línea de agua, elementos horizontales y verticales) y los demás elementos adosados (guías, anclajes, herrajes).",
         "Toda la recámara se analiza como un solo bloque (barrido completo).", "",
         "ANCHO NOMINAL DE LA RECÁMARA:",
         f"{P.ideal_width:.3f} m  (entre caras de concreto; planos ideales a ±{P.ideal_width/2:.3f} m del plano central)", "",
         "LONGITUD ANALIZADA:",
         f"{L:.3f} m  (0+000 a {fmt_station(L, P.station_origin, 3)}, entre las estructuras transversales detectadas)", "",
         "TOTAL DE PROTUBERANCIAS DEL CONCRETO DETECTADAS:",
         f"{len(allp)}  (salientes {sum(p['kind'] == 'SALIENTE' for p in allp)}, zonas de invasión del paramento "
         f"{sum(p['kind'] == 'PARAMENTO' for p in allp)})", ""]
    for nm, prots in (("PARED IZQUIERDA", pl), ("PARED DERECHA", pr_)):
        c = {k: sum(p["confidence"] == k for p in prots) for k in ("HIGH", "MEDIUM", "LOW")}
        S += [f"{nm}:", f"{len(prots)}  (HIGH {c['HIGH']}, MEDIUM {c['MEDIUM']}, LOW {c['LOW']})", ""]
    for nm, prots in (("MAYOR PROTUBERANCIA DEL CONCRETO IZQUIERDA", pl), ("MAYOR PROTUBERANCIA DEL CONCRETO DERECHA", pr_)):
        t = _top(prots)
        S.append(f"{nm}:")
        if t:
            S += [f"ID: {t['ID']}  ({'zona de paramento' if t['kind'] == 'PARAMENTO' else 'saliente'}, confianza {t['confidence']}"
                  + (f"; en el inventario completo: {t['full_inventory_id']}" if t.get("full_inventory_id") else "") + ")",
                  f"Intrusión: {t['dev_max']:.3f} m ({t['dev_max']*1000:.1f} mm); relieve sobre la base {t['relief_max']*1000:.1f} mm",
                  f"X: {t['max_X']:.3f} m", f"Y: {t['max_Y']:.3f} m  (estación {fmt_station(t['max_Y'], P.station_origin, 3)})",
                  f"Z: {t['max_Z']:.3f} m"]
        else:
            S.append("NO DATA")
        S.append("")
    m_ = (SW.get("variants", {}).get("W", {}) or {}).get("min", {})
    S.append("LUZ DE BARRIDO MÍNIMA ENTRE PAREDES DE CONCRETO (toda la recámara como un solo bloque):")
    if m_.get("status") == "OK":
        S += [f"{m_['W_env_min']:.3f} m  a Z = {m_['Z_row']:.3f} m  (reducción {m_['reduction_mm']:.1f} mm respecto a los "
              f"{P.ideal_width:.0f} m)",
              "= 55 − máx. intrusión de la pared izquierda a esa cota en todo el tramo − máx. de la derecha (pueden estar en Y distintas)",
              f"Izquierda: {m_['left_id'] or '(cara)'} {m_['dL']*1000:.1f} mm en Y = {m_['Y_left']:.3f} ({m_['Station_left']}), "
              f"Z = {m_['Z_left']:.3f}",
              f"Derecha:   {m_['right_id'] or '(cara)'} {m_['dR']*1000:.1f} mm en Y = {m_['Y_right']:.3f} ({m_['Station_right']}), "
              f"Z = {m_['Z_right']:.3f}"]
        if m_.get("sensitivity_dz"):
            s_ = m_["sensitivity_dz"]
            S.append(f"Sensibilidad al desfase vertical entre cadenas (pared derecha desplazada {-s_['dz_m']*1000:+.0f} mm en Z): "
                     f"{s_['W_env_min']:.3f} m a Z = {s_['Z_row']:.3f} m")
        nt = sweep_definer_note(PR, CL, P)
        if nt:
            S.append("NOTA: " + nt)
    else:
        S.append("NO DATA")
    S.append("")
    S.append("ANCHO MÍNIMO ENFRENTADO ENTRE PAREDES DE CONCRETO (misma Y y Z):")
    if g.get("status") == "OK":
        S += [f"{g['W_min']:.3f} m", "", "UBICACIÓN:", f"Y: {g['Y']:.3f} m", f"Z: {g['Z']:.3f} m",
              f"X pared izquierda: {g['X_left']:.3f} m ; X pared derecha: {g['X_right']:.3f} m", "", "ESTACIÓN:",
              f"{g['Station']}", "", "PROTUBERANCIAS RESPONSABLES:",
              f"Left: {g['left_id'] or '(paramento sin protuberancia)'} (intrusión {g['dL']:.3f} m)",
              f"Right: {g['right_id'] or '(paramento sin protuberancia)'} (intrusión {g['dR']:.3f} m)", "",
              "REDUCCIÓN RESPECTO A LOS 55 m:", f"{g['reduction_mm']:.1f} mm"]
    else:
        S.append("NO DATA")
    bw = CL.get("base_width") or {}
    if bw.get("status") == "OK":
        S += ["", "ANCHO ENTRE SUPERFICIES BASE DEL CONCRETO (cara modelada a escala ≥ 1 m, sin protuberancias):",
              f"mínimo {bw['W_min']:.3f} m en {bw['Station']} (Z = {bw['Z']:.2f}); p1 / mediana / p99 = {bw['W_p1']:.3f} / "
              f"{bw['W_p50']:.3f} / {bw['W_p99']:.3f} m"]
    S += ["", "ELEMENTOS OMITIDOS (no son concreto; detalle en 03_PROTUBERANCIAS/ELEMENTOS_OMITIDOS_DEFENSAS):"]
    cell_cm = (G["grid"].cell * 100) if G is not None else float("nan")
    for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
        c = CO.get(side, {})
        be = c.get("omitted_by_element", {})
        S.append(f"* {nm}: {c.get('omitted_points', 0):,} puntos (sistema de defensas {c.get('omitted_points_fender_system', 0):,}; "
                 f"elementos adosados {c.get('omitted_points_attachments', 0):,} en {c.get('attachment_components', 0)} elementos); "
                 f"{c.get('omitted_pieces', 0)} piezas del inventario completo ("
                 + ", ".join(f"{k.lower()} {v}" for k, v in sorted(be.items())) + "); "
                 + f"{c.get('cells_hidden_by_elements', 0):,} celdas de {cell_cm:.1f} cm con la cara cubierta (NO DATA)")
    FS = PR.get("fenders") or {}
    for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
        for ln in (FS.get(side) or {}).get("lines", []):
            if ln["long"] and ln["cls"] in (1, 2):
                S.append(f"  - {nm} {ln['ID']} {ln['element'].lower()}: Z {ln['Z_lo']:.2f}–{ln['Z_hi']:.2f} m, relieve mediano "
                         f"{ln['R_med']*1000:.0f} mm, {ln['length_m']:.1f} m (omitida)")
    S += ["", "-" * 60, "ADVERTENCIAS Y VALORES DE CONTROL"]
    reg = geo["registration"]
    S.append(f"* Registro entre márgenes (planta): {reg.get('status')}. |D| máximo = {reg.get('D_max_abs_m', float('nan')):.3f} m."
             + (" Se aplicó corrección." if reg.get("applied") else " No se aplicó corrección."))
    zc = reg.get("z_check") or {}
    if zc.get("evaluated") and zc.get("status") != "CONSISTENTE":
        S.append(f"* Consistencia vertical entre cadenas: {zc['status']} — δz ≈ {zc['dz_arris_m']*1000:+.0f} mm. Cotas Z tal cual.")
    rm = (SW.get("raw") or {}).get("min")
    if rm:
        S.append(f"* Luz de barrido con la nube RAW de concreto (incluye aislados y cúmulos): {rm['W_env_min']:.3f} m a "
                 f"Z = {rm['Z_row']:.3f} m (los cúmulos desconectados no son superficie continua).")
    S.append(f"* Tolerancia de detección: 3σ local (acotada); σ piso {noise['sigma_floor_m']*1000:.2f} mm, "
             f"σ mediana {noise['sigma_global_median_m']*1000:.2f} mm.")
    S.append(f"* Umbrales de elementos adosados: núcleos ≥ {CO.get('r_att_m', 0.1)*1000:.0f} mm, ≥ {CO.get('r_big_m', 0.15)*1000:.0f} mm "
             f"sin condición, bordes conectados ≥ {CO.get('r_lo_m', 0.05)*1000:.0f} mm (valle de la distribución de relieve).")
    if G is not None:
        fx = data_facts(geo, PR, G)
        S.append(f"* Datos de pared solo sobre la lámina de agua de cada escaneo (límite inferior p50: izq. "
                 f"{fx[-1]['z_low_p50']:.2f} m, der. {fx[1]['z_low_p50']:.2f} m). Bajo el agua y detrás de las defensas: NO DATA.")
    S += ["* Visor interactivo: VISOR_BARRIDO_CONCRETO.html (carpeta raíz de resultados).", "", DISCLAIMER, AI + "."]
    return "\n".join(S) + "\n"


def global_summary(geo, PR, CL, P, noise, G=None) -> str:
    if getattr(P, "concrete_only", False):
        return concrete_summary(geo, PR, CL, P, noise, G)
    L = geo["length"]
    pl, pr_ = PR[-1]["prots"], PR[+1]["prots"]
    g = CL["gmin"]
    gv = CL.get("gvar") or {}
    allp = pl + pr_
    S = []
    S.append("RESUMEN GLOBAL — ANÁLISIS GEOMÉTRICO DE LA RECÁMARA")
    S.append("=" * 60)
    S.append("ANCHO NOMINAL DE LA RECÁMARA:")
    S.append(f"{P.ideal_width:.3f} m  (entre caras de concreto; planos ideales a ±{P.ideal_width/2:.3f} m del plano central)")
    S.append("")
    S.append("LONGITUD ANALIZADA:")
    S.append(f"{L:.3f} m  (0+000 a {fmt_station(L, P.station_origin, 3)}, entre las estructuras transversales detectadas)")
    S.append("")
    S.append("TOTAL DE PROTUBERANCIAS DETECTADAS:")
    n_irr = sum(_is_irregular(p) for p in allp)
    S.append(f"{len(allp)}  (irregularidades: salientes {sum(p.get('element') == 'SALIENTE' for p in allp)} y zonas de "
             f"paramento {sum(p['kind'] == 'PARAMENTO' for p in allp)}; sistema de defensas {len(allp) - n_irr}: "
             f"defensa fija {sum(p.get('element') == 'DEFENSA FIJA' for p in allp)}, línea de agua "
             f"{sum(p.get('element') == 'LÍNEA DE AGUA' for p in allp)}, elementos verticales "
             f"{sum(p.get('element') == 'ELEMENTO VERTICAL' for p in allp)}, horizontales por confirmar "
             f"{sum(p.get('element') == 'ELEMENTO HORIZONTAL' for p in allp)})")
    S.append("")
    for nm, prots in (("PARED IZQUIERDA", pl), ("PARED DERECHA", pr_)):
        c = {k: sum(p["confidence"] == k for p in prots) for k in ("HIGH", "MEDIUM", "LOW")}
        S.append(f"{nm}:")
        S.append(f"{len(prots)}  (HIGH {c['HIGH']}, MEDIUM {c['MEDIUM']}, LOW {c['LOW']}; irregularidades "
                 f"{sum(_is_irregular(p) for p in prots)}, sistema de defensas {sum(not _is_irregular(p) for p in prots)})")
        S.append("")
    for nm, prots in (("MAYOR PROTUBERANCIA IZQUIERDA", pl), ("MAYOR PROTUBERANCIA DERECHA", pr_)):
        t = _top(prots)
        S.append(f"{nm}:")
        if t:
            S.append(f"ID: {t['ID']}  ({t.get('element', t['kind']).lower()}, confianza {t['confidence']}"
                     + (f", línea {t['fender_line']}" if t.get("fender_line") else "") + ")")
            S.append(f"Intrusión: {t['dev_max']:.3f} m ({t['dev_max']*1000:.1f} mm)")
            S.append(f"X: {t['max_X']:.3f} m")
            S.append(f"Y: {t['max_Y']:.3f} m  (estación {fmt_station(t['max_Y'], P.station_origin, 3)})")
            S.append(f"Z: {t['max_Z']:.3f} m")
            ti = _top(prots, _is_irregular)
            if ti and ti is not t:
                S.append(f"Mayor irregularidad (sin sistema de defensas): {ti['ID']} ({ti.get('element', ti['kind']).lower()}, "
                         f"{ti['confidence']}) {ti['dev_max']:.3f} m en Y={ti['max_Y']:.3f}, Z={ti['max_Z']:.3f}")
        else:
            S.append("NO DATA")
        S.append("")
    S.append("ANCHO MÍNIMO REAL DETECTADO (luz libre OPERABLE, todos los elementos observados):")
    if g.get("status") == "OK":
        S.append(f"{g['W_min']:.3f} m  (superficies enfrentadas en la misma Y y Z)")
        S.append("")
        S.append("UBICACIÓN:")
        S.append(f"Y: {g['Y']:.3f} m")
        S.append(f"Z: {g['Z']:.3f} m")
        S.append(f"X pared izquierda: {g['X_left']:.3f} m ; X pared derecha: {g['X_right']:.3f} m")
        S.append("")
        S.append("ESTACIÓN:")
        S.append(f"{g['Station']}")
        S.append("")
        S.append("PROTUBERANCIAS RESPONSABLES:")
        S.append(f"Left: {g['left_id'] or '(paramento sin protuberancia)'}  [{g.get('left_element', '')}] (intrusión {g['dL']:.3f} m)")
        S.append(f"Right: {g['right_id'] or '(paramento sin protuberancia)'}  [{g.get('right_element', '')}] (intrusión {g['dR']:.3f} m)")
        S.append("")
        S.append("REDUCCIÓN RESPECTO A LOS 55 m:")
        S.append(f"{g['reduction_mm']:.1f} mm")
    else:
        S.append("NO DATA")
    S.append("")
    S.append("LUZ LIBRE — VARIANTES (sistema de defensas):")
    for v, lab in (("W_fixed", "Sin elementos en la línea de agua (defensas fijas incluidas)"),
                   ("W_conc", "Entre paramentos de concreto (sin sistema de defensas)")):
        x = gv.get(v, {})
        if x.get("status") == "OK":
            S.append(f"* {lab}: {x['W_min']:.3f} m en {x['Station']} (Y={x['Y']:.3f}, Z={x['Z']:.3f}); izq. "
                     f"{x['left_id'] or 'cara'} [{x['left_element']}] {x['dL']*1000:.1f} mm, der. {x['right_id'] or 'cara'} "
                     f"[{x['right_element']}] {x['dR']*1000:.1f} mm; reducción {x['reduction_mm']:.1f} mm")
        else:
            S.append(f"* {lab}: NO DATA")
    bw = CL.get("base_width") or {}
    if bw.get("status") == "OK":
        S.append(f"* Entre superficies base de los paramentos (cara de concreto modelada a escala ≥ 1 m, sin protuberancias): "
                 f"mínimo {bw['W_min']:.3f} m en {bw['Station']} (Z={bw['Z']:.2f}); p1/mediana {bw['W_p1']:.3f} / {bw['W_p50']:.3f} m")
    SW = CL.get("sweep") or {}
    if getattr(P, "sweep", False) and SW:
        S.append("")
        S.append("BARRIDO COMPLETO — TODA LA RECÁMARA COMO UN SOLO BLOQUE (Y 0+000 a "
                 f"{fmt_station(L, P.station_origin, 3)}):")
        S.append("Luz de barrido = min_Z [55 − máx_Y d_izq(Z) − máx_Y d_der(Z)]: el ancho que limita a un cuerpo que recorre")
        S.append("toda la recámara; los máximos de cada pared pueden estar en Y distintas.")
        for v, lab in (("W", "Operable (todos los elementos)"), ("W_fixed", "Sin elementos en la línea de agua"),
                       ("W_conc", "Entre paramentos de concreto")):
            m_ = SW.get("variants", {}).get(v, {}).get("min", {})
            if m_.get("status") == "OK":
                S.append(f"* {lab}: LUZ DE BARRIDO {m_['W_env_min']:.3f} m a Z = {m_['Z_row']:.3f} m (reducción "
                         f"{m_['reduction_mm']:.1f} mm); izq. {m_['left_id'] or 'cara'} [{m_['left_element']}] "
                         f"{m_['dL']*1000:.1f} mm en Y = {m_['Y_left']:.3f} ({m_['Station_left']}); der. "
                         f"{m_['right_id'] or 'cara'} [{m_['right_element']}] {m_['dR']*1000:.1f} mm en Y = "
                         f"{m_['Y_right']:.3f} ({m_['Station_right']}); mínimo enfrentado del bloque "
                         f"{m_.get('W_face_min', float('nan')):.3f} m; ancho medio {m_.get('W_mean_block', float('nan')):.3f} m")
        mo = SW.get("variants", {}).get("W", {}).get("min", {})
        if mo.get("sensitivity_dz"):
            s_ = mo["sensitivity_dz"]
            S.append(f"* Sensibilidad al desfase vertical entre cadenas (pared derecha desplazada {-s_['dz_m']*1000:+.0f} mm "
                     f"en Z): luz de barrido operable {s_['W_env_min']:.3f} m a Z = {s_['Z_row']:.3f} m")
        rm = (SW.get("raw") or {}).get("min")
        if rm:
            S.append(f"* Con la nube RAW completa (incluye aislados y cúmulos): luz de barrido {rm['W_env_min']:.3f} m a "
                     f"Z = {rm['Z_row']:.3f} m")
    FS = PR.get("fenders") or {}
    if FS:
        S.append("")
        S.append("SISTEMA DE DEFENSAS IDENTIFICADO (interpretación geométrica, por confirmar):")
        for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
            for ln in FS[side]["lines"]:
                if not ln["long"] or ln["cls"] not in (1, 2):
                    continue
                an = ln.get("anomalies", [])
                big = max(an, key=lambda a_: abs(a_["dR_mm"])) if an else None
                S.append(f"* {nm} {ln['ID']} {ln['element']}: Z {ln['Z_lo']:.2f}–{ln['Z_hi']:.2f} m, relieve mediano "
                         f"{ln['R_med']*1000:.0f} mm (intrusión mediana {ln['D_med']*1000:.0f} mm), {ln['length_m']:.1f} m con "
                         f"elemento ({ln['coverage']*100:.0f} % del tramo)"
                         + (f", huecos ≥ 0.5 m: {len(ln.get('gaps', []))}" if ln["cls"] == 1 else "")
                         + (f", anomalías {sum(a_['kind'] == 'SOBRESALE' for a_ in an)} sobresalen / "
                            f"{sum(a_['kind'] == 'RETRAÍDO' for a_ in an)} retraídas (mayor {big['dR_mm']:+.0f} mm en "
                            f"Y={big['Y_at']:.2f}, Z={big['Z_at']:.2f})" if big else ""))
            S.append(f"* {nm}: {len(FS[side]['verts'])} elementos verticales esbeltos "
                     f"({sum(1 for v in FS[side]['verts'] if v.get('pair_dY'))} en pares)")
    S.append("")
    S.append("-" * 60)
    reg = geo["registration"]
    S.append("ADVERTENCIAS Y VALORES DE CONTROL")
    S.append(f"* Registro entre márgenes (planta): {reg.get('status')}. |D| máximo = {reg.get('D_max_abs_m', float('nan')):.3f} m."
             + (" Se aplicó corrección basada en el amarre de la arista de coronación (supuestos A1–A3);"
                f" incertidumbre residual σ ≈ {reg['tie_after_correction']['robust_sigma_mm']:.1f} mm." if reg.get("applied")
                else " No se aplicó corrección."))
    zc = reg.get("z_check") or {}
    if zc.get("evaluated") and zc.get("status") != "CONSISTENTE":
        S.append(f"* Consistencia vertical entre cadenas: {zc['status']} — δz ≈ {zc['dz_arris_m']*1000:+.0f} mm (arista), "
                 f"{zc['dz_deck_m']*1000:+.0f} mm (plataformas)"
                 + (f", {zc['dz_fender_m']*1000:+.0f} mm (defensas fijas)" if zc.get("dz_fender_m") is not None else "")
                 + ". Las cotas Z se reportan tal cual; efecto en W despreciable.")
    if g.get("status") == "OK":
        if reg.get("applied") and g.get("W_asis_global_min") is not None:
            S.append(f"* Mínimo SIN corregir el registro (nube tal cual): {g['W_asis_global_min']:.3f} m — no representativo.")
        rg = g.get("raw_global")
        if rg:
            S.append(f"* Mínimo con nube RAW completa (incluye aislados y cúmulos): {rg['W']:.3f} m en {rg['Station']}, "
                     f"Z={rg['Z']:.2f} (izq.: {rg['cause_left']}; der.: {rg['cause_right']}).")
    env = CL.get("env", {})
    if env.get("status") == "OK":
        S.append(f"* Indicador complementario de envolvente (55 − máx. izq. − máx. der. por nivel Z en todo el tramo): "
                 f"{env['W_env_min']:.3f} m a Z = {env['Z']:.2f} m.")
    S.append(f"* Tolerancia de detección: 3σ local (acotada); σ piso {noise['sigma_floor_m']*1000:.2f} mm, "
             f"σ mediana {noise['sigma_global_median_m']*1000:.2f} mm.")
    if G is not None:
        fx = data_facts(geo, PR, G)
        S.append(f"* Datos de pared solo entre Z ≈ {min(fx[-1]['z_data_min'], fx[1]['z_data_min']):.2f} m y la coronación; "
                 f"el límite inferior varía con el nivel del agua al escanear (pared izq. p50 {fx[-1]['z_low_p50']:.2f} m, "
                 f"pared der. p50 {fx[1]['z_low_p50']:.2f} m). Bajo ese límite: NO DATA.")
    S.append("")
    S.append(DISCLAIMER)
    S.append(AI + ".")
    return "\n".join(S) + "\n"


# --------------------------------------------------------------------------------------
# Reporte técnico
# --------------------------------------------------------------------------------------
def technical_report_html(ctx: dict) -> str:
    geo, PR, CL, P, noise, val = ctx["geo"], ctx["PR"], ctx["CL"], ctx["P"], ctx["noise"], ctx["val"]
    G = ctx["G"]
    reg = geo["registration"]
    zc = reg.get("z_check") or {}
    g = CL["gmin"]
    gv = CL.get("gvar") or {}
    L = geo["length"]
    fx = data_facts(geo, PR, G)
    FS = PR.get("fenders") or {}
    fdir = ("../03_PROTUBERANCIAS/ELEMENTOS_OMITIDOS_DEFENSAS/" if getattr(P, "concrete_only", False)
            else "../03_PROTUBERANCIAS/")
    now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    rel = ctx["rel"]
    css = """
    :root{--fg:#111827;--mut:#6b7280;--line:#e5e7eb;--acc:#1d4ed8;--bad:#b91c1c;--ok:#166534;--bg:#ffffff}
    @media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--fg:#e5e7eb;--mut:#9ca3af;--line:#374151;--acc:#93c5fd;--bad:#f87171;--ok:#86efac;--bg:#0b1220}}
    :root[data-theme="dark"]{--fg:#e5e7eb;--mut:#9ca3af;--line:#374151;--acc:#93c5fd;--bad:#f87171;--ok:#86efac;--bg:#0b1220}
    body{font:13px/1.45 'Segoe UI',Roboto,Arial,sans-serif;color:var(--fg);background:var(--bg);margin:0 auto;max-width:1150px;padding:18px}
    h1{font-size:22px;margin:0 0 6px}h2{font-size:17px;margin:26px 0 8px;border-bottom:2px solid var(--line);padding-bottom:4px;page-break-after:avoid}
    h3{font-size:14px;margin:16px 0 6px}table{border-collapse:collapse;width:100%;margin:6px 0 12px;font-size:11.5px}
    th,td{border:1px solid var(--line);padding:3px 6px;text-align:left;vertical-align:top}th{background:rgba(29,78,216,.08)}
    .mut{color:var(--mut)}.box{border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin:10px 0}
    .warn{border-left:5px solid var(--bad)}.okb{border-left:5px solid var(--ok)}
    pre{white-space:pre-wrap;font:12px/1.35 Consolas,monospace;background:rgba(0,0,0,.03);padding:10px;border-radius:6px}
    img{max-width:100%;height:auto;border:1px solid var(--line);margin:6px 0}
    .kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px}
    .kpi div{border:1px solid var(--line);border-radius:8px;padding:8px 10px}.kpi b{display:block;font-size:18px}
    .pb{page-break-before:always}code{font-size:11.5px}
    .st-OK{color:var(--ok);font-weight:600}.st-AVISO{color:#b45309;font-weight:600}.st-FALLA{color:var(--bad);font-weight:700}
    @media print{body{max-width:none;padding:0}a{color:inherit;text-decoration:none}
      img{max-height:880px;width:auto;max-width:100%;break-inside:avoid;page-break-inside:avoid;display:block;margin:6px auto}
      table,pre,.box{break-inside:auto}tr{break-inside:avoid}}
    """
    H = []
    H.append(f"<!doctype html><html lang='es'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
             f"<title>Reporte técnico recámara</title><style>{css}</style></head><body>")
    H.append("<h1>Análisis geométrico de la recámara — nube de puntos</h1>")
    H.append(f"<div class='mut'>Archivo: <code>{_e(val['file']['path'])}</code> · generado {now} · programa "
             f"<code>analyze_chamber.py</code> v{ctx['version']}</div>")
    H.append(f"<div class='box warn'><b>Carácter del documento.</b> {_e(DISCLAIMER)}</div>")
    # ------------------------------------------------ 1. resumen
    H.append("<h2>1. Resumen de resultados</h2><div class='kpi'>")
    allp = PR[-1]["prots"] + PR[+1]["prots"]
    n_irr = sum(_is_irregular(p) for p in allp)
    conc = bool(getattr(P, "concrete_only", False))
    SWm = ((CL.get("sweep") or {}).get("variants", {}).get("W", {}).get("min", {})) if getattr(P, "sweep", False) else {}
    mode = ("BARRIDO COMPLETO (un solo bloque)" if getattr(P, "sweep", False) else f"Tramos de {P.station_spacing:g} m")
    if conc:
        mode += " · SOLO PARED DE CONCRETO (defensas omitidas)"
    kp = [("Modo de análisis", mode), ("Ancho nominal (concreto)", f"{P.ideal_width:.3f} m"), ("Longitud analizada", f"{L:.3f} m")]
    if SWm.get("status") == "OK":
        kp.append(("Luz de barrido mínima entre paramentos de concreto" if conc else "Luz de barrido mínima (toda la recámara)",
                   f"{SWm['W_env_min']:.3f} m · Z {SWm['Z_row']:.2f} m"))
    if conc:
        CO_ = PR.get("concrete_only") or {}
        kp += [("Mínimo enfrentado entre paramentos (misma Y y Z)", _n(g.get("W_min"), 3, " m")),
               ("Ubicación del mínimo enfrentado", f"{g.get('Station', '—')} · Z {g.get('Z', float('nan')):.2f} m" if g.get("status") == "OK" else "NO DATA"),
               ("Ancho entre superficies base (mín.)", _n((CL.get("base_width") or {}).get("W_min"), 3, " m")),
               ("Protuberancias del concreto (izq. / der.)", f"{len(PR[-1]['prots']):,} / {len(PR[+1]['prots']):,}"),
               ("Puntos omitidos (defensas y adosados)", f"{sum(CO_.get(s_, {}).get('omitted_points', 0) for s_ in (-1, 1)):,}"),
               ("Registro en planta / vertical", f"{reg.get('status', '—')} / {zc.get('status', '—')}")]
    else:
      kp += [
          ("Mínimo enfrentado operable (misma Y y Z)" if getattr(P, "sweep", False) else "Luz libre operable mínima", _n(g.get("W_min"), 3, " m")),
          ("Ubicación del mínimo", f"{g.get('Station', '—')} · Z {g.get('Z', float('nan')):.2f} m" if g.get("status") == "OK" else "NO DATA"),
          ("Sin elementos en línea de agua", _n(gv.get("W_fixed", {}).get("W_min"), 3, " m")),
          ("Entre paramentos de concreto", _n(gv.get("W_conc", {}).get("W_min"), 3, " m")),
          ("Protuberancias (irregularidades / defensas)", f"{len(allp):,} ({n_irr:,} / {len(allp) - n_irr:,})"),
          ("Registro en planta / vertical", f"{reg.get('status', '—')} / {zc.get('status', '—')}")]
    for k, v in kp:
        H.append(f"<div><span class='mut'>{_e(k)}</span><b>{_e(v)}</b></div>")
    H.append("</div>")
    if conc:
        H.append("<div class='box okb'><b>Solo pared de concreto.</b> Por solicitud, se omiten las defensas (defensa fija y "
                 "defensas/elementos en la línea de agua) y todos los elementos adosados (elementos horizontales y verticales, "
                 "guías, anclajes y herrajes): las protuberancias, la luz libre y el barrido se calculan SOLO con la cara de "
                 "concreto (§6). Visor interactivo de todo el barrido, con marcas de estación: "
                 "<a href='../VISOR_BARRIDO_CONCRETO.html'>VISOR_BARRIDO_CONCRETO.html</a>.</div>")
    H.append(f"<pre>{_e(ctx['summary_text'])}</pre>")
    # ------------------------------------------------ 2. datos e interpretación
    H.append("<h2 class='pb'>2. Datos de entrada, interpretación geométrica y sistema de coordenadas</h2>")
    r = val["ranges"]
    H.append("<table><tr><th>Concepto</th><th>Valor</th><th>Fuente</th></tr>")
    rows = [("Puntos (encabezado / leídos)", f"{(val.get('header_count') or 0):,} / {val['n_points']:,}", "(a) archivo .PTS"),
            ("Filas inválidas", f"{val['invalid_rows']:,}", "(a)"),
            ("Columnas", ", ".join(val["columns"]), "(a) archivo; orden I R G B deducido por correlación"),
            ("Rango X (E)", f"{r['x']['min']:.3f} – {r['x']['max']:.3f}", "(a)"),
            ("Rango Y (N)", f"{r['y']['min']:.3f} – {r['y']['max']:.3f}", "(a)"),
            ("Rango Z", f"{r['z']['min']:.3f} – {r['z']['max']:.3f}", "(a)"),
            ("Unidades", "metros (demostrado: separación cara–cara medida ≈ "
             f"{geo['width_fit_mid']:.3f} vs 55 m nominal; cuantización 1 mm)", "(c) deducción de los datos"),
            ("Cuantización de coordenadas", "retícula efectiva de 1 mm por bloque de escaneo (σ≈0.29 mm)", "(a)"),
            ("Normales del archivo", f"cuantizadas ({val.get('normals', {}).get('distinct_vectors_in_2M_sample', '—')} "
             f"direcciones en 2 M de puntos): solo clasificación gruesa", "(a)"),
            ("Duplicados exactos XYZ", f"{val['duplicates']['exact_xyz_duplicates']:,} ({val['duplicates']['fraction']*100:.3f} %)", "(a)"),
            ("Puntos aislados (vóxel 0.5 m)", f"{val['isolated_points']['isolated_points']:,}", "(a)"),
            ("Densidad en planta p10/p50/p90", " / ".join(f"{v:,.0f}" for v in val["plan"]["density_pts_m2_p10_p50_p90"]) + " pts/m²", "(a)"),
            ("Espaciado vecino en caras (p50 izq./der.)",
             f"{noise[-1]['nn_p50_m']*1000:.1f} / {noise[+1]['nn_p50_m']*1000:.1f} mm", "(a)"),
            ("Sistema de referencia / datum vertical", "{{sistema de referencia y datum vertical · Topografía ACP}}",
             "(c) compatible con WGS84/UTM 17N; sin verificar")]
    for a, b, c in rows:
        H.append(f"<tr><td>{_e(a)}</td><td>{_e(b)}</td><td class='mut'>{_e(c)}</td></tr>")
    H.append("</table>")
    crest = max(fx["crest"].values())
    wz = fx["water_z_range"]
    fixed_txt = "; ".join(f"pared {'izquierda' if s == -1 else 'derecha'} {l_['ID']} a Z {l_['Z_lo']:.2f}–{l_['Z_hi']:.2f} m "
                          f"(sobresale ≈ {l_['R_med']*1000:.0f} mm de la cara)" for s in (-1, +1) for l_ in fx["fixed"][s])
    H.append("<h3>Interpretación geométrica</h3><ul>"
             "<li>La recámara está <b>inundada</b>: el agua no devuelve retornos; las caras de muro solo se midieron por "
             f"encima de la lámina de agua y hasta la coronación (plataforma ≈ Z {fx['crest'][-1]:.2f} m izq. / "
             f"{fx['crest'][1]:.2f} m der.). El límite inferior de los datos varía a lo largo de la recámara y entre paredes "
             f"(pared izquierda p10–p90 Z {fx[-1]['z_low_p10']:.2f}–{fx[-1]['z_low_p90']:.2f} m; derecha "
             f"{fx[1]['z_low_p10']:.2f}–{fx[1]['z_low_p90']:.2f} m) porque el <b>nivel del agua cambió durante el "
             "levantamiento</b>. Todo lo que está bajo el agua es <b>NO DATA</b> (no se infiere).</li>"
             "<li>Cada cara de pared es visible solo desde las estaciones del <b>margen opuesto</b>.</li>"
             f"<li><b>Sistema de defensas</b> (sección 6): {_e(fixed_txt) if fixed_txt else 'no se identificó defensa fija continua'}. "
             + (f"Además, elementos continuos a ≈ {fx['family_relief'].get('LÍNEA DE AGUA', 0)*1000:.0f} mm de la cara en la "
                f"<b>línea de agua</b>, observados a varias cotas (Z {wz[0]:.2f}–{wz[1]:.2f} m) según el nivel del agua de cada "
                "escaneo, a veces inclinados (el nivel cambiaba mientras el escáner giraba): probable defensa o elemento "
                "flotante. " if wz else "")
             + f"También {len(fx['verts'][-1])} / {len(fx['verts'][1])} elementos verticales esbeltos (izq./der.), muchos en "
             "pares (probables escalas, guías o cadenas). Su función real {{tipo de elemento · Ingeniería/Mantenimiento ACP}}.</li>"
             "<li>Bajo la plataforma hay un rebaje/moldura corrida (la cara retrocede unos centímetros bajo el borde) y "
             "nichos verticales (depresiones), que no invaden la recámara.</li>"
             f"<li>El tramo analizado ({L:.3f} m) está limitado por estructuras transversales detectadas en el interior "
             "(compuertas/cabezas); no se extrapola fuera de él.</li></ul>")
    H.append(f"<pre>{_e(ctx['coord_text'])}</pre>")
    H.append(f"<img src='{rel['TOP_VIEW']}' alt='Vista superior'>")
    # ------------------------------------------------ 3. problemas en los datos
    H.append("<h2 class='pb'>3. Problemas detectados en los datos y su tratamiento</h2>")
    corr = reg.get("corroboration") or {}
    if reg.get("applied"):
        H.append("<div class='box warn'><b>Registro inconsistente entre márgenes (en planta).</b> El borde de la plataforma de "
                 "cada margen (medido desde sus propias estaciones) y el tope de la cara del mismo muro (medido desde el margen "
                 f"opuesto) son la misma arista, pero aparecen separados hasta <b>{reg['D_max_abs_m']:.2f} m</b>; el ancho cara a "
                 "cara lo confirma. Es un error de <b>registro</b> entre las cadenas de estaciones, no una deformación de la obra. "
                 f"Sin corregirlo el ancho caería a {_n(g.get('W_asis_global_min'), 3, ' m')}.</div>")
        rb = reg.get("reference_block")
        rb_txt = (f"calibrado en el bloque Y={rb['y0']:.1f}–{rb['y1']:.1f} m del marco de trabajo, donde el amarre es plano"
                  if rb else "calibrado con la mediana global (supuesto débil)")
        H.append("<p>Corrección aplicada (estimación, no medición directa):</p><ul>"
                 f"<li>A1 — la arista de coronación es común a ambas cadenas; sesgo del estimador b = "
                 f"{reg['b_edge_bias_m']*1000:.1f} ± {reg['b_uncertainty_m']*1000:.1f} mm {rb_txt}.</li>"
                 "<li>A2 — paredes rectas en planta (diseño): el quiebre común se atribuye al registro.</li>"
                 f"<li>A3 — no se corrige el desplazamiento longitudinal asociado (orden ≤ {reg['longitudinal_shift_order_m']:.2f} m).</li>"
                 f"<li>Validación: amarre residual σ = {reg['tie_after_correction']['robust_sigma_mm']:.1f} mm, "
                 f"p95 = {reg['tie_after_correction']['p95_abs_mm']:.1f} mm.</li></ul>")
    elif reg.get("status") == "INCONSISTENCIA LOCAL NO CORROBORADA":
        H.append("<div class='box okb'><b>Registro en planta: sin corrección.</b> El amarre entre márgenes por la arista de "
                 f"coronación es plano en casi todo el tramo (σ por tramo {reg['D_sigma_bin_m']*1000:.1f} mm) y solo varía "
                 f"cerca de los extremos (|D| máx {reg['D_max_abs_m']*1000:.0f} mm). Un error de registro entre cadenas cambiaría el "
                 "ancho medido cara a cara en la misma magnitud y signo; el ancho cara a cara NO sigue esa variación "
                 f"(discrepancia mediana {corr.get('median_abs_mismatch_m', float('nan'))*1000:.0f} mm, límite "
                 f"{corr.get('limit_m', float('nan'))*1000:.0f} mm; pendiente {corr.get('regression_slope', float('nan')):+.2f}, "
                 "esperada +1). Se interpreta como geometría local de la coronación junto a las compuertas y <b>no se corrige</b>. "
                 "Puede forzarse con <code>--registration force</code>.</div>")
    else:
        H.append(f"<div class='box okb'><b>Registro en planta: {_e(reg.get('status'))}.</b> |D| máx "
                 f"{reg.get('D_max_abs_m', float('nan'))*1000:.0f} mm (umbral {reg.get('threshold_m', float('nan'))*1000:.0f} mm). "
                 "No se aplicó corrección.</div>")
    if zc.get("evaluated"):
        cls_ = "warn" if zc.get("status") != "CONSISTENTE" else "okb"
        H.append(f"<div class='box {cls_}'><b>Consistencia vertical entre cadenas: {_e(zc['status'])}.</b> Con coronaciones de "
                 "igual geometría en ambos muros, (plataforma − tope de cara) debería ser igual en las dos paredes. Resultado: "
                 f"izquierda {zc['deck_minus_top_left_m']*1000:.0f} mm, derecha {zc['deck_minus_top_right_m']*1000:.0f} mm ⇒ "
                 f"δz = <b>{zc['dz_arris_m']*1000:+.0f} ± {zc['dz_arris_unc_m']*1000:.0f} mm</b> (cadena del margen izquierdo "
                 "respecto de la del derecho). Indicadores independientes: diferencia de plataformas "
                 f"{zc['dz_deck_m']*1000:+.0f} mm"
                 + (f"; diferencia de cota de las defensas fijas {zc['dz_fender_m']*1000:+.0f} mm" if zc.get("dz_fender_m") is not None else "")
                 + (f". El desfase no es constante a lo largo del tramo (inicio {zc['dz_start_m']*1000:+.0f} mm, centro "
                    f"{zc['dz_mid_m']*1000:+.0f} mm, final {zc['dz_end_m']*1000:+.0f} mm; panel 3 de la figura), lo que sugiere "
                    "además una ligera inclinación relativa entre cadenas" if "dz_start_m" in zc else "")
                 + ". Interpretación (c): desfase vertical de registro entre las dos cadenas de estaciones (o coronaciones "
                 "asimétricas). <b>No se corrige</b> (no hay control para elegir el datum): las cotas Z de cada pared se reportan "
                 "tal cual y deben compararse entre paredes con esa reserva. Sobre la luz libre el efecto es despreciable (caras "
                 "casi verticales: Δd ≈ δz·tan(inclinación) &lt; 0.1 mm); en las defensas fijas solo desplaza la franja de "
                 "superposición. Las líneas de defensa se emparejan entre paredes corrigiendo esta diferencia. "
                 "{{control vertical / datum del levantamiento · Topografía ACP}}</div>")
    H.append("<div class='box'><b>Nivel del agua variable durante el escaneo.</b> Los elementos en la línea de agua aparecen a "
             "varias cotas y algunos inclinados a lo largo de Y, y el límite inferior de los datos cambia de un tramo a otro: el "
             "nivel de la recámara cambió entre escaneos (y durante algunos). En consecuencia: (1) la parte baja de las paredes "
             "solo se midió donde el agua estaba baja en ese momento; (2) la cota de los elementos flotantes no es fija; (3) la "
             "luz libre se calcula como se observó y se entrega también sin esos elementos (§8).</div>")
    H.append(f"<img src='{rel['REGISTRATION']}' alt='Diagnóstico de registro'>")
    # ------------------------------------------------ 4. ruido
    H.append("<h2 class='pb'>4. Filtrado, ruido y tolerancia de detección</h2>")
    H.append("<table><tr><th>Pared</th><th>Espaciado p10/p50/p90 (mm)</th><th>σ punto a punto (mm)</th>"
             "<th>σ parches lisos p10/p50/p90 (mm)</th><th>Aislados</th><th>Cúmulos desconectados</th>"
             "<th>Tolerancia p10/p50/p90 (mm)</th></tr>")
    for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
        n_ = noise[side]
        tv = ctx["tol_stats"][side]
        H.append(f"<tr><td>{nm}</td><td>{n_['nn_p10_m']*1000:.1f} / {n_['nn_p50_m']*1000:.1f} / {n_['nn_p90_m']*1000:.1f}</td>"
                 f"<td>{n_['pp_sigma_mm']:.2f}</td><td>{n_['patch_sigma_p10_mm']:.2f} / {n_['patch_sigma_p50_mm']:.2f} / "
                 f"{n_['patch_sigma_p90_mm']:.2f}</td><td>{n_['isolated']:,}</td>"
                 f"<td>{n_['detached_clusters']} ({n_['detached_points']:,} pts)</td>"
                 f"<td>{tv[0]:.1f} / {tv[1]:.1f} / {tv[2]:.1f}</td></tr>")
    H.append("</table>")
    H.append("<ul><li><b>Filtrado no agresivo</b>: solo se excluyen puntos aislados (menos de 2 vecinos en un bloque de "
             "3×3×3 vóxeles de lado 3×espaciado p90) y cúmulos pequeños sin continuidad con la superficie (≤ 30 puntos, "
             "≤ 0.5 m). Todos se conservan en la nube RAW y se comparan con el resultado filtrado.</li>"
             f"<li><b>Tolerancia</b> = {P.k_sigma:g}·σ local, con σ = mediana de la σ robusta de parches de cara lisa de 25 cm "
             f"en bloques de 2 m × 1 m, acotada entre el piso (p5 = {noise['sigma_floor_m']*1000:.2f} mm, ≥ cuantización "
             f"{noise['sigma_quant_m']*1000:.2f} mm) y la σ mediana de cada pared (izq. ±{ctx['tol_global'][-1]*1000:.1f} mm, "
             f"der. ±{ctx['tol_global'][+1]*1000:.1f} mm). La confianza usa la σ local real.</li>"
             f"<li>Una protuberancia requiere ≥ {P.min_points} puntos medidos sobre la tolerancia (soporte espacial): con ruido "
             "gaussiano de 3σ la probabilidad de 4 excedencias agrupadas por azar es ≈ 10⁻⁶ por vecindario. Las excedencias "
             "aisladas se cuentan como ruido.</li>"
             f"<li>La dispersión de la nube fusionada en parches lisos ({noise[-1]['patch_sigma_p50_mm']:.1f} / "
             f"{noise[+1]['patch_sigma_p50_mm']:.1f} mm) es algo mayor que el ruido de corto alcance punto a punto "
             f"({noise[-1]['pp_sigma_mm']:.1f} / {noise[+1]['pp_sigma_mm']:.1f} mm): desalineaciones residuales entre escaneos.</li></ul>")
    H.append(f"<img src='{rel['NOISE']}' alt='Ruido y tolerancia'>")
    # ------------------------------------------------ 5. planos
    H.append("<h2 class='pb'>5. Planos de pared, plano central e ideal</h2>")
    H.append("<table><tr><th>Pared</th><th>Plano (marco final) X = a + b·Y + c·(Z−z₀)</th><th>Inclinación vs vertical</th>"
             "<th>Guiñada</th><th>σ robusta</th><th>Inliers</th><th>Desfase vs ideal (a media longitud)</th><th>Zonas de cara lisa usadas</th></tr>")
    for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
        pf = geo["planes_final"][side]
        zones = ", ".join(f"{a:.2f}–{b:.2f}" for a, b in (pf.get("face_zones") or []))
        H.append(f"<tr><td>{nm}</td><td>a={pf['a']:.4f}, b={pf['b']:.2e}, c={pf['c']:.2e}, z₀={pf['z_ref']:.2f}</td>"
                 f"<td>{pf['tilt_from_vertical_deg']:.4f}°</td><td>{pf['yaw_deg']:.5f}°</td><td>{pf['sigma']*1000:.1f} mm</td>"
                 f"<td>{pf['n_inl']:,}/{pf['n']:,}</td><td>{pf['offset_from_ideal_mid_mm']:.1f} mm (+ = hacia el interior)</td><td>{zones}</td></tr>")
    H.append("</table>")
    H.append(f"<p>El plano de cada pared se ajusta solo con la <b>cara de concreto lisa</b>: elevaciones donde la superficie "
             "dominante está a menos de 5 cm de la cara seguida (las bandas de defensa, el rebaje bajo la coronación y los "
             "elementos en la línea de agua quedan fuera), con RANSAC + IRLS de Tukey (las protuberancias reciben peso nulo). "
             f"Plano central: vertical, bisectriz en planta de los dos planos. Planos ideales verticales a ±{P.ideal_width/2:.3f} m "
             f"(separación exacta {P.ideal_width:.3f} m, verificada en coordenadas originales). Ancho entre planos de pared "
             f"ajustados a media longitud: <b>{geo['width_fit_mid']:.4f} m</b>. Las defensas NO forman parte del modelo ideal "
             + ("del paramento y en este análisis se omiten (solo concreto).</p>" if conc else
                "del paramento: se modelan aparte como referencia (posición mediana medida) en "
                "<code>fender_reference_fixed.stl</code> y en el GLB comparativo.</p>"))
    # ------------------------------------------------ 6. defensas
    H.append("<h2 class='pb'>6. " + ("Elementos omitidos: sistema de defensas y elementos adosados (no son concreto)"
                                      if conc else "Sistema de defensas y elementos asociados") + "</h2>")
    if conc:
        _concrete_section(H, PR, P, G)
    if FS:
        H.append("<p>Identificación con los propios datos (sin dimensiones de diseño). Sobre la rejilla (Y,Z) de cada pared se "
                 "toman las celdas que sobresalen (d &gt; tolerancia y relieve sobre la base &gt; tolerancia) y se separan por forma: "
                 "<b>bandas horizontales</b> (perfil de ocupación por fila en bloques de 2 m; espesor ≤ 1.2 m; relieve ≥ 100 mm), "
                 "<b>elementos verticales esbeltos</b> (≥ 1 m de alto, ≤ 0.4 m de ancho, relieve ≥ 50 mm) y el resto "
                 "(irregularidades). Las bandas se agrupan en líneas (misma cota ±0.15 m y relieve similar) y se clasifican:</p><ul>"
                 "<li><b>DEFENSA FIJA</b>: cota estable, la cara se ve bajo ella y hay una línea equivalente en la pared opuesta "
                 f"(cotas comparadas corrigiendo el desfase vertical entre cadenas {FS.get('dz_lr_used_m', 0)*1000:+.0f} mm).</li>"
                 "<li><b>LÍNEA DE AGUA</b> (probable defensa o elemento flotante): bajo su borde inferior no hay cara observada "
                 "(límite inferior de datos = superficie del agua) o su cota varía con Y; o, sin contraparte, con la misma sección "
                 "(relieve) que esas líneas.</li><li><b>ELEMENTO HORIZONTAL</b>: resto de bandas (tipo por confirmar).</li></ul>"
                 "<p>Son <b>interpretaciones (c)</b>: la función real y las dimensiones de diseño deben confirmarse. "
                 "{{tipo, espesor y cotas de diseño de las defensas · Ingeniería/Mantenimiento ACP}}</p>")
        H.append("<table><tr><th>Línea</th><th>Pared</th><th>Elemento</th><th>Z (m)</th><th>Relieve mediano / p95</th>"
                 "<th>Intrusión mediana</th><th>Longitud con elemento</th><th>Piezas</th><th>Huecos ≥ 0.5 m</th><th>Motivo</th></tr>")
        for side, nm in ((-1, "Izq."), (+1, "Der.")):
            for ln in FS[side]["lines"]:
                if not ln["long"]:
                    continue
                H.append(f"<tr><td>{ln['ID']}</td><td>{nm}</td><td>{_e(ln['element'])}</td><td>{ln['Z_lo']:.2f}–{ln['Z_hi']:.2f}</td>"
                         f"<td>{ln['R_med']*1000:.0f} / {ln['R_p95']*1000:.0f} mm</td><td>{ln['D_med']*1000:.0f} mm</td>"
                         f"<td>{ln['length_m']:.1f} m ({ln['coverage']*100:.0f} %)</td><td>{ln['n_pieces']}</td>"
                         f"<td>{len(ln.get('gaps', [])) if ln['cls'] != 2 else '—'}</td><td class='mut'>{_e('; '.join(ln.get('why', []))[:260])}</td></tr>")
        H.append("</table>")
        anoms = [(s, l_, a_) for s in (-1, +1) for l_ in FS[s]["lines"] for a_ in l_.get("anomalies", [])]
        if anoms:
            H.append("<h3>Anomalías de la defensa fija (para inspección)</h3><p>Tramos donde el frente de la defensa fija "
                     "<b>sobresale</b> más de 150 mm sobre su relieve típico (posible panel o extremo desplazado, accesorio u "
                     "objeto adosado) o queda <b>retraído</b> más de 100 mm en al menos 0.5 m (posible desgaste o panel "
                     "dañado). Lista completa en <a href='" + fdir + "FENDER_ANOMALIES.csv'>FENDER_ANOMALIES.csv</a>.</p>")
            H.append("<table><tr><th>Línea</th><th>Pared</th><th>Tipo</th><th>Y (m)</th><th>Estación</th><th>Z</th>"
                     "<th>Relieve extremo</th><th>Δ vs típico</th><th>Longitud</th></tr>")
            for s, l_, a_ in sorted(anoms, key=lambda t: -abs(t[2]["dR_mm"]))[:25]:
                H.append(f"<tr><td>{l_['ID']}</td><td>{'Izq.' if s == -1 else 'Der.'}</td><td>{a_['kind'].lower()}</td>"
                         f"<td>{a_['Y0']:.2f}–{a_['Y1']:.2f}</td><td>{fmt_station(a_['Y_at'], P.station_origin, 3)}</td>"
                         f"<td>{a_['Z_at']:.2f}</td><td>{a_['R_extreme']*1000:.0f} mm</td><td><b>{a_['dR_mm']:+.0f} mm</b></td>"
                         f"<td>{a_['length_m']:.2f} m</td></tr>")
            H.append("</table>")
        nshort = sum(1 for s in (-1, +1) for l_ in FS[s]["lines"] if not l_["long"])
        H.append(f"<p class='mut'>Se listan las líneas con ≥ 10 m de elemento; otras {nshort} líneas cortas (fragmentos) están en "
                 f"<a href='{fdir}FENDER_SYSTEM.csv'>FENDER_SYSTEM.csv</a>. Huecos en "
                 f"<a href='{fdir}FENDER_GAPS.csv'>FENDER_GAPS.csv</a>; elementos verticales en "
                 f"<a href='{fdir}VERTICAL_ELEMENTS.csv'>VERTICAL_ELEMENTS.csv</a>; libro "
                 f"<a href='{fdir}FENDER_SYSTEM.xlsx'>FENDER_SYSTEM.xlsx</a>.</p>")
        for k in ("FENDER_LEFT", "FENDER_RIGHT"):
            H.append(f"<img src='{rel[k]}' alt='{k}'>")
    else:
        H.append("<p>No se ejecutó la identificación del sistema de defensas.</p>")
    # ------------------------------------------------ 7. desviaciones
    H.append("<h2 class='pb'>7. Desviaciones respecto del plano ideal</h2>")
    H.append("<p>Área por clase (mediana de cada celda de rejilla; + = hacia el interior). La precisión por punto no permite "
             "clasificar individualmente desviaciones menores que la tolerancia local; las clases pequeñas se reportan como "
             "áreas (promedio de varios puntos por celda). " + ("Solo celdas de CONCRETO: las cubiertas por elementos omitidos "
             "quedan NO DATA (la cara no es visible y no se inventa).</p>" if conc else
             "Las clases altas (+250 mm o más) corresponden sobre todo al sistema de defensas.</p>"))
    if reg.get("applied"):
        H.append("<div class='box warn'><b>Interpretación prudente de la desviación de gran escala.</b> Ondulaciones de algunos "
                 "centímetros a lo largo de decenas de metros son comparables a la incertidumbre residual del registro.</div>")
    H.append("<table><tr><th>Clase (mm)</th><th>Izquierda área m² (%)</th><th>Derecha área m² (%)</th>"
             "<th>Izquierda puntos (%)</th><th>Derecha puntos (%)</th></tr>")
    cl, cr = ctx["classes"][-1]["classes"], ctx["classes"][+1]["classes"]
    for a, b in zip(cl, cr):
        H.append(f"<tr><td>{_e(a['label'])}</td><td>{a['area_m2']:,.2f} ({a['pct']:.1f} %)</td><td>{b['area_m2']:,.2f} ({b['pct']:.1f} %)</td>"
                 f"<td>{a['points']:,} ({a['points_pct']:.1f} %)</td><td>{b['points']:,} ({b['points_pct']:.1f} %)</td></tr>")
    H.append("</table>")
    for k in ("DEV_CLASSES", "DEV_LEFT", "DEV_RIGHT"):
        H.append(f"<img src='{rel[k]}' alt='{k}'>")
    # ------------------------------------------------ 8. protuberancias
    H.append("<h2 class='pb'>8. Inventario de protuberancias</h2>")
    H.append("<p><b>Definición:</b> distancia perpendicular firmada al plano ideal (d &gt; 0 = invasión). "
             "<b>Saliente local</b>: puntos con d &gt; tolerancia y relieve (d − base de la pared) &gt; tolerancia; "
             "<b>invasión de paramento</b>: tramos donde la propia superficie base está dentro del plano ideal más que la "
             f"tolerancia. Cada clase de elemento se segmenta por separado; dentro de cada clase dos salientes se separan si el "
             f"collado entre ellos desciende al menos max(tolerancia, {P.split_ratio*100:.0f} % del menor). Todas las piezas "
             "(también las del sistema de defensas) tienen ID, coordenadas e intrusión; la columna <code>Element</code> las "
             f"distingue. Detalle: <a href='{rel['PROT_CSV']}'>PROTRUSIONS_MASTER.csv</a> / <a href='{rel['PROT_XLSX']}'>.xlsx</a>; "
             + ("" if getattr(P, "sweep", False) else
                "por tramo: <a href='../03_PROTUBERANCIAS/PROTRUSIONS_LONG_BY_SEGMENT.csv'>PROTRUSIONS_LONG_BY_SEGMENT.csv</a>; ")
             + "cúmulos desconectados: <a href='../03_PROTUBERANCIAS/DETACHED_CLUSTERS.csv'>DETACHED_CLUSTERS.csv</a>.</p>")
    if conc:
        H.append("<p><b>Solo concreto:</b> la detección se repitió con los puntos de concreto (sin defensas ni elementos "
                 "adosados) y las protuberancias se numeraron de nuevo (L-P…/R-P… por Y creciente). La columna "
                 "<code>Full_Inventory_ID</code> da el ID de la misma zona en el inventario completo (con defensas) para "
                 "trazabilidad.</p>")
        H.append("<table><tr><th></th><th>Salientes</th><th>Paramento</th><th>HIGH</th><th>MEDIUM</th><th>LOW</th>"
                 "<th>Elementos omitidos (piezas)</th><th>Cúmulos (aparte)</th></tr>")
        for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
            pp = PR[side]["prots"]
            H.append(f"<tr><td>{nm}</td><td>{sum(p['kind']=='SALIENTE' for p in pp):,}</td><td>{sum(p['kind']=='PARAMENTO' for p in pp)}</td>"
                     f"<td>{sum(p['confidence']=='HIGH' for p in pp):,}</td><td>{sum(p['confidence']=='MEDIUM' for p in pp):,}</td>"
                     f"<td>{sum(p['confidence']=='LOW' for p in pp):,}</td><td>{len(PR[side].get('omitted', [])):,}</td>"
                     f"<td>{len(PR[side]['clusters'])}</td></tr>")
    else:
      H.append("<table><tr><th></th><th>Salientes</th><th>Paramento</th><th>Defensa fija</th><th>Línea de agua</th>"
             "<th>Elem. vertical</th><th>Elem. horizontal</th><th>HIGH</th><th>MEDIUM</th><th>LOW</th><th>Cúmulos (aparte)</th></tr>")
    for side, nm in (() if conc else ((-1, "Izquierda"), (+1, "Derecha"))):
        pp = PR[side]["prots"]
        cnt = lambda el: sum(p.get("element") == el for p in pp)  # noqa: E731
        H.append(f"<tr><td>{nm}</td><td>{cnt('SALIENTE')}</td><td>{sum(p['kind']=='PARAMENTO' for p in pp)}</td>"
                 f"<td>{cnt('DEFENSA FIJA')}</td><td>{cnt('LÍNEA DE AGUA')}</td><td>{cnt('ELEMENTO VERTICAL')}</td>"
                 f"<td>{cnt('ELEMENTO HORIZONTAL')}</td><td>{sum(p['confidence']=='HIGH' for p in pp)}</td>"
                 f"<td>{sum(p['confidence']=='MEDIUM' for p in pp)}</td><td>{sum(p['confidence']=='LOW' for p in pp)}</td>"
                 f"<td>{len(PR[side]['clusters'])}</td></tr>")
    H.append("</table>")

    def prot_table(title, sel, n):
        H.append(f"<h3>{_e(title)}</h3><table><tr><th>ID</th><th>Elemento</th><th>Conf.</th><th>Estación</th><th>Y ini–fin</th>"
                 "<th>Z mín–máx</th><th>Máx. (X, Y, Z)</th><th>Intrusión máx.</th><th>Relieve</th><th>Puntos</th><th>Notas</th></tr>")
        for p in sorted(sel, key=lambda p: -p["dev_max"])[:n]:
            H.append(f"<tr><td>{p['ID']}</td><td>{_e(p.get('element', p['kind']).lower())}</td><td>{p['confidence']}</td><td>{p['Station']}</td>"
                     f"<td>{p['Y_start']:.2f}–{p['Y_end']:.2f}</td><td>{p['Z_min']:.2f}–{p['Z_max']:.2f}</td>"
                     f"<td>{p['max_X']:.3f}, {p['max_Y']:.3f}, {p['max_Z']:.3f}</td><td><b>{p['dev_max']:.3f} m</b></td>"
                     f"<td>{p['relief_max']*1000:.0f} mm</td><td>{p['n_points']:,}</td><td class='mut'>{_e(p.get('notes',''))}</td></tr>")
        H.append("</table>")
    if conc:
        for side, nm in ((-1, "izquierda"), (+1, "derecha")):
            prot_table(f"Las 25 mayores protuberancias del concreto — pared {nm}", PR[side]["prots"], 25)
    else:
        prot_table("Las 30 mayores irregularidades (salientes y paramento, sin el sistema de defensas)",
                   [p for p in allp if _is_irregular(p)], 30)
        prot_table("Las 12 mayores intrusiones del sistema de defensas", [p for p in allp if not _is_irregular(p)], 12)
    for k in ("PROT_LEFT", "PROT_RIGHT"):
        H.append(f"<img src='{rel[k]}' alt='{k}'>")
    # ------------------------------------------------ 9. luz libre
    H.append("<h2 class='pb'>9. Luz libre entre paredes</h2>")
    H.append("<p>W(Y,Z) = X<sub>der</sub>(Y,Z) − X<sub>izq</sub>(Y,Z) = 55 − d<sub>izq,máx</sub> − d<sub>der,máx</sub>, celda a celda "
             f"({ctx['cell']*100:.1f} cm) con el punto medido más intrusivo de cada pared en la misma Y y Z; sin datos en una pared = "
             "NO DATA. " + ("En este análisis <b>solo intervienen las caras de concreto</b> (defensas y elementos adosados omitidos):</p>"
             if conc else "Se entregan tres variantes que <b>toman en cuenta el sistema de defensas</b>:</p>"))
    H.append("<table><tr><th>Variante</th><th>W mínimo</th><th>Estación / Y / Z</th><th>Responsables (izq. · der.)</th><th>Reducción vs 55 m</th></tr>")
    var_rows = ((("W", "Entre paramentos de concreto — mínimo enfrentado (misma Y y Z)", g),) if conc else
                (("W", "Operable — todos los elementos observados (principal)", g),
                 ("W_fixed", "Sin elementos en la línea de agua (defensas fijas incluidas)", gv.get("W_fixed", {})),
                 ("W_conc", "Entre paramentos de concreto (sin sistema de defensas)", gv.get("W_conc", {}))))
    for v, lab, x in var_rows:
        if x.get("status") == "OK":
            H.append(f"<tr><td>{_e(lab)}</td><td><b>{x['W_min']:.3f} m</b></td><td>{x['Station']} / {x['Y']:.3f} / {x['Z']:.3f}</td>"
                     f"<td>{_e(x['left_id'] or 'cara')} [{_e(x.get('left_element', ''))}] {x['dL']*1000:.1f} mm · "
                     f"{_e(x['right_id'] or 'cara')} [{_e(x.get('right_element', ''))}] {x['dR']*1000:.1f} mm</td>"
                     f"<td>{x['reduction_mm']:.1f} mm</td></tr>")
        else:
            H.append(f"<tr><td>{_e(lab)}</td><td>NO DATA</td><td></td><td></td><td></td></tr>")
    bw = CL.get("base_width") or {}
    if bw.get("status") == "OK":
        H.append(f"<tr><td>Entre superficies base de los paramentos (cara de concreto modelada a escala ≥ 1 m; no depende de "
                 f"la clasificación de elementos)</td><td><b>{bw['W_min']:.3f} m</b></td><td>{bw['Station']} / {bw['Y']:.3f} / "
                 f"{bw['Z']:.3f}</td><td>base izq. {bw['dL']*1000:.1f} mm · base der. {bw['dR']*1000:.1f} mm</td>"
                 f"<td>{(P.ideal_width - bw['W_min'])*1000:.1f} mm (mediana del ancho {bw['W_p50']:.3f} m)</td></tr>")
    H.append("</table>")
    if g.get("status") == "OK":
        H.append("<table><tr><th>Control</th><th>Valor</th></tr>")
        for a, b in (("X pared izquierda / derecha en el mínimo " + ("enfrentado" if conc else "operable"), f"{g['X_left']:.3f} / {g['X_right']:.3f} m"),
                     ("Validación RAW local (5×5 celdas)", _n(g.get("W_raw_local_min"), 3, " m")),
                     ("Mínimo RAW global (incluye cúmulos/aislados)",
                      f"{g['raw_global']['W']:.3f} m en {g['raw_global']['Station']} — izq.: {g['raw_global']['cause_left']}; der.: {g['raw_global']['cause_right']}" if g.get("raw_global") else "—"),
                     ("Envolvente complementaria (todo el tramo)", _n(CL['env'].get('W_env_min'), 3, " m") + (f" a Z {CL['env']['Z']:.2f}" if CL['env'].get('status') == 'OK' else "")),
                     ("Incertidumbre adicional por registro (σ amarre)", f"± {g['uncertainty_registration_m']*1000:.1f} mm" if reg.get("applied") else "sin corrección de registro")):
            H.append(f"<tr><td>{_e(a)}</td><td>{_e(b)}</td></tr>")
        H.append("</table>")
    SWc = CL.get("sweep") or {}
    if getattr(P, "sweep", False) and SWc:
        H.append("<h3>BARRIDO COMPLETO: toda la recámara como un solo bloque</h3>"
                 "<p>Además del mínimo enfrentado (misma Y y Z), se calcula la <b>luz de barrido</b> de todo el bloque: para "
                 "cada franja de cota Z, la envolvente de cada pared es el punto medido más intrusivo a <b>cualquier Y</b> del "
                 "tramo completo, y W<sub>barrido</sub>(Z) = 55 − máx<sub>Y</sub> d<sub>izq</sub>(Z) − máx<sub>Y</sub> "
                 "d<sub>der</sub>(Z). Es el ancho que limita a un cuerpo rígido que recorre toda la recámara a esa cota; los "
                 "máximos de cada pared pueden estar en Y distintas (se indican). Detalle por cota en "
                 f"<a href='{rel.get('SWEEP_CSV', '#')}'>BARRIDO_POR_COTA.csv</a>; fila del bloque en "
                 f"<a href='{rel.get('CLR_CSV', '#')}'>CLEARANCE_BARRIDO_COMPLETO.csv</a>.</p>")
        H.append("<table><tr><th>Variante</th><th>Luz de barrido mínima</th><th>Cota Z</th><th>Máximo izquierdo (ID, elemento, d, Y)</th>"
                 "<th>Máximo derecho (ID, elemento, d, Y)</th><th>Mínimo enfrentado del bloque</th><th>Ancho medio</th></tr>")
        for v, lab in ((("W", "Entre paramentos de concreto (sin defensas)"),) if conc else
                       (("W", "Operable — todos los elementos"), ("W_fixed", "Sin elementos en la línea de agua"),
                        ("W_conc", "Entre paramentos de concreto"))):
            m_ = SWc.get("variants", {}).get(v, {}).get("min", {})
            if m_.get("status") != "OK":
                H.append(f"<tr><td>{_e(lab)}</td><td>NO DATA</td><td></td><td></td><td></td><td></td><td></td></tr>")
                continue
            H.append(f"<tr><td>{_e(lab)}</td><td><b>{m_['W_env_min']:.3f} m</b> ({m_['reduction_mm']:.1f} mm)</td>"
                     f"<td>{m_['Z_row']:.3f}</td>"
                     f"<td>{_e(m_['left_id'] or 'cara')} [{_e(m_['left_element'])}] {m_['dL']*1000:.1f} mm · Y {m_['Y_left']:.3f} "
                     f"({_e(m_['Station_left'])})</td>"
                     f"<td>{_e(m_['right_id'] or 'cara')} [{_e(m_['right_element'])}] {m_['dR']*1000:.1f} mm · Y {m_['Y_right']:.3f} "
                     f"({_e(m_['Station_right'])})</td>"
                     f"<td>{_n(m_.get('W_face_min'))} (Z {_n(m_.get('Z_face_min'), 2)}, Y {_n(m_.get('Y_face_min'), 2)})</td>"
                     f"<td>{_n(m_.get('W_mean_block'))}</td></tr>")
        H.append("</table>")
        if conc:
            nt_ = sweep_definer_note(PR, CL, P)
            if nt_:
                H.append(f"<div class='box warn'><b>Interpretación del mínimo.</b> {_e(nt_)}</div>")
        mo = SWc.get("variants", {}).get("W", {}).get("min", {})
        rm = (SWc.get("raw") or {}).get("min")
        ctl = []
        if mo.get("sensitivity_dz"):
            s_ = mo["sensitivity_dz"]
            ctl.append(("Sensibilidad al desfase vertical entre cadenas (pared derecha desplazada "
                        f"{-s_['dz_m']*1000:+.0f} mm en Z)", f"luz de barrido {'entre paramentos' if conc else 'operable'} {s_['W_env_min']:.3f} m a Z {s_['Z_row']:.3f} m"))
        if rm:
            ctl.append(("Luz de barrido con la nube RAW (incluye aislados y cúmulos)", f"{rm['W_env_min']:.3f} m a Z {rm['Z_row']:.3f} m"))
        if ctl:
            H.append("<table><tr><th>Control del barrido</th><th>Valor</th></tr>" +
                     "".join(f"<tr><td>{_e(a)}</td><td>{_e(b)}</td></tr>" for a, b in ctl) + "</table>")
        from .sweep import envelope_groups
        for side, nm in ((-1, "izquierda"), (+1, "derecha")):
            gg = envelope_groups(SWc["variants"]["W"], side)
            pts = PR[side]["pts"]
            H.append(f"<h3>Protuberancias que definen la envolvente de barrido — pared {nm} ({len(gg)}; 15 mayores)</h3>"
                     "<table><tr><th>ID</th><th>Elemento</th><th>Intrusión en la envolvente</th><th>Y del máximo</th>"
                     "<th>Estación</th><th>Z</th><th>Franjas de cota que define</th></tr>")
            for g_ in gg[:15]:
                yj, zj = float(pts["Y"][g_["j"]]), float(pts["Z"][g_["j"]])
                H.append(f"<tr><td>{g_['ID']}</td><td>{_e(g_['element'].lower())}</td><td><b>{g_['d']:.3f} m</b></td>"
                         f"<td>{yj:.3f}</td><td>{fmt_station(yj, P.station_origin, 3)}</td><td>{zj:.3f}</td><td>{g_['n_rows']}</td></tr>")
            H.append("</table>")
    H.append(f"<img src='{rel['CLR_SEG']}' alt='Ancho por tramos o barrido'><img src='{rel['CLR_MAP']}' alt='Mapa de ancho'>")
    H.append(("<h3>Tabla del bloque completo (un solo tramo: toda la recámara)</h3>" if getattr(P, "sweep", False) else
              "<h3>Tabla por tramos de 5 m</h3>") +
             "<table><tr><th>Tramo</th><th>Estaciones</th><th>W prom.</th><th>W mín. " + ("entre paramentos" if conc else "operable") + "</th>"
             "<th>Y / Z del mínimo</th><th>Izq. (ID, elemento, d)</th><th>Der. (ID, elemento, d)</th>"
             + ("" if conc else "<th>W mín. sin línea de agua</th><th>W mín. paramentos</th>")
             + "<th>Cobertura</th><th>Estado</th><th>Sección crítica</th></tr>")
    for r_ in CL["rows"]:
        crit = r_.get("Critical_Section_File") or ""
        link = f"<a href='{rel['SEC_DIR']}/{crit}'>{crit}</a>" if crit else ""
        H.append(f"<tr><td>{r_['Segment_ID']}</td><td>{r_['Station_Start']}–{r_['Station_End']}</td><td>{_n(r_.get('Average_Clear_Width'))}</td>"
                 f"<td><b>{_n(r_.get('Minimum_Clear_Width'))}</b></td>"
                 f"<td>{_n(r_.get('Minimum_Clearance_Y'), 2)} / {_n(r_.get('Minimum_Clearance_Z'), 2)}</td>"
                 f"<td>{_e(r_.get('Left_Protrusion_ID') or '—')} {_e((r_.get('Left_Element') or '').lower())} {_n(r_.get('Left_Intrusion'))}</td>"
                 f"<td>{_e(r_.get('Right_Protrusion_ID') or '—')} {_e((r_.get('Right_Element') or '').lower())} {_n(r_.get('Right_Intrusion'))}</td>"
                 + ("" if conc else f"<td>{_n(r_.get('Minimum_Clear_Width_FixedFenders'))}</td><td>{_n(r_.get('Minimum_Clear_Width_Concrete'))}</td>") +
                 f"<td>{_n(r_.get('Coverage_pct'), 1, ' %')}</td><td>{_e(r_.get('Status'))}</td><td>{link}</td></tr>")
    H.append("</table>")
    # ------------------------------------------------ 10. secciones
    if getattr(P, "sweep", False):
        H.append("<h2 class='pb'>10. Sección de barrido completo y secciones críticas</h2>")
        H.append("<p>Por solicitud, en lugar de secciones cada 5 m se entrega <b>una sección de barrido completo</b>: todos "
                 + ("los puntos de CONCRETO filtrados del tramo" if conc else "los puntos de pared filtrados del tramo") + " (0+000 al final) proyectados sobre el plano X–Z, con la envolvente "
                 "real de cada pared (punto más intrusivo a cualquier Y por franja de cota), la cara típica, los planos ideales, "
                 "el plano central, la cota de 55.000 m, la luz de barrido mínima y el mínimo enfrentado. Cada protuberancia "
                 "rotulada indica su Y. Las versiones ampliadas por pared rotulan todas las protuberancias que definen la "
                 f"envolvente. Se conservan las secciones críticas (ventana ±{ctx['half']:.2f} m) en las Y exactas de los "
                 f"máximos y mínimos. Carpeta <code>{_e(rel['SEC_DIR'].replace('../', ''))}</code>; índice en "
                 "<code>SECTIONS_INDEX.csv</code>.</p>")
        if rel.get("SWEEP_SEC"):
            H.append(f"<img src='{rel['SWEEP_SEC']}' alt='Sección de barrido completo'>")
        for k in ("SWEEP_ZOOM_L", "SWEEP_ZOOM_R"):
            if rel.get(k):
                H.append(f"<p><a href='{rel[k]}'>{_e(rel[k].split('/')[-1])}</a></p>")
    else:
        H.append("<h2 class='pb'>10. Secciones transversales</h2>")
        H.append(f"<p>Secciones cada {P.station_spacing:g} m (ventana ±{ctx['half']:.2f} m, elegida por densidad; parámetro "
                 f"<code>--slice-thickness</code>) y secciones críticas adicionales (mínimos globales de cada variante, máximos por "
                 "pared y por tipo de elemento, mayores irregularidades, mínimos de cada tramo y mínimo RAW). Carpeta "
                 "<code>02_SECCIONES_5M</code>; índice en <code>SECTIONS_INDEX.csv</code>.</p>")
    H.append(f"<img src='{rel['SEC_EXAMPLE']}' alt='Sección del mínimo global'>")
    H.append("<table><tr><th>Archivo</th><th>Tipo</th><th>Estación</th><th>Pts izq./der.</th><th>Protuberancias izq./der.</th><th>W mín sección</th><th>Motivo / estado</th></tr>")
    for s in ctx["sections_idx"]:
        zfs = s.get("zoom_files") or ([s["zoom"]] if s.get("zoom") else [])
        zl = "".join(" · <a href='" + rel['SEC_DIR'] + "/" + z_ + "'>ampliada</a>" for z_ in zfs)
        H.append(f"<tr><td><a href='{rel['SEC_DIR']}/{s['file']}'>{s['file']}</a>{zl}</td>"
                 f"<td>{s['kind']}</td><td>{s['station']}</td><td>{s['n_left']:,} / {s['n_right']:,}</td>"
                 f"<td>{s['n_prot_left']} / {s['n_prot_right']}</td><td>{_n(s.get('W_min_section'))}</td><td class='mut'>{_e(s.get('why') or s['status'])}</td></tr>")
    H.append("</table>")
    # ------------------------------------------------ 11. modelos
    H.append("<h2 class='pb'>11. Modelos 3D y visor</h2><table><tr><th>Archivo</th><th>Contenido</th><th>Tamaño</th></tr>")
    for f_, d_, sz in ctx["model_files"]:
        H.append(f"<tr><td><a href='{rel['M3D_DIR']}/{f_}'>{f_}</a></td><td>{_e(d_)}</td><td>{sz}</td></tr>")
    H.append("</table>")
    for k in ("VAL3D_MIN", "VAL3D_OVERVIEW"):
        if k in rel:
            H.append(f"<img src='{rel[k]}' alt='{k}'>")
    # ------------------------------------------------ 12. QC
    H.append("<h2 class='pb'>12. Control de calidad y verificación de archivos</h2><table><tr><th>Verificación</th><th>Estado</th><th>Detalle</th></tr>")
    for a, b, c in ctx["qc"]:
        H.append(f"<tr><td>{_e(a)}</td><td class='st-{b}'>{b}</td><td>{_e(c)}</td></tr>")
    H.append("</table><h3>Criterios de aceptación (sección 43)</h3><table><tr><th>Criterio</th><th>Cumple</th><th>Nota</th></tr>")
    for a, ok, note in ctx["acceptance"]:
        H.append(f"<tr><td>{_e(a)}</td><td class='st-{'OK' if ok else 'FALLA'}'>{'SÍ' if ok else 'NO'}</td><td class='mut'>{_e(note)}</td></tr>")
    H.append("</table>")
    ver = ctx.get("verification")
    if ver:
        nok = sum(r_["Estado"] == "OK" for r_ in ver)
        bad = [r_ for r_ in ver if r_["Estado"] != "OK"]
        H.append(f"<h3>Verificación de apertura de archivos</h3><p>Cada archivo de resultados se abrió con un lector independiente "
                 f"del que lo escribió (imágenes, CSV, XLSX, JSON, NPY/NPZ, PLY, STL, OBJ, GLB, HTML con captura en navegador, PDF): "
                 f"<b>{nok} de {len(ver)}</b> correctos" + (f"; observaciones en {len(bad)}" if bad else "") +
                 ". Detalle en <a href='VERIFICACION_ARCHIVOS.csv'>VERIFICACION_ARCHIVOS.csv</a> (este reporte y su PDF se "
                 "verifican después de generarse).</p>")
        if bad:
            H.append("<table><tr><th>Archivo</th><th>Estado</th><th>Detalle</th></tr>")
            for r_ in bad[:40]:
                H.append(f"<tr><td>{_e(r_['Archivo'])}</td><td class='st-{r_['Estado']}'>{r_['Estado']}</td><td>{_e(r_['Detalle'])}</td></tr>")
            H.append("</table>")
    # ------------------------------------------------ 13. limitaciones
    H.append("<h2>13. Limitaciones y datos por confirmar</h2><ul>"
             "<li>Solo se midió la parte de las paredes sobre la lámina de agua de cada escaneo: protuberancias bajo el agua, "
             "el fondo y la luz libre a esas cotas son NO DATA. Detrás de las defensas la cara de concreto no es visible.</li>"
             + ("<li><b>Solo concreto</b>: la separación entre concreto y elementos adosados es geométrica (relieve, forma y "
                "vecindad con las defensas). Un saliente real del concreto pegado a una defensa o con relieve propio de los "
                "elementos (≥ 150 mm) se habría omitido; todos los omitidos se listan con ubicación en "
                "03_PROTUBERANCIAS/ELEMENTOS_OMITIDOS_DEFENSAS para revisión.</li>" if conc else "")
             +
             "<li>La clasificación del sistema de defensas es geométrica: tipo, material, espesor de diseño y si los elementos "
             "en la línea de agua son defensas flotantes deben confirmarse. "
             "{{tipo y espesor de diseño de las defensas · Ingeniería/Mantenimiento ACP}}</li>"
             + ("<li>Desfase vertical entre cadenas de estaciones (§3): las cotas Z de las dos paredes no son directamente "
                "comparables al centímetro. {{control vertical / datum · Topografía ACP}}</li>"
                if zc.get("evaluated") and zc.get("status") != "CONSISTENTE" else "")
             + "<li>La posición lateral absoluta de la recámara respecto del eje de diseño no es observable con estos datos: el "
             "plano ideal es de mejor ajuste. {{coordenadas de diseño del eje de la recámara · Ingeniería ACP}}</li>"
             "<li>Estación 0+000 local. {{estación oficial de referencia · Ingeniería ACP}}</li>"
             "<li>La convención izquierda/derecha sigue el croquis (S arriba): +Y hacia el sur. "
             "{{convención izquierda/derecha y sentido del estacionamiento · Ingeniería/Topografía ACP}}</li>"
             "<li>Los cúmulos desconectados pueden ser ruido, objetos ajenos o elementos delgados vistos de punta: se "
             "reportan aparte y deben verificarse si resultan críticos.</li></ul>")
    # ------------------------------------------------ 14. método
    H.append("<h2>14. Método, parámetros y reproducibilidad</h2>")
    H.append(f"<pre>{_e(ctx['cmdline'])}\n\nParámetros: {_e(ctx['params'])}\n\nHuella del archivo: {_e(val['file']['sha256_head_tail_16MB'])} "
             f"({val['file']['size_bytes']:,} bytes)\nLibrerías: {_e(ctx['libs'])}</pre>")
    H.append(f"<p class='mut'>{_e(DISCLAIMER)}</p><p><b>{_e(AI)}</b></p></body></html>")
    return "\n".join(H)


def _concrete_section(H, PR, P, G):
    """§6 en modo solo concreto: qué se omitió, con qué reglas y dónde está el detalle."""
    CO = PR.get("concrete_only") or {}
    H.append("<p>Se separó, punto por punto, la cara de concreto de todo lo adosado a ella:</p><ol>"
             "<li><b>Sistema de defensas</b> (identificado abajo): se omiten todos los puntos de sus piezas y, en sus celdas "
             f"(con una franja de {CO.get('margin_m', 0.05)*100:.0f} cm), todo punto sobre la tolerancia; en esas celdas solo queda "
             "la cara visible.</li>"
             "<li><b>Elementos adosados</b> que el sistema de defensas no recogió completos (tramos de guías o escaleras "
             "interrumpidos por las defensas, sus anclajes sobre la defensa fija, fragmentos y herrajes en los bordes): sobre el "
             f"relieve restante, núcleos con relieve ≥ {CO.get('r_att_m', 0.1)*1000:.0f} mm verticales y esbeltos, con relieve ≥ "
             f"{CO.get('r_big_m', 0.15)*1000:.0f} mm o a ≤ 0.30 m de las defensas; fragmentos de alto relieve junto a ellos; y "
             f"bordes o herrajes con relieve ≥ {CO.get('r_lo_m', 0.05)*1000:.0f} mm conectados (≤ 0.30 m) o alineados en Y con un "
             "elemento vertical.</li>"
             "<li>Con los puntos de concreto se recalcularon la rejilla, la superficie base y la detección de protuberancias. "
             "Las celdas donde solo había elemento quedan NO DATA (cara cubierta, no visible).</li></ol>")
    H.append("<table><tr><th>Pared</th><th>Puntos omitidos (defensas / adosados)</th><th>Piezas del inventario completo omitidas</th>"
             "<th>Elementos adosados (por motivo)</th><th>Celdas con la cara cubierta</th><th>Componentes de alto relieve conservados</th></tr>")
    for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
        c = CO.get(side, {})
        H.append(f"<tr><td>{nm}</td><td>{c.get('omitted_points', 0):,} ({c.get('omitted_points_fender_system', 0):,} / "
                 f"{c.get('omitted_points_attachments', 0):,})</td><td>{c.get('omitted_pieces', 0):,}: "
                 + _e(", ".join(f"{k.lower()} {v}" for k, v in sorted((c.get('omitted_by_element') or {}).items()))) + "</td>"
                 f"<td>{c.get('attachment_components', 0)}: " + _e(", ".join(f"{k} {v}" for k, v in (c.get('attachment_by_reason') or {}).items()))
                 + f"</td><td>{c.get('cells_hidden_by_elements', 0):,}</td><td>{c.get('kept_high_relief_components', 0)}</td></tr>")
    H.append("</table>")
    hl = (CO.get(-1) or {}).get("relief_hist") or []
    hr = (CO.get(1) or {}).get("relief_hist") or []
    if hl and hr:
        H.append("<h3>Distribución del relieve fuera de las defensas (celdas de 2.5 cm; justifica los umbrales)</h3>"
                 "<table><tr><th>Relieve (mm)</th>" + "".join(f"<th>{a}–{b}</th>" for a, b, _ in hl) + "</tr>"
                 "<tr><td>Izquierda</td>" + "".join(f"<td>{c:,}</td>" for _, _, c in hl) + "</tr>"
                 "<tr><td>Derecha</td>" + "".join(f"<td>{c:,}</td>" for _, _, c in hr) + "</tr></table>"
                 "<p class='mut'>Dos poblaciones: irregularidades del concreto (≈ 10–50 mm) y elementos adosados (≈ 150–250 mm), "
                 "con el valle en 75–100 mm.</p>")
    H.append("<p>Detalle de lo omitido (ID del inventario completo, tipo, motivo y ubicación) en "
             "<a href='../03_PROTUBERANCIAS/ELEMENTOS_OMITIDOS_DEFENSAS/ELEMENTOS_OMITIDOS.csv'>ELEMENTOS_OMITIDOS.csv</a> y "
             "<a href='../03_PROTUBERANCIAS/ELEMENTOS_OMITIDOS_DEFENSAS/ELEMENTOS_ADOSADOS.csv'>ELEMENTOS_ADOSADOS.csv</a>; mapas en "
             "<code>05_MAPAS/ELEMENTOS_OMITIDOS_DEFENSAS</code>. La identificación del sistema de defensas se conserva a "
             "continuación para trazabilidad.</p>")


def html_to_pdf(html_path: str, pdf_path: str, log=print) -> str:
    """PDF con Microsoft Edge (o Chrome) sin cabeza; alternativa: PyMuPDF."""
    cands = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
             r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
             r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
    exe = next((c for c in cands if os.path.exists(c)), None)
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    if exe:
        prof = tempfile.mkdtemp(prefix="edgepdf_", dir=os.path.dirname(pdf_path))
        url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
        cmd = [exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={prof}",
               "--run-all-compositor-stages-before-draw", "--virtual-time-budget=20000",
               f"--print-to-pdf={os.path.abspath(pdf_path)}", url]
        try:
            subprocess.run(cmd, check=False, timeout=600, capture_output=True)
        except Exception as ex:  # pragma: no cover
            log(f"  Aviso: fallo al invocar el navegador para PDF: {ex}")
        finally:
            shutil.rmtree(prof, ignore_errors=True)
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 10_000:
            return "edge"
    try:
        import fitz
        with open(html_path, "r", encoding="utf-8") as fh:
            txt = fh.read()
        story = fitz.Story(html=txt, archive=os.path.dirname(html_path))
        writer = fitz.DocumentWriter(pdf_path)
        mediabox = fitz.paper_rect("a4")
        where = mediabox + (36, 36, -36, -36)
        more = 1
        while more:
            dev = writer.begin_page(mediabox)
            more, _ = story.place(where)
            story.draw(dev)
            writer.end_page()
        writer.close()
        return "pymupdf"
    except Exception as ex:  # pragma: no cover
        log(f"  Aviso: no se pudo generar el PDF: {ex}")
        return "none"
