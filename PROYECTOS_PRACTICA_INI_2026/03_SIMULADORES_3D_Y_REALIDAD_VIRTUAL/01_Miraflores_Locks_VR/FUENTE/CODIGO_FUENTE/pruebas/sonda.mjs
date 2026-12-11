// v1.5 · Herramienta de desarrollo: evalúa una expresión JS dentro del juego cargado e imprime el resultado (JSON).
// Uso: node pruebas/sonda.mjs <HTML> <archivo.js | expresión>
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
const [html, spec] = process.argv.slice(2);
const code = fs.existsSync(spec) ? fs.readFileSync(spec, 'utf8') : spec;
const b = await launch({ width: 1280, height: 720, headless: true, port: 9351 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true');
const r = await b.eval(`(async () => { try { const out = await (${code}); return JSON.stringify(out); } catch (e) { return 'ERROR ' + e.message + ' ' + e.stack; } })()`);
console.log(r);
await b.close();
