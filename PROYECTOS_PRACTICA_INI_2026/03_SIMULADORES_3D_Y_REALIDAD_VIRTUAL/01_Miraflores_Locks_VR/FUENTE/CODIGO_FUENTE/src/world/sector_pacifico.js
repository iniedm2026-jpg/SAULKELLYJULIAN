// V5.0 · Sector Pacífico: contexto panorámico de las esclusas hasta el Puente de las Américas y la bahía de Panamá.
// Fuentes: OpenStreetMap (ODbL 1.0; extracto 2026-11-24, ver data/pacifico.js) para el eje del puente, las grúas del
// puerto de Balboa, muelles, rompeolas, calles, edificios y rascacielos; relieve AWS Terrain Tiles.
// Puente de las Américas (1962): arco de acero en voladizo (v1.5: estructura rehecha según la foto de referencia); longitud total ~1654 m, vano principal 344 m, gálibo ~61 m y
// clave del arco a ~117 m sobre el mar (datos públicos de la ACP/MOP). Aquí es un modelo de contexto: la disposición
// general (tablero con celosía, pilas de acero, arco de dos costillas con péndolas y montantes) es fiel, pero los
// paneles, secciones y alturas intermedias son [EST]. No es caminable.
import * as THREE from 'three';
import { MeshBatch, ribbon } from './geom.js';
import { terrainAt } from './terrain.js';
import { waterAt } from './site.js';
import { PAC_PUENTE, PAC_GRUAS, PAC_MUELLES, PAC_RASCACIELOS, PAC_CALLES, PAC_LUGARES } from './data/pacifico.js';
import { containerSide } from './textures.js';
import { createShip } from './ship.js';
import { mulberry32 } from '../core/noise.js';

const W0 = { id: 0, level: 0, inside: false, dist: 0 };
const isSea = (x, z) => { const w = waterAt(x, z, W0); return w.id === 3 && w.inside; };
const _q = new THREE.Quaternion(), _m = new THREE.Matrix4(), _v = new THREE.Vector3(), _p = new THREE.Vector3(), _s = new THREE.Vector3(1, 1, 1), UP = new THREE.Vector3(0, 1, 0);
// barra recta entre dos puntos 3D (sección w × h)
function beam(B, a, b, w, h = w) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz); if (L < 1e-3) return;
  _v.set(dx / L, dy / L, dz / L); _q.setFromUnitVectors(UP, _v);
  _m.compose(_p.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), _q, _s);
  B.geometry(new THREE.BoxGeometry(w, L, h), _m);
}
const mesh = (B, m, cast = true) => { const me = new THREE.Mesh(B.build(), m); me.castShadow = cast; me.receiveShadow = true; me.matrixAutoUpdate = false; me.updateMatrix(); return me; };

// ---------------------------------------------------------------- Puente de las Américas
function buildBridge(materials) {
  const g = new THREE.Group(); g.name = 'Puente de las Américas';
  // eje: los dos tramos «Puente de las Américas» (troncal) de OSM, del estribo este (Balboa) al oeste
  const legs = PAC_PUENTE.filter(p => p.length === 2), ends = legs.flat();
  let E = null, Wp = null, best = 0;
  for (const a of ends) for (const b of ends) { const d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (d > best) { best = d; E = a[0] > b[0] ? a : b; Wp = a[0] > b[0] ? b : a; } }
  if (!E) return g;
  const L = best, ux = (Wp[0] - E[0]) / L, uz = (Wp[1] - E[1]) / L, vx = -uz, vz = ux;
  const P = (s, o, y) => [E[0] + ux * s + vx * o, y, E[1] + uz * s + vz * o];
  // cruce del canal: tramo de agua más largo bajo el eje → centro del vano principal
  let run = null, cur = null;
  for (let s = 0; s <= L; s += 5) { const [x, , z] = P(s, 0, 0); if (isSea(x, z)) { if (!cur) cur = [s, s]; cur[1] = s; } else if (cur) { if (!run || cur[1] - cur[0] > run[1] - run[0]) run = cur; cur = null; } }
  if (cur && (!run || cur[1] - cur[0] > run[1] - run[0])) run = cur;
  const sc = run ? (run[0] + run[1]) / 2 : L / 2, SPAN = 344, a0 = sc - SPAN / 2, a1 = sc + SPAN / 2;
  // rasante: sube desde los estribos (≤ 4,5 %) hasta ~64 m sobre el mar en el vano principal, suavizada
  const yE = terrainAt(E[0], E[1]) + 1, yW = terrainAt(Wp[0], Wp[1]) + 1, N = Math.ceil(L / 5), raw = [];
  for (let i = 0; i <= N; i++) { const s = i * L / N; raw.push(Math.min(64, yE + 0.045 * s, yW + 0.045 * (L - s))); }
  const prof = raw.map((_, i) => { let a = 0, n = 0; for (let k = -8; k <= 8; k++) { const j = Math.min(N, Math.max(0, i + k)); a += raw[j]; n++; } return a / n; });
  const deckY = s => { const f = Math.min(N, Math.max(0, s / L * N)), i = Math.min(N - 1, f | 0), t = f - i; return prof[i] * (1 - t) + prof[i + 1] * t; };
  const asphalt = new MeshBatch(), steel = new MeshBatch(), conc = new MeshBatch(), white = new MeshBatch(), rail = new MeshBatch(), lampB = new MeshBatch();
  const HW = 10, GD = 2.2;                                                         // semiancho del tablero, canto de la viga
  // tablero, aceras, barrera central, marcas, barandas y faroles
  for (let s = 0; s < L; s += 10) {
    const s2 = Math.min(L, s + 10), y1 = deckY(s), y2 = deckY(s2);
    const q = (o0, o1, d0, d1, B, n = [0, 1, 0]) => { const A = P(s, o0, y1 + d0), Bq = P(s2, o0, y2 + d0), C = P(s2, o1, y2 + d1), D = P(s, o1, y1 + d1); B.quad(A, D, C, Bq, n, [o0, s], [o1, s], [o1, s2], [o0, s2]); };
    q(-7.6, 7.6, 0, 0, asphalt); q(-HW, -7.6, 0.22, 0.22, conc); q(7.6, HW, 0.22, 0.22, conc);
    // cantos y fondo de la viga cajón
    for (const o of [-HW, HW]) { const A = P(s, o, y1 + 0.22), Bq = P(s2, o, y2 + 0.22), C = P(s2, o, y2 - GD), D = P(s, o, y1 - GD); if (o < 0) steel.quad(A, Bq, C, D, [vx * -1, 0, vz * -1], [s, 0], [s2, 0], [s2, 1], [s, 1]); else steel.quad(Bq, A, D, C, [vx, 0, vz], [s2, 0], [s, 0], [s, 1], [s2, 1]); }
    { const A = P(s, -HW, y1 - GD), Bq = P(s2, -HW, y2 - GD), C = P(s2, HW, y2 - GD), D = P(s, HW, y1 - GD); steel.quad(A, Bq, C, D, [0, -1, 0], [0, s], [0, s2], [1, s2], [1, s]); }
    beam(conc, P(s, 0, y1 + 0.45), P(s2, 0, y2 + 0.45), 0.5, 0.9);                     // barrera central
    for (const o of [-3.8, 3.8]) beam(white, P(s + 1, o, y1 + 0.03 + (y2 - y1) * 0.1), P(s + 4, o, y1 + 0.03 + (y2 - y1) * 0.4), 0.15, 0.02);   // líneas discontinuas
    for (const o of [-HW + 0.15, HW - 0.15]) { beam(rail, P(s, o, y1 + 1.3), P(s2, o, y2 + 1.3), 0.08); for (let k = 0; k < 10; k += 2.5) beam(rail, P(s + k, o, y1 + 0.22 + (y2 - y1) * k / 10), P(s + k, o, y1 + 1.3 + (y2 - y1) * k / 10), 0.07); }
    if (Math.round(s) % 50 === 0) for (const o of [-HW + 0.5, HW - 0.5]) { const sg = Math.sign(o); beam(rail, P(s, o, y1 + 0.2), P(s, o, y1 + 10), 0.22); beam(rail, P(s, o, y1 + 10), P(s, o - sg * 2.2, y1 + 10.3), 0.15); const [lx, ly, lz] = P(s, o - sg * 2.3, y1 + 10.1); const lg = new THREE.BoxGeometry(0.9, 0.25, 0.5); lg.translate(lx, ly, lz); lampB.geometry(lg, new THREE.Matrix4()); }
  }
  // v1.5 · ESTRUCTURA corregida según la referencia real del paquete (02_REFERENCIA_REAL_PUENTE_DE_LAS_AMERICAS):
  // arco de celosía profunda en voladizo. El tablero pasa a la altura de los arranques; el arco (cordón superior a
  // ~52 m sobre el tablero en la clave, canto ~15 m en la clave y ~42 m en las pilas) queda POR ENCIMA del tablero en el
  // vano central, del que cuelgan péndolas; en las pilas principales la celosía baja ~30 m por debajo del tablero
  // («rodilla») y apoya en pilas de concreto; los brazos de anclaje (~70 m) bajan hasta los tramos de acceso, que son
  // celosías de tablero de ~7 m de canto sobre pilas de concreto. Proporciones medidas en la foto con el vano de 344 m
  // como escala; paneles y secciones [EST]. (La v5.0 tenía dos costillas delgadas que arrancaban desde el agua.)
  const RIB = 11.5, ARM = 72, PANEL = 11.5;
  const conc2 = new MeshBatch();
  const topY = s => {                                                                 // cordón superior
    const d = s - sc, ad = Math.abs(d), y0 = deckY(s);
    if (ad <= SPAN / 2) { const u = d / (SPAN / 2); return y0 + 11 + 41 * (1 - u * u); }
    const v = Math.min(1, (ad - SPAN / 2) / ARM); return y0 + 0.4 + 10.6 * Math.pow(1 - v, 1.15);
  };
  const botY = s => {                                                                 // cordón inferior
    const d = s - sc, ad = Math.abs(d), y0 = deckY(s);
    if (ad <= SPAN / 2) { const u = d / (SPAN / 2); return y0 - 30 + 67 * (1 - u * u); }
    const v = Math.min(1, (ad - SPAN / 2) / ARM); return y0 - 30 + 22.5 * (v * v * (3 - 2 * v));
  };
  // puntos de panel de la estructura principal (vano central + brazos), simétricos respecto del centro
  const sMain0 = a0 - ARM, sMain1 = a1 + ARM, nP = Math.round((sMain1 - sMain0) / PANEL), stations = [];
  for (let k = 0; k <= nP; k++) stations.push(sMain0 + (sMain1 - sMain0) * k / nP);
  for (let k = 0; k < stations.length; k++) {
    const sA = stations[k], sB = stations[Math.min(k + 1, stations.length - 1)], tA = topY(sA), bA = botY(sA), tB = topY(sB), bB = botY(sB);
    const yd = deckY(sA), last = k === stations.length - 1;
    for (const o of [-RIB, RIB]) {
      if (!last) {
        beam(steel, P(sA, o, tA), P(sB, o, tB), 1.5, 1.3);                           // cordón superior (cajón)
        beam(steel, P(sA, o, bA), P(sB, o, bB), 1.7, 1.4);                           // cordón inferior
        const toCenter = Math.abs(sB - sc) < Math.abs(sA - sc);                       // diagonales hacia la clave (patrón en N)
        beam(steel, P(sA, o, toCenter ? bA : tA), P(sB, o, toCenter ? tB : bB), 0.75);
      }
      beam(steel, P(sA, o, bA), P(sA, o, tA), 0.8);                                   // montante
      if (bA > yd + 1.2) beam(rail, P(sA, o, bA), P(sA, o * 0.93, yd + 0.3), 0.22);   // péndola (el arco pasa por encima)
    }
    // arriostramiento transversal: puntales superiores en todos los paneles, cruces en planta donde el arco está por
    // encima del gálibo del tablero, y puntales inferiores donde el cordón inferior está bajo el tablero
    beam(steel, P(sA, -RIB, tA), P(sA, RIB, tA), 0.65);
    if (!last && tA > yd + 8 && tB > yd + 8) { beam(steel, P(sA, -RIB, tA), P(sB, RIB, tB), 0.4); beam(steel, P(sA, RIB, tA), P(sB, -RIB, tB), 0.4); }
    if (bA < yd - 3) { beam(steel, P(sA, -RIB, bA), P(sA, RIB, bA), 0.65); if (!last && bB < yd - 3) beam(steel, P(sA, -RIB, bA), P(sB, RIB, bB), 0.4); }
    if (Math.abs(tA - yd) < 14 && Math.abs(bA - yd) > 6) beam(steel, P(sA, -RIB, yd - GD), P(sA, RIB, yd - GD), 0.9);   // viga de piso bajo el tablero
  }
  // pilas principales de concreto bajo las «rodillas» (dos fustes con viga cabezal) y su base en el agua
  for (const s0 of [a0, a1]) {
    const yk = botY(s0); let yb = 1e9; for (const o of [-RIB, RIB]) { const [x, , z] = P(s0, o, 0); yb = Math.min(yb, isSea(x, z) ? -6 : terrainAt(x, z) - 1); }
    for (const o of [-RIB, RIB]) { const [x, , z] = P(s0, o, 0), g = new THREE.BoxGeometry(5.5, yk - yb, 7.5); g.rotateY(Math.atan2(ux, uz)); g.translate(x, (yk + yb) / 2, z); conc2.geometry(g, new THREE.Matrix4()); }
    const [cx2, , cz2] = P(s0, 0, 0), cap = new THREE.BoxGeometry(2 * RIB + 6, 3.5, 8.5); cap.rotateY(Math.atan2(ux, uz)); cap.translate(cx2, yk - 1.75, cz2); conc2.geometry(cap, new THREE.Matrix4());
    for (let y = yb + 14; y < yk - 8; y += 16) { const tie = new THREE.BoxGeometry(2 * RIB, 2.2, 3); tie.rotateY(Math.atan2(ux, uz)); tie.translate(cx2, y, cz2); conc2.geometry(tie, new THREE.Matrix4()); }
    const fz = new THREE.BoxGeometry(2 * RIB + 12, 4, 14); fz.rotateY(Math.atan2(ux, uz)); fz.translate(cx2, yb + 1, cz2); conc2.geometry(fz, new THREE.Matrix4());
  }
  // tramos de acceso: celosía de tablero (canto 7 m) sobre pilas de concreto cada ~62 m; viga llena cerca de los estribos
  const TD = 7, panel = 10.5;
  for (const [sa, sb] of [[0, sMain0], [sMain1, L]]) {
    for (let s = sa; s < sb - 0.1; s += panel) {
      const s2 = Math.min(sb, s + panel), y1 = deckY(s) - GD, y2 = deckY(s2) - GD;
      const lowA = y1 - terrainAt(...[P(s, 0, 0)[0], P(s, 0, 0)[2]]) < TD + 2;
      if (lowA) { for (const o of [-8.5, 8.5]) beam(steel, P(s, o, y1 - 1.2), P(s2, o, y2 - 1.2), 0.5, 2.4); continue; }   // viga llena
      for (const o of [-8.5, 8.5]) { beam(steel, P(s, o, y1 - TD), P(s2, o, y2 - TD), 0.75); beam(steel, P(s, o, y1), P(s, o, y1 - TD), 0.55); beam(steel, P(s, o, y1), P(s2, o, y2 - TD), 0.45); }
      beam(steel, P(s, -8.5, y1 - TD), P(s, 8.5, y1 - TD), 0.45);
    }
    const n = Math.max(1, Math.round((sb - sa) / 62));
    for (let k = 1; k < n; k++) {
      const s = sa + (sb - sa) * k / n, yt = deckY(s) - GD - (deckY(s) - GD - terrainAt(P(s, 0, 0)[0], P(s, 0, 0)[2]) < TD + 2 ? 2.4 : TD);
      for (const o of [-6.5, 6.5]) { const [x, , z] = P(s, o, 0), yb = isSea(x, z) ? -5 : terrainAt(x, z) - 0.8; if (yt - yb < 1) continue; const g = new THREE.BoxGeometry(3.2, yt - yb, 3.6); g.rotateY(Math.atan2(ux, uz)); g.translate(x, (yt + yb) / 2, z); conc2.geometry(g, new THREE.Matrix4()); }
      const [cx3, , cz3] = P(s, 0, 0), cb = new THREE.BoxGeometry(18, 2, 4); cb.rotateY(Math.atan2(ux, uz)); cb.translate(cx3, yt - 1, cz3); conc2.geometry(cb, new THREE.Matrix4());
    }
  }
  // apoyos de los extremos de los brazos de anclaje (pilas de concreto bajo el encuentro con los accesos)
  for (const s0 of [sMain0, sMain1]) {
    const yt = botY(s0); for (const o of [-RIB, RIB]) { const [x, , z] = P(s0, o, 0), yb = isSea(x, z) ? -5 : terrainAt(x, z) - 0.8; if (yt - yb < 1) continue; const g = new THREE.BoxGeometry(4, yt - yb, 4.5); g.rotateY(Math.atan2(ux, uz)); g.translate(x, (yt + yb) / 2, z); conc2.geometry(g, new THREE.Matrix4()); }
  }
  const steelM = new THREE.MeshStandardMaterial({ color: 0x4c555c, roughness: 0.62, metalness: 0.35 });   // gris acero oscuro, como en la foto
  if (conc2.pos.length) g.add(mesh(conc2, new THREE.MeshStandardMaterial({ color: 0xc4c2bb, roughness: 0.9 })));
  for (const [B, m] of [[asphalt, materials.asphalt], [steel, steelM], [conc, materials.deck], [white, materials.marking], [rail, materials.whiteMetal], [lampB, materials.lampGlow]]) if (B.pos.length) g.add(mesh(B, m, B !== white));
  g.userData.info = { title: 'Puente de las Américas', text: 'Puente en arco de acero sobre la entrada del Pacífico del Canal (1962): ~1654 m de longitud, vano principal de 344 m y unos 61 m de gálibo. Modelo de contexto (eje según OpenStreetMap; detalles estimados).' };
  g.traverse(o => { o.userData.info = g.userData.info; });
  g.userData.deck = { E, W: Wp, L, deckY, u: [ux, uz], v: [vx, vz], sc, SPAN };
  return g;
}

// ---------------------------------------------------------------- grúas pórtico del puerto (STS) y patio de contenedores
function quayFrame(c, all) {
  const nb = all.filter(o => o !== c && Math.hypot(o[0] - c[0], o[1] - c[1]) < 160);
  let ux = 1, uz = 0;
  if (nb.length) { let sxx = 0, sxz = 0, szz = 0; for (const o of [c, ...nb]) { const dx = o[0] - c[0], dz = o[1] - c[1]; sxx += dx * dx; sxz += dx * dz; szz += dz * dz; } const a = 0.5 * Math.atan2(2 * sxz, sxx - szz); ux = Math.cos(a); uz = Math.sin(a); }
  let nx = -uz, nz = ux, wet = 0, dry = 0;
  for (const d of [25, 45, 70]) { if (isSea(c[0] + nx * d, c[1] + nz * d)) wet++; if (isSea(c[0] - nx * d, c[1] - nz * d)) dry++; }
  if (dry > wet) { nx = -nx; nz = -nz; }
  if (!nb.length && !wet && !dry) { let bd = null; for (let a = 0; a < 8; a++) { const tx = Math.cos(a * Math.PI / 4), tz = Math.sin(a * Math.PI / 4); if (isSea(c[0] + tx * 50, c[1] + tz * 50)) { bd = [tx, tz]; break; } } if (bd) { nx = bd[0]; nz = bd[1]; ux = nz; uz = -nx; } }
  return { ux, uz, nx, nz };
}
function buildPort(materials) {
  const g = new THREE.Group(); g.name = 'Puerto de Balboa';
  const body = new MeshBatch(), acc = new MeshBatch(), dark = new MeshBatch(), house = new MeshBatch();
  const rnd = mulberry32(911), cranes = PAC_GRUAS.map(c => [c[0], c[1]]);
  const yards = [];
  for (const c of cranes) {
    const { ux, uz, nx, nz } = quayFrame(c, cranes), y0 = Math.max(1.5, terrainAt(c[0], c[1]));
    const P = (a, b, y) => [c[0] + ux * a + nx * b, y0 + y, c[1] + uz * a + nz * b];   // a: a lo largo del muelle, b: hacia el agua
    for (const a of [-8.5, 8.5]) { for (const b of [-15, 15]) beam(body, P(a, b, 0), P(a, b, 46), 1.6); beam(body, P(a, -15, 46), P(a, 15, 46), 1.4); beam(body, P(a, -15, 12), P(a, 15, 12), 1.0); beam(body, P(a, -15, 0.8), P(a, 15, 0.8), 1.2); }
    for (const b of [-15, 15]) { beam(body, P(-8.5, b, 46), P(8.5, b, 46), 1.4); beam(acc, P(-8.5, b, 30), P(8.5, b, 30), 0.9); }
    for (const a of [-8.5, 8.5]) { beam(body, P(a * 0.7, -26, 48), P(a * 0.7, 62, 48), 1.5); beam(body, P(a * 0.7, -15, 46), P(a * 0.7, -15, 76), 1.2); beam(body, P(a * 0.7, 15, 46), P(a * 0.7, 6, 76), 1.2);
      beam(dark, P(a * 0.7, 6, 76), P(a * 0.7, 62, 49), 0.35); beam(dark, P(a * 0.7, -15, 76), P(a * 0.7, -26, 49), 0.35); }   // tirantes
    beam(body, P(-6, -15, 76), P(6, -15, 76), 1.0); beam(body, P(-6, 6, 76), P(6, 6, 76), 1.0);
    { const hb = new THREE.BoxGeometry(12, 6, 11); _m.compose(_p.set(...P(0, -20.5, 51)), _q.setFromAxisAngle(UP, Math.atan2(nx, nz)), _s); house.geometry(hb, _m); }
    const tb = 8 + rnd() * 40; { const tg = new THREE.BoxGeometry(5, 3, 6); _m.compose(_p.set(...P(0, tb, 46.3)), _q.setFromAxisAngle(UP, Math.atan2(nx, nz)), _s); dark.geometry(tg, _m); }
    beam(dark, P(0, tb, 45), P(0, tb, 20 + rnd() * 20), 0.12);
    yards.push({ c, ux, uz, nx, nz });
  }
  const pick = [0x2d5d9e, 0xc8502a, 0x2f7a4a][(rnd() * 3) | 0];
  for (const [B, m] of [[body, new THREE.MeshStandardMaterial({ color: 0xe3e4e1, roughness: 0.5, metalness: 0.4 })], [acc, new THREE.MeshStandardMaterial({ color: pick, roughness: 0.5, metalness: 0.3 })], [dark, materials.black], [house, materials.white]]) if (B.pos.length) g.add(mesh(B, m));
  // patio de contenedores detrás de las grúas (tierra firme, fuera del agua y de las calles)
  const slots = [], palette = [0x8a1f1a, 0x1d4d7a, 0xc9c6bd, 0x2f6b3a, 0x6b6e70, 0xb5651d, 0x7a2a52, 0x2a2f36, 0x9a8f78, 0x1f6f78];
  const seen = new Set();
  for (const y of yards) for (let a = -40; a <= 40; a += 14) for (let b = -60; b >= -200; b -= 17) {
    const x = y.c[0] + y.ux * a + y.nx * b, z = y.c[1] + y.uz * a + y.nz * b, key = Math.round(x / 14) + ':' + Math.round(z / 14);
    if (seen.has(key)) continue; seen.add(key);
    const h0 = terrainAt(x, z); if (isSea(x, z) || h0 < 0.3 || rnd() < 0.08) continue;
    const yaw = Math.atan2(y.ux, y.uz);                                              // bloque de 6 filas con alturas de 2 a 4
    for (let r = 0; r < 6; r++) { const tiers = 2 + ((rnd() * 3) | 0); for (let t = 0; t < tiers; t++) slots.push([x + y.nx * (r - 2.5) * 2.55, h0 + 1.3 + t * 2.6, z + y.nz * (r - 2.5) * 2.55, yaw]); }
  }
  if (slots.length) {
    const im = new THREE.InstancedMesh(new THREE.BoxGeometry(2.44, 2.59, 12.2), new THREE.MeshStandardMaterial({ map: containerSide(), roughness: 0.7, metalness: 0.3 }), slots.length), c = new THREE.Color();
    slots.forEach(([x, y, z, yaw], i) => { _m.compose(_p.set(x, y, z), _q.setFromAxisAngle(UP, yaw), _s); im.setMatrixAt(i, _m); im.setColorAt(i, c.set(palette[(rnd() * palette.length) | 0])); });
    im.castShadow = true; im.receiveShadow = true; im.name = 'patio de contenedores'; g.add(im);
  }
  g.userData.info = { title: 'Puerto de Balboa (contexto)', text: 'Grúas pórtico en las posiciones de OpenStreetMap y patio de contenedores genérico. Modelos de contexto, sin marcas.' };
  g.traverse(o => { o.userData.info = g.userData.info; });
  g.userData.stats = { gruas: cranes.length, contenedores: slots.length };
  return g;
}

// ---------------------------------------------------------------- muelles y rompeolas
function buildPiers(materials) {
  const deck = new MeshBatch(), side = new MeshBatch(), rock = new MeshBatch();
  for (const p of PAC_MUELLES) {
    const brk = p[0], closed = p[1], pts = []; for (let i = 2; i < p.length; i += 2) pts.push([p[i], p[i + 1]]);
    if (closed && !brk && pts.length >= 4) {
      const sh = new THREE.Shape(pts.map(([x, z]) => new THREE.Vector2(x, -z)));
      const geo = new THREE.ShapeGeometry(sh); geo.rotateX(-Math.PI / 2); geo.translate(0, 2.6, 0); deck.geometry(geo, new THREE.Matrix4());
      for (let i = 0; i < pts.length - 1; i++) { const [ax, az] = pts[i], [bx, bz] = pts[i + 1]; side.quad([ax, -3, az], [bx, -3, bz], [bx, 2.6, bz], [ax, 2.6, az], [0, 0, 1], [0, -3], [1, -3], [1, 2.6], [0, 2.6]); side.quad([bx, -3, bz], [ax, -3, az], [ax, 2.6, az], [bx, 2.6, bz], [0, 0, 1], [0, -3], [1, -3], [1, 2.6], [0, 2.6]); }
    } else if (brk) ribbon(rock, pts, 14, (x, z) => Math.max(2.2, terrainAt(x, z)), 0.2, 6);
    else { ribbon(deck, pts, 9, (x, z) => Math.max(2.6, terrainAt(x, z)), 0, 6); for (let i = 0; i < pts.length - 1; i++) { const [ax, az] = pts[i], [bx, bz] = pts[i + 1], L = Math.hypot(bx - ax, bz - az); for (let s = 0; s < L; s += 12) { const x = ax + (bx - ax) * s / L, z = az + (bz - az) * s / L; if (isSea(x, z)) beam(side, [x, -4, z], [x, 2.5, z], 0.7); } } }
  }
  const g = new THREE.Group(); g.name = 'muelles y rompeolas';
  if (deck.pos.length) g.add(mesh(deck, materials.deck, false));
  if (side.pos.length) g.add(mesh(side, materials.wall));
  if (rock.pos.length) g.add(mesh(rock, materials.riprap, false));
  return g;
}

// ---------------------------------------------------------------- rascacielos de la ciudad y calles del sector
function buildSkyline(materials) {
  const glass = new MeshBatch(), roofB = new MeshBatch();
  for (const [x, z, w, d, h] of PAC_RASCACIELOS) {
    const y0 = terrainAt(x, z) - 1, a = Math.min(w, 70) / 2, b = Math.min(d, 70) / 2;
    glass.box(x - a, y0, z - b, x + a, y0 + h, z + b, ['px', 'nx', 'pz', 'nz']); roofB.box(x - a - 0.3, y0 + h, z - b - 0.3, x + a + 0.3, y0 + h + 1.2, z + b + 0.3);
  }
  const g = new THREE.Group(); g.name = 'rascacielos';
  if (glass.pos.length) g.add(mesh(glass, materials.curtain)); if (roofB.pos.length) g.add(mesh(roofB, materials.roofGray));
  return g;
}
function buildRoads(materials) {
  const asphalt = new MeshBatch();
  for (const r of PAC_CALLES) {
    const pts = []; for (let i = 3; i < r.length; i += 2) pts.push([r[i], r[i + 1]]);
    if (pts.length < 2) continue;
    if (r[2]) { const h0 = terrainAt(...pts[0]), h1 = terrainAt(...pts[pts.length - 1]), L0 = pts[0], L1 = pts[pts.length - 1], LL = Math.hypot(L1[0] - L0[0], L1[1] - L0[1]) || 1; ribbon(asphalt, pts, r[1], (x, z) => Math.max(terrainAt(x, z), h0 + (h1 - h0) * Math.min(1, Math.hypot(x - L0[0], z - L0[1]) / LL)) + 0.6, 0, 10); }
    else ribbon(asphalt, pts, r[1], (x, z) => terrainAt(x, z), 0.3, 10);
  }
  const g = new THREE.Group(); g.name = 'calles del sector Pacífico';
  if (asphalt.pos.length) g.add(mesh(asphalt, materials.asphalt, false));
  return g;
}
// ---------------------------------------------------------------- buques fondeados en la bahía
function buildAnchorage(materials) {
  const g = new THREE.Group(); g.name = 'fondeadero del Pacífico'; const rnd = mulberry32(5150);
  const types = ['contenedores', 'granelero', 'petrolero', 'portavehiculos', 'neopanamax', 'neogranel'];
  let n = 0;
  for (let tries = 0; tries < 400 && n < 7; tries++) {
    const x = -3600 + rnd() * 3800, z = 8200 + rnd() * 1300;
    if (!isSea(x, z) || waterAt(x, z, W0).dist < 260) continue;
    if (g.children.some(o => Math.hypot(o.position.x - x, o.position.z - z) < 520)) continue;
    const s = createShip(materials, types[n % types.length]); s.position.set(x, -s.userData.spec.draft, z); s.rotation.y = rnd() * Math.PI * 2; g.add(s); n++;
  }
  return g;
}

export function buildPacificSector(materials) {
  const group = new THREE.Group(); group.name = 'Sector Pacífico';
  const t0 = performance.now();
  const bridge = buildBridge(materials), port = buildPort(materials);
  group.add(bridge, port, buildPiers(materials), buildSkyline(materials), buildRoads(materials), buildAnchorage(materials));
  group.userData.bridge = bridge.userData.deck;
  group.userData.stats = { ms: Math.round(performance.now() - t0), ...port.userData.stats };
  group.userData.places = PAC_LUGARES;
  return group;
}
