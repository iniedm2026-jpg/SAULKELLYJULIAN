// PE-3 · FASE 01 · capturas de comprobación en el visor caminable: vistas a la altura del personaje (1,65 m), en 3.ª persona
// y con los colisionadores superpuestos (verde: pisable · rojo: bloquea). Uso: node pruebas/capturas_fase01_pe3.mjs <VISOR.html> <carpeta>
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, dir] = process.argv.slice(2);
fs.mkdirSync(dir, { recursive: true });
const b = await launch({ width: 1920, height: 1080, headless: true, port: 9395 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__visor && window.__visor.listo', 300000);
await b.eval(`document.getElementById('hud').style.display = 'none'`);
const jug = [
  ['01_coronamiento_caseta_PE3', [49.5, 19.56, -47.2], Math.PI, -0.3, 'fp', false],
  ['02_bajando_la_escalera', [49.5, 18.1, -42.9], Math.PI, -0.3, 'fp', false],
  ['03_vestibulo_puerta_cerrada', [48.95, 15.6, -38.15], -Math.PI / 2 + 0.12, -0.05, 'fp', false],
  ['04_vestibulo_puerta_abierta', [48.95, 15.6, -38.15], -Math.PI / 2 + 0.12, -0.05, 'fp', true],
  ['05_esclusa_hacia_galeria', [51.0, 15.6, -38.4], -Math.PI / 2, 0.0, 'fp', true],
  ['06_galeria_de_vigas', [53.2, 15.6, -38.4], -Math.PI / 2, 0.02, 'fp', true],
  ['07_rotula_giro_al_sur', [61.0, 15.6, -40.3], Math.PI - 0.4, -0.05, 'fp', true],
  ['08_alcoba_plataforma', [62.45, 15.6, -38.0], 0, 0.0, 'fp', true],
  ['09_escalera_L_desde_arriba', [63.9, 15.6, -34.9], 2.5, -0.5, 'fp', true],
  ['10_escalera_L_tramo_oeste', [63.9, 14.0118, -30.9], Math.PI / 2, -0.25, 'fp', true],
  ['11_sala_doble_altura', [59.6, 12.6, -29.0], Math.PI - 0.35, 0.18, 'fp', true],
  ['12_sala_hacia_claraboya', [62.6, 13.05, -21.4], 0.25, 0.25, 'fp', true],
  ['13_galeria_abovedada', [65.8, 12.6, -24.5], -Math.PI / 2, 0.08, 'fp', true],
  ['14_pozo_escalera_y_podio', [75.85, 12.6, -23.2], -2.3, 0.25, 'fp', true],
  ['15_tercera_persona_rotula', [62.0, 15.6, -38.6], Math.PI - 0.3, 0.1, 'tp', true],
  ['16_tercera_persona_sala', [58.0, 12.6, -25.4], 2.2, 0.15, 'tp', true],
];
for (const [n, p, yaw, pitch, modo, abierta] of jug) {
  await b.eval(`(async () => { const V = window.__visor, P = V.player; V.pausado = false; V.vis.visible = false; P.setMode('${modo}'); P.spawn(new V.THREE.Vector3(${p}), ${yaw}, 0); P.yaw = ${yaw}; P.pitch = ${pitch}; for (const d of V.puertas) d.set(${abierta}); await new Promise(r => setTimeout(r, 1300)); })()`);
  await b.shot(path.join(dir, `visor_${n}.jpg`));
  console.log('captura', n);
}
// colisionadores superpuestos (cámara libre)
const col = [
  ['20_colisionadores_conjunto', [44.0, 36.0, -10.0], [64.0, 14.0, -32.0]],
  ['21_colisionadores_escalera_L', [58.0, 17.6, -34.9], [63.6, 13.4, -31.0]],
  ['22_colisionadores_bajada_PE3', [52.5, 22.0, -47.5], [49.5, 16.5, -40.0]],
];
for (const [n, p, l] of col) {
  await b.eval(`(async () => { const V = window.__visor; V.pausado = true; V.player.setMode('fp'); V.vis.visible = true; for (const d of V.puertas) d.set(false); V.camera.position.set(${p}); V.camera.lookAt(${l}); await new Promise(r => setTimeout(r, 900)); })()`);
  await b.shot(path.join(dir, `visor_${n}.jpg`));
  console.log('captura', n);
}
await b.eval(`(() => { const V = window.__visor; V.vis.visible = false; V.pausado = false; })()`);
console.log('errores de consola:', b.logs.filter(l => /error/i.test(l)).length);
await b.close();
