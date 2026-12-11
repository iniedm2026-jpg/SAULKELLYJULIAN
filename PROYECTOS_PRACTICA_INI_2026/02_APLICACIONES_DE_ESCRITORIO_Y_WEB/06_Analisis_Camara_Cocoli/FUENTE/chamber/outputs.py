# -*- coding: utf-8 -*-
"""
Generación de todos los productos del análisis (estructura de la sección 28 del requerimiento).

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import json
import math
import os
import platform
import sys

import numpy as np

from . import __version__
from . import maps as MP
from . import report as RP
from . import report_html as RH
from . import sections as SEC
from .grid import deviation_class_stats
from .meshes import (wall_mesh, plane_rect, octahedron, write_stl, write_ply, write_obj, write_glb,
                     color_by_dev, read_glb_header)
from .util import dump_json, fmt_station, human_bytes
from .validation import write_summary_txt


def _size(path):
    try:
        return human_bytes(os.path.getsize(path))
    except OSError:
        return "—"


# --------------------------------------------------------------------------------------
# 01_NUBE_PROCESADA
# --------------------------------------------------------------------------------------
def cloud_outputs(pc, WP, geo, P, D, log):
    ff = geo["frame_final"]
    n = pc.n
    tx = np.lib.format.open_memmap(os.path.join(D["cloud"], "transformed_X.npy"), mode="w+", dtype=np.float64, shape=(n,))
    ty = np.lib.format.open_memmap(os.path.join(D["cloud"], "transformed_Y.npy"), mode="w+", dtype=np.float64, shape=(n,))
    step = max(1, n // 3_000_000)
    prev = []
    for a0, a1 in pc.chunks(10_000_000):
        X, Y = ff.to_local(pc["x"][a0:a1], pc["y"][a0:a1])
        tx[a0:a1] = X
        ty[a0:a1] = Y
        s0 = (-a0) % step
        sl = slice(s0, a1 - a0, step)
        prev.append(np.c_[X[sl], Y[sl], np.asarray(pc["z"][a0:a1])[sl],
                          np.asarray(pc["r"][a0:a1])[sl], np.asarray(pc["g"][a0:a1])[sl], np.asarray(pc["b"][a0:a1])[sl]])
    tx.flush()
    ty.flush()
    del tx, ty
    A = np.vstack(prev)
    rgba = np.c_[A[:, 3:6].astype(np.uint8), np.full(len(A), 255, np.uint8)]
    write_ply(os.path.join(D["cloud"], "transformed_preview.ply"), A[:, :3], None, rgba=rgba,
              comments=[f"Vista previa 1 de cada {step} puntos, marco local rigido (sin correccion de registro)",
                        "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)"])
    parts = []
    for side in (-1, +1):
        wp = WP[side]
        m = wp.extra["in_range"]
        flag = np.zeros(len(wp.idx), np.uint8)
        flag[wp.extra["isolated_only"]] = 1
        flag[wp.extra["detached"]] = 2
        if wp.extra.get("fender_excl") is not None:          # solo concreto: defensas y elementos adosados omitidos
            flag[wp.extra["fender_excl"]] = 3
        parts.append({"X": wp.extra["Xf"][m], "Y": wp.extra["Yf"][m], "Z": wp.Z[m],
                      "d": wp.extra["d"][m].astype(np.float32), "d_asis": wp.extra["d_asis"][m].astype(np.float32),
                      "dX": wp.extra["dX"][m].astype(np.float32),
                      "wall": np.full(int(m.sum()), 0 if side == -1 else 1, np.uint8), "flag": flag[m],
                      "src": wp.idx[m].astype(np.int64),
                      "rgb": wp.rgb[m] if wp.rgb is not None else np.zeros((int(m.sum()), 3), np.uint8)})
    cat = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    np.savez(os.path.join(D["cloud"], "walls_points_full_precision.npz"), **cat)
    rgba = np.c_[cat["rgb"], np.full(len(cat["X"]), 255, np.uint8)]
    V = np.c_[cat["X"], cat["Y"], cat["Z"]]
    common = {"desviacion_m": cat["d"], "pared": cat["wall"], "indice_origen": cat["src"].astype(np.int32)}
    write_ply(os.path.join(D["cloud"], "raw_walls_with_flags.ply"), V, None, rgba=rgba,
              scalars={**common, "clase": cat["flag"], "desviacion_sin_correccion_m": cat["d_asis"],
                       "correccion_registro_m": cat["dX"]}, double=True,
              comments=["Puntos de pared RAW, marco local final con correccion de registro",
                        "clase: 0 = filtrado (usado), 1 = aislado, 2 = cumulo desconectado, 3 = elemento omitido (defensa o "
                        "elemento adosado; solo modo concreto); pared 0 = izquierda, 1 = derecha",
                        "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)"])
    keep = cat["flag"] == 0
    conc = bool(getattr(P, "concrete_only", False))
    write_ply(os.path.join(D["cloud"], "filtered_walls.ply"), V[keep], None, rgba=rgba[keep],
              scalars={k: v[keep] for k, v in common.items()}, double=True,
              comments=["Puntos de pared FILTRADOS (sin aislados ni cumulos" + (", SOLO CONCRETO: sin defensas ni elementos "
                        "adosados" if conc else "") + "), marco local final",
                        "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)"])
    with open(os.path.join(D["cloud"], "LEEME_NUBES.txt"), "w", encoding="utf-8") as fh:
        fh.write(
            "01_NUBE_PROCESADA — contenido\n"
            "original_*.npy                   : caché binaria SIN PÉRDIDA de todas las columnas del .PTS (X, Y, Z float64).\n"
            "                                   El archivo .PTS original no se modifica (solo lectura).\n"
            "transformed_X.npy / _Y.npy       : nube COMPLETA en el marco local (transformación rígida; Z = original_z.npy).\n"
            "transformed_preview.ply          : vista previa submuestreada de la nube transformada.\n"
            "raw_walls_with_flags.ply         : puntos de pared RAW con clase (0 filtrado, 1 aislado, 2 cúmulo, 3 elemento\n"
            "                                   omitido: defensa o elemento adosado, solo en modo concreto) y desviaciones,\n"
            "                                   en el marco local final CON corrección de registro (ver coordinate_system.txt).\n"
            "filtered_walls.ply               : puntos de pared FILTRADOS (los usados para medir"
            + ("; SOLO CONCRETO" if conc else "") + ").\n"
            "walls_points_full_precision.npz  : los mismos arreglos en precisión completa, con índice del punto de origen.\n"
            "Comparación RAW vs FILTRADO: campo 'clase' de raw_walls_with_flags.ply.\n"
            "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).\n")
    log(f"  Nubes: transformed_X/Y.npy ({_size(os.path.join(D['cloud'], 'transformed_X.npy'))} c/u), "
        f"raw_walls_with_flags.ply ({_size(os.path.join(D['cloud'], 'raw_walls_with_flags.ply'))}), "
        f"filtered_walls.ply ({_size(os.path.join(D['cloud'], 'filtered_walls.ply'))})")


# --------------------------------------------------------------------------------------
# 06_MODELOS_3D
# --------------------------------------------------------------------------------------
def models(G, PR, CL, geo, P, D, log):
    h = P.ideal_width / 2.0
    L = geo["length"]
    grid = G["grid"]
    qc, files, full = {}, [], {}
    for side, nm in ((-1, "wall_left_real"), (+1, "wall_right_real")):
        V, F, dv, st = wall_mesh(grid, G[side]["rast"], side, h, step=1)
        write_stl(os.path.join(D["m3d"], f"{nm}.stl"), V, F, name=nm)
        full[side] = (V, F, dv)
        qc[f"{nm}.stl"] = st
        files.append((f"{nm}.stl", f"Superficie REAL reconstruida (celda {st['cell_m']*100:.0f} cm, sin suavizado; huecos = NO DATA)",
                      _size(os.path.join(D["m3d"], f"{nm}.stl"))))
        log(f"  {nm}.stl: {st['n_vertices']:,} vértices, {st['n_triangles']:,} triángulos; aristas empinadas sin respaldo "
            f"omitidas {st['cut_unsupported_steep']:,}")
    Vc = np.vstack([full[-1][0], full[+1][0]])
    Fc = np.vstack([full[-1][1], full[+1][1] + len(full[-1][0])])
    write_stl(os.path.join(D["m3d"], "chamber_real.stl"), Vc, Fc, name="chamber_real")
    files.append(("chamber_real.stl", "Ambas paredes reales (geometría)", _size(os.path.join(D["m3d"], "chamber_real.stl"))))
    zlo = min(float(full[s][0][:, 2].min()) for s in (-1, +1))
    zhi = max(float(full[s][0][:, 2].max()) for s in (-1, +1))
    ideal_parts, Vi, Fi = [], [], []
    for x, nm, flip in ((-h, "PARED_IDEAL_IZQUIERDA", False), (h, "PARED_IDEAL_DERECHA", True), (0.0, "PLANO_CENTRAL", False)):
        v, f = plane_rect(x, 0.0, L, zlo, zhi, flip=flip, n_strips=max(1, int(L // 5)))
        ideal_parts.append((nm, v, f))
        Fi.append(f + sum(len(a) for a in Vi))
        Vi.append(v)
    write_stl(os.path.join(D["m3d"], "ideal_chamber_55m.stl"), np.vstack(Vi), np.vstack(Fi), name="ideal_chamber_55m")
    files.append(("ideal_chamber_55m.stl", f"Paredes ideales X = ±{h:.3f} m y plano central X = 0 (separación exacta "
                  f"{P.ideal_width:.3f} m; Z {zlo:.2f}–{zhi:.2f} m)", _size(os.path.join(D["m3d"], "ideal_chamber_55m.stl"))))
    # referencia de las defensas fijas (posición MEDIANA MEDIDA, no de diseño): prisma entre el plano ideal y el frente
    from .fenders import CLS_FIXED
    FS = {} if getattr(P, "concrete_only", False) else (PR.get("fenders") or {})
    fender_refs = []
    for side in (-1, +1):
        for ln in (FS.get(side, {}) or {}).get("lines", []):
            if ln["cls"] == CLS_FIXED and ln["long"]:
                fender_refs.append((side, ln))

    def fender_box(side, ln, exag=1.0):
        x0 = side * h
        x1 = side * h - side * exag * ln["D_med"]
        xa, xb = min(x0, x1), max(x0, x1)
        y0_, y1_, z0_, z1_ = ln["Y0"], ln["Y1"], ln["Z_lo"], ln["Z_hi"]
        V = np.array([(xa, y0_, z0_), (xb, y0_, z0_), (xb, y1_, z0_), (xa, y1_, z0_),
                      (xa, y0_, z1_), (xb, y0_, z1_), (xb, y1_, z1_), (xa, y1_, z1_)], float)
        F = np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5),
                      (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)], np.int64)
        return V, F
    if fender_refs:
        Vf, Ff = [], []
        for side, ln in fender_refs:
            v, f = fender_box(side, ln)
            Ff.append(f + sum(len(a) for a in Vf))
            Vf.append(v)
        write_stl(os.path.join(D["m3d"], "fender_reference_fixed.stl"), np.vstack(Vf), np.vstack(Ff),
                  name="fender_reference_fixed")
        files.append(("fender_reference_fixed.stl", "Referencia de las DEFENSAS FIJAS: prisma entre el plano ideal y el frente "
                      "mediano MEDIDO de cada línea (no es geometría de diseño)",
                      _size(os.path.join(D["m3d"], "fender_reference_fixed.stl"))))

    def build_nodes(exag, cell_step=2):
        nodes, objs = [], []
        for side, nm in ((-1, "PARED_REAL_IZQUIERDA"), (+1, "PARED_REAL_DERECHA")):
            V, F, dv, st = wall_mesh(grid, G[side]["rast"], side, h, step=cell_step, exag=exag)
            rgba = color_by_dev(dv)
            tag = nm if exag == 1 else f"{nm}_EXAGERACION_VISUAL_x{exag:g}"
            nodes.append({"name": tag, "V": V, "F": F, "rgba": rgba, "color": (1, 1, 1, 1), "material": "real",
                          "extras": {"tipo": "superficie real", "exageracion": exag, "celda_m": st["cell_m"]}})
            objs.append({"name": tag, "V": V, "F": F, "rgb": rgba, "material": "real", "kd": (0.9, 0.9, 0.9), "d": 1.0})
        for nm, v, f in ideal_parts:
            col = (0.86, 0.15, 0.15, 0.30) if "IDEAL" in nm else (0.15, 0.39, 0.92, 0.15)
            nodes.append({"name": nm, "V": v, "F": f, "color": col, "blend": True, "material": nm,
                          "extras": {"tipo": "referencia ideal", "separacion_m": P.ideal_width}})
            objs.append({"name": nm, "V": v, "F": f, "material": nm, "kd": col[:3], "d": col[3]})
        for side, ln in fender_refs:
            v, f = fender_box(side, ln, exag)
            nm = f"REFERENCIA_DEFENSA_FIJA_{ln['ID']}" + ("" if exag == 1 else f"_EXAGERACION_VISUAL_x{exag:g}")
            col = (0.15, 0.39, 0.92, 0.35)
            nodes.append({"name": nm, "V": v, "F": f, "color": col, "blend": True, "material": "referencia_defensa",
                          "extras": {"tipo": "referencia de defensa fija (posición mediana medida, no de diseño)",
                                     "linea": ln["ID"], "Z_min": round(ln["Z_lo"], 3), "Z_max": round(ln["Z_hi"], 3),
                                     "intrusion_mediana_m": round(ln["D_med"], 4)}})
            objs.append({"name": nm, "V": v, "F": f, "material": "referencia_defensa", "kd": col[:3], "d": col[3]})
        grouped = {-1: ([], []), +1: ([], [])}
        for side in (-1, +1):
            for p in PR[side]["prots"]:
                x = (-h + exag * p["dev_max"]) if side == -1 else (h - exag * p["dev_max"])
                r = 0.06 if p["dev_max"] < 0.05 else (0.12 if p["dev_max"] < 0.25 else 0.2)
                v, f = octahedron((x, p["max_Y"], p["max_Z"]), r)
                if p["confidence"] == "LOW" and p["dev_max"] < 0.05:
                    gv, gf = grouped[side]
                    gf.append(f + sum(len(a) for a in gv))
                    gv.append(v)
                    continue
                c = color_by_dev(np.array([p["dev_max"]]))[0] / 255.0
                nodes.append({"name": p["ID"], "V": v, "F": f, "color": (float(c[0]), float(c[1]), float(c[2]), 1.0),
                              "material": "marcador",
                              "extras": {"ID": p["ID"], "tipo": p["kind"], "elemento": p.get("element", ""),
                                         "linea": p.get("fender_line", ""), "confianza": p["confidence"],
                                         "intrusion_m": round(p["dev_max"], 4), "X": round(p["max_X"], 4),
                                         "Y": round(p["max_Y"], 4), "Z": round(p["max_Z"], 4), "estacion": p["Station"]}})
                objs.append({"name": p["ID"], "V": v, "F": f, "material": "marcador", "kd": tuple(float(t) for t in c[:3]), "d": 1.0})
        for side in (-1, +1):
            gv, gf = grouped[side]
            if gv:
                nm = f"MARCADORES_LOW_MENORES_{'IZQ' if side == -1 else 'DER'}"
                nodes.append({"name": nm, "V": np.vstack(gv), "F": np.vstack(gf), "color": (0.4, 0.4, 0.45, 1.0),
                              "material": "marcador_low"})
                objs.append({"name": nm, "V": np.vstack(gv), "F": np.vstack(gf), "material": "marcador_low",
                             "kd": (0.4, 0.4, 0.45), "d": 1.0})
        g = CL["gmin"]
        if g.get("status") == "OK":
            lp, rp = g["left_point"], g["right_point"]
            xl, xr = (-h + exag * g["dL"]), (h - exag * g["dR"])
            v = np.array([(xl, lp[1] - 0.05, lp[2] - 0.05), (xr, rp[1] - 0.05, rp[2] - 0.05),
                          (xr, rp[1] + 0.05, rp[2] + 0.05), (xl, lp[1] + 0.05, lp[2] + 0.05)])
            f = np.array([(0, 1, 2), (0, 2, 3)])
            nm = f"ANCHO_MINIMO_{g['W_min']:.3f}m_{g['Station']}"
            nodes.append({"name": nm, "V": v, "F": f, "color": (0.09, 0.64, 0.29, 1.0), "material": "minimo",
                          "extras": {"W_min_m": g["W_min"], "Y": g["Y"], "Z": g["Z"]}})
            objs.append({"name": nm, "V": v, "F": f, "material": "minimo", "kd": (0.09, 0.64, 0.29), "d": 1.0})
        return nodes, objs

    extras = {"marco": "local de la recamara (m); glTF Y-arriba = Z local", "ideal_width_m": P.ideal_width,
              "aviso": "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)"}
    nodes, objs = build_nodes(1.0)
    fglb = os.path.join(D["m3d"], "chamber_comparison.glb")
    write_glb(fglb, nodes, extras=extras)
    _, ver, total, js = read_glb_header(fglb)
    qc["chamber_comparison.glb"] = {"glb_version": ver, "nodes": len(js["nodes"]), "bytes": total}
    files.append(("chamber_comparison.glb", f"Comparativo real (color = desviación) vs ideal (semitransparente); "
                  f"{len(js['nodes'])} nodos con nombre (ID de protuberancias)", _size(fglb)))
    Vs, Fs, Cs = [], [], []
    for nd in nodes:
        rgba = nd.get("rgba")
        if rgba is None:
            c = (np.array(nd["color"]) * 255).astype(np.uint8)
            rgba = np.tile(c, (len(nd["V"]), 1))
        Fs.append(np.asarray(nd["F"]) + sum(len(v) for v in Vs))
        Vs.append(np.asarray(nd["V"]))
        Cs.append(rgba)
    fply = os.path.join(D["m3d"], "chamber_comparison.ply")
    write_ply(fply, np.vstack(Vs), np.vstack(Fs), rgba=np.vstack(Cs),
              comments=["Comparativo real vs ideal (alpha < 255 = planos ideales semitransparentes)",
                        "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)"])
    files.append(("chamber_comparison.ply", "Comparativo en una malla con color RGBA por vértice", _size(fply)))
    fobj = os.path.join(D["m3d"], "chamber_comparison.obj")
    write_obj(fobj, objs, "chamber_comparison.mtl")
    files.append(("chamber_comparison.obj", "Comparativo OBJ (con chamber_comparison.mtl): grupos por objeto/ID, materiales y "
                  "color por vértice", _size(fobj)))
    files.append(("chamber_comparison.mtl", "Materiales del OBJ comparativo", _size(fobj[:-4] + ".mtl")))
    for f_ in P.relief_factors:
        nodes_e, _ = build_nodes(float(f_))
        fn = f"chamber_relief_EXAGERACION_VISUAL_x{f_:g}.glb"
        write_glb(os.path.join(D["m3d"], fn), nodes_e, extras={**extras, "EXAGERACION_VISUAL": f"x{f_:g} — NO USAR PARA MEDIR"})
        files.append((fn, f"Relieve AMPLIFICADO ×{f_:g} — EXAGERACIÓN VISUAL, no usar para medir", _size(os.path.join(D["m3d"], fn))))
    with open(os.path.join(D["m3d"], "LEEME_MODELOS.txt"), "w", encoding="utf-8") as fh:
        fh.write("Modelos 3D — marco local de la recámara (metros): X transversal (X = 0 plano central), Y longitudinal, Z elevación.\n"
                 "STL: solo geometría. GLB/PLY/OBJ: comparativo con color por desviación y planos ideales semitransparentes.\n"
                 "Los GLB contienen un nodo por protuberancia (nombre = ID; atributos en 'extras': tipo, elemento, línea).\n"
                 + ("SOLO CONCRETO: superficies y marcadores solo de la cara de concreto (defensas y elementos adosados omitidos;\n"
                    "la cara cubierta por ellos queda como hueco NO DATA).\n" if getattr(P, "concrete_only", False) else
                    "REFERENCIA_DEFENSA_FIJA_*: prisma semitransparente entre el plano ideal y el frente mediano MEDIDO de cada\n"
                    "línea de defensa fija (también en fender_reference_fixed.stl). No es geometría de diseño.\n")
                 + 
                 "Los archivos *_EXAGERACION_VISUAL_x*.glb amplifican SOLO la desviación respecto del plano ideal: NO USAR PARA MEDIR.\n"
                 "En glTF el eje vertical es Y (Z local -> Y glTF). chamber_3D_viewer.html funciona sin conexión en el navegador.\n"
                 "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).\n")
    return files, qc


# --------------------------------------------------------------------------------------
# Solo concreto: tablas de lo omitido
# --------------------------------------------------------------------------------------
OMIT_HEADER = ["Inventory_ID", "Wall", "Element", "Reason", "Fender_Line_ID", "Type", "Confidence", "Y_Start", "Y_End",
               "Station", "Z_Min", "Z_Max", "Max_Point_X", "Max_Point_Y", "Max_Point_Z", "Deviation_Max_mm",
               "Relief_Max_mm", "Point_Count"]
ATT_HEADER = ["ID", "Wall", "Reason", "Y_Start", "Y_End", "Station", "Z_Min", "Z_Max", "Height_m", "Width_m",
              "Relief_Median_mm", "Relief_Max_mm", "Cells", "Inventory_IDs_included"]


def _omitted_tables(PR, P, out_dir, log):
    om_rows, att_rows = [], []
    for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
        for o in PR[side].get("omitted", []) or []:
            om_rows.append({"Inventory_ID": o["ID"], "Wall": nm, "Element": o["element"], "Reason": o["reason"],
                            "Fender_Line_ID": o.get("fender_line", ""),
                            "Type": "SALIENTE LOCAL" if o["kind"] == "SALIENTE" else "INVASIÓN DE PARAMENTO (zona)",
                            "Confidence": o["confidence"], "Y_Start": o["Y_start"], "Y_End": o["Y_end"],
                            "Station": o["Station"], "Z_Min": o["Z_min"], "Z_Max": o["Z_max"], "Max_Point_X": o["max_X"],
                            "Max_Point_Y": o["max_Y"], "Max_Point_Z": o["max_Z"], "Deviation_Max_mm": o["dev_max"] * 1000,
                            "Relief_Max_mm": o["relief_max"] * 1000, "Point_Count": o["n_points"]})
        for a in PR[side].get("attachments", []) or []:
            att_rows.append({"ID": a["ID"], "Wall": nm, "Reason": a["reason"], "Y_Start": a["Y_start"], "Y_End": a["Y_end"],
                             "Station": a["Station"], "Z_Min": a["Z_min"], "Z_Max": a["Z_max"], "Height_m": a["height"],
                             "Width_m": a["width"], "Relief_Median_mm": a["R_med"] * 1000, "Relief_Max_mm": a["R_max"] * 1000,
                             "Cells": a["n_cells"], "Inventory_IDs_included": a["pieces"]})
    dec_o = {k: 3 for k in OMIT_HEADER}
    dec_o.update({"Deviation_Max_mm": 1, "Relief_Max_mm": 1})
    dec_a = {k: 3 for k in ATT_HEADER}
    dec_a.update({"Relief_Median_mm": 1, "Relief_Max_mm": 1})
    RP.write_csv(os.path.join(out_dir, "ELEMENTOS_OMITIDOS.csv"), OMIT_HEADER, om_rows, dec_o)
    RP.write_csv(os.path.join(out_dir, "ELEMENTOS_ADOSADOS.csv"), ATT_HEADER, att_rows, dec_a)
    CO = PR.get("concrete_only") or {}
    summ = []
    for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
        c = CO.get(side, {})
        summ.append({"Pared": nm, "Puntos omitidos": c.get("omitted_points", 0),
                     "Puntos del sistema de defensas": c.get("omitted_points_fender_system", 0),
                     "Puntos de elementos adosados": c.get("omitted_points_attachments", 0),
                     "Piezas del inventario completo omitidas": c.get("omitted_pieces", 0),
                     "Por elemento": ", ".join(f"{k.lower()} {v}" for k, v in sorted((c.get("omitted_by_element") or {}).items())),
                     "Elementos adosados": c.get("attachment_components", 0),
                     "Por motivo": ", ".join(f"{k} {v}" for k, v in (c.get("attachment_by_reason") or {}).items()),
                     "Celdas con la cara cubierta (NO DATA)": c.get("cells_hidden_by_elements", 0),
                     "Cúmulos desconectados en elementos omitidos": c.get("clusters_in_omitted_elements", 0)})
    hist = []
    hl = (CO.get(-1) or {}).get("relief_hist") or []
    hr = (CO.get(1) or {}).get("relief_hist") or []
    for (a_, b_, cl_), (_, _, cr_) in zip(hl, hr):
        hist.append({"Relieve desde (mm)": a_, "Relieve hasta (mm)": b_, "Celdas izquierda": cl_, "Celdas derecha": cr_})
    notes = [RP.DISCLAIMER,
             "SOLO PARED DE CONCRETO: lo que se lista aquí NO es concreto y se omitió del análisis (protuberancias, luz libre y "
             "barrido). Clasificación geométrica (interpretación): {{tipo de cada elemento · Ingeniería/Mantenimiento ACP}}.",
             "Inventory_ID = ID en el inventario completo con defensas (misma numeración que RESULTADOS_RECAMARA y la corrida "
             "anterior del barrido). Los ID del inventario de concreto (03_PROTUBERANCIAS/PROTRUSIONS_MASTER) son nuevos; su "
             "columna Full_Inventory_ID enlaza con esta numeración.",
             f"Umbrales: núcleos de elementos adosados con relieve ≥ {CO.get('r_att_m', 0.10)*1000:.0f} mm (verticales esbeltos o "
             f"junto a las defensas), ≥ {CO.get('r_big_m', 0.15)*1000:.0f} mm sin otra condición; bordes y herrajes conectados ≥ "
             f"{CO.get('r_lo_m', 0.05)*1000:.0f} mm; banda de la defensa fija Z_lo − 0.05 a Z_hi + 0.30 m; franja de bordes "
             f"{CO.get('margin_m', 0.05)*100:.0f} cm."]
    RP.write_xlsx(os.path.join(out_dir, "ELEMENTOS_OMITIDOS.xlsx"), [
        {"name": "Resumen", "header": list(summ[0].keys()), "rows": summ, "decimals": {}, "notes": notes,
         "widths": {"Por elemento": 60, "Por motivo": 80}},
        {"name": "Piezas omitidas", "header": OMIT_HEADER, "rows": om_rows, "decimals": dec_o, "widths": {"Reason": 40}},
        {"name": "Elementos adosados", "header": ATT_HEADER, "rows": att_rows, "decimals": dec_a,
         "widths": {"Reason": 44, "Inventory_IDs_included": 60}},
        {"name": "Histograma de relieve", "header": list(hist[0].keys()) if hist else ["Relieve desde (mm)"], "rows": hist,
         "decimals": {}, "notes": ["Celdas de 2.5 cm fuera del sistema de defensas: dos poblaciones (concreto ≈ 10–50 mm; "
                                   "elementos adosados ≈ 150–250 mm) con el valle en 75–100 mm."]},
    ])
    with open(os.path.join(out_dir, "LEEME.txt"), "w", encoding="utf-8") as fh:
        fh.write("ELEMENTOS_OMITIDOS_DEFENSAS — lo que NO es pared de concreto y se omitió del análisis\n"
                 "ELEMENTOS_OMITIDOS.csv / .xlsx : piezas del inventario completo omitidas (defensa fija, elementos en la línea\n"
                 "                                 de agua, horizontales, verticales y otros elementos adosados), con motivo y ubicación.\n"
                 "ELEMENTOS_ADOSADOS.csv         : componentes adosados no de concreto (guías, anclajes, herrajes) EA###.\n"
                 "FENDER_SYSTEM.csv / .xlsx, FENDER_GAPS.csv, FENDER_ANOMALIES.csv, VERTICAL_ELEMENTS.csv: identificación del\n"
                 "                                 sistema de defensas (trazabilidad). Mapas en 05_MAPAS/ELEMENTOS_OMITIDOS_DEFENSAS.\n"
                 "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2). Uso interno ACP; requiere validación técnica.\n")
    log(f"  Elementos omitidos: {len(om_rows):,} piezas del inventario completo y {len(att_rows):,} elementos adosados "
        f"(03_PROTUBERANCIAS/ELEMENTOS_OMITIDOS_DEFENSAS)")


# --------------------------------------------------------------------------------------
# Orquestación de productos
# --------------------------------------------------------------------------------------
def all_outputs(pc, pts_path, P, D, log, val, geo, WP, noise, G, PR, CL, cmdline=""):
    grid = G["grid"]
    L = geo["length"]
    h = P.ideal_width / 2.0
    rel_root = os.path.dirname(D["rep"])
    # ---- limpieza de productos regenerables de corridas anteriores (sus nombres dependen de los resultados)
    import glob
    stale = glob.glob(os.path.join(D["sec"], "SECTION_*.png")) +         glob.glob(os.path.join(D["maps"], "PROTRUSIONS_TILES", "*_WALL_PROTRUSIONS_Y*.png"))
    for f_ in stale:
        try:
            os.remove(f_)
        except OSError:
            pass
    if stale:
        log(f"  Limpieza: {len(stale)} imágenes de secciones/teselas de una corrida anterior eliminadas (se regeneran)")
    conc = bool(getattr(P, "concrete_only", False))
    root_dir = os.path.dirname(D["rep"])
    om_prot = os.path.join(D["prot"], "ELEMENTOS_OMITIDOS_DEFENSAS")
    om_maps = os.path.join(D["maps"], "ELEMENTOS_OMITIDOS_DEFENSAS")
    import shutil
    if conc:
        old_ = [os.path.join(D["prot"], f_) for f_ in ("FENDER_SYSTEM.csv", "FENDER_SYSTEM.xlsx", "FENDER_GAPS.csv",
                                                       "FENDER_ANOMALIES.csv", "VERTICAL_ELEMENTS.csv")]
        old_ += [os.path.join(D["maps"], f_) for f_ in ("FENDER_SYSTEM_LEFT.png", "FENDER_SYSTEM_RIGHT.png")]
        old_ += [os.path.join(D["m3d"], "fender_reference_fixed.stl")]
        n_old = 0
        for f_ in old_:
            if os.path.exists(f_):
                os.remove(f_)
                n_old += 1
        if n_old:
            log(f"  Limpieza (solo concreto): {n_old} archivos del sistema de defensas de la corrida anterior retirados de la "
                "raíz de las carpetas (se regeneran en ELEMENTOS_OMITIDOS_DEFENSAS)")
        os.makedirs(om_prot, exist_ok=True)
        os.makedirs(om_maps, exist_ok=True)
    else:
        for d_ in (om_prot, om_maps):
            if os.path.isdir(d_):
                shutil.rmtree(d_, ignore_errors=True)
        f_ = os.path.join(root_dir, "VISOR_BARRIDO_CONCRETO.html")
        if os.path.exists(f_):
            os.remove(f_)
    # ---- 00_VALIDACION
    log("Productos: validación y sistema de coordenadas...")
    MP.registration_figure(geo["registration"], geo["tracks"], geo["y_range_work"],
                           os.path.join(D["val"], "REGISTRATION_CHECK.png"), P.ideal_width)
    ctext, cjs = RP.coordinate_system_text(geo, P, pc.meta)
    with open(os.path.join(D["val"], "coordinate_system.txt"), "w", encoding="utf-8") as fh:
        fh.write(ctext)
    dump_json(cjs, os.path.join(D["val"], "coordinate_system.json"))
    reg = geo["registration"]
    extra = {
        "UNIDADES": [f"Metros. Evidencia: ancho entre caras de pared ajustadas = {geo['width_fit_mid']:.3f} unidades "
                     f"(nominal 55 m); altura visible del muro ~5–7 unidades; cuantización 0.001 = 1 mm.",
                     "Sistema de referencia y datum vertical: no declarados en el archivo. "
                     "{{sistema de referencia y datum vertical · Topografía ACP}}"],
        "PAREDES (resolución completa)": [
            f"Pared izquierda: {len(WP[-1].idx):,} puntos bajo coronación; espaciado p50 {noise[-1]['nn_p50_m']*1000:.1f} mm; "
            f"aislados {noise[-1]['isolated']:,}; cúmulos desconectados {noise[-1]['detached_clusters']}.",
            f"Pared derecha: {len(WP[+1].idx):,} puntos; espaciado p50 {noise[+1]['nn_p50_m']*1000:.1f} mm; "
            f"aislados {noise[+1]['isolated']:,}; cúmulos desconectados {noise[+1]['detached_clusters']}.",
            f"Rejilla de análisis: celda {grid.cell*100:.1f} cm; tramo Y 0–{L:.3f} m."],
        "ZONAS VACÍAS / NO DATA": [
            "Interior de la recámara sin retornos (agua). Caras de muro medidas solo sobre la lámina de agua.",
            f"Estructuras transversales detectadas (marco de trabajo, Y): "
            + ", ".join(f"{a:.1f}–{b:.1f}" for a, b in (geo['ends'][2].get('structures', []) if geo.get('ends') else []))],
        "REGISTRO ENTRE MÁRGENES": [
            f"Estado: {reg.get('status')}; |D| máx {reg.get('D_max_abs_m', float('nan')):.3f} m; ver REGISTRATION_CHECK.png y el reporte técnico."],
    }
    write_summary_txt(val, extra, os.path.join(D["val"], "point_cloud_summary.txt"))
    # ---- 01 nubes
    log("Productos: nubes original / transformada / filtrada...")
    cloud_outputs(pc, WP, geo, P, D, log)
    # ---- mapas
    log("Productos: mapas...")
    classes = {s: deviation_class_stats(grid, G[s]["rast"], WP[s].extra["d"], G[s]["keep"] & WP[s].extra["in_range"])
               for s in (-1, +1)}
    hid = {s: (G[s].get("hidden_by_elements") if conc else None) for s in (-1, +1)}
    MP.deviation_map(grid, G[-1]["rast"], -1, L, os.path.join(D["maps"], "WALL_LEFT_DEVIATION_MAP.png"),
                     title_extra="— SOLO CONCRETO" if conc else "", hidden=hid[-1])
    MP.deviation_map(grid, G[+1]["rast"], +1, L, os.path.join(D["maps"], "WALL_RIGHT_DEVIATION_MAP.png"),
                     title_extra="— SOLO CONCRETO" if conc else "", hidden=hid[+1])
    tiles = {}
    for side, fn in ((-1, "LEFT_WALL_PROTRUSIONS.png"), (+1, "RIGHT_WALL_PROTRUSIONS.png")):
        tiles[side] = MP.protrusion_plan(grid, G[side]["rast"], PR[side]["prots"], PR[side]["clusters"], side, L,
                                         os.path.join(D["maps"], fn), os.path.join(D["maps"], "PROTRUSIONS_TILES"),
                                         hidden=hid[side])
    FS = PR.get("fenders")
    if FS:
        fmap_dir = om_maps if conc else D["maps"]
        for side, fn in ((-1, "FENDER_SYSTEM_LEFT.png"), (+1, "FENDER_SYSTEM_RIGHT.png")):
            MP.fender_map(grid, G[side].get("rast_all", G[side]["rast"]), PR[side].get("prots_full", PR[side]["prots"]),
                          FS[side], side, L, os.path.join(fmap_dir, fn))
        if conc:
            for side, fn in ((-1, "ELEMENTOS_OMITIDOS_LEFT.png"), (+1, "ELEMENTOS_OMITIDOS_RIGHT.png")):
                MP.omitted_map(grid, G[side], PR[side], FS[side], side, L, os.path.join(om_maps, fn))
    MP.top_view(grid, G, PR, CL, geo, P, os.path.join(D["maps"], "TOP_VIEW.png"))
    MP.noise_map(grid, G, L, os.path.join(D["maps"], "NOISE_TOLERANCE_MAP.png"))
    MP.deviation_classes_figure(classes, os.path.join(D["maps"], "DEVIATION_CLASSES.png"))
    if P.sweep:
        from .sweep import sweep_clearance_figure
        MP.clearance_maps(grid, CL, P, L, os.path.join(D["clr"], "CLEARANCE_MAP_W.png"), None)
        sweep_clearance_figure(CL, P, L, os.path.join(D["clr"], "CLEARANCE_BARRIDO.png"))
    else:
        MP.clearance_maps(grid, CL, P, L, os.path.join(D["clr"], "CLEARANCE_MAP_W.png"),
                          os.path.join(D["clr"], "CLEARANCE_5M.png"))
    # ---- secciones
    log("Productos: secciones transversales...")
    half = P.slice_thickness if P.slice_thickness else SEC.auto_half_thickness(noise)
    ctx = SEC.SectionContext(WP, PR, G, CL, geo, P)
    extra_crit = []
    if P.sweep:
        for v, lab in ((("W", "entre paramentos de concreto"),) if conc else
                       (("W", "operable"), ("W_fixed", "sin línea de agua"), ("W_conc", "entre paramentos"))):
            m_ = (CL.get("sweep") or {}).get("variants", {}).get(v, {}).get("min", {})
            if m_.get("status") == "OK":
                for yv, nm in ((m_["Y_left"], "izquierda"), (m_["Y_right"], "derecha")):
                    if yv is not None and np.isfinite(yv):
                        extra_crit.append((float(yv), f"MÁXIMO QUE DEFINE LA LUZ DE BARRIDO MÍNIMA ({lab}, pared {nm})"))
    stations, crit = SEC.plan_sections(geo, PR, CL, P, half, extra=extra_crit)
    idx = []
    if P.sweep:
        from .sweep import render_sweep_section
        log("  Sección de BARRIDO COMPLETO: todos los puntos del tramo proyectados como un solo bloque...")
        r = render_sweep_section(ctx, os.path.join(D["sec"], "SECTION_BARRIDO_COMPLETO.png"))
        r.pop("groups", None)
        r.update({"kind": "BARRIDO", "station": f"0+000 a {fmt_station(L, P.station_origin, 3)}",
                  "why": "toda la recámara como un solo bloque (proyección de todos los puntos)"})
        idx.append(r)
    for y in stations:
        fn = f"SECTION_{int(round(y)):03d}.png"
        r = SEC.render_section(ctx, y, half, os.path.join(D["sec"], fn))
        r.update({"kind": "5M", "station": fmt_station(y, P.station_origin), "why": ""})
        idx.append(r)
    for c in crit:
        fn = f"SECTION_CRITICAL_{c['Y']:.3f}m.png"
        why = "; ".join(c["why"])
        r = SEC.render_section(ctx, c["Y"], half, os.path.join(D["sec"], fn), title_prefix="SECCIÓN CRÍTICA",
                               critical_note=f"Motivo: {why}")
        r.update({"kind": "CRÍTICA", "station": fmt_station(c["Y"], P.station_origin, 3), "why": why})
        idx.append(r)
    if P.sweep:
        log(f"  1 sección de barrido completo (+ 2 ampliadas) y {len(crit)} secciones críticas (ventana ±{half:.2f} m)")
    else:
        log(f"  {len(stations)} secciones cada {P.station_spacing:g} m y {len(crit)} secciones críticas (ventana ±{half:.2f} m)")
    # enlazar tramos con su sección crítica (o la regular coincidente)
    cands = [s for s in idx if s["kind"] != "BARRIDO"]
    for row in CL["rows"]:
        y = row.get("Minimum_Clearance_Y")
        if y is None or not cands:
            continue
        best = min(cands, key=lambda s: abs(s["Y"] - y))
        row["Critical_Section_File"] = best["file"] if abs(best["Y"] - y) <= half + 1e-9 else ""
    RP.write_csv(os.path.join(D["sec"], "SECTIONS_INDEX.csv"),
                 ["file", "zoom", "kind", "station", "Y", "n_left", "n_right", "n_prot_left", "n_prot_right",
                  "W_min_section", "Z_W_min", "status", "why"], idx, {"Y": 3, "W_min_section": 4, "Z_W_min": 3})
    # ---- tablas
    log("Productos: tablas CSV/XLSX...")
    prot = RP.prot_rows(PR, pc.meta.get("header_count"))
    prot_header = RP.PROT_HEADER + (["Full_Inventory_ID"] if conc else [])
    RP.write_csv(os.path.join(D["prot"], "PROTRUSIONS_MASTER.csv"), prot_header, prot, RP.PROT_DEC)
    clu = RP.cluster_rows(PR)
    RP.write_csv(os.path.join(D["prot"], "DETACHED_CLUSTERS.csv"), RP.CLU_HEADER, clu,
                 {"Deviation_Max_mm": 1, "Surface_d_below_mm": 1})
    # desglose por tramo de las protuberancias largas (p. ej. bandas continuas), sin fragmentar el ID
    s_ = P.station_spacing
    long_rows = []
    for side in (-1, +1):
        pts = PR[side]["pts"]
        for p in PR[side]["prots"]:
            if p["Y_end"] - p["Y_start"] < 2 * s_:
                continue
            pi = p["points"]
            Yp, Zp, Xp, dp = pts["Y"][pi], pts["Z"][pi], pts["X"][pi], pts["d"][pi]
            seg = np.floor(Yp / s_).astype(int)
            for k in np.unique(seg):
                m = seg == k
                j = int(np.argmax(np.where(m, dp, -np.inf)))
                long_rows.append({"ID": p["ID"], "Wall": "Izquierda" if side == -1 else "Derecha",
                                  "Type": RP.type_label(p), "Element": p.get("element", ""),
                                  "Fender_Line_ID": p.get("fender_line", ""),
                                  "Segment_ID": f"S{k + 1:03d}", "Segment_Y_Start": k * s_, "Segment_Y_End": (k + 1) * s_,
                                  "Station_Start": fmt_station(k * s_, P.station_origin),
                                  "Y_Start_in_segment": float(Yp[m].min()), "Y_End_in_segment": float(Yp[m].max()),
                                  "Z_Min": float(Zp[m].min()), "Z_Max": float(Zp[m].max()),
                                  "Point_Count": int(m.sum()), "Deviation_Median_mm": float(np.median(dp[m]) * 1000),
                                  "Deviation_Max_mm": float(dp[j] * 1000), "Max_Point_X": float(Xp[j]),
                                  "Max_Point_Y": float(Yp[j]), "Max_Point_Z": float(Zp[j])})
    LONG_HEADER = ["ID", "Wall", "Type", "Element", "Fender_Line_ID", "Segment_ID", "Segment_Y_Start", "Segment_Y_End",
                   "Station_Start",
                   "Y_Start_in_segment", "Y_End_in_segment", "Z_Min", "Z_Max", "Point_Count",
                   "Deviation_Median_mm", "Deviation_Max_mm", "Max_Point_X", "Max_Point_Y", "Max_Point_Z"]
    LONG_DEC = {k: 4 for k in LONG_HEADER}
    LONG_DEC.update({"Deviation_Median_mm": 1, "Deviation_Max_mm": 1, "Segment_Y_Start": 3, "Segment_Y_End": 3})
    if not P.sweep:
        RP.write_csv(os.path.join(D["prot"], "PROTRUSIONS_LONG_BY_SEGMENT.csv"), LONG_HEADER, long_rows, LONG_DEC)
    defs = [{"Campo": k, "Definición": v} for k, v in (
        ("Type", "SALIENTE LOCAL: sobresale de la base de la pared más que la tolerancia e invade el ideal. "
                 "INVASIÓN DE PARAMENTO: tramo cuya superficie base está dentro del plano ideal más que la tolerancia."),
        ("Full_Inventory_ID", "Solo concreto: ID de la misma zona en el inventario completo (con defensas), para trazabilidad."),
        ("Element", "Clasificación geométrica (interpretación, por confirmar): DEFENSA FIJA (banda horizontal a cota constante "
                    "en ambas paredes), LÍNEA DE AGUA (elemento en la línea de agua; probable defensa o elemento flotante, su "
                    "cota depende del nivel del agua al escanear), ELEMENTO HORIZONTAL (por confirmar), ELEMENTO VERTICAL "
                    "(esbelto; probable escala, guía o cadena), SALIENTE (irregularidad), PARAMENTO (invasión de la cara)."),
        ("Fender_Line_ID", "Línea del sistema de defensas a la que pertenece la pieza (ver FENDER_SYSTEM.csv)."),
        ("Front_vs_Line_mm", "Relieve mediano de la pieza menos el relieve mediano de su línea (− = más retraída/desgastada)."),
        ("Relief_Median_mm", "Altura mediana de los puntos de la protuberancia sobre la superficie base local de la pared."),
        ("Y/Z/X", "Marco local (m): X transversal (X=0 plano central), Y longitudinal (0 = extremo NO del tramo), Z elevación original."),
        ("Deviation_*_mm", "Distancia perpendicular firmada al plano ideal de su pared; + = hacia el interior. Estadísticos de los puntos "
                           "de la protuberancia que exceden la tolerancia."),
        ("Relief_Max_mm", "Altura máxima sobre la superficie base local de la pared."),
        ("Width_X", "Extensión transversal (X) de los puntos de la protuberancia."),
        ("Area / Area_3D / Volume", "Área proyectada sobre el plano de pared; área superficial aproximada; volumen que invade el plano ideal."),
        ("Confidence", "HIGH: ≥30 puntos, SNR ≥ 8 y cobertura ≥ 50 %; MEDIUM: ≥10 puntos y SNR ≥ 5; LOW: resto (se conservan)."),
        ("RAW_*", "Validación contra la nube original sin filtrar (incluye puntos aislados/cúmulos)."),
        ("Max_Point_E/N_measured", "Coordenadas originales del punto medido (con el error de registro del archivo)."),
        ("Max_Point_E/N_corrected", "Coordenadas originales tras la corrección de registro (estimación)."),
        ("Max_Point_PTS_Line", "Línea del archivo .PTS donde está el punto de máxima intrusión (1 = primera línea)."),
    )]
    notes = [RP.DISCLAIMER, "Corrección de registro aplicada: ver reporte técnico §3 (supuestos A1–A3)." if reg.get("applied") else "",
             "Unidades: metros; desviaciones en mm con 1 decimal (la precisión real depende de la tolerancia local)."]
    summary_rows = []
    for side, nm in (() if conc else ((-1, "Izquierda"), (+1, "Derecha"))):
        pp = PR[side]["prots"]
        t = max(pp, key=lambda p: p["dev_max"]) if pp else None
        ti = max([p for p in pp if p.get("element") in ("SALIENTE", "PARAMENTO")], key=lambda p: p["dev_max"], default=None)
        summary_rows.append({"Pared": nm, "Protuberancias": len(pp),
                             "Salientes (irregularidades)": sum(p.get("element") == "SALIENTE" for p in pp),
                             "Defensa fija": sum(p.get("element") == "DEFENSA FIJA" for p in pp),
                             "Línea de agua": sum(p.get("element") == "LÍNEA DE AGUA" for p in pp),
                             "Elemento vertical": sum(p.get("element") == "ELEMENTO VERTICAL" for p in pp),
                             "Elemento horizontal": sum(p.get("element") == "ELEMENTO HORIZONTAL" for p in pp),
                             "Paramento": sum(p["kind"] == "PARAMENTO" for p in pp),
                             "Mayor saliente/paramento ID": ti["ID"] if ti else "",
                             "Mayor saliente/paramento (m)": ti["dev_max"] if ti else None,
                             "HIGH": sum(p["confidence"] == "HIGH" for p in pp),
                             "MEDIUM": sum(p["confidence"] == "MEDIUM" for p in pp),
                             "LOW": sum(p["confidence"] == "LOW" for p in pp),
                             "Cúmulos desconectados": len(PR[side]["clusters"]),
                             "Mayor ID": t["ID"] if t else "", "Mayor intrusión (m)": t["dev_max"] if t else None})
    if conc:
        for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
            pp = PR[side]["prots"]
            t = max(pp, key=lambda p: p["dev_max"]) if pp else None
            c_ = (PR.get("concrete_only") or {}).get(side, {})
            summary_rows.append({"Pared": nm, "Protuberancias del concreto": len(pp),
                                 "Salientes": sum(p["kind"] == "SALIENTE" for p in pp),
                                 "Zonas de paramento": sum(p["kind"] == "PARAMENTO" for p in pp),
                                 "HIGH": sum(p["confidence"] == "HIGH" for p in pp),
                                 "MEDIUM": sum(p["confidence"] == "MEDIUM" for p in pp),
                                 "LOW": sum(p["confidence"] == "LOW" for p in pp),
                                 "Mayor ID": t["ID"] if t else "", "Mayor intrusión (m)": t["dev_max"] if t else None,
                                 "Piezas omitidas (no concreto)": c_.get("omitted_pieces", 0),
                                 "Elementos adosados omitidos": c_.get("attachment_components", 0),
                                 "Puntos omitidos": c_.get("omitted_points", 0),
                                 "Cúmulos desconectados": len(PR[side]["clusters"])})
    long_sheet = [] if P.sweep else [
        {"name": "Largas por tramo 5 m", "header": LONG_HEADER, "rows": long_rows, "decimals": LONG_DEC,
         "notes": ["Desglose por tramo de las protuberancias de más de 2 tramos de longitud (p. ej. bandas continuas): "
                   "intrusión máxima y mediana y punto de máximo en cada tramo. El ID es el mismo del inventario."]}]
    RP.write_xlsx(os.path.join(D["prot"], "PROTRUSIONS_MASTER.xlsx"), [
        {"name": "Protuberancias", "header": prot_header, "rows": prot, "decimals": RP.PROT_DEC,
         "widths": {"Notes": 60, "Type": 26, "Station": 12}, "notes": [n_ for n_ in notes if n_]}] + long_sheet + [
        {"name": "Cúmulos desconectados", "header": RP.CLU_HEADER, "rows": clu,
         "decimals": {"Deviation_Max_mm": 1, "Surface_d_below_mm": 1}, "widths": {"Interpretation": 70}},
        {"name": "Resumen", "header": list(summary_rows[0].keys()), "rows": summary_rows,
         "decimals": {"Mayor intrusión (m)": 4, "Mayor saliente/paramento (m)": 4}},
        {"name": "Definiciones", "header": ["Campo", "Definición"], "rows": defs, "widths": {"Definición": 120, "Campo": 26}},
    ])
    # ---- sistema de defensas
    fender_tables = {"lines": [], "gaps": [], "verts": [], "anoms": []}
    fdir = om_prot if conc else D["prot"]
    if FS:
        PRf = {s_: {"prots": PR[s_].get("prots_full", PR[s_]["prots"])} for s_ in (-1, +1)}
        f_lines, f_gaps, f_verts, f_anoms = RP.fender_line_rows(FS, PRf, h, P)
        fender_tables = {"lines": f_lines, "gaps": f_gaps, "verts": f_verts, "anoms": f_anoms}
        RP.write_csv(os.path.join(fdir, "FENDER_ANOMALIES.csv"), RP.FENDER_ANOM_HEADER, f_anoms,
                     {"Y_Start": 3, "Y_End": 3, "Length_m": 3, "Y_At": 3, "Z_At": 3, "Relief_Extreme_mm": 1,
                      "Delta_vs_Line_mm": 1, "Line_Relief_Median_mm": 1})
        RP.write_csv(os.path.join(fdir, "FENDER_SYSTEM.csv"), RP.FENDER_LINE_HEADER, f_lines, RP.FENDER_LINE_DEC)
        RP.write_csv(os.path.join(fdir, "FENDER_GAPS.csv"), RP.FENDER_GAP_HEADER, f_gaps,
                     {"Y_Start": 3, "Y_End": 3, "Length_m": 3, "Z_Low": 3, "Z_High": 3})
        RP.write_csv(os.path.join(fdir, "VERTICAL_ELEMENTS.csv"), RP.VERT_HEADER, f_verts,
                     {"Y_Center": 3, "Z_Low": 3, "Z_High": 3, "Height_m": 3, "Width_m": 3, "Relief_Median_mm": 1,
                      "Deviation_Max_mm": 1, "Pair_spacing_m": 3})
        zc = geo["registration"].get("z_check") or {}
        fnotes = [RP.DISCLAIMER,
                  "Clasificación geométrica a partir de la nube (interpretación, no inventario de diseño). "
                  "{{tipo, espesor y cotas de diseño de las defensas · Ingeniería/Mantenimiento ACP}}",
                  "DEFENSA FIJA: banda horizontal a cota constante con la pared observada bajo ella y una línea equivalente en la "
                  "pared opuesta. LÍNEA DE AGUA: su borde inferior coincide con el límite inferior de datos o su cota varía con Y "
                  "(sigue el nivel del agua de cada escaneo); probable defensa o elemento flotante.",
                  "Huecos: tramos ≥ 0.5 m donde la cara de concreto es visible en la banda de la línea y no hay elemento "
                  "(posible faltante/hueco entre paneles). Juntas: interrupciones < 0.5 m.",
                  "Anomalías de la defensa fija: el frente sobresale > 150 mm sobre el relieve típico de la línea (posible "
                  "panel desplazado/accesorio) o queda retraído > 100 mm en ≥ 0.5 m (posible desgaste o daño).",
                  (f"Cotas Z: la pared derecha (cadena del margen izquierdo) aparece {zc.get('dz_arris_m', 0)*1000:+.0f} mm "
                   "respecto de la izquierda (desfase vertical entre cadenas; ver reporte §3). Las cotas se reportan tal cual."
                   if zc.get("evaluated") and zc.get("status") != "CONSISTENTE" else "")]
        RP.write_xlsx(os.path.join(fdir, "FENDER_SYSTEM.xlsx"), [
            {"name": "Líneas", "header": RP.FENDER_LINE_HEADER, "rows": f_lines, "decimals": RP.FENDER_LINE_DEC,
             "widths": {"Interpretation": 50, "Classification_reason": 90}, "notes": [n_ for n_ in fnotes if n_]},
            {"name": "Huecos", "header": RP.FENDER_GAP_HEADER, "rows": f_gaps,
             "decimals": {"Y_Start": 3, "Y_End": 3, "Length_m": 3, "Z_Low": 3, "Z_High": 3}, "widths": {"Interpretation": 80}},
            {"name": "Anomalías defensa fija", "header": RP.FENDER_ANOM_HEADER, "rows": f_anoms,
             "decimals": {"Y_Start": 3, "Y_End": 3, "Length_m": 3, "Y_At": 3, "Z_At": 3, "Relief_Extreme_mm": 1,
                          "Delta_vs_Line_mm": 1, "Line_Relief_Median_mm": 1}, "widths": {"Interpretation": 90}},
            {"name": "Elementos verticales", "header": RP.VERT_HEADER, "rows": f_verts,
             "decimals": {"Y_Center": 3, "Z_Low": 3, "Z_High": 3, "Height_m": 3, "Width_m": 3, "Relief_Median_mm": 1,
                          "Deviation_Max_mm": 1, "Pair_spacing_m": 3}},
        ])
    if conc:
        _omitted_tables(PR, P, om_prot, log)
    clr_name = "CLEARANCE_BARRIDO_COMPLETO" if P.sweep else "CLEARANCE_5M"
    clr_header = [c for c in RP.CLR_HEADER if not (conc and ("FixedFenders" in c or "Concrete" in c))]
    sweep_notes = []
    if P.sweep:
        # campos del BARRIDO COMPLETO en la fila única (toda la recámara como un solo bloque)
        from .sweep import sweep_rows, SWEEP_HEADER, SWEEP_DEC
        SWv = (CL.get("sweep") or {}).get("variants", {})
        extra_cols = []
        for v, tag in ((("W", ""),) if conc else (("W", ""), ("W_fixed", "_FixedFenders"), ("W_conc", "_Concrete"))):
            m_ = SWv.get(v, {}).get("min", {})
            cols = {f"Sweep_Clear_Width{tag}": m_.get("W_env_min"), f"Sweep_Z{tag}": m_.get("Z_row"),
                    f"Sweep_Left_ID{tag}": m_.get("left_id", ""), f"Sweep_Left_Element{tag}": m_.get("left_element", ""),
                    f"Sweep_Left_Intrusion{tag}": m_.get("dL"), f"Sweep_Left_Y{tag}": m_.get("Y_left"),
                    f"Sweep_Right_ID{tag}": m_.get("right_id", ""), f"Sweep_Right_Element{tag}": m_.get("right_element", ""),
                    f"Sweep_Right_Intrusion{tag}": m_.get("dR"), f"Sweep_Right_Y{tag}": m_.get("Y_right")}
            for row in CL["rows"]:
                row.update(cols)
            extra_cols += list(cols.keys())
        sens = SWv.get("W", {}).get("min", {}).get("sensitivity_dz")
        for row in CL["rows"]:
            row["Sweep_Clear_Width_dz_aligned"] = sens["W_env_min"] if sens else None
            row["Sweep_RAW_Clear_Width"] = ((CL.get("sweep") or {}).get("raw", {}).get("min") or {}).get("W_env_min")
        clr_header += extra_cols + ["Sweep_Clear_Width_dz_aligned", "Sweep_RAW_Clear_Width"]
        sweep_notes = ["BARRIDO COMPLETO: una sola fila = toda la recámara (0+000 al final) como un solo bloque.",
                       "Minimum_Clear_Width = mínimo ENFRENTADO (misma Y y Z) en todo el bloque. Sweep_Clear_Width = luz de "
                       "BARRIDO = min_Z [55 − máx_Y d_izq(Z) − máx_Y d_der(Z)]: lo que limita a un cuerpo que recorre toda la "
                       "recámara; sus máximos pueden estar en Y distintas (Sweep_Left_Y / Sweep_Right_Y).",
                       "Sweep_Clear_Width_dz_aligned: sensibilidad con la pared derecha desplazada en Z por el desfase vertical "
                       "entre cadenas. Sweep_RAW_Clear_Width: con la nube RAW (incluye aislados y cúmulos).",
                       "Detalle por cota en BARRIDO_POR_COTA.csv / .xlsx."]
        srows = sweep_rows(CL, P)
        sw_header = [c for c in SWEEP_HEADER if not (conc and ("FixedFenders" in c or "Concrete" in c))]
        RP.write_csv(os.path.join(D["clr"], "BARRIDO_POR_COTA.csv"), sw_header, srows, SWEEP_DEC)
        RP.write_xlsx(os.path.join(D["clr"], "BARRIDO_POR_COTA.xlsx"), [
            {"name": "Barrido por cota", "header": sw_header, "rows": srows, "decimals": SWEEP_DEC,
             "notes": [RP.DISCLAIMER,
                       "Una fila por franja de cota de la rejilla (2.5 cm aprox.). Envolvente = punto medido más intrusivo de "
                       "cada pared a CUALQUIER Y del tramo completo; *_ID / *_Y identifican la protuberancia y la Y del máximo.",
                       "W_Sweep = 55 − envolvente izq. − envolvente der. (luz de barrido). W_Facing_Min = mínimo enfrentado "
                       "(misma Y) a esa cota y su Y. "
                       + ("SOLO PARED DE CONCRETO: defensas y elementos adosados omitidos. " if conc else
                          "Variantes: *_FixedFenders sin elementos en la línea de agua; *_Concrete entre paramentos (sin "
                          "sistema de defensas). ")
                       + "Paired_Coverage_pct = % de columnas Y con datos en ambas paredes (bajo el agua: NO DATA)."]}])
    RP.write_csv(os.path.join(D["clr"], f"{clr_name}.csv"), clr_header, CL["rows"], RP.CLR_DEC)
    RP.write_xlsx(os.path.join(D["clr"], f"{clr_name}.xlsx"), [
        {"name": "Barrido completo" if P.sweep else "Tramos 5 m", "header": clr_header, "rows": CL["rows"],
         "decimals": RP.CLR_DEC,
         "widths": {"Status": 30, "Critical_Section_File": 34, "Left_Element": 18, "Right_Element": 18},
         "notes": sweep_notes + [RP.DISCLAIMER] + (
                  ["SOLO PARED DE CONCRETO: Minimum/Average_Clear_Width = luz libre entre paramentos de concreto (misma Y y Z); "
                   "defensas y elementos adosados omitidos (detrás de ellos la cara no es visible: NO DATA)."] if conc else
                  ["Minimum/Average_Clear_Width = luz libre OPERABLE: superficies enfrentadas en la misma Y y Z con TODOS los "
                   "elementos observados (defensas fijas, elementos en la línea de agua, elementos verticales, salientes).",
                   "*_FixedFenders: sin los elementos en la línea de agua (su cota depende del nivel del agua al escanear).",
                   "*_Concrete: entre paramentos de concreto, sin ningún elemento del sistema de defensas (detrás de una "
                   "defensa la cara no es visible: NO DATA)."]) + [
                   "Left/Right_Element: tipo del elemento que produce el mínimo (CARA = paramento sin protuberancia).",
                   "Envelope_Clear_Width: indicador complementario (55 − máx. izq. − máx. der. por nivel Z dentro del tramo).",
                   "Minimum_Clear_Width_AsIs: sin corrección de registro (igual al principal si no se corrigió)."]},
    ])
    # ---- modelos 3D, visor y validación visual
    log("Productos: modelos 3D...")
    model_files, models_qc = models(G, PR, CL, geo, P, D, log)
    log("Productos: visor 3D HTML...")
    from .viewer import build_viewer
    fview = os.path.join(D["m3d"], "chamber_3D_viewer.html")
    build_viewer(G, PR, CL, geo, P, fview, log=log)
    model_files.append(("chamber_3D_viewer.html", "Visor 3D interactivo autocontenido (sin conexión)", _size(fview)))
    if conc:
        log("Productos: visor interactivo del barrido de la pared de concreto...")
        from .concrete_viewer import build_concrete_viewer
        P._version = __version__
        build_concrete_viewer(WP, G, PR, CL, geo, P, os.path.join(root_dir, "VISOR_BARRIDO_CONCRETO.html"), log=log)
    log("Productos: capturas de validación visual 3D...")
    v3d = MP.validation_3d(WP, G, geo, CL, PR, P, D["m3d"])
    for f in v3d:
        model_files.append((f, "Validación visual: nube RAW + malla + plano ideal", _size(os.path.join(D["m3d"], f))))
    # ---- QC, resumen y reporte
    qc = RP.qc_checks(geo, noise, G, PR, CL, models_qc, idx, P)
    files_ok = {"pts": val["invalid_rows"] == 0 and val["n_points"] == (val.get("header_count") or val["n_points"]),
                "sections": any(s["kind"] in ("5M", "BARRIDO") for s in idx),
                "critical": any(s["kind"] == "CRÍTICA" for s in idx),
                "maps": os.path.exists(os.path.join(D["maps"], "WALL_LEFT_DEVIATION_MAP.png")),
                "relief": any("EXAGERACION" in f[0] for f in model_files),
                "ideal": os.path.exists(os.path.join(D["m3d"], "ideal_chamber_55m.stl")),
                "real": os.path.exists(os.path.join(D["m3d"], "chamber_real.stl")),
                "comparison": os.path.exists(os.path.join(D["m3d"], "chamber_comparison.glb")),
                "tables": os.path.exists(os.path.join(D["prot"], "PROTRUSIONS_MASTER.xlsx"))}
    acc = RP.acceptance(geo, PR, CL, files_ok, sweep=P.sweep, concrete=conc)
    summary = RH.global_summary(geo, PR, CL, P, noise, G)
    with open(os.path.join(D["rep"], "RESUMEN_GLOBAL.txt"), "w", encoding="utf-8") as fh:
        fh.write(summary)
    with open(os.path.join(D["rep"], "QC_CHECKS.txt"), "w", encoding="utf-8") as fh:
        fh.write("CONTROL DE CALIDAD AUTOMÁTICO\n" + "=" * 60 + "\n")
        for a, b, c in qc:
            fh.write(f"[{b:5s}] {a}\n        {c}\n")
        fh.write("\nCRITERIOS DE ACEPTACIÓN (sección 43)\n")
        for a, ok, note in acc:
            fh.write(f"[{'X' if ok else ' '}] {a}" + (f"  — {note}" if note else "") + "\n")
        fh.write("\n" + RP.AI + ".\n")
    tol_stats = {}
    tol_global = {}
    for s in (-1, +1):
        occ = np.isfinite(G[s]["rast"]["dmax"])
        tv = G[s]["tol"]["tol_cell"][occ] * 1000
        tol_stats[s] = (float(np.percentile(tv, 10)), float(np.percentile(tv, 50)), float(np.percentile(tv, 90)))
        tol_global[s] = G[s]["tol"]["tol_global"]
    gm = CL["gmin"]
    sec_example = next((s["file"] for s in idx if s["kind"] == "CRÍTICA" and "GLOBAL" in s.get("why", "")), idx[0]["file"])
    rel = {"TOP_VIEW": "../05_MAPAS/TOP_VIEW.png", "REGISTRATION": "../00_VALIDACION/REGISTRATION_CHECK.png",
           "NOISE": "../05_MAPAS/NOISE_TOLERANCE_MAP.png", "DEV_CLASSES": "../05_MAPAS/DEVIATION_CLASSES.png",
           "DEV_LEFT": "../05_MAPAS/WALL_LEFT_DEVIATION_MAP.png", "DEV_RIGHT": "../05_MAPAS/WALL_RIGHT_DEVIATION_MAP.png",
           "PROT_LEFT": "../05_MAPAS/LEFT_WALL_PROTRUSIONS.png", "PROT_RIGHT": "../05_MAPAS/RIGHT_WALL_PROTRUSIONS.png",
           "PROT_CSV": "../03_PROTUBERANCIAS/PROTRUSIONS_MASTER.csv", "PROT_XLSX": "../03_PROTUBERANCIAS/PROTRUSIONS_MASTER.xlsx",
           "CLR_SEG": "../04_CLEARANCE/CLEARANCE_5M.png", "CLR_MAP": "../04_CLEARANCE/CLEARANCE_MAP_W.png",
           "SEC_DIR": "../02_SECCIONES_5M", "SEC_EXAMPLE": f"../02_SECCIONES_5M/{sec_example}", "M3D_DIR": "../06_MODELOS_3D",
           "VAL3D_MIN": "../06_MODELOS_3D/VALIDATION_3D_GLOBAL_MIN.png", "VAL3D_OVERVIEW": "../06_MODELOS_3D/VALIDATION_3D_OVERVIEW.png",
           "FENDER_LEFT": "../05_MAPAS/FENDER_SYSTEM_LEFT.png", "FENDER_RIGHT": "../05_MAPAS/FENDER_SYSTEM_RIGHT.png"}
    if conc:
        rel["FENDER_LEFT"] = "../05_MAPAS/ELEMENTOS_OMITIDOS_DEFENSAS/FENDER_SYSTEM_LEFT.png"
        rel["FENDER_RIGHT"] = "../05_MAPAS/ELEMENTOS_OMITIDOS_DEFENSAS/FENDER_SYSTEM_RIGHT.png"
    if not os.path.exists(os.path.join(D["m3d"], "VALIDATION_3D_GLOBAL_MIN.png")):
        rel.pop("VAL3D_MIN", None)
    sec_rel = "../" + os.path.basename(D["sec"])
    rel["SEC_DIR"] = sec_rel
    rel["SEC_EXAMPLE"] = f"{sec_rel}/{sec_example}"
    if P.sweep:
        sw_ = next((s for s in idx if s["kind"] == "BARRIDO"), None)
        rel["CLR_SEG"] = "../04_CLEARANCE/CLEARANCE_BARRIDO.png"
        rel["CLR_CSV"] = "../04_CLEARANCE/CLEARANCE_BARRIDO_COMPLETO.csv"
        rel["SWEEP_CSV"] = "../04_CLEARANCE/BARRIDO_POR_COTA.csv"
        if sw_:
            rel["SWEEP_SEC"] = f"{sec_rel}/{sw_['file']}"
            for k_, zf in zip(("SWEEP_ZOOM_L", "SWEEP_ZOOM_R"), sw_.get("zoom_files", [])):
                rel[k_] = f"{sec_rel}/{zf}"
    else:
        rel["CLR_CSV"] = "../04_CLEARANCE/CLEARANCE_5M.csv"
    import matplotlib
    import pandas
    libs = (f"Python {platform.python_version()}; numpy {np.__version__}; pandas {pandas.__version__}; "
            f"matplotlib {matplotlib.__version__}; pyarrow; opencv; plotly; xlsxwriter; PyMuPDF")
    ctxh = {"geo": geo, "PR": PR, "CL": CL, "P": P, "noise": noise, "val": val, "rel": rel, "version": __version__,
            "summary_text": summary, "coord_text": ctext, "tol_stats": tol_stats, "tol_global": tol_global,
            "classes": classes, "cell": grid.cell, "half": half, "sections_idx": idx, "model_files": model_files,
            "qc": qc, "acceptance": acc, "cmdline": cmdline, "params": json.dumps(P.as_dict(), ensure_ascii=False, default=str),
            "libs": libs, "G": G}
    fhtml = os.path.join(D["rep"], "technical_report.html")
    fpdf = os.path.join(D["rep"], "technical_report.pdf")

    def write_report():
        with open(fhtml, "w", encoding="utf-8") as fh:
            fh.write(RH.technical_report_html(ctxh))
        log("Productos: PDF del reporte técnico...")
        how_ = RH.html_to_pdf(fhtml, fpdf, log=log)
        log(f"  technical_report.pdf generado con: {how_}")
        return how_
    write_report()
    fs_sum = {}
    if FS:
        fs_sum = {"dz_lr_used_m": FS.get("dz_lr_used_m"), "dz_fender_m": FS.get("dz_fender_m"),
                  "family_relief_m": FS.get("family_relief_m"),
                  "lines": [{k: r_[k] for k in ("Line_ID", "Wall", "Element", "Z_Low", "Z_High", "Z_Center",
                                                 "Length_with_element_m", "Relief_Median_mm", "Gaps_ge_0_5m")}
                            for r_ in fender_tables["lines"] if r_["Length_with_element_m"] >= 10]}
    run_sum = {"params": P.as_dict(), "cmdline": cmdline, "global_min": {k: v for k, v in gm.items() if k != "cell"},
               "global_min_variants": {v: {k: x for k, x in d_.items() if k != "cell"} for v, d_ in (CL.get("gvar") or {}).items()},
               "fender_system": fs_sum,
               "concrete_only": ({str(k): v for k, v in (PR.get("concrete_only") or {}).items()} if conc else None),
               "sweep_block": ({v: {k: x for k, x in d_.get("min", {}).items() if k not in ("left_point", "right_point")}
                                for v, d_ in ((CL.get("sweep") or {}).get("variants") or {}).items()}
                               if P.sweep else None),
               "registration": {k: v for k, v in reg.items() if not isinstance(v, (np.ndarray, list)) or k in ("D_knots", "m_knots")},
               "qc": qc}
    dump_json(run_sum, os.path.join(D["rep"], "run_summary.json"))
    # ---- verificación de apertura de TODOS los archivos; el reporte se regenera con el resultado
    from . import verify as VF
    log("Verificación: abriendo cada archivo de resultados con un lector independiente...")
    rows_v = VF.verify_outputs(os.path.dirname(D["rep"]), log=log, tmp_root=D["rep"])
    VF.write_verification(rows_v, D["rep"])
    ctxh["verification"] = rows_v
    write_report()
    rep_rows = VF.verify_outputs(D["rep"], log=log, tmp_root=D["rep"])
    pref = os.path.basename(D["rep"]) + "/"
    upd = {pref + r_["Archivo"]: r_ for r_ in rep_rows}
    rows_v = [upd.get(r_["Archivo"], r_) for r_ in rows_v]
    VF.write_verification(rows_v, D["rep"])
    run_sum["verification"] = {"files": len(rows_v), "ok": sum(r_["Estado"] == "OK" for r_ in rows_v),
                               "warnings": sum(r_["Estado"] == "AVISO" for r_ in rows_v),
                               "failures": [r_ for r_ in rows_v if r_["Estado"] == "FALLA"]}
    dump_json(run_sum, os.path.join(D["rep"], "run_summary.json"))
    return {"sections": idx, "models": model_files, "qc": qc, "acceptance": acc, "summary": summary,
            "verification": rows_v}
