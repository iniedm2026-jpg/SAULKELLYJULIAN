// Captura vistas con nombre (de vistas_errores.mjs y vistas_v3.mjs) en un HTML del juego.
// Uso: node pruebas/capturar_vistas.mjs <HTML> <carpeta> <prefijo> [vista ...]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
import { PRELUDE, VISTAS } from './vistas_errores.mjs';
import { VISTAS_V3 } from './vistas_v3.mjs';
import { VISTAS_V42 } from './vistas_v42.mjs';
const [html, outDir, prefix = 'v', ...only] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const ALL = { ...VISTAS, ...VISTAS_V3, ...VISTAS_V42 };
const b = await launch({ width: 1600, height: 900, headless: true, port: 9346 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true'); await b.eval(PRELUDE); await b.sleep(1500);
for (const name of (only.length ? only : Object.keys(VISTAS_V3))) {
  await b.eval(ALL[name]); await b.sleep(2600);
  await b.shot(path.join(outDir, `${prefix}_${name}.jpg`)); console.log('captura: ' + name);
}
console.log('consola:', b.logs.filter(l => !/^\[info\] Carga/.test(l)).slice(0, 10).join('\n') || 'sin mensajes');
await b.close();
