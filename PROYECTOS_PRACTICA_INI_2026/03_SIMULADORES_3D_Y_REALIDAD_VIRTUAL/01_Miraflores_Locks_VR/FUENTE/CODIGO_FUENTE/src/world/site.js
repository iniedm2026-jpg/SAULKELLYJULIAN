// V3 · Datos reales del sitio (generados por herramientas/datos_sitio.py en src/world/data/sitio.js):
// relieve (DEM), cuerpos de agua (máscara OSM + río digitalizado), cobertura del suelo, edificios, calles y estacionamientos.
// Este módulo decodifica los datos una sola vez y ofrece consultas rápidas en el marco del juego.
import { DEM, AGUA, COBERTURA, EDIFICIOS, CALLES, ESTACIONAMIENTOS, META } from './data/sitio.js';
import { PAC_REG, PAC_DEM, PAC_AGUA, PAC_EDIFICIOS } from './data/pacifico.js';
import { Z, DIM, WINGS } from '../core/config.js';

export { META };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

function b64bytes(s) { const bin = atob(s), a = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i); return a; }
function unrle(s, n) { const r = b64bytes(s), out = new Uint8Array(n); let i = 0; for (let k = 0; k < r.length; k += 2) { out.fill(r[k], i, i + r[k + 1]); i += r[k + 1]; } return out; }

// ------------------------------------------------------------------ geometría de muros y aletas (marco del juego)
// x del paramento exterior (lado tierra) del muro lateral o de su aleta, en función de z (lado este; oeste simétrico)
export function landEdgeX(z) {
  const outer = DIM.sideOuter;
  if (z < Z.sideNorth) return outer + WINGS.northSpread * clamp((Z.sideNorth - z) / (Z.sideNorth - Z.wingNorthEnd), 0, 1);
  if (z <= Z.sideSouth) return outer;
  return outer + WINGS.southSpread * clamp((z - Z.sideSouth) / (Z.basinEnd - Z.sideSouth), 0, 1);
}
export const waterEdgeX = z => landEdgeX(z) - DIM.sideWallTop;
// Zona de las esclusas (muros, cámaras y aproximaciones entre aletas): se modela aparte con geometría propia
export const LOCK_ZONE = { zN: Z.wingNorthEnd, zS: Z.basinEnd };
export function inLockZone(x, z, margin = 0) { return z >= LOCK_ZONE.zN - margin && z <= LOCK_ZONE.zS + margin && Math.abs(x) <= landEdgeX(z) + margin; }
// distancia horizontal desde el paramento exterior de los muros (0 dentro de la zona de las esclusas)
export function lockDist(x, z) {
  const zc = clamp(z, LOCK_ZONE.zN, LOCK_ZONE.zS);
  const dx = Math.max(0, Math.abs(x) - landEdgeX(zc)), dz = z < LOCK_ZONE.zN ? LOCK_ZONE.zN - z : z > LOCK_ZONE.zS ? z - LOCK_ZONE.zS : 0;
  return Math.hypot(dx, dz);
}

// ------------------------------------------------------------------ relieve
const demH = new Int16Array(b64bytes(DEM.b64).buffer);
export function demAt(x, z) {
  if (inPac(x, z)) return pacDemAt(x, z);   // V5.0: sector Pacífico (relieve de 25 m con batimetría)
  const fx = clamp((x - DEM.x0) / DEM.step, 0, DEM.nx - 1.001), fz = clamp((z - DEM.z0) / DEM.step, 0, DEM.nz - 1.001);
  const i = fx | 0, j = fz | 0, tx = fx - i, tz = fz - j, n = DEM.nx;
  const a = demH[j * n + i], b = demH[j * n + i + 1], c = demH[(j + 1) * n + i], d = demH[(j + 1) * n + i + 1];
  return ((a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz) / 10;
}

// ------------------------------------------------------------------ agua: máscara + campo de distancias
const AW = AGUA.nx, AH = AGUA.nz, AS = AGUA.step;
const mask = unrle(AGUA.rle, AW * AH);
export const BODY = {};                     // id -> { nombre, nivel }
for (const [k, v] of Object.entries(AGUA.cuerpos)) BODY[+k] = v;
// cuerpos analíticos fuera del área de datos (continuación lejana del lago, del canal de acceso y del cauce al Pacífico)
function farBody(x, z) {
  if (z < AGUA.z0) { if (x > -300 && x < 420) return 1; if (x > -1040 && x < -520) return 2; return 0; }
  // V4.2: el cauce al sur del área de datos sigue la dirección real del canal (hacia el suroeste en este marco)
  if (z > AGUA.z0 + AH * AS) return 0;   // V5.0: al sur, el sector Pacífico (pacWaterAt)
  return 0;
}
function rawBody(x, z) {
  // zona de las esclusas: aproximaciones norte (lago) y sur (mar) entre aletas; el resto son muros y cámaras
  if (inLockZone(x, z, 4)) {
    if (z < Z.sideNorth && Math.abs(x) < waterEdgeX(z) && z < Z.U1 - 20) return 1;
    if (z > Z.sideSouth && Math.abs(x) < waterEdgeX(z)) return 3;
    if (inLockZone(x, z)) return 0;
  }
  const i = Math.floor((x - AGUA.x0) / AS), j = Math.floor((z - AGUA.z0) / AS);
  if (i < 0 || j < 0 || i >= AW || j >= AH) return farBody(x, z);
  return mask[j * AW + i];
}
// Distancias (m) por celda: dentro del agua, a la orilla; en tierra, al agua más cercana (+ su id). Chaflán 8-conexo.
const INF = 1e9;
const dIn = new Float32Array(AW * AH), dOut = new Float32Array(AW * AH), nearId = new Uint8Array(AW * AH);
function distances() {
  for (let j = 0; j < AH; j++) for (let i = 0; i < AW; i++) {
    const k = j * AW + i, x = AGUA.x0 + (i + 0.5) * AS, z = AGUA.z0 + (j + 0.5) * AS;
    const b = inLockZone(x, z, 4) ? rawBody(x, z) : mask[k];
    mask[k] = b;
    dIn[k] = b ? INF : 0; dOut[k] = b ? 0 : INF; nearId[k] = b;
  }
  const D1 = AS, D2 = AS * Math.SQRT2;
  const relax = (k, k2, w) => {
    if (dIn[k2] + w < dIn[k]) dIn[k] = dIn[k2] + w;
    if (dOut[k2] + w < dOut[k]) { dOut[k] = dOut[k2] + w; nearId[k] = nearId[k2]; }
  };
  for (let j = 0; j < AH; j++) for (let i = 0; i < AW; i++) {
    const k = j * AW + i;
    if (i > 0) relax(k, k - 1, D1);
    if (j > 0) { relax(k, k - AW, D1); if (i > 0) relax(k, k - AW - 1, D2); if (i < AW - 1) relax(k, k - AW + 1, D2); }
  }
  for (let j = AH - 1; j >= 0; j--) for (let i = AW - 1; i >= 0; i--) {
    const k = j * AW + i;
    if (i < AW - 1) relax(k, k + 1, D1);
    if (j < AH - 1) { relax(k, k + AW, D1); if (i < AW - 1) relax(k, k + AW + 1, D2); if (i > 0) relax(k, k + AW - 1, D2); }
  }
}
const W_OUT = { id: 0, level: 0, inside: false, dist: INF };
// Consulta: cuerpo de agua en (x, z), su nivel y la distancia a la orilla (inside) o al agua más cercana (fuera)
export function waterAt(x, z, out = W_OUT) {
  const fi = (x - AGUA.x0) / AS - 0.5, fj = (z - AGUA.z0) / AS - 0.5;
  if (fi < 0 || fj < 0 || fi >= AW - 1 || fj >= AH - 1) {
    if (inPac(x, z)) return pacWaterAt(x, z, out);   // V5.0
    const b = rawBody(x, z);
    out.id = b; out.inside = b > 0; out.level = b ? BODY[b].nivel : 0; out.dist = b ? 60 : 400; return out;
  }
  const i = fi | 0, j = fj | 0, tx = fi - i, tz = fj - j, k = j * AW + i;
  const bl = (A) => (A[k] * (1 - tx) + A[k + 1] * tx) * (1 - tz) + (A[k + AW] * (1 - tx) + A[k + AW + 1] * tx) * tz;
  const sd = bl(dOut) - bl(dIn);            // > 0 en tierra, < 0 en el agua (distancia con signo suavizada)
  const kk = (tz < 0.5 ? k : k + AW) + (tx < 0.5 ? 0 : 1);
  const id = nearId[kk] || nearId[k] || nearId[k + 1] || nearId[k + AW] || nearId[k + AW + 1];
  out.id = id; out.inside = sd < 0; out.level = id ? BODY[id].nivel : 0; out.dist = Math.abs(sd);
  return out;
}
export function bodyCellsAt(i, j) { return mask[j * AW + i]; }
export const WATER_GRID = { x0: AGUA.x0, z0: AGUA.z0, step: AS, nx: AW, nz: AH };

// ------------------------------------------------------------------ cobertura del suelo
// 0 sin dato · 1 bosque · 2 césped / vegetación baja · 3 suelo desnudo · 4 construido / pavimento · 6 nube (sin dato)
const cover = unrle(COBERTURA.rle, COBERTURA.nx * COBERTURA.nz);
export function coverAt(x, z) {
  const i = Math.floor((x - COBERTURA.x0) / COBERTURA.step), j = Math.floor((z - COBERTURA.z0) / COBERTURA.step);
  if (i < 0 || j < 0 || i >= COBERTURA.nx || j >= COBERTURA.nz) return 1;   // fuera del área: colinas boscosas
  const c = cover[j * COBERTURA.nx + i];
  return c === 6 || c === 0 ? 2 : c;
}
// fracción de bosque suavizada (3×3 celdas)
export function forestFrac(x, z) {
  let n = 0; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) n += coverAt(x + a * 10, z + b * 10) === 1 ? 1 : 0;
  return n / 9;
}

// ------------------------------------------------------------------ calles, estacionamientos y edificios
const dm = v => v / 10;
const polyOf = arr => { const p = []; for (let i = 0; i < arr.length; i += 2) p.push([dm(arr[i]), dm(arr[i + 1])]); return p; };
export const ROADS = CALLES.map(r => ({ cls: r[0], width: dm(r[1]), surf: r[2], bridge: r[3], pts: polyOf(r.slice(4)) }));
export const PARKINGS = ESTACIONAMIENTOS.map(p => polyOf(p));
export const BUILDINGS = EDIFICIOS.map(b => ({ roof: b[0], h: dm(b[1]), tank: b[2], pts: polyOf(b.slice(3)) }));
const bbox = pts => { let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity; for (const [x, z] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } return [x0, z0, x1, z1]; };
export function pointInPoly(x, z, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, zi] = pts[i], [xj, zj] = pts[j];
    if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) inside = !inside;
  }
  return inside;
}
for (const r of ROADS) r.box = bbox(r.pts);
for (const b of BUILDINGS) b.box = bbox(b.pts);
export const PARKING_INFO = PARKINGS.map(pts => ({ pts, box: bbox(pts) }));

// Rejilla espacial gruesa para consultas "¿cerca de una calle / edificio?" (vegetación, terreno)
const GC = 40, GX0 = -1700, GZ0 = -2500, GNX = 85, GNZ = 125;
const grid = Array.from({ length: GNX * GNZ }, () => []);
function addToGrid(item, box, m) {
  for (let j = Math.max(0, Math.floor((box[1] - m - GZ0) / GC)); j <= Math.min(GNZ - 1, Math.floor((box[3] + m - GZ0) / GC)); j++)
    for (let i = Math.max(0, Math.floor((box[0] - m - GX0) / GC)); i <= Math.min(GNX - 1, Math.floor((box[2] + m - GX0) / GC)); i++) grid[j * GNX + i].push(item);
}
for (const r of ROADS) addToGrid({ t: 'r', r }, r.box, 12);
for (const b of BUILDINGS) addToGrid({ t: 'b', b }, b.box, 6);
for (const p of PARKING_INFO) addToGrid({ t: 'p', p }, p.box, 6);
function segDist(x, z, a, b) { const vx = b[0] - a[0], vz = b[1] - a[1], L = vx * vx + vz * vz || 1, t = clamp(((x - a[0]) * vx + (z - a[1]) * vz) / L, 0, 1); return Math.hypot(x - a[0] - vx * t, z - a[1] - vz * t); }
// ¿Está (x,z) sobre una calle (con margen), un estacionamiento o un edificio de los datos?
export function siteBlocked(x, z, margin = 2) {
  const i = Math.floor((x - GX0) / GC), j = Math.floor((z - GZ0) / GC);
  if (i < 0 || j < 0 || i >= GNX || j >= GNZ) return false;
  for (const it of grid[j * GNX + i]) {
    if (it.t === 'r') { const r = it.r; for (let k = 0; k < r.pts.length - 1; k++) if (segDist(x, z, r.pts[k], r.pts[k + 1]) < r.width / 2 + margin) return true; }
    else if (it.t === 'b') { const b = it.b.box; if (x > b[0] - margin && x < b[2] + margin && z > b[1] - margin && z < b[3] + margin && pointInPoly(x, z, it.b.pts)) return true; }
    else { const b = it.p.box; if (x > b[0] - margin && x < b[2] + margin && z > b[1] - margin && z < b[3] + margin && pointInPoly(x, z, it.p.pts)) return true; }
  }
  return false;
}
// Estacionamiento que contiene el punto (para aplanar el terreno bajo él)
export function parkingAt(x, z) {
  const i = Math.floor((x - GX0) / GC), j = Math.floor((z - GZ0) / GC);
  if (i < 0 || j < 0 || i >= GNX || j >= GNZ) return null;
  for (const it of grid[j * GNX + i]) if (it.t === 'p') { const b = it.p.box; if (x >= b[0] && x <= b[2] && z >= b[1] && z <= b[3] && pointInPoly(x, z, it.p.pts)) return it.p; }
  return null;
}

// V4.3 · Vuelve a indexar una calle cuyos puntos cambiaron (prolongación de extremos sueltos en roads.js), para que la
// vegetación y las demás consultas «¿hay una calle aquí?» vean también el tramo añadido.
export function reindexRoad(r) { r.box = bbox(r.pts); addToGrid({ t: 'r', r }, r.box, 12); }

// V5.0 · Franjas de tierra artificiales dentro del agua (captura 05 del paquete V5.0): donde un polígono de agua de OSM
// queda partido por un puente o por una separación de cartografía, la máscara tenía una franja de tierra de 1-7 celdas
// (5-35 m) con agua del MISMO cuerpo a ambos lados; el terreno la levantaba como orilla y se veía verde atravesando el
// agua. Se rellenan esas franjas con el agua del cuerpo vecino, salvo bajo calles sin puente, edificios o en la zona de
// las esclusas (que tiene su propia geometría). Las islas y penínsulas anchas (> 35 m) no se tocan.
export const WATER_FILL = { celdas: 0, manchas: [] };
function fillNarrowGaps() {
  const G = 4, dirs = [[1, 0], [0, 1], [1, 1], [1, -1]], add = [];
  const at = (i, j) => (i < 0 || j < 0 || i >= AW || j >= AH) ? 0 : mask[j * AW + i];
  const blockedHere = (x, z) => {
    const gi = Math.floor((x - GX0) / GC), gj = Math.floor((z - GZ0) / GC);
    if (gi < 0 || gj < 0 || gi >= GNX || gj >= GNZ) return false;
    for (const it of grid[gj * GNX + gi]) {
      if (it.t === 'r') { const r = it.r; if (r.bridge) continue; for (let k = 0; k < r.pts.length - 1; k++) if (segDist(x, z, r.pts[k], r.pts[k + 1]) < r.width / 2 + 2.5) return true; }
      else if (it.t === 'b') { const b = it.b.box; if (x > b[0] && x < b[2] && z > b[1] && z < b[3] && pointInPoly(x, z, it.b.pts)) return true; }
    }
    return false;
  };
  for (let j = 0; j < AH; j++) for (let i = 0; i < AW; i++) {
    if (mask[j * AW + i]) continue;
    const x = AGUA.x0 + (i + 0.5) * AS, z = AGUA.z0 + (j + 0.5) * AS;
    if (inLockZone(x, z, 8)) continue;
    let fill = 0;
    for (const [di, dj] of dirs) {
      let a = 0, b = 0;
      for (let s = 1; s <= G && !a; s++) a = at(i + di * s, j + dj * s);
      for (let s = 1; s <= G && !b; s++) b = at(i - di * s, j - dj * s);
      if (a && a === b) { fill = a; break; }
    }
    if (fill && !blockedHere(x, z)) add.push([j * AW + i, fill, x, z]);
  }
  for (const [k, id] of add) mask[k] = id;
  WATER_FILL.celdas = add.length;
  for (const [, , x, z] of add) { const m = WATER_FILL.manchas.find(b => Math.hypot(b.x - x, b.z - z) < 60); if (m) m.n++; else if (WATER_FILL.manchas.length < 60) WATER_FILL.manchas.push({ x: Math.round(x), z: Math.round(z), n: 1 }); }
}
fillNarrowGaps();
// V5.0 · Lagunas cortadas por el borde de la región de datos: fuera de ella el relieve no tiene lecho y asomaba como
// una pared de tierra dentro del agua (diagnóstico, manchas en x = −1600). Se retiran las celdas a menos de 30 m del
// borde en las lagunas (id ≥ 4); el relieve forma allí una orilla natural. El lago, el canal de acceso y el mar siguen.
export const WATER_TRIM = { celdas: 0, salida_sur: 0 };
// V5.0 · Salida sur de Miraflores: el polígono de agua de OSM empieza ~30 m al sur del final de los muros y dejaba una
// franja de tierra entre las vías, junto al muro guía central (capturas 05 y 07; rutas O/E obstruidas en el
// diagnóstico). Se completa con agua del mar (id 3) cada columna cuya celda 60 m más al sur ya es mar.
// V5.0 · Diques entre cuerpos de agua de distinta cota (captura 05/07): cuando un cuerpo alto toca a uno bajo, el relieve
// formaba una pared vertical de tierra entre ambos. Se retira el agua del cuerpo bajo en una franja proporcional al
// desnivel (talud ~1:2 más 4 m de corona); el relieve de orilla forma entonces un dique con taludes.
(function dikes() {
  const R = 3, near = [], lv = id => BODY[id] ? BODY[id].nivel : 0;
  for (let j = 0; j < AH; j++) for (let i = 0; i < AW; i++) {
    const a = mask[j * AW + i]; if (!a || a === 9) continue;
    const x = AGUA.x0 + (i + 0.5) * AS, z = AGUA.z0 + (j + 0.5) * AS; if (inLockZone(x, z, 30)) continue;
    let lowId = 0;
    for (let dj = -R; dj <= R && !lowId; dj++) for (let di = -R; di <= R; di++) { const i2 = i + di, j2 = j + dj; if (i2 < 0 || j2 < 0 || i2 >= AW || j2 >= AH) continue; const b = mask[j2 * AW + i2]; if (b && b !== a && b !== 9 && lv(b) < lv(a) - 2) { lowId = b; break; } }
    if (lowId) near.push([i, j, lowId, lv(a) - lv(lowId)]);
  }
  for (const [i, j, low, dL] of near) {
    const r = Math.min(12, Math.ceil((dL * 2 + 4) / AS));
    for (let dj = -r; dj <= r; dj++) for (let di = -r; di <= r; di++) {
      if (di * di + dj * dj > r * r) continue;
      const i2 = i + di, j2 = j + dj; if (i2 < 0 || j2 < 0 || i2 >= AW || j2 >= AH) continue;
      const k = j2 * AW + i2; if (mask[k] === low) { mask[k] = 0; WATER_TRIM.diques = (WATER_TRIM.diques || 0) + 1; }
    }
  }
})();
(function fillLockExit() {
  const xE = landEdgeX(LOCK_ZONE.zS);
  for (let j = 0; j < AH; j++) for (let i = 0; i < AW; i++) {
    const x = AGUA.x0 + (i + 0.5) * AS, z = AGUA.z0 + (j + 0.5) * AS, k = j * AW + i;
    if (mask[k] || z < LOCK_ZONE.zS - 6 || z > LOCK_ZONE.zS + 70 || Math.abs(x) > xE) continue;
    const j2 = j + Math.round(60 / AS); if (j2 < AH && mask[j2 * AW + i] === 3) { mask[k] = 3; WATER_TRIM.salida_sur++; }
  }
})();
(function trimEdgeLagoons() {
  const E = 6;
  for (let j = 0; j < AH; j++) for (let i = 0; i < AW; i++) {
    const k = j * AW + i, id = mask[k];
    if (id >= 4 && id !== 9 && (i < E || j < E || i >= AW - E || j >= AH - E)) { mask[k] = 0; WATER_TRIM.celdas++; }
  }
})();
distances();

// ------------------------------------------------------------------ V5.0 · Sector Pacífico (de las esclusas a la bahía)
// Datos de herramientas/datos_pacifico.py: relieve de 25 m (con batimetría) y máscara de agua de 10 m derivada de la
// línea de costa de OpenStreetMap. Fuera de la región detallada (sitio.js) estas consultas sustituyen al relieve de 40 m
// y al «cauce analítico» de la V4.2, que terminaba en un tramo recto sobre el bosque (captura 07).
export const PAC = PAC_REG;
export function inPac(x, z) { return x >= PAC_REG.x0 && x <= PAC_REG.x1 && z >= PAC_REG.z0 && z <= PAC_REG.z1 && !(Math.abs(x) <= 1600 && z <= 2400); }
const pacH = new Int16Array(b64bytes(PAC_DEM.b64).buffer);
export function pacDemAt(x, z) {
  const fx = clamp((x - PAC_DEM.x0) / PAC_DEM.step, 0, PAC_DEM.nx - 1.001), fz = clamp((z - PAC_DEM.z0) / PAC_DEM.step, 0, PAC_DEM.nz - 1.001);
  const i = fx | 0, j = fz | 0, tx = fx - i, tz = fz - j, n = PAC_DEM.nx;
  const a = pacH[j * n + i], b = pacH[j * n + i + 1], c = pacH[(j + 1) * n + i], d = pacH[(j + 1) * n + i + 1];
  return ((a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz) / 10;
}
const PW = PAC_AGUA.nx, PH = PAC_AGUA.nz, PS = PAC_AGUA.step;
const pmask = (() => { const o = new Uint8Array(PW * PH), r = PAC_AGUA.rle; let k = 0; for (let i = 0; i < r.length; i += 2) { o.fill(r[i], k, k + r[i + 1]); k += r[i + 1]; } return o; })();
for (const [id, lvl] of Object.entries(PAC_AGUA.estanques)) BODY[+id] = { nombre: 'estanque', nivel: lvl };
const pIn = new Float32Array(PW * PH), pOut = new Float32Array(PW * PH), pNear = new Uint8Array(PW * PH);
(function pacDistances() {
  for (let k = 0; k < PW * PH; k++) { const b = pmask[k]; pIn[k] = b ? INF : 0; pOut[k] = b ? 0 : INF; pNear[k] = b; }
  const D1 = PS, D2 = PS * Math.SQRT2;
  const relax = (k, k2, w) => { if (pIn[k2] + w < pIn[k]) pIn[k] = pIn[k2] + w; if (pOut[k2] + w < pOut[k]) { pOut[k] = pOut[k2] + w; pNear[k] = pNear[k2]; } };
  for (let j = 0; j < PH; j++) for (let i = 0; i < PW; i++) { const k = j * PW + i; if (i > 0) relax(k, k - 1, D1); if (j > 0) { relax(k, k - PW, D1); if (i > 0) relax(k, k - PW - 1, D2); if (i < PW - 1) relax(k, k - PW + 1, D2); } }
  for (let j = PH - 1; j >= 0; j--) for (let i = PW - 1; i >= 0; i--) { const k = j * PW + i; if (i < PW - 1) relax(k, k + 1, D1); if (j < PH - 1) { relax(k, k + PW, D1); if (i < PW - 1) relax(k, k + PW + 1, D2); if (i > 0) relax(k, k + PW - 1, D2); } }
})();
function pacWaterAt(x, z, out) {
  const fi = clamp((x - PAC_AGUA.x0) / PS - 0.5, 0, PW - 1.001), fj = clamp((z - PAC_AGUA.z0) / PS - 0.5, 0, PH - 1.001);
  const i = fi | 0, j = fj | 0, tx = fi - i, tz = fj - j, k = j * PW + i;
  const bl = A => (A[k] * (1 - tx) + A[k + 1] * tx) * (1 - tz) + (A[k + PW] * (1 - tx) + A[k + PW + 1] * tx) * tz;
  const sd = bl(pOut) - bl(pIn), kk = (tz < 0.5 ? k : k + PW) + (tx < 0.5 ? 0 : 1);
  const id = pNear[kk] || pNear[k] || pNear[k + 1] || pNear[k + PW] || pNear[k + PW + 1];
  out.id = id; out.inside = sd < 0; out.level = id ? BODY[id].nivel : 0; out.dist = Math.abs(sd);
  return out;
}
export function pacCellsAt(i, j) { return pmask[j * PW + i]; }
export const PAC_WATER_GRID = { x0: PAC_AGUA.x0, z0: PAC_AGUA.z0, step: PS, nx: PW, nz: PH };
// Eje navegable: recorre la máscara hacia el sur desde (x, z) siguiendo el tramo de agua más cercano en cada fila
export function pacCenterline(x, z, zEnd, step = 100) {
  const out = [];
  for (let zz = z; zz <= zEnd; zz += step) {
    const j = Math.floor((zz - PAC_AGUA.z0) / PS); if (j < 0 || j >= PH) break;
    let best = null;
    for (let i = 0, a = -1; i <= PW; i++) {
      const w = i < PW && pmask[j * PW + i] === 3;
      if (w && a < 0) a = i;
      if (!w && a >= 0) { const x0 = PAC_AGUA.x0 + a * PS, x1 = PAC_AGUA.x0 + i * PS, c = (x0 + x1) / 2, d = x < x0 ? x0 - x : x > x1 ? x - x1 : 0; if (x1 - x0 > 120 && (!best || d < best.d)) best = { c, d, w: x1 - x0 }; a = -1; }
    }
    if (!best || best.d > 250) break;
    x = x + clamp(best.c - x, -0.6 * step, 0.6 * step); out.push([x, zz]);
  }
  return out;
}
// edificios del corredor del canal (Balboa, La Boca, Diablo, Corozal, Albrook): mismo formato que los de sitio.js
for (const b of PAC_EDIFICIOS) BUILDINGS.push({ roof: b[0], h: b[1], tank: 0, pts: (() => { const p = []; for (let i = 2; i < b.length; i += 2) p.push([b[i], b[i + 1]]); return p; })(), pac: true });
for (const b of BUILDINGS) if (!b.box) b.box = bbox(b.pts);
