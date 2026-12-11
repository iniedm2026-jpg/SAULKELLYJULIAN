// V4.3 · Pruebas de la simulación autónoma (LIFE-01..04, COC-01/02). Avanza la simulación en pasos fijos de 1/60 s
// dentro del juego (sin esperar en tiempo real) y vigila en cada segundo simulado:
//  - que haya actividad desde el inicio y tránsitos completos en ambas vías de Miraflores;
//  - que ningún casco cruce la línea de un par de compuertas que no esté totalmente abierto;
//  - que las locomotoras de una misma vía nunca estén a menos de LOCO_GAP (registro de ocupación);
//  - que no haya buques duplicados (el mismo modelo en dos tránsitos) ni saltos de posición;
//  - que al pasar del menú al recorrido a pie el mundo siga igual (sin reinicio ni teletransporte);
//  - Cocolí: buques con remolcadores y compuertas rodantes, sin locomotoras.
// Uso: node pruebas/prueba_vida.mjs <HTML> [minutos simulados] [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, minArg = '40', out] = process.argv.slice(2);
const b = await launch({ width: 1280, height: 720, headless: true, port: 9352 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true');
const res = await b.eval(`(() => {
  const a = window.__mira, D = a.director, ops = a.ops, DT = 1 / 60, MIN = ${+minArg};
  const GATES = { U: [-350.5, -321.5], M: [-12.5, 12.5], L: [335.5, 361] };
  const R = { inicio: {}, violaciones: [], saltos: [], duplicados: 0, minSepLocos: Infinity, eventos: [], muestras: [] };
  // LIFE-01: actividad desde el primer cuadro
  R.inicio = { buques: D.ships().length, esclusaje: D.ships().filter(s => s.estado === 'esclusaje').length, espera: D.ships().filter(s => s.estado === 'espera').length,
    etapas: Object.fromEntries(Object.values(D.lanes).map(l => [l.id, l.cur ? l.cur.stages[l.cur.i].label : null])), cocoli: a.cocoliSim ? a.cocoliSim.describe() : null };
  const last = new Map();
  const step = () => { ops.update(DT); a.transit.update(DT); a.cocoliSim?.update(DT); };
  let t = 0, nextSample = 0;
  const check = () => {
    // cascos que cruzan pares de compuertas
    for (const s of D.ships()) {
      const m = s.m; if (!m.bow) continue;
      const z0 = Math.min(m.bow[1], m.stern[1]), z1 = Math.max(m.bow[1], m.stern[1]), lane = D.lanes[s.lane].lane;
      const onAxis = Math.abs(m.mesh.position.x - lane.x) <= 3;             // fuera del eje (fondeadero): sin compuertas que cruzar
      if (onAxis) for (const [set, zs] of Object.entries(GATES)) for (const zp of zs) {
        if (zp - 6.5 > z0 && zp + 1 < z1) {                                  // el casco abarca la línea (incluye el vértice)
          const st = ops.lanes[s.lane].sets[set];
          if (st.t < 0.99) R.violaciones.push({ t: +t.toFixed(1), lane: s.lane, set, gate_t: +st.t.toFixed(3), buque: m.spec.name });
        }
      }
      const p = m.mesh.position, k = m.mesh.uuid, q = last.get(k);
      if (!m.mesh.visible || (m.fade ?? 1) < 0.99) { last.delete(k); continue; }
      if (q && Math.hypot(p.x - q.x, p.z - q.z) > 30 && m.mesh.visible) R.saltos.push({ t: +t.toFixed(1), buque: m.spec.name, d: +Math.hypot(p.x - q.x, p.z - q.z).toFixed(1), estado: s.estado, via: s.lane, de: [Math.round(q.x), Math.round(q.z)], a: [Math.round(p.x), Math.round(p.z)], s: Math.round(m.s), fade: m.fade });
      last.set(k, p.clone());
    }
    const used = D.ships().map(s => s.m.mesh.uuid); if (new Set(used).size !== used.length) R.duplicados++;
    for (const k of [...last.keys()]) if (!used.includes(k)) last.delete(k);      // buque devuelto al grupo: se olvida su última posición
    R.minSepLocos = Math.min(R.minSepLocos, (window.__trackReg || null)?.minSeparation?.() ?? Infinity);
  };
  // registro de vías accesible para la prueba
  for (const ln of Object.values(D.lanes)) for (const l of ln.locos) if (l.unit) { window.__trackRegUnits = true; }
  while (t < MIN * 60) {
    step(); t += DT;
    if (t >= nextSample) {
      nextSample += 1; check();
      // separación de locomotoras por vía
      for (const ln of Object.values(D.lanes)) {
        const byTrack = {}; for (const l of ln.locos) (byTrack[l.track.id] ||= []).push(l.z);
        for (const zs of Object.values(byTrack)) if (zs.length > 1) R.minSepLocos = Math.min(R.minSepLocos, Math.abs(zs[0] - zs[1]));
      }
      if (Math.round(t) % 60 === 0) R.muestras.push({ t: Math.round(t), O: D.lanes.O.cur?.stages[D.lanes.O.cur.i]?.label || (D.lanes.O.next ? 'espera' : '—'), E: D.lanes.E.cur?.stages[D.lanes.E.cur.i]?.label || (D.lanes.E.next ? 'espera' : '—'), niveles: { O: [+ops.level('O', 'U').toFixed(2), +ops.level('O', 'L').toFixed(2)], E: [+ops.level('E', 'U').toFixed(2), +ops.level('E', 'L').toFixed(2)] }, cocoli: a.cocoliSim ? a.cocoliSim.describe().etapa : null });
    }
  }
  R.eventos = D.events.map(e => ({ t: Math.round(e.t), via: e.lane, tipo: e.type, sentido: e.north ? 'subida' : 'bajada' }));
  R.transitos_completos = { O: D.events.filter(e => e.lane === 'O' && e.type === 'fin').length, E: D.events.filter(e => e.lane === 'E' && e.type === 'fin').length };
  R.cocoli = a.cocoliSim ? a.cocoliSim.stats() : null;
  // LIFE-04: el mundo sigue igual al pasar al recorrido a pie (sin reinicio ni teletransporte)
  const before = D.ships().map(s => [s.m.mesh.uuid, s.m.mesh.position.clone()]), clk = D.clock;
  a.startFree();
  for (let i = 0; i < 120; i++) step();
  const after = new Map(D.ships().map(s => [s.m.mesh.uuid, s.m.mesh.position.clone()]));
  R.transicion = { reloj_sigue: D.clock > clk + 1.9, max_desplazamiento_2s: Math.max(0, ...before.filter(([u]) => after.has(u)).map(([u, p]) => p.distanceTo(after.get(u)))) };
  R.locomotoras_en_cocoli = a.scene.children.filter(o => o.userData?.kind === 'loco' && o.position.x < -500 && o.position.z > 700).length;
  return R;
})()`);
const errs = b.logs.filter(l => /error|excep/i.test(l));
res.errores_consola = errs.slice(0, 5);
const ok = {
  'LIFE-01 actividad al iniciar': res.inicio.buques >= 3 && res.inicio.esclusaje >= 2,
  'LIFE-02 tránsitos completos en ambas vías': res.transitos_completos.O >= 1 && res.transitos_completos.E >= 1,
  'LIFE-02 ningún casco cruza compuertas cerradas': res.violaciones.length === 0,
  'LIFE-02 locomotoras separadas': res.minSepLocos >= 19 - 0.01,
  'LIFE-02 sin duplicados ni saltos': res.duplicados === 0 && res.saltos.length === 0,
  'LIFE-04 transición sin reinicio': res.transicion.reloj_sigue && res.transicion.max_desplazamiento_2s < 20,
  'COC-01 sin locomotoras en Cocolí': res.locomotoras_en_cocoli === 0,
};
if (res.cocoli) ok['COC-02 tránsitos en Cocolí'] = res.cocoli.completos >= 1 && res.cocoli.remolcadores >= 2;
res.resultado = ok;
console.log(JSON.stringify({ inicio: res.inicio, transitos_completos: res.transitos_completos, violaciones: res.violaciones.slice(0, 5), saltos: res.saltos.slice(0, 5), minSepLocos: res.minSepLocos, transicion: res.transicion, cocoli: res.cocoli, resultado: ok, errores: res.errores_consola }, null, 1));
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
await b.close();
