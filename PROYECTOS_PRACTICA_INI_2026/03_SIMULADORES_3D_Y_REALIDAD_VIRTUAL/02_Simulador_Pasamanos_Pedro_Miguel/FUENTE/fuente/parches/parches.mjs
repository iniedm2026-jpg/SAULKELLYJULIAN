// Parches puntuales sobre el bundle original (PASAMANOS_NUEVA_VERSION.html 5.1.2, script de módulo).
// Cada parche debe coincidir exactamente UNA vez; si no, la compilación se detiene.
// Los parches solo abren "puntos de enganche" (window.__pm*) que usan las extensiones de fuente/extensiones.
// Si una extensión no está cargada, el comportamiento original se conserva.

export const PARCHES = [
  // ---------- Integración general
  {
    id: 'tick-por-frame',
    motivo: 'Ejecutar las extensiones dentro del bucle de render (también en WebXR, donde no corre requestAnimationFrame de la ventana).',
    buscar: 'function h6(){return _i((n,e)=>gj(Math.min(e,.1))),null}',
    reemplazo: 'function h6(){return _i((n,e)=>gj(Math.min(e,.1))),null}function PMtick(){return _i((n,e)=>{window.__pmTick&&window.__pmTick(n,e)}),null}',
  },
  { id: 'tick-montaje', buscar: 'C.jsx(h6,{})', reemplazo: 'C.jsx(h6,{}),C.jsx(PMtick,{})' },
  {
    id: 'api-interna',
    motivo: 'Exponer a las extensiones utilidades internas ya existentes (iluminación/entorno, avisos, vistas, modo de trabajo, armado, inspección).',
    buscar: 'window.__sim={getState:at,',
    reemplazo: 'window.__sim={pm:{entorno:Lt,aviso:Ct,vista:Va,modoTrabajo:Bf,armarTodo:wx,inspeccion:Kt,lineas:pn,studio:ir,mundo:Ve},getState:at,',
  },
  {
    id: 'ui-herramientas',
    motivo: 'Permitir abrir/cerrar "Inspeccionar mecanismo" desde el tutorial y los menús nuevos.',
    buscar: 'function p6(){const[n,e]=le.useState(!1)',
    reemplazo: 'function p6(){const[n,e]=le.useState(!1),pmUI=(window.__pmUI={herramientas:n,abrir:()=>{Ge({mainMenu:!1,cameraMode:"inspection",uiCompact:!1}),e(!0)},cerrar:()=>e(!1)})',
  },
  // ---------- Líneas del desarme
  {
    id: 'lineas-filtro',
    motivo: 'Modos de líneas: sin líneas, todas, piezas seleccionadas, conjunto seleccionado.',
    buscar: 'function a(){const l=t;if(at().guideLines!=="selected")',
    reemplazo: 'function a(){const l=t;if(window.__pmLineas){const pmR=window.__pmLineas.grupos(l);if(pmR)return pmR}if(at().guideLines!=="selected")',
  },
  {
    id: 'lineas-clic',
    motivo: 'La selección de piezas la gestiona el menú "Piezas y líneas" (sincronizado con el modelo).',
    buscar: 'function o(){const l=_e.selectedPart',
    reemplazo: 'function o(){if(window.__pmLineas)return;const l=_e.selectedPart',
  },
  {
    id: 'lineas-panel-pc',
    motivo: 'Sustituir "Todas / Solo seleccionadas" por los cuatro modos y remitir al menú "Piezas y líneas".',
    buscar: 'C.jsxs("div",{className:"grid2",children:[C.jsx(Ot,{active:e!=="selected",onClick:()=>Ge({guideLines:"all"}),title:"Una línea roja por grupo de piezas hasta donde encaja",children:"🔴 LÍNEAS: TODAS"}),C.jsx(Ot,{active:e==="selected",onClick:()=>{Ge({guideLines:"selected"}),Ct("Haz clic en las piezas para ver su línea guía (otro clic la quita)",3e3)},title:"Solo las líneas de las piezas que pulses",children:"👆 SOLO SELECCIONADAS"})]}),e==="selected"&&C.jsx(Ot,{kind:"wide2",onClick:()=>qP(),children:"✖ LIMPIAR SELECCIÓN DE LÍNEAS"}),C.jsx("div",{className:"hint",children:"Líneas rojas: van de cada grupo de piezas (p. ej. los tornillos de una misma cara) al punto donde encaja. En «solo seleccionadas», cada clic en una pieza añade o quita su línea; al pulsar una pieza fija se ven las líneas de lo que encaja en ella."})',
    reemplazo: 'window.__pmLineasUI?window.__pmLineasUI(C,Ot,e):null',
  },
  // ---------- Visibilidad por pieza y separación del desarme
  {
    id: 'visibilidad-clave',
    buscar: 'JSON.stringify([G.show,G.xray,G.isolate,G.clip,G.learning.active,_e.revealStage])',
    reemplazo: 'JSON.stringify([G.show,G.xray,G.isolate,G.clip,G.learning.active,_e.revealStage,window.__pmVisVer||0])',
  },
  {
    id: 'visibilidad-pieza',
    motivo: 'Ocultar piezas concretas sin tocar su posición ni el mecanismo.',
    buscar: 'let Re=G.show[ge.collection]!==!1&&(ne.userData.reveal??0)<=_e.revealStage;',
    reemplazo: 'let Re=G.show[ge.collection]!==!1&&(ne.userData.reveal??0)<=_e.revealStage&&!(window.__pmOcultas&&window.__pmOcultas.has(ne.userData.part));',
  },
  { id: 'separacion-1', buscar: 'Se.explode1&&xe.position.addScaledVector(Se.explode1,Re)', reemplazo: 'Se.explode1&&xe.position.addScaledVector(Se.explode1,Re*(window.__pmSep||1))' },
  { id: 'separacion-2', buscar: 'Se.explode2&&xe.position.addScaledVector(Se.explode2,q)', reemplazo: 'Se.explode2&&xe.position.addScaledVector(Se.explode2,q*(window.__pmSep||1))' },
  { id: 'separacion-clave', buscar: 'const ne=`${U.f1.toFixed(4)}_${U.f2.toFixed(4)}_${U.f3.toFixed(4)}`', reemplazo: 'const ne=`${U.f1.toFixed(4)}_${U.f2.toFixed(4)}_${U.f3.toFixed(4)}_${window.__pmSep||1}`' },
  // ---------- Entorno de Pedro Miguel
  {
    id: 'centro-visitantes',
    motivo: 'Sustituir el centro de visitantes de Miraflores por la nave de servicio de Pedro Miguel.',
    buscar: 'c=zj();',
    reemplazo: 'c=window.__pmSustitutoCV?window.__pmSustitutoCV():zj();',
  },
  {
    id: 'abrir-camaras',
    motivo: 'Los bloques de terreno en x = ±46 m cerraban las cámaras; se dejan solo sobre los muros para prolongar las cámaras.',
    buscar: 'for(const[H,ae]of[[-Te,-s],[s,Te]])t.block("ext","floor",e.face,e.grass,H,ae,o,a-.02,ie,ye);',
    reemplazo: 'for(const[H,ae]of[[-Te,-s],[s,Te]])for(const[pmZ0,pmZ1]of(window.__pmAbrirCamaras?[[ie,-r],[r,r+18],[x,ye]]:[[ie,ye]]))t.block("ext","floor",e.face,window.__pmAbrirCamaras?e.top:e.grass,H,ae,o,a-.02,pmZ0,pmZ1);',
  },
  {
    id: 'casetas-muro-central',
    motivo: 'Las dos casetas del muro central ocupaban la vía de las locomotoras de la cámara paralela; se desplazan 2,6 m hacia el eje del muro.',
    buscar: 'R0(t,b(H),H,r+14.2,a,4.6,3.2,2.8,e)',
    reemplazo: 'R0(t,b(H),H,r+(window.__pmCasetaZ||14.2),a,4.6,3.2,2.8,e)',
  },
  {
    id: 'fondo-camara',
    motivo: 'Bajar el fondo de las cámaras para poder mostrar el nivel bajo del agua.',
    buscar: 'position:[0,d-.002,0]',
    reemplazo: 'position:[0,d-.002-(window.__pmFondo||0),0]',
  },
  {
    id: 'casa-control-inicio',
    motivo: 'La fachada de la casa de control se construye aparte (Pedro Miguel) para poder mostrarla u ocultarla.',
    buscar: 'Y.moveTo(T,0);for(const H of D)',
    reemplazo: 'window.__pmCasaGeo={x0:T,x1:F,z0:E,z1:_,top:a,N:N,B:B,cx:i};if(!window.__pmCasa){Y.moveTo(T,0);for(const H of D)',
  },
  { id: 'casa-control-fin', buscar: 'Lu(t,"extCover",[i,a+N-.06,E+.6],1.2,e);', reemplazo: 'Lu(t,"extCover",[i,a+N-.06,E+.6],1.2,e)}' },
  { id: 'lejania-1', motivo: 'Ver el puente y las colinas del fondo.', buscar: 'r.far=450', reemplazo: 'r.far=900' },
  { id: 'lejania-2', buscar: 'far:450', reemplazo: 'far:900' },
  // ---------- Menú de las gafas (WebXR)
  { id: 'vr-estado', buscar: 'function qe(Q){const W=_e.state,P=Q.cameraMode;return{tab:a.current.tab,', reemplazo: 'function qe(Q){const W=_e.state,P=Q.cameraMode;return{pm:window.__pmVR?window.__pmVR.estado():null,tab:a.current.tab,' },
  { id: 'vr-pestana', buscar: '["env","ENTORNO"],["sys","SISTEMA"]]', reemplazo: '["env","ENTORNO"],["sys","SISTEMA"],["help","AYUDA"]]' },
  { id: 'vr-ayuda', buscar: 'else if(o==="sys")', reemplazo: 'else if(o==="help")window.__pmVR&&window.__pmVR.dibujarAyuda(i,a,r,e,In,t);else if(o==="sys")' },
  { id: 'vr-entorno', buscar: 'else if(o==="env")a=In(i,a,[["env_pass"', reemplazo: 'else if(o==="env")window.__pmVR&&(a=window.__pmVR.dibujarEntorno(i,a,r,e,In,t)),a=In(i,a,[["env_pass"' },
  {
    id: 'vr-lineas',
    buscar: 'a=In(i,a,[["lines",e.lines==="selected"?"LÍNEAS: SELECCIONADAS":"LÍNEAS: TODAS",{active:e.lines==="selected",act:t.lines,size:24}],["linesClear","LIMPIAR LÍNEAS",{act:t.linesClear,color:e.lines==="selected"?"#22364a":"#2a2f3a",size:24}]],r,70);',
    reemplazo: 'a=window.__pmVR?window.__pmVR.dibujarLineas(i,a,r,e,In,t):In(i,a,[["lines",e.lines==="selected"?"LÍNEAS: SELECCIONADAS":"LÍNEAS: TODAS",{active:e.lines==="selected",act:t.lines,size:24}],["linesClear","LIMPIAR LÍNEAS",{act:t.linesClear,color:e.lines==="selected"?"#22364a":"#2a2f3a",size:24}]],r,70);',
  },
];

export function aplicarParches(codigo, parches = PARCHES) {
  const informe = [];
  for (const p of parches) {
    let n = 0, i = -1;
    while ((i = codigo.indexOf(p.buscar, i + 1)) >= 0) n++;
    if (n !== 1) throw new Error(`Parche "${p.id}": el texto buscado aparece ${n} veces (se esperaba 1). ¿Cambió el HTML original?`);
    codigo = codigo.replace(p.buscar, () => p.reemplazo);
    informe.push(p.id);
  }
  return { codigo, informe };
}
