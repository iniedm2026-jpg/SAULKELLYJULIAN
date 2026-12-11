/* Dos experiencias dentro de la misma aplicación:
   - «pasamanos» (inicio): el mecanismo principal MG 57 con su CAD completo, cámara de inspección encuadrada sobre él,
     sin barcos, locomotoras ni paisaje lejano; controles del pasamanos.
   - «esclusas»: vista del conjunto de Pedro Miguel con los dos barcos en espera, Miraflores y el Puente Centenario
     como referencias, y controles sencillos de tránsito.
   Al cambiar de modo se cierran los paneles del otro, se recoloca la cámara y la operación queda en un estado
   coherente (ver entrarPasamanos / entrarEsclusas). */
(function () {
  'use strict';
  const PM = window.PM;
  const M = (PM.modo = { actual: null, cambiando: false });

  // Encuadre inicial del mecanismo: vista oblicua desde aguas arriba que muestra la hoja MG 57 entera con el pasamanos,
  // los brazos, las bielas, los contrapesos, el cilindro y la escalera. Coordenadas en el marco de la hoja
  // (w a lo largo de la hoja desde la bisagra, s normal hacia aguas arriba, y altura).
  const ENCUADRE = { pos: [24.5, 7.4, 3.4], obj: [10.8, 0, -0.1] };
  function puntoHoja(w, s, y) {
    const c = PM.disp.calcular(), h = c.hojas.find(x => x.id === 'MG57');
    return [h.xh + h.u.x * w + h.n.x * s, y, h.zh + h.u.z * w + h.n.z * s];
  }
  M.camaraMecanismo = function (dur = 1.2) {
    const S = PM.sim(), T = PM.T(); if (!S || !T) return;
    const [w, s, y] = ENCUADRE.pos, [w2, s2, y2] = ENCUADRE.obj;
    const p = new T.Vector3(...puntoHoja(w, s, y)).applyMatrix4(S.lock.frame);
    const t = new T.Vector3(...puntoHoja(w2, s2, y2)).applyMatrix4(S.lock.frame);
    PM.run('viewTo', p, t, dur);
  };

  // hojas visibles en el modo pasamanos: solo el conjunto superior de la vía oeste (MG 57 con su CAD y MG 56, su gemela);
  // las demás compuertas, con sus pasamanos y cilindros, solo se ven en «Ver esclusas completas»
  const enFoco = h => h.via === 'O' && h.conjunto === 'G2';

  function armarSiHaceFalta() {
    const st = PM.st(), m = PM.sim().machine;
    if ((st.explodeLevel || 0) > 0 || (st.removedCount || 0) > 0 || (m && m.exploded)) {
      const a = PM.interno().armarTodo; a && a(); PM.set({ explodeLevel: 0 });
      return true;
    }
    return false;
  }
  function operacionEnReposo() {
    const O = PM.op; if (!O || !O.listo) return true;
    if (O.transitoActivo && O.transitoActivo()) return false;
    for (const via of ['O', 'E']) {
      const B = O.barcos[via]; if (B.estado !== 'espera' || Math.abs(B.x - O.xEspera(B)) > 1) return false;
      for (const g of ['G2', 'G4']) { const k = O.conj(via, g); if (!O.cerrada(k)) return false; }
    }
    return true;
  }

  M.entrarPasamanos = function ({ inicial = false, duracion = 1.2 } = {}) {
    if (!PM.listo()) return false;
    M.cambiando = true;
    try {
      PM.plano && PM.plano.cerrar();
      PM.ui && PM.ui.cerrarPanel && PM.ui.cerrarPanel();
      if (document.pointerLockElement) document.exitPointerLock();
      const O = PM.op;
      let aviso = '';
      if (O && O.listo) {
        if (O.pausado && !O._pausaDesarme) O.cmd.reanudar();
        if (!operacionEnReposo()) { O.cmd.reiniciar(); aviso = 'Se detuvo el tránsito y las esclusas volvieron al estado inicial.'; }
        O.cmd.seleccionarVia('O');
      }
      PM.set({ mainMenu: false });
      if (PM.replicas) PM.replicas.filtro = enFoco;
      if (PM.entorno) PM.entorno.ponerFoco(true);
      if (!PM.enVR() && !PM.herramientas() && window.__pmUI) window.__pmUI.abrir();
      M.actual = 'pasamanos';
      document.body.classList.add('pm-modo-pasamanos'); document.body.classList.remove('pm-modo-esclusas');
      if (!PM.enVR()) setTimeout(() => { M.camaraMecanismo(inicial ? 0.01 : duracion); }, inicial ? 60 : 250);
      if (aviso) PM.aviso(aviso, 3600);
      PM.emit('modo', 'pasamanos');
    } finally { M.cambiando = false; }
    return true;
  };

  M.entrarEsclusas = function () {
    if (!PM.listo()) return false;
    M.cambiando = true;
    try {
      PM.plano && PM.plano.cerrar();
      PM.ui && PM.ui.cerrarPanel && PM.ui.cerrarPanel();
      if (document.pointerLockElement) document.exitPointerLock();
      const armado = armarSiHaceFalta();
      if (PM.piezas && PM.piezas.ocultas && PM.piezas.ocultas.size) PM.piezas.mostrarTodas();
      const O = PM.op;
      if (O && O.listo) { O._pausaDesarme = false; if (O.pausado) O.cmd.reanudar(); O.cmd.reiniciar(); O.cmd.seleccionarVia('E'); }
      if (PM.replicas) PM.replicas.filtro = null;
      if (PM.entorno) PM.entorno.ponerFoco(false);
      if (!PM.enVR() && PM.herramientas() && window.__pmUI) window.__pmUI.cerrar();
      PM.set({ mainMenu: false });
      const mt = PM.interno().modoTrabajo; if (mt && PM.st().interactionMode !== 'operacion') mt('operacion');
      M.actual = 'esclusas';
      document.body.classList.add('pm-modo-esclusas'); document.body.classList.remove('pm-modo-pasamanos');
      if (!PM.enVR()) setTimeout(() => { PM.irA('esclusas', 0.01); }, 120);
      PM.aviso((armado ? 'El mecanismo se volvió a armar. ' : '') + 'Barcos en espera: el portacontenedores en el extremo superior (vía este) y el crucero en el extremo inferior (vía oeste).', 4200);
      PM.emit('modo', 'esclusas');
    } finally { M.cambiando = false; }
    return true;
  };
  M.alternar = () => (M.actual === 'esclusas' ? M.entrarPasamanos() : M.entrarEsclusas());

  // Inicio: en cuanto la escena está lista, la aplicación abre directamente el modo pasamanos (sin menú inicial).
  let iniciado = false;
  PM.alTick(() => {
    if (iniciado || !PM.op || !PM.op.listo || !PM.entorno || !PM.entorno.listo || !PM.compuertas || !PM.compuertas.listo || !PM.crucero || !PM.crucero.listo) return;
    iniciado = true;
    if (PM.enVR()) { M.actual = 'pasamanos'; if (PM.entorno) PM.entorno.ponerFoco(true); if (PM.replicas) PM.replicas.filtro = enFoco; document.body.classList.add('pm-modo-pasamanos'); PM.emit('modo', 'pasamanos'); return; }
    M.entrarPasamanos({ inicial: true });
    PM.emit('inicioListo');
  });
  // Si la aplicación cierra las herramientas por su cuenta en el modo pasamanos (p. ej. con su propio botón),
  // se vuelven a abrir: el modo pasamanos siempre trabaja con el mecanismo completo.
  let tVig = 0;
  PM.alTick(dt => {
    tVig -= dt; if (tVig > 0 || M.cambiando) return; tVig = 0.5;
    if (M.actual === 'pasamanos' && !PM.enVR() && !PM.herramientas() && window.__pmUI && !(PM.tutorial && PM.tutorial.activo && PM.tutorial.permiteRecorrido)) window.__pmUI.abrir();
  });
})();
