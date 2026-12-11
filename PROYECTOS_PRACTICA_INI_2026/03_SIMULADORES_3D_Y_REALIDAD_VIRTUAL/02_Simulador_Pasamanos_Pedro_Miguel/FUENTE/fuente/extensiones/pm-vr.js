/* Menú de las gafas (WebXR / Meta Quest): líneas y selección (INSPECCIÓN), entorno y operación de la esclusa (ENTORNO)
   y tutorial / ayuda (pestaña AYUDA). Usa la API de dibujo del menú existente: i.button, i.text, i.para, In(). */
(function () {
  'use strict';
  const PM = window.PM;
  const VR = (window.__pmVR = {});
  const recorta = (s, n) => (s.length > n ? s.slice(0, n - 1) + '…' : s);

  VR.estado = () => {
    const Z = PM.piezas, E = PM.entorno, TU = PM.tutorial;
    return { sel: Z && Z.sel ? Z.sel.length : 0, modo: Z && Z.listo ? Z.modo() : '', op: PM.op && PM.op.listo ? [PM.modo && PM.modo.actual, PM.op.etapaTxt, PM.op.motivo, PM.op.pausado, PM.op.viaActiva, PM.op.transitoActivo(), PM.ui && PM.ui.estadoPasamanos ? PM.ui.estadoPasamanos().txt : ''].join('|') : '', tut: TU && TU.activo ? TU.estadoVR().i : -1 };
  };

  // ---- INSPECCIÓN: modos de líneas, etiquetas, selección múltiple, visibilidad y separación
  VR.dibujarLineas = function (i, a, r, e, In) {
    const Z = PM.piezas; if (!Z || !Z.listo) return a;
    const m = Z.modo();
    const b = (id, txt, act, op = {}) => ['pm_' + id, txt, Object.assign({ act, size: 20 }, op)];
    a = In(i, a, [b('l_none', 'SIN LÍNEAS', () => Z.ponerModo('none'), { active: m === 'none' }), b('l_all', 'TODAS', () => Z.ponerModo('all'), { active: m === 'all' }), b('l_sel', 'SELECCIÓN', () => Z.ponerModo('selected'), { active: m === 'selected' }), b('l_conj', 'CONJUNTO', () => Z.ponerModo('assembly'), { active: m === 'assembly' })], r, 62, 10);
    a = In(i, a, [b('etq', Z.etiquetas ? 'ETIQUETAS: SÍ' : 'ETIQUETAS: NO', () => Z.ponerEtiquetas(!Z.etiquetas), { active: Z.etiquetas }), b('sumar', Z.vrSumar ? 'SUMAR: SÍ' : 'SUMAR: NO', () => { Z.vrSumar = !Z.vrSumar; }, { active: !!Z.vrSumar }), b('ampliar', 'AMPLIAR A CONJUNTO', () => Z.ampliarAConjunto(), { size: 18 }), b('limpiar', 'LIMPIAR', () => Z.limpiar())], r, 62, 10);
    a = In(i, a, [b('ocultar', 'OCULTAR', () => Z.ocultarSeleccion()), b('mostrar', Z.ocultas.size ? `MOSTRAR TODAS (${Z.ocultas.size})` : 'MOSTRAR TODAS', () => Z.mostrarTodas(), { size: 18 }), b('sep_m', 'SEPARACIÓN –', () => Z.ponerSeparacion(Z.separacion - 0.2), { size: 18 }), b('sep_p', `SEPARACIÓN + (${Z.separacion.toFixed(1)}×)`, () => Z.ponerSeparacion(Z.separacion + 0.2), { size: 17 })], r, 62, 10);
    const f = Z.ficha();
    if (f) {
      const t = f.multiple ? `${f.n} elementos seleccionados (${f.partes} piezas)` : `${f.codigo !== '—' ? f.codigo + ' · ' : ''}${f.nombre}${f.conjunto ? '  —  conjunto ' + f.conjunto : ''}`;
      a = i.para('PLANO: ' + recorta(t, 120), 30, a + 30, r - 60, 26, '#e4b26b', 1.25, 2);
    } else a = i.para(m === 'selected' || m === 'assembly' ? 'Apunta a una pieza y pulsa el gatillo para ver sus líneas (con SUMAR añades varias).' : 'Las líneas rojas aparecen al desarmar: van de cada pieza al punto donde encaja.', 30, a + 30, r - 60, 23, '#9fb3c8', 1.3, 2);
    return a + 6;
  };

  // ---- ENTORNO: elementos, ocultar entorno y demostración
  VR.dibujarEntorno = function (i, a, r, e, In, t) {
    const E = PM.entorno; if (!E || !E.listo) return a;
    const b = (id, txt, act, op = {}) => ['pm_' + id, txt, Object.assign({ act, size: 20 }, op)];
    const tg = (k, txt) => b('v_' + k, txt, () => E.mostrar(k, !E.vis[k]), { active: E.vis[k] });
    i.text('ESCLUSAS DE PEDRO MIGUEL', 30, a + 26, 24, '#39d98a', 'bold'); a += 40;
    a = In(i, a, [tg('edificio', 'EDIFICIO'), tg('puente', 'PUENTE'), tg('barco', 'BARCO')], r, 60, 10);
    a = In(i, a, [tg('locomotoras', 'LOCOMOTORAS'), tg('agua', 'AGUA'), tg('secundarios', 'SECUNDARIOS')], r, 60, 10);
    a = In(i, a, [b('todo', 'MOSTRAR TODO', () => E.mostrarTodo()), b('ocultar', 'OCULTAR ENTORNO', () => E.ocultarEntorno(), { active: E.oculto }), b('centrar', 'CENTRAR VISTA', () => { t.center && t.center(); PM.emit('vistaRestablecida'); })], r, 60, 10);
    const O = PM.op, MO = PM.modo; if (!O || !O.listo || !MO) return a + 10;
    const enEsclusas = MO.actual === 'esclusas';
    a = In(i, a + 6, [b('modo', enEsclusas ? '‹ VOLVER AL PASAMANOS' : 'ESCLUSAS COMPLETAS ›', () => (enEsclusas ? MO.entrarPasamanos() : MO.entrarEsclusas()), { color: '#7a5a22', size: 20 })], r, 60, 10);
    if (!enEsclusas) {
      const st = PM.ui.estadoPasamanos();
      i.text('PASAMANOS MG 57', 30, a + 26, 22, '#e4b26b', 'bold'); a += 36;
      a = i.para(st.txt, 30, a + 2, r - 60, 22, '#ffffff', 1.25, 2);
      a = In(i, a + 8, [b('mover', st.accion === 'subir' ? '▲ SUBIR PASAMANOS' : '▼ BAJAR PASAMANOS', () => { const k = O.conj('O', 'G2'); if (st.moviendo) return; if (O.pausado) return O.cmd.reanudar(); const r2 = st.accion === 'subir' ? O.cmd.habilitarPaso('O', 'G2') : O.cmd.retirarPaso('O', 'G2'); void k; return r2; }, { color: '#1f6f3f', size: 18 }),
        b('pausa', O.pausado ? 'CONTINUAR' : 'PAUSAR', () => O.cmd.alternarPausa(), { active: O.pausado })], r, 60, 10);
      return a + 10;
    }
    const et = PM.ui.estadoTransito(), B = O.barco, puede = O.puedeTransito(B.id);
    i.text('TRÁNSITO · ' + et.corto.toUpperCase(), 30, a + 26, 22, '#e4b26b', 'bold'); a += 36;
    a = i.para(et.largo, 30, a + 2, r - 60, 20, '#ffffff', 1.25, 3);
    if (!puede.ok && !O.transitoActivo()) a = i.para(puede.motivo, 30, a + 6, r - 60, 19, '#ffb4a2', 1.25, 2);
    a = In(i, a + 8, [b('b_carga', 'PORTACONTENEDORES · ESTE', () => O.cmd.elegirBarco('portacontenedores'), { active: B.via === 'E', size: 17 }), b('b_crucero', 'CRUCERO · OESTE', () => O.cmd.elegirBarco('crucero'), { active: B.via === 'O', size: 17 })], r, 60, 10);
    a = In(i, a, [b('t_ini', '▶ INICIAR TRÁNSITO', () => { const r2 = O.puedeTransito(O.barco.id); if (!r2.ok) return PM.aviso(r2.motivo, 3500); O.cmd.multiplicador(Math.max(O.mult, 20)); O.cmd.transito(O.barco.id); }, { color: puede.ok ? '#1f6f3f' : '#2a2f3a', size: 17 }), b('t_pausa', O.pausado ? 'CONTINUAR' : 'PAUSAR', () => O.cmd.alternarPausa(), { active: O.pausado }), b('t_reini', '↺ REINICIAR', () => O.cmd.reiniciar())], r, 60, 10);
    return a + 10;
  };

  // ---- AYUDA: tutorial guiado y guía de mandos
  VR.dibujarAyuda = function (i, a, r, e, In) {
    const TU = PM.tutorial; if (!TU) return a;
    const b = (id, txt, act, op = {}) => ['pm_' + id, txt, Object.assign({ act, size: 22 }, op)];
    const s = TU.estadoVR();
    if (s) {
      i.text(`TUTORIAL · ${s.modulo} ${s.tituloModulo} · paso ${s.k}/${s.n}`, 30, a + 30, 24, '#e4b26b', 'bold');
      i.panel(30, a + 44, r - 60, 10, 'rgba(255,255,255,0.08)', 5); i.panel(30, a + 44, (r - 60) * (s.i + (s.hecho ? 1 : 0)) / s.total, 10, '#e4b26b', 5);
      i.text(recorta(s.titulo, 48), 30, a + 96, 34, '#ffffff', 'bold');
      a = i.para(s.texto, 30, a + 128, r - 60, 26, '#e9f1f7', 1.35, 6);
      const estado = s.hecho ? '✓ ¡Bien hecho!' : s.error ? s.error : s.pista ? 'Pista: ' + s.pista : '';
      if (estado) a = i.para(estado, 30, a + 14, r - 60, 24, s.hecho ? '#91d6bc' : s.error ? '#ffb4a2' : '#e4b26b', 1.3, 3);
      a = In(i, a + 16, [b('ant', 'ANTERIOR', () => TU.anterior()), b('rep', 'REPETIR', () => TU.repetir()), b('omi', 'OMITIR', () => TU.omitir()), b('sig', s.ultimo ? 'TERMINAR' : 'SIGUIENTE', () => (s.puede ? TU.siguiente() : PM.aviso('Haz primero la acción indicada, o pulsa OMITIR', 2200)), { color: s.puede ? '#1f6f3f' : '#2a2f3a' })], r, 76, 10);
      a = In(i, a, [b('salir', 'SALIR DEL TUTORIAL', () => TU.salir())], r, 64, 10);
      return a;
    }
    a = In(i, a, [b('ini', '▶ INICIAR TUTORIAL', () => { PM.prefs.set('modalidad', 'vr'); TU.iniciar({ desdeVR: true }); }, { color: '#1f6f3f', size: 26 })], r, 80, 12);
    i.text('REPETIR UN MÓDULO', 30, a + 24, 22, '#9fb3c8', 'bold'); a += 36;
    const mods = TU.MODULOS.map(m => b('m_' + m.id, `${m.id} · ${recorta(m.titulo.toUpperCase(), 16)}`, () => { PM.prefs.set('modalidad', 'vr'); TU.iniciar({ modulos: [m.id], desdeVR: true }); }, { size: 16, active: TU.completados().includes(m.id) }));
    a = In(i, a, mods.slice(0, 4), r, 58, 8); a = In(i, a, mods.slice(4), r, 58, 8);
    i.text('MANDOS', 30, a + 24, 22, '#9fb3c8', 'bold'); a += 34;
    for (const [k, v] of TU.GUIA_VR.slice(0, 7)) { i.text(k, 30, a + 24, 21, '#e4b26b', 'bold'); a = i.para(v, 250, a + 2, r - 280, 21, '#cfdbe6', 1.25, 2); }
    return a;
  };
})();
