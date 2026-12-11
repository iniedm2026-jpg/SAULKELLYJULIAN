// Estructura de hormigón de las esclusas: muros, nichos de las hojas, fosos de maquinaria, rampa de las locomotoras,
// aletas, ensanche sur, pisos, vías, barandales y equipamiento de los coronamientos.
import * as THREE from 'three';
import { DIM, Z, LANES, GATE_SETS, FLOOR, TOP, wallTop, CONTROL_HOUSE } from '../core/config.js';
import { Batches, profilePrism, polyPrism } from './geom.js';
import { landEdgeX, waterEdgeX } from './terrain.js';
import { textTexture } from './textures.js';

const BOTTOM = -15.5;
import { tunnelVoids, subtractBoxes } from './galerias.js';
export const RECESS = { back: 21.5, front: 1.2 };
export const PIT = { back: 8.5, front: 0.5, width: 6.0 };
const D = DIM.recessDepth;

// Lista de hojas (una por cada lado de cada par de compuertas en cada vía)
export function leafList() {
  const out = [];
  for (const lane of LANES) for (const set of GATE_SETS) set.pairs.forEach((zP, k) => {
    for (const side of [-1, 1]) { // -1: hoja en el paramento oeste de la cámara (se extiende hacia +x); +1: paramento este
      const face = lane.x + side * DIM.halfChamber;
      out.push({ lane, set, pairIndex: k, zP, side, face, pivotX: face + side * DIM.pivotInset, top: set.leafTop, sill: set.sill,
        id: `${set.id}${set.pairs.length > 1 ? k + 1 : ''}-${lane.id}-${side < 0 ? 'O' : 'E'}` });
    }
  });
  return out;
}

// Vías de las locomotoras (x del eje, tramo en z, cremallera).
// V2: las vías de remolque (con cremallera) van junto al borde de la cámara, como en las fotos 113243 y 115231
// (antes estaban a 4,2 m del borde y cruzaban la rejilla de los fosos). Las de retorno no cambian.
const RE = DIM.rackEdge;
export const TRACKS = [
  { id: 'O-rem', x: -(DIM.sideFace + RE), z0: Z.sideNorth + 4, z1: Z.sideSouth - 4, rack: true, lane: 'O', wall: 'O' },
  { id: 'O-ret', x: -(DIM.sideFace + 10.5), z0: Z.sideNorth + 4, z1: Z.sideSouth - 4, rack: false, wall: 'O' },
  { id: 'C-remO', x: -(DIM.centerWall / 2 - RE), z0: Z.centerNorth + 25, z1: Z.centerSouth - 25, rack: true, lane: 'O', wall: 'C' },
  { id: 'C-ret', x: 0, z0: Z.centerNorth + 25, z1: Z.centerSouth - 25, rack: false, wall: 'C' },
  { id: 'C-remE', x: DIM.centerWall / 2 - RE, z0: Z.centerNorth + 25, z1: Z.centerSouth - 25, rack: true, lane: 'E', wall: 'C' },
  { id: 'E-rem', x: DIM.sideFace + RE, z0: Z.sideNorth + 4, z1: Z.sideSouth - 4, rack: true, lane: 'E', wall: 'E' },
  { id: 'E-ret', x: DIM.sideFace + 10.5, z0: Z.sideNorth + 4, z1: Z.sideSouth - 4, rack: false, wall: 'E' },
];
const HOUSE = CONTROL_HOUSE;
const inHouse = (x, z, m = 0) => Math.abs(x) < HOUSE.halfW + m && z > HOUSE.z0 - m && z < HOUSE.z1 + m;

// Banda que sigue el coronamiento (rieles, cremallera): grosor constante
function band(batch, x0, x1, z0, z1, h, thick) {
  const zs = [z0];
  const a = Math.max(z0, Z.rampStart), b = Math.min(z1, Z.rampEnd);
  if (b > a) { for (let z = a; z < b; z += 1.5) if (z > z0) zs.push(z); zs.push(b); }
  zs.push(z1);
  const uniq = [...new Set(zs)].sort((p, q) => p - q);
  const top = z => wallTop(z) + h, bot = z => wallTop(z) + h - thick;
  for (let i = 0; i < uniq.length - 1; i++) {
    const za = uniq[i], zb = uniq[i + 1], ta = top(za), tb = top(zb), ba = bot(za), bb = bot(zb);
    batch.quad([x0, ta, za], [x0, tb, zb], [x1, tb, zb], [x1, ta, za], [0, 1, 0], [x0, -za], [x0, -zb], [x1, -zb], [x1, -za]);
    batch.quad([x1, bb, zb], [x1, ba, za], [x1, ta, za], [x1, tb, zb], [1, 0, 0], [-zb, 0], [-za, 0], [-za, 1], [-zb, 1]);
    batch.quad([x0, ba, za], [x0, bb, zb], [x0, tb, zb], [x0, ta, za], [-1, 0, 0], [za, 0], [zb, 0], [zb, 1], [za, 1]);
  }
}

const GAL_VOIDS = tunnelVoids();   // v1.5: huecos de las galerías y escaleras (galerias.js)
export function buildLocks(materials, col) {
  const B = new Batches();
  const leaves = leafList();
  const group = new THREE.Group(); group.name = 'esclusas';

  const solid = (x0, y0, z0, x1, y1, z1, { sides = 'wall', top = 'deck', bottom = false, collide = true, walk = true } = {}) => {
    if (x1 - x0 < 1e-3 || z1 - z0 < 1e-3 || y1 - y0 < 1e-3) return;
    B.get(sides).box(x0, y0, z0, x1, y1, z1, bottom ? ['px', 'nx', 'pz', 'nz', 'ny'] : ['px', 'nx', 'pz', 'nz']);
    B.get(top).box(x0, y0, z0, x1, y1, z1, ['py']);
    if (collide) col.addBox(x0, y0, z0, x1, y1, z1, 'muro', walk);
  };

  // ------------------------------------------------------------ Muros longitudinales con nichos y fosos
  const walls = [
    { id: 'O', name: 'Muro lateral oeste', xa: -DIM.sideOuter, xb: -DIM.sideFace, z0: Z.sideNorth, z1: Z.sideSouth },
    { id: 'C', name: 'Muro central', xa: -DIM.centerWall / 2, xb: DIM.centerWall / 2, z0: Z.centerNorth, z1: Z.centerSouth },
    { id: 'E', name: 'Muro lateral este', xa: DIM.sideFace, xb: DIM.sideOuter, z0: Z.sideNorth, z1: Z.sideSouth },
  ];
  for (const w of walls) {
    w.left = leaves.filter(l => Math.abs(l.face - w.xa) < 0.01);
    w.right = leaves.filter(l => Math.abs(l.face - w.xb) < 0.01);
    const cuts = new Set([w.z0, w.z1]);
    for (const zc of [Z.rampStart, Z.rampEnd]) if (zc > w.z0 && zc < w.z1) cuts.add(zc);
    for (const f of [...w.left, ...w.right]) for (const v of [f.zP - RECESS.back, f.zP + RECESS.front, f.zP - PIT.back, f.zP + PIT.front]) cuts.add(v);
    const zs = [...cuts].filter(v => v >= w.z0 && v <= w.z1).sort((a, b) => a - b);
    for (let i = 0; i < zs.length - 1; i++) {
      const za = zs[i], zb = zs[i + 1], mid = (za + zb) / 2;
      if (zb - za < 1e-3) continue;
      if (mid > Z.rampStart && mid < Z.rampEnd) {
        profilePrism(B.get('wall'), B.get('deck'), w.xa, w.xb, za, zb, wallTop, BOTTOM, 1.5, { px: true, nx: true, pz: false, nz: false });
        col.addRamp(w.xa, w.xb, za, zb, BOTTOM, wallTop, 'muro');
        continue;
      }
      const top = wallTop(mid);
      const inR = (arr, a, b) => arr.find(f => mid > f.zP - a && mid < f.zP + b);
      const recL = inR(w.left, RECESS.back, RECESS.front), recR = inR(w.right, RECESS.back, RECESS.front);
      const pitL = inR(w.left, PIT.back, PIT.front), pitR = inR(w.right, PIT.back, PIT.front);
      let s0 = w.xa + (recL ? D : 0), s1 = w.xb - (recR ? D : 0);
      if (pitL) s0 = w.xa + D + PIT.width;
      if (pitR) s1 = w.xb - D - PIT.width;
      if (s1 > s0) for (const q of subtractBoxes({ x0: s0, y0: BOTTOM, z0: za, x1: s1, y1: top, z1: zb }, GAL_VOIDS)) solid(q.x0, q.y0, q.z0, q.x1, q.y1, q.z1);   // v1.5: galerías PE-3/PC-4
      for (const [rec, pit, isLeft] of [[recL, pitL, true], [recR, pitR, false]]) {
        if (!rec) continue;
        const face = isLeft ? w.xa : w.xb, dir = isLeft ? 1 : -1;      // dir: hacia el interior del muro
        // V2: el nicho de la hoja queda cubierto por una chapa de acero a ras del coronamiento (foto 113243).
        // Así la vía de remolque y el paso continúan sin huecos y la hoja abierta se aloja debajo.
        const lx0 = Math.min(face, face + dir * D), lx1 = Math.max(face, face + dir * D);
        B.get('plate').box(lx0, top - DIM.recessPlate, za, lx1, top, zb, ['py', 'ny', 'px', 'nx']);
        col.addBox(lx0, top - DIM.recessPlate, za, lx1, top, zb, 'chapa', true);
        if (pit) {
          // V2: foso de maquinaria cerrado por una losa de hormigón con tapas de registro (antes: rejilla oscura
          // que cubría foso, nicho y rieles). El foso sigue abierto hacia el nicho para que pase la biela.
          const px0 = face + dir * D, px1 = face + dir * (D + PIT.width);
          for (const q of subtractBoxes({ x0: Math.min(px0, px1), y0: BOTTOM, z0: za, x1: Math.max(px0, px1), y1: top - DIM.pitDepth, z1: zb }, GAL_VOIDS)) solid(q.x0, q.y0, q.z0, q.x1, q.y1, q.z1, { top: 'pitFloor' });   // v1.6: nicho PC-4 (piso y peldaño)
          solid(Math.min(px0, px1), top - DIM.pitLid, za, Math.max(px0, px1), top, zb, { bottom: true });
        }
      }
    }
  }

  // ------------------------------------------------------------ Aletas norte y sur (V3: abertura medida en la imagen satelital)
  for (const s of [1, -1]) {
    // aleta norte
    const wingPts = [];
    for (const z of [Z.sideNorth, Z.wingNorthEnd]) wingPts.push([s * waterEdgeX(z), z]);
    const pts = [[s * waterEdgeX(Z.sideNorth), Z.sideNorth], [s * landEdgeX(Z.sideNorth), Z.sideNorth], [s * landEdgeX(Z.wingNorthEnd), Z.wingNorthEnd], [s * waterEdgeX(Z.wingNorthEnd), Z.wingNorthEnd]];
    polyPrism(B.get('wall'), B.get('deck'), pts, BOTTOM, TOP.upper);
    const cx = (pts[0][0] + pts[1][0]) / 2, cz = Z.sideNorth;
    const ex = (pts[2][0] + pts[3][0]) / 2, ez = Z.wingNorthEnd;
    col.addSegment(cx, cz, ex, ez, DIM.sideWallTop * Math.cos(Math.atan2(Math.abs(ex - cx), cz - ez)), BOTTOM, TOP.upper, 'aleta', true);
    // aleta sur (tramos de 5 m)
    const z0 = Z.sideSouth, z1 = Z.basinEnd;
    for (let z = z0; z < z1 - 1e-6; z += 5) {
      const za = z, zb = Math.min(z1, z + 5);
      const q = [[s * waterEdgeX(za), za], [s * landEdgeX(za), za], [s * landEdgeX(zb), zb], [s * waterEdgeX(zb), zb]];
      polyPrism(B.get('wall'), B.get('deck'), q, BOTTOM, TOP.lower);
      const mx0 = s * (waterEdgeX(za) + landEdgeX(za)) / 2, mx1 = s * (waterEdgeX(zb) + landEdgeX(zb)) / 2;
      const ang = Math.atan2(Math.abs(mx1 - mx0), zb - za);
      col.addSegment(mx0, za, mx1, zb, DIM.sideWallTop * Math.cos(ang), BOTTOM, TOP.lower, 'ensanche', true);
    }
  }

  // ------------------------------------------------------------ Pisos y umbrales de las cámaras
  for (const lane of LANES) {
    const x0 = lane.x - DIM.halfChamber - D - 0.5, x1 = lane.x + DIM.halfChamber + D + 0.5;
    const segs = [
      [Z.sideNorth, Z.U2 + RECESS.front, FLOOR.upperSill],
      [Z.U2 + RECESS.front, Z.M2 + RECESS.front, FLOOR.upper],
      [Z.M2 + RECESS.front, Z.sideSouth, FLOOR.lower],
    ];
    for (const [za, zb, y] of segs) { B.get('floor').box(x0, BOTTOM, za, x1, y, zb, ['py', 'pz', 'nz']); }
  }

  // ------------------------------------------------------------ Vías de las locomotoras
  for (const t of TRACKS) {
    for (const off of [-0.762, 0.762]) band(B.get('rail'), t.x + off - 0.04, t.x + off + 0.04, t.z0, t.z1, 0.11, 0.2);
    if (t.rack) {
      // cremallera en su canal de acero oscuro, como en las fotos (dientes sugeridos por el canal ancho)
      band(B.get('slot'), t.x - 0.26, t.x + 0.26, t.z0, t.z1, 0.012, 0.05);
      band(B.get('rack'), t.x - 0.15, t.x + 0.15, t.z0, t.z1, 0.07, 0.15);
    } else band(B.get('slot'), t.x + 0.32, t.x + 0.36, t.z0, t.z1, 0.012, 0.05);
  }

  // ------------------------------------------------------------ V2: canto de acero oxidado en el borde de las cámaras
  // (fotos 110503, 113243, 115231: franja metálica continua en la arista del muro, sin barandal)
  for (const w of walls) {
    const faces = w.id === 'O' ? [[w.xb, -1]] : w.id === 'E' ? [[w.xa, 1]] : [[w.xa, 1], [w.xb, -1]];
    for (const [face, dir] of faces) {
      const a = face, b = face + dir * 0.32;
      band(B.get('coping'), Math.min(a, b), Math.max(a, b) + (dir < 0 ? 0.015 : 0), w.z0, w.z1, 0.018, 0.32);
    }
  }

  // ------------------------------------------------------------ V2: tapas de registro sobre los fosos de maquinaria
  // Chapas grises con borde amarillo pintado, a ras del piso y siempre entre rieles (foto 115231). No se pisan los rieles:
  // quedan entre la vía de remolque (junto al borde) y la vía central/de retorno.
  const hatches = [];
  for (const l of leaves) {
    const top = wallTop(l.zP);
    const xa = l.face + l.side * (D + 0.4), xb = l.face + l.side * (D + 4.4);
    hatches.push([Math.min(xa, xb), Math.max(xa, xb), l.zP - PIT.back + 0.5, l.zP + PIT.front - 0.3, top]);
    const ya = l.face + l.side * (D + 0.6), yb = l.face + l.side * (D + 3.2);
    // v1.5 [SAT Google 2026]: en el muro central, junto a M1, las tapas pequeñas están a 8,7–10,8 m al norte del alero de la
    // caseta (z −20,8…−22,7) y miden ~1,7 m (oeste) y ~2,8 m (este); al norte queda la caseta de escalera PC-4
    if (Math.abs(l.face) < DIM.centerWall && Math.abs(l.zP - Z.M1) < 0.01) hatches.push(l.side > 0 ? [-4.0, -2.3, -22.7, -20.8, top] : [2.1, 4.9, -22.7, -20.8, top]);
    else hatches.push([Math.min(ya, yb), Math.max(ya, yb), l.zP - PIT.back - 3.6, l.zP - PIT.back - 1.0, top]);
  }
  for (let [x0, x1, z0, z1, top] of hatches) {
    if (inHouse(x0, z0, 0.6) || inHouse(x1, z1, 0.6) || inHouse(x0, z1, 0.6) || inHouse(x1, z0, 0.6)) {
      // recortar la parte que queda bajo la caseta de control
      if (Math.min(Math.abs(x0), Math.abs(x1)) < HOUSE.halfW + 0.6) {
        if (z0 < HOUSE.z1 + 0.6 && z1 > HOUSE.z1 + 0.6) z0 = HOUSE.z1 + 0.6;
        else if (z1 > HOUSE.z0 - 0.6 && z0 < HOUSE.z0 - 0.6) z1 = HOUSE.z0 - 0.6;
        else continue;
        if (z1 - z0 < 1.5) continue;
      }
    }
    const e = 0.16;
    B.get('hatch').box(x0, top, z0, x1, top + 0.008, z1, ['py']);
    B.get('hatchBorder').box(x0, top + 0.009, z0, x1, top + 0.011, z0 + e, ['py']);
    B.get('hatchBorder').box(x0, top + 0.009, z1 - e, x1, top + 0.011, z1, ['py']);
    B.get('hatchBorder').box(x0, top + 0.009, z0 + e, x0 + e, top + 0.011, z1 - e, ['py']);
    B.get('hatchBorder').box(x1 - e, top + 0.009, z0 + e, x1, top + 0.011, z1 - e, ['py']);
  }

  // ------------------------------------------------------------ Borde de las cámaras: SIN barandal visible (V2)
  // Las fotos reales (110503, 113243, 115231, 121926) muestran los bordes de las cámaras sin barandal continuo:
  // la vía de remolque corre junto al canto. Para el juego se conserva una barrera de seguridad INVISIBLE en el borde
  // (evita caídas accidentales; no bloquea la cámara en tercera persona) con accesos a las pasarelas de las hojas.
  const gaps = [];  // accesos a las pasarelas de las hojas (los gestiona gates.js)
  const POST = new THREE.BoxGeometry(0.09, 1.1, 0.09);   // postes de los barandales que se conservan (aletas, ensanche, muros guía)
  const _m = new THREE.Matrix4();
  const edgeBarrier = (x, z0, z1, gapList) => {
    const cutsR = [z0];
    for (const g of gapList.filter(g => g > z0 && g < z1).sort((a, b) => a - b)) cutsR.push(g - 1.7, g + 1.7);
    cutsR.push(z1);
    for (let i = 0; i < cutsR.length; i += 2) {
      const a = cutsR[i], b = cutsR[i + 1];
      if (b - a < 0.5) continue;
      let s;
      if (b <= Z.rampStart || a >= Z.rampEnd) s = col.addBox(x - 0.1, wallTop((a + b) / 2), a, x + 0.1, wallTop((a + b) / 2) + 1.6, b, 'borde', false);
      else s = col.addRamp(x - 0.1, x + 0.1, a, b, BOTTOM, z => wallTop(z) + 1.6, 'borde', false);
      if (s) s.noCamera = true;
    }
  };
  for (const lane of LANES) for (const side of [-1, 1]) {
    const face = lane.x + side * DIM.halfChamber;
    const x = face + side * 0.12;                        // sobre el canto, a 12 cm del borde
    const piv = leaves.filter(l => l.lane === lane && l.side === side).map(l => l.zP);
    const isCenter = Math.abs(face) < DIM.centerWall;
    const z0 = isCenter ? Z.centerNorth + 1 : Z.sideNorth, z1 = isCenter ? Z.centerSouth - 1 : Z.sideSouth;
    edgeBarrier(x, z0, z1, piv);
    for (const l of leaves.filter(l => l.lane === lane && l.side === side)) gaps.push({ leaf: l, x, z: l.zP });
  }
  // aletas y ensanche: barandal a lo largo del borde de agua
  const railLine = (p0, p1, top) => {
    const len = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]), n = Math.max(1, Math.round(len / 2.5));
    for (let k = 0; k <= n; k++) { const t = k / n; _m.makeTranslation(p0[0] + (p1[0] - p0[0]) * t, top + 0.55, p0[1] + (p1[1] - p0[1]) * t); B.get('chain').geometry(POST, _m); }
    const yaw = Math.atan2(-(p1[1] - p0[1]), p1[0] - p0[0]);
    for (const h of [0.58, 1.03]) {
      const g = new THREE.BoxGeometry(len, 0.05, 0.05);
      _m.compose(new THREE.Vector3((p0[0] + p1[0]) / 2, top + h, (p0[1] + p1[1]) / 2), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw), new THREE.Vector3(1, 1, 1));
      B.get('chain').geometry(g, _m);
    }
    col.addSegment(p0[0], p0[1], p1[0], p1[1], 0.25, top, top + 2.2, 'baranda', false);
  };
  for (const s of [1, -1]) {
    const off = 0.45;
    railLine([s * (waterEdgeX(Z.sideNorth) + off), Z.sideNorth], [s * (waterEdgeX(Z.wingNorthEnd) + off * 1.41), Z.wingNorthEnd], TOP.upper);
    railLine([s * (waterEdgeX(Z.wingNorthEnd) + 0.3), Z.wingNorthEnd + 0.45], [s * (landEdgeX(Z.wingNorthEnd) - 0.3), Z.wingNorthEnd + 0.45], TOP.upper);
    let prev = null;
    for (let z = Z.sideSouth; z <= Z.basinEnd + 1e-6; z += 5) {
      const p = [s * (waterEdgeX(z) + off * 1.3), z];
      if (prev) railLine(prev, p, TOP.lower);
      prev = p;
    }
    railLine(prev, [s * (waterEdgeX(Z.basinEnd) + off), Z.basinEnd - 0.45], TOP.lower);
    railLine([s * (waterEdgeX(Z.basinEnd) + 0.3), Z.basinEnd - 0.45], [s * (landEdgeX(Z.basinEnd) - 0.3), Z.basinEnd - 0.45], TOP.lower);
  }
  // extremos de los muros guía centrales
  for (const zEnd of [Z.centerNorth + 0.45, Z.centerSouth - 0.45]) {
    const t = wallTop(zEnd);
    railLine([-DIM.centerWall / 2 + 0.3, zEnd], [DIM.centerWall / 2 - 0.3, zEnd], t);
  }

  // ------------------------------------------------------------ Defensas amarillas, bolardos y rótulos de distancia (pies)
  const capGeo = new THREE.BoxGeometry(0.16, 1.5, 0.9), capTop = new THREE.BoxGeometry(0.55, 0.06, 0.9);
  const bitt = new THREE.CylinderGeometry(0.22, 0.26, 0.55, 12);
  const pivZ = leaves.map(l => l.zP);
  const nearGate = z => pivZ.some(p => z > p - RECESS.back - 1 && z < p + RECESS.front + 1);
  for (const lane of LANES) for (const side of [-1, 1]) {
    const face = lane.x + side * DIM.halfChamber, isCenter = Math.abs(face) < DIM.centerWall;
    const z0 = isCenter ? Z.centerNorth + 6 : Z.sideNorth + 6, z1 = isCenter ? Z.centerSouth - 6 : Z.sideSouth - 6;
    for (let z = z0; z < z1; z += 24) {
      if (nearGate(z) || (z > Z.rampStart - 2 && z < Z.rampEnd + 2)) continue;
      const t = wallTop(z);
      _m.makeTranslation(face - side * 0.06, t - 0.7, z); B.get('yellow').geometry(capGeo, _m);
      _m.makeTranslation(face + side * 0.2, t + 0.03, z); B.get('yellow').geometry(capTop, _m);
      // V2: bolardo fuera de la vía de remolque (antes quedaba sobre ella)
      const bx = face + side * 3.5;
      if (inHouse(bx, z + 6, 1.0) || nearGate(z + 6)) continue;
      _m.makeTranslation(bx, t + 0.27, z + 6); B.get('black').geometry(bitt, _m);
      col.addBox(bx - 0.25, t, z + 5.75, bx + 0.25, t + 0.55, z + 6.25, 'bolardo', true);
    }
  }
  // rótulos de distancia (pies desde la compuerta aguas arriba de cada cámara), como en el modelo
  const FEET = [110, 205, 305, 400, 520, 630, 720, 830, 935, 1040];
  const signGroups = new Map();
  const postGeo = new THREE.CylinderGeometry(0.05, 0.05, 2.2, 6);
  const boardGeo = new THREE.PlaneGeometry(1.1, 0.55);
  for (const lane of LANES) for (const side of [-1, 1]) {
    const face = lane.x + side * DIM.halfChamber;
    for (const zStart of [Z.U2, Z.M2]) {
      for (const f of FEET) {
        const z = zStart + RECESS.front + 2 + f * 0.3048;
        if (z > (zStart === Z.U2 ? Z.M1 - RECESS.back : Z.L1 - RECESS.back) - 2) continue;
        if (nearGate(z) || (z > Z.rampStart - 3 && z < Z.rampEnd + 3)) continue;
        const t = wallTop(z), x = face + side * 3.6;   // V2: poste fuera de la vía de remolque (foto 110625)
        if (inHouse(x, z, 1.0)) continue;
        _m.makeTranslation(x, t + 1.1, z); B.get('pole').geometry(postGeo, _m);
        if (!signGroups.has(f)) signGroups.set(f, []);
        signGroups.get(f).push({ x: x - side * 0.03, y: t + 1.95, z, rot: side < 0 ? Math.PI / 2 : -Math.PI / 2 });
      }
    }
  }
  for (const [f, list] of signGroups) {
    const tex = textTexture([String(f)], { w: 256, h: 128, bg: '#f2c111', color: '#111', font: 'bold 88px Arial', key: 'pies' + f });
    const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6, side: THREE.DoubleSide });
    const b = new THREE.Group();
    const geos = list.map(p => { const g = boardGeo.clone(); g.rotateY(p.rot); g.translate(p.x, p.y, p.z); return g; });
    const merged = mergeSimple(geos);
    const m = new THREE.Mesh(merged, mat); m.castShadow = true; m.receiveShadow = true;
    group.add(m);
  }

  // ------------------------------------------------------------ Torres de iluminación
  const lampHeads = [];
  const mastGeo = new THREE.CylinderGeometry(0.16, 0.3, 24, 10); mastGeo.translate(0, 12, 0);
  const crown = new THREE.CylinderGeometry(1.1, 1.1, 0.25, 12); crown.translate(0, 24.1, 0);
  const lampGeo = new THREE.BoxGeometry(0.55, 0.35, 0.8);
  const mastPos = [];
  for (let z = Z.sideNorth + 30; z < Z.sideSouth - 10; z += 72) { mastPos.push([-(DIM.sideOuter - 2.2), z], [DIM.sideOuter - 2.2, z + 36]); }
  for (let z = Z.centerNorth + 60; z < Z.centerSouth - 30; z += 80) mastPos.push([2.45, z]);
  for (const [x, z] of mastPos) {
    if (nearGate(z) && Math.abs(x) < 5) continue;
    if (inHouse(x, z, 3)) continue; // caseta de control
    const t = wallTop(z);
    _m.makeTranslation(x, t, z); B.get('pole').geometry(mastGeo, _m); B.get('pole').geometry(crown, _m);
    for (let k = 0; k < 4; k++) {
      const a = k * Math.PI / 2 + Math.PI / 4;
      _m.makeTranslation(x + Math.cos(a) * 0.85, t + 23.8, z + Math.sin(a) * 0.85); B.get('lamp').geometry(lampGeo, _m);
    }
    lampHeads.push(new THREE.Vector3(x, t + 23.6, z));
    col.addBox(x - 0.3, t, z - 0.3, x + 0.3, t + 24, z + 0.3, 'poste', false);
  }

  const meshes = B.toMeshes({
    wall: materials.wall, deck: materials.deck, pitFloor: materials.floor, floor: materials.floor,
    steelDark: materials.steelDark, rail: materials.rail, rack: materials.rack, slot: materials.slot, chain: materials.chain,
    yellow: materials.yellow, black: materials.black, pole: materials.pole, lamp: materials.lampGlow,
    plate: materials.rustPlate, coping: materials.coping, hatch: materials.hatch, hatchBorder: materials.hatchBorder,
  });
  for (const m of meshes) {
    if (m.name === 'lote:floor') { m.castShadow = false; }
    if (m.name === 'lote:lamp' || m.name === 'lote:hatch' || m.name === 'lote:hatchBorder') m.castShadow = false;
    group.add(m);
  }
  return { group, leaves, gaps, walls, lampHeads };
}

function mergeSimple(geos) {
  let total = 0; for (const g of geos) total += (g.index ? g.toNonIndexed() : g).attributes.position.count;
  const pos = new Float32Array(total * 3), nor = new Float32Array(total * 3), uv = new Float32Array(total * 2);
  let o = 0;
  for (let g of geos) {
    if (g.index) g = g.toNonIndexed();
    pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); uv.set(g.attributes.uv.array, o * 2);
    o += g.attributes.position.count;
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  out.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  out.computeBoundingSphere();
  return out;
}
export { mergeSimple };
