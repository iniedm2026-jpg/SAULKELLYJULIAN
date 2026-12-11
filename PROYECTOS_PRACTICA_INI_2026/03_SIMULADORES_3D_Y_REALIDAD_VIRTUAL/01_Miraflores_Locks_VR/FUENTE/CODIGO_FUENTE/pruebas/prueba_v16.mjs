// v1.6 · Pruebas de las puertas metálicas interactivas, del paso al TÚNEL PE-3 (réplica del Tour 360, que sustituye al
// entorno de exploración de la v1.6; sus recorridos detallados están en prueba_pe3_replica.mjs) y del nicho PC-4, con el juego real:
//  - puertas del mundo (PE-3, PC-4) y la del túnel: cerradas al inicio, bloquean, aviso E cerca y mirando, apertura
//    suave, sin repetición al mantener E, no se mueven con el jugador en el barrido, sonido de abrir;
//  - entrada al túnel por la puerta de PE-3 y salida por la misma puerta; minimapa y escena correctos;
//  - exposición que cambia de forma gradual; pasos (concreto y metal) dentro del túnel;
//  - nicho PC-4: carga y texturas compartidas, paso y peldaño desde la galería (20/60/144 FPS), mamparo, zapata y equipos
//    sólidos, paso bajo el barril y salto sin atravesarlo, actuador y colisionador que giran con la hoja, pasos en la rejilla;
//  - texturas del nicho y del entorno en la GPU sólo cerca (se suben completas y se liberan al alejarse).
// Uso: node pruebas/prueba_v16.mjs <HTML> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, out] = process.argv.slice(2);
const b = await launch({ width: 1280, height: 720, headless: true, port: 9361 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true');
const res = await b.eval(`(async () => {
  const a = window.__mira, P = a.player, V = P.pos.constructor, E = a.exploracion;
  const R = {}, r3 = v => +(+v).toFixed(3), wait = ms => new Promise(r => setTimeout(r, ms));
  a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showPause(false); a.setCam('fp'); a.audio.start?.();
  try { await a.audio.ctx?.resume(); } catch { }
  const keys = new Set(), inp = { mouse: () => [0, 0], takeWheel: () => 0, pressed: () => false, down: k => keys.has(k) };
  const step = (dt, n) => { for (let i = 0; i < n; i++) P.update(dt, inp, true, false); };
  const walkTo = (x, z, dt, tmax, log) => {
    keys.clear(); keys.add('forward'); let t = 0;
    for (; t < tmax; t += dt) { const dx = x - P.pos.x, dz = z - P.pos.z; if (Math.hypot(dx, dz) < 0.2) break; P.yaw = Math.atan2(-dx, -dz); P.update(dt, inp, true, false); if (log) log.push([P.pos.x, P.pos.y, P.pos.z]); }
    keys.clear(); step(dt, 5);
    return { x: r3(P.pos.x), y: r3(P.pos.y), z: r3(P.pos.z), t: r3(t) };
  };
  const spawn = (x, y, z, yaw = 0) => { P.spawn(new V(x, y, z), yaw, 0); P.vel.set(0, 0, 0); step(1 / 60, 10); };
  const key = (code, repeat = false) => window.dispatchEvent(new KeyboardEvent('keydown', { code, key: code === 'KeyE' ? 'e' : 'w', repeat, bubbles: true }));
  const keyUp = code => window.dispatchEvent(new KeyboardEvent('keyup', { code, bubbles: true }));
  const look = (yaw, pitch = 0) => { P.yaw = yaw; P.pitch = pitch; };
  const prompt = () => { const el = document.getElementById('aviso-e'); return el && !el.classList.contains('oculto') ? el.textContent : ''; };
  const audioOk = a.audio.ctx && a.audio.ctx.state === 'running' && Object.keys(a.audio.sfx || {}).length >= 14;
  R['AUD-00 sonidos v1.6 decodificados'] = { ok: Object.keys(a.audio.sfx || {}).length === 14, n: Object.keys(a.audio.sfx || {}).length, contexto: a.audio.ctx?.state };
  // ---------------------------------------------------------------- puertas del mundo
  const pe3 = a.puertasMundo[0], pc4 = a.puertasMundo[1];
  R['DOOR-01 puertas cerradas al inicio'] = { ok: pe3.t === 0 && pc4.t === 0 && E.puertas.find(p => p.nombre === 'Puerta_PE3').t === 0, pe3: pe3.t, pc4: pc4.t };
  spawn(49.0, 15.6, -38.4, -Math.PI / 2); look(-Math.PI / 2, 0);
  for (let i = 0; i < 60 && !prompt(); i++) await wait(50);                                     // el primer cuadro de esta vista compila sombreadores
  const pr1 = prompt(), tgt1 = a.doorTarget?.nombre;
  // el aviso se refresca cada 0,12 s de juego: se espera hasta 3 s a que se actualice (con la máquina cargada los cuadros tardan más)
  const sinAviso = async () => { await wait(300); for (let i = 0; i < 54 && /puerta/.test(prompt()); i++) await wait(50); return prompt(); };
  spawn(49.5, 16.6, -41.2, -Math.PI / 2); look(-1.2, 0); const prLejos = await sinAviso();                                 // en la escalera, a ~2,9 m
  spawn(49.0, 15.6, -38.4, Math.PI / 2); look(Math.PI / 2, 0); const prEspalda = await sinAviso();
  R['DOOR-02 aviso «E — Abrir puerta» solo cerca y mirando'] = { ok: /Abrir puerta/.test(pr1) && tgt1 === 'PE-3' && !/puerta/.test(prLejos) && !/puerta/.test(prEspalda), cerca: pr1, a_2_9m: prLejos, de_espaldas: prEspalda };
  spawn(49.6, 15.6, -38.4, -Math.PI / 2);
  const blk = walkTo(53.0, -38.4, 1 / 60, 3);
  R['DOOR-03 cerrada bloquea'] = { ok: blk.x < 50.68 - 0.3 && pe3.t === 0, final: blk };
  // abrir con E (evento de teclado real), animación suave, sonido
  spawn(49.0, 15.6, -38.4, -Math.PI / 2); look(-Math.PI / 2, 0); await wait(300);
  const n0 = a.audio.stats.sfxN || 0; key('KeyE'); keyUp('KeyE');
  const ts = []; for (let i = 0; i < 120; i++) { await wait(16); ts.push(pe3.t); if (pe3.t >= 1) break; }
  const mono = ts.every((v, i) => !i || v >= ts[i - 1]), jumps = Math.max(...ts.map((v, i) => i ? v - ts[i - 1] : 0));
  R['DOOR-04 E abre con animación suave'] = { ok: pe3.t === 1 && mono && jumps < 0.15 && ts.length > 30, cuadros: ts.length, salto_max: r3(jumps) };
  R['DOOR-05 sonido metálico al abrir'] = audioOk ? { ok: a.audio.stats.ultimo === 'puerta_abrir' || (a.audio.stats.sfxN || 0) > n0, ultimo: a.audio.stats.ultimo } : { ok: false, motivo: 'contexto de audio no disponible en esta sesión', estado: a.audio.ctx?.state };
  for (let i = 0; i < 12; i++) key('KeyE', true);
  await wait(200); keyUp('KeyE');
  R['DOOR-06 mantener E no la mueve'] = { ok: pe3.objetivo === 1 && pe3.t === 1, objetivo: pe3.objetivo };
  // jugador en el barrido de la hoja: no se cierra
  spawn(51.2, 15.6, -38.6, -Math.PI / 2); look(Math.PI / 2, 0);
  const msg = pe3.alternar(P.pos, a.time + 10);
  R['DOOR-07 no se mueve con el jugador en el barrido'] = { ok: !!msg && pe3.objetivo === 1, mensaje: msg };
  // ---------------------------------------------------------------- entrada caminando por la puerta de PE-3 al túnel (réplica)
  spawn(49.6, 15.6, -38.4, -Math.PI / 2);
  for (let i = 0; i < 400 && !E.inside; i++) { P.yaw = Math.atan2(-(52.3 - P.pos.x), -(-38.3 - P.pos.z)); keys.add('forward'); P.update(1 / 60, inp, true, false); keys.clear(); if (i % 8 === 0) await wait(16); }
  await wait(700);
  R['ENT-01 entrar al túnel PE-3 por la puerta abierta (sin teletransporte)'] = { ok: E.inside && a.renderer.scene === E.scene && P.col === E.col && P.pos.x > 51.3 && P.pos.x < 52.9 && Math.abs(P.pos.z + 38.4) < 0.6, dentro: E.inside, pos: P.pos.toArray().map(r3) };
  const mp = a.minimap.playerPos();
  R['MAP-01 minimapa muestra PE-3 mientras se está dentro'] = { ok: Math.abs(mp.x - P.pos.x) < 1e-6 && Math.abs(mp.z - P.pos.z) < 1e-6 && Math.abs(mp.z + 38.4) < 1, pos: [r3(mp.x), r3(mp.z)] };
  // exposición gradual tras entrar
  const ex = []; for (let i = 0; i < 90; i++) { await wait(16); ex.push(a.expoAdapt); }
  const dmax = Math.max(...ex.map((v, i) => i ? Math.abs(v - ex[i - 1]) : 0));
  R['EXPO-01 la exposición se adapta sin saltos'] = { ok: dmax < 0.03 && Math.abs(ex[ex.length - 1] - E.exposicion) < Math.abs(ex[0] - E.exposicion) + 1e-6, inicio: r3(ex[0]), final: r3(ex[ex.length - 1]), cambio_max_por_cuadro: r3(dmax) };
  // pasos en tiempo real dentro del túnel: concreto en la galería, metal sobre las planchas del pasillo (tramo norte)
  a.input.locked = true; const p0 = a.audio.stats.pasos || 0;
  spawn(51.85, 15.6, -33.0, Math.PI); look(Math.PI); window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyW', bubbles: true }));
  await wait(2200); keyUp('KeyW'); const pc = (a.audio.stats.pasos || 0) - p0, s1 = a.audio.stats.ultimoPaso;
  spawn(51.85, 15.6, -37.0, 0); look(0); window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyW', bubbles: true }));
  await wait(1800); keyUp('KeyW'); const s2 = a.audio.stats.ultimoPaso; a.input.locked = false;
  R['SND-01 pasos sobre concreto y sobre metal'] = audioOk ? { ok: pc >= 3 && s1 === 'concreto' && s2 === 'metal', pasos: pc, concreto: s1, metal: s2 } : { ok: false, motivo: 'sin contexto de audio', pasos: pc };
  // salida por la misma puerta, hacia el vestíbulo
  spawn(51.6, 15.6, -38.4, Math.PI / 2);
  for (let i = 0; i < 300 && E.inside; i++) { P.yaw = Math.PI / 2; keys.add('forward'); P.update(1 / 60, inp, true, false); keys.clear(); if (i % 8 === 0) await wait(16); }
  await wait(700);
  R['ENT-02 salir del túnel al vestíbulo por la misma puerta'] = { ok: !E.inside && a.renderer.scene === a.scene && P.pos.x < 50.6 && P.pos.x > 48.6 && P.col === a.col, pos: P.pos.toArray().map(r3) };
  // puerta de PC-4 en el mundo: cerrada bloquea; abierta deja pasar a la galería
  spawn(-2.6, 15.6, -23.3, -Math.PI / 2); const b4 = walkTo(1.0, -23.3, 1 / 60, 3);
  pc4.set(true); spawn(-2.6, 15.6, -23.3, -Math.PI / 2); const o4 = walkTo(-0.4, -23.3, 1 / 60, 6);
  R['DOOR-11 puerta de PC-4 (mundo)'] = { ok: b4.x < -1.5 - 0.25 && Math.abs(o4.x + 0.4) < 0.3 && Math.abs(o4.y - 15.6) < 0.03, cerrada: b4, abierta: o4 };
  // ---------------------------------------------------------------- nicho PC-4 (paso desde el extremo sur de la galería)
  const N = a.nicho, it = a.gates.leaves.find(i => i.barrilCol), CW = a.col.constructor;
  R['NIC-01 nicho y actuadores detallados cargados'] = { ok: N.ready && N.texturas.faltan.length === 0 && N.texturas.enlazadas >= 30 && a.gates.leaves.every(i => i.parts.det) && it?.lf.id === 'M1-O-E', texturas_compartidas: N.texturas.enlazadas, hojas_con_piezas: a.gates.leaves.filter(i => i.parts.det).length, hoja_del_nicho: it?.lf.id };
  const origSet = a.gates.setLeaf.bind(a.gates); let forz = 0;
  a.gates.setLeaf = (i, t) => origSet(i, i === it ? forz : t);             // la simulación no mueve esta hoja durante la prueba
  const hoja = t => { forz = t; origSet(it, t); };
  hoja(0);
  for (const [lab, dt] of [['60', 1 / 60], ['20', 1 / 20], ['144', 1 / 144]]) {
    spawn(-0.9, 15.6, -22.6, Math.PI); const lg = [];
    const f = walkTo(-0.9, -19.6, dt, 10, lg);
    const bajo = lg.filter(([x, y, z]) => y < 15.58 || (z > -20.5 && y < 15.97)).length;
    const v = walkTo(-0.9, -22.6, dt, 10);
    R['NIC-02 galería → paso → peldaño → nicho y regreso @' + lab] = { ok: Math.abs(f.y - 16.0) < 0.03 && Math.abs(f.z + 19.6) < 0.3 && bajo === 0 && Math.abs(v.y - 15.6) < 0.03 && v.z < -22.3, dentro: f, regreso: v, bajo_piso: bajo };
  }
  spawn(-4.5, 16.0, -16.9, Math.PI / 2); const mam = walkTo(-8.0, -16.9, 1 / 60, 3);
  spawn(-2.5, 16.0, -18.5, -Math.PI / 2); const zap = walkTo(1.0, -18.5, 1 / 60, 3);
  spawn(-1.6, 16.0, -14.7, 0); const gab = walkTo(1.5, -14.7, 1 / 60, 3);
  spawn(-4.7, 16.0, -14.9, 0); const grp = walkTo(-4.7, -11.0, 1 / 60, 3);
  R['NIC-03 mamparo, zapata, gabinete y grupo bloquean'] = { ok: mam.x > -6.09 + 0.2 && zap.x < -1.108 - 0.2 && gab.x < -0.78 - 0.2 && grp.z < -13.45 - 0.2, mamparo: mam, zapata: zap, gabinete: gab, grupo: grp };
  // bajo el barril (hoja cerrada): se camina a lo largo del eje y la cabeza no lo atraviesa al saltar
  const ax = (s, A = it.pin) => { const dx = A[0] - it.B[0], dz = A[1] - it.B[1], d = Math.hypot(dx, dz); return [it.B[0] + dx / d * s, it.B[1] + dz / d * s]; };
  const [u1x, u1z] = ax(1.2), [u4x, u4z] = ax(4.6);
  spawn(u1x, 16.0, u1z, 0); const bajoB = walkTo(u4x, u4z, 1 / 60, 8);
  const once = new Set(), inpJ = { ...inp, pressed: k => once.delete(k) };
  const [j3x, j3z] = ax(3.0); spawn(j3x, 16.0, j3z, 0); let yMax = P.pos.y; once.add('jump');
  for (let i = 0; i < 90; i++) { P.update(1 / 60, inpJ, true, false); yMax = Math.max(yMax, P.pos.y); }
  const fondo = it.yS - 0.37;
  R['NIC-04 bajo el barril: paso libre y salto sin atravesarlo'] = { ok: Math.hypot(bajoB.x - u4x, bajoB.z - u4z) < 0.35 && yMax + 1.8 <= fondo + 0.01 && Math.abs(P.pos.y - 16.02) < 0.03 && !P.inSolid(), recorrido: bajoB, cabeza_max: r3(yMax + 1.8), fondo_del_barril: r3(fondo) };
  // la hoja abre: barril, vástago, fuelle, horquilla y colisionador acompañan el giro
  const [c4x, c4z] = ax(4.0); hoja(1); const [o4x, o4z] = ax(4.0); const D = it.parts.det, cb = it.barrilCol;
  const hq = D.horquilla.position, ux = Math.cos(D.horquilla.rotation.y), uz = -Math.sin(D.horquilla.rotation.y);
  R['NIC-05 el actuador y su colisionador siguen a la hoja'] = { ok: Math.abs(cb.yaw - D.barril.rotation.y) < 1e-9 && CW.contains(cb, o4x, o4z) && !CW.contains(cb, c4x, c4z) && Math.hypot(hq.x + ux * 0.18 - it.pin[0], hq.z + uz * 0.18 - it.pin[1]) < 1e-6 && D.vastago.scale.x > 0.5,
    giro: r3(D.barril.rotation.y), vastago_visible: r3(D.vastago.scale.x) };
  hoja(0); a.gates.setLeaf = origSet;
  spawn(-3.6, 16.0, -17.3, 0); const gm = P.groundSolid?.tag; spawn(-1.0, 16.0, -13.0, 0); const gc = P.groundSolid?.tag;
  R['NIC-06 pasos: rejilla metálica bajo el barril y concreto en el resto'] = { ok: /rejilla/.test(gm || '') && !/rejilla|metal/.test(gc || ''), rejilla: gm, piso: gc };
  pc4.set(false); pe3.set(false);
  spawn(-2.6, 15.6, -23.3, -Math.PI / 2); look(-Math.PI / 2, 0); await wait(600);
  R['PC4-01 entrada de PC-4 oculta: su puerta no ofrece «E»'] = { ok: pc4.bloqueada === true && !/puerta/.test(prompt()) && a.doorTarget !== pc4, aviso: prompt() };
  // ---------------------------------------------------------------- texturas en la GPU bajo demanda (render/residencia.js)
  const Rz = a.residencia, ntex = () => a.renderer.r.info.memory.textures;
  spawn(0, 19.5, -150, 0); await wait(800);
  const lejos = { entorno: Rz.activo('entorno'), nicho: Rz.activo('nicho'), texturas_gpu: ntex() };
  spawn(-2.2, 16.0, -18.6, 2.9); for (let i = 0; i < 80 && !(Rz.activo('nicho') && Rz.pendientes('nicho') === 0 && N.env); i++) await wait(50);
  const cerca = { nicho: Rz.activo('nicho'), pendientes: Rz.pendientes('nicho'), sonda: !!N.env, texturas_gpu: ntex() };
  spawn(0, 19.5, -150, 0); await wait(800);
  const otraVez = { nicho: Rz.activo('nicho'), texturas_gpu: ntex() };
  R['GPU-01 nicho y entorno en la GPU sólo cerca (se suben completos y se liberan al alejarse)'] = { ok: !lejos.entorno && !lejos.nicho && cerca.nicho && cerca.pendientes === 0 && cerca.sonda && cerca.texturas_gpu > lejos.texturas_gpu && !otraVez.nicho && otraVez.texturas_gpu < cerca.texturas_gpu && !a.renderer.r.getContext().isContextLost(), lejos, cerca, lejos_otra_vez: otraVez };
  R['Rescates durante la prueba'] = { ok: P.stats.rescues === 0, rescates: P.stats.rescues };
  return R;
})()`);
const errs = b.logs.filter(l => /error|excep/i.test(l));
await b.close();
let pass = 0, fail = 0;
for (const [k, v] of Object.entries(res)) { (v.ok ? pass++ : fail++); console.log((v.ok ? 'PASS ' : 'FAIL ') + k + (v.ok ? '' : '  ' + JSON.stringify(v))); }
console.log(`\n${pass} PASS · ${fail} FAIL · errores de consola: ${errs.length}`);
if (out) fs.writeFileSync(out, JSON.stringify({ fecha: new Date().toISOString(), pass, fail, errores_consola: errs, resultados: res }, null, 1));
process.exit(fail ? 1 : 0);
