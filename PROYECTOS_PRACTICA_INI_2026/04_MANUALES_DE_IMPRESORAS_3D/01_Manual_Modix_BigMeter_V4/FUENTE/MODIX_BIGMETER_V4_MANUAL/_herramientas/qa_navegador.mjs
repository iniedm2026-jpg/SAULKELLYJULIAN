// Control de calidad en navegador real (Edge o Chrome sin interfaz, perfil temporal vacío).
// Recorre todas las rutas del manual, registra errores de consola, excepciones, recursos que no cargan,
// imágenes rotas y vistas con error, y toma capturas a varios anchos.
// Uso: node qa_navegador.mjs [--capturas <dir>] [--anchos 1440,1024,768,390] [--anchos-rutas 1440,1024,768,390] [--solo-capturas] [--rutas "#/,#/guias"] [--capturas-rutas "#/,..."]
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, existsSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { tmpdir } from 'node:os';

const AQUI = dirname(fileURLToPath(import.meta.url));
const INDEX = join(AQUI, '..', '02_Manual_Interactivo', 'index.html');
const arg = (n, d) => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : d; };
const CAPT = arg('--capturas', join(AQUI, '..', '07_Control_de_Calidad', 'capturas'));
const ANCHOS = arg('--anchos', '1440,1024,768,390').split(',').map(Number);
const SOLO = process.argv.includes('--solo-capturas');
const ANCHOS_RUTAS = arg('--anchos-rutas', '1440,1024,768,390').split(',').map(Number);
const NAV = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe'].find(existsSync);
const PERFIL = join(tmpdir(), 'mdx_qa_perfil_' + Date.now());
const PUERTO = 9455;
const br = spawn(NAV, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-sync', '--mute-audio', `--remote-debugging-port=${PUERTO}`, `--user-data-dir=${PERFIL}`, '--window-size=1440,900', 'about:blank'], { stdio: 'ignore' });
const dormir = (ms) => new Promise((r) => setTimeout(r, ms));
let lista = null;
for (let i = 0; i < 40 && !lista; i++) { await dormir(250); try { lista = await (await fetch(`http://127.0.0.1:${PUERTO}/json/list`)).json(); } catch { /* aún no */ } }
const pag = lista.find((p) => p.type === 'page');
const ws = new WebSocket(pag.webSocketDebuggerUrl);
await new Promise((ok, mal) => { ws.onopen = ok; ws.onerror = mal; });
let id = 0; const pend = new Map(); let errores = [];
ws.onmessage = (m) => {
  const d = JSON.parse(m.data);
  if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); return; }
  if (d.method === 'Runtime.exceptionThrown') errores.push('EXCEPCIÓN: ' + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).split('\n').slice(0, 2).join(' '));
  else if (d.method === 'Runtime.consoleAPICalled' && (d.params.type === 'error' || d.params.type === 'warning')) errores.push('CONSOLA ' + d.params.type + ': ' + d.params.args.map((a) => a.value ?? a.description ?? '').join(' ').slice(0, 300));
  else if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') errores.push('LOG: ' + d.params.entry.text + (d.params.entry.url ? ' ' + d.params.entry.url : ''));
};
const cdp = (method, params = {}) => new Promise((ok, mal) => { const n = ++id; pend.set(n, (d) => (d.error ? mal(new Error(method + ' ' + JSON.stringify(d.error))) : ok(d.result))); ws.send(JSON.stringify({ id: n, method, params })); });
const ev = async (expr) => { const r = await cdp('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
await cdp('Runtime.enable'); await cdp('Log.enable'); await cdp('Page.enable');
const ancho = async (w) => cdp('Emulation.setDeviceMetricsOverride', { width: w, height: w <= 420 ? 844 : w <= 800 ? 1024 : 900, deviceScaleFactor: 1, mobile: w <= 800 });
const BASE = pathToFileURL(INDEX).href;
await ancho(1440);
await cdp('Page.navigate', { url: BASE + '#/' }); await dormir(1500);
const cols = await ev(`({caps: MDX.caps.map(c=>c.id), guias: MDX.guias.map(g=>g.id), diags: MDX.diags.map(d=>d.id), gc: MDX.gcodes.map(g=>g.c)})`);
const RUTAS = arg('--rutas', null)?.split(',') || ['#/', '#/indice', ...cols.caps.map((c) => '#/cap/' + c), '#/guias', ...cols.guias.map((g) => '#/guia/' + g), '#/diagnostico', ...cols.diags.map((d) => '#/diagnostico/' + d),
  '#/comandos', ...cols.gc.map((c) => '#/comandos/' + c), '#/componentes', '#/materiales', '#/defectos', '#/calendario', '#/bitacora', '#/verificar', '#/videos', '#/fotos', '#/referencias', '#/herramientas-galeria', '#/descargas', '#/checklists',
  '#/marcadores', '#/historial', '#/acerca', '#/asistente?q=como%20cargo%20filamento%20en%20T1', '#/ruta-inexistente'];
const informe = [];
async function ir(h) {
  errores = [];
  await ev(`location.hash = ${JSON.stringify(h)}; 1`);
  await dormir(450);
  await ev(`new Promise(r => { const imgs = [...document.querySelectorAll('#main img')]; imgs.forEach(i => { i.loading = 'eager'; }); let n = 0; const chk = () => (imgs.every(i => i.complete) || ++n > 40) ? r(1) : setTimeout(chk, 100); chk(); })`);
  return ev(`(() => { const m = document.getElementById('main'); const rotas = [...m.querySelectorAll('img')].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'));
    const err = [...m.querySelectorAll('.callout.peligro')].filter(c => /No se pudo mostrar/.test(c.textContent)).map(c => c.textContent.trim().slice(0, 200));
    const nf = /Página no encontrada|no encontrad[oa]/.test((m.querySelector('h2')||{}).textContent || '');
    const ov = document.documentElement.scrollWidth > window.innerWidth + 1;
    const anchosMax = ov ? [...document.querySelectorAll('#main *')].filter(e => e.getBoundingClientRect().right > window.innerWidth + 1 && !e.closest('.tbl-wrap, pre, .gc-list, .chips, .hm-grid, .dwc')).slice(0, 4).map(e => e.tagName + '.' + (e.className||'').toString().slice(0,40)) : [];
    return { h1: (m.querySelector('h1')||{}).textContent || '', len: m.innerText.length, rotas, err, nf, desborde: ov, culpables: anchosMax, imgs: m.querySelectorAll('img').length }; })()`);
}
if (!SOLO) {
  for (const w of ANCHOS_RUTAS) {
    await ancho(w);
    for (const h of RUTAS) {
      const r = await ir(h);
      await dormir(50);
      const fila = { ancho: w, ruta: h, ...r, errores: [...new Set(errores)] };
      informe.push(fila);
      const mal = fila.errores.length || r.rotas.length || r.err.length || (r.nf && h !== '#/ruta-inexistente') || r.desborde || r.len < 200;
      if (mal) console.log(`[${w}] ${h} → len ${r.len}${r.rotas.length ? ' rotas:' + r.rotas.slice(0, 3).join(',') : ''}${r.err.length ? ' ERR:' + r.err[0] : ''}${r.desborde ? ' DESBORDE:' + r.culpables.join('|') : ''}${fila.errores.length ? ' ' + fila.errores.slice(0, 3).join(' || ') : ''}`);
    }
  }
  const malas = informe.filter((f) => f.errores.length || f.rotas.length || f.err.length || f.desborde);
  console.log(`Rutas probadas: ${RUTAS.length} × ${ANCHOS_RUTAS.length} anchos (${ANCHOS_RUTAS.join(', ')} px) = ${informe.length} cargas. Con problemas: ${malas.length}.`);
}
// Capturas
mkdirSync(CAPT, { recursive: true });
const CAPS = arg('--capturas-rutas', '#/,#/cap/mant-husillos,#/guia/cargar-t1,#/diagnostico/no-sale-filamento,#/comandos/M119,#/componentes,#/calendario,#/asistente?q=lubricar%20husillos,#/descargas').split(',');
for (const w of ANCHOS) {
  await ancho(w);
  for (const h of CAPS) {
    await ir(h); await ev('window.scrollTo(0,0); 1'); await dormir(300);
    const shot = await cdp('Page.captureScreenshot', { format: 'png' });
    const nom = `${w}px_${h.replace(/^#\/?/, '').replace(/\?.*/, '').replace(/[^\w-]+/g, '_') || 'inicio'}.png`;
    writeFileSync(join(CAPT, nom), Buffer.from(shot.data, 'base64'));
  }
}
if (!SOLO) writeFileSync(join(AQUI, 'salida', 'qa_navegador.json'), JSON.stringify(informe, null, 1), 'utf8');
console.log('Capturas en ' + CAPT);
ws.close(); br.kill();
await dormir(800);
try { rmSync(PERFIL, { recursive: true, force: true }); } catch { /* el navegador puede retener archivos un instante */ }
process.exit(0);
