/* =====================================================================
   Control de calidad del manual en Chrome sin interfaz (protocolo CDP).
   Uso:  node qc_navegador.js [--capturas] [--rutas=r1,r2]
   Otro navegador Chromium (p. ej. Edge): FL4_NAVEGADOR=<ruta a msedge.exe> FL4_QC_SALIDA=qc_edge.json
   - Recorre todas las rutas, registra errores de JavaScript, mensajes
     de consola, recursos que no cargan y errores de renderizado.
   - Con --capturas guarda capturas a 1920, 1440, 1024, 768 y 390 px en
     07_Control_de_Calidad/capturas/.
   No usa perfiles del navegador del usuario: crea uno temporal y lo borra.
   ===================================================================== */
'use strict';
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const ROOT = path.resolve(__dirname, '..');
const APP = path.join(ROOT, '02_Manual_Interactivo', 'index.html');
const OUT = path.join(ROOT, '07_Control_de_Calidad');
const CHROME = process.env.FL4_NAVEGADOR || 'C:/Program Files/Google/Chrome/Application/chrome.exe'; // también Edge (Chromium)
const SALIDA = process.env.FL4_QC_SALIDA || 'qc_navegador.json';
const CAPT = process.argv.includes('--capturas');
const onlyArg = (process.argv.find((a) => a.startsWith('--rutas=')) || '').slice(8);
const PORT = 9400 + Math.floor(Math.random() * 500);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

global.window = {}; // cargar datos para conocer los identificadores de rutas
for (const f of ['chapters', 'guias', 'diagnostics']) eval(fs.readFileSync(path.join(ROOT, '02_Manual_Interactivo', 'data', f + '.js'), 'utf8'));
const F = window.FL4;
let RUTAS = ['/', '/indice', '/componentes', '/materiales', '/lavado-curado', '/defectos', '/diagnostico', '/errores', '/herramientas', '/fotos', '/verificar', '/inventario', '/tanques', '/bitacora',
  '/flujo', '/guias', '/videos', '/asistente', '/asistente?q=no hay pieza en la plataforma', '/asistente?q=me cayó resina en la piel', '/asistente?q=cuánto tiempo curo Grey Resin', '/asistente?q=como cambio el filamento',
  '/mantenimiento', '/marcadores', '/referencias', '/ficha', '/acerca', '/ruta-inexistente']
  .concat(F.chapters.map((c) => '/cap/' + c.n)).concat(Object.keys(F.guias).map((g) => '/guia/' + g)).concat(F.diagTrees.map((t) => '/diagnostico/' + t.id));
if (onlyArg) RUTAS = onlyArg.split(',');

async function main() {
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'qc-fl4-'));
  const ch = spawn(CHROME, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--remote-debugging-port=' + PORT, '--user-data-dir=' + prof, '--allow-file-access-from-files', '--window-size=1440,900', 'about:blank'], { stdio: 'ignore' });
  let ver; for (let i = 0; i < 40 && !ver; i++) { await sleep(250); try { ver = await (await fetch('http://127.0.0.1:' + PORT + '/json/list')).json(); } catch (e) { /* esperando */ } }
  const tgt = ver.find((t) => t.type === 'page');
  const ws = new WebSocket(tgt.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0; const pend = {}; const events = [];
  ws.addEventListener('message', (m) => { const d = JSON.parse(m.data); if (d.id && pend[d.id]) { pend[d.id](d); delete pend[d.id]; } else if (d.method) events.push(d); });
  const send = (method, params) => new Promise((r) => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params: params || {} })); });
  await send('Runtime.enable'); await send('Log.enable'); await send('Network.enable'); await send('Page.enable'); await send('Network.setCacheDisabled', { cacheDisabled: true });
  const url = 'file:///' + APP.replace(/\\/g, '/');
  await send('Page.navigate', { url: url + '#/' }); await sleep(1500);
  const ev = (expr) => send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }).then((r) => r.result && r.result.result ? r.result.result.value : undefined);
  const rep = { fecha: new Date().toISOString(), rutas: [], errores: [], recursos: [], resumen: {} };
  const take = () => { const e = events.splice(0); return e; };
  take();
  for (const r of RUTAS) {
    await ev('location.hash = ' + JSON.stringify('#' + r) + '; 1');
    await sleep(r.indexOf('/guia/') === 0 || r === '/' ? 500 : 350);
    // Desplaza para forzar la carga de imágenes diferidas.
    await ev('(async()=>{const h=document.documentElement.scrollHeight;for(let y=0;y<h;y+=700){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,25));}window.scrollTo(0,0);return 1})()');
    await sleep(250);
    const info = await ev(`(()=>{const m=document.getElementById('main');const err=m.querySelector('.callout.danger');const bad=[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.getAttribute('src')).map(i=>i.getAttribute('src')+' @'+((i.parentElement&&i.parentElement.className)||'')+' / '+((i.closest('section,article,div[class]')||{}).className||''));
      return {h1:(m.querySelector('h1')||{}).textContent||'',render:err&&/No se pudo mostrar/.test(err.textContent)?err.textContent:'',imgsRotas:bad,len:m.innerText.length,notfound:/Página no encontrada|no encontrad/i.test((m.querySelector('h1,h2')||{}).textContent||'')}})()`);
    const es = take();
    const exc = es.filter((e) => e.method === 'Runtime.exceptionThrown').map((e) => (e.params.exceptionDetails.exception || {}).description || e.params.exceptionDetails.text);
    const cons = es.filter((e) => e.method === 'Runtime.consoleAPICalled' && /error|warning/.test(e.params.type)).map((e) => e.params.args.map((a) => a.value || a.description).join(' '));
    const logs = es.filter((e) => e.method === 'Log.entryAdded' && e.params.entry.level === 'error').map((e) => e.params.entry.text + ' ' + (e.params.entry.url || ''));
    const fails = es.filter((e) => e.method === 'Network.loadingFailed' && !/net::ERR_ABORTED/.test(e.params.errorText)).map((e) => e.params.errorText + ' ' + e.params.requestId);
    const x = { ruta: r, h1: info.h1.trim(), texto: info.len, render: info.render, exc, cons, logs, fails, imgsRotas: info.imgsRotas, noEncontrada: info.notfound };
    rep.rutas.push(x);
    if (exc.length || info.render || info.imgsRotas.length || logs.length || cons.length) rep.errores.push(x);
  }
  if (CAPT) {
    const cdir = path.join(OUT, 'capturas'); fs.mkdirSync(cdir, { recursive: true });
    const W = [[1920, 1080], [1440, 900], [1024, 768], [768, 1024], [390, 844]];
    const SHOTS = ['/', '/cap/2', '/cap/11', '/componentes', '/materiales', '/guia/limpiar-release-texture', '/diagnostico/impresion-sin-pieza', '/mantenimiento', '/videos', '/asistente?q=no hay pieza en la plataforma', '/errores', '/lavado-curado'];
    for (const [w, h] of W) {
      await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 800 });
      for (const r of SHOTS) {
        const rr = r.indexOf('/diagnostico/') === 0 && !F.diagTrees.some((t) => '/diagnostico/' + t.id === r) ? '/diagnostico/' + F.diagTrees[F.diagTrees.length - 1].id : r;
        await ev('location.hash = ' + JSON.stringify('#' + rr) + '; 1'); await sleep(900);
        const s = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
        const name = w + '_' + (rr.replace(/[^a-z0-9]+/gi, '_').replace(/^_|_$/g, '') || 'inicio').slice(0, 50) + '.png';
        fs.writeFileSync(path.join(cdir, name), Buffer.from(s.result.data, 'base64'));
      }
      // Tema oscuro en la portada
      await ev("localStorage.setItem('fl4.tema', JSON.stringify('dark')); document.documentElement.setAttribute('data-theme','dark'); location.hash='#/'; 1"); await sleep(900);
      const s = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(cdir, w + '_inicio_oscuro.png'), Buffer.from(s.result.data, 'base64'));
      await ev("localStorage.removeItem('fl4.tema'); document.documentElement.removeAttribute('data-theme'); 1");
    }
  }
  rep.resumen = { rutas: rep.rutas.length, conErrores: rep.errores.length, excepciones: rep.rutas.reduce((a, r) => a + r.exc.length, 0), imagenesRotas: rep.rutas.reduce((a, r) => a + r.imgsRotas.length, 0), vacias: rep.rutas.filter((r) => r.texto < 200).map((r) => r.ruta) };
  fs.mkdirSync(OUT, { recursive: true });
  rep.navegador = CHROME;
  fs.writeFileSync(path.join(OUT, SALIDA), JSON.stringify(rep, null, 1));
  console.log(JSON.stringify(rep.resumen));
  rep.errores.slice(0, 25).forEach((e) => console.log('-', e.ruta, '|', e.render.slice(0, 160), e.exc.map((x) => x.split('\n')[0]).join(' ; ').slice(0, 300), e.cons.join(';').slice(0, 200), e.logs.join(';').slice(0, 200), e.imgsRotas.slice(0, 3).join(',')));
  ws.close(); try { require('child_process').execSync('taskkill /PID ' + ch.pid + ' /T /F', { stdio: 'ignore' }); } catch (e) { ch.kill(); } await sleep(500); try { fs.rmSync(prof, { recursive: true, force: true }); } catch (e) { /* perfil temporal en uso */ }
}
main().catch((e) => { console.error(e); process.exit(1); });
