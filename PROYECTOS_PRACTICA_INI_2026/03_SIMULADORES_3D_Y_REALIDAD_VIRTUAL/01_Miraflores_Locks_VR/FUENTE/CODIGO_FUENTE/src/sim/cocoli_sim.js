// V4.3 · Simulación autónoma de Cocolí (neopanamax). Recreación visual, no procedimiento operativo real.
// Un buque neopanamax por vez cruza las tres cámaras asistido por DOS REMOLCADORES (proa y popa), con compuertas
// RODANTES que se deslizan hacia sus nichos del este (las dos de cada cabeza a la vez), cambios de nivel por escalones
// (26,0 → 17,3 → 8,7 → 0 m [EST]) y tinas de reutilización que se llenan cuando la cámara baja y se vacían cuando sube.
// El siguiente buque espera fondeado a un costado del canal de acceso; los sentidos se alternan. NO se usan locomotoras.
// También circulan dos camionetas de servicio por las plataformas.
import * as THREE from 'three';
import { CO, fromTN } from '../world/cocoli.js';
import { pacCenterline } from '../world/site.js';
import { createShip } from '../world/ship.js';
import { createTug } from '../world/tug.js';
import { Path, ShipMover, setOpacity } from './director.js';
import { events } from '../core/events.js';

const S = [26.0, 17.3, 8.7, 0.0];                 // escalones de nivel (lago Gatún → Pacífico) [EST]
const H = CO.heads, TUG = 36;                     // remolcador (32 m) + 4 m de separación
const gateT = (k, i) => i ? H[k][1] - 6 : H[k][0] + 6;

export class CocoliSim {
  constructor(scene, cocoliGroup, materials, getK) {
    this.scene = scene; this.getK = getK; this.clock = 0; this.events = [];
    const cd = cocoliGroup.userData.cocoli; this.gates = cd.gates; this.wat = cd.water;
    this.L = [S[0], S[1], S[2]];                  // niveles actuales de las cámaras
    this.Lt = [...this.L];                        // niveles objetivo
    this.head = [0, 0, 0, 0]; this.headT = [0, 0, 0, 0];   // 0 cerrada · 1 abierta
    this.pool = [createShip(materials, 'neopanamax', 'MERIDIAN STAR'), createShip(materials, 'neogranel', 'CERRO ANCÓN'), createShip(materials, 'neopanamax', 'BAHÍA DE PARITA')];
    for (const s of this.pool) { s.visible = false; s.userData.free = true; scene.add(s); }
    this.tugs = [0, 1].map(i => { const m = createTug(materials); scene.add(m); return { mesh: m, t: 1900 + i * 60, n: -150, yaw: 0 }; });
    this.cur = null; this.next = null; this.departing = []; this.lastNorth = false;
    // camionetas de servicio en las plataformas oeste (una por tramo de cota)
    this.trucks = [[-630, -230, 0], [-150, 250, 1]].map(([a, b, z], i) => { const m = truck(); scene.add(m); return { mesh: m, a, b, zone: z, t: a + 50 * i, v: 0, dir: 1, wait: 0 }; });
  }
  get k() { return this.getK ? this.getK() : 1; }
  takeShip() { const s = this.pool.find(p => p.userData.free); if (s) s.userData.free = false; return s; }
  path(north) {
    const W = pts => new Path(pts.map(([t, n]) => fromTN(t, n)));
    // canal sur prolongado [EST] y canal de acceso norte (nivel del lago Gatún)
    // V5.0: al sur del canal de acceso, el eje del canal del Pacífico (se une al de Miraflores y pasa bajo el puente)
    const pac = this._pac || (this._pac = pacCenterline(-1040, 2450, 7900, 100));
    if (north) {
      const pre = pac.slice().reverse(), k = Math.max(0, pre.findIndex(p => p[1] < 2700));
      const pts = [...pre.slice(Math.max(0, k - 6)), fromTN(960, 0), fromTN(-950, 0), fromTN(-1500, 10), fromTN(-1950, 40)];
      const p = new Path(pts); p.waitIdx = Math.min(6, k); return p;
    }
    const p = new Path([...[[-1950, 40], [-1350, -95], [-950, 0], [960, 0]].map(([t, n]) => fromTN(t, n)), ...pac]); p.waitIdx = 1; return p;
  }
  // nivel del agua bajo un punto del eje (t)
  levelAtT(t) {
    if (t < H[0][1] - 6) return S[0];                       // canal de acceso norte y cabeza superior
    if (t < H[1][1] - 6) return this.L[0];                  // cámara superior y cabeza 2
    if (t < H[2][1] - 6) return this.L[1];                  // cámara intermedia y cabeza 3
    if (t < H[3][1] - 6) return this.L[2];                  // cámara inferior y cabeza 4
    return S[3];
  }
  spawn(north) {
    const ship = this.takeShip(); if (!ship) return;
    const path = this.path(north), m = new ShipMover(ship, path, 0), sw = path.s[path.waitIdx ?? 1];
    m.moveTo(sw, 4.0); setOpacity(ship, 0); ship.visible = true; m.fade = 0;
    this.next = { mover: m, north, waitS: sw };
  }
  stages(north) {
    const sh = () => this.cur.mover, L = this.L;
    const tOf = s => { const [x, z] = sh().path.at(s); const dx = x - CO.c[0], dz = z - CO.c[1]; return dx * CO.ax[0] + dz * CO.ax[1]; };
    const sForFront = tf => { // s del centro del buque con el frente del convoy (remolcador de proa) en t = tf
      const c = north ? tf + TUG + sh().L / 2 : tf - TUG - sh().L / 2, p = sh().path;
      let lo = 0, hi = p.len; for (let i = 0; i < 40; i++) { const mid = (lo + hi) / 2; if ((tOf(mid) < c) === north) hi = mid; else lo = mid; }   // t decrece con s al ir al norte
      return (lo + hi) / 2;
    };
    const move = (tf, v) => () => { sh().moveTo(sForFront(tf), v); return true; };
    const level = (k, v) => () => { this.Lt[k] = v; return true; }, levelDone = k => () => Math.abs(this.L[k] - this.Lt[k]) < 0.01;
    const gate = (h, open) => () => { this.headT[h] = open ? 1 : 0; return true; }, gateDone = h => () => Math.abs(this.head[h] - this.headT[h]) < 1e-3;
    const ensure = (k, v) => () => { this.Lt[k] = v; return true; };
    const X = [];
    if (north) {
      X.push({ label: 'Aproximación desde el Pacífico con dos remolcadores · bajando la cámara inferior', start: () => { move(H[3][1] - 6 + 13, 4.0)(); return ensure(2, S[3])(); }, wait: () => sh().arrived() && levelDone(2)() });
      X.push({ label: 'Abriendo las compuertas rodantes inferiores', start: gate(3, true), wait: gateDone(3) });
      X.push({ label: 'Entrando en la cámara inferior', start: move(H[2][1] - 6 + 13, 1.8), wait: () => sh().arrived() });
      X.push({ label: 'Cerrando las compuertas rodantes inferiores', start: gate(3, false), wait: gateDone(3) });
      X.push({ label: 'Preparando la cámara intermedia', start: ensure(1, S[2]), wait: levelDone(1) });
      X.push({ label: 'Subiendo el nivel de la cámara inferior (agua de las tinas y de la cámara intermedia)', start: level(2, S[2]), wait: levelDone(2) });
      X.push({ label: 'Abriendo las compuertas rodantes intermedias', start: gate(2, true), wait: gateDone(2) });
      X.push({ label: 'Avanzando a la cámara intermedia', start: move(H[1][1] - 6 + 13, 1.8), wait: () => sh().arrived() });
      X.push({ label: 'Cerrando las compuertas rodantes', start: gate(2, false), wait: gateDone(2) });
      X.push({ label: 'Preparando la cámara superior', start: ensure(0, S[1]), wait: levelDone(0) });
      X.push({ label: 'Subiendo el nivel de la cámara intermedia', start: level(1, S[1]), wait: levelDone(1) });
      X.push({ label: 'Abriendo las compuertas rodantes', start: gate(1, true), wait: gateDone(1) });
      X.push({ label: 'Avanzando a la cámara superior', start: move(H[0][1] - 6 + 13, 1.8), wait: () => sh().arrived() });
      X.push({ label: 'Cerrando las compuertas rodantes', start: gate(1, false), wait: gateDone(1) });
      X.push({ label: 'Subiendo la cámara superior al nivel del canal de acceso', start: level(0, S[0]), wait: levelDone(0) });
      X.push({ label: 'Abriendo las compuertas rodantes superiores', start: gate(0, true), wait: gateDone(0) });
      X.push({ label: 'Saliendo hacia el canal de acceso del Pacífico (nivel del lago Gatún)', start: () => { sh().moveTo(sh().path.len, 4.5); return true; }, wait: () => tOf(sh().s) + sh().L / 2 + TUG < H[0][0] - 20, release: true });
      X.push({ label: 'Cerrando las compuertas rodantes superiores', start: gate(0, false), wait: gateDone(0) });
    } else {
      X.push({ label: 'Aproximación desde el canal de acceso con dos remolcadores · llenando la cámara superior', start: () => { move(H[0][0] + 6 - 13, 4.0)(); return ensure(0, S[0])(); }, wait: () => sh().arrived() && levelDone(0)() });
      X.push({ label: 'Abriendo las compuertas rodantes superiores', start: gate(0, true), wait: gateDone(0) });
      X.push({ label: 'Entrando en la cámara superior', start: move(H[1][0] + 6 - 13, 1.8), wait: () => sh().arrived() });
      X.push({ label: 'Cerrando las compuertas rodantes superiores', start: gate(0, false), wait: gateDone(0) });
      X.push({ label: 'Preparando la cámara intermedia', start: ensure(1, S[1]), wait: levelDone(1) });
      X.push({ label: 'Bajando el nivel de la cámara superior (parte del agua va a las tinas)', start: level(0, S[1]), wait: levelDone(0) });
      X.push({ label: 'Abriendo las compuertas rodantes', start: gate(1, true), wait: gateDone(1) });
      X.push({ label: 'Avanzando a la cámara intermedia', start: move(H[2][0] + 6 - 13, 1.8), wait: () => sh().arrived() });
      X.push({ label: 'Cerrando las compuertas rodantes', start: gate(1, false), wait: gateDone(1) });
      X.push({ label: 'Preparando la cámara inferior', start: ensure(2, S[2]), wait: levelDone(2) });
      X.push({ label: 'Bajando el nivel de la cámara intermedia', start: level(1, S[2]), wait: levelDone(1) });
      X.push({ label: 'Abriendo las compuertas rodantes', start: gate(2, true), wait: gateDone(2) });
      X.push({ label: 'Avanzando a la cámara inferior', start: move(H[3][0] + 6 - 13, 1.8), wait: () => sh().arrived() });
      X.push({ label: 'Cerrando las compuertas rodantes', start: gate(2, false), wait: gateDone(2) });
      X.push({ label: 'Bajando la cámara inferior al nivel del Pacífico', start: level(2, S[3]), wait: levelDone(2) });
      X.push({ label: 'Abriendo las compuertas rodantes inferiores', start: gate(3, true), wait: gateDone(3) });
      X.push({ label: 'Saliendo hacia el Pacífico', start: () => { sh().moveTo(sh().path.len, 4.5); return true; }, wait: () => tOf(sh().s) - sh().L / 2 - TUG > H[3][1] + 20, release: true });
      X.push({ label: 'Cerrando las compuertas rodantes inferiores', start: gate(3, false), wait: gateDone(3) });
    }
    return X;
  }
  init() {
    // estado inicial con un neopanamax de bajada ya en la cámara superior y otro de subida fondeado al sur
    this.spawn(false); const n = this.next; n.mover.s = 0; n.mover.target = 0; setOpacity(n.mover.mesh, 1); n.mover.fade = 1;
    this.start();
    const c = this.cur; c.stages[2].start(); c.mover.s = c.mover.target; c.i = 3; c.stages[3].started = false;
    this.head[0] = this.headT[0] = 1;                       // acaba de entrar: las compuertas superiores empiezan a cerrarse
    this.spawn(true); this.next.mover.s = this.next.waitS; this.next.mover.target = this.next.waitS; setOpacity(this.next.mover.mesh, 1); this.next.mover.fade = 1;
    this.cur.mover.pose({ levelAt: () => 0 }); this.next.mover.pose({ levelAt: () => 0 });
    for (const [i, tg] of this.tugs.entries()) { const tt = this.tugTarget(i); tg.t = tt[0]; tg.n = tt[1]; }
    this.update(0);
  }
  start() {
    const n = this.next; this.next = null;
    this.cur = { mover: n.mover, north: n.north, stages: this.stages(n.north), i: 0, released: false };
    this.lastNorth = n.north; this.cur.stages[0].started = false; this.cur.stages[0].retry = 0;
    this.events.push({ t: this.clock, type: 'inicio', north: n.north });
  }
  tOfMover(m) { const [x, z] = m.path.at(m.s), dx = x - CO.c[0], dz = z - CO.c[1]; return [dx * CO.ax[0] + dz * CO.ax[1], dx * CO.nn[0] + dz * CO.nn[1]]; }
  // posición objetivo de cada remolcador: proa y popa del buque escoltado (el que cruza, o si no el que espera)
  tugTarget(i) {
    const c = this.cur && !this.cur.released ? this.cur : this.next ? { mover: this.next.mover, north: this.next.north } : null;
    if (!c) return [1900, -150 - i * 40];
    const [t, n] = this.tOfMover(c.mover), half = c.mover.L / 2 + TUG - 16, fwd = c.north ? -1 : 1;
    // V5.0: los remolcadores esperan al buque a la entrada (no lo siguen por el canal del Pacífico ni sobre tierra)
    const E = CO.extent, cl = (tt, nn) => [Math.max(E.t0 - 600, Math.min(E.t1 + 180, tt)), tt > E.t1 + 180 || tt < E.t0 - 600 ? 0 : nn];
    return i === 0 ? cl(t + fwd * half, n) : cl(t - fwd * half, n);
  }
  update(dt) {
    this.clock += dt; const k = this.k;
    // niveles y compuertas
    for (let i = 0; i < 3; i++) { const d = this.Lt[i] - this.L[i], st = 8.7 / 50 * k * dt; this.L[i] += Math.abs(d) <= st ? d : Math.sign(d) * st; }
    for (let h = 0; h < 4; h++) { const d = this.headT[h] - this.head[h], st = k * dt / 24; this.head[h] += Math.abs(d) <= st ? d : Math.sign(d) * st; }
    // ciclo de tránsitos
    if (!this.next) this.spawn(this.cur ? !this.cur.north : !this.lastNorth);
    if (this.next) { this.next.mover.update(dt, k); if (this.next.mover.fade < 1) { this.next.mover.fade = Math.min(1, this.next.mover.fade + dt / 8); setOpacity(this.next.mover.mesh, this.next.mover.fade); } }
    if (!this.cur && this.next && this.next.mover.arrived() && this.departingClear()) this.start();
    const c = this.cur;
    if (c) {
      const s = c.stages[c.i];
      if (!s.started) { s.started = true; s.start(); events.emit('cocoli:stage', { label: s.label, index: c.i }); }
      if (!c.released) c.mover.update(dt, k);
      if (s.release && !c.released && s.wait()) { c.released = true; this.departing.push(c.mover); }
      if (s.wait()) { c.i++; if (c.i >= c.stages.length) { this.events.push({ t: this.clock, type: 'fin', north: c.north }); this.cur = null; } else { c.stages[c.i].started = false; } }
    }
    for (let i = this.departing.length - 1; i >= 0; i--) {
      const m = this.departing[i]; m.update(dt, k);
      if (m.s > m.path.len - 300) { m.fade = Math.max(0, (m.fade ?? 1) - dt / 8); setOpacity(m.mesh, m.fade); if (m.fade <= 0 || m.arrived()) { m.mesh.visible = false; m.mesh.userData.free = true; this.departing.splice(i, 1); } }
    }
    this.apply(dt);
  }
  departingClear() {
    for (const m of this.departing) { const [t] = this.tOfMover(m); if (this.next.north ? t > 1500 - 400 && t < 2300 : t < -900 && t > -1700) return false; }
    return true;
  }
  apply(dt) {
    const k = this.k, lev = { levelAt: (x, z) => { const dx = x - CO.c[0], dz = z - CO.c[1]; return this.levelAtT(dx * CO.ax[0] + dz * CO.ax[1]); } };
    // agua de cámaras, cabezas y tinas
    for (let i = 0; i < 3; i++) this.wat.chambers[i].position.y = this.L[i];
    for (let h = 0; h < 4; h++) this.wat.heads[h].position.y = h === 0 ? (this.head[0] > 0.5 ? this.L[0] : S[0]) : this.L[h - 1];
    for (let i = 0; i < 3; i++) { const f = (this.L[i] - S[i + 1]) / (S[i] - S[i + 1]); this.wat.basins[i].forEach((w, j) => { w.position.y = CO.basinLevels[i][j] + (0.5 - f) * 2.4; }); }
    // compuertas rodantes: se deslizan 59 m hacia el nicho del este; su colisión sólo cuenta cerradas
    for (const g of this.gates) {
      const d = this.head[g.head] * 59, ox = CO.nn[0] * d, oz = CO.nn[1] * d;
      g.group.position.set(ox, 0, oz); g.col.px = g.px + ox; g.col.pz = g.pz + oz; g.col.enabled = this.head[g.head] < 0.02; g.open = this.head[g.head];
    }
    // buques
    if (this.cur) this.cur.mover.pose(lev);
    if (this.next) this.next.mover.pose(lev);
    for (const m of this.departing) m.pose(lev);
    // remolcadores
    const ref = this.cur && !this.cur.released ? this.cur.mover : this.next?.mover;
    // V5.0 · Remolcadores con evasión: no atraviesan cascos (rectángulo del buque + margen), se mantienen dentro del agua
    // (entre los muros de la esclusa, o en el canal de acceso) y, si el canal es ancho, rodean al buque por el costado.
    const hulls = this.ships().map(m => { const [t, n] = this.tOfMover(m); return { t, n, hl: m.L / 2 + 14, hb: (m.spec.beam || 32) / 2 + 8 }; });
    const E = CO.extent, maxN = t => (t > E.t0 - 40 && t < E.t1) ? CO.half - 7 : t >= E.t1 ? Math.min(CO.southChannel.hw, CO.half + (CO.southChannel.hw - CO.half) * Math.min(1, (t - E.t1) / 100)) - 9 : 95;
    this.tugs.forEach((tg, i) => {
      let [tt, tn] = this.tugTarget(i);
      // ¿el tramo recto hasta el objetivo cruza un casco? → desvío lateral si cabe; si no, espera detrás
      for (const h of hulls) {
        const lo = Math.min(tg.t, tt), hi = Math.max(tg.t, tt);
        if (hi < h.t - h.hl || lo > h.t + h.hl || Math.abs(tg.n - h.n) > h.hb && Math.abs(tt - h.n) > h.hb) continue;
        if (Math.abs(tg.t - h.t) < h.hl && Math.abs(tg.n - h.n) >= h.hb - 0.5) { tn = tg.n; break; }   // ya va por el costado: seguir
        const side = (tn - h.n) >= 0 ? 1 : -1, nd = h.n + side * (h.hb + 1);
        if (Math.abs(nd) <= maxN(tg.t) && Math.abs(nd) <= maxN(h.t)) { tt = tg.t + Math.sign(tt - tg.t) * Math.min(Math.abs(tt - tg.t), 20); tn = nd; }
        else tt = tg.t < h.t ? Math.min(tt, h.t - h.hl) : Math.max(tt, h.t + h.hl);
        break;
      }
      const dtt = tt - tg.t, dn = tn - tg.n, d = Math.hypot(dtt, dn), step = Math.min(d, 6 * k * dt);
      if (d > 1e-3) { tg.t += dtt / d * step; tg.n += dn / d * step; }
      tg.n = Math.max(-maxN(tg.t), Math.min(maxN(tg.t), tg.n));
      for (const h of hulls) {                                     // nunca dentro de un casco
        const dt2 = tg.t - h.t, dn2 = tg.n - h.n;
        if (Math.abs(dt2) < h.hl - 1 && Math.abs(dn2) < h.hb - 1) { if (h.hl - Math.abs(dt2) < h.hb - Math.abs(dn2) || Math.abs(h.n + Math.sign(dn2 || 1) * h.hb) > maxN(tg.t)) tg.t = h.t + Math.sign(dt2 || 1) * (h.hl - 1); else tg.n = h.n + Math.sign(dn2 || 1) * (h.hb - 1); }
      }
      const [x, z] = fromTN(tg.t, tg.n); tg.mesh.position.set(x, lev.levelAt(x, z) - 0.3, z);
      tg.mesh.userData.animate?.(performance.now() / 1000, step / Math.max(dt, 1e-3));   // V5.0: balanceo, asiento y estela
      const want = d > 4 ? Math.atan2(-(dtt * CO.ax[0] + dn * CO.nn[0]), -(dtt * CO.ax[1] + dn * CO.nn[1])) : ref ? ref.mesh.rotation.y : tg.yaw;
      let dy = want - tg.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); tg.yaw += dy * Math.min(1, dt * 1.5); tg.mesh.rotation.y = tg.yaw;
    });
    // camionetas de servicio
    for (const tr of this.trucks) {
      if (tr.wait > 0) { tr.wait -= dt; } else {
        const goal = tr.dir > 0 ? tr.b : tr.a, d = goal - tr.t; tr.v += (Math.sign(d) * Math.min(9, Math.sqrt(2 * 1.5 * Math.abs(d))) - tr.v) * Math.min(1, dt * 1.5);
        tr.t += tr.v * dt; if (Math.abs(d) < 0.5) { tr.dir = -tr.dir; tr.wait = 6 + 8 * Math.random(); tr.v = 0; }
      }
      const [x, z] = fromTN(tr.t, -CO.half - 5.2); tr.mesh.position.set(x, CO.chambers[tr.zone].top + 0.02, z);   // V5.0: sobre la cubierta del muro oeste (8 m)
      tr.mesh.rotation.y = Math.atan2(-CO.ax[0], -CO.ax[1]) + (tr.dir > 0 ? Math.PI : 0);
    }
  }
  describe() { const c = this.cur; return { etapa: c ? c.stages[c.i]?.label : this.next ? 'buque en espera' : '—', niveles: this.L.map(v => +v.toFixed(2)), compuertas: this.head.map(v => +v.toFixed(2)) }; }
  stats() { return { completos: this.events.filter(e => e.type === 'fin').length, remolcadores: this.tugs.length, buques: [this.cur, this.next].filter(Boolean).length + this.departing.length }; }
  ships() { const out = []; if (this.cur && !this.cur.released) out.push(this.cur.mover); if (this.next) out.push(this.next.mover); for (const m of this.departing) out.push(m); return out; }
}

// camioneta de servicio genérica (blanca, con barra de luces ámbar)
function truck() {
  const g = new THREE.Group(), white = new THREE.MeshStandardMaterial({ color: 0xeeeeea, roughness: 0.4, metalness: 0.3 }), dark = new THREE.MeshStandardMaterial({ color: 0x1a1f24, roughness: 0.3, metalness: 0.4 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.9, 5.3), white); b.position.y = 0.85; g.add(b);
  const cab = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.8, 2.3), white); cab.position.set(0, 1.7, -0.6); g.add(cab);
  const win = new THREE.Mesh(new THREE.BoxGeometry(1.92, 0.5, 2.0), dark); win.position.set(0, 1.75, -0.6); g.add(win);
  const lb = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.12, 0.25), new THREE.MeshStandardMaterial({ color: 0xffa000, emissive: 0x804000 })); lb.position.set(0, 2.16, -0.6); g.add(lb);
  for (const [x, z] of [[-0.9, -1.7], [0.9, -1.7], [-0.9, 1.7], [0.9, 1.7]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.3, 14), dark); w.rotation.z = Math.PI / 2; w.position.set(x, 0.42, z); g.add(w); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const info = { title: 'Vehículo de servicio', text: 'Camioneta genérica de mantenimiento en las plataformas de las esclusas de Cocolí (ambientación).' }; g.traverse(o => { o.userData.info = info; });
  return g;
}
