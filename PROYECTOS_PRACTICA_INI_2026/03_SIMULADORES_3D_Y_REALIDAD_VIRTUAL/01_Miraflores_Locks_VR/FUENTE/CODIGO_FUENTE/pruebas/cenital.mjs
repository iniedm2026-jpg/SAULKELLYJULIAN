// Vista cenital ortográfica del juego (para comparar en planta con la imagen satelital reproyectada al mismo marco).
// Uso: node pruebas/cenital.mjs <HTML> <salida.jpg> [x0 x1 z0 z1 metros_por_pixel]
import path from 'node:path';
import url from 'node:url';
import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, out, x0 = -700, x1 = 700, z0 = -900, z1 = 900, mpp = 1] = process.argv.slice(2);
const b = await launch({ width: 1600, height: 900, headless: true, port: 9344 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 240000);
await b.eval('window.__mira.testMode = true');
await b.sleep(1500);
const data = await b.eval(`(() => {
  const a = window.__mira, r = a.renderer.r, [x0, x1, z0, z1, mpp] = [${+x0}, ${+x1}, ${+z0}, ${+z1}, ${+mpp}];
  const W = Math.round((x1 - x0) / mpp), H = Math.round((z1 - z0) / mpp);
  a.cine.stop(); a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showHud(false);
  if (a.camMode !== 'aerial') a.setCam('aerial');
  a.orbit.set(a.orbit.target.clone().set((x0 + x1) / 2, 0, (z0 + z1) / 2), 1500, 0, 1.2, true);
  a.frame();
  const cam = a.camera.clone();
  cam.position.set((x0 + x1) / 2, 2500, (z0 + z1) / 2); cam.up.set(0, 0, -1); cam.lookAt((x0 + x1) / 2, 0, (z0 + z1) / 2); cam.updateMatrixWorld(true);
  cam.projectionMatrix.makeOrthographic(-(x1 - x0) / 2, (x1 - x0) / 2, (z1 - z0) / 2, -(z1 - z0) / 2, 10, 4000);
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  const fog = a.scene.fog; a.scene.fog = null;
  const pr = r.getPixelRatio(); r.setPixelRatio(1); r.setSize(W, H, false);
  r.render(a.scene, cam);
  const d = r.domElement.toDataURL('image/jpeg', 0.9);
  a.scene.fog = fog; r.setPixelRatio(pr); a.renderer.resize();
  return d;
})()`);
fs.writeFileSync(out, Buffer.from(data.split(',')[1], 'base64'));
console.log('ok', out, b.logs.filter(l => /error|excep/i.test(l)).slice(0, 5));
await b.close();
