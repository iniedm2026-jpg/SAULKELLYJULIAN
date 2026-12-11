// V4.3 · Herramienta de desarrollo: carga el juego una vez y captura poses de cámara arbitrarias.
// Uso: node pruebas/explorar.mjs <HTML> <carpeta> <archivo.json | JSON en línea>
// Cada vista: { "id": "nombre", "pos": [x,y,z], "look": [x,y,z], "fov": 55, "pre": "código JS opcional", "espera": ms }
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
import { PRELUDE } from './vistas_errores.mjs';

const [html, outDir, spec] = process.argv.slice(2);
const views = JSON.parse(fs.existsSync(spec) ? fs.readFileSync(spec, 'utf8') : spec);
fs.mkdirSync(outDir, { recursive: true });
const W = +(process.env.ML_W || 1600), H = +(process.env.ML_H || 900);
const b = await launch({ width: W, height: H, headless: true, port: 9347 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true'); await b.eval(PRELUDE); await b.sleep(1200);
for (const v of views) {
  if (v.pre) await b.eval(v.pre);
  if (v.pos) await b.eval(`(() => { const a = window.__mira; a.camera.fov = ${v.fov || 55}; a.camera.updateProjectionMatrix(); __pose(${JSON.stringify(v.pos)}, ${JSON.stringify(v.look)}); })()`);
  await b.sleep(v.espera ?? 1800);
  await b.shot(path.join(outDir, `${v.id}.jpg`)); console.log('captura: ' + v.id);
}
for (const l of b.logs) if (/^\[log\]/.test(l)) console.log(l);
const errs = b.logs.filter(l => /error|excep/i.test(l));
console.log('errores de consola:', errs.length, errs.slice(0, 6).join('\n'));
await b.close();
