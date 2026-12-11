// V4.3 · Pruebas de sonido (AUD-01/02/03): sin canto de pájaro en el código, emisores ligados a eventos y posiciones,
// atenuación con la distancia (agua de una nivelación y locomotoras en movimiento, a tres distancias) y ausencia de
// saturación (pico del limitador < 1). Uso: node pruebas/prueba_audio.mjs <HTML> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
const [html, out] = process.argv.slice(2);
const src = fs.readFileSync(html, 'utf8');
const res = { 'AUD-01 sin pájaro en el código': { ok: !/bird\(|nextBird/.test(src), detalle: 'búsqueda de bird( / nextBird en el HTML construido' } };
const b = await launch({ width: 1280, height: 720, headless: true, port: 9353 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval(`(() => { const a = window.__mira; a.testMode = true; a.audio.start(); a.audio.ctx.resume(); a.ui.showMenu(false); a.state = 'play'; if (a.camMode !== 'aerial') a.setCam('aerial'); })()`);
await b.sleep(1500);
const pose = (p, l) => b.eval(`(() => { const a = window.__mira, T = a.orbit.target.constructor, p = ${JSON.stringify(p)}, l = ${JSON.stringify(l)}; const dx = p[0] - l[0], dy = p[1] - l[1], dz = p[2] - l[2], d = Math.hypot(dx, dy, dz); a.orbit.follow = null; a.orbit.set(new T(...l), d, Math.atan2(dx, dz), Math.asin(dy / d), true); })()`);
const meter = async (cat) => { let r = 0, pk = 0; for (let i = 0; i < 8; i++) { const v = await b.eval(`window.__mira.audio.rms('${cat}')`); r += v.rms / 8; pk = Math.max(pk, v.pico); await b.sleep(150); } return { rms: +r.toFixed(5), pico: +pk.toFixed(3) }; };
// agua: nivelación de la vía Este al inicio (alrededor de x = 25,9, z ≈ 0)
const st = await b.eval(`(() => { const a = window.__mira; return { flujoE: !!a.ops.lanes.E.flow, etapaE: a.director.lanes.E.cur?.stages[a.director.lanes.E.cur.i]?.label } })()`);
res.estado_inicial = st;
const agua = {};
for (const d of [25, 150, 600]) { await pose([25.9 + d, 18, 1], [25.9, 10, 0]); await b.sleep(900); agua[d + ' m'] = await meter('agua'); }
res['AUD-02 atenuación del agua (nivelación)'] = { ok: agua['25 m'].rms > agua['150 m'].rms && agua['150 m'].rms > agua['600 m'].rms, medidas: agua };
// locomotora en movimiento más cercana a la vía Oeste
const loco = await b.eval(`(() => { const a = window.__mira; let l = null; for (let i = 0; i < 60 * 600 && !l; i++) { a.ops.update(1/60); a.transit.update(1/60); if (i % 30 === 0) l = Object.values(a.director.lanes).flatMap(x => x.locos).find(l => Math.abs(l.speed) > 1.0); } return l ? [l.mesh.position.x, l.mesh.position.y, l.mesh.position.z, l.speed] : null; })()`);
if (loco) {
  const lm = {};
  for (const d of [12, 80, 400]) { await pose([loco[0] + d, loco[1] + 3, loco[2]], [loco[0], loco[1], loco[2]]); await b.sleep(900); lm[d + ' m'] = await meter('maquinaria'); }
  res['AUD-02 atenuación de una locomotora en movimiento'] = { ok: lm['12 m'].rms > lm['80 m'].rms && lm['80 m'].rms > lm['400 m'].rms, medidas: lm, velocidad: +loco[3].toFixed(2) };
} else res['AUD-02 atenuación de una locomotora en movimiento'] = { ok: null, nota: 'no había locomotoras en movimiento en ese momento' };
// saturación: pico a la salida del limitador en el punto más ruidoso
await pose([45, 26, 5], [25.9, 12, 0]); await b.sleep(800);
const m = await meter('master'); res['AUD-02 sin saturación (pico de salida)'] = { ok: m.pico < 0.99, medida: m };
res.estadisticas = await b.eval('window.__mira.audio.stats');
res.errores_consola = b.logs.filter(l => /error|excep/i.test(l)).slice(0, 5);
console.log(JSON.stringify(res, null, 1));
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
await b.close();
