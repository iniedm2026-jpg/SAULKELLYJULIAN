// Inspección remota de Quest Browser (depuración USB): node quest_cdp.mjs <puerto> <orden> [arg]
//   estado            datos de la página del juego (carga, WebXR, modo VR, calidad)
//   consola <seg>     muestra la consola de la página durante <seg> segundos
//   eval <expr>       evalúa una expresión en la página (con gesto de usuario)
//   captura <archivo> captura la página (solo vista 2D del navegador)
const [, , puerto = '9230', orden = 'estado', arg = ''] = process.argv;
const lista = await (await fetch(`http://127.0.0.1:${puerto}/json/list`)).json();
const pag = lista.find(t => t.type === 'page' && /127\.0\.0\.1:18730/.test(t.url));
if (!pag) { console.log('Páginas abiertas:', lista.map(t => `${t.type} ${t.url}`).join(' | ') || '(ninguna)'); process.exit(2); }
const ws = new WebSocket(pag.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let id = 0; const pend = new Map();
const hora = () => new Date().toTimeString().slice(0, 8);
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pend.has(m.id)) { const p = pend.get(m.id); pend.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); return; }
  if (orden !== 'consola') return;
  if (m.method === 'Runtime.consoleAPICalled') console.log(hora(), `[${m.params.type}]`, m.params.args.map(a => a.value ?? a.description ?? '').join(' '));
  else if (m.method === 'Runtime.exceptionThrown') console.log(hora(), '[excepción]', m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  else if (m.method === 'Log.entryAdded') console.log(hora(), `[log:${m.params.entry.level}]`, m.params.entry.text);
};
const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pend.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); setTimeout(() => pend.has(i) && (pend.delete(i), rej(new Error('sin respuesta: ' + method))), 60000); });
const evalua = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true, userGesture: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
console.log('Página:', pag.url, '·', pag.title);
if (orden === 'estado') {
  console.log(JSON.stringify(await evalua(`(async () => {
    const a = window.__mira, o = { ua: navigator.userAgent, seguro: window.isSecureContext, listo: !!(a && a.ready), estado: a?.state,
      xr: !!navigator.xr, vrInmersiva: navigator.xr ? await navigator.xr.isSessionSupported('immersive-vr') : false,
      vrActivo: !!a?.vr?.activo, preset: (JSON.parse(localStorage.getItem('miraflores.prefs.v1') || 'null') || {}).preset ?? '(sin guardar)', calidad: a?.renderer?.q?.label, memoria: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) + ' MB' : null,
      visor: a?.vr?.visor ?? null, perfil: a?.vr?.perfil ?? null, pantalla: innerWidth + 'x' + innerHeight };
    return o; })()`), null, 1));
} else if (orden === 'consola') {
  await send('Runtime.enable'); await send('Log.enable');
  await new Promise(r => setTimeout(r, (+arg || 30) * 1000));
} else if (orden === 'eval') {
  console.log(JSON.stringify(await evalua(arg), null, 1));
} else if (orden === 'captura') {
  const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 85 });
  (await import('node:fs')).writeFileSync(arg || 'quest.jpg', Buffer.from(r.data, 'base64')); console.log('captura guardada');
}
ws.close(); process.exit(0);
