// Abre el manual en Edge/Chrome sin interfaz (perfil temporal) y evalúa un script de prueba.
// Uso: node evaluar_en_navegador.mjs <script.js> [ruta-hash] [ancho] [script-tras-recarga.js]
// El script se evalúa como cuerpo de una función async; su valor de retorno se imprime como JSON.
import { spawn } from 'node:child_process';
import { readFileSync, existsSync, rmSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { tmpdir } from 'node:os';

const AQUI = dirname(fileURLToPath(import.meta.url));
const [, , archivo, ruta = '#/', anchoTxt = '1440'] = process.argv;
const ancho = +anchoTxt;
const NAV = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe'].find(existsSync);
const PERFIL = join(tmpdir(), 'mdx_eval_' + Date.now());
const br = spawn(NAV, ['--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions', '--remote-debugging-port=9466', `--user-data-dir=${PERFIL}`, 'about:blank'], { stdio: 'ignore' });
const dormir = (ms) => new Promise((r) => setTimeout(r, ms));
let lista = null;
for (let i = 0; i < 120 && !lista?.some?.((p) => p.type === 'page'); i++) { await dormir(250); try { lista = await (await fetch('http://127.0.0.1:9466/json/list')).json(); } catch { /* */ } }
if (!lista) { console.error('No se pudo iniciar el navegador sin interfaz (puerto 9466 ocupado?)'); process.exit(1); }
const ws = new WebSocket(lista.find((p) => p.type === 'page').webSocketDebuggerUrl);
await new Promise((ok) => { ws.onopen = ok; });
let id = 0; const pend = new Map(), errs = [];
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } else if (d.method === 'Runtime.exceptionThrown') errs.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text); else if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') errs.push(d.params.entry.text + ' ' + (d.params.entry.url || '')); };
const cdp = (method, params = {}) => new Promise((ok) => { const n = ++id; pend.set(n, ok); ws.send(JSON.stringify({ id: n, method, params })); });
await cdp('Runtime.enable'); await cdp('Log.enable'); await cdp('Page.enable');
await cdp('Emulation.setDeviceMetricsOverride', { width: ancho, height: 900, deviceScaleFactor: 1, mobile: ancho <= 800 });
await cdp('Page.navigate', { url: pathToFileURL(join(AQUI, '..', '02_Manual_Interactivo', 'index.html')).href + ruta });
await dormir(1500);
const cuerpo = readFileSync(archivo, 'utf8');
const r = await cdp('Runtime.evaluate', { expression: `(async () => { const dormir = ms => new Promise(r => setTimeout(r, ms)); ${cuerpo} })()`, awaitPromise: true, returnByValue: true });
if (r.result?.exceptionDetails) console.log('EXCEPCIÓN', r.result.exceptionDetails.exception?.description);
const val = r.result?.result?.value;
if (val && val.__captura) { const s = await cdp('Page.captureScreenshot', { format: 'png' }); writeFileSync(val.__captura, Buffer.from(s.result.data, 'base64')); delete val.__captura; }
console.log(JSON.stringify(val, null, 1));
const segundo = process.argv[5];
if (segundo) { // recarga la página y evalúa un segundo script (comprobación de persistencia)
  await cdp('Page.reload', {}); await dormir(1800);
  const r2 = await cdp('Runtime.evaluate', { expression: `(async () => { const dormir = ms => new Promise(r => setTimeout(r, ms)); ${readFileSync(segundo, 'utf8')} })()`, awaitPromise: true, returnByValue: true });
  console.log('TRAS RECARGA:', JSON.stringify(r2.result?.result?.value, null, 1));
}
if (errs.length) console.log('ERRORES:', errs);
ws.close(); br.kill(); await dormir(600); try { rmSync(PERFIL, { recursive: true, force: true }); } catch { /* */ }
process.exit(0);
