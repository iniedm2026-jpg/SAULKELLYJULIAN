/* =====================================================================
   Asistente del manual: entiende consultas en lenguaje natural, con
   errores de escritura o palabras coloquiales, y recomienda guías,
   diagnósticos, defectos y capítulos del propio manual.
   - Funciona sin internet: todo se calcula en el navegador.
   - No inventa respuestas: solo enlaza contenido existente del manual.
   - Dictado por voz OPCIONAL (servicio del navegador, con aviso previo).
   - «Escuchar» usa las voces instaladas en el equipo.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.H2S, esc = H.esc, ic = H.icon, W = H.W, norm = H.norm;

  /* ---------- Texto: limpieza, raíces y distancia de edición ---------- */
  const STOP = new Set(('a al algo alguien alguna algun algunos ante antes aqui asi aun cada como con contra cual cuales cuando de del desde donde dos ' +
    'el ella ellas ellos en entre era es esa ese eso esta estan este esto estoy fue ha han hace hacer hago hay la las le les lo los mas me mi mis mucho ' +
    'muy necesito ni nos o os otra otro para pero poco por porque puedo puede pueden que quiero se sea ser sin sobre solo son su sus tambien tengo tiene ' +
    'todo tu un una uno unos unas y ya yo favor ayuda ayudame hola buenas buenos dias tardes noches quisiera saber deberia debo cosa cosas ' +
    'impresora impresoras maquina h2s bambu lab equipo esto eso ahi alli entonces hice hizo pasa pasando sale salio tiene ver veo raro rara raros raras extrano extrana mal bien bueno buena nada siempre nunca vez veces rato poquito demasiado bastante cuanto cuanta lugar parte forma manera tipo usar uso usa sirve funciona funcionar hoy ayer ahora luego despues mientras durante pieza piezas').split(' '));
  STOP.delete('sale'); // «no sale» es significativo
  const words = (s) => norm(s).replace(/[^a-z0-9ñ\s-]/g, ' ').split(/[\s-]+/).filter(Boolean);
  const stem = (w) => {
    if (w.length <= 3) return w;
    let r = w.replace(/(amientos|imientos|amiento|imiento|aciones|uciones|adoras|adores|ciones|mente|acion|ucion|adora|ador|ando|iendo|aron|ieron|ados|adas|idos|idas|ado|ada|ido|ida|cion|ar|er|ir|an|en|es|os|as|a|o|e|s)$/, '');
    if (r.length < 3) r = w.replace(/(es|s)$/, '').replace(/[aeo]$/, '');
    return r.length >= 2 ? r : w;
  };
  const phon = (w) => w.replace(/h/g, '').replace(/qu/g, 'k').replace(/c(?=[aou])/g, 'k').replace(/[zc](?=[ei])/g, 's').replace(/z/g, 's')
    .replace(/v/g, 'b').replace(/ll/g, 'y').replace(/x/g, 'ks').replace(/(.)\1+/g, '$1');
  function dist(a, b, max) { // Damerau-Levenshtein restringida con corte
    const la = a.length, lb = b.length; if (Math.abs(la - lb) > max) return max + 1;
    let p2 = null, p1 = Array.from({ length: lb + 1 }, (_, j) => j);
    for (let i = 1; i <= la; i++) {
      const c = [i]; let mn = i;
      for (let j = 1; j <= lb; j++) {
        let v = Math.min(p1[j] + 1, c[j - 1] + 1, p1[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (p2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, p2[j - 2] + 1);
        c.push(v); if (v < mn) mn = v;
      }
      if (mn > max) return max + 1;
      p2 = p1; p1 = c;
    }
    return p1[lb];
  }

  /* ---------- Conceptos: cómo lo dice la gente → qué buscar en el manual ----------
     t: disparadores (palabras o frases, sin tildes); q: términos del manual;
     go: enlaces preferentes (solo si existen); caps: capítulos relacionados;
     no: palabras que anulan el concepto; nota: aviso que se muestra siempre. */
  const C = [
    { id: 'seguridad', n: 'Seguridad / emergencia', seg: true, t: ['humo', 'fuego', 'llama', 'llamas', 'incendio', 'chispa', 'chispas', 'quemado', 'olor a quemado', 'huele a quemado', 'se quema', 'descarga', 'corrientazo', 'electrocut', 'corto circuito', 'cortocircuito', 'peligro', 'emergencia', 'quemadura', 'me queme', 'derretido el cable'], q: ['seguridad', 'emergencia', 'humo', 'olor a quemado'], go: ['#/cap/2/2.11', '#/cap/2', '#/cap/2/2.10'], caps: [2] },
    { id: 'encendido', n: 'Encendido y apagado', t: ['no prende', 'no enciende', 'no arranca', 'no inicia', 'no carga la pantalla', 'pantalla negra', 'pantalla apagada', 'no hace nada', 'encender', 'prender', 'apagar', 'apagado', 'interruptor', 'llave'], q: ['encendido', 'apagado', 'interruptor', 'llave de seguridad'], go: ['#/diagnostico/no-enciende'], caps: [5] },
    { id: 'extrusion', n: 'Extrusión / boquilla obstruida', t: ['no sale', 'no saca', 'no extruye', 'no echa', 'no hecha', 'no tira', 'no bota', 'tapada', 'tapado', 'tapa la boquilla', 'atascada', 'atascado', 'atasco', 'atora', 'atorado', 'atorada', 'obstruida', 'obstruido', 'obstruccion', 'trabada', 'trabado', 'tranca', 'salta el extrusor', 'hace clic', 'poco plastico', 'falta plastico', 'subextrusion', 'cold pull', 'jalon en frio'], q: ['boquilla', 'extrusor', 'obstruida', 'extruye', 'subextrusion', 'hotend'], go: ['#/diagnostico/no-extruye', '#/defectos?d=obstruida', '#/guia/boquilla-obstruida', '#/guia/cold-pull'], caps: [18, 23], no: ['pieza', 'pantalla'] },
    { id: 'adhesion', n: 'Adhesión a la placa / primera capa', t: ['no pega', 'no se pega', 'no agarra', 'se despega', 'despega', 'se levanta', 'se levantan', 'levanta', 'esquinas', 'se suelta', 'se mueve la pieza', 'se cae la pieza', 'warping', 'adherencia', 'adhesion', 'primera capa', 'pegar', 'pegue'], q: ['adhesion', 'warping', 'primera capa', 'placa', 'limpieza de la placa'], go: ['#/defectos?d=adhesion', '#/defectos?d=warping', '#/defectos?d=primera', '#/guia/optimizar-primera-capa', '#/guia/limpieza-placa-cama'], caps: [11, 16] },
    { id: 'retirar', n: 'Retirar la pieza de la placa', t: ['no sale la pieza', 'saco la pieza', 'quito la pieza', 'sacar la pieza', 'quitar la pieza', 'retirar la pieza', 'pegada la pieza', 'muy pegada'], q: ['retirar la pieza', 'placa', 'enfriamiento'], caps: [11] },
    { id: 'hilos', n: 'Hilos (stringing)', t: ['hilos', 'hilitos', 'hilachas', 'pelos', 'pelitos', 'telarana', 'telaranas', 'babas', 'baba', 'babea', 'chorrea', 'chorreo', 'stringing', 'cabellos'], q: ['stringing', 'hilos', 'retraccion', 'humedad'], go: ['#/defectos?d=stringing'], caps: [16, 17] },
    { id: 'humedad', n: 'Filamento húmedo', t: ['humedo', 'humeda', 'mojado', 'mojada', 'humedad', 'burbujas', 'chisporrotea', 'truena', 'tronidos', 'crujidos', 'cruje', 'estalla', 'estallidos', 'secar', 'secado', 'secador', 'desecante', 'silica', 'vapor'], q: ['humedad', 'secado', 'almacenamiento', 'filamento humedo'], go: ['#/cap/17'], caps: [17] },
    { id: 'ruido', n: 'Ruidos y vibraciones', t: ['ruido', 'ruidos', 'ruidosa', 'suena', 'sonido', 'chirrido', 'chirria', 'rechina', 'cruje el eje', 'vibra', 'vibracion', 'golpe', 'golpes', 'golpetea', 'traqueteo', 'zumbido', 'zumba', 'raspa'], q: ['ruido', 'lubricacion', 'correas', 'ejes', 'ventilador'], caps: [20, 23] },
    { id: 'lubricacion', n: 'Lubricación de ejes', t: ['lubricar', 'lubricacion', 'lubricante', 'aceite', 'aceitar', 'grasa', 'engrasar', 'engrase'], q: ['lubricacion', 'aceite', 'grasa', 'ejes', 'husillos'], go: ['#/guia/lubricacion-ejes', '#/cap/20'], caps: [20] },
    { id: 'limpieza', n: 'Limpieza', t: ['limpiar', 'limpieza', 'limpio', 'sucio', 'sucia', 'polvo', 'mugre', 'residuos', 'basura', 'alcohol', 'isopropilico', 'jabon', 'lavar', 'lavado'], q: ['limpieza', 'limpiar', 'residuos', 'alcohol isopropilico'], caps: [19] },
    { id: 'hotend', n: 'Hotend y boquilla', t: ['hotend', 'hot end', 'boquilla', 'boquillas', 'punta', 'nozzle', 'cambiar boquilla', 'cambiar la punta', 'calentador', 'termistor', 'diametro de boquilla', '0.4', '0.2', '0.6', '0.8'], q: ['hotend', 'boquilla', 'cambio de hotend'], go: ['#/guia/cambio-hotend-oficial', '#/guia/cambio-hotend'], caps: [18], nota: 'calor' },
    { id: 'calibracion', n: 'Calibración', t: ['calibrar', 'calibracion', 'calibre', 'nivelar', 'nivelacion', 'nivel', 'desnivelada', 'altura', 'z offset', 'offset', 'flujo', 'flow', 'resonancia', 'compensacion'], q: ['calibracion', 'nivelacion', 'flujo', 'vibraciones'], go: ['#/cap/10'], caps: [10] },
    { id: 'placa', n: 'Placa y cama caliente', t: ['placa', 'cama', 'plataforma', 'base', 'bandeja', 'pei', 'texturizada', 'lisa', 'cama caliente', 'superficie de impresion'], q: ['placa', 'cama caliente', 'pei'], caps: [11] },
    { id: 'hms', n: 'Códigos de error HMS', t: ['hms', 'codigo', 'codigos', 'error', 'errores', 'alerta', 'alarma', 'mensaje', 'aviso', 'advertencia', 'falla', 'fallo', 'numero raro', 'pita', 'pitido'], q: ['hms', 'codigo', 'error'], go: ['#/diagnostico/hms', '#/diagnostico'], caps: [23] },
    { id: 'laser', n: 'Módulo láser (opcional)', t: ['laser', 'lazer', 'laiser', 'grabar', 'grabado', 'grabadora', 'corte laser', 'cortar madera', 'cortar acrilico', 'gafas laser'], q: ['laser', 'grabado'], go: ['#/cap/27', '#/cap/27/27.16', '#/cap/27/27.15'], caps: [27], nota: 'laser', fuerte: true },
    { id: 'capas', n: 'Capas desplazadas o separadas', t: ['capas', 'se corre', 'corrida', 'corrido', 'desplazada', 'desplazado', 'desplazamiento', 'escalon', 'escalones', 'se separan', 'se raja', 'rajada', 'grietas', 'agrieta', 'delaminacion', 'partida', 'se parte', 'quebradiza', 'debil'], q: ['capas', 'desplazamiento', 'separacion', 'delaminacion'], go: ['#/defectos?d=desplazamiento', '#/defectos?d=separacion'], caps: [16] },
    { id: 'red', n: 'Red y conexión', t: ['wifi', 'wi fi', 'guifi', 'red', 'internet', 'conectar', 'conexion', 'conecta', 'lan', 'cable de red', 'ethernet', 'nube', 'cloud', 'handy', 'celular', 'telefono', 'vincular', 'enlazar', 'no detecta', 'no aparece', 'no la encuentra', 'no la ve'], q: ['red', 'conexion', 'wifi', 'lan', 'bambu studio'], go: ['#/diagnostico/studio-no-detecta', '#/cap/7'], caps: [7], nota: 'red', no: ['filamento', 'bobina'] },
    { id: 'filamento', n: 'Filamento: carga y descarga', t: ['filamento', 'filamentos', 'rollo', 'bobina', 'carrete', 'spool', 'cargar', 'descargar', 'meter el filamento', 'sacar el filamento', 'cambiar color', 'cambiar filamento', 'enredado', 'enredo', 'nudo', 'se rompe el filamento', 'quebrado', 'ams'], q: ['filamento', 'carga', 'descarga', 'bobina', 'AMS'], go: ['#/guia/carga-externa', '#/cap/9'], caps: [8, 9] },
    { id: 'studio', n: 'Bambu Studio y laminado', t: ['studio', 'programa', 'software', 'laminar', 'laminador', 'slicer', 'slicear', 'rebanar', 'stl', '3mf', 'archivo', 'soporte', 'soportes', 'relleno', 'infill', 'perfil', 'perfiles', 'orientar', 'girar la pieza'], q: ['bambu studio', 'laminador', 'soportes', 'perfil'], caps: [12, 13] },
    { id: 'primera', n: 'Primeros pasos', t: ['primera vez', 'primera impresion', 'empezar', 'comenzar', 'principiante', 'novato', 'nuevo', 'primera ves', 'como imprimo', 'como imprimir', 'imprimir algo', 'iniciar'], q: ['primera impresion'], go: ['#/guia/primera-impresion-ams', '#/guia/primera-impresion-externa', '#/guia/primera-impresion', '#/cap/14'], caps: [14] },
    { id: 'desembalaje', n: 'Desembalaje e instalación', t: ['desempacar', 'desembalar', 'desembalaje', 'sacar de la caja', 'abrir la caja', 'instalar la impresora', 'instalacion', 'recien llegada', 'llego la impresora', 'unboxing', 'tornillos de transporte', 'seguros de transporte'], q: ['desembalar', 'fijaciones', 'instalacion'], go: ['#/guia/desembalaje-instalacion', '#/guia/desembalaje-fijaciones', '#/guia/desembalaje-primer-encendido', '#/cap/4'], caps: [4] },
    { id: 'traslado', n: 'Traslado y embalaje', t: ['mover la impresora', 'mover de lugar', 'trasladar', 'traslado', 'transportar', 'transporte', 'mudanza', 'mudar', 'otro edificio', 'otro lugar', 'empacar', 'embalar', 'embalaje', 'guardar en la caja'], q: ['traslado', 'embalaje', 'fijar la cama'], go: ['#/guia/embalaje-traslado', '#/guia/embalaje-traslado-caja'], caps: [4] },
    { id: 'ams', n: 'AMS', t: ['ams', 'ams 2 pro', 'instalar el ams', 'conectar el ams', 'colocar el ams', 'multicolor', 'varios colores'], q: ['AMS', 'ams 2 pro'], go: ['#/guia/ams-conexion', '#/guia/primera-impresion-ams', '#/cap/9'], caps: [9] },
    { id: 'olor', n: 'Olores y ventilación', t: ['olor', 'olores', 'huele', 'apesta', 'gases', 'vapores', 'ventilacion', 'ventilar', 'filtro', 'carbon activado', 'toxico'], q: ['ventilacion', 'filtro', 'abs'], caps: [2, 8, 19] },
    { id: 'mantenimiento', n: 'Mantenimiento preventivo', t: ['mantenimiento', 'mantener', 'preventivo', 'cada cuanto', 'frecuencia', 'calendario', 'revision', 'revisar', 'rutina'], q: ['mantenimiento', 'calendario', 'frecuencia'], go: ['#/mantenimiento', '#/cap/24'], caps: [24] },
    { id: 'calidad', n: 'Acabado y defectos de superficie', t: ['feo', 'fea', 'mal acabado', 'acabado', 'rugoso', 'rugosa', 'aspero', 'superficie', 'lineas', 'rayas', 'marcas', 'ondas', 'olas', 'fantasma', 'ghosting', 'granitos', 'granos', 'manchas', 'agujeros', 'huecos', 'costura', 'zits', 'gotas'], q: ['defecto', 'superficie', 'ghosting', 'manchas', 'costuras', 'agujeros'], go: ['#/defectos', '#/comparador'], caps: [16] },
    { id: 'temperatura', n: 'Temperatura', t: ['temperatura', 'caliente', 'calor', 'frio', 'fria', 'no calienta', 'tarda en calentar', 'se sobrecalienta', 'grados'], q: ['temperatura', 'calentador', 'cama caliente'], caps: [11, 21] },
    { id: 'sensores', n: 'Sensores y cámaras', t: ['sensor', 'sensores', 'camara', 'camaras', 'detector', 'no detecta el filamento', 'runout', 'se acabo el filamento'], q: ['sensor', 'camara'], caps: [21], nota: 'sensores' },
    { id: 'firmware', n: 'Firmware y actualizaciones', t: ['firmware', 'actualizar', 'actualizacion', 'version', 'update', 'software de la impresora'], q: ['firmware', 'actualizacion'], caps: [22] },
    { id: 'repuestos', n: 'Herramientas y repuestos', t: ['repuesto', 'repuestos', 'refaccion', 'comprar', 'consumible', 'consumibles', 'herramienta', 'herramientas', 'llave allen', 'destornillador'], q: ['repuestos', 'herramientas', 'consumibles'], caps: [25] },
    { id: 'pantalla', n: 'Pantalla táctil', t: ['pantalla', 'tactil', 'touch', 'menu', 'menus', 'boton de la pantalla'], q: ['pantalla', 'menu'], caps: [6] },
    { id: 'material', n: 'Elegir material', t: ['pla', 'petg', 'abs', 'asa', 'tpu', 'flexible', 'nylon', 'nailon', 'policarbonato', 'fibra de carbono', 'que material', 'cual material', 'resistente'], q: ['material', 'filamento'], go: ['#/materiales'], caps: [8] }
  ];
  C.forEach((c) => { c.tw = c.t.map((x) => words(x)); c.go = c.go || []; c.caps = c.caps || []; c.no = c.no || []; });

  const NOTAS = {
    seg: '<b class="sig">PELIGRO</b><p>Si hay humo, fuego, chispas u olor a quemado: apague la impresora con el interruptor, desconecte el cable si es seguro hacerlo, aléjese y avise de inmediato al responsable del laboratorio. No abra cubiertas eléctricas ni puentee sensores. Consulte el <a href="#/cap/2">capítulo 2 · Seguridad</a>.</p>',
    calor: '<b class="sig">PRECAUCIÓN</b><p>El hotend, la boquilla y la cama alcanzan temperaturas altas. Siga los avisos de la guía antes de tocarlos.</p>',
    red: '<b class="sig">IMPORTANTE</b><p>Respete la política de seguridad informática de la ACP: no abra puertos, no desactive protecciones ni modifique la red institucional. Para conectar la impresora, coordine con el área de Tecnología.</p>',
    laser: '<b class="sig">NOTA</b><p>El módulo láser es un accesorio opcional que la ACP no ha adquirido. El contenido es informativo para evaluar su compra y operarlo con seguridad.</p>',
    sensores: '<b class="sig">ADVERTENCIA</b><p>No desactive, puentee ni cubra sensores o cámaras de seguridad. Si un sensor falla, siga el diagnóstico y avise al técnico autorizado.</p>'
  };

  /* ---------- Índice enriquecido (se construye una vez) ---------- */
  const DIAG_FOTO = { 'no-enciende': 'enc.interruptor_on', 'no-extruye': 'def.obstruida', 'studio-no-detecta': 'con.studio_dispositivos', hms: 'pt.hms' };
  const PESO = { 'Guías paso a paso': 1.3, 'Diagnóstico': 1.35, 'Defectos de impresión': 1.15, 'Capítulos': 1.05, 'Secciones': 0.9, 'Videos': 0.85, 'Componentes': 0.9, 'Materiales': 0.9, 'Mantenimiento': 0.9, 'Imágenes': 0.35 };
  const ORDEN = ['Diagnóstico', 'Guías paso a paso', 'Defectos de impresión', 'Capítulos', 'Secciones', 'Videos', 'Componentes', 'Mantenimiento', 'Materiales', 'Imágenes'];
  let IDX = null, VOCAB = null, PHON = null, STEMS = null;
  function fotoDe(x) {
    const h = x.href || '';
    let m;
    if ((m = h.match(/^#\/guia\/(.+)$/))) { const g = H.guide(m[1]); return g ? H.guideCover(g) : ''; }
    if ((m = h.match(/^#\/defectos\?d=(.+)$/))) { const d = H.defects.find((y) => y.id === m[1]); return d ? d.foto : ''; }
    if ((m = h.match(/^#\/componentes\?c=(.+)$/))) { const c = H.components.find((y) => y.id === m[1]); return c ? c.foto : ''; }
    if ((m = h.match(/^#\/diagnostico\/(.+)$/))) return DIAG_FOTO[m[1]] || '';
    if ((m = h.match(/^#\/cap\/(\d+)\/([\d.]+)$/))) { const p = H.photosForSection(m[2]); return p.length ? p[0].k : ''; }
    if ((m = h.match(/^#\/cap\/(\d+)$/))) { const c = H.chapterByNum[m[1]]; if (c && c.portada) return c.portada; const p = H.photos.find((y) => parseInt(y.sec, 10) === +m[1] && y.tipo !== 'L'); return p ? p.k : ''; }
    if (x.photo) return x.photo;
    return '';
  }
  function build() {
    IDX = H.searchIndex().filter((x) => x.g !== 'Datos por verificar').map((x) => {
      const tw = words(x.t), kw = words(x.k);
      const gm = (x.href || '').match(/^#\/guia\/(.+)$/), gd = gm && H.guide(gm[1]);
      const laser = /^#\/cap\/27(\/|$)/.test(x.href || '') || !!(gd && +gd.cap === 27) || (x.photo && /^27\./.test((H.P(x.photo) || {}).sec || ''));
      return Object.assign({}, x, { laser, tutorial: !!(gd && !gd.oficial), ts: new Set(tw.map(stem)), ks: new Set(kw.map(stem)), foto: fotoDe(x), thumb: x.g === 'Videos' ? ((H.videos || []).find((v) => '#/videos?v=' + v.id === x.href) || {}).thumb : '' });
    });
    VOCAB = new Set(); PHON = new Map(); STEMS = new Set();
    const add = (w) => { if (w.length < 3 || /^\d+$/.test(w)) return; VOCAB.add(w); STEMS.add(stem(w)); const p = phon(w); if (!PHON.has(p)) PHON.set(p, w); };
    IDX.forEach((x) => { words(x.t).forEach(add); words(x.k).forEach(add); });
    C.forEach((c) => c.tw.forEach((ws) => ws.forEach(add)));
  }

  /* ---------- Corrección ortográfica ---------- */
  function corregir(tok) {
    if (tok.length < 4 || VOCAB.has(tok) || STOP.has(tok) || /\d/.test(tok) || STEMS.has(stem(tok))) return tok; // forma conocida (plural, verbo conjugado)
    const p = phon(tok); if (PHON.has(p)) return PHON.get(p);
    if (tok.length <= 4) return tok; // palabras cortas: solo coincidencia fonética
    const max = tok.length <= 5 ? 1 : tok.length <= 8 ? 2 : 3;
    let best = tok, bd = max + 1;
    VOCAB.forEach((w) => {
      if (Math.abs(w.length - tok.length) > max || w[0] !== tok[0] && bd <= 1) return;
      let d = dist(tok, w, Math.min(max, bd));
      if (w[0] !== tok[0]) d += 0.5; // preferir la misma inicial
      if (d < bd || (d === bd && w.length === tok.length)) { bd = d; best = w; }
    });
    return bd <= max ? best : tok;
  }

  /* ---------- Motor de respuesta ---------- */
  function analizar(q) {
    if (!IDX) build();
    const raw = words(q), fixed = raw.map(corregir);
    const corr = raw.map((w, i) => (w !== fixed[i] ? [w, fixed[i]] : null)).filter(Boolean);
    const txt = ' ' + fixed.join(' ') + ' ', txtS = ' ' + fixed.map(stem).join(' ') + ' ', stems = new Set(fixed.filter((w) => !STOP.has(w) && w.length > 3).map(stem));
    // conceptos
    const con = [];
    C.forEach((c) => {
      if (c.no.some((w) => txt.indexOf(' ' + w + ' ') >= 0)) return;
      let sc = 0;
      c.tw.forEach((ws) => {
        if (ws.length > 1) { if (txt.indexOf(' ' + ws.join(' ') + ' ') >= 0) sc += 2 + ws.length; else if (txtS.indexOf(' ' + ws.map(stem).join(' ') + ' ') >= 0) sc += 1.5 + ws.length; }
        else if (fixed.indexOf(ws[0]) >= 0) sc += 2;
        else if (ws[0].length >= 5 && stems.has(stem(ws[0]))) sc += 1.5;
      });
      if (sc) con.push({ c, sc: sc + (c.fuerte ? 5 : 0) });
    });
    con.sort((a, b) => b.sc - a.sc);
    const top = con.slice(0, 3), conLaser = top.some((t) => t.c.id === 'laser');
    // términos útiles de la consulta (sin palabras vacías)
    const qs = fixed.filter((w) => !STOP.has(w) && w !== 'no' && w.length > 2).map(stem);
    const res = IDX.map((x) => {
      let sc = 0, hits = 0;
      qs.forEach((s) => { if (x.ts.has(s)) { sc += 4; hits++; } else if (x.ks.has(s)) { sc += 1.2; hits++; } });
      if (qs.length > 1 && hits === qs.length) sc += 3;
      top.forEach((t, i) => {
        const w = i === 0 ? 1 : 0.6;
        t.c.q.forEach((term) => { const nt = norm(term); if (x.nt.indexOf(nt) >= 0) sc += 2.5 * w; else if (x.nk.indexOf(nt) >= 0) sc += 0.7 * w; });
        if (x.href && t.c.go.indexOf(x.href) >= 0) sc += (8 - t.c.go.indexOf(x.href)) * w;
        const m = x.href && x.href.match(/^#\/cap\/(\d+)(\/|$)/);
        if (m && t.c.caps.indexOf(+m[1]) >= 0) sc += (m[2] ? 0.6 : 3) * w;
      });
      if (x.laser && !conLaser) sc *= 0.35;
      if (x.tutorial) sc *= 0.8;
      return sc > 0 ? Object.assign({ sc: sc * (PESO[x.g] || 1) }, x) : null;
    }).filter(Boolean).sort((a, b) => b.sc - a.sc);
    // agrupar
    const lim = { 'Guías paso a paso': 4, 'Diagnóstico': 2, 'Defectos de impresión': 4, 'Capítulos': 3, 'Secciones': 3, 'Videos': 2, 'Componentes': 3, 'Mantenimiento': 3, 'Materiales': 3, 'Imágenes': 3 };
    const corte = res.length ? res[0].sc * 0.18 : 0, grupos = {};
    res.forEach((r) => { if (r.sc < corte) return; (grupos[r.g] = grupos[r.g] || []); if (grupos[r.g].length < (lim[r.g] || 3)) grupos[r.g].push(r); });
    return { q, fixed: fixed.join(' '), corr, con: top, res, grupos, mejor: res.find((r) => r.g !== 'Imágenes' && r.g !== 'Secciones') || res[0] };
  }
  H.asistenteAnalizar = analizar;

  /* ---------- Presentación ---------- */
  const TIPO = { 'Guías paso a paso': 'Guía paso a paso', 'Diagnóstico': 'Diagnóstico guiado', 'Defectos de impresión': 'Defecto', 'Capítulos': 'Capítulo', 'Secciones': 'Sección', 'Videos': 'Video', 'Componentes': 'Componente', 'Materiales': 'Material', 'Mantenimiento': 'Mantenimiento', 'Imágenes': 'Imagen' };
  const imgTag = (r) => { const p = r.foto && H.P(r.foto); const src = p ? H.photoSrc(p) : r.thumb; return src ? '<img src="' + esc(src) + '" alt="" loading="lazy">' : '<span class="ar-ico">' + ic(r.icon || 'file') + '</span>'; };
  const link = (r) => (r.photo && !r.href ? 'href="#" data-photo-open="' + esc(r.photo) + '"' : 'href="' + esc(r.href) + '"');
  function respuesta(A) {
    if (!A.res.length) {
      return '<p>No encontré nada en el manual para «' + esc(A.q) + '». Pruebe a describir qué ve en la pieza o en la impresora, por ejemplo: «salen hilos entre las piezas», «la pieza se despega de la placa» o «aparece un código de error».</p>' +
        '<div class="row"><a class="btn sm" href="#/diagnostico">' + ic('pulse', 'sm') + 'Diagnóstico por síntomas</a><a class="btn sm" href="#/defectos">' + ic('grid', 'sm') + 'Galería de defectos</a><a class="btn sm" href="#/indice">' + ic('list', 'sm') + 'Índice</a></div>';
    }
    let h = '';
    if (A.corr.length) h += '<p class="small ar-fix">' + ic('sparkle', 'sm') + ' Entendí: «<b>' + esc(A.fixed) + '</b>» <span class="muted">(corregido: ' + A.corr.map((c) => '<s>' + esc(c[0]) + '</s> → ' + esc(c[1])).join(', ') + ')</span></p>';
    if (A.con.length) h += '<div class="chip-row ar-con"><span class="small muted">Tema:</span>' + A.con.map((t) => '<span class="chip static">' + esc(t.c.n) + '</span>').join('') + '</div>';
    const notas = []; A.con.forEach((t) => { if (t.c.seg) notas.push(['danger', NOTAS.seg]); if (t.c.nota && NOTAS[t.c.nota]) notas.push([t.c.nota === 'laser' ? 'info' : 'warning', NOTAS[t.c.nota]]); });
    notas.slice(0, 2).forEach((n) => { h += '<div class="callout ' + n[0] + '"><div class="ico">' + ic(n[0] === 'info' ? 'info' : 'alert', 'sm') + '</div><div>' + n[1] + '</div></div>'; });
    const b = A.mejor;
    h += '<p>' + (A.con[0] && A.con[0].c.seg ? 'Primero atienda el aviso de seguridad. Después, ' : '') + 'le recomiendo empezar por:</p>' +
      '<a class="ar-best" ' + link(b) + '><span class="ar-img">' + imgTag(b) + '</span><span class="ar-txt"><span class="eyebrow">' + esc(TIPO[b.g] || b.g) + '</span><b>' + esc(b.t) + '</b><span class="small muted">' + esc(b.s || '') + '</span><span class="btn sm primary">' + ic('arrowR', 'sm') + 'Abrir</span></span></a>';
    const resto = ORDEN.filter((g) => A.grupos[g]).map((g) => { const its = A.grupos[g].filter((r) => r !== b); return its.length ? '<div class="ar-group"><div class="ar-gt">' + esc(g) + '</div><div class="ar-list">' + its.map((r) => '<a class="ar-item" ' + link(r) + '><span class="ar-img">' + imgTag(r) + '</span><span class="ar-txt"><b>' + esc(r.t) + '</b><span class="small muted">' + esc(r.s || '') + '</span></span></a>').join('') + '</div></div>' : ''; }).join('');
    if (resto) h += '<details class="ar-more"' + (A.res.length <= 8 ? ' open' : '') + '><summary>También le puede servir</summary>' + resto + '</details>';
    return h;
  }
  const resumenVoz = (A) => !A.res.length ? 'No encontré resultados. Pruebe a describir el problema con otras palabras.'
    : (A.con[0] && A.con[0].c.seg ? 'Atención: si hay humo, fuego o chispas, apague la impresora, aléjese y avise al responsable. ' : '') +
      'Le recomiendo empezar por: ' + A.mejor.t + '. ' + ORDEN.filter((g) => A.grupos[g]).slice(0, 3).map((g) => g + ': ' + A.grupos[g].filter((r) => r !== A.mejor).slice(0, 2).map((r) => r.t).join(', ')).filter((s) => !/: $/.test(s)).join('. ');

  /* ---------- Dictado por voz (opcional) ---------- */
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  let rec = null;
  function avisoVoz(ok) {
    const m = H.modal({ title: 'Dictado por voz', body:
      '<div class="callout warning"><div class="ico">' + ic('alert', 'sm') + '</div><div><b class="sig">IMPORTANTE</b><p>El dictado usa el servicio de reconocimiento de voz del navegador. En Chrome y Edge el audio se envía a servidores externos (Google o Microsoft) para convertirlo en texto, y necesita internet.</p></div></div>' +
      '<ul class="small"><li>Úselo solo si la política de seguridad informática de la ACP lo permite.</li><li>No dicte contraseñas, códigos de vinculación ni datos sensibles.</li><li>El navegador le pedirá permiso para usar el micrófono.</li><li>Si prefiere no usarlo, escriba la consulta: el asistente funciona igual sin internet.</li></ul>' +
      '<div class="row" style="justify-content:flex-end;margin-top:14px"><button class="btn" data-close>Cancelar</button><button class="btn primary" data-voz-ok>' + ic('mic', 'sm') + 'Entendido, activar dictado</button></div>' });
    H.$('[data-voz-ok]', m.el).addEventListener('click', () => { H.store.set('vozAviso', H.today()); m.close(); ok(); });
  }
  function dictar(input, btn, onFinal) {
    if (rec) { try { rec.stop(); } catch (e) { /* ya detenido */ } return; }
    if (!SR) {
      H.modal({ title: 'Dictado no disponible', body: '<p>Este navegador no permite el dictado por voz. Puede usar Chrome o Edge, o escribir la consulta.</p><p class="small muted">También puede usar el dictado del sistema operativo (en Windows, tecla Windows + H) si la política institucional lo permite.</p>' });
      return;
    }
    if (!H.store.get('vozAviso', '')) { avisoVoz(() => dictar(input, btn, onFinal)); return; }
    let fin = '', lang = 'es-PA';
    const ph = input.placeholder;
    function start() {
      rec = new SR(); rec.lang = lang; rec.interimResults = true; rec.maxAlternatives = 1; rec.continuous = false;
      rec.onresult = (e) => { let f = '', t = ''; for (let i = e.resultIndex; i < e.results.length; i++) { if (e.results[i].isFinal) f += e.results[i][0].transcript; else t += e.results[i][0].transcript; } if (f) fin += f; input.value = (fin + ' ' + t).trim(); };
      rec.onerror = (e) => {
        if (e.error === 'language-not-supported' && lang !== 'es-ES') { lang = 'es-ES'; rec = null; start(); return; }
        const M = { 'not-allowed': 'El micrófono está bloqueado. Permita el acceso al micrófono en el navegador o escriba la consulta.', 'service-not-allowed': 'El navegador no permite el servicio de dictado en esta página. Escriba la consulta.', network: 'No hay conexión con el servicio de dictado (necesita internet). Escriba la consulta.', 'no-speech': 'No se escuchó nada. Pulse el micrófono e intente de nuevo.', 'audio-capture': 'No se encontró un micrófono.' };
        if (e.error !== 'aborted') H.toast(M[e.error] || 'No se pudo usar el dictado: ' + e.error);
      };
      rec.onend = () => { if (!rec) return; rec = null; btn.classList.remove('listening'); btn.setAttribute('aria-pressed', 'false'); input.placeholder = ph; if (fin.trim()) onFinal(fin.trim()); };
      try { rec.start(); btn.classList.add('listening'); btn.setAttribute('aria-pressed', 'true'); input.placeholder = 'Escuchando… hable ahora'; }
      catch (er) { rec = null; H.toast('No se pudo iniciar el dictado'); }
    }
    start();
  }

  /* ---------- Widget ---------- */
  const SUG = ['la boquilla no saca plástico', 'la pieza se despega de la cama', 'salen hilitos entre las piezas', 'hace un ruido raro al moverse', 'cada cuánto lubrico los ejes', 'cómo cambio el hotend', 'el filamento está húmedo', 'aparece un código de error', 'cómo hago mi primera impresión', 'no se conecta al wifi'];
  const form = (ph) => '<form class="ask-form" autocomplete="off"><span class="ask-in">' + ic('search', 'sm') + '<input type="search" name="q" placeholder="' + esc(ph) + '" aria-label="Consulta para el asistente" enterkeyhint="search"></span>' +
    '<button type="button" class="icon-btn mic" data-mic aria-pressed="false" title="Dictar por voz (opcional)" aria-label="Dictar por voz">' + ic('mic') + '</button><button type="submit" class="btn primary">' + ic('send', 'sm') + '<span>Buscar</span></button></form>';

  W.asistente = function (el, o) {
    o = o || {};
    if (o.compact) {
      el.innerHTML = form('Ej.: «la impresora no saca plastico» o «se despega la pieza»') +
        '<div class="chip-row ask-sug">' + SUG.slice(0, 5).map((s) => '<button class="chip" data-sug="' + esc(s) + '">' + esc(s) + '</button>').join('') + '</div>';
      const f = H.$('form', el), inp = H.$('input', el);
      const go = (q) => { if (q.trim()) location.hash = '#/asistente?q=' + encodeURIComponent(q.trim()); };
      f.addEventListener('submit', (e) => { e.preventDefault(); go(inp.value); });
      H.$('[data-mic]', el).addEventListener('click', (e) => dictar(inp, e.currentTarget, go));
      el.addEventListener('click', (e) => { const s = e.target.closest('[data-sug]'); if (s) go(s.dataset.sug); });
      return;
    }
    el.innerHTML = '<div class="chat"><div class="chat-log" aria-live="polite"></div>' + form('Escriba su pregunta o describa el problema…') +
      '<p class="small muted chat-note">' + ic('lock', 'sm') + ' La búsqueda se hace en este equipo, sin internet. El dictado por voz es opcional y usa un servicio externo del navegador.' + (H.canSpeak ? ' «Escuchar» usa las voces instaladas en el equipo.' : '') + '</p></div>';
    const log = H.$('.chat-log', el), f = H.$('form', el), inp = H.$('input', el);
    const bot = (html, voz) => {
      const d = document.createElement('div'); d.className = 'msg bot';
      d.innerHTML = '<span class="av">' + ic('sparkle', 'sm') + '</span><div class="bubble">' + html + (voz && H.canSpeak ? '<div class="msg-tools"><button class="btn sm ghost" data-say>' + ic('speaker', 'sm') + 'Escuchar</button></div>' : '') + '</div>';
      if (voz) d.querySelector('[data-say]') && (d.querySelector('[data-say]').dataset.text = voz);
      log.appendChild(d); return d;
    };
    const user = (t) => { const d = document.createElement('div'); d.className = 'msg user'; d.innerHTML = '<div class="bubble">' + esc(t) + '</div>'; log.appendChild(d); };
    function ask(q) {
      q = String(q || '').trim(); if (!q) return;
      user(q); const A = analizar(q); const d = bot(respuesta(A), resumenVoz(A));
      inp.value = ''; H.setHash('#/asistente?q=' + encodeURIComponent(q));
      setTimeout(() => d.scrollIntoView({ block: 'start', behavior: 'smooth' }), 30);
    }
    bot('<p><b>Hola.</b> Cuénteme qué necesita hacer o qué le pasa a la impresora. Puede escribir con sus palabras, aunque tenga errores de ortografía.</p><div class="chip-row">' + SUG.map((s) => '<button class="chip" data-sug="' + esc(s) + '">' + esc(s) + '</button>').join('') + '</div>');
    f.addEventListener('submit', (e) => { e.preventDefault(); ask(inp.value); });
    H.$('[data-mic]', el).addEventListener('click', (e) => dictar(inp, e.currentTarget, ask));
    el.addEventListener('click', (e) => {
      const s = e.target.closest('[data-sug]'); if (s) { ask(s.dataset.sug); return; }
      const v = e.target.closest('[data-say]'); if (v) { H.speak(v.dataset.text, v); return; }
      const p = e.target.closest('[data-photo-open]'); if (p) { e.preventDefault(); H.photoCard(p.dataset.photoOpen); }
    });
    if (o.q) ask(o.q); else setTimeout(() => inp.focus(), 50);
  };
})();
