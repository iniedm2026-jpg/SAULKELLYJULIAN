// V3 · Calles, caminos, vía férrea y estacionamientos trazados desde OpenStreetMap (© OpenStreetMap contributors, ODbL),
// convertidos al marco del juego por herramientas/datos_sitio.py. Anchos por categoría [EST]; superficie según la etiqueta OSM.
import * as THREE from 'three';
import { MeshBatch, ribbon, ribbonHQ } from './geom.js';
import { terrainAt } from './terrain.js';
import { toTN as cocoliTN, topAt as cocoliTop, CO as COCOLI, cocoliDeck, inCocoliCavity } from './cocoli.js';
import { mulberry32 } from '../core/noise.js';
import { ROADS as SITE_ROADS, PARKINGS, siteBlocked, inLockZone, waterAt, BUILDINGS, pointInPoly, reindexRoad } from './site.js';

// V5.0: sobre los sólidos de Cocolí la calle va por la cubierta de concreto (el terreno queda debajo)
export const groundH = (x, z) => { const t = terrainAt(x, z), d = cocoliDeck(x, z); return d !== null && d > t ? d : t; };
export const ROADS = SITE_ROADS;
export function nearRoad(x, z, margin = 3) { return siteBlocked(x, z, margin); }
// Explanadas pavimentadas del Centro de Visitantes e IMAX [EST: trazadas sobre la imagen satelital del 2025-06-30 y las
// fotos 110435 (pavimento entre el muro y el edificio) y aérea oficial 2023-05-30]
export const PLAZAS = [
  [[58.9, -118], [104, -118], [104, -60], [62, -60], [62, 40], [58.9, 40]],      // franja junto al muro y explanada norte (mirador)
  [[98, -22], [152, -22], [152, 12], [98, 12]],                                // entre el CVM y el IMAX (escalinata)
  [[143, -22], [158, -22], [158, 72], [143, 72]],                              // acceso este con carpas
];
export function inPlaza(x, z) { for (const p of PLAZAS) if (pointIn(x, z, p)) return true; return false; }

// Divide la polilínea en los tramos que quedan fuera de la zona de las esclusas (muros con su propio pavimento y vías)
// V4.3: también se recorta sobre el canal de las esclusas de Cocolí (la calle de servicio cruza sobre la cubierta de las
// compuertas rodantes, que se dibuja con ellas y se desliza al abrirse: la cinta de asfalto quedaba flotando sobre el agua)
const inCocoliChannel = (x, z) => { const [t, n] = cocoliTN(x, z), E = COCOLI.extent; return (t > E.t0 - 40 && t < E.t1 + 40 && Math.abs(n) < COCOLI.half + 2.5) || inCocoliCavity(x, z, 1.5); };   // V5.0: y sobre nichos y tinas
export function outsideLocks(pts) {
  const out = []; let cur = [];
  const dense = []; for (let i = 0; i < pts.length; i++) { dense.push(pts[i]); if (i < pts.length - 1) { const [ax, az] = pts[i], [bx, bz] = pts[i + 1], L = Math.hypot(bx - ax, bz - az), n = Math.floor(L / 2); if (inCocoliChannel(ax, az) || inCocoliChannel(bx, bz) || inCocoliChannel((ax + bx) / 2, (az + bz) / 2)) for (let k = 1; k < n; k++) dense.push([ax + (bx - ax) * k / n, az + (bz - az) * k / n]); } }
  pts = dense;
  for (let i = 0; i < pts.length; i++) {
    const [x, z] = pts[i];
    if (inLockZone(x, z, 1) || inCocoliChannel(x, z)) { if (cur.length > 1) out.push(cur); cur = []; }
    else cur.push(pts[i]);
  }
  if (cur.length > 1) out.push(cur);
  return out;
}
// Altura de un puente: interpolación lineal entre las cotas del terreno en sus extremos (sin seguir el cauce)
export function bridgeH(pts) {
  // V4.2: cruces sobre las compuertas rodantes de Cocolí, a la cota del coronamiento
  { const [t, n] = cocoliTN(...pts[0]), E = COCOLI.extent; if (t > E.t0 - 40 && t < E.t1 && n > E.n0 && n < E.n1) { const y = cocoliTop(t); return () => y + 0.1; } }
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const h0 = terrainAt(...pts[0]), h1 = terrainAt(...pts[pts.length - 1]), tot = L[L.length - 1] || 1;
  return (x, z) => {
    let best = 0, bd = 1e9;
    for (let i = 0; i < pts.length - 1; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1], vx = bx - ax, vz = bz - az, l2 = vx * vx + vz * vz || 1;
      const t = Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / l2)), d = Math.hypot(x - ax - vx * t, z - az - vz * t);
      if (d < bd) { bd = d; best = L[i] + t * Math.sqrt(l2); }
    }
    const s = best / tot;
    return Math.max(h0 + (h1 - h0) * s, terrainAt(x, z)) + 0.4;
  };
}

// V4.3 · Continuidad: los tramos de OpenStreetMap que terminan en el césped a menos de 25 m de otra calle, de una
// explanada o de un estacionamiento (o del borde pavimentado de las esclusas) se prolongan hasta ese elemento, sin
// cruzar agua, edificios ni muros; así no quedan «tramos sueltos» (captura 02). Los extremos sin nada cerca (accesos a
// casas, caminos que terminan de verdad) se dejan como están. Devuelve [{ road, end, to }] para el informe de pruebas.
export const ROAD_LINKS = [];
function linkDeadEnds() {
  if (ROAD_LINKS.done) return; ROAD_LINKS.done = true;
  const segs = [];
  SITE_ROADS.forEach((r, ri) => { if (r.cls !== 4 && !r.bridge) for (let i = 0; i < r.pts.length - 1; i++) segs.push([r.pts[i], r.pts[i + 1], ri]); });
  for (const pts of [...PARKINGS, ...PLAZAS]) for (let i = 0; i < pts.length; i++) segs.push([pts[i], pts[(i + 1) % pts.length], -1]);
  const closest = (x, z, a, b) => { const vx = b[0] - a[0], vz = b[1] - a[1], l2 = vx * vx + vz * vz || 1, t = Math.max(0, Math.min(1, ((x - a[0]) * vx + (z - a[1]) * vz) / l2)); return [a[0] + vx * t, a[1] + vz * t]; };
  const W = { id: 0, level: 0, inside: false, dist: 0 };
  const pathOk = (p, q) => {
    const n = Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 2);
    for (let k = 1; k < n; k++) {
      const x = p[0] + (q[0] - p[0]) * k / n, z = p[1] + (q[1] - p[1]) * k / n;
      if (inLockZone(x, z, -2)) return false;
      const w = waterAt(x, z, W); if (w.id && w.inside) return false;
      for (const b of BUILDINGS) if (x > b.box[0] && x < b.box[2] && z > b.box[1] && z < b.box[3] && pointInPoly(x, z, b.pts)) return false;
    }
    return true;
  };
  SITE_ROADS.forEach((r, ri) => {
    if (r.cls === 4 || r.bridge || r.pts.length < 2) return;
    for (const end of [0, 1]) {
      const p = end ? r.pts[r.pts.length - 1] : r.pts[0];
      if (Math.hypot(p[0], p[1]) > 2600 && Math.hypot(p[0] + 950, p[1] - 1455) > 1200) continue;
      // ¿ya conectado? (otro tramo pasa a menos de 1,5 m del extremo)
      let conn = false, best = null, bd = 25;
      for (const [a, b, rj] of segs) {
        if (rj === ri) continue;
        const c = closest(p[0], p[1], a, b), d = Math.hypot(c[0] - p[0], c[1] - p[1]);
        if (d < 1.5) { conn = true; break; }
        if (d < bd) { bd = d; best = c; }
      }
      if (conn) continue;
      if (inLockZone(p[0], p[1], 8)) continue;               // termina en la explanada pavimentada de las esclusas
      if (best && pathOk(p, best)) {
        if (end) r.pts.push(best); else r.pts.unshift(best);
        reindexRoad(r);
        ROAD_LINKS.push({ road: ri, end, from: p, to: best, d: +bd.toFixed(1) });
      }
    }
  });
}

export function buildRoads(materials) {
  linkDeadEnds();
  const asphalt = new MeshBatch(), marks = new MeshBatch(), walk = new MeshBatch(), dirt = new MeshBatch(), rail = new MeshBatch(), curb = new MeshBatch();
  // V4.3: faldón de borde (bordillo de concreto) que baja de la arista de la calzada hasta 0,35 m bajo el terreno: la
  // calzada queda integrada al suelo y nunca se ve como una tira apoyada sobre el césped ni deja huecos en los bordes
  const skirt = (rows, hf) => {
    for (const j of [0, rows[0].length - 1]) for (let i = 0; i < rows.length - 1; i++) {
      const a = rows[i][j], b = rows[i + 1][j], ya = Math.min(a[1] - 0.12, hf(a[0], a[2]) - 0.35), yb = Math.min(b[1] - 0.12, hf(b[0], b[2]) - 0.35);
      const dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz) || 1, nx = j === 0 ? dz / l : -dz / l, nz = j === 0 ? -dx / l : dx / l;
      if (j === 0) curb.quad([a[0], ya, a[2]], [b[0], yb, b[2]], [b[0], b[1] + 0.03, b[2]], [a[0], a[1] + 0.03, a[2]], [nx, 0, nz], [0, 0], [l, 0], [l, 0.4], [0, 0.4]);
      else curb.quad([b[0], yb, b[2]], [a[0], ya, a[2]], [a[0], a[1] + 0.03, a[2]], [b[0], b[1] + 0.03, b[2]], [nx, 0, nz], [0, 0], [l, 0], [l, 0.4], [0, 0.4]);
    }
  };
  const nearCore = pts => pts.some(([x, z]) => Math.hypot(x, z) < 1500 || Math.hypot(x + 950, z - 1455) < 1100);
  for (const r of SITE_ROADS) {
    for (const pts of outsideLocks(r.pts)) {
      const hf = r.bridge ? bridgeH(pts) : groundH;
      if (r.cls === 4) {                                    // ferrocarril: balasto + rieles
        ribbon(dirt, pts, 3.2, hf, 0.06, 4);
        for (const off of [-0.72, 0.72]) {
          const sh = pts.map((p, i) => { const q = pts[Math.min(i + 1, pts.length - 1)], o = pts[Math.max(i - 1, 0)]; const dx = q[0] - o[0], dz = q[1] - o[1], l = Math.hypot(dx, dz) || 1; return [p[0] - dz / l * off, p[1] + dx / l * off]; });
          ribbon(rail, sh, 0.12, hf, 0.2, 4);
        }
        continue;
      }
      const target = r.cls === 3 ? walk : r.surf === 2 ? dirt : r.surf === 1 ? walk : asphalt;
      const step = nearCore(pts) ? 2 : 4, strips = r.width >= 5 ? 4 : 2;
      const rows = ribbonHQ(target, pts, r.width, hf, r.cls === 3 ? 0.07 : 0.12, step, strips);
      if (rows && !r.bridge) skirt(rows, hf);
      // V4: la estructura de los puentes (tablero, pretiles, pilas) se construye en bridges.js
      if ((r.cls === 0 || r.cls === 1) && r.width >= 6 && r.surf === 0) {
        for (let i = 0; i < pts.length - 1; i++) {
          const [ax, az] = pts[i], [bx, bz] = pts[i + 1], len = Math.hypot(bx - ax, bz - az);
          for (let s = 0; s < len - 3; s += 9) ribbonHQ(marks, [[ax + (bx - ax) * s / len, az + (bz - az) * s / len], [ax + (bx - ax) * (s + 3) / len, az + (bz - az) * (s + 3) / len]], 0.15, hf, 0.2, 1.5, 1);
        }
      }
    }
  }
  // estacionamientos: losa plana a la cota media del terreno aplanado + autos en filas alineadas con el lado más largo
  const carSpots = [];
  const rnd = mulberry32(42);
  for (const pts of PARKINGS) {
    if (pts.length < 3) continue;
    const y = pts.reduce((s, p) => s + terrainAt(p[0], p[1]), 0) / pts.length + 0.12;
    const v2 = pts.map(p => new THREE.Vector2(p[0], p[1]));
    const tris = THREE.ShapeUtils.triangulateShape(v2, []);
    for (const [a, b, c] of tris) {
      const A = pts[a], B = pts[b], C = pts[c];
      const cr = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]);
      const [P, Q, R] = cr < 0 ? [A, B, C] : [A, C, B];
      asphalt.tri([P[0], y, P[1]], [Q[0], y, Q[1]], [R[0], y, R[1]], [0, 1, 0], [P[0], -P[1]], [Q[0], -Q[1]], [R[0], -R[1]]);
    }
    // eje principal
    let best = 0, ang = 0;
    for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l > best) { best = l; ang = Math.atan2(q[1] - p[1], q[0] - p[0]); } }
    const ux = Math.cos(ang), uz = Math.sin(ang), cx = pts.reduce((s, p) => s + p[0], 0) / pts.length, cz = pts.reduce((s, p) => s + p[1], 0) / pts.length;
    for (let a = -120; a <= 120; a += 2.7) for (let row = -60; row <= 60; row += 6.5) {
      const x = cx + ux * a - uz * row, z = cz + uz * a + ux * row;
      if (!pointIn(x, z, pts) || !pointIn(x + ux * 2.4, z + uz * 2.4, pts) || !pointIn(x - ux * 2.4, z - uz * 2.4, pts) || !pointIn(x - uz * 2.6, z + ux * 2.6, pts) || !pointIn(x + uz * 2.6, z - ux * 2.6, pts)) continue;
      // líneas de los puestos
      const lx = x + ux * 1.35, lz = z + uz * 1.35, dx = -uz * 2.4, dz = ux * 2.4;
      marks.quad([lx - dx - ux * 0.06, y + 0.03, lz - dz - uz * 0.06], [lx + dx - ux * 0.06, y + 0.03, lz + dz - uz * 0.06], [lx + dx + ux * 0.06, y + 0.03, lz + dz + uz * 0.06], [lx - dx + ux * 0.06, y + 0.03, lz - dz + uz * 0.06], [0, 1, 0], [0, 0], [1, 0], [1, 1], [0, 1]);
      if (rnd() < 0.62) carSpots.push([x, y, z, ang + Math.PI / 2 + (rnd() < 0.5 ? 0 : Math.PI) + (rnd() - 0.5) * 0.06]);
    }
  }
  // explanadas pavimentadas (losas planas a la cota del terreno aplanado)
  for (const pts of PLAZAS) {
    const y = pts.reduce((s, p) => s + terrainAt(p[0], p[1]), 0) / pts.length + 0.06;
    const tris = THREE.ShapeUtils.triangulateShape(pts.map(p => new THREE.Vector2(p[0], p[1])), []);
    for (const [a, b, c] of tris) {
      const A = pts[a], B = pts[b], C = pts[c], cr = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]);
      const [P, Q, R] = cr < 0 ? [A, B, C] : [A, C, B];
      walk.tri([P[0], y, P[1]], [Q[0], y, Q[1]], [R[0], y, R[1]], [0, 1, 0], [P[0], -P[1]], [Q[0], -Q[1]], [R[0], -R[1]]);
    }
  }
  const out = [];
  if (!materials.curb) materials.curb = new THREE.MeshStandardMaterial({ color: 0x9b9a93, roughness: 0.95 });
  for (const [b, mat, name] of [[curb, materials.curb, 'bordillos'], [asphalt, materials.asphalt, 'carreteras'], [marks, materials.marking, 'señalización'], [walk, materials.sidewalk, 'caminos'], [dirt, materials.dirtRoad, 'caminos de tierra'], [rail, materials.steelDark, 'rieles']]) {
    if (!b.pos.length) continue;
    const m = new THREE.Mesh(b.build(), mat); m.name = name; m.receiveShadow = true; m.castShadow = false;
    m.matrixAutoUpdate = false; m.updateMatrix(); out.push(m);
  }
  out.push(buildCars(carSpots));
  return out;
}
function pointIn(x, z, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [xi, zi] = pts[i], [xj, zj] = pts[j]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) inside = !inside; }
  return inside;
}

function buildCars(spots) {
  const rnd = mulberry32(7);
  const body = new THREE.BoxGeometry(4.4, 0.75, 1.8); body.translate(0, 0.65, 0);
  const cab = new THREE.BoxGeometry(2.4, 0.6, 1.6); cab.translate(-0.2, 1.3, 0);
  const g = new MeshBatch(); g.geometry(body, new THREE.Matrix4()); g.geometry(cab, new THREE.Matrix4());
  const geo = g.build();
  const mesh = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ roughness: 0.35, metalness: 0.6 }), Math.max(1, spots.length));
  const cols = [0xe8e8e8, 0x1a1a1a, 0x9a9da0, 0x7a1414, 0x1e3e6e, 0xd0d0d0, 0x5a5f63, 0xb59a6a, 0xf2f2f2, 0x2b2b2b];
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), c = new THREE.Color();
  spots.forEach(([x, y, z, a], k) => {
    q.setFromAxisAngle(up, -a + Math.PI / 2);
    m.compose(v.set(x, y, z), q, one); mesh.setMatrixAt(k, m); mesh.setColorAt(k, c.setHex(cols[(rnd() * cols.length) | 0]));
  });
  mesh.count = spots.length; mesh.castShadow = true; mesh.receiveShadow = true; mesh.name = 'autos';
  return mesh;
}
