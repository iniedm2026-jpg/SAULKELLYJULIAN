// v1.6 · sonda de desarrollo: llamadas de dibujo y triángulos con las piezas detalladas del actuador visibles u ocultas
import path from 'node:path'; import url from 'node:url';
import { launch } from './cdp.mjs';
import { PRELUDE } from './vistas_errores.mjs';
import { VISTAS_V3 as V3 } from './vistas_v3.mjs';
import { VISTAS_V42 } from './vistas_v42.mjs';
const V = { ...V3, ...VISTAS_V42 };
const b = await launch({ width: 1600, height: 900, headless: true, port: 9367 });
await b.goto(url.pathToFileURL(path.resolve(process.argv[2])).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true'); await b.eval(PRELUDE); await b.sleep(1500);
const medir = () => b.eval(`new Promise(res => { const a = window.__mira, info = a.renderer.r.info; info.autoReset = false; info.reset(); requestAnimationFrame(() => { info.reset(); requestAnimationFrame(() => { const r = { calls: info.render.calls, tris: info.render.triangles }; info.autoReset = true; res(r); }); }); })`);
const vis = on => b.eval(`(() => { const g = window.__mira.gates; for (const it of g.leaves) for (const o of Object.values(it.parts.det || {})) o.visible = ${on}; for (const l of Object.values(g.instancias || {})) for (const e of l) e.im.visible = ${on}; })()`);
for (const v of ['general', 'cvm_110435', 'aerea_2023', 'sur']) {
  await b.eval(V[v]); await b.sleep(1800);
  await vis(true); await b.sleep(300); const a = await medir();
  await vis(false); await b.sleep(300); const c = await medir(); await vis(true);
  console.log(v.padEnd(12), 'con piezas', a.calls, 'llamadas', (a.tris / 1e6).toFixed(2), 'M tri · sin piezas', c.calls, (c.tris / 1e6).toFixed(2), '· diferencia', a.calls - c.calls, 'llamadas', ((a.tris - c.tris) / 1e6).toFixed(3), 'M tri');
}
await b.close();
