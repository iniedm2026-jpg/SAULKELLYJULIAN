// V4.3 · Pruebas físicas del personaje (PHY-01..04, TOWER-01/02, GATE-03). Se ejecutan dentro del juego cargado, llamando
// directamente al controlador del jugador con una entrada simulada y pasos de tiempo fijos (sin depender del reloj):
// muros, edificios, relieve empinado, escaleras de la caseta, pasaje en arco, rampita y pasarela de una compuerta, y
// comparación a 20 y a 144 FPS. Uso: node pruebas/prueba_fisica.mjs <HTML> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, out] = process.argv.slice(2);
const b = await launch({ width: 1280, height: 720, headless: true, port: 9351 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true');
const res = await b.eval(`(() => {
  const a = window.__mira, P = a.player, V = P.pos.constructor, T = a.terrainAt || null;
  a.state = 'play'; a.paused = false; a.ui.showMenu(false);
  const keys = new Set();
  const inp = { mouse: () => [0, 0], takeWheel: () => 0, pressed: k => false, down: k => keys.has(k) };
  const step = (dt, n) => { for (let i = 0; i < n; i++) P.update(dt, inp, true, false); };
  // camina hacia un punto (gira el personaje) hasta llegar o agotar el tiempo
  const walkTo = (x, z, dt, tmax, run = false) => {
    keys.clear(); keys.add('forward'); if (run) keys.add('run');
    for (let t = 0; t < tmax; t += dt) {
      const dx = x - P.pos.x, dz = z - P.pos.z; if (Math.hypot(dx, dz) < 0.25) break;
      P.yaw = Math.atan2(-dx, -dz); P.update(dt, inp, true, false);
    }
    keys.clear(); step(dt, 5);
    return { x: +P.pos.x.toFixed(2), y: +P.pos.y.toFixed(2), z: +P.pos.z.toFixed(2) };
  };
  const spawn = (x, y, z, yaw = 0) => { P.spawn(new V(x, y, z), yaw, 0); step(1 / 60, 10); };
  const R = {};
  for (const [lab, dt] of [['60', 1 / 60], ['20', 1 / 20], ['144', 1 / 144]]) {
    // PHY-01 muro: fachada oeste de la caseta (x = −5,5) en z = 11 (v1.5: caseta 10 m al norte; sin puertas): avanzar 4 s hacia el este
    spawn(-8.5, 19.5, 11);
    const w = walkTo(5, 11, dt, 4, true);
    R['PHY-01 caseta ' + lab] = { ok: w.x < -5.5 - 0.25, final: w };
    // PHY-01 edificio: Centro de Visitantes (fachada oeste del bloque de piedra, x ≈ 70 tras el traslado)
    spawn(60, 19.6, -30);
    const v = walkTo(110, -30, dt, 6, true);
    R['PHY-01 CVM ' + lab] = { ok: v.x < 70.5, final: v };
  }
  // PHY-02 loma: buscar el talud más empinado cerca del jugador y caminar cuesta arriba
  {
    const ter = (x, z) => a.terrainH(x, z);
    let best = null;
    for (let x = -600; x < 600; x += 7) for (let z = -900; z < 700; z += 7) {
      const gx = ter(x + 1, z) - ter(x - 1, z), gz = ter(x, z + 1) - ter(x, z - 1), g = Math.hypot(gx, gz) / 2;
      if (ter(x, z) < 3 || Math.abs(x) < 80 || Math.hypot(x - 170, z + 490) < 160 || g > 1.9) continue;   // fuera de muros, represa y cortes verticales
      if ([[0, 0], [12, 0], [-12, 0], [0, 12], [0, -12]].some(([dx, dz]) => a.water.levelAt(x + dx, z + dz) > ter(x + dx, z + dz) - 1.5)) continue;   // V5.0: ladera seca (las orillas son más nítidas con la malla de 3 m; caer al agua rescata al personaje)
      if (!best || g > best.g) best = { x, z, g, gx: gx / 2, gz: gz / 2 };
    }
    const u = [-best.gx / best.g, -best.gz / best.g];        // cuesta abajo
    const sx = best.x + u[0] * 6, sz = best.z + u[1] * 6;
    spawn(sx, ter(sx, sz) + 0.5, sz);
    const y0 = P.pos.y;
    const h = walkTo(best.x - u[0] * 12, best.z - u[1] * 12, 1 / 60, 8, true);
    const below = Math.min(...[0, 1, 2].map(() => P.pos.y - ter(P.pos.x, P.pos.z)));
    R['PHY-02 talud'] = { ok: below > -0.05 && (h.y - y0) < 3.5, pendiente_grados: +(Math.atan(best.g) * 180 / Math.PI).toFixed(1), subio_m: +(h.y - y0).toFixed(2), bajo_suelo_m: +below.toFixed(2), en: [best.x, best.z] };
    // caída y recuperación: soltar al personaje 40 m sobre el suelo
    spawn(sx, ter(sx, sz) + 0.5, sz); P.pos.y += 40; P.vel.set(0, 0, 0); step(1 / 60, 240);
    R['PHY-02 caída'] = { ok: Math.abs(P.pos.y - ter(P.pos.x, P.pos.z)) < 0.2 && P.onGround, y: +P.pos.y.toFixed(2) };
  }
  // TOWER-02 escalera azul (extremo sur): pie → descanso de esquina → tramo A → descanso volado → tramo B → balcón
  {
    const DZ = -10;   // v1.5: caseta 10 m al norte
    spawn(-4.95, 19.5, 39.5 + DZ);
    const pts = [[-4.95, 35.3], [-4.95, 34.6], [-3.6, 34.55], [-0.65, 34.55], [-0.65, 35.45], [-4.2, 35.45], [-4.95, 35.45], [-4.95, 34.55], [-3, 34.5]].map(([x, z]) => [x, z + DZ]);
    const tr = []; for (const [x, z] of pts) tr.push(walkTo(x, z, 1 / 60, 8));
    R['TOWER-02 subir escalera sur'] = { ok: Math.abs(P.pos.y - 28.45) < 0.15, final: tr[tr.length - 1], recorrido: tr };
    const back = [[-4.95, 34.55], [-4.95, 35.45], [-4.2, 35.45], [-0.65, 35.45], [-0.65, 34.55], [-3.6, 34.55], [-4.95, 34.6], [-4.95, 35.3], [-4.95, 39.5]].map(([x, z]) => [x, z + DZ]);
    const tb = []; for (const [x, z] of back) tb.push(walkTo(x, z, 1 / 60, 8));
    R['TOWER-02 bajar escalera sur'] = { ok: Math.abs(P.pos.y - 19.5) < 0.15 && Math.abs(P.pos.z - 39.5 - DZ) < 0.4, final: tb[tb.length - 1] };
    // escalera norte (simétrica)
    spawn(-4.95, 19.5, -5.5 + DZ);
    const ptsN = pts.map(([x, z]) => [x, 34 + 2 * DZ - z]); const tn = []; for (const [x, z] of ptsN) tn.push(walkTo(x, z, 1 / 60, 8));
    R['TOWER-02 subir escalera norte'] = { ok: Math.abs(P.pos.y - 28.45) < 0.15, final: tn[tn.length - 1] };
    // por el balcón hasta la fachada este
    walkTo(-4.95, -0.5 + DZ, 1 / 60, 6); walkTo(6.0, -0.5 + DZ, 1 / 60, 12); const bal = walkTo(6.0, 20 + DZ, 1 / 60, 16); R['TOWER-02 balcón'] = { ok: Math.abs(bal.y - 28.45) < 0.1 && Math.abs(bal.z - 20 - DZ) < 0.4, final: bal };
  }
  // TOWER-01 acceso: entrar por la puerta en arco de la fachada este (z = 34 − 0,42·34 = 19,72) hasta el pasaje y salir por la otra
  {
    spawn(9, 19.5, 9.72, Math.PI / 2);   // v1.5: caseta 10 m al norte
    const e1 = walkTo(0, 9.72, 1 / 60, 6), e2 = walkTo(0, 4.28, 1 / 60, 6), e3 = walkTo(-9, 4.28, 1 / 60, 6);
    R['TOWER-01 cruzar arcos'] = { ok: e1.x < 0.4 && e3.x < -8.5, pasos: [e1, e2, e3] };
  }
  // GATE-03 rampita y pasarela: hoja M1 de la vía Este sobre el muro central (cerrada)
  {
    a.ops.setState('E', { sets: { M: 0 } });
    const it = a.gates.leaves.find(l => l.lf.id === 'M1-E-O'), g = it.g; g.updateMatrixWorld(true);
    const W = (x, zl) => { const p = new V(x, it.lf.top - it.lf.sill + 0.5, zl); g.localToWorld(p); return [p.x, p.z]; };
    const zc = (1.0668 - 1.2 + 1.0668 - 0.1) / 2;
    const s0 = W(0.6, zc), r0 = W(3.0, zc), w0 = W(9, zc), w1 = W(17, zc);
    spawn(s0[0] - 1.2, 19.5, s0[1]);
    const t1 = walkTo(s0[0], s0[1], 1 / 60, 4), t2 = walkTo(r0[0], r0[1], 1 / 60, 5), t3 = walkTo(w0[0], w0[1], 1 / 60, 6), t4 = walkTo(w1[0], w1[1], 1 / 60, 8);
    const deck = it.lf.top + 0.35;
    R['GATE-03 rampita y pasarela'] = { ok: Math.abs(t4.y - deck) < 0.12 && Math.abs(t3.y - deck) < 0.12, pasos: [t1, t2, t3, t4], pasarela_y: +deck.toFixed(2) };
    // baranda: intentar salir lateralmente de la pasarela
    const side = W(9, zc + 2.5); const t5 = walkTo(side[0], side[1], 1 / 60, 3);
    R['GATE-03 baranda bloquea'] = { ok: Math.abs(t5.y - deck) < 0.12, final: t5 };
  }
  R.estadisticas = P.stats;
  return R;
})()`);
const errs = b.logs.filter(l => /error|excep/i.test(l));
res.errores_consola = errs.slice(0, 5);
console.log(JSON.stringify(res, null, 1));
const fails = Object.entries(res).filter(([k, v]) => v && v.ok === false).map(([k]) => k);
console.log(fails.length ? 'FALLAN: ' + fails.join(', ') : 'TODAS LAS PRUEBAS FÍSICAS PASAN');
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
await b.close();
