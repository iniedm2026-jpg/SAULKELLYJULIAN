// V3 · Medición de rendimiento: FPS medio, tiempo de cuadro (media y percentil 95), llamadas de dibujo y triángulos
// por nivel de calidad en varias vistas. El navegador sin ventana limita a la frecuencia de la pantalla (60 Hz).
// Uso: node pruebas/rendimiento.mjs [HTML] [salida.md]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs'; import os from 'node:os';
import { launch } from './cdp.mjs';
import { PRELUDE } from './vistas_errores.mjs';
import { VISTAS_V3 as V3 } from './vistas_v3.mjs';
import { VISTAS_V42 } from './vistas_v42.mjs';
const VISTAS_V3 = { ...V3, ...VISTAS_V42 };

const html = process.argv[2] || 'MIRAFLORES_LOCKS.html';
const out = process.argv[3] || path.join('Documentacion', 'RENDIMIENTO_V4_2.md');
const b = await launch({ width: 1600, height: 900, headless: true, port: 9349 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true'); await b.eval(PRELUDE); await b.sleep(1500);
const gpu = await b.eval(`(() => { const gl = window.__mira.renderer.r.getContext(); const e = gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'desconocida'; })()`);
const load = await b.eval('window.__mira.loadTotal');
const views = ['general', 'cvm_110435', 'aerea_2023', 'sur', 'vertedero', 'viaducto', 'cocoli_aerea'];   // V4: + vertedero y viaducto · V4.2: + Cocolí
const rows = [];
for (const preset of ['bajo', 'medio', 'alto', 'ultra']) {
  await b.eval(`window.__mira.action('preset', { p: '${preset}' })`); await b.sleep(1500);
  for (const v of views) {
    await b.eval(VISTAS_V3[v]); await b.sleep(1800);
    const r = await b.eval(`new Promise(res => { const a = window.__mira, ts = []; let last = performance.now(), calls = 0, tris = 0; const info = a.renderer.r.info; info.autoReset = false; info.reset();
      const f = () => { const n = performance.now(); ts.push(n - last); last = n; calls = info.render.calls; tris = info.render.triangles; info.reset();
        if (ts.length < 300) requestAnimationFrame(f); else {
        info.autoReset = true; ts.shift(); const s = [...ts].sort((x, y) => x - y), mean = ts.reduce((p, q) => p + q, 0) / ts.length;
        res({ fps: 1000 / mean, mean, p95: s[Math.floor(s.length * 0.95)], calls, tris }); } };
      requestAnimationFrame(f); })`);
    rows.push({ preset, v, ...r });
    console.log(`${preset.padEnd(6)} ${v.padEnd(12)} ${r.fps.toFixed(1)} FPS · ${r.mean.toFixed(2)} ms (p95 ${r.p95.toFixed(2)} ms) · ${r.calls} llamadas · ${(r.tris / 1e6).toFixed(2)} M triángulos`);
  }
}
await b.eval(`window.__mira.action('preset', { p: 'alto' })`);
const md = `# Rendimiento medido · MIRAFLORES LOCKS ${process.env.ML_VER || 'V4'} (${path.basename(path.dirname(path.resolve(html)))})

- Fecha: ${new Date().toISOString().slice(0, 10)} · Equipo: ${os.cpus()[0].model.trim()}, ${Math.round(os.totalmem() / 2 ** 30)} GB RAM · GPU (WebGL): ${gpu}
- Navegador: Microsoft Edge sin ventana (CDP), 1600×900, \`pruebas/rendimiento.mjs\`. 300 cuadros por medición.
- Modo: ${process.env.ML_UNCAP === '1' ? '**sin límite de cuadros** (sin sincronización vertical): los FPS reflejan el coste real' : 'con sincronización vertical (60 Hz)'}.
- Carga del mundo: ${load} ms (desde el inicio del motor hasta "Listo"; el total con lectura de la página es mayor).
- El tiempo de cuadro p95 indica la estabilidad. Medido solo en este equipo; en GPU más modestas use Medio o Bajo.
- Llamadas de dibujo y triángulos incluyen sombras y posproceso de un cuadro completo.

| Calidad | Vista | FPS | Cuadro medio (ms) | Cuadro p95 (ms) | Llamadas de dibujo | Triángulos |
|---|---|---|---|---|---|---|
${rows.map(r => `| ${r.preset} | ${r.v} | ${r.fps.toFixed(1)} | ${r.mean.toFixed(2)} | ${r.p95.toFixed(2)} | ${r.calls} | ${(r.tris / 1e6).toFixed(2)} M |`).join('\n')}
`;
fs.writeFileSync(out, md);
console.log('escrito', out);
await b.close();
