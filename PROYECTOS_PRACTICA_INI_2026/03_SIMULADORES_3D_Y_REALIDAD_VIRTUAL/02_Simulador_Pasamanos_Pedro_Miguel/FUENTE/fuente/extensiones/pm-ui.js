/* Interfaz de PC con dos modos claramente separados:
   - Modo PASAMANOS (inicio): barra inferior con las acciones del mecanismo — mover el pasamanos, pausar, vistas,
     piezas, desarmar / armar, ver en plano y «Ver esclusas completas». Los controles técnicos originales (extender,
     retraer, velocidad, automático, modos de trabajo, desarme por niveles, visualización) siguen disponibles en
     «Controles técnicos», plegados por defecto.
   - Modo ESCLUSAS: elegir barco, iniciar tránsito, pausar / continuar, reiniciar, cambiar vista y «Volver al
     pasamanos», con un estado breve en lenguaje sencillo. El mando manual por conjunto queda en «Avanzado».
   Paneles: Piezas y líneas, Ayuda, Entorno (esclusas) y Avanzado (esclusas). */
(function () {
  'use strict';
  const PM = window.PM, h = PM.h;
  const U = (PM.ui = { abierto: null });
  const modo = () => (PM.modo && PM.modo.actual) || 'pasamanos';

  // ------------------------------------------------------------------ restablecer vista
  PM.restablecerVista = function () {
    if (PM.enVR()) { PM.aviso('En las gafas: menú (X) → VISTA → CENTRAR', 2600); return; }
    if (modo() === 'pasamanos') PM.modo.camaraMecanismo(1.0);
    else PM.irA('esclusas');
    PM.emit('vistaRestablecida');
  };

  // ------------------------------------------------------------------ panel flotante genérico
  const paneles = {};
  function crearPanel(id, titulo, subtitulo) {
    const cuerpo = h('div', { class: 'pm-panel-cuerpo' });
    const cerrar = h('button', { type: 'button', class: 'pm-icono-boton', 'aria-label': 'Cerrar panel', title: 'Cerrar', html: PM.icono('cerrar', 16), onclick: () => U.cerrarPanel() });
    const el = h('section', { class: 'pm-panel', id: 'pm-panel-' + id, role: 'dialog', 'aria-label': titulo, hidden: true },
      h('header', { class: 'pm-panel-cab' }, h('div', null, h('b', { text: titulo }), subtitulo ? h('span', { text: subtitulo }) : null), cerrar),
      cuerpo);
    el.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); U.cerrarPanel(); } });
    el.addEventListener('keydown', e => e.stopPropagation()); el.addEventListener('keyup', e => e.stopPropagation());
    document.body.append(el);
    paneles[id] = { el, cuerpo };
    return paneles[id];
  }
  U.abrirPanel = function (id) {
    if (!paneles[id]) return;
    if (document.pointerLockElement) document.exitPointerLock();
    cerrarMenus();
    Object.entries(paneles).forEach(([k, p]) => (p.el.hidden = k !== id));
    U.abierto = id; document.body.classList.add('pm-con-panel'); document.body.dataset.pmPanel = id;
    renderizar(id); actualizarBarras(true); PM.emit('panel', id);
  };
  U.cerrarPanel = function () { Object.values(paneles).forEach(p => (p.el.hidden = true)); const prev = U.abierto; U.abierto = null; document.body.classList.remove('pm-con-panel'); delete document.body.dataset.pmPanel; actualizarBarras(true); PM.emit('panel', null, prev); };
  U.alternarPanel = id => (U.abierto === id ? U.cerrarPanel() : U.abrirPanel(id));
  function poner(p, ...hijos) { const y = p.cuerpo.scrollTop; p.cuerpo.replaceChildren(...hijos.flat().filter(Boolean)); p.cuerpo.scrollTop = y; }
  function renderizar(id) { ({ avanzado: () => renderAvanzado(true), entorno: renderEntorno, piezas: renderPiezas, ayuda: renderAyuda })[id](); }
  U.refrescar = () => U.abierto && renderizar(U.abierto);

  // ------------------------------------------------------------------ menús desplegables (Vistas)
  let menuAbierto = null;
  function cerrarMenus() { if (menuAbierto) { menuAbierto.remove(); menuAbierto = null; document.querySelectorAll('[aria-expanded="true"][data-pm-menu]').forEach(b => b.setAttribute('aria-expanded', 'false')); } }
  function abrirMenu(boton, opciones) {
    if (menuAbierto && menuAbierto._de === boton) { cerrarMenus(); return; }
    cerrarMenus();
    const m = h('div', { class: 'pm-menu', role: 'menu' }, ...opciones.map(o => o.sep ? h('div', { class: 'pm-menu-sep', text: o.sep }) :
      h('button', { type: 'button', role: 'menuitem', class: 'pm-menu-item' + (o.activo ? ' activo' : ''), 'data-pm-vista': o.id, onclick: () => { cerrarMenus(); o.fn(); } }, o.txt)));
    m._de = boton; document.body.append(m); menuAbierto = m; boton.setAttribute('aria-expanded', 'true');
    const r = boton.getBoundingClientRect(), mr = m.getBoundingClientRect();
    m.style.left = Math.max(8, Math.min(window.innerWidth - mr.width - 8, r.left + r.width / 2 - mr.width / 2)) + 'px';
    m.style.top = Math.max(8, r.top - mr.height - 8) + 'px';
    m.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Escape') cerrarMenus(); });
    setTimeout(() => { const b = m.querySelector('button'); b && b.focus(); }, 0);
  }
  document.addEventListener('pointerdown', e => { if (menuAbierto && !menuAbierto.contains(e.target) && !(menuAbierto._de && menuAbierto._de.contains(e.target))) cerrarMenus(); }, true);

  // ------------------------------------------------------------------ brújula (orientación geográfica real)
  let brujula = null;
  function crearBrujula() {
    brujula = h('div', { class: 'pm-brujula', title: 'Orientación geográfica (norte real). El eje de Pedro Miguel va de noroeste (extremo superior) a sureste (extremo inferior).', 'aria-label': 'Brújula' });
    brujula.innerHTML = '<svg viewBox="-30 -30 60 60" width="54" height="54" aria-hidden="true"><circle r="27" class="pm-br-fondo"/><g class="pm-br-aguja"><path d="M0 -22 L6 0 L0 -3 L-6 0 Z" class="pm-br-n"/><path d="M0 22 L6 0 L0 3 L-6 0 Z" class="pm-br-s"/><text y="-12" class="pm-br-letra">N</text></g></svg>';
    document.body.append(brujula);
  }
  function actualizarBrujula() {
    if (!brujula) return;
    const S = PM.sim(), T = PM.T(), RG = PM.region; if (!S || !T || !RG || !RG.listo) { brujula.hidden = true; return; }
    brujula.hidden = PM.enVR() || !!(PM.plano && PM.plano.abierto);
    const d = new T.Vector3(); S.three.camera.getWorldDirection(d);
    d.transformDirection(S.lock.frame.clone().invert());
    if (Math.hypot(d.x, d.z) < 1e-3) return;
    const rumbo = RG.rumbo(d.x, d.z);
    brujula.querySelector('.pm-br-aguja').setAttribute('transform', `rotate(${(-rumbo).toFixed(1)})`);
    brujula.title = `Mirando hacia ${PM.fmt(rumbo, 0)}° (${['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO'][Math.round(rumbo / 45) % 8]}). El eje de Pedro Miguel va de noroeste (extremo superior, hacia el Corte Culebra) a sureste (extremo inferior, hacia Miraflores).`;
  }

  // ------------------------------------------------------------------ desplazamientos de cámara (modo esclusas)
  // coordenadas locales de la esclusa: +x aguas arriba (noroeste), +z vía este (noreste)
  let seguir = null;
  PM.irA = function (destino, dur = 1.4) {
    const S = PM.sim(), T = PM.T(); if (!S || !T) return;
    const F = S.lock.frame;
    seguir = null; document.body.classList.remove('pm-a-pie');
    if (destino === 'consola') {
      PM.emit('irConsola');
      if (PM.herramientas() && window.__pmUI) window.__pmUI.cerrar();
      PM.set({ mainMenu: false });
      PM.run('visitGo', 'acceso');
      setTimeout(() => {
        const c = PM.disp.consola(S.facility.geo.top);
        const p = new T.Vector3(c.pos[0] + 0.3, S.facility.geo.top + 0.05, c.pos[2] + 1.7).applyMatrix4(F);
        if (S.player && S.player.pos) { S.player.pos.copy(p); if (S.player.vel) S.player.vel.set(0, 0, 0); S.player.yaw = (S.lock.yaw || 0); S.player.pitch = -0.15; }
      }, 400);
      return;
    }
    if (destino === 'pie') { document.body.classList.add('pm-a-pie'); PM.set({ mainMenu: false }); PM.run('visitGo', 'acceso'); PM.aviso('Recorrido a pie: W A S D para caminar, clic para mirar, Esc para soltar el ratón. Los destinos 01 a 06 están arriba.', 4200); return; }
    if (destino === 'seguir') { seguir = { t: 0 }; return; }
    const mz = 25.6, RG = PM.region && PM.region.GEO;
    const vistas = {
      esclusas: [[-170, 560, -760], [-170, -5, 40]],
      paso: [[22, 30, -45], [0, -2, 26]],
      miraflores: [[-2050, 230, 260], [-3330, -18, -100]],
      puente: [[280, 120, -260], [2760, 60, -400]],
    };
    const [pL, tL] = vistas[destino] || vistas.esclusas;
    const pos = new T.Vector3(...pL).applyMatrix4(F), tgt = new T.Vector3(...tL).applyMatrix4(F);
    void mz; void RG;
    if (PM.herramientas()) PM.run('viewTo', pos, tgt, dur);
    else { PM.set({ mainMenu: false }); PM.run('visitView'); setTimeout(() => PM.run('viewTo', pos, tgt, dur), 150); }
  };
  function seguirBarco(dt) {
    if (!seguir || modo() !== 'esclusas' || !PM.op || !PM.op.listo) return;
    seguir.t -= dt; if (seguir.t > 0) return; seguir.t = 0.45;
    const S = PM.sim(), T = PM.T(), O = PM.op, B = O.barco, zc = O.c.vias[B.via].centro, F = S.lock.frame;
    const lado = B.via === 'E' ? 1 : -1, y = O.nivelEn(B.via, B.x);
    const pos = new T.Vector3(B.x - B.dir * 190, y + 110, zc + lado * 170).applyMatrix4(F), tgt = new T.Vector3(B.x + B.dir * 60, y + 5, zc).applyMatrix4(F);
    PM.run('viewTo', pos, tgt, 0.5);
  }

  // ------------------------------------------------------------------ estado del pasamanos (lenguaje sencillo)
  const T_AVISO = () => (PM.op && PM.op.CONST.T_AVISO) || 5;
  function estadoPasamanos() {
    const O = PM.op; if (!O || !O.listo) return { txt: 'Preparando el simulador…', accion: null };
    const k = O.conj('O', 'G2'), m = PM.sim().motion, e = O.estadoPaso(k), pas = O.pasMain();
    const cm = PM.fmt(PM.st().cylLengthCm || 0, 0);
    if (O.pausado) return { txt: O._pausaDesarme ? 'Operación en pausa mientras el mecanismo está desarmado' : 'En pausa', accion: pas > 0.5 ? 'bajar' : 'subir', pausado: true };
    if (k.tarea && k.tarea.tipo === 'retirar') {
      if (k.tarea.fase === 'aviso') return { txt: `Luz roja de aviso: se cierra el paso peatonal (${Math.max(0, Math.ceil(T_AVISO() - k.luzT))} s)`, moviendo: true };
      if (k.tarea.fase === 'escaleras') return { txt: 'Guardando la escalera sobre la hoja', moviendo: true };
      return { txt: `Bajando el pasamanos · cilindro ${cm} cm`, moviendo: true };
    }
    if (k.tarea && k.tarea.tipo === 'habilitar') return { txt: k.tarea.fase === 'pasamanos' ? `Subiendo el pasamanos · cilindro ${cm} cm` : 'Desplegando la escalera', moviendo: true };
    if (m && m.dir !== 0 && !m.paused) return { txt: (m.dir > 0 ? 'Subiendo' : 'Bajando') + ` el pasamanos · cilindro ${cm} cm`, moviendo: true };
    if (e.id === 'habilitado') return { txt: 'Pasamanos arriba · paso peatonal habilitado', accion: 'bajar' };
    if (O.recogido(k)) return { txt: 'Pasamanos abajo y escalera guardada · la compuerta puede abrir', accion: 'subir' };
    return { txt: e.txt + ` · pasamanos al ${Math.round(pas * 100)} %`, accion: pas > 0.5 ? 'bajar' : 'subir' };
  }
  U.estadoPasamanos = estadoPasamanos;

  // estado del tránsito en lenguaje sencillo
  function estadoTransito() {
    const O = PM.op; if (!O || !O.listo) return { corto: 'Preparando…', largo: '' };
    const B = O.barco, tecnico = O.etapaBase() || '';
    if (O.pausado) return { corto: 'En pausa', largo: tecnico };
    if (!O.auto) {
      if (B.terminado) return { corto: 'Tránsito terminado', largo: `El ${B.nombre.toLowerCase()} ya cruzó. «Reiniciar» vuelve a colocar los barcos en espera.` };
      if (B.estado === 'espera') return { corto: 'Barco esperando', largo: B.via === 'E' ? 'Portacontenedores en el extremo superior (noroeste, lado del Puente Centenario) · vía este · bajará al lago Miraflores' : 'Crucero en el extremo inferior (sureste, hacia el lago Miraflores) · vía oeste · subirá al Corte Culebra' };
      return { corto: 'Mando manual', largo: tecnico };
    }
    const p = O.auto.pasos[O.auto.paso]; const t = p ? p.txt : '';
    const reglas = [[/terminado/i, 'Tránsito terminado'], [/Aviso de retirada|Recogiendo escaleras|Bajando pasamanos|Preparado para maniobra/i, 'Preparando el paso'], [/Ecualizando/i, 'Nivelando agua'], [/Abriendo compuertas/i, 'Abriendo compuertas'], [/entrada en la cámara/i, 'Entrando'], [/Cerrando compuertas/i, 'Cerrando compuertas'], [/salida/i, 'Saliendo'], [/Subiendo pasamanos|Desplegando escaleras|habilitado/i, 'Restableciendo el paso']];
    const corto = (reglas.find(([r]) => r.test(t)) || [0, 'En tránsito'])[1];
    return { corto, largo: `${B.nombre} · paso ${O.auto.paso + 1} de ${O.auto.pasos.length}: ${t}`, bloqueo: O.auto.bloqueado || '' };
  }
  U.estadoTransito = estadoTransito;

  // ------------------------------------------------------------------ barras de los dos modos
  let barraA, barraB, volverB, fichaF, avisoInicio;
  const bot = (id, html, titulo, fn, extra) => { const b = h('button', { type: 'button', class: 'pm-accion' + (extra ? ' ' + extra : ''), 'data-pm-a': id, title: titulo, 'aria-label': titulo, onclick: fn }); b.innerHTML = html; return b; };
  const ic = (n, t = 18) => PM.icono(n, t);
  function crearBarras() {
    // ---- modo pasamanos
    const estadoA = h('div', { class: 'pm-estado', role: 'status', 'aria-live': 'polite', 'data-pm-estado': 'pasamanos' });
    barraA = h('div', { class: 'pm-barra-modo pm-barra-a', role: 'toolbar', 'aria-label': 'Controles del pasamanos' },
      estadoA,
      h('div', { class: 'pm-acciones' },
        bot('mover', '', 'Mover el pasamanos', () => moverPasamanos(), 'pm-acc-principal'),
        bot('pausa', '', 'Pausar o continuar el movimiento', () => PM.op && PM.op.cmd.alternarPausa()),
        bot('vistas', `${ic('vista')}<span>Vistas</span>`, 'Cambiar la vista del mecanismo', e => menuVistasA(e.currentTarget)),
        bot('piezas', `${ic('piezas')}<span>Piezas</span>`, 'Inspeccionar piezas: buscar, seleccionar y ver su ficha', () => U.alternarPanel('piezas')),
        bot('desarmar', '', 'Desarmar o volver a armar el mecanismo', () => desarmar()),
        bot('plano', `${ic('plano')}<span>Ver en plano</span>`, 'Abrir el plano 5184-0002 en el punto de la pieza seleccionada', () => PM.plano.verSeleccion()),
        bot('esclusas', `${ic('esclusa')}<span>Ver esclusas completas</span>`, 'Abrir la vista de las esclusas completas con los barcos', () => PM.modo.entrarEsclusas(), 'pm-acc-cambio')),
      h('div', { class: 'pm-acciones-sec' },
        bot('niveles', '', 'Nivel de desarme', null, 'pm-niveles'),
        bot('tecnico', `${ic('ajustes', 15)}<span>Controles técnicos</span>`, 'Mostrar u ocultar los controles técnicos originales (extender, retraer, velocidad, automático, modos de trabajo, visualización)', () => { document.body.classList.toggle('pm-tecnico'); actualizarBarras(true); }, 'pm-sec'),
        bot('ayuda', `${ic('ayuda', 15)}<span>Ayuda</span>`, 'Tutorial y guía de controles', () => U.alternarPanel('ayuda'), 'pm-sec')));
    barraA.querySelector('[data-pm-a="niveles"]').replaceWith(h('div', { class: 'pm-niveles', role: 'group', 'aria-label': 'Nivel de desarme', hidden: true }, ...[1, 2, 3].map(n => h('button', { type: 'button', class: 'pm-nivel', 'data-pm-nivel': n, title: ['', 'Subensamblajes', 'Piezas principales', 'Todas las piezas y la tornillería'][n], onclick: () => PM.set({ explodeLevel: n }) }, 'Nivel ' + n))));
    // ---- modo esclusas
    const estadoB = h('div', { class: 'pm-estado', role: 'status', 'aria-live': 'polite', 'data-pm-estado': 'esclusas' });
    const barcos = h('div', { class: 'pm-segmentos pm-barcos', role: 'radiogroup', 'aria-label': 'Elegir barco' },
      ...[['portacontenedores', 'Portacontenedores', 'vía este · baja'], ['crucero', 'Crucero', 'vía oeste · sube']].map(([id, n, s]) => h('button', { type: 'button', role: 'radio', class: 'pm-seg', 'data-pm-barco': id, onclick: () => elegirBarco(id) }, h('b', { text: n }), h('small', { text: s }))));
    barraB = h('div', { class: 'pm-barra-modo pm-barra-b', role: 'toolbar', 'aria-label': 'Controles de las esclusas' },
      estadoB,
      h('div', { class: 'pm-acciones' },
        barcos,
        bot('iniciar', `${ic('play')}<span>Iniciar tránsito</span>`, 'Iniciar el tránsito del barco elegido', () => iniciarTransito(), 'pm-acc-principal'),
        bot('pausaB', '', 'Pausar o continuar', () => PM.op.cmd.alternarPausa()),
        bot('reiniciar', `${ic('reiniciar')}<span>Reiniciar</span>`, 'Volver a colocar los dos barcos en sus zonas de espera y las esclusas en reposo', () => reiniciar()),
        bot('vistaB', `${ic('vista')}<span>Vista</span>`, 'Cambiar la vista', e => menuVistasB(e.currentTarget)),
        bot('volver', `${ic('pasamanos')}<span>Volver al pasamanos</span>`, 'Volver al pasamanos (vista técnica del mecanismo)', () => PM.modo.entrarPasamanos(), 'pm-acc-cambio')),
      h('div', { class: 'pm-acciones-sec' },
        bot('avanzado', `${ic('ajustes', 15)}<span>Avanzado</span>`, 'Mando manual por conjunto de compuertas, agua y velocidad (para usuarios técnicos)', () => U.alternarPanel('avanzado'), 'pm-sec'),
        bot('entorno', `${ic('entorno', 15)}<span>Entorno</span>`, 'Mostrar u ocultar elementos del entorno', () => U.alternarPanel('entorno'), 'pm-sec'),
        bot('ayudaB', `${ic('ayuda', 15)}<span>Ayuda</span>`, 'Tutorial y guía de controles', () => U.alternarPanel('ayuda'), 'pm-sec')));
    volverB = h('button', { type: 'button', class: 'pm-volver', 'data-pm-a': 'volverArriba', onclick: () => PM.modo.entrarPasamanos() }); volverB.innerHTML = `${PM.icono('flechaIzq', 18)}<span>Volver al pasamanos</span>`;
    // ---- ficha flotante de la pieza seleccionada (modo pasamanos)
    fichaF = h('aside', { class: 'pm-ficha-flotante', 'aria-label': 'Pieza seleccionada', hidden: true });
    for (const el of [barraA, barraB, volverB, fichaF]) { el.addEventListener('keydown', e => e.stopPropagation()); document.body.append(el); }
  }

  function moverPasamanos() {
    const O = PM.op; if (!O || !O.listo) return;
    const st = estadoPasamanos();
    if (st.moviendo) return;
    if (O.pausado) { O.cmd.reanudar(); return; }
    const r = st.accion === 'subir' ? O.cmd.habilitarPaso('O', 'G2') : O.cmd.retirarPaso('O', 'G2');
    if (r && !r.ok) PM.aviso(r.motivo, 3200);
    PM.emit('moverPasamanos', st.accion);
    actualizarBarras(true);
  }
  function desarmar() {
    const st = PM.st(), Z = PM.piezas;
    if (Z && Z.desarmado()) { const a = PM.interno().armarTodo; a && a(); PM.set({ explodeLevel: 0 }); PM.emit('armar'); }
    else { const O = PM.op; if (O && O.listo && O.conj('O', 'G2').tarea) { PM.aviso('Espera a que el pasamanos termine de moverse', 2400); return; } PM.set({ explodeLevel: Math.max(2, st.explodeLevel || 0) }); PM.emit('desarmar'); }
    actualizarBarras(true);
  }
  function elegirBarco(id) {
    const O = PM.op; const r = O.cmd.elegirBarco(id);
    if (r && r.ok === false) return;
    actualizarBarras(true);
  }
  function iniciarTransito() {
    const O = PM.op; const r = O.puedeTransito(O.barco.id);
    if (!r.ok) { PM.aviso(r.motivo, 4200); actualizarBarras(true); return; }
    O.cmd.multiplicador(Math.max(O.mult, 20));
    O.cmd.transito(O.barco.id);
    PM.irA('seguir');
    actualizarBarras(true);
  }
  function reiniciar() {
    PM.op.cmd.reiniciar(); PM.op.cmd.seleccionarVia(PM.op.viaActiva);
    PM.aviso('Escena recolocada: el portacontenedores espera en el extremo superior (vía este) y el crucero en el extremo inferior (vía oeste).', 4200);
    actualizarBarras(true);
  }
  function menuVistasA(boton) {
    const v = (n, d = 1.0) => () => { const fn = PM.interno().vista; if (PM.st().cameraMode !== 'inspection') PM.run('setMode', 'inspection'); fn && fn(n, d); PM.emit('vistaPredef', n); };
    abrirMenu(boton, [
      { sep: 'Mecanismo' },
      { id: 'mecanismo', txt: 'Vista inicial del mecanismo', fn: () => { if (PM.st().cameraMode !== 'inspection') PM.run('setMode', 'inspection'); PM.modo.camaraMecanismo(1.0); PM.emit('vistaPredef', 'mecanismo'); } },
      { id: 'PASAMANOS', txt: 'Pasamanos de cerca', fn: v('PASAMANOS') },
      { id: 'CILINDRO', txt: 'Cilindro hidráulico', fn: v('CILINDRO') },
      { id: 'BIELA', txt: 'Biela y brazo principal', fn: v('BIELA') },
      { id: 'TELESCOPIO', txt: 'Telescopio del barandal', fn: v('TELESCOPIO') },
      { id: 'ISOMÉTRICA', txt: 'Isométrica', fn: v('ISOMÉTRICA') },
      { sep: 'Orientación' },
      { id: 'FRONTAL', txt: 'Frontal', fn: v('FRONTAL') }, { id: 'DERECHA', txt: 'Lateral', fn: v('DERECHA') }, { id: 'SUPERIOR', txt: 'Superior', fn: v('SUPERIOR') },
      { id: 'HOJA 2', txt: 'Las dos hojas (MG 57 y MG 56)', fn: v('HOJA 2') },
      { sep: 'Cámara' },
      { id: 'orbital', txt: 'Inspección orbital (arrastrar para girar)', activo: PM.st().cameraMode === 'inspection', fn: () => PM.run('setMode', 'inspection') },
      { id: 'libre', txt: 'Cámara libre (W A S D)', activo: PM.st().cameraMode === 'free', fn: () => { PM.run('setMode', 'free'); PM.camLibre && PM.camLibre.enfocarMecanismo(); } },
    ]);
  }
  function menuVistasB(boton) {
    abrirMenu(boton, [
      { id: 'esclusas', txt: 'Vista general de las esclusas', fn: () => PM.irA('esclusas') },
      { id: 'seguir', txt: 'Seguir al barco elegido', activo: !!seguir, fn: () => PM.irA('seguir') },
      { id: 'paso', txt: 'Compuertas superiores y paso peatonal', fn: () => PM.irA('paso') },
      { id: 'miraflores', txt: 'Hacia Miraflores (aguas abajo, sureste)', fn: () => PM.irA('miraflores') },
      { id: 'puente', txt: 'Hacia el Puente Centenario (aguas arriba, noroeste)', fn: () => PM.irA('puente') },
      { id: 'pie', txt: 'Recorrer a pie las instalaciones', fn: () => PM.irA('pie') },
    ]);
  }

  // ficha breve de la selección con el acceso al plano
  function pintarFichaFlotante() {
    const Z = PM.piezas;
    const ver = modo() === 'pasamanos' && U.abierto !== 'piezas' && !(PM.plano && PM.plano.abierto) && Z && Z.listo && Z.sel.length === 1 && !PM.enVR();
    fichaF.hidden = !ver; document.body.classList.toggle('pm-con-ficha', ver);
    if (!ver) return;
    const f = Z.ficha(); if (!f || f.multiple) { fichaF.hidden = true; return; }
    const id = PM.plano.nodoSeleccionado(), vinc = id ? PM.plano.vinculoDe(id) : null;
    const firma = JSON.stringify([id, f.instancia, !!vinc]); if (fichaF._firma === firma) return; fichaF._firma = firma;
    const c = f.cant, cant = f.tipo === 'conjunto' ? (c.plano != null ? `${c.plano} en el plano (M-0002)` : '') : (c.plano != null ? `${c.plano} por conjunto en el plano` : '');
    fichaF.replaceChildren(...[
      h('div', { class: 'pm-ficha-cab' }, h('span', { class: 'pm-codigo grande', text: f.codigo }), h('b', { class: 'pm-ficha-tit', text: f.nombre })),
      f.conjunto ? h('div', { class: 'pm-dato' }, h('span', { text: 'Conjunto' }), h('b', { text: f.conjunto })) : null,
      h('div', { class: 'pm-dato' }, h('span', { text: 'Instancia' }), h('b', { text: f.instancia })),
      cant ? h('div', { class: 'pm-dato' }, h('span', { text: 'Cantidad' }), h('b', { text: cant })) : null,
      vinc && !vinc.propio ? h('p', { class: 'pm-nota', text: `Sin número propio en el plano: se mostrará su conjunto ${vinc.v.codigo}.` }) : null,
      !vinc ? h('p', { class: 'pm-nota', text: 'Esta pieza no tiene referencia en el plano 5184-0002.' }) : null,
      h('div', { class: 'pm-fila3' },
        h('button', { type: 'button', class: 'pm-btn pm-primario', 'data-pm-accion': 'verEnPlano', disabled: !vinc, onclick: () => PM.plano.verNodo(id) }, 'Ver en plano'),
        h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'enfocarFicha', onclick: () => Z.enfocar() }, 'Enfocar'),
        h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'masDetalles', onclick: () => U.abrirPanel('piezas') }, 'Más detalles'))].filter(Boolean));
  }

  let firmaBarras = '';
  function actualizarBarras(forzar) {
    if (!barraA) return;
    const m = modo(), vr = PM.enVR(), plano = !!(PM.plano && PM.plano.abierto);
    barraA.hidden = vr || m !== 'pasamanos' || plano;
    barraB.hidden = vr || m !== 'esclusas' || plano;
    volverB.hidden = vr || m !== 'esclusas' || plano || !!(PM.tutorial && PM.tutorial.activo);
    if (m === 'pasamanos' && !barraA.hidden) {
      const st = estadoPasamanos(), Z = PM.piezas, des = Z && Z.desarmado(), O = PM.op;
      const nivel = PM.st().explodeLevel || 0, sel = PM.plano && PM.plano.nodoSeleccionado();
      const firma = JSON.stringify(['A', st.txt, st.accion, st.moviendo, st.pausado, des, nivel, !!sel, U.abierto, document.body.classList.contains('pm-tecnico')]);
      if (forzar || firma !== firmaBarras) {
        firmaBarras = firma;
        barraA.querySelector('[data-pm-estado]').textContent = st.txt;
        const mv = barraA.querySelector('[data-pm-a="mover"]');
        mv.innerHTML = st.moviendo ? `${ic('reloj')}<span>${st.txt.startsWith('Subiendo') || st.txt.startsWith('Desplegando') ? 'Subiendo…' : 'Bajando…'}</span>` : st.accion === 'subir' ? `${ic('arriba')}<span>Subir pasamanos</span>` : `${ic('abajo')}<span>Bajar pasamanos</span>`;
        mv.disabled = !!st.moviendo || des; mv.title = des ? 'Arma el mecanismo para moverlo' : st.accion === 'subir' ? 'Sube el pasamanos y despliega la escalera (las compuertas están cerradas)' : 'Enciende el aviso, guarda la escalera y baja el pasamanos, en ese orden';
        const pz = barraA.querySelector('[data-pm-a="pausa"]');
        const pausado = O && O.pausado && !O._pausaDesarme;
        pz.innerHTML = pausado ? `${ic('play')}<span>Continuar</span>` : `${ic('pausa')}<span>Pausar</span>`;
        pz.disabled = !(st.moviendo || pausado); pz.title = pz.disabled ? 'Se puede pausar mientras el pasamanos se mueve' : pausado ? 'Continuar el movimiento' : 'Pausar el movimiento';
        const dz = barraA.querySelector('[data-pm-a="desarmar"]');
        dz.innerHTML = des ? `${ic('armar')}<span>Armar</span>` : `${ic('desarmar')}<span>Desarmar</span>`;
        dz.disabled = !!st.moviendo;
        barraA.querySelector('.pm-niveles').hidden = !des;
        barraA.querySelectorAll('[data-pm-nivel]').forEach(b => b.classList.toggle('activo', +b.dataset.pmNivel === nivel));
        barraA.querySelector('[data-pm-a="plano"] span').textContent = sel ? 'Ver en plano' : 'Ver plano';
        barraA.querySelector('[data-pm-a="piezas"]').classList.toggle('activo', U.abierto === 'piezas');
        barraA.querySelector('[data-pm-a="tecnico"]').classList.toggle('activo', document.body.classList.contains('pm-tecnico'));
        barraA.querySelector('[data-pm-a="ayuda"]').classList.toggle('activo', U.abierto === 'ayuda');
      }
    }
    if (m === 'esclusas' && !barraB.hidden && PM.op && PM.op.listo) {
      const O = PM.op, et = estadoTransito(), B = O.barco, activo = O.transitoActivo(), puede = O.puedeTransito(B.id);
      const firma = JSON.stringify(['B', et.corto, et.largo, et.bloqueo, O.viaActiva, activo, puede.ok, O.pausado, U.abierto, B.terminado]);
      if (forzar || firma !== firmaBarras) {
        firmaBarras = firma;
        const est = barraB.querySelector('[data-pm-estado]');
        est.replaceChildren(...[h('b', { text: et.corto }), h('span', { text: et.largo }), et.bloqueo ? h('em', { text: 'Bloqueado: ' + et.bloqueo }) : null].filter(Boolean));
        barraB.querySelectorAll('[data-pm-barco]').forEach(b => { const s = O.barcoPorId(b.dataset.pmBarco).via === O.viaActiva; b.classList.toggle('activo', s); b.setAttribute('aria-checked', s); b.disabled = activo && !s; b.title = activo && !s ? 'Hay un tránsito en curso: este barco espera fuera hasta que termine' : ''; });
        const ini = barraB.querySelector('[data-pm-a="iniciar"]');
        ini.disabled = !puede.ok; ini.title = puede.ok ? `Iniciar el tránsito del ${B.nombre.toLowerCase()}` : puede.motivo;
        const pz = barraB.querySelector('[data-pm-a="pausaB"]');
        pz.innerHTML = O.pausado ? `${ic('play')}<span>Continuar</span>` : `${ic('pausa')}<span>Pausar</span>`;
        pz.disabled = !O.pausado && !activo; pz.title = pz.disabled ? 'Se puede pausar durante un tránsito' : '';
        barraB.querySelector('[data-pm-a="avanzado"]').classList.toggle('activo', U.abierto === 'avanzado');
        barraB.querySelector('[data-pm-a="entorno"]').classList.toggle('activo', U.abierto === 'entorno');
        barraB.querySelector('[data-pm-a="ayudaB"]').classList.toggle('activo', U.abierto === 'ayuda');
      }
    }
    pintarFichaFlotante();
  }
  U.actualizarBarras = actualizarBarras;

  // ------------------------------------------------------------------ panel AVANZADO (mando manual por conjunto; modo esclusas)
  let firmaOp = '';
  function renderAvanzado(forzar) {
    const p = paneles.avanzado, O = PM.op; if (!p) return;
    if (!O || !O.listo) { poner(p, h('p', { class: 'pm-nota', text: 'Preparando la operación de la esclusa…' })); return; }
    const viaSel = O.viaActiva, V = O.vias[viaSel], B = O.barco;
    const firma = JSON.stringify([viaSel, O.etapaTxt, O.motivo, O.pausado, O.mult, B.kn, Math.round(B.x), V.valv, V.zonas.map(z => z.toFixed(2)), PM.op.GS.map(g => { const k = V.conj[g]; return [k.a.toFixed(2), k.esc.toFixed(2), (k.detallado ? O.pasMain() : k.pas).toFixed(2), k.luz, k.mov, k.tarea && k.tarea.fase]; })]);
    if (!forzar && firma === firmaOp) return; firmaOp = firma;
    const fmt = PM.fmt, Pp = O.P;
    const btn = (txt, accion, fn, titulo) => h('button', { type: 'button', class: 'pm-btn', 'data-pm-op': accion, title: titulo || txt, onclick: () => { fn(); renderAvanzado(true); } }, txt);
    const motivo = O.motivo ? h('div', { class: 'pm-op-motivo', role: 'alert', text: 'No disponible: ' + O.motivo }) : null;
    const datos = h('div', { class: 'pm-op-datos' },
      h('div', null, h('span', { text: 'Vía' }), h('b', { text: viaSel === 'O' ? 'Oeste · crucero' : 'Este · portacontenedores' })),
      h('div', null, h('span', { text: 'Etapa' }), h('b', { text: O.etapaTxt || '—' })),
      h('div', null, h('span', { text: 'Aguas arriba / abajo' }), h('b', { text: `${fmt(Pp.nivelSuperior, 1)} m / ${fmt(Pp.nivelInferior, 1)} m` })),
      h('div', null, h('span', { text: 'Cámara' }), h('b', { text: `${fmt(V.zonas[2], 2)} m · válvulas ${V.valv}` })),
      h('div', null, h('span', { text: B.nombre }), h('b', { text: `${fmt(B.kn, 1)} nudos selec. · ${fmt(B.v / O.CONST.NUDO, 1)} kn ahora` })),
      h('div', null, h('span', { text: 'Tiempo de simulación' }), h('b', { text: `×${O.mult}${O.pausado ? ' · en pausa' : ''}` })));
    const kn = h('input', { type: 'range', min: 2, max: 3, step: 0.1, value: B.kn, id: 'pm-nudos', 'aria-label': 'Velocidad del barco en nudos' });
    const knTxt = h('b', { text: `${fmt(B.kn, 1)} nudos (${fmt(B.kn * O.CONST.NUDO, 2)} m/s)` });
    kn.addEventListener('input', () => { O.cmd.nudos(+kn.value); knTxt.textContent = `${fmt(+kn.value, 1)} nudos (${fmt(+kn.value * O.CONST.NUDO, 2)} m/s)`; });
    const mult = h('select', { 'aria-label': 'Multiplicador de tiempo', id: 'pm-mult' }); for (const m of [1, 5, 10, 20, 40]) { const o = h('option', { value: m, text: '×' + m + (m === 1 ? ' (tiempo real)' : '') }); if (O.mult === m) o.selected = true; mult.append(o); }
    mult.addEventListener('change', () => O.cmd.multiplicador(+mult.value));
    const conjuntos = h('div', { class: 'pm-conjuntos' }, ...PM.op.GS.map(g => {
      const k = V.conj[g], e = O.estadoPaso(k), pas = k.detallado ? O.pasMain() : k.pas;
      const estadoH = k.mov ? (k.mov > 0 ? `abriendo ${Math.round(k.a * 100)} %` : `cerrando ${Math.round(k.a * 100)} %`) : k.a >= 1 - 1e-4 ? 'abiertas (alojadas)' : k.a <= 1e-4 ? 'cerradas' : `${Math.round(k.a * 100)} %`;
      return h('details', { class: 'pm-conj', 'data-pm-conj': viaSel + g },
        h('summary', { class: 'pm-conj-cab' }, h('b', { text: `${k.nombre} · ${k.etiqueta}` }), h('span', { text: `hojas ${estadoH} · ${e.txt}` })),
        h('div', { class: 'pm-conj-botones' },
          btn(k.luz ? 'Apagar aviso' : 'Aviso', `aviso-${g}`, () => O.cmd.aviso(viaSel, g, !k.luz), 'Encender o apagar la luz roja de aviso del paso'),
          btn('Retirar paso', `retirar-${g}`, () => O.cmd.retirarPaso(viaSel, g), 'Aviso, escalera y pasamanos, en orden'),
          btn('Habilitar paso', `habilitar-${g}`, () => O.cmd.habilitarPaso(viaSel, g), 'Pasamanos, escalera y luz apagada, con las hojas cerradas'),
          btn('Recoger esc.', `escRecoger-${g}`, () => O.cmd.escaleras(viaSel, g, 'recoger')), btn('Bajar pas.', `pasBajar-${g}`, () => O.cmd.pasamanos(viaSel, g, 'bajar')),
          btn('Subir pas.', `pasSubir-${g}`, () => O.cmd.pasamanos(viaSel, g, 'subir')), btn('Desplegar esc.', `escDesplegar-${g}`, () => O.cmd.escaleras(viaSel, g, 'desplegar')),
          btn('Abrir', `abrir-${g}`, () => O.cmd.compuerta(viaSel, g, 'abrir'), 'Abrir las hojas (exige paso recogido y niveles iguales)'),
          btn('Cerrar', `cerrar-${g}`, () => O.cmd.compuerta(viaSel, g, 'cerrar')), btn('Detener', `detener-${g}`, () => O.cmd.compuerta(viaSel, g, 'detener'))),
        h('p', { class: 'pm-mini', text: `Desnivel ${fmt(Math.abs(O.difNivel(viaSel, g)), 2)} m · escalera ${k.esc >= 1 - 1e-4 ? 'apoyada' : k.esc <= 1e-4 ? 'guardada' : Math.round((1 - k.esc) * 100) + ' %'} · pasamanos ${pas >= 1 - 1e-3 ? 'arriba' : pas <= 1e-3 ? 'abajo' : Math.round(pas * 100) + ' %'}` }));
    }));
    poner(p,
      h('p', { class: 'pm-nota', text: 'Para un tránsito normal basta con «Iniciar tránsito». Aquí se puede operar cada conjunto a mano; los bloqueos de seguridad se aplican igual y explican el motivo.' }),
      motivo, datos,
      h('h3', { class: 'pm-h3', text: 'Velocidad' }), h('div', { class: 'pm-fila2' }, h('label', { class: 'pm-rango', for: 'pm-nudos' }, h('span', { text: 'Barco' }), kn, knTxt), h('label', { class: 'pm-select' }, 'Tiempo ', mult)),
      h('h3', { class: 'pm-h3', text: `Compuertas de la ${viaSel === 'O' ? 'vía oeste' : 'vía este'} (de aguas arriba a aguas abajo)` }), conjuntos,
      h('h3', { class: 'pm-h3', text: 'Agua de la cámara' }), h('div', { class: 'pm-fila3' },
        btn('Llenar', 'llenar', () => O.cmd.valvulas(viaSel, 'llenar'), 'Exige las compuertas inferiores cerradas'), btn('Vaciar', 'vaciar', () => O.cmd.valvulas(viaSel, 'vaciar'), 'Exige las compuertas superiores cerradas'), btn('Cerrar válvulas', 'valvCerrar', () => O.cmd.valvulas(viaSel, 'cerrar'))),
      h('h3', { class: 'pm-h3', text: B.nombre }), h('div', { class: 'pm-fila3' },
        btn('Entrar', 'barcoEntrar', () => O.cmd.barco('entrar'), 'Avanza hasta la cámara (se detiene ante compuertas cerradas)'), btn('Salir', 'barcoSalir', () => O.cmd.barco('salir')), btn('Detener', 'barcoDetener', () => O.cmd.barco('detener'))),
      h('h3', { class: 'pm-h3', text: 'Ir a' }), h('div', { class: 'pm-fila3' }, btn('Consola del pasamanos', 'irConsola', () => PM.irA('consola'), 'Consola en la isla central, lado este de la vía oeste'), btn('Paso peatonal', 'irPaso', () => PM.irA('paso')), btn('Vista general', 'irEsclusas', () => PM.irA('esclusas'))));
  }
  U.renderOperacion = renderAvanzado;

  // ------------------------------------------------------------------ panel ENTORNO (modo esclusas)
  const ELEMENTOS = [['edificio', 'Edificio de control', 'Casa de control sobre el muro central'], ['puente', 'Puente Centenario', 'Aguas arriba, a unos 2,8 km'], ['barco', 'Barcos', 'Portacontenedores (vía este) y crucero (vía oeste)'], ['locomotoras', 'Locomotoras', 'Locomotoras de remolque y sus cables'], ['agua', 'Agua', 'Cámaras, lago Miraflores y Corte Culebra'], ['secundarios', 'Elementos secundarios', 'Colinas, vegetación y edificios auxiliares']];
  function renderEntorno() {
    const p = paneles.entorno, E = PM.entorno; if (!p) return;
    if (!E.listo) { poner(p, h('p', { class: 'pm-nota', text: 'Preparando el entorno…' })); return; }
    const lista = h('div', { class: 'pm-interruptores', role: 'group', 'aria-label': 'Elementos del entorno' });
    for (const [k, txt, desc] of ELEMENTOS) {
      const cb = h('input', { type: 'checkbox', id: 'pm-ent-' + k, 'data-pm-entorno': k }); cb.checked = E.vis[k];
      cb.addEventListener('change', () => { E.mostrar(k, cb.checked); renderEntorno(); });
      lista.append(h('label', { class: 'pm-interruptor', for: 'pm-ent-' + k, title: desc }, cb, h('span', { class: 'pm-sw', 'aria-hidden': 'true' }), h('span', { text: txt })));
    }
    poner(p, h('h3', { class: 'pm-h3', text: 'Mostrar u ocultar' }), lista,
      h('div', { class: 'pm-fila2' }, h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'mostrarTodo', onclick: () => { E.mostrarTodo(); renderEntorno(); } }, 'Mostrar todo'),
        h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'restablecerVista', onclick: () => PM.restablecerVista() }, 'Restablecer vista')),
      h('p', { class: 'pm-nota', text: 'Ocultar elementos no cambia el estado de ninguna compuerta, escalera, pasamanos, barco ni del agua.' }),
      h('h3', { class: 'pm-h3', text: 'Orientación' }),
      h('p', { class: 'pm-nota', text: 'El eje de Pedro Miguel va de noroeste (extremo superior, hacia el Corte Culebra y el Puente Centenario) a sureste (extremo inferior, hacia el lago Miraflores y las esclusas de Miraflores). La vía este es la del noreste. La brújula de la esquina muestra el norte real.' }));
  }

  // ------------------------------------------------------------------ panel PIEZAS Y LÍNEAS
  let consulta = '';
  function filaNodo(n, nivel) {
    const Z = PM.piezas;
    const tieneHijos = n.hijos.length > 0 || n.instancias.length > 1;
    const abierto = Z.expandidos.has(n.id);
    const sel = Z.esta('nodo', n.id) || (n.instancias.length === 1 && Z.esta('inst', n.instancias[0].id));
    const sinModelo = !n.partes || !n.partes.length;
    const fila = h('div', { class: 'pm-fila' + (sel ? ' sel' : '') + (sinModelo ? ' sin' : ''), role: 'treeitem', 'aria-level': nivel + 1, 'aria-selected': sel, 'aria-expanded': tieneHijos ? abierto : null, 'data-nodo': n.id, style: { paddingLeft: (6 + nivel * 14) + 'px' } });
    const caret = h('button', { type: 'button', class: 'pm-caret' + (abierto ? ' abierto' : ''), 'aria-label': abierto ? 'Contraer' : 'Desplegar', html: tieneHijos ? PM.icono('flecha', 12) : '', disabled: !tieneHijos, onclick: e => { e.stopPropagation(); abierto ? Z.expandidos.delete(n.id) : Z.expandidos.add(n.id); renderPiezas(); } });
    const cb = h('input', { type: 'checkbox', 'aria-label': 'Añadir a la selección: ' + Z.etiquetaNodo(n), disabled: sinModelo });
    cb.checked = sel; cb.addEventListener('click', e => { e.stopPropagation(); Z.seleccionar('nodo', n.id, { agregar: true }); });
    const etiqueta = h('span', { class: 'pm-fila-txt' }, n.code ? h('span', { class: 'pm-codigo', text: n.code }) : null, h('span', { class: 'pm-nombre', text: n.name }));
    const cant = h('span', { class: 'pm-cant', title: 'Instancias en el modelo', text: sinModelo ? 'no modelada' : '×' + (n.qModelo ?? n.instancias.length) });
    const ojo = h('button', { type: 'button', class: 'pm-ojo', disabled: sinModelo, title: Z.estaOculto('nodo', n.id) ? 'Mostrar' : 'Ocultar (no cambia su posición)', 'aria-label': (Z.estaOculto('nodo', n.id) ? 'Mostrar ' : 'Ocultar ') + Z.etiquetaNodo(n), html: PM.icono(Z.estaOculto('nodo', n.id) ? 'ojoNo' : 'ojo', 15), onclick: e => { e.stopPropagation(); Z.alternarOculto('nodo', n.id); renderPiezas(); } });
    fila.append(caret, cb, etiqueta, cant, ojo);
    fila.addEventListener('click', e => { if (sinModelo) { mostrarAvisoSinModelo(n); return; } Z.seleccionar('nodo', n.id, { agregar: e.ctrlKey || e.shiftKey || e.metaKey }); });
    fila.tabIndex = 0;
    fila.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fila.click(); }
      else if (e.key === 'ArrowRight' && tieneHijos && !abierto) { Z.expandidos.add(n.id); renderPiezas(); }
      else if (e.key === 'ArrowLeft' && abierto) { Z.expandidos.delete(n.id); renderPiezas(); }
      else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); const filas = [...fila.parentElement.querySelectorAll('.pm-fila')]; const k = filas.indexOf(fila) + (e.key === 'ArrowDown' ? 1 : -1); if (filas[k]) filas[k].focus(); }
    });
    const out = [fila];
    if (abierto) {
      for (const hh of n.hijos) out.push(...filaNodo(hh, nivel + 1));
      if (n.instancias.length > 1 || (n.hijos.length && n.instancias.length === 1 && n.tipo === 'conjunto' && n.qModelo > 1)) n.instancias.forEach(i => out.push(filaInst(i, nivel + 1)));
    }
    return out;
  }
  function filaInst(i, nivel) {
    const Z = PM.piezas, sel = Z.esta('inst', i.id);
    const fila = h('div', { class: 'pm-fila pm-inst' + (sel ? ' sel' : ''), role: 'treeitem', 'aria-level': nivel + 1, 'aria-selected': sel, 'data-inst': i.id, style: { paddingLeft: (20 + nivel * 14) + 'px' }, title: 'Objeto del modelo: ' + (i.model || '') });
    const cb = h('input', { type: 'checkbox', 'aria-label': 'Añadir instancia a la selección' }); cb.checked = sel;
    cb.addEventListener('click', e => { e.stopPropagation(); Z.seleccionar('inst', i.id, { agregar: true }); });
    const oc = Z.estaOculto('inst', i.id);
    fila.append(h('span', { class: 'pm-caret' }), cb, h('span', { class: 'pm-fila-txt' }, h('span', { class: 'pm-nombre', text: 'Instancia ' + i.label.replace(/^.*· /, '') }), h('span', { class: 'pm-modelo', text: i.model || '' })),
      h('button', { type: 'button', class: 'pm-ojo', title: oc ? 'Mostrar' : 'Ocultar', 'aria-label': oc ? 'Mostrar instancia' : 'Ocultar instancia', html: PM.icono(oc ? 'ojoNo' : 'ojo', 15), onclick: e => { e.stopPropagation(); Z.alternarOculto('inst', i.id); renderPiezas(); } }));
    fila.addEventListener('click', e => Z.seleccionar('inst', i.id, { agregar: e.ctrlKey || e.shiftKey || e.metaKey }));
    fila.tabIndex = 0;
    fila.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fila.click(); } else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); const filas = [...fila.parentElement.querySelectorAll('.pm-fila')]; const k = filas.indexOf(fila) + (e.key === 'ArrowDown' ? 1 : -1); if (filas[k]) filas[k].focus(); } });
    return fila;
  }
  function mostrarAvisoSinModelo(n) { PM.aviso(`${PM.piezas.etiquetaNodo(n)}: figura en el plano pero no está modelada de forma independiente`, 3200); }

  function fichaHTML() {
    const Z = PM.piezas, f = Z.ficha();
    if (!f) return h('div', { class: 'pm-ficha vacia' }, h('p', { text: 'Selecciona una pieza en el modelo o en la lista. Ctrl + clic (o la casilla) añade varias.' }));
    if (f.multiple) return h('div', { class: 'pm-ficha' }, h('b', { class: 'pm-ficha-tit', text: `${f.n} elementos seleccionados` }), h('span', { class: 'pm-sutil', text: `${f.partes} piezas del modelo resaltadas` }), h('ul', { class: 'pm-ficha-lista' }, ...f.items.map(x => h('li', null, h('b', { text: x.titulo }), ' ', h('span', { class: 'pm-sutil', text: x.sub })))));
    const fila = (k, v) => v ? h('div', { class: 'pm-dato' }, h('span', { text: k }), h('b', { text: v })) : null;
    const c = f.cant;
    const cantTxt = f.tipo === 'conjunto' ? `plano (M-0002): ${c.plano ?? '—'} · modelo: ${c.modelo}` + (c.plano1 != null ? ` · M-0001: ${c.plano1}` : '') : (c.plano != null ? `plano: ${c.plano} por conjunto${c.total != null ? ` (${c.total} en total)` : ''} · modelo: ${c.modelo}` : `modelo: ${c.modelo}`);
    return h('div', { class: 'pm-ficha' },
      h('div', { class: 'pm-ficha-cab' }, h('span', { class: 'pm-codigo grande', text: f.codigo }), h('b', { class: 'pm-ficha-tit', text: f.nombre })),
      fila('Conjunto', f.conjunto), fila('Instancia', f.instancia), fila('Cantidad', cantTxt), fila('Plano', f.hoja), fila('Objeto del modelo', f.modelo),
      f.desc ? h('p', { class: 'pm-sutil', text: f.desc }) : null,
      f.criterio ? h('p', { class: 'pm-sutil', text: f.criterio + '.' }) : null,
      f.nota ? h('p', { class: 'pm-nota', text: f.nota }) : null,
      f.oculta ? h('p', { class: 'pm-aviso', text: 'Esta selección está oculta (sigue en su sitio).' }) : null,
      (() => { const id = PM.plano.nodoSeleccionado(), v = id ? PM.plano.vinculoDe(id) : null;
        return h('div', { class: 'pm-fila2' },
          h('button', { type: 'button', class: 'pm-btn pm-primario', 'data-pm-accion': 'verEnPlanoPanel', disabled: !v, title: v ? 'Abrir el plano en la llamada de esta pieza' : 'Sin referencia en el plano', onclick: () => PM.plano.verNodo(id) }, 'Ver en plano'),
          v && !v.propio ? h('span', { class: 'pm-sutil', text: `Sin número propio: se muestra el conjunto ${v.v.codigo}` }) : h('span', { class: 'pm-sutil', text: v ? `${v.v.sitios.length} ubicaciones en el plano` : '' })); })());
  }
  function renderPiezas() {
    const p = paneles.piezas, Z = PM.piezas; if (!p) return;
    if (!Z.listo) { poner(p, h('p', { class: 'pm-nota', text: 'Preparando el catálogo de piezas…' })); return; }
    const scrollPrev = p.el.querySelector('.pm-arbol') ? p.el.querySelector('.pm-arbol').scrollTop : 0;
    const enfocado = document.activeElement && document.activeElement.id === 'pm-buscar';
    const filaFoco = document.activeElement && document.activeElement.closest && document.activeElement.closest('.pm-fila');
    const claveFoco = filaFoco ? (filaFoco.dataset.nodo ? '[data-nodo="' + filaFoco.dataset.nodo + '"]' : '[data-inst="' + filaFoco.dataset.inst + '"]') : null;
    const input = h('input', { type: 'search', id: 'pm-buscar', class: 'pm-buscar', placeholder: 'Buscar por nombre o código (p. ej. 35B o «tubo conector»)', 'aria-label': 'Buscar pieza por nombre o código', value: consulta, autocomplete: 'off' });
    input.addEventListener('input', () => { consulta = input.value; renderArbol(); PM.emit('busqueda', consulta); });
    const buscador = h('div', { class: 'pm-buscador' }, h('span', { class: 'pm-lupa', html: PM.icono('buscar', 15) }), input);
    const barra = h('div', { class: 'pm-fila4' },
      h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'enfocar', title: 'Acercar la cámara a lo seleccionado', html: PM.icono('enfocar', 14) + ' Enfocar', onclick: () => Z.enfocar() }),
      h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'conjunto', title: 'Ampliar la selección al conjunto completo', onclick: () => Z.ampliarAConjunto() }, 'Conjunto'),
      h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'seleccionarTodas', onclick: () => Z.seleccionarTodo() }, 'Seleccionar todas'),
      h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'limpiar', onclick: () => Z.limpiar() }, 'Limpiar selección'));
    const arbol = h('div', { class: 'pm-arbol', role: 'tree', 'aria-label': 'Conjuntos y piezas del plano' });
    function renderArbol() {
      const hijos = [];
      if (consulta.trim()) {
        const res = Z.buscar(consulta);
        if (!res.length) hijos.push(h('p', { class: 'pm-nota', text: 'Sin resultados. Prueba con el código (p. ej. 35) o parte del nombre.' }));
        for (const n of res) {
          const ruta = Z.rutaNodo(n).slice(0, -1).map(x => x.code || x.name).join(' › ');
          const r = h('button', { type: 'button', class: 'pm-resultado' + (Z.esta('nodo', n.id) ? ' sel' : ''), 'data-nodo': n.id }, h('span', { class: 'pm-codigo', text: n.code || '·' }), h('span', { class: 'pm-nombre', text: n.name }), ruta ? h('span', { class: 'pm-sutil', text: 'en ' + ruta }) : null);
          r.addEventListener('click', e => { if (!n.partes.length) return mostrarAvisoSinModelo(n); Z.seleccionar('nodo', n.id, { agregar: e.ctrlKey || e.shiftKey || e.metaKey }); PM.emit('resultadoElegido', n); });
          hijos.push(r);
        }
      } else for (const n of Z.raices) hijos.push(...filaNodo(n, 0));
      arbol.replaceChildren(...hijos);
    }
    renderArbol();
    const modo = Z.modo();
    const modos = h('div', { class: 'pm-segmentos', role: 'radiogroup', 'aria-label': 'Modo de líneas' },
      ...Object.entries(Z.MODOS).map(([k, t]) => h('button', { type: 'button', role: 'radio', 'aria-checked': modo === k, class: 'pm-seg' + (modo === k ? ' activo' : ''), 'data-pm-modo': k, onclick: () => { Z.ponerModo(k); renderPiezas(); } }, t)));
    const st = PM.st(), desarm = Z.desarmado();
    const desarme = h('div', { class: 'pm-fila4' },
      ...[1, 2, 3].map(nv => h('button', { type: 'button', class: 'pm-btn' + (st.explodeLevel === nv ? ' activo' : ''), title: ['', 'Subensamblajes', 'Piezas principales', 'Todas las piezas y tornillería'][nv], onclick: () => PM.set({ explodeLevel: nv }) }, 'Nivel ' + nv)),
      h('button', { type: 'button', class: 'pm-btn', onclick: () => { const a = PM.interno().armarTodo; a && a(); PM.set({ explodeLevel: 0 }); } }, 'Armar'));
    const sep = h('input', { type: 'range', min: 0.4, max: 2.5, step: 0.1, value: Z.separacion, 'aria-label': 'Separación del desarme', id: 'pm-separacion' });
    sep.addEventListener('input', () => { Z.ponerSeparacion(+sep.value); sepVal.textContent = (+sep.value).toFixed(1) + '×'; });
    const sepVal = h('b', { text: Z.separacion.toFixed(1) + '×' });
    const nOcultas = Z.ocultas.size;
    const etq = h('input', { type: 'checkbox', id: 'pm-etiquetas' }); etq.checked = Z.etiquetas; etq.addEventListener('change', () => { Z.ponerEtiquetas(etq.checked); });
    poner(p, 
      buscador, barra, h('div', { id: 'pm-ficha' }, fichaHTML()), arbol,
      h('section', { class: 'pm-seccion', 'aria-label': 'Líneas del desarme' },
        h('h3', { class: 'pm-h3' }, h('span', { class: 'pm-letra', text: 'B' }), 'Líneas del desarme'),
        modos,
        h('p', { class: 'pm-nota', text: desarm ? (modo === 'selected' && !Z.sel.length ? 'Vista limpia: selecciona piezas para ver sus líneas.' : 'Rojas discontinuas: dónde encaja cada pieza (terminan en el punto de unión).') : 'Las líneas aparecen al desarmar. Elige un nivel:' }),
        desarme,
        h('label', { class: 'pm-rango', for: 'pm-separacion' }, h('span', { text: 'Separación' }), sep, sepVal)),
      h('section', { class: 'pm-seccion', 'aria-label': 'Visibilidad de piezas' },
        h('h3', { class: 'pm-h3' }, h('span', { class: 'pm-letra', text: 'A' }), 'Visibilidad de piezas'),
        h('div', { class: 'pm-fila2' },
          h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'ocultarSel', disabled: !Z.sel.length, onclick: () => Z.ocultarSeleccion() }, 'Ocultar selección'),
          h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'mostrarPiezas', disabled: !nOcultas, onclick: () => Z.mostrarTodas() }, nOcultas ? `Mostrar todas (${nOcultas} ocultas)` : 'Mostrar todas')),
        h('p', { class: 'pm-nota pm-sutil', text: 'Ocultar no desarma: la pieza sigue en su sitio y el mecanismo funciona igual.' })),
      h('section', { class: 'pm-seccion', 'aria-label': 'Etiquetas' },
        h('h3', { class: 'pm-h3' }, h('span', { class: 'pm-letra', text: 'C' }), 'Etiquetas con nombres'),
        h('label', { class: 'pm-interruptor', for: 'pm-etiquetas' }, etq, h('span', { class: 'pm-sw', 'aria-hidden': 'true' }), h('span', { text: 'Mostrar etiquetas de la selección' }))));
    const nuevo = p.el.querySelector('.pm-arbol'); if (nuevo) nuevo.scrollTop = scrollPrev;
    if (enfocado) { const i2 = p.el.querySelector('#pm-buscar'); i2.focus(); i2.setSelectionRange(i2.value.length, i2.value.length); }
    else if (claveFoco) { const f2 = p.el.querySelector('.pm-fila' + claveFoco); if (f2) f2.focus({ preventScroll: true }); }
  }
  U.buscar = q => { consulta = q || ''; if (U.abierto === 'piezas') renderPiezas(); };
  U.mostrarFilaSeleccionada = function () {
    const p = paneles.piezas; if (!p) return;
    const fila = p.el.querySelector('.pm-fila.sel'); if (fila) fila.scrollIntoView({ block: 'center' });
    return fila;
  };


  // ------------------------------------------------------------------ panel AYUDA
  const GLOSARIO = [
    ['Dos modos', 'Al abrir se ve el pasamanos (modo técnico). «Ver esclusas completas» abre la vista del conjunto con los barcos; «Volver al pasamanos» regresa al mecanismo.'],
    ['Bajar / subir pasamanos', 'Bajar: se enciende la luz roja de aviso, se guarda la escalera sobre la hoja y baja el pasamanos, en ese orden. Subir (con las compuertas cerradas): sube el pasamanos, se despliega la escalera y se apaga la luz.'],
    ['Pausar', 'Detiene el movimiento donde esté; «Continuar» lo reanuda.'],
    ['Vistas', 'Cámaras predefinidas del mecanismo (cilindro, biela, telescopio, frontal, lateral…), inspección orbital y cámara libre.'],
    ['Piezas', 'Busca por nombre o código del plano, selecciona piezas y consulta su ficha. Clic sobre una pieza del modelo también la selecciona.'],
    ['Ver en plano', 'Abre el plano 5184-0002 dentro de la aplicación, en la hoja de la pieza, centrado en su llamada (globo y línea guía), su vista de detalle o su fila de la lista de partes.'],
    ['Desarmar / Armar', 'Separa el mecanismo principal (niveles 1 a 3) y lo vuelve a armar en su posición exacta. Las demás hojas no se desarman.'],
    ['Controles técnicos', 'Los controles originales: extender, retraer, parar, automático, velocidad, modos de trabajo, desarmado por niveles y visualización.'],
    ['Líneas rojas discontinuas', 'Unen cada pieza desplazada con el punto donde encaja. Elige cuáles ver en «Piezas».'],
    ['Elegir barco', 'Portacontenedores: espera en el extremo superior (noroeste, lado del puente) y baja por la vía este. Crucero: espera en el extremo inferior (sureste, hacia Miraflores) y sube por la vía oeste.'],
    ['Un tránsito a la vez', 'En este simulador solo hay un tránsito activo: el otro barco espera fuera hasta que termine. Es una regla del simulador, no una norma de operación del Canal.'],
    ['Reiniciar', 'Vuelve a colocar los dos barcos en sus zonas de espera y las esclusas en reposo.'],
    ['Avanzado', 'Mando manual de cada conjunto de compuertas (aviso, escalera, pasamanos, apertura), del agua y del barco. Los bloqueos de seguridad se aplican igual.'],
    ['Bloqueo de las compuertas', 'Las hojas no se mueven si la escalera o el pasamanos no están recogidos y quietos, ni abren con desnivel (tolerancia 5 cm).'],
  ];
  function renderAyuda() {
    const p = paneles.ayuda; if (!p) return;
    const TU = PM.tutorial; const mod = PM.modalidad();
    const modalidad = h('div', { class: 'pm-segmentos', role: 'radiogroup', 'aria-label': 'Modalidad de la ayuda' },
      h('button', { type: 'button', role: 'radio', 'aria-checked': mod === 'pc', class: 'pm-seg' + (mod === 'pc' ? ' activo' : ''), onclick: () => { PM.prefs.set('modalidad', 'pc'); renderAyuda(); } }, 'PC (ratón y teclado)'),
      h('button', { type: 'button', role: 'radio', 'aria-checked': mod === 'vr', class: 'pm-seg' + (mod === 'vr' ? ' activo' : ''), onclick: () => { PM.prefs.set('modalidad', 'vr'); renderAyuda(); } }, 'Gafas Meta Quest'));
    const modulos = h('div', { class: 'pm-modulos' }, ...TU.MODULOS.map(m => h('div', { class: 'pm-modulo' }, h('span', { class: 'pm-letra', text: m.id }), h('div', null, h('b', { text: m.titulo }), h('span', { class: 'pm-sutil', text: `${m.pasos.length} pasos · ${m.resumen}` })), h('button', { type: 'button', class: 'pm-btn', 'data-pm-modulo': m.id, onclick: () => TU.iniciar({ modulos: [m.id] }) }, TU.completados().includes(m.id) ? 'Repetir' : 'Empezar'))));
    const guia = mod === 'vr' ? TU.GUIA_VR : TU.GUIA_PC;
    const noMostrar = h('input', { type: 'checkbox', id: 'pm-nomostrar' }); noMostrar.checked = !!PM.prefs.get('noMostrarInicio', false);
    noMostrar.addEventListener('change', () => PM.prefs.set('noMostrarInicio', noMostrar.checked));
    const ref = h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'referencias', onclick: () => { const b = [...document.querySelectorAll('button')].find(x => /Referencias|Fotos y videos/.test(x.textContent)); if (b) b.click(); else PM.aviso('Las fotos y videos de referencia están en el recorrido (modo esclusas)', 3000); } }, 'Fotos y videos de referencia');
    poner(p,
      h('div', { class: 'pm-fila2' },
        h('button', { type: 'button', class: 'pm-btn pm-primario', 'data-pm-accion': 'tutorialCompleto', onclick: () => TU.iniciar({}) }, 'Iniciar tutorial completo'),
        h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'vistaInicial', onclick: () => PM.restablecerVista() }, 'Volver a la vista inicial')),
      h('h3', { class: 'pm-h3', text: 'Tutorial por módulos' }), modalidad, modulos,
      h('button', { type: 'button', class: 'pm-enlace', onclick: () => { TU.reiniciarProgreso(); renderAyuda(); } }, 'Reiniciar el progreso del tutorial'),
      h('h3', { class: 'pm-h3', text: mod === 'vr' ? 'Guía rápida · gafas' : 'Guía rápida · PC' }),
      h('dl', { class: 'pm-guia' }, ...guia.flatMap(([k, v]) => [h('dt', { text: k }), h('dd', { text: v })])),
      h('h3', { class: 'pm-h3', text: '¿Qué hace cada botón?' }),
      h('dl', { class: 'pm-guia' }, ...GLOSARIO.flatMap(([k, v]) => [h('dt', { text: k }), h('dd', { text: v })])),
      h('div', { class: 'pm-fila2' }, ref, h('button', { type: 'button', class: 'pm-btn', 'data-pm-accion': 'planoAyuda', onclick: () => PM.plano.verHoja(2) }, 'Abrir el plano completo')),
      h('label', { class: 'pm-interruptor', for: 'pm-nomostrar' }, noMostrar, h('span', { class: 'pm-sw', 'aria-hidden': 'true' }), h('span', { text: 'No mostrar la invitación al tutorial al iniciar' })),
      h('p', { class: 'pm-nota pm-sutil', text: `Simulador ${PM.version} · uso interno ACP · funciona sin conexión.` }));
  }

  // ------------------------------------------------------------------ integración
  function ajustarCabecera() {
    const version = document.querySelector('.delivery-brand div span'); const txt = 'Pedro Miguel · ' + PM.version;
    if (version && version.textContent !== txt) version.textContent = txt;
    const marca = document.querySelector('.topbar .brand b'); if (marca && marca.textContent !== 'Pasamanos · Pedro Miguel') marca.textContent = 'Pasamanos · Pedro Miguel';
    const sub = document.querySelector('.topbar .brand span'); const t2 = 'Mecanismo MG 57 · modelo original de Inventor · ' + PM.version; if (sub && sub.textContent !== t2) sub.textContent = t2;
  }
  PM.on('listo', () => {
    crearPanel('piezas', 'Piezas y líneas', 'Plano 5184-0002 · pasamanos con contrapeso');
    crearPanel('ayuda', 'Ayuda', 'Tutorial y guía de controles');
    crearPanel('entorno', 'Entorno', 'Esclusas de Pedro Miguel');
    crearPanel('avanzado', 'Avanzado', 'Mando manual de las esclusas');
    crearBarras(); crearBrujula();
    const obs = new MutationObserver(() => ajustarCabecera());
    obs.observe(document.getElementById('root'), { childList: true, subtree: true });
    ajustarCabecera(); actualizarBarras(true);
  });
  ['seleccion', 'visibilidad', 'modoLineas', 'etiquetas', 'piezasListas', 'desarme'].forEach(ev => PM.on(ev, () => { if (U.abierto === 'piezas') renderPiezas(); actualizarBarras(); }));
  ['entorno', 'entornoListo'].forEach(ev => PM.on(ev, () => { if (U.abierto === 'entorno') renderEntorno(); }));
  ['operacion', 'operacionLista'].forEach(ev => PM.on(ev, () => { if (U.abierto === 'avanzado') renderAvanzado(); actualizarBarras(); }));
  PM.on('modo', m => { seguir = null; document.body.classList.remove('pm-a-pie'); if (m === 'pasamanos' && (U.abierto === 'avanzado' || U.abierto === 'entorno')) U.cerrarPanel(); actualizarBarras(true); });
  PM.on('plano', () => actualizarBarras(true));
  let tUI = 0, explPrev = -1;
  PM.alTick(dt => {
    seguirBarco(dt);
    tUI -= dt; if (tUI > 0) return; tUI = 0.25;
    const st = PM.st();
    if (st.explodeLevel !== explPrev) { explPrev = st.explodeLevel; if (U.abierto === 'piezas') renderPiezas(); }
    if (U.abierto === 'avanzado') renderAvanzado();
    actualizarBarras(); actualizarBrujula();
  });
})();
