// Prueba funcional de extremo a extremo (navegador real sin ventana):
//  1) carga sin errores, 4) V4.3: simulación autónoma (actividad inicial, tránsito de ejemplo, locomotoras, recorrido),
//  2) enclavamientos y nivelación (con el director en pausa), 3) caminar con colisiones y caída al agua, 5) calidad gráfica.
// Uso: node pruebas/prueba_e2e.mjs   → resultado en Documentacion/RESULTADOS_PRUEBAS.txt
import path from 'node:path';
import url from 'node:url';
import fs from 'node:fs';
import { launch } from './cdp.mjs';

const root = path.resolve(path.dirname(url.fileURLToPath(import.meta.url)), '..');
const outDir = process.env.ML_OUT || path.join(root, 'Capturas_V4', 'e2e');
fs.mkdirSync(outDir, { recursive: true });
const lines = []; let fails = 0;
const log = s => { console.log(s); lines.push(s); };
const ok = (cond, msg) => { log((cond ? '  OK    ' : '  FALLA ') + msg); if (!cond) fails++; };

const b = await launch({ width: 1600, height: 900 });
await b.goto(url.pathToFileURL(path.join(root, 'MIRAFLORES_LOCKS.html')).href);
const t0 = Date.now();
await b.waitFor('window.__mira && window.__mira.ready', 240000);
log(`MIRAFLORES LOCKS · prueba funcional · ${new Date().toLocaleString('es-PA')}`);
log(`1. Carga completa en ${((Date.now() - t0) / 1000).toFixed(1)} s`);
await b.eval('window.__mira.testMode = true');
// Medidas independientes del registro de vías: distancia mínima entre centros de locomotoras en la misma vía
// (todas: estacionadas y del tránsito) y desvío entre la altura de cada bogíe y la del riel bajo él.
await b.eval(`(() => {
  const wallTop = z => { const a = 38, b = 98; if (z <= a) return 19.5; if (z >= b) return 12; const t = (z - a) / (b - a), s = t * t * (3 - 2 * t); return 19.5 - 7.5 * s; };
  const all = () => [...window.__mira.parked.children, ...Object.values(window.__mira.director.lanes).flatMap(l => l.locos.map(x => x.mesh))];   // V4.3: locomotoras permanentes del director
  window.__locoGap = () => { const L = all(); let m = 999; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const p = L[i].position, q = L[j].position; if (Math.abs(p.x - q.x) < 3.3) m = Math.min(m, Math.hypot(p.z - q.z, p.y - q.y)); } return m; };
  window.__locoLevel = () => { let w = 0; for (const l of all()) { l.updateMatrixWorld(true); for (const dz of [-4.4, 4.4]) { const v = l.localToWorld(new l.position.constructor(0, 0, dz)); w = Math.max(w, Math.abs(v.y - (wallTop(v.z) + 0.11))); } } return w; };
})()`);
const gpu = await b.eval(`(() => { const gl = window.__mira.renderer.r.getContext(), d = gl.getExtension('WEBGL_debug_renderer_info'); return d ? gl.getParameter(d.UNMASKED_RENDERER_WEBGL) : '?'; })()`);
log('   GPU: ' + gpu);

// ---------------------------------------------------------------- 4. V4.3 · simulación autónoma (antes que las pruebas manuales)
log('4. Simulación autónoma y tránsito de ejemplo (V4.3)');
const E0 = (js) => b.eval(`(() => { const a = window.__mira, o = a.ops, D = a.director; ${js} })()`);
const ini = await E0(`return { buques: D.ships().length, esclusaje: D.ships().filter(s => s.estado === 'esclusaje').length, cocoli: a.cocoliSim.ships().length, npc: a.npcs.npcs.length }`);
ok(ini.esclusaje >= 2 && ini.buques >= 4 && ini.cocoli >= 2 && ini.npc >= 40, `El mundo arranca con actividad: ${ini.buques} buques en Miraflores (${ini.esclusaje} en esclusaje), ${ini.cocoli} en Cocolí y ${ini.npc} personas`);
await E0(`a.startAerial(); a.action('transit-start', {}); `).catch(() => {});
await E0(`a.ui.closePanel(); a.transit.start('E', 'sur'); a.followShip();`);
ok(await E0(`return a.transit.active && !!a.transit.shipPosition()`), 'El tránsito de ejemplo sigue a un buque real de la simulación (sin crear duplicados)');
let gap5 = 99, lev5 = 0, fin5 = 0;
for (let k = 0; k < 24; k++) {
  const r = await E0(`for (let i = 0; i < 60 * 45; i++) { o.update(1/60); a.transit.update(1/60); a.cocoliSim.update(1/60); } return { g: window.__locoGap(), l: window.__locoLevel(), f: D.events.filter(e => e.type === 'fin').length }`);
  gap5 = Math.min(gap5, r.g); lev5 = Math.max(lev5, r.l); fin5 = r.f;
}
ok(fin5 >= 2, `Tránsitos completos en 18 min simulados: ${fin5}`);
ok(gap5 >= 15.2 + 0.5, `Locomotoras nunca superpuestas (separación mínima entre centros ${gap5.toFixed(1)} m; largo 15,2 m)`);
ok(lev5 < 0.2, `Las locomotoras apoyan sobre los rieles también en la rampa (desvío máx. ${(lev5 * 100).toFixed(0)} cm)`);
await b.shot(path.join(outDir, 'e2e_simulacion.jpg'));
// recorrido guiado con el mundo en marcha
await E0(`a.startTour();`);
const tot = await E0(`return a.cine.total`);
for (let t = 0; t < tot; t += 2) { await E0(`a.cine.t = ${t};`); await b.sleep(90); }
await E0(`a.cine.t = a.cine.total + 1;`); await b.sleep(600);
const st5 = await E0(`return { s: a.state, c: a.camMode, clk: D.clock }`);
await b.sleep(1500);
const clk2 = await E0(`return D.clock`);
ok(st5.s === 'play' && st5.c === 'fp' && clk2 > st5.clk, 'El recorrido termina a pie en el mirador y la simulación sigue corriendo');
// las pruebas manuales siguientes necesitan las vías libres: se pausa el director (sólo para la prueba)
await E0(`a.transit.stop(true); D.enabled = false; o.reset(); o.locked.O = o.locked.E = false; a.cocoliSim.update = () => {};`);

// ---------------------------------------------------------------- 2. compuertas
log('2. Compuertas y niveles');
const E = (js) => b.eval(`(() => { const a = window.__mira, o = a.ops; ${js} })()`);
await E(`a.startAerial(); o.speed = 40;`);
ok(await E(`return o.level('E','U') === 8.25 && o.level('E','L') === 0 && o.isOpen('E','L') && !o.isOpen('E','M')`), 'Estado inicial de la vía Este (superior 8,25 m · inferior 0 m · inferiores abiertas)');
ok(!(await E(`return o.check('E','M', true).ok`)), 'Enclavamiento: no abre las compuertas centrales con 8,25 m de diferencia');
ok(!(await E(`return o.checkEqualize('E','M').ok`)), 'No permite igualar si la cámara superior quedaría bajo su mínimo');
ok(await E(`return o.command('E','L', false)`), 'Cierra las compuertas inferiores');
await b.waitFor(`!window.__mira.ops.isMoving('E','L')`, 30000);
ok(await E(`return !o.isOpen('E','L')`), 'Compuertas inferiores cerradas al terminar el movimiento');
ok(await E(`return o.equalize('E','U')`), 'Inicia el llenado de la cámara superior desde el lago');
await b.sleep(4000);
const mid = await E(`return o.level('E','U')`);
ok(mid > 8.3 && mid < 16.4, `Nivel intermedio durante el llenado (${mid.toFixed(2)} m)`);
await b.shot(path.join(outDir, 'e2e_llenado.jpg'));
await b.waitFor(`!window.__mira.ops.lanes.E.flow`, 60000);
ok(Math.abs(await E(`return o.level('E','U')`) - 16.5) < 0.01, 'Cámara superior al nivel del lago (16,5 m)');
ok(await E(`return o.command('E','U', true)`), 'Abre las compuertas superiores con niveles iguales');
await b.waitFor(`!window.__mira.ops.isMoving('E','U')`, 30000);
const leafAng = await E(`const l = a.gates.leavesOf('E','U')[0]; return l.t`);
ok(leafAng > 0.99, 'Las hojas llegan a la posición abierta (alojadas en el nicho)');
await E(`a.orbit.set({x:26,y:10,z:-345}, 90, 0.4, 0.55, true); a.orbit.goal.set(26,10,-345);`);
await b.sleep(1500); await b.shot(path.join(outDir, 'e2e_compuertas_superiores_abiertas.jpg'));
ok(await E(`return o.equalize('E','M') === false`), 'Rechaza igualar con compuertas superiores abiertas y desbordar la inferior');
await E(`o.reset()`);

// ---------------------------------------------------------------- 3. caminar
log('3. Caminar y colisiones');
await E(`a.startFree(); a.setCam('fp'); a.player.spawn({x:47, y:19.5, z:-120, clone(){return {...this}}}, Math.PI/2, 0);`);
const walk = async (keys, ms) => {
  await b.eval(`(() => { const i = window.__mira.input; i.locked = true; ${keys.map(k => `i.keys.add('${k}');`).join('')} })()`);
  await b.sleep(ms);
  await b.eval(`(() => { const i = window.__mira.input; i.keys.clear(); })()`);
};
const p0 = await E(`return a.player.pos.toArray()`);
await walk(['KeyW'], 2500);   // hacia el oeste: hacia el borde de la cámara Este (barandal)
const p1 = await E(`return a.player.pos.toArray()`);
ok(p1[0] < p0[0] - 1, `Avanza al caminar (${p0[0].toFixed(1)} → ${p1[0].toFixed(1)})`);
ok(p1[0] > 42.7 && Math.abs(p1[1] - 19.5) < 0.05, `La barrera de borde (invisible en V2) impide caer a la cámara (x = ${p1[0].toFixed(2)}, y = ${p1[1].toFixed(2)})`);
await E(`a.player.yaw = 0;`);
await walk(['KeyW', 'ShiftLeft'], 2500); // hacia el norte por el muro
const p2 = await E(`return a.player.pos.toArray()`);
ok(p2[2] < p1[2] - 8, `Corre a lo largo del muro (z ${p1[2].toFixed(1)} → ${p2[2].toFixed(1)})`);
// rampa: bajar del nivel superior al inferior por el muro central
await E(`a.player.spawn({x:1.2, y:19.5, z:10, clone(){return {...this}}}, Math.PI, 0);`);
await walk(['KeyW', 'ShiftLeft'], 7000);
const p3 = await E(`return a.player.pos.toArray()`);
ok(p3[2] > 40 && p3[1] < 19, `Baja por la rampa entre niveles (z = ${p3[2].toFixed(1)}, y = ${p3[1].toFixed(2)})`);
// caída al agua y regreso
await E(`a.player.lastSafe.set(47, 19.5, -120); a.player.pos.set(26, 30, -120); a.player.vel.set(0,0,0);`);
await b.sleep(3500);
const p4 = await E(`return a.player.pos.toArray()`);
ok(Math.abs(p4[0] - 47) < 1 && Math.abs(p4[1] - 19.5) < 0.1, 'Al caer al agua vuelve al último punto seguro');
// sobre una hoja cerrada (V2): desde el coronamiento del muro central se baja por los escalones a la pasarela
// de la hoja M1 de la vía Oeste caminando en la dirección de la hoja; enclavamiento por persona
await E(`o.setState('O', { sets: { M: 0 } }); const phi = Math.atan(1/3), px = -9.15 + 1.744; a.player.spawn({x: px - Math.cos(phi) * 1.0, y: 19.5, z: -12.5 - Math.sin(phi) * 1.0, clone(){return {...this}}}, Math.PI / 2 - phi, -0.3);`);
await b.sleep(300);
await walk(['KeyW'], 2600);
const leafSt = await E(`const g = a.player.groundSolid; return { tag: g ? g.tag : null, y: a.player.pos.y, x: a.player.pos.x, z: a.player.pos.z }`);
ok(leafSt.tag === 'pasarela' && Math.abs(leafSt.y - 18.1) < 0.05, `Baja por la rampita y camina sobre la pasarela de una hoja cerrada (${leafSt.tag}, y = ${leafSt.y.toFixed(2)})`);
ok(await E(`return o.check('O','M', false).ok === false && /persona/.test(o.check('O','M', false).reason)`), 'No opera la compuerta con una persona sobre la pasarela');
await b.shot(path.join(outDir, 'e2e_sobre_la_hoja.jpg'));
await walk(['KeyS'], 2900);
const backSt = await E(`return { y: a.player.pos.y, tag: a.player.groundSolid ? a.player.groundSolid.tag : 'suelo' }`);
ok(Math.abs(backSt.y - 19.5) < 0.05, `Vuelve a subir por la rampita al coronamiento (y = ${backSt.y.toFixed(2)}, ${backSt.tag})`);
await E(`o.reset(); a.player.spawn({x:47, y:19.5, z:-120, clone(){return {...this}}}, 0, 0);`);
// hojas abiertas: ninguna pieza sobresale de la chapa que cubre el nicho (en la V1 los pasamanos la atravesaban)
await E(`for (const l of ['O','E']) o.setState(l, { sets: { U: 1, I: 1, M: 1, L: 1 } });`);
await b.sleep(300);
const leafClear = await E(`let worst = -99;
  for (const it of a.gates.leaves) { it.g.updateMatrixWorld(true); let maxY = -99; const v = it.g.position.clone(); it.g.traverse(m => { if (m.isMesh) { const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); if (v.y > maxY) maxY = v.y; } } });
    const wt = it.lf.top + 1.75; worst = Math.max(worst, maxY - (wt - 0.3)); }
  return worst;`);
ok(leafClear <= 0.001, `Hojas abiertas alojadas bajo la chapa del nicho (holgura mínima ${(-leafClear * 100).toFixed(0)} cm)`);
await E(`o.reset()`);
// mirador del Centro de Visitantes (interacción E)
await E(`const el = a.buildings.group.userData.elevator; a.player.spawn(el.ground.clone(), 0, 0); a.interact();`);
await b.sleep(500);
const vc = await E(`const el = a.buildings.group.userData.elevator, g = a.player.groundSolid; return { d: a.player.pos.distanceTo(el.top), tag: g ? g.tag : null }`);
ok(vc.d < 1 && vc.tag === 'terraza', `E en la entrada sur sube a la terraza mirador del Centro de Visitantes (${vc.tag})`);
await E(`a.interact();`); await b.sleep(400);
ok(await E(`const el = a.buildings.group.userData.elevator; return a.player.pos.distanceTo(el.ground) < 1`), 'E en la terraza baja a la planta baja');
await E(`a.player.spawn({x:47, y:19.5, z:-120, clone(){return {...this}}}, 0, 0);`);
// paso por el pasaje de la caseta de control a lo largo de la vía central
await E(`a.player.spawn({x:0.3, y:19.5, z:-34, clone(){return {...this}}}, Math.PI, 0);`);   // v1.5: caseta 10 m al norte
await walk(['KeyW', 'ShiftLeft'], 10800);
const ph = await E(`return a.player.pos.toArray()`);
ok(ph[2] > 25 && Math.abs(ph[0] - 0.3) < 0.6, `Atraviesa la caseta de control por el pasaje de la vía central y sale por el arco sur (z -34 → ${ph[2].toFixed(1)}; la caseta termina en z = 24)`);
await E(`a.player.spawn({x:7.4, y:19.5, z:-34, clone(){return {...this}}}, Math.PI, 0);`);
await walk(['KeyW', 'ShiftLeft'], 6000);
const pw = await E(`return a.player.pos.toArray()`);
ok(pw[2] > -2 && Math.abs(pw[0] - 7.4) < 0.4, `Se camina junto a la caseta por la vía de remolque sin chocar con sus muros (x = ${pw[0].toFixed(2)}, z = ${pw[2].toFixed(1)})`);
await E(`a.player.spawn({x:4.0, y:19.5, z:-34, clone(){return {...this}}}, Math.PI, 0);`);
await walk(['KeyW', 'ShiftLeft'], 3000);
const pb = await E(`return a.player.pos.toArray()`);
ok(pb[2] < -10 - 0.25, `Los muros de la caseta bloquean el paso fuera del pasaje (z = ${pb[2].toFixed(2)})`);
// V4 · geografía corregida: vertedero (orientación OSM), poza, viaducto del antiguo puente giratorio y puentes
const sp = await E(`const g = a.buildings.group.getObjectByName('Vertedero'); g.updateMatrixWorld(true); const e = g.matrixWorld.elements; return { x: e[12], z: e[14], dx: e[0], dz: e[2] }`);
ok(Math.abs(sp.x - 104.5) < 0.5 && Math.abs(sp.z + 468.6) < 0.5 && sp.dx > 0.9 && sp.dz < -0.3, `Vertedero en el eje OSM "Miraflores Dam", extremo este al norte del oeste (dir ${sp.dx.toFixed(2)}, ${sp.dz.toFixed(2)})`);
const lv = await E(`return [a.water.levelAt(170, -540), a.water.levelAt(175, -440), a.water.materials[1].uniforms.uClipL.value.y]`);
ok(Math.abs(lv[0] - 16.5) < 0.01 && Math.abs(lv[1]) < 0.01 && lv[2] === 1, `Lago a 16,5 m aguas arriba de la presa y poza al nivel del Pacífico aguas abajo (${lv[0]} / ${lv[1]} m); el lago se recorta en las compuertas`);
await E(`a.player.spawn({x:200, y:18.6, z:359.2, clone(){return {...this}}}, -Math.PI / 2, 0);`);
await walk(['KeyW'], 2500);
const vd = await E(`return { p: a.player.pos.toArray(), tag: a.player.groundSolid ? a.player.groundSolid.tag : 'suelo' }`);
ok(vd.tag === "viaducto" && Math.abs(vd.p[1] - 18) < 0.3 && Math.hypot(vd.p[0] - 200, vd.p[2] - 359.2) > 3, `Se camina sobre el viaducto del antiguo puente giratorio (x = ${vd.p[0].toFixed(1)}, y = ${vd.p[1].toFixed(2)}, ${vd.tag})`);
await b.shot(path.join(outDir, 'e2e_viaducto.jpg'));
const nb = await E(`const g = a.bridges.group; return { calle: !!g.getObjectByName('puentes de calle'), viaducto: !!g.getObjectByName('Viaducto del antiguo puente giratorio') }`);
ok(nb.calle && nb.viaducto, 'Puentes de calle (OSM bridge=yes) y viaducto construidos con tablero, pretiles y pilas');
await E(`a.player.spawn({x:47, y:19.5, z:-120, clone(){return {...this}}}, 0, 0);`);

// ---------------------------------------------------------------- 5. calidad gráfica
log('5. Presets de calidad');
for (const p of ['bajo', 'medio', 'alto', 'ultra']) {
  await E(`a.action('preset', { p: '${p}' }); a.orbit.set({x:0,y:12,z:0}, 700, 0.5, 0.55, true);`);
  await b.sleep(1500);
  const f = await b.eval(`new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++; if (performance.now() - t0 < 2000) requestAnimationFrame(f); else r(Math.round(n / ((performance.now() - t0) / 1000))); }; requestAnimationFrame(f); })`);
  log(`   ${p}: ${f} FPS (1600×900, vista aérea general)`);
}
await E(`a.action('preset', { p: 'alto' })`);

const errs = b.logs.filter(l => /error|excepción/i.test(l));
ok(errs.length === 0, `Consola sin errores (${b.logs.length} mensajes)` + (errs.length ? '\n' + errs.join('\n') : ''));
log(fails ? `RESULTADO: ${fails} prueba(s) con fallas` : 'RESULTADO: todas las pruebas superadas');
fs.mkdirSync(path.join(root, 'Documentacion'), { recursive: true });
fs.writeFileSync(path.join(root, 'Documentacion', 'RESULTADOS_PRUEBAS.txt'), lines.join('\n') + '\n');
await b.close();
process.exit(fails ? 1 : 0);
