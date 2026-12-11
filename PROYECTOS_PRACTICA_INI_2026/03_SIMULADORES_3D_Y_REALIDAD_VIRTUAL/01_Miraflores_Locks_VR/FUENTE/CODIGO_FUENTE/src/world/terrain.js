// Terreno V3: relieve real (modelo digital de elevación) + cuerpos de agua reales (OpenStreetMap y cauce digitalizado)
// + cobertura del suelo (clasificación de la imagen satelital) + plataformas planas junto a los muros, el Centro de
// Visitantes y los estacionamientos. La consulta de altura del suelo interpola la malla exactamente como se dibuja,
// de modo que caminar, la vegetación y las carreteras coinciden con lo visible.
import * as THREE from 'three';
import { fbm, ridged, smoothstep, clamp, lerp } from '../core/noise.js';
import { DIM, LEVEL, groundTop, Z } from '../core/config.js';
import { MeshBatch } from './geom.js';
import { groundDetail } from './textures.js';
import { patch, shared } from './materials.js';
import { demAt, waterAt, coverAt, lockDist, inLockZone, landEdgeX, waterEdgeX, parkingAt, LOCK_ZONE, BUILDINGS, pointInPoly, inPac, PAC } from './site.js';
import { cocoliGround, cocoliDeck } from './cocoli.js';

export { landEdgeX, waterEdgeX };
// V3: ya no hay "explanadas" rectangulares: el propio terreno forma las plataformas junto a los muros.
export const SLAB = { xE: 0, xW: 0, zN: 0, zS: 0 };
// Represa de concreto con el vertedero (OSM "Miraflores Dam", way 69545432): eje del puente de servicio en el marco del
// juego [OSM + SAT]. V4: la V3 tenía los extremos intercambiados en z (represa espejada). El extremo oeste (a) está junto
// a la explanada de las esclusas y el este (b) 50 m más al norte, como en la imagen satelital del 2025-06-30.
export const SPILL = { a: [104.5, -468.6], b: [234.9, -519.0], top: 21.0, gates: 8 };
export const PM = null;   // V3: se retira la silueta aproximada de Pedro Miguel (fuera del área verificada)

// Plataformas planas [EST]: explanada del Centro de Visitantes e IMAX (cota ~19,6 m, medida con el relieve y las fotos)
const FLATS = [
  { x0: 58, x1: 172, z0: -168, z1: 30, h: 19.6, fall: 18 },
  { x0: 80, x1: 172, z0: 30, z1: 82, h: 19.6, fall: 18 },
];
const flatW = (f, x, z) => { const dx = Math.max(f.x0 - x, 0, x - f.x1), dz = Math.max(f.z0 - z, 0, z - f.z1); return 1 - smoothstep(0, f.fall, Math.hypot(dx, dz)); };
const MAXDEPTH = { 1: 11, 2: 15, 3: 15 };
const W = { id: 0, level: 0, inside: false, dist: 0 };

// Nivel del agua "libre" (fuera de las cámaras) en un punto: nivel del cuerpo de agua más cercano, o -100 si no hay
export function freeWaterLevel(x, z) {
  const w = waterAt(x, z, W);
  return w.id && (w.inside || w.dist < 30) ? w.level : -100;
}
// Relieve natural: modelo de elevación menos el sesgo del dosel (SRTM mide la copa de los árboles) + detalle fino
function natural(x, z) {
  let h = demAt(x, z);
  const inData = Math.abs(x) < 1600 && Math.abs(z) < 2400;
  let forest = 0;
  if (inData) { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) forest += coverAt(x + a * 12, z + b * 12) === 1 ? 1 / 9 : 0; }
  else forest = inPac(x, z) ? (h > 3 ? 0.35 : 0) : 0.8;   // V5.0: sector Pacífico (ciudad, puerto y costa: poco dosel)
  h -= 7 * forest;                                         // [EST] corrección media del dosel
  h += 2.2 * (fbm(x / 70, z / 70, 3, 21) - 0.5);           // microrrelieve
  return h;
}

export function heightAnalytic(x, z) {
  // zona de esclusas y aproximaciones con muros: geometría propia
  if (z >= LOCK_ZONE.zN && z <= LOCK_ZONE.zS && Math.abs(x) <= landEdgeX(z) - 6) {
    if (z < Z.sideNorth) return 1.0;                 // fondo de la aproximación norte (bajo el lago)
    if (z <= Z.sideSouth) return -30;                // bajo las cámaras (oculto por muros y pisos)
    return -15;                                      // fondo de la aproximación sur
  }
  // V5.0: junto a los muros guía centrales (fuera de la zona de esclusas) el lecho es el de la aproximación: la máscara
  // de OSM marcaba una franja de tierra de 20 m bajo el muro (18,3 m) que asomaba junto al casco de los buques.
  if (Math.abs(x) < DIM.centerWall / 2 + 4 && ((z >= Z.centerNorth - 12 && z < LOCK_ZONE.zN) || (z > LOCK_ZONE.zS && z <= Z.centerSouth + 12))) return z < 0 ? 3.2 : -15;
  let h = natural(x, z);
  // plataforma junto a los muros (cota del coronamiento)
  const dl = lockDist(x, z);
  const gz = groundTop(clamp(z, LOCK_ZONE.zN, LOCK_ZONE.zS));
  h = lerp(gz - 0.05, h, smoothstep(14, 170, dl));
  // explanadas y estacionamientos planos
  for (const f of FLATS) { const w = flatW(f, x, z); if (w > 0) h = lerp(h, f.h, w); }
  const pk = parkingAt(x, z);
  if (pk) { if (pk.h === undefined) pk.h = pk.pts.reduce((s, p) => s + natural(p[0], p[1]), 0) / pk.pts.length; h = lerp(h, pk.h, 0.85); }
  if (!padOff) h = padAt(x, z, h);  // V5.0: plataformas niveladas bajo los edificios (captura 06)
  // agua: lecho bajo el nivel y riberas por encima del nivel, con pendiente limitada
  const w = waterAt(x, z, W);
  if (w.id) {
    if (w.inside) h = Math.min(h, w.level - Math.min(MAXDEPTH[w.id] || 4, 0.5 + w.dist * 0.35));
    else {
      const d = w.dist, lo = w.level + 0.45 + d * 0.05, hi = w.level + 0.55 + d * 0.42;
      if (h < lo) h = lerp(h, lo, 1 - smoothstep(35, 90, d));
      if (h > hi) h = hi;
    }
  }
  // V4: bajo la represa del vertedero el terreno queda por debajo del cimacio (entre los estribos), para que no asome
  // entre las pilas; la poza aguas abajo conserva el lecho calculado arriba.
  {
    const [ax, az] = SPILL.a, ux = SPILL_U[0], uz = SPILL_U[1], dx = x - ax, dz = z - az;
    const t = dx * ux + dz * uz, dn = -(dx * uz - dz * ux);
    if (t > -2 && t < SPILL_U[2] + 2 && dn > -16 && dn < 28) {
      const e = Math.min(t - 3, SPILL_U[2] - 3 - t, dn + 14, 26 - dn);
      if (e > -5) h = lerp(h, Math.min(h, -5.5), smoothstep(-5, 0, e));
    }
  }
  const g = cocoliGround(x, z, h);   // V4.2: cámaras, nichos, tinas y plataformas de las esclusas de Cocolí
  // V5.0: donde la máscara dice agua (canal de acceso, laguna del este) la plataforma de Cocolí no la invade
  if (w.id && w.inside && g > h && cocoliDeck(x, z) === null) return h;
  return g;
}
// V5.0 · Plataformas de los edificios del entorno (OSM). En V4.3 cada edificio iba de la cota más baja de su huella a
// la más alta + su altura, sobre el relieve sin nivelar: en las laderas la fachada quedaba cortada en diagonal por el
// terreno (captura 06, «edificios enterrados»). Ahora el relieve se nivela bajo la huella (+2 m) a la mediana de su
// cota y se funde con la ladera en 12 m; el edificio apoya su piso en esa plataforma (ver buildings.js).
const PADC = 25, PAD_IN = 2, PAD_OUT = 12;
let PADS = null, padOff = false;
function polyDist(x, z, pts) {
  let d = 1e9;
  for (let i = 0, n = pts.length; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n], vx = b[0] - a[0], vz = b[1] - a[1], L = vx * vx + vz * vz || 1, t = clamp(((x - a[0]) * vx + (z - a[1]) * vz) / L, 0, 1); d = Math.min(d, Math.hypot(x - a[0] - vx * t, z - a[1] - vz * t)); }
  return pointInPoly(x, z, pts) ? -d : d;
}
function buildPads() {
  PADS = new Map();
  for (const b of BUILDINGS) {
    const pts = b.pts; if (pts.length < 3) continue;
    const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length, cz = pts.reduce((s, p) => s + p[1], 0) / pts.length;
    if (inLockZone(cx, cz, 4)) continue;
    const bb = [Math.min(...pts.map(p => p[0])), Math.min(...pts.map(p => p[1])), Math.max(...pts.map(p => p[0])), Math.max(...pts.map(p => p[1]))];
    const pad = { b, pts, bb, h: undefined }, R = PAD_IN + PAD_OUT;
    b.pad = pad;
    for (let i = Math.floor((bb[0] - R) / PADC); i <= Math.floor((bb[2] + R) / PADC); i++) for (let j = Math.floor((bb[1] - R) / PADC); j <= Math.floor((bb[3] + R) / PADC); j++) { const k = i * 7919 + j; let l = PADS.get(k); if (!l) PADS.set(k, l = []); l.push(pad); }
  }
}
function padLevel(p) {
  padOff = true; const hs = [], [x0, z0, x1, z1] = p.bb;
  for (let x = x0 + 1; x < x1; x += 2) for (let z = z0 + 1; z < z1; z += 2) if (pointInPoly(x, z, p.pts)) hs.push(heightAnalytic(x, z));
  for (const [x, z] of p.pts) hs.push(heightAnalytic(x, z));
  padOff = false; hs.sort((a, b) => a - b);
  return hs[Math.floor(hs.length / 2)];
}
function padAt(x, z, h) {
  if (!PADS) buildPads();
  const l = PADS.get(Math.floor(x / PADC) * 7919 + Math.floor(z / PADC)); if (!l) return h;
  let best = 0, hp = 0;
  for (const p of l) {
    const R = PAD_IN + PAD_OUT; if (x < p.bb[0] - R || x > p.bb[2] + R || z < p.bb[1] - R || z > p.bb[3] + R) continue;
    const d = polyDist(x, z, p.pts), w = d < 0 ? 1 - d : 1 - smoothstep(PAD_IN, PAD_IN + PAD_OUT, d);   // dentro de su huella manda el propio edificio
    if (w > best) { if (p.h === undefined) p.h = padLevel(p); best = w; hp = p.h; }
  }
  return best > 0 ? lerp(h, hp, Math.min(1, best)) : h;
}
const SPILL_U = (() => { const [ax, az] = SPILL.a, [bx, bz] = SPILL.b, L = Math.hypot(bx - ax, bz - az); return [(bx - ax) / L, (bz - az) / L, L]; })();
// ------------------------------------------------------------ Malla con densidad variable
export const GRID = { S: 4500, N: 641 };
const warp = u => GRID.S * Math.sign(u) * u * u;
const unwarp = x => Math.sign(x) * Math.sqrt(Math.min(1, Math.abs(x) / GRID.S));

let H = null, XS = null; // alturas y coordenadas de columnas/filas
// V5.0 · Parche de detalle (rejilla uniforme de 3 m) sobre las esclusas de Cocolí. La malla general (13-17 m en esa
// zona) no podía representar cámaras de 55 m, nichos de 13 m ni muros: el césped cortaba las estructuras (capturas 01 y
// 04). El parche ocupa exactamente un rectángulo de celdas de la malla general, que se omiten; en su borde las alturas
// son las de la malla general (sin grietas) y se mezclan con el relieve fino en 40 m.
// V5.0: segundo parche sobre el núcleo de Miraflores (esclusas, Centro de Visitantes, colinas y edificios del este,
// aproximaciones norte y sur): la malla general tenía ~9 m de paso en z a 500 m del centro.
export const PATCHES = [{ name: 'Cocolí', want: [-1340, -390, 560, 2720], step: 3 }, { name: 'Miraflores', want: [-460, 780, -1160, 660], step: 3 }];
const ssB = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };

// altura de la malla general (interpolación de sus triángulos)
function mainAt(x, z) {
  const N = GRID.N;
  const fi = (unwarp(x) + 1) / 2 * (N - 1), fj = (unwarp(z) + 1) / 2 * (N - 1);
  const i = clamp(Math.floor(fi), 0, N - 2), j = clamp(Math.floor(fj), 0, N - 2);
  const x0 = XS[i], x1 = XS[i + 1], z0 = XS[j], z1 = XS[j + 1];
  const tx = clamp((x - x0) / (x1 - x0), 0, 1), tz = clamp((z - z0) / (z1 - z0), 0, 1);
  const a = H[j * N + i], b = H[j * N + i + 1], c = H[(j + 1) * N + i + 1], d = H[(j + 1) * N + i];
  // triángulos (a,d,b) y (b,d,c): diagonal b-d
  if (tx + tz <= 1) return a + (b - a) * tx + (d - a) * tz;
  return c + (d - c) * (1 - tx) + (b - c) * (1 - tz);
}
function patchAt(P, x, z) {
  const fi = (x - P.x0) / P.dx, fj = (z - P.z0) / P.dz;
  const i = clamp(Math.floor(fi), 0, P.nx - 1), j = clamp(Math.floor(fj), 0, P.nz - 1), W = P.nx + 1;
  const tx = clamp(fi - i, 0, 1), tz = clamp(fj - j, 0, 1);
  const a = P.H[j * W + i], b = P.H[j * W + i + 1], c = P.H[(j + 1) * W + i + 1], d = P.H[(j + 1) * W + i];
  if (tx + tz <= 1) return a + (b - a) * tx + (d - a) * tz;
  return c + (d - c) * (1 - tx) + (b - c) * (1 - tz);
}

// colores por vértice según la cobertura real: césped, sotobosque, tierra laterítica, pavimento; roca en pendientes; orillas
const CC = { 1: [0.050, 0.078, 0.026], 2: [0.165, 0.245, 0.060], 3: [0.300, 0.205, 0.115], 4: [0.250, 0.240, 0.215], 5: [0.240, 0.218, 0.180], 7: [0.330, 0.190, 0.105] };   // V4: 5 = grava/patio gris, 7 = laterita intensa
function vertexColor(x, h, z, slope, out, k) {
  let r = 0, gg = 0, b = 0;
  // V5.0: fuera de la cobertura satelital, mosaico de bosque, claros y manglar (ruido + cota) y zonas urbanas; en los
  // 250 m del borde de la cobertura se funden ambos (antes había un corte recto visible desde el aire, capturas 07/08)
  const dOut = Math.max(Math.abs(x) - 1600, Math.abs(z) - 2400);
  if (dOut < 250) {
    const cx = clamp(x, -1600, 1600), cz = clamp(z, -2400, 2400);
    for (let a2 = -1; a2 <= 1; a2++) for (let b3 = -1; b3 <= 1; b3++) { const c = CC[coverAt(cx + a2 * 7, cz + b3 * 7)] || CC[2]; r += c[0] / 9; gg += c[1] / 9; b += c[2] / 9; }
  }
  if (dOut > 0) {
    const m = fbm(x / 420, z / 420, 4, 77), m2 = fbm(x / 120, z / 120, 3, 78);
    let fr = 0.05 + 0.03 * m2, fg = 0.085 + 0.05 * m, fb = 0.03 + 0.01 * m2;
    const clear = smoothstep(0.58, 0.72, m); fr = lerp(fr, 0.14, clear * 0.7); fg = lerp(fg, 0.20, clear * 0.7); fb = lerp(fb, 0.06, clear * 0.7);
    const wl0 = freeWaterLevel(x, z); if (wl0 > -50 && h - wl0 < 3) { fr = lerp(fr, 0.04, 0.5); fg = lerp(fg, 0.07, 0.5); fb = lerp(fb, 0.035, 0.5); }   // manglar junto al agua
    const u = urbanAt(x, z); if (u > 0) { fr = lerp(fr, 0.27, u); fg = lerp(fg, 0.26, u); fb = lerp(fb, 0.23, u); }   // ciudad y puerto
    const w = smoothstep(0, 250, dOut); r = lerp(r, fr, w); gg = lerp(gg, fg, w); b = lerp(b, fb, w);
  }
  const n = fbm(x / 90, z / 90, 3, 5);
  r += (n - 0.5) * 0.03; gg += (n - 0.5) * 0.035;
  // césped cuidado junto a los muros y en la explanada del Centro de Visitantes (V3: incluye la obra y el suelo desnudo
  // de la explanada, que en el juego se cubre con pavimento y césped)
  let flat = 0; for (const f of FLATS) flat = Math.max(flat, flatW(f, x, z));
  const lawn = Math.max((1 - smoothstep(60, 140, lockDist(x, z))) * (gg > r * 1.2 ? 1 : 0), flat * 2);
  r = lerp(r, 0.15, lawn * 0.5); gg = lerp(gg, 0.25, lawn * 0.5); b = lerp(b, 0.05, lawn * 0.5);
  const rock = smoothstep(0.35, 0.7, slope);
  r = lerp(r, 0.28, rock); gg = lerp(gg, 0.24, rock); b = lerp(b, 0.17, rock);
  const wl = freeWaterLevel(x, z);
  const shore = 1 - smoothstep(0.3, 2.2, h - wl);
  r = lerp(r, 0.22, shore); gg = lerp(gg, 0.18, shore); b = lerp(b, 0.10, shore); // lodo de orilla
  if (h < wl - 0.5) { r *= 0.55; gg *= 0.6; b *= 0.6; }
  out[k * 3] = r; out[k * 3 + 1] = gg; out[k * 3 + 2] = b;
}
// V5.0 · densidad urbana (celdas de 50 m) a partir de las huellas de los edificios del sector Pacífico
let URB = null;
function urbanAt(x, z) {
  if (!URB) {
    const nx = Math.ceil((PAC.x1 - PAC.x0) / 50), nz = Math.ceil((PAC.z1 - PAC.z0) / 50), a = new Float32Array(nx * nz);
    for (const b of BUILDINGS) { if (!b.pac) continue; const [x0, z0, x1, z1] = b.box, i = Math.floor(((x0 + x1) / 2 - PAC.x0) / 50), j = Math.floor(((z0 + z1) / 2 - PAC.z0) / 50); if (i >= 0 && j >= 0 && i < nx && j < nz) a[j * nx + i] += (x1 - x0) * (z1 - z0) / 2500; }
    URB = { nx, nz, a };
  }
  const fi = (x - PAC.x0) / 50 - 0.5, fj = (z - PAC.z0) / 50 - 0.5;
  if (fi < 0 || fj < 0 || fi >= URB.nx - 1 || fj >= URB.nz - 1) return 0;
  const i = fi | 0, j = fj | 0, tx = fi - i, tz = fj - j, A = URB.a, n = URB.nx, k = j * n + i;
  const v = (A[k] * (1 - tx) + A[k + 1] * tx) * (1 - tz) + (A[k + n] * (1 - tx) + A[k + n + 1] * tx) * tz;
  return Math.min(0.85, v * 2.2);
}
function colorize(g) {
  const pos = g.attributes.position.array, nor = g.attributes.normal, n = pos.length / 3, col = new Float32Array(n * 3);
  for (let k = 0; k < n; k++) vertexColor(pos[k * 3], pos[k * 3 + 1], pos[k * 3 + 2], 1 - nor.getY(k), col, k);
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
}

export function buildTerrain() {
  const N = GRID.N;
  XS = new Float32Array(N);
  for (let i = 0; i < N; i++) XS[i] = warp(-1 + 2 * i / (N - 1));
  H = new Float32Array(N * N);
  const pos = new Float32Array(N * N * 3), uv = new Float32Array(N * N * 2);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const x = XS[i], z = XS[j], h = heightAnalytic(x, z);
    const k = j * N + i; H[k] = h;
    pos[k * 3] = x; pos[k * 3 + 1] = h; pos[k * 3 + 2] = z;
    uv[k * 2] = x / 8; uv[k * 2 + 1] = -z / 8;
  }
  // parches: rectángulo de celdas de la malla general (bordes en sus líneas)
  for (const P of PATCHES) {
    const [wx0, wx1, wz0, wz1] = P.want;
    let i0 = 0; while (XS[i0 + 1] <= wx0) i0++;
    let i1 = N - 1; while (XS[i1 - 1] >= wx1) i1--;
    let j0 = 0; while (XS[j0 + 1] <= wz0) j0++;
    let j1 = N - 1; while (XS[j1 - 1] >= wz1) j1--;
    Object.assign(P, { i0, i1, j0, j1, x0: XS[i0], x1: XS[i1], z0: XS[j0], z1: XS[j1] });
    P.nx = Math.round((P.x1 - P.x0) / P.step); P.nz = Math.round((P.z1 - P.z0) / P.step);
    P.dx = (P.x1 - P.x0) / P.nx; P.dz = (P.z1 - P.z0) / P.nz;
  }
  const inPatch = (i, j) => PATCHES.some(P => i >= P.i0 && i < P.i1 && j >= P.j0 && j < P.j1);
  const idxA = [];
  for (let j = 0; j < N - 1; j++) for (let i = 0; i < N - 1; i++) {
    if (inPatch(i, j)) continue;
    const a = j * N + i, b = a + 1, c = a + N + 1, d = a + N;
    idxA.push(a, d, b, b, d, c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(idxA), 1));
  g.computeVertexNormals();
  colorize(g);
  g.computeBoundingSphere();
  const det = groundDetail(512);
  const mat = patch(new THREE.MeshStandardMaterial({ map: det.map, normalMap: det.normalMap, vertexColors: true, roughness: 0.97, metalness: 0 }), { macro: 0.15, macroScale: 0.0015 });
  mat.map.repeat.set(1, 1); mat.normalMap.repeat.set(1, 1);
  const mesh = new THREE.Mesh(g, mat);
  mesh.name = 'terreno'; mesh.receiveShadow = true; mesh.castShadow = false;
  mesh.matrixAutoUpdate = false; mesh.updateMatrix();
  // geometría de cada parche: relieve fino mezclado con la malla general en 40 m desde el borde, más un faldón de 3 m
  for (const P of PATCHES) {
    const W = P.nx + 1, Hh = P.nz + 1, nv = W * Hh, nb = 2 * (P.nx + P.nz);
    P.H = new Float32Array(nv);
    const pp = new Float32Array((nv + nb * 2) * 3), pu = new Float32Array((nv + nb * 2) * 2);
    for (let j = 0; j < Hh; j++) for (let i = 0; i < W; i++) {
      const x = P.x0 + i * P.dx, z = P.z0 + j * P.dz, k = j * W + i;
      const edge = i === 0 || j === 0 || i === P.nx || j === P.nz;
      const dEdge = Math.min(x - P.x0, P.x1 - x, z - P.z0, P.z1 - z), w = edge ? 0 : ssB(0, 40, dEdge);
      const hm = mainAt(x, z), h = w > 0 ? hm + (heightAnalytic(x, z) - hm) * w : hm;
      P.H[k] = h; pp[k * 3] = x; pp[k * 3 + 1] = h; pp[k * 3 + 2] = z; pu[k * 2] = x / 8; pu[k * 2 + 1] = -z / 8;
    }
    const ix = [];
    for (let j = 0; j < P.nz; j++) for (let i = 0; i < P.nx; i++) { const a = j * W + i, b = a + 1, c = a + W + 1, d = a + W; ix.push(a, d, b, b, d, c); }
    // faldón: contorno del parche duplicado y bajado 3 m (cubre posibles rendijas en las uniones en T)
    const ring = [];
    for (let i = 0; i < P.nx; i++) ring.push(i);
    for (let j = 0; j < P.nz; j++) ring.push(j * W + P.nx);
    for (let i = P.nx; i > 0; i--) ring.push(P.nz * W + i);
    for (let j = P.nz; j > 0; j--) ring.push(j * W);
    let q = nv;
    const top0 = q; for (const k of ring) { pp.set(pp.subarray(k * 3, k * 3 + 3), q * 3); pu.set(pu.subarray(k * 2, k * 2 + 2), q * 2); q++; }
    const bot0 = q; for (const k of ring) { pp[q * 3] = pp[k * 3]; pp[q * 3 + 1] = pp[k * 3 + 1] - 3; pp[q * 3 + 2] = pp[k * 3 + 2]; pu.set(pu.subarray(k * 2, k * 2 + 2), q * 2); q++; }
    for (let r = 0; r < ring.length; r++) { const r2 = (r + 1) % ring.length; ix.push(top0 + r, bot0 + r, top0 + r2, top0 + r2, bot0 + r, bot0 + r2); }
    const pg = new THREE.BufferGeometry();
    pg.setAttribute('position', new THREE.BufferAttribute(pp, 3));
    pg.setAttribute('uv', new THREE.BufferAttribute(pu, 2));
    pg.setIndex(new THREE.BufferAttribute(nv + nb * 2 > 65535 ? new Uint32Array(ix) : new Uint16Array(ix), 1));
    pg.computeVertexNormals();
    colorize(pg); pg.computeBoundingSphere();
    const pm = new THREE.Mesh(pg, mat);
    pm.name = 'terreno: detalle ' + P.name; pm.receiveShadow = true; pm.castShadow = false; pm.matrixAutoUpdate = false; pm.updateMatrix();
    mesh.add(pm);
    P.vertices = nv;
  }
  mesh.add(buildPacTerrain(mat));                                   // V5.0: sector Pacífico (z > S)
  return mesh;
}

// V5.0 · Malla del sector Pacífico: rectángulo de la región de datos al sur del borde de la malla general (z > S),
// con el relieve de 25 m. En la unión (z = S) toma las alturas de la malla general y se funde en 120 m; faldones en
// todo el contorno para que no queden rendijas con la malla general ni con el anillo lejano.
export const PAC_MESH = { x0: -4600, x1: 3600, z0: 4500, z1: 9600, step: 25 };
function buildPacTerrain(mat) {
  const P = PAC_MESH, nx = Math.round((P.x1 - P.x0) / P.step), nz = Math.round((P.z1 - P.z0) / P.step), W = nx + 1, Hh = nz + 1, nv = W * Hh;
  const ring = []; for (let i = 0; i < nx; i++) ring.push(i); for (let j = 0; j < nz; j++) ring.push(j * W + nx); for (let i = nx; i > 0; i--) ring.push(nz * W + i); for (let j = nz; j > 0; j--) ring.push(j * W);
  const pos = new Float32Array((nv + ring.length * 2) * 3), uv = new Float32Array((nv + ring.length * 2) * 2), idx = [];
  P.H = new Float32Array(nv);
  for (let j = 0; j < Hh; j++) for (let i = 0; i < W; i++) {
    const x = P.x0 + i * P.step, z = P.z0 + j * P.step, k = j * W + i;
    let h = heightAnalytic(x, z);
    if (Math.abs(x) <= GRID.S) { const w = j === 0 ? 0 : ssB(0, 120, z - P.z0); h = mainAt(x, z) + (h - mainAt(x, z)) * w; }
    P.H[k] = h; pos[k * 3] = x; pos[k * 3 + 1] = h; pos[k * 3 + 2] = z; uv[k * 2] = x / 8; uv[k * 2 + 1] = -z / 8;
  }
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * W + i, b = a + 1, c = a + W + 1, d = a + W; idx.push(a, d, b, b, d, c); }
  let q = nv; const t0 = q; for (const k of ring) { pos.set(pos.subarray(k * 3, k * 3 + 3), q * 3); uv.set(uv.subarray(k * 2, k * 2 + 2), q * 2); q++; }
  const b0 = q; for (const k of ring) { pos[q * 3] = pos[k * 3]; pos[q * 3 + 1] = pos[k * 3 + 1] - 40; pos[q * 3 + 2] = pos[k * 3 + 2]; uv.set(uv.subarray(k * 2, k * 2 + 2), q * 2); q++; }
  for (let r = 0; r < ring.length; r++) { const r2 = (r + 1) % ring.length; idx.push(t0 + r, b0 + r, t0 + r2, t0 + r2, b0 + r, b0 + r2); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(idx), 1)); g.computeVertexNormals(); colorize(g); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, mat); m.name = 'terreno: sector Pacífico'; m.receiveShadow = true; m.matrixAutoUpdate = false; m.updateMatrix();
  P.W = W; P.nx = nx; P.nz = nz;
  return m;
}
function pacMeshAt(x, z) {
  const P = PAC_MESH, fi = clamp((x - P.x0) / P.step, 0, P.nx - 0.001), fj = clamp((z - P.z0) / P.step, 0, P.nz - 0.001), i = fi | 0, j = fj | 0, tx = fi - i, tz = fj - j, W = P.W;
  const a = P.H[j * W + i], b = P.H[j * W + i + 1], c = P.H[(j + 1) * W + i + 1], d = P.H[(j + 1) * W + i];
  if (tx + tz <= 1) return a + (b - a) * tx + (d - a) * tz;
  return c + (d - c) * (1 - tx) + (b - c) * (1 - tz);
}

// Anillo lejano de colinas (más allá del terreno detallado) para cerrar el horizonte con atmósfera
export function buildFarRing() {
  const R0 = 4470, R1 = 26000, NA = 160, NR = 40;
  const pos = [], col = [], idx = [];
  for (let j = 0; j <= NR; j++) {
    const t = j / NR, r = R0 + (R1 - R0) * Math.pow(t, 1.8);
    for (let i = 0; i < NA; i++) {
      const a = i / NA * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r - 300;
      // sector sur/sureste más bajo: bahía de Panamá y la ciudad
      const south = smoothstep(0.2, 0.8, (Math.sin(a) * 0.9 - Math.cos(a) * 0.35));   // bahía de Panamá (V3: orientación corregida)
      let h = 30 + 330 * ridged(x / 5200 + 2, z / 5200 - 7, 5, 41) * (1 - 0.85 * south) + 40 * fbm(x / 1500, z / 1500, 3, 42);
      { const P = PAC_MESH, cx2 = clamp(x, P.x0, P.x1), cz2 = clamp(z, P.z0, P.z1), dP = Math.hypot(x - cx2, z - cz2);   // V5.0
        if (dP === 0) { pos.push(x, -90, z); col.push(0.02, 0.03, 0.01); continue; }
        if (dP < 2500 && j > 0) h = lerp(heightAnalytic(cx2, cz2) - 2, h, smoothstep(0, 2500, dP)); }
      if (j === 0) h = heightAnalytic(x, z) - 4;
      else if (j < 3) h = lerp(heightAnalytic(x * 0.995, z * 0.995) - 4, h, j / 3);
      if (south > 0.6 && t > 0.25) h = Math.min(h, -2);
      pos.push(x, h, z);
      // V5.0: mismo mosaico de colores que el terreno fuera de la cobertura (sin el círculo oscuro visible desde el aire)
      { const m = fbm(x / 420, z / 420, 4, 77), m2 = fbm(x / 120, z / 120, 3, 78), cl = smoothstep(0.58, 0.72, m) * 0.7, fade = smoothstep(0.1, 0.6, t);
        const r = lerp(0.05 + 0.03 * m2, 0.14, cl), gg = lerp(0.085 + 0.05 * m, 0.20, cl), b = lerp(0.03 + 0.01 * m2, 0.06, cl), gd = 0.6 + 0.4 * fbm(x / 3000, z / 3000, 2, 43);
        col.push(lerp(r, 0.05 * gd, fade), lerp(gg, 0.085 * gd, fade), lerp(b, 0.03 * gd, fade)); }
    }
  }
  for (let j = 0; j < NR; j++) for (let i = 0; i < NA; i++) {
    const a = j * NA + i, b = j * NA + (i + 1) % NA, c = (j + 1) * NA + (i + 1) % NA, d = (j + 1) * NA + i;
    idx.push(a, b, d, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }));
  m.name = 'horizonte'; m.matrixAutoUpdate = false; m.updateMatrix();
  return m;
}

// Altura del suelo según la malla (interpolación exacta de los triángulos)
export function terrainAt(x, z) {
  if (!H) return heightAnalytic(x, z);
  for (const P of PATCHES) if (P.H && x >= P.x0 && x <= P.x1 && z >= P.z0 && z <= P.z1) return patchAt(P, x, z);   // V5.0
  if (PAC_MESH.H && z > PAC_MESH.z0 && x >= PAC_MESH.x0 && x <= PAC_MESH.x1 && z <= PAC_MESH.z1) return pacMeshAt(x, z);   // V5.0: sector Pacífico
  const N = GRID.N;
  const fi = (unwarp(x) + 1) / 2 * (N - 1), fj = (unwarp(z) + 1) / 2 * (N - 1);
  const i = clamp(Math.floor(fi), 0, N - 2), j = clamp(Math.floor(fj), 0, N - 2);
  const x0 = XS[i], x1 = XS[i + 1], z0 = XS[j], z1 = XS[j + 1];
  const tx = clamp((x - x0) / (x1 - x0), 0, 1), tz = clamp((z - z0) / (z1 - z0), 0, 1);
  const a = H[j * N + i], b = H[j * N + i + 1], c = H[(j + 1) * N + i + 1], d = H[(j + 1) * N + i];
  // triángulos (a,d,b) y (b,d,c): diagonal b-d
  if (tx + tz <= 1) return a + (b - a) * tx + (d - a) * tz;
  return c + (d - c) * (1 - tx) + (b - c) * (1 - tz);
}

// V3: sin losas de explanada (el terreno es el suelo caminable)
export function slabAt() { return null; }

// Densidad de bosque (0..1) según la cobertura real
export function forestDensity(x, z) {
  if (Math.abs(x) > 1600 || Math.abs(z) > 2400) return 0.85;
  let n = 0; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) n += coverAt(x + a * 10, z + b * 10) === 1 ? 1 : 0;
  return n / 9;
}
export function buildSlabs() { return []; }
