// V5.0 · Tráfico vehicular autónomo (requisito «vehículos circulando»): automóviles, camionetas, furgones, buses y
// camiones genéricos (sin marcas) que recorren la red de calles de OpenStreetMap de la región detallada, las vías
// principales del sector Pacífico y el tablero del Puente de las Américas.
// - Red: tramos pavimentados recortados fuera de las esclusas (mismo recorte que su dibujo), unidos en nodos por sus
//   extremos (3 m); en cada nodo el vehículo elige otro tramo al azar (vuelta en U sólo en calles sin salida).
// - Carril derecho, velocidad según la clase de vía y la curvatura, distancia de seguimiento con el vehículo de delante
//   en el mismo tramo y sentido, y frenado si el jugador está delante: nunca lo atraviesan. El jugador choca con ellos.
// - Dibujo instanciado (pocas llamadas): carrocería por tipo con color por vehículo, cristales, ruedas que giran y luces.
import * as THREE from 'three';
import { ROADS, groundH, bridgeH, outsideLocks } from '../world/roads.js';
import { PAC_CALLES } from '../world/data/pacifico.js';
import { terrainAt } from '../world/terrain.js';
import { MeshBatch } from '../world/geom.js';
import { mulberry32 } from '../core/noise.js';

const TYPES = {
  sedan: { L: 4.6, W: 1.8, H: 1.45, cab: [0.35, 0.78], v: 1 },
  suv: { L: 4.8, W: 1.95, H: 1.8, cab: [0.25, 0.85], v: 1 },
  pickup: { L: 5.3, W: 1.95, H: 1.85, cab: [0.2, 0.55], v: 0.95, bed: true },
  van: { L: 5.1, W: 2.0, H: 2.2, cab: [0.12, 0.95], v: 0.9 },
  bus: { L: 11.5, W: 2.5, H: 3.2, cab: [0.03, 0.98], v: 0.75, wheels6: true },
  truck: { L: 9.0, W: 2.5, H: 3.6, cab: [0.0, 0.25], v: 0.7, box: true, wheels6: true },
};
const MIX = ['sedan', 'sedan', 'sedan', 'suv', 'suv', 'pickup', 'pickup', 'van', 'bus', 'truck'];
const COLORS = [0xe8e8e6, 0x1f1f22, 0x8a8f94, 0xb8bcc0, 0x7a1d1d, 0x1d3f6e, 0x2f5d8a, 0x6b6e70, 0xf0f0ee, 0x3d4b3a, 0xc9b48a, 0xa83a22];
const SPEED = { 0: 13.5, 1: 11, 2: 8.5, p1: 19, p2: 13 };

function bodyGeo(t) {
  const B = new MeshBatch(), G = new MeshBatch(), hl = t.L / 2, hw = t.W / 2, yb = 0.32, yc = t.box ? t.H * 0.55 : t.H * 0.62;
  B.box(-hw, yb, -hl, hw, yc, hl);                                                   // casco inferior
  if (t.box) { B.box(-hw, yb, -hl, hw, t.H, -hl + t.L * 0.25); B.box(-hw * 0.98, yc, -hl + t.L * 0.27, hw * 0.98, t.H, hl); G.box(-hw * 0.9, t.H * 0.62, -hl - 0.01, hw * 0.9, t.H * 0.9, -hl + 0.02); }
  else {
    const z0 = -hl + t.L * t.cab[0], z1 = -hl + t.L * t.cab[1];
    B.box(-hw * 0.94, t.H - 0.08, z0 + 0.25, hw * 0.94, t.H, z1 - 0.15);             // techo
    G.box(-hw * 0.95, yc, z0, hw * 0.95, t.H - 0.08, z1);                            // cabina acristalada
    if (t.bed) { B.box(-hw, yc, z1, -hw + 0.08, yc + 0.35, hl); B.box(hw - 0.08, yc, z1, hw, yc + 0.35, hl); B.box(-hw, yc, hl - 0.08, hw, yc + 0.35, hl); }
  }
  return { body: B.build(), glass: G.build() };
}
// polilínea con longitudes acumuladas
function poly(pts, hf, speed, cls) {
  const s = [0]; for (let i = 1; i < pts.length; i++) s.push(s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return { pts, s, len: s[s.length - 1], hf, speed, cls, a: null, b: null };
}
function at(e, d, out) {
  let i = 1; while (i < e.s.length - 1 && e.s[i] < d) i++;
  const a = e.pts[i - 1], b = e.pts[i], L = e.s[i] - e.s[i - 1] || 1, t = Math.min(1, Math.max(0, (d - e.s[i - 1]) / L));
  out[0] = a[0] + (b[0] - a[0]) * t; out[1] = a[1] + (b[1] - a[1]) * t; out[2] = (b[0] - a[0]) / L; out[3] = (b[1] - a[1]) / L;
  return out;
}

export class Traffic {
  constructor(scene, materials, pacific) {
    const rnd = this.rnd = mulberry32(2026);
    this.edges = []; this.nodes = new Map(); this.vehicles = [];
    const key = p => Math.round(p[0] / 3) + ':' + Math.round(p[1] / 3);
    const addEdge = e => { if (e.len < 15) return; this.edges.push(e); for (const [end, p] of [['a', e.pts[0]], ['b', e.pts[e.pts.length - 1]]]) { const k = key(p); let n = this.nodes.get(k); if (!n) this.nodes.set(k, n = []); n.push({ e, end }); e[end] = k; } };
    // región detallada: calles pavimentadas (no peatonales ni férreas)
    for (const r of ROADS) {
      if (r.cls >= 3 || r.surf !== 0 || r.width < 4.5) continue;
      const hf = r.bridge ? bridgeH(r.pts) : (x, z) => groundH(x, z) + 0.12;
      for (const pts of outsideLocks(r.pts)) if (pts.length >= 2) addEdge(poly(pts, hf, SPEED[r.cls] ?? 9, r.cls));
    }
    // sector Pacífico: vías principales y el puente
    for (const r of PAC_CALLES) {
      if (r[0] > 2) continue;
      const pts = []; for (let i = 3; i < r.length; i += 2) pts.push([r[i], r[i + 1]]);
      if (pts.length < 2 || pts.every(([x, z]) => Math.abs(x) < 1600 && z < 2400)) continue;
      const h0 = terrainAt(...pts[0]), h1 = terrainAt(...pts[pts.length - 1]), P0 = pts[0], LL = Math.hypot(pts[pts.length - 1][0] - P0[0], pts[pts.length - 1][1] - P0[1]) || 1;
      const hf = r[2] ? (x, z) => Math.max(terrainAt(x, z), h0 + (h1 - h0) * Math.min(1, Math.hypot(x - P0[0], z - P0[1]) / LL)) + 0.6 : (x, z) => terrainAt(x, z) + 0.3;
      addEdge(poly(pts, hf, SPEED['p' + r[0]], 10 + r[0]));
    }
    const bd = pacific && pacific.userData.bridge;
    if (bd) {                                                                        // tablero del puente (dos sentidos)
      const pts = []; for (let s = 0; s <= bd.L; s += 20) pts.push([bd.E[0] + bd.u[0] * s, bd.E[1] + bd.u[1] * s]);
      const hf = (x, z) => bd.deckY((x - bd.E[0]) * bd.u[0] + (z - bd.E[1]) * bd.u[1]) + 0.05;
      const e = poly(pts, hf, 19, 11); e.bridge = true; addEdge(e);
      // une los extremos del puente con la vía más cercana del sector
      for (const end of ['a', 'b']) { const p = e.pts[end === 'a' ? 0 : e.pts.length - 1]; let best = null, bdist = 120; for (const o of this.edges) { if (o === e) continue; for (const q of [o.pts[0], o.pts[o.pts.length - 1]]) { const d = Math.hypot(q[0] - p[0], q[1] - p[1]); if (d < bdist) { bdist = d; best = q; } } } if (best) addEdge(poly(end === 'a' ? [best, p] : [p, best], (x, z) => Math.max(terrainAt(x, z) + 0.3, hf(x, z) - 0.5 * Math.hypot(x - p[0], z - p[1]) / 10), 12, 11)); }
    }
    // vehículos: la mayoría cerca de Miraflores, una parte en el sector Pacífico y en el puente
    const pick = (filter, n) => { const pool = this.edges.filter(filter), tot = pool.reduce((s, e) => s + e.len, 0); for (let i = 0; i < n && pool.length; i++) { let r = rnd() * tot, e = pool[0]; for (const o of pool) { r -= o.len; if (r <= 0) { e = o; break; } } this.spawn(e, rnd() * e.len, rnd() < 0.5 ? 1 : -1); } };
    pick(e => e.cls < 10 && e.pts.some(([x, z]) => Math.hypot(x - 60, z) < 2200), 28);
    pick(e => e.cls >= 10 && !e.bridge, 14);
    if (bd) pick(e => e.bridge, 6);
    this.build(scene, materials);
  }
  spawn(e, d, dir) {
    const r = this.rnd, type = MIX[(r() * MIX.length) | 0], T = TYPES[type];
    if (this.vehicles.some(v => v.e === e && v.dir === dir && Math.abs(v.d - d) < 18)) return;
    this.vehicles.push({ type, T, e, d, dir, v: e.speed * 0.6, color: type === 'bus' ? [0xf2f2f0, 0x2f5d8a, 0xf2c919][(r() * 3) | 0] : type === 'truck' ? [0xe8e8e6, 0xa83a22, 0x2f5d8a][(r() * 3) | 0] : COLORS[(r() * COLORS.length) | 0], wheel: 0, x: 0, y: 0, z: 0, yaw: 0, wait: 0 });
  }
  build(scene, materials) {
    this.inst = {};
    const glassM = new THREE.MeshStandardMaterial({ color: 0x1b252d, roughness: 0.1, metalness: 0.8 }), bodyM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35, metalness: 0.55 });
    for (const [k, T] of Object.entries(TYPES)) {
      const n = this.vehicles.filter(v => v.type === k).length; if (!n) continue;
      const g = bodyGeo(T), body = new THREE.InstancedMesh(g.body, bodyM, n), glass = new THREE.InstancedMesh(g.glass, glassM, n);
      for (const m of [body, glass]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; scene.add(m); }
      body.name = 'vehículos:' + k; this.inst[k] = { body, glass, n: 0 };
    }
    const nw = this.vehicles.reduce((s, v) => s + (v.T.wheels6 ? 6 : 4), 0), wg = new THREE.CylinderGeometry(0.36, 0.36, 0.24, 14); wg.rotateZ(Math.PI / 2);
    this.wheels = new THREE.InstancedMesh(wg, new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.85 }), nw); this.wheels.castShadow = true; this.wheels.frustumCulled = false; scene.add(this.wheels);
    const lg = new THREE.BoxGeometry(0.32, 0.14, 0.05);
    this.lightsF = new THREE.InstancedMesh(lg, new THREE.MeshStandardMaterial({ color: 0xfff6dd, emissive: 0xfff0c8, emissiveIntensity: 0.8 }), this.vehicles.length * 2);
    this.lightsR = new THREE.InstancedMesh(lg, new THREE.MeshStandardMaterial({ color: 0x8a1010, emissive: 0xd01010, emissiveIntensity: 0.7 }), this.vehicles.length * 2);
    for (const m of [this.lightsF, this.lightsR]) { m.frustumCulled = false; scene.add(m); }
    const c = new THREE.Color();
    for (const v of this.vehicles) { const I = this.inst[v.type]; v.slot = I.n++; I.body.setColorAt(v.slot, c.setHex(v.color)); }
    for (const I of Object.values(this.inst)) I.body.instanceColor.needsUpdate = true;
    this._m = new THREE.Matrix4(); this._w = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._p = new THREE.Vector3(); this._s = new THREE.Vector3(1, 1, 1); this._e = new THREE.Euler(); this._o = [0, 0, 0, 0];
    this.update(0, null, new THREE.Vector3());
  }
  next(v) {                                                                          // al llegar al extremo: otro tramo
    const k = v.dir > 0 ? v.e.b : v.e.a, opts = (this.nodes.get(k) || []).filter(o => o.e !== v.e);
    if (!opts.length) { v.dir = -v.dir; return; }                                     // calle sin salida: vuelta en U
    const o = opts[(this.rnd() * opts.length) | 0]; v.e = o.e; v.dir = o.end === 'a' ? 1 : -1; v.d = v.dir > 0 ? 0 : o.e.len;
  }
  update(dt, player, cam) {
    const o = this._o, M = this._m, Q = this._q, P = this._p, S = this._s, E = this._e;
    let wi = 0;
    const obst = player ? player.obstacles || (player.obstacles = []) : null;
    for (let vi = 0; vi < this.vehicles.length; vi++) {
      const v = this.vehicles[vi], far = cam && Math.hypot(v.x - cam.x, v.z - cam.z) > 3500;
      if (dt > 0) {
        // velocidad objetivo: clase de vía, curva por delante, vehículo delante y jugador
        let target = v.e.speed * v.T.v;
        const ahead = v.d + v.dir * 25; at(v.e, Math.min(v.e.len, Math.max(0, ahead)), o); const tx = o[2], tz = o[3]; at(v.e, v.d, o);
        const turn = 1 - Math.abs(tx * o[2] + tz * o[3]); target *= 1 - Math.min(0.6, turn * 3);
        for (const w of this.vehicles) { if (w === v || w.e !== v.e || w.dir !== v.dir) continue; const gap = (w.d - v.d) * v.dir; if (gap > 0 && gap < 10 + (v.T.L + w.T.L) / 2) target = Math.min(target, Math.max(0, (gap - (v.T.L + w.T.L) / 2 - 3) * 0.8)); }
        if (player && !far) { const px = player.pos.x - v.x, pz = player.pos.z - v.z, fx = o[2] * v.dir, fz = o[3] * v.dir, along = px * fx + pz * fz, lat = Math.abs(px * fz - pz * fx); if (along > 0 && along < 9 + v.T.L / 2 && lat < 2.6 && Math.abs(player.pos.y - v.y) < 3) target = 0; }
        v.v += (target - v.v) * Math.min(1, dt * (target < v.v ? 2.5 : 0.8));
        v.d += v.v * v.dir * dt;
        if (v.d > v.e.len || v.d < 0) { const over = v.dir > 0 ? v.d - v.e.len : -v.d; this.next(v); v.d += v.dir * over; v.d = Math.min(v.e.len, Math.max(0, v.d)); }
        v.wheel += v.v * dt / 0.36;
      }
      at(v.e, v.d, o);
      const fx = o[2] * v.dir, fz = o[3] * v.dir, lane = v.e.cls >= 10 ? 1.9 : 1.6;
      v.x = o[0] - fz * lane; v.z = o[1] + fx * lane; v.y = v.e.hf(v.x, v.z); v.yaw = Math.atan2(-fx, -fz);
      // cabeceo según la pendiente
      const yb = v.e.hf(v.x + fx * v.T.L / 2, v.z + fz * v.T.L / 2), ya = v.e.hf(v.x - fx * v.T.L / 2, v.z - fz * v.T.L / 2), pitch = Math.atan2(yb - ya, v.T.L);
      E.set(pitch, v.yaw, 0, 'YXZ'); Q.setFromEuler(E);
      M.compose(P.set(v.x, far ? -500 : v.y, v.z), Q, S);
      const I = this.inst[v.type]; I.body.setMatrixAt(v.slot, M); I.glass.setMatrixAt(v.slot, M);
      const hl = v.T.L / 2, hw = v.T.W / 2;
      const axles = v.T.wheels6 ? [-hl + 1.4, hl - 2.6, hl - 1.3] : [-hl + 0.95, hl - 0.95];
      for (const az of axles) for (const sx of [-hw + 0.12, hw - 0.12]) { this._w.makeRotationX(-v.wheel); this._w.setPosition(sx, 0.36, az); this._w.premultiply(M); this.wheels.setMatrixAt(wi++, this._w); }
      for (const [k, sx] of [[0, -hw + 0.3], [1, hw - 0.3]]) {
        this._w.makeTranslation(sx, 0.72, -hl - 0.02); this._w.premultiply(M); this.lightsF.setMatrixAt(vi * 2 + k, this._w);
        this._w.makeTranslation(sx, 0.8, hl + 0.02); this._w.premultiply(M); this.lightsR.setMatrixAt(vi * 2 + k, this._w);
      }
      if (obst && !far && player && Math.hypot(player.pos.x - v.x, player.pos.z - v.z) < 25) for (const t of [-0.32, 0, 0.32]) obst.push({ x: v.x + fx * v.T.L * t, z: v.z + fz * v.T.L * t, y: v.y, r: v.T.W / 2 + 0.1 });
    }
    for (const I of Object.values(this.inst)) { I.body.instanceMatrix.needsUpdate = true; I.glass.instanceMatrix.needsUpdate = true; }
    for (const m of [this.wheels, this.lightsF, this.lightsR]) m.instanceMatrix.needsUpdate = true;
  }
  stats() { const st = { total: this.vehicles.length, tramos: this.edges.length, detenidos: this.vehicles.filter(v => v.v < 0.3).length, puente: this.vehicles.filter(v => v.e.bridge).length }; return st; }
}
