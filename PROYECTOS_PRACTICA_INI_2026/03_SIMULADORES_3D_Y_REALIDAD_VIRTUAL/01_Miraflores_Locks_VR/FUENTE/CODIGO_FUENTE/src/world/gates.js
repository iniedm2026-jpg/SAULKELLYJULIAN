// Hojas de compuerta a inglete (dos por par), accionamiento hidráulico exterior, pasarela con rampita y colisiones móviles.
// Cinemática: la hoja gira sobre el quicio (eje vertical dentro del muro). Cerrada forma un ángulo de 18.4° con la
// perpendicular al eje de la cámara (vértice aguas arriba); abierta queda paralela al muro, alojada en su nicho.
//
// V4.3 · ACCIONAMIENTO. Se retira la rueda maestra (bull wheel) con su biela, que en la V4.2 se veía bajo el
// coronamiento (captura 05 del usuario). Fuente: Bosch Rexroth, «Unlocking the Canal's potential» (Power & Motion,
// 25-10-2005): las 80 compuertas a inglete del Canal pasaron a accionamiento hidráulico (~1999-2005); cada cilindro va
// montado con muñón sobre un anillo cardánico fijado en la huella de la maquinaria original y su vástago se une
// directamente a la hoja; «al extenderse cierra la compuerta, al retraerse la abre»; diámetro interior 15,7 pulg.
// (0,40 m), vástago 9,5 pulg. (0,24 m), carrera ~18 pies (5,5 m); apertura o cierre en ~2 min. Fotos 06 y 08 del
// paquete V4.3 y foto de Schmucki (Miraflores, hoja cerrada): tubo negro largo que sale de bajo la chapa del nicho,
// casi perpendicular al muro, hasta una cabeza gris y una horquilla sobre un soporte en «A» atornillado a la cubierta de
// la hoja. Por eso: barril y muñón dentro del foso (no visibles), vástago oscuro (recubrimiento cerámico) que asoma
// ~6 m con la hoja cerrada y casi desaparece con la hoja abierta. Posiciones del muñón y del soporte [EST].
//
// V4.3 · PASARELA. Las fotos 07 y 08 (y «MIRAFLORES», «ABRIENDO COMPUERTAS», Schmucki) muestran la pasarela de rejilla
// gris con barandas amarillas a lo largo de la hoja, desplazada hacia el lado de la cámara, y junto al quicio una
// RAMPITA inclinada (no una escalera) que sube hasta el coronamiento y se apoya sobre placas pintadas de amarillo y
// rojo. En la V4.2 había tres escalones: se sustituyen por la rampita, que se pliega sobre la cubierta en cuanto la hoja
// empieza a abrirse (así nunca atraviesa la chapa del nicho) y se vuelve a levantar al terminar de cerrarse.
import * as THREE from 'three';
import { DIM } from '../core/config.js';
import { MeshBatch } from './geom.js';

const L = DIM.leafLength, T = DIM.leafThickness;
const PHI_C = DIM.miterAngle, PHI_O = Math.PI / 2;
const ease = t => t * t * (3 - 2 * t);

const DROP = DIM.leafDrop;                 // cubierta de la hoja bajo el coronamiento (1,75 m)
const WALK_H = 0.35;                       // altura de la pasarela sobre la cubierta
const WZ0 = T / 2 - 1.2, WZ1 = T / 2 - 0.1; // pasarela hacia el lado de aguas abajo/cámara (z local), 1,1 m de ancho
const WZC = (WZ0 + WZ1) / 2;
const RAIL_H = 1.0;                        // altura de la baranda sobre la pasarela
const RAMP = { hinge: 4.4, top: 1.85, lip: 1.2 };   // rampita: bisagra (x local), arista superior y fin del labio de apoyo
const RAMP_RISE = DROP + 0.02 - WALK_H;    // de la pasarela al coronamiento
const RAMP_ANG = Math.atan2(RAMP_RISE, RAMP.hinge - RAMP.top);
const ATTACH = { x: 5.0, z: -0.45, h: 0.55 };      // horquilla del vástago sobre la cubierta (x, z locales; altura del eje)
const CYL = { bn: -6.6, ba: 6.0 };                 // muñón: 6,6 m dentro del muro desde el quicio y 6,0 m aguas arriba [EST]
const R_BARREL = 0.25, R_ROD = 0.12;               // 15,7" de diámetro interior + pared; vástago de 9,5"
const LB_MODELO = 5.381;                           // v1.6: longitud del barril + cabeza del modelo de Blender (BLENDER/scripts/actuador.py)
const _m4 = new THREE.Matrix4();

function leafDir(side, phi) { return side < 0 ? [Math.cos(phi), -Math.sin(phi)] : [-Math.cos(phi), -Math.sin(phi)]; }

// Placa triangular (soporte en «A») en el plano XY, extruida en z
function gusset(x0, x1, xa, h, th) {
  const s = new THREE.Shape(); s.moveTo(x0, 0); s.lineTo(x1, 0); s.lineTo(xa, h); s.lineTo(x0, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth: th, bevelEnabled: false }); g.translate(0, 0, -th / 2); return g;
}

// Geometría de una hoja en coordenadas locales (quicio en el origen, se extiende hacia +x)
function buildLeafGeometry(height, materials) {
  const body = new MeshBatch(), trim = new MeshBatch(), rails = new MeshBatch(), walk = new MeshBatch(), dark = new MeshBatch(), gray = new MeshBatch();
  // cuerpo principal (caras con UV en metros)
  body.box(0.4, 0, -T / 2, L - 0.15, height, T / 2);
  const quoin = new THREE.CylinderGeometry(T / 2, T / 2, height, 16); quoin.translate(0, height / 2, 0);
  body.geometry(quoin, new THREE.Matrix4());
  body.box(L - 0.15, 0, -T / 2 + 0.25, L, height, T / 2 - 0.25);
  // vigas horizontales sobresalientes (aguas arriba y aguas abajo) y montantes verticales (fotos «COMPUERTA MIRAFLORES»)
  for (let y = 2.2; y < height - 1; y += 3.0) {
    trim.box(0.6, y, -T / 2 - 0.14, L - 0.4, y + 0.32, -T / 2);
    trim.box(0.6, y, T / 2, L - 0.4, y + 0.22, T / 2 + 0.1);
  }
  for (let x = 3.2; x < L - 1; x += 3.2) trim.box(x, 0.5, -T / 2 - 0.1, x + 0.22, height - 0.6, -T / 2);
  // escalerilla de peldaños en el poste de inglete (foto «COMPUERTA MIRAFLORES»)
  for (let y = 1.0; y < height - 0.4; y += 0.36) dark.box(L - 0.02, y, -0.32, L + 0.06, y + 0.04, 0.32);
  // borde perimetral de la cubierta
  for (const zz of [-T / 2, T / 2 - 0.12]) trim.box(0.0, height, zz, L, height + 0.16, zz + 0.12);
  // pasarela elevada sobre pedestales (desde la bisagra de la rampita hasta el inglete)
  const wy = height + WALK_H;
  walk.box(RAMP.hinge, wy - 0.1, WZ0, L - 0.05, wy, WZ1);
  for (let x = RAMP.hinge + 0.5; x < L - 0.3; x += 2.4) gray.box(x - 0.1, height, WZC - 0.4, x + 0.1, wy - 0.1, WZC + 0.4);
  // barandas amarillas a ambos lados de la pasarela: pasamanos, barra intermedia y postes inclinados alternados
  const post = new THREE.BoxGeometry(0.06, RAIL_H / Math.cos(0.36), 0.06); post.translate(0, RAIL_H / Math.cos(0.36) / 2, 0);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), ax = new THREE.Vector3(0, 0, 1), one = new THREE.Vector3(1, 1, 1);
  const x0r = RAMP.hinge + 0.05, x1r = L - 0.3;
  for (const zz of [WZ0 + 0.04, WZ1 - 0.04]) {
    let k = 0;
    for (let x = x0r + 0.35; x <= x1r - 0.3; x += 1.5, k++) { q.setFromAxisAngle(ax, (k % 2 ? 1 : -1) * 0.36); m.compose(new THREE.Vector3(x, wy, zz), q, one); rails.geometry(post, m); }
    rails.box(x0r, wy + RAIL_H - 0.03, zz - 0.035, x1r, wy + RAIL_H + 0.03, zz + 0.035);
    rails.box(x0r, wy + RAIL_H * 0.5 - 0.025, zz - 0.025, x1r, wy + RAIL_H * 0.5 + 0.025, zz + 0.025);
    rails.box(x1r - 0.03, wy, zz - 0.03, x1r + 0.03, wy + RAIL_H, zz + 0.03);
  }
  // cubierta descubierta (lado aguas arriba): boca de hombre, escotillas, rejilla y bita (fotos 06, 08 y Schmucki)
  const man = new THREE.CylinderGeometry(0.36, 0.36, 0.04, 20); man.translate(8.2, height + 0.02, -0.5); dark.geometry(man, new THREE.Matrix4());
  for (const [x, z] of [[11.6, -0.55], [15.4, -0.5]]) { gray.box(x - 0.45, height, z - 0.32, x + 0.45, height + 0.07, z + 0.32); dark.box(x - 0.08, height + 0.07, z - 0.04, x + 0.08, height + 0.11, z + 0.04); }
  gray.box(6.25, height, -0.88, 6.95, height + 0.05, -0.22);
  const bitt = new THREE.CylinderGeometry(0.26, 0.3, 0.5, 14); bitt.translate(L - 4.2, height + 0.25, -0.62); dark.geometry(bitt, new THREE.Matrix4());
  // soporte en «A» del vástago: placa base atornillada, dos cartelas y orejetas de la horquilla
  gray.box(ATTACH.x - 0.9, height, ATTACH.z - 0.42, ATTACH.x + 0.9, height + 0.05, ATTACH.z + 0.42);
  for (const dz of [-0.2, 0.2]) {
    const gg = gusset(ATTACH.x - 0.85, ATTACH.x + 0.85, ATTACH.x + 0.15, ATTACH.h + 0.32, 0.05); gg.translate(0, height + 0.05, ATTACH.z + dz); gray.geometry(gg, new THREE.Matrix4());
    for (let k = 0; k < 4; k++) dark.box(ATTACH.x - 0.75 + k * 0.5, height + 0.05, ATTACH.z + dz * 1.8 - 0.025, ATTACH.x - 0.69 + k * 0.5, height + 0.09, ATTACH.z + dz * 1.8 + 0.025);   // pernos
  }
  const pin = new THREE.CylinderGeometry(0.07, 0.07, 0.62, 10); pin.translate(ATTACH.x, height + ATTACH.h, ATTACH.z); dark.geometry(pin, new THREE.Matrix4());
  const g = new THREE.Group();
  const add = (b, mat, cast = true) => { const me = new THREE.Mesh(b.build(), mat); me.castShadow = cast; me.receiveShadow = true; g.add(me); };
  add(body, materials.steel); add(trim, materials.steel); add(rails, materials.yellowRail);
  add(walk, materials.walkway); add(dark, materials.steelDark); add(gray, materials.gateGray || materials.walkway);
  return g;
}

// V4.3 · Rampita abatible: geometría en su propio marco (bisagra en el origen, se extiende hacia -x subiendo hasta el
// coronamiento). Superficie de rejilla con bordes amarillos, labio de apoyo y barandas amarillas a ambos lados.
function buildRampGeometry(materials) {
  const plate = new MeshBatch(), yel = new MeshBatch(), rails = new MeshBatch();
  const run = RAMP.hinge - RAMP.top, len = Math.hypot(run, RAMP_RISE), w0 = WZ0 - WZC, w1 = WZ1 - WZC;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), Zax = new THREE.Vector3(0, 0, 1);
  const sl = new THREE.BoxGeometry(len, 0.08, w1 - w0); q.setFromAxisAngle(Zax, -RAMP_ANG); m.compose(new THREE.Vector3(-run / 2, RAMP_RISE / 2 - 0.04, 0), q, one); plate.geometry(sl, m);
  // listones antideslizantes (rampa de tránsito, no escalones)
  for (let k = 1; k < 9; k++) { const f = k / 9; const c = new THREE.BoxGeometry(0.05, 0.03, w1 - w0 - 0.1); m.compose(new THREE.Vector3(-run * f, RAMP_RISE * f + 0.005, 0), q, one); yel.geometry(c, m); }
  for (const zz of [w0 + 0.03, w1 - 0.03]) { const e = new THREE.BoxGeometry(len, 0.1, 0.06); m.compose(new THREE.Vector3(-run / 2, RAMP_RISE / 2 - 0.02, zz), q, one); yel.geometry(e, m); }
  plate.box(-(RAMP.hinge - RAMP.lip), RAMP_RISE - 0.06, w0, -run, RAMP_RISE + 0.01, w1);          // labio horizontal de apoyo
  yel.box(-(RAMP.hinge - RAMP.lip), RAMP_RISE + 0.01, w0, -(RAMP.hinge - RAMP.lip) + 0.08, RAMP_RISE + 0.02, w1);
  // barandas: pasamanos inclinado, barra intermedia y tres postes por lado
  for (const zz of [w0 + 0.04, w1 - 0.04]) {
    for (const h of [RAIL_H, RAIL_H * 0.5]) { const b = new THREE.BoxGeometry(len, 0.055, 0.055); m.compose(new THREE.Vector3(-run / 2, RAMP_RISE / 2 + h, zz), q, one); rails.geometry(b, m); }
    for (const f of [0.05, 0.5, 0.95]) rails.box(-run * f - 0.03, RAMP_RISE * f, zz - 0.03, -run * f + 0.03, RAMP_RISE * f + RAIL_H, zz + 0.03);
  }
  const g = new THREE.Group();
  for (const [b, mat] of [[plate, materials.walkway], [yel, materials.yellow], [rails, materials.yellowRail]]) { const me = new THREE.Mesh(b.build(), mat); me.castShadow = true; me.receiveShadow = true; g.add(me); }
  return g;
}

// V4.3 · Actuador: barril negro con cabeza gris, vástago oscuro y ojo de horquilla; muñón con anillo cardánico en el foso
function buildActuatorParts(materials) {
  const black = materials.black, rodMat = new THREE.MeshStandardMaterial({ color: 0x24272a, roughness: 0.28, metalness: 0.7 });
  const grayM = materials.gateGray || materials.walkway;
  const cyl = (r, len, mat) => { const g = new THREE.CylinderGeometry(r, r, 1, 18); g.rotateZ(-Math.PI / 2); g.translate(0.5, 0, 0); const me = new THREE.Mesh(g, mat); me.castShadow = true; me.receiveShadow = true; me.userData.len = len; return me; };
  const barrel = cyl(R_BARREL, 1, black), head = cyl(R_BARREL + 0.06, 1, grayM), rod = cyl(R_ROD, 1, rodMat);
  const eye = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.34, 0.3), grayM); eye.castShadow = true;
  const trunnion = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.08, 8, 20), grayM); trunnion.rotation.x = Math.PI / 2;
  return { barrel, head, rod, eye, trunnion };
}

export class GateSystem {
  constructor(leaves, gaps, materials, col) {
    this.group = new THREE.Group(); this.group.name = 'compuertas';
    this.leaves = [];
    this.col = col;
    if (!materials.gateGray) materials.gateGray = new THREE.MeshStandardMaterial({ color: 0x8c949b, roughness: 0.55, metalness: 0.45 });
    const geoCache = new Map();
    const rampProto = buildRampGeometry(materials);
    const plateY = new THREE.MeshStandardMaterial({ color: 0xe3b11a, roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const plateR = new THREE.MeshStandardMaterial({ color: 0xc8464a, roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const yb = new MeshBatch(), rb = new MeshBatch();
    for (const lf of leaves) {
      const height = lf.top - lf.sill;
      const key = height.toFixed(2);
      let proto = geoCache.get(key);
      if (!proto) { proto = buildLeafGeometry(height, materials); geoCache.set(key, proto); }
      const g = proto.clone(); // comparte geometría
      g.position.set(lf.pivotX, lf.sill, lf.zP);
      g.name = 'hoja:' + lf.id;
      // V4.3: la hoja del paramento este se refleja (escala z = -1) para que en ambas hojas del par la pasarela quede
      // del lado de aguas abajo y el soporte del vástago del lado de aguas arriba (antes era un giro de 180°)
      const zs = lf.side > 0 ? -1 : 1; g.scale.z = zs;
      const zr = (a, b) => zs > 0 ? [a, b] : [-b, -a];
      g.userData = { kind: 'gate', leafId: lf.id, setId: lf.set.id, laneId: lf.lane.id };
      // rampita: pivota sobre su bisagra (x = RAMP.hinge, a la altura de la pasarela)
      const rampPivot = new THREE.Group(); rampPivot.position.set(RAMP.hinge, height + WALK_H, WZC);
      rampPivot.add(rampProto.clone()); g.add(rampPivot);
      this.group.add(g);
      // actuador hidráulico
      const parts = buildActuatorParts(materials);
      const deckY = lf.top, yS = deckY + ATTACH.h;
      const B = [lf.pivotX + (lf.side < 0 ? CYL.bn : -CYL.bn), lf.zP - CYL.ba];   // muñón dentro del muro, aguas arriba
      parts.trunnion.position.set(B[0], yS, B[1]);
      for (const k of ['barrel', 'head', 'rod', 'eye', 'trunnion']) { parts[k].position.y = yS; this.group.add(parts[k]); }
      const A = t => this._attach(lf, t);
      const dOpen = Math.hypot(A(PHI_O)[0] - B[0], A(PHI_O)[1] - B[1]);
      const LB = dOpen - 0.85;                                   // nariz del barril: deja ~0,85 m de vástago con la hoja abierta
      // placas amarillas y roja sobre el coronamiento donde apoya la rampita (foto 07)
      {
        const top = lf.top + DROP, face = lf.face, dir = lf.side < 0 ? -1 : 1;   // dir: hacia el interior del muro
        const xa = face + dir * 0.15, xb = face + dir * 1.55;
        [[-1.6, -0.6, yb], [-0.55, 0.45, rb], [0.5, 1.5, yb]].forEach(([z0, z1, bb]) => bb.box(Math.min(xa, xb), top, lf.zP + z0, Math.max(xa, xb), top + 0.012, lf.zP + z1, ['py']));
      }
      // colisión: cuerpo, pasarela y rampita (caminables) y barandas (bloquean)
      const obb = (o) => col.addOBB({ dynamic: true, px: lf.pivotX, pz: lf.zP, yaw: 0, ...o });
      const body = obb({ lx0: -0.4, lx1: L, lz0: -T / 2, lz1: T / 2, y0: lf.sill, y1: lf.top + 0.02, tag: 'hoja' });
      const [w0, w1] = zr(WZ0, WZ1), [ra0, ra1] = zr(WZ0 - 0.08, WZ0 + 0.06), [rb0, rb1] = zr(WZ1 - 0.06, WZ1 + 0.08);
      const walkway = obb({ lx0: RAMP.hinge, lx1: L, lz0: w0, lz1: w1, y0: lf.top, y1: lf.top + WALK_H, tag: 'pasarela' });
      const ramp = obb({ lx0: RAMP.lip, lx1: RAMP.hinge, lz0: w0, lz1: w1, y0: lf.top, y1: lf.top + DROP + 0.02, tag: 'rampita',
        slope: { x0: RAMP.top, x1: RAMP.hinge, y0: lf.top + DROP + 0.02, y1: lf.top + WALK_H } });
      // barandas: más altas que el coronamiento (protegen también en la rampita); sólo activas con la hoja cerrada, porque
      // abierta queda bajo la chapa del nicho y no deben estorbar a quien camina por encima
      const railTop = lf.top + DROP + 1.1;
      const railA = obb({ lx0: RAMP.top, lx1: L - 0.2, lz0: ra0, lz1: ra1, y0: lf.top + WALK_H, y1: railTop, tag: 'pasamanos', walk: false });
      const railB = obb({ lx0: RAMP.top, lx1: L - 0.2, lz0: rb0, lz1: rb1, y0: lf.top + WALK_H, y1: railTop, tag: 'pasamanos', walk: false });
      body.leaf = lf;
      // acceso desde el coronamiento: bloqueado cuando la hoja no está cerrada
      const gap = gaps.find(gp => gp.leaf === lf);
      const deckTop = lf.top + DROP;
      const blocker = gap ? col.addBox(gap.x - 0.12, deckTop, lf.zP - 1.75, gap.x + 0.12, deckTop + 2.2, lf.zP + 1.75, 'acceso', false) : null;
      const item = { lf, g, rampPivot, parts, B, LB, yS, body, ramp, solids: [body, walkway, ramp, railA, railB], rails: [railA, railB], blocker, t: 0, pin: null, rodLen: 0 };
      this.leaves.push(item);
      this.setLeaf(item, 0);
    }
    for (const [b, mat, nm] of [[yb, plateY, 'placas amarillas'], [rb, plateR, 'placas rojas']]) { const me = new THREE.Mesh(b.build(), mat); me.receiveShadow = true; me.name = nm; this.group.add(me); }
    this.group.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  }

  // punto de unión del vástago (horquilla) en planta para un ángulo de hoja phi
  _attach(lf, phi) {
    const d = leafDir(lf.side, phi), zl = ATTACH.z;
    // dirección en planta del eje z local de la hoja (con la reflexión de la hoja este: siempre hacia aguas abajo)
    const nz = lf.side < 0 ? [Math.sin(phi), Math.cos(phi)] : [-Math.sin(phi), Math.cos(phi)];
    return [lf.pivotX + d[0] * ATTACH.x + nz[0] * zl, lf.zP + d[1] * ATTACH.x + nz[1] * zl];
  }

  // t: 0 cerrada, 1 abierta
  setLeaf(item, t) {
    item.t = t;
    const phi = PHI_C + (PHI_O - PHI_C) * ease(t);
    const yaw = item.lf.side < 0 ? phi : Math.PI - phi;
    item.g.rotation.y = yaw;
    for (const s of item.solids) s.yaw = yaw;
    if (item.blocker) item.blocker.enabled = t > 0.01;
    for (const r of item.rails) r.enabled = t <= 0.01;
    // rampita: levantada (apoyada en el coronamiento) sólo con la hoja cerrada; se pliega en el primer 6 % del giro
    const lower = Math.min(1, t / 0.06), k = lower * lower * (3 - 2 * lower);
    item.rampPivot.rotation.z = RAMP_ANG * 0.93 * k;     // plegada: barandas 10 cm bajo la chapa del nicho y labio sobre la cubierta
    item.ramp.enabled = k < 0.02;
    // actuador: eje del muñón B a la horquilla A, barril fijo de longitud LB, vástago variable
    const A = this._attach(item.lf, phi), B = item.B, P = item.parts;
    const dx = A[0] - B[0], dz = A[1] - B[1], d = Math.hypot(dx, dz), ux = dx / d, uz = dz / d, rot = -Math.atan2(dz, dx);
    const LB = item.LB, HEAD = 0.42, EYE = 0.32;
    const place = (m, s0, len) => { m.position.x = B[0] + ux * s0; m.position.z = B[1] + uz * s0; m.rotation.y = rot; m.scale.x = Math.max(0.01, len); };
    place(P.barrel, -0.6, LB - HEAD + 0.6);
    place(P.head, LB - HEAD, HEAD);
    place(P.rod, LB, Math.max(0.05, d - LB - EYE * 0.5));
    P.eye.position.set(A[0] - ux * EYE * 0.3, item.yS, A[1] - uz * EYE * 0.3); P.eye.rotation.y = rot;
    if (P.det) {                                // v1.6: piezas detalladas de Blender (misma cinemática)
      const D = P.det, put = (m, s0, sx) => { m.position.set(B[0] + ux * s0, item.yS, B[1] + uz * s0); m.rotation.y = rot; m.scale.x = sx; };
      put(D.barril, -0.6, (LB + 0.6) / (LB_MODELO + 0.6));                       // tapa trasera en s = −0,6; cabeza termina en LB
      put(D.collar, 0, 1);                                                       // collar del muñón (gira con el barril)
      const rl = Math.max(0.05, d - LB - 0.16);
      put(D.vastago, LB, rl); put(D.fuelle, LB, rl * 0.38);                      // vástago y fuelle (longitud unidad, se estiran)
      put(D.horquilla, d - 0.18, 1);                                             // pasador de la horquilla en A
      if (item.barrilCol) item.barrilCol.yaw = rot;
      if (item.inst !== undefined) this._instanciar(item);
    }
    item.rodLen = d - LB;                       // vástago visible (para pruebas y sonido)
    item.pin = A;
  }

  // v1.6: sustituye los cilindros simples del actuador por las piezas artísticas modeladas en Blender (barril con bridas,
  // cordones, cabeza y prensaestopas; vástago; fuelle de caucho; collar del muñón; horquilla). Los cilindros originales
  // quedan ocultos (las pruebas y el sonido siguen usando la misma cinemática). 'especial(item)' devuelve true para la hoja
  // cuyo actuador queda dentro del nicho PC-4 modelado: recibe materiales con la luz del recinto y un colisionador del barril.
  // Rendimiento: las hojas comunes comparten una InstancedMesh por pieza y material (10 llamadas de dibujo para todas, en
  // lugar de ~10 por hoja); cada hoja guarda marcadores (Object3D sin dibujar) cuya matriz se copia a su instancia.
  usarActuadorDetallado(proto, especial = null, ajustar = null) {
    const info = { title: 'Actuador de la compuerta (representación)', text: 'Cilindro, vástago, fuelle, collar y horquilla modelados en Blender de forma artística (v1.6); sin medidas técnicas ni conexiones reales.' };
    const comunes = this.leaves.filter(it => !especial?.(it));
    this.instancias = {};
    for (const [k, src] of Object.entries(proto)) {
      src.updateMatrixWorld(true); const inv = src.matrixWorld.clone().invert(); this.instancias[k] = [];
      src.traverse(m => {
        if (!m.isMesh) return;
        const im = new THREE.InstancedMesh(m.geometry, m.material, comunes.length);
        im.name = `actuadores:${k}:${m.material.name || ''}`; im.castShadow = false; im.receiveShadow = true;   // bajo la chapa y la losa: su sombra del sol no se ve
        im.frustumCulled = false;                    // las instancias se mueven con las hojas y cubren toda la esclusa
        im.userData.info = info; this.group.add(im);
        this.instancias[k].push({ im, local: inv.clone().multiply(m.matrixWorld) });
      });
    }
    for (const it of this.leaves) {
      for (const k of ['barrel', 'head', 'rod', 'eye', 'trunnion']) it.parts[k].visible = false;
      const det = {};
      if (especial?.(it)) {
        for (const [k, src] of Object.entries(proto)) {
          const c = src.clone(true); c.name = `actuador:${it.lf.id}:${k}`;
          c.traverse(o => { if (o.isMesh) o.userData.info = info; });
          this.group.add(c); det[k] = c;
        }
        ajustar?.(det);
        it.barrilCol = this.col.addOBB({ dynamic: true, px: it.B[0], pz: it.B[1], yaw: 0, lx0: -0.75, lx1: it.LB, lz0: -0.37, lz1: 0.37, y0: it.yS - 0.37, y1: it.yS + 0.37, tag: 'actuador', walk: false });
      } else {
        it.inst = comunes.indexOf(it);
        for (const k of Object.keys(proto)) { det[k] = new THREE.Object3D(); det[k].name = `actuador:${it.lf.id}:${k}`; }
      }
      it.parts.det = det;
      this.setLeaf(it, it.t);
    }
  }
  _instanciar(item) {
    for (const [k, o] of Object.entries(item.parts.det)) {
      o.updateMatrix();
      for (const e of this.instancias[k]) { _m4.multiplyMatrices(o.matrix, e.local); e.im.setMatrixAt(item.inst, _m4); e.im.instanceMatrix.needsUpdate = true; }
    }
  }

  leavesOf(laneId, setId) { return this.leaves.filter(i => i.lf.lane.id === laneId && i.lf.set.id === setId); }

  // ¿Hay alguien sobre alguna hoja de este conjunto?
  occupied(laneId, setId, groundSolid) {
    if (!groundSolid) return false;
    return this.leavesOf(laneId, setId).some(i => i.solids.includes(groundSolid));
  }
}
