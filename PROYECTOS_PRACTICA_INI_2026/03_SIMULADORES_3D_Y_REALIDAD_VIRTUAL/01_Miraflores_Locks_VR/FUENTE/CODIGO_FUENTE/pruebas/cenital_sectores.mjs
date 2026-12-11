// V4 · Vistas cenitales ortográficas del juego por sectores (una sola carga del juego para todos los sectores).
// Uso: node pruebas/cenital_sectores.mjs <HTML> <carpeta_salida> <sufijo> [ids separados por coma]
// Salida: <carpeta>/<id>_<sufijo>.jpg con el mismo marco y escala que herramientas/comparar_planta.py.
import path from 'node:path';
import url from 'node:url';
import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, outDir, tag = 'juego', only] = process.argv.slice(2);
const here = path.dirname(url.fileURLToPath(import.meta.url));
let list = JSON.parse(fs.readFileSync(path.join(here, 'sectores.json'), 'utf8')).sectores;
if (only) { const ids = only.split(','); list = list.filter(s => ids.includes(s.id)); }
fs.mkdirSync(outDir, { recursive: true });
const t0 = Date.now();
const b = await launch({ width: 1600, height: 900, headless: true, port: 9345 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 240000);
await b.eval('window.__mira.testMode = true');
await b.sleep(1500);
for (const s of list) {
  const data = await b.eval(`(() => {
    const a = window.__mira, r = a.renderer.r, [x0, x1, z0, z1, mpp] = [${s.x0}, ${s.x1}, ${s.z0}, ${s.z1}, ${s.mpp}];
    const W = Math.round((x1 - x0) / mpp), H = Math.round((z1 - z0) / mpp);
    a.cine.stop(); a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showHud(false);
    if (a.camMode !== 'aerial') a.setCam('aerial');
    a.orbit.set(a.orbit.target.clone().set((x0 + x1) / 2, 0, (z0 + z1) / 2), 600, 0, 1.2, true);
    a.frame();
    const cam = a.camera.clone();
    cam.position.set((x0 + x1) / 2, 2500, (z0 + z1) / 2); cam.up.set(0, 0, -1); cam.lookAt((x0 + x1) / 2, 0, (z0 + z1) / 2); cam.updateMatrixWorld(true);
    cam.projectionMatrix.makeOrthographic(-(x1 - x0) / 2, (x1 - x0) / 2, (z1 - z0) / 2, -(z1 - z0) / 2, 10, 4000);
    cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const fog = a.scene.fog; a.scene.fog = null;
    const pr = r.getPixelRatio(); r.setPixelRatio(1); r.setSize(W, H, false);
    r.render(a.scene, cam);
    const d = r.domElement.toDataURL('image/jpeg', 0.92);
    a.scene.fog = fog; r.setPixelRatio(pr); a.renderer.resize();
    return d;
  })()`);
  const f = path.join(outDir, `${s.id}_${tag}.jpg`);
  fs.writeFileSync(f, Buffer.from(data.split(',')[1], 'base64'));
  console.log('ok', f);
}
const errs = b.logs.filter(l => /error|excep/i.test(l));
console.log(`sectores: ${list.length} · ${((Date.now() - t0) / 1000).toFixed(1)} s · errores de consola: ${errs.length}`, errs.slice(0, 5));
await b.close();
