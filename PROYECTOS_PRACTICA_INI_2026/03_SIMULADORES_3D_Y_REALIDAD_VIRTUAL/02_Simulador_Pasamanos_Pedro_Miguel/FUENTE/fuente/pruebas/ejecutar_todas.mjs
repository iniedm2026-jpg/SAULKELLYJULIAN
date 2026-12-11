// Ejecuta todas las pruebas automáticas en PC y guarda el resultado en Documentacion\RESULTADOS_PRUEBAS.txt.
// Uso (desde fuente\):  node pruebas\ejecutar_todas.mjs
// Requiere Google Chrome o Microsoft Edge instalados (se abren sin ventana). No necesita Internet.
// Para comparar el rendimiento con la 5.1.2 se usa la copia incluida en fuente\base.
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const raiz = path.resolve('..');
const url = pathToFileURL(path.join(raiz, 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const original = [process.env.PASAMANOS_HTML_512, path.resolve('base', 'PASAMANOS_BASE_5.1.2.html')].filter(Boolean).find(p => fs.existsSync(p)) || '';
const capturas = path.join(raiz, 'Capturas');
const pruebas = [
  ['Modo pasamanos: inicio, CAD completo, secuencia, bloqueos, desarme, alojamiento y cambios de modo', 'pasamanos_e2e.mjs', [url, capturas]],
  ['Plano incluido y vínculos de las piezas con el PDF', 'plano_e2e.mjs', [url, capturas]],
  ['Esclusas completas: barcos en espera, un tránsito a la vez y tránsitos completos', 'transitos_e2e.mjs', [url]],
  ['Coherencia física: pasamanos a ras de piso, escalera y barandales, labio, cilindros, fondo del nicho, réplicas, recorrido a pie y plano', 'fisica_e2e.mjs', [url]],
  ['Regresión de funciones existentes, entorno y rendimiento', 'regresion_e2e.mjs', [url, original ? pathToFileURL(original).href : '']],
  ['Piezas y líneas (ejemplos obligatorios)', 'piezas_lineas_e2e.mjs', [url, capturas]],
  ['Tutorial completo con una persona nueva (simulada)', 'tutorial_e2e.mjs', [url, capturas]],
  ['Menú de las gafas (simulado en PC)', 'vr_menu_simulado.mjs', [url, capturas]],
];
const salida = [`Resultados de las pruebas automáticas · ${new Date().toISOString()}`, `HTML probado: ${url}`, 'Entorno: Chrome/Edge sin ventana en un PC con Windows. No incluye pruebas en un visor Meta Quest físico.', ''];
let fallos = 0;
for (const [nombre, archivo, args] of pruebas) {
  const t0 = Date.now();
  const r = spawnSync(process.execPath, [path.join('pruebas', archivo), ...args.filter(Boolean)], { encoding: 'utf8', timeout: 40 * 60 * 1000 });
  const ok = r.status === 0; if (!ok) fallos++;
  salida.push(`=== ${nombre} (${archivo}) · ${ok ? 'CORRECTA' : 'CON FALLOS'} · ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  salida.push((r.stdout || '').trim()); if (r.stderr && r.stderr.trim()) salida.push('[stderr] ' + r.stderr.trim().slice(0, 2000));
  salida.push('');
  console.log(`${ok ? 'OK ' : 'NO '} ${nombre}`);
}
salida.push(fallos ? `TOTAL: ${fallos} prueba(s) con fallos` : 'TOTAL: todas las pruebas correctas');
fs.writeFileSync(path.join(raiz, 'Documentacion', 'RESULTADOS_PRUEBAS.txt'), salida.join('\r\n'));
console.log(salida[salida.length - 1]);
process.exit(fallos ? 1 : 0);
