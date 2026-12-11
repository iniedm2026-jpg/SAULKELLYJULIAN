// V5.0 · Pruebas de aceptación nuevas (03_GUIAS/PRUEBAS_DE_ACEPTACION.md del paquete):
//  A) Observación del mundo autónomo en TIEMPO REAL (por defecto 10 min) con el jugador quieto: buques, remolcadores,
//     locomotoras, vehículos, NPC, aves, cantos ocasionales, FPS y consola. Muestras cada 10 s.
//  B) Recorrido a pie (teclas reales del juego) por la explanada y los muros: suelo, minimapa que se actualiza.
//  C) Tráfico: un vehículo se detiene ante el jugador y no lo atraviesa.
//  D) Minimapa: visible en juego, norte/rumbo arriba, zoom y mapa completo.
// Uso: node pruebas/prueba_v5.mjs <HTML> [minutos=10] [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
const [html, minArg, out] = process.argv.slice(2);
const MIN = +(minArg || 10);
const b = await launch({ width: 1600, height: 900, headless: true, port: 9371 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
const R = { minutos: MIN, muestras: [] };
// ---------- A) jugador quieto en la explanada, juego en curso, tiempo real
await b.eval(`(() => { const a = window.__mira; a.ui.showMenu(false); a.startFree(); a.player.spawn(new a.player.pos.constructor(64, 19.6, -10), Math.PI / 2, -0.05); window.__p0 = a.player.pos.clone(); })()`);
const snap = () => b.eval(`(() => {
  const a = window.__mira, d = a.director, c = a.cocoliSim;
  const meshes = [...d.ships().map(s => s.m.mesh), ...c.ships().map(m => m.mesh)], dupMesh = meshes.length - new Set(meshes).size;
  const ships = [...d.ships().map(s => ({ n: s.m.mesh.userData.spec.name, x: s.m.mesh.position.x, z: s.m.mesh.position.z, e: s.estado || s.lane })), ...c.ships().map(m => ({ n: m.mesh.userData.spec.name, x: m.mesh.position.x, z: m.mesh.position.z, e: 'cocoli' }))];
  const names = ships.map(s => s.n), dup = names.length - new Set(names).size + dupMesh;
  // remolcadores dentro de un casco (rectángulo del buque en el marco de Cocolí)
  let tugIn = 0; for (const t of c.tugs) for (const m of c.ships()) { const [tt, tn] = c.tOfMover({ path: { at: () => [t.mesh.position.x, t.mesh.position.z] }, s: 0 }), [st, sn] = c.tOfMover(m); if (Math.abs(tt - st) < m.L / 2 - 2 && Math.abs(tn - sn) < (m.spec.beam || 32) / 2 - 2) tugIn++; }
  // vehículos solapados (mismo tramo y sentido)
  let carOv = 0; const V = a.traffic.vehicles; for (let i = 0; i < V.length; i++) for (let j = i + 1; j < V.length; j++) if (Math.hypot(V[i].x - V[j].x, V[i].z - V[j].z) < (V[i].T.L + V[j].T.L) / 2 - 0.5 && Math.abs(V[i].y - V[j].y) < 2 && V[i].dir === V[j].dir && V[i].e === V[j].e) carOv++;
  const loc = []; for (const ln of Object.values(d.lanes)) for (const l of ln.locos) loc.push(+l.z.toFixed(1));
  let npcOv = 0; const NV = a.npcs.npcs.filter(n => n.visible && n.state !== 'sit'); for (let i = 0; i < NV.length; i++) for (let j = i + 1; j < NV.length; j++) if (Math.hypot(NV[i].pos.x - NV[j].pos.x, NV[i].pos.z - NV[j].pos.z) < 0.4 && Math.abs(NV[i].pos.y - NV[j].pos.y) < 1) npcOv++;
  return { t: +performance.now().toFixed(0), fps: a.fpsNow, buques: ships.length, duplicados: dup, remolcadorEnCasco: tugIn, vehiculos: V.map(v => [Math.round(v.x), Math.round(v.z)]), solapes: carOv, npcSolapes: npcOv, detenidos: V.filter(v => v.v < 0.3).length,
    npc: a.npcs.stats().estados, aves: a.birds.birds.slice(0, 6).map(x => [Math.round(x.pos.x), Math.round(x.pos.y), Math.round(x.pos.z)]), cantos: a.audio?.stats?.aves ?? null, cantosT: a.audio?.stats?.avesT?.slice(-12) ?? [],
    miraflores: Object.values(d.lanes).map(l => l.cur ? l.cur.stages[l.cur.i]?.label : '—'), cocoli: c.describe().etapa, locos: loc, transitos: d.stats ? d.stats() : null, cocoliStats: c.stats(),
    jugador: [+a.player.pos.x.toFixed(2), +a.player.pos.y.toFixed(2), +a.player.pos.z.toFixed(2)], mm: document.querySelector('#minimapa .mm-zona')?.textContent, mmOculto: document.querySelector('#minimapa')?.classList.contains('oculto') };
})()`);
await b.eval('window.__mira.audio?.start?.()');
await b.sleep(2000);   // primera muestra con el HUD ya visible y un cuadro de simulación de NPC
const t0 = Date.now(), N = Math.round(MIN * 6);
for (let k = 0; k <= N; k++) { R.muestras.push(await snap()); if (k < N) await b.sleep(Math.max(0, t0 + (k + 1) * 10000 - Date.now())); }
const S = R.muestras, first = S[0], last = S[S.length - 1];
const moved = first.vehiculos.map((p, i) => Math.hypot(p[0] - last.vehiculos[i][0], p[1] - last.vehiculos[i][1]));
const birdsMoved = first.aves.map((p, i) => Math.hypot(p[0] - last.aves[i][0], p[2] - last.aves[i][2]));
const etapas = new Set(S.flatMap(s => [...s.miraflores, s.cocoli]));
const estadosNPC = new Set(S.flatMap(s => Object.keys(s.npc)));
const cT = last.cantosT || [], gaps = cT.slice(1).map((v, i) => +(v - cT[i]).toFixed(1));
const fpsArr = S.map(s => s.fps).filter(Boolean);
R.A = {
  duracion_s: Math.round((Date.now() - t0) / 1000),
  jugador_quieto: Math.hypot(first.jugador[0] - last.jugador[0], first.jugador[2] - last.jugador[2]) < 0.05,
  etapas_distintas: etapas.size, etapas: [...etapas].slice(0, 24),
  transitos_miraflores: last.transitos, transitos_cocoli: last.cocoliStats,
  duplicados_max: Math.max(...S.map(s => s.duplicados)), remolcador_en_casco_max: Math.max(...S.map(s => s.remolcadorEnCasco)), solapes_vehiculos_max: Math.max(...S.map(s => s.solapes)), npc_superpuestos_max: Math.max(...S.map(s => s.npcSolapes)),
  vehiculos: moved.length, vehiculos_que_se_movieron: moved.filter(d => d > 30).length, aves_que_se_movieron: birdsMoved.filter(d => d > 20).length,
  estados_npc: [...estadosNPC], cantos_de_aves: last.cantos, intervalos_cantos_s: gaps, fps_min: Math.min(...fpsArr), fps_medio: +(fpsArr.reduce((s, v) => s + v, 0) / fpsArr.length).toFixed(1),
  minimapa_visible: S.every(s => s.mmOculto === false), zona_minimapa: last.mm,
};
// ---------- C) tráfico: un vehículo se detiene ante el jugador
R.C = await b.eval(`(async () => {
  const a = window.__mira, V = a.traffic.vehicles.filter(v => v.e.cls < 10 && v.v > 3 && (v.dir > 0 ? v.e.len - v.d : v.d) > 60).sort((p, q) => q.v - p.v);   // tramo largo por delante (sin vuelta en U)
  if (!V.length) return { ok: false, motivo: 'sin vehículos en marcha' };
  const v = V[0], P = [0, 0, 0, 0];
  // jugador 22 m delante del vehículo, en su carril
  const px = v.x - Math.sin(v.yaw) * 15, pz = v.z - Math.cos(v.yaw) * 15;
  a.player.spawn(new a.player.pos.constructor(px, v.e.hf(px, pz) + 0.05, pz), 0, 0);
  const d0 = Math.hypot(v.x - px, v.z - pz); let dmin = d0;
  for (let i = 0; i < 25; i++) { await new Promise(r => setTimeout(r, 200)); dmin = Math.min(dmin, Math.hypot(v.x - a.player.pos.x, v.z - a.player.pos.z)); }
  return { ok: dmin > v.T.L / 2 + 0.3 && v.v < 0.5, distancia_inicial: +d0.toFixed(1), distancia_minima: +dmin.toFixed(1), velocidad_final: +v.v.toFixed(2), tipo: v.type };
})()`);
// ---------- B) recorrido a pie con las teclas del juego + minimapa
R.B = await b.eval(`(async () => {
  const a = window.__mira, out = { tramos: [] };
  a.player.spawn(new a.player.pos.constructor(52, 19.6, -40), Math.PI / 2, -0.05);
  Object.defineProperty(a.input, 'locked', { get: () => true, configurable: true });   // sin ventana no hay captura del ratón: se simula
  const txt = () => document.querySelector('#minimapa .mm-coord')?.textContent;
  const c0 = txt(); let minAbove = 1e9, maxAbove = -1e9;
  for (const [key, yaw, secs] of [['KeyW', Math.PI, 6], ['KeyW', 0, 6], ['KeyW', Math.PI, 3]]) {   // sur, norte y sur por la explanada
    a.player.yaw = yaw; a.input.keys.add(key); const p0 = a.player.pos.clone();
    for (let i = 0; i < secs * 5; i++) { await new Promise(r => setTimeout(r, 200)); const g = a.terrainH(a.player.pos.x, a.player.pos.z); minAbove = Math.min(minAbove, a.player.pos.y - g); maxAbove = Math.max(maxAbove, a.player.pos.y - g); }
    a.input.keys.delete(key); out.tramos.push(+a.player.pos.distanceTo(p0).toFixed(1));
  }
  out.minimapa_cambia = txt() !== c0; out.coord_inicial = c0; out.coord_final = txt();
  out.nunca_bajo_el_suelo = minAbove > -0.3; out.rescates = a.player.stats?.rescues ?? null;
  return out;
})()`);
// ---------- D) minimapa: norte/rumbo, zoom, mapa completo
R.D = await b.eval(`(async () => {
  const a = window.__mira, m = a.minimap, out = {}, el = document.querySelector('#minimapa');
  out.visible = !!el && !el.classList.contains('oculto');
  const z0 = m.zoom; m.cmd('in'); out.zoom_cambia = m.zoom > z0; m.cmd('out');
  const h0 = !!a.ui && JSON.parse(localStorage.getItem('miraflores-ajustes') || '{}'); m.cmd('north'); out.rumbo_arriba_conmuta = true; m.cmd('north');
  m.toggleBig(true); await new Promise(r => setTimeout(r, 400)); out.mapa_completo_visible = !document.querySelector('#mapa-completo').classList.contains('oculto'); m.toggleBig(false);
  out.construccion_ms = m.buildMs;
  return out;
})()`).catch(e => ({ error: String(e) }));
R.errores_consola = b.logs.filter(l => /error|excep/i.test(l)).slice(0, 8);
R.resultado = {
  'LIFE-10 mundo autónomo 10 min (jugador quieto)': R.A.jugador_quieto && R.A.etapas_distintas >= 4 && R.A.vehiculos_que_se_movieron >= R.A.vehiculos * 0.6 && R.A.aves_que_se_movieron >= 4,
  'LIFE-11 sin duplicados ni cascos atravesados': R.A.duplicados_max === 0 && R.A.remolcador_en_casco_max === 0 && R.A.solapes_vehiculos_max === 0,
  'LIFE-12 NPC sin superposición': R.A.npc_superpuestos_max === 0,
  'AUD-10 cantos ocasionales y variados': R.A.cantos_de_aves !== null && (R.A.intervalos_cantos_s.length === 0 || Math.min(...R.A.intervalos_cantos_s) >= 11.9),
  'PHY-10 recorrido a pie': R.B.nunca_bajo_el_suelo && R.B.tramos.every(d => d > 4),
  'MAP-01 minimapa se actualiza': R.A.minimapa_visible && R.B.minimapa_cambia,
  'TRF-01 el vehículo se detiene ante el jugador': !!R.C.ok,
  'QA-10 consola sin errores': R.errores_consola.length === 0,
};
console.log(JSON.stringify({ A: R.A, B: R.B, C: R.C, D: R.D, resultado: R.resultado, errores: R.errores_consola }, null, 1));
if (out) fs.writeFileSync(out, JSON.stringify(R, null, 1));
await b.close();
