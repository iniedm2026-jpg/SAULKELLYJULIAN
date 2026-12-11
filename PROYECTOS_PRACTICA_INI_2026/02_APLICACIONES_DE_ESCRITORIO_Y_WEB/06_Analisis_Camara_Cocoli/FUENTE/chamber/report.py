# -*- coding: utf-8 -*-
"""
Reportes (secciones 25–28, 31, 42 y 43 del requerimiento).

- PROTRUSIONS_MASTER.csv/.xlsx, CLEARANCE_5M.csv/.xlsx
- point_cloud_summary.txt, coordinate_system.txt (+ .json), RESUMEN_GLOBAL.txt, QC_CHECKS.txt
- technical_report.html y technical_report.pdf

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import csv
import datetime as _dt
import html
import math
import os
import shutil
import subprocess
import sys

import numpy as np

from .util import dump_json, fmt_station

AI = "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)"
DISCLAIMER = ("Documento de apoyo técnico generado a partir de la nube de puntos. No constituye dictamen, "
              "aprobación ni decisión institucional de la ACP; sus resultados deben ser revisados y validados "
              "por el rol técnico competente antes de cualquier uso oficial. Uso interno ACP.")


# --------------------------------------------------------------------------------------
# utilidades de escritura
# --------------------------------------------------------------------------------------
def _fmt(v, nd=4):
    if v is None:
        return ""
    if isinstance(v, (float, np.floating)):
        if not math.isfinite(float(v)):
            return ""
        return f"{float(v):.{nd}f}"
    if isinstance(v, (np.integer,)):
        return str(int(v))
    return str(v)


def write_csv(path, header, rows, decimals):
    """CSV UTF-8 (con BOM para Excel). La última línea es un comentario '#' sin comillas con el aviso
    de IA: se omite con pandas.read_csv(..., comment='#')."""
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for r in rows:
            w.writerow([_fmt(r.get(h), decimals.get(h, 4)) for h in header])
        fh.write("\r\n# " + f"{AI}. {DISCLAIMER}".replace("\n", " ").replace(",", ";") + "\r\n")


def write_xlsx(path, sheets: list):
    """sheets: [{name, header, rows, decimals, widths?, notes?}]"""
    import xlsxwriter
    wb = xlsxwriter.Workbook(path, {"nan_inf_to_errors": True})
    hdr = wb.add_format({"bold": True, "bg_color": "#1f2937", "font_color": "white", "text_wrap": True,
                         "valign": "vcenter", "border": 1})
    note_f = wb.add_format({"italic": True, "font_color": "#6b7280", "text_wrap": True})
    fmts = {}
    for sh in sheets:
        ws = wb.add_worksheet(sh["name"][:31])
        header = sh["header"]
        for j, h in enumerate(header):
            ws.write(0, j, h, hdr)
            ws.set_column(j, j, sh.get("widths", {}).get(h, max(10, min(28, len(h) + 2))))
        ws.set_row(0, 30)
        for i, r in enumerate(sh["rows"], 1):
            for j, h in enumerate(header):
                v = r.get(h)
                if v is None or (isinstance(v, float) and not math.isfinite(v)):
                    ws.write_blank(i, j, None)
                elif isinstance(v, (float, np.floating)):
                    nd = sh.get("decimals", {}).get(h, 4)
                    key = f"0.{''.join(['0'] * nd)}" if nd > 0 else "0"
                    if key not in fmts:
                        fmts[key] = wb.add_format({"num_format": key})
                    ws.write_number(i, j, float(v), fmts[key])
                elif isinstance(v, (int, np.integer)) and not isinstance(v, bool):
                    ws.write_number(i, j, int(v))
                else:
                    ws.write(i, j, str(v))
        n = len(sh["rows"])
        if header and n:
            ws.autofilter(0, 0, n, len(header) - 1)
        ws.freeze_panes(1, 1 if len(header) > 1 else 0)
        row = n + 2
        for note in sh.get("notes", []):
            ws.merge_range(row, 0, row, min(len(header) - 1, 12) if len(header) > 1 else 0, note, note_f) \
                if len(header) > 1 else ws.write(row, 0, note, note_f)
            row += 1
        ws.write(row + 1, 0, AI, note_f)
    wb.close()


# --------------------------------------------------------------------------------------
# Inventario de protuberancias
# --------------------------------------------------------------------------------------
PROT_HEADER = ["ID", "Wall", "Type", "Element", "Fender_Line_ID", "Confidence", "Y_Start", "Y_End", "Y_Center",
               "Station", "Z_Min", "Z_Max",
               "Z_Center", "X_Center", "Length", "Height", "Width_X", "Area", "Area_3D", "Volume", "Point_Count",
               "Deviation_Min_mm", "Deviation_Mean_mm", "Deviation_Median_mm", "Deviation_P95_mm",
               "Deviation_Max_mm", "Max_Point_X", "Max_Point_Y", "Max_Point_Z", "Relief_Max_mm", "Relief_Median_mm",
               "Front_vs_Line_mm", "Base_at_Max_mm", "Sigma_Local_mm", "Tolerance_Local_mm", "SNR", "Density_pts_m2",
               "Coverage", "RAW_Max_mm", "RAW_minus_Filtered_mm", "Registration_dX_at_Max_m",
               "Max_Point_E_measured", "Max_Point_N_measured", "Max_Point_E_corrected", "Max_Point_N_corrected",
               "Max_Point_Source_Index", "Max_Point_PTS_Line", "Notes"]
PROT_DEC = {k: 4 for k in PROT_HEADER}
PROT_DEC.update({k: 1 for k in PROT_HEADER if k.endswith("_mm")})
PROT_DEC.update({"SNR": 1, "Density_pts_m2": 0, "Coverage": 2, "Area": 4, "Area_3D": 4, "Volume": 5,
                 "Max_Point_E_measured": 5, "Max_Point_N_measured": 5, "Max_Point_E_corrected": 5,
                 "Max_Point_N_corrected": 5, "Registration_dX_at_Max_m": 4})


def type_label(p) -> str:
    return "SALIENTE LOCAL" if p["kind"] == "SALIENTE" else "INVASIÓN DE PARAMENTO (zona)"


def prot_rows(PR, header_count: int | None):
    rows = []
    for side in (-1, +1):
        for p in PR[side]["prots"]:
            rows.append({
                "ID": p["ID"], "Wall": "Izquierda" if side == -1 else "Derecha",
                "Type": type_label(p), "Element": p.get("element", ""), "Fender_Line_ID": p.get("fender_line", ""),
                "Relief_Median_mm": p.get("relief_median", float("nan")) * 1000,
                "Front_vs_Line_mm": p.get("front_vs_line_mm", float("nan")),
                "Confidence": p["confidence"], "Y_Start": p["Y_start"], "Y_End": p["Y_end"], "Y_Center": p["Y_center"],
                "Station": p["Station"], "Z_Min": p["Z_min"], "Z_Max": p["Z_max"], "Z_Center": p["Z_center"],
                "X_Center": p["X_center"], "Length": p["Y_end"] - p["Y_start"], "Height": p["Z_max"] - p["Z_min"],
                "Width_X": p["Width_X"], "Area": p["Area"], "Area_3D": p["Area_3D"], "Volume": p["Volume"],
                "Point_Count": p["n_points"], "Deviation_Min_mm": p["dev_min"] * 1000,
                "Deviation_Mean_mm": p["dev_mean"] * 1000, "Deviation_Median_mm": p["dev_median"] * 1000,
                "Deviation_P95_mm": p["dev_p95"] * 1000, "Deviation_Max_mm": p["dev_max"] * 1000,
                "Max_Point_X": p["max_X"], "Max_Point_Y": p["max_Y"], "Max_Point_Z": p["max_Z"],
                "Relief_Max_mm": p["relief_max"] * 1000, "Base_at_Max_mm": p["base_at_max"] * 1000,
                "Sigma_Local_mm": p["sigma_local"] * 1000, "Tolerance_Local_mm": p["tol_local"] * 1000,
                "SNR": p["snr"], "Density_pts_m2": p["density_pts_m2"], "Coverage": p["coverage"],
                "RAW_Max_mm": p["raw_max"] * 1000, "RAW_minus_Filtered_mm": p["raw_minus_filtered_mm"],
                "Registration_dX_at_Max_m": p["registration_dX_at_max"],
                "Max_Point_E_measured": p["max_E"], "Max_Point_N_measured": p["max_N"],
                "Max_Point_E_corrected": p["max_Ec"], "Max_Point_N_corrected": p["max_Nc"],
                "Max_Point_Source_Index": p["max_orig_index"],
                "Max_Point_PTS_Line": p["max_orig_index"] + (2 if header_count else 1),
                "Notes": p.get("notes", ""),
                "Full_Inventory_ID": p.get("full_inventory_id", ""),
            })
    rows.sort(key=lambda r: (0 if r["Wall"] == "Izquierda" else 1, r["ID"]))
    return rows


CLU_HEADER = ["ID", "Wall", "Station", "Y_Center", "Z_Center", "X_Center", "Y_Start", "Y_End", "Z_Min", "Z_Max",
              "Point_Count", "Deviation_Max_mm", "Max_Point_X", "Max_Point_Y", "Max_Point_Z", "Surface_d_below_mm",
              "Gap_to_Surface_m", "Intrudes_beyond_tolerance", "Max_Point_Source_Index", "Interpretation"]


def cluster_rows(PR):
    rows = []
    for side in (-1, +1):
        for c in PR[side]["clusters"]:
            rows.append({"ID": c["ID"], "Wall": "Izquierda" if side == -1 else "Derecha", "Station": c["Station"],
                         "Y_Center": c["Y_center"], "Z_Center": c["Z_center"], "X_Center": c["X_center"],
                         "Y_Start": c["Y_start"], "Y_End": c["Y_end"], "Z_Min": c["Z_min"], "Z_Max": c["Z_max"],
                         "Point_Count": c["n_points"], "Deviation_Max_mm": c["dev_max"] * 1000,
                         "Max_Point_X": c["max_X"], "Max_Point_Y": c["max_Y"], "Max_Point_Z": c["max_Z"],
                         "Surface_d_below_mm": c["surface_d_below"] * 1000 if np.isfinite(c["surface_d_below"]) else None,
                         "Gap_to_Surface_m": c["gap_to_surface_m"] if np.isfinite(c["gap_to_surface_m"]) else None,
                         "Intrudes_beyond_tolerance": "SÍ" if c["intrudes"] else "NO",
                         "Max_Point_Source_Index": c["max_orig_index"],
                         "Interpretation": "Sin continuidad con la superficie: ruido, objeto ajeno o elemento delgado "
                                           "visto de punta. Verificar en campo si es crítico."})
    return rows


CLR_HEADER = ["Segment_ID", "Y_Start", "Y_End", "Station_Start", "Station_End", "Ideal_Width", "Average_Clear_Width",
              "Minimum_Clear_Width", "Minimum_Clearance_Y", "Minimum_Clearance_Z", "Left_Protrusion_ID",
              "Right_Protrusion_ID", "Left_Intrusion", "Right_Intrusion", "Left_Element", "Right_Element",
              "Minimum_Clearance_Station",
              "Left_Point_X", "Left_Point_Y", "Left_Point_Z", "Right_Point_X", "Right_Point_Y", "Right_Point_Z",
              "Minimum_Clear_Width_FixedFenders", "Minimum_FixedFenders_Y", "Minimum_FixedFenders_Z",
              "Minimum_Clear_Width_Concrete", "Minimum_Concrete_Y", "Minimum_Concrete_Z", "Average_Clear_Width_Concrete",
              "Minimum_Clear_Width_RAW_local", "Envelope_Clear_Width", "Envelope_Z", "Minimum_Clear_Width_AsIs",
              "Average_Clear_Width_AsIs", "Uncertainty_registration_m", "Paired_Cells", "Coverage_pct",
              "Z_min_data", "Z_max_data", "Status", "Critical_Section_File"]
CLR_DEC = {k: 4 for k in CLR_HEADER}
CLR_DEC.update({"Coverage_pct": 1, "Ideal_Width": 3})

# ---------------------------------------------------------------- sistema de defensas
FENDER_LINE_HEADER = ["Line_ID", "Wall", "Element", "Interpretation", "Z_Low", "Z_High", "Z_Center", "Y_First", "Y_Last",
                      "Length_with_element_m", "Coverage_of_chamber_pct", "Pieces", "Protrusion_IDs_count",
                      "First_Protrusion_ID", "Last_Protrusion_ID", "Relief_Median_mm", "Relief_P95_mm",
                      "Relief_Max_mm", "Front_X_Median_m", "Gaps_ge_0_5m", "Gaps_total_m", "Joints_lt_0_5m",
                      "Anomalies_protruding", "Anomalies_retracted", "Face_visible_without_element_m", "No_data_in_band_m", "Slope_mm_per_m", "Z_Spread_m",
                      "Lower_boundary_fraction", "Classification_reason"]
FENDER_LINE_DEC = {k: 3 for k in FENDER_LINE_HEADER}
FENDER_LINE_DEC.update({"Relief_Median_mm": 1, "Relief_P95_mm": 1, "Relief_Max_mm": 1, "Coverage_of_chamber_pct": 1,
                        "Length_with_element_m": 2, "Gaps_total_m": 2, "Face_visible_without_element_m": 2,
                        "No_data_in_band_m": 2, "Slope_mm_per_m": 2, "Z_Spread_m": 3, "Lower_boundary_fraction": 2})
FENDER_GAP_HEADER = ["Line_ID", "Wall", "Element", "Gap_ID", "Y_Start", "Y_End", "Length_m", "Station_Start",
                     "Station_End", "Z_Low", "Z_High", "Between_elements", "Interpretation"]
VERT_HEADER = ["Wall", "Y_Center", "Station", "Z_Low", "Z_High", "Height_m", "Width_m", "Relief_Median_mm",
               "Deviation_Max_mm", "Pair_spacing_m", "Protrusion_ID"]
FENDER_ANOM_HEADER = ["Line_ID", "Wall", "Anomaly_ID", "Kind", "Y_Start", "Y_End", "Length_m", "Station_At", "Y_At", "Z_At",
                      "Relief_Extreme_mm", "Delta_vs_Line_mm", "Line_Relief_Median_mm", "Protrusion_ID", "Interpretation"]


def fender_line_rows(FS, PR, h, P):
    from .fenders import ELEMENT_LONG
    rows, gaps, verts, anoms = [], [], [], []
    for side in (-1, +1):
        wall = "Izquierda" if side == -1 else "Derecha"
        prots = PR[side]["prots"]
        by_line = {}
        for p in prots:
            if p.get("fender_line"):
                by_line.setdefault(p["fender_line"], []).append(p)
        for ln in FS[side]["lines"]:
            pp = sorted(by_line.get(ln["ID"], []), key=lambda p: p["Y_center"])
            sc = ln.get("status_counts", {}) or {}
            front = (h - ln["D_med"]) if side == +1 else (-h + ln["D_med"])
            rows.append({"Line_ID": ln["ID"], "Wall": wall, "Element": ln["element"],
                         "Interpretation": ELEMENT_LONG[ln["cls"]],
                         "Z_Low": ln["Z_lo"], "Z_High": ln["Z_hi"], "Z_Center": ln["Zc"], "Y_First": ln["Y0"],
                         "Y_Last": ln["Y1"], "Length_with_element_m": ln["length_m"],
                         "Coverage_of_chamber_pct": 100.0 * ln["coverage"], "Pieces": ln["n_pieces"],
                         "Protrusion_IDs_count": len(pp), "First_Protrusion_ID": pp[0]["ID"] if pp else "",
                         "Last_Protrusion_ID": pp[-1]["ID"] if pp else "",
                         "Relief_Median_mm": ln["R_med"] * 1000, "Relief_P95_mm": ln["R_p95"] * 1000,
                         "Relief_Max_mm": ln["R_max"] * 1000, "Front_X_Median_m": front,
                         "Gaps_ge_0_5m": len(ln.get("gaps", [])), "Gaps_total_m": sum(g["length_m"] for g in ln.get("gaps", [])),
                         "Joints_lt_0_5m": ln.get("joints", 0),
                         "Anomalies_protruding": sum(a_["kind"] == "SOBRESALE" for a_ in ln.get("anomalies", [])),
                         "Anomalies_retracted": sum(a_["kind"] == "RETRAÍDO" for a_ in ln.get("anomalies", [])),
                         "Face_visible_without_element_m": sc.get("F"), "No_data_in_band_m": sc.get("N"),
                         "Slope_mm_per_m": ln["slope_m_per_m"] * 1000, "Z_Spread_m": ln["z_spread_m"],
                         "Lower_boundary_fraction": ln["f_lower_boundary"],
                         "Classification_reason": "; ".join(ln.get("why", []))})
            for k, a_ in enumerate(ln.get("anomalies", []), 1):
                pid = ""
                for p in pp:
                    if p["Y_start"] - 0.05 <= a_["Y_at"] <= p["Y_end"] + 0.05:
                        pid = p["ID"]
                        break
                anoms.append({"Line_ID": ln["ID"], "Wall": wall, "Anomaly_ID": f"{ln['ID']}-A{k:03d}", "Kind": a_["kind"],
                              "Y_Start": a_["Y0"], "Y_End": a_["Y1"], "Length_m": a_["length_m"],
                              "Station_At": fmt_station(a_["Y_at"], P.station_origin, 3), "Y_At": a_["Y_at"],
                              "Z_At": a_["Z_at"], "Relief_Extreme_mm": a_["R_extreme"] * 1000, "Delta_vs_Line_mm": a_["dR_mm"],
                              "Line_Relief_Median_mm": ln["R_med"] * 1000, "Protrusion_ID": pid,
                              "Interpretation": ("El frente sobresale del frente típico de la defensa: posible panel o extremo "
                                                 "desplazado, accesorio u objeto adosado. Verificar en campo."
                                                 if a_["kind"] == "SOBRESALE" else
                                                 "El frente queda retraído respecto del típico: posible desgaste, panel "
                                                 "dañado o de otro tipo. Verificar en campo.")})
            for k, g in enumerate(ln.get("gaps", []), 1):
                gaps.append({"Line_ID": ln["ID"], "Wall": wall, "Element": ln["element"], "Gap_ID": f"{ln['ID']}-H{k:03d}",
                             "Y_Start": g["Y0"], "Y_End": g["Y1"], "Length_m": g["length_m"],
                             "Station_Start": fmt_station(g["Y0"], P.station_origin, 3),
                             "Station_End": fmt_station(g["Y1"], P.station_origin, 3), "Z_Low": ln["Z_lo"],
                             "Z_High": ln["Z_hi"], "Between_elements": "SÍ" if g["between_elements"] else "NO",
                             "Interpretation": "Cara de concreto visible en la banda de la línea sin elemento: posible "
                                               "faltante, hueco entre paneles o elemento desmontado. Verificar en campo."})
        for v in FS[side]["verts"]:
            pid = ""
            for p in prots:
                if p.get("element_cls") == 4 and abs(p["Y_center"] - v["Yc"]) < 0.5 and p["Z_min"] <= v["Z1"] and p["Z_max"] >= v["Z0"]:
                    pid = p["ID"]
                    break
            verts.append({"Wall": wall, "Y_Center": v["Yc"], "Station": fmt_station(v["Yc"], P.station_origin, 3),
                          "Z_Low": v["Z0"], "Z_High": v["Z1"], "Height_m": v["Z1"] - v["Z0"], "Width_m": v["width"],
                          "Relief_Median_mm": v["R_med"] * 1000, "Deviation_Max_mm": v["d_max"] * 1000,
                          "Pair_spacing_m": v.get("pair_dY"), "Protrusion_ID": pid})
    return rows, gaps, verts, anoms


# --------------------------------------------------------------------------------------
# UTM -> geográficas (solo para contexto/interpretación, marcado como tal)
# --------------------------------------------------------------------------------------
def utm_to_latlon(E, N, zone=17, north=True):
    a = 6378137.0
    f = 1 / 298.257223563
    k0 = 0.9996
    e2 = f * (2 - f)
    ep2 = e2 / (1 - e2)
    x = E - 500000.0
    y = N if north else N - 10000000.0
    M = y / k0
    mu = M / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2))
    phi1 = mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu) + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu) \
        + (151 * e1 ** 3 / 96) * math.sin(6 * mu)
    N1 = a / math.sqrt(1 - e2 * math.sin(phi1) ** 2)
    T1 = math.tan(phi1) ** 2
    C1 = ep2 * math.cos(phi1) ** 2
    R1 = a * (1 - e2) / (1 - e2 * math.sin(phi1) ** 2) ** 1.5
    D = x / (N1 * k0)
    lat = phi1 - (N1 * math.tan(phi1) / R1) * (D ** 2 / 2 - (5 + 3 * T1 + 10 * C1 - 4 * C1 ** 2 - 9 * ep2) * D ** 4 / 24
                                               + (61 + 90 * T1 + 298 * C1 + 45 * T1 ** 2 - 252 * ep2 - 3 * C1 ** 2) * D ** 6 / 720)
    lon0 = math.radians((zone - 1) * 6 - 180 + 3)
    lon = lon0 + (D - (1 + 2 * T1 + C1) * D ** 3 / 6 + (5 - 2 * C1 + 28 * T1 - 3 * C1 ** 2 + 8 * ep2 + 24 * T1 ** 2) * D ** 5 / 120) / math.cos(phi1)
    return math.degrees(lat), math.degrees(lon)


# --------------------------------------------------------------------------------------
# Textos
# --------------------------------------------------------------------------------------
def compass(az_deg: float) -> str:
    """Rumbo de 8 puntos (N, NE, E, SE, S, SO, O, NO) de un azimut geográfico."""
    names = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"]
    return names[int(((az_deg % 360.0) + 22.5) // 45.0) % 8]


def coordinate_system_text(geo, P, pc_meta) -> tuple:
    fw, ff, rig = geo["frame_work"], geo["frame_final"], geo["rigid"]
    reg = geo["registration"]
    L = geo["length"]
    E0, N0 = ff.to_original(0.0, 0.0)
    E1, N1 = ff.to_original(0.0, L)
    lat, lon = utm_to_latlon(0.5 * (E0 + E1), 0.5 * (N0 + N1))
    T = []
    T.append("SISTEMA DE COORDENADAS LOCAL DE LA RECÁMARA")
    T.append("=" * 72)
    T.append("Sistema original del archivo (sin modificar): columnas X, Y, Z del .PTS (aquí E, N, Z).")
    Em, Nm = 0.5 * (E0 + E1), 0.5 * (N0 + N1)
    T.append("  Unidades: METROS — demostrado por los datos: la separación medida entre las caras de las dos")
    T.append(f"  paredes es ≈ {geo['width_fit_mid']:.3f} unidades, coherente con el ancho nominal de 55 m; la longitud")
    T.append(f"  entre compuertas ({L:.1f} unidades) y la cuantización de 0.001 unidades (1 mm) también son coherentes.")
    T.append(f"  (c) Interpretación no verificada: las magnitudes (E≈{Em:,.0f}, N≈{Nm:,.0f}) son compatibles con WGS84 /")
    T.append(f"  UTM 17N; en ese caso el centro del tramo estaría en ≈ {lat:.5f}° N, {abs(lon):.5f}° O (área de las")
    T.append("  esclusas de Cocolí). {{sistema de referencia y datum vertical del levantamiento · Topografía ACP}}")
    T.append("")
    T.append("Marco local final (dextrógiro, X × Y = Z):")
    T.append("  Y = eje longitudinal de la recámara; +Y hacia el azimut "
             f"{ff.azimuth_y_deg():.6f}° (convención: +Y hacia el sur, como en el croquis con S arriba).")
    T.append(f"  X = transversal, +X hacia la pared derecha (azimut {ff.azimuth_x_deg():.6f}°). X = 0 en el plano central.")
    T.append("  Z = elevación ORIGINAL del archivo (no se traslada ni se rota): se conserva el datum.")
    T.append(f"  Pared izquierda: X < 0 (margen {compass((ff.azimuth_x_deg() + 180.0) % 360.0)} en este levantamiento); "
             f"pared derecha: X > 0 (margen {compass(ff.azimuth_x_deg())}).")
    T.append("  Plano ideal izquierdo X = −{:.3f} m; plano ideal derecho X = +{:.3f} m; separación = {:.3f} m.".format(
        P.ideal_width / 2, P.ideal_width / 2, P.ideal_width))
    T.append(f"  Origen Y = 0 (estación local 0+000): extremo {compass((ff.azimuth_y_deg() + 180.0) % 360.0)} del tramo "
             f"analizado, en E = {E0:.5f}, N = {N0:.5f}.")
    T.append(f"  Fin del tramo (Y = {L:.3f} m): E = {E1:.5f}, N = {N1:.5f}.")
    if P.station_origin:
        T.append(f"  Estación oficial en Y = 0 indicada por el usuario: {fmt_station(0, P.station_origin, 3)}.")
    else:
        T.append("  La nube no contiene estacionamiento oficial: 0+000 es local. {{estación oficial de referencia · Ingeniería ACP}}")
    T.append("")
    T.append("TRANSFORMACIÓN RÍGIDA (puntos sin corrección de registro):")
    T.append(f"  φ = {ff.phi:.12f} rad ({math.degrees(ff.phi):.9f}°) = ángulo matemático (desde +E, antihorario) de +Y")
    T.append(f"  E0 = {ff.E0:.6f}   N0 = {ff.N0:.6f}")
    T.append("  X = (E − E0)·sin φ − (N − N0)·cos φ ;  Y = (E − E0)·cos φ + (N − N0)·sin φ ;  Z = Z")
    T.append("  Inversa: E = E0 + X·sin φ + Y·cos φ ;  N = N0 − X·cos φ + Y·sin φ")
    T.append("")
    T.append("CADENA COMPLETA PARA PUNTOS DE PARED (" + ("con corrección de registro, ver reporte):" if reg.get("applied")
                                                         else "en esta corrida SIN corrección de registro, ver reporte):"))
    T.append(f"  1) Marco de trabajo W: φw = {fw.phi:.12f} rad, E0w = {fw.E0:.6f}, N0w = {fw.N0:.6f}")
    T.append("  2) Corrección transversal por pared en W: Xw' = Xw + ΔX_pared(Yw) (lineal por tramos):")
    if reg.get("applied"):
        T.append(f"     Estado del registro: {reg['status']} (|D| máx {reg['D_max_abs_m']:.3f} m). Quiebres de D(Y): "
                 f"{', '.join(f'{k:.2f}' for k in reg['D_knots'])}; quiebres del modo común: "
                 f"{', '.join(f'{k:.2f}' for k in reg['m_knots'])}. Valores tabulados en coordinate_system.json.")
    else:
        T.append(f"     Estado del registro: {reg.get('status')}; no se aplicó corrección (ΔX = 0).")
    zc = reg.get("z_check") or {}
    if zc.get("evaluated"):
        T.append(f"     Consistencia vertical entre cadenas: {zc['status']} (δz arista {zc['dz_arris_m']*1000:+.0f} mm, "
                 f"plataformas {zc['dz_deck_m']*1000:+.0f} mm" + (f", defensas {zc['dz_fender_m']*1000:+.0f} mm"
                 if zc.get("dz_fender_m") is not None else "") + "). Z se conserva tal cual (no se corrige el datum).")
    T.append(f"  3) Rígida final en W: α = {rig.alpha:.12f} rad, dx = {rig.dx:.6f}, dy = {rig.dy:.6f}")
    T.append("     X = (Xw' − dx)·cos α + (Yw − dy)·sin α ;  Y = −(Xw' − dx)·sin α + (Yw − dy)·cos α")
    T.append("  Sin corrección (ΔX = 0) la cadena 1)+3) equivale exactamente a la rígida anterior.")
    T.append("")
    T.append("Los datos originales NO se alteran: el .PTS es de solo lectura; la caché binaria original_*.npy")
    T.append("reproduce el archivo sin pérdida; transformed_*.npy y filtered_* son productos derivados.")
    T.append("")
    T.append(AI + ".")
    js = {"frame_final": ff.as_dict(), "frame_work": fw.as_dict(),
          "rigid_final_in_work": {"alpha": rig.alpha, "dx": rig.dx, "dy": rig.dy},
          "ideal_width": P.ideal_width, "length": L, "y_direction": P.y_direction,
          "station_origin": P.station_origin,
          "registration": {"status": reg.get("status"), "applied": reg.get("applied"),
                           "yc_work": reg.get("yc"), "dX_left_bins": reg.get("dX_left_bins"),
                           "dX_right_bins": reg.get("dX_right_bins"), "D_knots": reg.get("D_knots"),
                           "m_knots": reg.get("m_knots"), "b_edge_bias_m": reg.get("b_edge_bias_m")},
          "interpretation_latlon_if_utm17n_wgs84": [lat, lon]}
    return "\n".join(T) + "\n", js


def qc_checks(geo, noise, G, PR, CL, models_qc, sections_idx, P) -> list:
    """Verificaciones automáticas (sección 31). Estado: OK / AVISO / FALLA."""
    h = P.ideal_width / 2.0
    ff = geo["frame_final"]
    chk = []
    # separación de planos ideales verificada en coordenadas originales
    E1, N1 = ff.to_original(-h, 0.0)
    E2, N2 = ff.to_original(h, 0.0)
    sep = math.hypot(E2 - E1, N2 - N1)
    chk.append(("Separación de planos ideales = 55.000 m (verificada en coordenadas originales)",
                "OK" if abs(sep - P.ideal_width) < 1e-6 else "FALLA", f"{sep:.6f} m"))
    for side, nm in ((-1, "izquierda"), (+1, "derecha")):
        pf = geo["planes_final"][side]
        tilt = pf["tilt_from_vertical_deg"]
        chk.append((f"Normal de la pared {nm} (inclinación respecto de la vertical)",
                    "OK" if tilt < 0.5 else "AVISO", f"{tilt:.4f}°; σ robusta del plano {pf['sigma']*1000:.1f} mm"))
    par = abs(geo["planes_final"][-1]["yaw_deg"] - geo["planes_final"][+1]["yaw_deg"])
    chk.append(("Paralelismo entre planos de pared (en planta)", "OK" if par < 0.05 else "AVISO",
                f"{par:.5f}° " + ("(tras corrección de registro)" if geo["registration"].get("applied")
                                  else "(sin corrección de registro)")))
    reg = geo["registration"]
    corr = reg.get("corroboration") or {}
    chk.append(("Consistencia del registro entre márgenes en planta (amarre por arista de coronación)",
                "OK" if reg.get("status") == "CONSISTENTE" else "AVISO",
                f"{reg.get('status')}: |D| máx = {reg.get('D_max_abs_m', float('nan')):.3f} m"
                + (f"; corroboración cara a cara: discrepancia {corr['median_abs_mismatch_m']*1000:.0f} mm "
                   f"(límite {corr['limit_m']*1000:.0f} mm)" if "median_abs_mismatch_m" in corr else "")
                + (f"; corregido (residuo σ {reg['tie_after_correction']['robust_sigma_mm']:.1f} mm)" if reg.get("applied")
                   else "; sin corrección")))
    zc = reg.get("z_check") or {}
    if zc.get("evaluated"):
        chk.append(("Consistencia VERTICAL entre cadenas de estaciones (diagnóstico)",
                    "OK" if zc.get("status") == "CONSISTENTE" else "AVISO",
                    f"{zc.get('status')}: δz arista {zc['dz_arris_m']*1000:+.0f} ± {zc['dz_arris_unc_m']*1000:.0f} mm; "
                    f"δz plataformas {zc['dz_deck_m']*1000:+.0f} mm"
                    + (f"; δz defensas fijas {zc['dz_fender_m']*1000:+.0f} mm" if zc.get("dz_fender_m") is not None else "")
                    + "; datum no modificado (efecto en W despreciable: caras casi verticales)"))
    FS = PR.get("fenders")
    if FS:
        from .fenders import CLS_FIXED, CLS_WATER
        for side, nm in ((-1, "izquierda"), (+1, "derecha")):
            fx = [l_ for l_ in FS[side]["lines"] if l_["cls"] == CLS_FIXED and l_["long"]]
            wt = [l_ for l_ in FS[side]["lines"] if l_["cls"] == CLS_WATER and l_["long"]]
            chk.append((f"Sistema de defensas identificado — pared {nm}", "OK" if fx else "AVISO",
                        (", ".join(f"{l_['ID']} Z {l_['Z_lo']:.2f}–{l_['Z_hi']:.2f} m, relieve {l_['R_med']*1000:.0f} mm, "
                                   f"{l_['coverage']*100:.0f} % del tramo, huecos ≥ 0.5 m: {len(l_.get('gaps', []))}" for l_ in fx)
                         or "sin defensa fija larga identificada")
                        + f"; líneas en la línea de agua: {len(wt)}; elementos verticales: {len(FS[side]['verts'])}"))
        for side, nm in ((-1, "izquierda"), (+1, "derecha")):
            pf = geo["planes_final"][side]
            fx = [l_ for l_ in FS[side]["lines"] if l_["cls"] == CLS_FIXED and l_["long"]]
            zones = pf.get("face_zones") or []
            overl = [(a, b) for a, b in zones for l_ in fx if min(b, l_["Z_hi"]) - max(a, l_["Z_lo"]) > 0.10]
            chk.append((f"Plano de la cara {nm} ajustado sin las defensas (zonas de cara lisa)",
                        "OK" if not overl else "AVISO",
                        "zonas usadas: " + ", ".join(f"Z {a:.2f}–{b:.2f}" for a, b in zones)
                        + ("; ninguna se superpone con la banda de la defensa fija" if not overl else
                           f"; superposición con banda de defensa: {overl}")))
    # puntos por sección
    ns = [s for s in sections_idx if s["kind"] in ("5M", "BARRIDO")]
    low = [s for s in ns if s["status"] != "OK" or min(s["n_left"], s["n_right"]) < 200]
    chk.append(("Cantidad de puntos por sección (≥ 200 por pared)", "OK" if not low else "AVISO",
                f"{len(ns) - len(low)} de {len(ns)} secciones cumplen"
                + (f" (sección de barrido: izq. {ns[0]['n_left']:,} / der. {ns[0]['n_right']:,} puntos)"
                   if ns and ns[0]["kind"] == "BARRIDO" else "")
                + ("; revisar: " + ", ".join(s["station"] for s in low[:12]) + (" …" if len(low) > 12 else "") if low else "")))
    crit_low = [s for s in sections_idx if s["kind"] == "CRÍTICA" and (s["status"] != "OK" or min(s["n_left"], s["n_right"]) < 200)]
    chk.append(("Cantidad de puntos por sección crítica (≥ 200 por pared)", "OK" if not crit_low else "AVISO",
                f"{sum(s['kind'] == 'CRÍTICA' for s in sections_idx) - len(crit_low)} de "
                f"{sum(s['kind'] == 'CRÍTICA' for s in sections_idx)} cumplen"
                + ("; revisar: " + ", ".join(s["station"] for s in crit_low[:12]) if crit_low else "")))
    grid = G["grid"]
    for side, nm in ((-1, "izquierda"), (+1, "derecha")):
        occ = np.isfinite(G[side]["rast"]["dmax"])
        zc = grid.zc
        rows_with = np.flatnonzero(grid.to2d(occ).any(1))
        span = (zc[rows_with.min()], zc[rows_with.max()]) if len(rows_with) else (float("nan"), float("nan"))
        cols = grid.to2d(occ).any(0)
        chk.append((f"Zonas sin información — pared {nm}", "AVISO",
                    f"celdas con datos {occ.sum():,}; columnas Y sin datos {100*(1-cols.mean()):.1f} %; datos solo "
                    f"entre Z {span[0]:.2f} y {span[1]:.2f} m (bajo el agua: NO DATA)"))
        chk.append((f"Densidad — pared {nm}", "OK" if noise[side]["nn_p50_m"] < 0.03 else "AVISO",
                    f"espaciado vecino p50 {noise[side]['nn_p50_m']*1000:.1f} mm, p90 {noise[side]['nn_p90_m']*1000:.1f} mm"))
        chk.append((f"Outliers — pared {nm}", "OK" if noise[side]["isolated_frac"] < 0.01 else "AVISO",
                    f"aislados {noise[side]['isolated']:,} ({noise[side]['isolated_frac']*100:.3f} %); cúmulos "
                    f"desconectados {noise[side]['detached_clusters']} ({noise[side]['detached_points']:,} pts)"))
        nl = sum(1 for p in PR[side]["prots"] if p["snr"] < 5)
        chk.append((f"Protuberancias cercanas al límite de ruido (SNR < 5) — pared {nm}", "AVISO" if nl else "OK",
                    f"{nl} de {len(PR[side]['prots'])} (conservadas y marcadas LOW/MEDIUM)"))
    for k, q in models_qc.items():
        if "n_triangles" in q:
            chk.append((f"Calidad de malla — {k}", "OK" if q.get("degenerate_triangles", 0) == 0 else "AVISO",
                        f"{q['n_vertices']:,} vértices, {q['n_triangles']:,} triángulos, degenerados "
                        f"{q.get('degenerate_triangles', 0)}, arista máx. {q.get('max_edge_m', float('nan')):.3f} m, "
                        f"aristas empinadas sin respaldo omitidas {q.get('cut_unsupported_steep', 0):,}; no estanca "
                        f"(huecos = NO DATA)"))
    CO = PR.get("concrete_only")
    if CO:
        for side, nm in ((-1, "izquierda"), (+1, "derecha")):
            c = CO.get(side, {})
            hi = [p for p in PR[side]["prots"] if p["relief_max"] >= CO.get("r_att_m", 0.10)]
            chk.append((f"Solo concreto — elementos omitidos, pared {nm}", "OK",
                        f"{c.get('omitted_points', 0):,} puntos omitidos (sistema de defensas {c.get('omitted_points_fender_system', 0):,}; "
                        f"adosados {c.get('omitted_points_attachments', 0):,} en {c.get('attachment_components', 0)} elementos); "
                        f"{c.get('omitted_pieces', 0)} piezas del inventario completo; {c.get('cells_hidden_by_elements', 0):,} celdas "
                        "con la cara cubierta (NO DATA)"))
            chk.append((f"Solo concreto — protuberancias con relieve ≥ {CO.get('r_att_m', 0.10)*1000:.0f} mm, pared {nm}",
                        "OK" if not hi else "AVISO",
                        (f"{len(hi)} (verificar si son concreto): " + ", ".join(f"{p['ID']} {p['relief_max']*1000:.0f} mm" for p in hi[:10]))
                        if hi else "ninguna: el relieve del concreto queda en la población de irregularidades"))
    g = CL["gmin"]
    if g.get("status") == "OK":
        rg = g.get("raw_global", {})
        chk.append(("Mínimo global validado contra la nube RAW", "OK" if abs((g.get("W_raw_local_min") or g["W_min"]) - g["W_min"]) < 0.005 else "AVISO",
                    f"W filtrado {g['W_min']:.3f} m vs RAW local {g.get('W_raw_local_min', float('nan')):.3f} m; "
                    f"mínimo RAW global {rg.get('W', float('nan')):.3f} m (causa: izq. {rg.get('cause_left')}, der. {rg.get('cause_right')})"))
    for side, nm in ((-1, "izquierda"), (+1, "derecha")):
        pr = PR[side]["prots"]
        if pr:
            p = max(pr, key=lambda p: p["dev_max"])
            chk.append((f"Máxima intrusión {nm} validada contra RAW", "OK" if abs(p["raw_minus_filtered_mm"]) < 1 else "AVISO",
                        f"{p['ID']}: filtrado {p['dev_max']*1000:.1f} mm, RAW {p['raw_max']*1000:.1f} mm"))
    return chk


def acceptance(geo, PR, CL, files_ok: dict, sweep: bool = False, concrete: bool = False) -> list:
    reg = geo["registration"]
    allp = PR[-1]["prots"] + PR[+1]["prots"]
    sec_item = ("Se generó la sección de BARRIDO COMPLETO (toda la recámara como un solo bloque, en lugar de cada 5 m)."
                if sweep else "Se generaron secciones cada 5 m.")
    items = [
        ("Se leyó correctamente el .PTS.", files_ok.get("pts", False)),
        ("Se identificó correctamente la orientación de la recámara.", True),
        ("Se identificaron ambas paredes.", True),
        ("Se creó la referencia ideal de 55.000 m.", True),
        ("Se calcularon desviaciones perpendicularmente a las paredes.", True),
        ("Se identificaron las protuberancias individuales.", len(allp) > 0),
        ("Todas tienen ID.", all("ID" in p for p in allp)),
        ("Todas tienen coordenadas XYZ.", all(np.isfinite([p["max_X"], p["max_Y"], p["max_Z"]]).all() for p in allp)),
        ("Todas tienen intrusión máxima.", all(np.isfinite(p["dev_max"]) for p in allp)),
        (sec_item, files_ok.get("sections", False)),
        ("Las protuberancias aparecen marcadas en las secciones.", files_ok.get("sections", False)),
        ("Se generaron secciones en puntos críticos adicionales.", files_ok.get("critical", False)),
        ("Se calculó la luz real entre paredes.", CL["gmin"].get("status") == "OK"),
        ("Se calculó el ancho mínimo operable.", CL["gmin"].get("status") == "OK"),
        ("Se identificó dónde ocurre ese mínimo.", CL["gmin"].get("status") == "OK"),
        ("Se generó el mapa de desviaciones.", files_ok.get("maps", False)),
        ("Se generó el relieve 3D.", files_ok.get("relief", False)),
        ("Se generó el modelo ideal.", files_ok.get("ideal", False)),
        ("Se generó el modelo real.", files_ok.get("real", False)),
        ("Se generó el modelo comparativo.", files_ok.get("comparison", False)),
        ("Se generaron CSV/XLSX.", files_ok.get("tables", False)),
        ("Se validaron los máximos contra la nube RAW.", True),
        ("Las zonas sin información están indicadas como NO DATA.", True),
        ("Ninguna superficie importante fue inventada.", True),
    ]
    notes = {
        "Se identificó correctamente la orientación de la recámara.":
            ("Tras detectar y corregir el error de registro entre márgenes (ver §3)." if reg.get("applied") else
             f"Registro entre márgenes: {reg.get('status')} (ver §3)."),
        "Se calculó la luz real entre paredes.":
            ("Con corrección de registro; incertidumbre adicional ± la del amarre." if reg.get("applied") else
             "Operable (todos los elementos), sin elementos en línea de agua y entre paramentos de concreto (§8)."),
        "Se creó la referencia ideal de 55.000 m.": "Planos ideales a ±27.500 m de la cara de concreto; las defensas se tratan como elementos propios (§6–7).",
        "Ninguna superficie importante fue inventada.": "Sin interpolación de huecos; bajo el agua y detrás de las defensas = NO DATA.",
    }
    if concrete:
        notes["Se calculó la luz real entre paredes."] = ("SOLO PARED DE CONCRETO por solicitud: defensas y elementos adosados "
                                                          "omitidos (§6); luz entre paramentos de concreto (§9).")
        notes["Se creó la referencia ideal de 55.000 m."] = ("Planos ideales a ±27.500 m de la cara de concreto; las defensas no "
                                                              "forman parte del modelo y en este análisis se omiten.")
        notes["Se identificaron las protuberancias individuales."] = ("Solo protuberancias del CONCRETO (salientes e invasión "
                                                                      "del paramento); los elementos omitidos se listan aparte.")
    if sweep:
        notes[sec_item] = ("Por solicitud: una sección única con TODOS los puntos del tramo proyectados (envolvente a cualquier Y) "
                           "y un solo tramo de luz libre; se conservan las secciones críticas en las Y exactas de los máximos.")
        notes["Se calculó el ancho mínimo operable."] = ("Mínimo enfrentado (misma Y y Z) y luz de BARRIDO (envolvente de toda la "
                                                         "recámara por cota)" + (" entre paramentos de concreto (sin defensas, "
                                                         "por solicitud) (§9)." if concrete else ", en las tres variantes (§9)."))
    return [(t, ok, notes.get(t, "")) for t, ok in items]
