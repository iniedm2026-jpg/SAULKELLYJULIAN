// Parches de la versión 5.3 (operación de Pedro Miguel). Se aplican después de los de la 5.2 (parches.mjs).
// Igual que aquellos, cada texto buscado debe aparecer exactamente una vez y solo abren puntos de enganche
// (window.__pm*) que usan las extensiones; sin las extensiones, el comportamiento original se conserva.

export const PARCHES_53 = [
  { id: 'geometria-isla', motivo: 'Las medidas de la isla quedan disponibles para los enganches mientras se construyen las instalaciones.', buscar: 'cuts:[g,v]};', reemplazo: 'cuts:[g,v]};window.__pmGeo=mn.geo;' },
  // ---------- Nichos de las hojas y huecos: la geometría se talla al construir las instalaciones
  {
    id: 'bloque-nichos',
    motivo: 'Los muros, losas y paredes que ocupan el nicho de una hoja (o el hueco del acceso subterráneo) se construyen partidos alrededor del hueco.',
    buscar: 'block(e,t,i,r,s,a,o,l,c,u,d=!1){',
    reemplazo: 'block(e,t,i,r,s,a,o,l,c,u,d=!1){if(window.__pmPartirBloque){const pmP=window.__pmPartirBloque(s,a,o,l,c,u);if(pmP){for(const q of pmP)this.block(e,t,i,r,q[0],q[1],q[2],q[3],q[4],q[5],d);return}}',
  },
  {
    id: 'span-nichos',
    buscar: 'span(e,t,i,r,s,a,o,l,c,u=!1){',
    reemplazo: 'span(e,t,i,r,s,a,o,l,c,u=!1){if(window.__pmPartirSpan){const pmP=window.__pmPartirSpan(r,s,a,o,l,c);if(pmP){for(const q of pmP)this.span(e,t,i,q[0],q[1],q[2],q[3],q[4],q[5],u);return}}',
  },
  { id: 'escalas-nicho', motivo: 'Escalas de los paramentos que caerían en un nicho.', buscar: 'function TA(n,e,t,i,r,s){', reemplazo: 'function TA(n,e,t,i,r,s){if(window.__pmEnNicho&&window.__pmEnNicho(e,t))return;' },
  { id: 'bolardos-nicho', buscar: 'function _A(n,e,t,i){', reemplazo: 'function _A(n,e,t,i){if(window.__pmEnNicho&&window.__pmEnNicho(t[0],t[2]))return;' },
  {
    id: 'barandas-nicho',
    motivo: 'Las barandas del borde se interrumpen sobre la franja abierta de los nichos.',
    buscar: 'function Uu(n,e,t,i,r,s=1.05){',
    reemplazo: 'function Uu(n,e,t,i,r,s=1.05){if(window.__pmTramosBaranda){const pmT=window.__pmTramosBaranda(t,i);if(pmT){for(const[pa,pb]of pmT)Uu0(n,e,pa,pb,r,s);return}}Uu0(n,e,t,i,r,s)}function Uu0(n,e,t,i,r,s=1.05){',
  },
  { id: 'vias-originales-isla', motivo: 'Las vías de las mulas se construyen de nuevo (con cremallera) a 2,9 m del paramento.', buscar: 'RA(t,b,-s,s,a,m+1.25,e),RA(t,b,-s,s,a,y-1.25,e)', reemplazo: 'window.__pmSinViasOriginales||(RA(t,b,-s,s,a,m+1.25,e),RA(t,b,-s,s,a,y-1.25,e))' },
  { id: 'vias-originales-paralela', buscar: 'RA(t,()=>"ext",-s,s,a,x+1.25,e)', reemplazo: 'window.__pmSinViasOriginales||RA(t,()=>"ext",-s,s,a,x+1.25,e)' },
  // ---------- La escalera hacia la galería no debe estar dentro de la torre: se baja desde el suelo de la isla
  {
    id: 'losa-isla-continua',
    motivo: 'La losa de la isla ya no tiene el hueco de la escalera dentro de la torre (el hueco nuevo lo talla __pmPartirBloque).',
    buscar: 'S(i-.98,i+.98,m+.6,d),S(i-.98,i+.98,f,y-.6)',
    reemplazo: 'window.__pmTorreSinEscalera?S(i-.98,i+.98,m+.6,y-.6):(S(i-.98,i+.98,m+.6,d),S(i-.98,i+.98,f,y-.6))',
  },
  {
    id: 'torre-sin-escalera-ini',
    motivo: 'Se retiran de la torre la escalera, su cerramiento, el rótulo «ACCESO A GALERÍA», las luminarias y los cuadros de fotos.',
    buscar: 'const J=23,U=(a-c)/J,X=(f-d)/J',
    reemplazo: 'if(window.__pmTorreSinEscalera){mn.frames=window.__pmCuadros?window.__pmCuadros(t,e,{i,a,c,u}):[]}else{const J=23,U=(a-c)/J,X=(f-d)/J',
  },
  { id: 'torre-sin-escalera-fin', buscar: 'H.size=[ae,Me]}const de=i-16,xe=i+16', reemplazo: 'H.size=[ae,Me]}}const de=i-16,xe=i+16' },
  { id: 'salas', motivo: 'La sala hidráulica se desplaza para no invadir el nicho de la hoja MG 55 de la vía este.', buscar: 'const et={hid:i+6,ele:i-7}', reemplazo: 'const et=window.__pmSalas?window.__pmSalas(i):{hid:i+6,ele:i-7}' },
  {
    id: 'layout-acceso',
    motivo: 'Puntos del recorrido, pozo y porche de la escalera nueva; construcción de la escalera, la escotilla y su baranda.',
    buscar: 'top:a,floor:c},t}',
    reemplazo: 'top:a,floor:c},window.__pmLayout&&window.__pmLayout(mn.layout),window.__pmAccesoGeo&&window.__pmAccesoGeo(t,e,pr,Uu,Lu),t}',
  },
  {
    id: 'destino-escalera',
    buscar: 'label:"Escalera de servicio",short:"Escalera",level:"Descenso",description:"Bajada hacia las instalaciones bajo la plataforma."',
    reemplazo: 'label:"Acceso subterráneo",short:"Acceso sub.",level:"Descenso",description:"Escotilla en el suelo de la isla central y escalera hacia la galería y las salas."',
  },
  { id: 'rotulo-mg', motivo: 'Numeración de Pedro Miguel (la hoja del modelo es MG 57).', buscar: '"MG 113"', reemplazo: '"MG 57"' },
  { id: 'rotulo-transformador', motivo: 'No consta qué transformador alimenta el panel en Pedro Miguel: se deja solo la tensión.', buscar: 'TRIF.\nALIMENTADO DEL TR 776', reemplazo: 'TRIF.' },
  // ---------- Consola del pasamanos en el lado este de la vía oeste (isla central)
  { id: 'consola-posicion', buscar: 'a=new k(rt.stairX-1.9,i,-rt.halfWidth-2.2)', reemplazo: 'a=window.__pmConsola?new k(...window.__pmConsola(i)):new k(rt.stairX-1.9,i,-rt.halfWidth-2.2)' },
  { id: 'consola-giro', buscar: 'rotationY:-.45-rt.yaw', reemplazo: 'rotationY:(window.__pmConsolaRot?window.__pmConsolaRot():-.45-rt.yaw)' },
  // ---------- Cámara libre: velocidad ajustable (Shift acelera) y acceso para restablecer o enfocar
  { id: 'camara-libre-velocidad', buscar: '(yn.shift?6:2.2)', reemplazo: '(window.__pmVelLibre?window.__pmVelLibre(yn.shift):(yn.shift?6:2.2))' },
  { id: 'camara-libre-api', buscar: 'Di={pos:new k,yaw:0,pitch:0,init:!1}', reemplazo: 'Di=window.__pmCamLibre={pos:new k,yaw:0,pitch:0,init:!1}' },
  // ---------- Enclavamientos: toda orden del pasamanos detallado pasa por la operación de la esclusa
  { id: 'dt-reanudar-auto', buscar: 'const Dt={start(){if(ve.paused){ve.paused=!1;return}', reemplazo: 'const Dt={start(){if(ve.paused){if(window.__pmVeto&&window.__pmVeto("reanudar"))return;ve.paused=!1;return}if(window.__pmVeto&&window.__pmVeto("auto"))return;' },
  { id: 'dt-continuar', buscar: 'continue(){if(ve.paused){ve.paused=!1;return}', reemplazo: 'continue(){if(ve.paused){if(window.__pmVeto&&window.__pmVeto("reanudar"))return;ve.paused=!1;return}' },
  { id: 'dt-extender', buscar: 'extend(){ve.auto=!1', reemplazo: 'extend(){if(window.__pmVeto&&window.__pmVeto("subir"))return;ve.auto=!1' },
  { id: 'dt-retraer', buscar: 'retract(){ve.auto=!1', reemplazo: 'retract(){if(window.__pmVeto&&window.__pmVeto("bajar"))return;ve.auto=!1' },
  { id: 'dt-ir-a', buscar: 'goTo(n){ve.auto=!1', reemplazo: 'goTo(n){if(window.__pmVeto&&window.__pmVeto("fijar",n))return;ve.auto=!1' },
  { id: 'dt-fijar', buscar: 'set(n){Dt.stop()', reemplazo: 'set(n){if(window.__pmVeto&&window.__pmVeto("fijar",n))return;Dt.stop()' },
  { id: 'dt-reset', buscar: 'reset(){Dt.stop(),ve.e=0', reemplazo: 'reset(){if(window.__pmVeto&&window.__pmVeto("fijar",0))return;Dt.stop(),ve.e=0' },
  {
    id: 'dt-vigilancia',
    motivo: 'Vigilancia continua (también en el ciclo automático): el pasamanos se detiene si deja de cumplirse un enclavamiento o si la operación está en pausa.',
    buscar: 'function gj(n){if(ve.paused||ve.scrubbing)return;',
    reemplazo: 'function gj(n){if(ve.paused||ve.scrubbing)return;if(window.__pmVigilar&&window.__pmVigilar(ve,n))return;',
  },
  { id: 'deslizador-posicion', buscar: 'onChange:o=>{ve.e=Number(o.target.value)/1e3,Ge({ext:ve.e})}', reemplazo: 'onChange:o=>{const pmV=Number(o.target.value)/1e3;if(window.__pmVeto&&window.__pmVeto("fijar",pmV))return;ve.e=pmV,Ge({ext:ve.e})}' },
  { id: 'aviso-ras-de-piso', motivo: 'El aviso de interferencias del modelo a ras de piso no se muestra dentro de la aplicación; se documenta en Documentacion (CAMBIOS_PRUEBAS_LIMITACIONES.txt).', buscar: 'function OJ(n){', reemplazo: 'function OJ(n){if(window.__pmTopeTexto!=null)return window.__pmTopeTexto;' },
  // ---------- Escalera de la hoja como cuerpo propio (antes de crear la hoja gemela y sus versiones lejanas)
  { id: 'gemelo-escalera', buscar: 'bn.building=!0;', reemplazo: 'bn.building=!0;window.__pmAntesGemelo&&window.__pmAntesGemelo(_e);' },
];
