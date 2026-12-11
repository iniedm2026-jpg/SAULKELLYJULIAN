// V4.2 · Esclusas de Cocolí (neopanamax, 2016): datos de planta y relieve del complejo.
// Planta medida en el marco del juego a partir de OpenStreetMap (polígono "Esclusas de Cocolí", way 424792996; compuertas
// 424792985/424792994/1181212814; tinas 819667747-49 y 819667752) y de la imagen Esri World Imagery z18 (consulta
// 2026-11-23). Se usa un marco propio del complejo: t a lo largo del eje (hacia el Pacífico) y n perpendicular (hacia el
// este, lado de las tinas). Cotas de muros, plataformas y niveles de agua: [EST] (ver Documentacion/INVENTARIO_V4_2.md);
// el relieve SRTM de la zona es anterior a la construcción y no sirve para las esclusas.
//
// V5.0 · El complejo se describe como un PLAN de sólidos de concreto (muros, monolitos de las cabezas, bordes de las
// tinas) y de cavidades (cámaras, nichos de las compuertas, tinas). La construcción, el relieve, las calles y las colisiones
// usan el mismo plan, de modo que el terreno ya no corta las estructuras (capturas 01 y 04 del paquete V5.0): bajo los
// sólidos el terreno queda oculto, dentro de las cavidades se hunde y la transición ocurre siempre dentro del concreto.
export const CO = {
  c: [-950.0, 1454.8],                 // origen (centroide del polígono OSM de las cámaras)
  ax: [-0.1051, 0.9945],               // eje t (aguas abajo, hacia el Pacífico): −6,0° respecto de +z
  nn: [0.9945, 0.1051],                // eje n (hacia el este, lado de las tinas)
  half: 27.5,                          // semiancho de las cámaras (55 m)
  // cabezas: tramo [t0, t1] con dos compuertas rodantes cada una (OSM + satélite)
  heads: [[-679, -645], [-205, -175], [267, 297], [734, 761]],
  // cámaras (de aguas arriba hacia aguas abajo): nivel del agua y coronamiento de los muros [EST]
  chambers: [
    { level: 26.0, top: 30.6 },        // superior (igualada con el canal de acceso, a la cota del Lago Gatún)
    { level: 17.3, top: 21.9 },        // intermedia
    { level: 8.7, top: 13.3 },         // inferior
  ],
  // tinas de reutilización: 3 por cámara, al este; tramo t y bandas n de cada una (satélite z18) y niveles [EST]
  basinT: [[-684, -256], [-212, 216], [260, 689]],
  basinN: [[82, 166], [169.5, 253], [256.5, 339]],
  basinLevels: [[23.1, 20.2, 17.6], [14.4, 11.5, 8.9], [5.8, 2.9, 0.6]],
  // V5.0: la primera fila de tinas deja libre el nicho de la cabeza de aguas arriba: en OSM (way 819667747) la tina
  // empieza en n = 142 durante los primeros ~70 m y en n = 86 después. Se aplica por igual a los tres grupos [OSM/EST].
  basinNotch: { dt: 70, n0: 142 },
  recess: { n0: 27.5, n1: 100, w: 13 },   // nicho de cada compuerta rodante al este de la cámara (hasta el edificio)
  gate: { len: 57.6, thick: 10 },          // compuerta rodante [OFICIAL: ver inventario]
  extent: { t0: -760, t1: 860, n0: -95, n1: 370 },
  southChannel: { t1: 960, hw: 110 },      // V4.3: canal de acceso sur [EST]; V5.0: termina en el borde de la región detallada (después sigue el sector Pacífico)
  // V5.0 [EST]: espesor de los muros, prolongación de los monolitos de las cabezas, borde este del monolito (detrás del
  // nicho) y ancho del borde de concreto alrededor de las tinas. Con 8 m la transición del terreno (rejilla de 3 m)
  // siempre queda dentro del concreto.
  wall: 8, headPad: 10, recessEnd: 108, rim: 8, cope: 2.2,
};
const [cx, cz] = CO.c, [ax, az] = CO.ax, [nx, nz] = CO.nn;
export const toTN = (x, z) => { const dx = x - cx, dz = z - cz; return [dx * ax + dz * az, dx * nx + dz * nz]; };
export const fromTN = (t, n) => [cx + ax * t + nx * n, cz + az * t + nz * n];
// índice de cámara (0..2) que gobierna la cota en t; las cabezas pertenecen a la cámara de aguas arriba
export function zoneAt(t) { const H = CO.heads; return t < H[1][1] ? 0 : t < H[2][1] ? 1 : 2; }
export function topAt(t) { return t < CO.heads[0][0] ? CO.chambers[0].top : CO.chambers[zoneAt(t)].top; }
const ss = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };

// V5.0 · Cota de la plataforma exterior (suelo de grava y césped): la del coronamiento de cada cámara, con un talud de
// 40 m que termina 15 m antes de cada cabeza intermedia. Los muros y los monolitos conservan su cota y quedan con la cara
// exterior de concreto a la vista sobre el talud (no hay tierra por encima de un muro) [EST].
export function platformAt(t) {
  const C = CO.chambers, H = CO.heads;
  let g = C[0].top;
  for (let k = 1; k <= 3; k++) {
    const up = C[k - 1].top, dn = k < 3 ? C[k].top : C[2].top - 4.5, tB = H[k][0] - CO.headPad - 5, tA = tB - 40;
    if (t > tA) g = up + (dn - up) * ss(tA, tB, t);
  }
  return g;
}

// V5.0 · Plan de sólidos y cavidades (rectángulos en t,n). Las cavidades se restan de los sólidos.
export const PLAN = (() => {
  const H = CO.heads, C = CO.chambers, hw = CO.half, E = CO.extent, W = CO.wall, P = CO.headPad;
  const solids = [], cavities = [];
  // muros de las cámaras y de las aproximaciones (la norte se prolonga 40 m como muro de encauzamiento)
  const segs = [[E.t0 - 40, H[0][0], C[0].top], [H[0][0], H[1][1], C[0].top], [H[1][1], H[2][1], C[1].top], [H[2][1], H[3][1], C[2].top], [H[3][1], E.t1, C[2].top - 4.5]];
  for (const [t0, t1, top] of segs) for (const s of [-1, 1]) solids.push({ t0, t1, n0: s < 0 ? -hw - W : hw, n1: s < 0 ? -hw : hw + W, top, kind: 'muro' });
  // monolitos de las cabezas (lado oeste = muro; lado este alberga los dos nichos)
  H.forEach(([h0, h1], k) => solids.push({ t0: h0 - P, t1: h1 + P, n0: -hw - W, n1: CO.recessEnd, top: k === 0 ? C[0].top : C[k - 1].top, kind: 'cabeza', k }));
  // cámara: lecho por tramo (umbral en el frente aguas abajo de cada cabeza con desnivel)
  const beds = [[E.t0 - 40, H[1][1], C[0].level - 20], [H[1][1], H[2][1], C[1].level - 20], [H[2][1], H[3][1], C[2].level - 20], [H[3][1], E.t1, -20]];
  for (const [t0, t1, floor] of beds) cavities.push({ t0, t1, n0: -hw, n1: hw, floor, kind: 'camara' });
  // nichos de las compuertas rodantes
  H.forEach(([h0, h1], k) => { const top = k === 0 ? C[0].top : C[k - 1].top, Lu = k === 0 ? 26 : C[k - 1].level; for (const [gi, tg] of [[0, h0 + 6], [1, h1 - 6]]) cavities.push({ t0: tg - CO.recess.w / 2, t1: tg + CO.recess.w / 2, n0: hw, n1: CO.recess.n1, floor: Lu - 20.3, kind: 'nicho', k, gi, top }); });   // fondo 0,3 m bajo el lecho de la cabeza (rieles de la compuerta)
  // tinas (la primera fila con la muesca del nicho) y su borde de concreto
  for (let k = 0; k < 3; k++) {
    const [b0, b1] = CO.basinT[k];
    for (let j = 0; j < 3; j++) {
      const [m0, m1] = CO.basinN[j], lvl = CO.basinLevels[k][j];
      const rects = j === 0 ? [[b0, b0 + CO.basinNotch.dt, CO.basinNotch.n0, m1], [b0 + CO.basinNotch.dt, b1, m0, m1]] : [[b0, b1, m0, m1]];
      for (const [t0, t1, n0, n1] of rects) {
        cavities.push({ t0, t1, n0, n1, floor: lvl - 6, kind: 'tina', k, j, level: lvl });
        solids.push({ t0: t0 - CO.rim, t1: t1 + CO.rim, n0: n0 - CO.rim, n1: n1 + CO.rim, top: C[k].top, kind: 'borde' });
      }
    }
  }
  // rejilla de cortes: cada celda es cavidad, sólido o suelo
  const uniq = a => [...new Set(a.map(v => Math.round(v * 100) / 100))].sort((p, q) => p - q);
  const tb = uniq([...solids, ...cavities].flatMap(r => [r.t0, r.t1]));
  const nb = uniq([...solids, ...cavities].flatMap(r => [r.n0, r.n1, ...(r.kind === 'muro' ? [r.n0 < 0 ? r.n1 - CO.cope : r.n0 + CO.cope] : [])]));
  const NT = tb.length - 1, NN = nb.length - 1, cell = new Array(NT * NN);
  for (let i = 0; i < NT; i++) for (let j = 0; j < NN; j++) {
    const t = (tb[i] + tb[i + 1]) / 2, n = (nb[j] + nb[j + 1]) / 2;
    const cv = cavities.find(r => t > r.t0 && t < r.t1 && n > r.n0 && n < r.n1);
    if (cv) { cell[i * NN + j] = { cav: cv }; continue; }
    let best = null; for (const r of solids) if (t > r.t0 && t < r.t1 && n > r.n0 && n < r.n1 && (!best || r.top > best.top || (r.top === best.top && r.kind === 'cabeza'))) best = r;
    cell[i * NN + j] = best ? { solid: best, cope: best.kind !== 'borde' && Math.abs(n) > hw && Math.abs(n) < hw + CO.cope } : null;
  }
  return { solids, cavities, tb, nb, NT, NN, cell };
})();
const bsearch = (a, v) => { let lo = 0, hi = a.length - 1; if (v <= a[0] || v >= a[hi]) return -1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m] <= v) lo = m; else hi = m; } return lo; };
// celda del plan en (t,n): null = suelo
export function planAt(t, n) {
  const i = bsearch(PLAN.tb, t), j = bsearch(PLAN.nb, n);
  return i < 0 || j < 0 ? null : PLAN.cell[i * PLAN.NN + j];
}
// V5.0 · Cubierta de concreto en (x,z) (para calles y personajes) o null
export function cocoliDeck(x, z) { const [t, n] = toTN(x, z), c = planAt(t, n); return c && c.solid ? c.solid.top : null; }
// V5.0 · ¿(x,z) está sobre una cavidad (cámara, nicho, tina) con un margen? (calles y vegetación)
export function inCocoliCavity(x, z, pad = 1) {
  const [t, n] = toTN(x, z);
  for (const [a, b] of [[0, 0], [pad, 0], [-pad, 0], [0, pad], [0, -pad]]) { const c = planAt(t + a, n + b); if (c && c.cav) return true; }
  return false;
}

const LOW_PAD = 3.5;                         // margen del hundimiento (la rejilla fina es de 3 m: diagonal 4,24 m)
const LOW_OFF = [[0, 0], [LOW_PAD, 0], [-LOW_PAD, 0], [0, LOW_PAD], [0, -LOW_PAD], [2.5, 2.5], [-2.5, 2.5], [2.5, -2.5], [-2.5, -2.5]];
// Cota del terreno dentro del complejo. Devuelve h sin cambios fuera del área.
export function cocoliGround(x, z, h) {
  const [t, n] = toTN(x, z), E = CO.extent, SC = CO.southChannel, hw = CO.half;
  let g = h;
  if (!(t < E.t0 - 100 || t > E.t1 + 60 || n < E.n0 - 60 || n > E.n1 + 60)) {
    // cavidades (con margen): el terreno se hunde muy por debajo del lecho, dentro del concreto
    let low = null;
    for (const [a, b] of LOW_OFF) { const c = planAt(t + a, n + b); if (c && c.cav) { const f = c.cav.floor - 30; low = low === null ? f : Math.min(low, f); } }
    if (low !== null) return Math.min(h, low);
    if (t < E.t0 - 40) g = Math.abs(n) < hw + LOW_PAD ? Math.min(h, CO.chambers[0].level - 20) : h;   // aproximación norte: cauce abierto
    else {
      const c = planAt(t, n), dOut = Math.max(E.t0 - t, t - E.t1, E.n0 - n, n - E.n1, 0);
      g = platformAt(t);
      if (dOut > 0) g = g + (h - g) * ss(0, 60, dOut);
      if (c && c.solid) g = Math.min(g, c.solid.top - 1);     // bajo un sólido: 1 m por debajo de la cubierta (sin parpadeo)
    }
  }
  // canal de acceso sur: se abre desde el ancho de la cámara hasta 220 m en 100 m; lecho a −14 m y taludes de 45 m que
  // rodean también el extremo de los muros de encauzamiento (V5.0) (sin escalón de tierra junto al final de los muros)
  if (t > E.t1 - 60 && t < SC.t1 + 80) {
    const hwS = hw + (SC.hw - hw) * ss(E.t1, E.t1 + 100, t), an = Math.abs(n);
    const d = t >= E.t1 ? Math.max(0, an - hwS) : Math.hypot(E.t1 - t, Math.max(0, an - hw));
    const top = Math.max(g, 1.5), bw = Math.min(130, Math.max(45, (top + 14) * 2.2));   // talud ~1:2,2 (más ancho si la loma es alta)
    if (d < bw) {
      const bank = -14 + (top + 14) * ss(0, bw, d), e = Math.min(1, Math.max(0, (SC.t1 + 80 - t) / 80));
      g = Math.min(g, bank) * e + g * (1 - e);
    }
  }
  return g;
}
