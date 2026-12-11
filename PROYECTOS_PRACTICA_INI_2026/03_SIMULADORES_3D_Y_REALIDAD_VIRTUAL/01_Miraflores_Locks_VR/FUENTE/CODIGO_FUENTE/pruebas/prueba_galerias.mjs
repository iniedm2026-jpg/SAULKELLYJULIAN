// v1.5 · Recorrido del jugador por los accesos PE-3 y PC-4 con la física real del juego (entrada simulada y pasos de tiempo
// fijos, como prueba_fisica.mjs): acercarse a la caseta, bajar la escalera, cruzar el vestíbulo y la puerta, recorrer la
// galería hasta las puertas cerradas de ambos extremos, chocar con las paredes y la maquinaria de un nicho, saltar bajo el
// techo, comprobar las cámaras (1.ª y 3.ª persona) y volver a subir a la superficie. A 20, 60 y 144 FPS.
// v1.6: las puertas de los vestíbulos son las metálicas interactivas (cerradas al inicio): la prueba las abre antes de
// cruzar y las vuelve a cerrar al final. PE-3 ya no tiene galería (su puerta lleva a la esclusa del entorno de exploración,
// que cubre prueba_v16.mjs), así que en PE-3 sólo se recorren la caseta, la escalera, el vestíbulo y el vano. En PC-4 el
// extremo sur de la galería ya no termina en una puerta de malla: un paso con peldaño lleva al nicho PC-4 (ACC-08).
// Las cotas se leen de src/world/galerias.js (TUNNELS y GAL), de modo que la prueba sigue a la geometría.
// Uso: node pruebas/prueba_galerias.mjs <HTML> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, out] = process.argv.slice(2);
const here = path.dirname(url.fileURLToPath(import.meta.url));
const src = fs.readFileSync(path.join(here, '..', 'src', 'world', 'galerias.js'), 'utf8');
const lit = (name) => { const k = `export const ${name} = `, i = src.indexOf(k), m = /;\r?\n/.exec(src.slice(i)); return src.slice(i + k.length, i + m.index); };   // LF o CRLF
const TUNNELS = Function(`return (${lit('TUNNELS')})`)().map(({ id, sx0, sx1, zTop, zBot, vest, doorZ, cx, cz, bays, portal, nicho, oculto }) => ({ id, sx0, sx1, zTop, zBot, vest, doorZ, cx, cz, bays, portal: !!portal, nicho: !!nicho, oculto: !!oculto }));
const GAL = Function(`return (${lit('GAL')})`)();

const b = await launch({ width: 1280, height: 720, headless: true, port: 9357 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true');
const res = await b.eval(`((TUNNELS, GAL) => {
  const a = window.__mira, P = a.player, V = P.pos.constructor, cam = a.camera;
  a.state = 'play'; a.paused = false; a.ui.showMenu(false);
  const keys = new Set(), once = new Set();
  const inp = { mouse: () => [0, 0], takeWheel: () => 0, pressed: k => once.delete(k), down: k => keys.has(k) };
  const { floor: FL, ceil: CE, top: TOP } = GAL;
  const r2 = v => +v.toFixed(3);
  let log = null;     // muestras de cada paso (y, x, z) para verificar «nunca bajo el piso» y «nunca dentro de un peldaño»
  const upd = (dt, own = false) => { P.update(dt, inp, true, own); if (log) log.push([P.pos.x, P.pos.y, P.pos.z, P.vel.y]); };
  const step = (dt, n) => { for (let i = 0; i < n; i++) upd(dt); };
  const walkTo = (x, z, dt, tmax) => {
    keys.clear(); keys.add('forward'); let t = 0;
    for (; t < tmax; t += dt) { const dx = x - P.pos.x, dz = z - P.pos.z; if (Math.hypot(dx, dz) < 0.2) break; P.yaw = Math.atan2(-dx, -dz); upd(dt); }
    keys.clear(); step(dt, 5);
    return { x: r2(P.pos.x), y: r2(P.pos.y), z: r2(P.pos.z), t: r2(t) };
  };
  const spawn = (x, y, z, yaw = 0) => { P.spawn(new V(x, y, z), yaw, 0); step(1 / 60, 10); };
  const R = {};
  const rescues0 = P.stats.rescues;
  for (const T of TUNNELS) {
    const sc = (T.sx0 + T.sx1) / 2, gx = (T.cx[0] + T.cx[1]) / 2, dzc = (T.doorZ[0] + T.doorZ[1]) / 2, ds = T.cx[0] >= T.vest[1] ? 1 : -1;
    const L = T.zBot - T.zTop, rise = (TOP - FL) / 21, go = L / 21;
    const stepTop = z => { const k = Math.floor((z - T.zTop) / go); return k < 0 ? TOP : k >= 21 ? FL : Math.max(FL, TOP - (k + 1) * rise); };
    if (T.oculto) {                                       // v1.6 fase 1: entrada jugable oculta (tapa sobre el hueco)
      for (const [lab, dt] of [['60', 1 / 60], ['20', 1 / 20], ['144', 1 / 144]]) {
        spawn(sc, TOP, T.zTop - 4, 0); const zm = (T.zTop + T.zBot) / 2;
        const sobre = walkTo(sc, zm, dt, 8);
        R[T.id + ' @' + lab + ' FPS · OCULTA-01 tapa sobre la escalera: se camina encima y no se baja'] = { ok: sobre.y > TOP + 0.05 && sobre.y < TOP + 0.2 && Math.abs(sobre.z - zm) < 0.4 && !P.inSolid(), final: sobre };
      }
      continue;
    }
    for (const [lab, dt] of [['60', 1 / 60], ['20', 1 / 20], ['144', 1 / 144]]) {
      const id = T.id + ' @' + lab + ' FPS';
      const resc = P.stats.rescues;
      // 1) acercarse por la superficie (losa de la caseta) hasta el borde de la escalera
      spawn(sc, TOP, T.zTop - 4, 0);
      const top = walkTo(sc, T.zTop - 0.25, dt, 6);
      R[id + ' · ACC-01 llegar a la caseta'] = { ok: Math.abs(top.y - TOP) < 0.1 && Math.abs(top.z - (T.zTop - 0.25)) < 0.3, final: top };
      // 2) bajar la escalera hasta el vestíbulo, registrando cada paso
      log = [];
      const bot = walkTo(sc, T.zBot + 0.8, dt, 15);
      const insideStep = log.filter(([x, y, z]) => z > T.zTop + 0.33 && z < T.zBot - 0.33 && y < stepTop(z + 0.32) - 0.03).length;   // pie bajo la huella que pisa
      const upMoves = log.filter((s, i) => i && s[1] > log[i - 1][1] + 0.01).length;
      R[id + ' · ACC-02 bajar escalera'] = { ok: Math.abs(bot.y - FL) < 0.03 && insideStep === 0 && upMoves === 0 && bot.t < 14, final: bot, pasos_bajo_huella: insideStep, subidas_espurias: upMoves, muestras: log.length };
      // 3) cruzar el vestíbulo y la puerta (abierta) hasta el centro de la galería (o de la esclusa de PE-3)
      const pu = a.puertasMundo.find(p => p.nombre === T.id); pu.set(true);
      walkTo(sc, dzc, dt, 4); const door = walkTo(gx, dzc, dt, 6);
      R[id + ' · ACC-03 puerta a la galería'] = { ok: Math.abs(door.x - gx) < 0.35 && Math.abs(door.y - FL) < 0.03, final: door };
      if (T.portal) {
        walkTo(sc, dzc, dt, 6); walkTo(sc, T.zBot + 0.4, dt, 4); pu.set(false);
        log = [];
        const up = walkTo(sc, T.zTop - 1.5, dt, 15); const out2 = walkTo(sc, T.zTop - 4, dt, 4);
        R[id + ' · ACC-09 subir a la superficie'] = { ok: Math.abs(up.y - TOP) < 0.1 && Math.abs(out2.y - TOP) < 0.1 && out2.z < T.zTop - 3.5, en_lo_alto: up, afuera: out2 };
        R[id + ' · ACC-10 sin rescates'] = { ok: P.stats.rescues === resc && !P.inSolid(), rescates: P.stats.rescues - resc };
        log = null; continue;
      }
      // 4) recorrer la galería hacia el norte hasta la puerta de malla cerrada (debe detenerse antes de ella)
      log = [];
      const north = walkTo(gx, T.cz[0] - 3, dt, 60);
      const under = log.filter(s => s[1] < FL - 0.02).length, offAxis = log.filter(s => s[0] < T.cx[0] + 0.25 || s[0] > T.cx[1] - 0.25).length;
      R[id + ' · ACC-04 galería al norte (puerta cerrada)'] = { ok: north.z > T.cz[0] + 0.3 && north.z < T.cz[0] + 1.0 && under === 0 && offAxis === 0, final: north, bajo_piso: under, fuera_del_pasillo: offAxis };
      // 5) las paredes bloquean (tramo entre nichos, ambos lados)
      const zw = T.cz[0] + 9.3;
      walkTo(gx, zw, dt, 30);
      const wE = walkTo(T.cx[1] + 3, zw, dt, 3), wW = (walkTo(gx, zw, dt, 3), walkTo(T.cx[0] - 3, zw, dt, 3));
      R[id + ' · ACC-05 paredes'] = { ok: wE.x <= T.cx[1] - 0.3 && wW.x >= T.cx[0] + 0.3, este: wE, oeste: wW };
      // 6) nicho con maquinaria: entra al nicho pero no atraviesa la maqueta
      const side = T.bays.w ? 'w' : 'e', bx = T.bays[side], zb = T.cz[0] + 4 + 1.8;
      walkTo(gx, zb, dt, 6); const nb = walkTo(side === 'w' ? bx[0] - 2 : bx[1] + 2, zb, dt, 4);
      const xm = (bx[0] + bx[1]) / 2 + (side === 'w' ? -0.2 : 0.2);
      R[id + ' · ACC-06 nicho (maqueta sólida)'] = { ok: side === 'w' ? nb.x > xm + 0.7 : nb.x < xm - 0.7, final: nb, maqueta_x: r2(xm) };
      // 7) salto bajo el techo de 2,6 m: la cabeza no lo atraviesa
      walkTo(gx, zw, dt, 6); let yMax = P.pos.y; once.add('jump');
      for (let i = 0; i < Math.round(1.5 / dt); i++) { upd(dt); yMax = Math.max(yMax, P.pos.y); }
      R[id + ' · ACC-07 salto bajo el techo'] = { ok: yMax + 1.8 <= CE + 0.01 && Math.abs(P.pos.y - FL) < 0.03, cabeza_max: r2(yMax + 1.8), techo: CE };
      // 8) hacia el sur: puerta de malla cerrada (v1.5) o, en PC-4 (v1.6), paso y peldaño de 0,2 m al nicho PC-4
      if (!T.nicho) {
        const south = walkTo(gx, T.cz[1] + 3, dt, 80);
        R[id + ' · ACC-08 galería al sur (puerta cerrada)'] = { ok: south.z < T.cz[1] - 0.3 && south.z > T.cz[1] - 1.0 && Math.abs(south.y - FL) < 0.03, final: south };
        walkTo(gx, dzc, dt, 30);
      } else {
        walkTo(-0.9, T.cz[1] - 1.2, dt, 80); log = [];
        const nic = walkTo(-0.9, -19.0, dt, 10);
        const bajo = log.filter(([x, y, z]) => y < 15.58 || (z > -20.6 && y < 15.98)).length;
        const paso = log.filter(([x, y, z]) => z > -21.45 && z < -21.05).map(s => s[1]), pel = log.filter(([x, y, z]) => z > -20.95 && z < -20.75).map(s => s[1]);
        R[id + ' · ACC-08 galería al sur → paso y peldaño al nicho PC-4'] = { ok: Math.abs(nic.y - 16.0) < 0.03 && Math.abs(nic.z + 19.0) < 0.3 && bajo === 0 && paso.every(y => Math.abs(y - 15.6) < 0.03) && pel.some(y => Math.abs(y - 15.8) < 0.03), final: nic, bajo_piso: bajo, y_paso: [...new Set(paso.map(r2))], y_peldano: [...new Set(pel.map(r2))] };
        walkTo(-0.9, T.cz[1] - 0.8, dt, 10); walkTo(gx, T.cz[1] - 1.5, dt, 6); walkTo(gx, dzc, dt, 30);
      }
      // 9) volver a la puerta, subir la escalera y salir a la superficie
      walkTo(sc, dzc, dt, 6); walkTo(sc, T.zBot + 0.4, dt, 4); pu.set(false);
      log = [];
      const up = walkTo(sc, T.zTop - 1.5, dt, 15); const out2 = walkTo(sc, T.zTop - 4, dt, 4);
      const downMoves = log.filter((s, i) => i && s[2] < T.zBot - 0.3 && s[1] < log[i - 1][1] - 0.05 && s[3] <= 0 && P.onGround).length;
      R[id + ' · ACC-09 subir a la superficie'] = { ok: Math.abs(up.y - TOP) < 0.1 && Math.abs(out2.y - TOP) < 0.1 && out2.z < T.zTop - 3.5, en_lo_alto: up, afuera: out2 };
      R[id + ' · ACC-10 sin rescates'] = { ok: P.stats.rescues === resc && !P.inSolid(), rescates: P.stats.rescues - resc };
      log = null;
    }
    // cámaras: tercera persona en la escalera, el vestíbulo y la galería (mirando a lo largo y contra la pared) y primera persona
    const camChecks = [];
    // la cámara debe quedar en un hueco real: galería (bajo su techo), vestíbulo (bajo su techo), vano de la puerta o
    // hueco de la escalera (abierto hasta la superficie); con 0,1 m de margen respecto de paredes, piso y techo
    const m = 0.1, inBox = (c, x0, x1, y0, y1, z0, z1) => c.x > x0 + m && c.x < x1 - m && c.y > y0 + m && c.y < y1 - m && c.z > z0 + m && c.z < z1 - m;
    const inVoid = c => inBox(c, T.cx[0], T.cx[1], FL, T.portal ? FL + 2.2 : CE, T.cz[0], T.cz[1]) || inBox(c, T.vest[0], T.vest[1], FL, CE, T.vest[2], T.vest[3])
      || inBox(c, T.sx0, T.sx1, FL, TOP + 6, T.zTop - 8, T.zBot + 0.05) || (c.y > TOP + 0.3 && c.z < T.zTop + 0.05)
      || (T.nicho && (inBox(c, -6.09, -0.15, 16.0, 18.9, -21.0, -12.0) || inBox(c, -1.4, -0.4, 15.6, 17.8, -21.6, -20.9)));   // v1.6: nicho PC-4 y su paso
    const probe = (lab, x, y, z, yaw, pitch) => {
      spawn(x, y, z, yaw); P.yaw = yaw; P.pitch = pitch;
      const yFeet = P.pos.y;
      for (const mode of ['tp', 'fp']) {
        P.setMode(mode); P.camDist = P.tpDist;
        for (let i = 0; i < 90; i++) P.update(1 / 60, inp, true, true);
        const c = cam.position;
        camChecks.push({ lab: lab + ' ' + mode, ok: inVoid(c) && Math.abs(yFeet - y) < 0.05, pies: r2(yFeet), cam: [r2(c.x), r2(c.y), r2(c.z)] });
      }
      P.setMode('fp');
    };
    if (!T.portal) {
      probe('galería, a lo largo', gx, FL, T.cz[0] + 30, 0, -0.15);
      probe('galería, contra la pared', gx, FL, T.cz[0] + 30, -Math.PI / 2 * ds, -0.1);
      probe('galería, mirando arriba', gx, FL, T.cz[0] + 30, 0, -1.2);
      probe('galería, mirando al piso', gx, FL, T.cz[0] + 30, Math.PI, 1.2);
    }
    if (T.nicho) {
      probe('nicho PC-4, hacia el barril', -1.2, 16.0, -19.8, 2.6, -0.2);
      probe('nicho PC-4, bajo el barril', -2.6, 16.0, -17.5, Math.PI / 2, -0.3);
      probe('nicho PC-4, contra el mamparo', -5.5, 16.0, -14.0, Math.PI / 2, -0.1);
      probe('nicho PC-4, desde el fondo', -2.5, 16.0, -13.3, 0, -0.1);
    }
    probe('vestíbulo, de espaldas a la escalera', (T.vest[0] + T.vest[1]) / 2, FL, T.vest[3] - 0.6, Math.PI, -0.1);
    probe('vestíbulo, hacia la puerta', (T.vest[0] + T.vest[1]) / 2, FL, (T.doorZ[0] + T.doorZ[1]) / 2, -Math.PI / 2 * ds, -0.1);
    probe('escalera a media altura', (T.sx0 + T.sx1) / 2, stepTop((T.zTop + T.zBot) / 2), (T.zTop + T.zBot) / 2, Math.PI, -0.1);
    R[T.id + ' · ACC-11 cámaras dentro del recinto'] = { ok: camChecks.every(c => c.ok), detalle: camChecks };
  }
  R['Total de rescates durante la prueba'] = { ok: P.stats.rescues === rescues0, rescates: P.stats.rescues - rescues0 };
  return R;
})(${JSON.stringify(TUNNELS)}, ${JSON.stringify(GAL)})`);
const errs = b.logs.filter(l => /error|excep/i.test(l));
await b.close();
let pass = 0, fail = 0;
for (const [k, v] of Object.entries(res)) { (v.ok ? pass++ : fail++); console.log((v.ok ? 'PASS ' : 'FAIL ') + k + (v.ok ? '' : '  ' + JSON.stringify(v))); }
console.log(`\n${pass} PASS · ${fail} FAIL · errores de consola: ${errs.length}`);
if (out) fs.writeFileSync(out, JSON.stringify({ fecha: new Date().toISOString(), pass, fail, errores_consola: errs, resultados: res }, null, 1));
process.exit(fail ? 1 : 0);
