// v1.6 fases · TIRONES DURANTE LA CARGA: mide desde el primer instante las tareas largas del hilo principal (>50 ms) y los
// huecos entre cuadros (requestAnimationFrame) mientras carga el juego y durante los primeros segundos del menú.
// Uso: node pruebas/carga_tirones.mjs <HTML> [segundos_de_menu=8]
import path from 'node:path'; import url from 'node:url';
import { launch } from './cdp.mjs';
const [html, segs = '8'] = process.argv.slice(2);
const b = await launch({ width: 1600, height: 900, headless: true, port: 9377 });
await b.send('Page.addScriptToEvaluateOnNewDocument', { source: `
  window.__tir = { largas: [], huecos: [], t0: performance.now(), listo: null };
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) window.__tir.largas.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true }); } catch (e) {}
  (function bucle(prev) { requestAnimationFrame(t => { if (prev) { const d = t - prev; if (d > 50) window.__tir.huecos.push([Math.round(prev), Math.round(d)]); } bucle(t); }); })(0);
` });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
const tl = await b.eval('performance.now()');
await new Promise(r => setTimeout(r, +segs * 1000));
const r = await b.eval(`(() => { const T = window.__tir, tl = ${tl};
  const resumen = (arr, a, z) => { const s = arr.filter(([t]) => t >= a && t < z); return { n: s.length, total_ms: s.reduce((x, [, d]) => x + d, 0), max_ms: s.reduce((x, [, d]) => Math.max(x, d), 0), mayores: s.sort((p, q) => q[1] - p[1]).slice(0, 6) }; };
  return { listo_ms: Math.round(tl), carga: { tareas_largas: resumen(T.largas, 0, tl), huecos_entre_cuadros: resumen(T.huecos, 0, tl) }, menu: { tareas_largas: resumen(T.largas, tl, 1e12), huecos_entre_cuadros: resumen(T.huecos, tl, 1e12) } }; })()`);
const carga = b.logs.find(l => /Carga:/.test(l));
await b.close();
const f = o => `n ${o.n} · total ${o.total_ms} ms · máx ${o.max_ms} ms · mayores ${o.mayores.map(([t, d]) => d + "@" + t).join(" ")}`;
console.log("listo a los", r.listo_ms, "ms"); console.log("CARGA  tareas largas:", f(r.carga.tareas_largas)); console.log("CARGA  huecos entre cuadros:", f(r.carga.huecos_entre_cuadros)); console.log("MENÚ   tareas largas:", f(r.menu.tareas_largas)); console.log("MENÚ   huecos entre cuadros:", f(r.menu.huecos_entre_cuadros)); console.log(carga || "");
