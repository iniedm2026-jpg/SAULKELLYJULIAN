// v1.6 · rendimiento en las zonas nuevas: vestíbulo de PE-3 con la puerta metálica, nicho PC-4 y entorno de exploración
// (sala de acceso, corredor, sala de máquinas). FPS medio, p95 del tiempo de cuadro, llamadas de dibujo y triángulos.
// Uso (sin límite de cuadros): ML_UNCAP=1 node pruebas/rendimiento_v16.mjs <HTML> <salida.md>
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs'; import os from 'node:os';
import { launch } from './cdp.mjs';

const [html, out] = process.argv.slice(2);
const b = await launch({ width: 1600, height: 900, headless: true, port: 9347 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval(`(() => { const a = window.__mira; a.testMode = true; a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showPause(false); a.setCam('fp'); })()`);
const gpu = await b.eval(`(() => { const gl = window.__mira.renderer.r.getContext(); const e = gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'desconocida'; })()`);
const vistas = [
  ['PE-3 vestíbulo y puerta', false, [48.9, 15.6, -38.1], -Math.PI / 2 + 0.12, 0.05],
  ['Galería PC-4 hacia el nicho', false, [-0.7, 15.6, -23.0], Math.PI, -0.1],
  ['Nicho PC-4 (actuador y mamparo)', false, [-0.9, 15.8, -20.85], 2.6, 0.12],
  ['Nicho PC-4 (grupo y gabinete)', false, [-2.2, 16.0, -18.6], 2.9, -0.15],
  ['Entorno: sala de acceso A-01', true, [0.0, 0, 5.6], 0, 0.02],
  ['Entorno: corredor A', true, [0.0, 0, -2.5], 0, 0],
  ['Entorno: sala de máquinas', true, [-3.4, -3.96, -6.8], 2.6, 0.12],
];
const medir = () => b.eval(`new Promise(res => { const a = window.__mira, ts = []; let last = performance.now(), calls = 0, tris = 0; const info = a.renderer.r.info; info.autoReset = false; info.reset();
  const f = () => { const n = performance.now(); ts.push(n - last); last = n; calls = info.render.calls; tris = info.render.triangles; info.reset();
    if (ts.length < 300) requestAnimationFrame(f); else { info.autoReset = true; ts.shift(); const s = [...ts].sort((x, y) => x - y), mean = ts.reduce((p, q) => p + q, 0) / ts.length;
      res({ fps: 1000 / mean, mean, p95: s[Math.floor(s.length * 0.95)], calls, tris }); } };
  requestAnimationFrame(f); })`);
const rows = [];
for (const preset of ['alto', 'ultra']) {
  await b.eval(`window.__mira.action('preset', { p: '${preset}' })`); await b.sleep(1500);
  for (const [nombre, dentro, [x, y, z], yaw, pitch] of vistas) {
    await b.eval(`(async () => {
      const a = window.__mira, P = a.player, V = P.pos.constructor, E = a.exploracion;
      if (${dentro} && !E.inside) { E.enter(); for (let i = 0; i < 100 && !E.inside; i++) await new Promise(r => setTimeout(r, 50)); await new Promise(r => setTimeout(r, 1200)); }
      if (!${dentro} && E.inside) { E.forceExit(); await new Promise(r => setTimeout(r, 1200)); }
      a.setCam('fp'); P.spawn(new V(${x}, ${y}, ${z}), ${yaw}, 0); P.vel.set(0, 0, 0); P.yaw = ${yaw}; P.pitch = ${pitch};
      await new Promise(r => setTimeout(r, 2500));
    })()`);
    const r = await medir(); rows.push({ preset, nombre, ...r });
    console.log(`${preset.padEnd(6)} ${nombre.padEnd(34)} ${r.fps.toFixed(1)} FPS · ${r.mean.toFixed(2)} ms (p95 ${r.p95.toFixed(2)}) · ${r.calls} llamadas · ${(r.tris / 1e6).toFixed(2)} M tri`);
  }
}
await b.eval(`(() => { const a = window.__mira; if (a.exploracion.inside) a.exploracion.forceExit(); a.action('preset', { p: 'alto' }); })()`);
const md = `# Rendimiento en las zonas nuevas de la v1.6

- Fecha: ${new Date().toISOString().slice(0, 10)} · Equipo: ${os.cpus()[0].model.trim()}, ${Math.round(os.totalmem() / 2 ** 30)} GB RAM · GPU (WebGL): ${gpu}
- Navegador sin ventana (CDP), 1600×900, \`pruebas/rendimiento_v16.mjs\`. 300 cuadros por medición; jugador en 1.ª persona.
- Modo: ${process.env.ML_UNCAP === '1' ? '**sin límite de cuadros** (los FPS reflejan el coste real)' : 'con sincronización vertical (60 Hz)'}.

| Calidad | Vista | FPS medio | Cuadro medio (ms) | p95 (ms) | Llamadas de dibujo | Triángulos (M) |
|---|---|---:|---:|---:|---:|---:|
${rows.map(r => `| ${r.preset} | ${r.nombre} | ${r.fps.toFixed(1)} | ${r.mean.toFixed(2)} | ${r.p95.toFixed(2)} | ${r.calls} | ${(r.tris / 1e6).toFixed(2)} |`).join('\n')}
`;
if (out) fs.writeFileSync(out, md);
await b.close();
