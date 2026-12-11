// Graba en video un recorrido completo de PUZZLEVERSE_1930_OFFLINE.html: armado de las 30 piezas y todas las funciones.
// Captura en tiempo real con el screencast de Chrome (GPU) y guarda segmentos MJPEG; el sonido del juego se registra como eventos.
import { launch, sleep } from './cdp.mjs';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const URL = 'file:///D:/1930/PUZZLEVERSE_1930_OFFLINE.html';
const FF = 'C:/Users/FABLAB/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe';
const OUT = 'D:/1930/_video_tmp';
const PROFILE = path.resolve('prof_rec');
const FPS = 30;
fs.rmSync(PROFILE, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

const T0 = Date.now();
const log = (...a) => console.log(((Date.now() - T0) / 1000).toFixed(1).padStart(6) + 's', ...a);

const b = await launch({ chrome: CHROME, port: 9351, profile: PROFILE,
  args: ['--headless=new', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--window-size=1920,1080', '--hide-scrollbars', '--lang=es-PA'] });
const { send, ev } = b;

// ------------------------------------------------------------------ grabación por segmentos
let seg = null; const segments = []; const ui = [];
b.on((m, p) => {
  if (m !== 'Page.screencastFrame') return;
  send('Page.screencastFrameAck', { sessionId: p.sessionId }).catch(() => {});
  if (!seg || !seg.live) return;
  const now = Date.now() / 1000, ts = p.metadata && Math.abs(now - p.metadata.timestamp) < 1 ? p.metadata.timestamp : now;
  pushFrame(Buffer.from(p.data, 'base64'), ts);
});
function pushFrame(buf, ts) {
  if (!seg.last) seg.last = buf;
  const slot = Math.floor((ts - seg.t0) * FPS);
  while (seg.n < slot) { seg.ff.stdin.write(seg.last); seg.n++; }
  seg.last = buf;
}
async function startSeg(name, w, h) {
  const file = `${OUT}/${name}.mkv`;
  const ff = spawn(FF, ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'copy', '-an', file], { stdio: ['pipe', 'ignore', 'pipe'] });
  ff.stderr.on('data', (d) => log('[ffmpeg]', String(d).trim()));
  seg = { name, file, w, h, ff, n: 0, last: null, t0: Date.now() / 1000, live: true };
  await send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: w, maxHeight: h, everyNthFrame: 1 });
  log('▶ segmento', name);
}
async function stopSeg() {
  const s = seg;
  const t1 = Date.now() / 1000 - 0.03;
  s.live = false;
  await send('Page.stopScreencast');
  if (s.last) { const slot = Math.floor((t1 - s.t0) * FPS); while (s.n < slot) { s.ff.stdin.write(s.last); s.n++; } }
  await new Promise((r) => { s.ff.on('close', r); s.ff.stdin.end(); });
  segments.push({ name: s.name, file: s.file, w: s.w, h: s.h, t0: s.t0, t1: s.t0 + s.n / FPS, frames: s.n });
  log('■ segmento', s.name, (s.n / FPS).toFixed(1) + ' s');
  seg = null;
}

// ------------------------------------------------------------------ utilidades de página
const J = JSON.stringify;
const TAU = Math.PI * 2;
const angNorm = (a) => { a = (a % TAU + TAU) % TAU; return a > Math.PI ? a - TAU : a; };
const P = (id) => ev(`puzzleverse.piece(${J(id)})`);
const S = () => ev('puzzleverse.state()');
async function waitFor(expr, ms = 10000, step = 100) {
  const t = Date.now();
  while (Date.now() - t < ms) { try { if (await ev(expr)) return true; } catch (e) {} await sleep(step); }
  return false;
}
const cap = (e, t, x) => ev(`__vc.cap(${J(e)}, ${J(t)}, ${J(x || '')})`);
const capHide = () => ev('__vc.capHide()');
const hl = (sel, pad = 6) => ev(`__vc.hl(${J(sel)}, ${pad})`);
const hlOff = () => ev('__vc.hlOff()');
async function rect(sel) {
  const ok = await waitFor(`(function(){var e=document.querySelector(${J(sel)});if(!e)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0;})()`, 5000, 80);
  if (!ok) throw new Error('No aparece ' + sel);
  return ev(`(function(){var r=document.querySelector(${J(sel)}).getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2,l:r.left,t:r.top,w:r.width,h:r.height};})()`);
}

// ------------------------------------------------------------------ ratón con cursor visible
let cur = { x: 960, y: 620 };
const easeIO = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
async function mm(type, x, y, buttons = 0) {
  await send('Input.dispatchMouseEvent', { type, x, y, button: type === 'mouseMoved' && !buttons ? 'none' : 'left', buttons: type === 'mouseReleased' ? 0 : buttons, clickCount: type === 'mouseMoved' ? 0 : 1 });
}
async function moveTo(x, y, ms = 400, buttons = 0, arc = 0.06) {
  const x0 = cur.x, y0 = cur.y, dx = x - x0, dy = y - y0, dist = Math.hypot(dx, dy);
  const steps = Math.max(1, Math.round(ms / 16));
  const nx = dist ? -dy / dist : 0, ny = dist ? dx / dist : 0;
  for (let i = 1; i <= steps; i++) {
    const t = easeIO(i / steps), bow = Math.sin(Math.PI * i / steps) * dist * arc;
    const px = i === steps ? x : x0 + dx * t + nx * bow, py = i === steps ? y : y0 + dy * t + ny * bow;
    await mm('mouseMoved', px, py, buttons); cur = { x: px, y: py };
    await sleep(15);
  }
}
async function click(x, y, o = {}) {
  await moveTo(x, y, o.ms ?? 420);
  await sleep(o.pre ?? 60);
  await mm('mousePressed', x, y, 1); await sleep(70); await mm('mouseReleased', x, y);
  if (o.tick !== false) ui.push({ wall: Date.now(), kind: 'click' });
}
async function clickSel(sel, o = {}) { const r = await rect(sel); await click(r.x, r.y, o); await sleep(o.after ?? 250); }
async function hover(sel, ms = 420, hold = 500) { const r = await rect(sel); await moveTo(r.x, r.y, ms); await sleep(hold); }
async function dragPath(a, bpt, ms) { await moveTo(a.x, a.y, 380); await mm('mousePressed', a.x, a.y, 1); await sleep(60); await moveTo(bpt.x, bpt.y, ms, 1, 0.02); await sleep(60); await mm('mouseReleased', bpt.x, bpt.y); }
async function wheel(n, dy, x = cur.x, y = cur.y) { for (let i = 0; i < n; i++) { await send('Input.dispatchMouseEvent', { type: 'mouseWheel', x, y, deltaX: 0, deltaY: dy }); await sleep(90); } }
async function key(k, o = {}) {
  const label = [o.ctrl && 'Ctrl', o.shift && 'Mayús', k.length === 1 ? k.toUpperCase() : k].filter(Boolean);
  if (o.show !== false) await ev(`__vc.key(${J(label)})`);
  const mod = (o.ctrl ? 2 : 0) | (o.shift ? 8 : 0);
  let code, vk, kk = k;
  if (/^[a-z]$/i.test(k)) { code = 'Key' + k.toUpperCase(); vk = k.toUpperCase().charCodeAt(0); kk = o.shift ? k.toUpperCase() : k.toLowerCase(); }
  else if (/^\d$/.test(k)) { code = 'Digit' + k; vk = 48 + +k; }
  else if (k === 'Escape') { code = 'Escape'; vk = 27; }
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: kk, code, modifiers: mod, windowsVirtualKeyCode: vk });
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: kk, code, modifiers: mod, windowsVirtualKeyCode: vk });
  ui.push({ wall: Date.now(), kind: 'key' });
}
async function typeText(t) { for (const ch of t) { await send('Input.insertText', { text: ch }); ui.push({ wall: Date.now(), kind: 'key' }); await sleep(130); } }
async function rangeDrag(sel, from, to, ms) {
  const r = await rect(sel);
  const mn = await ev(`+document.querySelector(${J(sel)}).min`), mx = await ev(`+document.querySelector(${J(sel)}).max`);
  const xf = (v) => r.l + 8 + (r.w - 16) * (v - mn) / (mx - mn);
  await dragPath({ x: xf(from), y: r.y }, { x: xf(to), y: r.y }, ms);
}

// ------------------------------------------------------------------ táctil (dedos visibles)
async function touch(type, pts) { await send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((p) => ({ x: p.x, y: p.y, id: p.id ?? 0, radiusX: 12, radiusY: 12 })) }); }
async function tap(x, y) { await touch('touchStart', [{ x, y }]); await sleep(110); await touch('touchEnd', []); ui.push({ wall: Date.now(), kind: 'click' }); }
async function tapSel(sel, after = 300) { const r = await rect(sel); await tap(r.x, r.y); await sleep(after); }
async function touchDrag(a, bpt, ms) {
  await touch('touchStart', [a]); await sleep(120);
  const steps = Math.max(2, Math.round(ms / 16));
  for (let i = 1; i <= steps; i++) { const t = easeIO(i / steps); await touch('touchMove', [{ x: a.x + (bpt.x - a.x) * t, y: a.y + (bpt.y - a.y) * t }]); await sleep(15); }
  await sleep(80); await touch('touchEnd', []);
}

// ------------------------------------------------------------------ piezas
async function grabPoint(id) {
  for (const lift of [0.03, 0.05, 0.015, 0.06]) {
    const s = await ev(`puzzleverse.screenPos(${J(id)}, ${lift})`);
    for (const [dx, dy] of [[0, 0], [8, 0], [-8, 0], [0, 8], [0, -8], [16, 16], [-16, -16], [24, 0], [-24, 0], [0, -28], [20, -28], [-20, -28], [0, -40]]) {
      const x = s.x + dx, y = s.y + dy;
      if (await ev(`puzzleverse.pickAt(${x}, ${y}) === ${J(id)} && document.elementFromPoint(${x}, ${y}) === document.querySelector("#stage canvas")`)) return { x, y };
    }
  }
  return null;
}
async function destFor(id, s0, tx, tz) {
  const h0 = await ev(`puzzleverse.planeAt(${s0.x}, ${s0.y})`), p = await P(id);
  return ev(`puzzleverse.worldToScreen(${h0.x + tx - p.x}, ${h0.z + tz - p.z})`);
}
async function emptyPoint(cands) {
  for (const [x, y] of cands) if (await ev(`puzzleverse.pickAt(${x}, ${y}) === null && document.elementFromPoint(${x}, ${y}) === document.querySelector("#stage canvas")`)) return { x, y };
  return { x: cands[0][0], y: cands[0][1] };
}
// gira la pieza seleccionada hasta orientación 0: 'button' (barra), 'key' (R / Mayús+Q) o 'fine' (Q/E de 15°)
async function orient(id, via = 'button') {
  for (let i = 0; i < 12; i++) {
    const a = angNorm((await P(id)).rot);
    if (Math.abs(a) < 0.05) return true;
    if (via === 'fine' && Math.abs(a) <= Math.PI / 2 + 0.05) { await key(a > 0 ? 'e' : 'q'); await sleep(280); continue; }
    if (via === 'button') await clickSel(a > 0 ? '#tRotR' : '#tRotL', { ms: 380, after: 330 });
    else { if (a > 0) await key('r'); else await key('q', { shift: true }); await sleep(330); }
  }
  return Math.abs(angNorm((await P(id)).rot)) < 0.05;
}
async function fallbackPlace(id) {
  log('  (respaldo con pistas para', id + ')');
  await ev(`document.querySelector('#list .item[data-id=${J(id)}]') ? document.querySelector('#list .item[data-id=${J(id)}]').click() : 0`);
  for (let i = 0; i < 5 && !(await P(id)).placed; i++) { await key('h', { show: false }); await sleep(500); }
  await waitFor(`puzzleverse.piece(${J(id)}).placed`, 4000);
}
async function place(id, o = {}) {
  for (let attempt = 0; attempt < 2; attempt++) {
    let g = await grabPoint(id);
    if (!g) break;
    const a = angNorm((await P(id)).rot);
    if (Math.abs(a) > 0.05 || o.select) {
      await click(g.x, g.y, { ms: o.glide ?? 380, tick: false }); await sleep(o.selPause ?? 140);
      await orient(id, o.via || 'button');
      g = await grabPoint(id); if (!g) break;
    }
    const p = await P(id);
    const d = await destFor(id, g, p.target[0], p.target[2]);
    await moveTo(g.x, g.y, o.glide ?? 380);
    await mm('mousePressed', g.x, g.y, 1); await sleep(70);
    if (o.near) {
      const dn = await destFor(id, g, p.target[0] + 0.11, p.target[2] + 0.07);
      await moveTo(dn.x, dn.y, o.ms ?? 1000, 1, 0.03); await sleep(800);
      await moveTo(d.x, d.y, 600, 1, 0); await sleep(o.nearHold ?? 1000);
    } else await moveTo(d.x, d.y, o.ms ?? 800, 1, 0.03);
    await sleep(70); await mm('mouseReleased', d.x, d.y);
    if (await waitFor(`puzzleverse.piece(${J(id)}).placed`, 1500, 50)) { await sleep(o.after ?? 300); return true; }
    await sleep(600);
  }
  await fallbackPlace(id);
  return (await P(id)).placed;
}

// ------------------------------------------------------------------ capa de presentación (cursor, subtítulos, resaltado, tarjetas)
function overlayInstall() {
  if (window.__vc) return;
  const st = document.createElement('style');
  st.textContent = `
#vc-cursor{position:fixed;left:0;top:0;z-index:10000;pointer-events:none;transform:translate(960px,620px);filter:drop-shadow(0 2px 3px rgba(0,0,0,.35))}
.vc-ring{position:fixed;z-index:9999;pointer-events:none;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;border:3px solid #0a6c86;animation:vcr .55s ease-out forwards}
.vc-ring.t{border-color:#f0a020}
@keyframes vcr{from{transform:scale(.3);opacity:.95}to{transform:scale(1.25);opacity:0}}
.vc-finger{position:fixed;z-index:9999;pointer-events:none;width:52px;height:52px;margin:-26px 0 0 -26px;border-radius:50%;background:rgba(240,160,32,.30);border:2px solid rgba(240,160,32,.95);box-shadow:0 0 0 7px rgba(240,160,32,.14)}
#vc-cap{position:fixed;left:22px;bottom:22px;z-index:9000;pointer-events:none;max-width:560px;padding:13px 18px 14px;border-radius:14px;background:rgba(16,28,27,.9);color:#fff;box-shadow:0 10px 30px rgba(0,0,0,.25);opacity:0;transform:translateY(12px);transition:opacity .3s,transform .3s;font-family:"Segoe UI",system-ui,sans-serif}
#vc-cap.on{opacity:1;transform:none}
#vc-cap .e{font:600 11.5px/1 Consolas,monospace;letter-spacing:.12em;text-transform:uppercase;color:#7fd3e8;margin:0 0 7px}
#vc-cap .t{font-weight:700;font-size:21px;line-height:1.22;margin:0}
#vc-cap .x{font-size:14.5px;line-height:1.42;opacity:.84;margin:5px 0 0}
#vc-key{position:fixed;left:22px;top:88px;z-index:9000;pointer-events:none;display:flex;align-items:center;gap:6px;opacity:0;transition:opacity .2s;font:600 16px Consolas,monospace;color:#172322}
#vc-key.on{opacity:1}
#vc-key kbd{font:600 19px/1 Consolas,monospace;padding:10px 14px;border-radius:9px;background:#fbfcfa;color:#172322;border:1px solid rgba(23,35,34,.25);box-shadow:0 3px 0 rgba(23,35,34,.28),0 8px 18px rgba(0,0,0,.16)}
#vc-hl{position:fixed;z-index:8999;pointer-events:none;border:3px solid #f0a020;border-radius:14px;box-shadow:0 0 0 4000px rgba(10,20,20,.30);opacity:0;transition:opacity .35s,left .45s,top .45s,width .45s,height .45s}
#vc-hl.on{opacity:1}
#vc-card{position:fixed;inset:0;z-index:9500;pointer-events:none;display:grid;place-content:center;justify-items:center;text-align:center;gap:16px;background:radial-gradient(ellipse at 50% 38%,#17414a 0%,#0c1a1b 72%);color:#fff;opacity:0;transition:opacity .9s;font-family:"Segoe UI",system-ui,sans-serif}
#vc-card.on{opacity:1}
#vc-card.instant{transition:none}
#vc-card .e{font:600 14px/1 Consolas,monospace;letter-spacing:.2em;text-transform:uppercase;color:#7fd3e8;margin:0}
#vc-card h1{font-family:"Segoe UI Black","Segoe UI",sans-serif;font-weight:900;font-size:96px;line-height:.95;letter-spacing:-.02em;margin:0}
#vc-card h1 span{color:#4fc0dc}
#vc-card p{margin:0;font-size:26px;opacity:.9}
#vc-card small{font-size:17px;opacity:.65}
#vc-card .bar{width:120px;height:4px;border-radius:2px;background:#4fc0dc}
#vc-card.side{place-content:center start;justify-items:start;text-align:left;padding-left:110px;background:linear-gradient(90deg,rgba(12,26,27,.94) 0%,rgba(12,26,27,.82) 34%,rgba(12,26,27,0) 62%)}
#vc-card.side h1{font-size:92px}
#vc-card.side .e{font-size:17px}
#vc-card ul{list-style:none;margin:6px 0 0;padding:0;display:grid;gap:12px;font-size:27px;opacity:.92}
#vc-card li::before{content:"";display:inline-block;width:9px;height:9px;border-radius:50%;background:#4fc0dc;margin-right:12px;vertical-align:middle}
#vc-black{position:fixed;inset:0;z-index:9600;pointer-events:none;background:#000;opacity:0;transition:opacity 1.2s}
#vc-black.on{opacity:1}`;
  document.head.appendChild(st);
  const mk = (id, html) => { const e = document.createElement('div'); e.id = id; if (html) e.innerHTML = html; document.body.appendChild(e); return e; };
  const cur = mk('vc-cursor', '<svg viewBox="0 0 26 34" width="26" height="34"><path d="M2 2 L2 27 L8.5 21 L13 31.5 L17.5 29.5 L13 19.5 L22 19.5 Z" fill="#fff" stroke="#172322" stroke-width="2" stroke-linejoin="round"/></svg>');
  const cap = mk('vc-cap'), keyEl = mk('vc-key'), hl = mk('vc-hl'), card = mk('vc-card'), black = mk('vc-black');
  let showCursor = true, capTok = 0, keyT = 0;
  const fingers = {};
  const ring = (x, y, t) => { const r = document.createElement('div'); r.className = 'vc-ring' + (t ? ' t' : ''); r.style.left = x + 'px'; r.style.top = y + 'px'; document.body.appendChild(r); setTimeout(() => r.remove(), 650); };
  const put = (x, y) => { cur.style.transform = 'translate(' + (x - 2) + 'px,' + (y - 2) + 'px)'; };
  addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch') { const f = fingers[e.pointerId]; if (f) { f.style.left = e.clientX + 'px'; f.style.top = e.clientY + 'px'; } }
    else put(e.clientX, e.clientY);
  }, true);
  addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'touch') {
      const f = document.createElement('div'); f.className = 'vc-finger'; f.style.left = e.clientX + 'px'; f.style.top = e.clientY + 'px';
      document.body.appendChild(f); fingers[e.pointerId] = f; ring(e.clientX, e.clientY, true);
    } else { put(e.clientX, e.clientY); if (showCursor) ring(e.clientX, e.clientY); }
  }, true);
  const up = (e) => { const f = fingers[e.pointerId]; if (f) { setTimeout(() => f.remove(), 60); delete fingers[e.pointerId]; } };
  addEventListener('pointerup', up, true); addEventListener('pointercancel', up, true);
  const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  window.__vc = {
    cap(e, t, x) {
      const html = (e ? '<p class="e">' + esc(e) + '</p>' : '') + '<p class="t">' + esc(t) + '</p>' + (x ? '<p class="x">' + esc(x) + '</p>' : '');
      const tok = ++capTok;
      if (cap.classList.contains('on')) { cap.classList.remove('on'); setTimeout(() => { if (tok === capTok) { cap.innerHTML = html; cap.classList.add('on'); } }, 260); }
      else { cap.innerHTML = html; cap.classList.add('on'); }
    },
    capHide() { capTok++; cap.classList.remove('on'); },
    key(parts) { keyEl.innerHTML = parts.map((p) => '<kbd>' + esc(p) + '</kbd>').join('<span>+</span>'); keyEl.classList.add('on'); clearTimeout(keyT); keyT = setTimeout(() => keyEl.classList.remove('on'), 1000); },
    hl(sel, pad) { const e = document.querySelector(sel); if (!e) return; const r = e.getBoundingClientRect(); Object.assign(hl.style, { left: (r.left - pad) + 'px', top: (r.top - pad) + 'px', width: (r.width + pad * 2) + 'px', height: (r.height + pad * 2) + 'px' }); hl.classList.add('on'); },
    hlOff() { hl.classList.remove('on'); },
    card(html, cls, instant) { card.className = (cls || '') + (instant ? ' instant' : ''); card.innerHTML = html; void card.offsetWidth; card.classList.add('on'); },
    cardOff() { card.classList.remove('instant'); card.classList.remove('on'); },
    black(on) { black.classList.toggle('on', on); },
    cursor(on) { showCursor = on; cur.style.display = on ? '' : 'none'; },
    // desliza un dedo visible y desplaza el contenedor al mismo ritmo
    swipe(x, y0, y1, ms, sel) {
      const sc = document.querySelector(sel), f = document.createElement('div'); f.className = 'vc-finger'; document.body.appendChild(f);
      const s0 = sc.scrollTop, t0 = performance.now();
      ring(x, y0, true);
      return new Promise((res) => { (function step(now) {
        const k = Math.min(1, (now - t0) / ms), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        f.style.left = x + 'px'; f.style.top = (y0 + (y1 - y0) * e) + 'px'; sc.scrollTop = s0 + (y0 - y1) * e;
        if (k < 1) requestAnimationFrame(step); else { setTimeout(() => f.remove(), 120); res(true); }
      })(t0); });
    },
    ring
  };
}

// ------------------------------------------------------------------ registro de sonidos del juego (se sintetizan después)
const SOUND_HOOK = `window.__snd=[];(function(){var AP=AudioParam.prototype,sv=AP.setValueAtTime,er=AP.exponentialRampToValueAtTime;
AP.setValueAtTime=function(v,t){(this.__ev||(this.__ev=[])).push(['s',v,t]);return sv.call(this,v,t);};
AP.exponentialRampToValueAtTime=function(v,t){(this.__ev||(this.__ev=[])).push(['e',v,t]);return er.call(this,v,t);};
var cn=AudioNode.prototype.connect;AudioNode.prototype.connect=function(d){if(!this.__out)this.__out=d;return cn.apply(this,arguments);};
var st=OscillatorNode.prototype.start;OscillatorNode.prototype.start=function(t){var g=this.__out&&this.__out.gain;
window.__snd.push({wall:Date.now(),base:this.context.currentTime,type:this.type,f:this.frequency.__ev||[],g:(g&&g.__ev)||[]});return st.apply(this,arguments);};})();`;

// =================================================================== GUION
let failed = null;
try {
  await send('Page.enable'); await send('Runtime.enable');
  await send('Page.addScriptToEvaluateOnNewDocument', { source: SOUND_HOOK });
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: URL });
  if (!(await waitFor('!!window.puzzleverse', 120000, 250))) throw new Error('El juego no cargó');
  await ev(`(${overlayInstall.toString()})()`);
  await ev(`__vc.card('<p class="e">Recorrido en video</p><h1>PUZZLEVERSE <span>3D AR</span></h1><div class="bar"></div><p>Maqueta 1930 · 30 piezas</p><small>Armado completo y todas las funciones del juego</small>', '', true)`);
  await mm('mouseMoved', cur.x, cur.y);
  await ev('__vc.cursor(false)');
  await sleep(2500);
  const ids = await ev('puzzleverse.ids()');

  // ---------------------------------------------------------------- 1. Intro + inicio
  await startSeg('s1_main', 1920, 1080);
  await sleep(3800);
  await ev('__vc.cardOff()'); await sleep(500); await ev('__vc.cursor(true)'); await sleep(600);
  await cap('Pantalla de inicio', 'Menú principal y «Mi biblioteca»', 'Al fondo, la maqueta armada en 3D. La tarjeta muestra piezas, dimensiones y progreso.');
  for (const s of ['#mNew', '#mFree', '#mChallenge', '#mExplore', '#mAR', '#mStats', '#mSettings', '#mMulti']) await hover(s, 380, 380);
  await hl('.lib', 8); await moveTo(1500, 500, 500); await sleep(2600); await hlOff(); await sleep(300);

  // ---------------------------------------------------------------- 2. Modos
  await cap('Nuevo rompecabezas', 'Cuatro modos de juego', 'Libre, guiada, contrarreloj y desafío experto (sin pistas y con encaje más exacto).');
  await clickSel('#mNew', { after: 700 });
  for (const m of ['libre', 'guiado', 'contrarreloj', 'experto']) await hover(`.mode-card[data-m="${m}"]`, 380, 750);
  await clickSel('.mode-card[data-m="libre"]', { after: 1500 });

  // ---------------------------------------------------------------- 3. Partida libre: interfaz
  await cap('Construcción libre', 'Las 30 piezas, revueltas en la bandeja', 'Cada una tiene su lugar en el tablero; el contorno marca la forma de cada pieza.');
  await moveTo(900, 560, 600); await sleep(2400);
  await hl('#topbar', 4); await cap('Barra superior', 'Progreso, tiempo, movimientos y errores', 'A la izquierda, pausa; a la derecha, abrir o cerrar el inventario.'); await sleep(3300);
  await hl('#side', 4); await cap('Inventario', 'Buscador, filtros y mapa de progreso', 'El mapa de 3 × 10 casillas se pone verde a medida que colocas piezas (norte arriba).'); await sleep(3500);
  await hl('#toolbar', 4); await cap('Herramientas', 'Girar, pista, deshacer y rehacer', 'Además: vistas de cámara, siluetas fantasma, foto, ocultar interfaz y pausa.'); await sleep(3300);
  await hlOff(); await sleep(400);

  // ---------------------------------------------------------------- 4. Primera pieza: seleccionar, inspeccionar, girar, encajar
  const A = ids[0];
  await cap('Paso 1', 'Toca una pieza para seleccionarla', 'Aparece su ficha con el nombre y las medidas.');
  let g = await grabPoint(A);
  await click(g.x, g.y, { ms: 700, tick: false }); await sleep(1200);
  await hl('#selchip', 5); await sleep(1700); await hlOff();
  await cap('Inspeccionar', 'La pieza por todos sus lados', 'Incluida la base: arrastra para girarla en el aire.');
  await clickSel('#bInspect', { after: 1100 });
  await dragPath({ x: 760, y: 520 }, { x: 1180, y: 540 }, 1700); await sleep(500);
  await dragPath({ x: 960, y: 700 }, { x: 960, y: 380 }, 1500); await sleep(900);
  await dragPath({ x: 960, y: 380 }, { x: 900, y: 650 }, 1300); await sleep(700);
  await clickSel('#bInspect', { after: 1000 });
  await cap('Girar', 'Orienta la pieza antes de llevarla', 'Botones «Girar» de la barra, o las teclas R, Q y E.');
  if (Math.abs(angNorm((await P(A)).rot)) < 0.05) { await clickSel('#tRotL', { after: 450 }); }
  await orient(A, 'button'); await sleep(300);
  await cap('Encaje', 'Llévala a su lugar en el tablero', 'Bien orientada y cerca de su sitio, la pieza y su silueta se iluminan en verde.');
  await place(A, { near: true, ms: 1300, nearHold: 1300 });
  await cap('¡Encajada!', 'Al soltarla se ajusta a la posición exacta', 'Suena la conexión, sube el progreso y el mapa marca la casilla en verde.');
  await hl('#map', 4); await sleep(2300); await hlOff(); await sleep(300);

  // ---------------------------------------------------------------- 5. Error y teclado
  const B = ids[1];
  await cap('Lugar equivocado', 'Si la sueltas donde no va…', '…vuelve a la bandeja y cuenta un error.');
  const wt = (await P(ids[16])).target;
  g = await grabPoint(B);
  let d = await destFor(B, g, wt[0], wt[2]);
  await dragPath(g, d, 1200); await sleep(1300);
  await hl('#sErrWrap', 6); await sleep(1500); await hlOff();
  await cap('Teclado', 'R gira 90° a la derecha', 'Mayús + Q gira 90° a la izquierda.');
  await place(B, { via: 'key', select: true, ms: 1000 });
  await sleep(500);

  // ---------------------------------------------------------------- 6. Deshacer / rehacer
  await cap('Deshacer y rehacer', 'Ctrl + Z deshace, Ctrl + Y rehace', 'También con los botones de la barra; todo queda en el historial.');
  await sleep(700); await key('z', { ctrl: true }); await sleep(1500);
  await clickSel('#tRedo', { after: 1500 });

  // ---------------------------------------------------------------- 7. Giro fino Q / E
  const C = ids[2];
  await cap('Giro fino', 'Q y E giran de 15° en 15°', 'Para encajar hay una tolerancia de 5 cm y 20° en los modos normales.');
  g = await grabPoint(C); await click(g.x, g.y, { tick: false }); await sleep(250);
  if (Math.abs(angNorm((await P(C)).rot)) > Math.PI / 2 + 0.1) { await key('r'); await sleep(350); }
  await orient(C, 'fine');
  await place(C, { ms: 900 });

  // ---------------------------------------------------------------- 8. Gesto táctil de dos dedos
  const D = ids[3];
  await cap('En el iPad', 'Un dedo arrastra; un segundo dedo gira', 'Los mismos gestos funcionan en Safari del iPad.');
  g = await grabPoint(D);
  let aD = angNorm((await P(D)).rot);
  if (Math.abs(aD) < 0.05) { await click(g.x, g.y, { tick: false }); await sleep(200); await clickSel('#tRotL', { after: 400 }); }
  else if (Math.abs(aD) > Math.PI / 2 + 0.1) { await click(g.x, g.y, { tick: false }); await sleep(200); await clickSel('#tRotR', { after: 400 }); }
  aD = angNorm((await P(D)).rot);
  await moveTo(1700, 1000, 400);
  await ev('__vc.cursor(false)');
  await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  await sleep(300);
  g = await grabPoint(D);
  const f1 = { ...g, id: 1 }, R = 120;
  await touch('touchStart', [f1]); await sleep(350);
  await touch('touchStart', [f1, { x: g.x + R, y: g.y, id: 2 }]); await sleep(250);
  for (let i = 1; i <= 24; i++) { const an = aD * i / 24; await touch('touchMove', [f1, { x: g.x + R * Math.cos(an), y: g.y + R * Math.sin(an), id: 2 }]); await sleep(30); }
  await sleep(250);
  // touchEnd lleva los dedos que se levantan: aquí solo el segundo
  await touch('touchEnd', [{ x: g.x + R * Math.cos(aD), y: g.y + R * Math.sin(aD), id: 2 }]); await sleep(300);
  const pD = await P(D);
  d = await destFor(D, g, pD.target[0], pD.target[2]);
  for (let i = 1; i <= 60; i++) { const t = easeIO(i / 60); await touch('touchMove', [{ x: g.x + (d.x - g.x) * t, y: g.y + (d.y - g.y) * t, id: 1 }]); await sleep(16); }
  await sleep(120); await touch('touchEnd', []);
  await sleep(900);
  await send('Emulation.setTouchEmulationEnabled', { enabled: false });
  await ev('__vc.cursor(true)');
  if (!(await P(D)).placed) { log('  dos dedos no encajó; se coloca con ratón'); await key('1', { show: false }); await sleep(900); await place(D, { select: true }); }
  log('piezas colocadas:', (await S()).placed);

  // ---------------------------------------------------------------- 9. Dos piezas más
  await cap('Construcción libre', 'En el orden que quieras', 'Sin límite de tiempo; la partida se guarda sola en el navegador.');
  for (const id of ids.slice(4, 6)) await place(id, { ms: 850 });

  // ---------------------------------------------------------------- 10. Vistas y cámara
  await cap('Vistas', 'Superior, lateral, tablero y general', 'Botón «Vista» o las teclas 1 a 4.');
  for (let i = 0; i < 4; i++) { await clickSel('#tView', { after: 1900 }); }
  await cap('Cámara', 'Arrastra sobre la mesa para orbitar', 'La rueda del ratón acerca y aleja; en el iPad, pellizcar y arrastrar con dos dedos.');
  let e0 = await emptyPoint([[1450, 520], [1500, 560], [1400, 600], [300, 540], [960, 300], [700, 300]]);
  await dragPath(e0, { x: e0.x - 380, y: e0.y - 60 }, 1800); await sleep(900);
  e0 = await emptyPoint([[960, 540], [900, 500], [1000, 600], [1450, 520], [300, 540]]);
  await moveTo(e0.x, e0.y, 400); await wheel(7, -120); await sleep(900); await wheel(7, 120); await sleep(600);
  await key('1'); await sleep(1300);

  // ---------------------------------------------------------------- 11. Fantasma
  await cap('Vista fantasma', 'Siluetas de todas las piezas pendientes', 'Ayuda a ver de un vistazo qué falta en el tablero.');
  await clickSel('#tGhost', { after: 2800 }); await clickSel('#tGhost', { after: 600 });

  // ---------------------------------------------------------------- 12. Búsqueda, filtros y mapa
  await cap('Buscar', 'Encuentra una pieza por columna y fila', 'Por ejemplo «c2 f6» o «fila 7». Al tocarla en la lista, la cámara la centra.');
  await clickSel('#search', { after: 300 }); await typeText('c2 f6'); await sleep(900);
  await clickSel('#list .item[data-id="piece_c2_r6"]', { after: 1800 });
  await ev(`(function(){var s=document.querySelector('#search');s.value='';s.dispatchEvent(new Event('input'));s.blur();})()`);
  await cap('Filtros', 'Pendientes, colocadas o todas', 'El mapa permite saltar a cualquier pieza con un toque.');
  await clickSel('#filters .chip[data-f="done"]', { after: 1500 }); await clickSel('#filters .chip[data-f="all"]', { after: 1300 }); await clickSel('#filters .chip[data-f="pend"]', { after: 700 });
  await clickSel('#map button[data-id="piece_c3_r9"]', { after: 1800 });
  await key('Escape', { show: false }); await key('1'); await sleep(1300);

  // ---------------------------------------------------------------- 13. Pistas
  await cap('Pistas', 'Cinco niveles de ayuda', 'Cada toque del botón «Pista» da un poco más de información.'); await sleep(1500);
  const hints = [
    ['Pista 1 de 5', 'Resalta la pieza que sigue', 'La cámara se acerca y la pieza parpadea.', 2600],
    ['Pista 2 de 5', 'Muestra su silueta en el tablero', 'Así se ve exactamente dónde va.', 2600],
    ['Pista 3 de 5', 'Indica cuánto girarla', 'El aviso dice el ángulo y el sentido del giro.', 2400],
    ['Pista 4 de 5', 'Anima el recorrido hasta su lugar', 'Una pieza fantasma hace el camino desde la bandeja.', 3200],
    ['Pista 5 de 5', 'La coloca automáticamente', 'Para cuando de verdad no encuentras dónde va.', 2200]
  ];
  for (const [e1, t1, x1, w] of hints) { await cap(e1, t1, x1); await clickSel('#tHint', { after: w }); }
  await key('1'); await sleep(1200);

  // ---------------------------------------------------------------- 14. Foto, ocultar, inventario, pausa
  await cap('Foto', 'Captura de la mesa de trabajo', 'En el iPad se guarda en Fotos manteniendo presionada la imagen.');
  await clickSel('#tPhoto', { after: 2800 }); await clickSel('#sheet [data-a="close"]', { after: 500 });
  await cap('Ocultar interfaz', 'Solo la mesa y la maqueta', 'El botón «Mostrar interfaz» la recupera.');
  await clickSel('#tClean', { after: 900 });
  e0 = await emptyPoint([[1500, 540], [1600, 600], [300, 540], [960, 200]]);
  await dragPath(e0, { x: e0.x - 260, y: e0.y }, 1400); await sleep(900);
  await dragPath({ x: e0.x - 260, y: e0.y }, e0, 1200); await sleep(600);
  await clickSel('#showui', { after: 700 }); await key('1'); await sleep(900);
  await cap('Inventario', 'Se pliega para ganar espacio', 'Útil en pantallas pequeñas.');
  await clickSel('#bSide', { after: 1300 }); await clickSel('#bSide', { after: 800 });
  await cap('Pausa', 'La partida se guarda automáticamente', 'Desde aquí: menú principal, ordenar bandeja, reiniciar o continuar.');
  await clickSel('#tPause', { after: 2800 });
  await cap('Ordenar bandeja', 'Acomoda las piezas pendientes en filas', 'Las piezas vuelven ordenadas alrededor del tablero.');
  await clickSel('#sheet [data-a="tidy"]', { after: 1800 });

  // ---------------------------------------------------------------- 15. Armado del resto
  await cap('Armado', 'Pieza por pieza, fila por fila', 'El progreso, el tiempo y el mapa se actualizan con cada encaje.');
  let k = 0;
  for (const id of ids) {
    if ((await P(id)).placed) continue;
    k++;
    const fast = k > 4;
    await place(id, { ms: fast ? 640 : 800, glide: fast ? 300 : 380, after: fast ? 160 : 260, via: 'key' });
    const n = (await S()).placed;
    if (n === 20) await cap('Armado', 'Ya van 20 de 30', 'Cada encaje suena y destella en verde.');
    if (n === 27) await cap('Armado', 'Las últimas piezas', 'Al completar la fila 10 la maqueta queda terminada.');
  }
  log('colocadas:', (await S()).placed);
  await moveTo(1250, 700, 600);
  if (!(await waitFor('!document.querySelector("#dialog").hidden && /Maqueta completa/.test(document.querySelector("#sheet").textContent)', 8000))) throw new Error('No apareció el resumen final');
  await cap('Maqueta completa', 'Resumen de la partida', 'Tiempo, movimientos, errores y pistas usadas. También se desbloquean logros.');
  await sleep(4200);

  // ---------------------------------------------------------------- 16. Animación de construcción
  await clickSel('#sheet [data-a="cine"]', { after: 300 });
  await cap('Galería 3D', 'Animación del ensamblaje', 'Las piezas bajan a su lugar en orden, fila por fila.');
  await moveTo(1300, 600, 600); await sleep(4800);
  await cap('Galería 3D', 'Velocidad de 0,5× a 4×', 'La línea de tiempo indica cuántas piezas van colocadas.');
  const sp = await rect('#tSpeed'); await moveTo(sp.x, sp.y, 500); await ev(`__vc.ring(${sp.x}, ${sp.y})`); ui.push({ wall: Date.now(), kind: 'click' });
  await ev(`(function(){var s=document.querySelector('#tSpeed');s.value='2';s.dispatchEvent(new Event('change'));})()`);
  await moveTo(1300, 560, 700);
  await waitFor(`document.querySelector('#tLbl').textContent.indexOf('30 /')===0`, 25000, 100); await sleep(900);
  await cap('Línea de tiempo', 'Paso a paso o arrastrando', 'Anterior, reproducir, siguiente y control deslizante.');
  for (let i = 0; i < 3; i++) await clickSel('#tPrev', { after: 650, ms: 380 });
  for (let i = 0; i < 2; i++) await clickSel('#tNext', { after: 650, ms: 300 });
  await rangeDrag('#tRange', 29, 8, 2200); await sleep(500);
  await rangeDrag('#tRange', 8, 30, 2400); await sleep(700);

  // ---------------------------------------------------------------- 17. Explosión, ficha, aislar, rayos X
  await cap('Vista de explosión', 'Separa todas las piezas', 'Deja ver las uniones entre piezas vecinas.');
  await rangeDrag('#explode', 0, 0.9, 2600); await sleep(500);
  await dragPath({ x: 1500, y: 420 }, { x: 1150, y: 330 }, 1800); await sleep(1200);
  await dragPath({ x: 1150, y: 330 }, { x: 1500, y: 420 }, 1500); await sleep(500);
  await rangeDrag('#explode', 0.9, 0, 1800); await sleep(600);
  await cap('Ficha de la pieza', 'Toca una pieza para ver sus datos', 'Medidas, volumen, número de triángulos y piezas con las que encaja.');
  g = await grabPoint('piece_c2_r5'); await click(g.x, g.y, { ms: 600 }); await sleep(3400);
  await cap('Aislar', 'Solo esa pieza en pantalla', 'Para estudiarla de cerca, desde cualquier ángulo.');
  await clickSel('#sheet [data-a="iso"]', { after: 900 });
  await moveTo(960, 520, 400); await wheel(9, -120); await sleep(700);
  await dragPath({ x: 960, y: 520 }, { x: 1300, y: 470 }, 1800); await sleep(1000);
  await wheel(9, 120); await sleep(500);
  await clickSel('#eAll', { after: 1200 });
  await cap('Rayos X', 'Las demás piezas se vuelven transparentes', 'La pieza seleccionada queda sólida para ubicarla dentro del conjunto.');
  g = await grabPoint('piece_c3_r7'); await click(g.x, g.y, { ms: 600 }); await sleep(1000);
  await clickSel('#sheet [data-a="close"]', { after: 400 });
  await clickSel('#eX', { after: 1600 });
  await dragPath({ x: 1500, y: 450 }, { x: 1250, y: 420 }, 1600); await sleep(1100);
  await clickSel('#eX', { after: 700 });
  await cap('Ocultar pieza', 'Deja ver el hueco que ocupa', '«Mostrar todo» las vuelve a poner.');
  g = await grabPoint('piece_c1_r3'); if (g) { await click(g.x, g.y, { ms: 600 }); await sleep(900); await clickSel('#sheet [data-a="hide"]', { after: 1700 }); }
  await clickSel('#eAll', { after: 1000 });
  await cap('Vistas', 'Encuadres superior, lateral y general', 'El botón «Vista» los recorre uno a uno.');
  for (let i = 0; i < 3; i++) await clickSel('#eView', { after: 1900 });
  await clickSel('#eHome', { after: 1400 });

  // ---------------------------------------------------------------- 18. Inicio: biblioteca, estadísticas, configuración, RA, multijugador
  await cap('Mi biblioteca', 'El progreso queda guardado', 'Porcentaje completado, tiempo de juego y fecha de la última partida.');
  await hl('.lib', 8); await moveTo(1450, 470, 600); await sleep(3000); await hlOff();
  await cap('Estadísticas', 'Récords por modo y logros', 'Mejor tiempo, movimientos y errores de cada modo.');
  await clickSel('#mStats', { after: 4300 }); await clickSel('#sheet [data-a="close"]', { after: 400 });
  await cap('Configuración', 'Sonido, sombras y resolución', 'También permite borrar el progreso de este dispositivo.');
  await clickSel('#mSettings', { after: 1300 }); await clickSel('#cShadows', { after: 1300 }); await clickSel('#cShadows', { after: 1000 });
  await clickSel('#sheet [data-a="close"]', { after: 400 });
  await cap('Realidad aumentada', 'La maqueta a escala real', 'En el iPad, con el archivo MAQUETA_1930_UNIFICADA.usdz y el botón «AR».');
  await clickSel('#mAR', { after: 3900 }); await clickSel('#sheet [data-a="close"]', { after: 400 });
  await cap('Multijugador', 'Construcción cooperativa', 'Todavía no disponible: esta versión es para un jugador y funciona sin internet.');
  await clickSel('#mMulti', { after: 2900 }); await clickSel('#sheet [data-a="close"]', { after: 400 });

  // ---------------------------------------------------------------- 19. Contrarreloj
  await cap('Modo desafío', 'Contrarreloj y desafío experto', 'Dos formas de ponerse a prueba.');
  await clickSel('#mChallenge', { after: 2000 });
  await clickSel('.mode-card[data-m="contrarreloj"]', { after: 900 });
  await clickSel('.mode-card[data-m="contrarreloj"]', { after: 1500 });
  await cap('Contrarreloj', 'Cuentan tiempo, movimientos y errores', 'Al terminar se guarda el récord del modo.');
  await hl('.stats', 6); await sleep(2200); await hlOff();
  const ct = await ev('puzzleverse.ids()');
  await place(ct[0], { ms: 800 }); await sleep(800);
  await clickSel('#tPause', { after: 1300 }); await clickSel('#sheet [data-a="home"]', { after: 1000 });

  // ---------------------------------------------------------------- 20. Desafío experto
  await clickSel('#mChallenge', { after: 1000 });
  await clickSel('.mode-card[data-m="experto"]', { after: 900 });
  await clickSel('.mode-card[data-m="experto"]', { after: 1500 });
  await cap('Desafío experto', 'Sin pistas, siluetas ni contornos', 'El tablero queda liso y el encaje exige 3 cm y 12° de precisión.');
  await moveTo(900, 560, 500); await sleep(2600);
  await hl('#tHint', 6); await cap('Desafío experto', 'La pista está desactivada', 'Tampoco hay vista fantasma ni aviso verde al acercar la pieza.'); await sleep(2000); await hlOff();
  await place(ct[0], { ms: 1000 }); await sleep(900);
  await clickSel('#tPause', { after: 1200 }); await clickSel('#sheet [data-a="home"]', { after: 1000 });

  // ---------------------------------------------------------------- 21. Construcción guiada
  await clickSel('#mNew', { after: 900 });
  await clickSel('.mode-card[data-m="guiado"]', { after: 1600 });
  await cap('Construcción guiada', 'El asistente marca cada paso', 'Indica la pieza, cuánto girarla y su silueta azul en el tablero.');
  await hl('#guide', 6); await moveTo(900, 600, 500); await sleep(3300); await hlOff();
  await place(ct[0], { ms: 1000 }); await sleep(900);
  await cap('Construcción guiada', 'Paso 2 de 30', 'Al colocar una pieza, el asistente pasa a la siguiente y la selecciona.');
  await hl('#guide', 6); await sleep(1800); await hlOff();
  await place(ct[1], { ms: 1000 }); await sleep(1000);
  await clickSel('#tPause', { after: 1200 }); await clickSel('#sheet [data-a="home"]', { after: 1200 });
  await cap('Guardado automático', '«Continuar partida» retoma donde quedaste', 'El progreso se conserva en el navegador de cada dispositivo.');
  await hl('#mContinue', 6); await sleep(3000); await hlOff(); await capHide(); await sleep(700);
  await stopSeg();

  // ---------------------------------------------------------------- 22. iPad vertical (táctil)
  await ev('__vc.cursor(false)');
  await send('Emulation.setDeviceMetricsOverride', { width: 820, height: 1180, deviceScaleFactor: 1, mobile: true });
  await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  await sleep(900);
  await ev(`document.querySelector('#mContinue').click()`); await sleep(1800);
  await startSeg('s2_ipad', 820, 1180);
  await sleep(1800);
  const nx = ct[2];
  for (let i = 0; i < 4 && Math.abs(angNorm((await P(nx)).rot)) > 0.05; i++) { await tapSel(angNorm((await P(nx)).rot) > 0 ? '#tRotR' : '#tRotL', 650); }
  await sleep(400);
  g = await grabPoint(nx);
  if (g) { const pn = await P(nx); d = await destFor(nx, g, pn.target[0], pn.target[2]); await touchDrag(g, d, 1300); }
  await sleep(1600);
  await tapSel('#bSide', 2200); await tapSel('#bSide', 900);
  await tapSel('#tView', 1800); await tapSel('#tView', 1500);
  await tapSel('#tPause', 1300); await tapSel('#sheet [data-a="home"]', 2600);
  await stopSeg();

  // ---------------------------------------------------------------- 23. Teléfono
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  await sleep(1000);
  await startSeg('s3_phone', 390, 844);
  await sleep(1800);
  await ev(`__vc.swipe(195, 700, 220, 1200, '#home')`); await sleep(1600);
  await ev(`__vc.swipe(195, 250, 780, 900, '#home')`); await sleep(900);
  await tapSel('#mContinue', 2600);
  await tapSel('#tView', 1600);
  await tapSel('#tPause', 1200); await tapSel('#sheet [data-a="home"]', 1500);
  await stopSeg();

  // ---------------------------------------------------------------- 24. Cierre
  await send('Emulation.setTouchEmulationEnabled', { enabled: false });
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await sleep(900);
  await ev(`document.querySelector('#mExplore').click()`); await sleep(1500);
  await ev(`document.querySelector('#tClean').click(); document.querySelector('#showui').style.display='none';`); await sleep(800);
  await mm('mouseMoved', 1700, 540); cur = { x: 1700, y: 540 };
  await startSeg('s4_outro', 1920, 1080);
  await ev(`__vc.card('<p class="e">PUZZLEVERSE 3D AR</p><h1>Maqueta 1930</h1><div class="bar"></div><ul><li>30 piezas · 1 200 224 triángulos</li><li>Un solo archivo HTML, funciona sin conexión</li><li>4 modos de juego, galería 3D, estadísticas y logros</li></ul>', 'side')`);
  await mm('mousePressed', 1700, 540, 1);
  for (let i = 1; i <= 420; i++) { await mm('mouseMoved', 1700 - i * 1.6, 540, 1); await sleep(16); }
  await mm('mouseReleased', 1700 - 420 * 1.6, 540);
  await sleep(600);
  await ev('__vc.black(true)'); await sleep(1500);
  await stopSeg();
} catch (e) {
  failed = e; log('ERROR:', e.stack || e.message);
  if (seg) { try { await stopSeg(); } catch (e2) {} }
} finally {
  let snd = [];
  try { snd = await ev('window.__snd'); } catch (e) {}
  fs.writeFileSync(`${OUT}/registro.json`, JSON.stringify({ fps: FPS, segments, snd, ui, error: failed ? String(failed.message) : null }, null, 1));
  log('registro guardado:', segments.length, 'segmentos,', snd.length, 'notas,', ui.length, 'clics');
  await b.close();
  process.exit(failed ? 1 : 0);
}
