// Captura las vistas de vistas_errores.mjs en un HTML del juego (V1 o V2) para comparar antes/después.
// Uso: node pruebas/comparar.mjs <ruta del HTML> <carpeta de salida> <prefijo> [vista ...]
import path from 'node:path';
import url from 'node:url';
import fs from 'node:fs';
import { launch } from './cdp.mjs';
import { PRELUDE, VISTAS } from './vistas_errores.mjs';

const [html, outDir, prefix = 'v', ...only] = process.argv.slice(2);
if (!html || !outDir) { console.log('Uso: node pruebas/comparar.mjs <HTML> <salida> <prefijo> [vistas]'); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });
const b = await launch({ width: 1600, height: 900, headless: process.env.ML_HEADED !== '1', port: 9343 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 240000);
await b.eval('window.__mira.testMode = true');
await b.eval(PRELUDE);
await b.sleep(1500);
for (const [name, js] of Object.entries(VISTAS)) {
  if (only.length && !only.includes(name)) continue;
  await b.eval(js);
  await b.sleep(2600);
  await b.shot(path.join(outDir, `${prefix}_${name}.jpg`));
  console.log('captura: ' + name);
}
const errors = b.logs.filter(l => /error|excepción/i.test(l));
console.log('mensajes de consola: ' + b.logs.length + (errors.length ? '\n' + errors.slice(0, 20).join('\n') : ''));
await b.close();
