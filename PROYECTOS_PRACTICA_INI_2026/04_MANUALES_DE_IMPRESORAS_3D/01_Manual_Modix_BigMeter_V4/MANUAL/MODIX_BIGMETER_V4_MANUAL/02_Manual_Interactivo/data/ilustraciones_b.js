/* Ilustraciones educativas propias (prefijo b-): apoyo a los capítulos 9–15 (calibración, IDEX y cama).
   Son esquemas didácticos, no planos ni fotografías: no están a escala y no muestran conexiones eléctricas.
   Colores mediante variables CSS con valor de respaldo para que funcionen en tema claro y oscuro. */
(function () {
  'use strict';
  var T0C = 'var(--brand,#C71924)';            // cabezal principal T0
  var T1C = 'var(--info,#1E6FB8)';             // cabezal secundario T1
  var OK = 'var(--ok,#2E7D32)';                // resultado correcto
  var MAL = 'var(--danger,#D32F2F)';           // problema
  var CAMA = 'var(--ilus-cama,#7B828C)';       // cama
  var SUP = 'var(--surface-2,#E9EDF2)';        // relleno de cajas
  var TENUE = 'var(--muted,#8A94A3)';          // líneas auxiliares

  function S(id, titulo, vb, cuerpo) {
    return '<svg viewBox="' + vb + '" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ilustración: ' + titulo + '" ' +
      'font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      '<defs><marker id="mk-' + id + '" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">' +
      '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>' +
      cuerpo.replace(/MK/g, 'url(#mk-' + id + ')') + '</svg>';
  }
  function t(x, y, s, o) {
    o = o || {};
    return '<text x="' + x + '" y="' + y + '" fill="' + (o.c || 'currentColor') + '" stroke="none" text-anchor="' + (o.a || 'middle') + '"' +
      (o.s ? ' font-size="' + o.s + '"' : '') + (o.b ? ' font-weight="700"' : '') + '>' + s + '</text>';
  }
  function linea(x1, y1, x2, y2, o) {
    o = o || {};
    return '<path d="M' + x1 + ' ' + y1 + 'L' + x2 + ' ' + y2 + '" stroke="' + (o.c || 'currentColor') + '" stroke-width="' + (o.w || 1.4) + '"' +
      (o.d ? ' stroke-dasharray="' + o.d + '"' : '') + (o.f ? ' marker-end="MK"' : '') + (o.i ? ' marker-start="MK"' : '') + '/>';
  }
  function caja(x, y, w, h, o) {
    o = o || {};
    return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (o.r === undefined ? 6 : o.r) + '" fill="' + (o.f || SUP) + '" stroke="' + (o.c || 'currentColor') + '" stroke-width="' + (o.w || 1.2) + '"' + (o.d ? ' stroke-dasharray="' + o.d + '"' : '') + '/>';
  }
  function boquilla(x, y, color) { // punta en (x, y)
    return '<path d="M' + (x - 10) + ' ' + (y - 26) + 'h20v10l-6 16h-8l-6-16z" fill="' + color + '" stroke="currentColor" stroke-width="1"/>' +
      '<rect x="' + (x - 14) + '" y="' + (y - 40) + '" width="28" height="14" rx="2" fill="' + CAMA + '" stroke="currentColor" stroke-width="1"/>';
  }

  /* 1 · Flujo de calibración (orden de Modix, resumido) */
  (function () {
    var pasos = [
      ['Comisio-', 'namiento'], ['Apriete en', 'caliente'], ['Altura del', 'BLTouch'], ['Prueba de', 'hotend y PID'], ['Z offset', 'T0 y T1'],
      ['Bed Tilt', '(4 motores Z)'], ['Compensación', '(malla)'], ['Detector', 'de choque'], ['XY de', 'IDEX'], ['Impresión', 'de prueba']
    ];
    var c = '', w = 78, h = 46, xs = [12, 106, 200, 294, 388];
    pasos.forEach(function (p, i) {
      var fila = i < 5 ? 0 : 1, col = fila ? 4 - (i - 5) : i;
      var x = xs[col], y = fila ? 128 : 28;
      var ult = i === pasos.length - 1;
      c += caja(x, y, w, h, { f: ult ? 'var(--surface,#FFFFFF)' : SUP, c: ult ? OK : 'currentColor', w: ult ? 2 : 1.2 });
      c += '<circle cx="' + (x + 10) + '" cy="' + (y + 10) + '" r="8" fill="' + T0C + '" stroke="none"/>' + t(x + 10, y + 14, String(i + 1), { c: '#FFFFFF', s: 10, b: 1 });
      c += t(x + w / 2 + 6, y + 21, p[0], { s: 10 }) + t(x + w / 2 + 6, y + 34, p[1], { s: 10 });
      if (i < pasos.length - 1) {
        if (i === 4) c += linea(x + w / 2, y + h + 2, x + w / 2, 126, { f: 1 });
        else if (fila === 0) c += linea(x + w + 2, y + h / 2, x + 92, y + h / 2, { f: 1 });
        else c += linea(x - 2, y + h / 2, x - 14, y + h / 2, { f: 1 });
      }
    });
    c += t(240, 196, 'Cada etapa necesita las anteriores. Al cambiar una boquilla se vuelve al paso 2.', { s: 10, c: TENUE });
    MDX.ilus('b-flujo-calibracion', S('b-flujo-calibracion', 'orden de calibración de la BIG-Meter V4', '0 0 480 205', c));
  })();

  /* 2 · Bed Tilt frente a compensación por malla */
  (function () {
    var c = '';
    // Panel izquierdo: Bed Tilt
    c += t(120, 18, 'Bed Tilt (corrección mecánica)', { b: 1 });
    c += '<path d="M30 112L210 92L210 102L30 122z" fill="' + CAMA + '" stroke="currentColor" stroke-width="1"/>';
    c += linea(30, 107, 210, 107, { c: OK, d: '5 4' }) + t(214, 111, 'referencia', { a: 'start', s: 9, c: OK });
    c += linea(44, 122, 44, 186, { w: 3, c: TENUE }) + linea(196, 101, 196, 186, { w: 3, c: TENUE });
    c += linea(60, 150, 60, 124, { c: OK, f: 1 }) + linea(180, 116, 180, 142, { c: MAL, f: 1 });
    c += t(44, 200, 'motor Z', { s: 9 }) + t(196, 200, 'motor Z', { s: 9 });
    c += t(120, 60, 'Cada motor Z sube o baja', { s: 10 }) + t(120, 73, 'hasta dejar la cama paralela', { s: 10 });
    // separador
    c += linea(240, 30, 240, 200, { c: TENUE, d: '3 4', w: 1 });
    // Panel derecho: compensación
    c += t(360, 18, 'Compensación (por software)', { b: 1 });
    c += '<path d="M260 120Q285 106 310 120T360 120T410 120T460 120L460 134L260 134z" fill="' + CAMA + '" stroke="currentColor" stroke-width="1"/>';
    c += '<path d="M260 104Q285 90 310 104T360 104T410 104T460 104" stroke="' + T0C + '" stroke-width="1.6" stroke-dasharray="5 3"/>';
    c += boquilla(335, 104, T0C);
    c += t(360, 160, 'La malla guarda la altura de cada punto', { s: 10 }) + t(360, 173, 'y el eje Z sigue esa forma al imprimir.', { s: 10 });
    c += t(360, 192, 'La cama no cambia físicamente.', { s: 10, c: TENUE });
    MDX.ilus('b-tilt-vs-malla', S('b-tilt-vs-malla', 'Bed Tilt frente a compensación de la cama', '0 0 480 210', c));
  })();

  /* 3 · Offsets de T1 respecto de T0 */
  (function () {
    var c = '';
    // Vista lateral (Z)
    c += t(130, 16, 'Vista lateral: alturas (Z)', { b: 1 });
    c += '<rect x="20" y="178" width="230" height="10" rx="2" fill="' + CAMA + '"/>' + t(135, 202, 'cama', { s: 9 });
    c += boquilla(70, 146, T0C) + t(70, 98, 'T0', { b: 1, c: T0C });
    // BLTouch con el pin tocando la cama
    c += caja(98, 112, 18, 30, { r: 3, f: SUP }) + linea(107, 142, 107, 178, { w: 2 }) + t(107, 106, 'BLTouch', { s: 9 });
    c += linea(70, 146, 40, 146, { c: TENUE, d: '3 3', w: 1 }) + linea(36, 148, 36, 176, { c: T0C, f: 1, i: 1 });
    c += t(30, 166, 'G31 Z', { a: 'end', s: 9, c: T0C });
    c += boquilla(200, 154, T1C) + t(200, 106, 'T1', { b: 1, c: T1C });
    c += linea(70, 146, 236, 146, { c: TENUE, d: '3 3', w: 1 }) + linea(232, 147, 232, 153, { c: T1C, w: 2 });
    c += t(240, 140, 'G10 P1 Z', { a: 'start', s: 9, c: T1C });
    c += t(240, 152, '(respecto de T0)', { a: 'start', s: 8, c: T1C });
    // separador
    c += linea(300, 26, 300, 200, { c: TENUE, d: '3 4', w: 1 });
    // Vista superior (X, Y)
    c += t(390, 16, 'Vista superior: X e Y', { b: 1 });
    c += '<circle cx="360" cy="130" r="7" fill="' + T0C + '" stroke="currentColor"/>' + t(360, 152, 'T0', { b: 1, c: T0C, s: 10 });
    c += '<circle cx="420" cy="80" r="7" fill="' + T1C + '" stroke="currentColor"/>' + t(436, 74, 'T1', { b: 1, c: T1C, s: 10, a: 'start' });
    c += linea(360, 130, 420, 130, { c: TENUE, d: '3 3', w: 1 }) + linea(420, 130, 420, 80, { c: TENUE, d: '3 3', w: 1 });
    c += linea(362, 170, 418, 170, { f: 1, i: 1 }) + t(390, 184, 'X: G10 P1 X…', { s: 9 });
    c += linea(450, 128, 450, 82, { f: 1, i: 1 }) + t(456, 108, 'Y (eje U):', { a: 'start', s: 9 }) + t(456, 120, 'M208 S0 U…', { a: 'start', s: 9 });
    c += t(390, 40, 'Ambas boquillas deben depositar', { s: 9, c: TENUE }) + t(390, 51, 'el material en el mismo punto', { s: 9, c: TENUE });
    MDX.ilus('b-offsets-idex', S('b-offsets-idex', 'offsets de T1 respecto de T0', '0 0 520 210', c));
  })();

  /* 4 · Z offset frente a nivelación / compensación */
  (function () {
    var c = '';
    c += t(120, 18, 'Z offset: dónde empieza la boquilla', { b: 1 });
    c += '<rect x="20" y="150" width="200" height="10" rx="2" fill="' + CAMA + '"/>';
    c += boquilla(90, 140, T0C);
    c += caja(126, 92, 16, 28, { r: 3 }) + linea(134, 120, 134, 150, { w: 2 }) + t(134, 86, 'BLTouch', { s: 9 });
    c += linea(60, 141, 60, 149, { c: OK, w: 2 }) + t(56, 136, 'primera capa', { a: 'end', s: 9, c: OK });
    c += t(120, 182, 'Distancia boquilla–disparo del BLTouch', { s: 10 }) + t(120, 195, '(G31 Z, 1 a 3 mm)', { s: 10, c: TENUE });
    c += linea(240, 30, 240, 200, { c: TENUE, d: '3 4', w: 1 });
    c += t(360, 18, 'Nivelación y compensación: forma de la cama', { b: 1 });
    c += '<path d="M262 128L462 112L462 122L262 138z" fill="' + CAMA + '" stroke="currentColor" stroke-width="1"/>';
    c += linea(262, 125, 462, 125, { c: OK, d: '5 4' });
    c += linea(276, 160, 276, 140, { c: MAL, f: 1 }) + linea(448, 92, 448, 110, { c: MAL, f: 1 });
    c += t(360, 76, 'Inclinación y ondulaciones de la cama', { s: 10 });
    c += t(360, 182, 'Bed Tilt (motores Z) y malla (software)', { s: 10 }) + t(360, 195, 'No cambian el Z offset', { s: 10, c: TENUE });
    MDX.ilus('b-zoffset-nivelacion', S('b-zoffset-nivelacion', 'Z offset frente a nivelación de la cama', '0 0 480 205', c));
  })();

  /* 5 · Ejes de la BIG-Meter V4 con IDEX (vista superior esquemática) */
  (function () {
    var c = '';
    c += '<rect x="60" y="30" width="340" height="170" rx="4" fill="' + SUP + '" stroke="currentColor" stroke-width="1.2"/>';
    c += t(230, 22, 'ATRÁS', { s: 9, c: TENUE }) + t(230, 216, 'FRENTE (puertas)', { s: 9, c: TENUE });
    // guías X atrás y adelante
    c += linea(60, 40, 400, 40, { w: 3, c: TENUE }) + linea(60, 190, 400, 190, { w: 3, c: TENUE });
    c += t(406, 44, 'guía X trasera (X-B)', { a: 'start', s: 9 }) + t(406, 194, 'guía X delantera (X-F)', { a: 'start', s: 9 });
    // viga (perfil del eje Y)
    c += '<rect x="214" y="34" width="16" height="162" rx="2" fill="' + CAMA + '" stroke="currentColor" stroke-width="1"/>';
    c += linea(170, 115, 120, 115, { f: 1 }) + linea(274, 115, 324, 115, { f: 1 }) + t(147, 108, 'X', { b: 1 }) + t(298, 108, 'X', { b: 1 });
    // cabezales
    c += caja(204, 150, 36, 24, { f: T0C, r: 4 }) + t(222, 166, 'T0', { c: '#FFFFFF', b: 1 });
    c += caja(204, 56, 36, 24, { f: T1C, r: 4 }) + t(222, 72, 'T1', { c: '#FFFFFF', b: 1 });
    c += linea(254, 176, 254, 140, { c: T0C, f: 1, i: 1 }) + t(260, 162, 'Y (T0)', { a: 'start', s: 10, c: T0C });
    c += linea(254, 84, 254, 52, { c: T1C, f: 1, i: 1 }) + t(260, 72, 'U (T1)', { a: 'start', s: 10, c: T1C });
    // husillos Z en las esquinas
    [[76, 54], [384, 54], [76, 176], [384, 176]].forEach(function (p) { c += '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="6" fill="none" stroke="currentColor"/><circle cx="' + p[0] + '" cy="' + p[1] + '" r="1.8" fill="currentColor"/>'; });
    c += t(10, 120, 'Z: cama', { a: 'start', s: 9 }) + t(10, 132, '(4 husillos)', { a: 'start', s: 9 });
    // origen
    c += '<circle cx="66" cy="184" r="4" fill="' + OK + '"/>' + linea(64, 206, 66, 190, { c: OK, w: 1 }) + t(10, 214, 'Referencia delantera izquierda', { a: 'start', s: 9, c: OK });
    MDX.ilus('b-ejes-idex', S('b-ejes-idex', 'ejes X, Y, U y Z de la BIG-Meter V4 con IDEX', '0 0 520 222', c));
  })();

  /* 6 · Zonas de trabajo y márgenes a lo largo de Y (ejemplo de Modix, no a escala) */
  (function () {
    var c = '';
    c += t(250, 16, 'Márgenes de colocación a lo largo de Y (ejemplo de Modix)', { b: 1 });
    c += t(150, 36, '◀ FRENTE', { a: 'start', s: 9, c: TENUE }) + t(470, 36, 'ATRÁS ▶', { a: 'end', s: 9, c: TENUE });
    var filas = [['Ambos cabezales', 75, 50], ['Solo T0', 25, 55], ['Solo T1', 80, 0]];
    filas.forEach(function (f, i) {
      var y = 52 + i * 46, x0 = 150, ancho = 320, k = 1.1; // 1,1 px por mm (esquema)
      var fr = f[1] * k, at = f[2] * k;
      c += t(10, y + 16, f[0], { a: 'start', s: 10, b: 1 });
      c += '<rect x="' + x0 + '" y="' + y + '" width="' + ancho + '" height="22" rx="3" fill="' + SUP + '" stroke="currentColor" stroke-width="1"/>';
      if (fr) c += '<rect x="' + x0 + '" y="' + y + '" width="' + fr + '" height="22" rx="3" fill="' + MAL + '" fill-opacity="0.25" stroke="none"/>' + t(x0 + fr / 2, y + 15, f[1] + ' mm', { s: 9 });
      if (at) c += '<rect x="' + (x0 + ancho - at) + '" y="' + y + '" width="' + at + '" height="22" rx="3" fill="' + MAL + '" fill-opacity="0.25" stroke="none"/>' + t(x0 + ancho - at / 2, y + 15, f[2] + ' mm', { s: 9 });
      else c += t(x0 + ancho - 4, y + 15, '0 mm', { a: 'end', s: 9 });
      c += t(x0 + fr + (ancho - fr - at) / 2, y + 15, 'zona para la pieza', { s: 9, c: OK });
    });
    c += t(250, 196, 'Medidas de los dibujos de Modix para 650 mm. En la Big Meter: Y útil 925 mm con dos cabezales y 970 mm con uno.', { s: 9, c: TENUE });
    MDX.ilus('b-volumen-idex', S('b-volumen-idex', 'márgenes de colocación y volumen IDEX', '0 0 500 205', c));
  })();
})();
