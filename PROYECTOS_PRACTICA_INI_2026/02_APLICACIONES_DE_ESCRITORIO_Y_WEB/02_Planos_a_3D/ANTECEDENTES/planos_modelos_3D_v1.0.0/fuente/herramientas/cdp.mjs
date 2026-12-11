// Cliente mínimo del protocolo DevTools de Chrome/Edge (sin dependencias). Copia del simulador del pasamanos (fuente/herramientas/cdp.mjs).
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const BROWSERS = [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
];

export async function launch({ width = 1600, height = 900, headless = true, port = Number(process.env.P3D_CDP_PORT || 9344) } = {}) {
  const exe = process.env.PM_BROWSER || BROWSERS.find(b => fs.existsSync(b));
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'p3d-cdp-'));
  // sin --allow-file-access-from-files: el HTML se prueba con los mismos permisos que al abrirlo con doble clic
  const args = [
    `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check',
    `--window-size=${width},${height}`, '--enable-webgl', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader',
    '--autoplay-policy=no-user-gesture-required', '--disable-background-timer-throttling',
    '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows',
    '--disable-extensions',
  ];
  if (process.env.PM_SOFTWARE_GL === '1') args.push('--use-angle=swiftshader');
  if (headless) args.push('--headless=new');
  args.push('about:blank');
  const proc = spawn(exe, args, { stdio: 'ignore' });
  let ver;
  for (let i = 0; i < 100; i++) {
    try { ver = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); if (ver.length) break; } catch { }
    await new Promise(r => setTimeout(r, 200));
  }
  const page = ver.find(t => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0; const pending = new Map(); const listeners = [];
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); clearTimeout(p.timer); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); }
    else if (m.method) listeners.forEach(l => l(m));
  };
  ws.onclose = () => { for (const p of pending.values()) { clearTimeout(p.timer); p.rej(new Error('El navegador de prueba se cerró')); } pending.clear(); };
  const send = (method, params = {}) => new Promise((res, rej) => { if (ws.readyState !== WebSocket.OPEN) { rej(new Error('Navegador cerrado: '+method)); return; } const i = ++id; const timer = setTimeout(() => { pending.delete(i); rej(new Error('DevTools no respondió en 90 s: ' + method)); }, 90000); pending.set(i, { res, rej, timer }); ws.send(JSON.stringify({ id: i, method, params })); });
  const logs = [];
  listeners.push(m => {
    if (m.method === 'Runtime.consoleAPICalled') logs.push(`[${m.params.type}] ` + m.params.args.map(a => a.value ?? a.description ?? '').join(' '));
    if (m.method === 'Runtime.exceptionThrown') logs.push('[exception] ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
    if (m.method === 'Log.entryAdded') logs.push(`[log:${m.params.entry.level}] ${m.params.entry.text} ${m.params.entry.url || ''}`);
  });
  await send('Runtime.enable'); await send('Page.enable'); await send('Log.enable');
  if (process.env.PM_TEST_QUALITY) await send('Page.addScriptToEvaluateOnNewDocument', { source: `try { localStorage.setItem('pasamanos.prefs.v2', JSON.stringify({quality:${JSON.stringify(process.env.PM_TEST_QUALITY)},muted:true})); } catch {}` });
  if (process.env.PM_SKIP_REVEAL === '1') await send('Page.addScriptToEvaluateOnNewDocument', {source:`const pmIntroTest=setInterval(()=>{const m=window.__sim?.machine;if(m?.ready){m.revealT=100;m.revealStage=4;clearInterval(pmIntroTest)}},100);`});
  if (process.env.PM_NO_RENDER === '1') await send('Page.addScriptToEvaluateOnNewDocument', {source:`const pmRenderTest=setInterval(()=>{const gl=window.__sim?.three?.gl;if(gl){gl.__pmRender=gl.render.bind(gl);gl.render=()=>{};gl.compileAsync=async()=>{};clearInterval(pmRenderTest)}},10);`});
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
  const api = {
    send, logs,
    on(fn) { listeners.push(fn); },
    async goto(url) { await send('Page.navigate', { url }); },
    async eval(expr, { awaitPromise = true } = {}) {
      const r = await send('Runtime.evaluate', { expression: expr, awaitPromise, returnByValue: true });
      if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
      return r.result.value;
    },
    async waitFor(expr, timeout = 120000, step = 250) {
      const t0 = Date.now();
      while (Date.now() - t0 < timeout) { try { if (await api.eval(expr)) return true; } catch { } await new Promise(r => setTimeout(r, step)); }
      throw new Error('timeout esperando: ' + expr);
    },
    async shot(file) {
      const r = await send('Page.captureScreenshot', { format: 'png' });
      fs.writeFileSync(file, Buffer.from(r.data, 'base64'));
    },
    async click(x, y) {
      for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased'])
        await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 });
    },
    async drag(x0, y0, x1, y1, steps = 12) {
      await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: x0, y: y0 });
      await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: x0, y: y0, button: 'left', clickCount: 1 });
      for (let i = 1; i <= steps; i++) await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: x0 + (x1 - x0) * i / steps, y: y0 + (y1 - y0) * i / steps, button: 'left', buttons: 1 });
      await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: x1, y: y1, button: 'left', clickCount: 1 });
    },
    async wheel(x, y, deltaY) { await send('Input.dispatchMouseEvent', { type: 'mouseWheel', x, y, deltaX: 0, deltaY }); },
    async key(key, code = key, keyCode = 0) {
      await send('Input.dispatchKeyEvent', { type: 'keyDown', key, code, windowsVirtualKeyCode: keyCode });
      await send('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode: keyCode });
    },
    sleep: ms => new Promise(r => setTimeout(r, ms)),
    async close() {
      try { if(ws.readyState===WebSocket.OPEN) await send('Browser.close'); } catch { }
      try { proc.kill(); } catch { }
      // el perfil temporal ocupa decenas de MB: se borra al cerrar (reintenta mientras el navegador libera archivos)
      for (let i = 0; i < 20; i++) {
        try { fs.rmSync(profile, { recursive: true, force: true }); break; } catch { await new Promise(r => setTimeout(r, 250)); }
      }
    },
  };
  return api;
}
