// Prueba en el PC del contenido real de la APK: el mismo servidor local que corre dentro del visor (AssetServer)
// entrega los archivos directamente desde PASAMANOS_PEDRO_MIGUEL.apk en http://localhost:8765/, y sobre esa
// dirección se ejecutan la regresión, el modo pasamanos, el plano, «Piezas y líneas» y el tutorial completo.
// Uso (desde fuente\, después de android\construir_apk.ps1):
//   node pruebas\apk_e2e.mjs [carpeta de herramientas Android con jdk-17*]   (por defecto PASAMANOS_ANDROID_TOOLS)
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { launch } from '../herramientas/cdp.mjs';
import { referenciasIncluidas } from './referencias_incluidas.mjs';

const raiz = path.resolve('..');
const apk = path.join(raiz, 'PASAMANOS_PEDRO_MIGUEL.apk');
const html = path.join(raiz, 'PASAMANOS_PEDRO_MIGUEL.html');
const herramientas = process.argv[2] || process.env.PASAMANOS_ANDROID_TOOLS;
const jdk = herramientas && fs.readdirSync(herramientas).find(d => d.startsWith('jdk-17'));
if (!jdk) { console.error('Indica la carpeta de herramientas Android (con jdk-17*)'); process.exit(2); }
const java = path.join(herramientas, jdk, 'bin', 'java.exe');
const clases = path.join('android', 'desktop_classes');
const URL = 'http://localhost:8765/';

const resultados = [];
const comprobar = (nombre, ok, detalle = '') => { resultados.push({ nombre, ok: !!ok }); console.log(`${ok ? 'OK ' : 'NO '} ${nombre}${detalle ? ' · ' + detalle : ''}`); };

const servidor = spawn(java, ['-cp', clases, 'DesktopServe', apk], { stdio: ['ignore', 'pipe', 'pipe'] });
let fallos = 0;
try {
  for (let i = 0; i < 60; i++) {
    try { if ((await fetch(URL, { method: 'HEAD' })).ok) break; } catch { }
    await new Promise(r => setTimeout(r, 250));
  }
  // ---- respuestas del servidor de la app
  const r1 = await fetch(URL, { method: 'HEAD' });
  comprobar('Página principal servida desde la APK', r1.status === 200 && /text\/html/.test(r1.headers.get('content-type')) && +r1.headers.get('content-length') === fs.statSync(html).size,
    `${r1.status}, ${r1.headers.get('content-type')}, ${r1.headers.get('content-length')} bytes`);
  const cuerpo = Buffer.from(await (await fetch(URL)).arrayBuffer());
  comprobar('Contenido idéntico al HTML de la entrega', cuerpo.equals(fs.readFileSync(html)));
  // fotos y videos de referencia: dentro del HTML (la APK ya no lleva la carpeta referencias)
  const refs = fs.readdirSync(path.join('recursos', 'referencias'));
  const txt = cuerpo.toString('latin1');
  const dentro = refs.filter(f => txt.includes('data-path="referencias/' + f + '"')).length;
  const sueltos = (await fetch(URL + 'referencias/' + refs[0], { method: 'HEAD' })).status;
  comprobar('Fotos y videos de referencia dentro del HTML (sin archivos sueltos en la APK)', dentro === refs.length && sueltos === 404, `${dentro}/${refs.length}, referencias/${refs[0]} → ${sueltos}`);

  // ---- carga en el navegador
  const b = await launch({ width: 1600, height: 900 });
  const red = [];
  b.on(m => { if (m.method === 'Network.requestWillBeSent') red.push(m.params.request.url); });
  await b.send('Network.enable');
  // el Navegador del visor admite «immersive-vr»; Chrome sin ventana en el PC no: se simula para ver el botón VR
  await b.send('Page.addScriptToEvaluateOnNewDocument', { source: `if (navigator.xr) navigator.xr.isSessionSupported = async m => m === 'immersive-vr' || m === 'immersive-ar';` });
  const t0 = Date.now();
  await b.goto(URL);
  await b.waitFor('window.__sim && __sim.getState().loaded && __sim.getState().worldReady && __sim.getState().twinReady', 240000);
  await b.waitFor('window.PM && PM.entorno.listo && PM.piezas.listo && PM.modo && PM.modo.actual === "pasamanos"', 60000);
  comprobar('Carga completa del simulador desde la APK', true, `${((Date.now() - t0) / 1000).toFixed(1)} s`);
  comprobar('Entorno de Pedro Miguel y catálogo de piezas presentes', await b.eval('!!PM.entorno.grupos.edificio && PM.catalogo && PM.catalogo.nodos.length > 30'));
  // la invitación al tutorial no bloquea; el botón VR está en la barra superior del modo pasamanos
  await b.eval(`document.querySelector('[data-pm-accion="explorar"]')?.click()`); await b.sleep(800);
  comprobar('Botón «VR» disponible en el modo pasamanos', await b.eval('(()=>{const x=document.querySelector(".topbar .btn.vr");return !!x && !x.classList.contains("off")})()'));
  await b.eval('PM.plano.verHoja(2)'); await b.waitFor('PM.plano.estado().renderizado', 60000);
  comprobar('Plano PDF abierto desde la APK (sin Internet)', await b.eval('PM.plano.listo && PM.plano.paginas === 14'));
  await b.eval('PM.plano.cerrar()');
  // antes de abrir la guía: con otra pestaña delante, Chrome aplaza la carga de los videos de esta
  const refB = await referenciasIncluidas(b);
  comprobar('Galería «Referencias» abierta desde el HTML de la APK', refB.ok === refB.total && refB.cuadros === refB.totalCuadros && !refB.fallos.length,
    `${refB.videos} videos y ${refB.fotos} fotos, ${refB.cuadros} cuadros${refB.fallos.length ? ' · ' + refB.fallos.slice(0, 3).join(', ') : ''}`);
  // la guía se abre como en un clic real (con gesto del usuario) desde el recurso incrustado en el HTML
  const g = await b.send('Runtime.evaluate', { userGesture: true, awaitPromise: true, returnByValue: true, expression:
    `new Promise(res => { const w = window.open('./guia.html', '_blank'); if (!w) return res(null);
       const t0 = Date.now(); (function mira() { try { if (w.document.readyState === 'complete' && w.document.body && w.document.body.textContent.length > 1000) return res({ url: w.location.href.slice(0, 5), titulo: w.document.title }); } catch (e) {}
       if (Date.now() - t0 > 10000) return res({ url: 'tiempo' }); setTimeout(mira, 200); })(); })` });
  const guia = g.result.value;
  comprobar('Guía de uso (recurso incrustado)', guia && guia.url === 'blob:', guia ? `${guia.url} ${guia.titulo || ''}` : 'no se abrió');
  await b.sleep(1500);
  const externas = red.filter(u => !/^(blob|data|chrome|about):/i.test(u) && !u.startsWith(URL));
  comprobar('Sin peticiones fuera del servidor local de la app', externas.length === 0, externas.slice(0, 3).join(' '));
  const errores = b.logs.filter(l => /^\[(error|exception|log:error)\]/.test(l));
  comprobar('Consola sin errores', errores.length === 0, errores.slice(0, 3).join(' | '));
  await b.close();

  // ---- pruebas completas sobre la dirección de la app
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pm-apk-capturas-'));
  for (const [nombre, archivo, args] of [
    ['Regresión de funciones existentes y entorno', 'regresion_e2e.mjs', [URL]],
    ['Modo pasamanos (inicio, CAD, secuencia, bloqueos, desarme, alojamiento, modos)', 'pasamanos_e2e.mjs', [URL]],
    ['Plano incluido y vínculos de las piezas', 'plano_e2e.mjs', [URL, tmp]],
    ['Piezas y líneas (ejemplos obligatorios)', 'piezas_lineas_e2e.mjs', [URL, tmp]],
    ['Tutorial completo con una persona nueva (simulada)', 'tutorial_e2e.mjs', [URL, tmp]],
  ]) {
    const r = spawnSync(process.execPath, [path.join('pruebas', archivo), ...args], { encoding: 'utf8', timeout: 15 * 60 * 1000 });
    const resumen = (r.stdout || '').trim().split(/\r?\n/).filter(l => /^(NO |FALLO)/.test(l));
    comprobar(`${nombre} sobre la APK`, r.status === 0, resumen.slice(0, 3).join(' | ') || `${(r.stdout.match(/^OK/gm) || []).length} comprobaciones correctas`);
  }
  fs.rmSync(tmp, { recursive: true, force: true });
} finally {
  servidor.kill();
}
fallos = resultados.filter(r => !r.ok).length;
console.log(fallos ? `${fallos} comprobación(es) con fallos` : `Todas correctas (${resultados.length})`);
process.exit(fallos ? 1 : 0);
