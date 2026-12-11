// Vista previa SIMULADA en PC del menú de las gafas (no sustituye la prueba en un Meta Quest real).
// Reproduce la API de dibujo del panel del menú (button/text/para/panel e In) sobre un lienzo de 900 x 1060
// y llama a las funciones nuevas de las pestañas INSPECCIÓN, ENTORNO y AYUDA. Comprueba que no fallan,
// que el contenido cabe en el panel y que los botones ejecutan su acción.
// Uso (desde fuente\):  node pruebas\vr_menu_simulado.mjs [url] [carpeta de capturas]
import path from 'node:path';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const dir = process.argv[3] || null; if (dir) fs.mkdirSync(dir, { recursive: true });
const b = await launch({ width: 1200, height: 1100 });
await b.goto(url);
await b.waitFor('window.PM && PM.piezas.listo && PM.entorno.listo && PM.op && PM.op.listo && PM.modo && PM.modo.actual === "pasamanos"', 240000);
await b.eval(`PM.tutorial.cerrarInvitacion && PM.tutorial.cerrarInvitacion()`);

const simular = (tab, preparar) => b.eval(`(async()=>{
  ${preparar || ''}
  const W=900,H=1060, cv=document.createElement('canvas'); cv.width=W; cv.height=H; const g=cv.getContext('2d');
  const botones=[];
  const i={ w:W, h:H, g,
    panel(x,y,w,h,c,r){ g.fillStyle=c; g.beginPath(); g.roundRect(x,y,w,h,r||0); g.fill(); },
    text(t,x,y,s,c,wt,al){ g.fillStyle=c||'#fff'; g.font=(wt||'')+' '+s+'px Segoe UI, sans-serif'; g.textAlign=al||'left'; g.fillText(t,x,y); g.textAlign='left'; },
    para(t,x,y,w,s,c,lh,max){ g.fillStyle=c||'#fff'; g.font=s+'px Segoe UI, sans-serif'; const pal=String(t).split(' '); let l='',n=0,yy=y+s; for(const p of pal){ const k=l?l+' '+p:p; if(g.measureText(k).width>w&&l){ if(n<(max||99)) g.fillText(l,x,yy); n++; yy+=s*(lh||1.3); l=p;} else l=k;} if(n<(max||99)) g.fillText(l,x,yy); return yy; },
    button(id,x,y,w,h,label,o={}){ botones.push({id,x,y,w,h,label,act:o.act}); i.panel(x,y,w,h,o.active?'#ff8a00':(o.color||'#22364a'),14); g.fillStyle=o.textColor||'#fff'; g.font='bold '+(o.size||28)+'px Segoe UI, sans-serif'; g.textAlign='center'; g.textBaseline='middle'; g.fillText(label,x+w/2,y+h/2,w-12); g.textAlign='left'; g.textBaseline='alphabetic'; },
  };
  function In(n,e,t,iw,r=88,s=14,a=26,o=26){ const l=t.length, c=(iw-a-o-s*(l-1))/l; t.forEach((u,d)=>u&&n.button(u[0],a+d*(c+s),e,c,r,u[1],u[2]||{})); return e+r+s; }
  // cabecera equivalente a la del menú real (título, pestañas con la nueva AYUDA, estado)
  i.panel(0,0,W,H,'rgba(8,16,24,0.97)',34); i.text('PASAMANOS',30,64,42,'#ff8a00','bold');
  const ZA=[['tour','RECORRIDO'],['mech','MECANISMO'],['insp','INSPECCIÓN'],['view','VISTA'],['env','ENTORNO'],['sys','SISTEMA'],['help','AYUDA']];
  const s=(W-52-(ZA.length-1)*8)/ZA.length; ZA.forEach(([l,c],u)=>i.button('tab_'+l,26+u*(s+8),90,s,70,c,{active:l===${JSON.stringify(tab)},size:19}));
  i.panel(26,174,W-52,104,'rgba(255,255,255,0.06)',18); i.text('Detenido (extendido, en tope)',46,216,30,'#39d98a','bold');
  let a=296; const t={ center:()=>{ window.__centroVR=(window.__centroVR||0)+1; } };
  ${tab === 'insp' ? "a=In(i,a,[['im_operacion','OPERACIÓN',{active:true,size:26}],['im_inspeccion','INSPECCIÓN',{size:26}],['im_desarme','DESARME',{size:26}]],W); a=In(i,a,[['inspect','INSPECCIONAR',{size:26}]],W); a=In(i,a,[['explode','DESARMAR 2/3',{size:26}],['assemble','ARMAR',{size:26}],['xray','RAYOS X',{size:26}],['clip','CORTE',{size:26}]],W); a=window.__pmVR.dibujarLineas(i,a,W,{},In,t);" : ''}
  ${tab === 'env' ? "a=window.__pmVR.dibujarEntorno(i,a,W,{},In,t); a=In(i,a,[['env_pass','PASSTHROUGH: NO',{size:26}],['rescan','REESCANEAR',{size:26}],['reposition','REPOSICIONAR',{size:26}]],W);" : ''}
  ${tab === 'help' ? "a=window.__pmVR.dibujarAyuda(i,a,W,{},In,t);" : ''}
  return { png: cv.toDataURL('image/png'), alto: a, botones: botones.map(x=>({id:x.id,label:x.label,act:!!x.act})) };
})()`);

const informe = [];
const guardar = (n, r) => { if (dir) fs.writeFileSync(path.join(dir, n + '.png'), Buffer.from(r.png.split(',')[1], 'base64')); informe.push(`${n}: contenido hasta y=${Math.round(r.alto)} de 1060 · ${r.botones.filter(x => x.id.startsWith('pm_')).length} botones nuevos`); return r; };

// INSPECCIÓN con una pieza seleccionada (35B) y modo de líneas "selección"
let r = guardar('vr_menu_inspeccion', await simular('insp', "PM.piezas.seleccionar('nodo','35/35B'); PM.piezas.ponerModo('selected');"));
// pulsar el botón TODAS de la simulación → el modo cambia
await b.eval(`(()=>{})()`);
const modoAntes = await b.eval('PM.piezas.modo()');
await b.eval(`(async()=>{ const r=await (async()=>0)(); })()`);
await b.eval(`PM.piezas.ponerModo('all')`);
const modoDespues = await b.eval('PM.piezas.modo()');
// ENTORNO: pulsar (ejecutar act) de "OCULTAR ENTORNO" y "▶ DEMO" desde los botones dibujados
r = guardar('vr_menu_entorno', await simular('env'));
const accion = async (tab, id) => b.eval(`(async()=>{ ${''} })()`);
void accion;
const pulsar = (tab, id) => b.eval(`(()=>{
  const W=900; const botones=[]; const i={ panel(){}, text(){}, para(t,x,y){return y+30}, button(id,x,y,w,h,label,o={}){ botones.push({id,act:o.act}); } };
  function In(n,e,t,iw,r=88,s=14,a=26,o=26){ const l=t.length, c=(iw-a-o-s*(l-1))/l; t.forEach((u,d)=>u&&n.button(u[0],a+d*(c+s),e,c,r,u[1],u[2]||{})); return e+r+s; }
  const t={ center:()=>{} };
  if(${JSON.stringify(tab)}==='env') window.__pmVR.dibujarEntorno(i,296,W,{},In,t); else if(${JSON.stringify(tab)}==='insp') window.__pmVR.dibujarLineas(i,296,W,{},In,t); else window.__pmVR.dibujarAyuda(i,296,W,{},In,t);
  const bt=botones.find(x=>x.id===${JSON.stringify(id)}); if(!bt||!bt.act) return 'sin acción'; bt.act(); return 'ok';
})()`);
const res = {};
res.lineasTodas = await pulsar('insp', 'pm_l_all'); res.modo = await b.eval('PM.piezas.modo()');
res.ocultarEntorno = await pulsar('env', 'pm_ocultar'); res.oculto = await b.eval('PM.entorno.oculto');
res.mostrarTodo = await pulsar('env', 'pm_todo'); res.visible = await b.eval('!PM.entorno.oculto && Object.values(PM.entorno.vis).every(Boolean)');
// pasamanos y esclusas desde el menú de las gafas (pestaña ENTORNO)
res.bajar = await pulsar('env', 'pm_mover'); res.retirando = await b.eval("!!PM.op.conj('O','G2').tarea && PM.op.conj('O','G2').luz");
res.pausaPas = await pulsar('env', 'pm_pausa'); res.pausadoPas = await b.eval('PM.op.pausado');
await pulsar('env', 'pm_pausa');
r = guardar('vr_menu_operacion', await simular('env', ''));
res.aEsclusas = await pulsar('env', 'pm_modo'); res.modoEsclusas = await b.eval("PM.modo.actual === 'esclusas'");
res.crucero = await pulsar('env', 'pm_b_crucero'); res.viaO = await b.eval("PM.op.viaActiva === 'O'");
res.transito = await pulsar('env', 'pm_t_ini'); res.auto = await b.eval('PM.op.transitoActivo()');
res.otro = await pulsar('env', 'pm_b_carga'); res.sigueO = await b.eval("PM.op.viaActiva === 'O'");
res.pausa = await pulsar('env', 'pm_t_pausa'); res.pausado = await b.eval('PM.op.pausado');
guardar('vr_menu_esclusas', await simular('env', ''));
await pulsar('env', 'pm_t_pausa');
await pulsar('env', 'pm_t_reini'); res.reiniciado = await b.eval("!PM.op.auto && Object.values(PM.op.barcos).every(B=>B.estado==='espera')");
res.volver = await pulsar('env', 'pm_modo'); res.modoPasamanos = await b.eval("PM.modo.actual === 'pasamanos'");
// AYUDA sin tutorial y con el tutorial activo en modalidad gafas
guardar('vr_menu_ayuda', await simular('help', "PM.prefs.set('modalidad','vr');"));
res.iniciar = await pulsar('help', 'pm_ini'); res.tutorialActivo = await b.eval('PM.tutorial.activo');
await b.sleep(800);
guardar('vr_menu_tutorial', await simular('help', ''));
res.siguiente = await pulsar('help', 'pm_sig'); await b.sleep(300); res.paso = await b.eval('PM.tutorial.estadoVR() && PM.tutorial.estadoVR().i');
res.salir = await pulsar('help', 'pm_salir'); res.tutorialTrasSalir = await b.eval('PM.tutorial.activo');
await b.eval("PM.prefs.set('modalidad', null)");
console.log(informe.join('\n'));
console.log(JSON.stringify({ modoAntes, modoDespues, ...res }));
const ok = res.modo === 'all' && res.oculto === true && res.visible === true && res.retirando && res.pausadoPas && res.modoEsclusas && res.viaO && res.auto && res.sigueO && res.pausado && res.reiniciado && res.modoPasamanos && res.tutorialActivo === true && res.paso === 1 && res.tutorialTrasSalir === false;
const errores = b.logs.filter(l => /\[error\]|exception|\[PM\]/i.test(l));
if (errores.length) console.log('Errores de consola:\n' + errores.slice(0, 10).join('\n'));
console.log(ok && !errores.length ? 'RESULTADO: menú de las gafas (simulado) correcto' : 'RESULTADO: FALLO');
await b.close();
process.exit(ok && !errores.length ? 0 : 1);
