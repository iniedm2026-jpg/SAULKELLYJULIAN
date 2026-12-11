// v1.6 fases · BÚSQUEDA DE HUECOS en el túnel PE-3 (réplica) dentro del juego: el fondo de la escena del túnel se pone
// magenta y se renderiza desde una rejilla de puntos de cada recinto en 8 direcciones (más arriba y abajo); cualquier píxel
// magenta es un hueco en la geometría (pared, piso, techo o equipo abierto). Se excluye el hueco de la escalera (cielo real).
// Uso: node pruebas/huecos_pe3.mjs <HTML> [salida.json]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
const [html, out] = process.argv.slice(2);
const b = await launch({ width: 960, height: 540, headless: true, port: 9373 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true');
const res = await b.eval(`(async () => {
  const a = window.__mira, P = a.player, V = P.pos.constructor, E = a.exploracion, r = a.renderer.r;
  a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showPause(false); a.setCam('fp');
  P.spawn(new V(51.3, 15.6, -38.4), -Math.PI / 2, 0); E.enter();
  for (let i = 0; i < 100 && !E.inside; i++) await new Promise(r => setTimeout(r, 50));
  await new Promise(r => setTimeout(r, 1500));
  const RT = a.renderer.composer.renderTarget1.constructor, Cam = a.camera.constructor;
  const W = 320, H = 180, rt = new RT(W, H), buf = new Uint8Array(W * H * 4), cam = new Cam(70, W / H, 0.05, 200);
  const bg = E.scene.background; E.scene.background = bg.clone().setRGB(1, 0, 1);
  const tm = r.toneMapping; const halla = [];
  const recs = Object.entries(E.recintos).filter(([n]) => n !== 'Escalera_PE3');
  let n = 0;
  for (const [nom, [x0, x1, y0, y1, z0, z1]] of recs) {
    const nx = Math.max(1, Math.round((x1 - x0) / 2.0)), nz = Math.max(1, Math.round((z1 - z0) / 2.5));
    for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) {
      const x = x0 + (x1 - x0) * (i + 0.5) / nx, z = z0 + (z1 - z0) * (k + 0.5) / nz, y = Math.min(y0 + 1.6, y1 - 0.2);
      for (let d = 0; d < 8; d++) for (const pit of [0, 0.75, -0.75]) {
        if (pit && d % 2) continue;
        cam.position.set(x, y, z); cam.rotation.set(pit, d * Math.PI / 4, 0, 'YXZ'); cam.updateMatrixWorld();
        r.setRenderTarget(rt); r.render(E.scene, cam); r.readRenderTargetPixels(rt, 0, 0, W, H, buf); r.setRenderTarget(null);
        let m = 0; for (let p = 0; p < W * H; p++) if (buf[p * 4] > 200 && buf[p * 4 + 1] < 40 && buf[p * 4 + 2] > 200) m++;
        n++;
        if (m > 3) halla.push({ recinto: nom, pos: [+x.toFixed(2), +y.toFixed(2), +z.toFixed(2)], yaw_grados: d * 45, pitch: pit, pixeles: m });
      }
    }
  }
  E.scene.background = bg;
  return { vistas: n, con_huecos: halla.length, detalle: halla };
})()`);
await b.close();
console.log('vistas', res.vistas, '· con huecos', res.con_huecos);
for (const h of res.detalle.slice(0, 60)) console.log(JSON.stringify(h));
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
