// Demostración visual de la operación de las esclusas (separada de cualquier sistema real del Canal).
// Modelo simplificado: cada vía tiene dos cámaras (U: superior, L: inferior) entre el lago y el mar.
// - Una compuerta solo puede abrirse si el agua está al mismo nivel a ambos lados (enclavamiento).
// - Los niveles cambian por gravedad a través de las alcantarillas ("igualar"): sin bombas.
// - Los conjuntos dobles se mueven juntos. Tiempos reales aproximados [EST]: compuertas ~2 min, nivelación ~8 min.
import { LEVEL, GATE_SETS, LANES } from '../core/config.js';
import { events } from '../core/events.js';

export const REAL = { gateTime: 120, equalizeTime: 480 };
const FIXED = { lake: LEVEL.lake, sea: LEVEL.sea };
const RANGE = { U: [LEVEL.mid - 0.3, LEVEL.lake + 0.05], L: [LEVEL.sea - 0.05, LEVEL.mid + 0.3] };
const ZONE_NAME = { lake: 'Lago Miraflores', sea: 'Pacífico', U: 'cámara superior', L: 'cámara inferior' };
const smoother = t => t * t * t * (t * (t * 6 - 15) + 10);

export class Operations {
  constructor(gates) {
    this.gates = gates;
    this.speed = 10;          // multiplicador de la demostración
    this.paused = false;
    this.isOccupied = () => false;
    this.locked = {};          // vías bloqueadas por el tránsito de ejemplo
    this.lanes = {};
    this.reset();
  }

  reset() {
    for (const lane of LANES) {
      const W = lane.id === 'O';
      this.lanes[lane.id] = {
        levels: { lake: LEVEL.lake, sea: LEVEL.sea, U: W ? LEVEL.lake : LEVEL.mid, L: W ? LEVEL.mid : LEVEL.sea },
        agitation: { U: 0, L: 0 },
        sets: Object.fromEntries(GATE_SETS.map(s => [s.id, { t: 0, target: 0 }])),
        flow: null,
      };
      const st = this.lanes[lane.id].sets;
      st.I.t = st.I.target = 1;                    // intermedias abiertas (cámara completa)
      if (W) { st.U.t = st.U.target = 1; } else { st.L.t = st.L.target = 1; }
    }
    this._applyLeaves(true);
    events.emit('ops:change');
  }

  setDef(id) { return GATE_SETS.find(s => s.id === id); }
  level(laneId, zone) { return this.lanes[laneId].levels[zone]; }
  isOpen(laneId, setId) { return this.lanes[laneId].sets[setId].t > 0.001; }
  isMoving(laneId, setId) { const s = this.lanes[laneId].sets[setId]; return Math.abs(s.t - s.target) > 1e-4; }

  // zonas conectadas (compuertas abiertas o abriéndose)
  component(laneId, zone) {
    const comp = new Set([zone]); let grew = true;
    while (grew) {
      grew = false;
      for (const s of GATE_SETS) {
        if (s.up === s.down || !this.isOpen(laneId, s.id)) continue;
        if (comp.has(s.up) && !comp.has(s.down)) { comp.add(s.down); grew = true; }
        if (comp.has(s.down) && !comp.has(s.up)) { comp.add(s.up); grew = true; }
      }
    }
    return comp;
  }

  // ¿Se puede abrir/cerrar? Devuelve { ok, reason }
  check(laneId, setId, open) {
    const ln = this.lanes[laneId], set = this.setDef(setId);
    if (this.locked[laneId] && !this._internal) return { ok: false, reason: 'La vía está ocupada por el tránsito de ejemplo.' };
    if (this.isOccupied(laneId, setId)) return { ok: false, reason: 'Hay una persona sobre la pasarela de la compuerta.' };
    if (open) {
      const d = Math.abs(ln.levels[set.up] - ln.levels[set.down]);
      if (d > 0.05) return { ok: false, reason: `Diferencia de nivel de ${d.toFixed(2).replace('.', ',')} m entre ${ZONE_NAME[set.up]} y ${ZONE_NAME[set.down]}. Iguale los niveles primero.` };
      if (ln.flow && (ln.flow.zones.includes(set.up) || ln.flow.zones.includes(set.down))) return { ok: false, reason: 'Hay una nivelación en curso.' };
    }
    return { ok: true };
  }

  command(laneId, setId, open) {
    const c = this.check(laneId, setId, open);
    if (!c.ok) { events.emit('ops:message', { type: 'warn', text: c.reason }); return false; }
    this.lanes[laneId].sets[setId].target = open ? 1 : 0;
    events.emit('ops:change'); events.emit('ops:gate', { laneId, setId, open });
    return true;
  }
  toggle(laneId, setId) { const s = this.lanes[laneId].sets[setId]; return this.command(laneId, setId, s.target < 0.5); }

  // Igualar el agua a ambos lados de un conjunto cerrado (alcantarillas)
  checkEqualize(laneId, setId) {
    const ln = this.lanes[laneId], set = this.setDef(setId);
    if (this.locked[laneId] && !this._internal) return { ok: false, reason: 'La vía está ocupada por el tránsito de ejemplo.' };
    if (set.up === set.down) return { ok: false, reason: 'Ambos lados pertenecen a la misma cámara.' };
    if (ln.flow) return { ok: false, reason: 'Ya hay una nivelación en curso en esta vía.' };
    if (this.isOpen(laneId, setId)) return { ok: false, reason: 'Las compuertas están abiertas: los niveles ya son iguales.' };
    const a = this.component(laneId, set.up), b = this.component(laneId, set.down);
    const la = ln.levels[set.up], lb = ln.levels[set.down];
    if (Math.abs(la - lb) < 0.05) return { ok: false, reason: 'Los niveles ya son iguales.' };
    const fa = [...a].find(z => z in FIXED), fb = [...b].find(z => z in FIXED);
    if (fa && fb) return { ok: false, reason: 'Operación no permitida: conectaría el lago con el mar.' };
    const vars = [...a, ...b].filter(z => !(z in FIXED));
    let target;
    if (fa) target = FIXED[fa]; else if (fb) target = FIXED[fb];
    else { const na = [...a].length, nb = [...b].length; target = (la * na + lb * nb) / (na + nb); }
    for (const z of vars) {
      const [mn, mx] = RANGE[z];
      if (target > mx) return { ok: false, reason: `No permitido: desbordaría la ${ZONE_NAME[z]} (nivel máximo ${mx.toFixed(1).replace('.', ',')} m).` };
      if (target < mn) return { ok: false, reason: `No permitido: dejaría la ${ZONE_NAME[z]} por debajo de su nivel mínimo.` };
    }
    return { ok: true, target, vars };
  }

  equalize(laneId, setId) {
    const c = this.checkEqualize(laneId, setId);
    if (!c.ok) { events.emit('ops:message', { type: 'warn', text: c.reason }); return false; }
    const ln = this.lanes[laneId];
    const start = Object.fromEntries(c.vars.map(z => [z, ln.levels[z]]));
    const maxD = Math.max(...c.vars.map(z => Math.abs(ln.levels[z] - c.target)));
    ln.flow = { zones: c.vars, start, target: c.target, p: 0, duration: REAL.equalizeTime * Math.sqrt(maxD / (LEVEL.lake - LEVEL.mid)) + 20, setId };
    events.emit('ops:change'); events.emit('ops:flow', { laneId, setId, start: true });
    return true;
  }

  update(dt) {
    if (this.paused) return;
    const k = dt * this.speed;
    for (const lane of LANES) {
      const ln = this.lanes[lane.id];
      for (const [id, s] of Object.entries(ln.sets)) {
        if (s.t !== s.target) {
          const step = k / REAL.gateTime;
          s.t = s.target > s.t ? Math.min(s.target, s.t + step) : Math.max(s.target, s.t - step);
          if (s.t === s.target) { events.emit('ops:change'); events.emit('ops:gateDone', { laneId: lane.id, setId: id }); }
        }
      }
      ln.agitation.U *= Math.exp(-dt * 0.8); ln.agitation.L *= Math.exp(-dt * 0.8);
      if (ln.flow) {
        const f = ln.flow;
        f.p = Math.min(1, f.p + k / f.duration);
        const e = smoother(f.p);
        const rate = Math.sin(Math.PI * f.p);
        for (const z of f.zones) { ln.levels[z] = f.start[z] + (f.target - f.start[z]) * e; ln.agitation[z] = Math.max(ln.agitation[z], rate); }
        if (f.p >= 1) { ln.flow = null; events.emit('ops:change'); events.emit('ops:flow', { laneId: lane.id, setId: f.setId, start: false }); }
      }
    }
    this._applyLeaves(false);
  }

  _applyLeaves() {
    for (const item of this.gates.leaves) {
      const s = this.lanes[item.lf.lane.id].sets[item.lf.set.id];
      // en los conjuntos dobles el segundo par sigue al primero con un ligero retraso visual
      const lag = item.lf.pairIndex * 0.06;
      const t = Math.max(0, Math.min(1, (s.t - lag) / (1 - lag)));
      if (Math.abs(item.t - t) > 1e-5 || item.pin === null) this.gates.setLeaf(item, t);
    }
  }

  setState(laneId, { U, L, sets }) {
    const ln = this.lanes[laneId];
    if (U !== undefined) ln.levels.U = U; if (L !== undefined) ln.levels.L = L;
    ln.flow = null;
    if (sets) for (const [id, v] of Object.entries(sets)) { ln.sets[id].t = ln.sets[id].target = v; }
    this._applyLeaves(); events.emit('ops:change');
  }

  describe(laneId, setId) {
    const ln = this.lanes[laneId], set = this.setDef(setId), s = ln.sets[setId];
    const state = s.t === s.target ? (s.t > 0.5 ? 'Abiertas' : 'Cerradas') : (s.target > s.t ? 'Abriendo…' : 'Cerrando…');
    return { set, state, up: ln.levels[set.up], down: ln.levels[set.down], upName: ZONE_NAME[set.up], downName: ZONE_NAME[set.down], flow: ln.flow };
  }
}
export { ZONE_NAME };
