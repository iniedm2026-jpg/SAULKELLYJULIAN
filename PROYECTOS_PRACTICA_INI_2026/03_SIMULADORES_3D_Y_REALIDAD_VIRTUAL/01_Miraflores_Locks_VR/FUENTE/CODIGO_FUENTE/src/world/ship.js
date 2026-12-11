// Buques (genéricos y sin librea real): casco por secciones, superestructura, chimenea y carga según el tipo.
// V4.3: varios tipos para la simulación autónoma (portacontenedores Panamax y neopanamax, granelero con grúas, petrolero,
// portavehículos) con dimensiones dentro de los límites de cada esclusa. Nombres ficticios. Proa hacia -z en local.
import * as THREE from 'three';
import { MeshBatch } from './geom.js';
import { textTexture, containerSide, facade } from './textures.js';
import { mulberry32, smoothstep } from '../core/noise.js';

export const SHIP = { length: 250, beam: 32.0, depth: 19.5, draft: 11.5, name: 'MIRAFLORES DEMO' };
// Panamax: eslora máx. 294 m, manga 32,3 m, calado 12 m (ACP). Neopanamax: 366 × 49 × 15,2 m (ACP).
export const SHIP_TYPES = {
  contenedores:   { label: 'Portacontenedores Panamax', length: 262, beam: 32.2, depth: 19.5, draft: 11.4, cargo: 'contenedores', top: [0.035, 0.06, 0.12], sup: 0.19 },
  granelero:      { label: 'Granelero Panamax',        length: 225, beam: 32.2, depth: 18.6, draft: 11.6, cargo: 'granel', top: [0.05, 0.05, 0.055], sup: 0.12, deck: 0x7a2b22 },
  petrolero:      { label: 'Petrolero Panamax',        length: 228, beam: 32.2, depth: 20.0, draft: 11.3, cargo: 'tanque', top: [0.06, 0.06, 0.07], sup: 0.12, deck: 0x6e2a1f },
  portavehiculos: { label: 'Portavehículos',           length: 199, beam: 32.2, depth: 31.0, draft: 9.4,  cargo: 'vehiculos', top: [0.78, 0.79, 0.80], sup: 0.88 },
  neopanamax:     { label: 'Portacontenedores neopanamax', length: 330, beam: 48.2, depth: 27.0, draft: 14.2, cargo: 'contenedores', top: [0.05, 0.10, 0.20], sup: 0.62 },
  neogranel:      { label: 'Granelero neopanamax',     length: 300, beam: 48.0, depth: 25.0, draft: 13.5, cargo: 'granel', top: [0.30, 0.06, 0.05], sup: 0.10, deck: 0x7a2b22 },
};
// V5.0: 30 nombres ficticios y asignación secuencial (antes se repetían nombres entre buques visibles a la vez)
export const SHIP_NAMES = ['ISTMO TRADER', 'MAR DE PERLAS', 'PACIFIC LINK', 'CORAL BAY', 'AZUERO', 'CHAGRES SPIRIT', 'BAHÍA AZUL', 'ATLAS MERIDIAN', 'NORTHERN STAR', 'ISLA TABOGA', 'DARIÉN', 'VERAGUAS', 'GOLDEN KEEL', 'COCLÉ',
  'PUNTA MALA', 'HERRERA BAY', 'CERRO AZUL', 'OCEAN TERN', 'SOUTHERN CROSS', 'ISLA CONTADORA', 'BLUE HERON', 'LAS PERLAS', 'GATÚN BRIDGE', 'TROPIC WAVE', 'MONTIJO', 'PACIFIC DAWN', 'EL VALLE', 'SEA LANTERN', 'BOQUETE', 'CHIRIQUÍ STAR'];

function hullGeometry(L, B2, D, draft, top) {
  const B = B2 / 2, S = 90, K = 14;
  const fTop = t => t < 0.06 ? 0.86 + 0.14 * smoothstep(0, 0.06, t) : t > 0.70 ? Math.pow(Math.max(0, Math.cos((t - 0.70) / 0.30 * Math.PI / 2)), 0.62) : 1;
  const fBot = t => t < 0.22 ? Math.pow(smoothstep(0.0, 0.22, t), 0.9) * 0.97 + 0.03 : t > 0.62 ? Math.max(0.02, Math.cos(Math.min(1, (t - 0.62) / 0.33) * Math.PI / 2)) : 1;
  const pos = [], col = [], idx = [];
  const red = [0.36, 0.07, 0.05], blk = [0.03, 0.03, 0.035];
  for (let i = 0; i <= S; i++) {
    const t = i / S, z = (0.5 - t) * L;                     // t=0 popa (+z), t=1 proa (-z)
    for (let k = 0; k <= 2 * K; k++) {
      const s = k / (2 * K), side = s < 0.5 ? -1 : 1, u = s < 0.5 ? 1 - s * 2 : (s - 0.5) * 2, y = u * D;
      const bil = Math.sqrt(1 - Math.pow(Math.max(0, 1 - y / 3.2), 2));
      const f = THREE.MathUtils.lerp(fBot(t), fTop(t), smoothstep(0, Math.min(D * 0.9, 18), y));
      const x = side * B * f * (0.25 + 0.75 * bil), rake = t > 0.9 ? (t - 0.9) / 0.1 * 6 * Math.min(1, y / 19.5) : 0;
      pos.push(x, y, z - rake);
      col.push(...(y < draft - 0.6 ? red : y < draft + 0.5 ? blk : top));
    }
  }
  const R = 2 * K + 1;
  for (let i = 0; i < S; i++) for (let k = 0; k < 2 * K; k++) { const a = i * R + k, b = a + 1, c = a + R, d = c + 1; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}

// V5.0 · Superestructura de los buques (captura 03 del paquete: «exceso de ventanas»). En V4.3 era una caja con una
// fachada de oficina (cuadrícula de 8 × 6 ventanas cada 16 m). Ahora: pisos de 2,9 m con UNA fila de ventanas cada uno,
// pasillos exteriores con barandas a popa y a los costados, pisos superiores retranqueados, puente de gobierno con
// ventanas corridas, alerones abiertos hasta el costado, techo con visera, mástil de radar con antenas y luces, chimenea
// perfilada con tubos de escape, bote salvavidas de caída libre a popa y escaleras exteriores. Es un buque mercante
// genérico (sin copiar un buque concreto); medidas [EST] proporcionadas a la manga y al tipo.
let accTex = null;
function accomTexture() {
  if (accTex) return accTex;
  const c = document.createElement('canvas'); c.width = 512; c.height = 160; const x = c.getContext('2d');
  x.fillStyle = '#ecece7'; x.fillRect(0, 0, 512, 160);
  const g = x.createLinearGradient(0, 0, 0, 160); g.addColorStop(0, 'rgba(0,0,0,0.05)'); g.addColorStop(0.7, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(60,40,20,0.10)');
  x.fillStyle = g; x.fillRect(0, 0, 512, 160);
  x.fillStyle = 'rgba(70,70,70,0.30)'; x.fillRect(0, 155, 512, 5);                       // junta de cubierta
  for (let i = 0; i < 4; i++) {                                                         // 4 ventanas por tramo de 9,6 m (1,1 × 1,0 m)
    const wx = 34 + i * 128, wy = 50, ww = 60, wh = 54;
    x.fillStyle = '#c9c9c4'; x.fillRect(wx - 4, wy - 4, ww + 8, wh + 8);
    const gl = x.createLinearGradient(0, wy, 0, wy + wh); gl.addColorStop(0, '#3e505e'); gl.addColorStop(1, '#151d24');
    x.fillStyle = gl; x.fillRect(wx, wy, ww, wh);
    x.fillStyle = 'rgba(255,255,255,0.10)'; x.fillRect(wx + 4, wy + 4, ww * 0.35, wh - 8);
  }
  accTex = new THREE.CanvasTexture(c); accTex.colorSpace = THREE.SRGBColorSpace; accTex.wrapS = accTex.wrapT = THREE.RepeatWrapping; accTex.anisotropy = 8;
  return accTex;
}
const DH = 2.9;                                                                          // altura de cada piso
function buildHouse(ship, T, L, B, D, sz, fz, materials, rnd) {
  const acc = new MeshBatch(), roof = new MeshBatch(), rail = new MeshBatch(), glass = new MeshBatch(), dark = new MeshBatch(), white = new MeshBatch(), orange = new MeshBatch(), band = new MeshBatch();
  const car = T.cargo === 'vehiculos', neo = B > 40;
  const nD = car ? 0 : neo ? 7 + ((rnd() * 2) | 0) : T.cargo === 'contenedores' ? 5 + ((rnd() * 2) | 0) : 4 + ((rnd() * 2) | 0);
  const W = car ? B - 8 : Math.min(B - 5, neo ? 32 : 27), Lh = neo ? 16 : 14, zf = sz - Lh / 2, base = car ? D : D;
  const railLine = (ax, az, bx, bz, y, h = 1.05, step = 1.5) => {
    const len = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.round(len / step));
    for (let i = 0; i <= n; i++) { const x = ax + (bx - ax) * i / n, z = az + (bz - az) * i / n; rail.box(x - 0.03, y, z - 0.03, x + 0.03, y + h, z + 0.03); }
    for (const yy of [y + h - 0.05, y + h * 0.5]) rail.box(Math.min(ax, bx) - 0.025, yy, Math.min(az, bz) - 0.025, Math.max(ax, bx) + 0.025, yy + 0.05, Math.max(az, bz) + 0.025);
  };
  // pisos de acomodación
  let hw = W / 2, za = zf + Lh;
  for (let k = 0; k < nD; k++) {
    const y0 = base + k * DH, upper = k >= nD - 2;
    if (upper) { hw = W / 2 - 2; za = zf + Lh - 2.5; }
    acc.box(-hw, y0, zf, hw, y0 + DH, za, ['px', 'nx', 'pz', 'nz']);
    // pasillo exterior (costados y popa) con baranda; el frente queda a plomo
    const wy = y0 + DH;                                    // el pasillo es el techo saliente del piso
    roof.box(-hw - 0.9, wy - 0.25, zf + 0.6, hw + 0.9, wy, za + 0.9);
    if (k < nD - 1) { railLine(-hw - 0.85, zf + 0.7, -hw - 0.85, za + 0.85, wy); railLine(hw + 0.85, zf + 0.7, hw + 0.85, za + 0.85, wy); railLine(-hw - 0.85, za + 0.85, hw + 0.85, za + 0.85, wy); }
    // puertas a los pasillos
    for (const s of [-1, 1]) dark.box(s * hw - 0.03, y0 + 0.1, za - 3.2, s * hw + 0.03, y0 + 2.1, za - 2.3, [s < 0 ? 'nx' : 'px']);
    // escalera exterior en zigzag por la popa (lado de estribor)
    if (k < nD - 1) for (let st = 0; st < 10; st++) { const x = hw * 0.35 + (k % 2 ? -1 : 1) * st * 0.27; rail.box(x, y0 + st * 0.29, za + 0.95, x + 0.28, y0 + st * 0.29 + 0.05, za + 1.75); }
  }
  // puente de gobierno
  const yb = base + nD * DH, hb = car ? W / 2 : Math.max(hw, W / 2 - 1), lb = car ? 9 : 9.5, zb1 = zf + lb;
  acc.box(-hb, yb, zf, hb, yb + 3.0, zb1, ['px', 'nx', 'pz']);
  dark.box(-hb, yb, zf - 0.02, hb, yb + 1.05, zf, ['nz']);                                       // antepecho
  glass.box(-hb + 0.2, yb + 1.05, zf - 0.08, hb - 0.2, yb + 2.65, zf - 0.02, ['nz']);           // ventanas corridas del frente
  for (let x = -hb + 1.6; x < hb - 0.5; x += 1.7) white.box(x - 0.06, yb + 1.05, zf - 0.12, x + 0.06, yb + 2.65, zf - 0.04);   // parteluces
  dark.box(-hb, yb + 2.65, zf - 0.02, hb, yb + 3.0, zf, ['nz']);
  for (const s of [-1, 1]) glass.box(s * hb - 0.04, yb + 1.05, zf + 0.6, s * hb + 0.04, yb + 2.65, zf + 4.0, [s < 0 ? 'nx' : 'px']);   // ventanas laterales
  roof.box(-hb - 0.6, yb + 3.0, zf - 1.0, hb + 0.6, yb + 3.3, zb1 + 0.4);                         // techo con visera
  railLine(-hb - 0.5, zf - 0.9, hb + 0.5, zf - 0.9, yb + 3.3, 1.0); railLine(-hb - 0.5, zf - 0.9, -hb - 0.5, zb1 + 0.3, yb + 3.3, 1.0); railLine(hb + 0.5, zf - 0.9, hb + 0.5, zb1 + 0.3, yb + 3.3, 1.0);
  // alerones abiertos hasta el costado, con baranda, puesto de mando y ménsulas
  const wingX = B / 2 - 0.4;
  for (const s of [-1, 1]) {
    roof.box(s > 0 ? hb : -wingX, yb - 0.3, zf - 0.2, s > 0 ? wingX : -hb, yb, zf + 3.6);
    railLine(s * wingX, zf - 0.15, s * wingX, zf + 3.55, yb); railLine(s * hb, zf - 0.15, s * wingX, zf - 0.15, yb); railLine(s * hb, zf + 3.55, s * wingX, zf + 3.55, yb);
    white.box(s * (wingX - 1.2) - 0.4, yb, zf + 1.2, s * (wingX - 1.2) + 0.4, yb + 1.1, zf + 2.0);
    for (let x = hb + 2; x < wingX - 0.5; x += 3) { const m = new THREE.BoxGeometry(0.25, 0.25, 3.2); m.rotateX(0.75); m.translate(s * x, yb - 1.2, zf + 2.4); dark.geometry(m, new THREE.Matrix4()); }
  }
  // mástil de radar, radares, antenas, domos, bocina y luces
  const yr = yb + 3.3;
  white.box(-0.6, yr, zf + 4.4, 0.6, yr + 5.5, zf + 5.6);
  roof.box(-1.6, yr + 3.2, zf + 3.8, 1.6, yr + 3.4, zf + 6.2);                                  // plataforma
  white.box(-3.5, yr + 5.2, zf + 4.85, 3.5, yr + 5.4, zf + 5.15);                                // cruceta
  dark.box(-2.4, yr + 3.6, zf + 3.9, 2.4, yr + 3.85, zf + 4.25); dark.box(-2.0, yr + 1.4, zf + 6.4, 2.0, yr + 1.62, zf + 6.7);   // radares
  for (const x of [-hb + 1.2, -hb + 2.4, hb - 1.5]) rail.box(x - 0.03, yr, zf + 7.5, x + 0.03, yr + 4.5, zf + 7.56);             // antenas de látigo
  for (const [x, z] of [[hb - 2.2, zf + 2.0], [-hb + 2.6, zf + 3.0]]) { const d = new THREE.SphereGeometry(0.7, 14, 10); d.translate(x, yr + 1.1, z); white.geometry(d, new THREE.Matrix4()); white.box(x - 0.25, yr, z - 0.25, x + 0.25, yr + 0.5, z + 0.25); }
  const lamp = (c, x, y, z, r = 0.16) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 8, 6), new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 1.4 })); m.position.set(x, y, z); ship.add(m); };
  lamp(0xffffff, 0, yr + 5.7, zf + 5); lamp(0xd02020, -wingX + 0.3, yb + 1.3, zf + 3.4); lamp(0x20c050, wingX - 0.3, yb + 1.3, zf + 3.4);
  // botes salvavidas cerrados (naranja) en pescantes a ambos costados de la acomodación
  if (!car) for (const sd of [-1, 1]) {
    const yl = base + DH * Math.min(2, nD - 1) + 0.9, zc = zf + Lh * 0.5, xc = sd * (hw + 2.3);
    const lb2 = new THREE.SphereGeometry(1, 18, 12); lb2.scale(1.35, 1.15, 3.7); lb2.translate(xc, yl, zc); orange.geometry(lb2, new THREE.Matrix4());
    white.box(xc - 1.4, yl + 0.9, zc - 2.6, xc + 1.4, yl + 1.25, zc + 2.6);                    // techo claro del bote
    for (const dz of [-2.2, 2.2]) { white.box(sd * (hw + 0.95) - 0.15, yl - 1.4, zc + dz - 0.15, sd * (hw + 0.95) + 0.15, yl + 2.6, zc + dz + 0.15); white.box(Math.min(sd * (hw + 0.95), xc) - 0.12, yl + 2.4, zc + dz - 0.12, Math.max(sd * (hw + 0.95), xc) + 0.12, yl + 2.7, zc + dz + 0.12); }
  }
  // chimenea perfilada (vista lateral trapezoidal, inclinada hacia popa), banda de color y tubos de escape
  const fy0 = car ? D : base + Math.max(1, nD - 2) * DH, fH = car ? 7 : 9.5, fL = 8, xf = y => fL / 2 - 1.8 * y / fH, xa = y => -fL / 2 - 0.8 * y / fH;
  const prof = new THREE.Shape(); prof.moveTo(xa(0), 0); prof.lineTo(xf(0), 0); prof.lineTo(xf(fH), fH); prof.lineTo(xa(fH), fH); prof.closePath();
  const fgeo = new THREE.ExtrudeGeometry(prof, { depth: 6.2, bevelEnabled: true, bevelThickness: 0.3, bevelSize: 0.3, bevelSegments: 2 });
  fgeo.rotateY(Math.PI / 2); fgeo.translate(-3.1, fy0, fz);                                   // forma en el plano (−z, y): +x de la forma = proa
  white.geometry(fgeo, new THREE.Matrix4());
  const bandC = [0x1b4e86, 0x8a1d1d, 0x1d6b3a, 0xd28a1a, 0x2a2a2a, 0x13616b][(rnd() * 6) | 0];
  const ya = fH * 0.55, yb2 = fH * 0.72, bs = new THREE.Shape(); bs.moveTo(xa(ya) - 0.36, ya); bs.lineTo(xf(ya) + 0.36, ya); bs.lineTo(xf(yb2) + 0.36, yb2); bs.lineTo(xa(yb2) - 0.36, yb2); bs.closePath();
  const bg = new THREE.ExtrudeGeometry(bs, { depth: 6.9, bevelEnabled: false }); bg.rotateY(Math.PI / 2); bg.translate(-3.45, fy0, fz); band.geometry(bg, new THREE.Matrix4());
  const cs = new THREE.Shape(); const yc = fH - 0.7; cs.moveTo(xa(yc) - 0.36, yc); cs.lineTo(xf(yc) + 0.36, yc); cs.lineTo(xf(fH) + 0.36, fH + 0.3); cs.lineTo(xa(fH) - 0.36, fH + 0.3); cs.closePath();
  const cg = new THREE.ExtrudeGeometry(cs, { depth: 6.9, bevelEnabled: false }); cg.rotateY(Math.PI / 2); cg.translate(-3.45, fy0, fz); dark.geometry(cg, new THREE.Matrix4());
  for (const [x, dz] of [[-1.2, 1.6], [0, 1.1], [1.2, 1.6]]) { const p = new THREE.CylinderGeometry(0.45, 0.5, 2.4, 12); p.translate(x, fy0 + fH + 1.3, fz + dz); dark.geometry(p, new THREE.Matrix4()); }
  // texturas y mallas
  const tex = accomTexture().clone(); tex.needsUpdate = true; tex.repeat.set(1 / 9.6, 1 / DH); tex.offset.set(0, -base / DH);
  const add = (b, m, cast = true) => { if (!b.pos.length) return; const me = new THREE.Mesh(b.build(), m); me.castShadow = cast; me.receiveShadow = true; ship.add(me); return me; };
  add(acc, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.62 }));
  add(roof, new THREE.MeshStandardMaterial({ color: 0x8d9590, roughness: 0.8 }));
  add(white, new THREE.MeshStandardMaterial({ color: 0xeeeeea, roughness: 0.55 }));
  add(rail, materials.whiteMetal, false); add(glass, materials.glass); add(dark, materials.black);
  add(orange, new THREE.MeshStandardMaterial({ color: 0xf06418, roughness: 0.5 }));
  add(band, new THREE.MeshStandardMaterial({ color: bandC, roughness: 0.5 }));
  return { top: yr + 5.7 };
}

let shipCount = 0;
export function createShip(materials, typeId = 'contenedores', name = null) {
  const T = typeof typeId === 'object' ? typeId : (SHIP_TYPES[typeId] || SHIP_TYPES.contenedores);
  const L = T.length, B = T.beam, D = T.depth, draft = T.draft, seed = 17 + shipCount++;
  const rnd = mulberry32(seed);
  name = name || SHIP_NAMES[(seed - 17) % SHIP_NAMES.length];
  const ship = new THREE.Group(); ship.name = 'buque:' + name;
  const hullMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.25, side: THREE.DoubleSide });
  // V5.0: variedad de colores de casco por buque (tonos de obra muerta habituales; sin libreas reales)
  const tops = { contenedores: [[0.035, 0.06, 0.12], [0.05, 0.05, 0.055], [0.20, 0.05, 0.04], [0.03, 0.10, 0.07], [0.32, 0.33, 0.34]], granel: [[0.05, 0.05, 0.055], [0.30, 0.06, 0.05], [0.05, 0.12, 0.22]], tanque: [[0.06, 0.06, 0.07], [0.25, 0.07, 0.05], [0.04, 0.09, 0.16]] };
  const topC = tops[T.cargo] && B < 40 ? tops[T.cargo][(rnd() * tops[T.cargo].length) | 0] : T.top;
  const hull = new THREE.Mesh(hullGeometry(L, B, D, draft, topC), hullMat); hull.castShadow = true; hull.receiveShadow = true; ship.add(hull);
  const wf = t => t < 0.06 ? 0.86 + 0.14 * smoothstep(0, 0.06, t) : t > 0.70 ? Math.pow(Math.max(0, Math.cos((t - 0.70) / 0.30 * Math.PI / 2)), 0.62) : 1;
  // cubierta principal y espejo de popa
  const deck = new MeshBatch();
  for (let i = 0; i < 40; i++) {
    const ta = i / 40, tb = (i + 1) / 40, za = (0.5 - ta) * L - (ta > 0.9 ? (ta - 0.9) / 0.1 * 6 : 0), zb = (0.5 - tb) * L - (tb > 0.9 ? (tb - 0.9) / 0.1 * 6 : 0), wa = wf(ta) * B / 2, wb = wf(tb) * B / 2;
    deck.quad([-wa, D, za], [wa, D, za], [wb, D, zb], [-wb, D, zb], [0, 1, 0], [-wa, za], [wa, za], [wb, zb], [-wb, zb]);
  }
  const deckMesh = new THREE.Mesh(deck.build(), new THREE.MeshStandardMaterial({ color: T.deck || 0x5a3b2e, roughness: 0.8, side: THREE.DoubleSide })); deckMesh.receiveShadow = true; ship.add(deckMesh);
  const transom = new THREE.Mesh(new THREE.PlaneGeometry(B * 0.86, D - draft + 1), new THREE.MeshStandardMaterial({ color: new THREE.Color(...topC), roughness: 0.6, side: THREE.DoubleSide }));
  transom.position.set(0, draft + (D - draft + 1) / 2 - 0.5, L / 2); ship.add(transom);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), new THREE.MeshStandardMaterial({ color: 0x5c120c, roughness: 0.6 }));
  bulb.scale.set(B * 0.081, 3.2, 9 * L / 250); bulb.position.set(0, 4.2, -L / 2 + 5); ship.add(bulb);
  // superestructura (acomodación): posición a lo largo de la eslora según el tipo (fracción desde popa)
  // V5.0: acomodación por pisos, puente con alerones, mástil, botes y chimenea perfilada (buildHouse)
  const sz = L / 2 - T.sup * L - 10, Lh = B > 40 ? 16 : 14, fz = T.sup > 0.5 ? L / 2 - 18 : sz + Lh / 2 + 6;
  buildHouse(ship, T, L, B, D, sz, fz, materials, rnd);
  // castillo de proa
  const fc = new MeshBatch(); fc.box(-B / 2 + 4, D, -L / 2 + 10, B / 2 - 4, D + 2.4, -L / 2 + 26);
  // V5.0: palo de proa con luz de tope y molinetes de fondeo
  fc.box(-0.25, D + 2.4, -L / 2 + 13.5, 0.25, D + 13, -L / 2 + 14);
  for (const x of [-4, 4]) fc.box(x - 1.2, D + 2.4, -L / 2 + 17, x + 1.2, D + 3.6, -L / 2 + 19.5);
  const fcm = new THREE.Mesh(fc.build(), new THREE.MeshStandardMaterial({ color: new THREE.Color(...topC), roughness: 0.6 })); fcm.castShadow = true; ship.add(fcm);
  const keepOut = z => Math.abs(z - sz) < 14 || Math.abs(z - fz) < 9;
  const bays = []; for (let z = -L / 2 + 30; z < L / 2 - 22; z += 12.9) if (!keepOut(z)) bays.push(z);
  if (T.cargo === 'contenedores') {
    const palette = [0x8a1f1a, 0x1d4d7a, 0xc9c6bd, 0x2f6b3a, 0x6b6e70, 0xb5651d, 0x7a2a52, 0x2a2f36, 0x9a8f78, 0x1f6f78, 0xa83a22];
    const boxGeo = new THREE.BoxGeometry(2.38, 2.55, 12.1), cMat = new THREE.MeshStandardMaterial({ map: containerSide(), roughness: 0.7, metalness: 0.3 });
    const slots = [];
    for (const z of bays) {
      const rows = Math.max(3, Math.floor(B * wf(0.5 - z / L) / 2.5)), tiers = (B > 40 ? 5 : 3) + Math.round(rnd() * 2) + (z > 0 ? 1 : 0);
      for (let r = 0; r < rows; r++) for (let h = 0; h < tiers; h++) { if (rnd() < 0.06 && h === tiers - 1) continue; slots.push([(r - (rows - 1) / 2) * 2.48, D + 1.5 + 1.3 + h * 2.6, z]); }
    }
    const cont = new THREE.InstancedMesh(boxGeo, cMat, slots.length), m = new THREE.Matrix4(), c = new THREE.Color();
    slots.forEach((p, i) => { m.makeTranslation(p[0], p[1], p[2]); cont.setMatrixAt(i, m); c.set(palette[(rnd() * palette.length) | 0]); cont.setColorAt(i, c); });
    cont.castShadow = true; cont.receiveShadow = true; ship.add(cont);
    const hc = new MeshBatch(); for (const z of bays) hc.box(-B / 2 + 2.2, D, z - 6.3, B / 2 - 2.2, D + 1.5, z + 6.3);
    const hcm = new THREE.Mesh(hc.build(), new THREE.MeshStandardMaterial({ color: 0x8f3324, roughness: 0.7 })); hcm.receiveShadow = true; hcm.castShadow = true; ship.add(hcm);
    // V5.0: puentes de trincaje entre bahías (pasarelas de acero de dos alturas) y rompeolas a proa de la carga
    const lb = new MeshBatch(), hwL = B / 2 - 2.6;
    for (let i = 1; i < bays.length; i++) { if (bays[i] - bays[i - 1] > 13.5) continue; const z = bays[i] - 6.45;
      for (const y of [D + 1.6, D + 4.2, D + 6.8]) lb.box(-hwL, y, z - 0.18, hwL, y + 0.18, z + 0.18);
      for (let x = -hwL; x <= hwL + 0.01; x += 2.48) lb.box(x - 0.1, D + 1.5, z - 0.1, x + 0.1, D + 7.0, z + 0.1); }
    if (bays.length) { const zb = bays[0] - 9; for (const s of [-1, 1]) { const g = new THREE.BoxGeometry(B / 2 - 2, 6, 0.4); g.rotateY(s * 0.35); g.translate(s * (B / 4 - 1), D + 3, zb + 2.5); lb.geometry(g, new THREE.Matrix4()); } }
    const lbm = new THREE.Mesh(lb.build(), new THREE.MeshStandardMaterial({ color: 0x9aa0a3, roughness: 0.55, metalness: 0.5 })); lbm.castShadow = true; ship.add(lbm);
  } else if (T.cargo === 'granel') {
    // tapas de bodega y grúas de cubierta (pedestal, cabina y pluma) entre bodegas
    const hc = new MeshBatch(), cr = new MeshBatch(), holds = [];
    for (let z = -L / 2 + 34; z < L / 2 - 30; z += 25) if (!keepOut(z)) holds.push(z);
    for (const z of holds) hc.box(-B / 2 + 5, D, z - 8.5, B / 2 - 5, D + 2.0, z + 8.5);
    for (let i = 0; i < holds.length - 1; i += 1) {
      if (i % 2) continue; const z = (holds[i] + holds[i + 1]) / 2, x = (i % 4 ? 1 : -1) * 2;
      cr.box(x - 1.6, D, z - 1.6, x + 1.6, D + 10, z + 1.6); cr.box(x - 2.2, D + 10, z - 2.2, x + 2.2, D + 13, z + 2.2);
      const jib = new THREE.BoxGeometry(1.0, 1.0, 24); const M4 = new THREE.Matrix4().compose(new THREE.Vector3(x, D + 18, z - 9), new THREE.Quaternion().setFromEuler(new THREE.Euler(0.5, 0, 0)), new THREE.Vector3(1, 1, 1)); cr.geometry(jib, M4);
    }
    const hcm = new THREE.Mesh(hc.build(), new THREE.MeshStandardMaterial({ color: 0x8a6a2a, roughness: 0.75 })); hcm.castShadow = hcm.receiveShadow = true; ship.add(hcm);
    const crm = new THREE.Mesh(cr.build(), new THREE.MeshStandardMaterial({ color: 0xd9a417, roughness: 0.6 })); crm.castShadow = true; ship.add(crm);
  } else if (T.cargo === 'tanque') {
    // tuberías de carga longitudinales, colector central y pasarela elevada
    const p = new MeshBatch();
    for (const x of [-3, -1.5, 0, 1.5, 3]) { const g = new THREE.CylinderGeometry(0.35, 0.35, L * 0.66, 8); g.rotateX(Math.PI / 2); g.translate(x, D + 0.8, -L * 0.07); p.geometry(g, new THREE.Matrix4()); }
    p.box(-B / 2 + 3, D, -6, B / 2 - 3, D + 3, 6); p.box(-0.8, D + 2.2, -L * 0.42, 0.8, D + 2.5, L * 0.28);
    const pm = new THREE.Mesh(p.build(), new THREE.MeshStandardMaterial({ color: 0xbdbdb5, roughness: 0.5, metalness: 0.4 })); pm.castShadow = true; ship.add(pm);
  } else if (T.cargo === 'vehiculos') {
    const r = new MeshBatch(); r.box(-B / 2 + 0.5, D - 0.2, -L / 2 + 20, B / 2 - 0.5, D + 0.2, L / 2 - 4);
    const rm = new THREE.Mesh(r.build(), new THREE.MeshStandardMaterial({ color: 0xcfd2d4, roughness: 0.7 })); rm.receiveShadow = true; ship.add(rm);
  }
  // nombre en la proa y la popa
  const nameTex = textTexture([name], { w: 1024, h: 128, color: T.cargo === 'vehiculos' ? '#1d2a3a' : '#f2f2ee', font: 'bold 88px Arial', key: 'nombreBuque:' + name + T.cargo });
  const nameMat = new THREE.MeshBasicMaterial({ map: nameTex, transparent: true, toneMapped: true });
  for (const s of [-1, 1]) { const n = new THREE.Mesh(new THREE.PlaneGeometry(16, 2), nameMat); n.position.set(s * (B / 2 * 0.62 + 0.4), D - 2.6, -L / 2 + 22); n.rotation.y = s * Math.PI / 2 - s * 0.32; ship.add(n); }
  const st = new THREE.Mesh(new THREE.PlaneGeometry(14, 1.8), nameMat); st.position.set(0, D - 3, L / 2 + 0.05); ship.add(st);
  ship.userData.chocks = { bowP: new THREE.Vector3(-B / 2 + 1.5, D + 0.6, -L / 2 + 22), bowS: new THREE.Vector3(B / 2 - 1.5, D + 0.6, -L / 2 + 22), sternP: new THREE.Vector3(-B / 2 + 1.5, D + 0.6, L / 2 - 12), sternS: new THREE.Vector3(B / 2 - 1.5, D + 0.6, L / 2 - 12) };
  ship.userData.spec = { ...T, name };
  const info = { title: `${T.label} «${name}»`, text: `Buque genérico de la simulación (nombre y colores ficticios): ${L} m de eslora, ${B} m de manga y ${draft} m de calado.` };
  ship.traverse(o => { o.userData.info = info; });
  return ship;
}
