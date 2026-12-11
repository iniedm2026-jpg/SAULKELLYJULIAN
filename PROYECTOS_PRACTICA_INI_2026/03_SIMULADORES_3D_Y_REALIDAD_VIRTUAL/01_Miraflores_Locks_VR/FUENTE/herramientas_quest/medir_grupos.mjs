import { launch } from 'file:///D:/ClaudeTemp/MirafloresVR/trabajo/CODIGO_FUENTE/pruebas/cdp.mjs';
import url from 'node:url';
const b = await launch({ width: 1600, height: 900, port: 9344 });
await b.goto(url.pathToFileURL('D:/ClaudeTemp/MirafloresVR/trabajo/CODIGO_FUENTE/MIRAFLORES_LOCKS.html').href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval(`(() => { const a = window.__mira; a.startFree(); a.setCam('fp'); a.player.spawn(a.camera.position.clone().set(47, 19.5, -120), Math.PI / 2, 0); return 1; })()`);
await b.sleep(3000);
const txt = await b.eval(`(() => {
  const a = window.__mira, r = a.renderer.r, out = [];
  for (const o of a.scene.children) { let m = 0; o.traverse(x => { if ((x.isMesh || x.isLine || x.isPoints) && x.visible) m++; }); out.push([o.name || o.type, m]); }
  out.sort((x, y) => y[1] - x[1]);
  r.info.autoReset = true; r.render(a.scene, a.camera);
  const vista = r.info.render.calls;
  return { vista, grupos: out.slice(0, 25) };
})()`);
console.log('llamadas en una vista (sin posproceso):', txt.vista);
for (const [n, m] of txt.grupos) console.log(String(m).padStart(6), n);
await b.close();
