/* Ilustraciones educativas propias (prefijo a-) para los capítulos 1–8.
   Son esquemas didácticos, NO fotografías ni planos oficiales. Solo representan información documentada por Modix o Duet3D;
   lo no documentado se rotula «por verificar».
   Colores mediante variables CSS con valor de respaldo para que funcionen en tema claro y oscuro. */
(function () {
  'use strict';
  var C = {
    brand: 'var(--brand,#C71924)', danger: 'var(--danger,#C62828)', warn: 'var(--warning,#E65100)',
    caution: 'var(--caution,#F9A825)', info: 'var(--info,#1565C0)', ok: 'var(--ok,#2E7D32)',
    muted: 'var(--muted,#6B7280)', line: 'var(--line,#CBD5E1)', graf: 'var(--graphite,#374151)', opt: 'var(--optional,#6A1B9A)'
  };
  function S(w, h, titulo, cuerpo) {
    return '<svg viewBox="0 0 ' + w + ' ' + h + '" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ilustración: ' + titulo + '" ' +
      'font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="none" stroke-linecap="round" stroke-linejoin="round">' + cuerpo + '</svg>';
  }
  function T(x, y, t, o) {
    o = o || {};
    return '<text x="' + x + '" y="' + y + '" fill="' + (o.c || 'currentColor') + '" stroke="none" text-anchor="' + (o.a || 'middle') + '"' +
      (o.s ? ' font-size="' + o.s + '"' : '') + (o.b ? ' font-weight="700"' : '') + (o.i ? ' font-style="italic"' : '') + '>' + t + '</text>';
  }
  function R(x, y, w, h, color, o) {
    o = o || {};
    return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (o.rx == null ? 6 : o.rx) + '" fill="' + (o.f || color) + '" fill-opacity="' +
      (o.fo == null ? 0.14 : o.fo) + '" stroke="' + color + '" stroke-width="' + (o.sw || 1.5) + '"' + (o.dash ? ' stroke-dasharray="5 4"' : '') + '/>';
  }
  function A(x1, y1, x2, y2, color, doble) {
    var c = color || 'currentColor', a = Math.atan2(y2 - y1, x2 - x1), l = 7;
    function punta(px, py, ang) {
      return 'M' + (px - l * Math.cos(ang - 0.45)).toFixed(1) + ' ' + (py - l * Math.sin(ang - 0.45)).toFixed(1) + 'L' + px + ' ' + py +
        'L' + (px - l * Math.cos(ang + 0.45)).toFixed(1) + ' ' + (py - l * Math.sin(ang + 0.45)).toFixed(1);
    }
    var d = 'M' + x1 + ' ' + y1 + 'L' + x2 + ' ' + y2 + punta(x2, y2, a) + (doble ? punta(x1, y1, a + Math.PI) : '');
    return '<path d="' + d + '" stroke="' + c + '" stroke-width="1.8"/>';
  }
  function lineas(x, y, arr, o) { var s = ''; for (var i = 0; i < arr.length; i++) s += T(x, y + i * 14, arr[i], o); return s; }

  /* 1 · Ejes de la BIG-Meter V4 IDEX vistos desde arriba (cap. 1) */
  MDX.ilus('a-ejes-idex', S(480, 310, 'ejes X, Y, U y Z de la BIG-Meter V4 IDEX vista desde arriba',
    R(60, 34, 290, 226, C.line, { fo: 0.08, rx: 4 }) +
    T(205, 24, 'ATRÁS', { s: 10, c: C.muted }) + T(205, 278, 'FRENTE (lado del operador)', { s: 10, c: C.muted }) +
    // husillos Z en las esquinas
    '<circle cx="76" cy="50" r="6" stroke="' + C.muted + '" stroke-width="1.5"/><circle cx="334" cy="50" r="6" stroke="' + C.muted + '" stroke-width="1.5"/>' +
    '<circle cx="76" cy="244" r="6" stroke="' + C.muted + '" stroke-width="1.5"/><circle cx="334" cy="244" r="6" stroke="' + C.muted + '" stroke-width="1.5"/>' +
    // viga X con motores delantero y trasero
    R(176, 34, 16, 226, C.graf, { fo: 0.35, rx: 2 }) +
    R(170, 20, 28, 14, C.graf, { fo: 0.6, rx: 2 }) + T(228, 31, 'X-B-M', { s: 9, a: 'start' }) +
    R(170, 260, 28, 14, C.graf, { fo: 0.6, rx: 2 }) + T(228, 271, 'X-F-M', { s: 9, a: 'start' }) +
    // cabezales
    R(166, 186, 36, 30, C.brand, { fo: 0.55 }) + T(184, 205, 'T0', { b: 1 }) +
    R(166, 76, 36, 30, C.info, { fo: 0.45 }) + T(184, 95, 'T1', { b: 1 }) +
    // flechas
    A(110, 292, 260, 292, C.brand, true) + T(185, 305, 'X: la viga se mueve a izquierda y derecha', { s: 10 }) +
    A(222, 168, 222, 234, C.brand, true) + T(228, 205, 'Y (T0)', { a: 'start', s: 10 }) +
    A(222, 58, 222, 124, C.info, true) + T(228, 95, 'U (T1)*', { a: 'start', s: 10 }) +
    // home
    '<circle cx="60" cy="260" r="7" fill="' + C.ok + '" stroke="none"/>' + T(20, 252, 'Home', { a: 'start', s: 10, b: 1, c: C.ok }) +
    // leyenda
    R(362, 40, 112, 220, C.line, { fo: 0.06 }) +
    lineas(370, 60, ['T0: cabezal primario,', 'trabaja hacia el frente.', '', 'T1: cabezal secundario,', 'trabaja hacia atrás.', '', 'Z: la cama sube y baja', 'con 4 husillos (○).', '', '● Home X-Y: esquina', 'delantera izquierda.', '', '* Letra del eje del T1:', 'verificar en config.g.'], { a: 'start', s: 10 })));

  /* 2 · Cuatro niveles para detener el equipo (cap. 2) */
  (function () {
    var col = [C.info, C.caution, C.danger, C.graf];
    var tit = ['PAUSA', 'CANCELACIÓN', 'PARO DE EMERGENCIA', 'AISLAMIENTO ELÉCTRICO'];
    var txt = [
      ['Pause / M25', 'Trabajo detenido', 'en su posición.', 'Se ejecuta pause.g.', '✓ Se puede reanudar', '(Resume / M24).'],
      ['Pausar y «Cancel».', 'El trabajo termina.', 'Se ejecuta cancel.g', '(o stop.g).', '✗ No se reanuda.', ''],
      ['STOP / M112 / botón.', 'Motores y calentadores', 'de la Duet: apagados.', 'Fuente 24 V: encendida.', 'Cama CA: por verificar.', 'Reiniciar (M999) + Home.'],
      ['Interruptores y', 'desconexión de la red.', 'Sin tensión de red.', 'Esperar 1 minuto', '(energía almacenada).', 'Intervención: técnico.']
    ];
    var s = '';
    for (var i = 0; i < 4; i++) {
      var x = 10 + i * 158;
      s += R(x, 14, 148, 196, col[i], { fo: 0.13 }) + R(x, 14, 148, 30, col[i], { fo: 0.4 }) + T(x + 74, 34, tit[i], { b: 1, s: i > 1 ? 10 : 11 });
      s += lineas(x + 74, 66, txt[i], { s: 10.5 });
      if (i < 3) s += A(x + 150, 112, x + 157, 112, C.muted);
    }
    s += A(40, 232, 600, 232, C.danger) + T(320, 250, 'Mayor alcance: menos posibilidades de continuar el trabajo', { s: 10.5, c: C.muted });
    MDX.ilus('a-detener-niveles', S(640, 260, 'pausa, cancelación, paro de emergencia y aislamiento eléctrico', s));
  })();

  /* 3 · Qué detiene el paro de emergencia (cap. 2) */
  MDX.ilus('a-cadena-paro', S(620, 250, 'origen y efectos del paro de emergencia en la BIG-Meter V4',
    T(85, 18, 'Origen', { b: 1 }) +
    R(10, 28, 150, 26, C.danger) + T(85, 45, 'STOP de la pantalla', { s: 10.5 }) +
    R(10, 62, 150, 26, C.danger) + T(85, 79, '«Emergency Stop» de DWC', { s: 10.5 }) +
    R(10, 96, 150, 26, C.danger, { dash: 1 }) + T(85, 113, 'Botón plano (ES)*', { s: 10.5 }) +
    R(10, 130, 150, 26, C.danger, { dash: 1 }) + T(85, 147, 'Botón de hongo (ES-1)*', { s: 10.5 }) +
    R(10, 164, 150, 26, C.danger) + T(85, 181, 'Detector de choque', { s: 10.5 }) +
    A(162, 41, 222, 105, C.muted) + A(162, 75, 222, 108, C.muted) + A(162, 109, 222, 110, C.muted) + A(162, 143, 222, 113, C.muted) + A(162, 177, 222, 116, C.muted) +
    R(226, 84, 150, 56, C.danger, { fo: 0.3 }) + T(301, 106, 'Paro de emergencia', { b: 1 }) + T(301, 122, '(M112) de la Duet', { s: 10.5 }) +
    A(378, 112, 410, 112, C.muted) +
    T(510, 18, 'Efecto', { b: 1 }) +
    R(414, 28, 196, 30, C.ok) + T(512, 47, '✓ Movimientos detenidos', { s: 10.5 }) +
    R(414, 66, 196, 30, C.ok) + T(512, 85, '✓ Calentadores de los hotends: off', { s: 10.5 }) +
    R(414, 104, 196, 30, C.warn) + T(512, 123, '! Fuente de 24 V: sigue encendida', { s: 10.5 }) +
    R(414, 142, 196, 42, C.caution, { dash: 1 }) + T(512, 160, '? Cama de CA (Autonics):', { s: 10.5 }) + T(512, 175, 'por verificar en el equipo', { s: 10.5 }) +
    T(310, 214, '* Acción configurada en config.g: por verificar. Modix describe el botón de hongo como «reinicio por software».', { s: 10, c: C.muted }) +
    T(310, 232, 'Para dejar el equipo sin tensión hace falta el aislamiento eléctrico (interruptores y desconexión).', { s: 10, c: C.muted })));

  /* 4 · Volumen de impresión frente a dimensiones exteriores (cap. 3) */
  MDX.ilus('a-dimensiones', S(520, 270, 'volumen de impresión de 1010 mm frente a las dimensiones exteriores de la máquina',
    T(130, 16, 'Vista frontal', { b: 1 }) +
    R(43, 34, 174, 181, C.graf, { fo: 0.06, rx: 3 }) + R(80, 74, 101, 101, C.brand, { fo: 0.25, rx: 2 }) +
    T(130, 128, '1010 × 1010', { s: 10 }) + A(43, 232, 217, 232, C.muted, true) + T(130, 248, 'ancho 1739 mm', { s: 10 }) +
    A(28, 34, 28, 215, C.muted, true) + T(22, 128, 'alto 1808', { s: 10, a: 'end' }) +
    T(385, 16, 'Vista lateral', { b: 1 }) +
    R(314, 34, 142, 181, C.graf, { fo: 0.06, rx: 3 }) + R(334, 74, 101, 101, C.brand, { fo: 0.25, rx: 2 }) +
    T(385, 128, '1010 × 1010', { s: 10 }) + A(314, 232, 456, 232, C.muted, true) + T(385, 248, 'fondo 1424 mm', { s: 10 }) +
    R(470, 74, 12, 12, C.brand, { fo: 0.25, rx: 2 }) + T(488, 84, 'Volumen', { a: 'start', s: 10 }) +
    T(260, 266, 'Valores de fábrica (Tech Specs Gen4). Escala aproximada 1:10. Volumen en modos IDEX: por verificar.', { s: 9.5, c: C.muted })));

  /* 5 · Fases documentadas del encendido (cap. 5) */
  (function () {
    var col = [C.graf, C.caution, C.ok, C.info, C.brand];
    var tit = ['1 · Conexión', '2 · Encendido', '3 · Comprobar', '4 · Cama', '5 · Referencia'];
    var txt = [
      ['5 cables a la PDU', 'o a tomas propias', '(≥15 A, sin regletas).', 'Técnico.'],
      ['Interruptores del', 'equipo.', 'Orden de activación:', 'POR VERIFICAR.'],
      ['LED Duet: amarillo,', 'rojo y azul. BLTouch:', 'LED rojo fijo. Pantalla:', 'arranque Duet3D.'],
      ['Autonics muestra la', 'temperatura ambiente.', 'Objetivo +5 °C.', 'Máx. 110 °C.'],
      ['Home All con el', 'operador presente.', 'Home X-Y: frente', 'izquierdo.']
    ];
    var s = '';
    for (var i = 0; i < 5; i++) {
      var x = 8 + i * 127;
      s += R(x, 20, 116, 150, col[i], { fo: 0.13, dash: i === 1 }) + R(x, 20, 116, 28, col[i], { fo: 0.38 }) + T(x + 58, 39, tit[i], { b: 1 });
      s += lineas(x + 58, 70, txt[i], { s: 10 });
      if (i < 4) s += A(x + 118, 95, x + 126, 95, C.muted);
    }
    s += T(320, 196, 'Fases y comprobaciones descritas por Modix (Power Supply V4 y Bed Heater Configuration).', { s: 10, c: C.muted });
    s += T(320, 212, 'El orden de los interruptores de la BIG-Meter no está documentado: lo define el técnico en el equipo.', { s: 10, c: C.muted });
    MDX.ilus('a-secuencia-encendido', S(640, 222, 'fases documentadas del encendido de la BIG-Meter V4', s));
  })();

  /* 6 · Organización de la pantalla PanelDue (cap. 6) */
  MDX.ilus('a-paneldue-pestanas', S(520, 280, 'organización de la pantalla PanelDue 7i',
    R(20, 14, 380, 236, C.graf, { fo: 0.08, rx: 10, sw: 2 }) +
    R(32, 26, 356, 26, C.line, { fo: 0.15, rx: 4 }) +
    R(38, 30, 52, 18, C.danger, { fo: 0.55, rx: 3 }) + T(64, 43, 'STOP', { b: 1, s: 10 }) +
    T(210, 43, 'Nombre de la impresora', { s: 10 }) + T(372, 43, 'Estado', { s: 10, a: 'end' }) +
    R(32, 58, 356, 150, C.line, { fo: 0.06, rx: 4, dash: 1 }) +
    T(210, 120, 'Contenido de la pestaña elegida', { s: 11, c: C.muted }) + T(210, 136, '(temperaturas, posición, botones, consola…)', { s: 10, c: C.muted }) +
    R(32, 214, 86, 26, C.info, { fo: 0.3, rx: 4 }) + T(75, 231, 'Control', { s: 10.5 }) +
    R(122, 214, 86, 26, C.info, { fo: 0.18, rx: 4 }) + T(165, 231, 'Status', { s: 10.5 }) +
    R(212, 214, 86, 26, C.info, { fo: 0.18, rx: 4 }) + T(255, 231, 'Console', { s: 10.5 }) +
    R(302, 214, 86, 26, C.info, { fo: 0.18, rx: 4 }) + T(345, 231, 'Setup', { s: 10.5 }) +
    lineas(410, 34, ['STOP = paro de', 'emergencia (M112).'], { a: 'start', s: 10 }) +
    lineas(410, 74, ['Estado: Idle,', 'Printing, Paused,', 'Halted…'], { a: 'start', s: 10 }) +
    lineas(410, 200, ['Pestañas fijas', 'en la parte', 'inferior.'], { a: 'start', s: 10 }) +
    T(260, 272, 'Esquema simplificado basado en capturas de Modix; la apariencia exacta depende de la versión del firmware de la pantalla.', { s: 9, c: C.muted })));

  /* 7 · Áreas del tablero de Duet Web Control según Modix (cap. 7) */
  (function () {
    function num(x, y, n, c) { return '<circle cx="' + x + '" cy="' + y + '" r="10" fill="' + c + '" fill-opacity="0.85" stroke="none"/>' + T(x, y + 4, n, { b: 1, c: '#fff', s: 11 }); }
    MDX.ilus('a-dwc-areas', S(560, 300, 'áreas 1 a 6 del tablero de Duet Web Control',
      R(10, 10, 540, 270, C.graf, { fo: 0.05, rx: 8, sw: 2 }) +
      R(18, 18, 524, 30, C.line, { fo: 0.2, rx: 4 }) + T(70, 37, 'Nombre', { s: 10 }) + T(200, 37, 'Send code… / Send', { s: 10 }) +
      R(388, 24, 70, 18, C.line, { fo: 0.3, rx: 3 }) + T(423, 37, 'Upload & Start', { s: 8.5 }) +
      R(462, 24, 74, 18, C.danger, { fo: 0.6, rx: 3 }) + T(499, 37, 'Emergency Stop', { s: 8.5 }) + num(18, 18, '1', C.brand) +
      R(18, 56, 96, 216, C.line, { fo: 0.12, rx: 4 }) + lineas(66, 80, ['Control', 'Dashboard', 'Console', 'Height Map', 'Job · Status', 'Files', 'Macros', 'System', 'Settings'], { s: 9.5 }) + num(18, 56, '6', C.opt) +
      R(122, 56, 196, 74, C.info, { fo: 0.1, rx: 4 }) + lineas(220, 76, ['Estado: posición X Y Z,', 'extrusores, velocidades,', 'Vin, MCU, sonda Z (0)'], { s: 9.5 }) + num(122, 56, '2', C.info) +
      R(326, 56, 216, 74, C.warn, { fo: 0.1, rx: 4 }) + lineas(434, 76, ['Herramientas E0 / E1:', 'calentador, actual,', 'activa y espera'], { s: 9.5 }) + num(326, 56, '3', C.warn) +
      R(122, 138, 300, 134, C.ok, { fo: 0.1, rx: 4 }) + lineas(272, 162, ['Home All / Home X·Y·Z', 'Movimiento manual de ejes', 'Control de extrusión (≤ 5 mm/s)', 'Ventilador de capa', '«Compensation & Calibration»: no usar'], { s: 9.5 }) + num(122, 138, '4', C.ok) +
      R(430, 138, 112, 134, C.graf, { fo: 0.1, rx: 4 }) + lineas(486, 162, ['Macros:', 'Calibration', 'General', 'PID Tuning', 'LED, Filament', 'Change…'], { s: 9.5 }) + num(430, 138, '5', C.graf) +
      T(280, 294, 'Distribución aproximada según la captura anotada de Modix; cambia con el tamaño de la ventana.', { s: 9, c: C.muted })));
  })();

  /* 8 · Conexión de red permitida (cap. 8) */
  MDX.ilus('a-red-flujo', S(600, 250, 'conexión de la impresora a la red local sin exposición a internet',
    R(10, 70, 120, 70, C.info) + lineas(70, 96, ['Equipo', 'autorizado', '(navegador)'], { s: 10.5 }) +
    A(132, 105, 182, 105, C.muted, true) +
    R(186, 60, 140, 90, C.ok) + lineas(256, 86, ['Red local', 'institucional', 'gestionada por TI', '(2,4 GHz, WPA2)'], { s: 10.5 }) +
    A(328, 105, 378, 105, C.muted, true) +
    R(382, 60, 120, 90, C.brand) + lineas(442, 86, ['Módulo WiFi', 'Duet 2 WiFi', '→ DWC (http)', 'en la impresora'], { s: 10.5 }) +
    // internet tachado
    '<ellipse cx="256" cy="210" rx="70" ry="24" stroke="' + C.danger + '" stroke-width="1.5" stroke-dasharray="5 4"/>' + T(256, 214, 'Internet', { s: 11 }) +
    '<path d="M196 192L316 228M316 192L196 228" stroke="' + C.danger + '" stroke-width="2.5"/>' +
    '<path d="M256 152L256 184" stroke="' + C.danger + '" stroke-width="1.5" stroke-dasharray="4 4"/>' +
    lineas(520, 186, ['Sin puertos', 'abiertos ni', 'acceso externo.'], { s: 10, c: C.danger }) +
    T(300, 26, 'Conexión permitida solo dentro de la red local y con autorización de TI', { s: 11, b: 1 }) +
    T(300, 44, 'Sin direcciones, nombres de red ni contraseñas en este manual', { s: 10, c: C.muted })));

  /* 9 · Escala de intensidad de señal WiFi (cap. 8) */
  (function () {
    var x0 = 40, w = 520, a = -30, b = -90;
    function px(v) { return x0 + (a - v) / (a - b) * w; }
    var seg = [[-30, -50, C.ok, 'Buena'], [-50, -60, C.info, 'Aceptable'], [-60, -70, C.caution, 'Marginal'], [-70, -90, C.danger, 'Débil']];
    var s = T(300, 20, 'Intensidad de señal (RSSI) informada por M122', { b: 1 });
    for (var i = 0; i < seg.length; i++) {
      var x1 = px(seg[i][0]), x2 = px(seg[i][1]);
      s += '<rect x="' + x1.toFixed(1) + '" y="40" width="' + (x2 - x1).toFixed(1) + '" height="34" fill="' + seg[i][2] + '" fill-opacity="0.55" stroke="none"/>';
      s += T(((x1 + x2) / 2).toFixed(1), 62, seg[i][3], { b: 1, s: 11 });
    }
    var ticks = [-30, -40, -50, -60, -70, -80, -90];
    for (var j = 0; j < ticks.length; j++) {
      var x = px(ticks[j]).toFixed(1);
      s += '<path d="M' + x + ' 74L' + x + ' 82" stroke="currentColor" stroke-width="1.2"/>' + T(x, 96, ticks[j] + ' dBm', { s: 10 });
    }
    s += A(60, 118, 540, 118, C.muted) + T(300, 136, 'Más negativo = señal más débil. Por debajo de −70 dBm la conexión probablemente será inestable.', { s: 10, c: C.muted });
    MDX.ilus('a-wifi-rssi', S(600, 146, 'escala de intensidad de señal WiFi según Modix', s));
  })();
})();
