// V4.2 · Construcción de las esclusas de Cocolí (sistema neopanamax, diferente de Miraflores): cámaras de 55 m con muros
// escalonados, 4 cabezas con 2 compuertas RODANTES cada una (no a inglete) que se alojan en nichos perpendiculares al
// este, 9 tinas de reutilización de agua (3 por cámara) y aproximaciones. Sin locomotoras: en Cocolí asisten remolcadores.
// Planta: OSM + satélite (ver cocoli.js). Secciones y cotas [EST] salvo las dimensiones oficiales del inventario.
//
// V5.0 · Reconstrucción con sólidos (capturas 01 y 04 del paquete V5.0): todo el concreto sale del PLAN de cocoli.js.
// Cada celda del plan es sólido (cubierta a su cota), cavidad (fondo) o suelo; entre celdas vecinas se levanta una sola
// cara vertical desde la superficie más baja hasta la más alta. Así no hay paredes de una cara flotando, huecos entre
// muro y terreno, superficies duplicadas (parpadeo) ni compuertas sin entorno: los nichos son cajones de concreto
// inundados, con fondo, paredes, borde y baranda, y las compuertas ruedan dentro de ellos.
import * as THREE from 'three';
import { MeshBatch } from './geom.js';
import { waterMaterial } from './water.js';
import { terrainAt } from './terrain.js';
import { CO, PLAN, fromTN, toTN, planAt } from './cocoli.js';

const info = (obj, title, text) => { obj.traverse(o => { o.userData.info = { title, text }; }); return obj; };

// cuadrilátero vertical entre (t0,n)–(t1,n) de y0 a y1; 'side' = +1 si la cara mira hacia +n
function wallFace(B, t0, t1, n, y0, y1, side) {
  const [x0, z0] = fromTN(t0, n), [x1, z1] = fromTN(t1, n), nrm = [CO.nn[0] * side, 0, CO.nn[1] * side];
  const L = t1 - t0, u0 = t0;
  if (side > 0) B.quad([x1, y0, z1], [x0, y0, z0], [x0, y1, z0], [x1, y1, z1], nrm, [u0 + L, y0], [u0, y0], [u0, y1], [u0 + L, y1]);
  else B.quad([x0, y0, z0], [x1, y0, z1], [x1, y1, z1], [x0, y1, z0], nrm, [u0, y0], [u0 + L, y0], [u0 + L, y1], [u0, y1]);
}
// cara transversal en t entre n0..n1; 'side' = +1 si mira hacia +t
function crossFace(B, t, n0, n1, y0, y1, side) {
  const [x0, z0] = fromTN(t, n0), [x1, z1] = fromTN(t, n1), nrm = [CO.ax[0] * side, 0, CO.ax[1] * side];
  if (side > 0) B.quad([x0, y0, z0], [x1, y0, z1], [x1, y1, z1], [x0, y1, z0], nrm, [n0, y0], [n1, y0], [n1, y1], [n0, y1]);
  else B.quad([x1, y0, z1], [x0, y0, z0], [x0, y1, z0], [x1, y1, z1], nrm, [n1, y0], [n0, y0], [n0, y1], [n1, y1]);
}
// losa horizontal (rectángulo en t,n) a la cota y
function slab(B, t0, t1, n0, n1, y) {
  const a = fromTN(t0, n0), b = fromTN(t1, n0), c = fromTN(t1, n1), d = fromTN(t0, n1);
  B.quad([a[0], y, a[1]], [b[0], y, b[1]], [c[0], y, c[1]], [d[0], y, d[1]], [0, 1, 0], [a[0], -a[1]], [b[0], -b[1]], [c[0], -c[1]], [d[0], -d[1]]);
}
// caja orientada con el complejo
function obox(B, t0, t1, n0, n1, y0, y1) {
  wallFace(B, t0, t1, n1, y0, y1, 1); wallFace(B, t0, t1, n0, y0, y1, -1);
  crossFace(B, t1, n0, n1, y0, y1, 1); crossFace(B, t0, n0, n1, y0, y1, -1); slab(B, t0, t1, n0, n1, y1);
}
// agua: varios rectángulos (t0,t1,n0,n1) en una sola malla a la cota y (la simulación mueve position.y)
function waterRects(rects, y, mat, name) {
  const P = [], I = [];
  for (const [t0, t1, n0, n1] of rects) { const b = P.length / 3; for (const [t, n] of [[t0, n0], [t1, n0], [t1, n1], [t0, n1]]) { const [x, z] = fromTN(t, n); P.push(x, 0, z); } I.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, mat); m.position.y = y; m.name = name; return m;
}
// colisión orientada con el complejo: caja t0..t1 × n0..n1 (eje local x = t, eje local z = −n)
const YAW = Math.atan2(-CO.ax[1], CO.ax[0]);
function colTN(col, t0, t1, n0, n1, y0, y1, tag, walk) { return col.addOBB({ px: CO.c[0], pz: CO.c[1], yaw: YAW, lx0: t0, lx1: t1, lz0: -n1, lz1: -n0, y0, y1, tag, walk }); }
// cota mínima del terreno a lo largo de una arista (muestreo cada 3 m, del lado exterior)
function groundMin(ta, na, tb, nb, ot, on) {
  const L = Math.hypot(tb - ta, nb - na), k = Math.max(1, Math.ceil(L / 3)); let m = 1e9;
  for (let i = 0; i <= k; i++) { const t = ta + (tb - ta) * i / k + ot, n = na + (nb - na) * i / k + on, [x, z] = fromTN(t, n); m = Math.min(m, terrainAt(x, z)); }
  return m;
}

export function buildCocoli(materials, col) {
  const group = new THREE.Group(); group.name = 'Esclusas de Cocolí';
  const gates = [], water = { chambers: [], heads: [], basins: [[], [], []] };
  const gateMat = new THREE.MeshStandardMaterial({ color: 0x3f7f5f, roughness: 0.6, metalness: 0.35 });
  const H = CO.heads, C = CO.chambers, hw = CO.half, { tb, nb, NT, NN, cell } = PLAN;
  const deck = new MeshBatch(), cope = new MeshBatch(), rim = new MeshBatch(), face = new MeshBatch(), rimFace = new MeshBatch(), bed = new MeshBatch(), dark = new MeshBatch(), yel = new MeshBatch();
  const at = (i, j) => (i < 0 || j < 0 || i >= NT || j >= NN) ? null : cell[i * NN + j];
  const stats = { cubiertas: 0, caras: 0, fondos: 0, colisiones: 0 };

  // 1) cubiertas de los sólidos (tramos continuos a lo largo de t) y fondos de las cavidades
  for (let j = 0; j < NN; j++) {
    let i = 0;
    while (i < NT) {
      const c = at(i, j); if (!c) { i++; continue; }
      const key = c.solid ? `s${c.solid.top}|${c.cope}|${c.solid.kind === 'borde'}` : `c${c.cav.floor}|${c.cav.kind}`;
      let e = i + 1; while (e < NT) { const d = at(e, j); if (!d) break; const k2 = d.solid ? `s${d.solid.top}|${d.cope}|${d.solid.kind === 'borde'}` : `c${d.cav.floor}|${d.cav.kind}`; if (k2 !== key) break; e++; }
      const t0 = tb[i], t1 = tb[e], n0 = nb[j], n1 = nb[j + 1];
      if (c.solid) {
        const top = c.solid.top;
        slab(c.cope ? cope : c.solid.kind === 'borde' ? rim : deck, t0, t1, n0, n1, top); stats.cubiertas++;
        colTN(col, t0, t1, n0, n1, top - 40, top, 'cocoli', true); stats.colisiones++;
      } else {
        const f = c.cav.floor;
        slab(c.cav.kind === 'nicho' ? dark : bed, t0, t1, n0, n1, f); stats.fondos++;
        colTN(col, t0, t1, n0, n1, f - 2, f, 'cocoli', true); stats.colisiones++;
      }
      i = e;
    }
  }
  // 2) caras verticales entre celdas vecinas: del lado de la superficie más baja, desde ella hasta la más alta
  const surf = c => c ? (c.solid ? c.solid.top : c.cav.floor) : null;
  const faceBatch = (b) => b && b.cav && b.cav.kind === 'tina' ? rimFace : face;
  // a lo largo de t (aristas de n constante): celdas (i, j-1) | (i, j)
  for (let j = 0; j <= NN; j++) for (let i = 0; i < NT; i++) {
    const A = at(i, j - 1), B = at(i, j), sa = surf(A), sb = surf(B), n = nb[j], t0 = tb[i], t1 = tb[i + 1];
    if (sa === null && sb === null) continue;
    if (A && A.solid && (sb === null || sb < sa)) { const lo = sb === null ? groundMin(t0, n, t1, n, 0, 1.2) - 2 : sb; if (lo < sa) { wallFace(faceBatch(B), t0, t1, n, lo, sa, 1); stats.caras++; } }
    else if (B && B.solid && (sa === null || sa < sb)) { const lo = sa === null ? groundMin(t0, n, t1, n, 0, -1.2) - 2 : sa; if (lo < sb) { wallFace(faceBatch(A), t0, t1, n, lo, sb, -1); stats.caras++; } }
    else if (A && B && A.cav && B.cav && sa !== sb) { if (sa > sb) wallFace(face, t0, t1, n, sb, sa, 1); else wallFace(face, t0, t1, n, sa, sb, -1); stats.caras++; }
  }
  // a lo largo de n (aristas de t constante): celdas (i-1, j) | (i, j)
  for (let i = 0; i <= NT; i++) for (let j = 0; j < NN; j++) {
    const A = at(i - 1, j), B = at(i, j), sa = surf(A), sb = surf(B), t = tb[i], n0 = nb[j], n1 = nb[j + 1];
    if (sa === null && sb === null) continue;
    if (A && A.solid && (sb === null || sb < sa)) { const lo = sb === null ? groundMin(t, n0, t, n1, 1.2, 0) - 2 : sb; if (lo < sa) { crossFace(faceBatch(B), t, n0, n1, lo, sa, 1); stats.caras++; } }
    else if (B && B.solid && (sa === null || sa < sb)) { const lo = sa === null ? groundMin(t, n0, t, n1, -1.2, 0) - 2 : sa; if (lo < sb) { crossFace(faceBatch(A), t, n0, n1, lo, sb, -1); stats.caras++; } }
    else if (A && B && A.cav && B.cav && sa !== sb) { if (sa > sb) crossFace(face, t, n0, n1, sb, sa, 1); else crossFace(face, t, n0, n1, sa, sb, -1); stats.caras++; }
  }
  // 3) borde de las cámaras: bolardos y baranda invisible (no se cae al agua por descuido)
  const wallRuns = PLAN.solids.filter(s => s.kind === 'muro');
  for (const s of wallRuns) {
    const side = s.n0 < 0 ? -1 : 1, top = s.top;
    for (let t = s.t0 + 6; t < s.t1 - 3; t += 30) if (!H.some(([h0, h1]) => t > h0 - CO.headPad - 2 && t < h1 + CO.headPad + 2)) obox(yel, t - 0.25, t + 0.25, side < 0 ? -hw - 0.9 : hw + 0.4, side < 0 ? -hw - 0.4 : hw + 0.9, top, top + 0.55);   // bolardos [EST]
    col.addSegment(...fromTN(s.t0, side * (hw + 0.4)), ...fromTN(s.t1, side * (hw + 0.4)), 0.4, top - 30, top + 1.1, 'cocoli', false);
  }
  // 4) cabezas: compuertas rodantes (grupos móviles), barandas amarillas alrededor de los nichos y agua de cabeza + nichos
  const chMat = waterMaterial({ deep: [0.028, 0.075, 0.058], shallow: [0.070, 0.150, 0.110] });
  for (let k = 0; k < 4; k++) {
    const [h0, h1] = H[k];
    const Lu = k === 0 ? 26.0 : C[k - 1].level, top = k === 0 ? C[0].top : C[k - 1].top, floor = Lu - 20;
    const niches = PLAN.cavities.filter(c => c.kind === 'nicho' && c.k === k);
    for (const nc of niches) {
      const gi = nc.gi, tg = (nc.t0 + nc.t1) / 2;
      const g0 = tg - CO.gate.thick / 2, g1 = tg + CO.gate.thick / 2, gTop = top - 0.05, gn0 = -hw + 0.05, gn1 = gn0 + CO.gate.len;
      // compuerta rodante: caja de acero con rigidizadores verticales, cubierta verde (imagen satelital) y baranda
      const gS = new MeshBatch(), gT = new MeshBatch(), gy = new MeshBatch();
      obox(gS, g0, g1, gn0, gn1, floor, gTop - 0.3);
      slab(gT, g0 + 0.3, g1 - 0.3, gn0 + 0.3, gn1 - 0.3, gTop);
      obox(gT, g0 + 0.3, g1 - 0.3, gn0 + 0.3, gn1 - 0.3, gTop - 0.3, gTop);
      for (let n = gn0 + 1.6; n < gn1 - 1; n += 3.6) for (const tf of [g0 - 0.12, g1]) obox(gS, tf, tf + 0.12, n, n + 0.35, floor + 6, gTop - 0.4);
      for (const tf of [g0 + 0.5, g1 - 0.5]) {                                        // baranda: postes y pasamanos [EST]
        for (let n = gn0 + 0.5; n < gn1 - 0.6; n += 2.4) obox(gy, tf - 0.04, tf + 0.04, n, n + 0.06, gTop, gTop + 1.05);
        obox(gy, tf - 0.05, tf + 0.05, gn0 + 0.5, gn1 - 0.6, gTop + 1.0, gTop + 1.07);
      }
      const gg = new THREE.Group(); gg.name = `compuerta rodante ${k + 1}.${gi + 1}`;
      for (const [b, m] of [[gS, materials.steel], [gT, gateMat], [gy, materials.yellowRail]]) { const me = new THREE.Mesh(b.build(), m); me.castShadow = true; me.receiveShadow = true; gg.add(me); }
      group.add(gg);
      const [px, pz] = fromTN(g0, gn0), ax = CO.nn, yaw = Math.atan2(-ax[1], ax[0]);
      const gc = col.addOBB({ dynamic: true, px, pz, yaw, lx0: 0, lx1: CO.gate.len, lz0: 0, lz1: CO.gate.thick, y0: floor, y1: gTop, tag: 'compuerta rodante', walk: true });
      gates.push({ group: gg, head: k, idx: gi, t: tg, col: gc, px, pz, open: 0 });
      // baranda amarilla alrededor del nicho sobre la cubierta (lados y fondo), con su colisión
      const r0 = nc.t0, r1 = nc.t1, e0 = hw + CO.cope + 0.6, e1 = nc.n1;
      for (const [ta, na, tb2, nb2] of [[r0 - 0.3, e0, r0 - 0.3, e1 + 0.3], [r1 + 0.3, e0, r1 + 0.3, e1 + 0.3], [r0 - 0.3, e1 + 0.3, r1 + 0.3, e1 + 0.3]]) {
        const L = Math.hypot(tb2 - ta, nb2 - na), m = Math.max(1, Math.round(L / 2.4));
        for (let s = 0; s <= m; s++) { const t = ta + (tb2 - ta) * s / m, n = na + (nb2 - na) * s / m; obox(yel, t - 0.04, t + 0.04, n - 0.04, n + 0.04, top, top + 1.05); }
        if (ta === tb2) { obox(yel, ta - 0.05, ta + 0.05, na, nb2, top + 1.0, top + 1.07); obox(yel, ta - 0.04, ta + 0.04, na, nb2, top + 0.5, top + 0.55); }
        else { obox(yel, ta, tb2, na - 0.05, na + 0.05, top + 1.0, top + 1.07); obox(yel, ta, tb2, na - 0.04, na + 0.04, top + 0.5, top + 0.55); }
        col.addSegment(...fromTN(ta, na), ...fromTN(tb2, nb2), 0.3, top - 1, top + 1.1, 'baranda', false);
      }
    }
    // agua de la cabeza (entre compuertas) y de sus nichos inundados, a la cota de la cabeza
    const w = waterRects([[h0 + 6, h1 - 6, -hw, hw], ...niches.map(nc => [nc.t0, nc.t1, hw, nc.n1])], Lu, chMat, `agua:Cocolí cabeza ${k + 1}`);
    group.add(w); water.heads.push(w);
  }
  // 5) tinas: agua a su nivel (la primera fila en dos rectángulos por la muesca del nicho)
  const basinMat = waterMaterial({ deep: [0.026, 0.058, 0.050], shallow: [0.065, 0.120, 0.100] });
  for (let k = 0; k < 3; k++) for (let j = 0; j < 3; j++) {
    const rects = PLAN.cavities.filter(c => c.kind === 'tina' && c.k === k && c.j === j);
    const wb = waterRects(rects.map(r => [r.t0, r.t1, r.n0, r.n1]), CO.basinLevels[k][j], basinMat, `agua:tina ${k + 1}.${j + 1}`); group.add(wb); water.basins[k].push(wb);
    for (const r of rects) for (const [ta, na, tb2, nb2] of [[r.t0, r.n0, r.t1, r.n0], [r.t0, r.n1, r.t1, r.n1], [r.t0, r.n0, r.t0, r.n1], [r.t1, r.n0, r.t1, r.n1]]) col.addSegment(...fromTN(ta, na), ...fromTN(tb2, nb2), 0.4, r.floor, C[k].top + 1.1, 'cocoli', false);
  }
  // 6) agua de cámaras y aproximaciones
  const seaMat = waterMaterial({ deep: [0.020, 0.072, 0.075], shallow: [0.060, 0.150, 0.140] });
  group.add(waterRects([[CO.extent.t0 - 40, H[0][0] + 6, -hw, hw]], 26.02, chMat, 'agua:Cocolí aproximación norte'));
  for (let k = 0; k < 3; k++) { const w = waterRects([[H[k][1] - 6, H[k + 1][0] + 6, -hw, hw]], C[k].level, chMat.clone(), `agua:Cocolí cámara ${['superior', 'intermedia', 'inferior'][k]}`); group.add(w); water.chambers.push(w); }
  // V4.3/V5.0: canal de acceso sur prolongado: entre los muros de encauzamiento y, desde su extremo, con 220 m de ancho
  group.add(waterRects([[H[3][1] - 6, CO.extent.t1, -hw, hw], [CO.extent.t1, CO.southChannel.t1, -CO.southChannel.hw, CO.southChannel.hw]], 0.02, seaMat, 'agua:Cocolí aproximación sur'));
  for (const [b, m] of [[deck, materials.deck], [cope, materials.coping], [rim, materials.cream], [face, materials.wall], [rimFace, materials.cream], [bed, materials.floor], [dark, materials.steelDark], [yel, materials.yellowRail]]) {
    if (!b.pos.length) continue;
    const mesh = new THREE.Mesh(b.build(), m); mesh.castShadow = true; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; mesh.updateMatrix(); group.add(mesh);
  }
  // V4.3 · Torre de control de Cocolí: fuste cuadrado de concreto, cabina acristalada más ancha con alero y edificio
  // base revestido de vidrio azul (vistas del paquete V4.3 «cocoli_010004/05», «wire_cocoli_000004» y foto real «VISTA DE
  // ABAJO COCOLI», que la sitúa en el lado oeste, detrás de la cabeza inferior). Posición y alturas [EST].
  // V5.0: apoyada sobre el terreno real (la plataforma desciende en talud junto a la cabeza inferior), con zócalo.
  {
    const tw = new MeshBatch(), gl = new MeshBatch(), bl = new MeshBatch(), tt = 712, nn = -64;
    const hs = []; for (let a = -9; a <= 9; a += 3) for (let b = -7; b <= 7; b += 3.5) { const [x, z] = fromTN(tt + a, nn + b); hs.push(terrainAt(x, z)); }
    const base = Math.max(...hs) + 0.15, foot = Math.min(...hs) - 1;
    const box = (b, t0, t1, n0, n1, y0, y1) => obox(b, tt + t0, tt + t1, nn + n0, nn + n1, base + y0, base + y1);
    box(tw, -9.4, 9.4, -7.4, 7.4, foot - base, 0);           // zócalo de concreto
    box(bl, -9, 9, -7, 7, 0, 7.5);                            // edificio base (vidrio azul)
    box(tw, -3.6, 3.6, -3.6, 3.6, 7.5, 40);                    // fuste
    box(tw, -7.5, 7.5, -7.5, 7.5, 40, 41);                     // losa de la cabina
    box(gl, -7, 7, -7, 7, 41, 45.2);                           // cabina acristalada
    box(tw, -8.4, 8.4, -8.4, 8.4, 45.2, 46.2);                 // cubierta con alero
    box(tw, -3, 3, -3, 3, 46.2, 49.5);                         // remate técnico
    const glassM = new THREE.MeshStandardMaterial({ color: 0x24394a, roughness: 0.15, metalness: 0.6 }), blueM = new THREE.MeshStandardMaterial({ color: 0x2b5f9e, roughness: 0.25, metalness: 0.5 });
    const g = new THREE.Group(); g.name = 'Torre de control de Cocolí';
    for (const [b, m] of [[tw, materials.deck], [gl, glassM], [bl, blueM]]) { const me = new THREE.Mesh(b.build(), m); me.castShadow = true; me.receiveShadow = true; g.add(me); }
    colTN(col, tt - 9.4, tt + 9.4, nn - 7.4, nn + 7.4, foot, base, 'torre', true);
    const [cx, cz] = fromTN(tt, nn); col.addBox(cx - 9, base, cz - 9, cx + 9, base + 49.5, cz + 9, 'torre', false);
    info(g, 'Torre de control de Cocolí', 'Torre de control de las esclusas neopanamax de Cocolí (fuste de concreto y cabina acristalada). Posición y alturas estimadas a partir de vistas públicas; sin interior.');
    group.add(g);
  }
  group.userData.cocoli = { gates, water, stats };
  info(group, 'Esclusas de Cocolí (neopanamax, 2016)', 'Tres cámaras de 427 × 55 m en escalera, cuatro cabezas con dos compuertas rodantes cada una alojadas en nichos inundados al este, y nueve tinas de reutilización de agua (tres por cámara). Planta según OpenStreetMap e imagen satelital; cotas de muros, compuertas y niveles estimados.');
  return group;
}
// V5.0 · Nivel del agua en una cavidad de Cocolí (cámara, nicho o tina) para el jugador; null fuera
export function cocoliWaterLevel(x, z, sim) {
  const [t, n] = toTN(x, z), c = planAt(t, n);
  if (!c || !c.cav || !sim) return null;
  if (c.cav.kind === 'tina') { const w = sim.wat.basins[c.cav.k][c.cav.j]; return w ? w.position.y : null; }
  if (c.cav.kind === 'nicho') return sim.wat.heads[c.cav.k].position.y;
  return sim.levelAtT(t);
}
