// V4.3 · Director de la simulación autónoma de Miraflores (equivalente al «WorldSimulationDirector» pedido, adaptado al
// código existente). Es una recreación visual, NO un procedimiento operativo real del Canal.
//
// - Cada vía tiene su propia máquina de estados de esclusaje (LaneTraffic): aproximación, apertura de compuertas,
//   entrada remolcada por cuatro locomotoras, cierre, nivelación por gravedad, paso entre cámaras, salida y cierre.
//   Las nivelaciones se deciden según los niveles REALES del momento (operations.js), de modo que nunca hay saltos de
//   agua ni de compuertas: si la vía quedó en otro estado (por ejemplo, tras el control manual del jugador) primero se
//   prepara.
// - Un buque sólo avanza hacia una compuerta cuando esa compuerta ya está abierta (cada movimiento empieza después de la
//   etapa de apertura correspondiente) y sólo hay un buque por vía dentro de las esclusas; el siguiente espera fondeado a
//   un costado del canal de acceso hasta que el anterior despeja su ruta. Los sentidos se alternan.
// - Las cuatro locomotoras de cada vía son permanentes: esperan en el extremo de entrada, remolcan y quedan en el extremo
//   de salida (que es el de entrada del siguiente buque). Usan sólo sus vías de remolque y el registro de ocupación
//   impide que dos unidades se acerquen a menos de LOCO_GAP.
// - Precedencia: ambiente autónomo → evento solicitado (tránsito de ejemplo) → control manual del jugador. El control
//   manual de una vía sólo se concede con la vía libre y pausa únicamente esa vía; la otra vía y Cocolí siguen.
import * as THREE from 'three';
import { LANES, LEVEL, Z } from '../core/config.js';
import { events } from '../core/events.js';
import { createShip } from '../world/ship.js';
import { createLocomotive, placeOnTrack, trackRegistry, LOCO_GAP } from '../world/locomotive.js';
import { TRACKS } from '../world/locks.js';
import { pacCenterline } from '../world/site.js';
// V5.0 · Canal del Pacífico: eje navegable desde el final de la región detallada hasta pasar el Puente de las Américas
let PAC_S = null; const pacS = () => PAC_S || (PAC_S = pacCenterline(-460, 2450, 7900, 100));

const APEX = 6.2;                                   // avance del vértice de las hojas cerradas aguas arriba
const PANAMAX = ['contenedores', 'granelero', 'petrolero', 'portavehiculos'];
const ROUTES = {                                    // rutas por agua (medidas sobre la máscara de agua del sitio)
  S: lane => [[-260, 2100], [-150, 1800], [lane.x * 0.6 - 30, 1400]],
  N: lane => [[lane.x * 3, -2100], [lane.x * 1.5, -1300]],
  waitS: lane => lane.id === 'O' ? [-72, 770] : [96, 800],
  waitN: lane => lane.id === 'O' ? [-175, -860] : [122, -930],
};
const MERGE_S = 600, MERGE_N = -640;

// ---------------------------------------------------------------- trayectoria de un buque
export class Path {
  constructor(pts) {
    this.p = pts; this.s = [0];
    for (let i = 1; i < pts.length; i++) this.s.push(this.s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    this.len = this.s[this.s.length - 1];
  }
  at(s) {
    s = Math.max(0, Math.min(this.len, s));
    let i = 1; while (i < this.s.length - 1 && this.s[i] < s) i++;
    const t = (s - this.s[i - 1]) / Math.max(1e-6, this.s[i] - this.s[i - 1]), a = this.p[i - 1], b = this.p[i];
    return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  }
  // s del punto del eje de la vía con z dado (tramo recto entre las fusiones)
  sAtZ(z) { for (let i = 1; i < this.p.length; i++) { const a = this.p[i - 1], b = this.p[i]; if (Math.abs(a[0] - b[0]) < 1e-6 && (z - a[1]) * (z - b[1]) <= 0) return this.s[i - 1] + Math.abs(z - a[1]); } return null; }
}

// ---------------------------------------------------------------- buque en movimiento (cinemático, con aceleración)
export class ShipMover {
  constructor(mesh, path, s) { this.mesh = mesh; this.path = path; this.s = s; this.v = 0; this.target = s; this.vmax = 0; this.spec = mesh.userData.spec; this.fade = 0; this.fadeDir = 1; }
  get L() { return this.spec.length; }
  moveTo(s, vmax) { this.target = s; this.vmax = vmax; }
  arrived() { return Math.abs(this.target - this.s) < 0.05 && Math.abs(this.v) < 0.05; }
  update(dt, k) {
    const d = this.target - this.s, a = 0.12 * k * k, brake = Math.sqrt(2 * a * Math.abs(d));
    const want = Math.sign(d) * Math.min(this.vmax * k, brake);
    this.v += Math.max(-a * dt, Math.min(a * dt, want - this.v));
    if (Math.abs(d) < 0.05 && Math.abs(this.v) < 0.3) { this.s = this.target; this.v = 0; } else this.s += this.v * dt;
  }
  pose(water) {
    const [x, z] = this.path.at(this.s), dir = Math.sign(this.v) || this.lastDir || 1; this.lastDir = dir;
    const [xa, za] = this.path.at(this.s - 45), [xb, zb] = this.path.at(this.s + 45);
    this.mesh.position.set(x, water.levelAt(x, z) - this.spec.draft, z);
    this.mesh.rotation.y = Math.atan2(-(xb - xa), -(zb - za));
    // proa y popa en planta (para locomotoras, ocupación y sonido)
    const hx = (xb - xa), hz = (zb - za), hl = Math.hypot(hx, hz) || 1;
    this.bow = [x + hx / hl * this.L / 2, z + hz / hl * this.L / 2]; this.stern = [x - hx / hl * this.L / 2, z - hz / hl * this.L / 2];
  }
}

// fundido de entrada/salida (los buques aparecen y desaparecen a ~2 km, en el horizonte)
export function setOpacity(obj, o) {
  obj.visible = o > 0.01;
  obj.traverse(m => { if (!m.isMesh) return; const mats = Array.isArray(m.material) ? m.material : [m.material]; for (const mt of mats) { if (mt.userData.shared) continue; if (mt.userData.baseT === undefined) mt.userData.baseT = mt.transparent; mt.transparent = o < 0.999 || mt.userData.baseT; mt.opacity = o; mt.depthWrite = o > 0.6; } });
}

// ---------------------------------------------------------------- tráfico de una vía
class LaneTraffic {
  constructor(dir, lane) {
    this.D = dir; this.lane = lane; this.id = lane.id;
    this.mode = 'auto';            // 'auto' | 'manual' | 'pendiente' (control manual pedido, se concede al terminar)
    this.cur = null;               // tránsito en curso { ship, north, stages, i }
    this.next = null;              // buque en espera { ship, north }
    this.request = null;           // sentido pedido desde el panel del tránsito de ejemplo
    this.paused = false; this.lastNorth = null; this.idleT = 0; this.log = [];
    // locomotoras permanentes: vía de remolque del muro lateral y del muro central de esta vía; proa y popa en cada una
    const tr = TRACKS.filter(t => t.rack && t.lane === lane.id);
    this.locos = []; let n = lane.id === 'O' ? 211 : 231;
    for (const t of tr) for (const role of ['popa', 'proa']) {
      const mesh = createLocomotive(dir.materials, n++); dir.scene.add(mesh);
      const L = { mesh, track: t, role, z: (t.z0 + t.z1) / 2, attached: false, unit: null, facingNorth: true, speed: 0 };
      this.locos.push(L);
    }
    const cg = new THREE.BufferGeometry(); cg.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(4 * 6), 3));
    this.cables = new THREE.LineSegments(cg, new THREE.LineBasicMaterial({ color: 0x1c1c1c })); this.cables.frustumCulled = false; dir.scene.add(this.cables);
  }
  get ops() { return this.D.ops; }
  say(text) { this.log.push([+this.D.clock.toFixed(1), text]); if (this.log.length > 60) this.log.shift(); if (this.D.focus === this.id) this.D.emitStage(this); }

  // ruta completa de un tránsito
  makePath(north) {
    const ln = this.lane, sAxis = [[ln.x, MERGE_S], [ln.x, MERGE_N]];
    // V5.0: hacia el sur la ruta sigue por el canal del Pacífico bajo el puente; los que llegan aparecen ~500 m antes
    // del punto de entrada de la V4.3 (mismos tiempos de tránsito), ya navegando por el canal
    const S = pacS();
    if (north) { const pre = S.slice().reverse(), p = new Path([...pre, ...ROUTES.S(ln), ROUTES.waitS(ln), ...sAxis, [ln.x, -1100], [ln.x * 1.5, -1700], [ln.x * 3, -2100]]); p.waitIdx = pre.length + 3; p.s0 = Math.max(0, p.s[pre.length] - 500); return p; }
    const p = new Path([...ROUTES.N(ln), ROUTES.waitN(ln), ...sAxis.slice().reverse(), [ln.x, 1000], [ln.x * 0.6 - 30, 1400], [-150, 1800], [-260, 2100], ...S]); p.waitIdx = 2; p.s0 = 0; return p;
  }

  // ---------- etapas del esclusaje (se construyen según el sentido; las nivelaciones dependen del estado real)
  buildStages(north) {
    const o = this.ops, L = this.id, sh = () => this.cur.mover;
    const cmd = (set, open) => () => { o._internal = true; const ok = o.command(L, set, open); o._internal = false; return ok; };
    const gateDone = set => () => !o.isMoving(L, set);
    const flowDone = () => !o.lanes[L].flow;
    const lvl = z => o.level(L, z);
    const eq = set => () => { if (o.lanes[L].flow) return false; o._internal = true; const ok = o.equalize(L, set); o._internal = false; return ok; };
    // asegurar un nivel: si ya está (±5 cm) no hace nada
    const ensure = (zone, target, set) => () => Math.abs(lvl(zone) - target) < 0.05 ? true : eq(set)();
    const sAt = bowZ => { const c = bowZ - (north ? -1 : 1) * sh().L / 2; return sh().path.sAtZ(c); };
    const move = (bowZ, v) => () => { sh().moveTo(sAt(bowZ), v); return true; };
    const arrived = () => sh().arrived();
    const locosParked = () => this.locos.every(l => Math.abs(l.z - l.goal) < 2);
    const S = [];
    S.push({ label: 'Preparando la vía', start: () => { for (const s of ['U', 'M', 'L']) if (o.lanes[L].sets[s].target > 0.5) cmd(s, false)(); if (o.lanes[L].sets.I.target < 0.5) cmd('I', true)(); return true; }, wait: () => ['U', 'M', 'L', 'I'].every(s => !o.isMoving(L, s)) && flowDone() });
    if (north) {
      S.push({ label: 'Aproximación desde el Pacífico · vaciando la cámara inferior al nivel del mar', start: () => { move(Z.L2 + 25, 5.0)(); return ensure('L', LEVEL.sea, 'L')(); }, wait: () => arrived() && flowDone() });
      S.push({ label: 'Abriendo las compuertas inferiores', start: cmd('L', true), wait: gateDone('L') });
      S.push({ label: 'Entrando en la cámara inferior, remolcado por las locomotoras', start: move(Z.M2 + 14, 2.2), wait: () => arrived(), attach: true, needLocos: locosParked });
      S.push({ label: 'Cerrando las compuertas inferiores', start: cmd('L', false), wait: gateDone('L'), attach: true });
      S.push({ label: 'Preparando la cámara superior (nivel del lago)', start: ensure('U', LEVEL.lake, 'U'), wait: flowDone, attach: true });
      S.push({ label: 'Igualando cámaras: el agua de la cámara superior llena la inferior', start: eq('M'), wait: flowDone, attach: true });
      S.push({ label: 'Abriendo las compuertas centrales', start: cmd('M', true), wait: gateDone('M'), attach: true });
      S.push({ label: 'Avanzando a la cámara superior', start: move(Z.U2 + 6, 2.2), wait: arrived, attach: true });
      S.push({ label: 'Cerrando las compuertas centrales', start: cmd('M', false), wait: gateDone('M'), attach: true });
      S.push({ label: 'Llenando la cámara superior desde el Lago Miraflores', start: eq('U'), wait: flowDone, attach: true });
      S.push({ label: 'Abriendo las compuertas superiores', start: cmd('U', true), wait: gateDone('U'), attach: true });
      S.push({ label: 'Saliendo al Lago Miraflores', start: () => { sh().moveTo(sh().path.len, 5.0); return true; }, wait: () => sh().stern && sh().stern[1] < Z.U1 - APEX - 12, attach: true, release: true });
      S.push({ label: 'Cerrando las compuertas superiores', start: cmd('U', false), wait: gateDone('U') });
    } else {
      S.push({ label: 'Aproximación desde el Lago Miraflores · llenando la cámara superior', start: () => { move(Z.U1 - 30, 5.0)(); return ensure('U', LEVEL.lake, 'U')(); }, wait: () => arrived() && flowDone() });
      S.push({ label: 'Abriendo las compuertas superiores', start: cmd('U', true), wait: gateDone('U') });
      S.push({ label: 'Entrando en la cámara superior, remolcado por las locomotoras', start: move(Z.M1 - 14, 2.2), wait: () => arrived(), attach: true, needLocos: locosParked });
      S.push({ label: 'Cerrando las compuertas superiores', start: cmd('U', false), wait: gateDone('U'), attach: true });
      S.push({ label: 'Preparando la cámara inferior (nivel del mar)', start: ensure('L', LEVEL.sea, 'L'), wait: flowDone, attach: true });
      S.push({ label: 'Igualando cámaras: la cámara superior desagua en la inferior', start: eq('M'), wait: flowDone, attach: true });
      S.push({ label: 'Abriendo las compuertas centrales', start: cmd('M', true), wait: gateDone('M'), attach: true });
      S.push({ label: 'Avanzando a la cámara inferior', start: move(Z.L1 - 14, 2.2), wait: arrived, attach: true });
      S.push({ label: 'Cerrando las compuertas centrales', start: cmd('M', false), wait: gateDone('M'), attach: true });
      S.push({ label: 'Vaciando la cámara inferior hacia el Pacífico', start: eq('L'), wait: flowDone, attach: true });
      S.push({ label: 'Abriendo las compuertas inferiores', start: cmd('L', true), wait: gateDone('L'), attach: true });
      S.push({ label: 'Saliendo hacia el Pacífico', start: () => { sh().moveTo(sh().path.len, 5.0); return true; }, wait: () => sh().stern && sh().stern[1] > Z.L2 + 12, attach: true, release: true });
      S.push({ label: 'Cerrando las compuertas inferiores', start: cmd('L', false), wait: gateDone('L') });
    }
    return S;
  }

  // ---------- ciclo de la vía
  spawnNext(north) {
    const ship = this.D.takeShip(); if (!ship) return;
    const path = this.makePath(north), mover = new ShipMover(ship, path, path.s0 || 0);
    const sw = path.s[path.waitIdx];         // punto de fondeo
    mover.moveTo(sw, 4.0); mover.fade = 0; setOpacity(ship, 0); ship.visible = true;
    this.next = { mover, north, waitS: sw };
    this.say(`Buque «${ship.userData.spec.name}» (${ship.userData.spec.label}) se dirige al fondeadero ${north ? 'del Pacífico' : 'del lago'}`);
  }
  canStart() {
    if (!this.next || !this.next.mover.arrived()) return false;
    if (this.cur) return false;
    // el buque que salió por el mismo lado debe haber despejado la ruta de entrada
    for (const d of this.D.departing) if (d.laneId === this.id && d.north !== this.next.north) {
      const z = d.mover.path.at(d.mover.s)[1];
      if (this.next.north ? z < 900 && z > 0 : z > -1000 && z < 0) return false;
    }
    return true;
  }
  startTransit() {
    const n = this.next; this.next = null;
    this.cur = { mover: n.mover, north: n.north, stages: this.buildStages(n.north), i: -1, released: false };
    this.lastNorth = n.north;
    this.ops.locked[this.id] = true;
    this.D.events.push({ t: this.D.clock, lane: this.id, type: 'inicio', north: n.north });
    this.advance();
  }
  advance() {
    const c = this.cur; c.i++;
    if (c.i >= c.stages.length) { this.finish(); return; }
    const s = c.stages[c.i]; s.started = false; s.retry = 0;
    this.say(s.label);
    events.emit('sim:stage', { laneId: this.id, label: s.label, index: c.i, total: c.stages.length });
  }
  finish() {
    const c = this.cur; this.cur = null;
    if (!c.released) this.release(c);
    this.ops.locked[this.id] = this.mode !== 'manual';
    this.D.events.push({ t: this.D.clock, lane: this.id, type: 'fin', north: c.north });
    this.say('Tránsito terminado');
    if (this.mode === 'pendiente') { this.mode = 'manual'; this.ops.locked[this.id] = false; events.emit('ops:message', { type: 'info', text: `Control manual concedido: ${this.lane.name}.` }); events.emit('ops:change'); }
  }
  release(c) {
    c.released = true;
    for (const l of this.locos) l.attached = false;
    this.D.departing.push({ mover: c.mover, laneId: this.id, north: c.north });
  }
  update(dt, k) {
    // buque en espera: navega hasta el fondeadero y espera turno
    if (this.next) this.next.mover.update(dt, k);
    if (this.mode === 'manual') { this.updateLocos(dt, k, null); return; }
    if (!this.cur) {
      if (!this.next) { const north = this.request ? this.request === 'norte' : this.lastNorth === null ? true : !this.lastNorth; this.request = null; this.spawnNext(north); }
      else if (this.mode === 'auto' && this.canStart()) this.startTransit();
      else if (this.mode === 'pendiente' && !this.cur) { this.mode = 'manual'; this.ops.locked[this.id] = false; events.emit('ops:change'); }
    }
    const c = this.cur;
    if (c && !this.paused) {
      const s = c.stages[c.i];
      if (!s.started) {
        if (s.needLocos && !s.needLocos()) { this.updateLocos(dt, k, c); c.mover.update(dt, k); return; }
        s.retry -= dt;
        if (s.retry <= 0) { const ok = s.start ? s.start() : true; if (ok === false) s.retry = 1.0; else s.started = true; }
      }
      if (s.release && !c.released && s.wait && s.wait()) this.release(c);
      if (!c.released) c.mover.update(dt, k);
      if (s.started && (!s.wait || s.wait())) this.advance();
    }
    this.updateLocos(dt, k, this.cur && !this.cur.released ? this.cur : null);
  }
  // ---------- locomotoras: espera en el extremo de entrada del siguiente buque, remolque, separación garantizada
  updateLocos(dt, k, c) {
    const nextNorth = c ? c.north : this.next ? this.next.north : this.lastNorth === null ? true : !this.lastNorth;
    const attached = c && c.stages[c.i]?.attach && c.stages[c.i].started !== undefined && c.i >= 3;
    const pos = this.cables.geometry.attributes.position; let ci = 0;
    // papeles según el orden en cada vía y el sentido del buque (dos unidades de una misma vía nunca se adelantan):
    // la de proa es la que queda del lado de la salida; sólo se reasignan mientras no remolcan
    if (!attached) {
      const north = c ? c.north : nextNorth, byTrack = {};
      for (const L of this.locos) (byTrack[L.track.id] ||= []).push(L);
      for (const pair of Object.values(byTrack)) { pair.sort((a, b) => a.z - b.z); pair[0].role = north ? 'proa' : 'popa'; pair[pair.length - 1].role = north ? 'popa' : 'proa'; }
    }
    for (const L of this.locos) {
      const t = L.track, north = c ? c.north : nextNorth;
      let goal;
      if (attached) {
        const m = c.mover, bowZ = m.bow[1], sternZ = m.stern[1];
        goal = L.role === 'proa' ? bowZ + (north ? -38 : 38) : sternZ + (north ? 38 : -38);
      } else {
        // estacionadas en el extremo de entrada: la de popa junto al final de la vía, la de proa por delante
        const end = north ? t.z1 - 8 : t.z0 + 8, dirIn = north ? -1 : 1;
        goal = L.role === 'popa' ? end : end + dirIn * (LOCO_GAP + 6);
      }
      let lo = t.z0 + 8, hi = t.z1 - 8;
      if ((L.role === 'proa') === north) hi -= LOCO_GAP; else lo += LOCO_GAP;
      goal = Math.max(lo, Math.min(hi, goal)); L.goal = goal;
      const vmax = (attached ? 3.0 : 4.5) * k, d = goal - L.z, a = 0.6 * k;
      const want = Math.sign(d) * Math.min(vmax, Math.sqrt(2 * a * Math.abs(d)));
      L.speed += Math.max(-a * dt, Math.min(a * dt, want - L.speed));
      if (Math.abs(d) < 0.03 && Math.abs(L.speed) < 0.2) L.speed = 0;
      const target = L.z + L.speed * dt;
      if (!L.unit) L.unit = trackRegistry.add({ track: t, z: L.z, mesh: L.mesh, kind: 'tránsito', role: L.role });
      const nz = trackRegistry.clampMove(L.unit, target); if (nz !== target) L.speed = 0;
      L.z = nz; L.unit.z = L.z;
      if (Math.abs(L.speed) > 0.05) L.facingNorth = L.speed < 0;
      placeOnTrack(L.mesh, t, L.z, L.facingNorth);
      // cable al buque
      const ship = c && c.mover.mesh, near = attached && Math.abs(L.z - goal) < 6;
      if (near && ship) {
        const ch = ship.userData.chocks, westSide = t.x < this.lane.x, portSide = westSide === north;
        const chock = (L.role === 'proa' ? (portSide ? ch.bowP : ch.bowS) : (portSide ? ch.sternP : ch.sternS)).clone();
        chock.applyEuler(ship.rotation).add(ship.position);
        const lp = L.mesh.position;
        pos.setXYZ(ci++, lp.x, lp.y + 3.4, lp.z); pos.setXYZ(ci++, chock.x, chock.y, chock.z);
      } else { pos.setXYZ(ci++, 0, -200, 0); pos.setXYZ(ci++, 0, -200, 0); }
    }
    pos.needsUpdate = true;
  }
}

// ---------------------------------------------------------------- director
export class MirafloresDirector {
  constructor(scene, ops, water, materials) {
    this.scene = scene; this.ops = ops; this.water = water; this.materials = materials;
    this.clock = 0; this.events = []; this.departing = []; this.focus = null; this.enabled = true;
    // grupo de buques Panamax creados durante la carga (sin tirones al aparecer): dos de cada tipo
    this.pool = [];
    for (let i = 0; i < 10; i++) { const s = createShip(materials, PANAMAX[i % 4]);   // V5.0: 10 (las salidas al sur recorren el canal del Pacífico)
      s.visible = false; s.userData.free = true; scene.add(s); this.pool.push(s); }
    for (const m of [materials.glass, materials.whiteMetal, materials.black]) if (m) m.userData.shared = true;
    this.lanes = Object.fromEntries(LANES.map(l => [l.id, new LaneTraffic(this, l)]));
    ops.speed = 6;                        // V4.3: compuertas ~20 s y nivelaciones ≤ 80 s en la simulación autónoma
  }
  takeShip() { const s = this.pool.find(p => p.userData.free); if (s) s.userData.free = false; return s; }
  freeShip(s) { s.visible = false; s.userData.free = true; }
  get k() { return Math.max(0.2, this.ops.speed / 6); }    // factor de velocidad de buques y locomotoras

  // estado inicial con actividad visible desde el primer cuadro (sin esperar a nadie)
  init() {
    const E = this.lanes.E, O = this.lanes.O;
    // Vía Este: buque de subida ya dentro de la cámara inferior, listo para igualar con la superior
    this.ops.setState('E', { U: LEVEL.lake, L: LEVEL.sea, sets: { U: 0, I: 1, M: 0, L: 0 } });
    E.spawnNext(true); const nE = E.next; nE.mover.s = nE.mover.path.sAtZ(Z.M2 + 14 + nE.mover.L / 2); nE.mover.target = nE.mover.s; setOpacity(nE.mover.mesh, 1); nE.mover.fade = 1;
    E.startTransit(); E.cur.i = 4; E.advance();                         // etapa «Preparando la cámara superior»
    E.cur.mover.pose(this.water);
    for (const l of E.locos) { const m = E.cur.mover; l.z = l.role === 'proa' ? m.bow[1] - 38 : m.stern[1] + 38; l.facingNorth = true; }
    // Vía Oeste: buque de bajada aproximándose a las compuertas superiores; la cámara superior debe llenarse
    this.ops.setState('O', { U: LEVEL.mid, L: LEVEL.sea, sets: { U: 0, I: 1, M: 0, L: 0 } });
    O.lastNorth = true; O.spawnNext(false); const nO = O.next; nO.mover.s = nO.mover.path.sAtZ(Z.U1 - 140 - nO.mover.L / 2); setOpacity(nO.mover.mesh, 1); nO.mover.fade = 1;
    nO.mover.target = nO.mover.s; O.startTransit();
    for (const l of O.locos) { const t = l.track; l.z = l.role === 'popa' ? t.z0 + 8 : t.z0 + 8 + LOCO_GAP + 6; l.facingNorth = false; }
    // buques en espera con el sentido alterno, ya fondeados
    E.lastNorth = true; E.spawnNext(false); E.next.mover.s = E.next.waitS; E.next.mover.target = E.next.waitS; setOpacity(E.next.mover.mesh, 1); E.next.mover.fade = 1;
    O.lastNorth = false; O.spawnNext(true); O.next.mover.s = O.next.waitS; O.next.mover.target = O.next.waitS; setOpacity(O.next.mover.mesh, 1); O.next.mover.fade = 1;
    for (const ln of Object.values(this.lanes)) { for (const l of ln.locos) { if (l.unit) l.unit.z = l.z; } ln.update(0, 1); }
    this.poseAll();
  }
  update(dt) {
    if (!this.enabled) return;
    this.clock += dt; const k = this.k;
    for (const ln of Object.values(this.lanes)) ln.update(dt, k);
    // buques que salen: siguen la ruta y se desvanecen al final
    for (let i = this.departing.length - 1; i >= 0; i--) {
      const d = this.departing[i]; d.mover.update(dt, k);
      if (d.mover.s > d.mover.path.len - 320) { d.mover.fade = Math.max(0, (d.mover.fade ?? 1) - dt / 8); setOpacity(d.mover.mesh, d.mover.fade); if (d.mover.fade <= 0 || d.mover.arrived()) { this.freeShip(d.mover.mesh); this.departing.splice(i, 1); } }
    }
    for (const ln of Object.values(this.lanes)) if (ln.next && ln.next.mover.fade < 1) { ln.next.mover.fade = Math.min(1, ln.next.mover.fade + dt / 8); setOpacity(ln.next.mover.mesh, ln.next.mover.fade); }
    this.poseAll();
  }
  poseAll() {
    for (const ln of Object.values(this.lanes)) { if (ln.cur) ln.cur.mover.pose(this.water); if (ln.next) ln.next.mover.pose(this.water); }
    for (const d of this.departing) d.mover.pose(this.water);
  }
  ships() {
    const out = [];
    for (const ln of Object.values(this.lanes)) { if (ln.cur && !ln.cur.released) out.push({ m: ln.cur.mover, lane: ln.id, estado: 'esclusaje' }); if (ln.next) out.push({ m: ln.next.mover, lane: ln.id, estado: 'espera' }); }
    for (const d of this.departing) out.push({ m: d.mover, lane: d.laneId, estado: 'salida' });
    return out;
  }
  // ---------- solicitudes del jugador
  requestTransit(laneId, dir) {
    const ln = this.lanes[laneId]; this.focus = laneId;
    if (ln.mode !== 'auto') { ln.mode = 'auto'; this.ops.locked[laneId] = true; }
    const north = dir === 'norte';
    if (ln.cur) { ln.request = dir; return { ok: true, queued: true, text: `La ${ln.lane.name} tiene un tránsito en curso; se sigue ese buque y el tránsito pedido (${north ? 'subida' : 'bajada'}) será el siguiente.` }; }
    if (ln.next && ln.next.north !== north) { this.departing.push({ mover: ln.next.mover, laneId, north: !north }); ln.next.mover.moveTo(ln.next.mover.path.len, 4); ln.next = null; ln.spawnNext(north); }
    return { ok: true, queued: false, text: `Tránsito de ${north ? 'subida' : 'bajada'} por la ${ln.lane.name}: el buque se acerca desde el fondeadero.` };
  }
  setManual(laneId, on) {
    const ln = this.lanes[laneId];
    if (on) {
      if (ln.cur) { ln.mode = 'pendiente'; return 'pendiente'; }
      ln.mode = 'manual'; this.ops.locked[laneId] = false; events.emit('ops:change'); return 'manual';
    }
    ln.mode = 'auto'; this.ops.locked[laneId] = !!ln.cur; events.emit('ops:change'); return 'auto';
  }
  emitStage(ln) {
    const c = ln.cur; if (!c) return;
    events.emit('transit:stage', { index: c.i, total: c.stages.length, label: c.stages[c.i]?.label || '' });
  }
  focusShip() { const ln = this.lanes[this.focus]; const m = ln?.cur?.mover || ln?.next?.mover; return m ? m.mesh.position : null; }
}

// ---------------------------------------------------------------- adaptador para la interfaz del «Tránsito de ejemplo»
// El panel y la barra del tránsito de ejemplo (V2-V4.2) siguen funcionando igual, pero ahora piden al director el
// siguiente tránsito de una vía y siguen a su buque; detener el seguimiento NO borra buques ni detiene la operación.
export class TransitFacade {
  constructor(director) { this.d = director; this.paused = false; }
  get active() { return !!this.d.focus; }
  get laneId() { return this.d.focus; }
  get dir() { const ln = this.d.lanes[this.d.focus]; const n = ln?.cur?.north ?? ln?.next?.north; return n ? 'norte' : 'sur'; }
  get ship() { return this.d.focusShip(); }
  start(laneId, dir) {
    const r = this.d.requestTransit(laneId, dir), ln = this.d.lanes[laneId];
    events.emit('transit:start', { laneId, dir });
    if (ln.cur) this.d.emitStage(ln); else events.emit('transit:stage', { index: 0, total: 14, label: 'El buque se dirige al fondeadero y espera su turno' });
    events.emit('ops:message', { type: 'info', text: r.text });
    return r;
  }
  stop(silent = false) { if (this.d.focus) this.d.lanes[this.d.focus].paused = false; this.d.focus = null; this.paused = false; if (!silent) events.emit('transit:end'); }
  setPaused(p) { this.paused = p; if (this.d.focus) this.d.lanes[this.d.focus].paused = p; events.emit('transit:pause', p); }
  restart() { const l = this.laneId, d = this.dir; if (l) this.start(l, d); }
  update(dt) { this.d.update(dt); }
  shipPosition() { return this.d.focusShip(); }
}
