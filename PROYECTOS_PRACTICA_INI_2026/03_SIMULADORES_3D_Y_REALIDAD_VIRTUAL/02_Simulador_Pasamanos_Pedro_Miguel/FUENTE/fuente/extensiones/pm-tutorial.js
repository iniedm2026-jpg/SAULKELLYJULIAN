/* Tutorial interactivo para principiantes (PC y gafas). Módulos A–F y práctica final, pasos cortos sobre los controles reales,
   verificación del resultado de cada acción, pistas sin presión y recuperación del estado al salir. */
(function () {
  'use strict';
  const PM = window.PM, h = PM.h;
  const TU = (PM.tutorial = { activo: false });

  // ------------------------------------------------------------------ utilidades sobre la interfaz real
  const visible = el => !!el && el.offsetParent !== null && el.getClientRects().length > 0;
  function boton(texto, { exacto = false, dentro = document } = {}) {
    const t = PM.norm(texto);
    const lista = [...dentro.querySelectorAll('button')].filter(visible);
    return lista.find(b => (exacto ? PM.norm(b.textContent.trim()) === t : PM.norm(b.textContent).includes(t))) || null;
  }
  function abrirSeccion(titulo) {
    const b = boton(titulo); if (!b) return null;
    if (b.textContent.includes('▸')) b.click();
    return b;
  }
  const herramientas = () => { if (!PM.herramientas() && window.__pmUI) window.__pmUI.abrir(); };
  const S = () => PM.sim();
  const mov = () => S().motion;
  const cmd = () => S().cmd;
  const relacionado = (codigo) => PM.piezas.sel.some(it => { const n = it.tipo === 'inst' ? PM.piezas.inst(it.id).nodo : PM.piezas.nodo(it.id); return n && PM.piezas.rutaNodo(n).some(x => x.id === codigo); });
  const selEs = (id) => PM.piezas.sel.some(it => (it.tipo === 'nodo' ? it.id === id : PM.piezas.inst(it.id).nodo.id === id));
  const lineasVisibles = () => (S().pm.lineas && S().pm.lineas.count) || 0;
  const camPos = () => S().three.camera.getWorldPosition(new (PM.T().Vector3)());
  const camQuat = () => S().three.camera.getWorldQuaternion(new (PM.T().Quaternion)());
  const centroMecanismo = () => new (PM.T().Box3)().setFromObject(S().machine.root).getCenter(new (PM.T().Vector3)());

  // marcas de acciones observadas (se reinician en cada paso)
  const marcas = {};
  const marcar = k => () => { marcas[k] = performance.now(); };
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('button'); if (!b) return;
    if (b.closest('.views')) marcas.vistaPredef = performance.now();
    if (b.closest('.pm-menu') && b.dataset.pmVista && !['mecanismo', 'PASAMANOS', 'CILINDRO', 'BIELA', 'TELESCOPIO', 'ISOMÉTRICA', 'FRONTAL', 'DERECHA', 'SUPERIOR', 'HOJA 2', 'orbital', 'libre'].includes(b.dataset.pmVista)) marcas.vistaB = performance.now();
    if (b.closest('.modes') || b.closest('.delivery-view-switch')) marcas.modoCamara = performance.now();
    if (/Centrar cámara/.test(b.textContent) || /GENERAL/.test(b.textContent)) marcas.centrar = performance.now();
    if (/PARAR/.test(b.textContent)) marcas.parar = performance.now();
  }, true);
  PM.on('clicModelo', marcar('clicModelo'));
  PM.on('vistaPredef', n => { marcas.vistaPredef = n; });
  PM.on('enfoque', marcar('enfoque'));
  PM.on('vistaRestablecida', marcar('centrar'));
  PM.on('busqueda', q => { marcas.busqueda = q; });
  PM.on('operacion', ev => { if (ev === 'veto' || ev === 'orden') { const O = PM.op; if (O && O.motivo) marcas.bloqueo = O.motivo; } });
  PM.on('camLibre', marcar('velLibre'));
  PM.on('irConsola', marcar('consola'));
  const O = () => PM.op;
  const k2 = () => PM.op.conj('O', 'G2');
  // para estudiar el mecanismo el paso MG 56/57 se retira (aviso encendido y escalera guardada): es lo que exigen los enclavamientos
  const pasoRetirado = () => { const op = PM.op; if (op && op.listo && op.cmd.prepararInspeccion) op.cmd.prepararInspeccion(); };

  // ------------------------------------------------------------------ guías rápidas (controles reales de la aplicación)
  TU.GUIA_PC = [
    ['Girar la vista', 'Arrastra con el botón izquierdo del ratón sobre la escena'],
    ['Acercar / alejar', 'Rueda del ratón'],
    ['Desplazar la vista', 'Arrastra con el botón derecho del ratón'],
    ['Seleccionar pieza', 'Clic sobre la pieza · Ctrl + clic añade otra'],
    ['Mover el pasamanos', 'Barra inferior: «Bajar pasamanos» / «Subir pasamanos» · «Pausar» lo detiene'],
    ['Vistas', 'Barra inferior → «Vistas»: mecanismo, cilindro, biela, telescopio, frontal, lateral, cámara libre'],
    ['Plano', 'Selecciona una pieza y pulsa «Ver en plano» · rueda para ampliar, arrastrar para desplazar'],
    ['Controles técnicos', 'Extender, retraer, velocidad, automático, modos de trabajo y visualización originales'],
    ['Esclusas completas', '«Ver esclusas completas»: elegir barco, iniciar tránsito, pausar, reiniciar, vista · «Volver al pasamanos»'],
    ['Cámara libre', 'W A S D y Espacio / C · Shift ×4 · teclas + y − cambian la velocidad'],
  ];
  TU.GUIA_VR = [
    ['Gatillo / pellizco', 'Seleccionar pieza · pulsar botón'],
    ['Botón lateral', 'Agarrar pieza (INSPECCIÓN / DESARME)'],
    ['Girar la muñeca', 'Desenroscar (DESARME)'],
    ['Stick izquierdo', 'Caminar · con teletransporte: empujar, apuntar y soltar'],
    ['Stick derecho', 'Girar · en 3.ª persona: distancia'],
    ['A / B', 'Saltar / agacharse'],
    ['X', 'Abrir o minimizar el menú (pestañas RECORRIDO, MECANISMO, INSPECCIÓN, VISTA, ENTORNO, SISTEMA, AYUDA)'],
    ['Y', 'Cambiar modo 1.ª · 3.ª persona · vuelo'],
  ];

  // ------------------------------------------------------------------ módulos y pasos
  // Campos: titulo, pc, vr (texto), objetivo() → elemento a resaltar, preparar(), hecho() (null = avance manual),
  // pista, error() → texto de corrección, demo() → demostración etiquetada como tal.
  const accion = id => document.querySelector(`[data-pm-a="${id}"]`);
  const enPasamanos = () => { if (PM.modo.actual !== 'pasamanos') PM.modo.entrarPasamanos(); else if (!PM.herramientas()) window.__pmUI.abrir(); };
  const pasoArriba = () => { const op = PM.op; if (op && op.listo) { op.cmd.reiniciar(); op.cmd.seleccionarVia('O'); } };
  const M = [];
  M.push({ id: 'A', titulo: 'Bienvenida', resumen: 'qué es y cómo está organizado', pasos: [
    { titulo: '¿Qué es este simulador?', pc: 'Reproduce el pasamanos abatible con contrapeso de una compuerta de inglete de las esclusas de Pedro Miguel (hoja MG 57). El pasamanos es siempre el centro: al abrir se ve el mecanismo completo, con todas sus piezas.', vr: 'Reproduce el pasamanos abatible con contrapeso de la compuerta MG 57 de Pedro Miguel. Lo más importante es entender cómo se mueve y de qué piezas está hecho.', preparar: () => enPasamanos() },
    { titulo: 'La barra de acciones', pc: 'Abajo tienes las acciones del pasamanos: moverlo, pausar, vistas, piezas, desarmar, ver en plano y «Ver esclusas completas». Los controles técnicos originales están en «Controles técnicos».', vr: 'En las gafas, el menú (X) agrupa las mismas acciones por pestañas.', objetivo: () => document.querySelector('.pm-barra-a .pm-acciones') },
    { titulo: 'La ayuda siempre a mano', pc: 'Pulsa «Ayuda» cuando quieras repetir un módulo o ver la guía de controles. Puedes salir del tutorial en cualquier momento con la ✕.', vr: 'La ayuda está en el menú (X) → AYUDA.', objetivo: () => accion('ayuda') },
  ] });
  M.push({ id: 'B', titulo: 'Mirar el mecanismo', resumen: 'girar, acercarse y cambiar de vista', pasos: [
    { titulo: 'Mirar alrededor', pc: 'Arrastra con el botón izquierdo del ratón sobre la escena para girar la vista alrededor del mecanismo.', vr: 'Gira la cabeza para mirar. También puedes girar con el stick derecho.',
      preparar: () => { enPasamanos(); TU.ref = { q: null }; setTimeout(() => { TU.ref.q = camQuat(); }, 900); }, hecho: () => PM.enVR() ? null : !!(TU.ref.q && camQuat().angleTo(TU.ref.q) > 0.15), pista: 'Mantén pulsado el botón izquierdo y mueve el ratón.' },
    { titulo: 'Acercarse y alejarse', pc: 'Gira la rueda del ratón para acercarte o alejarte.', vr: 'Camina hacia el pasamanos o usa el stick izquierdo (o el teletransporte).',
      preparar: () => { TU.ref = { d: null }; setTimeout(() => { TU.ref.d = camPos().distanceTo(centroMecanismo()); }, 300); }, hecho: () => PM.enVR() ? null : !!(TU.ref.d && Math.abs(camPos().distanceTo(centroMecanismo()) - TU.ref.d) > 0.8) },
    { titulo: 'Cambiar de vista', pc: 'Pulsa «Vistas» y elige, por ejemplo, «Cilindro hidráulico» o «Pasamanos de cerca».', vr: 'Abre el menú (X) → VISTA y elige una cámara.', objetivo: () => accion('vistas'), hecho: () => PM.enVR() ? null : !!marcas.vistaPredef, pista: '«Vistas» está en la barra inferior.' },
    { titulo: 'Si te desorientas', pc: 'En «Vistas», «Vista inicial del mecanismo» vuelve al encuadre de partida.', vr: 'Menú → VISTA → CENTRAR coloca el mecanismo delante de ti.', objetivo: () => accion('vistas'), hecho: () => PM.enVR() ? null : marcas.vistaPredef === 'mecanismo' || null },
  ] });
  M.push({ id: 'C', titulo: 'Mover el pasamanos', resumen: 'bajar, pausar, subir y controles técnicos', pasos: [
    { titulo: 'Cómo funciona', pc: 'El cilindro hidráulico empuja el brazo principal; la biela y los eslabones transmiten el movimiento y los brazos auxiliares con contrapeso acompañan al barandal. Antes de bajarlo se enciende una luz roja y se guarda la escalera.', vr: 'El cilindro empuja el brazo principal; la biela y los eslabones transmiten el movimiento; los contrapesos equilibran el barandal.', preparar: () => { enPasamanos(); pasoArriba(); } },
    { titulo: 'Bájalo', pc: 'Pulsa «Bajar pasamanos». Verás, en este orden: la luz roja de aviso, la escalera guardándose sobre la hoja y el pasamanos bajando.', vr: 'Menú → ENTORNO → BAJAR PASAMANOS.', objetivo: () => accion('mover'), preparar: () => { enPasamanos(); }, hecho: () => !!PM.op.conj('O', 'G2').tarea || PM.op.recogido(PM.op.conj('O', 'G2')), pista: 'Es el botón verde de la barra inferior.' },
    { titulo: 'Pausa', pc: 'Mientras se mueve, pulsa «Pausar». Todo se detiene en un estado coherente. Pulsa «Continuar» para seguir.', vr: 'PAUSAR en el menú detiene el movimiento.', objetivo: () => accion('pausa'), hecho: () => PM.op.pausado || PM.op.recogido(PM.op.conj('O', 'G2')) || null, pista: 'Si ya terminó de bajar, pasa al siguiente paso.' },
    { titulo: 'Súbelo otra vez', pc: 'Cuando esté abajo, pulsa «Subir pasamanos»: sube el pasamanos, se despliega la escalera y se apaga la luz.', vr: 'Menú → ENTORNO → SUBIR PASAMANOS.', objetivo: () => accion('mover'), preparar: () => { if (PM.op.pausado) PM.op.cmd.reanudar(); }, hecho: () => { const k = PM.op.conj('O', 'G2'); return (k.tarea && k.tarea.tipo === 'habilitar') || PM.op.pasoHabilitado(k); }, pista: 'Espera a que termine de bajar; el botón cambia a «Subir pasamanos».' },
    { titulo: 'Controles técnicos', pc: 'Pulsa «Controles técnicos»: aparecen los controles originales (extender, retraer, parar, automático, velocidad, modos de trabajo y visualización). Vuelve a pulsar para plegarlos.', vr: 'En las gafas, la pestaña MECANISMO tiene los mismos controles.', objetivo: () => accion('tecnico'), hecho: () => PM.enVR() ? null : document.body.classList.contains('pm-tecnico') || null },
  ] });
  M.push({ id: 'D', titulo: 'Piezas y plano', resumen: 'seleccionar, ficha, buscar y ver en plano', pasos: [
    { titulo: 'Selecciona una pieza', pc: 'Haz clic sobre cualquier pieza del pasamanos, por ejemplo un contrapeso o un tornillo. Quedará resaltada.', vr: 'Apunta a una pieza con el rayo del mando y pulsa el gatillo.', preparar: () => { enPasamanos(); PM.piezas.limpiar(); }, hecho: () => PM.piezas.sel.length > 0, pista: 'Acércate con la rueda si las piezas se ven pequeñas.' },
    { titulo: 'Su ficha', pc: 'A la derecha aparece la ficha: código del plano, nombre, conjunto y cantidad.', vr: 'Menú → INSPECCIÓN: verás el código y el nombre.', objetivo: () => document.querySelector('.pm-ficha-flotante:not([hidden])') },
    { titulo: 'Ver en plano', pc: 'Pulsa «Ver en plano». Se abre el plano 5184-0002 en la hoja de la pieza, centrado en su llamada con la línea guía resaltada. Usa la rueda para ampliar.', vr: 'El plano se consulta en el PC (o en el navegador del visor fuera de la realidad virtual).', objetivo: () => document.querySelector('[data-pm-accion="verEnPlano"]') || accion('plano'), hecho: () => PM.enVR() ? null : !!(PM.plano && PM.plano.abierto), pista: 'Si no ves la ficha, selecciona antes una pieza.' },
    { titulo: 'Vuelve al modelo', pc: 'Pulsa «‹ Volver al modelo». La pieza sigue seleccionada y la cámara donde estaba.', vr: 'Pulsa SIGUIENTE.', objetivo: () => document.querySelector('[data-pm-plano="volver"]'), hecho: () => PM.enVR() ? null : !(PM.plano && PM.plano.abierto) },
    { titulo: 'Busca una pieza', pc: 'Abre «Piezas», escribe «tubo conector» en el buscador y elige «35B · TUBO CONECTOR».', vr: 'El buscador está en el PC. En las gafas, apunta a la pieza y pulsa el gatillo.', objetivo: () => document.getElementById('pm-buscar') || accion('piezas'), preparar: () => { if (!PM.enVR() && PM.ui.abierto !== 'piezas') PM.ui.abrirPanel('piezas'); }, hecho: () => PM.enVR() ? null : relacionado('35/35B'), pista: 'El buscador está arriba del panel «Piezas».' },
    { titulo: 'Enfoca la selección', pc: 'Pulsa «Enfocar» para acercar la cámara a lo que has seleccionado.', vr: 'Acércate caminando o con el teletransporte hacia la pieza resaltada.', objetivo: () => document.querySelector('[data-pm-accion="enfocar"]'), hecho: () => PM.enVR() ? null : !!marcas.enfoque },
  ] });
  M.push({ id: 'E', titulo: 'Desarmar y armar', resumen: 'niveles, separación, ocultar ≠ desarmar', pasos: [
    { titulo: 'Desarma el mecanismo', pc: 'Pulsa «Desarmar». Las piezas del mecanismo principal se separan; las demás hojas no cambian.', vr: 'Menú → INSPECCIÓN → DESARMAR.', objetivo: () => accion('desarmar'), preparar: () => { enPasamanos(); PM.ui.cerrarPanel(); }, hecho: () => PM.st().explodeLevel >= 1 },
    { titulo: 'Los tres niveles', pc: 'Nivel 1 separa subensamblajes, nivel 2 piezas principales y nivel 3 toda la tornillería. Pulsa «Nivel 3».', vr: 'Pulsa DESARMAR otra vez para pasar de nivel.', objetivo: () => document.querySelector('[data-pm-nivel="3"]'), hecho: () => PM.st().explodeLevel === 3 },
    { titulo: 'Las líneas de montaje', pc: 'Abre «Piezas»: las líneas rojas discontinuas unen cada pieza con el punto donde encaja. Puedes ver todas, las de la selección o ninguna.', vr: 'INSPECCIÓN → TODAS / SELECCIÓN / SIN LÍNEAS.', objetivo: () => document.querySelector('[data-pm-modo]') || accion('piezas'), preparar: () => { if (!PM.enVR()) PM.ui.abrirPanel('piezas'); PM.piezas.ponerModo('all'); } },
    { titulo: 'Ocultar no es desarmar', pc: 'Selecciona una pieza y pulsa «Ocultar selección». Desaparece pero sigue en su sitio: el mecanismo no cambia.', vr: 'Selecciona una pieza y pulsa OCULTAR en INSPECCIÓN.', objetivo: () => document.querySelector('[data-pm-accion="ocultarSel"]'), hecho: () => PM.piezas.ocultas.size > 0, pista: 'Primero selecciona una pieza (clic sobre ella).' },
    { titulo: 'Vuelve a mostrarla', pc: 'Pulsa «Mostrar todas».', vr: 'Pulsa MOSTRAR TODAS en INSPECCIÓN.', objetivo: () => document.querySelector('[data-pm-accion="mostrarPiezas"]'), hecho: () => PM.piezas.ocultas.size === 0 },
    { titulo: 'Vuelve a armar', pc: 'Pulsa «Armar» en la barra inferior: todas las piezas vuelven a su posición exacta.', vr: 'INSPECCIÓN → ARMAR.', objetivo: () => accion('desarmar'), preparar: () => PM.ui.cerrarPanel(), hecho: () => PM.st().explodeLevel === 0 && !S().machine.exploded },
  ] });
  M.push({ id: 'F', titulo: 'Esclusas completas', resumen: 'elegir barco, tránsito, vistas y volver', pasos: [
    { titulo: 'Abre las esclusas completas', pc: 'Pulsa «Ver esclusas completas». Se abre la vista del conjunto de Pedro Miguel con los dos barcos esperando fuera de las cámaras.', vr: 'Menú → ENTORNO → ESCLUSAS COMPLETAS.', objetivo: () => accion('esclusas'), preparar: () => enPasamanos(), hecho: () => PM.modo.actual === 'esclusas' },
    { titulo: 'Dónde está cada barco', pc: 'El portacontenedores espera en el extremo superior (noroeste, del lado del Puente Centenario) y bajará por la vía este. El crucero espera en el extremo inferior (sureste, hacia Miraflores) y subirá por la vía oeste. La brújula de la esquina marca el norte.', vr: 'El portacontenedores espera en el extremo superior (vía este); el crucero en el inferior (vía oeste).', objetivo: () => document.querySelector('.pm-barcos') },
    { titulo: 'Elige un barco e inicia el tránsito', pc: 'Elige «Portacontenedores» o «Crucero» y pulsa «Iniciar tránsito». El estado de la barra explica cada etapa: «Preparando el paso», «Nivelando agua», «Abriendo compuertas», «Entrando»…', vr: 'ENTORNO → INICIAR TRÁNSITO.', objetivo: () => accion('iniciar'), preparar: () => { if (PM.modo.actual !== 'esclusas') PM.modo.entrarEsclusas(); PM.op.cmd.multiplicador(40); }, hecho: () => PM.op.transitoActivo() },
    { titulo: 'Un tránsito a la vez', pc: 'Mientras dura el tránsito, el otro barco espera fuera: su botón queda desactivado. Es una regla de este simulador.', vr: 'El otro barco espera fuera hasta que termine el tránsito.', objetivo: () => document.querySelector('.pm-barcos') },
    { titulo: 'Cambia la vista', pc: 'Pulsa «Vista» y prueba «Hacia Miraflores» o «Seguir al barco elegido».', vr: 'Usa el menú VISTA.', objetivo: () => accion('vistaB'), hecho: () => PM.enVR() ? null : !!marcas.vistaB || null },
    { titulo: 'Vuelve al pasamanos', pc: 'Pulsa «Volver al pasamanos». Regresas al mecanismo con sus controles técnicos; el tránsito se detiene y las esclusas vuelven al estado inicial.', vr: 'Menú → ENTORNO → VOLVER AL PASAMANOS.', objetivo: () => accion('volver'), hecho: () => PM.modo.actual === 'pasamanos' },
  ] });
  M.push({ id: 'H', titulo: 'Práctica final', resumen: 'cinco tareas sin ayuda', pasos: [
    { titulo: '1 · Encuentra una pieza', pc: 'Encuentra el conjunto «8 · BRAZO PRINCIPAL» (con el buscador o en el modelo).', vr: 'Apunta al brazo principal (el brazo grande que empuja el cilindro) y pulsa el gatillo.', preparar: () => { enPasamanos(); PM.piezas.limpiar(); }, hecho: () => relacionado('8'), pista: 'En «Piezas», escribe «brazo principal» o «8».' },
    { titulo: '2 · Míralo en el plano', pc: 'Con el brazo principal seleccionado, ábrelo en el plano y vuelve al modelo.', vr: 'En las gafas pulsa SIGUIENTE.', preparar: () => { TU.ref = { vio: false }; }, hecho: () => { if (PM.plano && PM.plano.abierto) TU.ref.vio = true; return PM.enVR() ? null : (TU.ref.vio && !PM.plano.abierto); }, pista: '«Ver en plano» y después «‹ Volver al modelo».' },
    { titulo: '3 · Desarma', pc: 'Desarma el mecanismo (nivel 2 o 3 separa bien los brazos).', vr: 'Desarma el mecanismo desde INSPECCIÓN.', hecho: () => PM.st().explodeLevel >= 1, pista: '«Desarmar» en la barra inferior.' },
    { titulo: '4 · Arma de nuevo', pc: 'Arma de nuevo el mecanismo.', vr: 'Arma de nuevo el mecanismo.', hecho: () => PM.st().explodeLevel === 0 && !S().machine.exploded, pista: '«Armar» en la barra inferior.' },
    { titulo: '5 · Baja el pasamanos', pc: 'Baja el pasamanos con la secuencia completa (aviso, escalera, pasamanos).', vr: 'ENTORNO → BAJAR PASAMANOS.', preparar: () => pasoArriba(), hecho: () => !!PM.op.conj('O', 'G2').tarea || PM.op.recogido(PM.op.conj('O', 'G2')) },
    { titulo: '¡Práctica completada!', pc: 'Ya sabes usar el simulador. Para volver a abrir la ayuda pulsa «Ayuda» en la barra inferior.', vr: 'Ya sabes usar el simulador. La ayuda está en el menú (X) → AYUDA.' },
  ] });
  TU.MODULOS = M.filter(m => m.id !== 'H').concat(M.filter(m => m.id === 'H'));

  // ------------------------------------------------------------------ progreso persistente
  TU.completados = () => PM.prefs.get('tutorialCompletados', []);
  TU.reiniciarProgreso = () => PM.prefs.set('tutorialCompletados', []);
  const completar = id => { const c = TU.completados(); if (!c.includes(id)) { c.push(id); PM.prefs.set('tutorialCompletados', c); } };

  // ------------------------------------------------------------------ instantánea del estado (para recuperar la sesión)
  function capturar() {
    const st = PM.st(), m = mov(), Z = PM.piezas, E = PM.entorno;
    return { modo: PM.modo.actual, herramientas: PM.herramientas(), cameraMode: st.cameraMode, explodeLevel: st.explodeLevel, guideLines: st.guideLines, interactionMode: st.interactionMode, xray: st.xray, clip: st.clip,
      sel: Z.sel.slice(), ocultas: [...Z.ocultas], separacion: Z.separacion, etiquetas: Z.etiquetas, vis: { ...E.vis }, oculto: E.oculto, op: PM.op && PM.op.listo ? { auto: !!PM.op.auto, pausado: PM.op.pausado } : null, e: m.e, auto: m.auto, speed: m.speed };
  }
  function sesionEnCurso() {
    const st = PM.st(), Z = PM.piezas, E = PM.entorno;
    return st.explodeLevel > 0 || st.removedCount > 0 || Z.sel.length > 0 || Z.ocultas.size > 0 || E.oculto || !Object.values(E.vis).every(Boolean) || st.interactionMode !== 'operacion' || st.xray || (st.clip && st.clip.enabled) || PM.modo.actual === 'esclusas' || !!(PM.op && PM.op.transitoActivo && PM.op.transitoActivo());
  }
  function armar() { const a = PM.interno().armarTodo; if (PM.st().explodeLevel > 0 || PM.st().removedCount > 0 || S().machine.exploded) { a && a(); PM.set({ explodeLevel: 0 }); } }
  function estadoBase() {
    const mt = PM.interno().modoTrabajo; mt && PM.st().interactionMode !== 'operacion' && mt('operacion');
    armar(); PM.set({ xray: false, clip: { ...PM.st().clip, enabled: false } });
    PM.piezas.limpiar(); PM.piezas.mostrarTodas(); PM.piezas.ponerSeparacion(1); PM.piezas.ponerEtiquetas(true); PM.piezas.ponerModo('selected');
    PM.entorno.mostrarTodo(); if (PM.op && PM.op.listo) PM.op.cmd.reiniciar();
    if (PM.modo.actual !== 'pasamanos') PM.modo.entrarPasamanos();
  }
  function restaurar(s) {
    const mt = PM.interno().modoTrabajo; mt && mt(s.interactionMode);
    if (s.modo === 'esclusas' && PM.modo.actual !== 'esclusas') PM.modo.entrarEsclusas(); else if (s.modo !== 'esclusas' && PM.modo.actual !== 'pasamanos') PM.modo.entrarPasamanos();
    PM.set({ explodeLevel: s.explodeLevel, xray: s.xray, clip: s.clip });
    PM.piezas.sel = s.sel; PM.piezas.ocultas.clear(); s.ocultas.forEach(p => PM.piezas.ocultas.add(p)); window.__pmVisVer = (window.__pmVisVer || 0) + 1;
    PM.piezas.ponerSeparacion(s.separacion); PM.piezas.ponerEtiquetas(s.etiquetas); PM.piezas.ponerModo(s.guideLines);
    PM.piezas.seleccionar && s.sel.length ? PM.piezas.seleccionar(s.sel[0].tipo, s.sel[0].id) : PM.piezas.limpiar();
    if (s.sel.length > 1) { PM.piezas.sel = s.sel; PM.run('highlightParts', [...PM.piezas.partesSeleccion()]); }
    Object.assign(PM.entorno.vis, s.vis); PM.entorno.oculto = s.oculto; PM.emit('entorno');
    if (PM.op && PM.op.listo) { PM.op.cmd.reiniciar(); if (s.e < 0.999 || s.auto) PM.op.cmd.prepararInspeccion(); }
    const c = cmd(); if (c.set) { c.stop(); c.set(s.e); } if (s.auto) c.auto && c.auto(); mov().speed = s.speed;
  }

  // ------------------------------------------------------------------ interfaz del tutorial (tarjeta + resaltado)
  let tarjeta, foco, cuerpoTarjeta;
  function crearInterfaz() {
    if (tarjeta) return;
    foco = h('div', { class: 'pm-foco', 'aria-hidden': 'true' });
    cuerpoTarjeta = h('div', { class: 'pm-tut-cuerpo' });
    tarjeta = h('section', { class: 'pm-tut', role: 'dialog', 'aria-live': 'polite', 'aria-label': 'Tutorial' }, cuerpoTarjeta);
    tarjeta.addEventListener('keydown', e => e.stopPropagation());
    document.body.append(foco, tarjeta);
  }
  const R = { lista: [], i: 0, hecho: false, tPaso: 0, inicio: 0, snapshot: null };
  function pasoActual() { return R.lista[R.i]; }
  function textoPaso(p) { return PM.modalidad() === 'vr' ? (p.vr || p.pc) : p.pc; }
  function renderTarjeta() {
    const it = pasoActual(); if (!it) return;
    const { m, p } = it;
    const enModulo = R.lista.filter(x => x.m === m), k = enModulo.indexOf(it) + 1;
    const manual = !p.hecho || (PM.modalidad() === 'vr' && p.vrManual) || (p.hecho && p.hecho() === null);
    const estado = R.hecho ? h('p', { class: 'pm-tut-ok', text: '✓ ¡Bien hecho!' })
      : R.error ? h('p', { class: 'pm-tut-error', text: R.error })
      : R.pista ? h('p', { class: 'pm-tut-pista', text: 'Pista: ' + R.pista }) : null;
    const puede = R.hecho || manual;
    cuerpoTarjeta.replaceChildren(...[
      h('div', { class: 'pm-tut-cab' }, h('span', { class: 'pm-letra', text: m.id }), h('span', { class: 'pm-sutil', text: `${m.titulo} · paso ${k} de ${enModulo.length}` }),
        h('button', { type: 'button', class: 'pm-icono-boton', 'aria-label': 'Salir del tutorial', title: 'Salir del tutorial', html: PM.icono('cerrar', 15), onclick: () => TU.salir() })),
      h('div', { class: 'pm-tut-barra', role: 'progressbar', 'aria-valuemin': 0, 'aria-valuemax': R.lista.length, 'aria-valuenow': R.i + 1 }, h('span', { style: { width: ((R.i + (R.hecho ? 1 : 0)) / R.lista.length * 100) + '%' } })),
      h('h2', { class: 'pm-tut-tit', text: p.titulo }),
      h('p', { class: 'pm-tut-texto', text: textoPaso(p) }),
      estado,
      h('div', { class: 'pm-tut-botones' },
        h('button', { type: 'button', class: 'pm-btn', disabled: R.i === 0, onclick: () => ir(R.i - 1) }, 'Anterior'),
        h('button', { type: 'button', class: 'pm-btn', title: 'Repetir la explicación y volver a señalar el control', onclick: () => repetir() }, p.demo ? 'Ver demostración' : 'Repetir'),
        h('button', { type: 'button', class: 'pm-btn', disabled: R.i >= R.lista.length - 1 && puede, onclick: () => ir(R.i + 1, true) }, 'Omitir paso'),
        h('button', { type: 'button', class: 'pm-btn pm-primario', disabled: !puede, onclick: () => (R.i >= R.lista.length - 1 ? TU.terminar() : ir(R.i + 1)) }, R.i >= R.lista.length - 1 ? 'Terminar' : (puede ? 'Siguiente' : 'Haz la acción indicada'))),
      h('p', { class: 'pm-tut-pie pm-sutil', text: `Paso ${R.i + 1} de ${R.lista.length} del recorrido` })].filter(Boolean));
  }
  function colocar() {
    if (!tarjeta || !TU.activo) return;
    const it = pasoActual(); if (!it) return;
    let el = null; try { el = it.p.objetivo ? it.p.objetivo() : null; } catch (e) { el = null; }
    const W = window.innerWidth, H = window.innerHeight, tw = Math.min(400, W - 24), th = tarjeta.offsetHeight || 260;
    let r = null;
    if (Array.isArray(el)) { const vis = el.filter(visible); if (vis.length) { const rs = vis.map(x => x.getBoundingClientRect()); el = { getBoundingClientRect: () => ({ left: Math.min(...rs.map(q => q.left)), top: Math.min(...rs.map(q => q.top)), right: Math.max(...rs.map(q => q.right)), bottom: Math.max(...rs.map(q => q.bottom)), width: Math.max(...rs.map(q => q.right)) - Math.min(...rs.map(q => q.left)), height: Math.max(...rs.map(q => q.bottom)) - Math.min(...rs.map(q => q.top)) }), scrollIntoView() {}, esUnion: true }; } else el = null; }
    if (el && (el.esUnion || visible(el)) && !R.desplazado) { R.desplazado = true; try { el.scrollIntoView({ block: 'nearest', inline: 'nearest' }); } catch (e) { /* nada */ } }
    if (el && (el.esUnion || visible(el))) { r = el.getBoundingClientRect(); foco.style.display = 'block'; foco.style.transform = `translate(${r.left - 6}px,${r.top - 6}px)`; foco.style.width = (r.width + 12) + 'px'; foco.style.height = (r.height + 12) + 'px'; }
    else foco.style.display = 'none';
    // la tarjeta nunca tapa el control señalado
    const cand = [[W - tw - 16, H - th - 96], [(W - tw) / 2, H - th - 110], [16, H - th - 96], [W - tw - 16, 84], [(W - tw) / 2, 84], [16, 84]];
    // obstáculos: el control señalado (prioritario), el panel abierto y la barra de herramientas
    const obst = [];
    if (r) obst.push({ r, peso: 100 });
    const panel = document.querySelector('.pm-panel:not([hidden])'); if (panel) obst.push({ r: panel.getBoundingClientRect(), peso: 3 });
    const izq = document.querySelector('.leftpanel'); if (izq && visible(izq)) obst.push({ r: izq.getBoundingClientRect(), peso: 2 });
    const solape = ([x, y], o) => Math.max(0, Math.min(x + tw, o.r.right + 12) - Math.max(x, o.r.left - 12)) * Math.max(0, Math.min(y + th, o.r.bottom + 12) - Math.max(y, o.r.top - 12));
    const coste = c => obst.reduce((s, o) => s + o.peso * solape(c, o), 0);
    let elegido = cand[0], mejor = Infinity;
    for (const c of cand) { const k = coste(c); if (k < mejor - 1) { mejor = k; elegido = c; } }
    tarjeta.style.width = tw + 'px'; tarjeta.style.transform = `translate(${Math.round(elegido[0])}px,${Math.round(Math.max(8, elegido[1]))}px)`;
  }
  function anunciarVR() { const it = pasoActual(); if (it && PM.enVR()) PM.aviso(`${it.m.id} · ${it.p.titulo}: ${textoPaso(it.p)}`, 7000); }
  function ir(i, omitido) {
    if (i < 0 || i >= R.lista.length) return;
    const prev = pasoActual();
    if (prev && i > R.i && R.i === R.lista.findLastIndex(x => x.m === prev.m) && !omitido) completar(prev.m.id);
    R.i = i; R.hecho = false; R.error = null; R.pista = null; R.tPaso = 0; R.desplazado = false;
    Object.keys(marcas).forEach(k => delete marcas[k]);
    const { p } = pasoActual();
    try { p.preparar && p.preparar(); } catch (e) { console.error('[PM] tutorial preparar', e); }
    renderTarjeta(); setTimeout(colocar, 60); anunciarVR();
    PM.emit('tutorialPaso', R.i);
  }
  function repetir() {
    const { p } = pasoActual();
    if (p.demo) { p.demo(); return; }
    try { p.preparar && !p.hecho && p.preparar(); } catch (e) { /* nada */ }
    foco.classList.remove('pulso'); void foco.offsetWidth; foco.classList.add('pulso');
    anunciarVR(); colocar();
  }
  TU.repetir = repetir; TU.anterior = () => ir(R.i - 1); TU.omitir = () => ir(R.i + 1, true); TU.siguiente = () => (R.i >= R.lista.length - 1 ? TU.terminar() : ir(R.i + 1));
  TU.estadoVR = () => {
    if (!TU.activo) return null;
    const it = pasoActual(), enModulo = R.lista.filter(x => x.m === it.m);
    const manual = !it.p.hecho || it.p.vrManual || (it.p.hecho && it.p.hecho() === null);
    return { modulo: it.m.id, tituloModulo: it.m.titulo, k: enModulo.indexOf(it) + 1, n: enModulo.length, i: R.i, total: R.lista.length, titulo: it.p.titulo, texto: it.p.vr || it.p.pc, hecho: R.hecho, error: R.error, pista: R.pista, puede: R.hecho || manual, ultimo: R.i >= R.lista.length - 1 };
  };

  // ------------------------------------------------------------------ inicio, salida y fin
  TU.iniciar = function ({ modulos, desdeVR } = {}) {
    if (TU.activo) TU.salir(true);
    const lista = []; for (const m of TU.MODULOS) if (!modulos || modulos.includes(m.id)) m.pasos.forEach(p => lista.push({ m, p }));
    const arrancar = (conservar) => {
      R.snapshot = conservar ? capturar() : null;
      estadoBase();
      R.lista = lista; R.i = -1; TU.activo = true; R.inicio = performance.now();
      crearInterfaz(); tarjeta.hidden = false; document.body.classList.add('pm-tutorial-activo');
      if (PM.ui.abierto === 'ayuda') PM.ui.cerrarPanel();
      PM.set({ mainMenu: false });
      ir(0); PM.emit('tutorial', true);
    };
    // en las gafas no se ven los diálogos HTML: la sesión se guarda y se recupera al salir
    if (sesionEnCurso() && (desdeVR || PM.enVR())) { arrancar(true); PM.aviso('Se guardó tu sesión: se recuperará al salir del tutorial', 3500); }
    else if (sesionEnCurso()) preguntarSesion(arrancar); else arrancar(false);
  };
  function limpiarInterfaz() { if (tarjeta) tarjeta.hidden = true; if (foco) foco.style.display = 'none'; document.body.classList.remove('pm-tutorial-activo'); }
  TU.salir = function (silencioso) {
    if (!TU.activo) return;
    TU.activo = false; limpiarInterfaz();
    // estado utilizable: sin piezas desplazadas ni ocultas, sin selección del tutorial, controles libres
    armar(); PM.piezas.mostrarTodas(); PM.piezas.ponerSeparacion(1);
    if (PM.entorno.oculto) PM.entorno.mostrarTodo();
    if (!R.snapshot && PM.op && PM.op.listo && PM.modo.actual === 'pasamanos' && !PM.op.pasoHabilitado(PM.op.conj('O', 'G2')) && !PM.op.conj('O', 'G2').tarea) PM.op.cmd.reiniciar();
    if (R.snapshot) { try { restaurar(R.snapshot); } catch (e) { console.error('[PM] restaurar', e); } R.snapshot = null; if (!silencioso) PM.aviso('Tutorial cerrado: se recuperó tu sesión anterior', 3000); }
    else if (!silencioso) PM.aviso(PM.enVR() ? 'Tutorial cerrado. Lo tienes en el menú (X) → AYUDA.' : 'Tutorial cerrado. Lo tienes en «Ayuda» cuando quieras.', 3200);
    PM.emit('tutorial', false);
  };
  TU.terminar = function () {
    const it = pasoActual(); if (it) completar(it.m.id);
    TU.salir(true);
    PM.aviso(PM.modalidad() === 'vr' ? 'Tutorial terminado. Ayuda: botón X → pestaña AYUDA.' : 'Tutorial terminado. Para volver a abrir la ayuda pulsa «Ayuda» en la barra inferior.', 5200);
  };

  // ------------------------------------------------------------------ diálogos: primer uso y sesión en curso
  function dialogo(contenido, etiqueta) {
    const capaD = h('div', { class: 'pm-dialogo-capa' });
    const caja = h('section', { class: 'pm-dialogo', role: 'dialog', 'aria-modal': 'true', 'aria-label': etiqueta }, ...contenido);
    capaD.append(caja); document.body.append(capaD);
    caja.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Escape') capaD.remove(); });
    setTimeout(() => { const b = caja.querySelector('.pm-primario'); b && b.focus(); }, 50);
    return capaD;
  }
  function preguntarSesion(arrancar) {
    const capaD = dialogo([
      h('h2', { class: 'pm-tut-tit', text: 'Tienes una sesión en curso' }),
      h('p', { class: 'pm-tut-texto', text: 'El tutorial empieza desde un estado conocido (mecanismo armado, sin selección y con todo el entorno visible). ¿Qué hacemos con tu sesión?' }),
      h('div', { class: 'pm-fila2' },
        h('button', { type: 'button', class: 'pm-btn pm-primario', onclick: () => { capaD.remove(); arrancar(true); } }, 'Guardarla y recuperarla al salir'),
        h('button', { type: 'button', class: 'pm-btn', onclick: () => { capaD.remove(); arrancar(false); } }, 'Empezar la práctica desde cero')),
      h('button', { type: 'button', class: 'pm-enlace', onclick: () => capaD.remove() }, 'Cancelar')], 'Sesión en curso');
  }
  // Invitación de primer uso: tarjeta pequeña en una esquina que no tapa el mecanismo ni bloquea la aplicación.
  function bienvenida() {
    if (PM.prefs.get('noMostrarInicio', false) || PM.enVR() || TU.activo || document.querySelector('.pm-invitacion')) return;
    const cb = h('input', { type: 'checkbox', id: 'pm-bv-nomostrar' });
    const caja = h('aside', { class: 'pm-invitacion', role: 'complementary', 'aria-label': 'Invitación al tutorial' },
      h('b', { text: '¿Primera vez?' }),
      h('p', { class: 'pm-nota', text: 'Un tutorial corto enseña a mover el pasamanos, identificar piezas en el plano, desarmar y ver las esclusas completas.' }),
      h('div', { class: 'pm-fila2' },
        h('button', { type: 'button', class: 'pm-btn pm-primario', 'data-pm-accion': 'iniciarTutorial', onclick: () => { cerrar(); TU.iniciar({}); } }, 'Iniciar tutorial'),
        h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'explorar', onclick: () => cerrar() }, 'Ahora no')),
      h('label', { class: 'pm-interruptor', for: 'pm-bv-nomostrar' }, cb, h('span', { class: 'pm-sw', 'aria-hidden': 'true' }), h('span', { text: 'No volver a mostrar' })));
    caja.addEventListener('keydown', e => e.stopPropagation());
    document.body.append(caja);
    function cerrar() { if (cb.checked) PM.prefs.set('noMostrarInicio', true); caja.remove(); }
    TU.cerrarInvitacion = cerrar;
  }
  TU.bienvenida = bienvenida;

  // ------------------------------------------------------------------ bucle: verificación de acciones, pistas y errores
  let tColoca = 0;
  PM.alTick(dt => {
    if (!TU.activo) return;
    const it = pasoActual(); if (!it) return;
    const { p } = it;
    R.tPaso += dt;
    if (!R.hecho && p.hecho) {
      let ok = false; try { ok = p.hecho() === true; } catch (e) { ok = false; }
      if (ok) {
        R.hecho = true; R.error = null; renderTarjeta(); if (PM.enVR()) PM.aviso('✓ ¡Bien hecho!', 1500);
        const iActual = R.i; setTimeout(() => { if (TU.activo && R.i === iActual && R.hecho && R.i < R.lista.length - 1) ir(R.i + 1); }, 1700);
      } else {
        let err = null; try { err = p.error ? p.error() : null; } catch (e) { err = null; }
        if (err !== R.error) { R.error = err; renderTarjeta(); }
        if (!R.pista && R.tPaso > 25) { R.pista = (PM.modalidad() === 'vr' && p.pistaVR) || p.pista || 'Tómate tu tiempo. Si no puedes hacerlo ahora, usa «Omitir paso».'; renderTarjeta(); }
      }
    }
    tColoca -= dt; if (tColoca <= 0) { tColoca = 0.25; colocar(); if (tarjeta) tarjeta.hidden = PM.enVR(); }
  });
  window.addEventListener('resize', () => colocar());
  PM.on('panel', () => setTimeout(colocar, 50));
  PM.on('inicioListo', () => setTimeout(bienvenida, 1500));
  PM.on('modo', m => { if (m === 'esclusas' && TU.cerrarInvitacion) TU.cerrarInvitacion(); });
})();
