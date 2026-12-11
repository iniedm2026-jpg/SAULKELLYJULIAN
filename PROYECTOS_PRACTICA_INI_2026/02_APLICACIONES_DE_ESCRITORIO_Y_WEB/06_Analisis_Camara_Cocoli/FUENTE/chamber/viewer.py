# -*- coding: utf-8 -*-
"""
Visor 3D HTML interactivo y autocontenido (sección 29 del requerimiento).

Funciona localmente sin conexión: incluye plotly.js embebido. Permite rotar, zoom y pan (controles
de Plotly), activar/desactivar paredes reales, planos ideales, plano central y protuberancias,
buscar/seleccionar una protuberancia (enfoca la cámara y muestra ID, coordenadas e intrusión) y
cambiar entre relieve real 1:1 y relieve exagerado (con aviso visible de EXAGERACIÓN VISUAL).

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import json

import numpy as np

from .meshes import wall_mesh
from .sections import DEV_BOUNDS_MM, DEV_COLORS


def _colorscale():
    """Escala discreta equivalente a las clases de desviación (mm) en [cmin, cmax]."""
    lo, hi = -500.0, 1000.0
    b = [max(lo, min(hi, v)) for v in DEV_BOUNDS_MM]
    cs = []
    for i, col in enumerate(DEV_COLORS):
        a = (b[i] - lo) / (hi - lo)
        c = (b[i + 1] - lo) / (hi - lo)
        cs.append([max(0.0, a), col])
        cs.append([min(1.0, c), col])
    cs[0][0] = 0.0
    cs[-1][0] = 1.0
    return cs, lo, hi


def build_viewer(G, PR, CL, geo, P, out_html: str, step: int = 4, log=print):
    import plotly.graph_objects as go
    import plotly.io as pio

    h = P.ideal_width / 2.0
    L = geo["length"]
    grid = G["grid"]
    cs, cmin, cmax = _colorscale()
    traces = []
    meta = {"walls": []}
    zmins, zmaxs = [], []
    for side in (-1, +1):
        V, F, dv, st = wall_mesh(grid, G[side]["rast"], side, h, step=step)
        zmins.append(float(V[:, 2].min()))
        zmaxs.append(float(V[:, 2].max()))
        nm = "Pared real izquierda" if side == -1 else "Pared real derecha"
        traces.append(go.Mesh3d(x=V[:, 0].astype(np.float32), y=V[:, 1].astype(np.float32), z=V[:, 2].astype(np.float32),
                                i=F[:, 0].astype(np.int32), j=F[:, 1].astype(np.int32), k=F[:, 2].astype(np.int32),
                                intensity=(dv * 1000).astype(np.float32), colorscale=cs, cmin=cmin, cmax=cmax,
                                showscale=(side == -1), colorbar=dict(title="d (mm)", len=0.6, x=1.0),
                                flatshading=True, name=nm, showlegend=True,
                                lighting=dict(ambient=0.55, diffuse=0.7, specular=0.05),
                                hovertemplate="Y=%{y:.2f} m<br>Z=%{z:.2f} m<br>d=%{intensity:.0f} mm<extra>" + nm + "</extra>"))
        meta["walls"].append({"trace": len(traces) - 1, "side": side, "d": np.round(dv, 4).tolist()})
        log(f"  Visor: {nm}: {st['n_vertices']:,} vértices, {st['n_triangles']:,} triángulos (celda {st['cell_m']*100:.0f} cm)")
    z0, z1 = min(zmins), max(zmaxs)
    # planos ideales y central
    for x, nm, col, op in ((-h, "Plano ideal izquierdo", "#dc2626", 0.22), (h, "Plano ideal derecho", "#dc2626", 0.22),
                           (0.0, "Plano central", "#2563eb", 0.10)):
        traces.append(go.Mesh3d(x=[x, x, x, x], y=[0, L, L, 0], z=[z0, z0, z1, z1], i=[0, 0], j=[1, 2], k=[2, 3],
                                color=col, opacity=op, name=nm, showlegend=True, hoverinfo="name", flatshading=True))
    # protuberancias
    rows = []
    for side in (-1, +1):
        for p in PR[side]["prots"]:
            rows.append({"id": p["ID"], "side": side, "kind": p.get("element", p["kind"]), "conf": p["confidence"],
                         "line": p.get("fender_line", ""),
                         "x": round(p["max_X"], 4), "y": round(p["max_Y"], 4), "z": round(p["max_Z"], 4),
                         "d": round(p["dev_max"], 4), "st": p["Station"], "n": p["n_points"],
                         "ys": round(p["Y_start"], 3), "ye": round(p["Y_end"], 3),
                         "zmin": round(p["Z_min"], 3), "zmax": round(p["Z_max"], 3)})
        for c in PR[side]["clusters"]:
            if c["intrudes"]:
                rows.append({"id": c["ID"], "side": side, "kind": "CUMULO", "conf": "LOW",
                             "x": round(c["max_X"], 4), "y": round(c["max_Y"], 4), "z": round(c["max_Z"], 4),
                             "d": round(c["dev_max"], 4), "st": c["Station"], "n": c["n_points"],
                             "ys": round(c["Y_start"], 3), "ye": round(c["Y_end"], 3),
                             "zmin": round(c["Z_min"], 3), "zmax": round(c["Z_max"], 3)})
    rows.sort(key=lambda r: -r["d"])
    prot_rows = [r for r in rows if r["kind"] != "CUMULO"]
    clu_rows = [r for r in rows if r["kind"] == "CUMULO"]
    rows = prot_rows + clu_rows            # en la lista: primero protuberancias, luego cúmulos (×)

    def marker_trace(rr, name, visible=True, symbol="diamond"):
        return go.Scatter3d(x=[r["x"] for r in rr], y=[r["y"] for r in rr], z=[r["z"] for r in rr], mode="markers",
                            name=name, visible=visible,
                            marker=dict(size=[3 if r["d"] < 0.05 else (4 if r["d"] < 0.25 else 6) for r in rr],
                                        color=[r["d"] * 1000 for r in rr], colorscale=cs, cmin=cmin, cmax=cmax,
                                        symbol=symbol, line=dict(width=0.5, color="#111827")),
                            text=[f"<b>{r['id']}</b> ({r['kind']}, {r['conf']})<br>Estación {r['st']}<br>"
                                  f"Máx.: X={r['x']:.3f} Y={r['y']:.3f} Z={r['z']:.3f}<br>"
                                  f"Intrusión = {r['d']:.3f} m ({r['d']*1000:.0f} mm)<br>Puntos: {r['n']}" for r in rr],
                            hovertemplate="%{text}<extra></extra>")
    traces.append(marker_trace(prot_rows, "Protuberancias (punto de máxima intrusión)"))
    idx_markers = len(traces) - 1
    traces.append(marker_trace(clu_rows, "Cúmulos desconectados (excluidos de la luz libre)", visible="legendonly",
                               symbol="x"))
    idx_clusters = len(traces) - 1
    fen_kinds = ("DEFENSA FIJA", "LÍNEA DE AGUA", "ELEMENTO HORIZONTAL", "ELEMENTO VERTICAL")
    top = [r for r in prot_rows if r["kind"] not in fen_kinds][:28] + [r for r in prot_rows if r["kind"] in fen_kinds][:12]
    traces.append(go.Scatter3d(x=[r["x"] for r in top], y=[r["y"] for r in top], z=[r["z"] + 0.35 for r in top],
                               mode="text", text=[r["id"] for r in top], textfont=dict(size=10, color="#111827"),
                               name="Etiquetas (28 mayores salientes + 12 del sistema de defensas)", hoverinfo="skip"))
    idx_labels = len(traces) - 1
    g = CL["gmin"]
    if g.get("status") == "OK":
        lp, rp = g["left_point"], g["right_point"]
        traces.append(go.Scatter3d(x=[lp[0], rp[0]], y=[lp[1], rp[1]], z=[lp[2], rp[2]], mode="lines+markers+text",
                                   line=dict(color="#16a34a", width=6), marker=dict(size=4, color="#16a34a"),
                                   text=["", f"W mín = {g['W_min']:.3f} m"], textposition="top center",
                                   name=f"Ancho mínimo {g['W_min']:.3f} m ({g['Station']})"))
    rx, ry, rz = 2 * h + 4.0, L, (z1 - z0)
    mx = max(rx, ry, rz)
    aspect = dict(x=rx / mx * 4, y=ry / mx * 4, z=rz / mx * 4 * 2.0)
    fig = go.Figure(traces)
    fig.update_layout(
        scene=dict(xaxis=dict(title="X (m)", range=[-h - 2, h + 2]), yaxis=dict(title="Y (m)", range=[0, L]),
                   zaxis=dict(title="Z (m)", range=[z0 - 0.5, z1 + 0.5]), aspectmode="manual", aspectratio=aspect,
                   camera=dict(eye=dict(x=1.2, y=-0.9, z=0.6))),
        legend=dict(x=0.0, y=1.0, bgcolor="rgba(255,255,255,0.8)"), margin=dict(l=0, r=0, t=0, b=0),
        uirevision="keep")
    div = pio.to_html(fig, include_plotlyjs=True, full_html=False, div_id="plot",
                      config={"displaylogo": False, "responsive": True})
    meta.update({"h": h, "L": L, "z0": z0 - 0.5, "z1": z1 + 0.5, "xr": [-h - 2, h + 2], "aspect": aspect,
                 "idx_markers": idx_markers, "idx_clusters": idx_clusters, "idx_labels": idx_labels,
                 "rows": rows, "markers_base_x": [r["x"] for r in prot_rows],
                 "markers_side": [r["side"] for r in prot_rows], "markers_d": [r["d"] for r in prot_rows],
                 "labels_side": [r["side"] for r in top], "labels_d": [r["d"] for r in top],
                 "relief": list(P.relief_factors)})
    html = _PAGE.replace("__PLOT__", div).replace("__META__", json.dumps(meta, ensure_ascii=False)) \
                .replace("__TITLE__", "Visor 3D de la recámara") \
                .replace("__WLABEL__", "Luz libre mínima entre paramentos de CONCRETO (defensas omitidas)"
                         if getattr(P, "concrete_only", False) else "Luz libre operable mínima (todos los elementos observados)") \
                .replace("__WMIN__", (f"{g['W_min']:.3f} m en {g['Station']} (Z={g['Z']:.2f})" if g.get("status") == "OK" else "NO DATA")
                         + "".join(f"<br>{lab}: <b>{x['W_min']:.3f} m</b> en {x['Station']} (Z={x['Z']:.2f})"
                                   for v, lab in (("W_fixed", "Sin elementos en línea de agua"),
                                                  ("W_conc", "Entre paramentos de concreto"))
                                   for x in [(CL.get("gvar") or {}).get(v, {})] if x.get("status") == "OK")
                         + "".join(f"<br>Luz de BARRIDO (toda la recámara, {lab}): <b>{m_['W_env_min']:.3f} m</b> a Z={m_['Z_row']:.2f}"
                                   for v, lab in (("W", "operable"),)
                                   for m_ in [((CL.get("sweep") or {}).get("variants", {}).get(v, {}) or {}).get("min", {})]
                                   if getattr(P, "sweep", False) and m_.get("status") == "OK"))
    with open(out_html, "w", encoding="utf-8") as fh:
        fh.write(html)
    return out_html


_PAGE = r"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#f8fafc;--fg:#0f172a;--mut:#64748b;--card:#ffffff;--line:#e2e8f0;--acc:#7c3aed;--warn:#b91c1c}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0b1220;--fg:#e5e7eb;--mut:#94a3b8;--card:#111827;--line:#1f2937;--acc:#a78bfa;--warn:#f87171}}
:root[data-theme="dark"]{--bg:#0b1220;--fg:#e5e7eb;--mut:#94a3b8;--card:#111827;--line:#1f2937;--acc:#a78bfa;--warn:#f87171}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:13px/1.4 system-ui,Segoe UI,Roboto,sans-serif}
#app{display:flex;height:100vh;width:100vw;overflow:hidden}
#side{width:360px;min-width:300px;max-width:42vw;border-right:1px solid var(--line);background:var(--card);display:flex;flex-direction:column}
#side header{padding:12px 14px;border-bottom:1px solid var(--line)}#side h1{font-size:15px;margin:0 0 4px}
.mut{color:var(--mut);font-size:12px}.sec{padding:10px 14px;border-bottom:1px solid var(--line)}
label{display:flex;gap:6px;align-items:center;margin:3px 0;cursor:pointer}
#list{flex:1;overflow:auto}#list table{width:100%;border-collapse:collapse;font-size:12px}
#list td,#list th{padding:4px 6px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
#list tr:hover{background:rgba(124,58,237,.08);cursor:pointer}#list tr.sel{background:rgba(124,58,237,.18)}
#main{flex:1;position:relative;min-width:0;height:100vh}#plot{width:100%;height:100%}
#banner{display:none;position:absolute;top:10px;left:50%;transform:translateX(-50%);background:var(--warn);color:#fff;
padding:6px 14px;border-radius:6px;font-weight:700;z-index:10;box-shadow:0 2px 8px rgba(0,0,0,.25)}
#info{position:absolute;right:12px;bottom:12px;background:var(--card);border:1px solid var(--line);border-radius:8px;
padding:10px 12px;max-width:340px;z-index:10;display:none}
input[type=search]{width:100%;padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg)}
.chip{display:inline-block;padding:0 6px;border-radius:9px;font-size:11px;border:1px solid var(--line)}
.foot{padding:8px 14px;font-size:11px;color:var(--mut);border-top:1px solid var(--line)}
@media (max-width:760px){#app{flex-direction:column}#side{width:100%;max-width:none;height:45vh}#main{height:55vh}}
</style></head><body><div id="app">
<aside id="side"><header><h1>Recámara — visor 3D</h1>
<div class="mut">Marco local: X transversal (plano central X=0), Y longitudinal, Z elevación. Ideal ±27.500 m.
__WLABEL__: <b>__WMIN__</b>.</div></header>
<div class="sec"><b>Capas</b>
<label><input type="checkbox" data-t="0" checked> Pared real izquierda</label>
<label><input type="checkbox" data-t="1" checked> Pared real derecha</label>
<label><input type="checkbox" data-t="2" checked> Plano ideal izquierdo</label>
<label><input type="checkbox" data-t="3" checked> Plano ideal derecho</label>
<label><input type="checkbox" data-t="4" checked> Plano central</label>
<label><input type="checkbox" id="cbM" checked> Protuberancias</label>
<label><input type="checkbox" id="cbL" checked> Etiquetas (mayores protuberancias)</label>
<label><input type="checkbox" id="cbC"> Cúmulos desconectados</label></div>
<div class="sec"><b>Relieve</b><div id="relief"></div>
<div class="mut">El relieve exagerado es solo una ayuda visual. Nunca usarlo para medir.</div></div>
<div class="sec"><input id="q" type="search" placeholder="Buscar ID (p. ej. L-P0123), tipo (DEFENSA, LÍNEA DE AGUA, SALIENTE…) o estación"></div>
<div id="list"></div>
<div class="foot">Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2) · Uso interno ACP · Resultados sujetos a validación técnica.</div>
</aside>
<main id="main"><div id="banner">EXAGERACIÓN VISUAL — NO USAR PARA MEDIR</div>
__PLOT__
<div id="info"></div></main></div>
<script>
const META = __META__;
const gd = document.getElementById('plot');
const H = META.h;
let factor = 1;
function setRelief(f){
  factor = f;
  document.getElementById('banner').style.display = f===1 ? 'none' : 'block';
  document.getElementById('banner').textContent = 'EXAGERACIÓN VISUAL ×' + f + ' — NO USAR PARA MEDIR';
  META.walls.forEach(w => {
    const x = w.d.map(d => w.side===-1 ? (-H + f*d) : (H - f*d));
    Plotly.restyle(gd, {x:[x]}, [w.trace]);
  });
  const mx = META.markers_d.map((d,i)=> META.markers_side[i]===-1 ? (-H + f*d) : (H - f*d));
  Plotly.restyle(gd, {x:[mx]}, [META.idx_markers]);
  const lx = META.labels_d.map((d,i)=> META.labels_side[i]===-1 ? (-H + f*d) : (H - f*d));
  Plotly.restyle(gd, {x:[lx]}, [META.idx_labels]);
}
const rel = document.getElementById('relief');
[1].concat(META.relief).forEach(f => {
  const l = document.createElement('label');
  l.innerHTML = `<input type="radio" name="rel" ${f===1?'checked':''}> ${f===1?'Real 1:1':'Exagerado ×'+f}`;
  l.querySelector('input').onchange = () => setRelief(f);
  rel.appendChild(l);
});
document.querySelectorAll('input[data-t]').forEach(cb => cb.onchange = () =>
  Plotly.restyle(gd, {visible: cb.checked ? true : false}, [parseInt(cb.dataset.t)]));
document.getElementById('cbM').onchange = e => Plotly.restyle(gd, {visible: e.target.checked}, [META.idx_markers]);
document.getElementById('cbL').onchange = e => Plotly.restyle(gd, {visible: e.target.checked}, [META.idx_labels]);
document.getElementById('cbC').onchange = e => Plotly.restyle(gd, {visible: e.target.checked ? true : 'legendonly'}, [META.idx_clusters]);
function norm(v, lo, hi, a){ return ((v - (lo+hi)/2) / (hi-lo)) * a; }
function focus(r){
  const a = META.aspect;
  const xs = r.side===-1 ? (-H + factor*r.d) : (H - factor*r.d);
  const c = {x: norm(xs, META.xr[0], META.xr[1], a.x), y: norm(r.y, 0, META.L, a.y), z: norm(r.z, META.z0, META.z1, a.z)};
  const e = {x: c.x - r.side*0.18, y: c.y - 0.10, z: c.z + 0.06};
  Plotly.relayout(gd, {'scene.camera.center': c, 'scene.camera.eye': e});
  const box = document.getElementById('info');
  box.style.display='block';
  box.innerHTML = `<b style="font-size:14px">${r.id}</b> <span class="chip">${r.kind}</span> <span class="chip">${r.conf}</span><br>
  Pared ${r.side===-1?'izquierda':'derecha'} · estación ${r.st}${r.line?' · línea '+r.line:''}<br>
  Punto de máxima intrusión: X=${r.x.toFixed(3)} · Y=${r.y.toFixed(3)} · Z=${r.z.toFixed(3)} m<br>
  <b>Intrusión = ${r.d.toFixed(3)} m (${(r.d*1000).toFixed(0)} mm)</b><br>
  Extensión Y ${r.ys.toFixed(2)}–${r.ye.toFixed(2)} m · Z ${r.zmin.toFixed(2)}–${r.zmax.toFixed(2)} m · ${r.n} puntos`;
}
function render(filter){
  const q = (filter||'').trim().toLowerCase();
  const rows = META.rows.filter(r => !q || r.id.toLowerCase().includes(q) || r.kind.toLowerCase().includes(q) || r.st.includes(q) || (r.line||'').toLowerCase().includes(q)).slice(0, 1500);
  let h = '<table><thead><tr><th>ID</th><th>Tipo</th><th>Intrusión</th><th>Estación</th><th>Conf.</th></tr></thead><tbody>';
  rows.forEach((r,i) => { h += `<tr data-i="${META.rows.indexOf(r)}"><td>${r.id}${r.kind==='CUMULO'?' ×':''}</td><td>${r.kind.toLowerCase()}</td><td>${(r.d*1000).toFixed(0)} mm</td><td>${r.st}</td><td>${r.conf}</td></tr>`; });
  h += '</tbody></table>';
  if (META.rows.length > 1500 && !q) h += '<div class="mut" style="padding:6px">Se muestran las 1500 mayores; use la búsqueda para el resto.</div>';
  const list = document.getElementById('list'); list.innerHTML = h;
  list.querySelectorAll('tr[data-i]').forEach(tr => tr.onclick = () => {
    list.querySelectorAll('tr.sel').forEach(t=>t.classList.remove('sel')); tr.classList.add('sel');
    focus(META.rows[parseInt(tr.dataset.i)]);
  });
}
document.getElementById('q').oninput = e => render(e.target.value);
render('');
function fit(){ const m = document.getElementById('main'); if (gd && gd.layout) Plotly.relayout(gd, {width: m.clientWidth, height: m.clientHeight}); }
window.addEventListener('resize', fit);
(function waitFit(){ if (!gd.layout) { setTimeout(waitFit, 150); return; } fit(); })();
(function attachClick(){
  if (!gd.on) { setTimeout(attachClick, 200); return; }
  gd.on('plotly_click', ev => {
    const p = ev.points && ev.points[0]; if (!p) return;
    if (p.curveNumber === META.idx_markers) { const r = META.rows.filter(r=>r.kind!=='CUMULO')[p.pointNumber]; if (r) focus(r); }
  });
})();
</script></body></html>
"""
