/* Ilustraciones educativas propias (prefijo c-): defectos de impresión y apoyo a los capítulos 16–20.
   Son esquemas didácticos, NO fotografías: muestran el principio del defecto, no el aspecto exacto en la BIG-Meter V4.
   Colores mediante variables CSS con valor de respaldo para que funcionen en tema claro y oscuro. */
(function () {
  'use strict';
  var PZ = 'var(--ilus-pieza,#9AA4B2)';      // pieza impresa
  var SP = 'var(--ilus-soporte,#5B9BD5)';    // segundo material / soporte
  var MAL = 'var(--sig-danger,#D32F2F)';     // zona del defecto
  var BIEN = 'var(--sig-ok,#2E7D32)';        // referencia correcta
  var CAMA = 'var(--ilus-cama,#7B828C)';     // cama
  var BOQ = 'var(--brand,#C71924)';          // boquilla
  function S(titulo, cuerpo) {
    return '<svg viewBox="0 0 320 200" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ilustración: ' + titulo + '" ' +
      'font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="none" stroke-linecap="round" stroke-linejoin="round">' +
      cuerpo + '</svg>';
  }
  function cama(y) { return '<rect x="12" y="' + (y || 178) + '" width="296" height="9" rx="2" fill="' + CAMA + '"/>'; }
  function boq(x, y) { // punta de la boquilla en (x, y)
    return '<path d="M' + (x - 12) + ' ' + (y - 34) + 'h24v14l-7 14h-10l-7-14z" fill="' + BOQ + '" stroke="currentColor" stroke-width="1"/>' +
      '<rect x="' + (x - 16) + '" y="' + (y - 50) + '" width="32" height="16" rx="2" fill="' + CAMA + '" stroke="currentColor" stroke-width="1"/>';
  }
  function txt(x, y, t, anchor, color) { return '<text x="' + x + '" y="' + y + '" fill="' + (color || 'currentColor') + '" stroke="none" text-anchor="' + (anchor || 'middle') + '">' + t + '</text>'; }
  function capas(x, y, w, n, h, color) { // bloque de capas apiladas desde y hacia arriba
    var s = ''; for (var i = 0; i < n; i++) s += '<rect x="' + x + '" y="' + (y - (i + 1) * h) + '" width="' + w + '" height="' + (h - 1) + '" rx="' + (h / 2 - 0.5) + '" fill="' + (color || PZ) + '"/>';
    return s;
  }
  function flecha(x1, y1, x2, y2, color) {
    var c = color || MAL; var a = Math.atan2(y2 - y1, x2 - x1), l = 7;
    var p1 = (x2 - l * Math.cos(a - 0.45)).toFixed(1) + ' ' + (y2 - l * Math.sin(a - 0.45)).toFixed(1);
    var p2 = (x2 - l * Math.cos(a + 0.45)).toFixed(1) + ' ' + (y2 - l * Math.sin(a + 0.45)).toFixed(1);
    return '<path d="M' + x1 + ' ' + y1 + 'L' + x2 + ' ' + y2 + 'M' + p1 + 'L' + x2 + ' ' + y2 + 'L' + p2 + '" stroke="' + c + '" stroke-width="2"/>';
  }

  /* ---------- Defectos ---------- */
  MDX.ilus('c-warping', S('esquinas de la pieza levantadas de la cama (warping)',
    cama() + '<path d="M60 150 Q60 172 80 176 L240 176 Q260 172 260 150 L262 112 L58 112 Z" fill="' + PZ + '"/>' +
    '<path d="M58 112 L52 100 M262 112 L268 100" stroke="currentColor"/>' +
    '<path d="M60 150 Q58 168 70 176" stroke="' + MAL + '" stroke-width="3"/><path d="M260 150 Q262 168 250 176" stroke="' + MAL + '" stroke-width="3"/>' +
    flecha(40, 176, 40, 150) + flecha(280, 176, 280, 150) + txt(160, 140, 'Contracción al enfriarse') + txt(160, 196, 'Las esquinas se separan de la cama', 'middle', MAL)));

  MDX.ilus('c-stringing', S('hilos entre dos columnas (stringing)',
    cama() + '<rect x="60" y="70" width="50" height="108" rx="3" fill="' + PZ + '"/><rect x="210" y="70" width="50" height="108" rx="3" fill="' + PZ + '"/>' +
    '<path d="M110 90 Q160 104 210 92 M110 112 Q160 130 210 116 M110 136 Q158 150 210 140 M110 156 Q160 166 210 160" stroke="' + MAL + '" stroke-width="1.2"/>' +
    boq(160, 52) + txt(160, 196, 'Hilos finos en los desplazamientos', 'middle', MAL)));

  MDX.ilus('c-subextrusion', S('subextrusión: líneas delgadas y huecos',
    cama() + capas(70, 178, 180, 4, 10) +
    '<g fill="' + PZ + '">' + [0, 1, 2, 3, 4].map(function (i) { return '<rect x="' + (70 + i * 38) + '" y="125" width="' + (22 - i * 2) + '" height="6" rx="3"/><rect x="' + (78 + i * 36) + '" y="113" width="14" height="5" rx="2.5"/>'; }).join('') + '</g>' +
    '<path d="M70 130h180M70 116h180" stroke="' + MAL + '" stroke-dasharray="3 5"/>' + txt(160, 98, 'Capas incompletas y separadas', 'middle', MAL) +
    txt(160, 196, 'Falta material: huecos entre líneas')));

  MDX.ilus('c-sobreextrusion', S('sobreextrusión: exceso de material',
    cama() + '<g fill="' + PZ + '">' + [0, 1, 2, 3, 4, 5, 6].map(function (i) { return '<rect x="' + (64 - (i % 2) * 4) + '" y="' + (164 - i * 12) + '" width="' + (192 + (i % 2) * 8) + '" height="14" rx="7"/>'; }).join('') + '</g>' +
    '<circle cx="96" cy="88" r="6" fill="' + MAL + '"/><circle cx="214" cy="112" r="5" fill="' + MAL + '"/><circle cx="160" cy="76" r="4" fill="' + MAL + '"/>' +
    txt(160, 60, 'Paredes abultadas, gotas y rebabas', 'middle', MAL) + txt(160, 196, 'Sale más material del necesario')));

  MDX.ilus('c-primera-capa', S('altura de la boquilla en la primera capa: muy baja, correcta y muy alta',
    cama(150) +
    '<g><rect x="22" y="141" width="80" height="9" fill="' + PZ + '"/><path d="M22 141 l6 -6 l6 6 M48 141 l6 -6 l6 6 M74 141 l6 -6 l6 6" stroke="' + MAL + '" stroke-width="1.5"/>' + boq(62, 140) + txt(62, 176, 'Muy baja', 'middle', MAL) + txt(62, 191, 'crestas, raspado') + '</g>' +
    '<g>' + [0, 1, 2, 3].map(function (i) { return '<ellipse cx="' + (128 + i * 22) + '" cy="145" rx="11" ry="5" fill="' + PZ + '"/>'; }).join('') + boq(160, 138) + txt(160, 176, 'Correcta', 'middle', BIEN) + txt(160, 191, 'líneas planas unidas') + '</g>' +
    '<g>' + [0, 1, 2, 3].map(function (i) { return '<circle cx="' + (226 + i * 22) + '" cy="144" r="6" fill="' + PZ + '"/>'; }).join('') + boq(258, 128) + txt(258, 176, 'Muy alta', 'middle', MAL) + txt(258, 191, 'líneas redondas sueltas') + '</g>'));

  MDX.ilus('c-separacion-capas', S('separación entre capas (delaminación)',
    cama() + capas(90, 178, 140, 7, 9) + capas(90, 106, 140, 6, 9) +
    '<path d="M86 112 L234 112" stroke="' + MAL + '" stroke-width="3"/><path d="M90 113 l10 -4 l12 5 l14 -5 l10 4" stroke="' + MAL + '"/>' +
    flecha(250, 90, 250, 60) + flecha(250, 132, 250, 160) + txt(160, 40, 'Las capas no se fundieron entre sí', 'middle', MAL) + txt(160, 196, 'Grieta horizontal a lo largo de una capa')));

  MDX.ilus('c-desplazamiento', S('desplazamiento de capas (layer shift)',
    cama() + capas(70, 178, 120, 8, 9) + capas(110, 106, 120, 7, 9) +
    flecha(196, 115, 230, 115) + '<path d="M190 106 V178" stroke="currentColor" stroke-dasharray="4 4"/>' +
    txt(160, 30, 'La parte superior quedó corrida en X o Y', 'middle', MAL) + txt(160, 196, 'Pérdida de pasos del motor o deslizamiento')));

  MDX.ilus('c-z-banding', S('bandas regulares en el eje Z (Z-banding)',
    cama() + '<path d="M110 178 ' + [0, 1, 2, 3, 4, 5, 6, 7].map(function (i) { return 'Q' + (104 + (i % 2) * 12) + ' ' + (170 - i * 18) + ' 110 ' + (160 - i * 18); }).join(' ') + ' L210 34 ' +
      [7, 6, 5, 4, 3, 2, 1, 0].map(function (i) { return 'Q' + (216 - (i % 2) * 12) + ' ' + (44 + (7 - i) * 18) + ' 210 ' + (52 + (7 - i) * 18); }).join(' ') + ' L210 178 Z" fill="' + PZ + '"/>' +
    '<path d="M90 70 h-18 M90 106 h-18 M90 142 h-18" stroke="' + MAL + '" stroke-width="2"/>' + txt(60, 56, 'Período', 'middle', MAL) + txt(60, 68, 'constante', 'middle', MAL) +
    txt(160, 196, 'Ondas repetidas a la misma distancia en altura')));

  MDX.ilus('c-ghosting', S('ecos después de una esquina (ghosting o ringing)',
    cama() + '<rect x="40" y="60" width="240" height="118" rx="3" fill="' + PZ + '"/>' +
    '<path d="M70 120 h26 v-30 h20 v30 h26" stroke="currentColor" stroke-width="2.5"/>' +
    '<path d="M152 120 h10 M168 120 h8 M182 120 h6 M194 120 h5 M152 90 h10 M168 90 h8 M182 90 h6 M194 90 h5" stroke="' + MAL + '" stroke-width="2"/>' +
    flecha(150, 150, 210, 150, 'currentColor') + txt(180, 166, 'dirección de impresión') + txt(160, 46, 'Repeticiones decrecientes del relieve', 'middle', MAL) + txt(160, 196, 'Vibración tras cambios bruscos de dirección')));

  MDX.ilus('c-elephant-foot', S('pata de elefante: base ensanchada',
    cama() + capas(100, 178, 120, 1, 8) + '<path d="M90 177 Q92 168 100 166 L220 166 Q228 168 230 177 Z" fill="' + MAL + '" opacity=".85"/>' + capas(100, 166, 120, 11, 9) +
    '<path d="M100 60 V178 M220 60 V178" stroke="currentColor" stroke-dasharray="4 4"/>' + flecha(84, 160, 92, 172) + flecha(236, 160, 228, 172) +
    txt(160, 40, 'Las primeras capas sobresalen del contorno', 'middle', MAL) + txt(160, 196, 'Primera capa aplastada o cama demasiado caliente')));

  MDX.ilus('c-grietas', S('grietas verticales en paredes altas',
    cama() + '<rect x="80" y="30" width="160" height="148" rx="3" fill="' + PZ + '"/>' +
    '<path d="M130 32 l6 18 l-7 16 l8 20 l-6 14 M190 60 l-5 16 l7 14 l-6 18" stroke="' + MAL + '" stroke-width="2.5"/>' +
    '<path d="M250 50 q14 10 0 20 q-14 10 0 20" stroke="currentColor"/>' + txt(272, 46, 'aire frío', 'middle') +
    txt(160, 196, 'Enfriamiento desigual: el material se contrae y se abre', 'middle', MAL)));

  MDX.ilus('c-burbujas', S('burbujas y poros en la superficie',
    cama() + '<rect x="50" y="70" width="220" height="108" rx="3" fill="' + PZ + '"/>' +
    [[80, 96, 5], [120, 120, 4], [168, 92, 6], [214, 140, 4], [96, 152, 3], [240, 100, 5], [150, 160, 4], [190, 116, 3]].map(function (c) { return '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="' + c[2] + '" fill="none" stroke="' + MAL + '" stroke-width="2"/>'; }).join('') +
    txt(160, 54, 'Poros, cráteres y chasquidos al extruir', 'middle', MAL) + txt(160, 196, 'Vapor de agua o aire atrapado en el material')));

  MDX.ilus('c-rugosas', S('superficie rugosa o irregular',
    cama() + '<path d="M50 178 V70 ' + [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(function (i) { return 'L' + (50 + i * 22 + 11) + ' ' + (i % 2 ? 66 : 76); }).join(' ') + ' L270 70 V178 Z" fill="' + PZ + '"/>' +
    '<path d="M60 100 l8 4 l-6 6 l10 3 M150 130 l9 -3 l-4 8 l10 2 M220 96 l7 5 l-8 4" stroke="' + MAL + '" stroke-width="2"/>' +
    txt(160, 50, 'Textura áspera, marcas y zonas opacas', 'middle', MAL) + txt(160, 196, 'Temperatura, velocidad, humedad o archivo de baja calidad')));

  MDX.ilus('c-spaghetti', S('spaghetti: filamento extruido en el aire',
    cama() + capas(120, 178, 80, 3, 8) + boq(170, 62) +
    '<path d="M170 64 c-30 20 40 30 0 46 c-40 14 60 20 -10 34 c-50 8 30 18 -40 22 c-30 4 40 6 0 10 M130 120 c30 -10 50 16 80 4 c20 -8 -10 30 30 30" stroke="' + MAL + '" stroke-width="1.6"/>' +
    txt(160, 196, 'La pieza se despegó o se movió y la boquilla sigue extruyendo', 'middle', MAL)));

  MDX.ilus('c-soportes', S('soportes defectuosos bajo un voladizo',
    cama() + '<rect x="60" y="60" width="60" height="118" rx="2" fill="' + PZ + '"/><path d="M120 60 H270 V78 H120 Z" fill="' + PZ + '"/>' +
    '<path d="M150 178 V120 M180 178 V100 M210 178 V128 M240 178 V112" stroke="' + SP + '" stroke-width="5"/>' +
    '<path d="M150 120 l6 -8 M210 128 l-6 -10 M240 112 l4 -10" stroke="' + MAL + '" stroke-width="2"/>' + '<path d="M140 80 q30 18 60 4 q30 -12 70 8" stroke="' + MAL + '" stroke-width="2"/>' +
    txt(205, 46, 'Voladizo caído: soportes cortos o caídos', 'middle', MAL) + txt(160, 196, 'Soportes que no llegan, se despegan o no se pueden retirar')));

  MDX.ilus('c-atascos', S('corte de boquilla obstruida',
    '<rect x="120" y="14" width="80" height="44" rx="3" fill="' + CAMA + '" stroke="currentColor"/>' + txt(160, 40, 'disipador', 'middle') +
    '<rect x="108" y="58" width="104" height="70" rx="4" fill="' + BOQ + '" opacity=".85" stroke="currentColor"/>' + txt(250, 96, 'bloque', 'start') +
    '<path d="M140 128 h40 l-8 24 h-24 z" fill="' + BOQ + '" stroke="currentColor"/>' +
    '<path d="M156 6 V150" stroke="' + PZ + '" stroke-width="7"/>' +
    '<rect x="150" y="92" width="20" height="30" rx="4" fill="' + MAL + '"/>' + flecha(220, 70, 174, 104) + txt(250, 66, 'obstrucción', 'start', MAL) +
    txt(160, 176, 'El filamento no avanza: carbonización, residuos', 'middle', MAL) + txt(160, 192, 'o plástico fundido demasiado arriba (heat creep)')));

  MDX.ilus('c-debiles', S('pieza débil que rompe entre capas',
    cama() + capas(90, 178, 140, 6, 9) + '<path d="M90 124 h140 v-50 h-140 z" fill="none" stroke="currentColor" stroke-dasharray="3 3"/>' +
    '<path d="M100 110 l20 -26 l20 26 l20 -26 l20 26 l20 -26 l20 26" stroke="' + PZ + '" stroke-width="3"/>' +
    '<path d="M86 124 l14 -6 l16 6 l18 -5 l20 5 l16 -6 l20 6 l18 -4" stroke="' + MAL + '" stroke-width="2.5"/>' +
    txt(160, 54, 'Pocas paredes, relleno bajo o mala fusión', 'middle', MAL) + txt(160, 196, 'Rompe con poca carga a lo largo de las capas')));

  MDX.ilus('c-humedad', S('filamento húmedo',
    '<circle cx="90" cy="90" r="56" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="90" cy="90" r="20" fill="none" stroke="currentColor"/>' +
    '<circle cx="90" cy="90" r="40" fill="none" stroke="' + PZ + '" stroke-width="18" opacity=".8"/>' +
    [[150, 50], [164, 76], [146, 110], [170, 130]].map(function (p) { return '<path d="M' + p[0] + ' ' + p[1] + ' q6 8 0 12 q-6 -4 0 -12z" fill="' + SP + '"/>'; }).join('') +
    '<path d="M196 150 h100" stroke="' + PZ + '" stroke-width="7"/>' + [208, 228, 252, 276].map(function (x) { return '<circle cx="' + x + '" cy="150" r="3" fill="' + MAL + '"/>'; }).join('') +
    '<path d="M214 134 q4 -8 0 -16 M244 134 q4 -8 0 -16 M272 134 q4 -8 0 -16" stroke="currentColor"/>' + txt(246, 110, 'vapor') +
    txt(160, 182, 'El material absorbe humedad del ambiente', 'middle', MAL) + txt(160, 196, 'Burbujas, hilos, chasquidos y piezas frágiles')));

  MDX.ilus('c-dimensional', S('defecto dimensional medido con calibrador',
    cama() + '<rect x="90" y="96" width="140" height="82" rx="3" fill="' + PZ + '"/>' +
    '<path d="M90 80 V60 M230 80 V60 M90 70 H230" stroke="currentColor"/>' + flecha(150, 70, 90, 70, 'currentColor') + flecha(170, 70, 230, 70, 'currentColor') +
    txt(160, 52, 'Diseño: 100,0 mm') + txt(160, 132, 'Medido: 99,4 mm', 'middle', MAL) +
    '<path d="M86 96 V178" stroke="' + MAL + '" stroke-dasharray="3 3"/>' + txt(160, 196, 'Contracción, flujo, pata de elefante o escala del archivo')));

  MDX.ilus('c-desalineacion-idex', S('desalineación entre los dos cabezales IDEX',
    cama() + capas(80, 178, 160, 5, 9, PZ) + capas(92, 133, 160, 4, 9, SP) + capas(80, 97, 160, 4, 9, PZ) +
    '<path d="M240 60 V178 M252 60 V178" stroke="' + MAL + '" stroke-dasharray="3 3"/>' + flecha(270, 118, 254, 118) + flecha(222, 118, 238, 118) +
    txt(160, 40, 'Capas de T1 corridas respecto de T0', 'middle', MAL) + txt(110, 196, 'T0', 'middle') + '<rect x="122" y="188" width="10" height="8" fill="' + PZ + '"/>' +
    txt(196, 196, 'T1', 'middle') + '<rect x="208" y="188" width="10" height="8" fill="' + SP + '"/>'));

  MDX.ilus('c-marcas-boquilla', S('marcas de la boquilla inactiva sobre la pieza',
    cama() + '<rect x="60" y="110" width="200" height="68" rx="3" fill="' + PZ + '"/>' + boq(140, 96) + boq(220, 70) +
    '<path d="M220 72 q2 10 -2 18 q-4 10 0 22" stroke="' + SP + '" stroke-width="3"/>' + '<circle cx="218" cy="113" r="5" fill="' + SP + '"/>' +
    '<path d="M90 112 l30 -2 M170 112 l40 -1" stroke="' + MAL + '" stroke-width="2"/>' +
    txt(160, 30, 'Goteo de la boquilla en espera o roce en desplazamientos', 'middle', MAL) + txt(160, 196, 'Rayas, gotas de otro color y marcas superficiales')));

  MDX.ilus('c-colision', S('colisión del cabezal con la pieza',
    cama() + '<path d="M70 178 V110 Q70 100 80 98 L150 92 L160 100 L240 100 L240 178 Z" fill="' + PZ + '"/>' + '<path d="M150 92 l6 -16 l6 18" fill="' + PZ + '" stroke="' + MAL + '" stroke-width="2"/>' +
    boq(196, 82) + '<path d="M152 66 l-10 -8 M160 62 l0 -12 M168 66 l10 -8" stroke="' + MAL + '" stroke-width="2.5"/>' + flecha(240, 70, 214, 70, 'currentColor') +
    txt(160, 30, 'La boquilla golpea un borde levantado o un hilo', 'middle', MAL) + txt(160, 196, 'Puede desprender la pieza, doblar la boquilla o activar sensores')));

  MDX.ilus('c-vibraciones', S('fallos por vibraciones',
    cama() + '<rect x="110" y="70" width="100" height="108" rx="3" fill="' + PZ + '"/>' +
    '<path d="M110 90 q-6 6 0 12 q6 6 0 12 q-6 6 0 12 q6 6 0 12 M210 90 q6 6 0 12 q-6 6 0 12 q6 6 0 12 q-6 6 0 12" stroke="' + MAL + '" stroke-width="2"/>' +
    '<path d="M40 60 q10 -10 0 -20 M52 66 q16 -16 0 -32 M280 60 q-10 -10 0 -20 M268 66 q-16 -16 0 -32" stroke="currentColor"/>' +
    txt(160, 40, 'Equipo o piso que vibra, tornillería floja, correas', 'middle', MAL) + txt(160, 196, 'Superficie ondulada, ruido y pérdida de precisión')));

  MDX.ilus('c-gran-formato', S('riesgos propios de piezas de gran formato',
    cama() + '<path d="M24 172 Q24 150 34 146 L286 146 Q296 150 296 172 Z" fill="' + PZ + '"/>' + '<path d="M24 172 q-2 -14 10 -24 M296 172 q2 -14 -10 -24" stroke="' + MAL + '" stroke-width="3"/>' +
    '<circle cx="70" cy="70" r="26" fill="none" stroke="currentColor" stroke-width="2"/><path d="M70 52 V70 L84 78" stroke="currentColor" stroke-width="2"/>' + txt(70, 112, 'días de impresión') +
    '<path d="M160 50 v70" stroke="' + MAL + '" stroke-width="2"/>' + txt(160, 44, 'gradiente de temperatura', 'middle', MAL) + flecha(160, 70, 160, 120) +
    '<rect x="226" y="54" width="56" height="40" rx="4" fill="none" stroke="currentColor"/><path d="M236 84 V72 M250 84 V64 M264 84 V76" stroke="currentColor" stroke-width="3"/>' + txt(254, 112, 'filamento suficiente') +
    txt(160, 196, 'Contracción en grandes longitudes, tiempo y consumo elevados', 'middle', MAL)));

  /* ---------- Capítulos 16–19 ---------- */
  MDX.ilus('c-flujo-laminado', S('flujo de trabajo desde el modelo hasta la impresión',
    [['Modelo', 'STL / 3MF', 14], ['Laminador', 'perfil Modix', 92], ['Vista previa', 'revisión', 170], ['DWC', 'Jobs / Upload', 248]].map(function (b) {
      return '<rect x="' + b[2] + '" y="70" width="60" height="56" rx="8" fill="none" stroke="currentColor" stroke-width="2"/>' + txt(b[2] + 30, 94, b[0]) + txt(b[2] + 30, 110, b[1]);
    }).join('') + flecha(76, 98, 90, 98, 'currentColor') + flecha(154, 98, 168, 98, 'currentColor') + flecha(232, 98, 246, 98, 'currentColor') +
    '<path d="M278 128 V150 H42 V132" stroke="' + BOQ + '" stroke-width="2" stroke-dasharray="5 4"/>' + txt(160, 168, 'Si la vista previa muestra un problema, se corrige en el laminador', 'middle', BOQ) +
    txt(160, 40, 'Impresión supervisada: referencia de ejes y primera capa presenciales', 'middle')));

  MDX.ilus('c-colocacion-idex', S('franjas utilizables del eje Y según el cabezal en uso (BIG-Meter, perfil IDEX con Y = 1050 mm)',
    '<rect x="60" y="22" width="200" height="150" rx="4" fill="none" stroke="currentColor" stroke-width="2"/>' + txt(160, 16, 'Fondo de la cama (atrás)') + txt(160, 190, 'Frente de la cama') +
    '<rect x="74" y="29" width="40" height="136" fill="' + BIEN + '" opacity=".25"/><path d="M74 29 h40 M74 165 h40" stroke="' + BIEN + '"/>' + txt(94, 100, 'T0', 'middle') + txt(94, 176, '25 mm', 'middle') + txt(94, 36, '55 mm', 'middle') +
    '<rect x="140" y="29" width="40" height="122" fill="' + SP + '" opacity=".3"/>' + txt(160, 100, 'T0+T1', 'middle') + txt(160, 164, '75 mm', 'middle') + txt(160, 42, '50 mm', 'middle') +
    '<rect x="206" y="22" width="40" height="126" fill="' + MAL + '" opacity=".18"/>' + txt(226, 100, 'T1', 'middle') + txt(226, 160, '80 mm', 'middle') + txt(226, 34, '0 mm', 'middle') +
    txt(290, 70, 'Fuera de', 'middle', MAL) + txt(290, 84, 'la franja:', 'middle', MAL) + txt(290, 98, 'riesgo de', 'middle', MAL) + txt(290, 112, 'choque', 'middle', MAL) +
    txt(30, 80, 'Y', 'middle') + flecha(30, 150, 30, 90, 'currentColor')));

  MDX.ilus('c-babystep', S('ajuste fino de Z durante la primera capa (babystepping)',
    cama(160) + '<rect x="40" y="151" width="240" height="9" fill="' + PZ + '"/>' + boq(160, 136) +
    flecha(206, 124, 206, 100, 'currentColor') + flecha(206, 104, 206, 128, 'currentColor') + txt(214, 104, '+ sube la boquilla', 'start') + txt(214, 128, '− baja la boquilla', 'start') +
    txt(160, 30, 'Pantalla: pasos de 0,02 mm · DWC: pasos de 0,05 mm') + txt(160, 186, 'El ajuste no se guarda al reiniciar el equipo', 'middle', MAL)));
})();
