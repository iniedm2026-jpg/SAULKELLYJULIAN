/* Operación de las esclusas de Pedro Miguel: estado central, enclavamientos y secuencia guiada.
   Todo lo que se ve (hojas, escaleras, pasamanos, luces, agua, crucero, locomotoras, paneles) lee este estado; nada se
   anima por su cuenta. Reglas principales:
   - Antes de retirar un paso peatonal se enciende la luz de aviso y el paso queda cerrado al recorrido.
   - Las escaleras se recogen antes de bajar los pasamanos; al habilitar el paso se hace al revés.
   - Ninguna hoja se mueve (ni abre ni cierra) si su escalera o su pasamanos no están completamente recogidos y quietos.
   - Una compuerta solo abre con los niveles de ambos lados iguales (tolerancia 5 cm).
   - Llenar o vaciar la cámara exige la compuerta del otro extremo cerrada; el crucero no cruza compuertas cerradas.
   El tiempo de la simulación puede acelerarse (multiplicador) para el llenado, el vaciado, el giro de las hojas y el
   tránsito; el aviso, las escaleras y los pasamanos se muestran a velocidad real. */
(function () {
  'use strict';
  const PM = window.PM;
  const O = (PM.op = { listo: false, pausado: false, mult: 10, t: 0, auto: null, etapaTxt: '', motivo: '' });
  const NUDO = 0.514444;                         // m/s
  const T_HOJA = 120;                            // s (simulación) para abrir o cerrar un conjunto
  const T_ESCALERA = 9;                          // s reales
  const T_PASAMANOS = 12;                        // s reales (pasamanos simplificados; el detallado usa su propio cilindro)
  const T_AVISO = 5;                             // s reales de aviso antes de empezar la retirada
  const T_NIVEL = 480;                           // s (simulación) para un cambio de nivel completo de 9,4 m
  O.CONST = { NUDO, T_HOJA, T_ESCALERA, T_PASAMANOS, T_AVISO, T_NIVEL };
  const GS = ['G1', 'G2', 'G3', 'G4', 'G5', 'G6'];
  O.GS = GS;
  const zonaArriba = g => GS.indexOf(g);         // índice de la zona aguas arriba del conjunto g (zona 0 = corte)
  const zonaAbajo = g => GS.indexOf(g) + 1;

  // ------------------------------------------------------------------ construcción del estado
  function crear() {
    const c = PM.disp.calcular(); if (!c) return false;
    const P = PM.disp.P;
    O.c = c; O.P = P;
    O.vias = {};
    for (const via of ['O', 'E']) {
      const conj = {};
      for (const g of GS) {
        const hojas = c.hojas.filter(h => h.via === via && h.conjunto === g);
        conj[g] = { via, g, id: via + g, nombre: PM.disp.NOMBRES[g], etiqueta: hojas.map(h => 'MG ' + h.num).join(' / '), hojas,
          a: 0, objetivo: 0, mov: 0,                   // apertura 0 = cerrada, 1 = abierta (alojada en los nichos)
          luz: false, luzT: 0,                           // aviso encendido y tiempo encendido (s reales)
          esc: 1, escObj: 1,                             // escaleras: 1 desplegadas (apoyadas en la hoja), 0 abatidas y guardadas sobre la hoja
          pas: 1, pasObj: 1,                             // pasamanos: 1 arriba, 0 abajo
          tarea: null, detallado: via === 'O' && g === 'G2' };
      }
      O.vias[via] = { id: via, conj, zonas: [0, 0, 0, 0, 0, 0, 0], valv: 'cerradas' };
    }
    // Escenario del simulador (ver CAMBIOS): el portacontenedores espera en el extremo superior (noroeste, lado del
    // Puente Centenario) asignado a la vía este y baja; el crucero espera en el extremo inferior (sureste, hacia el lago
    // Miraflores) asignado a la vía oeste y sube. Solo hay un tránsito activo a la vez.
    O.viaActiva = 'E';
    O.barcos = {
      E: { id: 'portacontenedores', via: 'E', nombre: 'Portacontenedores', sentido: 'descenso', x: 0, v: 0, kn: 2.5, dir: -1, objetivo: null, estado: 'espera', visible: true },
      O: { id: 'crucero', via: 'O', nombre: 'Crucero', sentido: 'ascenso', x: 0, v: 0, kn: 2.5, dir: 1, objetivo: null, estado: 'espera', visible: true },
    };
    O.barcoPorId = id => Object.values(O.barcos).find(b => b.id === id || b.via === id);
    Object.defineProperty(O, 'barco', { get: () => O.barcos[O.viaActiva] });
    estadoInicial();
    O.listo = true;
    PM.emit('operacionLista');
    return true;
  }

  // Zonas de espera, fuera de las cámaras, de los muros guía y del barrido de las compuertas (proa a 20 m del morro).
  O.Lb = 285;
  O.xEspera = function (B) { const P = O.P; return B.dir < 0 ? P.xMuroFin + 100 + O.Lb / 2 : P.xMuroIni - 120 - O.Lb / 2; };
  O.xSalidaBarco = function (B) { const P = O.P; return B.dir < 0 ? P.xMuroIni - 530 - O.Lb / 2 : P.xMuroFin + 450 + O.Lb / 2; };
  // Estado inicial coherente: compuertas operativas cerradas con sus pasos habilitados, las de guardia y la intermedia
  // abiertas (alojadas) y cada cámara al nivel del extremo por el que llega su barco; los dos barcos en espera.
  function estadoInicial() {
    const P = O.P, U = P.nivelSuperior, L = P.nivelInferior;
    for (const via of ['O', 'E']) {
      const V = O.vias[via], B = O.barcos[via];
      const camaraArriba = B.dir < 0;
      V.zonas = [U, U, camaraArriba ? U : L, camaraArriba ? U : L, L, L, L];
      V.valv = 'cerradas';
      for (const g of GS) {
        const k = V.conj[g];
        const operativa = g === 'G2' || g === 'G4';
        const abierta = !operativa;
        Object.assign(k, { a: abierta ? 1 : 0, objetivo: abierta ? 1 : 0, mov: 0, luz: abierta, luzT: abierta ? 99 : 0, esc: abierta ? 0 : 1, escObj: abierta ? 0 : 1, pas: abierta ? 0 : 1, pasObj: abierta ? 0 : 1, tarea: null });
      }
      Object.assign(B, { x: O.xEspera(B), v: 0, objetivo: null, estado: 'espera', bloqueado: false, terminado: false, visible: true });
    }
    const mot = window.__sim && window.__sim.motion;
    if (mot) { O._priv = true; try { window.__sim.cmd.stop(); mot.e = 1; } finally { O._priv = false; } }
    O.dir = O.barco.sentido;
    O.t = 0; O.auto = null; O.pausado = !!O._pausaDesarme; O.motivo = '';
    PM.emit('operacion', 'inicial');
  }

  // ------------------------------------------------------------------ consultas
  const conj = (via, g) => O.vias[via].conj[g];
  O.conj = conj;
  O.pasMain = () => { const m = window.__sim && window.__sim.motion; return m ? m.e : 1; };
  function pasActual(k) { return k.detallado ? O.pasMain() : k.pas; }
  function pasMoviendo(k) { if (k.detallado) { const m = window.__sim.motion; return !!(m && m.dir !== 0 && !m.paused); } return Math.abs(k.pas - k.pasObj) > 1e-6; }
  const escMoviendo = k => Math.abs(k.esc - k.escObj) > 1e-6;
  const cerrada = k => k.a <= 1e-4 && k.mov === 0;
  const recogido = k => k.esc <= 1e-4 && !escMoviendo(k) && pasActual(k) <= 1e-3 && !pasMoviendo(k);
  const desplegado = k => k.esc >= 1 - 1e-4 && !escMoviendo(k) && pasActual(k) >= 1 - 1e-3 && !pasMoviendo(k);
  O.recogido = recogido; O.desplegado = desplegado; O.cerrada = cerrada;
  O.estadoPaso = function (k) {
    if (!k.luz && desplegado(k) && cerrada(k)) return { id: 'habilitado', txt: 'Paso peatonal habilitado' };
    if (k.tarea && k.tarea.tipo === 'retirar') return { id: 'retirando', txt: k.tarea.fase === 'aviso' ? 'Aviso de retirada' : k.tarea.fase === 'escaleras' ? 'Recogiendo escaleras' : 'Bajando pasamanos' };
    if (k.tarea && k.tarea.tipo === 'habilitar') return { id: 'habilitando', txt: k.tarea.fase === 'pasamanos' ? 'Subiendo pasamanos' : k.tarea.fase === 'escaleras' ? 'Desplegando escaleras' : 'Comprobando' };
    if (escMoviendo(k)) return { id: 'mov', txt: k.escObj < k.esc ? 'Recogiendo escaleras' : 'Desplegando escaleras' };
    if (pasMoviendo(k)) return { id: 'mov', txt: pasActual(k) > (k.detallado ? 0.5 : k.pasObj) ? 'Bajando pasamanos' : 'Subiendo pasamanos' };
    if (recogido(k)) return { id: 'recogido', txt: 'Paso retirado (luz roja)' };
    return { id: 'cerrado', txt: k.luz ? 'Paso cerrado (luz roja)' : 'Paso sin habilitar' };
  };
  O.pasoHabilitado = k => O.estadoPaso(k).id === 'habilitado';
  O.nivel = (via, z) => O.vias[via].zonas[z];
  O.difNivel = function (via, g) { const V = O.vias[via]; return V.zonas[zonaArriba(g)] - V.zonas[zonaAbajo(g)]; };
  // zona en la que está una coordenada x de la vía (según las líneas de compuertas)
  O.zonaEn = function (via, x) {
    const xs = O.c.xs; let z = 0;
    for (const g of GS) if (x < xs[g] + O.c.vertice * 0.5) z = zonaAbajo(g);
    return z;
  };
  O.nivelEn = (via, x) => O.vias[via].zonas[O.zonaEn(via, x)];

  // persona sobre el paso detallado (MG 56/57): no se retira con alguien encima
  O.personaEnPaso = function (via = 'O', g = 'G2') {
    const S = window.__sim, T = S && S.THREE; if (!S || !S.player || !T) return false;
    const st = S.getState(); if (!['first', 'third'].includes(st.cameraMode) || st.mainMenu) return false;
    const p = S.player.pos.clone().applyMatrix4(S.lock.frame.clone().invert());
    const c = O.c, x0 = c.xs[g], zc = c.vias[via].centro; return p.x > x0 - 3 && p.x < x0 + c.vertice + 3 && Math.abs(p.z - zc) < c.hw + 0.9 && p.y < c.top - 0.25;
  };

  // ------------------------------------------------------------------ enclavamientos
  const no = motivo => ({ ok: false, motivo });
  const si = { ok: true };
  O.puede = function (accion, via, g, arg) {
    if (!O.listo) return no('La simulación todavía se está preparando');
    const k = g ? conj(via, g) : null, V = O.vias[via];
    switch (accion) {
      case 'avisoOff':
        if (!cerrada(k)) return no('Las hojas no están cerradas: el paso no puede habilitarse');
        if (!desplegado(k)) return no('Primero despliegue el pasamanos y la escalera');
        return si;
      case 'escRecoger':
        if (escMoviendo(k) && k.escObj === 0) return si;
        if (!k.luz) return no('Primero active el aviso luminoso de retirada del paso');
        if (k.luzT < T_AVISO) return no(`Aviso activo: espere ${Math.ceil(T_AVISO - k.luzT)} s antes de retirar el paso`);
        if (O.personaEnPaso(via, g)) return no('Hay una persona sobre el paso: espere a que salga');
        if (k.mov !== 0) return no('Las hojas se están moviendo');
        return si;
      case 'escDesplegar':
        if (!cerrada(k)) return no('Las hojas deben estar cerradas y detenidas para apoyar la escalera');
        if (pasActual(k) < 1 - 1e-3 || pasMoviendo(k)) return no('Primero suba el pasamanos');
        return si;
      case 'pasBajar':
        if (!k.luz) return no('Primero active el aviso luminoso de retirada del paso');
        if (k.esc > 1e-4 || escMoviendo(k)) return no(escMoviendo(k) ? 'Espere a que la escalera termine de recogerse' : 'Primero recoja la escalera');
        if (O.personaEnPaso(via, g)) return no('Hay una persona sobre el paso: espere a que salga');
        return si;
      case 'pasSubir':
        if (!cerrada(k)) return no('Las hojas deben estar cerradas y detenidas para subir el pasamanos');
        if (escMoviendo(k)) return no('Espere a que la escalera termine su movimiento');
        if (!k.luz) return no('El paso debe estar cerrado (luz de aviso encendida) mientras se despliega');
        return si;
      case 'abrir': case 'cerrar': {
        if (escMoviendo(k)) return no('Espere a que la escalera termine de recogerse');
        if (k.esc > 1e-4) return no('Primero recoja la escalera');
        if (pasMoviendo(k)) return no('Espere a que el pasamanos termine de bajar');
        if (pasActual(k) > 1e-3) return no('El pasamanos no está completamente abajo: las compuertas no pueden moverse');
        if (!k.luz) return no('El paso peatonal debe estar cerrado (luz de aviso encendida)');
        if (accion === 'abrir') {
          const d = O.difNivel(via, g);
          if (Math.abs(d) > O.P.tolNivel) return no(`Diferencia de nivel de ${PM.fmt(Math.abs(d), 2)} m: ecualice el agua antes de abrir`);
        }
        if (O.barcoEnBarrido(via, g)) return no('El buque está en el recorrido de las hojas');
        return si;
      }
      case 'llenar': case 'vaciar': {
        if (V.conj.G3.a > 1e-4 && V.conj.G3.a < 1 - 1e-4) return no('Espere a que la compuerta intermedia termine su movimiento');
        if (V.conj.G3.a <= 1e-4 && V.conj.G3.mov === 0) return no('Abra la compuerta intermedia: la cámara se llena y vacía como un solo recinto');
        const otra = accion === 'llenar' ? V.conj.G4 : V.conj.G2;
        if (!cerrada(otra)) return no(accion === 'llenar' ? 'Para llenar, las compuertas inferiores deben estar cerradas' : 'Para vaciar, las compuertas superiores deben estar cerradas');
        const misma = accion === 'llenar' ? V.conj.G2 : V.conj.G4;
        if (misma.mov !== 0) return no('Hay compuertas en movimiento');
        const obj = accion === 'llenar' ? V.zonas[1] : V.zonas[4];
        if (Math.abs(V.zonas[2] - obj) <= O.P.tolNivel * 0.2) return no(accion === 'llenar' ? 'La cámara ya está al nivel de aguas arriba' : 'La cámara ya está al nivel de aguas abajo');
        return si;
      }
      default: return si;
    }
  };

  // ------------------------------------------------------------------ barrido de las hojas frente al casco del crucero (planta)
  O.semiManga = function (xl) {                                   // xl: coordenada a lo largo del barco (+ hacia la proa)
    const L2 = O.Lb / 2, h = 16.1, t = L2 - xl;                   // distancia a la roda
    if (xl > L2 || xl < -L2) return -1;
    if (t < 62) return h * Math.sqrt(Math.max(0, 1 - Math.pow(1 - t / 62, 2)));
    if (L2 + xl < 2) return h - 2 + Math.sqrt(Math.max(0, 4 - Math.pow(2 - (L2 + xl), 2)));
    return h;
  };
  O.barcoEnBarrido = function (via, g, margen = 0.6) {
    if (O.barcos[via] && O.barcos[via].estado === 'espera') return false;
    const B = O.barcos[via]; if (!B || !B.visible) return false;
    const zc = O.c.vias[via].centro;
    for (const h of O.c.hojas.filter(x => x.via === via && x.conjunto === g)) {
      for (let k = 0; k <= 12; k++) {
        const a = h.phi * k / 12, ca = Math.cos(a), sa = Math.sin(a);
        for (let w = 0; w <= O.c.L + 0.01; w += 1) for (const sv of [O.c.sMin, O.c.sMax]) {
          const px = h.u.x * w + h.n.x * sv, pz = h.u.z * w + h.n.z * sv;
          const x = h.xh + px * ca + pz * sa, z = h.zh - px * sa + pz * ca;
          const xl = (x - B.x) * B.dir, sm = O.semiManga(xl);
          if (sm >= 0 && Math.abs(z - zc) < sm + margen) return true;
        }
      }
    }
    return false;
  };

  // ------------------------------------------------------------------ órdenes
  function aviso(r) { O.motivo = r.ok ? '' : r.motivo; if (!r.ok) PM.aviso(r.motivo, 3200); PM.emit('operacion', 'orden'); return r; }
  function manual() { if (O.auto && !O._enAuto) { O.auto = null; PM.aviso('Mando manual: la secuencia automática se detuvo', 2600); } }
  const cmd = (O.cmd = {});
  cmd.aviso = function (via, g, on) {
    manual(); const k = conj(via, g);
    if (on) { if (!k.luz) { k.luz = true; k.luzT = 0; } return aviso(si); }
    const r = O.puede('avisoOff', via, g); if (r.ok) { k.luz = false; k.luzT = 0; } return aviso(r);
  };
  cmd.escaleras = function (via, g, modo) {
    manual(); const k = conj(via, g);
    const r = O.puede(modo === 'recoger' ? 'escRecoger' : 'escDesplegar', via, g);
    if (r.ok) k.escObj = modo === 'recoger' ? 0 : 1;
    return aviso(r);
  };
  cmd.pasamanos = function (via, g, modo) {
    manual(); const k = conj(via, g);
    const r = O.puede(modo === 'bajar' ? 'pasBajar' : 'pasSubir', via, g);
    if (r.ok) {
      if (k.detallado) { O._priv = true; try { modo === 'bajar' ? window.__sim.cmd.retract() : window.__sim.cmd.extend(); } finally { O._priv = false; } }
      else k.pasObj = modo === 'bajar' ? 0 : 1;
    }
    return aviso(r);
  };
  cmd.compuerta = function (via, g, modo) {
    manual(); const k = conj(via, g);
    if (modo === 'detener') { k.objetivo = k.a; k.mov = 0; return aviso(si); }
    const r = O.puede(modo, via, g);
    if (r.ok) { k.objetivo = modo === 'abrir' ? 1 : 0; k.mov = modo === 'abrir' ? 1 : -1; }
    return aviso(r);
  };
  cmd.valvulas = function (via, modo) {
    manual(); const V = O.vias[via];
    if (modo === 'cerrar') { V.valv = 'cerradas'; return aviso(si); }
    const r = O.puede(modo, via); if (r.ok) V.valv = modo === 'llenar' ? 'llenando' : 'vaciando';
    return aviso(r);
  };
  // tareas compuestas de un paso: retirar (aviso → escaleras → pasamanos) y habilitar (pasamanos → escaleras → aviso)
  cmd.retirarPaso = function (via, g) { manual(); const k = conj(via, g); if (recogido(k) && k.luz) return aviso(si); k.tarea = { tipo: 'retirar', fase: 'aviso' }; if (!k.luz) { k.luz = true; k.luzT = 0; } return aviso(si); };
  cmd.habilitarPaso = function (via, g) {
    manual(); const k = conj(via, g);
    if (!cerrada(k)) return aviso(no('Las hojas no están cerradas: el paso no puede habilitarse'));
    k.tarea = { tipo: 'habilitar', fase: 'pasamanos' }; if (!k.luz) { k.luz = true; k.luzT = T_AVISO; } return aviso(si);
  };
  cmd.pausa = function () { if (!O.pausado) { O.pausado = true; const m = window.__sim.motion; if (m && m.dir !== 0 && !m.paused) { O._priv = true; window.__sim.cmd.pause(); O._priv = false; O._pausoMec = true; } PM.emit('operacion', 'pausa'); } };
  cmd.reanudar = function () { if (O.pausado) { O.pausado = false; if (O._pausoMec) { O._priv = true; window.__sim.cmd.continue(); O._priv = false; O._pausoMec = false; } PM.emit('operacion', 'reanudar'); } };
  cmd.alternarPausa = () => (O.pausado ? cmd.reanudar() : cmd.pausa());
  // Reiniciar recoloca la escena: barcos en sus zonas de espera y esclusas en reposo (la interfaz lo comunica).
  cmd.reiniciar = function () { estadoInicial(); };
  cmd.multiplicador = function (m) { O.mult = PM.clamp(+m || 1, 1, 60); PM.emit('operacion', 'mult'); };
  cmd.seleccionarVia = function(via) {
    if (!O.vias[via]) return no('Vía desconocida');
    if (O.transitoActivo() && via !== O.viaActiva) return aviso(no(`Hay un tránsito en curso (${O.barco.nombre}): espera a que termine`));
    manual(); O.viaActiva = via; O.dir = O.barco.sentido;
    PM.emit('operacion','via'); return si;
  };
  cmd.elegirBarco = id => { const B = O.barcoPorId(id); return B ? cmd.seleccionarVia(B.via) : no('Barco desconocido'); };
  cmd.nudos = function (kn) { O.barco.kn = PM.clamp(+kn || 2.5, 2, 3); PM.emit('operacion', 'nudos'); };
  // Tránsito automático del barco elegido (o del que corresponde al sentido indicado). Un solo tránsito a la vez.
  O.transitoActivo = () => !!(O.auto && O.auto.pasos[O.auto.paso] && !O.auto.pasos[O.auto.paso].fin);
  O.puedeTransito = function (id) {
    const B = id ? O.barcoPorId(id) : O.barco; if (!B) return no('Barco desconocido');
    if (O.transitoActivo()) return no(`Ya hay un tránsito en curso (${O.barco.nombre}). El otro barco espera fuera hasta que termine.`);
    if (O.pausado) return no('La operación está en pausa: pulsa «Continuar»');
    if (B.terminado) return no(`El ${B.nombre.toLowerCase()} ya cruzó la esclusa. Pulsa «Reiniciar» para volver a colocar los barcos.`);
    if (Math.abs(B.x - O.xEspera(B)) > 1 || B.estado !== 'espera') return no(`El ${B.nombre.toLowerCase()} no está en su zona de espera. Pulsa «Reiniciar».`);
    const V = O.vias[B.via];
    for (const g of ['G2', 'G4']) if (!cerrada(V.conj[g])) return no('Las compuertas de esa vía no están en reposo. Pulsa «Reiniciar».');
    return si;
  };
  cmd.transito = function (arg) {
    const B = arg === 'descenso' ? O.barcos.E : arg === 'ascenso' ? O.barcos.O : arg ? O.barcoPorId(arg) : O.barco;
    if (!B) return aviso(no('Barco desconocido'));
    const r = O.puedeTransito(B.id); if (!r.ok) return aviso(r);
    O.viaActiva = B.via; O.dir = B.sentido;
    O.auto = { paso: 0, pasos: secuencia(O.dir), tPaso: 0, inicio: O.t, barco: B.id };
    PM.emit('operacion', 'auto');
    return aviso(si);
  };
  // Inspección del mecanismo detallado: paso MG 56/57 retirado (aviso encendido y escaleras guardadas) para que los
  // enclavamientos permitan mover el pasamanos. No mueve compuertas ni agua.
  cmd.prepararInspeccion = function () {
    const k = conj('O', 'G2'); if (!cerrada(k)) return no('Las hojas MG 56/57 no están cerradas');
    O.auto = null; k.tarea = null; k.luz = true; k.luzT = Math.max(k.luzT, T_AVISO); k.esc = k.escObj = 0;
    if (O.pausado && !O._pausaDesarme) { O.pausado = false; O._pausoMec = false; }
    O.motivo = ''; PM.emit('operacion', 'inspeccion'); return si;
  };
  cmd.detenerAuto = function () { if (O.auto) { O.auto = null; PM.emit('operacion', 'auto'); } };
  cmd.barco = function (modo) {
    manual(); const B = O.barco;
    if (modo === 'detener') { B.objetivo = null; B.estado = 'deteniendo'; return aviso(si); }
    const destino = modo === 'entrar' ? xParadaCamara() : xSalida();
    B.objetivo = destino; B.estado = 'avanzando'; return aviso(si);
  };

  // ------------------------------------------------------------------ secuencia automática guiada
  // Cada paso: {txt, inicio(), hecho(), bloqueo()} — inicio se llama una vez; si una orden está bloqueada se muestra el motivo
  function xParadaCamara() {
    const c = O.c, Lb = O.Lb;
    // descenso: proa (−x) frente a las inferiores; ascenso: proa (+x) bajo las superiores (fuera del barrido)
    return O.dir === 'descenso' ? c.xs.G4 + c.vertice + 10 + Lb / 2 : c.xs.G2 - 4.8 - Lb / 2;   // proa siempre antes del límite de seguridad
  }
  function xSalida() { return O.xSalidaBarco(O.barco); }
  function pasoRetirar(g) {
    return [
      { txt: `Aviso de retirada del paso ${conj(O.viaActiva, g).etiqueta}`, inicio: () => { const k = conj(O.viaActiva, g); if (!k.luz) { k.luz = true; k.luzT = 0; } }, hecho: () => conj(O.viaActiva, g).luzT >= T_AVISO },
      { txt: `Recogiendo escaleras ${conj(O.viaActiva, g).etiqueta}`, orden: () => cmd.escaleras(O.viaActiva, g, 'recoger'), hecho: () => conj(O.viaActiva, g).esc <= 1e-4 && !escMoviendo(conj(O.viaActiva, g)) },
      { txt: `Bajando pasamanos ${conj(O.viaActiva, g).etiqueta}`, orden: () => cmd.pasamanos(O.viaActiva, g, 'bajar'), hecho: () => recogido(conj(O.viaActiva, g)) },
    ];
  }
  function pasoHabilitar(g) {
    return [
      { txt: `Subiendo pasamanos ${conj(O.viaActiva, g).etiqueta}`, orden: () => cmd.pasamanos(O.viaActiva, g, 'subir'), hecho: () => pasActual(conj(O.viaActiva, g)) >= 1 - 1e-3 && !pasMoviendo(conj(O.viaActiva, g)) },
      { txt: `Desplegando escaleras ${conj(O.viaActiva, g).etiqueta}`, orden: () => cmd.escaleras(O.viaActiva, g, 'desplegar'), hecho: () => desplegado(conj(O.viaActiva, g)) },
      { txt: `Paso ${conj(O.viaActiva, g).etiqueta} habilitado: luz de aviso apagada`, orden: () => cmd.aviso(O.viaActiva, g, false), hecho: () => !conj(O.viaActiva, g).luz },
    ];
  }
  function secuencia(dir) {
    const sup = dir === 'descenso' ? 'G2' : 'G4', inf = dir === 'descenso' ? 'G4' : 'G2';
    const nomSup = dir === 'descenso' ? 'superiores' : 'inferiores', nomInf = dir === 'descenso' ? 'inferiores' : 'superiores';
    const ecu = dir === 'descenso' ? 'llenar' : 'vaciar', ecu2 = dir === 'descenso' ? 'vaciar' : 'llenar';
    return [
      ...pasoRetirar(sup),
      { txt: 'Preparado para maniobra: escaleras y pasamanos recogidos', hecho: t => t > 2 },
      { txt: 'Ecualizando agua con la entrada', orden: () => (Math.abs(O.difNivel(O.viaActiva, sup)) > O.P.tolNivel ? cmd.valvulas(O.viaActiva, ecu) : si), hecho: () => Math.abs(O.difNivel(O.viaActiva, sup)) <= O.P.tolNivel },
      { txt: `Abriendo compuertas ${nomSup} (${conj(O.viaActiva, sup).etiqueta})`, orden: () => { O.vias[O.viaActiva].valv = 'cerradas'; return cmd.compuerta(O.viaActiva, sup, 'abrir'); }, hecho: () => conj(O.viaActiva, sup).a >= 1 - 1e-4 && conj(O.viaActiva, sup).mov === 0 },
      { txt: `${O.barco.nombre} en tránsito: entrada en la cámara`, orden: () => { O.barco.objetivo = xParadaCamara(); O.barco.estado = 'avanzando'; return si; }, hecho: () => O.barco.estado === 'detenido' && Math.abs(O.barco.x - xParadaCamara()) < 0.3 },
      { txt: `Cerrando compuertas ${nomSup} (${conj(O.viaActiva, sup).etiqueta})`, orden: () => cmd.compuerta(O.viaActiva, sup, 'cerrar'), hecho: () => cerrada(conj(O.viaActiva, sup)) },
      ...pasoRetirar(inf),
      { txt: dir === 'descenso' ? 'Ecualizando agua: vaciado de la cámara hacia el lago' : 'Ecualizando agua: llenado de la cámara desde el corte', orden: () => cmd.valvulas(O.viaActiva, ecu2), hecho: () => Math.abs(O.difNivel(O.viaActiva, inf)) <= O.P.tolNivel },
      { txt: `Abriendo compuertas ${nomInf} (${conj(O.viaActiva, inf).etiqueta})`, orden: () => { O.vias[O.viaActiva].valv = 'cerradas'; return cmd.compuerta(O.viaActiva, inf, 'abrir'); }, hecho: () => conj(O.viaActiva, inf).a >= 1 - 1e-4 && conj(O.viaActiva, inf).mov === 0 },
      { txt: `${O.barco.nombre} en tránsito: salida de la esclusa`, orden: () => { O.barco.objetivo = xSalida(); O.barco.estado = 'avanzando'; return si; }, hecho: () => O.barco.estado === 'detenido' },
      { txt: `Cerrando compuertas ${nomInf} (${conj(O.viaActiva, inf).etiqueta})`, orden: () => cmd.compuerta(O.viaActiva, inf, 'cerrar'), hecho: () => cerrada(conj(O.viaActiva, inf)) },
      ...pasoHabilitar(inf), ...pasoHabilitar(sup),
      { txt: 'Tránsito terminado: pasos peatonales habilitados', inicio: () => { O.barco.terminado = true; O.barco.estado = 'terminado'; }, hecho: () => false, fin: true },
    ];
  }
  O.secuencia = secuencia;
  function avanzarAuto(dtReal, dtSim) {
    const A = O.auto; if (!A) return;
    const p = A.pasos[A.paso]; if (!p) return;
    O._enAuto = true;
    try {
      if (!A.iniciado) {
        if (p.inicio) p.inicio();
        if (p.orden) { const r = p.orden(); if (r && !r.ok) { O.motivo = r.motivo; A.bloqueado = r.motivo; O._enAuto = false; return; } }
        A.iniciado = true; A.tPaso = 0; A.bloqueado = null; O.motivo = '';
        PM.emit('operacion', 'paso');
      }
      A.tPaso += dtReal;
      if (!p.fin && p.hecho(A.tPaso)) { A.paso++; A.iniciado = false; PM.emit('operacion', 'paso'); }
    } finally { O._enAuto = false; }
  }

  // ------------------------------------------------------------------ evolución por fotograma
  function hacia(v, obj, paso) { return v < obj ? Math.min(obj, v + paso) : Math.max(obj, v - paso); }
  function tareas(k, via) {
    const t = k.tarea; if (!t) return;
    const g = k.g;
    O._enAuto = true;
    try {
      if (t.tipo === 'retirar') {
        if (t.fase === 'aviso' && k.luzT >= T_AVISO) { const r = O.puede('escRecoger', via, g); if (r.ok) { k.escObj = 0; t.fase = 'escaleras'; } else t.motivo = r.motivo; }
        else if (t.fase === 'escaleras' && k.esc <= 1e-4 && !escMoviendo(k)) { const r = O.puede('pasBajar', via, g); if (r.ok) { if (k.detallado) { O._priv = true; window.__sim.cmd.retract(); O._priv = false; } else k.pasObj = 0; t.fase = 'pasamanos'; } }
        else if (t.fase === 'pasamanos' && recogido(k)) k.tarea = null;
      } else if (t.tipo === 'habilitar') {
        if (t.fase === 'pasamanos' && !t.orden) { const r = O.puede('pasSubir', via, g); if (r.ok) { if (k.detallado) { O._priv = true; window.__sim.cmd.extend(); O._priv = false; } else k.pasObj = 1; t.orden = true; } else t.motivo = r.motivo; }
        else if (t.fase === 'pasamanos' && t.orden && pasActual(k) >= 1 - 1e-3 && !pasMoviendo(k)) { const r = O.puede('escDesplegar', via, g); if (r.ok) { k.escObj = 1; t.fase = 'escaleras'; } }
        else if (t.fase === 'escaleras' && desplegado(k)) { k.luz = false; k.luzT = 0; k.tarea = null; }
      }
    } finally { O._enAuto = false; }
  }
  O.tick = function (dtReal) {
    if (!O.listo) return;
    dtReal = Math.min(dtReal, 0.1);
    if (O.pausado) { O.etapaTxt = 'En pausa: ' + (O.etapaBase() || ''); return; }
    const dtSim = dtReal * O.mult;
    O.t += dtSim;
    for (const via of ['O', 'E']) {
      const V = O.vias[via];
      for (const g of GS) {
        const k = V.conj[g];
        if (k.luz) k.luzT += dtReal;
        tareas(k, via);
        k.esc = hacia(k.esc, k.escObj, dtReal / T_ESCALERA);
        if (!k.detallado) k.pas = hacia(k.pas, k.pasObj, dtReal / T_PASAMANOS);
        if (k.mov !== 0) {
          // vigilancia continua: si algo deja de cumplirse, la hoja se detiene
          if (!recogido(k)) { k.mov = 0; k.objetivo = k.a; O.motivo = 'Movimiento detenido: el paso peatonal no está recogido'; }
          else { k.a = hacia(k.a, k.objetivo, dtSim / T_HOJA); if (k.a === k.objetivo) k.mov = 0; }
        }
      }
      // válvulas: llenado desde la zona 1 (aguas arriba) o vaciado hacia la zona 4 (aguas abajo); la cámara son las zonas 2 y 3
      if (V.valv !== 'cerradas') {
        const P = O.P, kk = 2 * Math.sqrt(P.desnivel) / T_NIVEL;
        const src = V.valv === 'llenando' ? V.zonas[1] : V.zonas[4];
        const ok = V.valv === 'llenando' ? cerrada(V.conj.G4) : cerrada(V.conj.G2);
        if (!ok) V.valv = 'cerradas';
        else {
          const d = src - V.zonas[2];
          const paso = kk * Math.sqrt(Math.abs(d)) * dtSim;
          V.zonas[2] = Math.abs(d) <= paso + 0.002 ? src : V.zonas[2] + Math.sign(d) * paso;
          if (V.zonas[2] === src) { V.valv = 'cerradas'; PM.emit('operacion', 'ecualizado'); }
        }
      }
      // compuertas abiertas: las zonas que comunican quedan al nivel del embalse de ese lado (ya eran iguales al abrir,
      // dentro de la tolerancia). El corte (zona 0) y el lago (zona 6) son embalses de nivel fijo.
      const ab = g => V.conj[g].a > 1e-4;
      if (ab('G1')) V.zonas[1] = V.zonas[0];
      if (ab('G6')) V.zonas[5] = V.zonas[6];
      if (ab('G5')) V.zonas[4] = V.zonas[5];
      if (ab('G2')) { V.zonas[2] = V.zonas[1]; if (ab('G3')) V.zonas[3] = V.zonas[2]; }
      else if (ab('G4')) { V.zonas[3] = V.zonas[4]; if (ab('G3')) V.zonas[2] = V.zonas[3]; }
      else if (ab('G3')) V.zonas[3] = V.zonas[2];
    }
    for (const B of Object.values(O.barcos)) moverBarco(B, dtSim);
    avanzarAuto(dtReal, dtSim);
    O.etapaTxt = O.etapaBase();
  };

  // ------------------------------------------------------------------ crucero (vía oeste)
  O.limitesBarco = function (B = O.barco) {
    // obstáculo más cercano en el sentido de la marcha: compuertas no abiertas del todo
    const c = O.c; const proa = B.x + B.dir * O.Lb / 2;
    let lim = B.dir < 0 ? -1e9 : 1e9;
    for (const g of GS) {
      const k = conj(B.via, g); if (k.a >= 1 - 1e-4 && k.mov === 0) continue;
      if (B.dir < 0) { const xg = c.xs[g] + c.vertice + 1.2; if (xg <= proa + 0.01) lim = Math.max(lim, xg + 2.0); }
      else { const xg = c.xs[g] - 1.6; if (xg >= proa - 0.01) lim = Math.min(lim, xg - 2.0); }
    }
    return lim;   // posición máxima (descenso: mínima) que puede alcanzar la proa
  };
  function moverBarco(B, dt) { if (!B.visible) return;
    const a = 0.02;                                                 // aceleración / frenada suaves (m/s²)
    const vMax = B.kn * NUDO;
    let objetivoProa = null;
    if (B.estado === 'avanzando' && B.objetivo != null) objetivoProa = B.objetivo + B.dir * O.Lb / 2;
    const lim = O.limitesBarco(B);
    const proa = B.x + B.dir * O.Lb / 2;
    let dist = Infinity;
    if (objetivoProa != null) dist = (objetivoProa - proa) * B.dir;
    const distLim = (lim - proa) * B.dir;
    const d = Math.min(dist, distLim);
    let vObj = 0;
    if (B.estado === 'avanzando' && d > 0.02) vObj = Math.min(vMax, Math.sqrt(2 * a * Math.max(0, d)));
    if (B.estado === 'deteniendo') vObj = 0;
    B.v = hacia(B.v, vObj, a * dt);
    let paso = B.v * dt;
    if (paso > d) { paso = Math.max(0, d); B.v = Math.min(B.v, vObj); }
    B.x += B.dir * paso;
    if (B.estado === 'avanzando' && dist <= 0.05) { B.estado = 'detenido'; B.v = 0; }
    if (B.estado === 'deteniendo' && B.v <= 1e-4) B.estado = B.terminado ? 'terminado' : 'detenido';
    B.bloqueado = B.estado === 'avanzando' && distLim < dist && distLim <= 0.3;
  }
  O.velocidadReal = () => O.barco.v;                                // m/s en tiempo de simulación

  // ------------------------------------------------------------------ etapa actual (texto del panel)
  O.etapaBase = function () {
    if (!O.listo) return '';
    if (O.auto) { const p = O.auto.pasos[O.auto.paso]; return p ? p.txt : ''; }
    const V = O.vias[O.viaActiva];
    for (const g of ['G2', 'G4']) { const k = V.conj[g]; if (k.mov !== 0) return (k.mov > 0 ? 'Abriendo' : 'Cerrando') + ' compuertas ' + (g === 'G2' ? 'superiores' : 'inferiores') + ` (${k.etiqueta})`; }
    if (V.valv !== 'cerradas') return 'Ecualizando agua: ' + (V.valv === 'llenando' ? 'llenado de la cámara' : 'vaciado de la cámara');
    if (O.barco.estado === 'avanzando') return O.barco.nombre + ' en tránsito';
    for (const g of ['G2', 'G4']) { const e = O.estadoPaso(V.conj[g]); if (e.id !== 'habilitado' && e.id !== 'recogido' && e.id !== 'cerrado') return e.txt + ` (${V.conj[g].etiqueta})`; }
    const e2 = O.estadoPaso(V.conj.G2);
    if (e2.id === 'habilitado') return 'Paso peatonal habilitado (' + V.conj.G2.etiqueta + ')';
    if (e2.id === 'recogido' && cerrada(V.conj.G2)) return 'Preparado para maniobra (' + V.conj.G2.etiqueta + ')';
    return e2.txt;
  };

  // ------------------------------------------------------------------ enganches con el mecanismo detallado (MG 56/57)
  // Toda orden del pasamanos (panel de PC, consola, menú de las gafas, teclado, deslizador) pasa por aquí.
  window.__pmVeto = function (accion, n) {
    if (!O.listo || O._priv || window.__pmVetoOff) return false;
    if (O.pausado && accion !== 'fijar') { PM.aviso(O._pausaDesarme ? 'Operación en pausa durante el desarme: arme la máquina para mover el pasamanos' : 'Operación en pausa: reanude para mover el pasamanos', 3000); return true; }
    const m = window.__sim.motion;
    let r = si;
    if (accion === 'subir') r = O.puede('pasSubir', 'O', 'G2');
    else if (accion === 'bajar') r = O.puede('pasBajar', 'O', 'G2');
    else if (accion === 'auto') { r = O.puede('pasSubir', 'O', 'G2'); if (r.ok) r = O.puede('pasBajar', 'O', 'G2'); if (r.ok && m.e > 0.5) r = si; }
    else if (accion === 'reanudar') r = O.puede(m.lastDir > 0 ? 'pasSubir' : 'pasBajar', 'O', 'G2');
    else if (accion === 'fijar') { const v = Math.max(0, Math.min(1, +n)); if (v > m.e + 1e-6) r = O.puede('pasSubir', 'O', 'G2'); else if (v < m.e - 1e-6) r = O.puede('pasBajar', 'O', 'G2'); }
    if (!r.ok) { O.motivo = r.motivo; PM.aviso(r.motivo + (PM.herramientas() && /escalera|aviso/i.test(r.motivo) ? ' (panel «Operación» → Retirar paso)' : ''), 3600); PM.emit('operacion', 'veto'); return true; }
    if (accion === 'subir' || accion === 'bajar' || accion === 'reanudar') manual();
    return false;
  };
  window.__pmVigilar = function (mot) {
    if (!O.listo) return false;
    if (O.pausado) return true;
    if (mot.dir > 0 && !O.puede('pasSubir', 'O', 'G2').ok) { O._priv = true; window.__sim.cmd.stop(); O._priv = false; return true; }
    if (mot.dir < 0 && !O.puede('pasBajar', 'O', 'G2').ok) { O._priv = true; window.__sim.cmd.stop(); O._priv = false; PM.aviso('Pasamanos detenido: ' + O.puede('pasBajar', 'O', 'G2').motivo, 3000); return true; }
    return false;
  };

  // ------------------------------------------------------------------ integración
  PM.on('listo', () => { const intentar = () => { if (!crear()) setTimeout(intentar, 300); }; intentar(); });
  PM.alTick(dt => O.tick(dt));
  // durante el desarme técnico se pausa la operación; al salir se recupera
  let enDesarme = false;
  PM.alTick(() => {
    if (!O.listo) return;
    const st = PM.st(); const d = PM.herramientas() && ((st.explodeLevel || 0) > 0 || (st.removedCount || 0) > 0 || st.interactionMode === 'desarme');
    if (d && !enDesarme) { enDesarme = true; O._pausaDesarme = !O.pausado; if (O._pausaDesarme) cmd.pausa(); PM.emit('operacion', 'desarme'); }
    else if (!d && enDesarme) { enDesarme = false; if (O._pausaDesarme) cmd.reanudar(); O._pausaDesarme = false; PM.emit('operacion', 'desarme'); }
  });
})();
