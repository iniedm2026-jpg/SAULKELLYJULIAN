// v1.5 · Detalles del coronamiento del muro central junto a la caseta de control (comparación 03_JUEGO_VISTA_AEREA_CENTRO
// _ESCLUSA ↔ 04_SATELITAL_GOOGLE_CENTRO_ESCLUSA del paquete v1.5, recorte satelital calibrado con el par de tapas grandes de
// M1 —7,0 m, 27,9 px/m— y, a lo ancho, con los dos paramentos del muro —18,3 m, 27,0 px/m—; el perfil transversal confirma
// la vía central de retorno en x ≈ 0 ± 0,3 m, como en el juego) y la foto 15_FOTO_LIMPIA_MIRAFLORES_REFERENCIA. Distancias
// «d» medidas hacia el norte desde el borde norte del alero de la caseta (z = −11,8): z = −11,8 − d; x desde el eje del muro.
//  · tapas de registro planas con borde amarillo (mismo material que las tapas sobre los fosos): alargadas a d 20,6–22,6 a
//    ambos lados y una grande al este a d 25,8–31,0;
//  · equipos bajos [alturas EST; la foto 15 muestra sólo objetos bajos]: registro elevado gris (d 24,0–25,4), caja de
//    equipo oscura (d 25,4–27,6) y gabinete blanco (d 27,6–30,8) al oeste; gabinetes blancos pequeños al este (d 15,8–17,6);
//    gabinete azul (d 36,2–38,0; foto 15: caja azul sobre el muro central) y tapas redondas oscuras (d 12,2–14,7 y 18,1–20,1
//    al este; d 34,1–35,8 al oeste);
//  · capa de manchas, desgaste, escurrimientos de óxido y goteo de aceite junto a las vías (variación del concreto que se ve
//    en el satélite), recortada sobre el hueco de la escalera PC-4.
// Todo queda fuera del gálibo de las locomotoras (vías x = −7,5 / 0 / 7,5; cajas a ±1,6 m) y lejos de los bolardos.
import * as THREE from 'three';
import { MeshBatch } from './geom.js';
import { TOP, DIM } from '../core/config.js';
import { TUNNELS } from './galerias.js';

const Y = TOP.upper;
const zd = d => -11.8 - d;                                   // d: metros al norte del alero norte de la caseta
export const CENTER_HATCHES = [                              // [x0, x1, z0, z1]
  [-5.3, -1.1, zd(22.6), zd(20.6)], [1.6, 5.8, zd(22.6), zd(20.6)], [3.25, 5.8, zd(31.0), zd(25.8)],
];
const BOXES = [                                              // [x0, x1, z0, z1, alto, tipo]
  [-3.8, -1.65, zd(25.4), zd(24.0), 0.35, 'registro'],
  [-5.45, -3.05, zd(27.6), zd(25.4), 0.9, 'oscuro'],
  [-5.45, -3.05, zd(30.8), zd(27.6), 1.35, 'blanco'],
  [2.5, 3.3, zd(17.6), zd(15.8), 1.15, 'blanco'], [3.45, 4.15, zd(17.4), zd(16.0), 1.0, 'blanco'],
  [-4.15, -2.5, zd(38.0), zd(36.2), 1.2, 'azul'],
];
const ROUND = [[2.5, zd(13.45), 0.92], [2.6, zd(19.1), 0.7], [-3.15, zd(34.95), 0.82]];   // [x, z, radio]

function decalTexture(x0, x1, z0, z1, seed) {
  const ppm = 14, W = Math.round((x1 - x0) * ppm), H = Math.round((z1 - z0) * ppm);
  const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const X = x => (x - x0) * ppm, Zp = z => (z - z0) * ppm;
  // manchas (humedad, polvo) y zonas más claras por desgaste: degradados de borde difuso, sin contornos
  const blob = (x, y, r, rgb, a, sy = 1, rot = 0) => {
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(1, sy);
    const gr = g.createRadialGradient(0, 0, 0, 0, 0, r); gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(0.55, `rgba(${rgb},${a * 0.55})`); gr.addColorStop(1, `rgba(${rgb},0)`);
    g.fillStyle = gr; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); g.restore();
  };
  for (let i = 0; i < (W * H) / 1400; i++) { const r = 6 + rnd() * 34; if (rnd() < 0.72) blob(rnd() * W, rnd() * H, r, '70,60,48', 0.05 + rnd() * 0.07, 0.4 + rnd() * 0.6, rnd() * 3); else blob(rnd() * W, rnd() * H, r, '232,228,220', 0.05 + rnd() * 0.06, 0.4 + rnd() * 0.6, rnd() * 3); }
  // goteo de aceite y grasa sobre el eje de las vías (x = −7,5 / 0 / 7,5): manchas pequeñas y dispersas
  for (const xv of [-7.5, 0, 7.5]) for (let i = 0; i < H / 14; i++) blob(X(xv) + (rnd() - 0.5) * 12, rnd() * H, 2 + rnd() * 7, '28,25,22', 0.06 + rnd() * 0.1, 1 + rnd() * 1.5);
  // escurrimientos de óxido junto a los bordes (defensas y chapas de los nichos)
  for (const xe of [-9.0, 9.0]) for (let i = 0; i < H / 40; i++) { const zz = rnd() * H; g.fillStyle = `rgba(120,66,30,${0.06 + rnd() * 0.1})`; g.fillRect(X(xe) - 6 + (xe > 0 ? -10 : 0), zz, 16, 6 + rnd() * 30); }
  // puntos oscuros y fisuras finas
  for (let i = 0; i < (W * H) / 520; i++) { g.fillStyle = `rgba(30,30,30,${0.1 + rnd() * 0.18})`; g.fillRect(rnd() * W, rnd() * H, 1 + rnd() * 2, 1 + rnd() * 2); }
  g.strokeStyle = 'rgba(35,35,35,0.15)'; g.lineWidth = 1;
  for (let i = 0; i < H / 60; i++) { let x = rnd() * W, y = rnd() * H; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (rnd() - 0.5) * 30; y += (rnd() - 0.3) * 24; g.lineTo(x, y); } g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

export function buildCenterDetails(materials, col) {
  const group = new THREE.Group(); group.name = 'Detalles del muro central (v1.5)';
  const B = {}; const b = k => B[k] || (B[k] = new MeshBatch());
  // ---- tapas de registro (planas, a ras): placa gris y borde amarillo pintado, como las de los fosos
  for (const [x0, x1, z0, z1] of CENTER_HATCHES) {
    const e = 0.16;
    b('hatch').box(x0, Y, z0, x1, Y + 0.008, z1, ['py']);
    for (const [a0, a1, c0, c1] of [[x0, x1, z0, z0 + e], [x0, x1, z1 - e, z1], [x0, x0 + e, z0 + e, z1 - e], [x1 - e, x1, z0 + e, z1 - e]]) b('border').box(a0, Y + 0.009, c0, a1, Y + 0.011, c1, ['py']);
    const n = Math.max(2, Math.round((x1 - x0) / 1.1));                                  // juntas entre segmentos de la tapa (foto 15)
    for (let k = 1; k < n; k++) { const x = x0 + (x1 - x0) * k / n; b('seam').box(x - 0.012, Y + 0.0085, z0 + e, x + 0.012, Y + 0.0095, z1 - e, ['py']); }
  }
  // ---- equipos bajos: gabinetes y cajas sobre una base de concreto, con juntas de puertas y tapa con vuelo
  for (const [x0, x1, z0, z1, h, kind] of BOXES) {
    if (kind === 'registro') {                                                           // registro elevado de concreto con tapa
      b('conc').box(x0, Y, z0, x1, Y + h, z1, ['py', 'px', 'nx', 'pz', 'nz']);
      b('hatch').box(x0 + 0.12, Y + h, z0 + 0.12, x1 - 0.12, Y + h + 0.01, z1 - 0.12, ['py']);
      col.addBox(x0, Y, z0, x1, Y + h, z1, 'registro', true); continue;
    }
    const mat = kind === 'oscuro' ? 'dark' : kind === 'azul' ? 'blue' : 'white';
    b('conc').box(x0 - 0.06, Y, z0 - 0.06, x1 + 0.06, Y + 0.12, z1 + 0.06, ['py', 'px', 'nx', 'pz', 'nz']);   // base
    b(mat).box(x0, Y + 0.12, z0, x1, Y + h - 0.05, z1, ['px', 'nx', 'pz', 'nz']);
    b(mat).box(x0 - 0.04, Y + h - 0.05, z0 - 0.04, x1 + 0.04, Y + h, z1 + 0.04);       // tapa con vuelo
    // juntas de puertas en las caras largas (x) y rejillas de ventilación
    for (const [x, s] of [[x0 - 0.004, -1], [x1 + 0.004, 1]]) {
      const zm = (z0 + z1) / 2;
      b('seamV').box(Math.min(x, x + s * 0.004), Y + 0.2, zm - 0.006, Math.max(x, x + s * 0.004), Y + h - 0.12, zm + 0.006, [s > 0 ? 'px' : 'nx']);
      for (const zz of [z0 + 0.12, z1 - 0.13]) b('seamV').box(Math.min(x, x + s * 0.004), Y + 0.2, zz, Math.max(x, x + s * 0.004), Y + h - 0.12, zz + 0.01, [s > 0 ? 'px' : 'nx']);
      if (h > 1) for (let k = 0; k < 4; k++) b('seamV').box(Math.min(x, x + s * 0.004), Y + h - 0.35 + k * 0.05, zm + 0.1, Math.max(x, x + s * 0.004), Y + h - 0.33 + k * 0.05, z1 - 0.2, [s > 0 ? 'px' : 'nx']);
    }
    col.addBox(x0 - 0.06, Y, z0 - 0.06, x1 + 0.06, Y + h, z1 + 0.06, 'gabinete', h < 0.45);
  }
  // ---- tapas redondas oscuras (registros circulares de acero) a ras con aro
  for (const [x, z, r] of ROUND) {
    const d = new THREE.CylinderGeometry(r, r, 0.03, 28); d.translate(x, Y + 0.015, z); b('dark').geometry(d, new THREE.Matrix4());
    const ring = new THREE.TorusGeometry(r, 0.035, 6, 28); ring.rotateX(Math.PI / 2); ring.translate(x, Y + 0.03, z); b('steel').geometry(ring, new THREE.Matrix4());
    for (const a of [0.4, 2.5, 4.6]) b('steel').box(x + Math.cos(a) * r * 0.55 - 0.05, Y + 0.03, z + Math.sin(a) * r * 0.55 - 0.05, x + Math.cos(a) * r * 0.55 + 0.05, Y + 0.045, z + Math.sin(a) * r * 0.55 + 0.05, ['py']);
  }
  const M = {
    hatch: materials.hatch, border: materials.hatchBorder, seam: new THREE.MeshStandardMaterial({ color: 0x4d5458, roughness: 0.7 }),
    conc: materials.deck, white: new THREE.MeshStandardMaterial({ color: 0xe4e4df, roughness: 0.55, metalness: 0.15 }),
    dark: new THREE.MeshStandardMaterial({ color: 0x3b4044, roughness: 0.6, metalness: 0.35 }), blue: new THREE.MeshStandardMaterial({ color: 0x2560b8, roughness: 0.5, metalness: 0.15 }),
    steel: new THREE.MeshStandardMaterial({ color: 0x6f7477, roughness: 0.5, metalness: 0.6 }), seamV: new THREE.MeshStandardMaterial({ color: 0x55595b, roughness: 0.7 }),
  };
  for (const [k, bt] of Object.entries(B)) {
    if (!bt.pos.length) continue;
    const me = new THREE.Mesh(bt.build(), M[k]); me.name = 'muro central:' + k; me.receiveShadow = true; me.castShadow = !['hatch', 'border', 'seam'].includes(k); group.add(me);
  }
  // ---- capa de manchas y desgaste sobre el coronamiento (al norte y al sur de la caseta, antes de la rampa), sin tapar
  // el hueco de la escalera PC-4
  const hw = DIM.centerWall / 2, pc4 = TUNNELS.find(t => t.id === 'PC-4');
  const hole = [pc4.sx0 - 0.2 - 0.55, pc4.sx1 + 0.2 + 0.55, pc4.zTop - 0.6, pc4.zBot + 0.2 + 0.55];   // huella de la losa de la caseta
  for (const [z0, z1, seed] of [[-110, -12.4, 7], [26.4, 37.6, 11]]) {
    const tx = decalTexture(-hw, hw, z0, z1, seed);
    const mat = new THREE.MeshStandardMaterial({ map: tx, transparent: true, depthWrite: false, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const bt = new MeshBatch(), y = Y + 0.003;
    const rects = [[-hw, hw, z0, z1]];
    if (hole[2] < z1 && hole[3] > z0) rects.splice(0, 1, [-hw, hw, z0, hole[2]], [-hw, hw, hole[3], z1], [-hw, hole[0], hole[2], hole[3]], [hole[1], hw, hole[2], hole[3]]);
    const U = (x, z) => [(x + hw) / (2 * hw), 1 - (z - z0) / (z1 - z0)];
    for (const [a0, a1, c0, c1] of rects) if (a1 > a0 && c1 > c0) bt.quad([a0, y, c1], [a1, y, c1], [a1, y, c0], [a0, y, c0], [0, 1, 0], U(a0, c1), U(a1, c1), U(a1, c0), U(a0, c0));
    const me = new THREE.Mesh(bt.build(), mat); me.name = 'muro central:manchas'; me.receiveShadow = true; me.renderOrder = 1; group.add(me);
  }
  group.traverse(o => { o.userData.info = { title: 'Muro central junto a la caseta', text: 'Tapas de registro, gabinetes y equipos bajos ubicados según la imagen satelital (Google, 2026) y la foto 15 del paquete v1.5. Alturas y uso de los equipos: estimados; ambientación sin identificadores reales.' }; });
  return group;
}
