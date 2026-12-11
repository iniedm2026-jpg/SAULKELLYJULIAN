// v1.5 · Accesos PE-3 (muro lateral este) y PC-4 (muro central) a las galerías de servicio de los muros de Miraflores.
// Fuentes (PAQUETE_CLAUDE_MIRAFLORES_V1_5): 08_ENTRADA_PE3_EXTERIOR y 07_BAJANDO_AL_TUNEL (casetas de escalera blancas
// con remate y zócalo azules, losa con borde amarillo, escalera recta con pasamanos amarillo y faldón azul); 13/06/14
// (ubicación satelital y anotada); fotos 360 GS__0010…0031 y GP__0009, video 10_VIDEO_RECORRIDO_TUNEL_PE3 (vestíbulo
// con puerta de malla, letreros de seguridad, galería recta de piso de chapa estriada, líneas amarillas, paredes blancas
// con zócalo azul, tuberías amarilla y roja bajo el techo, bandeja de cables, fluorescentes, nichos con maquinaria y
// gabinetes de control); 09/11 (mapas de pared: galería norte-sur con salidas a escalera).
// Posiciones medidas en la imagen satelital con el ancho de la cámara (33,53 m) como escala (ver CAMBIOS_v1.5.md).
// Es una reproducción de AMBIENTACIÓN: no reproduce numeración de equipos, teléfonos ni procedimientos; los letreros son
// genéricos y la maquinaria de los nichos es una maqueta. Los tramos modelados terminan en puertas de malla cerradas.
import * as THREE from 'three';
import { MeshBatch } from './geom.js';
import { textTexture } from './textures.js';

export const GAL = { top: 19.5, floor: 15.6, ceil: 18.2 };
const RISERS = 21;
// PE-3: la escalera queda donde la mide el satélite (x ≈ 49,5). La puerta del vestíbulo está en su pared ESTE (en la 360
// GS__0011 queda ~114° a la derecha de quien mira escalera arriba, al norte) y el mapa del pasillo (video, 2,3 s) tiene el
// SUR a la derecha, o sea cuelga en la pared este de la galería. Al este, bajo la vía de remolque de retorno, el relieve del
// terreno sube dentro del muro (de −30 a 19,6 m entre x 50,3 y 53,3: nodos de 3 m del parche de Miraflores); con el pasillo
// en x 50,9–52,9 el relieve queda ≥ 2,8 m bajo el piso. Los nichos van del lado oeste (x 48,5–50,9), lejos del agua de la
// cámara (x ≤ 45,68 en la física y ≤ 46,18 en la malla) y fuera de la escalera.
// PC-4: en el satélite la caseta de escalera ocupa d = 11,8–18,5 m al norte del alero norte de la caseta de control
// (z = −11,8 − d → −23,6…−30,3; la losa del modelo cubre −23,75…−30,3) y x −3,4…−1,2 (losa del modelo −4,35…−1,25). Los
// antepechos quedan fuera del gálibo de las locomotoras de la vía central (x = 0 ± 1,6 m) y de la de remolque oeste (−7,5).
export const TUNNELS = [
  // v1.6 fases: tras la puerta metálica de PE-3 hay sólo una esclusa corta (x 50,75–52,0); al cruzar la puerta se pasa a la
  // escena del TÚNEL PE-3 (réplica del Tour 360 modelada en Blender, ver exploracion.js), con las mismas coordenadas
  { id: 'PE-3', wall: 'E', sx0: 48.6, sx1: 50.4, zTop: -44.8, zBot: -39.6, vest: [48.6, 50.6, -39.6, -37.2], doorZ: [-38.96, -37.84], cx: [50.75, 52.0], cz: [-38.96, -37.84], head: 1.05,
    portal: true, bays: {}, exits: [] },
  { id: 'PC-4', wall: 'C', sx0: -3.6, sx1: -2.0, zTop: -29.7, zBot: -24.5, vest: [-3.6, -1.6, -24.5, -22.1], doorZ: [-23.86, -22.74], cx: [-1.4, 0.6], cz: [-100, -21.5], head: 2.3,
    bays: { w: [-3.9, -1.4], e: [0.6, 3.0], avoid: { w: [-30.9, -20.8] } }, exits: ['S-1', 'S-2', 'S-3'], nicho: true,
    oculto: true },   // v1.6 · PE-3 fase 1: entrada jugable de PC-4 OCULTA TEMPORALMENTE (tapa sobre el hueco). Su escalera, galería,
                      // puerta y nicho siguen en el modelo; poner oculto: false para reactivarla   // v1.6: rótulos genéricos en el esquema ilustrativo (sin numeración real)
];
// lado de la puerta del vestíbulo: +1 si la galería está al este del vestíbulo, −1 si está al oeste
export const doorSide = T => (T.cx[0] >= T.vest[1] ? 1 : -1);
// nichos de maquinaria a los lados de la galería (cada 7 m; 3,6 m de largo)
function baysOf(T) {
  const out = []; let k = 0;
  for (let z = T.cz[0] + 4; z + 3.6 < T.cz[1] - 1.5; z += 7, k++) {
    for (const side of ['w', 'e']) {
      const xr = T.bays[side], av = T.bays.avoid?.[side];
      if (!xr || (av && z + 3.6 > av[0] && z < av[1])) continue;
      out.push({ x0: xr[0], x1: xr[1], z0: z, z1: z + 3.6, side, kind: ['motor', 'control', 'bomba', 'tablero'][(k * 3 + (side === 'w' ? 0 : 1)) % 4] });
    }
  }
  return out;
}
// v1.6: nicho PC-4 (foso de maquinaria de la hoja M1 oeste, modelado en Blender: nicho_pc4.js). Paso de 1 m desde el
// extremo sur de la galería, peldaño de 0,2 m y piso del foso rebajado de 16,3 a 16,0 m. Sin revestimiento propio: paredes,
// techo y piso los trae el modelo.
export const NICHO_PC4_VOIDS = [
  { x0: -1.4, x1: -0.4, y0: 15.6, y1: 17.8, z0: -21.5, z1: -21.0, room: 'paso_nicho' },
  { x0: -1.4, x1: -0.4, y0: 15.6, y1: 16.3, z0: -21.0, z1: -20.7, room: 'nicho_escalon' },
  { x0: -6.15, x1: -0.15, y0: 16.0, y1: 16.3, z0: -21.0, z1: -12.0, room: 'nicho_piso' },
];
// huecos (vacíos) que se restan de los sólidos de los muros
export function tunnelVoids() {
  const V = [];
  for (const T of TUNNELS) {
    const { floor, ceil, top } = GAL;
    V.push({ x0: T.sx0, x1: T.sx1, y0: floor, y1: top + 0.5, z0: T.zTop, z1: T.zBot, room: 'escalera', T });
    V.push({ x0: T.vest[0], x1: T.vest[1], y0: floor, y1: ceil, z0: T.vest[2], z1: T.vest[3], room: 'vestibulo', T });
    const ds = doorSide(T);
    V.push({ x0: ds > 0 ? T.vest[1] : T.cx[1], x1: ds > 0 ? T.cx[0] : T.vest[0], y0: floor, y1: floor + 2.16, z0: T.doorZ[0], z1: T.doorZ[1], room: 'puerta', T });   // v1.6: vano 1,12 × 2,16 (marco de la puerta)
    V.push({ x0: T.cx[0], x1: T.cx[1], y0: floor, y1: T.portal ? floor + 2.2 : ceil, z0: T.cz[0], z1: T.cz[1], room: T.portal ? 'esclusa' : 'galeria', T });
    for (const b of baysOf(T)) V.push({ x0: b.x0, x1: b.x1, y0: floor, y1: ceil - 0.2, z0: b.z0, z1: b.z1, room: 'nicho', T, bay: b });
    if (T.nicho) for (const v of NICHO_PC4_VOIDS) V.push({ ...v, T, noLining: true });
  }
  return V;
}
// resta de cajas: devuelve las cajas sólidas de A menos los vacíos (rejilla de cortes y fusión a lo largo de z)
export function subtractBoxes(A, voids) {
  const vs = voids.filter(v => v.x0 < A.x1 && v.x1 > A.x0 && v.y0 < A.y1 && v.y1 > A.y0 && v.z0 < A.z1 && v.z1 > A.z0);
  if (!vs.length) return [A];
  const cut = (lo, hi, k0, k1) => [...new Set([lo, hi, ...vs.flatMap(v => [v[k0], v[k1]]).filter(t => t > lo && t < hi)])].sort((a, b) => a - b);
  const xs = cut(A.x0, A.x1, 'x0', 'x1'), ys = cut(A.y0, A.y1, 'y0', 'y1'), zs = cut(A.z0, A.z1, 'z0', 'z1');
  const out = [];
  for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < ys.length - 1; j++) {
    let run = -1;
    for (let k = 0; k <= zs.length - 1; k++) {
      let solid = false;
      if (k < zs.length - 1) { const cx = (xs[i] + xs[i + 1]) / 2, cy = (ys[j] + ys[j + 1]) / 2, cz = (zs[k] + zs[k + 1]) / 2; solid = !vs.some(v => cx > v.x0 && cx < v.x1 && cy > v.y0 && cy < v.y1 && cz > v.z0 && cz < v.z1); }
      if (solid && run < 0) run = k;
      if (!solid && run >= 0) { out.push({ x0: xs[i], x1: xs[i + 1], y0: ys[j], y1: ys[j + 1], z0: zs[run], z1: zs[k] }); run = -1; }
    }
  }
  return out;
}

// ---------------------------------------------------------------- texturas propias (lienzo)
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const tex = (c, rep = false) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
let TX = null;
function textures() {
  if (TX) return TX;
  const rnd = (() => { let s = 99; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  // pared pintada (4 m × 2,6 m): blanco con manchas y escurrimientos, zócalo azul de 0,35 m y filete oscuro
  const w = cv(512, 336), g = w.getContext('2d');
  g.fillStyle = '#ebeae4'; g.fillRect(0, 0, 512, 336);
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${120 + rnd() * 40},${110 + rnd() * 30},${90 + rnd() * 30},${0.03 + rnd() * 0.06})`; g.beginPath(); g.ellipse(rnd() * 512, rnd() * 290, 4 + rnd() * 30, 2 + rnd() * 12, 0, 0, 7); g.fill(); }
  for (let i = 0; i < 16; i++) { const x = rnd() * 512, y = rnd() * 150; g.fillStyle = 'rgba(110,95,70,0.07)'; g.fillRect(x, y, 2 + rnd() * 3, 60 + rnd() * 120); }
  g.fillStyle = '#1d4ea6'; g.fillRect(0, 336 - 45, 512, 45); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, 336 - 47, 512, 2);
  for (let i = 0; i < 70; i++) { g.fillStyle = `rgba(230,230,230,${0.1 + rnd() * 0.2})`; g.fillRect(rnd() * 512, 336 - 45 + rnd() * 45, 2 + rnd() * 10, 1 + rnd() * 3); }   // desgaste del zócalo
  const wall = tex(w, true); wall.repeat.set(1 / 4, 1 / 2.6);
  // chapa estriada (1,2 m): gris claro con rombos
  const f = cv(256, 256), h = f.getContext('2d'); h.fillStyle = '#b9bdbe'; h.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 16) for (let x = (y / 16) % 2 ? 8 : 0; x < 256; x += 16) { h.save(); h.translate(x + 4, y + 4); h.rotate((y / 16) % 2 ? 0.7 : -0.7); h.fillStyle = 'rgba(255,255,255,0.35)'; h.fillRect(-5, -1.2, 10, 2.4); h.fillStyle = 'rgba(0,0,0,0.2)'; h.fillRect(-5, 1.2, 10, 1); h.restore(); }
  for (let i = 0; i < 40; i++) { h.fillStyle = `rgba(60,55,45,${0.04 + rnd() * 0.08})`; h.beginPath(); h.ellipse(rnd() * 256, rnd() * 256, 6 + rnd() * 24, 3 + rnd() * 10, rnd() * 3, 0, 7); h.fill(); }
  const plate = tex(f, true); plate.repeat.set(1 / 1.2, 1 / 1.2);
  // concreto pintado gris claro (2 m): desgaste, manchas, marcas de ruedas y una junta (GS__0010, video f04–f14)
  const c2 = cv(512, 512), q = c2.getContext('2d'); q.fillStyle = '#aeb2b1'; q.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 900; i++) { const v = 150 + rnd() * 50; q.fillStyle = `rgba(${v},${v + 2},${v + 2},${0.05 + rnd() * 0.08})`; q.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 8, 2 + rnd() * 8); }
  for (let i = 0; i < 60; i++) { q.fillStyle = `rgba(70,66,58,${0.03 + rnd() * 0.07})`; q.beginPath(); q.ellipse(rnd() * 512, rnd() * 512, 8 + rnd() * 50, 4 + rnd() * 20, rnd() * 3, 0, 7); q.fill(); }
  for (let i = 0; i < 14; i++) { q.fillStyle = `rgba(40,40,40,${0.25 + rnd() * 0.3})`; q.beginPath(); q.arc(rnd() * 512, rnd() * 512, 1 + rnd() * 2.5, 0, 7); q.fill(); }
  for (let i = 0; i < 6; i++) { q.strokeStyle = 'rgba(60,60,60,0.06)'; q.lineWidth = 6 + rnd() * 6; const y0 = rnd() * 512; q.beginPath(); q.moveTo(0, y0); q.bezierCurveTo(170, y0 + rnd() * 60 - 30, 340, y0 + rnd() * 60 - 30, 512, y0 + rnd() * 40 - 20); q.stroke(); }
  q.fillStyle = 'rgba(60,62,62,0.45)'; q.fillRect(0, 254, 512, 3);
  const floor = tex(c2, true); floor.repeat.set(1 / 2, 1 / 2);
  // malla expandida de las puertas (con transparencia)
  const m = cv(128, 128), mg = m.getContext('2d'); mg.strokeStyle = '#7d8286'; mg.lineWidth = 3;
  for (let y = -16; y < 144; y += 16) for (let x = -16; x < 144; x += 24) { mg.beginPath(); mg.moveTo(x, y + 8); mg.lineTo(x + 12, y); mg.lineTo(x + 24, y + 8); mg.lineTo(x + 12, y + 16); mg.closePath(); mg.stroke(); }
  const mesh = tex(m, true); mesh.repeat.set(4, 6);
  // franjas de peligro amarillo/negro
  const s = cv(128, 32), sg = s.getContext('2d'); sg.fillStyle = '#e8b712'; sg.fillRect(0, 0, 128, 32); sg.fillStyle = '#1a1a1a';
  for (let x = -32; x < 160; x += 32) { sg.beginPath(); sg.moveTo(x, 32); sg.lineTo(x + 16, 32); sg.lineTo(x + 32, 0); sg.lineTo(x + 16, 0); sg.closePath(); sg.fill(); }
  const stripes = tex(s, true); stripes.repeat.set(2, 1);
  // gabinete de control de acero inoxidable (genérico: pantalla, pilotos y botones; sin identificadores)
  const p = cv(256, 384), pg = p.getContext('2d'); const gr = pg.createLinearGradient(0, 0, 256, 0); gr.addColorStop(0, '#9da3a6'); gr.addColorStop(0.5, '#d6dadb'); gr.addColorStop(1, '#9ea4a7');
  pg.fillStyle = gr; pg.fillRect(0, 0, 256, 384); pg.strokeStyle = '#6f7477'; pg.lineWidth = 4; pg.strokeRect(6, 6, 244, 372);
  pg.fillStyle = '#1b2228'; pg.fillRect(30, 40, 90, 70); pg.fillStyle = '#3c6a52'; pg.fillRect(36, 46, 78, 26); pg.fillStyle = '#20262b'; pg.fillRect(140, 46, 80, 56);
  const col = ['#c62828', '#2e7d32', '#f9a825', '#c62828', '#2e7d32', '#c62828'];
  for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) { pg.fillStyle = '#404548'; pg.beginPath(); pg.arc(40 + c * 34, 150 + r * 42, 12, 0, 7); pg.fill(); pg.fillStyle = col[(r + c) % col.length]; pg.beginPath(); pg.arc(40 + c * 34, 150 + r * 42, 8, 0, 7); pg.fill(); }
  pg.fillStyle = '#f2c21b'; pg.beginPath(); pg.moveTo(200, 330); pg.lineTo(230, 330); pg.lineTo(215, 302); pg.closePath(); pg.fill(); pg.fillStyle = '#111'; pg.fillRect(213, 312, 4, 10);
  const panel = tex(p);
  // mapa de pared (como 09/11, simplificado: galería, salidas y «Estoy aquí»; sin numeración de equipos)
  const mapTex = T => {
    const c = cv(1024, 384), x = c.getContext('2d');
    x.fillStyle = '#f4f2c9'; x.fillRect(0, 0, 1024, 384); x.strokeStyle = '#a0281f'; x.lineWidth = 10; x.strokeRect(5, 5, 1014, 374);
    x.fillStyle = '#c9cac6'; x.fillRect(60, 150, 900, 70); x.strokeStyle = '#555'; x.lineWidth = 2; x.strokeRect(60, 150, 900, 70);
    x.fillStyle = '#5b5b58'; x.font = 'bold 22px Arial';
    const arrow = (cx, dir, label) => { x.beginPath(); x.moveTo(cx + dir * 40, 185); x.lineTo(cx + dir * 20, 168); x.lineTo(cx + dir * 20, 178); x.lineTo(cx - dir * 30, 178); x.lineTo(cx - dir * 30, 192); x.lineTo(cx + dir * 20, 192); x.lineTo(cx + dir * 20, 202); x.closePath(); x.fill(); x.fillStyle = '#fff'; x.textAlign = 'center'; x.fillText(label, cx - dir * 4, 192); x.fillStyle = '#5b5b58'; };
    arrow(200, -1, 'NORTE'); arrow(420, -1, 'NORTE'); arrow(620, 1, 'SUR'); arrow(820, 1, 'SUR');
    const stair = (cx, top, label, here, exit) => {
      x.fillStyle = '#f1ec8a'; x.fillRect(cx - 50, top ? 50 : 220, 100, 100); x.strokeStyle = '#333'; x.strokeRect(cx - 50, top ? 50 : 220, 100, 100);
      for (let k = 1; k < 5; k++) { x.beginPath(); x.moveTo(cx - 45, (top ? 50 : 220) + k * 18); x.lineTo(cx + 45, (top ? 50 : 220) + k * 18); x.stroke(); }
      x.fillStyle = '#222'; x.font = 'bold 24px Arial'; x.textAlign = 'center'; x.fillText(label, cx, top ? 140 : 312);
      if (here || exit) { x.fillStyle = '#d32f2f'; x.fillRect(cx - 60, top ? 152 : 182, 120, 36); x.fillStyle = '#fff'; x.font = 'bold 20px Arial'; x.fillText(here ? 'ESTOY AQUÍ' : 'EXIT', cx, top ? 177 : 207); }
    };
    stair(110, false, T.exits[0], false, true); stair(470, false, T.exits[1], true, false); stair(910, false, T.exits[2], false, true);
    for (const [cx, c2] of [[300, '#d32f2f'], [360, '#1e6fd0'], [560, '#2e7d32'], [700, '#d32f2f'], [760, '#1e6fd0']]) { x.fillStyle = c2; x.fillRect(cx, 90, 34, 40); x.fillStyle = '#fff'; x.fillRect(cx + 12, 98, 10, 24); }
    x.fillStyle = '#6d6d6a'; x.font = '16px Arial'; x.textAlign = 'left'; x.fillText('Esquema ilustrativo del juego · no es un plano real', 70, 360);
    return tex(c);
  };
  TX = { wall, floor, plate, mesh, stripes, panel, mapTex };
  return TX;
}

// ---------------------------------------------------------------- construcción
export function buildTunnels(materials, col) {
  const group = new THREE.Group(); group.name = 'Accesos PE-3 y PC-4 (galerías)';
  const T0 = textures(), V = tunnelVoids();
  const { floor: FL, ceil: CE, top: TOP } = GAL;
  // materiales con «luz propia» suave: dentro del muro sólo llega la luz de los fluorescentes
  const lit = (o, e = 0.55) => { const mt = new THREE.MeshStandardMaterial({ roughness: 0.85, ...o }); mt.emissive = new THREE.Color(0xffffff); mt.emissiveMap = o.map || null; if (!o.map) mt.emissive.set(o.color || 0xffffff); mt.emissiveIntensity = e; return mt; };
  const M = {
    wall: lit({ map: T0.wall, color: 0xffffff }), floor: lit({ map: T0.floor, color: 0xffffff, roughness: 0.8 }, 0.42), plate: lit({ map: T0.plate, color: 0xffffff, roughness: 0.6, metalness: 0.25 }, 0.45), ceil: lit({ color: 0xe6e5df }, 0.5),
    yellow: lit({ color: 0xe0b21c }, 0.5), red: lit({ color: 0x9c2a20 }, 0.45), blue: lit({ color: 0x1d4ea6 }, 0.45), grey: lit({ color: 0x80868a, metalness: 0.4, roughness: 0.5 }, 0.35),
    dark: lit({ color: 0x3a3f43, metalness: 0.4, roughness: 0.6 }, 0.25), steel: lit({ color: 0xb7bcbe, metalness: 0.7, roughness: 0.35 }, 0.3), stripes: lit({ map: T0.stripes, color: 0xffffff }, 0.5),
    mesh: new THREE.MeshStandardMaterial({ map: T0.mesh, alphaTest: 0.4, transparent: false, side: THREE.DoubleSide, color: 0xffffff, roughness: 0.6, metalness: 0.5, emissive: 0x555555 }),
    panel: lit({ map: T0.panel, color: 0xffffff, metalness: 0.5, roughness: 0.35 }, 0.45), lamp: new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfdfbf0, emissiveIntensity: 2.2 }),
    concrete: new THREE.MeshStandardMaterial({ color: 0x9ba3a8, roughness: 0.75 }), white: new THREE.MeshStandardMaterial({ color: 0xf1f1ee, roughness: 0.7 }), blueOut: new THREE.MeshStandardMaterial({ color: 0x1d4fb0, roughness: 0.45 }), yellowOut: materials.yellow, stepC: lit({ color: 0x8b9192, roughness: 0.9 }, 0.2), nose: lit({ color: 0x45494b, roughness: 0.8 }, 0.15),
  };
  const B = {}; const b = k => B[k] || (B[k] = new MeshBatch());
  // ---- revestimiento de los recintos: caras interiores, con vanos donde otro recinto toca la cara
  const quadX = (bt, x, z0, z1, y0, y1, nx) => { if (nx > 0) bt.quad([x, y0, z1], [x, y0, z0], [x, y1, z0], [x, y1, z1], [1, 0, 0], [z1, y0 - FL], [z0, y0 - FL], [z0, y1 - FL], [z1, y1 - FL]); else bt.quad([x, y0, z0], [x, y0, z1], [x, y1, z1], [x, y1, z0], [-1, 0, 0], [z0, y0 - FL], [z1, y0 - FL], [z1, y1 - FL], [z0, y1 - FL]); };
  const quadZ = (bt, z, x0, x1, y0, y1, nz) => { if (nz > 0) bt.quad([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], [0, 0, 1], [x0, y0 - FL], [x1, y0 - FL], [x1, y1 - FL], [x0, y1 - FL]); else bt.quad([x1, y0, z], [x0, y0, z], [x0, y1, z], [x1, y1, z], [0, 0, -1], [x1, y0 - FL], [x0, y0 - FL], [x0, y1 - FL], [x1, y1 - FL]); };
  const E = 0.012;                                                                     // separación del concreto (sin parpadeo)
  for (const r of V) {
    if (r.noLining) continue;                                                          // v1.6: el modelo de Blender trae su revestimiento
    const others = V.filter(o => o !== r && o.T === r.T);
    // paredes: x = x0 (normal +x), x = x1 (normal −x), z = z0 (+z), z = z1 (−z)
    for (const [axis, pos, n] of [['x', r.x0, 1], ['x', r.x1, -1], ['z', r.z0, 1], ['z', r.z1, -1]]) {
      const lo = axis === 'x' ? r.z0 : r.x0, hi = axis === 'x' ? r.z1 : r.x1, yTop = Math.min(r.y1, r.room === 'escalera' ? TOP : r.y1);
      // tramos abiertos: otros recintos adyacentes a esta cara
      const opens = others.filter(o => (axis === 'x' ? Math.abs((n > 0 ? o.x1 : o.x0) - pos) < 1e-3 && o.z0 < hi && o.z1 > lo : Math.abs((n > 0 ? o.z1 : o.z0) - pos) < 1e-3 && o.x0 < hi && o.x1 > lo))
        .map(o => ({ a: Math.max(lo, axis === 'x' ? o.z0 : o.x0), b: Math.min(hi, axis === 'x' ? o.z1 : o.x1), y: Math.min(yTop, o.y1) }));
      const cuts = [...new Set([lo, hi, ...opens.flatMap(o => [o.a, o.b])])].sort((p, q) => p - q);
      for (let i = 0; i < cuts.length - 1; i++) {
        const a = cuts[i], c = cuts[i + 1], mid = (a + c) / 2, op = opens.find(o => mid > o.a && mid < o.b), y0 = op ? op.y : r.y0;
        if (y0 >= yTop - 1e-3) continue;
        const bt = op ? b('ceilWall') : b('wall');                                    // dinteles: blanco liso
        if (axis === 'x') quadX(bt, pos + n * E, a, c, y0, yTop, n); else quadZ(bt, pos + n * E, a, c, y0, yTop, n);
      }
    }
    if (r.room !== 'escalera') { const f = b(r.room === 'nicho' ? 'plate' : 'floor'); f.quad([r.x0, r.y0 + E, r.z1], [r.x1, r.y0 + E, r.z1], [r.x1, r.y0 + E, r.z0], [r.x0, r.y0 + E, r.z0], [0, 1, 0], [r.x0, -r.z1], [r.x1, -r.z1], [r.x1, -r.z0], [r.x0, -r.z0]); }
    if (r.room !== 'escalera') { const c = b('ceil'); c.quad([r.x0, r.y1 - E, r.z0], [r.x1, r.y1 - E, r.z0], [r.x1, r.y1 - E, r.z1], [r.x0, r.y1 - E, r.z1], [0, -1, 0], [0, 0], [1, 0], [1, 1], [0, 1]); }
  }
  for (const T of TUNNELS) {
    const sx0 = T.sx0, sx1 = T.sx1, L = T.zBot - T.zTop, rise = (TOP - FL) / RISERS, go = L / RISERS;
    // ---- escalera: peldaños de concreto, faldón azul inclinado en ambas paredes, pasamanos amarillo, nariz amarilla
    for (let k = 0; k < RISERS; k++) {
      const y = TOP - (k + 1) * rise, z0 = T.zTop + k * go, z1 = z0 + go;
      if (y <= FL + 1e-3) continue;
      b('step').box(sx0, FL, z0, sx1, y, z1, ['py', 'pz']);              // huella y contrahuella (mira al sur, hacia abajo)
      b('nose').box(sx0 + 0.03, y, z1 - 0.07, sx1 - 0.03, y + 0.006, z1 + 0.004, ['py', 'pz']);   // banda antideslizante en la nariz (foto 07)
      col.addBox(sx0, FL, z0, sx1, y, z1, 'escalera', true);
    }
    b('yellowF').box(sx0, FL + 0.001, T.zBot - 0.02, sx1, FL + 0.012, T.zBot + 0.45, ['py']);      // franja amarilla al pie
    for (const [x, n] of [[sx0 + E * 2, 1], [sx1 - E * 2, -1]]) {
      for (let k = 0; k < RISERS; k++) {                                              // faldón azul que sigue los peldaños
        const z0 = T.zTop + k * go, z1 = z0 + go, ya = TOP - k * rise, yb = TOP - (k + 1) * rise;
        if (n > 0) b('blueIn').quad([x, yb - 0.05, z1], [x, ya - 0.05, z0], [x, ya + 0.3, z0], [x, yb + 0.3, z1], [1, 0, 0], [0, 0], [1, 0], [1, 1], [0, 1]);
        else b('blueIn').quad([x, ya - 0.05, z0], [x, yb - 0.05, z1], [x, yb + 0.3, z1], [x, ya + 0.3, z0], [-1, 0, 0], [0, 0], [1, 0], [1, 1], [0, 1]);
      }
    }
    { const hr = new THREE.CylinderGeometry(0.035, 0.035, 1, 10), a = new THREE.Vector3(sx0 + 0.08, TOP + 0.9, T.zTop + 0.2), c = new THREE.Vector3(sx0 + 0.08, FL + 0.95, T.zBot + 0.1), d = c.clone().sub(a), Lh = d.length();
      if (!T.oculto) {                                                                 // v1.6 fase 1: con la tapa puesta no baja el tramo inclinado
      hr.scale(1, Lh, 1); hr.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); hr.translate((a.x + c.x) / 2, (a.y + c.y) / 2, (a.z + c.z) / 2); b('rail').geometry(hr, new THREE.Matrix4());
      for (const t of [0.1, 0.4, 0.7, 0.95]) { const p = a.clone().lerp(c, t); b('rail').box(sx0, p.y - 0.04, p.z - 0.02, sx0 + 0.08, p.y + 0.01, p.z + 0.02); }
      }
      if (!T.oculto) for (const p of [c]) { const r2 = new THREE.CylinderGeometry(0.035, 0.035, 0.1, 10); r2.rotateZ(Math.PI / 2); r2.translate(sx0 + 0.05, p.y, p.z); b('rail').geometry(r2, new THREE.Matrix4()); const k2 = new THREE.SphereGeometry(0.036, 10, 6); k2.translate(p.x, p.y, p.z); b('rail').geometry(k2, new THREE.Matrix4()); }
      // arriba (foto 08): el pasamanos sigue horizontal sobre la losa y baja en un poste junto al extremo del antepecho
      const zp = T.zTop - 0.3, M4 = new THREE.Matrix4();
      const hz = new THREE.CylinderGeometry(0.035, 0.035, a.z - zp, 10); hz.rotateX(Math.PI / 2); hz.translate(a.x, a.y, (a.z + zp) / 2); b('rail').geometry(hz, M4);
      const po = new THREE.CylinderGeometry(0.035, 0.035, a.y - (TOP + 0.06), 10); po.translate(a.x, (a.y + TOP + 0.06) / 2, zp); b('rail').geometry(po, M4);
      for (const z of [a.z, zp]) { const k3 = new THREE.SphereGeometry(0.036, 10, 6); k3.translate(a.x, a.y, z); b('rail').geometry(k3, M4); }
      b('rail').box(a.x - 0.06, TOP + 0.06, zp - 0.06, a.x + 0.06, TOP + 0.075, zp + 0.06);                   // placa de anclaje
      col.addBox(a.x - 0.05, TOP, zp - 0.05, a.x + 0.05, a.y + 0.04, zp + 0.05, 'pasamanos', false); }
    // v1.6 fase 1: entrada oculta -> tapa de acero estriado con borde amarillo sobre el hueco de la escalera (transitable)
    if (T.oculto) {
      b('tapa').box(sx0, TOP + 0.06, T.zTop, sx1, TOP + 0.11, T.zBot);
      for (const [x0, x1, z0, z1] of [[sx0, sx1, T.zTop, T.zTop + 0.08], [sx0, sx1, T.zBot - 0.08, T.zBot], [sx0, sx0 + 0.08, T.zTop, T.zBot], [sx1 - 0.08, sx1, T.zTop, T.zBot]]) b('tapaBorde').box(x0, TOP + 0.11, z0, x1, TOP + 0.115, z1, ['py']);
      col.addBox(sx0, TOP, T.zTop, sx1, TOP + 0.11, T.zBot, 'tapa', true);
    }
    // ---- caseta exterior: losa con borde amarillo, antepechos blancos con remate y zócalo azules, molduras, cartel
    const ox0 = sx0 - 0.2, ox1 = sx1 + 0.2, oz0 = T.zTop, oz1 = T.zBot + 0.2, hh = T.head;
    // losa en anillo: deja libre el hueco de la escalera (sx0..sx1 × zTop..zBot)
    const ring = [[ox0 - 0.55, ox1 + 0.55, oz0 - 0.6, T.zTop], [ox0 - 0.55, ox1 + 0.55, T.zBot, oz1 + 0.55], [ox0 - 0.55, sx0, T.zTop, T.zBot], [sx1, ox1 + 0.55, T.zTop, T.zBot]];
    for (const [x0, x1, z0, z1] of ring) { b('plinth').box(x0, TOP, z0, x1, TOP + 0.06, z1, ['py', 'px', 'nx', 'pz', 'nz']); col.addBox(x0, TOP, z0, x1, TOP + 0.06, z1, 'losa', true); }
    for (const [x0, x1, z0, z1] of [[ox0 - 0.55, ox1 + 0.55, oz0 - 0.6, oz0 - 0.4], [ox0 - 0.55, ox1 + 0.55, oz1 + 0.35, oz1 + 0.55], [ox0 - 0.55, ox0 - 0.35, oz0 - 0.4, oz1 + 0.35], [ox1 + 0.35, ox1 + 0.55, oz0 - 0.4, oz1 + 0.35]]) b('yellowOut').box(x0, TOP + 0.06, z0, x1, TOP + 0.07, z1, ['py']);
    const wallH = (x0, x1, z0, z1, h) => {                                             // antepecho con remate azul, zócalo azul y molduras
      b('whiteOut').box(x0, TOP + 0.06, z0, x1, TOP + h, z1, ['px', 'nx', 'pz', 'nz']);
      b('blueOut').box(x0 - 0.03, TOP + h, z0 - 0.03, x1 + 0.03, TOP + h + 0.09, z1 + 0.03);
      b('blueOut').box(x0 - 0.012, TOP + 0.06, z0 - 0.012, x1 + 0.012, TOP + 0.2, z1 + 0.012, ['px', 'nx', 'pz', 'nz']);
      col.addBox(x0, TOP, z0, x1, TOP + h + 0.09, z1, 'antepecho', false);
    };
    wallH(ox0, sx0, oz0, oz1, 1.05); wallH(sx1, ox1, oz0, oz1, 1.05);                  // lados
    wallH(ox0, ox1, T.zBot, oz1, hh);                                                  // testero (más alto en PC-4)
    for (const [x, n] of [[ox0 - 0.006, -1], [ox1 + 0.006, 1]]) for (let z = oz0 + 0.35; z < oz1 - 1.0; z += 1.7) {   // molduras en relieve
      const zz = Math.min(z + 1.4, oz1 - 0.35); b('whiteOut').box(x - 0.01, TOP + 0.32, z, x + 0.01, TOP + 0.36, zz); b('whiteOut').box(x - 0.01, TOP + 0.85, z, x + 0.01, TOP + 0.89, zz);
      b('whiteOut').box(x - 0.01, TOP + 0.36, z, x + 0.01, TOP + 0.85, z + 0.04); b('whiteOut').box(x - 0.01, TOP + 0.36, zz - 0.04, x + 0.01, TOP + 0.85, zz);
    }
    { const lt = textTexture([T.id], { w: 256, h: 96, bg: '#1d4fb0', color: '#ffffff', font: 'bold 64px Arial', key: 'gal:' + T.id });
      const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.16), new THREE.MeshStandardMaterial({ map: lt, roughness: 0.5 })); pl.position.set((sx0 + sx1) / 2, TOP + hh - 0.14, T.zBot - 0.006); pl.rotation.y = Math.PI; group.add(pl); }
    // ---- vestíbulo: puerta de malla abierta, franjas de peligro, letreros de seguridad, mapa y teléfono
    // ds = lado de la puerta (+1 este, −1 oeste); los letreros del vestíbulo van en la pared opuesta a la puerta y el mapa
    // y el teléfono en la pared de la galería que queda enfrente de la puerta
    const [vx0, vx1, vz0, vz1] = T.vest, dz0 = T.doorZ[0], dz1 = T.doorZ[1], ds = doorSide(T), dX = ds > 0 ? vx1 : vx0, xOpp = ds > 0 ? vx0 : vx1, ry = -ds * Math.PI / 2;
    const xFar = ds > 0 ? T.cx[1] : T.cx[0];
    b('stripes').box(Math.min(dX - ds * 0.005, dX - ds * 0.02), FL + 2.15, dz0 - 0.1, Math.max(dX - ds * 0.005, dX - ds * 0.02), FL + 2.38, dz1 + 0.1, [ds > 0 ? 'nx' : 'px']);
    // v1.6: la hoja de malla abierta de la v1.5 se reemplaza por la puerta metálica interactiva modelada en Blender (marco,
    // hoja con paneles de malla, bisagras y manija), que se coloca en el vano desde main.js (Exploracion.worldDoor)
    const sign = (key, lines, opts, w, h, x, y, z, ry) => { const t2 = textTexture(lines, { key, ...opts }); const s = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t2, roughness: 0.6, emissive: 0xffffff, emissiveMap: t2, emissiveIntensity: 0.35 })); s.position.set(x, y, z); s.rotation.y = ry; group.add(s); return s; };
    if (T.portal) sign('gal:door:expl', ['GALERÍA DE EXPLORACIÓN · ENTORNO FICTICIO'], { w: 2048, h: 200, bg: '#1d4fb0', color: '#fff', font: 'bold 72px Arial' }, 1.6, 0.156, dX - ds * 0.02, FL + 2.5, (dz0 + dz1) / 2, ry);
    else sign('gal:door:' + T.id, [T.id], { w: 256, h: 96, bg: '#1d4fb0', color: '#fff', font: 'bold 64px Arial' }, 0.42, 0.16, dX - ds * 0.02, FL + 2.5, (dz0 + dz1) / 2, ry);
    sign('gal:cuidado', ['CUIDADO'], { w: 512, h: 160, bg: '#ffffff', color: '#111', font: 'bold 96px Arial' }, 0.5, 0.16, dX - ds * 0.03, FL + 1.75, (dz0 + dz1) / 2 - 0.9, ry);
    sign('gal:caution', ['CAUTION · CUIDADO', 'Espacio confinado: solo personal autorizado', 'Trabajos en caliente y pintura con permiso'], { w: 1024, h: 384, bg: '#f2d21a', color: '#111', font: 'bold 52px Arial' }, 1.1, 0.42, xOpp + ds * 0.02, FL + 1.75, (vz0 + vz1) / 2, -ry);
    sign('gal:casco', ['SE REQUIERE', 'CASCO'], { w: 256, h: 256, bg: '#1d4fb0', color: '#fff', font: 'bold 52px Arial' }, 0.3, 0.3, xOpp + ds * 0.02, FL + 1.2, (vz0 + vz1) / 2 + 0.7, -ry);
    sign('gal:indice', ['ÍNDICE DE PROTECCIÓN PERSONAL', 'casco · lentes · guantes · botas'], { w: 1024, h: 512, bg: '#e9eef2', color: '#1d4fb0', font: 'bold 54px Arial' }, 0.9, 0.45, (vx0 + vx1) / 2, FL + 1.65, vz1 - 0.02, Math.PI);
    if (!T.portal) sign('gal:tel', ['TELÉFONO'], { w: 512, h: 160, bg: '#f2c21b', color: '#111', font: 'bold 88px Arial' }, 0.5, 0.16, xFar - ds * 0.03, FL + 2.3, T.doorZ[0] - 1.7, ry);
    if (!T.portal) { const mp = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 0.68), new THREE.MeshStandardMaterial({ map: T0.mapTex(T), roughness: 0.5, emissive: 0xffffff, emissiveMap: T0.mapTex(T), emissiveIntensity: 0.3 })); mp.position.set(xFar - ds * 0.025, FL + 1.55, (dz0 + dz1) / 2); mp.rotation.y = ry; group.add(mp); }
    // ---- galería: líneas amarillas, tuberías, bandeja de cables, fluorescentes, salidas, extintores y cajas eléctricas
    const [gx0, gx1] = T.cx, [gz0, gz1] = T.cz;
    if (T.portal) { b('lamp').box(gx0 + 0.5, FL + 2.12, (gz0 + gz1) / 2 - 0.25, gx0 + 0.66, FL + 2.2 - E, (gz0 + gz1) / 2 + 0.25); continue; }   // esclusa: sólo una luminaria
    for (const x of [gx0 + 0.2, gx1 - 0.3]) b('yellowF').box(x, FL + 0.013, gz0 + 0.3, x + 0.1, FL + 0.018, gz1 - 0.3, ['py']);
    const pipe = (bt, x, y, r) => { const g = new THREE.CylinderGeometry(r, r, gz1 - gz0 - 0.4, 14); g.rotateX(Math.PI / 2); g.translate(x, y, (gz0 + gz1) / 2); b(bt).geometry(g, new THREE.Matrix4()); };
    pipe('yellowP', gx0 + 0.28, CE - 0.22, 0.12); pipe('redP', gx0 + 0.62, CE - 0.3, 0.09);
    for (let z = gz0 + 1; z < gz1 - 1; z += 3) { b('grey').box(gx0 + 0.02, CE - 0.42, z, gx0 + 0.85, CE - 0.38, z + 0.06); b('grey').box(gx0 + 0.82, CE - 0.42, z, gx0 + 0.86, CE - E, z + 0.06); }
    b('tray').box(gx1 - 0.62, CE - 0.42, gz0 + 0.3, gx1 - 0.08, CE - 0.38, gz1 - 0.3);                  // bandeja de cables (galvanizada)
    for (const x of [gx1 - 0.62, gx1 - 0.12]) b('tray').box(x, CE - 0.42, gz0 + 0.3, x + 0.04, CE - 0.3, gz1 - 0.3);
    b('dark').box(gx1 - 0.58, CE - 0.38, gz0 + 0.3, gx1 - 0.12, CE - 0.33, gz1 - 0.3);                  // cables
    for (let z = gz0 + 1.5; z < gz1 - 1; z += 2) b('grey').box(gx1 - 0.66, CE - 0.38, z, gx1 - 0.04, CE - E, z + 0.05);
    for (let z = gz0 + 2; z < gz1 - 1; z += 4.2) b('lamp').box((gx0 + gx1) / 2 - 0.08, CE - 0.08, z, (gx0 + gx1) / 2 + 0.08, CE - E, z + 1.2);
    for (const z of [gz0 + 0.6, gz1 - 0.6, (dz0 + dz1) / 2]) sign('gal:exit', ['EXIT'], { w: 256, h: 96, bg: '#2a2a2a', color: '#ff3b30', font: 'bold 72px Arial' }, 0.36, 0.14, (gx0 + gx1) / 2, CE - 0.3, z + 0.3, 0);
    const atDoor = (za, zb = za) => zb > dz0 - 2.2 && za < dz1 + 1.0;   // tramo del vano, el mapa y el teléfono: sin extintores ni cajas
    for (let z = gz0 + 5; z < gz1 - 2; z += 14) { if (atDoor(z - 0.2, z + 0.2)) continue; const ext = new THREE.CylinderGeometry(0.09, 0.09, 0.5, 12); ext.translate(gx1 - 0.13, FL + 0.95, z); b('redP').geometry(ext, new THREE.Matrix4()); b('redP').box(gx1 - 0.03, FL + 0.6, z - 0.18, gx1 - 0.015, FL + 1.35, z + 0.18); }
    for (let z = gz0 + 8.5; z < gz1 - 2; z += 11) { if (atDoor(z, z + 1.65)) continue; b('grey').box(gx0 + 0.015, FL + 1.3, z, gx0 + 0.2, FL + 1.9, z + 0.5); b('grey').box(gx0 + 0.015, FL + 1.0, z + 1.4, gx0 + 0.16, FL + 1.3, z + 1.65); }
    // puertas de malla cerradas en los extremos del tramo modelado (la galería real continúa)
    for (const [zz, nz] of [[gz0 + 0.05, 1], [gz1 - 0.05, -1]]) {
      if (T.nicho && nz < 0) continue;                                                 // v1.6: el extremo sur abre al paso del nicho PC-4
      const dm = new MeshBatch(); dm.box(gx0, FL, zz - 0.02, gx1, CE - 0.05, zz + 0.02); const me = new THREE.Mesh(dm.build(), M.mesh); group.add(me);
      b('grey').box(gx0, CE - 0.25, zz - 0.06, gx1, CE - 0.05, zz + 0.06); b('stripes').box(gx0, CE - 0.45, zz + nz * 0.07 - 0.01, gx1, CE - 0.25, zz + nz * 0.07 + 0.01);
      col.addBox(gx0, FL, zz - 0.08, gx1, CE, zz + 0.08, 'puerta de malla', false);
      sign('gal:cuidado2', ['CUIDADO', 'continúa la galería'], { w: 512, h: 256, bg: '#ffffff', color: '#111', font: 'bold 64px Arial' }, 0.5, 0.25, (gx0 + gx1) / 2, FL + 1.6, zz + nz * 0.05, nz > 0 ? 0 : Math.PI);
    }
    // ---- nichos: cabezales con franjas, maquetas de maquinaria y gabinetes
    for (const bay of baysOf(T)) {
      const xin = bay.side === 'w' ? bay.x1 : bay.x0, xout = bay.side === 'w' ? bay.x0 : bay.x1, s = bay.side === 'w' ? -1 : 1, zc = (bay.z0 + bay.z1) / 2;
      b('stripes').box(Math.min(xin, xin + s * 0.25), CE - 0.45, bay.z0, Math.max(xin, xin + s * 0.25), CE - 0.2, bay.z1, s < 0 ? ['px'] : ['nx']);
      b('yellowF').box(Math.min(xin, xin + s * 0.06), FL + 0.013, bay.z0, Math.max(xin, xin + s * 0.06), FL + 0.018, bay.z1, ['py']);
      const xm = (xin + xout) / 2 + s * 0.2;
      if (bay.kind === 'motor') {                                                          // motor, reductor y acople sobre bancada
        b('dark').box(xm - 0.6, FL, zc - 1.2, xm + 0.6, FL + 0.25, zc + 1.2);
        const mot = new THREE.CylinderGeometry(0.38, 0.38, 1.1, 18); mot.rotateX(Math.PI / 2); mot.translate(xm, FL + 0.7, zc - 0.55); b('grey').geometry(mot, new THREE.Matrix4());
        b('grey').box(xm - 0.45, FL + 0.25, zc + 0.05, xm + 0.45, FL + 1.15, zc + 0.95); b('dark').box(xm - 0.12, FL + 0.55, zc - 0.02, xm + 0.12, FL + 0.8, zc + 0.08);
        b('yellowP').box(xm - 0.5, FL + 1.15, zc + 0.2, xm + 0.5, FL + 1.2, zc + 0.8);
      } else if (bay.kind === 'control') {                                                 // gabinete de control de acero inoxidable
        const pm = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 1.3), M.panel); pm.position.set(xin + s * 0.335, FL + 1.25, zc); pm.rotation.y = s > 0 ? -Math.PI / 2 : Math.PI / 2; group.add(pm);
        b('steel').box(Math.min(xin + s * 0.34, xin + s * 0.64), FL + 0.5, zc - 0.45, Math.max(xin + s * 0.34, xin + s * 0.64), FL + 1.95, zc + 0.45);
        b('dark').box(xm - 0.25, FL, zc + 0.8, xm + 0.25, FL + 1.1, zc + 1.4);
      } else if (bay.kind === 'bomba') {                                                   // unidad hidráulica azul con tanque
        b('blueM').box(xm - 0.55, FL, zc - 0.9, xm + 0.55, FL + 0.9, zc + 0.3);
        const tk = new THREE.CylinderGeometry(0.32, 0.32, 1.3, 16); tk.translate(xm, FL + 0.65, zc + 1.0); b('grey').geometry(tk, new THREE.Matrix4());
        b('dark').box(xm - 0.3, FL + 0.9, zc - 0.6, xm + 0.3, FL + 1.3, zc - 0.1);
      } else {                                                                             // tableros eléctricos en fila
        for (let k = -1; k <= 1; k++) b('grey').box(Math.min(xout - s * 0.05, xout - s * 0.55), FL, zc + k * 0.9 - 0.42, Math.max(xout - s * 0.05, xout - s * 0.55), FL + 2.0, zc + k * 0.9 + 0.42);
      }
      col.addBox(Math.min(xm - 0.7, xm + 0.7), FL, zc - 1.3, Math.max(xm - 0.7, xm + 0.7), FL + 1.5, zc + 1.4, 'maquinaria', false);
    }
  }
  const mats = { wall: M.wall, ceilWall: M.ceil, floor: M.floor, plate: M.plate, nose: M.nose, ceil: M.ceil, step: M.stepC, yellowF: M.yellow, blueIn: M.blue, rail: M.yellow, plinth: M.concrete, yellowOut: M.yellowOut, whiteOut: M.white, blueOut: M.blueOut,
    stripes: M.stripes, grey: M.grey, dark: M.dark, tray: M.steel, yellowP: M.yellow, redP: M.red, lamp: M.lamp, steel: M.steel, blueM: M.blue,
    tapa: materials.hatch || materials.walkway || M.grey, tapaBorde: materials.hatchBorder || materials.yellow };   // v1.6 fase 1
  for (const [k, bt] of Object.entries(B)) { if (!bt.pos.length) continue; const me = new THREE.Mesh(bt.build(), mats[k] || M.grey); me.receiveShadow = true; me.castShadow = ['whiteOut', 'blueOut', 'plinth'].includes(k); me.name = 'galería:' + k; group.add(me); }
  group.traverse(o => { o.userData.info = { title: 'Accesos a la galería (PE-3 y PC-4)', text: 'Escaleras a las galerías de servicio dentro de los muros (ubicación según imagen satelital y fotos del paquete v1.5). Ambientación: letreros genéricos y maquinaria representativa; los tramos modelados terminan en puertas cerradas.' }; });
  return group;
}
