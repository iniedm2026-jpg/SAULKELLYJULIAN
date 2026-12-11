// Prueba de extremo a extremo del tutorial: una persona nueva recorre los módulos A–F y la práctica final con clics, arrastres,
// rueda y teclado reales sobre los controles señalados. Comprueba que cada paso se detecta y avanza.
// Uso (desde fuente\):  node pruebas\tutorial_e2e.mjs [url del HTML] [carpeta de capturas]
import path from 'node:path';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const dirCapturas = process.argv[3] || null;
if (dirCapturas) fs.mkdirSync(dirCapturas, { recursive: true });
const b = await launch({ width: 1600, height: 900 });
await b.goto(url);
await b.waitFor('window.PM && PM.entorno && PM.entorno.listo && PM.piezas.listo && PM.op && PM.op.listo && PM.compuertas && PM.compuertas.listo && PM.modo && PM.modo.actual === "pasamanos" && document.querySelector(".pm-invitacion")', 240000);

const centro = sel => b.eval(`(()=>{const e=document.querySelector(${JSON.stringify(sel)}); if(!e) return null; e.scrollIntoView({block:'nearest'}); const r=e.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]})()`);
const btnTexto = t => b.eval(`(()=>{const e=[...document.querySelectorAll('button')].filter(x=>x.offsetParent).find(x=>x.textContent.includes(${JSON.stringify(t)})); if(!e) return null; e.scrollIntoView({block:'nearest'}); const r=e.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]})()`);
const clic = async (p, nombre) => { if (!p) throw new Error('no encontrado: ' + nombre); await b.click(p[0], p[1]); };
const paso = () => b.eval(`({t:(document.querySelector('.pm-tut-tit')||{}).textContent, i:+((document.querySelector('.pm-tut-barra')||{getAttribute:()=>-1}).getAttribute('aria-valuenow')), err:(document.querySelector('.pm-tut-error')||{}).textContent||'', activo:PM.tutorial.activo})`);
const escribir = async (sel, txt) => {
  await clic(await centro(sel), sel);
  await b.eval(`(()=>{const i=document.querySelector(${JSON.stringify(sel)}); i.value=''; i.dispatchEvent(new Event('input'))})()`);
  for (const ch of txt) await b.send('Input.insertText', { text: ch });
  await b.sleep(300);
};
const siguiente = async () => { await b.sleep(900); await clic(await btnTexto('Siguiente'), 'Siguiente'); };
const parteEnPantalla = re => b.eval(`(()=>{const T=__sim.THREE,cam=__sim.three.camera;const parts=__sim.machine.parts.filter(p=>${re}.test(p.userData.topAssembly||''));const bx=new T.Box3();parts.forEach(p=>bx.expandByObject(p));const c=bx.getCenter(new T.Vector3()).project(cam);const r=__sim.three.gl.domElement.getBoundingClientRect();return [r.left+(c.x+1)/2*r.width, r.top+(1-c.y)/2*r.height]})()`);
const lienzo = () => b.eval(`(()=>{const r=__sim.three.gl.domElement.getBoundingClientRect();return [r.left+r.width*0.55, r.top+r.height*0.45]})()`);

const capturas = { '¿Qué es este simulador?': 'tutorial_01_bienvenida', 'La barra de acciones': 'tutorial_02_barra', 'Cambiar de vista': 'tutorial_03_vistas', 'Bájalo': 'tutorial_04_bajar_pasamanos', 'Vuelve al modelo': 'tutorial_05_ver_en_plano', 'Los tres niveles': 'tutorial_06_desarme', 'Dónde está cada barco': 'tutorial_07_esclusas_completas', 'Un tránsito a la vez': 'tutorial_08_un_transito', '1 · Encuentra una pieza': 'tutorial_09_practica', '¡Práctica completada!': 'tutorial_10_fin' };
const accionA = id => centro(`[data-pm-a="${id}"]`);
const menu = async (boton, item) => { await clic(await accionA(boton), boton); await b.sleep(400); await clic(await centro(`.pm-menu [data-pm-vista="${item}"]`), item); };
const acciones = {
  '¿Qué es este simulador?': siguiente, 'La barra de acciones': siguiente, 'La ayuda siempre a mano': siguiente,
  'Mirar alrededor': async () => { await b.sleep(1300); const c = await lienzo(); await b.drag(c[0], c[1], c[0] + 320, c[1] + 40, 20); },
  'Acercarse y alejarse': async () => { await b.sleep(700); const c = await lienzo(); for (let k = 0; k < 6; k++) { await b.wheel(c[0], c[1], 240); await b.sleep(60); } },
  'Cambiar de vista': async () => menu('vistas', 'CILINDRO'),
  'Si te desorientas': async () => { await b.sleep(600); await menu('vistas', 'mecanismo'); },
  'Cómo funciona': async () => { await b.sleep(900); await siguiente(); },
  'Bájalo': async () => clic(await accionA('mover'), 'Bajar pasamanos'),
  'Pausa': async () => { await b.waitFor(`!document.querySelector('[data-pm-a="pausa"]').disabled`, 20000); await clic(await accionA('pausa'), 'Pausar'); },
  'Súbelo otra vez': async () => { await b.waitFor(`PM.op.recogido(PM.op.conj('O','G2')) && !document.querySelector('[data-pm-a="mover"]').disabled`, 120000); await clic(await accionA('mover'), 'Subir pasamanos'); },
  'Controles técnicos': async () => clic(await accionA('tecnico'), 'Controles técnicos'),
  'Selecciona una pieza': async () => { await b.sleep(900); await clic(await accionA('tecnico'), 'plegar controles técnicos'); await b.sleep(500); await clic(await parteEnPantalla('/^17750 BRAZO PRINCIPAL 1:1$/'), 'brazo principal'); },
  'Su ficha': siguiente,
  'Ver en plano': async () => clic(await centro('[data-pm-accion="verEnPlano"]'), 'Ver en plano'),
  'Vuelve al modelo': async () => { await b.waitFor('PM.plano.estado().renderizado', 60000); await b.sleep(600); await clic(await centro('[data-pm-plano="volver"]'), 'Volver al modelo'); },
  'Busca una pieza': async () => { await b.sleep(500); await escribir('#pm-buscar', 'tubo conector'); await clic(await centro('.pm-resultado[data-nodo="35/35B"]'), '35B'); },
  'Enfoca la selección': async () => clic(await centro('[data-pm-accion="enfocar"]'), 'Enfocar'),
  'Desarma el mecanismo': async () => { await b.sleep(500); await clic(await accionA('desarmar'), 'Desarmar'); },
  'Los tres niveles': async () => { await b.sleep(800); await clic(await centro('[data-pm-nivel="3"]'), 'Nivel 3'); },
  'Las líneas de montaje': async () => { await b.sleep(1500); await siguiente(); },
  'Ocultar no es desarmar': async () => { await escribir('#pm-buscar', '35B'); await clic(await centro('.pm-resultado[data-nodo="35/35B"]'), '35B'); await b.sleep(300); await clic(await centro('[data-pm-accion="ocultarSel"]'), 'Ocultar selección'); },
  'Vuelve a mostrarla': async () => clic(await centro('[data-pm-accion="mostrarPiezas"]'), 'Mostrar todas'),
  'Vuelve a armar': async () => { await b.sleep(500); await clic(await accionA('desarmar'), 'Armar'); },
  'Abre las esclusas completas': async () => { await b.sleep(500); await clic(await accionA('esclusas'), 'Ver esclusas completas'); },
  'Dónde está cada barco': async () => { await b.sleep(1500); await siguiente(); },
  'Elige un barco e inicia el tránsito': async () => { await clic(await centro('[data-pm-barco="crucero"]'), 'Crucero'); await b.sleep(300); await clic(await accionA('iniciar'), 'Iniciar tránsito'); },
  'Un tránsito a la vez': async () => { await b.sleep(1500); await siguiente(); },
  'Cambia la vista': async () => menu('vistaB', 'miraflores'),
  'Vuelve al pasamanos': async () => { await b.sleep(1500); await clic(await accionA('volver'), 'Volver al pasamanos'); },
  '1 · Encuentra una pieza': async () => { await b.sleep(1500); await clic(await accionA('piezas'), 'Piezas'); await b.sleep(400); await escribir('#pm-buscar', 'brazo principal'); await clic(await centro('.pm-resultado[data-nodo="8"]'), '8'); },
  '2 · Míralo en el plano': async () => { await clic(await centro('[data-pm-accion="verEnPlanoPanel"]'), 'Ver en plano'); await b.waitFor('PM.plano.estado().renderizado', 60000); await b.sleep(600); await clic(await centro('[data-pm-plano="volver"]'), 'Volver al modelo'); },
  '3 · Desarma': async () => { await b.eval('PM.ui.cerrarPanel()'); await b.sleep(300); await clic(await accionA('desarmar'), 'Desarmar'); },
  '4 · Arma de nuevo': async () => { await b.sleep(1500); await clic(await accionA('desarmar'), 'Armar'); },
  '5 · Baja el pasamanos': async () => { await b.sleep(1200); await clic(await accionA('mover'), 'Bajar pasamanos'); },
  '¡Práctica completada!': async () => clic(await btnTexto('Terminar'), 'Terminar'),
};

await clic(await centro('[data-pm-accion="iniciarTutorial"]'), 'Iniciar tutorial');
await b.sleep(900);
const registro = []; let fallos = 0;
for (let guarda = 0; guarda < 80; guarda++) {
  const s = await paso(); if (!s.activo) break;
  const act = acciones[s.t]; if (!act) { registro.push('SIN ACCIÓN DEFINIDA: ' + s.t); fallos++; break; }
  if (dirCapturas && capturas[s.t]) { await b.sleep(800); await b.shot(path.join(dirCapturas, capturas[s.t] + '.png')); }
  const t0 = Date.now();
  try { await act(); } catch (e) { registro.push(`ERROR en «${s.t}»: ${e.message}`); }
  let ok = false;
  for (let k = 0; k < 90; k++) { await b.sleep(200); const s2 = await paso(); if (!s2.activo || s2.i !== s.i) { ok = true; break; } }
  const s3 = await paso();
  registro.push(`${ok ? 'OK' : 'NO'}  ${String(s.i).padStart(2)}  ${s.t}  (${((Date.now() - t0) / 1000).toFixed(1)} s)${s3.err ? '  · corrección mostrada: ' + s3.err : ''}`);
  if (!ok) { fallos++; if (dirCapturas) await b.shot(path.join(dirCapturas, 'tutorial_atasco.png')); break; }
}
await b.sleep(900);
const fin = await b.eval(`({activo:PM.tutorial.activo, desarme:__sim.getState().explodeLevel, ocultas:PM.piezas.ocultas.size, resaltado:getComputedStyle(document.querySelector('.pm-foco')).display, tarjetaOculta:document.querySelector('.pm-tut').hidden, completados:PM.tutorial.completados(), aviso:__sim.getState().toast, operacionInicial: !PM.op.transitoActivo() && PM.op.cerrada(PM.op.conj('O','G2')) && PM.modo.actual === 'pasamanos' && PM.herramientas()})`);
console.log(registro.join('\n'));
console.log('Estado al terminar:', JSON.stringify(fin));
const limpio = !fin.activo && fin.desarme === 0 && fin.ocultas === 0 && fin.resaltado === 'none' && fin.tarjetaOculta && fin.operacionInicial;
console.log(limpio && !fallos ? 'RESULTADO: tutorial completado y aplicación en estado utilizable' : 'RESULTADO: FALLO');
const errores = b.logs.filter(l => /\[error\]|exception|\[PM\]/i.test(l));
if (errores.length) console.log('Errores de consola:\n' + errores.slice(0, 10).join('\n'));
await b.close();
process.exit(limpio && !fallos ? 0 : 1);
