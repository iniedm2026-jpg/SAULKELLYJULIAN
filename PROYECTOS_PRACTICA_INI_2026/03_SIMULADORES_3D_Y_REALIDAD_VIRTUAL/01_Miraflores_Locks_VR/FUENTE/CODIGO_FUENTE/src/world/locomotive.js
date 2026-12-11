// Locomotora de remolque ("mula") sobre los muros: cabina central, capós laterales, plataformas con barandas,
// cabrestantes para los cables, bogíes y luces. Proporciones aproximadas de las unidades actuales [EST].
// V4.2 · Acabados según la foto de dominio público de la mula 119 en Miraflores (Flickr, 08-04-2025): acero inoxidable sin
// pintar, banda inferior gris azulada, topes circulares amarillos, barandas tubulares de acero con pasamanos intermedio,
// visera negra sobre las ventanas de los extremos de la cabina y placa blanca con el número también en el frente.
// La disposición general (cabina central, capós y tambores) no se modificó: no hay suficientes vistas para verificarla.
import * as THREE from 'three';
import { MeshBatch } from './geom.js';
import { textTexture } from './textures.js';
import { wallTop } from '../core/config.js';
import { TRACKS } from './locks.js';

let proto = null;
export const LOCO = { length: 15.2, width: 3.2, height: 5.45 };   // V5.0: cabina central alta (referencia 09)

// V5.0 · Locomotora reconstruida según la referencia 09 del paquete (perfil lateral): bastidor profundo con los extremos
// inclinados, dos bogíes con cajas de grasa, resortes y la caja de la cremallera, cabina central alta con puerta y
// ventana de esquinas redondeadas, capós más bajos con rejillas de ventilación, casetas de los cabrestantes en ambos
// extremos con alero y salida del cable, escaleras en los extremos y bajo la puerta, barandas y topes. Las ruedas giran
// según el avance. Acabado (acero inoxidable, bastidor gris azulado, topes amarillos) según la foto de la mula 119.
// Es una guía visual, no un plano: medidas [EST] proporcionadas a 15,2 m de largo.
function buildProto(materials) {
  const body = new MeshBatch(), dark = new MeshBatch(), glass = new MeshBatch(), yel = new MeshBatch(), rail = new MeshBatch(), white = new MeshBatch(), frame = new MeshBatch(), rubber = new MeshBatch();
  const HL = LOCO.length / 2, yF = 1.3;
  const g = new THREE.Group();
  const side = sx => (sx < 0 ? 'nx' : 'px');
  // bastidor: perfil lateral (z, y) con los extremos inclinados, extruido en el ancho
  {
    const s = new THREE.Shape(); s.moveTo(-HL, yF); s.lineTo(HL, yF); s.lineTo(HL, 1.05); s.lineTo(HL - 1.35, 0.78); s.lineTo(-HL + 1.35, 0.78); s.lineTo(-HL, 1.05); s.closePath();
    const e = new THREE.ExtrudeGeometry(s, { depth: 3.0, bevelEnabled: false }); e.rotateY(Math.PI / 2); e.translate(-1.5, 0, 0); frame.geometry(e, new THREE.Matrix4());
  }
  dark.box(-1.52, yF - 0.04, -HL, 1.52, yF + 0.04, HL);                                   // chapa de la plataforma (bordes)
  // bogíes: largueros, cajas de grasa, resortes, caja de la cremallera y ruedas (mallas propias para girar)
  const wheelGeo = new THREE.CylinderGeometry(0.45, 0.45, 0.16, 22); wheelGeo.rotateZ(Math.PI / 2);
  const wheelMat = new THREE.MeshStandardMaterial({ color: 0x2b2d2f, roughness: 0.45, metalness: 0.7 });
  for (const zc of [-4.0, 4.0]) {
    for (const sx of [-1, 1]) {
      dark.box(sx * 0.98 - 0.12, 0.42, zc - 1.75, sx * 0.98 + 0.12, 0.92, zc + 1.75);
      for (const dz of [-0.95, 0.95]) {
        dark.box(sx * 1.0 - 0.26, 0.28, zc + dz - 0.28, sx * 1.0 + 0.26, 0.72, zc + dz + 0.28);
        const sp = new THREE.CylinderGeometry(0.11, 0.11, 0.42, 10); sp.translate(sx * 1.0, 0.95, zc + dz); yel.geometry(sp, new THREE.Matrix4());
        const w = new THREE.Mesh(wheelGeo, wheelMat); w.name = 'rueda'; w.position.set(sx * 0.72, 0.45, zc + dz); w.castShadow = true; g.add(w);
      }
      dark.box(sx * 1.08 - 0.08, 0.98, zc - 0.5, sx * 1.08 + 0.08, 1.22, zc + 0.5);
    }
    dark.box(-0.55, 0.12, zc - 0.55, 0.55, 0.55, zc + 0.55);                               // caja del piñón de cremallera
    dark.box(-1.0, 0.92, zc - 0.25, 1.0, 1.05, zc + 0.25);
  }
  // capós con cantos achaflanados (sección extruida a lo largo de z) y rejillas en grupos de tres
  const hoodSec = new THREE.Shape(); hoodSec.moveTo(-1.2, 0); hoodSec.lineTo(1.2, 0); hoodSec.lineTo(1.2, 1.75); hoodSec.lineTo(0.95, 2.0); hoodSec.lineTo(-0.95, 2.0); hoodSec.lineTo(-1.2, 1.75); hoodSec.closePath();
  for (const [z0, z1] of [[-5.8, -1.3], [1.3, 5.8]]) {
    const e = new THREE.ExtrudeGeometry(hoodSec, { depth: z1 - z0, bevelEnabled: false }); e.translate(0, yF, z0); body.geometry(e, new THREE.Matrix4());
    for (const sx of [-1, 1]) for (const zg of [z0 + 0.9, z0 + 2.6]) for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++)
      dark.box(sx * 1.2 - 0.012, yF + 1.05 + r * 0.17, zg + c * 0.55, sx * 1.2 + 0.012, yF + 1.13 + r * 0.17, zg + c * 0.55 + 0.42, [side(sx)]);
  }
  // casetas de los cabrestantes (extremos) con alero, salida del cable, faro, escaleras, topes y estribos
  for (const s of [-1, 1]) {
    const z0 = Math.min(s * 5.8, s * 7.35), z1 = Math.max(s * 5.8, s * 7.35);
    body.box(-1.5, yF, z0, 1.5, 3.75, z1);
    white.box(-1.62, 3.75, z0 - 0.12, 1.62, 3.9, z1 + 0.12);
    if (s > 0) dark.box(-0.55, 2.55, z1, 0.55, 3.05, z1 + 0.02, ['pz']); else dark.box(-0.55, 2.55, z0 - 0.02, 0.55, 3.05, z0, ['nz']);
    const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.1, 14), new THREE.MeshStandardMaterial({ color: 0xfff3d0, emissive: 0xfff0c0, emissiveIntensity: 1.2 }));
    lamp.rotation.x = Math.PI / 2; lamp.position.set(0.95, 2.3, s * 7.4); g.add(lamp);
    for (const sx of [-1, 1]) {
      const x = sx * 1.53, za = Math.min(s * 6.0, s * 6.45), zb = Math.max(s * 6.0, s * 6.45);
      for (const zz of [za, zb]) rail.box(x - 0.03, 0.3, zz - 0.03, x + 0.03, 3.4, zz + 0.03);
      for (let y = 0.45; y < 3.3; y += 0.32) rail.box(x - 0.025, y, za, x + 0.025, y + 0.04, zb);
    }
    for (const bx of [-0.95, 0.95]) {
      const bf = new THREE.CylinderGeometry(0.34, 0.34, 0.14, 20); bf.rotateX(Math.PI / 2); yel.geometry(bf, new THREE.Matrix4().makeTranslation(bx, 1.0, s * (HL + 0.32)));
      const st = new THREE.CylinderGeometry(0.1, 0.1, 0.3, 10); st.rotateX(Math.PI / 2); frame.geometry(st, new THREE.Matrix4().makeTranslation(bx, 1.0, s * (HL + 0.12)));
    }
    if (s > 0) rubber.box(-0.25, 0.85, HL, 0.25, 1.15, HL + 0.45); else rubber.box(-0.25, 0.85, -HL - 0.45, 0.25, 1.15, -HL);
    if (s > 0) dark.box(-1.45, 0.28, HL - 1.8, 1.45, 0.34, HL - 1.2); else dark.box(-1.45, 0.28, -HL + 1.2, 1.45, 0.34, -HL + 1.8);
  }
  // cabina central alta: ventanas frontales con visera, techo con alero y equipo de aire acondicionado
  const cz0 = -1.3, cz1 = 1.3, yT = 4.9;
  body.box(-1.5, yF, cz0, 1.5, yT, cz1);
  white.box(-1.62, yT, cz0 - 0.12, 1.62, yT + 0.16, cz1 + 0.12);
  white.box(-0.8, yT + 0.16, -0.7, 0.8, yT + 0.55, 0.5);
  glass.box(-1.25, 3.4, cz0 - 0.03, -0.06, 4.55, cz0, ['nz']); glass.box(0.06, 3.4, cz0 - 0.03, 1.25, 4.55, cz0, ['nz']);
  glass.box(-1.25, 3.4, cz1, -0.06, 4.55, cz1 + 0.03, ['pz']); glass.box(0.06, 3.4, cz1, 1.25, 4.55, cz1 + 0.03, ['pz']);
  dark.box(-1.3, 4.55, cz0 - 0.35, 1.3, 4.65, cz0); dark.box(-1.3, 4.55, cz1, 1.3, 4.65, cz1 + 0.35);
  // puerta con ventana de esquinas redondeadas en cada costado, manija, escalera y asideros
  const winShape = new THREE.Shape(); { const w = 0.36, h = 0.6, r = 0.18; winShape.moveTo(-w + r, -h); winShape.lineTo(w - r, -h); winShape.quadraticCurveTo(w, -h, w, -h + r); winShape.lineTo(w, h - r); winShape.quadraticCurveTo(w, h, w - r, h); winShape.lineTo(-w + r, h); winShape.quadraticCurveTo(-w, h, -w, h - r); winShape.lineTo(-w, -h + r); winShape.quadraticCurveTo(-w, -h, -w + r, -h); }
  const winGeo = new THREE.ShapeGeometry(winShape, 6);
  for (const sx of [-1, 1]) {
    const dz0 = -1.05, dz1 = -0.05;
    dark.box(sx * 1.5 - 0.012, 1.35, dz0, sx * 1.5 + 0.012, 4.6, dz0 + 0.06, [side(sx)]);
    dark.box(sx * 1.5 - 0.012, 1.35, dz1 - 0.06, sx * 1.5 + 0.012, 4.6, dz1, [side(sx)]);
    dark.box(sx * 1.5 - 0.012, 4.54, dz0, sx * 1.5 + 0.012, 4.6, dz1, [side(sx)]);
    const wm = new THREE.Mesh(winGeo, materials.glass); wm.position.set(sx * 1.515, 3.8, (dz0 + dz1) / 2); wm.rotation.y = sx * Math.PI / 2; g.add(wm);
    dark.box(sx * 1.5 - 0.02, 2.6, dz1 - 0.2, sx * 1.5 + 0.02, 2.7, dz1 - 0.12, [side(sx)]);
    const zl0 = dz0 + 0.15, zl1 = dz1 - 0.15, x = sx * 1.56;
    for (const zz of [zl0, zl1]) rail.box(x - 0.03, 0.25, zz - 0.03, x + 0.03, 2.4, zz + 0.03);
    for (let y = 0.35; y < yF; y += 0.3) rail.box(x - 0.025, y, zl0, x + 0.025, y + 0.04, zl1);
  }
  // barandas a lo largo de los capós (pasillos laterales)
  for (const sx of [-1, 1]) for (const [za, zb] of [[-5.75, -1.35], [1.35, 5.75]]) {
    const x = sx * 1.45;
    for (const z of [za, (za + zb) / 2, zb]) rail.box(x - 0.025, yF, z - 0.025, x + 0.025, yF + 1.05, z + 0.025);
    rail.box(x - 0.025, yF + 1.0, za, x + 0.025, yF + 1.05, zb); rail.box(x - 0.02, yF + 0.5, za, x + 0.02, yF + 0.54, zb);
  }
  const add = (b, m) => { const me = new THREE.Mesh(b.build(), m); me.castShadow = true; me.receiveShadow = true; g.add(me); };
  const silver = new THREE.MeshStandardMaterial({ color: 0xa9aeb2, roughness: 0.34, metalness: 0.78 });
  const blueGray = new THREE.MeshStandardMaterial({ color: 0x5f7186, roughness: 0.55, metalness: 0.3 });
  add(body, silver); add(dark, materials.steelDark); add(glass, materials.glass); add(yel, materials.yellow); add(rail, silver); add(white, materials.white); add(frame, blueGray);
  add(rubber, new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 0.9 }));
  [0xd02020, 0xe0a010, 0x20b040].forEach((c, i) => {
    const l = new THREE.Mesh(new THREE.SphereGeometry(0.09, 8, 6), new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 1.5 }));
    l.position.set(0.5 + i * 0.25, yT + 0.25, 0.95); g.add(l);
  });
  return g;
}

export function createLocomotive(materials, number = 128) {
  if (!proto) proto = buildProto(materials);
  const g = proto.clone();
  const tex = textTexture([String(number)], { w: 256, h: 256, bg: '#f4f4f2', color: '#14306b', font: 'bold 150px Arial', key: 'loco' + number });   // V5.0: solo el número (sin rótulos institucionales)
  const plate = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6 });
  for (const s of [-1, 1]) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.6), plate);
    p.position.set(s * 1.515, 3.6, 0.65); p.rotation.y = s * Math.PI / 2; g.add(p);
    const f = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.5), plate);                      // placa en la caseta del extremo
    f.position.set(-0.85, 3.3, s * 7.37); f.rotation.y = s > 0 ? 0 : Math.PI; g.add(f);
  }
  g.userData = { kind: 'loco', info: { title: `Locomotora de remolque Nº ${number}`, text: 'Las "mulas" circulan sobre los muros y mantienen el buque centrado con cables de acero; usan una cremallera central para la tracción, también en la rampa entre niveles.' } };
  g.traverse(o => { o.userData.info = g.userData.info; });
  return g;
}

// Coloca la locomotora sobre su vía en la posición z (con cabeceo en la rampa)
export function placeOnTrack(loco, track, z, facingNorth = true) {
  const zc = Math.max(track.z0 + 8, Math.min(track.z1 - 8, z));
  const za = zc - 4.4, zb = zc + 4.4, ya = wallTop(za), yb = wallTop(zb);
  loco.position.set(track.x, (ya + yb) / 2 + 0.12, zc);
  // V5.0: las ruedas giran según el avance sobre la vía
  const ud = loco.userData; if (!ud.wheels) { ud.wheels = []; loco.traverse(o => { if (o.name === 'rueda') ud.wheels.push(o); }); }
  if (ud.lastZ !== undefined && Math.abs(zc - ud.lastZ) < 20) { const a = (zc - ud.lastZ) / 0.45 * (facingNorth ? 1 : -1); for (const w of ud.wheels) w.rotation.x += a; }
  ud.lastZ = zc;
  loco.rotation.set(Math.atan2(yb - ya, zb - za) * -1, facingNorth ? 0 : Math.PI, 0, 'YXZ');
  if (!facingNorth) loco.rotation.x = -loco.rotation.x;
  return zc;
}

// ---------------------------------------------------------------- V2 · Ocupación de vías
// Cada locomotora (estacionada o en movimiento) ocupa un tramo [z - L/2, z + L/2] de su vía. El registro impide que
// dos unidades compartan espacio: las móviles se detienen antes de invadir el tramo de otra (margen visual incluido),
// y no se puede crear una unidad sobre otra. Resuelve el ERROR 03 (locomotoras superpuestas): en la V1 había unidades
// estacionadas sobre las vías de remolque y las del tránsito de ejemplo las atravesaban.
export const LOCO_GAP = LOCO.length + 4.0;   // distancia mínima entre centros de dos locomotoras en la misma vía (m)

export class TrackRegistry {
  constructor() { this.units = []; }
  add(unit) { this.units.push(unit); return unit; }            // unit: { track, z, mesh, kind }
  remove(unit) { const i = this.units.indexOf(unit); if (i >= 0) this.units.splice(i, 1); }
  others(unit, trackId) { return this.units.filter(u => u !== unit && u.track.id === trackId); }
  // ¿Cabe una locomotora centrada en z sobre la vía (sin solapar a ninguna otra)?
  isFree(track, z, unit = null) { return this.others(unit, track.id).every(u => Math.abs(u.z - z) >= LOCO_GAP - 1e-6); }
  // Limita el avance de 'unit' desde su z actual hacia 'target' para no acercarse a menos de LOCO_GAP de otra
  clampMove(unit, target) {
    let lo = -Infinity, hi = Infinity;
    for (const u of this.others(unit, unit.track.id)) {
      if (u.z >= unit.z) hi = Math.min(hi, u.z - LOCO_GAP); else lo = Math.max(lo, u.z + LOCO_GAP);
    }
    return Math.max(lo, Math.min(hi, target));
  }
  // Distancia mínima entre centros de dos unidades de la misma vía (para las pruebas)
  minSeparation() {
    let m = Infinity;
    for (let i = 0; i < this.units.length; i++) for (let j = i + 1; j < this.units.length; j++) {
      const a = this.units[i], b = this.units[j];
      if (a.track.id === b.track.id) m = Math.min(m, Math.abs(a.z - b.z));
    }
    return m;
  }
}
export const trackRegistry = new TrackRegistry();

// Locomotoras estacionadas: SOLO en vías de retorno (sin cremallera), nunca en las de remolque que usan los tránsitos,
// con separación verificada al crearlas.
export function parkedLocomotives(materials, registry = trackRegistry) {
  const group = new THREE.Group(); group.name = 'locomotoras';
  const spots = [['O-ret', -260, 112], ['O-ret', -60, 119], ['E-ret', 230, 124], ['C-ret', -420, 131], ['E-ret', -110, 128], ['E-ret', 180, 137], ['O-ret', 300, 142], ['C-ret', 470, 146]];
  for (const [id, z, n] of spots) {
    const tr = TRACKS.find(t => t.id === id);
    if (tr.rack) { console.warn('Locomotora estacionada sobre vía de remolque descartada:', id); continue; }
    const zc = Math.max(tr.z0 + 8, Math.min(tr.z1 - 8, z));
    if (!registry.isFree(tr, zc)) { console.warn('Posición de estacionamiento ocupada descartada:', id, z); continue; }
    const l = createLocomotive(materials, n);
    placeOnTrack(l, tr, zc, n % 2 === 0);
    registry.add({ track: tr, z: zc, mesh: l, kind: 'estacionada' });
    group.add(l);
  }
  return group;
}
