// Análisis de una hoja de plano: clases de grosor, marco, rótulo y tablas, agrupación del dibujo en vistas y
// clasificación de las líneas de cada vista (contorno visible, ocultas, ejes, rayado de corte, cotas).
// Entrada: {ancho, alto, trazos, textos} (de extraer_pdf.js o dxf.js). No usa el DOM.
import {
  cajaDe, cajaVacia, unirCaja, ampliarCaja, cajasTocan, cajaContiene, separacionCajas, dentroCaja, dist,
  entidadesDePolilinea, arreglo, longitud, areaFirmada, Rejilla, distPuntoSegmento,
} from './geometria.js';

const ANG_TOL = 0.035; // ~2°
const MAX_SEGS_VISTA = 40000;
const esAxial = a => { const m = Math.abs(a % Math.PI); return m < ANG_TOL || Math.abs(m - Math.PI / 2) < ANG_TOL || Math.abs(m - Math.PI) < ANG_TOL; };
const angLinea = p => Math.atan2(p[3] - p[1], p[2] - p[0]);

// ---------------------------------------------------------------- clases de grosor
function clasesDeGrosor(trazos) {
  const clases = [];
  for (const t of trazos) {
    if (!t.trazo) continue;
    let c = clases.find(c => Math.abs(c.w - t.ancho) <= Math.max(0.02, c.w * 0.08));
    if (!c) clases.push(c = { w: t.ancho, L: 0, Lax: 0, Lcurva: 0, n: 0 });
    c.n++;
    const p = t.pts;
    let pl = 0;
    for (let i = 2; i < p.length; i += 2) {
      const l = Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]); c.L += l; pl += l;
      if (esAxial(Math.atan2(p[i + 1] - p[i - 1], p[i] - p[i - 2]))) c.Lax += l;
    }
    if (p.length >= 16) c.Lcurva += pl;
  }
  clases.sort((a, b) => b.w - a.w);
  const Lmax = Math.max(0, ...clases.map(c => c.L));
  // contorno visible: la clase más gruesa con longitud apreciable que no sea solo marcos/tablas (todo recto y axial)
  let visible = clases.find(c => c.L >= 0.1 * Lmax && (c.Lax / c.L < 0.97 || c.Lcurva > 0.02 * c.L));
  if (!visible) visible = clases.find(c => c.L >= 0.1 * Lmax) || clases[0];
  const finas = clases.filter(c => c.w < (visible ? visible.w * 0.8 : 0));
  return { clases, visible: visible ? visible.w : 0, todasIguales: finas.length === 0 };
}

// ---------------------------------------------------------------- textos: escala, unidades, etiquetas
const RX = {
  corte: /\b(SECTION|SECCI[OÓ]N|CORTE|SECC\.?)\b/i,
  detalle: /\b(DETAIL|DETALLE)\b/i,
  isometrica: /(ISOMETRIC|ISOM[EÉ]TRIC|PICTORIAL|AXONOM|PERSPECTIV|\b3D\b)/i,
  // (las palabras sueltas «TOP», «BOTTOM»… suelen ser marcas de orientación junto a flechas, no el nombre de la vista)
  frontal: /\b(FRONT\s+VIEW|FRONT\s+ELEVATION|VISTA\s+FRONTAL|ALZADO|ELEVACI[OÓ]N\s+FRONTAL)\b/i,
  superior: /\b(TOP\s+VIEW|PLAN\s+VIEW|PLANTA|VISTA\s+SUPERIOR)\b/i,
  inferior: /\b(BOTTOM\s+VIEW|VISTA\s+INFERIOR)\b/i,
  lateral: /\b((RIGHT|LEFT|SIDE|END)(\s+SIDE)?\s+VIEW|VISTA\s+LATERAL|PERFIL)\b/i,
  vista: /\b(VIEW|VISTA)\s+[A-Z]{1,2}\b/i,
};
export function leerEscala(s) {
  const m = s.match(/(?:SCALE|ESCALA|ESC\.)\s*:?\s*(\d+(?:\.\d+)?)\s*[:/]\s*(\d+(?:\.\d+)?)/i);
  if (m) return Number(m[1]) / Number(m[2]);
  const f = s.match(/(?:SCALE|ESCALA|ESC\.)\s*:?\s*(FULL|NATURAL|1\s*=\s*1)/i);
  if (f) return 1;
  return null;
}
function unidadesDe(textos) {
  const todo = textos.map(t => t.s).join(' ').toUpperCase();
  if (/\b(INCH|INCHES|PULGADA|PULGADAS|IN\.)\b/.test(todo) || /\d+\s+\d+\/\d+/.test(todo)) return 'in';
  if (/\b(MILLIMET|MIL[IÍ]METRO|MM)\b/.test(todo)) return 'mm';
  return 'mm';
}

// ---------------------------------------------------------------- análisis principal
export function analizarHoja(hoja) {
  const { ancho: W, alto: H, trazos, textos } = hoja;
  const diag = Math.hypot(W, H);
  const gros = clasesDeGrosor(trazos);
  const wVis = gros.visible;
  const esGrueso = w => w >= wVis * 0.8 - 1e-6;

  // entidades
  const ents = [];
  const flechas = [];
  trazos.forEach((t, it) => {
    if (!t.trazo) {
      if (t.relleno) { // relleno pequeño (puntas de flecha, puntos)
        const c = cajaDe(t.pts); const tam = Math.max(c.x1 - c.x0, c.y1 - c.y0);
        if (tam < diag * 0.02 && t.pts.length >= 6) flechas.push({ caja: c, pts: t.pts, tam });
        ents.push({ id: ents.length, tipo: 'relleno', pts: Array.from(t.pts), caja: c, clase: 'relleno', traza: it, ancho: 0 });
      }
      return;
    }
    const grueso = esGrueso(t.ancho);
    const tol = Math.max(0.2, t.ancho * 0.5);
    const partes = entidadesDePolilinea(t.pts, t.cerrado, tol);
    for (const e of partes) {
      e.id = ents.length; e.traza = it; e.ancho = t.ancho; e.guion = t.guion; e.grueso = grueso; e.color = t.color;
      e.caja = cajaDe(e.pts); e.L = longitud(e.pts);
      e.clase = grueso ? 'visible' : 'fina';
      ents.push(e);
    }
  });
  // también se conservan los rellenos grandes (sólidos) como relleno de corte potencial

  // ---- marco: líneas largas axiales cerca de los bordes de la hoja; todo lo que quede fuera del marco interior
  let marco = { x0: 0, y0: 0, x1: W, y1: H };
  const lineasMarco = ents.filter(e => e.tipo === 'linea' && esAxial(angLinea(e.pts)) && (
    (Math.abs(e.pts[1] - e.pts[3]) < 1 && e.L > 0.45 * W && Math.min(e.pts[1], H - e.pts[1]) < 0.09 * H) ||
    (Math.abs(e.pts[0] - e.pts[2]) < 1 && e.L > 0.45 * H && Math.min(e.pts[0], W - e.pts[0]) < 0.09 * W)));
  if (lineasMarco.length) {
    const xs = lineasMarco.filter(e => Math.abs(e.pts[0] - e.pts[2]) < 1).map(e => e.pts[0]);
    const ys = lineasMarco.filter(e => Math.abs(e.pts[1] - e.pts[3]) < 1).map(e => e.pts[1]);
    const izq = xs.filter(x => x < W / 2), der = xs.filter(x => x > W / 2), arr = ys.filter(y => y < H / 2), aba = ys.filter(y => y > H / 2);
    marco = { x0: izq.length ? Math.max(...izq) : 0, x1: der.length ? Math.min(...der) : W, y0: arr.length ? Math.max(...arr) : 0, y1: aba.length ? Math.min(...aba) : H };
    for (const e of lineasMarco) e.clase = 'marco';
  }
  const m2 = ampliarCaja(marco, -1.5);
  for (const e of ents) if (e.clase !== 'marco' && !cajasTocan(e.caja, m2)) e.clase = 'marco';

  // ---- tablas y rótulo: grupos de líneas axiales conectadas que encierran varios textos
  const axiales = ents.filter(e => e.tipo === 'linea' && e.clase !== 'marco' && esAxial(angLinea(e.pts)) && e.L > 0.012 * diag);
  const tablas = detectarTablas(axiales, textos, ents, diag);
  for (const tb of tablas) for (const e of ents) if (e.clase !== 'marco' && cajaContiene(tb.caja, e.caja, 1)) e.clase = 'tabla';

  // ---- textos: centro y caja aproximada
  for (const t of textos) {
    const c = Math.cos(t.ang), s = Math.sin(t.ang), w = t.w || t.h * 0.6 * t.s.length;
    const xs = [t.x, t.x + c * w, t.x + s * t.h, t.x + c * w + s * t.h], ys = [t.y, t.y + s * w, t.y - c * t.h, t.y + s * w - c * t.h];
    t.caja = { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
    t.cx = (t.caja.x0 + t.caja.x1) / 2; t.cy = (t.caja.y0 + t.caja.y1) / 2;
    t.enTabla = tablas.some(tb => dentroCaja(tb.caja, t.cx, t.cy, 1)) || !dentroCaja(marco, t.cx, t.cy);
  }

  // ---- vistas: agrupación de la geometría visible
  const vis = ents.filter(e => e.clase === 'visible');
  const vistas = agruparVistas(vis, diag);

  // ---- textos de la hoja (fuera de tablas) cercanos a cada vista: etiqueta y escala
  const textoLibre = textos.filter(t => !t.enTabla);
  // escala del rótulo: en tablas, o la del texto con «ESCALA/SCALE» más abajo a la derecha de la hoja
  let escalaGeneral = textos.filter(t => t.enTabla).map(t => leerEscala(t.s)).find(v => v) || null;
  if (!escalaGeneral) {
    const c = textos.map(t => ({ t, e: leerEscala(t.s) })).filter(x => x.e).sort((a, b) => (b.t.cx + b.t.cy) - (a.t.cx + a.t.cy));
    if (c.length) escalaGeneral = c[0].e;
  }
  const unidades = unidadesDe(textos);

  // ---- líneas finas: se reparten entre vistas y se clasifican
  const finas = ents.filter(e => e.clase === 'fina');
  for (const v of vistas) {
    const tam = Math.max(v.caja.x1 - v.caja.x0, v.caja.y1 - v.caja.y0);
    v.cajaAmplia = ampliarCaja(v.caja, Math.max(4, tam * 0.06));
  }
  for (const e of finas) {
    // a la vista cuya caja ampliada contenga la mayor parte de la longitud de la entidad
    let mejor = null, mv = 0;
    for (const v of vistas) {
      if (!cajasTocan(v.cajaAmplia, e.caja)) continue;
      const f = fraccionDentro(e.pts, v.cajaAmplia);
      if (f > mv) { mv = f; mejor = v; }
    }
    if (mejor && mv > 0.55) mejor.finas.push(e);
  }
  for (const v of vistas) { for (const e of v.visibles) e.vista = v.id; for (const e of v.finas) e.vista = v.id; }
  for (const v of vistas) clasificarFinas(v, flechas, diag);
  if (gros.todasIguales) for (const v of vistas) separarCotasMismoGrosor(v, flechas);

  // ---- etiquetas, tipo de vista
  for (const v of vistas) {
    v.etiqueta = etiquetaDe(v, textoLibre, diag);
    v.escala = v.etiqueta ? v.etiqueta.escala : null;
    v.corte = v.rayado.length > 0 || (v.etiqueta && v.etiqueta.tipo === 'corte');
    v.tipo = tipoDeVista(v);
    if (pareceTabla(v, textos)) v.tipo = 'tabla';
  }
  // ---- geometría plana de cada vista ortogonal
  for (const v of vistas) if (v.tipo === 'ortogonal' || v.tipo === 'detalle') prepararRegiones(v);

  return {
    W, H, diag, grosor: gros, marco, tablas, vistas, ents, textos, flechas, escalaGeneral, unidades,
  };
}

function detectarTablas(axiales, textos, ents, diag) {
  // componentes conexas de líneas axiales (extremos que tocan otras líneas)
  const n = axiales.length; if (!n) return [];
  const padre = axiales.map((_, i) => i);
  const raiz = i => { while (padre[i] !== i) i = padre[i] = padre[padre[i]]; return i; };
  const tol = 1.5;
  const caja = cajaVacia(); axiales.forEach(e => Object.assign(caja, unirCaja(caja, e.caja)));
  const rej = new Rejilla(ampliarCaja(caja, 5), diag / 60);
  axiales.forEach((e, i) => rej.meter(ampliarCaja(e.caja, tol), i));
  for (let i = 0; i < n; i++) rej.paraCada(ampliarCaja(axiales[i].caja, tol), n, j => {
    if (j <= i || raiz(i) === raiz(j)) return;
    if (!cajasTocan(axiales[i].caja, axiales[j].caja, tol)) return;
    const a = axiales[i].pts, b = axiales[j].pts;
    const toca = Math.min(distPuntoSegmento(a[0], a[1], b[0], b[1], b[2], b[3]), distPuntoSegmento(a[2], a[3], b[0], b[1], b[2], b[3]),
      distPuntoSegmento(b[0], b[1], a[0], a[1], a[2], a[3]), distPuntoSegmento(b[2], b[3], a[0], a[1], a[2], a[3])) < tol;
    if (toca) padre[raiz(i)] = raiz(j);
  });
  const grupos = new Map();
  axiales.forEach((e, i) => { const r = raiz(i); if (!grupos.has(r)) grupos.set(r, []); grupos.get(r).push(e); });
  const tablas = [];
  for (const g of grupos.values()) {
    if (g.length < 4) continue;
    let c = cajaVacia(); g.forEach(e => c = unirCaja(c, e.caja));
    const w = c.x1 - c.x0, h = c.y1 - c.y0;
    if (w < 0.03 * diag || h < 0.01 * diag) continue;
    const hs = g.filter(e => Math.abs(e.pts[1] - e.pts[3]) < 1), vs = g.filter(e => Math.abs(e.pts[0] - e.pts[2]) < 1);
    const largasH = hs.filter(e => e.L > 0.5 * w).length, largasV = vs.filter(e => e.L > 0.5 * h).length;
    const dentro = textos.filter(t => { const cx = t.x, cy = t.y; return cx > c.x0 && cx < c.x1 && cy > c.y0 && cy < c.y1; }).length;
    // ¿hay geometría curva dentro? (una vista de pieza, no una tabla)
    const curvas = ents.filter(e => (e.tipo === 'arco' || e.tipo === 'circulo') && e.clase !== 'marco' && cajaContiene(c, e.caja)).length;
    if (dentro >= 3 && largasH + largasV >= 4 && largasH >= 2 && curvas <= 1) tablas.push({ caja: c, textos: dentro });
  }
  return tablas;
}

function agruparVistas(vis, diag) {
  const n = vis.length;
  const padre = vis.map((_, i) => i);
  const raiz = i => { while (padre[i] !== i) i = padre[i] = padre[padre[i]]; return i; };
  const unir = (a, b) => { a = raiz(a); b = raiz(b); if (a !== b) padre[a] = b; };
  const gap = diag * 0.006;
  if (n) {
    let caja = cajaVacia(); vis.forEach(e => caja = unirCaja(caja, e.caja));
    const rej = new Rejilla(ampliarCaja(caja, gap * 2), Math.max(gap * 2, diag / 200));
    vis.forEach((e, i) => rej.meter(ampliarCaja(e.caja, gap), i));
    for (let i = 0; i < n; i++) rej.paraCada(ampliarCaja(vis[i].caja, gap), n, j => {
      if (j <= i || raiz(i) === raiz(j)) return;
      if (!cajasTocan(vis[i].caja, vis[j].caja, gap)) return;
      if (distEntidades(vis[i], vis[j]) < gap) unir(i, j);
    });
  }
  let grupos = new Map();
  vis.forEach((e, i) => { const r = raiz(i); if (!grupos.has(r)) grupos.set(r, { ents: [], caja: cajaVacia() }); const g = grupos.get(r); g.ents.push(e); g.caja = unirCaja(g.caja, e.caja); });
  let gs = [...grupos.values()];
  // fusionar grupos contenidos o solapados (agujeros dentro del contorno, detalles internos)
  let cambio = true;
  while (cambio) {
    cambio = false;
    gs.sort((a, b) => area(b.caja) - area(a.caja));
    for (let i = 0; i < gs.length && !cambio; i++) for (let j = i + 1; j < gs.length && !cambio; j++) {
      const A = gs[i], B = gs[j];
      const Bc = ampliarCaja(B.caja, 1.5);
      const sol = solape(ampliarCaja(A.caja, 1.5), Bc);
      if (sol > 0.5 * area(Bc) || cajaContiene(A.caja, B.caja, 1)) {
        A.ents.push(...B.ents); A.caja = unirCaja(A.caja, B.caja); gs.splice(j, 1); cambio = true;
      }
    }
  }
  // descartar grupos diminutos (flechas de corte, símbolos) y los que no tengan longitud suficiente
  const Lmax = Math.max(0, ...gs.map(g => g.ents.reduce((s, e) => s + e.L, 0)));
  gs = gs.filter(g => {
    const L = g.ents.reduce((s, e) => s + e.L, 0);
    const tam = Math.max(g.caja.x1 - g.caja.x0, g.caja.y1 - g.caja.y0);
    return L > 0.03 * Lmax && tam > diag * 0.02;
  });
  return gs.map((g, i) => ({
    id: i, caja: g.caja, visibles: g.ents, finas: [], ejes: [], ocultas: [], rayado: [], cotas: [], otras: [],
  }));
}
// fracción de la longitud de una polilínea que cae dentro de una caja (recorte de Liang-Barsky por tramo)
function fraccionDentro(p, c) {
  let L = 0, Ld = 0;
  for (let i = 2; i < p.length; i += 2) {
    const x0 = p[i - 2], y0 = p[i - 1], dx = p[i] - x0, dy = p[i + 1] - y0, l = Math.hypot(dx, dy);
    L += l; if (!l) continue;
    let t0 = 0, t1 = 1, ok = true;
    for (const [pp, q] of [[-dx, x0 - c.x0], [dx, c.x1 - x0], [-dy, y0 - c.y0], [dy, c.y1 - y0]]) {
      if (pp === 0) { if (q < 0) { ok = false; break; } continue; }
      const r = q / pp;
      if (pp < 0) { if (r > t1) { ok = false; break; } if (r > t0) t0 = r; } else { if (r < t0) { ok = false; break; } if (r < t1) t1 = r; }
    }
    if (ok) Ld += (t1 - t0) * l;
  }
  if (!L) return dentroCaja(c, p[0], p[1]) ? 1 : 0;
  return Ld / L;
}
const area = c => Math.max(0, c.x1 - c.x0) * Math.max(0, c.y1 - c.y0);
const solape = (a, b) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0)) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0));
function distEntidades(a, b) {
  if (separacionCajas(a.caja, b.caja) > 0) {
    // rápido: la distancia entre cajas es una cota inferior
  }
  let d = Infinity;
  const p = a.pts, q = b.pts;
  const pasoP = Math.max(2, Math.floor(p.length / 2 / 40) * 2), pasoQ = Math.max(2, Math.floor(q.length / 2 / 40) * 2);
  for (let i = 0; i < p.length; i += pasoP) for (let j = 2; j < q.length; j += 2) d = Math.min(d, distPuntoSegmento(p[i], p[i + 1], q[j - 2], q[j - 1], q[j], q[j + 1]));
  for (let j = 0; j < q.length; j += pasoQ) for (let i = 2; i < p.length; i += 2) d = Math.min(d, distPuntoSegmento(q[j], q[j + 1], p[i - 2], p[i - 1], p[i], p[i + 1]));
  return d;
}

// ---------------------------------------------------------------- clasificación de líneas finas de una vista
function clasificarFinas(v, flechas, diag) {
  const finas = v.finas;
  const tamV = Math.max(v.caja.x1 - v.caja.x0, v.caja.y1 - v.caja.y0);
  // 1) rayado: familias de segmentos paralelos y equiespaciados, no axiales en general
  const lineas = finas.filter(e => e.tipo === 'linea');
  const porAng = new Map();
  for (const e of lineas) {
    let a = angLinea(e.pts); if (a < 0) a += Math.PI; if (a >= Math.PI - 0.01) a -= Math.PI;
    const k = Math.round(a / 0.0175);
    if (!porAng.has(k)) porAng.set(k, []);
    porAng.get(k).push(e);
  }
  const usados = new Set();
  for (const [k, l0] of porAng) {
    const l = [...l0, ...(porAng.get(k + 1) || []), ...(porAng.get(k - 1) || [])].filter(e => !usados.has(e));
    if (l.length < 4) continue;
    const a = k * 0.0175, nx = -Math.sin(a), ny = Math.cos(a);
    const axial = Math.abs(Math.sin(a)) < 0.03 || Math.abs(Math.cos(a)) < 0.03;
    const off = l.map(e => ({ e, o: ((e.pts[0] + e.pts[2]) / 2) * nx + ((e.pts[1] + e.pts[3]) / 2) * ny })).sort((p, q) => p.o - q.o);
    // separaciones
    const sep = []; for (let i = 1; i < off.length; i++) sep.push(off[i].o - off[i - 1].o);
    const pos = sep.filter(s => s > 0.3).sort((x, y) => x - y);
    if (pos.length < 3) continue;
    const med = pos[Math.floor(pos.length / 2)];
    if (med > tamV * 0.12 || med < 0.8) continue;
    const reg = pos.filter(s => Math.abs(s - med) < 0.25 * med || Math.abs(s - 2 * med) < 0.25 * med).length / pos.length;
    if (reg < 0.6) continue;
    // el rayado de corte va inclinado; familias paralelas a los ejes (roscas, nervios) solo si son muchas y regulares
    const casiAxial = Math.abs(Math.sin(a)) < 0.17 || Math.abs(Math.cos(a)) < 0.17;
    if (casiAxial && (reg < 0.85 || l.length < 10)) continue;
    if (l.length < 5) continue;
    for (const { e } of off) {
      if (Math.abs(e.L) > tamV * 1.2) continue;
      e.clase = 'rayado'; usados.add(e); v.rayado.push(e);
    }
  }
  // 2) cadenas colineales de trazos cortos: ejes (largo-corto) y ocultas (trazos iguales)
  const resto = finas.filter(e => !usados.has(e));
  const centros = v.visibles.filter(e => e.tipo === 'circulo' || (e.tipo === 'arco' && Math.abs(e.a1 - e.a0) > Math.PI));
  const cortos = resto.filter(e => e.tipo === 'linea');
  const porRecta = new Map();
  for (const e of cortos) {
    let a = angLinea(e.pts); if (a < 0) a += Math.PI; if (a >= Math.PI - 0.005) a -= Math.PI;
    const nx = -Math.sin(a), ny = Math.cos(a);
    const o = e.pts[0] * nx + e.pts[1] * ny;
    const k = Math.round(a / 0.01) + ':' + Math.round(o / 0.8);
    if (!porRecta.has(k)) porRecta.set(k, { a, l: [] });
    porRecta.get(k).l.push(e);
  }
  for (const { a, l } of porRecta.values()) {
    const dx = Math.cos(a), dy = Math.sin(a);
    const tr = l.map(e => { const t0 = e.pts[0] * dx + e.pts[1] * dy, t1 = e.pts[2] * dx + e.pts[3] * dy; return { e, t0: Math.min(t0, t1), t1: Math.max(t0, t1) }; }).sort((p, q) => p.t0 - q.t0);
    // cadenas con huecos pequeños
    let cad = [tr[0]];
    const cerrar = () => {
      if (cad.length >= 3) {
        const Ls = cad.map(c => c.t1 - c.t0), gaps = [];
        for (let i = 1; i < cad.length; i++) gaps.push(cad[i].t0 - cad[i - 1].t1);
        const maxG = Math.max(...gaps), Lmax = Math.max(...Ls);
        if (maxG < Math.max(6, 0.5 * Lmax) && maxG > 0.2) {
          // ejes: trazos largos y cortos; ocultas: trazos iguales. Los trazos de los extremos pueden salir recortados,
          // así que el más corto se busca entre los interiores (y el más largo también, si hay bastantes).
          const int = Ls.slice(1, -1);
          const ref = int.length >= 3 ? Math.max(...int) : Lmax;
          let tipo = ref > 1.8 * Math.min(...int) ? 'eje' : 'oculta';
          const linea = { tipo, pts: [cad[0].t0 * dx, cad[0].t0 * dy, cad[cad.length - 1].t1 * dx, cad[cad.length - 1].t1 * dy], trozos: cad.map(c => c.e) };
          // reproyectar sobre la recta real (el offset)
          const e0 = cad[0].e, nx = -dy, ny = dx, o = e0.pts[0] * nx + e0.pts[1] * ny;
          linea.pts = [linea.pts[0] + nx * o, linea.pts[1] + ny * o, linea.pts[2] + nx * o, linea.pts[3] + ny * o];
          // marca de centro: cadena centrada en el centro de una circunferencia de la vista
          if (tipo === 'oculta') {
            const t0 = cad[0].t0, t1 = cad[cad.length - 1].t1;
            for (const c of centros) {
              const tc = c.cx * dx + c.cy * dy;
              if (Math.abs(c.cx * nx + c.cy * ny - o) < Math.max(0.5, 0.02 * c.r) && Math.abs(tc - (t0 + t1) / 2) < 0.15 * (t1 - t0)) { tipo = 'eje'; break; }
            }
            linea.tipo = tipo;
          }
          for (const c of cad) { c.e.clase = tipo; c.e.cadena = cad[0].e.id; usados.add(c.e); }
          (tipo === 'eje' ? v.ejes : v.ocultas).push(linea);
        }
      }
    };
    for (let i = 1; i < tr.length; i++) {
      const g = tr[i].t0 - cad[cad.length - 1].t1;
      if (g < Math.max(6, 1.2 * (cad[cad.length - 1].t1 - cad[cad.length - 1].t0)) && g > -0.5) cad.push(tr[i]);
      else { cerrar(); cad = [tr[i]]; }
    }
    cerrar();
  }
  // 3) líneas con guiones de PDF (patrón de guiones explícito)
  for (const e of resto) {
    if (usados.has(e) || !e.guion || e.guion.length < 2) continue;
    const g = e.guion; const tipo = g.length >= 4 && Math.max(...g) > 2.5 * Math.min(...g.filter((x, i) => i % 2 === 0)) ? 'eje' : 'oculta';
    e.clase = tipo; usados.add(e);
    (tipo === 'eje' ? v.ejes : v.ocultas).push({ tipo, pts: e.tipo === 'linea' ? e.pts : e.pts, trozos: [e], curva: e.tipo !== 'linea' ? e : null });
  }
  // 4) arcos/círculos finos con guiones (ocultos) o finos sueltos
  // 5) el resto: cotas, referencias y otras
  for (const e of resto) {
    if (usados.has(e)) continue;
    e.clase = 'cota'; v.cotas.push(e);
  }
  // ejes largos continuos: una línea fina que cruza la vista por el centro de un círculo o por la simetría
  for (const e of v.cotas) {
    if (e.tipo !== 'linea' || !esAxial(angLinea(e.pts))) continue;
    if (e.L < 0.5 * tamV) continue;
    const tocaFlecha = flechas.some(f => dentroCaja(f.caja, e.pts[0], e.pts[1], 1.5) || dentroCaja(f.caja, e.pts[2], e.pts[3], 1.5));
    if (tocaFlecha) continue;
    // ¿pasa por el centro de la vista?
    const cx = (v.caja.x0 + v.caja.x1) / 2, cy = (v.caja.y0 + v.caja.y1) / 2;
    const d = distPuntoSegmento(cx, cy, e.pts[0], e.pts[1], e.pts[2], e.pts[3]);
    const cruza = Math.abs(e.pts[1] - e.pts[3]) < 1 ? (Math.min(e.pts[0], e.pts[2]) < v.caja.x0 + 2 && Math.max(e.pts[0], e.pts[2]) > v.caja.x1 - 2)
      : (Math.min(e.pts[1], e.pts[3]) < v.caja.y0 + 2 && Math.max(e.pts[1], e.pts[3]) > v.caja.y1 - 2);
    if (cruza && d < tamV * 0.25) { e.clase = 'eje'; v.ejes.push({ tipo: 'eje', pts: e.pts, trozos: [e] }); }
  }
  v.cotas = v.cotas.filter(e => e.clase === 'cota');
}

// Planos con un solo grosor: separa cotas (líneas que acaban en punta de flecha y sus líneas de referencia) del contorno.
function separarCotasMismoGrosor(v, flechas) {
  const sacar = new Set();
  for (const e of v.visibles) {
    if (e.tipo !== 'linea') continue;
    for (const f of flechas) {
      const m = 1.2;
      if (dentroCaja(f.caja, e.pts[0], e.pts[1], m) || dentroCaja(f.caja, e.pts[2], e.pts[3], m)) { sacar.add(e); break; }
    }
  }
  for (const e of sacar) e.clase = 'cota';
  v.visibles = v.visibles.filter(e => !sacar.has(e));
  v.cotas.push(...sacar);
}

function etiquetaDe(v, textos, diag) {
  const c = v.caja;
  let mejor = null, md = Infinity;
  for (const t of textos) {
    let tipo = null;
    for (const k of ['corte', 'detalle', 'isometrica', 'frontal', 'superior', 'inferior', 'lateral', 'vista']) if (RX[k].test(t.s)) { tipo = k; break; }
    if (!tipo) continue;
    // debajo o encima de la vista, solapando en horizontal
    const solx = Math.min(c.x1, t.caja.x1) - Math.max(c.x0, t.caja.x0);
    const dy = t.cy > c.y1 ? t.cy - c.y1 : c.y0 - t.cy;
    if (dy < 0) continue;
    const dx = solx > 0 ? 0 : -solx;
    const d = dy + dx * 2;
    if (d < md && d < diag * 0.09) { md = d; mejor = { t, tipo }; }
  }
  if (!mejor) return null;
  // escala en la misma línea o justo debajo
  let escala = leerEscala(mejor.t.s);
  if (escala == null) {
    for (const t of textos) {
      if (Math.abs(t.x - mejor.t.x) < diag * 0.05 && t.cy > mejor.t.cy && t.cy - mejor.t.cy < mejor.t.h * 4.5) { const e = leerEscala(t.s); if (e) { escala = e; break; } }
    }
  }
  const letra = (mejor.t.s.match(/\b([A-Z]{1,2})\s*-\s*([A-Z]{1,2})\b/) || [])[1] || (mejor.t.s.match(/\b(?:DETAIL|DETALLE|VIEW|VISTA)\s+([A-Z]{1,2})\b/i) || [])[1] || null;
  return { texto: mejor.t.s, tipo: mejor.tipo, escala, letra, caja: mejor.t.caja };
}

// Una «vista» que en realidad es una tabla o lista: solo rectas horizontales y verticales con muchos textos dentro.
function pareceTabla(v, textos) {
  let L = 0, Lax = 0, curvas = 0;
  for (const e of v.visibles) { L += e.L; if (e.tipo === 'linea' && esAxial(angLinea(e.pts))) Lax += e.L; if (e.tipo !== 'linea') curvas++; }
  if (!L) return true;
  const tx = textos.filter(t => t.cx > v.caja.x0 && t.cx < v.caja.x1 && t.cy > v.caja.y0 && t.cy < v.caja.y1);
  const dentro = tx.length;
  // el rótulo (cajetín): varias palabras propias de él dentro del recuadro
  if (tx.filter(t => /ESCALA|SCALE|FECHA|DATE|DIB\.|DRAWN|REV|TITLE|T[IÍ]TULO|APROB|CHECKED|VERIF|SHEET|HOJA\s+\d/i.test(t.s)).length >= 2) return true;
  const w = v.caja.x1 - v.caja.x0, h = v.caja.y1 - v.caja.y0;
  const axial = curvas === 0 && Lax / L >= 0.97 && !v.rayado.length;
  if (axial && dentro >= 5) return true;
  if (axial && Math.max(w, h) > 25 * Math.max(Math.min(w, h), 1e-6)) return true; // una línea suelta (separador de tabla)
  return false;
}
function tipoDeVista(v) {
  if (v.etiqueta && v.etiqueta.tipo === 'isometrica') return 'isometrica';
  // geometría: proporción de longitud visible en direcciones no axiales y presencia de elipses
  let L = 0, Lobl = 0, L30 = 0;
  for (const e of v.visibles) {
    if (e.tipo !== 'linea') continue;
    const a = angLinea(e.pts); L += e.L;
    if (!esAxial(a)) {
      Lobl += e.L;
      const m = Math.abs(((a % Math.PI) + Math.PI) % Math.PI);
      if (Math.abs(m - Math.PI / 6) < 0.06 || Math.abs(m - 5 * Math.PI / 6) < 0.06) L30 += e.L;
    }
  }
  const circulos = v.visibles.filter(e => e.tipo === 'circulo').length;
  const arcos = v.visibles.filter(e => e.tipo === 'arco');
  // elipses: arcos con ajuste de círculo pobre aparecen como muchas polilíneas curvas cortas; aproximación por L30
  if (L > 0 && L30 / L > 0.3 && Lobl / L > 0.45 && circulos <= 1) return 'isometrica';
  if (L > 0 && Lobl / L > 0.6 && circulos === 0 && arcos.length < 2) return 'isometrica';
  if (v.etiqueta && v.etiqueta.tipo === 'detalle') return 'detalle';
  return 'ortogonal';
}

// ---------------------------------------------------------------- regiones (caras) de una vista
export function prepararRegiones(v) {
  const tam = Math.hypot(v.caja.x1 - v.caja.x0, v.caja.y1 - v.caja.y0);
  const tol = Math.max(0.35, tam * 0.0035);
  v.tol = tol;
  const segs = [];
  const meter = (e, idEnt) => { const p = e.pts; for (let i = 2; i < p.length; i += 2) segs.push({ ax: p[i - 2], ay: p[i - 1], bx: p[i], by: p[i + 1], ent: idEnt }); };
  for (const e of v.visibles) meter(e, e.id);
  if (segs.length > MAX_SEGS_VISTA) { // vista de conjunto o demasiado compleja: no se modela
    v.compleja = true; v.arr = { caras: [], contornos: [] }; v.siluetas = []; return;
  }
  v.arr = arreglo(segs, tol);
  // caras rayadas (material cortado)
  for (const f of v.arr.caras) f.rayada = 0;
  if (v.rayado.length) {
    for (const r of v.rayado) {
      const mx = (r.pts[0] + r.pts[2]) / 2, my = (r.pts[1] + r.pts[3]) / 2;
      for (const f of v.arr.caras) { // la más pequeña que contenga el punto medio
        if (dentroCaja(f.caja, mx, my) && contiene(f, mx, my)) { f.rayada++; break; }
      }
    }
  }
  v.siluetas = v.arr.contornos.filter(k => !k.madre);
}
import { puntoEnCara } from './geometria.js';
const contiene = (f, x, y) => puntoEnCara(x, y, f);
