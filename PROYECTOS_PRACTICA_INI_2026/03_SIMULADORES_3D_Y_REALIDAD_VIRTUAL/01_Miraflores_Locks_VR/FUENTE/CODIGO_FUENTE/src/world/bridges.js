// V4 · Puentes y viaducto con estructura real: tablero con vigas, pretiles, pilas con viga cabezal y estribos.
// Sustituye la "cinta" genérica de la V3, que dibujaba los puentes de OSM como una franja bajo la calzada.
//  - Puentes de calle: los tramos OSM con bridge=yes (© OpenStreetMap contributors, ODbL). Cotas: interpolación entre
//    los extremos (igual que la calzada de roads.js), con gálibo mínimo sobre el agua.
//  - Viaducto del antiguo Puente Giratorio de Miraflores (data/puentes.js): se conserva sólo el viaducto de acceso
//    del lado este; el tramo giratorio sobre las esclusas fue desmantelado y no se dibuja.
// Luces entre pilas, secciones y cotas del viaducto: [EST] (no hay planos públicos); planta: OSM + satélite 2025-06-30.
import * as THREE from 'three';
import { MeshBatch } from './geom.js';
import { terrainAt } from './terrain.js';
import { ROADS } from './site.js';
import { bridgeH } from './roads.js';
import { VIADUCTO } from './data/puentes.js';
import { toTN as cocoliTN, CO as COCOLI } from './cocoli.js';
// V4.2: en Cocolí los dos tramos OSM bridge=yes de la cabeza superior cruzan SOBRE las compuertas rodantes, que ya forman
// el paso; no se dibuja un puente genérico con pilas dentro de la cámara.
export const inCocoliLock = (x, z) => { const [t, n] = cocoliTN(x, z), E = COCOLI.extent; return t > E.t0 - 40 && t < E.t1 && n > E.n0 && n < E.n1; };

const info = (obj, title, text) => { obj.traverse(o => { o.userData.info = { title, text }; }); return obj; };

// Re-muestreo uniforme de una polilínea: [{x, z, s, tx, tz, nx, nz}] (n = normal izquierda)
export function resample(pts, step) {
  const out = []; let s = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1], len = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.ceil(len / step));
    for (let k = 0; k < n; k++) out.push({ x: ax + (bx - ax) * k / n, z: az + (bz - az) * k / n, s: s + len * k / n });
    s += len;
  }
  const l = pts[pts.length - 1]; out.push({ x: l[0], z: l[1], s });
  for (let i = 0; i < out.length; i++) {
    const p = out[Math.max(0, i - 1)], q = out[Math.min(out.length - 1, i + 1)], dx = q.x - p.x, dz = q.z - p.z, L = Math.hypot(dx, dz) || 1;
    Object.assign(out[i], { tx: dx / L, tz: dz / L, nx: -dz / L, nz: dx / L });
  }
  return out;
}

// Cara plana: normal calculada a partir del orden de los vértices (antihorario visto desde fuera)
function face(B, p0, p1, p2, p3, u0, u1, v0, v1) {
  const ax = p1[0] - p0[0], ay = p1[1] - p0[1], az = p1[2] - p0[2], bx = p2[0] - p0[0], by = p2[1] - p0[1], bz = p2[2] - p0[2];
  const nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, l = Math.hypot(nx, ny, nz) || 1;
  B.quad(p0, p1, p2, p3, [nx / l, ny / l, nz / l], [u0, v0], [u1, v0], [u1, v1], [u0, v1]);
}
const P = (p, o, y) => [p.x + p.nx * o, y, p.z + p.nz * o];

// Franja barrida entre los desplazamientos laterales o0 < o1, con base yb(p) y techo yt(p)
function strip(B, line, o0, o1, yb, yt, f = { top: 1, bot: 1, left: 1, right: 1, caps: 1 }) {
  for (let i = 0; i < line.length - 1; i++) {
    const a = line[i], b = line[i + 1], ta = yt(a), tb = yt(b), ba = yb(a), bb = yb(b);
    if (f.top) face(B, P(a, o1, ta), P(b, o1, tb), P(b, o0, tb), P(a, o0, ta), o1, o1, a.s, b.s);
    if (f.bot) face(B, P(a, o0, ba), P(b, o0, bb), P(b, o1, bb), P(a, o1, ba), o0, o0, a.s, b.s);
    if (f.left) face(B, P(a, o1, ba), P(b, o1, bb), P(b, o1, tb), P(a, o1, ta), a.s, b.s, Math.min(ba, bb), Math.max(ta, tb));
    if (f.right) face(B, P(b, o0, bb), P(a, o0, ba), P(a, o0, ta), P(b, o0, tb), -b.s, -a.s, Math.min(ba, bb), Math.max(ta, tb));
  }
  if (f.caps) {
    const a = line[0], b = line[line.length - 1];
    face(B, P(a, o0, yb(a)), P(a, o1, yb(a)), P(a, o1, yt(a)), P(a, o0, yt(a)), o0, o1, yb(a), yt(a));
    face(B, P(b, o1, yb(b)), P(b, o0, yb(b)), P(b, o0, yt(b)), P(b, o1, yt(b)), -o1, -o0, yb(b), yt(b));
  }
}

// Caja orientada según la tangente en p (eje local x = tangente, z = normal)
function obox(B, p, l, w, y0, y1) {
  const g = new THREE.BoxGeometry(l, y1 - y0, w), uv = g.attributes.uv, pos = g.attributes.position, nor = g.attributes.normal;
  for (let i = 0; i < uv.count; i++) {                      // UV en metros según la cara
    const ax = Math.abs(nor.getX(i)), ay = Math.abs(nor.getY(i));
    uv.setXY(i, ax > 0.5 ? pos.getZ(i) : pos.getX(i), ay > 0.5 ? pos.getZ(i) : pos.getY(i) + (y0 + y1) / 2);
  }
  const m = new THREE.Matrix4().makeRotationY(Math.atan2(-p.tz, p.tx)); m.setPosition(p.x, (y0 + y1) / 2, p.z);
  B.geometry(g, m); g.dispose();
}
function column(B, x, z, r, y0, y1) {
  const g = new THREE.CylinderGeometry(r, r, y1 - y0, 14, 1, true), uv = g.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 2 * Math.PI * r, uv.getY(i) * (y1 - y0) + y0);
  B.geometry(g, new THREE.Matrix4().makeTranslation(x, (y0 + y1) / 2, z)); g.dispose();
}

// Construye un puente sobre el eje 'pts'. deck(p) = cota de la rodadura.
function buildBridge(B, col, pts, o) {
  const { w, deck, thick = 1.1, parH = 0.95, parT = 0.3, span = 20, girders = true, topAsphalt = false, tag = 'puente' } = o;
  const line = resample(pts, 2), L = line[line.length - 1].s, hw = w / 2;
  const top = p => deck(p), bot = p => deck(p) - thick;
  // tablero: losa (fondo y testeros), rodadura entre pretiles, pretiles de concreto
  strip(B.conc, line, -hw, hw, bot, p => deck(p) - 0.03, { bot: 1, caps: 1, top: !topAsphalt });
  if (topAsphalt) strip(B.asph, line, -hw + parT, hw - parT, bot, top, { top: 1 });
  for (const [o0, o1] of [[hw - parT, hw], [-hw, -hw + parT]]) strip(B.conc, line, o0, o1, bot, p => deck(p) + parH, { top: 1, left: 1, right: 1, caps: 1 });
  // vigas longitudinales bajo la losa
  const gb = p => deck(p) - thick - 0.9;
  if (girders) for (const c of w > 8 ? [-hw + 1.6, hw - 1.6] : [0]) strip(B.conc, line, c - 0.35, c + 0.35, gb, bot, { bot: 1, left: 1, right: 1, caps: 0 });
  // pilas: viga cabezal + columnas hasta el terreno o el lecho del cauce
  const piers = [];
  const nSp = Math.max(1, Math.round(L / span));
  for (let k = 1; k < nSp; k++) piers.push(L * k / nSp);
  for (const s of piers) {
    const p = line.reduce((b, q) => Math.abs(q.s - s) < Math.abs(b.s - s) ? q : b);
    const yCap = gb(p), g = terrainAt(p.x, p.z);
    if (yCap - g < 1.2) continue;
    obox(B.conc, p, 1.4, w + 0.4, yCap - 1.1, yCap);
    const offs = w > 8 ? [-hw + 1.6, hw - 1.6] : [0];
    for (const c of offs) {
      const cx = p.x + p.nx * c, cz = p.z + p.nz * c, gy = Math.min(terrainAt(cx, cz), g) - 1.0;
      column(B.conc, cx, cz, w > 8 ? 0.6 : 0.5, gy, yCap - 1.1);
      col.addBox(cx - 0.6, gy, cz - 0.6, cx + 0.6, yCap, cz + 0.6, tag, false);
    }
  }
  // estribos: muro desde el terreno hasta el fondo del tablero en cada extremo
  for (const p of [line[0], line[line.length - 1]]) {
    const g = terrainAt(p.x, p.z);
    if (bot(p) - g > 0.6) obox(B.conc, p, 1.6, w + 0.6, g - 1.0, bot(p));
  }
  // colisión: rodadura caminable por tramos de 4 m + pretiles
  for (let i = 0; i < line.length - 2; i += 2) {
    const a = line[i], b = line[Math.min(i + 2, line.length - 1)], m = line[i + 1];
    col.addSegment(a.x, a.z, b.x, b.z, w - 2 * parT, bot(m), top(m), tag, true);
    for (const off of [hw - parT / 2, -hw + parT / 2]) col.addSegment(a.x + a.nx * off, a.z + a.nz * off, b.x + b.nx * off, b.z + b.nz * off, parT, bot(m), top(m) + parH, tag, false);
  }
  return { line, L };
}

// Distancia mínima en planta a los ejes de puentes y viaducto (para que la vegetación no los atraviese)
const AXES = [];
export function nearBridge(x, z, margin = 0) {
  for (const { pts, hw } of AXES) {
    for (let i = 0; i < pts.length - 1; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1], vx = bx - ax, vz = bz - az, l2 = vx * vx + vz * vz || 1;
      const t = Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / l2));
      if (Math.hypot(x - ax - vx * t, z - az - vz * t) < hw + margin) return true;
    }
  }
  return false;
}
AXES.push({ pts: VIADUCTO.eje, hw: VIADUCTO.ancho / 2 });
for (const r of ROADS) if (r.bridge && r.cls !== 4 && !inCocoliLock(...r.pts[0])) AXES.push({ pts: r.pts, hw: r.width / 2 + 0.8 });

export function buildBridges(materials, col) {
  const group = new THREE.Group(); group.name = 'puentes';
  const selectables = [];
  // ---- Puentes de calle (OSM bridge=yes)
  {
    const B = { conc: new MeshBatch(), asph: new MeshBatch() };
    for (const r of ROADS) {
      if (!r.bridge || r.cls === 4 || r.pts.length < 2 || inCocoliLock(...r.pts[0])) continue;
      const hf = bridgeH(r.pts), deck = p => hf(p.x, p.z) + 0.1;     // misma rasante que la calzada de roads.js
      buildBridge(B, col, r.pts, { w: r.width + 1.6, deck, thick: 0.9, span: 18, girders: r.width >= 5 });
    }
    if (B.conc.pos.length) {
      const m = new THREE.Mesh(B.conc.build(), materials.deck); m.castShadow = m.receiveShadow = true; m.name = 'puentes de calle';
      group.add(info(m, 'Puente', 'Puente de calle según OpenStreetMap (bridge=yes) e imagen satelital 2025-06-30. Estructura, luces y cotas estimadas.'));
      selectables.push(m);
    }
  }
  // ---- Viaducto del antiguo Puente Giratorio de Miraflores
  {
    const B = { conc: new MeshBatch(), asph: new MeshBatch() };
    const pts = VIADUCTO.eje, L = resample(pts, 2).at(-1).s;
    // Rasante [EST]: ~18 m en casi todo el recorrido (≈5-6 m sobre la explanada inferior de 11,9 m, para dejar paso a las
    // calles de servicio que cruzan por debajo según OSM), con ligera pendiente hacia el extremo este.
    const deck = p => 18.0 - 0.6 * Math.max(0, (p.s - (L - 120)) / 120);
    const { line } = buildBridge(B, col, pts, { w: VIADUCTO.ancho, deck, thick: 1.1, span: 22, topAsphalt: true, tag: 'viaducto' });
    // barrera de cierre en ambos extremos (vía clausurada, access=no)
    for (const p of [line[0], line.at(-1)]) obox(B.conc, p, 0.5, VIADUCTO.ancho - 0.6, deck(p), deck(p) + 1.1);
    const g = new THREE.Group(); g.name = 'Viaducto del antiguo puente giratorio';
    const mc = new THREE.Mesh(B.conc.build(), materials.deck), ma = new THREE.Mesh(B.asph.build(), materials.asphalt);
    mc.castShadow = mc.receiveShadow = true; ma.receiveShadow = true;
    g.add(mc, ma);
    info(g, 'Viaducto del antiguo Puente Giratorio de Miraflores', `Viaducto de acceso de ~${Math.round(L)} m que llevaba al puente giratorio sobre las esclusas inferiores. El tramo giratorio fue desmantelado; queda sólo este viaducto, hoy clausurado. Trazado: OpenStreetMap e imagen satelital 2025-06-30. Altura, luces y sección estimadas.`);
    group.add(g); selectables.push(g);
  }
  return { group, selectables };
}
