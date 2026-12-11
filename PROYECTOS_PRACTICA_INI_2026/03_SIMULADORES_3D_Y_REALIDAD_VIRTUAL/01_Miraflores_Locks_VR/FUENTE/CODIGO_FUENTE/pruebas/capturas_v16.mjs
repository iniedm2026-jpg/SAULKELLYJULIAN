// v1.6 · capturas del juego para la entrega: puertas metálicas del mundo (PE-3 y PC-4) cerradas y abiertas, recorrido por
// el entorno de exploración ficticio y el nicho PC-4 (1.ª y 3.ª persona). 1920 × 1080, calidad del juego sin cambios.
// Uso: node pruebas/capturas_v16.mjs <HTML> <carpeta>
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, dir] = process.argv.slice(2);
fs.mkdirSync(dir, { recursive: true });
const b = await launch({ width: 1920, height: 1080, headless: true, port: 9365 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true');
await b.eval(`(() => { const a = window.__mira; a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showPause(false); a.setCam('fp'); })()`);
// pos: [x, y, z], yaw (0 = norte, −z), pitch; antes: código JS opcional (puertas, entrar/salir)
const shoot = async (nombre, [x, y, z], yaw, pitch = 0, { modo = 'fp', antes = '', espera = 2600 } = {}) => {
  await b.eval(`(async () => {
    const a = window.__mira, P = a.player, V = P.pos.constructor, E = a.exploracion;
    ${antes}
    a.setCam('${modo}'); P.spawn(new V(${x}, ${y}, ${z}), ${yaw}, 0); P.vel.set(0, 0, 0); P.yaw = ${yaw}; P.pitch = ${pitch};
    await new Promise(r => setTimeout(r, ${espera}));
  })()`);
  await b.shot(path.join(dir, `juego_${nombre}.jpg`));
  console.log('captura', nombre);
};
const PE3 = 'a.puertasMundo[0]', PC4 = 'a.puertasMundo[1]';
// ---- puertas del mundo
await shoot('01_PE3_puerta_cerrada', [48.9, 15.6, -38.1], -Math.PI / 2 + 0.12, 0.05, { antes: `${PE3}.set(false);` });
await shoot('02_PE3_puerta_abierta', [48.9, 15.6, -38.1], -Math.PI / 2 + 0.12, 0.05, { antes: `${PE3}.set(true);` });
await shoot('03_PC4_puerta_cerrada', [-2.9, 15.6, -23.0], -Math.PI / 2 - 0.12, 0.05, { antes: `${PC4}.set(false);` });
await shoot('04_PC4_puerta_abierta_hacia_galeria', [-2.9, 15.6, -23.0], -Math.PI / 2 - 0.12, 0.05, { antes: `${PC4}.set(true);` });
await shoot('05_PE3_vestibulo_tercera_persona', [49.3, 15.6, -38.4], -Math.PI / 2, 0.15, { modo: 'tp', antes: `${PE3}.set(false);` });
// ---- entorno de exploración (escena aparte)
await b.eval(`(async () => { const a = window.__mira; a.exploracion.enter(); for (let i = 0; i < 100 && !a.exploracion.inside; i++) await new Promise(r => setTimeout(r, 50)); await new Promise(r => setTimeout(r, 1500)); })()`);
await shoot('10_entorno_sala_acceso_A01', [0.0, 0, 5.6], 0, 0.02);
await shoot('11_entorno_esclusa_y_puerta_portal', [0.6, 0, 2.0], Math.PI - 0.2, 0.05);
await shoot('12_entorno_corredor_A', [0.0, 0, -2.5], 0, 0.0);
await shoot('13_entorno_alcoba_valvulas', [0.3, 0, -11.5], Math.PI / 2 + 0.3, 0.05);
await shoot('14_entorno_escalera_desde_arriba', [0.8, 0, -17.2], 0, -0.35);
await shoot('15_entorno_escalera_descanso', [-0.8, -1.98, -22.4], Math.PI, -0.25);
await shoot('16_entorno_corredor_B_puerta_sala_cerrada', [-0.5, -3.96, -9.0], 2.74, 0.05, { antes: `a.exploracion.puertas.find(p => p.nombre === 'puerta_sala').set(false);` });
await shoot('17_entorno_puerta_sala_abierta', [-1.0, -3.96, -5.2], Math.PI / 2, 0.0, { antes: `a.exploracion.puertas.find(p => p.nombre === 'puerta_sala').set(true);` });
await shoot('18_entorno_sala_maquinas', [-3.4, -3.96, -6.8], 2.6, 0.12);
await shoot('19_entorno_sala_maquinas_tercera_persona', [-8.0, -3.96, 2.5], 0.7, 0.2, { modo: 'tp' });
await shoot('20_entorno_desde_entrepiso', [-12.8, -3.96 + 14 * 0.18, -1.0], -0.9, -0.3);
await b.eval(`(async () => { const a = window.__mira; a.exploracion.forceExit(); await new Promise(r => setTimeout(r, 1200)); a.exploracion.puertas.find(p => p.nombre === 'puerta_sala').set(false); })()`);
// ---- nicho PC-4
await shoot('30_nicho_desde_galeria_PC4', [-0.7, 15.6, -23.0], Math.PI, -0.12, { antes: `${PC4}.set(true);` });
await shoot('31_nicho_desde_peldano', [-0.9, 15.8, -20.85], 2.6, 0.12);
await shoot('32_nicho_bajo_barril_hacia_mamparo', [-2.6, 16.0, -17.6], Math.PI / 2 + 0.15, 0.22);
await shoot('33_nicho_grupo_y_gabinete', [-2.2, 16.0, -18.6], 2.9, -0.15);
await shoot('34_nicho_desde_fondo_hacia_zapata', [-3.4, 16.0, -13.4], -0.55, 0.05);
await shoot('35_nicho_mamparo_y_ranura', [-4.6, 16.0, -16.9], Math.PI / 2, 0.25);
await shoot('36_nicho_tercera_persona', [-1.6, 16.0, -19.5], 2.4, 0.05, { modo: 'tp' });
await b.eval(`(() => { const a = window.__mira; a.puertasMundo[0].set(false); a.puertasMundo[1].set(false); })()`);
const errs = b.logs.filter(l => /error|excep/i.test(l));
console.log('errores de consola:', errs.length, errs.slice(0, 5));
await b.close();
