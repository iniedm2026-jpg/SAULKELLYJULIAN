// Prueba del menú "Piezas y líneas" con los ejemplos obligatorios de la solicitud.
// Uso (desde fuente\):  node pruebas\piezas_lineas_e2e.mjs [url del HTML] [carpeta de capturas]
import path from 'node:path';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const dir = process.argv[3] || null; if (dir) fs.mkdirSync(dir, { recursive: true });
const res = [];
const ok = (n, c, d = '') => { res.push(!!c); console.log(`${c ? 'OK ' : 'NO '} ${n}${d ? ' · ' + d : ''}`); };
const b = await launch({ width: 1600, height: 900 });
await b.goto(url);
await b.waitFor('window.PM && PM.piezas.listo && PM.entorno.listo && PM.modo && PM.modo.actual === "pasamanos"', 240000);
await b.eval(`PM.tutorial.cerrarInvitacion && PM.tutorial.cerrarInvitacion()`); await b.sleep(2000);
const foto = async n => { if (dir) { await b.sleep(400); await b.shot(path.join(dir, n + '.png')); } };
const L = () => b.eval('__sim.pm.lineas.count');
// grupos mostrados y si todos sus miembros pertenecen a un conjunto de piezas dado
const gruposDe = expr => b.eval(`(()=>{const pn=__sim.pm.lineas, S=new Set(${expr}); const g=pn.shownGroups||[]; let fuera=0; for(const gi of g){ const miembros=pn.groupList[gi]; if(!miembros.some(i=>S.has(pn.pieces[i].part))) fuera++; } return {n:g.length, fuera, unicos:new Set(g).size}})()`);

ok('Catálogo enlazado al modelo', await b.eval('PM.piezas.sinEnlace === 0'), await b.eval('`${PM.piezas.raices.length} entradas de primer nivel`'));
await b.eval(`__sim.setState({explodeLevel:2})`); await b.sleep(3500);
ok('Al entrar al desarme: vista limpia con líneas de la selección', (await b.eval('PM.piezas.modo()')) === 'selected' && (await L()) === 0);
await b.eval(`PM.ui.abrirPanel('piezas')`);
// 1) 35B
await b.eval(`PM.piezas.seleccionar('nodo','35/35B')`); await b.sleep(900);
let g = await gruposDe(`PM.piezas.nodo('35/35B').partes`);
ok('1. «35B. Tubo conector»: se ven sus líneas', g.n > 0 && g.fuera === 0, `${g.n} líneas, todas del 35B`);
await foto('piezas_01_35B_tubo_conector');
// 2) 35
await b.eval(`PM.piezas.seleccionar('nodo','35')`); await b.sleep(900);
const n35 = await L(); g = await gruposDe(`PM.piezas.nodo('35').partes`);
ok('2. «35. Marco de soporte corto»: líneas de todo el conjunto', g.n > 0 && g.fuera === 0, `${g.n} líneas`);
await foto('piezas_02_35_marco_soporte_corto');
// sin duplicados al seleccionar conjunto y subpieza a la vez
await b.eval(`PM.piezas.seleccionar('nodo','35/35B',{agregar:true})`); await b.sleep(900);
ok('Conjunto + subpieza seleccionados: sin líneas duplicadas', (await L()) === n35 && (await gruposDe('[]')).unicos === (await gruposDe('[]')).n);
// modo conjunto con una subpieza
await b.eval(`PM.piezas.seleccionar('nodo','35/35B'); PM.piezas.ponerModo('assembly')`); await b.sleep(900);
ok('Modo «Líneas del conjunto» con 35B: líneas del 35 completo', (await L()) === n35);
await b.eval(`PM.piezas.ponerModo('selected')`);
// 3) dos tipos
await b.eval(`PM.piezas.seleccionar('nodo','35/35B'); PM.piezas.seleccionar('nodo','33',{agregar:true})`); await b.sleep(900);
const conteo = expr => b.eval(`(()=>{const pn=__sim.pm.lineas, S=new Set(${expr}); return (pn.shownGroups||[]).filter(gi=>pn.groupList[gi].some(i=>S.has(pn.pieces[i].part))).length})()`);
const c35b = await conteo(`PM.piezas.nodo('35/35B').partes`), c33 = await conteo(`PM.piezas.nodo('33').partes`), dos = await gruposDe(`[...PM.piezas.nodo('35/35B').partes, ...PM.piezas.nodo('33').partes]`);
ok('3. Dos tipos de piezas: se ven ambos grupos', c35b > 0 && c33 > 0 && dos.fuera === 0, `${dos.n} líneas: ${c35b} del 35B y ${c33} del 33`);
await foto('piezas_03_dos_tipos');
// 4) una instancia
await b.eval(`PM.piezas.seleccionar('inst', PM.piezas.nodo('30').instancias[5].id)`); await b.sleep(900);
g = await gruposDe(`PM.piezas.nodo('30').instancias[5].partes`);
ok('4. Una instancia: solo esa instancia', g.n >= 1 && g.fuera === 0, `${g.n} línea(s) del pin 30 · 6/40`);
await foto('piezas_04_una_instancia');
// 5) todas
await b.eval(`PM.piezas.ponerModo('all')`); await b.sleep(900);
const todas = await L(), total = await b.eval('__sim.pm.lineas.groups');
ok('5. «Todas las líneas»: todas las del desarme actual', todas > 0 && todas <= total, `${todas} líneas`);
await foto('piezas_05_todas_las_lineas');
// 6) sin líneas
await b.eval(`PM.piezas.ponerModo('none')`); await b.sleep(900);
ok('6. «Sin líneas»: desaparecen sin modificar el desarme', (await L()) === 0 && (await b.eval('__sim.getState().explodeLevel')) === 2);
// 7) limpiar selección
await b.eval(`PM.piezas.ponerModo('selected'); PM.piezas.seleccionar('nodo','35')`); await b.sleep(600);
await b.eval(`document.querySelector('[data-pm-accion="limpiar"]').click()`); await b.sleep(900);
ok('7. «Limpiar selección»: sin resaltado y sin líneas del modo selección', (await L()) === 0 && !(await b.eval('__sim.machine.hasHighlight')) && (await b.eval('PM.piezas.sel.length')) === 0);
// 8) selección en el modelo → árbol y ficha
const p = await b.eval(`(()=>{const T=__sim.THREE,cam=__sim.three.camera;const parts=PM.piezas.nodo('33').instancias[0].partes;const bx=new T.Box3();parts.forEach(p=>bx.expandByObject(p));const c=bx.getCenter(new T.Vector3()).project(cam);const r=__sim.three.gl.domElement.getBoundingClientRect();return [r.left+(c.x+1)/2*r.width, r.top+(1-c.y)/2*r.height]})()`);
await b.eval(`__sim.pm.vista('PASAMANOS',0.1)`); await b.sleep(900);
// primer píxel (en una rejilla) cuyo rayo impacta una pieza del mecanismo; se recuerda qué pieza es
const p2 = await b.eval(`(()=>{const T=__sim.THREE,cam=__sim.three.camera,r=__sim.three.gl.domElement.getBoundingClientRect();const rc=new T.Raycaster();const vis=__sim.machine.meshes.filter(m=>m.visible);for(let gy=-0.5;gy<=0.5;gy+=0.1)for(let gx=-0.6;gx<=0.6;gx+=0.1){rc.setFromCamera(new T.Vector2(gx,gy),cam);const h=rc.intersectObjects(vis,false)[0];if(h&&h.object.userData.part){window.__parteEsperada=h.object.userData.part;return [r.left+(gx+1)/2*r.width,r.top+(1-gy)/2*r.height]}}return null})()`);
if (!p2) throw new Error('no se encontró ninguna pieza en pantalla');
void p;
await b.click(p2[0], p2[1]); await b.sleep(900);
const tras = await b.eval(`({sel:PM.piezas.sel.map(x=>x.id), fila:!!document.querySelector('.pm-fila.sel, .pm-resultado.sel'), ficha:(document.querySelector('#pm-ficha')||{}).textContent||''})`);
const coincide = await b.eval('PM.piezas.sel.length===1 && !!__sim.machine.selectedPart && PM.piezas.partesSeleccion().has(__sim.machine.selectedPart)');
ok('8. Pieza elegida en el modelo: se actualizan árbol y ficha', coincide && tras.fila && tras.ficha.length > 20, `${tras.sel[0]} · ${tras.ficha.slice(0, 50)}`);
await foto('piezas_06_clic_en_modelo');
// 9) selección en el árbol → resalte en el modelo
await b.eval(`PM.ui.buscar('')`); await b.sleep(300);
await b.eval(`document.querySelector('.pm-fila[data-nodo="24"]').scrollIntoView({block:'center'})`);
const f = await b.eval(`(()=>{const r=document.querySelector('.pm-fila[data-nodo="24"] .pm-nombre').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()`);
await b.click(f[0], f[1]); await b.sleep(900);
const resaltado = await b.eval(`(()=>{const ps=PM.piezas.nodo('24').partes; let n=0; ps.forEach(p=>p.traverse(o=>{if(o.isMesh&&o.material&&o.material.emissive&&o.material.emissive.getHexString()==='ff8a00')n++})); return {n, hl:__sim.machine.hasHighlight}})()`);
ok('9. Pieza elegida en el árbol: se resalta en el modelo', resaltado.hl && resaltado.n > 0, `${resaltado.n} mallas resaltadas del 24`);
await foto('piezas_07_seleccion_en_arbol');
// etiquetas independientes
const visibles = () => b.eval(`PM.piezas.nodo('24').partes.filter(p=>{let v=false;p.traverse(o=>{if(o.isMesh&&o.visible)v=true});return v}).length`);
const v0 = await visibles();
await b.eval('PM.piezas.ponerEtiquetas(false)'); await b.sleep(400);
const sinEtq = await b.eval(`document.querySelectorAll('.pm-etiqueta').length && getComputedStyle(document.querySelector('.pm-etiquetas')).display`);
ok('Ocultar etiquetas no oculta piezas', (await visibles()) === v0 && (sinEtq === 'none' || sinEtq === 0));
await b.eval('PM.piezas.ponerEtiquetas(true)'); await b.sleep(400);
ok('Etiquetas con nombre de la selección', (await b.eval(`document.querySelectorAll('.pm-etiqueta').length`)) > 0);
// los extremos de las líneas siguen a las piezas (separación y movimiento)
await b.eval(`PM.piezas.ponerModo('all')`); await b.sleep(900);
const ext = () => b.eval(`(()=>{const l=__sim.three.scene.getObjectByName('LINEAS_GUIA_DESARME'); const a=l.geometry.attributes.instanceStart.data.array; return Array.from(a.slice(0,12)).map(v=>+v.toFixed(3))})()`);
const e0 = await ext(); await b.eval('PM.piezas.ponerSeparacion(1.8)'); await b.sleep(2500); const e1 = await ext(); await b.eval('PM.piezas.ponerSeparacion(1)'); await b.sleep(2500);
ok('Los extremos de las líneas siguen a las piezas al cambiar la separación', JSON.stringify(e0) !== JSON.stringify(e1));
// armado final
await b.eval('__sim.pm.armarTodo(); __sim.setState({explodeLevel:0})'); await b.waitFor(`__sim.machine.parts.every(p=>!p.userData.restPos || p.userData.userRemoved || p.position.distanceTo(p.userData.restPos)<1e-6)`, 30000);
ok('Armado correcto después de desarmar', await b.eval(`(()=>{let m=0;for(const p of __sim.machine.parts){const u=p.userData;if(u.restPos&&!u.userRemoved)m=Math.max(m,p.position.distanceTo(u.restPos))}return m<1e-6})()`));
ok('Sin líneas con el mecanismo armado', (await L()) === 0);
const err = b.logs.filter(l => /\[error\]|exception/i.test(l));
ok('Consola sin errores', !err.length, err.slice(0, 2).join(' | '));
await b.close();
const fallos = res.filter(x => !x).length;
console.log(fallos ? `RESULTADO: ${fallos} fallo(s)` : `RESULTADO: ${res.length} comprobaciones correctas`);
process.exit(fallos ? 1 : 0);
