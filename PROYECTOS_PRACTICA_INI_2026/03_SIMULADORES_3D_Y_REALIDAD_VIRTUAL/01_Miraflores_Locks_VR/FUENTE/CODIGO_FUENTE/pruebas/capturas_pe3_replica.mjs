// v1.6 fases · capturas del TÚNEL PE-3 (réplica del Tour 360) dentro del juego real, desde las posiciones de los nodos del
// tour (cámara de 1.ª persona) y algunas en 3.ª persona. 1920 × 1080, calidad del juego sin cambios.
// Uso: node pruebas/capturas_pe3_replica.mjs <HTML> <carpeta>
import path from 'node:path'; import url from 'node:url'; import fs from 'node:fs';
import { launch } from './cdp.mjs';

const [html, dir] = process.argv.slice(2);
fs.mkdirSync(dir, { recursive: true });
const b = await launch({ width: 1920, height: 1080, headless: true, port: 9369 });
await b.goto(url.pathToFileURL(path.resolve(html)).href);
await b.waitFor('window.__mira && window.__mira.ready', 300000);
await b.eval('window.__mira.testMode = true');
await b.eval(`(() => { const a = window.__mira; a.state = 'play'; a.paused = false; a.ui.showMenu(false); a.ui.showPause(false); a.setCam('fp'); })()`);
const ocultarUI = `for (const id of ['ui']) { const el = document.getElementById(id); if (el) el.style.visibility = 'hidden'; }`;
const N = -Math.PI * 0, S = Math.PI, O = Math.PI / 2, E = -Math.PI / 2;     // yaw: 0 = norte (−z)
const shoot = async (nombre, [x, y, z], yaw, pitch = 0, { modo = 'fp', antes = '', espera = 2200 } = {}) => {
  await b.eval(`(async () => {
    const a = window.__mira, P = a.player, V = P.pos.constructor, E = a.exploracion;
    ${antes}
    a.setCam('${modo}'); P.spawn(new V(${x}, ${y}, ${z}), ${yaw}, 0); P.vel.set(0, 0, 0); P.yaw = ${yaw}; P.pitch = ${pitch};
    ${ocultarUI}
    await new Promise(r => setTimeout(r, ${espera}));
  })()`);
  await b.shot(path.join(dir, `juego_${nombre}.jpg`));
  console.log('captura', nombre);
};
// ---- en el mundo: bajada y puerta de PE-3
await shoot('01_A_caseta_y_bajada', [49.5, 19.56, -47.4], S, -0.35, { antes: `a.puertasMundo[0].set(false);` });
await shoot('02_B_vestibulo_puerta_cerrada', [49.6, 15.6, -38.3], E + 0.05, 0.05);
await shoot('03_B_vestibulo_puerta_abierta', [49.6, 15.6, -38.3], E + 0.05, 0.05, { antes: `a.puertasMundo[0].set(true);` });
// ---- dentro del túnel (misma posición: se entra desde el vano de la puerta)
await b.eval(`(async () => { const a = window.__mira, P = a.player, V = P.pos.constructor, E = a.exploracion; P.spawn(new V(51.3, 15.6, -38.4), -Math.PI / 2, 0); E.enter(); for (let i = 0; i < 100 && !E.inside; i++) await new Promise(r => setTimeout(r, 50)); await new Promise(r => setTimeout(r, 2500)); })()`);
const vistas = [
  ['04_C_tras_la_puerta_hacia_el_norte', [51.35, 15.6, -38.35], N, 0.0],
  ['05_C_sala_electrica', [51.35, 15.6, -38.35], E, 0.0],
  ['06_D_galeria_hacia_el_sur', [51.85, 15.6, -36.1], S, 0.0],
  ['07_D_galeria_hacia_el_norte', [51.85, 15.6, -36.1], N, 0.0],
  ['08_E_nicho_oeste', [51.85, 15.6, -32.0], O, -0.12],
  ['09_E_nicho_este', [51.85, 15.6, -32.0], E, -0.12],
  ['10_F_tablero_y_sala_celeste', [51.85, 15.6, -29.4], E, 0.0],
  ['11_G_hacia_la_sala_de_maquinas', [51.85, 15.6, -27.5], O, 0.0],
  ['12_H_sala_de_maquinas', [49.6, 15.6, -27.4], O, 0.0],
  ['13_M_galeria_hacia_el_norte', [51.85, 15.6, -25.0], N, 0.0],
  ['14_N_bahia_escotillas', [51.85, 15.6, -17.9], O, 0.0],
  ['15_O_bahia_hacia_la_galeria', [50.2, 15.6, -17.8], N, 0.05],
  ['16_P_camara_del_cilindro', [47.3, 15.6, -19.3], O, 0.05],
  ['17_R_foso', [45.0, 14.5, -22.8], N, 0.25],
  ['18_galeria_tercera_persona', [51.85, 15.6, -31.0], S, 0.12, 'tp'],
  ['19_bahia_tercera_persona', [51.4, 15.6, -18.0], O + 0.3, 0.1, 'tp'],
];
for (const [n, p, yaw, pitch, modo] of vistas) await shoot(n, p, yaw, pitch, { modo: modo || 'fp' });
const errs = b.logs.filter(l => /error|excep/i.test(l));
console.log('errores de consola:', errs.length); if (errs.length) console.log(errs.slice(0, 5).join('\n'));
await b.close();
