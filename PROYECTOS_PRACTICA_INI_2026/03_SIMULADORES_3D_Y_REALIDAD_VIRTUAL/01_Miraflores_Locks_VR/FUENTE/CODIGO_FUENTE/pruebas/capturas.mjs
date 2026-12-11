// Capturas de verificación: carga, menú, vistas aéreas, a pie y compuertas. Uso: node pruebas/capturas.mjs [prefijo] [vistas...]
import path from 'node:path';
import url from 'node:url';
import fs from 'node:fs';
import { launch } from './cdp.mjs';

const root = path.resolve(path.dirname(url.fileURLToPath(import.meta.url)), '..');
const outDir = process.env.ML_OUT || path.join(root, 'Capturas');
fs.mkdirSync(outDir, { recursive: true });
const prefix = process.argv[2] || 'v';
const only = process.argv.slice(3);
const b = await launch({ width: 1600, height: 900, headless: process.env.ML_HEADED !== '1' });
const file = url.pathToFileURL(path.join(root, 'MIRAFLORES_LOCKS.html')).href;
await b.goto(file);
const t0 = Date.now();
await b.waitFor('window.__mira && window.__mira.ready', 240000);
console.log('carga: ' + ((Date.now() - t0) / 1000).toFixed(1) + ' s');
const info = await b.eval(`(() => { const a = window.__mira, gl = a.renderer.r.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info');
  return { gpu: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?', calls: a.renderer.r.info.render.calls, tris: a.renderer.r.info.render.triangles, veg: a.vegetation.userData.counts, solids: a.col.count }; })()`);
console.log(JSON.stringify(info));
await b.eval('window.__mira.testMode = true');
await b.sleep(1500);
const fps = async () => b.eval(`new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++; if (performance.now() - t0 < 2000) requestAnimationFrame(f); else r(Math.round(n / ((performance.now() - t0) / 1000))); }; requestAnimationFrame(f); })`);
const views = {
  menu: `(() => { })()`,
  aerea_sur: `(() => { const a = window.__mira; a.startAerial(); a.orbit.set({x:0,y:10,z:150}, 950, 0.25, 0.55, true); a.orbit.goal.set(0,10,150); })()`,
  aerea_norte: `(() => { const a = window.__mira; a.orbit.set({x:0,y:14,z:-200}, 700, 2.7, 0.45, true); a.orbit.goal.set(0,14,-200); })()`,
  compuertas_inf: `(() => { const a = window.__mira; a.orbit.set({x:26,y:6,z:330}, 120, 0.6, 0.5, true); a.orbit.goal.set(26,6,330); })()`,
  caseta: `(() => { const a = window.__mira; a.orbit.set({x:0,y:24,z:-4}, 70, -1.0, 0.25, true); a.orbit.goal.set(0,24,-4); })()`,
  rampa: `(() => { const a = window.__mira; a.orbit.set({x:0,y:16,z:50}, 110, 0.9, 0.35, true); a.orbit.goal.set(0,16,50); })()`,
  pie_muro: `(() => { const a = window.__mira; a.startFree(); a.setCam('fp'); a.player.spawn({x:46, y:19.5, z:-60, clone(){return {...this}}}, 0.15, -0.12); })()`,
  pie_tercera: `(() => { const a = window.__mira; a.setCam('tp'); a.player.spawn({x:4.9, y:19.5, z:-70, clone(){return {...this}}}, 2.6, -0.22); a.player.tpDist = 6; })()`,
  visitantes: `(() => { const a = window.__mira; a.setCam('fp'); const e = a.buildings.group.userData.elevator.top; a.player.spawn(e.clone(), Math.PI/2, -0.15); })()`,
  pie_compuerta: `(() => { const a = window.__mira; a.setCam('fp'); a.player.spawn({x:-44, y:12, z:296, clone(){return {...this}}}, 3.74, -0.22); })()`,
  maquinaria: `(() => { const a = window.__mira; a.startFree(); a.setCam('fp'); a.ops.setState('O', { sets: { M: 1 } }); a.player.spawn({x:-47.8, y:19.5, z:-13.5, clone(){return {...this}}}, -0.25, -0.85); })()`,
  recorrido1: `(() => { const a = window.__mira; a.startTour(); a.cine.t = 3; })()`,
  recorrido2: `(() => { const a = window.__mira; a.cine.t = 17; })()`,
  recorrido3: `(() => { const a = window.__mira; a.cine.t = 28; })()`,
  recorrido4: `(() => { const a = window.__mira; a.cine.t = 40; })()`,
  transito: `(() => { const a = window.__mira; a.cine.stop(); a.state = 'play'; a.transit.start('E','norte'); a.ops.speed = 40; a.setCam('aerial'); a.followShip(); })()`,
  transito2: `(() => { const a = window.__mira; a.orbit.goalDist = 220; a.orbit.goalPitch = 0.3; a.orbit.goalYaw = 0.9; })()`,
};
for (const [name, js] of Object.entries(views)) {
  if (only.length && !only.includes(name)) continue;
  await b.eval(js);
  await b.sleep(name === 'menu' ? 2500 : name.startsWith('transito') ? 9000 : 2200);
  await b.shot(path.join(outDir, `${prefix}_${name}.jpg`));
  const f = await fps();
  const st = await b.eval(`(() => { const a = window.__mira, r = a.renderer.r.info.render; return { calls: r.calls, tris: r.triangles, etapa: a.transit.active ? a.transit.stage?.label : null }; })()`);
  console.log(`captura: ${name} · ${f} FPS · ${JSON.stringify(st)}`);
}
const errors = b.logs.filter(l => /error|excepción|warn/i.test(l));
console.log('mensajes de consola: ' + b.logs.length + (errors.length ? '\n' + errors.slice(0, 30).join('\n') : ''));
await b.close();
