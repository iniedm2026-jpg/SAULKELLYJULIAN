// PE-3 · FASE 01 · pruebas de física de la ESTRUCTURA en el visor caminable (mismo controlador del jugador y mismas
// colisiones del juego, sin integrar el modelo al juego). Uso: node pruebas/prueba_fase01_pe3.mjs <VISOR.html> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, out] = process.argv.slice(2);
const b = await launch({ width: 1280, height: 720, headless: true, port: 9393 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__visor && window.__visor.listo', 300000);
const res = await b.eval(`(async () => {
  const V = window.__visor, P = V.player, THREE = V.THREE, D = V.datos, pu = V.puertas[0];
  V.pausado = true;
  const R = {}, r3 = v => +(+v).toFixed(3), wait = ms => new Promise(r => setTimeout(r, ms));
  const keys = new Set(), once = new Set();
  const inp = { mouse: () => [0, 0], takeWheel: () => 0, pressed: k => once.delete(k), down: k => keys.has(k) };
  let log = null;
  const upd = dt => { P.update(dt, inp, true, false); if (log) log.push([P.pos.x, P.pos.y, P.pos.z]); };
  const step = (dt, n) => { for (let i = 0; i < n; i++) upd(dt); };
  const walkTo = (x, z, dt, tmax) => { keys.clear(); keys.add('forward'); let t = 0;
    for (; t < tmax; t += dt) { const dx = x - P.pos.x, dz = z - P.pos.z; if (Math.hypot(dx, dz) < 0.2) break; P.yaw = Math.atan2(-dx, -dz); upd(dt); for (const d of V.puertas) d.update(dt); }
    keys.clear(); step(dt, 5); return { x: r3(P.pos.x), y: r3(P.pos.y), z: r3(P.pos.z), t: r3(t) }; };
  const spawn = (x, y, z, yaw = 0) => { P.spawn(new THREE.Vector3(x, y, z), yaw, 0); P.vel.set(0, 0, 0); step(1 / 60, 10); };
  const res0 = P.stats.rescues;
  const RATES = [['60', 1 / 60], ['20', 1 / 20], ['144', 1 / 144]];
  // ---- 1) bajada existente de PE-3 (21 contrahuellas) y regreso a la superficie
  const TOP = 19.5, FL = 15.6, rise = 3.9 / 21, go = 5.2 / 21, zTop = -44.8, zBot = -39.6;
  const stepTop = z => { const k = Math.floor((z - zTop) / go); return k < 0 ? TOP : k >= 20 ? FL : Math.max(FL, TOP - (k + 1) * rise); };
  for (const [lab, dt] of RATES) {
    spawn(49.5, 19.56, -46.4, Math.PI); walkTo(49.5, zTop - 0.25, dt, 6); log = [];
    const abajo = walkTo(49.5, -39.2, dt, 15);                                   // ya en el vestíbulo
    const bajo = log.filter(([x, y, z]) => z > zTop + 0.33 && z < zBot - 0.33 && y < stepTop(z + 0.32) - 0.03).length; log = null;
    const arriba = walkTo(49.5, -45.6, dt, 15); const afuera = walkTo(49.5, -46.6, dt, 4);
    R['F1-ESC-01 bajar y subir la escalera de PE-3 @' + lab] = { ok: Math.abs(abajo.y - FL) < 0.03 && bajo === 0 && Math.abs(afuera.y - 19.5) < 0.1, abajo, pasos_bajo_huella: bajo, arriba: afuera };
  }
  // ---- 2) puerta metálica interactiva
  R['F1-PUE-01 la puerta empieza cerrada'] = { ok: pu.t === 0 && pu.objetivo === 0, t: pu.t };
  spawn(49.6, FL, -38.4, -Math.PI / 2); const blq = walkTo(53.0, -38.4, 1 / 60, 3);
  R['F1-PUE-02 cerrada bloquea el paso'] = { ok: blq.x < 50.71 - 0.03 - 0.3 && pu.t === 0, final: blq, hoja_en_x: 50.71 };   // la hoja cerrada está dentro del vano
  const cd = new THREE.Vector3(), alc = (x, y, z, yaw, pitch = 0) => { spawn(x, y, z, yaw); P.yaw = yaw; P.pitch = pitch; P.update(1 / 60, inp, true, true); V.camera.getWorldDirection(cd); return pu.alcance(P.pos, V.camera.position, cd); };
  const cerca = alc(49.4, FL, -38.4, -Math.PI / 2), lejos = alc(49.5, 16.6, -41.2, -1.2), espalda = alc(49.4, FL, -38.4, Math.PI / 2);
  R['F1-PUE-03 aviso «E» sólo cerca y mirando la puerta'] = { ok: cerca && !lejos && !espalda, cerca, en_la_escalera: lejos, de_espaldas: espalda };
  spawn(49.2, FL, -38.4, -Math.PI / 2);
  const msg0 = pu.alternar(P.pos, 100); const ts = []; for (let i = 0; i < 120 && pu.t < 1; i++) { pu.update(1 / 60); ts.push(pu.t); }
  const mono = ts.every((v, i) => !i || v >= ts[i - 1]), salto = Math.max(...ts.map((v, i) => i ? v - ts[i - 1] : 0));
  const rep = [pu.alternar(P.pos, 100.1), pu.alternar(P.pos, 100.2)]; const tras = pu.objetivo;
  R['F1-PUE-04 E abre con animación suave y no oscila al mantener E'] = { ok: !msg0 && pu.t === 1 && mono && salto < 0.03 && ts.length > 60 && tras === 1, cuadros: ts.length, salto_max: r3(salto), objetivo_tras_repetir: tras };
  const pas = walkTo(51.7, -38.4, 1 / 60, 4);
  R['F1-PUE-05 abierta deja pasar a la esclusa'] = { ok: Math.abs(pas.x - 51.7) < 0.3 && Math.abs(pas.y - FL) < 0.03, final: pas };
  spawn(51.1, FL, -38.6, Math.PI / 2); const msg = pu.alternar(P.pos, 200);
  R['F1-PUE-06 no se cierra con el jugador en el barrido de la hoja'] = { ok: !!msg && pu.objetivo === 1, mensaje: msg };
  // ---- 3) recorrido completo de ida y vuelta (sin paredes invisibles), a 3 frecuencias
  const R17 = 3.0 / 17, yL = FL - 9 * R17;
  const ida = [[51.7, -38.4], [53.5, -38.4], [59.5, -38.4], [62.45, -38.4], [63.9, -36.3], [63.9, -34.8], [63.9, -32.4], [63.9, -31.0], [61.6, -31.0], [59.6, -31.0], [59.6, -28.9], [59.5, -27.6], [59.5, -25.4], [63.5, -24.5], [66.0, -24.5], [74.4, -24.5], [76.6, -24.2], [75.85, -25.0], [75.85, -26.05], [77.6, -26.05], [78.45, -26.05], [78.45, -24.0]];
  const alturas = { 3: FL, 7: yL, 9: 12.6, 13: 12.6, 15: 12.6, 21: 13.8 };
  const stairL = (x, z) => { if (x > 62.95 + 0.33 && x < 64.85 - 0.33 && z > -34.35 + 0.33 && z < -32.03 - 0.33) return FL - (Math.floor((z + 34.35) / 0.29) + 1) * R17;
    if (z > -32.03 + 0.33 && z < -29.95 - 0.33 && x > 60.92 + 0.33 && x < 62.95 - 0.33) return yL - (Math.floor((62.95 - x) / 0.29) + 1) * R17; return null; };
  for (const [lab, dt] of RATES) {
    spawn(51.7, FL, -38.4, -Math.PI / 2); log = []; const llegadas = [];
    for (const [x, z] of ida) llegadas.push(walkTo(x, z, dt, 25));
    const bajoL = log.filter(([x, y, z]) => { const t = stairL(x, z + 0.32) ?? stairL(x, z); return t !== null && y < t - 0.06; }).length;
    const ok1 = llegadas.every((f, i) => Math.hypot(f.x - ida[i][0], f.z - ida[i][1]) < 0.35) && Object.entries(alturas).every(([i, y]) => Math.abs(llegadas[i].y - y) < 0.04);
    log = []; const vuelta = [...ida].reverse().slice(1); const reg = [];
    for (const [x, z] of vuelta) reg.push(walkTo(x, z, dt, 25));
    const ok2 = reg.every((f, i) => Math.hypot(f.x - vuelta[i][0], f.z - vuelta[i][1]) < 0.35) && Math.abs(reg[reg.length - 1].y - FL) < 0.03;
    const noIda = llegadas.map((f, i) => [i, ida[i], f]).filter(([i, w, f]) => Math.hypot(f.x - w[0], f.z - w[1]) >= 0.35), noVuelta = reg.map((f, i) => [i, vuelta[i], f]).filter(([i, w, f]) => Math.hypot(f.x - w[0], f.z - w[1]) >= 0.35);
    R['F1-REC-01 recorrido esclusa → galería → rótula → escalera en L → sala → bóveda → pozo → podio, ida y vuelta @' + lab] = { ok: ok1 && ok2 && bajoL === 0 && !P.inSolid(), ida_ok: ok1, vuelta_ok: ok2, pasos_bajo_huella_L: bajoL, alturas: Object.fromEntries(Object.keys(alturas).map(i => [i, llegadas[i].y])), no_alcanzados_ida: noIda.slice(0, 4), no_alcanzados_vuelta: noVuelta.slice(0, 4) };
    log = null;
  }
  // ---- 4) cambios de altura cortos (alcoba y gradas)
  for (const [lab, dt] of RATES) {
    spawn(62.45, FL, -39.5, 0); const al = walkTo(62.45, -43.0, dt, 6); const alv = walkTo(62.45, -39.5, dt, 6);
    spawn(59.5, 12.6, -25.4, Math.PI); const gr = walkTo(59.5, -21.4, dt, 6); const grv = walkTo(59.5, -25.4, dt, 6);
    R['F1-ESC-02 alcoba (+0,45 m) y gradas de la sala (+0,45 m), subir y bajar @' + lab] = { ok: Math.abs(al.y - 16.05) < 0.03 && Math.abs(alv.y - FL) < 0.03 && Math.abs(gr.y - 13.05) < 0.03 && Math.abs(grv.y - 12.6) < 0.03, alcoba: al, regreso: alv, plataforma_sala: gr, regreso_sala: grv };
  }
  // ---- 5) colisiones: muros, barandas, ventana interior, columnas, chaflanes
  const prueba = (lab, s, dest, cond) => { spawn(...s); const f = walkTo(dest[0], dest[1], 1 / 60, 4); return [lab, cond(f), f]; };
  const cs = [
    prueba('muro norte de la galería', [56.0, FL, -38.4, 0], [56.0, -42.0], f => f.z > -39.65 + 0.25),
    prueba('muro este de la rótula', [62.45, FL, -38.4, -Math.PI / 2], [67.0, -38.4], f => f.x < 64.85 - 0.25),
    prueba('ventana interior (antepecho)', [61.4, FL, -36.6, Math.PI], [61.4, -33.0], f => f.z < -35.65 - 0.25 && Math.abs(f.y - FL) < 0.03),
    prueba('baranda del descanso superior', [63.9, FL, -34.85, Math.PI / 2], [60.0, -34.85], f => f.x > 62.97 + 0.25 && Math.abs(f.y - FL) < 0.03),
    prueba('baranda del tramo oeste', [61.9, yL - 0.4, -31.0, 0], [61.9, -34.0], f => f.z > -32.05 + 0.25 && f.y > 12.9),
    prueba('columna de la sala', [55.5, 12.6, -26.85, -Math.PI / 2], [60.0, -26.85], f => f.x < 57.75 - 0.3 - 0.25),
    prueba('muro oeste de la sala', [56.0, 12.6, -25.4, Math.PI / 2], [51.0, -25.4], f => f.x > 54.15 + 0.25),
    prueba('muro sur de la bóveda', [70.0, 12.6, -24.5, Math.PI], [70.0, -21.0], f => f.z < -23.1 - 0.25),
    prueba('baranda del podio del pozo', [78.5, 13.8, -24.0, Math.PI / 2], [75.5, -24.0], f => f.x > 77.89 + 0.25 && Math.abs(f.y - 13.8) < 0.03),
    prueba('chaflán noreste de la rótula', [63.3, FL, -39.9, 0], [65.5, -42.5], f => f.x - f.z < 105.4 - 0.3),   // hipotenusa x − z = 105,4
  ];
  R['F1-COL-01 muros, barandas, ventana, columnas y chaflanes bloquean'] = { ok: cs.every(c => c[1]), detalle: cs.map(c => ({ caso: c[0], ok: c[1], final: c[2] })) };
  // ---- 6) salto bajo los techos más bajos (esclusa 2,35 m; vestíbulo 2,6 m; bajo las vigas 2,6 m)
  const saltos = [];
  for (const [lab, x, y, z, techo] of [['esclusa', 51.7, FL, -38.4, 17.95], ['vestíbulo', 49.6, FL, -38.4, 18.2], ['bajo viga de la galería', 54.65, FL, -38.4, 18.2]]) {
    spawn(x, y, z, 0); let ym = P.pos.y; once.add('jump'); for (let i = 0; i < 90; i++) { upd(1 / 60); ym = Math.max(ym, P.pos.y); }
    saltos.push({ lab, cabeza: r3(ym + 1.8), techo, ok: ym + 1.8 <= techo + 0.01 && Math.abs(P.pos.y - y) < 0.03 });
  }
  R['F1-TEC-01 la cabeza no atraviesa los techos al saltar'] = { ok: saltos.every(s => s.ok), detalle: saltos };
  // ---- 7) barrido: desde el centro de cada recinto, 8 direcciones × 1,5 s: nunca dentro de un sólido ni bajo el piso
  const barr = [];
  for (const [n, [x0, x1, y0, y1, z0, z1]] of Object.entries(D.recintos)) {
    if (n === 'Escalera_PE3') continue;
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    for (let k = 0; k < 8; k++) {
      spawn(cx, y0, cz, 0); const g0 = P.pos.y; const a = k * Math.PI / 4; let peor = 0, dentro = 0;
      keys.add('forward'); P.yaw = a; for (let i = 0; i < 90; i++) { upd(1 / 60); peor = Math.min(peor, P.pos.y - y0); if (P.inSolid()) dentro++; } keys.clear();
      barr.push({ n, k, peor: r3(peor), dentro, ok: peor > -0.03 && dentro === 0 && P.pos.y < y1 });
    }
  }
  R['F1-BAR-01 barrido en 8 direcciones por recinto: sin atascos ni caídas bajo el piso'] = { ok: barr.every(b => b.ok), casos: barr.length, fallas: barr.filter(b => !b.ok).slice(0, 8) };
  // ---- 8) cámaras de 1.ª y 3.ª persona dentro de los recintos
  const techoEn = (n, y1, z) => { const bv = (D.bovedas || {})[n]; if (!bv) return y1; const dz = z - bv.zc; return Math.abs(dz) < bv.r ? bv.yc + Math.sqrt(bv.r * bv.r - dz * dz) : y1; };   // bóveda de cañón
  const enRecinto = c => Object.entries(D.recintos).some(([n, [x0, x1, y0, y1, z0, z1]]) => c.x > x0 + 0.02 && c.x < x1 - 0.02 && c.y > y0 + 0.02 && c.y < Math.min(techoEn(n, y1, c.z), 25) - 0.02 && c.z > z0 + 0.02 && c.z < z1 - 0.02);
  const cams = [];
  for (const [x, y, z, yaw, pitch] of [[56.0, FL, -38.4, 0, -0.1], [56.0, FL, -38.4, Math.PI / 2, -0.1], [62.45, FL, -38.4, Math.PI, 0.2], [59.5, 12.6, -25.4, 0.7, -0.2], [70.0, 12.6, -24.5, Math.PI / 2, -0.3], [77.0, 12.6, -24.0, -1.0, 0.3], [51.7, FL, -38.4, Math.PI / 2, -0.1]]) {
    spawn(x, y, z, yaw); P.yaw = yaw; P.pitch = pitch;
    for (const mode of ['tp', 'fp']) { P.setMode(mode); P.camDist = P.tpDist; for (let i = 0; i < 90; i++) P.update(1 / 60, inp, true, true); const c = V.camera.position; cams.push({ mode, ok: enRecinto(c), cam: [r3(c.x), r3(c.y), r3(c.z)] }); }
  }
  P.setMode('fp');
  R['F1-CAM-01 cámaras dentro de los recintos'] = { ok: cams.every(c => c.ok), detalle: cams };
  R['F1-RES-01 sin rescates durante la prueba'] = { ok: P.stats.rescues === res0, rescates: P.stats.rescues - res0 };
  pu.set(false); V.pausado = false;
  return R;
})()`);
const errs = b.logs.filter(l => /error|excep/i.test(l));
await b.close();
let pass = 0, fail = 0;
for (const [k, v] of Object.entries(res)) { (v.ok ? pass++ : fail++); console.log((v.ok ? 'PASS ' : 'FAIL ') + k + (v.ok ? '' : '  ' + JSON.stringify(v).slice(0, 900))); }
console.log(`\n${pass} PASS · ${fail} FAIL · errores de consola: ${errs.length}`);
if (out) fs.writeFileSync(out, JSON.stringify({ fecha: new Date().toISOString(), pass, fail, errores_consola: errs, resultados: res }, null, 1));
process.exit(fail ? 1 : 0);
