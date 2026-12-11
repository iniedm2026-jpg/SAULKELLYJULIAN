// V4.1 · Prueba de la pantalla de carga, el menú principal y las transiciones menú ↔ juego.
// Uso: node pruebas/prueba_inicio.mjs [ancho] [alto] [carpeta]      (por defecto 1920 1080 Capturas_V4/inicio)
//      ML_NOSHOT=1 node pruebas/prueba_inicio.mjs   → mide tirones sin capturas que detengan el renderizado
// Comprueba: progreso real y monótono, 100 % solo al final, aparición del menú sobre la escena en vivo, las 8 opciones,
// teclado, transición "Iniciar recorrido" sin saltos de cámara, pulsaciones repetidas, regreso al menú y demás modos.
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const W = +(process.argv[2] || 1920), H = +(process.argv[3] || 1080);
const root = path.resolve(path.dirname(url.fileURLToPath(import.meta.url)), '..');
const out = path.resolve(process.argv[4] || path.join(root, 'Capturas_V4', 'inicio'));
fs.mkdirSync(out, { recursive: true });
const tag = `${W}x${H}`;
let fails = 0; const lines = [];
const ok = (c, m) => { lines.push(`  ${c ? 'OK   ' : 'FALLA'} ${m}`); console.log(lines.at(-1)); if (!c) fails++; };
const log = m => { lines.push(m); console.log(m); };

const b = await launch({ width: W, height: H, headless: true, port: 9371 });
// ML_NOSHOT=1: sin capturas durante las transiciones (cada captura detiene el renderizado y falsearía la medición de tirones)
const NOSHOT = process.env.ML_NOSHOT === '1';
const shot = async f => { if (!NOSHOT) await b.shot(f); };
const t0 = Date.now();
await b.goto(url.pathToFileURL(path.join(root, 'MIRAFLORES_LOCKS.html')).href);
// ---- carga: muestreo del progreso mostrado (transformación real de la barra) y del mensaje
const samples = []; const shots = new Set();
let visto = false;     // v1.6: con el HTML de 37 MB la pantalla de carga tarda en existir; antes de verla no hay «fin de carga»
while (Date.now() - t0 < 120000) {
  const s = await b.eval(`(() => { const f = document.querySelector('.c2-relleno'), t = document.querySelector('.c2-texto'), c = document.querySelector('#carga');
    if (!f) return { gone: true, flow: window.__mira?.flow };
    const m = getComputedStyle(f).transform, sx = m && m !== 'none' ? +m.split('(')[1].split(',')[0] : 0;
    return { sx, text: t.textContent, saliendo: c.classList.contains('saliendo'), completa: c.classList.contains('completa'), fin: c.dataset.fin === '1', flow: window.__mira?.flow || 'LOADING' }; })()`);
  s.t = (Date.now() - t0) / 1000;
  if (s.gone && !visto && s.flow !== 'MAIN_MENU') { await b.sleep(50); continue; }
  if (!s.gone && !visto) { visto = true; console.log(`   pantalla de carga visible a los ${s.t.toFixed(1)} s de abrir la página`); }
  samples.push(s);
  for (const at of [1.2, 3.0, 4.6]) if (s.t >= at && !shots.has(at) && !s.gone) { shots.add(at); await b.shot(path.join(out, `${tag}_carga_${String(at).replace('.', '_')}s.jpg`)); }
  if (s.completa && !shots.has('fin')) { shots.add('fin'); await b.sleep(250); await b.shot(path.join(out, `${tag}_carga_100.jpg`)); }
  if (s.saliendo && !shots.has('sal')) { shots.add('sal'); await b.sleep(700); await b.shot(path.join(out, `${tag}_transicion_carga_menu.jpg`)); }
  if (s.gone || s.flow === 'MAIN_MENU') break;
  await b.sleep(120);
}
const loadSamples = samples.filter(s => !s.gone);
let mono = true; for (let i = 1; i < loadSamples.length; i++) if (loadSamples[i].sx < loadSamples[i - 1].sx - 1e-4) mono = false;
const firstFull = loadSamples.find(s => s.sx > 0.999);
const texts = [...new Set(loadSamples.map(s => s.text))];
log(`1. Pantalla de carga (${tag}) · ${loadSamples.length} muestras · mensajes: ${texts.join(' | ')}`);
ok(mono, 'La barra nunca retrocede');
ok(!firstFull || firstFull.fin, `El 100 % solo se muestra al terminar la carga (${firstFull ? 'a los ' + firstFull.t.toFixed(1) + ' s' : 'sin muestra exacta del 100 %'})`);
ok(texts.length >= 6 && texts.some(t => /Bienvenido/.test(t)), `Los mensajes siguen las fases reales (${texts.length} distintos)`);
await b.waitFor('window.__mira && window.__mira.ready', 120000);
const load = await b.eval('[window.__mira.loadTotal, (performance.now() / 1000).toFixed(1)]');
log(`   carga del mundo ${load[0]} ms · menú interactivo a los ${load[1]} s de abrir la página`);
await b.sleep(1800);
await b.shot(path.join(out, `${tag}_menu.jpg`));
const E = js => b.eval(`(() => { const a = window.__mira; ${js} })()`);
// ---- menú
const menu = await E(`return { labels: [...document.querySelectorAll('#menu .m2-op .b')].map(e => e.textContent), vis: !document.querySelector('#menu').classList.contains('oculto'), state: a.state, flow: a.flow, sel: a.ui.menu.sel, cam: a.camera.position.toArray() }`);
log(`2. Menú: ${menu.labels.join(' · ')}`);
ok(menu.labels.join('|') === 'Iniciar recorrido|Exploración libre|Vista aérea|Tránsito de ejemplo|Configuración gráfica|Controles|Salir', 'Las 7 opciones (V4.3: se retiró «Vistas de referencia»; el resto en el orden de la imagen aprobada)');
ok(await E(`return !document.querySelector('[data-a="refviews"]') && ![...document.querySelectorAll('#menu *')].some(e => /Vistas de referencia/.test(e.textContent))`), 'UI-01: no queda tarjeta, icono ni elemento oculto clicable de «Vistas de referencia»');
const nav = await E(`const m = a.ui.menu, out = []; for (let i = 0; i < 8; i++) { m.move(1); out.push(m.sel); } m.select(0); return out;`);
ok(nav.join(',') === '1,2,3,4,5,6,0,1', `UI-01: navegación con teclado por las 7 opciones con vuelta al inicio (${nav.join(',')})`);
ok(menu.vis && menu.state === 'menu' && menu.flow === 'MAIN_MENU' && menu.sel === 0, 'Menú visible con "Iniciar recorrido" seleccionado');
await b.sleep(1500);
const cam2 = await E(`return a.camera.position.toArray()`);
const drift = Math.hypot(cam2[0] - menu.cam[0], cam2[1] - menu.cam[1], cam2[2] - menu.cam[2]);
ok(drift > 0.05 && drift < 15, `La cámara del menú se mueve lenta y continuamente (${drift.toFixed(2)} m en 1,5 s)`);
const keys = async (...codes) => { for (const c of codes) { await b.eval(`dispatchEvent(new KeyboardEvent('keydown', { code: '${c}', key: '${c}' }))`); await b.sleep(120); } };
await keys('ArrowDown', 'ArrowDown'); const s2 = await E('return a.ui.menu.sel');
await keys('ArrowUp', 'ArrowUp', 'ArrowUp'); const s3 = await E('return a.ui.menu.sel');
await keys('ArrowDown');
ok(s2 === 2 && s3 === 6 && (await E(`return a.ui.menu.sel`)) === 0, `Teclado: flechas recorren las 7 opciones con ciclo (2 → ${s2}; 6 → ${s3})`);
// registro de la cámara cuadro a cuadro (saltos de posición u orientación)
await b.eval(`(() => { const a = window.__mira; window.__camlog = []; const f = () => { const c = a.camera; window.__camlog.push([performance.now(), ...c.position.toArray(), ...c.getWorldDirection(c.position.clone()).toArray(), a.state, a.flow]); if (window.__camlog.length < 4000) requestAnimationFrame(f); }; requestAnimationFrame(f); })()`);
const jumps = async (label) => {
  const L = await b.eval('window.__camlog.splice(0)');
  let maxD = 0, maxA = 0;
  for (let i = 1; i < L.length; i++) {
    const [, x0, y0, z0, a0, b0, c0] = L[i - 1], [, x1, y1, z1, a1, b1, c1] = L[i];
    maxD = Math.max(maxD, Math.hypot(x1 - x0, y1 - y0, z1 - z0));
    maxA = Math.max(maxA, Math.acos(Math.min(1, a0 * a1 + b0 * b1 + c0 * c1)) * 180 / Math.PI);
  }
  ok(maxD < 40 && maxA < 12, `${label}: sin saltos de cámara (${L.length} cuadros; máx. ${maxD.toFixed(1)} m y ${maxA.toFixed(1)}° por cuadro)`);
  const dts = L.slice(1).map((r, i) => r[0] - L[i][0]).sort((x, y) => x - y), p95 = dts[Math.floor(dts.length * 0.95)] || 0, mx = dts.at(-1) || 0;
  const spikes = L.slice(1).map((r, i) => [r[0] - L[i][0], (r[0] - L[0][0]) / 1000, r[7], r[8], r.slice(1, 4).map(v => Math.round(v))]).filter(x => x[0] > 50);
  if (spikes.length) log(`   cuadros > 50 ms: ${spikes.map(([d, t, st, fl, p]) => `${d.toFixed(0)} ms a ${t.toFixed(1)} s (${st}/${fl}, cámara ${p.join(',')})`).join(' · ')}`);
  if (!NOSHOT) { log(`   ${label}: cuadro p95 ${p95.toFixed(1)} ms, máximo ${mx.toFixed(1)} ms (con capturas de pantalla, que detienen el renderizado: los tirones se evalúan con ML_NOSHOT=1)`); return L; }
  ok(mx < 120, `${label}: sin congelamientos (cuadro p95 ${p95.toFixed(1)} ms, máximo ${mx.toFixed(1)} ms, ${dts.filter(x => x > 50).length} cuadros > 50 ms)`);
  return L;
};
// ---- Iniciar recorrido (con doble pulsación)
log('3. Iniciar recorrido');
await E(`document.querySelector('#menu [data-a="tour"]').click(); document.querySelector('#menu [data-a="tour"]').click();`);
await b.sleep(350); await shot(path.join(out, `${tag}_recorrido_0_interfaz_saliendo.jpg`));
await b.sleep(1500); await shot(path.join(out, `${tag}_recorrido_1_camara_viaja.jpg`));
await b.sleep(2800); await shot(path.join(out, `${tag}_recorrido_2_descenso.jpg`));
await b.sleep(3400); await shot(path.join(out, `${tag}_recorrido_3_compuertas_inferiores.jpg`));
const tr = await E(`return { state: a.state, flow: a.flow, keys: a.cine.keys.length, menu: (() => { const cs = getComputedStyle(document.querySelector('#menu')); return !a.ui.menu.visible && (cs.visibility === 'hidden' || cs.display === 'none'); })(), cap: document.querySelector('#leyenda')?.textContent || '' }`);
ok(tr.state === 'tour' && tr.flow === 'PLAYING' && tr.menu, `El recorrido está en marcha y el menú oculto (estado ${tr.state}, ${tr.keys} tramos)`);
ok(tr.keys === 10, 'La doble pulsación no inicia dos transiciones (un solo recorrido con el punto de partida del menú)');
await jumps('Menú → recorrido');
// ---- volver al menú desde el juego
log('4. Regreso al menú');
await E(`a.cine.stop(); a.state = 'play'; a.toMenu();`);
await b.sleep(900); await shot(path.join(out, `${tag}_regreso_menu_vuelo.jpg`));
await b.waitFor(`window.__mira.flow === 'MAIN_MENU' && window.__mira.state === 'menu'`, 15000);
await b.sleep(1600);
ok(await E(`const cs = getComputedStyle(document.querySelector('#menu')); return a.ui.menu.visible && cs.visibility === 'visible' && cs.display !== 'none'`), 'El menú reaparece sobre la escena tras el vuelo de regreso');
await jumps('Juego → menú');
// ---- demás modos desde el menú
const fromMenu = async (act, cond, label, nombre) => {
  await b.waitFor(`window.__mira.flow === 'MAIN_MENU'`, 15000); await b.sleep(400);
  await E(`document.querySelector('#menu [data-a="${act}"]').click();`);
  await b.waitFor(`window.__mira.flow === 'PLAYING' || window.__mira.ui.panelKind`, 15000); await b.sleep(900);
  const st = await E(`return { s: a.state, c: a.camMode, p: a.ui.panelKind, f: a.flow }`);
  if (nombre) await shot(path.join(out, `${tag}_${nombre}.jpg`));
  ok(cond(st), `${label} (estado ${st.s}, cámara ${st.c}, panel ${st.p || '—'})`);
  await jumps(label);
};
log('5. Otros modos');
await fromMenu('free', s => s.s === 'play' && s.c === 'tp', 'Exploración libre: vuelo hasta el personaje y control en 3.ª persona', 'exploracion_libre');
await E(`a.toMenu();`);
await fromMenu('aerial', s => s.s === 'play' && s.c === 'aerial', 'Vista aérea: vuelo hasta la órbita aérea', 'vista_aerea');
await E(`a.toMenu();`);
await fromMenu('transit', s => s.s === 'play' && s.p === 'transito', 'Tránsito de ejemplo: vuelo y panel del tránsito', 'transito');
await E(`a.ui.closePanel(); a.toMenu();`);
await b.waitFor(`window.__mira.flow === 'MAIN_MENU'`, 15000); await b.sleep(500);
for (const [act, kind] of [['graphics', 'graficos'], ['controls', 'controles']]) {
  await E(`document.querySelector('#menu [data-a="${act}"]').click();`); await b.sleep(400);
  const st = await E(`return { p: a.ui.panelKind, s: a.state }`);
  if (act === 'graphics') await shot(path.join(out, `${tag}_menu_configuracion.jpg`));
  ok(st.p === kind && st.s === 'menu', `${act === 'graphics' ? 'Configuración gráfica' : 'Controles'}: panel sobre el menú en vivo`);
  await E(`a.ui.closePanel()`);
}
await E(`document.querySelector('#menu [data-a="exit"]').click();`); await b.sleep(600);
ok((await E('return a.state')) === 'menu', 'Salir: intenta cerrar la ventana (en una pestaña normal muestra el aviso) sin romper el menú');
const errs = b.logs.filter(l => /error|excep/i.test(l));
ok(errs.length === 0, `Consola sin errores (${b.logs.length} mensajes)${errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''}`);
log(fails ? `RESULTADO: ${fails} comprobaciones fallidas` : 'RESULTADO: todas las comprobaciones superadas');
fs.writeFileSync(path.join(out, `resultado_${tag}.txt`), lines.join('\n') + '\n');
await b.close();
process.exit(fails ? 1 : 0);
