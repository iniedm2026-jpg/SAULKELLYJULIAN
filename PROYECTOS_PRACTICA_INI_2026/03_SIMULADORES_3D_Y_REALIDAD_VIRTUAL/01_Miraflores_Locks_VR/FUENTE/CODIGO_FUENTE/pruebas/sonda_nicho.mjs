// v1.6 · sonda de desarrollo del nicho PC-4: estado de carga, texturas compartidas, actuador y capturas desde varias vistas.
// Uso: node pruebas/sonda_nicho.mjs <HTML> <carpeta_capturas>
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, dir] = process.argv.slice(2);
fs.mkdirSync(dir, { recursive: true });
const b = await launch({ width: 1600, height: 900, headless: true, port: 9363 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval(`window.__errs = []; const ce = console.error; console.error = (...x) => { window.__errs.push(x.map(String).join(' ')); ce(...x); }; addEventListener('error', e => window.__errs.push(String(e.message)));`);
await b.eval('window.__mira.testMode = true');
const info = await b.eval(`(async () => {
  const a = window.__mira, P = a.player, V = P.pos.constructor, N = a.nicho;
  a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showPause(false); a.setCam('fp');
  const it = a.gates.leaves.find(i => i.barrilCol);
  window.__it = it;
  return { ready: N.ready, texturas: N.texturas, hoja: it?.lf.id, B: it?.B, yS: it?.yS, LB: it?.LB, t: it?.t,
    hojas: a.gates.leaves.length, conDet: a.gates.leaves.filter(i => i.parts.det).length, LBs: [...new Set(a.gates.leaves.map(i => +i.LB.toFixed(3)))] };
})()`);
console.log(JSON.stringify(info));
const vistas = [
  ['01_galeria_hacia_paso', -0.5, 15.6, -23.2, Math.PI, -0.05],
  ['02_peldano_hacia_barril', -0.9, 15.8, -20.85, 2.6, 0.12],
  ['03_bajo_barril_hacia_mamparo', -2.6, 16.0, -17.6, Math.PI / 2 + 0.15, 0.22],
  ['04_hacia_grupo_y_gabinete', -2.2, 16.0, -18.6, 2.9, -0.15],
  ['05_desde_fondo_hacia_zapata', -3.4, 16.0, -13.4, -0.55, 0.05],
  ['06_mamparo_detalle', -4.6, 16.0, -16.9, Math.PI / 2, 0.25],
];
const shoot = async (nombre, x, y, z, yaw, pitch, abierta = null, tp = false) => {
  await b.eval(`(async () => {
    const a = window.__mira, P = a.player, V = P.pos.constructor, it = window.__it;
    if (${abierta === null ? 'false' : 'true'}) { if (!window.__orig) { window.__orig = a.gates.setLeaf.bind(a.gates); a.gates.setLeaf = (i, t) => window.__orig(i, i === it ? ${abierta ? 1 : 0} : t); } a.gates.setLeaf(it, ${abierta ? 1 : 0}); }
    a.setCam('${tp ? 'tp' : 'fp'}');
    P.spawn(new V(${x}, ${y}, ${z}), ${yaw}, 0); P.vel.set(0, 0, 0); P.yaw = ${yaw}; P.pitch = ${pitch};
    await new Promise(r => setTimeout(r, 2500));
  })()`);
  await b.shot(path.join(dir, `nicho_juego_${nombre}.jpg`));
};
for (const v of vistas) await shoot(...v);
await shoot('07_bajo_barril_hoja_abierta', -2.6, 16.0, -17.6, Math.PI / 2 + 0.15, 0.22, true);
await shoot('08_tercera_persona', -1.6, 16.0, -19.5, 2.4, 0.05, null, true);
const fin = await b.eval(`(() => { const a = window.__mira, P = a.player, it = window.__it; return { pos: P.pos.toArray().map(v => +v.toFixed(3)), expo: +a.expoAdapt.toFixed(3), indoor: +a.indoorK.toFixed(2), errores: window.__errs.slice(0, 10), fps: a.fps ?? null, barril: it.parts.det.barril.position.toArray().map(v => +v.toFixed(3)), yaw: +it.parts.det.barril.rotation.y.toFixed(3), col: [it.barrilCol.px, it.barrilCol.pz, +it.barrilCol.yaw.toFixed(3)] }; })()`);
console.log(JSON.stringify(fin));
await b.close();
