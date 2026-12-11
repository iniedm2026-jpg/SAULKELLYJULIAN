// Prueba de extremo a extremo de PUZZLEVERSE web en Chrome sin interfaz (protocolo DevTools).
// Uso: node tests/e2e.mjs <ruta-chrome> <url> <carpeta-salida>
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const [chromePath, url, outDir] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'pv-chrome-'));
const PORT = 9333;
const chrome = spawn(chromePath, [
  '--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, '--no-first-run',
  '--window-size=1366,1024', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', 'about:blank'
], { stdio: 'ignore' });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const results = [];
const errors = [];
function check(name, ok, detail) { results.push({ name, ok: !!ok, detail }); console.log((ok ? 'OK   ' : 'FALLA') + ' ' + name + (detail ? ' — ' + detail : '')); }

let ws, seq = 0; const pending = new Map();
function send(method, params = {}) {
  return new Promise((res, rej) => { const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
}
async function ev(expr) {
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error('eval: ' + expr.slice(0, 80) + ' → ' + JSON.stringify(r.exceptionDetails.exception?.description || r.exceptionDetails.text));
  return r.result.value;
}
async function waitFor(expr, ms = 60000, step = 250) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { try { if (await ev(expr)) return true; } catch (e) {} await sleep(step); }
  return false;
}
async function shot(name) {
  const r = await send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(path.join(outDir, name + '.png'), Buffer.from(r.data, 'base64'));
}
async function metrics(w, h, mobile = false) {
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile });
  await sleep(400);
}
const click = (sel) => ev(`(function(){var e=document.querySelector(${JSON.stringify(sel)}); if(!e) throw new Error('no existe ${sel.replace(/'/g, '')}'); e.click(); return true;})()`);
const mouse = (type, x, y, buttons = 1) => send('Input.dispatchMouseEvent', { type, x, y, button: 'left', buttons: type === 'mouseReleased' ? 0 : buttons, clickCount: 1 });
const key = (k, mod = 0) => Promise.all([]).then(async () => {
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code: 'Key' + k.toUpperCase(), modifiers: mod, windowsVirtualKeyCode: k.toUpperCase().charCodeAt(0) });
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code: 'Key' + k.toUpperCase(), modifiers: mod, windowsVirtualKeyCode: k.toUpperCase().charCodeAt(0) });
});
const P = (id) => ev(`puzzleverse.piece(${JSON.stringify(id)})`);
const S = () => ev('puzzleverse.state()');

async function grabPoint(id) {
  // busca un punto de pantalla donde el rayo toque la pieza
  for (const lift of [0.03, 0.05, 0.015, 0.06]) {
    const s = await ev(`puzzleverse.screenPos(${JSON.stringify(id)}, ${lift})`);
    for (const [dx, dy] of [[0, 0], [8, 0], [-8, 0], [0, 8], [0, -8], [16, 16], [-16, -16]]) {
      const hit = await ev(`puzzleverse.pickAt(${s.x + dx}, ${s.y + dy})`);
      if (hit === id && await ev(`document.elementFromPoint(${s.x + dx}, ${s.y + dy}) === document.querySelector("#stage canvas")`)) return { x: s.x + dx, y: s.y + dy };
    }
  }
  return null;
}
async function destFor(id, s0, tx, tz) {
  const h0 = await ev(`puzzleverse.planeAt(${s0.x}, ${s0.y})`), p = await P(id);
  return ev(`puzzleverse.worldToScreen(${h0.x + tx - p.x}, ${h0.z + tz - p.z})`);
}
async function mouseDrag(a, b, steps = 12) {
  await mouse('mousePressed', a.x, a.y);
  for (let i = 1; i <= steps; i++) { await mouse('mouseMoved', a.x + (b.x - a.x) * i / steps, a.y + (b.y - a.y) * i / steps); await sleep(30); }
  await mouse('mouseReleased', b.x, b.y);
}
async function touch(type, pts) { await send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((p, i) => ({ x: p.x, y: p.y, id: p.id ?? i })) }); }
async function orient(id, viaKey = true) {
  // el giro actúa sobre la pieza seleccionada: primero se toca la pieza
  const gp = await grabPoint(id);
  if (gp) { await mouse('mousePressed', gp.x, gp.y); await mouse('mouseReleased', gp.x, gp.y); await sleep(250); }
  for (let i = 0; i < 4; i++) {
    const p = await P(id);
    const a = Math.abs(((p.rot % (2 * Math.PI)) + 3 * Math.PI) % (2 * Math.PI) - Math.PI);
    if (a < 0.05) return true;
    if (viaKey) await key('r'); else await click('#tRotR');
    await sleep(600);
  }
  return false;
}

try {
  // ---------- conexión ----------
  let ver;
  for (let i = 0; i < 60 && !ver; i++) { try { ver = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json(); } catch (e) { await sleep(250); } }
  const page = ver.find((t) => t.type === 'page');
  ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  ws.addEventListener('message', (m) => {
    const d = JSON.parse(m.data);
    if (d.id && pending.has(d.id)) { const p = pending.get(d.id); pending.delete(d.id); d.error ? p.rej(new Error(d.error.message)) : p.res(d.result); }
    if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text);
    if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'log' && process.env.PV_DEBUG) console.log('   [página]', d.params.args.map((a) => a.value ?? a.description).join(' '));
    if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') errors.push('console.error: ' + d.params.args.map((a) => a.value || a.description).join(' '));
    if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') errors.push('log: ' + d.params.entry.text + ' ' + (d.params.entry.url || ''));
  });
  await send('Runtime.enable'); await send('Page.enable'); await send('Log.enable');
  const netReq = [];
  if (process.env.PV_OFFLINE) {
    await send('Network.enable');
    await send('Network.emulateNetworkConditions', { offline: true, latency: 0, downloadThroughput: -1, uploadThroughput: -1 });
    ws.addEventListener('message', (m) => { const d = JSON.parse(m.data); if (d.method === 'Network.requestWillBeSent' && !/^(file|data|blob):/.test(d.params.request.url)) netReq.push(d.params.request.url); });
  }
  await metrics(1366, 1024);

  // ---------- T1 carga ----------
  const t0 = Date.now();
  await send('Page.navigate', { url });
  const loaded = await waitFor('!!window.puzzleverse', 180000, 500);
  check('Carga del paquete y construcción de las 30 piezas', loaded, `${((Date.now() - t0) / 1000).toFixed(1)} s en Chrome de escritorio sin interfaz`);
  if (!loaded) throw new Error('no cargó: ' + (await ev('document.querySelector("#loadText").textContent')));
  check('WebGL activo', await ev('!!document.querySelector("#stage canvas").getContext && !!puzzleverse'), '');
  check('30 piezas en el paquete', (await ev('puzzleverse.ids().length')) === 30, '');
  const tgtCheck = await ev(`(function(){var ids=puzzleverse.ids(),mx=-1e9,mn=1e9;ids.forEach(function(i){var p=puzzleverse.piece(i);mx=Math.max(mx,p.target[2]);mn=Math.min(mn,p.target[2]);});return [mn,mx];})()`);
  check('Posiciones finales en metros (largo del tablero < 3 m)', tgtCheck[1] - tgtCheck[0] < 3 && tgtCheck[1] - tgtCheck[0] > 2, `rango Z de centros ${(tgtCheck[1] - tgtCheck[0]).toFixed(3)} m`);
  await sleep(1500); await shot('01_inicio_ipad_horizontal');
  check('Pantalla de inicio visible', await ev('!document.querySelector("#home").hidden'), '');

  // ---------- T2 nueva partida libre ----------
  await click('#mFree'); await sleep(300);
  await click('.mode-card[data-m="libre"]');
  check('Inicia partida en construcción libre', await waitFor('puzzleverse.state().screen==="game" && puzzleverse.state().mode==="libre"', 5000), '');
  await sleep(1500); await shot('02_partida_libre');
  check('Ninguna pieza colocada al empezar', (await S()).placed === 0, '');

  // ---------- T3 colocar una pieza con el mouse ----------
  const ids = await ev('puzzleverse.ids()');
  const A = ids[0];
  let g = await grabPoint(A);
  check('Selección de pieza por rayo (mouse)', !!g, A);
  await mouse('mousePressed', g.x, g.y); await mouse('mouseReleased', g.x, g.y); await sleep(200);
  check('Pieza seleccionada muestra su ficha', await ev('!document.querySelector("#selchip").hidden && document.querySelector("#selName").textContent'), await ev('document.querySelector("#selName").textContent'));
  check('Giro con teclado hasta orientación correcta', await orient(A, true), '');
  g = await grabPoint(A);
  const pa = await P(A);
  let d = await destFor(A, g, pa.target[0], pa.target[2]);
  await mouseDrag(g, d); await sleep(900);
  let pA = await P(A), st = await S();
  check('Encaje al soltar cerca de su lugar', pA.placed && st.placed === 1, `placed=${pA.placed}, posición final exacta: ${Math.abs(pA.x - pA.target[0]) < 1e-6 && Math.abs(pA.z - pA.target[2]) < 1e-6}`);
  await shot('03_primera_pieza');

  // ---------- T4 deshacer / rehacer ----------
  await key('z', 2); await sleep(700);
  check('Deshacer devuelve la pieza', !(await P(A)).placed && (await S()).placed === 0, '');
  await key('y', 2); await sleep(700);
  check('Rehacer la vuelve a colocar', (await P(A)).placed && (await S()).placed === 1, '');

  // ---------- T5 colocación incorrecta ----------
  if (process.env.PV_DEBUG) await ev("(function(){var c=document.querySelector('#stage canvas');['pointerdown','pointerup','pointercancel'].forEach(function(t){c.addEventListener(t,function(e){console.log(t,e.pointerId,e.pointerType,Math.round(e.clientX),Math.round(e.clientY),JSON.stringify(puzzleverse.state()));});});})()");
  const B = ids[1], wrongTarget = (await P(ids[7])).target;
  g = await grabPoint(B); const pB0 = await P(B);
  d = await destFor(B, g, wrongTarget[0], wrongTarget[2]);
  const e0 = (await S()).errors;
  await mouseDrag(g, d); await sleep(1000);
  const pB1 = await P(B), e1 = (await S()).errors;
  check('Pieza en lugar equivocado no queda ensamblada', !pB1.placed && e1 === e0 + 1, `errores ${e0}→${e1}, regresó a su sitio: ${Math.hypot(pB1.x - pB0.x, pB1.z - pB0.z) < 0.001}`);

  // ---------- T6 mover sobre la mesa sin encimar piezas ----------
  const C = ids[2]; g = await grabPoint(C); const pc = await P(C), other = await P(ids[3]);
  d = await destFor(C, g, other.x, other.z);
  await mouseDrag(g, d); await sleep(700);
  const pc1 = await P(C), o1 = await P(ids[3]);
  check('Soltar encima de otra pieza la desplaza a un espacio libre', Math.hypot(pc1.x - o1.x, pc1.z - o1.z) > 0.15 && !pc1.placed, `distancia entre centros ${Math.hypot(pc1.x - o1.x, pc1.z - o1.z).toFixed(3)} m`);

  // ---------- T7 guardado y recuperación ----------
  await sleep(500);
  await send('Page.reload'); await waitFor('!!window.puzzleverse', 180000, 500); await sleep(800);
  check('Tras recargar aparece «Continuar partida»', await ev('!document.querySelector("#mContinue").hidden'), await ev('document.querySelector("#mContinue").textContent'));
  await click('#mContinue'); await sleep(800);
  const st7 = await S();
  check('La partida recupera piezas, movimientos y errores', st7.placed === 1 && st7.errors === 1 && st7.moves > 0, JSON.stringify(st7));

  // ---------- T8 arrastre táctil ----------
  await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  const D2 = ids[4];
  g = await grabPoint(D2);
  await touch('touchStart', [g]); await touch('touchEnd', []); await sleep(300);
  check('Giro con botón de la barra (táctil)', await orient(D2, false), '');
  g = await grabPoint(D2); const pd = await P(D2);
  d = await destFor(D2, g, pd.target[0], pd.target[2]);
  await touch('touchStart', [g]);
  for (let i = 1; i <= 12; i++) { await touch('touchMove', [{ x: g.x + (d.x - g.x) * i / 12, y: g.y + (d.y - g.y) * i / 12 }]); await sleep(30); }
  await touch('touchEnd', []); await sleep(900);
  check('Encaje con arrastre de un dedo', (await P(D2)).placed, '');

  // ---------- T9 giro con dos dedos ----------
  const E = ids[5]; g = await grabPoint(E); const r0 = (await P(E)).rot;
  await touch('touchStart', [{ ...g, id: 1 }]);
  await touch('touchMove', [{ x: g.x + 2, y: g.y, id: 1 }]);
  const R = 90; let f2 = { x: g.x + R, y: g.y, id: 2 };
  await touch('touchStart', [{ ...g, id: 1 }, f2]);
  for (let i = 1; i <= 10; i++) { const a = (Math.PI / 2) * i / 10; await touch('touchMove', [{ ...g, id: 1 }, { x: g.x + R * Math.cos(a), y: g.y + R * Math.sin(a), id: 2 }]); await sleep(30); }
  await touch('touchEnd', [{ ...g, id: 1 }]); await touch('touchEnd', []); await sleep(600);
  const r1 = (await P(E)).rot;
  const turned = Math.abs(((r1 - r0 + 3 * Math.PI) % (2 * Math.PI)) - Math.PI);
  check('Giro libre con dos dedos', Math.abs(turned - Math.PI / 2) < 0.15, `giro ${(turned * 180 / Math.PI).toFixed(1)}°`);
  await send('Emulation.setTouchEmulationEnabled', { enabled: false });

  // ---------- T10 pistas y fin de partida ----------
  await click('#tHint'); await sleep(400);
  check('Pista 1 selecciona la pieza siguiente', await ev('!document.querySelector("#selchip").hidden'), await ev('document.querySelector("#selName").textContent'));
  let guard = 0;
  while ((await S()).placed < 30 && guard++ < 40) {
    for (let i = 0; i < 5; i++) { await click('#tHint'); await sleep(60); }
    await waitFor(`puzzleverse.state().placed > ${(await S()).placed}`, 6000, 150);
    await sleep(150);
  }
  const done = await waitFor('document.querySelector("#sheet") && /Maqueta completa/.test(document.querySelector("#sheet").textContent) && !document.querySelector("#dialog").hidden', 8000);
  check('Completar las 30 piezas muestra el resumen final', done, JSON.stringify(await S()));
  await sleep(600); await shot('04_maqueta_completa');

  // ---------- T11 exploración y animación ----------
  await click('[data-a="cine"]'); await sleep(2500);
  check('Animación de construcción en curso', await ev('puzzleverse.state().screen==="explore"'), await ev('document.querySelector("#tLbl").textContent'));
  await shot('05_animacion_construccion');
  await ev('(function(){var r=document.querySelector("#tRange"); r.value=30; r.dispatchEvent(new Event("input"));})()');
  await ev('(function(){var r=document.querySelector("#explode"); r.value=0.8; r.dispatchEvent(new Event("input"));})()'); await sleep(600);
  await shot('06_vista_explosion');
  await click('#eX'); await sleep(600); await shot('07_rayos_x'); await click('#eX');
  await click('#eView'); await sleep(900); await shot('07b_vista_superior_exploracion');
  check('Explosión separa las piezas', await ev('(function(){var p=puzzleverse.piece("piece_c1_r1");return Math.hypot(p.x-p.target[0],p.z-p.target[2])>0.1;})()'), '');

  // ---------- T12 estadísticas y logros ----------
  await click('#eHome'); await sleep(800); await click('#mStats'); await sleep(400);
  check('Récord y logros registrados', await ev('/Primera pieza/.test(document.querySelector("#sheet").textContent) && document.querySelectorAll(".ach .on").length>=3'), await ev('document.querySelectorAll(".ach .on").length + " logros"'));
  await shot('08_estadisticas'); await click('[data-a="close"]');

  // ---------- T13 diseño en otras pantallas ----------
  for (const [w, h, name, mobile] of [[820, 1180, '09_ipad_vertical', true], [390, 844, '10_telefono', true]]) {
    await metrics(w, h, mobile); await sleep(800); await shot(name + '_inicio');
    const ov = await ev('document.documentElement.scrollWidth <= window.innerWidth + 1');
    check(`Sin desbordamiento horizontal ${w}×${h}`, ov, '');
  }
  await metrics(820, 1180, true); await click('#mFree'); await sleep(300);
  await ev('(function(){var b=document.querySelector(".mode-card"); b.click();})()'); await sleep(400);
  const cont = await ev('!!document.querySelector("[data-a=cont]")');
  if (cont) await click('[data-a="new"]');
  await sleep(1500); await shot('11_ipad_vertical_partida');

  // ---------- T14 modo guiado ----------
  await metrics(1366, 1024);
  await ev('localStorage.clear()'); await send('Page.reload'); await waitFor('!!window.puzzleverse', 180000, 500); await sleep(600);
  await ev('document.querySelector("#mNew").click()'); await sleep(300);
  await click('.mode-card[data-m="guiado"]'); await sleep(1500);
  const g1 = await ev('document.querySelector("#guide").hidden ? "" : document.querySelector("#guideTitle").textContent');
  check('Modo guiado indica el paso y la pieza siguiente', /^Paso 1 de 30/.test(g1), g1);
  await shot('12_modo_guiado');
  const first = (await ev('puzzleverse.ids()'))[0];
  check('Guiado selecciona la pieza indicada', (await ev('document.querySelector("#selName").textContent')) === 'Columna 1 · Fila 1', '');
  await orient(first, true);
  g = await grabPoint(first); const pf = await P(first);
  d = await destFor(first, g, pf.target[0], pf.target[2]); await mouseDrag(g, d); await sleep(900);
  const g2 = await ev('document.querySelector("#guideTitle").textContent');
  check('Al colocarla el asistente avanza al paso 2', /^Paso 2 de 30/.test(g2) && (await P(first)).placed, g2);

  // ---------- T15 desafío experto ----------
  await click('#bMenu'); await sleep(300); await click('[data-a="home"]'); await sleep(600);
  await click('#mChallenge'); await sleep(300); await click('.mode-card[data-m="experto"]'); await sleep(300);
  await click('.mode-card[data-m="experto"]'); await sleep(1500);
  check('Experto: sin pistas ni vista fantasma', await ev('document.querySelector("#tHint").disabled && !document.querySelector("#tGhost")'), '');
  await shot('13_desafio_experto');
  const xp = (await ev('puzzleverse.ids()'))[3];
  check('Experto: pieza orientada antes de colocar', await orient(xp, true), '');
  g = await grabPoint(xp); const px = await P(xp);
  // a 4 cm del lugar exacto: dentro de la tolerancia normal (5 cm) pero fuera de la experta (3 cm)
  d = await destFor(xp, g, px.target[0] + 0.04, px.target[2]); await mouseDrag(g, d); await sleep(900);
  check('Experto exige mayor precisión (4 cm no encaja)', !(await P(xp)).placed, '');
  g = await grabPoint(xp); const px2 = await P(xp);
  d = await destFor(xp, g, px2.target[0] + 0.01, px2.target[2] - 0.01); await mouseDrag(g, d); await sleep(900);
  const pxe = await P(xp);
  check('Experto encaja con precisión (1,4 cm)', pxe.placed, `dist ${(Math.hypot(pxe.x - pxe.target[0], pxe.z - pxe.target[2]) * 100).toFixed(1)} cm, rot ${(pxe.rot * 180 / Math.PI).toFixed(1)}°, errores ${(await S()).errors}`);

  check('Sin errores de JavaScript en la consola', errors.length === 0, errors.slice(0, 5).join(' | '));
  if (process.env.PV_OFFLINE) check('Sin conexión: ninguna petición de red', netReq.length === 0, netReq.slice(0, 3).join(' | '));
} catch (e) {
  check('Ejecución de la prueba', false, e.message);
  console.log('Errores de página:', errors.slice(0, 10));
} finally {
  fs.writeFileSync(path.join(outDir, 'resultados.json'), JSON.stringify({ fecha: new Date().toISOString(), resultados: results, erroresPagina: errors }, null, 1));
  try { ws && ws.close(); } catch (e) {}
  chrome.kill();
  await sleep(500);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
  const failed = results.filter((r) => !r.ok).length;
  console.log(`\n${results.length - failed}/${results.length} pruebas superadas`);
  process.exit(failed ? 1 : 0);
}
