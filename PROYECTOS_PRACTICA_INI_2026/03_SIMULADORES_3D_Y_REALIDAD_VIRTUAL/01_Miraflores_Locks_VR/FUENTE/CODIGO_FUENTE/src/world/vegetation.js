// Vegetación tropical instanciada: árboles de copa ancha (bosque húmedo), palmas, arbustos y árboles con flor.
// Dos anillos de detalle: cercano (geometría completa, proyecta sombras) y lejano (geometría ligera).
import * as THREE from 'three';
import { mulberry32, fbm, smoothstep } from '../core/noise.js';
import { terrainAt, freeWaterLevel, SPILL } from './terrain.js';
import { coverAt, siteBlocked, inLockZone, lockDist, waterAt } from './site.js';
import { MeshBatch } from './geom.js';
import { nearBridge } from './bridges.js';
import { toTN as cocoliTN, CO as COCOLI } from './cocoli.js';
import { POI, Z } from '../core/config.js';

function canopyGeometry(seed, detail, nBlobs = 0) {
  const rnd = mulberry32(seed);
  const b = new MeshBatch();
  const blobs = nBlobs || (detail ? 3 + (rnd() * 2 | 0) : 1);
  for (let i = 0; i < blobs; i++) {
    const r = 0.45 + rnd() * 0.3;
    const g = new THREE.IcosahedronGeometry(r, detail ? 1 : 0);
    // deformación orgánica
    const p = g.attributes.position;
    for (let k = 0; k < p.count; k++) {
      const x = p.getX(k), y = p.getY(k), z = p.getZ(k);
      const n = 1 + (fbm(x * 3 + seed, z * 3 + y * 2, 2, seed) - 0.5) * 0.5;
      p.setXYZ(k, x * n, y * n * 0.78, z * n);
    }
    g.computeVertexNormals();
    const a = rnd() * Math.PI * 2, d = i === 0 ? 0 : 0.35 + rnd() * 0.25;
    const m = new THREE.Matrix4().makeTranslation(Math.cos(a) * d, (rnd() - 0.3) * 0.3, Math.sin(a) * d);
    b.geometry(g, m);
  }
  const geo = b.build();
  // UV esféricas para la textura de follaje + oscurecer la base (oclusión aproximada)
  const pos = geo.attributes.position, uv = geo.attributes.uv, col = new Float32Array(pos.count * 3);
  for (let k = 0; k < pos.count; k++) {
    const x = pos.getX(k), y = pos.getY(k), z = pos.getZ(k);
    uv.setXY(k, Math.atan2(z, x) * 1.2, y * 1.5);
    const ao = 0.55 + 0.45 * smoothstep(-0.5, 0.5, y);
    col[k * 3] = ao; col[k * 3 + 1] = ao; col[k * 3 + 2] = ao;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return geo;
}

// V3: copa de tarjetas de follaje (racimos con transparencia) para los árboles cercanos: silueta irregular y luz suave.
// Las normales apuntan hacia fuera desde el centro de la copa (sombreado redondeado, sin caras planas visibles).
function canopyCards(seed) {
  const rnd = mulberry32(seed), b = new MeshBatch();
  const rx = 0.56, ry = 0.36, n = 30 + (rnd() * 10 | 0);
  const lumps = [[0, 0, 0]]; for (let i = 0; i < 3; i++) { const a = rnd() * 6.283; lumps.push([Math.cos(a) * 0.28, (rnd() - 0.4) * 0.15, Math.sin(a) * 0.28]); }
  const v = new THREE.Vector3(), t1 = new THREE.Vector3(), t2 = new THREE.Vector3(), nn = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < n; i++) {
    const L = lumps[i % lumps.length];
    let x, y, z; do { x = rnd() * 2 - 1; y = rnd() * 2 - 1; z = rnd() * 2 - 1; } while (x * x + y * y + z * z > 1);
    const c = v.set(L[0] + x * rx * 0.62, L[1] + y * ry * 0.7, L[2] + z * rx * 0.62);
    nn.set(rnd() - 0.5, rnd() * 0.9 + 0.1, rnd() - 0.5).normalize();        // orientación de la tarjeta, más bien horizontal
    t1.crossVectors(nn, Math.abs(nn.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : up).normalize(); t2.crossVectors(nn, t1).normalize();
    const s = 0.24 + rnd() * 0.14;
    const out = c.clone().multiply(new THREE.Vector3(1, 1.6, 1)).add(new THREE.Vector3(0, 0.25, 0)).normalize();
    const P = k => { const a = [[-1, -1], [1, -1], [1, 1], [-1, 1]][k]; return [c.x + (t1.x * a[0] + t2.x * a[1]) * s, c.y + (t1.y * a[0] + t2.y * a[1]) * s, c.z + (t1.z * a[0] + t2.z * a[1]) * s]; };
    b.quad(P(0), P(1), P(2), P(3), [out.x, out.y, out.z], [0, 0], [1, 0], [1, 1], [0, 1]);
  }
  const geo = b.build();
  const pos = geo.attributes.position, col = new Float32Array(pos.count * 3);
  for (let k = 0; k < pos.count; k++) { const ao = 0.5 + 0.5 * smoothstep(-0.3, 0.35, pos.getY(k)); col[k * 3] = col[k * 3 + 1] = col[k * 3 + 2] = ao; }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return geo;
}

function palmGeometry(seed) {
  const rnd = mulberry32(seed);
  const trunk = new MeshBatch(), fronds = new MeshBatch();
  const H = 1; // altura normalizada
  const segs = 6; let x = 0, z = 0; const lean = (rnd() - 0.5) * 0.12, leanZ = (rnd() - 0.5) * 0.12;
  for (let i = 0; i < segs; i++) {
    const y0 = i / segs * H, y1 = (i + 1) / segs * H;
    const g = new THREE.CylinderGeometry(0.018, 0.024, (y1 - y0) * 1.01, 7, 1, true);
    const nx = x + lean * (2 * i + 1) / segs * 0.5, nz = z + leanZ * (2 * i + 1) / segs * 0.5;
    trunk.geometry(g, new THREE.Matrix4().makeTranslation(nx, (y0 + y1) / 2, nz));
  }
  const top = new THREE.Vector3(lean * 0.5, H, leanZ * 0.5);
  const N = 11;
  for (let i = 0; i < N; i++) {
    const a = i / N * Math.PI * 2 + rnd() * 0.3, len = 0.42 + rnd() * 0.12, droop = 0.25 + rnd() * 0.2;
    // hoja curvada: tira de 4 segmentos
    const pts = [];
    for (let k = 0; k <= 4; k++) { const t = k / 4; pts.push(new THREE.Vector3(Math.cos(a) * len * t, Math.sin(t * Math.PI * 0.7) * 0.1 - droop * t * t, Math.sin(a) * len * t).add(top)); }
    const side = new THREE.Vector3(-Math.sin(a), 0, Math.cos(a)).multiplyScalar(0.09);
    for (let k = 0; k < 4; k++) {
      const p0 = pts[k], p1 = pts[k + 1];
      const A = p0.clone().sub(side), Bv = p0.clone().add(side), C = p1.clone().add(side), D = p1.clone().sub(side);
      fronds.quad(A.toArray(), Bv.toArray(), C.toArray(), D.toArray(), [0, 1, 0], [0, k / 4], [1, k / 4], [1, (k + 1) / 4], [0, (k + 1) / 4]);
    }
  }
  return { trunk: trunk.build(), fronds: fronds.build() };
}

export function buildVegetation(materials, quality, col) {
  const group = new THREE.Group(); group.name = 'vegetación';
  const density = quality.treeDensity ?? 1;
  const rnd = mulberry32(2024);
  const near = [], far = [], palms = [], shrubs = [];
  const R_NEAR = 900, R_MAX = 4300;
  // V3: distribución según la cobertura real del suelo (bosque, césped, suelo desnudo, construido) y lejos de calles,
  // edificios, estacionamientos, agua, muros y explanadas del Centro de Visitantes.
  const segD = (x, z, a, b) => { const vx = b[0] - a[0], vz = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * vx + (z - a[1]) * vz) / (vx * vx + vz * vz))); return Math.hypot(x - a[0] - vx * t, z - a[1] - vz * t); };
  const VC = { x0: 52, x1: 178, z0: -172, z1: 88 };
  const inVC = (x, z, m = 0) => x > VC.x0 - m && x < VC.x1 + m && z > VC.z0 - m && z < VC.z1 + m;
  const blocked = (x, z) => {
    if (inLockZone(x, z, 10)) return true;
    if (inVC(x, z, 4)) return true;
    if (segD(x, z, SPILL.a, SPILL.b) < 45) return true;
    if (nearBridge(x, z, 3)) return true;                 // V4: puentes y viaducto
    { const [t, n] = cocoliTN(x, z), E = COCOLI.extent; if (t > E.t0 - 20 && t < E.t1 + 20 && n > E.n0 - 15 && n < E.n1 + 15) return true; if (t >= E.t1 && t < COCOLI.southChannel.t1 + 60 && Math.abs(n) < COCOLI.southChannel.hw + 25) return true; }   // V4.2: recinto de Cocolí (V4.3: y su canal sur)
    if (siteBlocked(x, z, 3)) return true;
    return false;
  };
  const W = { id: 0, level: 0, inside: false, dist: 0 };
  const okGround = (x, z) => {
    const h = terrainAt(x, z);
    if (h < freeWaterLevel(x, z) + 0.8) return null;
    const dx = terrainAt(x + 3, z) - terrainAt(x - 3, z), dz = terrainAt(x, z + 3) - terrainAt(x, z - 3);
    if (Math.hypot(dx, dz) / 6 > 0.85) return null;
    return h;
  };
  // V4.3: pie de tronco en el punto más bajo del suelo bajo el tronco (centro y cuatro puntos a 0,7 m) menos 0,15 m
  const baseY = (x, z, h, r = 0.7) => Math.min(h, terrainAt(x + r, z), terrainAt(x - r, z), terrainAt(x, z + r), terrainAt(x, z - r)) - 0.15;
  const PROB = { 1: 0.92, 2: 0.05, 3: 0.012, 4: 0.03, 5: 0.01, 7: 0.008 };
  // bosque: muestreo con rejilla perturbada; manglar (más bajo y oscuro) junto al agua al nivel del mar
  const place = (cell, rMin, rMax, list, prob) => {
    for (let gx = -rMax; gx < rMax; gx += cell) for (let gz = -rMax; gz < rMax; gz += cell) {
      const x = gx + rnd() * cell, z = gz + rnd() * cell, r = Math.hypot(x, z);
      if (r < rMin || r > rMax) continue;
      const c = coverAt(x, z);
      if (rnd() > (PROB[c] ?? 0.5) * prob * density) continue;
      if (blocked(x, z)) continue;
      const h = okGround(x, z); if (h === null) continue;
      const w = waterAt(x, z, W);
      const mangrove = w.id === 3 && !w.inside && w.dist < 70 && h < 4.5;
      list.push([x, baseY(x, z, h), z, rnd(), mangrove ? 0.5 : 1]);
    }
  };
  place(12, 0, R_NEAR, near, 1.0);
  place(24, R_NEAR - 60, R_MAX, far, 1.0);
  // árboles y palmas aislados en el césped cercano a las esclusas (densidad baja, como en la imagen satelital)
  for (let k = 0, placed = 0; k < 6000 && placed < 160 * density + 20; k++) {
    const x = (rnd() - 0.5) * 900, z = -700 + rnd() * 1500;
    if (coverAt(x, z) !== 2 || lockDist(x, z) < 14 || blocked(x, z)) continue;
    const y = okGround(x, z); if (y === null) continue;
    const r = rnd();
    if (r < 0.35) palms.push([x, baseY(x, z, y, 0.3), z, rnd()]); else near.push([x, baseY(x, z, y), z, r * 0.55, 0.8]);
    if (col) col.addBox(x - 0.45, y, z - 0.45, x + 0.45, y + 5, z + 0.45, 'árbol', false);
    placed++;
  }
  // palmas ornamentales en los bordes de la explanada del Centro de Visitantes e IMAX [EST según la foto aérea de 2023]
  for (const [x, z] of [[150, -6], [156, 8], [154, 52], [158, 66], [144, 84], [112, 84], [60, -120], [60, -140], [168, -150], [168, -120], [168, -90]]) {
    const y = terrainAt(x, z);
    if (y < freeWaterLevel(x, z) + 0.5 || siteBlocked(x, z, 1)) continue;
    { const px = x + (rnd() - 0.5) * 2, pz = z + (rnd() - 0.5) * 2; palms.push([px, baseY(px, pz, terrainAt(px, pz), 0.3), pz, rnd()]); }
  }
  // palmas silvestres y arbustos en bordes de bosque
  for (let i = 0; i < 2600 * density; i++) {
    const a = rnd() * Math.PI * 2, r = 120 + rnd() * 1700, x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (blocked(x, z)) continue;
    const c = coverAt(x, z); if (c === 3 || c === 4 || c === 5 || c === 7) continue;
    const h = okGround(x, z); if (h === null) continue;
    if (rnd() < 0.2) palms.push([x, baseY(x, z, h, 0.3), z, rnd()]); else shrubs.push([x, h, z, rnd()]);
  }

  // V4.3 · NIVEL DE DETALLE QUE SIGUE A LA CÁMARA. Hasta la V4.2 los árboles cercanos (copa de tarjetas de follaje) y los
  // lejanos (un solo bloque facetado, sin sombra) eran dos anillos FIJOS alrededor del centro de las esclusas: al caminar
  // o volar a más de ~900 m del centro, los árboles «lejanos» quedaban junto al jugador y su copa facetada oscura parecía
  // una roca clavada en un tronco (captura 10). Ahora todos los árboles forman una sola lista y se reparten entre la malla
  // detallada y la ligera según la distancia a la cámara (se recalcula al alejarse la cámara más de 220 m del último
  // reparto). Además el pie del tronco se apoya en el punto más bajo del suelo bajo él (sin troncos flotando en laderas).
  const trees = near.concat(far);
  const greens = [[0.30, 0.42, 0.16], [0.22, 0.36, 0.12], [0.36, 0.46, 0.18], [0.18, 0.30, 0.10], [0.40, 0.48, 0.20], [0.27, 0.40, 0.17]];
  // V4.3: floración tropical verosímil (guayacán amarillo, flamboyán rojo-anaranjado, roble de sabana rosado intenso).
  // Se retiró el violeta grisáceo: sobre el núcleo oscuro de la copa parecía una roca gris en lo alto de un tronco.
  const flowers = [[0.85, 0.62, 0.10], [0.82, 0.30, 0.10], [0.86, 0.44, 0.60]];
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), s3 = new THREE.Vector3(), p3 = new THREE.Vector3(), c = new THREE.Color();
  const yAxis = new THREE.Vector3(0, 1, 0);
  const treeShape = t => {
    const [x, y, z, r, sc = 1] = t, H = (11 + r * 17) * sc, W = H * (0.26 + 0.16 * ((r * 7.3) % 1));
    const flower = ((r * 97.1) % 1) < 0.035;
    const g0 = greens[((r * 31.3) * greens.length | 0) % greens.length], g = flower ? flowers[((r * 13.7) * flowers.length | 0) % flowers.length] : g0;
    return { x, y, z, r, H, W, g, g0 };
  };
  const shapes = trees.map(treeShape);
  const byVar = [[], [], []]; shapes.forEach((s, i) => byVar[i % 3].push(s));
  const useCards = !!materials.foliageCards;
  const NEAR_R = R_NEAR, NEAR_CAP = byVar.map(v => Math.min(v.length, 16000));
  const mk = (geo, mat, cap, shadow, name) => { const m = new THREE.InstancedMesh(geo, mat, Math.max(1, cap)); m.castShadow = shadow; m.receiveShadow = true; m.frustumCulled = false; m.name = name; m.count = 0; group.add(m); return m; };
  const nearGeos = useCards ? [canopyCards(11), canopyCards(23), canopyCards(37)] : [canopyGeometry(11, true), canopyGeometry(23, true), canopyGeometry(37, true)];
  const coreGeos = useCards ? [11, 23, 37].map(k => { const g = canopyGeometry(k, true); g.scale(0.78, 0.8, 0.78); return g; }) : null;
  // copa lejana: un bloque (como en la V4.2); con el reparto por distancia a la cámara siempre está a más de 900 m
  const farGeos = [canopyGeometry(11, false), canopyGeometry(23, false), canopyGeometry(37, false)];
  const nearM = byVar.map((v, k) => mk(nearGeos[k], useCards ? materials.foliageCards : materials.foliage, NEAR_CAP[k], true, 'árboles cercanos'));
  const coreM = coreGeos ? byVar.map((v, k) => mk(coreGeos[k], materials.foliage, NEAR_CAP[k], true, 'árboles cercanos:núcleo')) : null;
  const farM = byVar.map((v, k) => mk(farGeos[k], materials.foliage, v.length, false, 'árboles lejanos'));
  const trunkNear = new THREE.CylinderGeometry(0.035, 0.07, 1, 7, 1, true); trunkNear.translate(0, 0.5, 0);
  const trunkFar = new THREE.CylinderGeometry(0.035, 0.07, 1, 4, 1, true); trunkFar.translate(0, 0.5, 0);
  const tNear = mk(trunkNear, materials.trunk, NEAR_CAP.reduce((a, b) => a + b, 0), true, 'árboles cercanos:troncos');
  const tFar = mk(trunkFar, materials.trunk, shapes.length, false, 'árboles lejanos:troncos');
  const lodState = { cx: 1e9, cz: 1e9, t: -1e9, nNear: 0, nFar: 0, moved: 0 };
  // V4.3 · reparto INCREMENTAL: cada árbol ocupa un hueco en la malla cercana o en la lejana (y otro en la de troncos
  // correspondiente); al moverse la cámara sólo se trasladan los árboles que cambian de anillo (intercambio con el último
  // hueco), unos cientos por reparto en lugar de reescribir las ~60 000 instancias (evita tirones de >100 ms).
  const nearL = byVar.map(() => []), farL = byVar.map(() => []), tNearL = [], tFarL = [];
  const writeCanopy = (k, near, slot, s) => {
    q.setFromAxisAngle(yAxis, s.r * 6.283);
    const Wd = near ? s.W : s.W * 1.75;
    m4.compose(p3.set(s.x, s.y + s.H * 0.72, s.z), q, s3.set(Wd, s.H * 0.5, Wd)); c.setRGB(s.g[0], s.g[1], s.g[2]);
    if (near) { nearM[k].setMatrixAt(slot, m4); nearM[k].setColorAt(slot, c); if (coreM) { coreM[k].setMatrixAt(slot, m4); coreM[k].setColorAt(slot, c.setRGB(s.g0[0] * 0.72, s.g0[1] * 0.72, s.g0[2] * 0.72)); } }
    else { farM[k].setMatrixAt(slot, m4); farM[k].setColorAt(slot, c); }
  };
  const writeTrunk = (near, slot, s) => { q.setFromAxisAngle(yAxis, s.r * 6.283); m4.compose(p3.set(s.x, s.y, s.z), q, s3.set(s.H * 0.45, s.H * 0.78, s.H * 0.45)); (near ? tNear : tFar).setMatrixAt(slot, m4); };
  const putTree = (s, near) => {         // añade el árbol al final de su malla
    const k = s.k, L = near ? nearL[k] : farL[k], T = near ? tNearL : tFarL;
    s.near = near; s.slot = L.length; L.push(s); writeCanopy(k, near, s.slot, s);
    s.tslot = T.length; T.push(s); writeTrunk(near, s.tslot, s);
  };
  const remove = s => {                  // quita el árbol de su malla trasladando el último a su hueco
    const k = s.k, L = s.near ? nearL[k] : farL[k], T = s.near ? tNearL : tFarL;
    const last = L.pop(); if (last !== s) { L[s.slot] = last; last.slot = s.slot; writeCanopy(k, s.near, last.slot, last); }
    const lt = T.pop(); if (lt !== s) { T[s.tslot] = lt; lt.tslot = s.tslot; writeTrunk(s.near, lt.tslot, lt); }
  };
  const flush = () => {
    let total = 0;
    byVar.forEach((_, k) => { nearM[k].count = nearL[k].length; farM[k].count = farL[k].length; if (coreM) coreM[k].count = nearL[k].length; total += nearL[k].length;
      for (const m of [nearM[k], farM[k], coreM?.[k]]) if (m) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; } });
    tNear.count = tNearL.length; tFar.count = tFarL.length; tNear.instanceMatrix.needsUpdate = tFar.instanceMatrix.needsUpdate = true;
    lodState.nNear = total; lodState.nFar = shapes.length - total;
  };
  byVar.forEach((list, k) => list.forEach(s => { s.k = k; }));
  const assign = (cx, cz) => {
    const R2 = NEAR_R * NEAR_R; let moved = 0;
    for (const s of shapes) {
      const want = (s.x - cx) ** 2 + (s.z - cz) ** 2 < R2;
      if (s.near === undefined) { putTree(s, want && nearL[s.k].length < NEAR_CAP[s.k]); continue; }
      if (want === s.near) continue;
      if (want && nearL[s.k].length >= NEAR_CAP[s.k]) continue;
      remove(s); putTree(s, want); moved++;
    }
    flush(); lodState.cx = cx; lodState.cz = cz; lodState.moved = moved;
  };
  assign(0, 0);
  group.userData.lod = {
    state: lodState,
    // llamar cada cuadro con la posición de la cámara: sólo reparte si la cámara se alejó y pasó al menos 0,8 s
    update(cam, now) { if (now - lodState.t < 0.8) return false; if ((cam.x - lodState.cx) ** 2 + (cam.z - lodState.cz) ** 2 < 220 * 220) return false; lodState.t = now; assign(cam.x, cam.z); return true; },
    force(x, z) { assign(x, z); },
  };
  // colisión de los troncos (cilindro aproximado por una caja de 0,9 m) en toda el área caminable
  if (col) for (const s of shapes) if (Math.hypot(s.x, s.z + 200) < 3300 && s.H > 9) { const rr = Math.min(0.55, s.H * 0.45 * 0.07); col.addBox(s.x - rr, s.y, s.z - rr, s.x + rr, s.y + s.H * 0.6, s.z + rr, 'árbol', false); }
  // índice espacial de troncos para las reglas de los demás objetos (rocas, etc.)
  const TCELL = 8, tgrid = new Map(), tkey = (i, j) => i * 100003 + j;
  for (const s of shapes) { const k = tkey(Math.floor(s.x / TCELL), Math.floor(s.z / TCELL)); let a = tgrid.get(k); if (!a) tgrid.set(k, a = []); a.push(s); }
  const nearTree = (x, z, d) => { const i0 = Math.floor((x - d) / TCELL), i1 = Math.floor((x + d) / TCELL), j0 = Math.floor((z - d) / TCELL), j1 = Math.floor((z + d) / TCELL); for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) for (const s of tgrid.get(tkey(i, j)) || []) if (Math.hypot(s.x - x, s.z - z) < d + s.W * 0.12) return s; return null; };


  if (palms.length) {
    const pg = palmGeometry(5);
    const pt = new THREE.InstancedMesh(pg.trunk, materials.palmTrunk, palms.length);
    const pf = new THREE.InstancedMesh(pg.fronds, materials.frond, palms.length);
    palms.forEach(([x, y, z, r], i) => {
      const H = 8 + r * 9;
      q.setFromAxisAngle(yAxis, r * 6.283);
      m4.compose(p3.set(x, y - 0.05, z), q, s3.set(H, H, H)); pt.setMatrixAt(i, m4); pf.setMatrixAt(i, m4);
      if (col && Math.abs(x) < 600 && z > -600 && z < 900) col.addBox(x - 0.25, y, z - 0.25, x + 0.25, y + 4, z + 0.25, 'palma', false);
    });
    for (const m of [pt, pf]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; group.add(m); }
    pt.name = 'palmas'; pf.name = 'palmas:hojas';
  }
  if (shrubs.length) {
    const sg = canopyGeometry(77, true);
    const sm = new THREE.InstancedMesh(sg, materials.foliage, shrubs.length);
    shrubs.forEach(([x, y, z, r], i) => {
      const S = 1.8 + r * 3.2;
      q.setFromAxisAngle(yAxis, r * 6.283);
      m4.compose(p3.set(x, y + S * 0.3, z), q, s3.set(S * 1.3, S * 0.8, S * 1.3)); sm.setMatrixAt(i, m4);
      const g = greens[(r * 5 | 0) % greens.length]; c.setRGB(g[0] * 0.9, g[1] * 0.95, g[2]); sm.setColorAt(i, c);
    });
    sm.castShadow = true; sm.receiveShadow = true; sm.frustumCulled = false; sm.name = 'arbustos';
    group.add(sm);
  }

  // V4.3 · ROCAS con reglas de distribución (en la V4.2 no había rocas: el «objeto» de la captura 10 era un árbol lejano).
  // Reglas: sólo en bosque, césped o suelo desnudo; nunca sobre calles, estacionamientos, edificios, esclusas, agua o
  // puentes; nunca a menos de 2 m de la copa proyectada de un árbol ni de otra roca; pendiente del apoyo ≤ ~24°; apoyo en
  // el punto más bajo del contorno y semienterradas un 28 % de su radio (ninguna flota). Las grandes tienen colisión.
  const rocks = [], rr = mulberry32(77);
  for (let k = 0; k < 30000 && rocks.length < 300 * density + 40; k++) {
    const a = rr() * Math.PI * 2, d = 90 + Math.sqrt(rr()) * 1500, x = Math.cos(a) * d, z = Math.sin(a) * d - 100;
    const cv = coverAt(x, z); if (cv !== 1 && cv !== 2 && cv !== 3) continue;
    const S = 0.45 + Math.pow(rr(), 2.4) * 2.1;
    if (blocked(x, z) || siteBlocked(x, z, 2 + S) || lockDist(x, z) < 25) continue;
    if (nearTree(x, z, S + 2.0)) continue;
    if (rocks.some(o => Math.hypot(o[0] - x, o[2] - z) < o[3] + S + 1.5)) continue;
    let hmin = Infinity, hmax = -Infinity;
    for (let i = 0; i < 8; i++) { const b2 = i / 8 * 6.283, h = terrainAt(x + Math.cos(b2) * S, z + Math.sin(b2) * S); hmin = Math.min(hmin, h); hmax = Math.max(hmax, h); }
    if ((hmax - hmin) / (2 * S) > 0.45 || hmin < freeWaterLevel(x, z) + 0.6) continue;
    rocks.push([x, hmin - S * 0.28, z, S, rr()]);
  }
  if (rocks.length) {
    const rockGeo = seed => {
      const g = new THREE.IcosahedronGeometry(1, 2), p = g.attributes.position;
      for (let k = 0; k < p.count; k++) { const x = p.getX(k), y = p.getY(k), z = p.getZ(k), n = 0.78 + 0.42 * fbm(x * 1.6 + seed, z * 1.6 + y * 1.3, 3, seed); p.setXYZ(k, x * n, y * n * (y < 0 ? 0.7 : 1), z * n); }
      g.computeVertexNormals(); return g;
    };
    const rm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.96, metalness: 0, map: materials.wall?.map || null });
    const per = [[], [], []]; rocks.forEach((r, i) => per[i % 3].push(r));
    per.forEach((arr, v) => {
      const mesh = new THREE.InstancedMesh(rockGeo(5 + v * 13), rm, arr.length);
      arr.forEach(([x, y, z, S, r], i) => {
        q.setFromEuler(new THREE.Euler((r - 0.5) * 0.3, r * 6.283, (r * 3.7 % 1 - 0.5) * 0.3));
        m4.compose(p3.set(x, y, z), q, s3.set(S, S * (0.62 + 0.2 * r), S * (0.8 + 0.25 * ((r * 5.1) % 1)))); mesh.setMatrixAt(i, m4);
        const t = 0.42 + 0.14 * ((r * 9.7) % 1); c.setRGB(t * 1.02, t * 0.96, t * 0.86); mesh.setColorAt(i, c);
        if (col && S > 0.8) col.addBox(x - S * 0.75, y, z - S * 0.75, x + S * 0.75, y + S * 0.9, z + S * 0.75, 'roca', false);
      });
      mesh.castShadow = true; mesh.receiveShadow = true; mesh.name = 'rocas'; group.add(mesh);
    });
  }
  group.userData.rocks = rocks;
  group.userData.trees = shapes;
  group.userData.counts = { near: near.length, far: far.length, palms: palms.length, shrubs: shrubs.length, rocks: rocks.length, lodNear: lodState.nNear };
  return group;
}
