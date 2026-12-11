// v1.6 fases · Pruebas del TÚNEL PE-3 (réplica del Tour 360) dentro del juego real:
//  - entrar caminando por la puerta de PE-3 sin teletransporte (misma posición) y volver al vestíbulo;
//  - recorrer la galería de punta a punta (20/60/144 FPS) sin paredes invisibles ni hundirse; las rejas de los extremos detienen;
//  - entrar a la sala eléctrica, la sala celeste, la sala de máquinas H, la bahía, la cámara del cilindro (peldaño de la puerta
//    baja) y bajar/subir la escalera del foso (20/60/144 FPS);
//  - colisiones: muros, equipos, barandas de los nichos y reja; pisar la rejilla de un nicho (pasos metálicos);
//  - cámaras de 1.ª y 3.ª persona dentro de los recintos; sin rescates ni errores de consola.
// Uso: node pruebas/prueba_pe3_replica.mjs <HTML> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, out] = process.argv.slice(2);
const b = await launch({ width: 1280, height: 720, headless: true, port: 9367 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true');
const res = await b.eval(`(async () => {
  const a = window.__mira, P = a.player, V = P.pos.constructor, E = a.exploracion, FL = 15.6;
  const R = {}, r3 = v => +(+v).toFixed(3), wait = ms => new Promise(r => setTimeout(r, ms));
  a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showPause(false); a.setCam('fp');
  const keys = new Set(), inp = { mouse: () => [0, 0], takeWheel: () => 0, pressed: () => false, down: k => keys.has(k) };
  const step = (dt, n) => { for (let i = 0; i < n; i++) P.update(dt, inp, true, false); };
  const walkTo = (x, z, dt, tmax, log) => {
    keys.clear(); keys.add('forward'); let t = 0;
    for (; t < tmax; t += dt) { const dx = x - P.pos.x, dz = z - P.pos.z; if (Math.hypot(dx, dz) < 0.2) break; P.yaw = Math.atan2(-dx, -dz); P.update(dt, inp, true, false); if (log) log.push([P.pos.x, P.pos.y, P.pos.z]); }
    keys.clear(); step(dt, 5);
    return { x: r3(P.pos.x), y: r3(P.pos.y), z: r3(P.pos.z), t: r3(t) };
  };
  const spawn = (x, y, z, yaw = 0) => { P.spawn(new V(x, y, z), yaw, 0); P.vel.set(0, 0, 0); step(1 / 60, 10); };
  const llega = (f, x, z, tol = 0.35) => Math.hypot(f.x - x, f.z - z) < tol;
  const resc0 = P.stats.rescues;
  // ---------------------------------------------------------------- entrada por la puerta de PE-3 (mundo -> túnel)
  const pe3 = a.puertasMundo.find(p => p.nombre === 'PE-3');
  R['PE3-00 túnel cargado (réplica) y entorno viejo retirado'] = { ok: E.ready && E.scene.name.includes('PE-3') && !!E.root.getObjectByName('PE3_replica_arquitectura') && !E.root.getObjectByName('puerta_portal_marco') && E.puertas.some(p => p.nombre === 'Puerta_PE3'), escena: E.scene.name, puertas: E.puertas.map(p => p.nombre) };
  pe3.set(true); spawn(49.6, FL, -38.4, -Math.PI / 2);
  let antes = null;
  for (let i = 0; i < 400 && !E.inside; i++) { P.yaw = Math.atan2(-(52.3 - P.pos.x), -(-38.4 - P.pos.z)); keys.add('forward'); P.update(1 / 60, inp, true, false); keys.clear(); antes = P.pos.clone(); if (i % 8 === 0) await wait(16); }
  await wait(900);
  R['PE3-01 entrar sin teletransporte (misma posición, otra escena)'] = { ok: E.inside && a.renderer.scene === E.scene && P.col === E.col && P.pos.x > 51.3 && P.pos.x < 52.9 && Math.abs(P.pos.z + 38.4) < 0.5 && Math.abs(P.pos.y - FL) < 0.03, pos: P.pos.toArray().map(r3) };
  const mp = a.minimap.playerPos();
  R['PE3-02 minimapa sigue la posición real dentro del túnel'] = { ok: Math.abs(mp.x - P.pos.x) < 1e-6 && Math.abs(mp.z - P.pos.z) < 1e-6, minimapa: [r3(mp.x), r3(mp.z)] };
  // ---------------------------------------------------------------- galería de punta a punta (tres frecuencias)
  for (const [lab, dt] of [['60', 1 / 60], ['20', 1 / 20], ['144', 1 / 144]]) {
    spawn(51.85, FL, -38.4, Math.PI); const lg = [];
    const pts = [[51.85, -30.0], [51.85, -22.0], [51.85, -12.0]]; const fs = pts.map(([x, z]) => walkTo(x, z, dt, 30, lg));
    const sur = walkTo(51.85, -4.0, dt, 10, lg);
    const norte = (walkTo(51.85, -40.0, dt, 60, lg), walkTo(51.85, -54.0, dt, 20, lg));
    const bajo = lg.filter(s => s[1] < FL - 0.02 || s[1] > FL + 0.05).length;
    R['PE3-03 galería de punta a punta @' + lab] = { ok: fs.every((f, i) => llega(f, ...pts[i])) && sur.z < -8.2 && sur.z > -9.0 && norte.z > -49.8 && norte.z < -49.0 && bajo === 0, tramos: fs, reja_sur: sur, reja_norte: norte, fuera_de_nivel: bajo };
  }
  // muros de la galería (tramo liso de M) y equipos
  spawn(51.85, FL, -24.6, 0); const mE = walkTo(55.0, -24.6, 1 / 60, 3); const mO = (walkTo(51.85, -24.6, 1 / 60, 3), walkTo(48.0, -24.6, 1 / 60, 3));
  R['PE3-04 muros de la galería'] = { ok: mE.x <= 52.85 - 0.25 && mO.x >= 50.85 + 0.25, este: mE, oeste: mO };
  // ---------------------------------------------------------------- salas laterales
  spawn(51.85, FL, -38.0, -Math.PI / 2); const se = [walkTo(53.4, -37.95, 1 / 60, 6), walkTo(56.2, -37.85, 1 / 60, 8)];
  spawn(51.85, FL, -27.26, -Math.PI / 2); const sc = [walkTo(53.0, -27.26, 1 / 60, 6), walkTo(54.2, -27.15, 1 / 60, 6), walkTo(56.3, -26.9, 1 / 60, 8)];
  spawn(51.85, FL, -27.5, Math.PI / 2); const sh = [walkTo(49.6, -27.6, 1 / 60, 6), walkTo(46.4, -27.75, 1 / 60, 10)];
  R['PE3-05 salas eléctrica, celeste y de máquinas H accesibles'] = { ok: llega(se[1], 56.2, -37.85) && llega(sc[2], 56.3, -26.9) && llega(sh[1], 46.4, -27.75) && [se, sc, sh].flat().every(f => Math.abs(f.y - FL) < 0.03), electrica: se[1], celeste: sc[2], maquinas: sh[1] };
  spawn(48.0, FL, -27.6, 0); const un = walkTo(48.0, -30.5, 1 / 60, 3);
  spawn(55.0, FL, -37.6, 0); const az = walkTo(55.0, -40.5, 1 / 60, 3);
  R['PE3-06 equipos sólidos (unidad hidráulica, unidad azul)'] = { ok: un.z > -28.5 + 0.2 && az.z > -38.3 + 0.2, unidad_H: un, unidad_azul: az };
  // ---------------------------------------------------------------- bahía, puerta baja con peldaño, cámara del cilindro y foso
  for (const [lab, dt] of [['60', 1 / 60], ['20', 1 / 20], ['144', 1 / 144]]) {
    spawn(51.85, FL, -17.9, Math.PI / 2); const lg = [];
    const r1 = walkTo(49.3, -18.6, dt, 8, lg), r2 = walkTo(48.7, -19.32, dt, 6, lg), r3_ = walkTo(47.3, -19.32, dt, 6, lg), r4 = walkTo(47.0, -21.1, dt, 6, lg);
    const ab = walkTo(46.95, -23.6, dt, 8, lg), fondo = ab.y;
    const sube = walkTo(46.95, -21.0, dt, 8, lg), sal = (walkTo(47.3, -19.32, dt, 6, lg), walkTo(49.3, -18.6, dt, 8, lg));
    const hund = lg.filter(s => s[1] < FL - 1.1 - 0.03).length;
    R['PE3-07 bahía → puerta baja → cámara del cilindro → foso y regreso @' + lab] = { ok: llega(r3_, 47.3, -19.32) && Math.abs(r3_.y - FL) < 0.03 && Math.abs(fondo - (FL - 1.1)) < 0.04 && Math.abs(sube.y - FL) < 0.03 && llega(sal, 49.3, -18.6) && hund === 0,
      camara: r3_, fondo_foso: ab, arriba: sube, salida: sal, bajo_el_piso: hund };
  }
  spawn(47.0, FL, -20.2, Math.PI / 2); const mun = walkTo(44.0, -19.8, 1 / 60, 3);
  R['PE3-08 el muñón del cilindro bloquea'] = { ok: mun.x > 46.5 + 0.2, final: mun };
  // ---------------------------------------------------------------- nichos: rejilla pisable (metal), bastidor y baranda del foso
  spawn(52.5, FL, -30.9, -Math.PI / 2); const nr = walkTo(53.6, -30.9, 1 / 60, 3); const tag = P.groundSolid?.tag;
  const nb = walkTo(56.5, -30.9, 1 / 60, 3);
  R['PE3-09 nicho: rejilla pisable y el bastidor/baranda impiden caer al foso'] = { ok: Math.abs(nr.y - FL) < 0.03 && /rejilla/.test(tag || '') && nb.x < 54.7 && nb.y >= FL - 0.03 && E.sobreMetal(P.pos), rejilla: nr, piso: tag, hasta: nb };
  // ---------------------------------------------------------------- cámaras dentro de los recintos
  const recs = Object.values(E.recintos), inRoom = c => recs.some(([x0, x1, y0, y1, z0, z1]) => c.x > x0 + 0.02 && c.x < x1 - 0.02 && c.y > y0 + 0.02 && c.y < y1 - 0.02 && c.z > z0 + 0.02 && c.z < z1 - 0.02);
  const cams = [];
  for (const [x, y, z, yaw, pitch] of [[51.85, FL, -30, 0, -0.1], [51.85, FL, -30, Math.PI / 2, -0.1], [55.0, FL, -37.8, 0.5, -0.2], [47.0, FL, -27.7, -1.2, -0.2], [49.4, FL, -17.8, 1.4, 0.1], [43.5, FL, -18.0, 2.5, -0.2], [45.2, FL - 1.1, -22.8, 0.3, 0.2]]) {
    spawn(x, y, z, yaw); P.yaw = yaw; P.pitch = pitch;
    for (const mode of ['tp', 'fp']) { P.setMode(mode); P.camDist = P.tpDist; for (let i = 0; i < 90; i++) P.update(1 / 60, inp, true, true); const c = a.camera.position; cams.push({ mode, ok: inRoom(c), cam: [r3(c.x), r3(c.y), r3(c.z)] }); }
  }
  P.setMode('fp');
  R['PE3-10 cámaras de 1.ª y 3.ª persona dentro de los recintos'] = { ok: cams.every(c => c.ok), detalle: cams.filter(c => !c.ok) };
  // ---------------------------------------------------------------- salida: de vuelta al vestíbulo por la misma puerta
  spawn(51.6, FL, -38.4, Math.PI / 2);
  for (let i = 0; i < 300 && E.inside; i++) { P.yaw = Math.PI / 2; keys.add('forward'); P.update(1 / 60, inp, true, false); keys.clear(); if (i % 8 === 0) await wait(16); }
  await wait(900);
  R['PE3-11 salir al vestíbulo por la puerta (misma posición, escena del mundo)'] = { ok: !E.inside && a.renderer.scene === a.scene && P.col === a.col && P.pos.x < 50.6 && P.pos.x > 48.6 && Math.abs(P.pos.y - FL) < 0.03, pos: P.pos.toArray().map(r3) };
  const sube = walkTo(49.5, -46.5, 1 / 60, 20);
  R['PE3-12 de vuelta en el mundo se sube por la escalera de PE-3'] = { ok: Math.abs(sube.y - 19.5) < 0.12, final: sube };
  R['PE3-13 sin rescates'] = { ok: P.stats.rescues === resc0, rescates: P.stats.rescues - resc0 };
  return R;
})()`);
const errs = b.logs.filter(l => /error|excep/i.test(l));
await b.close();
let pass = 0, fail = 0;
for (const [k, v] of Object.entries(res)) { (v.ok ? pass++ : fail++); console.log((v.ok ? 'PASS ' : 'FAIL ') + k + (v.ok ? '' : '  ' + JSON.stringify(v))); }
console.log(`\n${pass} PASS · ${fail} FAIL · errores de consola: ${errs.length}`);
if (errs.length) console.log(errs.slice(0, 5).join('\n'));
if (out) fs.writeFileSync(out, JSON.stringify({ fecha: new Date().toISOString(), pass, fail, errores_consola: errs, resultados: res }, null, 1));
process.exit(fail || errs.length ? 1 : 0);
