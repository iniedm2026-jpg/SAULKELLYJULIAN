// V3 · Graba el recorrido guiado del juego real (lienzo WebGL) en un archivo WebM con MediaRecorder.
// Los rótulos HTML del recorrido no forman parte del lienzo y no salen en el video.
// Uso: node pruebas/grabar_recorrido.mjs [HTML] [salida.webm]
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';
const html = process.argv[2] || 'MIRAFLORES_LOCKS.html', out = process.argv[3] || path.join('Capturas_V4', 'recorrido_V4.webm');
const b = await launch({ width: 1600, height: 900, headless: true, port: 9350 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true'); await b.sleep(1500);
await b.eval(`(() => { const a = window.__mira, cv = a.renderer.dom;
  const mime = ['video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm'].find(m => MediaRecorder.isTypeSupported(m));
  window.__rec = { chunks: [], mime }; const r = new MediaRecorder(cv.captureStream(30), { mimeType: mime, videoBitsPerSecond: 8e6 });
  r.ondataavailable = e => { if (e.data.size) window.__rec.chunks.push(e.data); }; r.onstop = () => { window.__rec.blob = new Blob(window.__rec.chunks, { type: mime }); };
  window.__rec.r = r; r.start(1000); a.startTour(); })()`);
const t0 = Date.now();
await b.waitFor(`window.__mira.state !== 'tour'`, 120000);
await b.sleep(1500);
await b.eval('window.__rec.r.stop()'); await b.waitFor('!!window.__rec.blob', 30000);
const size = await b.eval('window.__rec.blob.size'), mime = await b.eval('window.__rec.mime');
const parts = [];
for (let off = 0; off < size; off += 2 ** 21) {
  parts.push(Buffer.from(await b.eval(`new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result.split(',')[1]); fr.readAsDataURL(window.__rec.blob.slice(${off}, ${off + 2 ** 21})); })`), 'base64'));
}
fs.writeFileSync(out, Buffer.concat(parts));
console.log(`video ${out} · ${(size / 2 ** 20).toFixed(1)} MB · ${mime} · ${((Date.now() - t0) / 1000).toFixed(0)} s de recorrido`);
await b.close();
