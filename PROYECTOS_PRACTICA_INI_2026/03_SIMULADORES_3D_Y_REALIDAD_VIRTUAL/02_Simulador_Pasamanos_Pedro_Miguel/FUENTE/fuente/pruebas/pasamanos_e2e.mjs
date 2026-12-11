// Modo pasamanos (inicio de la aplicación): enfoque en el mecanismo sin barcos, integridad del CAD principal
// (todas las piezas, escalera con todos sus triángulos), mover / pausar con los botones reales y orden de la
// secuencia, bloqueos de las compuertas, desarme solo del mecanismo principal, alojamiento en el nicho con la hoja
// abierta y cambios de modo repetidos sin estados incoherentes.
// Uso (desde fuente\):  node pruebas\pasamanos_e2e.mjs [url del HTML] [carpeta de capturas]
import path from 'node:path';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const capturas = process.argv[3] ? path.resolve(process.argv[3]) : null; if (capturas) fs.mkdirSync(capturas, { recursive: true });
const res = []; const ok = (n, c, d = '') => { res.push({ n, c: !!c, d }); console.log(`${c ? 'OK  ' : 'FALLO'} ${n}${d ? ' · ' + d : ''}`); };
const b = await launch({ width: 1600, height: 900 });
const red = []; b.on(m => { if (m.method === 'Network.requestWillBeSent') red.push(m.params.request.url); }); await b.send('Network.enable');
try {
  await b.goto(url);
  await b.waitFor('window.PM && PM.modo && PM.modo.actual === "pasamanos" && PM.piezas && PM.piezas.listo', 240000);
  await b.sleep(2500);
  if (capturas) await b.shot(path.join(capturas, 'inicio_pasamanos.png'));
  // ---- inicio
  await b.eval(`window.__vis=sel=>{const e=typeof sel==='string'?document.querySelector(sel):sel;return !!e&&!e.hidden&&getComputedStyle(e).display!=='none'&&getComputedStyle(e).visibility!=='hidden'&&e.getClientRects().length>0};window.__vis3=o=>{for(let p=o;p;p=p.parent)if(!p.visible)return false;return true};0`);
  const ini = await b.eval(`(()=>{const S=__sim,T=S.THREE,cam=S.three.camera;const bx=new T.Box3();S.machine.meshes.forEach(m=>{const t=m.userData.part&&m.userData.part.userData.partType;if(t&&t!=='compuerta_miter'&&t!=='escalera_referencia')bx.expandByObject(m)});
    const c=bx.getCenter(new T.Vector3()).project(cam);const esq=[];for(const x of [bx.min.x,bx.max.x])for(const y of [bx.min.y,bx.max.y])for(const z of [bx.min.z,bx.max.z])esq.push(new T.Vector3(x,y,z).project(cam));
    const fr=esq.filter(p=>Math.abs(p.x)<=1&&Math.abs(p.y)<=1&&p.z<1).length;
    return {modo:PM.modo.actual,herr:PM.herramientas(),cam:S.getState().cameraMode,barcos:__vis3(PM.crucero.grupoBarco),mulas:__vis3(PM.crucero.grupoMulas),puente:__vis3(PM.region.puente),mira:__vis3(PM.region.miraflores),menu:S.getState().mainMenu,
      centro:[+c.x.toFixed(2),+c.y.toFixed(2)],esquinas:fr,cad:S.machine.root.visible,dialogoBloqueante:!!document.querySelector('.pm-dialogo'),
      botones:['mover','pausa','vistas','piezas','desarmar','plano','esclusas'].map(id=>__vis('[data-pm-a="'+id+'"]')),
      ocultosEsclusas:!__vis('.pm-barra-b')&&!__vis('.views')&&!__vis('.delivery-return')&&!__vis('.pm-volver')}})()`);
  ok('Abre directamente en el pasamanos (sin menú inicial ni diálogo que tape)', ini.modo === 'pasamanos' && ini.herr && ini.cam === 'inspection' && !ini.menu && !ini.dialogoBloqueante);
  ok('Sin barcos, locomotoras, puente ni Miraflores en el inicio', !ini.barcos && !ini.mulas && !ini.puente && !ini.mira);
  ok('La cámara encuadra el mecanismo principal', Math.abs(ini.centro[0]) < 0.45 && Math.abs(ini.centro[1]) < 0.45 && ini.esquinas >= 6, `centro en pantalla ${ini.centro} · ${ini.esquinas}/8 esquinas de su caja visibles`);
  ok('Controles iniciales del pasamanos: mover, pausa, vistas, piezas, desarmar, plano y esclusas completas', ini.botones.every(Boolean));
  ok('Sin controles de operación de esclusas en el modo pasamanos', ini.ocultosEsclusas);
  // ---- integridad del CAD principal
  const cad = await b.eval(`(()=>{const S=__sim,M=S.machine,E=PM.disp.escalera;let tri=0;const partes=new Set();let ocultas=0;
    for(const m of M.meshes){const g=m.geometry;tri+=(g.index?g.index.count:g.attributes.position.count)/3;if(m.userData.part)partes.add(m.userData.part);let v=m.visible;for(let p=m.parent;p&&v;p=p.parent)if(!p.visible&&p!==M.root.parent)v=false;if(!v)ocultas++;}
    return {mallas:M.meshes.length,partes:partes.size,triangulos:Math.round(tri),ocultas,escTris:E.trisTotal,escOrig:E.trisOrig,sinEnlace:PM.piezas.sinEnlace,partesCatalogo:PM.catalogo.partesModelo,asignadas:PM.catalogo.asignadas,raiz:M.root.visible}})()`);
  ok('El mecanismo principal se dibuja con su CAD completo', cad.raiz && cad.ocultas === 0, `${cad.mallas} mallas · ${cad.partes} piezas · ${cad.triangulos.toLocaleString('es')} triángulos · ${cad.ocultas} ocultas`);
  ok('Todas las piezas del catálogo están enlazadas al modelo', cad.sinEnlace === 0 && cad.asignadas === cad.partesCatalogo, `${cad.asignadas}/${cad.partesCatalogo}`);
  ok('La escalera conserva toda su geometría CAD', cad.escTris === cad.escOrig && cad.escOrig > 1e6, `${cad.escTris.toLocaleString('es')} de ${cad.escOrig.toLocaleString('es')} triángulos`);
  // ---- mover el pasamanos con el botón real: orden aviso → escalera → pasamanos
  const fases = []; let prev = '';
  await b.eval(`document.querySelector('[data-pm-a="mover"]').click()`);
  for (let i = 0; i < 400; i++) {
    const s = await b.eval(`(()=>{const k=PM.op.conj('O','G2');return {luz:k.luz,esc:+k.esc.toFixed(3),pas:+PM.op.pasMain().toFixed(3),fase:k.tarea?k.tarea.fase:'',txt:PM.ui.estadoPasamanos().txt,a:k.a}})()`);
    const f = s.fase || (s.esc <= 1e-3 && s.pas <= 1e-3 ? 'recogido' : '');
    if (f && f !== prev) { fases.push(f); prev = f; }
    if (f === 'recogido') break;
    if (i === 20 && capturas) await b.shot(path.join(capturas, 'pasamanos_aviso.png'));
    await b.sleep(150);
  }
  ok('«Bajar pasamanos»: aviso, escalera y pasamanos en ese orden', fases.join('>') === 'aviso>escaleras>pasamanos>recogido', fases.join(' → '));
  // como haría una persona: se espera a que la barra muestre «Subir pasamanos» habilitado
  await b.waitFor(`(()=>{const x=document.querySelector('[data-pm-a="mover"]');return !x.disabled && /Subir/.test(x.textContent)})()`, 10000).catch(() => {});
  if (capturas) await b.shot(path.join(capturas, 'pasamanos_abajo.png'));
  const abajo = await b.eval(`(()=>{const k=PM.op.conj('O','G2');return {luz:k.luz,a:k.a,txt:PM.ui.estadoPasamanos().txt,boton:document.querySelector('[data-pm-a="mover"]').textContent}})()`);
  ok('Pasamanos abajo con la luz encendida y las hojas cerradas', abajo.luz && abajo.a === 0 && /Subir/.test(abajo.boton), abajo.txt);
  // pausa a mitad de la subida
  await b.eval(`document.querySelector('[data-pm-a="mover"]').click()`);
  await b.waitFor(`!document.querySelector('[data-pm-a="pausa"]').disabled && PM.op.pasMain() > 0.02`, 20000).catch(() => {});
  await b.eval(`document.querySelector('[data-pm-a="pausa"]').click()`); await b.sleep(300);
  const p1 = await b.eval(`PM.op.pasMain()`); await b.sleep(1200); const p2 = await b.eval(`PM.op.pasMain()`);
  ok('«Pausar» detiene el pasamanos donde está', p1 === p2 && (await b.eval('PM.op.pausado')), `posición ${p1.toFixed(3)}`);
  await b.eval(`document.querySelector('[data-pm-a="pausa"]').click()`);
  const fases2 = ['pasamanos']; prev = 'pasamanos';   // la subida ya empezó antes de la pausa
  for (let i = 0; i < 400; i++) {
    const s = await b.eval(`(()=>{const k=PM.op.conj('O','G2');return {luz:k.luz,fase:k.tarea?k.tarea.fase:'',hab:PM.op.pasoHabilitado(k)}})()`);
    const f = s.fase || (s.hab ? 'habilitado' : ''); if (f && f !== prev) { fases2.push(f); prev = f; }
    if (s.hab) break; await b.sleep(150);
  }
  ok('«Continuar» y «Subir pasamanos»: pasamanos, escalera y luz apagada, en ese orden', fases2.join('>') === 'pasamanos>escaleras>habilitado', fases2.join(' → '));
  // ---- bloqueos: con el paso puesto las compuertas no se mueven, en ningún mando
  const bl = await b.eval(`(()=>{const O=PM.op;const r=O.cmd.compuerta('O','G2','abrir');const m=O.motivo;return {ok:r.ok,motivo:m,a:O.conj('O','G2').a,mov:O.conj('O','G2').mov}})()`);
  ok('Con el paso desplegado las compuertas no abren y se explica el motivo', !bl.ok && bl.a === 0 && bl.mov === 0 && /escalera|pasamanos|aviso/i.test(bl.motivo), bl.motivo);
  await b.eval('__sim.cmd.retract()'); await b.sleep(500);
  ok('El mando técnico «Retraer» respeta el bloqueo (exige aviso y escalera recogida)', (await b.eval('__sim.motion.dir')) === 0 && (await b.eval('__sim.motion.e')) > 0.999);
  // ---- desarme: solo el mecanismo principal
  const firmaRep = `(()=>{let s=0;for(const bt of PM.replicas.batches){const a=bt.mesh.instanceMatrix.array;for(let i=0;i<Math.min(a.length,bt.mesh.count*16);i+=7)s+=a[i];}return +s.toFixed(4)})()`;
  const rep0 = await b.eval(firmaRep);
  await b.eval(`document.querySelector('[data-pm-a="desarmar"]').click()`); await b.sleep(400);
  await b.eval(`document.querySelector('[data-pm-nivel="3"]').click()`); await b.sleep(3500);
  const des = await b.eval(`(()=>{let peor=0;for(const p of __sim.machine.parts){const u=p.userData;if(!u.restPos)continue;peor=Math.max(peor,p.position.distanceTo(u.restPos));}return {peor,nivel:__sim.getState().explodeLevel,pausa:PM.op.pausado}})()`);
  if (capturas) await b.shot(path.join(capturas, 'pasamanos_desarmado.png'));
  const rep1 = await b.eval(firmaRep);
  ok('«Desarmar» separa las piezas del mecanismo principal', des.peor > 0.05 && des.nivel === 3, `desplazamiento máximo ${des.peor.toFixed(2)} m`);
  ok('Las otras hojas no se desarman ni se deforman', rep0 === rep1);
  ok('La operación queda en pausa durante el desarme', des.pausa);
  await b.eval(`document.querySelector('[data-pm-a="desarmar"]').click()`);
  for (let i = 0; i < 30; i++) { await b.sleep(400); if ((await b.eval(`(()=>{let peor=0;for(const p of __sim.machine.parts){const u=p.userData;if(!u.restPos)continue;peor=Math.max(peor,p.position.distanceTo(u.restPos));}return peor})()`)) < 1e-6) break; }
  ok('«Armar» devuelve cada pieza a su posición exacta', (await b.eval(`(()=>{let peor=0;for(const p of __sim.machine.parts){const u=p.userData;if(!u.restPos)continue;peor=Math.max(peor,p.position.distanceTo(u.restPos));}return peor})()`)) < 1e-6 && !(await b.eval('PM.op.pausado')));
  // ---- alojamiento: paso recogido, hojas MG 57 / MG 56 abiertas, mecanismo y escalera dentro del nicho
  await b.eval(`PM.op.cmd.retirarPaso('O','G2')`); await b.waitFor(`PM.op.recogido(PM.op.conj('O','G2'))`, 120000);
  await b.eval(`PM.op.cmd.multiplicador(60); PM.op.vias.O.zonas[2]=PM.op.vias.O.zonas[1]; PM.op.cmd.compuerta('O','G2','abrir')`);
  await b.waitFor(`PM.op.conj('O','G2').a >= 0.9999 && PM.op.conj('O','G2').mov === 0`, 60000); await b.sleep(600);
  const aloj = await b.eval(`(()=>{const S=__sim,T=S.THREE,Fi=S.lock.frame.clone().invert(),c=PM.disp.calcular(),P=PM.disp.P,v=new T.Vector3();const res={puntos:0,fuera:0,peor:0,ejemplo:null};
    const h=c.hojas.find(x=>x.id==='MG57'),n=h.nicho;S.machine.root.updateMatrixWorld(true);
    for(const m of S.machine.meshes){const at=m.geometry.attributes.position,st=Math.max(1,Math.floor(at.count/(m.userData.pmStairCAD?1500:300)));
      for(let i=0;i<at.count;i+=st){v.fromBufferAttribute(at,i).applyMatrix4(m.matrixWorld).applyMatrix4(Fi);res.puntos++;const p=v,d=h.sig*(p.z-h.zF);if(d<=0.02||p.y>c.top+0.02)continue;let exc=0;
        if(p.x<n.x0||p.x>n.x1)exc=Math.max(exc,Math.min(Math.abs(p.x-n.x0),Math.abs(p.x-n.x1)));if(d>n.prof)exc=Math.max(exc,d-n.prof);
        if(p.x<n.labioX&&p.y>P.yLabio-0.01)exc=Math.max(exc,p.y-P.yLabio);if(p.x>=n.labioX&&d>P.franja&&p.y>c.top-0.3)exc=Math.max(exc,p.y-(c.top-0.3));
        if(exc>0.01){res.fuera++;if(exc>res.peor){res.peor=exc;res.ejemplo=((m.userData.part&&m.userData.part.userData.partType)||'')+' '+p.toArray().map(x=>x.toFixed(2)).join(',');}}}}
    return res})()`);
  if (capturas) { await b.eval(`(()=>{const T=__sim.THREE,F=__sim.lock.frame,c=PM.disp.calcular(),h=c.hojas.find(x=>x.id==='MG57');const P=(w,s,y)=>new T.Vector3(h.xh+h.u.x*w+h.n.x*s,y,h.zh+h.u.z*w+h.n.z*s).applyMatrix4(F);__sim.run('viewTo',P(8,-9,7),P(8,0,0),0.01)})()`); await b.sleep(1500); await b.shot(path.join(capturas, 'pasamanos_hoja_abierta_alojada.png')); }
  ok('Con la hoja abierta, el mecanismo y la escalera guardada quedan dentro del nicho', aloj.fuera === 0, `${aloj.puntos} puntos revisados · ${aloj.fuera} fuera${aloj.ejemplo ? ' · peor ' + aloj.peor.toFixed(2) + ' m en ' + aloj.ejemplo : ''}`);
  ok('Con las hojas abiertas el pasamanos no puede subir', !(await b.eval(`PM.op.cmd.habilitarPaso('O','G2').ok`)));
  // ---- cambios de modo repetidos
  let coherente = true; const detalles = [];
  for (let k = 0; k < 3; k++) {
    await b.eval(`document.querySelector('[data-pm-a="esclusas"]').click()`); await b.sleep(1800);
    const e = await b.eval(`({m:PM.modo.actual,herr:PM.herramientas(),barcos:__vis3(PM.crucero.grupoBarco),espera:Object.values(PM.op.barcos).every(B=>B.estado==='espera'),barraA:__vis('.pm-barra-a'),barraB:__vis('.pm-barra-b'),hojas:PM.op.cerrada(PM.op.conj('O','G2'))})`);
    if (!(e.m === 'esclusas' && !e.herr && e.barcos && e.espera && !e.barraA && e.barraB && e.hojas)) { coherente = false; detalles.push('esclusas ' + JSON.stringify(e)); }
    await b.eval(`document.querySelector('[data-pm-a="volverArriba"]').click()`); await b.sleep(1800);
    const p = await b.eval(`({m:PM.modo.actual,herr:PM.herramientas(),barcos:__vis3(PM.crucero.grupoBarco),barraA:__vis('.pm-barra-a'),barraB:__vis('.pm-barra-b'),panelEsclusas:!!document.querySelector('#pm-panel-avanzado:not([hidden]),#pm-panel-entorno:not([hidden])'),cad:__sim.machine.root.visible})`);
    if (!(p.m === 'pasamanos' && p.herr && !p.barcos && p.barraA && !p.barraB && !p.panelEsclusas && p.cad)) { coherente = false; detalles.push('pasamanos ' + JSON.stringify(p)); }
  }
  ok('Tres cambios de modo de ida y vuelta sin estados incoherentes', coherente, detalles.join(' | '));
  // ---- hojas dibujadas: en el modo pasamanos solo MG 57 y MG 56 (con sus cilindros y escaleras: la de MG 57 es el CAD y la
  // de MG 56, réplica); en «Ver esclusas completas», todas (réplicas)
  const hojasVistas = `(()=>{const T=__sim.THREE,R=PM.replicas,c=PM.disp.calcular(),e=new T.Matrix4();const cuenta=m=>{let n=0;if(!m)return -1;for(let i=0;i<m.count;i++){m.getMatrixAt(i,e);if(Math.abs(e.determinant())>1e-12)n++}return n};
    const sc=__sim.three.scene;return {ids:c.hojas.filter(h=>!R.filtro||R.filtro(h)).map(h=>h.id).sort().join(','),total:c.hojas.length,cil:cuenta(R.cil&&R.cil.camisa),escaleras:R.batches.filter(x=>x.body==='ESCC_0'&&x.mesh.material===R.batches.find(y=>y.body==='ESCC_0').mesh.material).reduce((t,x)=>t+x.mesh.count+(x.farMesh?x.farMesh.count:0),0),cadEscalera:!!(PM.disp.escalera&&__sim.machine.root.visible)}})()`;
  const vp = await b.eval(hojasVistas);
  await b.eval(`document.querySelector('[data-pm-a="esclusas"]').click()`); await b.sleep(1800); const ve = await b.eval(hojasVistas);
  await b.eval(`document.querySelector('[data-pm-a="volverArriba"]').click()`); await b.sleep(1800); const vp2 = await b.eval(hojasVistas);
  ok('Modo pasamanos: solo las hojas MG 57 y MG 56; en «Ver esclusas completas», todas', vp.ids === 'MG56,MG57' && vp.cil === 2 && vp.escaleras === 1 && vp.cadEscalera && ve.ids.split(',').length === ve.total && ve.cil === ve.total && ve.escaleras === ve.total && vp2.ids === vp.ids && vp2.cil === 2 && vp2.escaleras === 1,
    `pasamanos: ${vp.ids} (cilindros ${vp.cil}, escalera CAD en MG 57 ${vp.cadEscalera ? 'sí' : 'no'} y ${vp.escaleras} réplica) · esclusas: ${ve.ids.split(',').length} hojas (cilindros ${ve.cil}, escaleras ${ve.escaleras}) · de vuelta: ${vp2.ids}`);
  const errores = b.logs.filter(l => /\[error\]|exception/i.test(l));
  ok('Sin errores de JavaScript ni WebGL', errores.length === 0, errores.slice(0, 3).join(' | '));
  const externas = red.filter(u => !/^(file|blob|data|chrome|about):/i.test(u) && !/^http:\/\/(localhost|127\.0\.0\.1)/i.test(u));
  ok('Sin peticiones a Internet', externas.length === 0, externas.slice(0, 3).join(' '));
} catch (e) { ok('Ejecución de la prueba', false, e.message); }
finally { await b.close(); }
const fallos = res.filter(r => !r.c).length;
console.log(`\n${res.length - fallos}/${res.length} comprobaciones correctas`);
process.exitCode = fallos ? 1 : 0;
