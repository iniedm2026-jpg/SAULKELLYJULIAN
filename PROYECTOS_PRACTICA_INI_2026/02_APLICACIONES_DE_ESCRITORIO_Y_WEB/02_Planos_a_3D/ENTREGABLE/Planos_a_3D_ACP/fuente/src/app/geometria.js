// Geometría 2D: utilidades de polígonos, ajuste de arcos y círculos a polilíneas, índice espacial y el arreglo plano
// (segmentos → caras cerradas) con el que se obtienen las regiones de cada vista del plano.

export const dist = (ax, ay, bx, by) => Math.hypot(bx - ax, by - ay);

export function areaFirmada(p) { // p: [x0,y0,x1,y1,...] (anillo sin repetir el primero)
  let a = 0; const n = p.length;
  for (let i = 0, j = n - 2; i < n; j = i, i += 2) a += p[j] * p[i + 1] - p[i] * p[j + 1];
  return a / 2;
}

export function cajaDe(p, c = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity }) {
  for (let i = 0; i < p.length; i += 2) {
    if (p[i] < c.x0) c.x0 = p[i]; if (p[i] > c.x1) c.x1 = p[i];
    if (p[i + 1] < c.y0) c.y0 = p[i + 1]; if (p[i + 1] > c.y1) c.y1 = p[i + 1];
  }
  return c;
}
export const cajaVacia = () => ({ x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity });
export const unirCaja = (a, b) => ({ x0: Math.min(a.x0, b.x0), y0: Math.min(a.y0, b.y0), x1: Math.max(a.x1, b.x1), y1: Math.max(a.y1, b.y1) });
export const ampliarCaja = (c, m) => ({ x0: c.x0 - m, y0: c.y0 - m, x1: c.x1 + m, y1: c.y1 + m });
export const cajasTocan = (a, b, m = 0) => a.x0 - m <= b.x1 && b.x0 - m <= a.x1 && a.y0 - m <= b.y1 && b.y0 - m <= a.y1;
export const dentroCaja = (c, x, y, m = 0) => x >= c.x0 - m && x <= c.x1 + m && y >= c.y0 - m && y <= c.y1 + m;
export const cajaContiene = (a, b, m = 0) => b.x0 >= a.x0 - m && b.x1 <= a.x1 + m && b.y0 >= a.y0 - m && b.y1 <= a.y1 + m;
export const separacionCajas = (a, b) => Math.hypot(Math.max(0, a.x0 - b.x1, b.x0 - a.x1), Math.max(0, a.y0 - b.y1, b.y0 - a.y1));

export function puntoEnAnillo(x, y, p) {
  let dentro = false; const n = p.length;
  for (let i = 0, j = n - 2; i < n; j = i, i += 2) {
    const xi = p[i], yi = p[i + 1], xj = p[j], yj = p[j + 1];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) dentro = !dentro;
  }
  return dentro;
}
// cara = { anillo, huecos: [anillo] }
export function puntoEnCara(x, y, cara) {
  if (!puntoEnAnillo(x, y, cara.anillo)) return false;
  for (const h of cara.huecos || []) if (puntoEnAnillo(x, y, h)) return false;
  return true;
}

export function distPuntoSegmento(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy;
  let t = L2 ? ((px - ax) * dx + (py - ay) * dy) / L2 : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
  return Math.hypot(ax + t * dx - px, ay + t * dy - py);
}
export function distPuntoPolilinea(px, py, p, cerrado = false) {
  let d = Infinity; const n = p.length;
  for (let i = 2; i < n; i += 2) d = Math.min(d, distPuntoSegmento(px, py, p[i - 2], p[i - 1], p[i], p[i + 1]));
  if (cerrado && n >= 4) d = Math.min(d, distPuntoSegmento(px, py, p[n - 2], p[n - 1], p[0], p[1]));
  return d;
}
export function longitud(p) { let L = 0; for (let i = 2; i < p.length; i += 2) L += Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]); return L; }

// Puntos de muestra en el interior de una cara (rejilla adaptada a su caja, recortada a la cara).
export function muestrasCara(cara, n = 120) {
  const c = cajaDe(cara.anillo), w = c.x1 - c.x0, h = c.y1 - c.y0;
  const out = [];
  if (!(w > 0 && h > 0)) return out;
  const paso = Math.sqrt(w * h / n);
  for (let y = c.y0 + paso / 2; y < c.y1; y += paso)
    for (let x = c.x0 + paso / 2; x < c.x1; x += paso) if (puntoEnCara(x, y, cara)) out.push(x, y);
  if (!out.length) { const p = puntoInterior(cara); if (p) out.push(p[0], p[1]); }
  return out;
}
// Un punto con garantía de estar dentro de la cara (barrido horizontal por el centro de la caja).
export function puntoInterior(cara) {
  const c = cajaDe(cara.anillo);
  for (const f of [0.5, 0.37, 0.63, 0.25, 0.75, 0.12, 0.88]) {
    const y = c.y0 + (c.y1 - c.y0) * f; const xs = [];
    for (const r of [cara.anillo, ...(cara.huecos || [])]) {
      const n = r.length;
      for (let i = 0, j = n - 2; i < n; j = i, i += 2) {
        const yi = r[i + 1], yj = r[j + 1];
        if ((yi > y) !== (yj > y)) xs.push(r[i] + (r[j] - r[i]) * (y - yi) / (yj - yi));
      }
    }
    xs.sort((a, b) => a - b);
    let mejor = null, ancho = 0;
    for (let i = 0; i + 1 < xs.length; i += 2) if (xs[i + 1] - xs[i] > ancho) { ancho = xs[i + 1] - xs[i]; mejor = [(xs[i] + xs[i + 1]) / 2, y]; }
    if (mejor) return mejor;
  }
  return null;
}

// Ajuste algebraico de circunferencia (Kåsa) a puntos [x,y,...]. Devuelve {cx, cy, r, err} (err = desviación máxima).
export function ajustarCirculo(p, i0 = 0, i1 = p.length) {
  let n = 0, sx = 0, sy = 0;
  for (let i = i0; i < i1; i += 2) { sx += p[i]; sy += p[i + 1]; n++; }
  if (n < 3) return null;
  const mx = sx / n, my = sy / n;
  let suu = 0, svv = 0, suv = 0, suuu = 0, svvv = 0, suvv = 0, svuu = 0;
  for (let i = i0; i < i1; i += 2) {
    const u = p[i] - mx, v = p[i + 1] - my;
    suu += u * u; svv += v * v; suv += u * v; suuu += u * u * u; svvv += v * v * v; suvv += u * v * v; svuu += v * u * u;
  }
  const det = suu * svv - suv * suv;
  if (Math.abs(det) < 1e-12) return null;
  const b1 = (suuu + suvv) / 2, b2 = (svvv + svuu) / 2;
  const uc = (b1 * svv - b2 * suv) / det, vc = (suu * b2 - suv * b1) / det;
  const cx = uc + mx, cy = vc + my, r = Math.sqrt(uc * uc + vc * vc + (suu + svv) / n);
  let err = 0;
  for (let i = i0; i < i1; i += 2) err = Math.max(err, Math.abs(Math.hypot(p[i] - cx, p[i + 1] - cy) - r));
  return { cx, cy, r, err };
}

const angNorm = a => { while (a <= -Math.PI) a += 2 * Math.PI; while (a > Math.PI) a -= 2 * Math.PI; return a; };

/**
 * Divide una polilínea en entidades: líneas rectas (tramos colineales fusionados) y arcos/círculos (tramos cortos con
 * giro constante, como los que genera el CAD al teselar curvas).
 * @returns [{tipo:'linea', pts:[x0,y0,x1,y1]} | {tipo:'arco', cx,cy,r,a0,a1, pts} | {tipo:'circulo', cx,cy,r, pts}]
 */
export function entidadesDePolilinea(pts, cerrado, tol = 0.35) {
  // limpiar puntos repetidos
  const p = [];
  for (let i = 0; i < pts.length; i += 2) {
    const n = p.length;
    if (n && Math.abs(p[n - 2] - pts[i]) < 1e-6 && Math.abs(p[n - 1] - pts[i + 1]) < 1e-6) continue;
    p.push(pts[i], pts[i + 1]);
  }
  let N = p.length / 2;
  if (N < 2) return [];
  const esCerrado = cerrado || (N > 3 && dist(p[0], p[1], p[2 * N - 2], p[2 * N - 1]) < 1e-3);
  if (esCerrado && dist(p[0], p[1], p[2 * N - 2], p[2 * N - 1]) < 1e-3) { p.length -= 2; N--; }
  // ¿círculo completo?
  if (esCerrado && N >= 8) {
    const c = ajustarCirculo(p);
    if (c && c.err < Math.max(tol, c.r * 0.012) && c.r > 0.5) {
      let maxSeg = 0; for (let i = 0; i < N; i++) { const j = (i + 1) % N; maxSeg = Math.max(maxSeg, dist(p[2 * i], p[2 * i + 1], p[2 * j], p[2 * j + 1])); }
      if (maxSeg < c.r * 0.9) return [{ tipo: 'circulo', cx: c.cx, cy: c.cy, r: c.r, pts: [...p, p[0], p[1]] }];
    }
  }
  const P = esCerrado ? [...p, p[0], p[1]] : p;
  const M = P.length / 2;
  const segL = [], segA = [];
  for (let i = 0; i + 1 < M; i++) { segL.push(dist(P[2 * i], P[2 * i + 1], P[2 * i + 2], P[2 * i + 3])); segA.push(Math.atan2(P[2 * i + 3] - P[2 * i + 1], P[2 * i + 2] - P[2 * i])); }
  const S = segL.length;
  // marcar tramos curvos: giro pequeño y del mismo signo con el siguiente, longitudes parecidas
  const giro = []; for (let i = 0; i + 1 < S; i++) giro.push(angNorm(segA[i + 1] - segA[i]));
  const out = [];
  let i = 0;
  const empujarLinea = (a, b) => { // segmentos a..b-1
    // fusiona colineales
    let s = a;
    while (s < b) {
      let e = s + 1;
      while (e < b && Math.abs(angNorm(segA[e] - segA[s])) < 0.012) e++;
      out.push({ tipo: 'linea', pts: [P[2 * s], P[2 * s + 1], P[2 * e], P[2 * e + 1]] });
      s = e;
    }
  };
  let ultimoFin = 0;
  while (i < S) {
    // buscar racha curva que empieza en el segmento i
    let j = i;
    const sg = giro[i] !== undefined ? Math.sign(giro[i]) : 0;
    while (j < S - 1 && sg !== 0 && Math.sign(giro[j]) === sg && Math.abs(giro[j]) > 0.004 && Math.abs(giro[j]) < 0.55 &&
      segL[j + 1] < 3.2 * segL[j] && segL[j] < 3.2 * segL[j + 1]) j++;
    const nseg = j - i + 1;
    if (nseg >= 3) {
      const c = ajustarCirculo(P, 2 * i, 2 * (j + 1) + 2);
      const maxL = Math.max(...segL.slice(i, j + 1));
      if (c && c.err < Math.max(tol, c.r * 0.015) && maxL < c.r * 1.1) {
        if (i > ultimoFin) empujarLinea(ultimoFin, i);
        const a0 = Math.atan2(P[2 * i + 1] - c.cy, P[2 * i] - c.cx), a1 = Math.atan2(P[2 * (j + 1) + 1] - c.cy, P[2 * (j + 1)] - c.cx);
        out.push({ tipo: 'arco', cx: c.cx, cy: c.cy, r: c.r, a0, a1, ccw: sg > 0, pts: P.slice(2 * i, 2 * (j + 1) + 2) });
        ultimoFin = j + 1; i = j + 1; continue;
      }
    }
    i++;
  }
  if (ultimoFin < S) empujarLinea(ultimoFin, S);
  return out;
}

// Índice espacial uniforme para objetos con caja.
export class Rejilla {
  constructor(caja, celda) {
    this.c = caja; this.t = Math.max(celda, 1e-6);
    this.nx = Math.max(1, Math.min(2048, Math.ceil((caja.x1 - caja.x0) / this.t) + 1));
    this.ny = Math.max(1, Math.min(2048, Math.ceil((caja.y1 - caja.y0) / this.t) + 1));
    this.m = new Map();
  }
  _rng(b) {
    const { c, t } = this;
    return [Math.max(0, Math.floor((b.x0 - c.x0) / t)), Math.max(0, Math.floor((b.y0 - c.y0) / t)),
      Math.min(this.nx - 1, Math.floor((b.x1 - c.x0) / t)), Math.min(this.ny - 1, Math.floor((b.y1 - c.y0) / t))];
  }
  meter(b, v) {
    const [i0, j0, i1, j1] = this._rng(b);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const k = j * this.nx + i; let l = this.m.get(k); if (!l) this.m.set(k, l = []); l.push(v);
    }
  }
  buscar(b) {
    const [i0, j0, i1, j1] = this._rng(b); const s = new Set();
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const l = this.m.get(j * this.nx + i); if (l) for (const v of l) s.add(v); }
    return s;
  }
  // recorre los objetos (índices enteros < n) cercanos a la caja sin repetir y sin crear conjuntos
  paraCada(b, n, fn) {
    if (!this.sello || this.sello.length < n) { this.sello = new Int32Array(n).fill(-1); this.ronda = 0; }
    const r = ++this.ronda;
    const [i0, j0, i1, j1] = this._rng(b);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const l = this.m.get(j * this.nx + i); if (!l) continue;
      for (const v of l) { if (this.sello[v] === r) continue; this.sello[v] = r; fn(v); }
    }
  }
}

function interseccionSegmentos(ax, ay, bx, by, cx, cy, dx, dy) {
  const rx = bx - ax, ry = by - ay, sx = dx - cx, sy = dy - cy;
  const den = rx * sy - ry * sx;
  if (Math.abs(den) < 1e-12) return null;
  const t = ((cx - ax) * sy - (cy - ay) * sx) / den, u = ((cx - ax) * ry - (cy - ay) * rx) / den;
  if (t < -1e-9 || t > 1 + 1e-9 || u < -1e-9 || u > 1 + 1e-9) return null;
  return [t, u];
}

/**
 * Arreglo plano: a partir de segmentos {ax,ay,bx,by,ent}, construye vértices fusionados (tolerancia tol), parte los
 * segmentos en los cruces, elimina los extremos colgantes y extrae las caras cerradas.
 * @returns {{caras:[{anillo, ents, huecos, area, id}], componentes, vertices, aristas}}
 */
export function arreglo(segs, tol) {
  if (!segs.length) return { caras: [], contornos: [] };
  const N = segs.length;
  const X0 = new Float64Array(N), Y0 = new Float64Array(N), X1 = new Float64Array(N), Y1 = new Float64Array(N);
  const caja = cajaVacia(); let Lsum = 0;
  segs.forEach((s, i) => {
    X0[i] = Math.min(s.ax, s.bx) - tol; X1[i] = Math.max(s.ax, s.bx) + tol; Y0[i] = Math.min(s.ay, s.by) - tol; Y1[i] = Math.max(s.ay, s.by) + tol;
    cajaDe([s.ax, s.ay, s.bx, s.by], caja); Lsum += dist(s.ax, s.ay, s.bx, s.by);
  });
  // celda del orden de la longitud media de los segmentos
  const celda = Math.max(tol * 4, Math.min(Lsum / N * 2, (caja.x1 - caja.x0 + caja.y1 - caja.y0) / 50));
  const rej = new Rejilla(ampliarCaja(caja, tol * 2), celda);
  for (let i = 0; i < N; i++) rej.meter({ x0: X0[i], y0: Y0[i], x1: X1[i], y1: Y1[i] }, i);
  const cortes = segs.map(() => [0, 1]);
  const sello = new Int32Array(N).fill(-1);
  for (let i = 0; i < N; i++) {
    const a = segs[i];
    const La = dist(a.ax, a.ay, a.bx, a.by);
    const [ci0, cj0, ci1, cj1] = rej._rng({ x0: X0[i], y0: Y0[i], x1: X1[i], y1: Y1[i] });
    for (let cj = cj0; cj <= cj1; cj++) for (let ci = ci0; ci <= ci1; ci++) {
      const l = rej.m.get(cj * rej.nx + ci); if (!l) continue;
      for (const j of l) {
        if (j <= i || sello[j] === i) continue;
        sello[j] = i;
        if (X0[j] > X1[i] || X1[j] < X0[i] || Y0[j] > Y1[i] || Y1[j] < Y0[i]) continue;
        const b = segs[j];
        const r = interseccionSegmentos(a.ax, a.ay, a.bx, a.by, b.ax, b.ay, b.bx, b.by);
        if (r) { cortes[i].push(r[0]); cortes[j].push(r[1]); continue; }
        // uniones en T o extremos casi tocando (dentro de la tolerancia)
        const Lb = dist(b.ax, b.ay, b.bx, b.by);
        if (La > 0) for (let q = 0; q < 2; q++) {
          const px = q ? b.bx : b.ax, py = q ? b.by : b.ay;
          if (px < X0[i] || px > X1[i] || py < Y0[i] || py > Y1[i]) continue;
          if (distPuntoSegmento(px, py, a.ax, a.ay, a.bx, a.by) < tol) cortes[i].push(Math.max(0, Math.min(1, ((px - a.ax) * (a.bx - a.ax) + (py - a.ay) * (a.by - a.ay)) / (La * La))));
        }
        if (Lb > 0) for (let q = 0; q < 2; q++) {
          const px = q ? a.bx : a.ax, py = q ? a.by : a.ay;
          if (px < X0[j] || px > X1[j] || py < Y0[j] || py > Y1[j]) continue;
          if (distPuntoSegmento(px, py, b.ax, b.ay, b.bx, b.by) < tol) cortes[j].push(Math.max(0, Math.min(1, ((px - b.ax) * (b.bx - b.ax) + (py - b.ay) * (b.by - b.ay)) / (Lb * Lb))));
        }
      }
    }
  }
  // vértices fusionados
  const VX = [], VY = [];
  const rv = new Map(); const ct = tol;
  const vert = (x, y) => {
    const gx = Math.floor(x / ct), gy = Math.floor(y / ct);
    let mejor = -1, md = tol;
    for (let j = gy - 1; j <= gy + 1; j++) for (let i = gx - 1; i <= gx + 1; i++) {
      const l = rv.get(i + ',' + j); if (!l) continue;
      for (const v of l) { const d = dist(x, y, VX[v], VY[v]); if (d <= md) { md = d; mejor = v; } }
    }
    if (mejor >= 0) return mejor;
    const id = VX.length; VX.push(x); VY.push(y);
    const k = gx + ',' + gy; let l = rv.get(k); if (!l) rv.set(k, l = []); l.push(id);
    return id;
  };
  const aristas = new Map(); // "u,v" → {u,v,ent}
  for (let i = 0; i < segs.length; i++) {
    const s = segs[i];
    const ts = cortes[i].sort((x, y) => x - y);
    let prev = vert(s.ax + ts[0] * (s.bx - s.ax), s.ay + ts[0] * (s.by - s.ay));
    for (let k = 1; k < ts.length; k++) {
      if (ts[k] - ts[k - 1] < 1e-9) continue;
      const v = vert(s.ax + ts[k] * (s.bx - s.ax), s.ay + ts[k] * (s.by - s.ay));
      if (v !== prev) {
        const key = prev < v ? prev + ',' + v : v + ',' + prev;
        if (!aristas.has(key)) aristas.set(key, { u: Math.min(prev, v), v: Math.max(prev, v), ent: s.ent });
      }
      prev = v;
    }
  }
  // adyacencia y poda de colgantes
  const ady = VX.map(() => new Set());
  for (const [k, e] of aristas) { ady[e.u].add(e.v); ady[e.v].add(e.u); }
  const cola = []; ady.forEach((s, v) => { if (s.size === 1) cola.push(v); });
  while (cola.length) {
    const v = cola.pop(); if (ady[v].size !== 1) continue;
    const [w] = ady[v]; ady[v].delete(w); ady[w].delete(v);
    if (ady[w].size === 1) cola.push(w);
  }
  const entDe = (u, v) => { const e = aristas.get(u < v ? u + ',' + v : v + ',' + u); return e ? e.ent : -1; };
  // ordenar vecinos por ángulo
  const orden = ady.map((s, v) => [...s].sort((a, b) => Math.atan2(VY[a] - VY[v], VX[a] - VX[v]) - Math.atan2(VY[b] - VY[v], VX[b] - VX[v])));
  const pos = orden.map(l => { const m = new Map(); l.forEach((w, i) => m.set(w, i)); return m; });
  const visit = new Set();
  const ciclos = [];
  for (let u = 0; u < VX.length; u++) for (const v of orden[u]) {
    const k0 = u + '>' + v; if (visit.has(k0)) continue;
    const anillo = [], ents = []; let a = u, b = v, guard = 0;
    while (!visit.has(a + '>' + b) && guard++ < 200000) {
      visit.add(a + '>' + b); anillo.push(VX[a], VY[a]); ents.push(entDe(a, b));
      const l = orden[b], k = pos[b].get(a);
      const c = l[(k - 1 + l.length) % l.length];
      a = b; b = c;
    }
    if (anillo.length >= 6) ciclos.push({ anillo, ents, area: areaFirmada(anillo), v0: u });
  }
  // componentes conexas
  const comp = new Int32Array(VX.length).fill(-1); let nc = 0;
  for (let v = 0; v < VX.length; v++) {
    if (comp[v] >= 0 || !ady[v].size) continue;
    const pila = [v]; comp[v] = nc;
    while (pila.length) { const x = pila.pop(); for (const w of ady[x]) if (comp[w] < 0) { comp[w] = nc; pila.push(w); } }
    nc++;
  }
  const caras = [], contornos = [];
  for (const c of ciclos) {
    c.comp = comp[c.v0];
    if (c.area > 1e-9) caras.push({ anillo: c.anillo, ents: c.ents, huecos: [], area: c.area, comp: c.comp, caja: cajaDe(c.anillo) });
    else if (c.area < -1e-9) contornos.push({ anillo: c.anillo.slice(), ents: c.ents, area: -c.area, comp: c.comp, caja: cajaDe(c.anillo) });
  }
  // anidamiento: cada contorno exterior de una componente que cae dentro de una cara de otra componente es un hueco de ella
  caras.sort((a, b) => a.area - b.area);
  for (const k of contornos) {
    const px = k.anillo[0], py = k.anillo[1];
    let madre = null;
    for (const f of caras) {
      if (f.comp === k.comp || f.area <= k.area || !cajaContiene(f.caja, k.caja, 1e-6)) continue;
      // punto de prueba: un vértice del contorno ligeramente desplazado no sirve; se usa el vértice (no está en f)
      if (puntoEnAnillo(px, py, f.anillo)) { madre = f; break; }
    }
    k.madre = madre;
    if (madre) { madre.huecos.push(k.anillo); (madre.huecosEnts || (madre.huecosEnts = [])).push(k.ents); }
  }
  caras.forEach((f, i) => f.id = i);
  return { caras, contornos, VX, VY };
}

// Unión de caras adyacentes: devuelve los contornos exteriores (sin madre) como silueta de la vista.
export function siluetas(arr) { return arr.contornos.filter(k => !k.madre); }

// Borde de la unión de un conjunto de caras del arreglo: anillos con el material a la izquierda, con la entidad de
// cada tramo. Las aristas compartidas por dos caras del conjunto se cancelan.
export function bordeUnion(caras) {
  const key = (x, y) => x + ',' + y;
  const arist = new Map();
  const meter = (r, ents) => {
    const n = r.length / 2;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      const a = key(r[2 * i], r[2 * i + 1]), b = key(r[2 * j], r[2 * j + 1]);
      const inv = b + '>' + a;
      if (arist.has(inv)) arist.delete(inv);
      else arist.set(a + '>' + b, { a, b, x: r[2 * i], y: r[2 * i + 1], ent: ents ? ents[i] : -1 });
    }
  };
  for (const f of caras) {
    meter(f.anillo, f.ents);
    (f.huecos || []).forEach((h, k) => meter(h, f.huecosEnts && f.huecosEnts[k]));
  }
  const desde = new Map();
  for (const e of arist.values()) { if (!desde.has(e.a)) desde.set(e.a, []); desde.get(e.a).push(e); }
  const anillos = [];
  const usadas = new Set();
  for (const e0 of arist.values()) {
    if (usadas.has(e0)) continue;
    const pts = [], ents = []; let e = e0, guard = 0;
    while (e && !usadas.has(e) && guard++ < 100000) {
      usadas.add(e); pts.push(e.x, e.y); ents.push(e.ent);
      const sig = (desde.get(e.b) || []).filter(x => !usadas.has(x));
      e = sig[0];
    }
    if (pts.length >= 6) anillos.push({ pts, ents });
  }
  return anillos;
}

// Simplificación Douglas-Peucker de un anillo cerrado conservando la entidad de cada tramo.
export function simplificarAnillo(pts, ents, tol) {
  const n = pts.length / 2;
  if (n <= 8) return { pts: pts.slice(), ents: ents ? ents.slice() : null };
  const keep = new Uint8Array(n);
  // forzar vértices donde cambia la entidad
  for (let i = 0; i < n; i++) if (!ents || ents[i] !== ents[(i - 1 + n) % n]) keep[i] = 1;
  // extremos lejanos para anillos de una sola entidad
  let far = 0, dmax = -1;
  for (let i = 1; i < n; i++) { const d = dist(pts[0], pts[1], pts[2 * i], pts[2 * i + 1]); if (d > dmax) { dmax = d; far = i; } }
  keep[0] = 1; keep[far] = 1;
  const idx = []; for (let i = 0; i < n; i++) if (keep[i]) idx.push(i);
  const dp = (i0, i1) => { // i1 puede dar la vuelta
    const m = ((i1 - i0 + n) % n) || n;
    if (m < 2) return;
    let best = -1, bd = tol;
    const ax = pts[2 * i0], ay = pts[2 * i0 + 1], bx = pts[2 * (i1 % n)], by = pts[2 * (i1 % n) + 1];
    for (let k = 1; k < m; k++) {
      const i = (i0 + k) % n;
      const d = distPuntoSegmento(pts[2 * i], pts[2 * i + 1], ax, ay, bx, by);
      if (d > bd) { bd = d; best = i; }
    }
    if (best >= 0) { keep[best] = 1; dp(i0, best); dp(best, i1); }
  };
  for (let k = 0; k < idx.length; k++) dp(idx[k], idx[(k + 1) % idx.length]);
  const op = [], oe = [];
  for (let i = 0; i < n; i++) if (keep[i]) { op.push(pts[2 * i], pts[2 * i + 1]); oe.push(ents ? ents[i] : -1); }
  return { pts: op, ents: oe };
}

// Triangulación por recorte de orejas de un polígono con huecos (anillos [x,y,...]). Devuelve índices en la lista
// de vértices concatenados (exterior y luego huecos).
export function triangular(exterior, huecos = []) {
  const V = [];
  const anillo = (r, ccw) => {
    const n = r.length / 2, idx = [];
    for (let i = 0; i < n; i++) { idx.push(V.length / 2 + i); }
    for (let i = 0; i < n; i++) V.push(r[2 * i], r[2 * i + 1]);
    const a = areaFirmada(r);
    if ((a > 0) !== ccw) idx.reverse();
    return idx;
  };
  let poli = anillo(exterior, true);
  const hs = huecos.filter(h => h.length >= 6).map(h => anillo(h, false));
  // puentes: cada hueco (de derecha a izquierda) se une al vértice visible más cercano del polígono actual
  hs.sort((a, b) => Math.max(...b.map(i => V[2 * i])) - Math.max(...a.map(i => V[2 * i])));
  for (const h of hs) {
    let hi = 0; for (let k = 1; k < h.length; k++) if (V[2 * h[k]] > V[2 * h[hi]]) hi = k;
    const hx = V[2 * h[hi]], hy = V[2 * h[hi] + 1];
    const cands = poli.map((v, k) => ({ k, d: dist(hx, hy, V[2 * v], V[2 * v + 1]) })).sort((a, b) => a.d - b.d);
    let elegido = cands[0].k;
    for (const c of cands.slice(0, 60)) {
      const px = V[2 * poli[c.k]], py = V[2 * poli[c.k] + 1];
      let cruza = false;
      const prueba = (lista) => {
        for (let k = 0; k < lista.length && !cruza; k++) {
          const a = lista[k], b = lista[(k + 1) % lista.length];
          if (a === poli[c.k] || b === poli[c.k] || a === h[hi] || b === h[hi]) continue;
          if (segCruzan(hx, hy, px, py, V[2 * a], V[2 * a + 1], V[2 * b], V[2 * b + 1])) cruza = true;
        }
      };
      prueba(poli); for (const h2 of hs) prueba(h2);
      if (!cruza) { elegido = c.k; break; }
    }
    const hRot = h.slice(hi).concat(h.slice(0, hi));
    poli = poli.slice(0, elegido + 1).concat(hRot, [hRot[0], poli[elegido]], poli.slice(elegido + 1));
  }
  // recorte de orejas
  const tris = [];
  let l = poli.slice();
  let guard = 0;
  while (l.length > 3 && guard++ < 100000) {
    let cortado = false;
    const n = l.length;
    for (let k = 0; k < n; k++) {
      const a = l[(k - 1 + n) % n], b = l[k], c = l[(k + 1) % n];
      const ax = V[2 * a], ay = V[2 * a + 1], bx = V[2 * b], by = V[2 * b + 1], cx = V[2 * c], cy = V[2 * c + 1];
      const cr = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
      if (cr <= 1e-12) continue; // reflejo o degenerado
      let dentro = false;
      for (let m = 0; m < n && !dentro; m++) {
        const p = l[m]; if (p === a || p === b || p === c) continue;
        const px = V[2 * p], py = V[2 * p + 1];
        if ((px === ax && py === ay) || (px === bx && py === by) || (px === cx && py === cy)) continue;
        if (enTriangulo(px, py, ax, ay, bx, by, cx, cy)) dentro = true;
      }
      if (dentro) continue;
      tris.push(a, b, c); l.splice(k, 1); cortado = true; break;
    }
    if (!cortado) { // degenerado: cortar el de menor área para avanzar
      let mk = 0, ma = Infinity;
      for (let k = 0; k < l.length; k++) {
        const a = l[(k - 1 + l.length) % l.length], b = l[k], c = l[(k + 1) % l.length];
        const cr = Math.abs((V[2 * b] - V[2 * a]) * (V[2 * c + 1] - V[2 * a + 1]) - (V[2 * b + 1] - V[2 * a + 1]) * (V[2 * c] - V[2 * a]));
        if (cr < ma) { ma = cr; mk = k; }
      }
      const n2 = l.length; const a = l[(mk - 1 + n2) % n2], b = l[mk], c = l[(mk + 1) % n2];
      if (ma > 1e-12) tris.push(a, b, c);
      l.splice(mk, 1);
    }
  }
  if (l.length === 3) tris.push(l[0], l[1], l[2]);
  return { V, tris };
}
function enTriangulo(px, py, ax, ay, bx, by, cx, cy) {
  const d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by), d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy), d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay);
  const neg = d1 < 0 || d2 < 0 || d3 < 0, pos = d1 > 0 || d2 > 0 || d3 > 0;
  return !(neg && pos);
}
function segCruzan(ax, ay, bx, by, cx, cy, dx, dy) {
  const o = (px, py, qx, qy, rx, ry) => Math.sign((qx - px) * (ry - py) - (qy - py) * (rx - px));
  const o1 = o(ax, ay, bx, by, cx, cy), o2 = o(ax, ay, bx, by, dx, dy), o3 = o(cx, cy, dx, dy, ax, ay), o4 = o(cx, cy, dx, dy, bx, by);
  return o1 * o2 < 0 && o3 * o4 < 0;
}

// Recorte de un anillo por el semiplano n·p >= c (Sutherland-Hodgman), conservando entidades; el tramo nuevo sobre la
// recta de corte lleva entidad -2.
export function recortarSemiplano(pts, ents, nx, ny, c) {
  const n = pts.length / 2; const op = [], oe = [];
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const ax = pts[2 * i], ay = pts[2 * i + 1], bx = pts[2 * j], by = pts[2 * j + 1];
    const da = nx * ax + ny * ay - c, db = nx * bx + ny * by - c;
    const e = ents ? ents[i] : -1;
    if (da >= 0) { op.push(ax, ay); oe.push(db >= 0 ? e : e); }
    if ((da >= 0) !== (db >= 0)) {
      const t = da / (da - db);
      op.push(ax + (bx - ax) * t, ay + (by - ay) * t); oe.push(da >= 0 ? -2 : e);
    }
  }
  // la arista que sale de un punto de corte cuando el siguiente queda dentro es la del tramo original
  return { pts: op, ents: oe };
}
