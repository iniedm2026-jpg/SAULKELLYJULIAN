// V5.0 · Interfaz en varias resoluciones: en juego (HUD + minimapa) y con el mapa completo abierto. Comprueba que el
// minimapa, su rótulo, los botones del HUD y la brújula queden dentro de la ventana y que el minimapa no tape los
// botones. Guarda capturas por resolución. Uso: node pruebas/prueba_resoluciones.mjs <HTML> <carpeta> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
const [html, dir, out] = process.argv.slice(2);
fs.mkdirSync(dir, { recursive: true });
const R = {};
for (const [w, h] of [[1280, 720], [1366, 768], [1920, 1080], [2560, 1440]]) {
  const b = await launch({ width: w, height: h, headless: true, port: 9381 });
  await b.goto(url.pathToFileURL(path.resolve(html)).href);
  await b.waitFor('window.__mira && window.__mira.ready', 300000);
  await b.eval(`(() => { const a = window.__mira; a.ui.showMenu(false); a.startFree(); })()`);
  await b.sleep(2500);
  const chk = await b.eval(`(() => {
    const r = s => { const e = document.querySelector(s); if (!e) return null; const q = e.getBoundingClientRect(); return { x: q.left, y: q.top, w: q.width, h: q.height }; };
    const W = innerWidth, H = innerHeight, inside = q => q && q.x >= 0 && q.y >= 0 && q.x + q.w <= W + 0.5 && q.y + q.h <= H + 0.5;
    const mm = r('#minimapa'), info = r('#minimapa .mm-info'), bot = r('.hud-botones'), bru = r('#brujula');
    const ov = (a, b) => a && b && a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
    return { ventana: [W, H], minimapa: mm, minimapa_dentro: inside(mm) && inside(info), botones_dentro: inside(bot), brujula_dentro: inside(bru), solape_minimapa_botones: ov(info, bot) || ov(mm, bot) };
  })()`);
  await b.shot(path.join(dir, `${w}x${h}_juego.jpg`));
  await b.eval('window.__mira.minimap.toggleBig(true)'); await b.sleep(700);
  chk.mapa_completo_dentro = await b.eval(`(() => { const q = document.querySelector('#mapa-completo').getBoundingClientRect(); return q.left >= 0 && q.top >= 0 && q.right <= innerWidth && q.bottom <= innerHeight; })()`);
  await b.shot(path.join(dir, `${w}x${h}_mapa.jpg`));
  chk.errores = b.logs.filter(l => /error|excep/i.test(l)).slice(0, 4);
  chk.ok = chk.minimapa_dentro && chk.botones_dentro && chk.brujula_dentro && !chk.solape_minimapa_botones && chk.mapa_completo_dentro && !chk.errores.length;
  R[`${w}x${h}`] = chk; console.log(w + 'x' + h, JSON.stringify(chk));
  await b.close();
}
if (out) fs.writeFileSync(out, JSON.stringify(R, null, 1));
