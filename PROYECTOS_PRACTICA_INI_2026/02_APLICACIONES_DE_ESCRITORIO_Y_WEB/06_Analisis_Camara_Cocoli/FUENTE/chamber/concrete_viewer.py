# -*- coding: utf-8 -*-
"""
VISOR_BARRIDO_CONCRETO.html — visor interactivo AUTOCONTENIDO (sin conexión) del BARRIDO COMPLETO de la pared
de CONCRETO (modo solo concreto: el sistema de defensas y los elementos adosados se omiten).

Pestañas
  1. Pared desarrollada (2D): cada pared en Y (estación) × Z a la resolución de análisis (2.5 cm); color =
     desviación máxima de la celda respecto del plano ideal (o relieve sobre la superficie base); marcadores
     de TODAS las protuberancias del concreto; marcas de estación que se ajustan al zoom; lectura de
     Y/Z/desviación bajo el cursor; ir a una estación; contornos y elementos omitidos (opcional).
  2. Modelo 3D: ambas paredes de concreto (celda 10 o 20 cm), protuberancias, marcas de estación cada 5/10/50 m
     a lo largo de la coronación y cotas Z; relieve real o exagerado (aviso EXAGERACIÓN VISUAL).
  3. Barrido X–Z: todos los puntos de concreto de cada pared proyectados en un solo bloque; envolvente (punto
     más intrusivo a cada cota en todo el tramo), cara típica, plano ideal y luz de barrido W(Z).
  4. Resumen y método.
Panel lateral: filtros, búsqueda por ID/estación, lista ordenable; clic = ubicar la protuberancia.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import base64
import html as _html
import io
import json
import math
import time

import numpy as np

from . import util as U
from .sections import DEV_BOUNDS_MM, DEV_COLORS
from .util import fmt_station

NODATA_COLOR = "#d4d4d4"
HIDDEN_COLOR = "#a5b4fc"
TILE_W = 4096
NODATA_I16 = -32768
HIDDEN_I16 = -32767


def _b64(a) -> str:
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode("ascii")


def _hex(c):
    return [int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)]


def _palette_png(idx2d: np.ndarray, colors: list) -> str:
    from PIL import Image
    im = Image.fromarray(np.ascontiguousarray(idx2d.astype(np.uint8)), mode="P")
    pal = []
    for c in colors:
        pal += _hex(c)
    pal += [0] * (768 - len(pal))
    im.putpalette(pal)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _class_index(v_mm: np.ndarray, nodata: np.ndarray, hidden: np.ndarray) -> np.ndarray:
    k = np.digitize(np.nan_to_num(v_mm, nan=0.0), DEV_BOUNDS_MM[1:-1]).astype(np.uint8)
    k[nodata] = len(DEV_COLORS)
    k[hidden] = len(DEV_COLORS) + 1
    return k


def _tiles(grid, idx2d: np.ndarray, colors: list) -> list:
    """Imagen de una pared en teselas de ≤ TILE_W columnas (fila superior = Z máxima)."""
    nz, ny = idx2d.shape
    top = grid.z0 + nz * grid.cell
    out = []
    for c0 in range(0, ny, TILE_W):
        c1 = min(ny, c0 + TILE_W)
        out.append({"src": _palette_png(idx2d[::-1, c0:c1], colors), "x": grid.y0 + c0 * grid.cell,
                    "sx": (c1 - c0) * grid.cell, "y": top, "sy": nz * grid.cell})
    return out


def _block(A: np.ndarray, s: int, fn) -> np.ndarray:
    nz, ny = A.shape
    nz2, ny2 = nz // s, ny // s
    B = A[:nz2 * s, :ny2 * s].reshape(nz2, s, ny2, s).transpose(0, 2, 1, 3).reshape(nz2, ny2, s * s)
    import warnings
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return fn(B, axis=2)


def _i16(a_m: np.ndarray, hidden=None) -> np.ndarray:
    v = np.where(np.isfinite(a_m), np.clip(np.round(a_m * 1000.0), -32000, 32000), NODATA_I16).astype(np.int16)
    if hidden is not None:
        v[(v == NODATA_I16) & hidden] = HIDDEN_I16
    return v


def _density_png(X, Z, x0, x1, grid, nbx):
    """Densidad de puntos X–Z (log) en escala de grises; fila superior = Z máxima."""
    nz = grid.nz
    ix = ((X - x0) / (x1 - x0) * nbx).astype(np.int64)
    iz = ((Z - grid.z0) / grid.cell).astype(np.int64)
    ok = (ix >= 0) & (ix < nbx) & (iz >= 0) & (iz < nz)
    H = np.bincount(iz[ok] * nbx + ix[ok], minlength=nz * nbx).reshape(nz, nbx).astype(float)
    v = np.log1p(H)
    v = v / max(v.max(), 1e-9)
    from PIL import Image
    g = (255 - np.round(215 * v)).astype(np.uint8)
    g[H == 0] = 255
    rgba = np.dstack([g, g, g, np.where(H > 0, 255, 0).astype(np.uint8)])
    im = Image.fromarray(np.ascontiguousarray(rgba[::-1]), mode="RGBA")
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _r(v, n=3):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return round(v, n) if math.isfinite(v) else None


def build_concrete_viewer(WP, G, PR, CL, geo, P, out_html: str, log=print) -> dict:
    t0 = time.time()
    grid = G["grid"]
    h = P.ideal_width / 2.0
    L = float(geo["length"])
    cell = grid.cell
    colors = list(DEV_COLORS) + [NODATA_COLOR, HIDDEN_COLOR]
    walls = {}
    for side, tag in ((-1, "L"), (+1, "R")):
        g = G[side]
        rast = g["rast"]
        dmax = grid.to2d(rast["dmax"])
        dmed = grid.to2d(rast["dmed"])
        B = grid.to2d(g["base"]["B"])
        nodata = ~np.isfinite(dmax)
        hid = grid.to2d(g.get("hidden_by_elements", np.zeros(grid.n, bool)))
        rel = dmax - B
        tiles_d = _tiles(grid, _class_index(dmax * 1000.0, nodata, hid), colors)
        tiles_r = _tiles(grid, _class_index(rel * 1000.0, nodata, hid), colors)
        s = 4                                     # bloques de 10 cm para lectura y modelo 3D
        hid10 = _block(hid.astype(float), s, np.nanmax) > 0
        d10 = _i16(_block(dmax, s, np.nanmax), hid10)
        m10 = _i16(_block(dmed, s, np.nanmedian), hid10)
        r10 = _i16(_block(rel, s, np.nanmax), hid10)
        wp = WP[side]
        keep = g["keep"] & wp.extra["in_range"]
        X, Z = wp.extra["Xf"][keep], wp.Z[keep]
        if side == -1:
            x0, x1 = -h - 0.45, -h + 0.85
        else:
            x0, x1 = h - 0.85, h + 0.45
        nbx = 260
        dens = _density_png(X, Z, x0, x1, grid, nbx)
        with np.errstate(all="ignore"):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                face = np.nanmedian(dmed, axis=1)
        top_z = float(np.nanmedian(geo["tracks"][side]["face_top_z"])) if "face_top_z" in geo["tracks"][side] else \
            float(grid.z0 + grid.nz * cell)
        walls[tag] = {"side": side, "tiles_d": tiles_d, "tiles_r": tiles_r, "ny10": int(d10.shape[1]),
                      "nz10": int(d10.shape[0]), "d10": _b64(d10), "m10": _b64(m10), "r10": _b64(r10),
                      "dens": {"src": dens, "x0": x0, "x1": x1}, "face_mm": [_r(v * 1000, 1) for v in face],
                      "top_z": top_z}
    # protuberancias del concreto (columnas)
    cols = {k: [] for k in ("id", "w", "k", "c", "y", "z", "x", "d", "r", "rm", "ys", "ye", "z0", "z1", "a", "n", "st",
                            "full", "nt")}
    for side in (-1, +1):
        for p in PR[side]["prots"]:
            cols["id"].append(p["ID"])
            cols["w"].append(0 if side == -1 else 1)
            cols["k"].append("P" if p["kind"] == "PARAMENTO" else "S")
            cols["c"].append(p["confidence"][0])
            cols["y"].append(_r(p["max_Y"], 3))
            cols["z"].append(_r(p["max_Z"], 3))
            cols["x"].append(_r(p["max_X"], 4))
            cols["d"].append(_r(p["dev_max"] * 1000, 1))
            cols["r"].append(_r(p["relief_max"] * 1000, 1))
            cols["rm"].append(_r(p.get("relief_median", float("nan")) * 1000, 1))
            cols["ys"].append(_r(p["Y_start"], 3))
            cols["ye"].append(_r(p["Y_end"], 3))
            cols["z0"].append(_r(p["Z_min"], 3))
            cols["z1"].append(_r(p["Z_max"], 3))
            cols["a"].append(_r(p["Area"], 4))
            cols["n"].append(int(p["n_points"]))
            cols["st"].append(fmt_station(p["max_Y"], P.station_origin, 3))
            cols["full"].append(p.get("full_inventory_id", ""))
            cols["nt"].append(p.get("notes", ""))
    # elementos omitidos (capa opcional, para verificar qué se retiró)
    om = {k: [] for k in ("id", "w", "el", "ys", "ye", "z0", "z1", "d")}
    for side in (-1, +1):
        for o in PR[side].get("omitted", []) or []:
            if o["element"] == "ELEMENTO ADOSADO":
                continue
            om["id"].append(o["ID"])
            om["w"].append(0 if side == -1 else 1)
            om["el"].append(o["element"])
            om["ys"].append(_r(o["Y_start"], 3))
            om["ye"].append(_r(o["Y_end"], 3))
            om["z0"].append(_r(o["Z_min"], 3))
            om["z1"].append(_r(o["Z_max"], 3))
            om["d"].append(_r(o["dev_max"] * 1000, 1))
        for a in PR[side].get("attachments", []) or []:
            om["id"].append(a["ID"])
            om["w"].append(0 if side == -1 else 1)
            om["el"].append("ELEMENTO ADOSADO")
            om["ys"].append(_r(a["Y_start"], 3))
            om["ye"].append(_r(a["Y_end"], 3))
            om["z0"].append(_r(a["Z_min"], 3))
            om["z1"].append(_r(a["Z_max"], 3))
            om["d"].append(_r(a["R_max"] * 1000, 1))
    # barrido X–Z (envolvente por cota)
    SW = (CL.get("sweep") or {}).get("variants", {}).get("W", {})
    rows = SW.get("rows") or {}
    mn = SW.get("min") or {}
    sweep = {}
    if rows:
        sweep = {"eL": [_r(v * 1000, 1) for v in rows["eL"]], "eR": [_r(v * 1000, 1) for v in rows["eR"]],
                 "XL": [_r(v, 4) for v in rows["XL"]], "XR": [_r(v, 4) for v in rows["XR"]],
                 "YL": [_r(v, 3) for v in rows["YL"]], "YR": [_r(v, 3) for v in rows["YR"]],
                 "idL": list(rows["idL"]), "idR": list(rows["idR"]),
                 "W": [_r(v, 4) for v in rows["W_env"]], "Wf": [_r(v, 4) for v in rows["W_face_min"]],
                 "Yf": [_r(v, 3) for v in rows["Y_face_min"]]}
    gm = CL.get("gmin") or {}
    bw = CL.get("base_width") or {}
    conc = PR.get("concrete_only") or {}
    summary = {
        "sweep_min": {k: (_r(mn.get(k), 4) if isinstance(mn.get(k), (int, float)) else mn.get(k))
                      for k in ("status", "W_env_min", "Z_row", "dL", "dR", "Y_left", "Y_right", "left_id", "right_id",
                                "Station_left", "Station_right", "W_face_min", "Z_face_min", "Y_face_min")},
        "facing_min": {k: (_r(gm.get(k), 4) if isinstance(gm.get(k), (int, float)) else gm.get(k))
                       for k in ("status", "W_min", "Y", "Z", "Station", "left_id", "right_id", "dL", "dR")},
        "base_width": {k: (_r(bw.get(k), 4) if isinstance(bw.get(k), (int, float)) else bw.get(k))
                       for k in ("status", "W_min", "Y", "Z", "Station", "W_p1", "W_p50", "W_p99")},
        "conc": {str(s): {k: v for k, v in conc.get(s, {}).items() if k != "relief_hist"} for s in (-1, 1)},
        "r_att_mm": _r(float(conc.get("r_att_m", getattr(P, "attach_relief", 0.10))) * 1000, 0),
        "r_lo_mm": _r(float(conc.get("r_lo_m", getattr(P, "attach_relief_lo", 0.05))) * 1000, 0),
        "r_big_mm": _r(float(conc.get("r_big_m", getattr(P, "attach_relief_big", 0.15))) * 1000, 0),
    }
    meta = {"L": L, "h": h, "W": P.ideal_width, "cell": cell, "y0": grid.y0, "z0": grid.z0, "nz": grid.nz,
            "ny": grid.ny, "c10": cell * 4, "origin": P.station_origin, "style": U.STATION_STYLE,
            "bounds": DEV_BOUNDS_MM, "colors": DEV_COLORS, "nodata": NODATA_COLOR, "hidden": HIDDEN_COLOR,
            "zc": [round(float(z), 4) for z in grid.zc], "relief": [1, 5, 10, 20],
            "generated": time.strftime("%Y-%m-%d %H:%M"), "version": getattr(P, "_version", "")}
    data = {"meta": meta, "walls": walls, "prot": cols, "omit": om, "sweep": sweep, "summary": summary}
    import plotly.offline as po
    pjs = po.get_plotlyjs()
    info = _info_html(PR, CL, geo, P, summary, cell)
    page = (_PAGE.replace("__PLOTLYJS__", pjs)
                 .replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
                 .replace("__INFO__", info)
                 .replace("__SUBTITLE__", _html.escape(_subtitle(summary, L, P))))
    with open(out_html, "w", encoding="utf-8") as fh:
        fh.write(page)
    n_p = len(cols["id"])
    log(f"  Visor del barrido de concreto: {n_p:,} protuberancias, {len(om['id']):,} elementos omitidos (capa opcional), "
        f"teselas 2D a {cell*100:.1f} cm, modelo 3D a 10/20 cm ({time.time() - t0:.0f} s)")
    return {"file": out_html, "n_prot": n_p, "n_omitted": len(om["id"])}


def _subtitle(S, L, P):
    m = S["sweep_min"]
    s = f"Tramo 0+000 a {fmt_station(L, P.station_origin, 3)} ({L:.3f} m) · solo concreto"
    if m.get("status") == "OK":
        s += f" · luz de barrido entre paramentos {m['W_env_min']:.3f} m a Z = {m['Z_row']:.2f} m"
    return s


def _info_html(PR, CL, geo, P, S, cell) -> str:
    """Pestaña Resumen y método (HTML estático)."""
    esc = _html.escape
    m, f, b = S["sweep_min"], S["facing_min"], S["base_width"]
    L = geo["length"]
    out = ["<h2>Resumen del barrido completo — solo pared de concreto</h2>"]
    out.append("<p class='mut'>Toda la recámara como un solo bloque (0+000 a "
               f"{esc(fmt_station(L, P.station_origin, 3))}). El sistema de defensas (defensa fija, defensas/elementos en "
               "la línea de agua, elementos horizontales y verticales) y los demás elementos adosados se OMITEN: solo se "
               "analiza la cara de concreto. Resultados de apoyo técnico: requieren validación del rol competente "
               "(no constituyen dictamen ni aprobación).</p>")
    rows = []
    if m.get("status") == "OK":
        rows.append(("Luz de BARRIDO mínima entre paramentos de concreto",
                     f"<b>{m['W_env_min']:.3f} m</b> a Z = {m['Z_row']:.2f} m",
                     f"55 − máx. intrusión izq. a esa cota en todo el tramo ({(m['dL'] or 0)*1000:.1f} mm, "
                     f"{esc(str(m.get('left_id') or 'cara'))}, {esc(str(m.get('Station_left') or ''))}) − máx. der. "
                     f"({(m['dR'] or 0)*1000:.1f} mm, {esc(str(m.get('right_id') or 'cara'))}, "
                     f"{esc(str(m.get('Station_right') or ''))})"))
    if f.get("status") == "OK":
        rows.append(("Luz libre mínima ENFRENTADA (misma Y y Z)", f"<b>{f['W_min']:.3f} m</b>",
                     f"{esc(str(f.get('Station')))}, Z = {f['Z']:.2f} m; izq. {esc(str(f.get('left_id') or 'cara'))} "
                     f"{(f['dL'] or 0)*1000:.1f} mm, der. {esc(str(f.get('right_id') or 'cara'))} {(f['dR'] or 0)*1000:.1f} mm"))
    if b.get("status") == "OK":
        rows.append(("Ancho entre superficies base (escala ≥ 1 m)", f"<b>{b['W_min']:.3f} m</b> (mín.)",
                     f"{esc(str(b.get('Station')))}, Z = {b['Z']:.2f} m; p1/p50/p99 = {b['W_p1']:.3f} / {b['W_p50']:.3f} / "
                     f"{b['W_p99']:.3f} m"))
    out.append("<table class='kv'><tr><th>Indicador</th><th>Valor</th><th>Detalle</th></tr>" +
               "".join(f"<tr><td>{a}</td><td>{v}</td><td>{d}</td></tr>" for a, v, d in rows) + "</table>")
    from .report_html import sweep_definer_note
    nt = sweep_definer_note(PR, CL, P)
    if nt:
        out.append(f"<p class='mut'><b>Nota:</b> {esc(nt)}</p>")
    out.append("<h3>Protuberancias del concreto</h3><table class='kv'><tr><th>Pared</th><th>Protuberancias</th>"
               "<th>Salientes</th><th>Zonas de paramento</th><th>HIGH / MEDIUM / LOW</th><th>Mayor intrusión</th></tr>")
    for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
        pp = PR[side]["prots"]
        t = max(pp, key=lambda p: p["dev_max"]) if pp else None
        out.append(f"<tr><td>{nm}</td><td>{len(pp):,}</td><td>{sum(p['kind'] == 'SALIENTE' for p in pp):,}</td>"
                   f"<td>{sum(p['kind'] == 'PARAMENTO' for p in pp)}</td>"
                   f"<td>{sum(p['confidence'] == 'HIGH' for p in pp):,} / {sum(p['confidence'] == 'MEDIUM' for p in pp):,} / "
                   f"{sum(p['confidence'] == 'LOW' for p in pp):,}</td>"
                   + (f"<td>{esc(t['ID'])}: {t['dev_max']*1000:.1f} mm en {esc(fmt_station(t['max_Y'], P.station_origin, 3))}, "
                      f"Z {t['max_Z']:.2f}</td>" if t else "<td>—</td>")
                   + "</tr>")
    out.append("</table>")
    out.append("<h3>Elementos omitidos (no son concreto)</h3><table class='kv'><tr><th>Pared</th><th>Puntos omitidos</th>"
               "<th>Piezas del inventario completo</th><th>Elementos adosados</th><th>Cara cubierta (NO DATA)</th></tr>")
    for side, nm in ((-1, "Izquierda"), (+1, "Derecha")):
        c = S["conc"].get(str(side), {})
        be = c.get("omitted_by_element", {})
        out.append(f"<tr><td>{nm}</td><td>{c.get('omitted_points', 0):,}</td><td>{c.get('omitted_pieces', 0):,} ("
                   + ", ".join(f"{esc(k.lower())} {v}" for k, v in sorted(be.items())) + ")</td>"
                   f"<td>{c.get('attachment_components', 0)} ("
                   + ", ".join(f"{esc(k)} {v}" for k, v in (c.get('attachment_by_reason') or {}).items()) + ")</td>"
                   f"<td>{c.get('cells_hidden_by_elements', 0):,} celdas de {cell*100:.1f} cm</td></tr>")
    out.append("</table>")
    out.append(f"""<h3>Método (resumen)</h3><ol>
<li><b>Modelo ideal</b>: dos planos paralelos separados {P.ideal_width:.3f} m (±{P.ideal_width/2:.3f} m del plano central). La
desviación d es la distancia perpendicular al plano ideal de cada pared; + = hacia el interior de la recámara.</li>
<li><b>Sistema de defensas</b> (identificado en la nube, interpretación geométrica por confirmar): defensa fija, elementos en la línea
de agua (probables defensas flotantes; su cota cambia con el nivel del agua de cada escaneo), elementos horizontales y verticales
esbeltos. Se omiten sus puntos y, en sus celdas (con una franja de {getattr(P, 'attach_margin', 0.05)*100:.0f} cm), todo punto
sobre la tolerancia; solo queda la cara de concreto visible.</li>
<li><b>Otros elementos adosados</b> (tramos de guías o escaleras interrumpidos por las defensas, anclajes sobre la defensa fija,
herrajes y bordes): núcleos con relieve ≥ {S['r_att_mm']:.0f} mm verticales y esbeltos, con relieve ≥ {S['r_big_mm']:.0f} mm o junto
a las defensas; bordes y herrajes conectados con relieve ≥ {S['r_lo_mm']:.0f} mm; en la banda de la defensa fija (donde el panel
falta o está dañado), todo relieve ≥ {S['r_lo_mm']:.0f} mm. Los umbrales están en el valle entre las dos poblaciones de relieve
observadas (concreto ≈ 10–50 mm; elementos ≈ 150–250 mm).</li>
<li><b>Protuberancias del concreto</b>: se recalculan la rejilla ({cell*100:.1f} cm), la superficie base y la detección solo con puntos
de concreto. Tolerancia = 3σ del ruido local. Se registran todas las protuberancias sobre la tolerancia, incluidas las pequeñas.</li>
<li><b>Barrido</b>: para cada cota Z, envolvente de cada pared = punto de concreto más intrusivo a cualquier Y del tramo; luz de barrido
W(Z) = {P.ideal_width:.0f} − envolvente izq. − envolvente der.</li>
<li><b>Bajo el agua no hay datos</b> (NO DATA); la cara cubierta por una defensa tampoco es visible (se muestra aparte, no se inventa).</li>
</ol>
<p class='mut'>Sistema de referencia y datum vertical no declarados en el archivo: {{{{sistema de referencia y datum vertical · Topografía ACP}}}}.
Tipo de cada elemento omitido: {{{{tipo de elemento adosado · Ingeniería/Mantenimiento ACP}}}}. Las tablas completas están en
03_PROTUBERANCIAS (concreto) y 03_PROTUBERANCIAS/ELEMENTOS_OMITIDOS_DEFENSAS (omitidos).</p>""")
    return "\n".join(out)


_PAGE = r"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Barrido pared de concreto</title>
<style>
:root{--bg:#f1f5f9;--fg:#0f172a;--mut:#64748b;--card:#ffffff;--line:#e2e8f0;--acc:#1d4ed8;--acc2:#dbeafe;--warn:#b91c1c;--sel:#f59e0b}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0b1220;--fg:#e5e7eb;--mut:#94a3b8;--card:#111827;--line:#1f2937;--acc:#60a5fa;--acc2:#1e3a5f;--warn:#f87171}}
:root[data-theme="dark"]{--bg:#0b1220;--fg:#e5e7eb;--mut:#94a3b8;--card:#111827;--line:#1f2937;--acc:#60a5fa;--acc2:#1e3a5f;--warn:#f87171}
*{box-sizing:border-box}html,body{height:100%}body{margin:0;background:var(--bg);color:var(--fg);font:13px/1.4 system-ui,"Segoe UI",Roboto,sans-serif}
#top{display:flex;align-items:center;gap:14px;padding:8px 14px;background:var(--card);border-bottom:1px solid var(--line);flex-wrap:wrap}
#top h1{font-size:16px;margin:0}#top .sub{color:var(--mut);font-size:12px}
#tabs{display:flex;gap:4px;margin-left:auto;flex-wrap:wrap}
#tabs button{border:1px solid var(--line);background:var(--bg);color:var(--fg);padding:6px 12px;border-radius:6px;cursor:pointer;font-weight:600}
#tabs button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
#app{display:flex;height:calc(100vh - 54px);min-height:420px}
#side{width:370px;min-width:300px;border-right:1px solid var(--line);background:var(--card);display:flex;flex-direction:column}
.sec{padding:8px 12px;border-bottom:1px solid var(--line)}
.sec b.t{display:block;margin-bottom:4px}
.row{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin:3px 0}
select,input[type=number],input[type=search],input[type=text]{padding:4px 6px;border:1px solid var(--line);border-radius:5px;background:var(--bg);color:var(--fg);font:inherit}
input[type=search]{width:100%}
label.ck{display:inline-flex;gap:4px;align-items:center;cursor:pointer;margin-right:8px}
#list{flex:1;overflow:auto}
#list table{width:100%;border-collapse:collapse;font-size:12px}
#list th{position:sticky;top:0;background:var(--card);cursor:pointer;user-select:none;border-bottom:1px solid var(--line);text-align:left;padding:4px 6px;white-space:nowrap}
#list td{padding:3px 6px;border-bottom:1px solid var(--line);white-space:nowrap}
#list tr:hover td{background:var(--acc2);cursor:pointer}#list tr.sel td{background:#fde68a;color:#111827}
#det{font-size:12px;max-height:240px;overflow:auto}
#det .id{font-size:15px;font-weight:700}
.chip{display:inline-block;padding:0 6px;border-radius:9px;font-size:11px;border:1px solid var(--line);margin-left:4px}
#main{flex:1;min-width:0;display:flex;flex-direction:column;position:relative}
.tab{display:none;flex:1;min-height:0;flex-direction:column}.tab.on{display:flex}
.bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:6px 10px;background:var(--card);border-bottom:1px solid var(--line)}
.bar button{border:1px solid var(--line);background:var(--bg);color:var(--fg);padding:3px 9px;border-radius:5px;cursor:pointer}
.bar button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
.plot{flex:1;min-height:0;position:relative}
#read{padding:4px 10px;font:12px/1.3 ui-monospace,Consolas,monospace;background:var(--card);border-top:1px solid var(--line);min-height:22px;white-space:nowrap;overflow:hidden}
#legend{display:flex;flex-wrap:wrap;gap:2px 8px;padding:4px 10px;background:var(--card);border-top:1px solid var(--line);font-size:11px}
#legend span i{display:inline-block;width:14px;height:10px;margin-right:3px;vertical-align:-1px;border:1px solid #9ca3af}
.banner{display:none;position:absolute;top:8px;left:50%;transform:translateX(-50%);background:var(--warn);color:#fff;padding:5px 12px;border-radius:6px;font-weight:700;z-index:20;box-shadow:0 2px 8px rgba(0,0,0,.3)}
#info{overflow:auto;padding:14px 20px;background:var(--card)}
table.kv{border-collapse:collapse;margin:6px 0 14px;font-size:12.5px}table.kv td,table.kv th{border:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}
.mut{color:var(--mut)}
#foot{position:fixed;right:8px;bottom:4px;font-size:10.5px;color:var(--mut);background:var(--card);padding:1px 6px;border-radius:4px;opacity:.9;z-index:30}
#busy{display:none;position:absolute;inset:0;background:rgba(255,255,255,.6);z-index:40;align-items:center;justify-content:center;font-weight:700;font-size:15px}
#p2d image{image-rendering:pixelated}
#jserr{display:none;color:#b91c1c}
@media (max-width:820px){#app{flex-direction:column;height:auto}#side{width:100%;height:46vh}#main{height:80vh}}
</style>
<script>__PLOTLYJS__</script>
</head><body>
<div id="top"><div><h1>Barrido completo — pared de CONCRETO (sin defensas)</h1><div class="sub">__SUBTITLE__</div></div>
<div id="tabs"><button data-tab="t2d" class="on">Pared desarrollada (2D)</button><button data-tab="t3d">Modelo 3D</button>
<button data-tab="txz">Barrido X–Z</button><button data-tab="tinfo">Resumen y método</button></div></div>
<div id="app">
<aside id="side">
 <div class="sec"><b class="t">Filtrar protuberancias del concreto</b>
  <div class="row">Pared <select id="fW"><option value="2">Ambas</option><option value="0">Izquierda</option><option value="1">Derecha</option></select>
   Tipo <select id="fK"><option value="A">Todas</option><option value="S">Salientes</option><option value="P">Zonas de paramento</option></select></div>
  <div class="row">Intrusión mínima <input id="fD" type="number" value="0" step="5" style="width:70px"> mm
   <label class="ck"><input type="checkbox" id="fH" checked>HIGH</label><label class="ck"><input type="checkbox" id="fM" checked>MED</label><label class="ck"><input type="checkbox" id="fL" checked>LOW</label></div>
  <div class="row"><input id="q" type="search" placeholder="Buscar ID (L-P0123) o estación (0+125)"></div>
  <div class="row mut" id="cnt"></div></div>
 <div id="list"></div>
 <div class="sec" id="det"><span class="mut">Haz clic en una protuberancia (lista, 2D o 3D) para ver su detalle y ubicarla.</span></div>
</aside>
<main id="main"><div id="busy">Construyendo…</div>
 <section class="tab on" id="t2d">
  <div class="bar">
   <span>Pared</span><select id="wSel"><option value="2">Ambas</option><option value="0">Izquierda</option><option value="1">Derecha</option></select>
   <span>Color</span><select id="qSel"><option value="d">Desviación máx. respecto del plano ideal</option><option value="r">Relieve sobre la superficie base</option></select>
   <span>Ventana</span><button data-win="5">5 m</button><button data-win="10">10 m</button><button data-win="25">25 m</button><button data-win="50">50 m</button><button data-win="100">100 m</button><button data-win="0" class="on">Todo</button>
   <button id="pl">◀</button><button id="pr">▶</button>
   <span>Ir a estación</span><input id="go" type="text" placeholder="0+125" style="width:84px"><button id="goB">Ir</button>
   <button id="one">Escala 1:1</button>
   <label class="ck"><input type="checkbox" id="cbBox">Contornos</label>
   <label class="ck"><input type="checkbox" id="cbLab" checked>Etiquetas</label>
   <label class="ck"><input type="checkbox" id="cbOm">Elementos omitidos</label>
  </div>
  <div class="plot" id="p2d"></div>
  <div id="read">Mueve el cursor sobre la pared para leer estación, cota y desviación.</div>
  <div id="legend"></div>
 </section>
 <section class="tab" id="t3d">
  <div class="bar">
   <span>Relieve</span><span id="relB"></span>
   <span>Escala vertical</span><button data-vz="1">×1</button><button data-vz="2" class="on">×2</button><button data-vz="4">×4</button>
   <span>Malla</span><select id="res3"><option value="2">20 cm (rápida)</option><option value="1">10 cm (detalle)</option></select>
   <label class="ck"><input type="checkbox" id="cbIdeal" checked>Planos ideales</label>
   <label class="ck"><input type="checkbox" id="cbSt" checked>Marcas de estación</label>
   <label class="ck"><input type="checkbox" id="cbP3" checked>Protuberancias</label>
   <button id="home3">Vista general</button>
  </div>
  <div class="plot" id="p3d"><div class="banner" id="ban3"></div></div>
 </section>
 <section class="tab" id="txz">
  <div class="bar"><span class="mut">Proyección de TODOS los puntos de concreto del tramo sobre un plano transversal (un solo bloque). Gris = densidad de
  puntos; rojo = envolvente (punto más intrusivo a cada cota en cualquier Y); azul = cara típica (mediana); línea roja discontinua = plano ideal.</span></div>
  <div class="plot" id="pxz"></div>
 </section>
 <section class="tab" id="tinfo"><div id="info">__INFO__</div></section>
</main></div>
<div id="foot">Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2) · Uso interno ACP · Requiere validación técnica</div>
<div id="jserr"></div><div id="status" style="display:none">loading</div>
<script>
window.onerror = function(msg, src, line, col){ const e = document.getElementById('jserr'); e.style.display='block';
  e.textContent += 'JSERROR: ' + msg + ' @' + line + ':' + col + '\n'; };
const DATA = __DATA__;
const M = DATA.meta, H = M.h;
const WN = ['Izquierda', 'Derecha'];
const WK = ['L', 'R'];
// ---------- utilidades
function b64i16(s){ const b = atob(s); const u = new Uint8Array(b.length); for (let i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return new Int16Array(u.buffer); }
function station(y, dec){ let s = y + M.origin; const neg = s < 0; s = Math.abs(s); let km = Math.floor(s/1000); let m = s - km*1000;
  let ms = dec ? m.toFixed(dec).padStart(4+dec, '0') : String(Math.round(m)).padStart(3, '0');
  if (parseFloat(ms) >= 1000) { km += 1; ms = dec ? (0).toFixed(dec).padStart(4+dec,'0') : '000'; }
  return (neg?'-':'') + km + (M.style==='k'?'K+':'+') + ms; }
function parseStation(t){ t = String(t).trim().toUpperCase().replace(',', '.'); if (!t) return NaN;
  const m = t.match(/^(-?\d+)\s*K?\+\s*(\d+(?:\.\d+)?)$/); if (m) return parseFloat(m[1])*1000 + parseFloat(m[2]) - M.origin;
  const v = parseFloat(t); return isFinite(v) ? v - M.origin : NaN; }
function clsColor(mm){ if (mm === null || !isFinite(mm)) return M.nodata; const b = M.bounds; for (let i=1;i<b.length-1;i++) if (mm < b[i]) return M.colors[i-1]; return M.colors[M.colors.length-1]; }
function fmt(v, n){ return (v===null || v===undefined || !isFinite(v)) ? '—' : Number(v).toFixed(n); }
function busy(on){ document.getElementById('busy').style.display = on ? 'flex' : 'none'; }
// ---------- protuberancias
const P = DATA.prot, NP = P.id.length;
let filt = [], sortKey = 'd', sortDir = -1, selIdx = -1;
function applyFilter(){
  const w = parseInt(document.getElementById('fW').value), k = document.getElementById('fK').value;
  const dmin = parseFloat(document.getElementById('fD').value) || -1e9;
  const cf = {H: document.getElementById('fH').checked, M: document.getElementById('fM').checked, L: document.getElementById('fL').checked};
  const q = document.getElementById('q').value.trim().toUpperCase();
  let qy = NaN; if (q && /^[-\d.,K+\s]+$/.test(q)) qy = parseStation(q);
  filt = [];
  for (let i=0;i<NP;i++){
    if (w !== 2 && P.w[i] !== w) continue; if (k !== 'A' && P.k[i] !== k) continue;
    if (!(P.d[i] >= dmin)) continue; if (!cf[P.c[i]]) continue;
    if (q){ if (isFinite(qy)) { if (Math.abs(P.y[i] - qy) > 2.5) continue; } else if (!P.id[i].toUpperCase().includes(q) && !(P.full[i]||'').toUpperCase().includes(q)) continue; }
    filt.push(i);
  }
  sortList(); renderList(); updateMarkers2d(); updateMarkers3d();
}
function sortList(){ const key = sortKey; filt.sort((a,b)=>{ let va = key==='id'?P.id[a]:P[key][a], vb = key==='id'?P.id[b]:P[key][b];
  if (va===vb) return 0; return (va > vb ? 1 : -1) * sortDir; }); }
function renderList(){
  const n = filt.length, lim = Math.min(n, 1500);
  document.getElementById('cnt').textContent = `${n.toLocaleString('es')} de ${NP.toLocaleString('es')} protuberancias` + (n>lim?` (lista: primeras ${lim})`:'');
  const hd = [['id','ID'],['w','Pared'],['y','Estación'],['z','Z (m)'],['d','Intrusión'],['r','Relieve'],['c','Conf.']];
  let h = '<table><thead><tr>' + hd.map(([k,t])=>`<th data-k="${k}">${t}${sortKey===k?(sortDir<0?' ▼':' ▲'):''}</th>`).join('') + '</tr></thead><tbody>';
  for (let t=0;t<lim;t++){ const i = filt[t];
    h += `<tr data-i="${i}"${i===selIdx?' class="sel"':''}><td>${P.id[i]}</td><td>${P.w[i]?'Der':'Izq'}</td><td>${P.st[i]}</td><td>${fmt(P.z[i],2)}</td><td>${fmt(P.d[i],1)} mm</td><td>${fmt(P.r[i],1)} mm</td><td>${P.c[i]}</td></tr>`; }
  h += '</tbody></table>';
  const el = document.getElementById('list'); el.innerHTML = h;
  el.querySelectorAll('th').forEach(th => th.onclick = () => { const k = th.dataset.k; if (sortKey===k) sortDir=-sortDir; else { sortKey=k; sortDir = (k==='d'||k==='r')?-1:1; } sortList(); renderList(); });
  el.querySelectorAll('tr[data-i]').forEach(tr => tr.onclick = () => select(parseInt(tr.dataset.i), true));
}
function select(i, locate){
  selIdx = i;
  document.querySelectorAll('#list tr.sel').forEach(t=>t.classList.remove('sel'));
  const tr = document.querySelector(`#list tr[data-i="${i}"]`); if (tr) tr.classList.add('sel');
  const kind = P.k[i]==='P' ? 'zona de invasión del paramento' : 'saliente del concreto';
  document.getElementById('det').innerHTML = `<div class="id">${P.id[i]}<span class="chip">${kind}</span><span class="chip">${P.c[i]==='H'?'HIGH':P.c[i]==='M'?'MEDIUM':'LOW'}</span></div>
  Pared <b>${WN[P.w[i]]}</b> · estación del máximo <b>${P.st[i]}</b><br>
  Punto de máxima intrusión: X=${fmt(P.x[i],3)} · Y=${fmt(P.y[i],3)} · Z=${fmt(P.z[i],3)} m<br>
  <b>Intrusión respecto del plano ideal = ${fmt(P.d[i],1)} mm</b> · relieve sobre la base ${fmt(P.r[i],1)} mm (mediano ${fmt(P.rm[i],1)})<br>
  Extensión: Y ${fmt(P.ys[i],3)}–${fmt(P.ye[i],3)} m (${fmt(P.ye[i]-P.ys[i],2)} m) · Z ${fmt(P.z0[i],2)}–${fmt(P.z1[i],2)} m · área ${fmt(P.a[i],3)} m² · ${P.n[i]} puntos<br>
  ${P.full[i]?'ID en el inventario completo (con defensas): '+P.full[i]+'<br>':''}${P.nt[i]?'<span class="mut">'+P.nt[i]+'</span><br>':''}
  <div class="row" style="margin-top:4px"><button onclick="locate2d(${i})">Ver en 2D</button><button onclick="locate3d(${i})">Ver en 3D</button></div>`;
  updateSel2d(); updateSel3d();
  if (locate){ if (curTab==='t3d') locate3d(i); else { if (curTab!=='t2d') showTab('t2d'); locate2d(i); } }
}
// ---------- 2D
const gd2 = document.getElementById('p2d');
let wMode = 2, qMode = 'd', win = 0, built2 = false, xr = [0, M.L];
const axesOf = () => wMode === 2 ? [['y', 0], ['y2', 1]] : [['y', wMode]];
function images(){ const im = []; for (const [ax, w] of axesOf()){ const W = DATA.walls[WK[w]];
  for (const t of (qMode==='d'?W.tiles_d:W.tiles_r)) im.push({source:t.src, xref:'x', yref:ax, x:t.x, y:t.y, sizex:t.sx, sizey:t.sy,
    xanchor:'left', yanchor:'top', sizing:'stretch', layer:'below'}); } return im; }
function niceStep(span, target){ const st = [0.1,0.2,0.5,1,2,5,10,20,25,50,100,200,500]; for (const s of st) if (span / s <= target) return s; return 1000; }
function ticks(r){ const span = r[1]-r[0]; const s = niceStep(span, 12); const dec = s < 1 ? 1 : 0; const tv = [], tt = [];
  for (let v = Math.ceil(r[0]/s)*s; v <= r[1] + 1e-9; v += s){ const vv = Math.round(v*1000)/1000; tv.push(vv); tt.push(station(vv, dec)); }
  const ms = s/5, mv = []; for (let v = Math.ceil(r[0]/ms)*ms; v <= r[1]; v += ms) mv.push(Math.round(v*1000)/1000);
  return {tv, tt, mv}; }
function markerArrays(w){ const xs=[], ys=[], cs=[], ss=[], cd=[], sy=[], lw=[];
  for (const i of filt){ if (P.w[i] !== w) continue; xs.push(P.y[i]); ys.push(P.z[i]); cs.push(clsColor(P.d[i]));
    const d = P.d[i]; ss.push(d < 25 ? 3 : d < 50 ? 5 : d < 75 ? 7 : d < 100 ? 9 : 12); lw.push(d < 50 ? 0.3 : 1.1);
    cd.push(i); sy.push(P.k[i]==='P'?'square':'circle'); }
  return {xs, ys, cs, ss, cd, sy, lw}; }
function boxArrays(w){ const xs=[], ys=[]; for (const i of filt){ if (P.w[i] !== w) continue; const a=P.ys[i], b=P.ye[i], c=P.z0[i], d=P.z1[i];
  xs.push(a,b,b,a,a,null); ys.push(c,c,d,d,c,null); } return {xs, ys}; }
function omitArrays(w){ const O = DATA.omit, xs=[], ys=[], tx=[]; for (let i=0;i<O.id.length;i++){ if (O.w[i]!==w) continue;
  const a=O.ys[i], b=O.ye[i], c=O.z0[i], d=O.z1[i]; xs.push(a,b,b,a,a,null); ys.push(c,c,d,d,c,null); } return {xs, ys}; }
let tr2 = {};   // índices de trazas
function build2d(){
  const traces = []; tr2 = {mk:{}, bx:{}, om:{}, lb:{}, sel:{}};
  const lay = {margin:{l:62,r:14,t:26,b:58}, showlegend:false, hovermode:'closest', dragmode:'zoom', uirevision:'k',
    paper_bgcolor:'rgba(0,0,0,0)', plot_bgcolor:'#ffffff', images: images(),
    xaxis:{range:xr.slice(), title:{text:'Estación (km+m): distancia a lo largo de la recámara desde el extremo NO (Y = 0)'}, showgrid:true, gridcolor:'rgba(15,23,42,.35)', zeroline:false, ticks:'outside', minor:{showgrid:true, gridcolor:'rgba(15,23,42,.12)'}},
    annotations:[]};
  const ax = axesOf();
  const z0 = M.z0, z1 = M.z0 + M.nz*M.cell;
  ax.forEach(([a, w], k) => {
    const dom = ax.length === 2 ? (k === 0 ? [0.53, 1] : [0, 0.47]) : [0, 1];
    lay[a === 'y' ? 'yaxis' : 'yaxis2'] = {domain: dom, anchor:'x', range:[z0, z1], title:{text:'Z (m)'}, showgrid:true, gridcolor:'rgba(15,23,42,.18)', zeroline:false, ticks:'outside', dtick:1};
    lay.annotations.push({xref:'paper', yref:'paper', x:0, y:dom[1], yanchor:'bottom', xanchor:'left', showarrow:false,
      text:`<b>PARED ${WN[w].toUpperCase()}</b> — vista desde el interior de la recámara (cara de concreto; defensas omitidas)`, font:{size:12}});
    const m = markerArrays(w);
    traces.push({type:'scattergl', mode:'markers', x:m.xs, y:m.ys, xaxis:'x', yaxis:a, customdata:m.cd,
      marker:{color:m.cs, size:m.ss, symbol:m.sy, opacity:0.9, line:{width:m.lw, color:'#111827'}}, hoverinfo:'none', name:'prot'+w});
    tr2.mk[w] = traces.length - 1;
    const b = boxArrays(w);
    traces.push({type:'scattergl', mode:'lines', x:b.xs, y:b.ys, xaxis:'x', yaxis:a, line:{color:'#111827', width:1}, hoverinfo:'skip', visible: document.getElementById('cbBox').checked});
    tr2.bx[w] = traces.length - 1;
    const o = omitArrays(w);
    traces.push({type:'scattergl', mode:'lines', x:o.xs, y:o.ys, xaxis:'x', yaxis:a, line:{color:'#4f46e5', width:1.2}, hoverinfo:'skip', visible: document.getElementById('cbOm').checked});
    tr2.om[w] = traces.length - 1;
    traces.push({type:'scatter', mode:'text', x:[], y:[], text:[], xaxis:'x', yaxis:a, textposition:'top center', textfont:{size:10, color:'#111827'}, hoverinfo:'skip', cliponaxis:true});
    tr2.lb[w] = traces.length - 1;
    traces.push({type:'scatter', mode:'markers', x:[], y:[], xaxis:'x', yaxis:a, marker:{size:22, color:'rgba(0,0,0,0)', line:{width:3, color:'#f59e0b'}}, hoverinfo:'skip'});
    tr2.sel[w] = traces.length - 1;
  });
  lay.xaxis.anchor = ax.length === 2 ? 'y2' : 'y';
  const t = ticks(xr); lay.xaxis.tickmode = 'array'; lay.xaxis.tickvals = t.tv; lay.xaxis.ticktext = t.tt; lay.xaxis.minor.tickvals = t.mv; lay.xaxis.minor.tickmode = 'array';
  Plotly.react(gd2, traces, lay, {displaylogo:false, responsive:true, scrollZoom:true, modeBarButtonsToRemove:['select2d','lasso2d','autoScale2d']});
  if (!built2){ built2 = true;
    gd2.on('plotly_relayout', ev => { if (ev && ('xaxis.tickvals' in ev)) return; const r = gd2._fullLayout.xaxis.range; xr = [r[0], r[1]]; refreshTicks(); });
    gd2.on('plotly_hover', ev => { const p = ev.points && ev.points[0]; if (p && p.customdata !== undefined) showHover(p.customdata); });
    gd2.on('plotly_click', ev => { const p = ev.points && ev.points[0]; if (p && p.customdata !== undefined) select(p.customdata, false); });
    gd2.addEventListener('mousemove', readout);
  }
  refreshTicks(); updateSel2d();
}
let tickBusy = false;
function refreshTicks(){ if (tickBusy) return; tickBusy = true; const t = ticks(xr);
  const upd = {'xaxis.tickvals': t.tv, 'xaxis.ticktext': t.tt, 'xaxis.minor.tickvals': t.mv};
  Plotly.relayout(gd2, upd).then(() => { tickBusy = false; updateLabels(); }, () => { tickBusy = false; }); }
function updateLabels(){
  const on = document.getElementById('cbLab').checked; const span = xr[1] - xr[0];
  for (const [a, w] of axesOf()){ const idx = tr2.lb[w]; if (idx === undefined) continue;
    let c = []; if (on) { const cand = []; for (const i of filt) if (P.w[i]===w && P.y[i] >= xr[0] && P.y[i] <= xr[1]) cand.push(i);
      cand.sort((a_, b_) => P.d[b_] - P.d[a_]); const lim = span <= 30 ? 80 : span <= 120 ? 40 : 25, dx = span * 0.035;
      for (const i of cand){ if (c.length >= lim) break;                       // sin superponer rótulos vecinos
        if (c.some(j => Math.abs(P.y[j] - P.y[i]) < dx && Math.abs(P.z[j] - P.z[i]) < 0.7)) continue; c.push(i); } }
    Plotly.restyle(gd2, {x:[c.map(i=>P.y[i])], y:[c.map(i=>P.z[i])], text:[c.map(i=>P.id[i] + ' ' + Math.round(P.d[i]) + ' mm')]}, [idx]); }
}
function updateMarkers2d(){ if (!built2) return; for (const [a, w] of axesOf()){ const m = markerArrays(w), b = boxArrays(w);
  Plotly.restyle(gd2, {x:[m.xs], y:[m.ys], customdata:[m.cd], 'marker.color':[m.cs], 'marker.size':[m.ss], 'marker.symbol':[m.sy],
    'marker.line.width':[m.lw]}, [tr2.mk[w]]);
  Plotly.restyle(gd2, {x:[b.xs], y:[b.ys]}, [tr2.bx[w]]); } updateLabels(); }
function updateSel2d(){ if (!built2) return; for (const [a, w] of axesOf()){ const on = selIdx >= 0 && P.w[selIdx] === w;
  Plotly.restyle(gd2, {x:[on?[P.y[selIdx]]:[]], y:[on?[P.z[selIdx]]:[]]}, [tr2.sel[w]]); } }
function setRange(a, b){ if (b - a < 0.5) b = a + 0.5; xr = [a, b]; Plotly.relayout(gd2, {'xaxis.range': [a, b]}); }
function setWin(wd){ win = wd; document.querySelectorAll('[data-win]').forEach(b => b.classList.toggle('on', parseFloat(b.dataset.win) === wd));
  if (!wd){ setRange(0, M.L); return; } const c = (xr[0] + xr[1]) / 2; setRange(Math.max(0, Math.min(M.L - wd, c - wd/2)), Math.max(0, Math.min(M.L - wd, c - wd/2)) + wd); }
function locate2d(i){ if (curTab !== 't2d') showTab('t2d'); if (wMode !== 2 && wMode !== P.w[i]) { wMode = 2; document.getElementById('wSel').value = '2'; build2d(); }
  const wd = Math.max(8, Math.min(40, (P.ye[i]-P.ys[i]) * 3 + 6)); const c = P.y[i];
  setRange(c - wd/2, c + wd/2); }
const hoverBox = document.getElementById('read');
function showHover(i){ hoverBox.innerHTML = `<b>${P.id[i]}</b> · ${WN[P.w[i]]} · est. ${P.st[i]} · Z ${fmt(P.z[i],2)} m · <b>intrusión ${fmt(P.d[i],1)} mm</b> · relieve ${fmt(P.r[i],1)} mm · ${P.c[i]==='H'?'HIGH':P.c[i]==='M'?'MEDIUM':'LOW'} · Y ${fmt(P.ys[i],2)}–${fmt(P.ye[i],2)} m`; }
const G10 = {}; function g10(w){ if (!G10[w]) { const W = DATA.walls[WK[w]]; G10[w] = {d: b64i16(W.d10), m: b64i16(W.m10), r: b64i16(W.r10), ny: W.ny10, nz: W.nz10}; } return G10[w]; }
function readout(ev){ const fl = gd2._fullLayout; if (!fl || !fl.xaxis) return; const xa = fl.xaxis; const rc = gd2.getBoundingClientRect();
  const px = ev.clientX - rc.left - xa._offset; if (px < 0 || px > xa._length) return;
  for (const [a, w] of axesOf()){ const ya = fl[a === 'y' ? 'yaxis' : 'yaxis2']; const py = ev.clientY - rc.top - ya._offset;
    if (py < 0 || py > ya._length) continue; const Y = xa.p2l(px), Z = ya.p2l(py);
    const g = g10(w); const iy = Math.floor((Y - M.y0) / M.c10), iz = Math.floor((Z - M.z0) / M.c10);
    let txt = `Pared ${WN[w].toLowerCase()} · estación <b>${station(Y, 2)}</b> (Y = ${Y.toFixed(2)} m) · Z = ${Z.toFixed(2)} m · `;
    if (iy >= 0 && iy < g.ny && iz >= 0 && iz < g.nz){ const k = iz * g.ny + iy, v = g.d[k];
      if (v === -32768) txt += 'NO DATA (sin retornos: agua o fuera del escaneo)'; else if (v === -32767) txt += 'cara cubierta por un elemento omitido (defensa): no visible';
      else txt += `bloque 10 cm: d máx <b>${v} mm</b> · d mediana ${g.m[k]} mm · relieve máx ${g.r[k]} mm`; } else txt += 'fuera de la rejilla';
    hoverBox.innerHTML = txt; return; } }
function legend(){ const b = M.bounds, el = document.getElementById('legend'); let h = '<b style="margin-right:6px">Color (mm):</b>';
  for (let i=0;i<M.colors.length;i++){ const lo = b[i], hi = b[i+1]; const t = i===0 ? `≤ ${hi}` : i===M.colors.length-1 ? `> ${lo}` : `${lo} a ${hi}`;
    h += `<span><i style="background:${M.colors[i]}"></i>${t}</span>`; }
  h += `<span><i style="background:${M.nodata}"></i>NO DATA</span><span><i style="background:${M.hidden}"></i>cara cubierta por defensa/elemento omitido</span>`;
  h += '<span class="mut">· marcador = punto de máxima intrusión (tamaño según intrusión; cuadrado = zona de paramento)</span>'; el.innerHTML = h; }
// ---------- 3D
const gd3 = document.getElementById('p3d');
let built3 = false, relief = 1, vz = 2, res3 = 2, tr3 = {};
const C3 = [-100, 250];                       // rango de color del modelo 3D (mm): clases del concreto
const EYE0 = {x: 1.75, y: -2.15, z: 0.95};
function meshOf(w, f, step){ const g = g10(w), side = w ? 1 : -1; const ny = Math.floor(g.ny / step), nz = Math.floor(g.nz / step), c = M.c10 * step;
  const D = new Float32Array(ny*nz), C = new Float32Array(ny*nz); const id = new Int32Array(ny*nz).fill(-1);
  let nv = 0;
  for (let iz=0; iz<nz; iz++) for (let iy=0; iy<ny; iy++){ let s=0, n=0, mx=-1e9;
    for (let a=0;a<step;a++) for (let b=0;b<step;b++){ const k = (iz*step+a)*g.ny + iy*step+b; const v = g.m[k]; if (v > -32767){ s += v; n++; const x = g.d[k]; if (x > mx) mx = x; } }
    const k2 = iz*ny + iy; if (n){ D[k2] = s/n; C[k2] = mx; id[k2] = nv++; } }
  const X = new Float32Array(nv), Y = new Float32Array(nv), Z = new Float32Array(nv), I = new Float32Array(nv), DV = new Float32Array(nv);
  for (let iz=0; iz<nz; iz++) for (let iy=0; iy<ny; iy++){ const k2 = iz*ny+iy, v = id[k2]; if (v < 0) continue;
    const dm = D[k2] / 1000; DV[v] = dm; X[v] = side < 0 ? (-H + f*dm) : (H - f*dm); Y[v] = M.y0 + (iy + 0.5) * c; Z[v] = M.z0 + (iz + 0.5) * c; I[v] = C[k2]; }
  const fi = [], fj = [], fk = []; const thr = 3 * c;
  for (let iz=0; iz<nz-1; iz++) for (let iy=0; iy<ny-1; iy++){ const a = id[iz*ny+iy], b = id[iz*ny+iy+1], cc = id[(iz+1)*ny+iy+1], d = id[(iz+1)*ny+iy];
    if (a<0||b<0||cc<0||d<0) continue; const da=DV[a], db=DV[b], dc=DV[cc], dd=DV[d];
    if (Math.max(da,db,dc,dd) - Math.min(da,db,dc,dd) > thr) continue; fi.push(a, a); fj.push(b, cc); fk.push(cc, d); }
  return {X, Y, Z, I, DV, side, i: Int32Array.from(fi), j: Int32Array.from(fj), k: Int32Array.from(fk)}; }
function colorscale(lo, hi){ const b = M.bounds.map(v => Math.max(lo, Math.min(hi, v))); const cs = [];
  for (let i=0;i<M.colors.length;i++){ cs.push([(b[i]-lo)/(hi-lo), M.colors[i]]); cs.push([(b[i+1]-lo)/(hi-lo), M.colors[i]]); }
  cs[0][0] = 0; cs[cs.length-1][0] = 1; return cs; }
let meshes = {};
function zTop(){ return Math.max(DATA.walls.L.top_z || 0, DATA.walls.R.top_z || 0, M.z0 + M.nz * M.cell - 0.2); }
function build3d(){
  busy(true);
  setTimeout(() => {
    const cs = colorscale(C3[0], C3[1]), traces = []; tr3 = {mesh:[], ideal:[], st:[], mk:[], sel:-1};
    const zt = zTop(), z0 = M.z0;
    for (const w of [0, 1]){ const m = meshOf(w, relief, res3); meshes[w] = m;
      traces.push({type:'mesh3d', x:m.X, y:m.Y, z:m.Z, i:m.i, j:m.j, k:m.k, intensity:m.I, colorscale:cs, cmin:C3[0], cmax:C3[1],
        showscale: w===0, colorbar:{title:{text:'d máx (mm)'}, len:0.55, x:1.0}, flatshading:true, name:'Pared de concreto ' + WN[w].toLowerCase(),
        lighting:{ambient:0.6, diffuse:0.7, specular:0.05}, hovertemplate:'Pared ' + WN[w].toLowerCase() + '<br>Y=%{y:.2f} m<br>Z=%{z:.2f} m<br>d máx=%{intensity:.0f} mm<extra></extra>'});
      tr3.mesh.push(traces.length - 1); }
    for (const x of [-H, H]){ traces.push({type:'mesh3d', x:[x,x,x,x], y:[0,M.L,M.L,0], z:[z0,z0,zt,zt], i:[0,0], j:[1,2], k:[2,3], color:'#dc2626', opacity:0.16, hoverinfo:'skip', name:'Plano ideal'}); tr3.ideal.push(traces.length-1); }
    // marcas de estación
    const lx=[], ly=[], lz=[], tx=[], Lx=[], Ly=[], Lz=[], Tx=[], kx=[], ky=[], kz=[];
    for (const side of [-1, 1]){ const x = side * (H + 0.6);
      kx.push(x, x, null); ky.push(0, M.L, null); kz.push(zt + 0.25, zt + 0.25, null);
      for (let s = 0; s <= M.L + 1e-6; s += 5){ const big = Math.abs(s % 50) < 1e-6, mid = Math.abs(s % 10) < 1e-6;
        kx.push(x, x, null); ky.push(s, s, null); kz.push(zt + 0.25, zt + (big ? 1.6 : mid ? 1.0 : 0.6), null);
        if (big){ Lx.push(x); Ly.push(s); Lz.push(zt + 2.1); Tx.push('<b>' + station(s, 0) + '</b>'); }
        else if (mid){ lx.push(x); ly.push(s); lz.push(zt + 1.35); tx.push(station(s, 0)); } }
      for (let z = Math.ceil(z0); z <= zt; z += 1){ lx.push(side * (H + 0.6)); ly.push(-4); lz.push(z); tx.push('Z ' + z); } }
    traces.push({type:'scatter3d', mode:'lines', x:kx, y:ky, z:kz, line:{color:'#111827', width:3}, hoverinfo:'skip', name:'Marcas cada 5 m'}); tr3.st.push(traces.length-1);
    traces.push({type:'scatter3d', mode:'text', x:lx, y:ly, z:lz, text:tx, textfont:{size:10, color:'#111827'}, hoverinfo:'skip', name:'Estación cada 10 m'}); tr3.st.push(traces.length-1);
    traces.push({type:'scatter3d', mode:'text', x:Lx, y:Ly, z:Lz, text:Tx, textfont:{size:13, color:'#1d4ed8'}, hoverinfo:'skip', name:'Estación cada 50 m'}); tr3.st.push(traces.length-1);
    const mk = markers3d(); traces.push(mk); tr3.mk = traces.length - 1;
    traces.push({type:'scatter3d', mode:'markers', x:[], y:[], z:[], marker:{size:12, color:'rgba(245,158,11,0.25)', line:{width:2, color:'#f59e0b'}}, hoverinfo:'skip', name:'Selección'}); tr3.sel = traces.length - 1;
    const lay = {margin:{l:0,r:0,t:0,b:0}, showlegend:false, uirevision:'k3', paper_bgcolor:'rgba(0,0,0,0)', scene: sceneLayout()};
    Plotly.react(gd3, traces, lay, {displaylogo:false, responsive:true});
    if (!built3){ built3 = true; gd3.on('plotly_click', ev => { const p = ev.points && ev.points[0]; if (p && p.curveNumber === tr3.mk && p.customdata !== undefined) select(p.customdata, false); }); }
    banner3(); updateSel3d(); busy(false);
  }, 30);
}
function aspect(){ const rx = 2*H + 4, ry = M.L, rz = (zTop() + 3 - M.z0); const mx = Math.max(rx, ry, rz); return {x: rx/mx*4, y: ry/mx*4, z: rz/mx*4*vz}; }
function sceneLayout(){ return {xaxis:{title:{text:'X (m)'}, range:[-H-3, H+3]}, yaxis:{title:{text:'Y (m) = estación'}, range:[-6, M.L+2]},
  zaxis:{title:{text:'Z (m)'}, range:[M.z0 - 0.5, zTop() + 3]}, aspectmode:'manual', aspectratio: aspect(), camera:{eye:EYE0}}; }
function markers3d(){ const xs=[], ys=[], zs=[], cs=[], ss=[], cd=[], tt=[];
  for (const i of filt){ const side = P.w[i] ? 1 : -1; const dv = P.d[i] / 1000; xs.push(side < 0 ? (-H + relief*dv) : (H - relief*dv)); ys.push(P.y[i]); zs.push(P.z[i]);
    cs.push(clsColor(P.d[i])); const d = P.d[i]; ss.push(d < 25 ? 2.5 : d < 50 ? 3.5 : d < 100 ? 5 : 7); cd.push(i);
    tt.push(`<b>${P.id[i]}</b> · ${WN[P.w[i]]}<br>Estación ${P.st[i]} · Z ${fmt(P.z[i],2)} m<br>Intrusión ${fmt(P.d[i],1)} mm · relieve ${fmt(P.r[i],1)} mm`); }
  return {type:'scatter3d', mode:'markers', x:xs, y:ys, z:zs, customdata:cd, text:tt, hovertemplate:'%{text}<extra></extra>', name:'Protuberancias',
    marker:{size:ss, color:cs, line:{width:0.5, color:'#111827'}}, visible: document.getElementById('cbP3').checked}; }
function updateMarkers3d(){ if (!built3) return; const m = markers3d();
  Plotly.restyle(gd3, {x:[m.x], y:[m.y], z:[m.z], customdata:[m.customdata], text:[m.text], 'marker.size':[m.marker.size], 'marker.color':[m.marker.color]}, [tr3.mk]); }
function updateSel3d(){ if (!built3) return; if (selIdx < 0){ Plotly.restyle(gd3, {x:[[]], y:[[]], z:[[]]}, [tr3.sel]); return; }
  const i = selIdx, side = P.w[i] ? 1 : -1, dv = P.d[i]/1000; const x = side < 0 ? (-H + relief*dv) : (H - relief*dv);
  Plotly.restyle(gd3, {x:[[x]], y:[[P.y[i]]], z:[[P.z[i]]]}, [tr3.sel]); }
function setRelief(f){ relief = f; document.querySelectorAll('[data-rel]').forEach(b => b.classList.toggle('on', parseFloat(b.dataset.rel) === f));
  if (!built3) return; for (const w of [0, 1]){ const m = meshes[w]; const X = new Float32Array(m.DV.length);
    for (let v=0; v<m.DV.length; v++) X[v] = m.side < 0 ? (-H + f*m.DV[v]) : (H - f*m.DV[v]);
    Plotly.restyle(gd3, {x:[X]}, [tr3.mesh[w]]); } updateMarkers3d(); updateSel3d(); banner3(); }
function banner3(){ const b = document.getElementById('ban3'); const parts = [];
  if (relief !== 1) parts.push('RELIEVE ×' + relief); if (vz !== 1) parts.push('ESCALA VERTICAL ×' + vz);
  b.style.display = parts.length ? 'block' : 'none'; b.textContent = 'EXAGERACIÓN VISUAL (' + parts.join(' · ') + ') — NO USAR PARA MEDIR'; }
function locate3d(i){ if (curTab !== 't3d') showTab('t3d'); const go = () => { const a = aspect(); const side = P.w[i] ? 1 : -1; const dv = P.d[i]/1000;
    const x = side < 0 ? (-H + relief*dv) : (H - relief*dv); const xr_ = [-H-3, H+3], yr_ = [-6, M.L+2], zr_ = [M.z0 - 0.5, zTop() + 3];
    const n = (v, r, s) => ((v - (r[0]+r[1])/2) / (r[1]-r[0])) * s;
    const c = {x: n(x, xr_, a.x), y: n(P.y[i], yr_, a.y), z: n(P.z[i], zr_, a.z)};
    const e = {x: c.x - side*0.22, y: c.y - 0.12, z: c.z + 0.08};
    Plotly.relayout(gd3, {'scene.camera.center': c, 'scene.camera.eye': e}); };
  if (!built3) { build3d(); setTimeout(go, 400); } else go(); }
// ---------- X–Z
const gdx = document.getElementById('pxz'); let builtx = false;
function buildXZ(){ const S = DATA.sweep, zc = M.zc; const traces = []; const ann = []; const shapes = [];
  const z0 = M.z0, z1 = M.z0 + M.nz*M.cell; const imgs = [];
  [['L', 'x', 0], ['R', 'x3', 1]].forEach(([wk, ax, w]) => { const W = DATA.walls[wk], ideal = w ? H : -H;
    imgs.push({source:W.dens.src, xref:ax, yref:'y', x:W.dens.x0, y:z1, sizex:W.dens.x1 - W.dens.x0, sizey:z1 - z0, xanchor:'left', yanchor:'top', sizing:'stretch', layer:'below'});
    const ex = w ? S.XR : S.XL, ey = w ? S.YR : S.YL, ei = w ? S.idR : S.idL, ed = w ? S.eR : S.eL;
    const cd = zc.map((z, k) => [ei[k] || 'cara', ey[k] === null ? '—' : station(ey[k], 2), ed[k] === null ? '—' : ed[k].toFixed(1)]);
    traces.push({type:'scatter', mode:'lines', x:ex, y:zc, xaxis:ax, yaxis:'y', line:{color:'#dc2626', width:2}, customdata:cd, connectgaps:false,
      hovertemplate:'Z=%{y:.3f} m<br>envolvente: %{customdata[2]} mm<br>%{customdata[0]} en %{customdata[1]}<extra>' + WN[w] + '</extra>'});
    const fx = W.face_mm.map(v => v === null ? null : (w ? H - v/1000 : -H + v/1000));
    traces.push({type:'scatter', mode:'lines', x:fx, y:zc, xaxis:ax, yaxis:'y', line:{color:'#2563eb', width:1.5}, hoverinfo:'skip', connectgaps:false});
    shapes.push({type:'line', xref:ax, yref:'y', x0:ideal, x1:ideal, y0:z0, y1:z1, line:{color:'#dc2626', width:1.5, dash:'dash'}});
    // etiquetas: protuberancias que definen la envolvente (las 8 mayores, distintas)
    const seen = new Set(), cand = [];
    zc.forEach((z, k) => { if (ed[k] !== null && ei[k]) cand.push(k); }); cand.sort((a, b) => ed[b] - ed[a]);
    const pick = []; for (const k of cand){ if (seen.has(ei[k])) continue; seen.add(ei[k]); pick.push(k); if (pick.length >= 9) break; }
    pick.sort((a, b) => zc[a] - zc[b]);
    const gap = 0.36, lo = z0 + 0.25, hi = z1 - 0.25; const pos = pick.map(k => Math.min(hi, Math.max(lo, zc[k])));
    for (let it = 0; it < 60; it++){ let mv = false; for (let i = 1; i < pos.length; i++) if (pos[i] - pos[i-1] < gap){ const m = (pos[i] + pos[i-1]) / 2; pos[i-1] = m - gap/2; pos[i] = m + gap/2; mv = true; }
      if (pos.length && pos[0] < lo){ const s = lo - pos[0]; for (let i = 0; i < pos.length; i++) pos[i] += s; mv = true; }
      if (pos.length && pos[pos.length-1] > hi){ const s = pos[pos.length-1] - hi; for (let i = 0; i < pos.length; i++) pos[i] -= s; mv = true; } if (!mv) break; }
    const lx = w ? H - 0.62 : -H + 0.62;
    pick.forEach((k, i) => ann.push({xref:ax, yref:'y', x:ex[k], y:zc[k], axref:ax, ayref:'y', ax:lx, ay:pos[i],
      text:`${ei[k]} ${ed[k].toFixed(0)} mm · ${station(ey[k], 1)}`, showarrow:true, arrowhead:2, arrowcolor:'#dc2626',
      font:{size:10}, bgcolor:'rgba(255,255,255,.88)', bordercolor:'#dc2626', xanchor: w ? 'right' : 'left'}));
    ann.push({xref:'paper', yref:'paper', x: w ? 1 : 0, xanchor: w ? 'right' : 'left', y:1.0, yanchor:'bottom', showarrow:false, text:`<b>PARED ${WN[w].toUpperCase()}</b> (X local)`});
  });
  traces.push({type:'scatter', mode:'lines', x:S.W, y:zc, xaxis:'x2', yaxis:'y', line:{color:'#16a34a', width:2}, connectgaps:false,
    hovertemplate:'Z=%{y:.3f} m<br>luz de barrido %{x:.3f} m<extra></extra>'});
  traces.push({type:'scatter', mode:'lines', x:S.Wf, y:zc, xaxis:'x2', yaxis:'y', line:{color:'#0f766e', width:1, dash:'dot'}, connectgaps:false,
    hovertemplate:'Z=%{y:.3f} m<br>mínimo enfrentado %{x:.3f} m<extra></extra>'});
  shapes.push({type:'line', xref:'x2', yref:'y', x0:M.W, x1:M.W, y0:z0, y1:z1, line:{color:'#dc2626', width:1.5, dash:'dash'}});
  const sm = DATA.summary.sweep_min; if (sm && sm.status === 'OK'){ ann.push({xref:'x2', yref:'y', x:sm.W_env_min, y:sm.Z_row, text:`<b>mín. ${sm.W_env_min.toFixed(3)} m</b><br>Z ${sm.Z_row.toFixed(2)}`, showarrow:true, arrowhead:2, ax:40, ay:-30, font:{size:11}, bgcolor:'rgba(255,255,255,.9)', bordercolor:'#16a34a'}); }
  ann.push({xref:'paper', yref:'paper', x:0.5, xanchor:'center', y:1.0, yanchor:'bottom', showarrow:false, text:'<b>LUZ DE BARRIDO W(Z)</b> (verde) · mínimo enfrentado (punteado)'});
  const wv = S.W.filter(v => v !== null); const wlo = wv.length ? Math.min(...wv) : M.W - 1;
  const lay = {margin:{l:58,r:16,t:30,b:50}, showlegend:false, hovermode:'closest', images: imgs, shapes, annotations: ann, plot_bgcolor:'#ffffff', paper_bgcolor:'rgba(0,0,0,0)',
    xaxis:{domain:[0, 0.36], range:[DATA.walls.L.dens.x0, DATA.walls.L.dens.x1], title:{text:'X (m) — plano ideal ' + (-H).toFixed(3)}, zeroline:false},
    xaxis2:{anchor:'y', domain:[0.41, 0.59], range:[Math.min(wlo - 0.05, M.W - 0.6), M.W + 0.15], title:{text:'W (m)'}, zeroline:false},
    xaxis3:{anchor:'y', domain:[0.64, 1], range:[DATA.walls.R.dens.x0, DATA.walls.R.dens.x1], title:{text:'X (m) — plano ideal +' + H.toFixed(3)}, zeroline:false},
    yaxis:{range:[z0, z1], title:{text:'Z (m)'}, dtick:1, zeroline:false}};
  Plotly.react(gdx, traces, lay, {displaylogo:false, responsive:true}); builtx = true; }
// ---------- pestañas y controles
let curTab = 't2d';
function showTab(t){ curTab = t; document.querySelectorAll('#tabs button').forEach(b => b.classList.toggle('on', b.dataset.tab === t));
  document.querySelectorAll('.tab').forEach(s => s.classList.toggle('on', s.id === t));
  if (t === 't3d' && !built3) build3d(); if (t === 'txz' && !builtx) buildXZ();
  setTimeout(() => { [gd2, gd3, gdx].forEach(g => { if (g && g._fullLayout && g.offsetParent) Plotly.Plots.resize(g); }); }, 30); }
document.querySelectorAll('#tabs button').forEach(b => b.onclick = () => showTab(b.dataset.tab));
['fW','fK','fD','fH','fM','fL'].forEach(id => document.getElementById(id).onchange = applyFilter);
document.getElementById('q').oninput = applyFilter;
document.getElementById('wSel').onchange = e => { wMode = parseInt(e.target.value); build2d(); };
document.getElementById('qSel').onchange = e => { qMode = e.target.value; Plotly.relayout(gd2, {images: images()}); };
document.querySelectorAll('[data-win]').forEach(b => b.onclick = () => setWin(parseFloat(b.dataset.win)));
document.getElementById('pl').onclick = () => { const s = (xr[1]-xr[0]) * 0.8; setRange(Math.max(-2, xr[0]-s), Math.max(-2, xr[0]-s) + (xr[1]-xr[0])); };
document.getElementById('pr').onclick = () => { const s = (xr[1]-xr[0]) * 0.8, wd = xr[1]-xr[0]; const a = Math.min(M.L + 2 - wd, xr[0] + s); setRange(a, a + wd); };
function goStation(){ const y = parseStation(document.getElementById('go').value); if (!isFinite(y)) return; const wd = win || Math.min(25, xr[1]-xr[0]); setRange(y - wd/2, y + wd/2); }
document.getElementById('goB').onclick = goStation; document.getElementById('go').onkeydown = e => { if (e.key === 'Enter') goStation(); };
document.getElementById('one').onclick = () => { const fl = gd2._fullLayout; const xa = fl.xaxis; const ya = fl.yaxis; const mpp = (xr[1]-xr[0]) / xa._length;
  const zs = mpp * ya._length; const upd = {}; for (const [a] of axesOf()){ const k = a === 'y' ? 'yaxis' : 'yaxis2'; const r = fl[k].range; const c = (r[0]+r[1])/2; upd[k + '.range'] = [c - zs/2, c + zs/2]; }
  Plotly.relayout(gd2, upd); };
document.getElementById('cbBox').onchange = e => { for (const [a, w] of axesOf()) Plotly.restyle(gd2, {visible: e.target.checked}, [tr2.bx[w]]); };
document.getElementById('cbOm').onchange = e => { for (const [a, w] of axesOf()) Plotly.restyle(gd2, {visible: e.target.checked}, [tr2.om[w]]); };
document.getElementById('cbLab').onchange = updateLabels;
const relB = document.getElementById('relB');
M.relief.forEach(f => { const b = document.createElement('button'); b.dataset.rel = f; b.textContent = f === 1 ? 'Real 1:1' : '×' + f; if (f === 1) b.classList.add('on'); b.onclick = () => setRelief(f); relB.appendChild(b); });
document.querySelectorAll('[data-vz]').forEach(b => b.onclick = () => { vz = parseFloat(b.dataset.vz); document.querySelectorAll('[data-vz]').forEach(x => x.classList.toggle('on', x === b));
  if (built3) Plotly.relayout(gd3, {'scene.aspectratio': aspect()}); banner3(); });
document.getElementById('res3').onchange = e => { res3 = parseInt(e.target.value); if (built3) build3d(); };
document.getElementById('cbIdeal').onchange = e => { if (built3) Plotly.restyle(gd3, {visible: e.target.checked}, tr3.ideal); };
document.getElementById('cbSt').onchange = e => { if (built3) Plotly.restyle(gd3, {visible: e.target.checked}, tr3.st); };
document.getElementById('cbP3').onchange = e => { if (built3) Plotly.restyle(gd3, {visible: e.target.checked}, [tr3.mk]); };
document.getElementById('home3').onclick = () => { if (built3) Plotly.relayout(gd3, {'scene.camera': {eye:EYE0, center:{x:0, y:0, z:0}}}); };
// ---------- inicio
legend(); applyFilter(); build2d();
const hash = decodeURIComponent((location.hash || '').replace('#', ''));
if (hash === '3d') showTab('t3d'); else if (hash === 'xz') showTab('txz'); else if (hash === 'info') showTab('tinfo');
else { const mh = hash.match(/^y=(-?\d+(?:\.\d+)?)-(-?\d+(?:\.\d+)?)$/);   // enlace directo a un tramo: #y=110-120
  if (mh) setTimeout(() => setRange(parseFloat(mh[1]), parseFloat(mh[2])), 300);
  const mi = hash.match(/^id=([LR]-P\d+)$/i);                                // o a una protuberancia: #id=R-P2083
  if (mi) { const i = P.id.indexOf(mi[1].toUpperCase()); if (i >= 0) setTimeout(() => select(i, true), 300); } }
setTimeout(() => { document.getElementById('status').textContent = 'ok'; }, 1500);
</script></body></html>
"""
