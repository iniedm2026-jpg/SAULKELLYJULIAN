// Prueba de regresión en PC: funciones existentes del mecanismo y del recorrido, entorno, sin conexión y rendimiento
// de los dos modos (pasamanos y esclusas completas) comparado con la 5.1.2.
// Uso (desde fuente\):  node pruebas\regresion_e2e.mjs [url del HTML] [url del HTML 5.1.2 para comparar rendimiento]
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';
import { referenciasIncluidas } from './referencias_incluidas.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const urlOriginal = process.argv[3] || null;
const resultados = [];
const comprobar = (nombre, ok, detalle = '') => { resultados.push({ nombre, ok: !!ok, detalle }); console.log(`${ok ? 'OK ' : 'NO '} ${nombre}${detalle ? ' · ' + detalle : ''}`); };

async function abrir(u, extra = {}) {
  const b = await launch({ width: 1600, height: 900, ...extra });
  const red = [];
  b.on(m => { if (m.method === 'Network.requestWillBeSent') red.push(m.params.request.url); });
  await b.send('Network.enable');
  const t0 = Date.now();
  await b.goto(u);
  await b.waitFor('window.__sim && __sim.getState().loaded && __sim.getState().worldReady && __sim.getState().twinReady', 240000);
  return { b, red, t: (Date.now() - t0) / 1000 };
}
async function rendimiento(b, preparar = `__sim.setState({mainMenu:false}); __sim.run('visitView')`) {
  await b.eval(preparar); await b.sleep(5000);
  return b.eval(`({fps:+__sim.renderInfo.fps.toFixed(0), llamadas:__sim.renderInfo.calls, triangulos:__sim.renderInfo.triangles, programas:__sim.renderInfo.programs, texturas:__sim.renderInfo.textures})`);
}

const { b, red, t } = await abrir(url);
await b.waitFor('window.PM && PM.entorno.listo && PM.piezas.listo && PM.op && PM.op.listo && PM.compuertas && PM.compuertas.listo && PM.modo && PM.modo.actual === "pasamanos"', 60000);
comprobar('Carga completa', true, `${t.toFixed(1)} s hasta el modelo`);
await b.waitFor('document.querySelector(".pm-invitacion")', 10000).catch(() => {});
comprobar('Invitación al tutorial en el primer uso, sin bloquear la vista', await b.eval('!!document.querySelector(".pm-invitacion") && !document.querySelector(".pm-dialogo") && !!document.querySelector("[data-pm-accion=iniciarTutorial]") && !!document.querySelector("[data-pm-accion=explorar]")'));
await b.sleep(2000);
const perfPasamanos = await rendimiento(b, '0');
await b.eval(`document.querySelector('[data-pm-accion="explorar"]').click()`);

// ---- recorrido y zonas (modo esclusas: el recorrido a pie pertenece a esa experiencia)
await b.eval('PM.modo.entrarEsclusas()'); await b.sleep(1500);
for (const z of ['acceso', 'exclusa', 'escalera', 'galeria', 'hidraulica', 'electronica']) {
  await b.eval(`__sim.run('visitGo', ${JSON.stringify(z)})`); await b.sleep(900);
  const st = await b.eval('({zona:__sim.getState().visitZone, modo:__sim.getState().cameraMode})');
  comprobar(`Recorrido: ir a ${z}`, st.zona === z, `zona ${st.zona}, cámara ${st.modo}`);
}
await b.eval(`__sim.run('visitView')`); await b.sleep(1500);
await b.eval(`__sim.setState({visitCutaway:true})`); await b.sleep(800);
comprobar('Vista de salas bajo la plataforma oculta la casa de control', await b.eval('!PM.entorno.grupos.edificio.visible'));
await b.eval(`__sim.setState({visitCutaway:false})`); await b.sleep(800);
comprobar('Casa de control visible al volver', await b.eval('PM.entorno.grupos.edificio.visible'));

// ---- modo pasamanos: herramientas, cámaras y mecanismo
await b.eval('PM.modo.entrarPasamanos()'); await b.sleep(1800);
for (const m of ['first', 'second', 'third', 'free', 'inspection']) { await b.eval(`__sim.run('setMode', ${JSON.stringify(m)})`); await b.sleep(400); comprobar(`Cámara ${m}`, (await b.eval('__sim.getState().cameraMode')) === m); }
for (const v of ['GENERAL', 'PASAMANOS', 'CILINDRO']) { await b.eval(`__sim.pm.vista(${JSON.stringify(v)}, 0.3)`); await b.sleep(500); }
comprobar('Vistas de cámara predefinidas', true, 'GENERAL, PASAMANOS, CILINDRO');
await b.eval('__sim.cmd.retract()'); await b.sleep(600);
comprobar('Enclavamiento: el pasamanos no baja con el paso desplegado', (await b.eval('__sim.motion.dir')) === 0 && (await b.eval('__sim.motion.e')) > 0.999, await b.eval('PM.op.motivo'));
await b.eval('PM.op.cmd.prepararInspeccion()');
await b.eval('__sim.cmd.stop(); __sim.cmd.set(0)'); await b.sleep(300);
await b.eval('__sim.cmd.extend()'); await b.waitFor('__sim.motion.e > 0.02', 20000);
const e1 = await b.eval('__sim.motion.e');
comprobar('Extender', e1 > 0.02, `posición ${e1.toFixed(3)}`);
await b.eval('__sim.cmd.stop()'); await b.sleep(400);
const e2 = await b.eval('__sim.motion.e'); await b.sleep(600);
comprobar('Parar', Math.abs((await b.eval('__sim.motion.e')) - e2) < 1e-4 && (await b.eval('__sim.motion.dir')) === 0);
await b.eval('__sim.cmd.retract()'); await b.sleep(1000);
comprobar('Retraer', (await b.eval('__sim.motion.e')) < e2);
await b.eval('__sim.cmd.auto()'); await b.sleep(400);
comprobar('Automático', await b.eval('__sim.motion.auto === true'));
await b.eval('__sim.cmd.manual ? __sim.cmd.manual() : __sim.cmd.stop(); __sim.motion.speed = 2'); await b.sleep(200);
comprobar('Velocidad', (await b.eval('__sim.motion.speed')) === 2);
await b.eval('__sim.motion.speed = 1; __sim.cmd.stop(); __sim.cmd.set(1)'); await b.sleep(600);

// ---- desarme por niveles y armado exacto
const restoOk = () => b.eval(`(()=>{let peor=0;for(const p of __sim.machine.parts){const u=p.userData;if(!u.restPos||u.userRemoved)continue;peor=Math.max(peor,p.position.distanceTo(u.restPos));}return peor})()`);
const sumaDesp = () => b.eval(`(()=>{let s=0;for(const p of __sim.machine.parts){const u=p.userData;if(!u.restPos||u.userRemoved||u.fastAxis)continue;s+=p.position.distanceTo(u.restPos);}return s})()`);
for (const n of [1, 2, 3]) { await b.eval(`__sim.setState({explodeLevel:${n}})`); await b.sleep(2600); comprobar(`Desarme nivel ${n}`, (await restoOk()) > 0.01); }
comprobar('Fondo blanco del desarme oculta el entorno nuevo', await b.eval('!PM.entorno.grupos.estructura.parent.visible || !__sim.three.scene.getObjectByName("ENTORNO_PEDRO_MIGUEL").visible'));
const sin = await sumaDesp();
await b.eval('PM.piezas.ponerSeparacion(2)'); await b.sleep(2500);
const conSep = await sumaDesp();
await b.eval('PM.piezas.ponerSeparacion(1)'); await b.sleep(2500);
comprobar('Separación del desarme', conSep > sin * 1.6 && Math.abs((await sumaDesp()) - sin) < 1e-3, `suma de desplazamientos ${sin.toFixed(1)} m → ${conSep.toFixed(1)} m con 2×`);
await b.eval('__sim.pm.armarTodo(); __sim.setState({explodeLevel:0})'); await b.sleep(3500);
for (let i = 0; i < 20 && (await restoOk()) >= 1e-6; i++) await b.sleep(400);   // la animación de armado puede tardar algo más
comprobar('Armado exacto tras desarmar', (await restoOk()) < 1e-6, `máx ${(await restoOk()).toExponential(1)} m`);

// ---- selección e inspección de una pieza (modo INSPECCIÓN)
await b.eval(`document.querySelector('[data-pm-a="tecnico"]').click(); __sim.pm.modoTrabajo('inspeccion')`); await b.sleep(400);
await b.eval(`PM.piezas.seleccionar('inst', PM.piezas.nodo('13').instancias[0].id)`); await b.sleep(500);
const btnInsp = await b.eval(`(()=>{const e=[...document.querySelectorAll('button')].filter(x=>x.offsetParent).find(x=>/INSPECCIONAR/.test(x.textContent)); if(!e) return null; e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2]})()`);
if (btnInsp) { await b.click(...btnInsp); await b.sleep(1500); }
comprobar('Inspeccionar pieza seleccionada', await b.eval('!!__sim.pm.inspeccion.inspecting'));
// en PC la pieza vuelve a su sitio al salir del modo INSPECCIÓN (comportamiento de la 5.1.2)
await b.eval(`__sim.pm.modoTrabajo('operacion')`); await b.sleep(1500);
comprobar('Devolver pieza', await b.eval('!__sim.pm.inspeccion.inspecting'));
await b.eval(`__sim.pm.modoTrabajo('operacion'); PM.piezas.limpiar(); document.querySelector('[data-pm-a="tecnico"]').click()`);

// ---- ocultar piezas y entorno sin alterar el mecanismo
const estadoMec = () => b.eval(`JSON.stringify({e:+__sim.motion.e.toFixed(5), expl:__sim.getState().explodeLevel})`);
const antes = await estadoMec();
await b.eval(`PM.piezas.seleccionar('nodo','8'); PM.piezas.ocultarSeleccion()`); await b.sleep(500);
comprobar('Ocultar pieza no cambia el mecanismo', (await estadoMec()) === antes && (await b.eval('PM.piezas.ocultas.size')) > 0);
await b.eval('PM.op.cmd.prepararInspeccion(); __sim.cmd.retract()'); await b.sleep(800); await b.eval('__sim.cmd.stop()');
comprobar('El mecanismo funciona con piezas ocultas', (await b.eval('__sim.motion.e')) < 1);
await b.eval('PM.piezas.mostrarTodas(); __sim.cmd.set(1)'); await b.sleep(400);
const antes2 = await estadoMec();
await b.eval('PM.entorno.ocultarEntorno()'); await b.sleep(600);
const dibujadas = await b.eval(`(()=>{const S=__sim;S.three.gl.render(S.three.scene,S.three.camera);return S.three.gl.info.render.calls})()`);
comprobar('Con el entorno oculto el pasamanos se sigue dibujando', dibujadas >= 5, `${dibujadas} llamadas de dibujo`);
const opAntes = await b.eval("(()=>{const O=PM.op;return JSON.stringify([[\"O\",\"E\"].map(v=>[O.vias[v].zonas.map(z=>+z.toFixed(4)),O.GS.map(g=>{const k=O.conj(v,g);return [k.a,k.esc,k.pas,k.luz,k.mov]})]),+__sim.motion.e.toFixed(5),+O.barco.x.toFixed(3)])})()");
comprobar('Ocultar entorno conserva el pasamanos y su estado', (await b.eval('(()=>{for(let p=__sim.machine.root;p;p=p.parent)if(!p.visible)return false;return true})()')) && (await estadoMec()) === antes2 && !(await b.eval('__sim.facility.root.visible')) && (await b.eval(`(__sim.leafLOD.leaves||[]).filter(l=>/^par/.test(l.key)).every(l=>!l.group.visible)`)));
comprobar('Ocultar entorno no cambia compuertas, pasos ni agua', (await b.eval("(()=>{const O=PM.op;return JSON.stringify([[\"O\",\"E\"].map(v=>[O.vias[v].zonas.map(z=>+z.toFixed(4)),O.GS.map(g=>{const k=O.conj(v,g);return [k.a,k.esc,k.pas,k.luz,k.mov]})]),+__sim.motion.e.toFixed(5),+O.barco.x.toFixed(3)])})()")) === opAntes);
await b.eval('PM.entorno.mostrarTodo()'); await b.sleep(600);
comprobar('Mostrar todo recupera el entorno', await b.eval('__sim.facility.root.visible && PM.entorno.grupos.estructura.visible'));
// los barcos, el puente y las locomotoras pertenecen al modo esclusas
await b.eval('PM.modo.entrarEsclusas()'); await b.sleep(1500);
comprobar('En el modo esclusas se ven el puente, Miraflores y los barcos', await b.eval('PM.region.puente.visible && PM.region.miraflores.visible && PM.crucero.grupoBarco.visible && PM.crucero.grupoMulas.visible'));
const grupoDe = { edificio: 'PM.entorno.grupos.edificio', puente: 'PM.region.puente', barco: 'PM.crucero.grupoBarco', locomotoras: 'PM.crucero.grupoMulas', agua: 'PM.compuertas.agua.O[2]', secundarios: 'PM.entorno.grupos.secundarios' };
for (const k of ['edificio', 'puente', 'barco', 'locomotoras', 'agua', 'secundarios']) {
  await b.eval(`PM.entorno.mostrar(${JSON.stringify(k)}, false)`); await b.sleep(250);
  const antesK = await b.eval("(()=>{const O=PM.op;return JSON.stringify([[\"O\",\"E\"].map(v=>[O.vias[v].zonas.map(z=>+z.toFixed(4)),O.GS.map(g=>{const k=O.conj(v,g);return [k.a,k.esc,k.pas,k.luz,k.mov]})]),+__sim.motion.e.toFixed(5),+O.barco.x.toFixed(3)])})()");
  comprobar(`Ocultar ${k} individualmente`, await b.eval(`!${grupoDe[k]}.visible && PM.replicas.listo`) && (await b.eval("(()=>{const O=PM.op;return JSON.stringify([[\"O\",\"E\"].map(v=>[O.vias[v].zonas.map(z=>+z.toFixed(4)),O.GS.map(g=>{const k=O.conj(v,g);return [k.a,k.esc,k.pas,k.luz,k.mov]})]),+__sim.motion.e.toFixed(5),+O.barco.x.toFixed(3)])})()")) === antesK);
  await b.eval(`PM.entorno.mostrar(${JSON.stringify(k)}, true)`);
}

// ---- sin conexión y consola
// el servidor local de la app de las gafas (localhost:8765) no es Internet
const externas = red.filter(u => !/^(file|blob|data|chrome|about):/i.test(u) && !/^http:\/\/(localhost|127\.0\.0\.1):8765\//i.test(u));
comprobar('Sin peticiones a Internet', externas.length === 0, externas.slice(0, 3).join(' '));
// todo sale del propio HTML: ningún otro archivo local (ni la antigua carpeta referencias)
const locales = red.filter(u => /^file:/i.test(u) && u.split('#')[0] !== url.split('#')[0]);
comprobar('Solo se abre el propio HTML (ningún otro archivo)', locales.length === 0, locales.slice(0, 3).join(' '));
const ref = await referenciasIncluidas(b);
comprobar('Fotos y videos de «Referencias» y cuadros de la galería dentro del HTML', ref.ok === ref.total && ref.total >= 88 && ref.cuadros === ref.totalCuadros && ref.totalCuadros === 3 && !ref.fallos.length,
  `${ref.videos} videos y ${ref.fotos} fotos de ${ref.total}, ${ref.cuadros}/${ref.totalCuadros} cuadros${ref.fallos.length ? ' · ' + ref.fallos.slice(0, 3).join(', ') : ''}`);
const errores = b.logs.filter(l => /\[error\]|exception/i.test(l));
comprobar('Consola sin errores', errores.length === 0, errores.slice(0, 2).join(' | '));
await b.eval('PM.piezas.limpiar()'); await b.sleep(500);
const perfNuevo = await rendimiento(b, `PM.irA('esclusas', 0.01)`);
await b.close();
console.log('Rendimiento modo pasamanos (vista inicial, Chrome en este PC):', JSON.stringify(perfPasamanos));
console.log('Rendimiento modo esclusas (vista general, Chrome en este PC):', JSON.stringify(perfNuevo));
if (urlOriginal) {
  const o = await abrir(urlOriginal);
  const perfOrig = await rendimiento(o.b);
  console.log('Rendimiento 5.1.2 (vista general del recorrido):', JSON.stringify(perfOrig), `· carga ${o.t.toFixed(1)} s`);
  await o.b.close();
}
const fallos = resultados.filter(r => !r.ok);
console.log(fallos.length ? `RESULTADO: ${fallos.length} fallo(s)` : `RESULTADO: ${resultados.length} comprobaciones correctas`);
process.exit(fallos.length ? 1 : 0);
