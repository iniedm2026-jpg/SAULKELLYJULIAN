// Reconstrucción 3D a partir de las vistas analizadas de un plano.
//  1) Relación entre vistas: la vista principal (alzado) fija X (derecha) y Z (arriba); las vistas alineadas con ella
//     comparten un eje y la profundidad (Y) se orienta por adyacencia: en tercer diedro el borde que mira a la vista
//     vecina es el frente; en primer diedro, la cara posterior. Las vistas no alineadas (cortes colocados aparte) se encajan probando
//     las orientaciones posibles y comparando medidas y posiciones de aristas.
//  2) Pieza de revolución (eje de simetría, vista extrema circular o cotas Ø): se gira el semiperfil (en cortes, las
//     caras rayadas) y se restan los agujeros fuera del eje.
//  3) Pieza prismática: intersección de las extrusiones de las siluetas de cada vista (envolvente visual), refinada
//     con las caras de cada vista (lo que no está ocupado a cierta profundidad se vacía) y resta de agujeros, con su
//     profundidad tomada de líneas ocultas o de cortes cuando las hay.
// Cada cara del sólido lleva la vista y la línea del plano que la generó.
import { Solido, Poligono, unirTodos } from './csg.js';
import {
  areaFirmada, cajaDe, puntoEnAnillo, muestrasCara, bordeUnion, simplificarAnillo, triangular, recortarSemiplano,
  distPuntoSegmento, puntoInterior, puntoEnCara,
} from './geometria.js';

const EJES = ['X', 'Y', 'Z'];

// ------------------------------------------------------------------------------------------------- relación de vistas
function infoVista(v, fRef) {
  const f = v.escala && fRef ? fRef / v.escala : 1; // página → unidades de modelo
  const c = v.caja;
  return { v, f, pcx: (c.x0 + c.x1) / 2, pcy: (c.y0 + c.y1) / 2, ancho: (c.x1 - c.x0) * f, alto: (c.y1 - c.y0) * f };
}

export function relacionarVistas(an, opciones = {}) {
  const tercerDiedro = opciones.diedro ? opciones.diedro === 3 : an.unidades === 'in';
  let cands = an.vistas.filter(v => v.tipo === 'ortogonal' && v.arr && v.arr.caras.length);
  if (!cands.length) cands = an.vistas.filter(v => v.tipo === 'detalle' && v.arr && v.arr.caras.length);
  if (opciones.excluir) cands = cands.filter(v => !opciones.excluir.includes(v.id));
  if (!cands.length) return { vistas: [], tercerDiedro };
  // escala de referencia: la más frecuente entre las vistas
  const escs = cands.map(v => v.escala).filter(Boolean);
  const fRef = escs.length ? moda(escs) : null;
  const I = cands.map(v => infoVista(v, fRef));
  const maxDim = Math.max(...I.map(i => Math.max(i.ancho, i.alto)));
  // descartar vistas diminutas frente a la mayor (símbolos, flechas)
  const J = I.filter(i => Math.max(i.ancho, i.alto) > 0.12 * maxDim);
  const tolE = (a, b) => Math.abs(a - b) <= Math.max(2, 0.05 * Math.max(a, b));
  const alineH = (a, b) => a.f === b.f && tolE(a.alto, b.alto) && Math.abs(a.v.caja.y0 - b.v.caja.y0) * a.f < Math.max(3, 0.06 * a.alto) &&
    (a.v.caja.x1 < b.v.caja.x0 || b.v.caja.x1 < a.v.caja.x0);
  const alineV = (a, b) => a.f === b.f && tolE(a.ancho, b.ancho) && Math.abs(a.v.caja.x0 - b.v.caja.x0) * a.f < Math.max(3, 0.06 * a.ancho) &&
    (a.v.caja.y1 < b.v.caja.y0 || b.v.caja.y1 < a.v.caja.y0);
  const vecinos = new Map(J.map(i => [i, []]));
  for (let a = 0; a < J.length; a++) for (let b = a + 1; b < J.length; b++) {
    const A = J[a], B = J[b];
    if (alineH(A, B)) { vecinos.get(A).push({ o: B, rel: 'h' }); vecinos.get(B).push({ o: A, rel: 'h' }); }
    else if (alineV(A, B)) { vecinos.get(A).push({ o: B, rel: 'v' }); vecinos.get(B).push({ o: A, rel: 'v' }); }
  }
  // vista principal
  const puntua = i => {
    let s = 3 * vecinos.get(i).length;
    const et = i.v.etiqueta && i.v.etiqueta.tipo;
    if (et === 'frontal') s += 6;
    if (et === 'superior' || et === 'inferior' || et === 'lateral') s -= 2;
    if (esCircular(i.v)) s -= 4;
    s += 0.5 * (i.ancho * i.alto) / (maxDim * maxDim);
    return s;
  };
  let principal = J[0];
  if (opciones.principal != null) principal = J.find(i => i.v.id === opciones.principal) || principal;
  else for (const i of J) if (puntua(i) > puntua(principal)) principal = i;
  // asignación por adyacencia (BFS)
  const asign = new Map();
  const rango = [null, null, null]; // [min,max] en cada eje 3D
  const fijarRango = (eje, lo, hi) => {
    if (!rango[eje]) rango[eje] = [lo, hi];
    else { rango[eje][0] = Math.min(rango[eje][0], lo); rango[eje][1] = Math.max(rango[eje][1], hi); }
  };
  const colocar = (i, u, w, d, c) => {
    i.u = u; i.w = w; i.d = d; i.c = c; asign.set(i, true);
    fijarRango(u.eje, c[u.eje] - i.ancho / 2, c[u.eje] + i.ancho / 2);
    fijarRango(w.eje, c[w.eje] - i.alto / 2, c[w.eje] + i.alto / 2);
  };
  colocar(principal, { eje: 0, s: 1 }, { eje: 2, s: 1 }, { eje: 1, s: -1 }, [0, 0, 0]);
  const cola = [principal];
  while (cola.length) {
    const A = cola.shift();
    for (const { o: N, rel } of vecinos.get(A)) {
      if (asign.has(N)) continue;
      const c = [0, 0, 0];
      if (rel === 'h') { // comparte el eje vertical de A
        // tercer diedro: el borde contiguo a A es la cara que mira al observador de A; primer diedro: la opuesta
        const der = N.v.caja.x0 > A.v.caja.x1;
        const k3 = tercerDiedro ? 1 : -1;
        const w = { ...A.w };
        const u = { eje: A.d.eje, s: (der ? -A.d.s : A.d.s) * k3 };
        const d = { eje: A.u.eje, s: (tercerDiedro ? 1 : -1) * (der ? 1 : -1) * A.u.s };
        c[w.eje] = A.c[w.eje] + w.s * (A.pcy - N.pcy) * N.f;
        c[u.eje] = rango[u.eje] ? (rango[u.eje][0] + rango[u.eje][1]) / 2 : 0;
        colocar(N, u, w, d, c);
      } else { // comparte el eje horizontal de A
        const arriba = N.v.caja.y1 < A.v.caja.y0;
        const k3 = tercerDiedro ? 1 : -1;
        const u = { ...A.u };
        const w = { eje: A.d.eje, s: (arriba ? -A.d.s : A.d.s) * k3 };
        const d = { eje: A.w.eje, s: (tercerDiedro ? 1 : -1) * (arriba ? 1 : -1) * A.w.s };
        c[u.eje] = A.c[u.eje] + u.s * (N.pcx - A.pcx) * N.f;
        c[w.eje] = rango[w.eje] ? (rango[w.eje][0] + rango[w.eje][1]) / 2 : 0;
        colocar(N, u, w, d, c);
      }
      cola.push(N);
    }
  }
  // vistas no alineadas: probar orientaciones
  const libres = J.filter(i => !asign.has(i));
  const avisos = [];
  for (const N of libres.sort((a, b) => b.ancho * b.alto - a.ancho * a.alto)) {
    const mejor = encajarVistaLibre(N, [...asign.keys()], rango);
    if (mejor) { colocar(N, mejor.u, mejor.w, mejor.d, mejor.c); N.encajeLibre = mejor.puntos; }
    else avisos.push(`La vista ${N.v.id + 1}${N.v.etiqueta ? ' («' + N.v.etiqueta.texto + '»)' : ''} no se pudo relacionar con las demás y no se usa en el modelo.`);
  }
  const vistas = [...asign.keys()];
  for (const i of vistas) prepararCoordenadas(i);
  return { vistas, principal, rango, tercerDiedro, avisos, fRef, an };
}

const moda = l => { const m = new Map(); for (const x of l) m.set(x, (m.get(x) || 0) + 1); return [...m].sort((a, b) => b[1] - a[1])[0][0]; };

function fiable(i) {
  const v = i.v;
  const areaSil = (v.siluetas || []).reduce((t, k) => t + k.area, 0);
  const areaCaja = (v.caja.x1 - v.caja.x0) * (v.caja.y1 - v.caja.y0);
  if (areaSil >= 0.12 * areaCaja) return true;
  const enCaras = new Set(); for (const f of v.arr.caras) for (const e of f.ents) enCaras.add(e);
  let L = 0, Lc = 0; for (const e of v.visibles) { L += e.L; if (enCaras.has(e.id)) Lc += e.L; }
  return L > 0 && Lc / L >= 0.6;
}
function esCircular(v) {
  // silueta única cuyos puntos están todos a la misma distancia del centro de la vista (aunque la corten ranuras)
  const s = v.siluetas || [];
  if (s.length !== 1) return false;
  const c = v.caja, cx = (c.x0 + c.x1) / 2, cy = (c.y0 + c.y1) / 2, R = Math.max(c.x1 - c.x0, c.y1 - c.y0) / 2;
  if (Math.abs((c.x1 - c.x0) - (c.y1 - c.y0)) > 0.04 * R * 2) return false;
  const p = s[0].anillo; let malos = 0;
  for (let k = 0; k < p.length; k += 2) if (Math.abs(Math.hypot(p[k] - cx, p[k + 1] - cy) - R) > 0.04 * R) malos++;
  return malos <= 0.12 * p.length / 2;
}

// Posiciones de aristas perpendiculares a un eje de la vista (en coordenadas 3D absolutas si la vista está colocada)
function posicionesAristas(i, eje2d) { // eje2d 'u' o 'w'
  const out = [];
  for (const e of i.v.visibles) {
    if (e.tipo === 'linea') {
      const dx = Math.abs(e.pts[2] - e.pts[0]), dy = Math.abs(e.pts[3] - e.pts[1]);
      if (eje2d === 'u' && dx < 0.02 * dy && dy > 0) out.push({ p: e.pts[0], L: e.L });
      if (eje2d === 'w' && dy < 0.02 * dx && dx > 0) out.push({ p: e.pts[1], L: e.L });
    } else if (e.tipo === 'circulo' || e.tipo === 'arco') {
      // extremos de círculos (tangentes)
      if (e.tipo === 'circulo') {
        if (eje2d === 'u') out.push({ p: e.cx - e.r, L: e.r }, { p: e.cx + e.r, L: e.r });
        else out.push({ p: e.cy - e.r, L: e.r }, { p: e.cy + e.r, L: e.r });
      }
    }
  }
  return out;
}
function a3(i, eje2d, p) { // coordenada de página → coordenada 3D en el eje correspondiente
  return eje2d === 'u' ? i.c[i.u.eje] + i.u.s * (p - i.pcx) * i.f : i.c[i.w.eje] + i.w.s * (i.pcy - p) * i.f;
}

function encajarVistaLibre(N, colocadas, rango) {
  // posiciones de referencia por eje 3D
  const ref = [[], [], []];
  for (const A of colocadas) {
    for (const e2 of ['u', 'w']) {
      const eje = A[e2].eje;
      for (const { p, L } of posicionesAristas(A, e2)) ref[eje].push({ x: a3(A, e2, p), L });
    }
  }
  const opciones = [];
  for (let ue = 0; ue < 3; ue++) for (let we = 0; we < 3; we++) {
    if (ue === we) continue;
    for (const us of [1, -1]) for (const ws of [1, -1]) {
      const de = 3 - ue - we;
      // medidas
      let pen = 0;
      if (rango[ue]) { const L = rango[ue][1] - rango[ue][0]; pen += Math.abs(L - N.ancho) / Math.max(L, N.ancho); }
      if (rango[we]) { const L = rango[we][1] - rango[we][0]; pen += Math.abs(L - N.alto) / Math.max(L, N.alto); }
      if (pen > 0.35) continue;
      const c = [0, 0, 0];
      c[ue] = rango[ue] ? (rango[ue][0] + rango[ue][1]) / 2 : 0;
      c[we] = rango[we] ? (rango[we][0] + rango[we][1]) / 2 : 0;
      const cand = { v: N.v, f: N.f, pcx: N.pcx, pcy: N.pcy, u: { eje: ue, s: us }, w: { eje: we, s: ws }, c };
      // correlación de aristas
      let acierto = 0, total = 0;
      for (const e2 of ['u', 'w']) {
        const eje = cand[e2].eje, L3 = rango[eje] ? rango[eje][1] - rango[eje][0] : (e2 === 'u' ? N.ancho : N.alto);
        for (const { p, L } of posicionesAristas(N, e2)) {
          const x = a3(cand, e2, p);
          total += L;
          if (ref[eje].some(r => Math.abs(r.x - x) < 0.015 * L3 + 0.5)) acierto += L;
        }
      }
      const corr = total ? acierto / total : 0;
      let puntos = corr - pen * 1.5;
      if (we === 2 && ws === 1) puntos += 0.08; // preferencia: la vertical de la hoja sigue siendo Z
      if (us === 1) puntos += 0.02;
      opciones.push({ u: cand.u, w: cand.w, d: { eje: de, s: 1 }, c, puntos, corr, pen });
    }
  }
  opciones.sort((a, b) => b.puntos - a.puntos);
  const m = opciones[0];
  if (!m || m.puntos < 0.05) return null;
  return m;
}

// Convierte la geometría de la vista a coordenadas 3D del plano de la vista: (A, B) = (coord. en eje u, coord. en eje w)
function prepararCoordenadas(i) {
  const conv = p => { const o = new Array(p.length); for (let k = 0; k < p.length; k += 2) { o[k] = a3(i, 'u', p[k]); o[k + 1] = a3(i, 'w', p[k + 1]); } return o; };
  i.conv = conv;
  i.aPagina = (A, B) => [i.pcx + (A - i.c[i.u.eje]) * i.u.s / i.f, i.pcy - (B - i.c[i.w.eje]) * i.w.s / i.f];
  i.silAB = (i.v.siluetas || []).map(k => ({ pts: conv(k.anillo), ents: k.ents }));
  i.carasAB = i.v.arr.caras.map(f => ({
    anillo: conv(f.anillo), huecos: f.huecos.map(conv), huecosEnts: f.huecosEnts || [], ents: f.ents, rayada: f.rayada, id: f.id, area: f.area,
  }));
}

// ------------------------------------------------------------------------------------------------- utilidades 3D
const P3 = (i, A, B, D) => { const p = [0, 0, 0]; p[i.u.eje] = A; p[i.w.eje] = B; p[i.d.eje] = D; return p; };

// Extrusión de un polígono (anillos en coordenadas AB de la vista) entre D0 y D1 a lo largo del eje de la vista.
export function extruir(i, exterior, huecos, D0, D1, etiqueta) {
  const pols = [];
  // sentido de los anillos: exterior antihorario y huecos horarios, como espera la triangulación de las tapas (si no,
  // las caras laterales quedarían orientadas al revés que las tapas y el sólido no sería cerrado)
  exterior = sentido(exterior, true); huecos = huecos.map(h => sentido(h, false));
  const anillos = [exterior, ...huecos];
  for (const r of anillos) {
    const n = r.pts.length / 2;
    for (let k = 0; k < n; k++) {
      const j = (k + 1) % n;
      const a = r.pts.slice(2 * k, 2 * k + 2), b = r.pts.slice(2 * j, 2 * j + 2);
      if (Math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-9) continue;
      const v = [P3(i, a[0], a[1], D0), P3(i, b[0], b[1], D0), P3(i, b[0], b[1], D1), P3(i, a[0], a[1], D1)];
      const p = new Poligono(v, { ...etiqueta, ent: r.ents ? r.ents[k] : -1, lado: 1 });
      if (p.p) pols.push(p);
    }
  }
  const { V, tris } = triangular(exterior.pts, huecos.map(h => h.pts));
  for (let t = 0; t < tris.length; t += 3) {
    const [a, b, c] = [tris[t], tris[t + 1], tris[t + 2]];
    const q = k => [V[2 * k], V[2 * k + 1]];
    const t0 = [P3(i, ...q(a), D0), P3(i, ...q(c), D0), P3(i, ...q(b), D0)];
    const t1 = [P3(i, ...q(a), D1), P3(i, ...q(b), D1), P3(i, ...q(c), D1)];
    for (const tv of [t0, t1]) { const p = new Poligono(tv, { ...etiqueta, ent: -1, tapa: 1 }); if (p.p) pols.push(p); }
  }
  return orientar(new Solido(pols));
}
function sentido(r, antihorario) {
  if ((areaFirmada(r.pts) > 0) === antihorario) return r;
  const n = r.pts.length / 2, pts = new Array(r.pts.length), ents = r.ents ? new Array(n) : null;
  for (let j = 0; j < n; j++) { pts[2 * j] = r.pts[2 * (n - 1 - j)]; pts[2 * j + 1] = r.pts[2 * (n - 1 - j) + 1]; if (ents) ents[j] = r.ents[(n - 2 - j + n) % n]; }
  return { pts, ents };
}
// Volumen con signo; si es negativo, el sólido está del revés y se invierte.
function orientar(s) {
  let vol = 0;
  for (const p of s.pols) {
    const v = p.v;
    for (let k = 1; k + 1 < v.length; k++) {
      const a = v[0], b = v[k], c = v[k + 1];
      vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6;
    }
  }
  if (vol < 0) for (const p of s.pols) p.invertir();
  return s;
}

// ------------------------------------------------------------------------------------------------- revolución
function detectarRevolucion(rel, an) {
  const V = rel.vistas;
  for (const i of V) {
    const v = i.v;
    // ejes candidatos: líneas de eje de la vista, horizontales o verticales, que crucen la mayor parte de la vista
    const cands = [];
    for (const e of v.ejes) {
      const [x0, y0, x1, y1] = e.pts;
      if (Math.abs(x0 - x1) < 0.6) cands.push({ vertical: true, pos: (x0 + x1) / 2, L: Math.abs(y1 - y0) });
      else if (Math.abs(y0 - y1) < 0.6) cands.push({ vertical: false, pos: (y0 + y1) / 2, L: Math.abs(x1 - x0) });
    }
    // eje por simetría geométrica de la silueta (centro de la caja)
    cands.push({ vertical: true, pos: (v.caja.x0 + v.caja.x1) / 2, L: 0, geo: true }, { vertical: false, pos: (v.caja.y0 + v.caja.y1) / 2, L: 0, geo: true });
    for (const ax of cands) {
      const ext = ax.vertical ? v.caja.y1 - v.caja.y0 : v.caja.x1 - v.caja.x0;
      if (!ax.geo && ax.L < 0.6 * ext) continue;
      const sim = simetria(v, ax);
      if (sim < 0.9) continue;
      ax.sim = sim;
      const ejeGiro = ax.vertical ? i.w.eje : i.u.eje;
      const posEje3 = ax.vertical ? a3(i, 'u', ax.pos) : a3(i, 'w', ax.pos);
      const ejeRad = ax.vertical ? i.u.eje : i.w.eje;
      // vistas extremas (miran a lo largo del eje) y demás alzados (contienen el eje)
      const extremas = V.filter(o => o !== i && o.d.eje === ejeGiro);
      const otrasElev = V.filter(o => o !== i && o.d.eje !== ejeGiro);
      let ok = false, motivo = '', noCircular = false, cE = null;
      // los demás alzados deben mostrar el mismo perfil
      let alzadosIguales = true;
      for (const o of otrasElev) if (!perfilesParecidos(i, o, ax, ejeGiro, posEje3)) { alzadosIguales = false; break; }
      if (!alzadosIguales) continue;
      if (extremas.length) {
        const E = extremas[0];
        // centro de la vista extrema sobre el eje
        cE = [0, 0]; const cen3 = [0, 0, 0]; cen3[ejeRad] = posEje3; cen3[i.d.eje] = rel.rango[i.d.eje] ? (rel.rango[i.d.eje][0] + rel.rango[i.d.eje][1]) / 2 : 0;
        cE[0] = cen3[E.u.eje]; cE[1] = cen3[E.w.eje];
        const circ = esCircular(E.v);
        const conc = circulosConcentricos(E, cE);
        if (!circ && conc < 1) continue;
        if (!lineasExtremasCompatibles(E, cE)) continue;
        ok = true; noCircular = !circ;
        motivo = circ ? 'vista extrema circular' : 'vista extrema con círculos concéntricos';
      } else if (otrasElev.length) {
        ok = true; motivo = 'alzados con el mismo perfil';
      } else {
        const diam = an.textos.some(t => /[ØⲐ⌀∅]|DIA\b|DIAM/i.test(t.s) && cerca(t, v.cajaAmplia));
        if (diam || v.corte || ax.L > 0) { ok = true; motivo = diam ? 'cotas de diámetro' : 'eje de simetría'; }
      }
      if (ok) return { i, ax, motivo, extrema: extremas[0] || null, noCircular, cE: cE && centroExtremo(extremas[0], cE) };
    }
  }
  return null;
}
const cerca = (t, c) => t.cx > c.x0 - 40 && t.cx < c.x1 + 40 && t.cy > c.y0 - 40 && t.cy < c.y1 + 40;

function simetria(v, ax) {
  // fracción de longitud visible cuya imagen especular cae sobre otra línea visible
  const segs = [];
  for (const e of v.visibles) { const p = e.pts; for (let k = 2; k < p.length; k += 2) segs.push([p[k - 2], p[k - 1], p[k], p[k + 1]]); }
  const tol = Math.max(0.8, 0.008 * Math.max(v.caja.x1 - v.caja.x0, v.caja.y1 - v.caja.y0));
  let L = 0, ok = 0;
  const refl = (x, y) => ax.vertical ? [2 * ax.pos - x, y] : [x, 2 * ax.pos - y];
  // muestreo
  for (const s of segs) {
    const l = Math.hypot(s[2] - s[0], s[3] - s[1]); if (!l) continue;
    const n = Math.max(1, Math.min(6, Math.round(l / (tol * 3))));
    for (let k = 0; k < n; k++) {
      const t = (k + 0.5) / n, [x, y] = refl(s[0] + (s[2] - s[0]) * t, s[1] + (s[3] - s[1]) * t);
      L += l / n;
      for (const q of segs) {
        if (Math.min(q[0], q[2]) - tol > x || Math.max(q[0], q[2]) + tol < x || Math.min(q[1], q[3]) - tol > y || Math.max(q[1], q[3]) + tol < y) continue;
        if (distPuntoSegmento(x, y, q[0], q[1], q[2], q[3]) < tol) { ok += l / n; break; }
      }
    }
  }
  return L ? ok / L : 0;
}
function radioSilueta(E, cE) { // radio medio y desviación de la silueta exterior respecto al centro cE (coords AB)
  const s = E.silAB[0]; if (!s) return null;
  let mn = Infinity, mx = 0;
  for (let k = 0; k < s.pts.length; k += 2) { const d = Math.hypot(s.pts[k] - cE[0], s.pts[k + 1] - cE[1]); mn = Math.min(mn, d); mx = Math.max(mx, d); }
  return { mn, mx };
}
function circulosConcentricos(E, cE) {
  const tam = Math.max(E.ancho, E.alto);
  let n = 0;
  for (const e of E.v.visibles) {
    if (e.tipo !== 'circulo' && !(e.tipo === 'arco' && Math.abs(e.a1 - e.a0) > 1)) continue;
    const c = E.conv([e.cx, e.cy]);
    if (Math.hypot(c[0] - cE[0], c[1] - cE[1]) < 0.03 * tam) n++;
  }
  return n;
}
// Centro de la vista extrema: el de su mayor circunferencia concéntrica (más exacto que el que da la alineación)
function centroExtremo(E, cE) {
  const tam = Math.max(E.ancho, E.alto);
  let mejor = null, rm = 0;
  for (const e of E.v.visibles) {
    if (e.tipo !== 'circulo' && !(e.tipo === 'arco' && Math.abs(e.a1 - e.a0) > 1)) continue;
    const c = E.conv([e.cx, e.cy]);
    if (Math.hypot(c[0] - cE[0], c[1] - cE[1]) < 0.03 * tam && e.r > rm) { rm = e.r; mejor = c; }
  }
  return mejor || cE;
}
// Radios (en unidades de modelo) de las circunferencias y arcos de la vista extrema centrados en el eje, vistos u ocultos
function radiosConcentricos(E, cE) {
  const tam = Math.max(E.ancho, E.alto), out = [];
  const curvas = [...E.v.visibles, ...E.v.ocultas.map(o => o.curva).filter(Boolean)];
  for (const e of curvas) {
    if (e.tipo !== 'circulo' && e.tipo !== 'arco') continue;
    const c = E.conv([e.cx, e.cy]);
    if (Math.hypot(c[0] - cE[0], c[1] - cE[1]) < 0.03 * tam) out.push(e.r * E.f);
  }
  return out;
}
function lineasExtremasCompatibles(E, cE) {
  // rectas interiores largas de la vista extrema: solo radiales (almenas, ranuras) o de una única dirección (ranura)
  const v = E.v, tam = Math.max(E.ancho, E.alto);
  const enSilueta = new Set((v.siluetas || []).flatMap(k => k.ents));
  const dirs = new Set(); let noRadiales = 0;
  for (const e of v.visibles) {
    if (e.tipo !== 'linea' || enSilueta.has(e.id)) continue;
    const p = E.conv(e.pts); const L = Math.hypot(p[2] - p[0], p[3] - p[1]);
    if (L < 0.08 * tam) continue;
    let a = Math.atan2(p[3] - p[1], p[2] - p[0]); if (a < 0) a += Math.PI;
    dirs.add(Math.round(a / 0.1) % 31);
    const d = distRecta(cE[0], cE[1], p);
    if (d > 0.12 * tam) noRadiales++;
  }
  return dirs.size <= 1 || noRadiales === 0;
}
const distRecta = (x, y, p) => { const dx = p[2] - p[0], dy = p[3] - p[1], L = Math.hypot(dx, dy) || 1; return Math.abs((x - p[0]) * dy - (y - p[1]) * dx) / L; };
// ¿Muestran dos alzados el mismo perfil respecto al eje? Se comparan las siluetas en una rejilla (a lo largo del eje y
// a distancia del eje).
function perfilesParecidos(i, o, ax, ejeGiro, posEje3) {
  const otroI = ax.vertical ? i.u.eje : i.w.eje;
  const ejeO = o.u.eje === ejeGiro ? 'w' : 'u'; // eje de o perpendicular al de giro
  const otroO = ejeO === 'u' ? o.u.eje : o.w.eje;
  const R0 = (ax.vertical ? i.ancho : i.alto) / 2;
  // centro de o en su eje perpendicular: centro de su caja
  const cO = o.c[otroO];
  const lo = Math.min(i.c[ejeGiro] - (ax.vertical ? i.alto : i.ancho) / 2, o.c[ejeGiro] - (ejeO === 'u' ? o.alto : o.ancho) / 2);
  const hi = Math.max(i.c[ejeGiro] + (ax.vertical ? i.alto : i.ancho) / 2, o.c[ejeGiro] + (ejeO === 'u' ? o.alto : o.ancho) / 2);
  const Rm = Math.max(R0, (ejeO === 'u' ? o.ancho : o.alto) / 2) * 1.05;
  let dif = 0, uni = 0;
  const N = 28;
  for (let a = 0; a < N; a++) for (let r = 0; r < N; r++) {
    const A = lo + (hi - lo) * (a + 0.5) / N, Rr = -Rm + 2 * Rm * (r + 0.5) / N;
    const pi = [0, 0, 0]; pi[ejeGiro] = A; pi[otroI] = posEje3 + Rr;
    const po = [0, 0, 0]; po[ejeGiro] = A; po[otroO] = cO + Rr;
    const di = dentroSilueta(i, pi[i.u.eje], pi[i.w.eje]), dO = dentroSilueta(o, po[o.u.eje], po[o.w.eje]);
    if (di || dO) uni++;
    if (di !== dO) dif++;
  }
  return uni > 0 && dif / uni < 0.07;
}

function construirRevolucion(det, rel, opciones) {
  const { i, ax } = det;
  const v = i.v;
  // coordenadas: a = posición a lo largo del eje, r = distancia al eje (en página)
  // caras de material: en cortes, las rayadas; si no, todas
  // (si lo rayado es poco frente a la silueta, no es un corte de la pieza entera: rosca, detalle)
  const areaRay = v.arr.caras.filter(f => f.rayada > 0).reduce((t, f) => t + f.area, 0);
  const areaSil = (v.siluetas || []).reduce((t, k) => t + k.area, 0);
  const conRayado = areaRay > 0.08 * areaSil;
  const lado = (f) => { const p = puntoInterior(f); if (!p) return 0; return Math.sign(ax.vertical ? p[0] - ax.pos : p[1] - ax.pos); };
  let caras = v.arr.caras.filter(f => !conRayado || f.rayada > 0);
  // elegir el lado con más material
  const area = s => caras.filter(f => lado(f) === s || lado(f) === 0).reduce((t, f) => t + f.area, 0);
  const sgn = area(1) >= area(-1) ? 1 : -1;
  // en una vista sin corte, las caras cruzan el eje: se toma la unión completa y se recorta por el eje
  const borde = bordeUnion(caras);
  const nx = ax.vertical ? sgn : 0, ny = ax.vertical ? 0 : sgn;
  const perfiles = [];
  const tolS = Math.max(0.05, 0.0015 * Math.max(v.caja.x1 - v.caja.x0, v.caja.y1 - v.caja.y0));
  for (const b of borde) {
    const r = recortarSemiplano(b.pts, b.ents, nx, ny, sgn * ax.pos);
    if (r.pts.length < 6 || Math.abs(areaFirmada(r.pts)) < 1e-6) continue;
    perfiles.push(simplificarAnillo(r.pts, r.ents, tolS));
  }
  if (!perfiles.length) return null;
  // conversión de página a (A,B) de la vista y luego a coordenadas de revolución
  const N = opciones.segmentos || 64;
  const ejeGiro = ax.vertical ? i.w.eje : i.u.eje;
  const ejeRad = ax.vertical ? i.u.eje : i.w.eje;
  const ejeOtro = i.d.eje;
  const posEje3 = ax.vertical ? a3(i, 'u', ax.pos) : a3(i, 'w', ax.pos);
  const cOtro = rel.rango[ejeOtro] ? (rel.rango[ejeOtro][0] + rel.rango[ejeOtro][1]) / 2 : 0;
  det.geo = { ejeGiro, ejeRad, ejeOtro, posEje3, cOtro };
  // semiperfiles en coordenadas de revolución: r = distancia al eje, a = posición a lo largo del eje
  const anillosRA = perfiles.map(pr => {
    const n = pr.pts.length / 2, pts = [];
    for (let k = 0; k < n; k++) {
      const px = pr.pts[2 * k], py = pr.pts[2 * k + 1];
      pts.push(radio(i, ax, px, py, sgn), ax.vertical ? a3(i, 'w', py) : a3(i, 'u', px));
    }
    return { pts, ents: pr.ents.slice() };
  });
  if (det.extrema && det.cE) rellenarMuescasFalsas(anillosRA, det);
  det.perfilRA = anillosRA; det.conRayado = conRayado; det.N = N;
  return revolver(anillosRA, det.geo, N, { v: v.id });
}
// Sólido de revolución de anillos en coordenadas (r, a); cada cara lleva la línea del perfil que la genera
function revolver(anillos, geo, N, etiqueta) {
  const { ejeGiro, ejeRad, ejeOtro, posEje3, cOtro } = geo;
  const P = (r, a, t) => { const p = [0, 0, 0]; p[ejeGiro] = a; p[ejeRad] = posEje3 + r * Math.cos(t); p[ejeOtro] = cOtro + r * Math.sin(t); return p; };
  const pols = [];
  for (const pr of anillos) {
    const n = pr.pts.length / 2;
    for (let k = 0; k < n; k++) {
      const j = (k + 1) % n, r0 = pr.pts[2 * k], a0 = pr.pts[2 * k + 1], r1 = pr.pts[2 * j], a1 = pr.pts[2 * j + 1];
      if (r0 < 1e-7 && r1 < 1e-7) continue; // tramo sobre el eje
      for (let s = 0; s < N; s++) {
        const t0 = 2 * Math.PI * s / N, t1 = 2 * Math.PI * (s + 1) / N;
        const vs = [];
        const add = q => { if (!vs.length || dist3(vs[vs.length - 1], q) > 1e-9) vs.push(q); };
        add(P(r0, a0, t0)); add(P(r1, a1, t0)); add(P(r1, a1, t1)); add(P(r0, a0, t1));
        if (dist3(vs[0], vs[vs.length - 1]) < 1e-9) vs.pop();
        if (vs.length < 3) continue;
        const pol = new Poligono(vs, { ...etiqueta, ent: pr.ents[k], rev: 1 });
        if (pol.p) pols.push(pol);
      }
    }
  }
  return orientar(new Solido(pols));
}
const dist3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

// Taladros interiores que un alzado sin corte solo muestra con líneas ocultas: parejas de ocultas paralelas al eje y
// simétricas respecto a él. Si hay vista extrema, ha de tener una circunferencia de ese radio.
function taladrosOcultos(det, solido) {
  const { i, ax } = det, v = i.v;
  if (det.conRayado || !det.geo || !det.perfilRA) return solido;
  const tam = Math.max(v.caja.x1 - v.caja.x0, v.caja.y1 - v.caja.y0), tolP = Math.max(0.5, 0.006 * tam);
  const L = [];
  for (const o of v.ocultas) {
    if (o.curva) continue;
    const [x0, y0, x1, y1] = o.pts;
    const d0 = ax.vertical ? x0 - ax.pos : y0 - ax.pos, d1 = ax.vertical ? x1 - ax.pos : y1 - ax.pos;
    const a0 = ax.vertical ? y0 : x0, a1 = ax.vertical ? y1 : x1;
    if (Math.abs(d0 - d1) > tolP || Math.abs(a1 - a0) < 3 * tolP) continue; // no es paralela al eje
    const ent = o.trozos.reduce((m, e) => e.L > m.L ? e : m, o.trozos[0]);
    L.push({ d: (d0 + d1) / 2, a0: Math.min(a0, a1), a1: Math.max(a0, a1), ent: ent ? ent.id : -1 });
  }
  if (L.length < 2) return solido;
  let amin = Infinity, amax = -Infinity, rmax = 0;
  for (const A of det.perfilRA) for (let k = 0; k < A.pts.length; k += 2) { rmax = Math.max(rmax, A.pts[k]); amin = Math.min(amin, A.pts[k + 1]); amax = Math.max(amax, A.pts[k + 1]); }
  const radiosE = det.extrema && det.cE ? radiosConcentricos(det.extrema, det.cE) : null;
  const aEje = p => ax.vertical ? a3(i, 'w', p) : a3(i, 'u', p);
  const cilindros = [], usados = new Set();
  for (const p of L) {
    if (p.d <= 0 || usados.has(p)) continue;
    const q = L.find(q => !usados.has(q) && Math.abs(q.d + p.d) < tolP && Math.min(p.a1, q.a1) - Math.max(p.a0, q.a0) > 3 * tolP);
    if (!q) continue;
    const r = (p.d - q.d) / 2 * i.f;
    if (r < 0.02 * rmax || r > 0.97 * rmax) continue;
    if (radiosE && radiosE.length && !radiosE.some(R => Math.abs(R - r) < 0.03 * rmax)) continue;
    usados.add(p); usados.add(q);
    let [A0, A1] = [aEje(Math.max(p.a0, q.a0)), aEje(Math.min(p.a1, q.a1))].sort((x, y) => x - y);
    const m = 0.02 * (amax - amin);
    if (A0 - amin < m) A0 = amin - m;
    if (amax - A1 < m) A1 = amax + m;
    (det.taladros = det.taladros || []).push({ r, A0, A1 });
    cilindros.push(revolver([{ pts: [0, A0, r, A0, r, A1, 0, A1], ents: [-1, p.ent, -1, -1] }], det.geo, det.N || 64, { v: v.id, agujero: 1 }));
  }
  return cilindros.length ? solido.restar(unirTodos(cilindros)) : solido;
}
function radio(i, ax, px, py, sgn) {
  // distancia al eje en unidades de modelo
  return ax.vertical ? Math.abs(px - ax.pos) * i.f : Math.abs(py - ax.pos) * i.f;
}

// Una muesca junto al eje en el extremo que mira la vista extrema (la ranura de un tornillo vista de frente) se
// revolucionaría como un agujero central. Si la vista extrema no tiene una circunferencia de ese radio, no es un
// agujero: se rellena, y la ranura la recortan después las caras de la vista extrema (rasgosExtremos).
function rellenarMuescasFalsas(anillos, det) {
  let amin = Infinity, amax = -Infinity, rmax = 0;
  for (const A of anillos) for (let k = 0; k < A.pts.length; k += 2) {
    rmax = Math.max(rmax, A.pts[k]); amin = Math.min(amin, A.pts[k + 1]); amax = Math.max(amax, A.pts[k + 1]);
  }
  const aFin = det.extrema.d.s > 0 ? amax : amin;
  const tolA = 0.01 * (amax - amin) + 1e-6, tolR = 0.01 * rmax + 1e-6;
  const radiosE = radiosConcentricos(det.extrema, det.cE);
  for (const A of anillos) {
    const n = A.pts.length / 2, r = k => A.pts[2 * k], a = k => A.pts[2 * k + 1];
    // vértice sobre el eje más próximo al extremo
    let j = -1;
    for (let k = 0; k < n; k++) if (r(k) < tolR && (j < 0 || Math.abs(a(k) - aFin) < Math.abs(a(j) - aFin))) j = k;
    if (j < 0 || Math.abs(a(j) - aFin) < tolA) continue;
    const paso = r((j + 1) % n) >= tolR ? 1 : r((j - 1 + n) % n) >= tolR ? -1 : 0;
    if (!paso) continue;
    // recorrer la muesca hasta llegar al nivel del extremo
    const cadena = []; let k = j, fin = -1;
    for (let g = 0; g < n; g++) {
      k = (k + paso + n) % n;
      if (r(k) > 0.7 * rmax || (a(k) - a(j)) * (aFin - a(j)) < -tolA) break;
      if (Math.abs(a(k) - aFin) < tolA) { fin = k; break; }
      cadena.push(k);
    }
    if (fin < 0 || !cadena.length) continue;
    const rn = Math.max(r(fin), ...cadena.map(r));
    if (radiosE.some(R => Math.abs(R - rn) < 0.03 * rmax + tolR)) continue; // agujero o rebaje de verdad
    const quitar = new Set(cadena), pts = [], ents = [];
    for (let m = 0; m < n; m++) {
      if (quitar.has(m)) continue;
      if (m === j) pts.push(0, aFin); else pts.push(r(m), a(m));
      // tramo que sale de este vértice: si iba a la muesca, pasa a ser el de la cara del extremo
      let e = A.ents[m];
      if (paso === 1 && m === j) e = A.ents[fin];
      if (paso === -1 && m === fin) e = A.ents[(fin - 1 + n) % n];
      ents.push(e);
    }
    A.pts = pts; A.ents = ents;
  }
}

// Gira un sólido un ángulo t alrededor del eje de revolución (en el plano de la vista extrema E, centro c).
function rotarSolido(s, E, c, t) {
  const cs = Math.cos(t), sn = Math.sin(t), U = E.u.eje, W = E.w.eje;
  const rot = q => { const p = q.slice(), x = q[U] - c[0], y = q[W] - c[1]; p[U] = c[0] + x * cs - y * sn; p[W] = c[1] + x * sn + y * cs; return p; };
  return new Solido(s.pols.map(p => new Poligono(p.v.map(rot), p.e)).filter(p => p.p));
}

// Ranuras, almenas y rebajes que rompen la simetría de revolución. Son caras de la vista extrema limitadas por
// rectas que no son de la silueta (las circunferencias concéntricas ya están en el perfil). La profundidad de cada
// cara sale de las otras vistas: lo que su silueta deja vacío bajo el extremo. Las caras iguales giradas alrededor
// del eje (6X) comparten la profundidad aunque en el alzado solo se vea una (las demás quedan tapadas por el corte).
// Cada ranura se recorta con la forma exacta de su fondo: la silueta del alzado, girada hasta la ranura.
function rasgosExtremos(det, rel, solido) {
  const E = det.extrema, cE = det.cE;
  if (!E || !cE || !det.perfilRA || !det.geo) return solido;
  const { ejeGiro, ejeRad, ejeOtro, posEje3, cOtro } = det.geo;
  const evid = rel.vistas.filter(o => o !== E && o.encajeLibre == null && o.d.eje !== ejeGiro);
  if (!evid.length) return solido;
  let amin = Infinity, amax = -Infinity;
  for (const A of det.perfilRA) for (let k = 1; k < A.pts.length; k += 2) { amin = Math.min(amin, A.pts[k]); amax = Math.max(amax, A.pts[k]); }
  const L = amax - amin; if (!(L > 0)) return solido;
  const s = E.d.s, aTop = s > 0 ? amax : amin;
  const tam = Math.max(E.ancho, E.alto);
  const dentroRev = p => {
    const r = Math.hypot(p[ejeRad] - posEje3, p[ejeOtro] - cOtro), a = p[ejeGiro];
    let n = 0; for (const A of det.perfilRA) if (puntoEnAnillo(r, a, A.pts)) n++;
    if (det.taladros && det.taladros.some(t => r < t.r && a > t.A0 && a < t.A1)) return false;
    return n % 2 === 1 && (!det.noCircular || dentroSilueta(E, p[E.u.eje], p[E.w.eje]));
  };
  const dentroEvid = p => dentroRev(p) && evid.every(o => dentroSilueta(o, p[o.u.eje], p[o.w.eje]));
  // líneas que la revolución ya explica: silueta y circunferencias concéntricas (o cuerdas de ellas)
  const enSil = new Set((E.v.siluetas || []).flatMap(k => k.ents));
  const ents = new Map(E.v.visibles.map(e => [e.id, e]));
  const conc = e => (e.tipo === 'circulo' || e.tipo === 'arco') && Math.hypot(...E.conv([e.cx, e.cy]).map((x, k) => x - cE[k])) < 0.03 * tam;
  const dc = (x, y) => Math.hypot(x - cE[0], y - cE[1]);
  const N = 160, paso = L / N;
  const cands = [];
  for (const f of E.carasAB) {
    const R = f.anillo, n = R.length / 2;
    let P = 0, Pn = 0, rmin = Infinity, rmax = 0;
    for (let k = 0; k < n; k++) {
      const j = (k + 1) % n, x0 = R[2 * k], y0 = R[2 * k + 1], x1 = R[2 * j], y1 = R[2 * j + 1];
      const l = Math.hypot(x1 - x0, y1 - y0); P += l;
      const r0 = dc(x0, y0), r1 = dc(x1, y1); rmin = Math.min(rmin, r0); rmax = Math.max(rmax, r0);
      const id = f.ents[k], e = ents.get(id);
      if (enSil.has(id) || (e && conc(e))) continue;
      if (Math.abs(r0 - r1) < 0.01 * tam && Math.abs(dc((x0 + x1) / 2, (y0 + y1) / 2) - r0) < 0.01 * tam) continue;
      Pn += l;
    }
    // (basta con que algún borde no se explique: los trozos finos de una ranura entre dos circunferencias también cuentan)
    if (Pn < 0.004 * tam) continue;
    const mu = muestrasCara(f, 48); if (!mu.length) continue;
    const nivel = (prueba, umbral) => {
      for (let k = 0; k <= N; k++) {
        const D = aTop - s * k * paso; let d = 0;
        for (let m = 0; m < mu.length; m += 2) if (prueba(P3(E, mu[m], mu[m + 1], D))) d++;
        if (d >= umbral * mu.length / 2) return k;
      }
      return null;
    };
    const kS = nivel(dentroRev, 0.5);
    if (kS == null) continue; // sin material: hueco central
    const kE = nivel(dentroEvid, 0.5);
    let cx = 0, cy = 0; for (let m = 0; m < mu.length; m += 2) { cx += mu[m]; cy += mu[m + 1]; }
    cx /= mu.length / 2; cy /= mu.length / 2;
    const hondo = kE != null && kE - kS >= 2 && kE * paso < 0.6 * L;
    cands.push({ f, mu, kS, kE, hondo, k98: hondo ? nivel(dentroEvid, 0.98) ?? kE : 0, ang: Math.atan2(cy - cE[1], cx - cE[0]), rc: dc(cx, cy), area: Math.abs(areaFirmada(R)), rmin, rmax });
  }
  if (!cands.some(c => c.hondo)) return solido;
  // grupos de caras iguales giradas alrededor del eje
  const iguales = (a, b) => {
    if (Math.abs(a.area - b.area) > 0.08 * Math.max(a.area, b.area) || Math.abs(a.rmin - b.rmin) > 0.03 * tam || Math.abs(a.rmax - b.rmax) > 0.03 * tam) return false;
    if (a.rc < 0.05 * tam || b.rc < 0.05 * tam) return false;
    const t = b.ang - a.ang, cs = Math.cos(t), sn = Math.sin(t); let ok = 0;
    for (let m = 0; m < a.mu.length; m += 2) {
      const x = a.mu[m] - cE[0], y = a.mu[m + 1] - cE[1];
      if (puntoEnCara(cE[0] + x * cs - y * sn, cE[1] + x * sn + y * cs, b.f)) ok++;
    }
    return ok >= 0.85 * a.mu.length / 2;
  };
  const grupo = new Map();
  for (const c of cands) {
    if (grupo.has(c)) continue;
    const g = [c]; grupo.set(c, g);
    for (const o of cands) if (!grupo.has(o) && iguales(c, o)) { g.push(o); grupo.set(o, g); }
  }
  // silueta extruida de las vistas de evidencia: lo que dejan vacío es la forma del fondo de la ranura
  const Rr = rel.rango.map(r => r ? [r[0], r[1]] : [-1, 1]);
  const M = Math.max(...Rr.map(r => r[1] - r[0]));
  let H = null;
  for (const o of evid) {
    const D0 = Rr[o.d.eje][0] - 0.1 * M, D1 = Rr[o.d.eje][1] + 0.1 * M;
    const pr = o.silAB.map(sl => extruir(o, simplificarAnillo(sl.pts, sl.ents, Math.max(0.03, 0.0008 * Math.max(o.ancho, o.alto))), [], D0, D1, { v: o.v.id }));
    if (!pr.length) continue;
    const u = unirTodos(pr); H = H ? H.intersecar(u) : u;
  }
  if (!H) return solido;
  // los bordes de la cara que coinciden con una superficie torneada que da al vacío (la pared del agujero, el borde
  // exterior) se llevan un poco hacia ese vacío: si el corte coincidiera con la superficie quedarían láminas finas
  const holgura = (ring, c, kMax) => {
    const d = 0.015 * tam, pts = ring.pts.slice();
    const niveles = [c.kS + 1, Math.round((c.kS + kMax) / 2)].map(k => aTop - s * k * paso);
    for (let m = 0; m < pts.length; m += 2) {
      const x = pts[m] - cE[0], y = pts[m + 1] - cE[1], r = Math.hypot(x, y);
      if (r < 1e-9) continue;
      for (const [lim, sg] of [[c.rmin, -1], [c.rmax, 1]]) {
        if (Math.abs(r - lim) > 0.004 * tam) continue;
        const r2 = r + sg * d; if (r2 <= 0) continue;
        const A = cE[0] + x / r * r2, B = cE[1] + y / r * r2;
        if (niveles.every(D => !dentroRev(P3(E, A, B, D)))) { pts[m] = A; pts[m + 1] = B; }
        break;
      }
    }
    return { pts, ents: ring.ents };
  };
  // caras que se rebajan: las de los grupos con evidencia, cada una con el giro que lleva la silueta hasta ella
  const rebajar = [];
  for (const g of new Set(grupo.values())) {
    const ref = g.filter(c => c.hondo).sort((a, b) => (b.kE - b.kS) - (a.kE - a.kS))[0];
    if (!ref) continue;
    const kMax = Math.min(N, Math.max(...g.filter(c => c.hondo).map(c => c.k98)) + 2);
    // el giro se ajusta al reparto regular del grupo (6 ranuras: múltiplos de 60°) si está a menos de 4°
    const div = 2 * Math.PI / g.length;
    const giro = c => { const t = c.ang - ref.ang, k = Math.round(t / div); return Math.abs(t - k * div) < 0.07 ? k * div : t; };
    for (const c of g) rebajar.push(Object.assign(c, { giro: c.hondo ? 0 : giro(c), kMax }));
  }
  // las caras contiguas (los trozos de una misma ranura) se unen antes de extruir: así no quedan paredes dobles
  const clave = (x0, y0, x1, y1) => { const a = x0.toFixed(4) + ',' + y0.toFixed(4), b = x1.toFixed(4) + ',' + y1.toFixed(4); return a < b ? a + '|' + b : b + '|' + a; };
  const deArista = new Map(), madre = new Map(rebajar.map(c => [c, c]));
  const raiz = c => { while (madre.get(c) !== c) c = madre.get(c); return c; };
  for (const c of rebajar) {
    for (const R of [c.f.anillo, ...c.f.huecos]) for (let k = 0, n = R.length / 2; k < n; k++) {
      const j = (k + 1) % n, q = clave(R[2 * k], R[2 * k + 1], R[2 * j], R[2 * j + 1]);
      const o = deArista.get(q);
      if (o) madre.set(raiz(c), raiz(o)); else deArista.set(q, c);
    }
  }
  const comps = new Map();
  for (const c of rebajar) { const r = raiz(c); if (!comps.has(r)) comps.set(r, []); comps.get(r).push(c); }
  const cortes = [];
  const tol = Math.max(0.03, 0.0008 * tam);
  for (const comp of comps.values()) {
    const directa = comp.find(c => c.hondo), mayor = comp.reduce((a, b) => b.area > a.area ? b : a);
    const giro = directa ? 0 : mayor.giro;
    const kMax = Math.max(...comp.map(c => c.kMax)), kS = Math.min(...comp.map(c => c.kS));
    const D0 = aTop + s * 0.05 * L, D1 = aTop - s * kMax * paso;
    const anillos = bordeUnion(comp.map(c => c.f)).map(a => simplificarAnillo(a.pts, a.ents, tol));
    const signo = Math.sign(areaFirmada(comp[0].f.anillo));
    const ext = anillos.filter(a => Math.sign(areaFirmada(a.pts)) === signo), huecos = anillos.filter(a => Math.sign(areaFirmada(a.pts)) !== signo);
    for (const a of ext) {
      if (Math.abs(areaFirmada(a.pts)) < 1e-6) continue;
      let rmin = Infinity, rmax = 0;
      for (let m = 0; m < a.pts.length; m += 2) { const r = dc(a.pts[m], a.pts[m + 1]); rmin = Math.min(rmin, r); rmax = Math.max(rmax, r); }
      const suyos = huecos.filter(h => puntoEnAnillo(h.pts[0], h.pts[1], a.pts));
      const prisma = extruir(E, holgura(a, { kS, rmin, rmax }, kMax), suyos, D0, D1, { v: E.v.id });
      cortes.push(prisma.restar(giro ? rotarSolido(H, E, cE, giro) : H));
    }
  }
  if (!cortes.length) return solido;
  det.rasgos = comps.size;
  return solido.restar(unirTodos(cortes));
}

// ------------------------------------------------------------------------------------------------- envolvente visual
function dentroSilueta(i, A, B) {
  for (const s of i.silAB) if (puntoEnAnillo(A, B, s.pts)) return true;
  return false;
}
function dentroEnvolvente(rel, p, excepto) {
  for (const i of rel.vistas) {
    if (i === excepto) continue;
    if (!dentroSilueta(i, p[i.u.eje], p[i.w.eje])) return false;
  }
  return true;
}

export function construirEnvolvente(rel, opciones, avisos) {
  const V = rel.vistas;
  const R = rel.rango.map(r => r ? [r[0], r[1]] : [-1, 1]);
  const M = Math.max(...R.map(r => r[1] - r[0]));
  const tolS = (i) => Math.max(0.05, 0.0012 * Math.max(i.ancho, i.alto));
  let solido = null;
  for (const i of V) {
    const D0 = R[i.d.eje][0] - 0.05 * M, D1 = R[i.d.eje][1] + 0.05 * M;
    const prismas = [];
    for (const s of i.silAB) {
      const sim = simplificarAnillo(s.pts, s.ents, tolS(i));
      if (Math.abs(areaFirmada(sim.pts)) < 1e-6) continue;
      prismas.push(extruir(i, sim, [], D0, D1, { v: i.v.id }));
    }
    if (!prismas.length) continue;
    const ext = unirTodos(prismas);
    solido = solido ? solido.intersecar(ext) : ext;
  }
  if (!solido) return null;
  // si solo hay una vista: extrusión con el espesor indicado (o supuesto)
  if (V.length === 1) {
    const i = V[0];
    const e = opciones.espesor || buscarEspesor(i, rel.an) || 0.12 * Math.max(i.ancho, i.alto);
    const D0 = -e / 2, D1 = e / 2;
    rel.rango[i.d.eje] = [D0, D1];
    solido = solido.intersecar(cajaSolido(i, D0, D1));
    avisos.push(`Plano con una sola vista: se extruye con un espesor de ${e.toFixed(2)} (ajústalo en «Modelo»).`);
    rel.espesorSupuesto = e;
  }
  // refinado por caras: en cada vista, las caras que a cierta profundidad están casi vacías se vacían
  if (V.length >= 2 && opciones.refinar !== false) solido = refinarPorCaras(rel, solido, R, M, avisos);
  return solido;
}
function cajaSolido(i, D0, D1) {
  const R = [[-1e4, 1e4], [-1e4, 1e4], [-1e4, 1e4]]; R[i.d.eje] = [D0, D1];
  const ring = { pts: [-1e4, -1e4, 1e4, -1e4, 1e4, 1e4, -1e4, 1e4], ents: [-1, -1, -1, -1] };
  return extruir(i, ring, [], D0, D1, { v: i.v.id });
}
// Espesor de una pieza de una sola vista: si hay otra vista ortogonal sin relacionar (un corte de la sección, como en
// piezas curvas), su menor dimensión; si no, el texto «THK/ESPESOR» del plano.
function buscarEspesor(i, an) {
  const otras = an.vistas.filter(v => v !== i.v && v.tipo === 'ortogonal' && v.arr && v.arr.caras.length);
  let mejor = null;
  for (const v of otras) {
    const f = i.f; const w = (v.caja.x1 - v.caja.x0) * f, h = (v.caja.y1 - v.caja.y0) * f;
    const m = Math.min(w, h);
    if (m < 0.5 * Math.min(i.ancho, i.alto) && m > 0.005 * Math.max(i.ancho, i.alto)) mejor = mejor == null ? m : Math.min(mejor, m);
  }
  return mejor;
}

// Cortes de profundidad (a lo largo del eje de visión de i) en los que cambian las siluetas de las otras vistas.
function cortesProfundidad(rel, i, R) {
  const s = new Set();
  for (const o of rel.vistas) {
    if (o === i) continue;
    const e2 = o.u.eje === i.d.eje ? 0 : o.w.eje === i.d.eje ? 1 : -1;
    if (e2 < 0) continue;
    for (const sil of o.silAB) for (let k = e2; k < sil.pts.length; k += 2) s.add(+sil.pts[k].toFixed(4));
  }
  s.add(R[i.d.eje][0]); s.add(R[i.d.eje][1]);
  return [...s].sort((a, b) => a - b);
}

function refinarPorCaras(rel, solido, R, M, avisos) {
  const quitar = [];
  for (const i of rel.vistas) {
    if (i.carasAB.length < 2) continue;
    const cortes = cortesProfundidad(rel, i, R);
    if (cortes.length < 2) continue;
    for (const f of i.carasAB) {
      const mu = muestrasCara(f, 60);
      if (!mu.length) continue;
      // fracción ocupada en cada franja
      const fr = [];
      for (let k = 0; k + 1 < cortes.length; k++) {
        const D = (cortes[k] + cortes[k + 1]) / 2;
        let dentro = 0;
        for (let m = 0; m < mu.length; m += 2) if (dentroEnvolvente(rel, P3(i, mu[m], mu[m + 1], D), i)) dentro++;
        fr.push(dentro / (mu.length / 2));
      }
      // tramos contiguos con algo de material; si su máximo no llega al umbral, se vacía el tramo
      let k = 0;
      while (k < fr.length) {
        if (fr[k] <= 0.02) { k++; continue; }
        let j = k, mx = 0;
        while (j < fr.length && fr[j] > 0.02) { mx = Math.max(mx, fr[j]); j++; }
        if (mx < 0.5) quitar.push({ i, f, D0: cortes[k], D1: cortes[j] });
        k = j;
      }
    }
  }
  if (!quitar.length) return solido;
  const prismas = quitar.map(q => {
    const ext = { pts: q.f.anillo, ents: q.f.ents };
    const tol = Math.max(0.05, 0.0012 * Math.max(q.i.ancho, q.i.alto));
    return extruir(q.i, simplificarAnillo(ext.pts, ext.ents, tol), [], q.D0 - 1e-3, q.D1 + 1e-3, { v: q.i.v.id, vaciado: 1 });
  });
  return solido.restar(unirTodos(prismas));
}

// ------------------------------------------------------------------------------------------------- agujeros
function agujeros(rel, solido, R, M, metodo, det, avisos) {
  const lista = [];
  for (const i of rel.vistas) {
    const v = i.v;
    const ents = new Map(v.visibles.map(e => [e.id, e]));
    // islas: contornos con madre (componentes dentro de una cara de otra)
    for (const k of v.arr.contornos) {
      if (!k.madre) continue;
      const ids = new Set(k.ents);
      const circ = ids.size <= 2 && [...ids].every(id => ents.get(id) && (ents.get(id).tipo === 'circulo' || ents.get(id).tipo === 'arco'));
      const e0 = ents.get(k.ents[0]);
      // en piezas de revolución: en la vista de perfil, círculos = taladros transversales; en la extrema, fuera del eje
      if (metodo === 'revolucion') {
        if (!circ) continue;
        if (i === det.i) { /* taladro transversal */ }
        else if (det.extrema && i === det.extrema) {
          const ax = det.ax, ejeGiro = ax.vertical ? det.i.w.eje : det.i.u.eje;
          // centro del círculo en coordenadas 3D vs eje
          const cAB = i.conv([e0.cx, e0.cy]);
          const otro = [i.u.eje, i.w.eje];
          const centroEje = [0, 0, 0];
          const posEje3 = ax.vertical ? a3(det.i, 'u', ax.pos) : a3(det.i, 'w', ax.pos);
          const ejeRad = ax.vertical ? det.i.u.eje : det.i.w.eje;
          centroEje[ejeRad] = posEje3; centroEje[det.i.d.eje] = rel.rango[det.i.d.eje] ? (rel.rango[det.i.d.eje][0] + rel.rango[det.i.d.eje][1]) / 2 : 0;
          const dx = cAB[0] - centroEje[i.u.eje], dy = cAB[1] - centroEje[i.w.eje];
          if (Math.hypot(dx, dy) < 0.02 * Math.max(i.ancho, i.alto)) continue; // concéntrico: ya está en el perfil
          void otro; void ejeGiro;
        } else continue;
      } else if (!circ && !pareceAgujero(k, v)) continue;
      // ¿hay círculos concéntricos dentro? (avellanado/caja): se usa el interior como taladro y el exterior solo con evidencia
      const interiores = v.arr.contornos.filter(o => o !== k && o.madre && o.caja.x0 >= k.caja.x0 - 0.1 && o.caja.x1 <= k.caja.x1 + 0.1 && o.caja.y0 >= k.caja.y0 - 0.1 && o.caja.y1 <= k.caja.y1 + 0.1 && o.area < k.area);
      const anillo = { pts: i.conv(k.anillo), ents: k.ents };
      // ¿saliente o agujero? comparar ocupación dentro y justo fuera del contorno
      if (metodo !== 'revolucion' && esSaliente(rel, i, k, R)) continue;
      let prof = profundidadEvidencia(rel, i, anillo, R);
      if (!prof) {
        if (interiores.length) continue; // contorno exterior de un avellanado sin evidencia: no se vacía
        prof = [R[i.d.eje][0] - 0.05 * M, R[i.d.eje][1] + 0.05 * M];
      }
      const tol = Math.max(0.03, 0.0008 * Math.max(i.ancho, i.alto));
      const sim = simplificarAnillo(anillo.pts, anillo.ents, tol);
      if (Math.abs(areaFirmada(sim.pts)) < 1e-6) continue;
      lista.push(extruir(i, sim, [], prof[0], prof[1], { v: v.id, agujero: 1 }));
    }
  }
  if (!lista.length) return solido;
  return solido.restar(unirTodos(lista));
}
function pareceAgujero(k, v) {
  // contorno cerrado y compacto (ranura, polígono pequeño) frente a la vista
  const c = k.caja, tam = Math.max(v.caja.x1 - v.caja.x0, v.caja.y1 - v.caja.y0);
  return Math.max(c.x1 - c.x0, c.y1 - c.y0) < 0.6 * tam;
}
function esSaliente(rel, i, k, R) {
  // ocupación a lo largo de la profundidad dentro de la isla frente a la de su cara madre
  const dentro = puntoInterior({ anillo: k.anillo, huecos: [] });
  const madre = k.madre;
  const fuera = puntoInterior(madre);
  if (!dentro || !fuera) return false;
  const [Ai, Bi] = i.conv(dentro), [Af, Bf] = i.conv(fuera);
  const n = 48; let oi = 0, of = 0, soloI = 0;
  for (let s = 0; s < n; s++) {
    const D = R[i.d.eje][0] + (R[i.d.eje][1] - R[i.d.eje][0]) * (s + 0.5) / n;
    const a = dentroEnvolvente(rel, P3(i, Ai, Bi, D), i), b = dentroEnvolvente(rel, P3(i, Af, Bf, D), i);
    if (a) oi++; if (b) of++; if (a && !b) soloI++;
  }
  return soloI > 1 && oi > of;
}
// Profundidad de un agujero según otras vistas: líneas ocultas o huecos sin rayar en cortes en los bordes del agujero.
function profundidadEvidencia(rel, i, anillo, R) {
  const c = cajaDe(anillo.pts); // (A,B)
  const rangos = [];
  for (const o of rel.vistas) {
    if (o === i) continue;
    // o debe contener el eje de visión de i y uno de sus ejes del plano
    let e2D, e2S, lim;
    if (o.u.eje === i.d.eje) e2D = 'u'; else if (o.w.eje === i.d.eje) e2D = 'w'; else continue;
    const otroEje = e2D === 'u' ? o.w.eje : o.u.eje;
    if (otroEje === i.u.eje) lim = [c.x0, c.x1]; else if (otroEje === i.w.eje) lim = [c.y0, c.y1]; else continue;
    e2S = e2D === 'u' ? 'w' : 'u';
    const tol = 0.02 * (lim[1] - lim[0]) + 0.004 * Math.max(o.ancho, o.alto);
    // líneas ocultas paralelas al eje de profundidad en las posiciones lim[0] y lim[1]
    const lados = [[], []];
    const lineas = [...o.v.ocultas.map(l => l.pts)];
    if (o.v.corte) for (const e of o.v.visibles) if (e.tipo === 'linea') lineas.push(e.pts);
    for (const p of lineas) {
      const A0 = a3(o, e2S, e2S === 'u' ? p[0] : p[1]), A1 = a3(o, e2S, e2S === 'u' ? p[2] : p[3]);
      const D0 = a3(o, e2D, e2D === 'u' ? p[0] : p[1]), D1 = a3(o, e2D, e2D === 'u' ? p[2] : p[3]);
      if (Math.abs(A0 - A1) > tol) continue; // no es paralela a la profundidad
      const pos = (A0 + A1) / 2;
      for (let s = 0; s < 2; s++) if (Math.abs(pos - lim[s]) < tol) lados[s].push([Math.min(D0, D1), Math.max(D0, D1)]);
    }
    if (lados[0].length && lados[1].length) {
      const r0 = unionRangos(lados[0]), r1 = unionRangos(lados[1]);
      const lo = Math.max(r0[0], r1[0]), hi = Math.min(r0[1], r1[1]);
      if (hi - lo > 1e-3) rangos.push([lo, hi]);
    }
  }
  if (!rangos.length) return null;
  // ampliar ligeramente fuera si llega al borde
  let [lo, hi] = rangos[0];
  const Rd = R[i.d.eje], m = 0.02 * (Rd[1] - Rd[0]);
  if (lo - Rd[0] < m) lo = Rd[0] - m;
  if (Rd[1] - hi < m) hi = Rd[1] + m;
  return [lo, hi];
}
const unionRangos = l => [Math.min(...l.map(r => r[0])), Math.max(...l.map(r => r[1]))];

// ------------------------------------------------------------------------------------------------- malla
function aMalla(solido) {
  const pos = [], nor = [], grupoDe = [];
  const grupos = [], claves = new Map();
  for (const p of solido.pols) {
    const e = p.e || {};
    const clave = `${e.v ?? -1}|${e.ent ?? -1}|${e.tapa ? 't' + p.p.n.map(x => x.toFixed(3)).join(',') + p.p.w.toFixed(2) : ''}|${e.agujero ? 'a' : ''}|${e.rev ? 'r' : ''}`;
    let g = claves.get(clave);
    if (g === undefined) { g = grupos.length; claves.set(clave, g); grupos.push({ v: e.v ?? -1, ent: e.ent ?? -1, agujero: !!e.agujero, rev: !!e.rev, tapa: !!e.tapa, tris: [] }); }
    for (let k = 1; k + 1 < p.v.length; k++) {
      const t = pos.length / 9;
      for (const q of [p.v[0], p.v[k], p.v[k + 1]]) pos.push(q[0], q[1], q[2]);
      for (let m = 0; m < 3; m++) nor.push(p.p.n[0], p.p.n[1], p.p.n[2]);
      grupoDe.push(g); grupos[g].tris.push(t);
    }
  }
  return { pos: new Float32Array(pos), nor: new Float32Array(nor), grupoDe: new Int32Array(grupoDe), grupos };
}

// ------------------------------------------------------------------------------------------------- entrada
// Relación de vistas sin las poco fiables (contorno abierto: casi ninguna línea forma caras cerradas)
function relacionar(an, opciones) {
  const rel = relacionarVistas(an, opciones);
  const avisos = [...(rel.avisos || [])];
  const fiables = rel.vistas.filter(i => fiable(i));
  if (fiables.length && fiables.length < rel.vistas.length) {
    for (const i of rel.vistas) if (!fiables.includes(i)) avisos.push(`La vista ${i.v.id + 1} tiene el contorno abierto y no se usa en el modelo.`);
    rel.vistas = fiables;
  }
  return { rel, avisos };
}

export function reconstruir(an, opciones = {}) {
  const avisos = [];
  if (an.vistas.some(v => v.compleja) && !opciones.forzar) {
    return { ok: false, mensaje: 'Plano de conjunto o pieza demasiado compleja (vistas con miles de líneas): no se modela automáticamente. Para un conjunto, abre los planos de despiece de cada pieza.', avisos, rel: { vistas: [] } };
  }
  let { rel, avisos: avRel } = relacionar(an, opciones);
  if (!rel.vistas.length) return { ok: false, mensaje: 'No se encontraron vistas ortogonales de una pieza en esta hoja.', avisos: avRel, rel };
  let metodo = null, solido = null, det = null;
  if (opciones.metodo !== 'envolvente') det = detectarRevolucion(rel, an);
  // en una pieza de revolución, el alzado es la vista que contiene el eje (el corte, si lo hay): el eje queda en el
  // plano XZ y la vista extrema pasa a ser planta o perfil
  if (det && det.i !== rel.principal && opciones.principal == null) {
    const otra = relacionar(an, { ...opciones, principal: det.i.v.id });
    const det2 = otra.rel.vistas.length ? detectarRevolucion(otra.rel, an) : null;
    if (det2 && det2.i.v.id === det.i.v.id) { rel = otra.rel; avRel = otra.avisos; det = det2; }
  }
  avisos.push(...avRel);
  const R = rel.rango.map(r => r ? [r[0], r[1]] : [-1, 1]);
  const M = Math.max(...R.map(r => r[1] - r[0]));
  if (opciones.metodo === 'revolucion' && !det) avisos.push('No se encontró un eje de simetría para modelar por revolución.');
  if (det) {
    solido = construirRevolucion(det, rel, opciones);
    if (solido) {
      metodo = 'revolucion';
      // rasgos no axisimétricos de la vista extrema (hexágono, caras planas): intersección con su silueta
      if (det.extrema && det.noCircular && !opciones.sinExtrema) {
        const E = det.extrema, Rr = rel.rango.map(r => r ? [r[0], r[1]] : [-1, 1]);
        const L = Rr[E.d.eje][1] - Rr[E.d.eje][0];
        const prismas = E.silAB.map(sl => extruir(E, simplificarAnillo(sl.pts, sl.ents, Math.max(0.05, 0.0012 * Math.max(E.ancho, E.alto))), [], Rr[E.d.eje][0] - 0.1 * L, Rr[E.d.eje][1] + 0.1 * L, { v: E.v.id }));
        if (prismas.length) solido = solido.intersecar(unirTodos(prismas));
      }
      // taladros que el alzado sin corte da con líneas ocultas
      solido = taladrosOcultos(det, solido);
      // ranuras y almenas: caras de la vista extrema rebajadas según las demás vistas
      if (det.extrema && !opciones.sinExtrema) solido = rasgosExtremos(det, rel, solido);
    }
  }
  if (!solido) {
    solido = construirEnvolvente(rel, opciones, avisos);
    // si las vistas no encajan (sólido vacío), se prueba quitando primero las vistas colocadas por tanteo
    while ((!solido || solido.vacio) && rel.vistas.length > 1) {
      const quitar = [...rel.vistas].reverse().find(i => i.encajeLibre != null) || rel.vistas[rel.vistas.length - 1];
      avisos.push(`La vista ${quitar.v.id + 1} no encaja con las demás y se deja fuera del modelo.`);
      rel.vistas = rel.vistas.filter(i => i !== quitar);
      solido = construirEnvolvente(rel, opciones, avisos);
    }
    metodo = rel.vistas.length === 1 ? 'extrusion' : 'envolvente';
  }
  if (!solido || solido.vacio) return { ok: false, mensaje: 'No se pudo construir el sólido con las vistas encontradas.', avisos, rel };
  const R2 = rel.rango.map(r => r ? [r[0], r[1]] : [-1, 1]);
  solido = agujeros(rel, solido, R2, M, metodo, det, avisos);
  const malla = aMalla(solido);
  return { ok: true, metodo, det, rel, malla, avisos, solido };
}
