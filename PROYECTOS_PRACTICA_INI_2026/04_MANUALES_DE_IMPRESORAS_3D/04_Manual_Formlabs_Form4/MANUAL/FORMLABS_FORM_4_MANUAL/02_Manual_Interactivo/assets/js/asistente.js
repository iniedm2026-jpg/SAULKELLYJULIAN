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
  const H = window.FL4, esc = H.esc, ic = H.icon, W = H.W, norm = H.norm;

  /* ---------- Texto: limpieza, raíces y distancia de edición ---------- */
  const STOP = new Set(('a al algo alguien alguna algun algunos ante antes aqui asi aun cada como con contra cual cuales cuando de del desde donde dos ' +
    'el ella ellas ellos en entre era es esa ese eso esta estan este esto estoy fue ha han hace hacer hago hay la las le les lo los mas me mi mis mucho ' +
    'muy necesito ni nos o os otra otro para pero poco por porque puedo puede pueden que quiero se sea ser sin sobre solo son su sus tambien tengo tiene ' +
    'todo tu un una uno unos unas y ya yo favor ayuda ayudame hola buenas buenos dias tardes noches quisiera saber deberia debo cosa cosas ' +
    'impresora impresoras maquina form formlabs equipo esto eso ahi alli entonces hice hizo pasa pasando sale salio tiene ver veo raro rara raros raras extrano extrana mal bien bueno buena nada siempre nunca vez veces rato poquito demasiado bastante cuanto cuanta lugar parte forma manera tipo usar uso usa sirve funciona funcionar hoy ayer ahora luego despues mientras durante pieza piezas').split(' '));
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
    { id: 'seguridad', n: 'Seguridad / emergencia', seg: true, fuerte: true, t: ['humo', 'fuego', 'llama', 'llamas', 'incendio', 'chispa', 'chispas', 'quemado', 'olor a quemado', 'huele a quemado', 'se quema', 'descarga', 'corrientazo', 'electrocut', 'corto circuito', 'cortocircuito', 'cable danado', 'cable pelado', 'explosion'], q: ['seguridad', 'emergencia', 'incendio'], caps: [2], go: ['#/cap/2'] },
    { id: 'quimico', n: 'Contacto con resina o solvente', nota: 'quimico', fuerte: true, t: ['resina en la piel', 'me cayo resina', 'cayo resina en la mano', 'en los ojos', 'en el ojo', 'salpico', 'salpicadura', 'irritacion', 'alergia', 'sarpullido', 'picazon', 'ronchas', 'trague', 'ingeri', 'inhale', 'vapores', 'mareo', 'dolor de cabeza', 'primeros auxilios', 'piel'], q: ['primeros auxilios', 'piel', 'ojos', 'SDS', 'contacto'], caps: [2], go: ['#/cap/2'] },
    { id: 'epp', n: 'Protección personal', t: ['guantes', 'nitrilo', 'gafas', 'lentes de seguridad', 'proteccion', 'epp', 'bata', 'mascarilla', 'respirador'], q: ['guantes', 'nitrilo', 'proteccion ocular', 'EPP'], caps: [2] },
    { id: 'derrame', n: 'Derrame de resina', fuerte: true, t: ['derrame', 'derramo', 'se derramo', 'regue', 'riegue', 'se cayo la resina', 'se volco', 'fuga', 'gotea', 'goteo', 'resina por todas partes', 'resina dentro de la impresora', 'resina debajo del tanque'], q: ['derrame', 'spill', 'limpieza'], caps: [30], go: ['#/guia/derrame', '#/guia/derrame-extenso', '#/cap/30'] },
    { id: 'residuos', n: 'Residuos y eliminación', nota: 'residuos', t: ['desechar', 'botar', 'tirar', 'basura', 'residuos', 'desague', 'fregadero', 'lavamanos', 'eliminar resina', 'ipa usado', 'alcohol usado', 'reciclar', 'cartucho vacio', 'tanque viejo'], q: ['eliminacion', 'residuos', 'disposing', 'normativa'], caps: [2, 17, 33] },
    { id: 'encendido', n: 'Encendido y apagado', t: ['no prende', 'no enciende', 'no arranca', 'no inicia', 'pantalla negra', 'encender', 'prender', 'apagar', 'apagado', 'reiniciar', 'reinicio', 'corte de luz', 'apagon', 'se apago', 'ups'], q: ['encendido', 'apagado', 'alimentacion', 'corte electrico'], caps: [6], go: ['#/guia/encender', '#/guia/apagar', '#/cap/6'] },
    { id: 'pantalla', n: 'Pantalla táctil y configuración', t: ['pantalla tactil', 'touchscreen', 'no responde la pantalla', 'menu', 'menus', 'configuracion', 'ajustes', 'settings', 'idioma', 'nombre de la impresora'], q: ['pantalla tactil', 'touchscreen', 'settings'], caps: [7] },
    { id: 'red', n: 'Red, PreForm y Dashboard', nota: 'red', t: ['wifi', 'wi fi', 'inalambrica', 'red', 'ethernet', 'cable de red', 'internet', 'direccion ip', 'conectar', 'conexion', 'no detecta', 'no aparece', 'no la encuentra', 'dashboard', 'nube', 'remoto', 'remota', 'usb'], q: ['wifi', 'ethernet', 'conexion', 'preform', 'dashboard'], caps: [8], go: ['#/guia/conectar-preform', '#/cap/8'] },
    { id: 'camara', n: 'Cámara', t: ['camara', 'video de la impresion', 'foto de la impresion', 'privacidad', 'time lapse', 'timelapse'], q: ['camara', 'privacidad'], caps: [8, 16] },
    { id: 'adhesion', n: 'La pieza no está en la plataforma', fuerte: true, t: ['no hay pieza', 'no salio nada', 'no imprimio nada', 'plataforma vacia', 'no se pego', 'no se pega', 'se despego', 'se cayo la pieza', 'pieza en el tanque', 'quedo en el tanque', 'se quedo pegada en el tanque', 'falla de adhesion', 'adhesion'], q: ['adhesion', 'plataforma', 'tanque', 'impresion fallida'], caps: [16, 22], go: ['#/guia/diagnosticar-adhesion', '#/guia/retirar-impresion-fallida', '#/guia/imprimir-lamina-limpieza'] },
    { id: 'fallida', n: 'Impresión fallida o restos curados', t: ['fallo la impresion', 'impresion fallida', 'restos', 'pedazos', 'trozos', 'cascaras', 'capa curada', 'lamina de limpieza', 'cleaning sheet', 'hoja de limpieza', 'resina solida en el tanque'], q: ['impresion fallida', 'cleaning sheet', 'restos curados', 'lamina de limpieza'], caps: [16, 25], go: ['#/guia/imprimir-lamina-limpieza', '#/guia/retirar-impresion-fallida'] },
    { id: 'tanque', n: 'Tanque de resina', t: ['tanque', 'cubeta', 'bandeja', 'pelicula', 'film', 'rayado', 'rayada', 'turbio', 'nublado', 'opaco', 'perforado', 'agujero', 'roto', 'arrugas', 'tanque nuevo', 'tanque danado', 'cambiar el tanque', 'vida util del tanque'], q: ['tanque', 'pelicula', 'inspeccion', 'dano', 'desgaste'], caps: [11, 25], go: ['#/guia/inspeccionar-tanque', '#/guia/identificar-tanque-danado', '#/guia/limpiar-tanque'] },
    { id: 'mezclador', n: 'Mezclador', t: ['mezclador', 'mixer', 'agitador', 'mezclador no detectado', 'mezclador bloqueado', 'mezclador atascado', 'el mezclador no se mueve'], q: ['mezclador', 'mixer'], caps: [12, 25], go: ['#/guia/diagnosticar-mezclador', '#/guia/limpiar-mezclador', '#/guia/instalar-mezclador'] },
    { id: 'cartucho', n: 'Cartucho de resina', t: ['cartucho', 'botella', 'valvula', 'no fluye', 'no baja la resina', 'no llega resina', 'no sale resina', 'cartucho vacio', 'se acabo la resina', 'rellenar', 'agitar', 'cartucho no detectado'], q: ['cartucho', 'valvula', 'cartridge'], caps: [10], go: ['#/guia/instalar-cartucho', '#/cap/10'] },
    { id: 'plataforma', n: 'Plataforma de impresión', t: ['plataforma', 'build platform', 'flex', 'paralelismo', 'paralela', 'nivelar', 'nivelacion', 'alinear', 'alineacion', 'desnivelada', 'plataforma no detectada', 'quitar la pieza', 'retirar la pieza', 'despegar la pieza'], q: ['plataforma', 'paralelismo', 'retirar piezas'], caps: [13, 26], go: ['#/guia/ajustar-paralelismo', '#/guia/retirar-piezas', '#/guia/limpiar-plataforma'] },
    { id: 'preform', n: 'PreForm y preparación del modelo', t: ['preform', 'stl', 'obj', '3mf', 'step', 'archivo', 'modelo', 'orientar', 'orientacion', 'girar', 'soportes', 'soporte', 'puntos de soporte', 'hueco', 'vaciar', 'vaciado', 'drenaje', 'orificio', 'ventosa', 'ventosas', 'succion', 'slicer', 'capas', 'altura de capa', 'enviar trabajo', 'imprimir archivo'], q: ['preform', 'soportes', 'orientacion', 'vaciado'], caps: [14], go: ['#/guia/preparar-modelo-preform', '#/guia/orientar-modelo', '#/guia/generar-soportes', '#/guia/piezas-huecas'] },
    { id: 'primera', n: 'Primera impresión', t: ['primera impresion', 'primera vez', 'empezar a imprimir', 'como imprimo', 'iniciar impresion', 'imprimir por primera vez'], q: ['primera impresion'], caps: [15], go: ['#/guia/primera-impresion', '#/cap/15'] },
    { id: 'optica', n: 'Sistema óptico (LPU y Release Texture)', t: ['release texture', 'textura', 'lpu', 'pantalla lcd', 'lcd', 'backlight', 'retroiluminacion', 'optica', 'manchas', 'pixeles muertos', 'franjas', 'lineas en las piezas', 'difusor'], q: ['release texture', 'LPU', 'backlight', 'optica'], caps: [27], go: ['#/guia/limpiar-release-texture', '#/cap/27'] },
    { id: 'lavado', n: 'Lavado de piezas', t: ['lavar', 'lavado', 'form wash', 'ipa', 'alcohol', 'isopropilico', 'solvente', 'tpm', 'washing solution', 'cuanto tiempo lavo', 'tiempo de lavado', 'cambiar el alcohol', 'alcohol sucio', 'saturado'], q: ['lavado', 'form wash', 'IPA', 'solvente'], caps: [17], go: ['#/lavado-curado', '#/guia/usar-form-wash', '#/guia/cambiar-solvente'] },
    { id: 'secado', n: 'Secado de piezas', t: ['secar', 'secado', 'seca', 'aun humeda', 'blanquecina', 'manchas blancas', 'residuo blanco'], q: ['secado', 'secar'], caps: [18], go: ['#/guia/secar-piezas', '#/cap/18'] },
    { id: 'curado', n: 'Poscurado', t: ['curar', 'curado', 'poscurado', 'post curado', 'form cure', 'pegajosa', 'pegajoso', 'pegajosas', 'blanda', 'blando', 'tiempo de curado', 'temperatura de curado', 'sobrecurado', 'amarillenta', 'quebradiza'], q: ['curado', 'form cure', 'poscurado'], caps: [19], go: ['#/lavado-curado', '#/guia/usar-form-cure'] },
    { id: 'acabado', n: 'Retiro de soportes y acabado', t: ['quitar soportes', 'retirar soportes', 'cortar soportes', 'marcas de soporte', 'lijar', 'lija', 'pulir', 'pulido', 'pintar', 'pintura', 'imprimacion', 'finish kit', 'alicate', 'acabado'], q: ['soportes', 'acabado', 'lijado', 'finish kit'], caps: [20], go: ['#/guia/retirar-soportes', '#/guia/configurar-finish-kit', '#/cap/20'] },
    { id: 'dimensional', n: 'Precisión dimensional', t: ['medidas', 'medida', 'tolerancia', 'tolerancias', 'dimensiones', 'dimensional', 'encaje', 'no encaja', 'muy apretado', 'muy flojo', 'ajuste', 'fit tuning', 'precision', 'calibrar', 'calibracion', 'mas grande', 'mas pequena'], q: ['precision dimensional', 'fit tuning', 'calibracion'], caps: [21], go: ['#/guia/fit-tuning', '#/cap/21'] },
    { id: 'defectos', n: 'Defectos de impresión', t: ['defecto', 'defectos', 'capas separadas', 'delaminacion', 'agujeros', 'grietas', 'rajada', 'deformada', 'soportes rotos', 'soporte roto', 'incompleta', 'parcial', 'capas incompletas', 'rugosa', 'mala calidad'], q: ['defecto', 'calidad', 'fallo de impresion'], caps: [22], go: ['#/defectos', '#/cap/22'] },
    { id: 'mantenimiento', n: 'Mantenimiento preventivo', t: ['mantenimiento', 'cada cuanto', 'frecuencia', 'calendario', 'programa de mantenimiento', 'limpieza periodica', 'limpiar la impresora', 'filtro', 'malla', 'ventilador', 'cubierta'], q: ['mantenimiento', 'limpieza', 'programa'], caps: [23, 24], go: ['#/mantenimiento', '#/guia/mantenimiento-preventivo', '#/cap/23'] },
    { id: 'ejez', n: 'Eje Z y mecánica', t: ['eje z', 'husillo', 'tornillo', 'lubricar', 'lubricacion', 'lubricante', 'grasa', 'engrasar', 'ruido', 'ruidos', 'chirrido', 'rechina', 'vibra', 'golpe', 'golpeteo', 'traba', 'trabado'], q: ['eje z', 'husillo', 'lubricacion', 'mecanico'], caps: [28], go: ['#/guia/limpiar-husillo-z', '#/cap/28'] },
    { id: 'firmware', n: 'Firmware', t: ['firmware', 'actualizar', 'actualizacion', 'update', 'version', 'nueva version'], q: ['firmware', 'actualizacion'], caps: [32], go: ['#/guia/actualizar-firmware', '#/cap/32'] },
    { id: 'error', n: 'Mensajes de error', t: ['error', 'mensaje', 'mensaje de error', 'alerta', 'aviso en la pantalla', 'codigo', 'advertencia en pantalla', 'dice error'], q: ['error', 'mensaje'], caps: [31], go: ['#/errores', '#/diagnostico'] },
    { id: 'resinas', n: 'Resinas y materiales', t: ['resina', 'resinas', 'material', 'materiales', 'grey', 'gris', 'clear', 'transparente', 'black', 'negra', 'white', 'blanca', 'tough', 'rigid', 'durable', 'flexible', 'elastic', 'high temp', 'flame retardant', 'castable', 'cual resina', 'que material', 'open material'], q: ['resina', 'material'], caps: [9], go: ['#/materiales', '#/cap/9'] },
    { id: 'temperatura', n: 'Condiciones ambientales', t: ['temperatura ambiente', 'aire acondicionado', 'frio', 'calor', 'humedad ambiente', 'ubicacion', 'donde coloco', 'espacio de trabajo', 'ventilacion del cuarto'], q: ['temperatura', 'espacio de trabajo', 'condiciones ambientales'], caps: [5, 3] },
    { id: 'tecnico', n: 'Reparaciones', nota: 'tecnico', t: ['reemplazar la lpu', 'cambiar la lpu', 'placa base', 'motherboard', 'fuente de poder', 'power supply', 'bisagra', 'reparar', 'reparacion', 'abrir la impresora', 'desarmar', 'garantia'], q: ['reemplazo', 'tecnico autorizado'], caps: [33, 35] },
    { id: 'soporte', n: 'Soporte técnico', t: ['soporte', 'soporte tecnico', 'contactar formlabs', 'llamar a formlabs', 'ticket', 'servicio tecnico', 'ayuda de formlabs', 'registros de diagnostico', 'logs'], q: ['soporte', 'contacto'], caps: [35], go: ['#/guia/solicitar-soporte', '#/cap/35'] },
    { id: 'registros', n: 'Registros e inventario', t: ['inventario', 'bitacora', 'registro', 'registrar', 'historial', 'cuantos cartuchos', 'lote', 'vencimiento', 'caducidad', 'control de tanques'], q: ['inventario', 'bitacora', 'registro'], caps: [34], go: ['#/inventario', '#/bitacora', '#/tanques'] }
  ];
  C.forEach((c) => { c.tw = c.t.map((x) => words(x)); c.go = c.go || []; c.caps = c.caps || []; c.no = c.no || []; });

  const NOTAS = {
    seg: '<b class="sig">PELIGRO</b><p>Si hay humo, fuego, chispas u olor a quemado: si es seguro hacerlo, detenga la impresión y apague el equipo; aléjese y avise de inmediato al responsable del laboratorio. No abra cubiertas ni intente reparar el equipo. Siga el plan de emergencia del edificio.</p>',
    quimico: '<b class="sig">ADVERTENCIA</b><p>Resina en la piel: lave con abundante agua y jabón; no use alcohol isopropílico (IPA) ni solventes sobre la piel. En los ojos: enjuague con agua durante varios minutos y busque atención médica si la irritación persiste. Siga siempre la SDS del material (capítulo 2) y avise al responsable.</p>',
    residuos: '<b class="sig">AVISO</b><p>No vierta resina líquida, IPA contaminado ni soluciones de lavado en el fregadero, el suelo o los desagües. La resina curada tampoco es automáticamente residuo ordinario: gestione los residuos según la normativa aplicable y el procedimiento institucional (capítulo 2).</p>',
    red: '<b class="sig">IMPORTANTE</b><p>Respete la política de seguridad informática de la ACP: no conecte la impresora a redes, a Dashboard ni a servicios en la nube sin autorización, y no publique direcciones IP, nombres de red, contraseñas ni números de serie.</p>',
    tecnico: '<b class="sig">ADVERTENCIA</b><p>Las reparaciones internas (LPU, retroiluminación, placa base, fuente de alimentación, bisagras, etc.) corresponden a un técnico autorizado o al soporte oficial de Formlabs. El operador no debe abrir el equipo.</p>'
  };

  /* ---------- Índice enriquecido (se construye una vez) ---------- */
  const PESO = { 'Guías paso a paso': 1.3, 'Diagnóstico': 1.3, 'Mensajes de error': 1.2, 'Defectos de impresión': 1.1, 'Capítulos': 1.05, 'Secciones': 1.0, 'Videos': 0.8, 'Componentes': 0.9, 'Resinas': 0.95, 'Herramientas y repuestos': 0.8, 'Mantenimiento': 0.9, 'Lavado y curado': 1.0, 'Fotografías': 0.3 };
  const ORDEN = ['Diagnóstico', 'Guías paso a paso', 'Mensajes de error', 'Defectos de impresión', 'Secciones', 'Capítulos', 'Videos', 'Componentes', 'Mantenimiento', 'Resinas', 'Lavado y curado', 'Herramientas y repuestos', 'Fotografías'];
  let IDX = null, VOCAB = null, PHON = null, STEMS = null;
  function fotoDe(x) {
    if (H.itemFoto) return H.itemFoto(x);
    const h = x.href || '', F = (arr, id) => { const o = (arr || []).find((y) => y.id === id); return o ? o.foto : ''; };
    let m;
    if ((m = h.match(/^#\/guia\/(.+)$/))) { const g = H.guide(m[1]); return g ? H.guideCover(g) : ''; }
    if ((m = h.match(/^#\/defectos\?d=(.+)$/))) return F(H.defects, m[1]);
    if ((m = h.match(/^#\/componentes\?c=(.+)$/))) return F(H.components, m[1]);
    if ((m = h.match(/^#\/materiales\?m=(.+)$/))) return F(H.materials, m[1]);
    if ((m = h.match(/^#\/errores\?e=(.+)$/))) return F(H.errors, m[1]);
    if ((m = h.match(/^#\/herramientas\?t=(.+)$/))) return F(H.tools, m[1]);
    if ((m = h.match(/^#\/cap\/(\d+)\/([\d.]+)$/))) { const p = H.photosForSection(m[2]).filter((y) => !y.pend); return p.length ? p[0].c : ''; }
    if ((m = h.match(/^#\/cap\/(\d+)$/))) { const c = H.chapterByNum[m[1]]; if (c && c.portada) return c.portada; const p = (H.photos || []).find((y) => !y.pend && (y.usos || []).some((u) => parseInt(u, 10) === +m[1])); return p ? p.c : ''; }
    if (x.photo) return x.photo;
    return '';
  }

  function build() {
    IDX = H.searchIndex().filter((x) => x.g !== 'Datos por verificar').map((x) => {
      const tw = words(x.t), kw = words(x.k);
      const gm = (x.href || '').match(/^#\/guia\/(.+)$/), gd = gm && H.guide(gm[1]);
      return Object.assign({}, x, { tutorial: false, ts: new Set(tw.map(stem)), ks: new Set(kw.map(stem)), foto: fotoDe(x), thumb: x.g === 'Videos' ? ((H.videos || []).find((v) => '#/videos?v=' + v.id === x.href) || {}).thumb : '' });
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
    const top = con.slice(0, 3);
    // términos útiles de la consulta (sin palabras vacías)
    const qs = fixed.filter((w) => !STOP.has(w) && w !== 'no' && w.length > 2).map(stem);
    // Relevancia del buscador (BM25F con sinónimos): se suma a la puntuación por conceptos.
    const BM = new Map();
    if (H.buscar) { const b = H.buscar(fixed.join(' ') + ' ', true).res; if (b.length) b.forEach((r) => BM.set(r.g + '|' + r.href + '|' + r.t, r.sc / b[0].sc)); }
    const res = IDX.map((x) => {
      let sc = 6 * (BM.get(x.g + '|' + x.href + '|' + x.t) || 0), hits = 0;
      qs.forEach((s) => { if (x.ts.has(s)) { sc += 4; hits++; } else if (x.ks.has(s)) { sc += 1.2; hits++; } });
      if (qs.length > 1 && hits === qs.length) sc += 3;
      top.forEach((t, i) => {
        const w = i === 0 ? 1 : 0.6;
        t.c.q.forEach((term) => { const nt = norm(term); if (x.nt.indexOf(nt) >= 0) sc += 2.5 * w; else if (x.nk.indexOf(nt) >= 0) sc += 0.7 * w; });
        if (x.href && t.c.go.indexOf(x.href) >= 0) sc += (8 - t.c.go.indexOf(x.href)) * w;
        const m = x.href && x.href.match(/^#\/cap\/(\d+)(\/|$)/);
        if (m && t.c.caps.indexOf(+m[1]) >= 0) sc += (m[2] ? 0.6 : 3) * w;
      });
      if (x.tutorial) sc *= 0.8;
      return sc > 0 ? Object.assign({ sc: sc * (PESO[x.g] || 1) }, x) : null;
    }).filter(Boolean).sort((a, b) => b.sc - a.sc);
    // agrupar
    const lim = { 'Guías paso a paso': 4, 'Diagnóstico': 2, 'Mensajes de error': 3, 'Defectos de impresión': 3, 'Capítulos': 3, 'Secciones': 4, 'Videos': 2, 'Componentes': 3, 'Mantenimiento': 3, 'Resinas': 3, 'Herramientas y repuestos': 2, 'Lavado y curado': 2, 'Fotografías': 2 };
    const corte = res.length ? res[0].sc * 0.18 : 0, grupos = {};
    res.forEach((r) => { if (r.sc < corte) return; (grupos[r.g] = grupos[r.g] || []); if (grupos[r.g].length < (lim[r.g] || 3)) grupos[r.g].push(r); });
    return { q, fixed: fixed.join(' '), corr, con: top, res, grupos, mejor: res.find((r) => r.g !== 'Fotografías') || res[0] };
  }
  H.asistenteAnalizar = analizar;

  /* ---------- Presentación ---------- */
  const TIPO = { 'Guías paso a paso': 'Guía paso a paso', 'Diagnóstico': 'Diagnóstico guiado', 'Defectos de impresión': 'Defecto', 'Capítulos': 'Capítulo', 'Secciones': 'Sección', 'Videos': 'Video', 'Componentes': 'Componente', 'Materiales': 'Material', 'Mantenimiento': 'Mantenimiento', 'Lavado y curado': 'Lavado y curado', 'Imágenes': 'Imagen' };
  const imgTag = (r) => { const p = r.foto && (H.refPhoto ? H.refPhoto(r.foto) : H.P(r.foto)); const src = p ? H.photoThumb(p) : r.thumb; return src ? '<img src="' + esc(src) + '" alt="" loading="lazy">' : '<span class="ar-ico">' + ic(r.icon || 'file') + '</span>'; };
  const link = (r) => (r.photo && !r.href ? 'href="#" data-photo-open="' + esc(r.photo) + '"' : 'href="' + esc(r.href) + '"');
  /* Explicación a partir del contenido documentado del mejor resultado: qué es, procedimiento, avisos, capítulo, fuente y autorización. */
  const AUTH = (t) => '<span class="tg ' + (/t[ée]cnico/i.test(t || '') ? 'tag-tec' : 'tag-acp') + '">Autorización: ' + esc(t || 'Operador capacitado') + '</span>';
  const fuentes = (us) => (us || []).filter(Boolean).slice(0, 3).map((u) => H.extLink ? H.extLink(u) : esc(u)).join(' · ');
  function explica(b, A) {
    let m, o = '';
    const h = b.href || '';
    if ((m = h.match(/^#\/guia\/(.+)$/))) {
      const g = H.guide(m[1]); if (!g) return '';
      o = '<p>' + H.tagBadges(g.objetivo || '') + '</p><div class="row">' + AUTH(g.autorizacion) + '<span class="badge">' + ic('clock', 'sm') + esc(g.tiempo || 'No indicado') + '</span><span class="badge">Cap. ' + g.cap + '</span></div>' +
        '<p class="small" style="margin:8px 0 4px"><b>Procedimiento (primeros pasos):</b></p><ol class="small">' + g.pasos.slice(0, 4).map((p) => '<li>' + esc(p.t) + '</li>').join('') + (g.pasos.length > 4 ? '<li class="muted">… ' + (g.pasos.length - 4) + ' pasos más en la guía</li>' : '') + '</ol>' +
        (g.av || []).slice(0, 2).map(W.callout).join('') + '<p class="small muted">Fuente: ' + fuentes(g.fuente) + '</p>';
    } else if ((m = h.match(/^#\/cap\/(\d+)\/([\d.]+)$/))) {
      const c = H.chapterByNum[m[1]], sc = c && c.secciones.find((x) => x.id === m[2]); if (!sc) return '';
      o = (sc.p ? '<p>' + H.tagBadges(sc.p) + '</p>' : '') + '<ul class="small">' + (sc.items || []).slice(0, 5).map((it) => '<li>' + H.tagBadges(it) + '</li>').join('') + '</ul>' + (sc.av || []).slice(0, 2).map(W.callout).join('') +
        '<p class="small muted">Capítulo ' + c.n + ' · ' + esc(c.titulo) + (sc.fuentes && sc.fuentes.length ? ' · Fuente: ' + fuentes(sc.fuentes) : '') + '</p>';
    } else if ((m = h.match(/^#\/errores\?e=(.+)$/))) {
      const e = (H.errors || []).find((x) => x.id === m[1]); if (!e) return '';
      o = '<p><b class="mono">«' + esc(e.en) + '»</b> — ' + H.tagBadges(e.significado || '') + '</p><ol class="small">' + (e.procedimiento || []).slice(0, 4).map((p) => '<li>' + H.tagBadges(p) + '</li>').join('') + '</ol>' + W.callout({ nivel: 'ADVERTENCIA', txt: 'Contacte al soporte: ' + (e.soporte || 'si el mensaje persiste.') }) + '<p class="small muted">Fuente: ' + fuentes([e.ref]) + '</p>';
    } else if ((m = h.match(/^#\/materiales\?m=(.+)$/))) {
      const r = (H.materials || []).find((x) => x.id === m[1]); if (!r) return '';
      o = '<p>' + H.tagBadges(r.descripcion || '') + '</p><p class="small muted">Lavado y curado: use la tabla oficial del material. Fuente: ' + fuentes([r.tds]) + '</p>';
    } else if ((m = h.match(/^#\/componentes\?c=(.+)$/))) {
      const r = (H.components || []).find((x) => x.id === m[1]); if (!r) return '';
      o = '<p>' + H.tagBadges(r.funcion || '') + '</p>' + ((r.precauciones || []).length ? '<ul class="small">' + r.precauciones.slice(0, 3).map((x) => '<li>' + H.tagBadges(x) + '</li>').join('') + '</ul>' : '') + '<p class="small muted">Fuente: ' + fuentes([r.fuente]) + '</p>';
    } else if (/^#\/diagnostico\//.test(h)) {
      o = '<p class="small">Diagnóstico guiado de preguntas y respuestas. Empieza con una comprobación de seguridad y se detiene si detecta una condición peligrosa.</p>';
    }
    const debil = A.res.length && A.res[0].sc < 5;
    return (o ? '<div class="ar-exp">' + o + '</div>' : '') + (debil ? '<p class="small muted">' + ic('info', 'sm') + ' Coincidencia débil: es posible que el manual no documente exactamente su caso. Si no corresponde, consulte al técnico autorizado o al soporte oficial.</p>' : '');
  }
  function respuesta(A) {
    if (!A.res.length) {
      return '<p>No encontré nada en el manual para «' + esc(A.q) + '». El contenido documentado del manual no es suficiente para responder esa consulta, y el asistente no responde con información que no esté en el manual. Pruebe a describir qué ve, por ejemplo: «no hay pieza en la plataforma», «la película del tanque está turbia» o «aparece un mensaje de error». Si se trata de una falla del equipo, consulte al técnico autorizado o al soporte oficial de Formlabs (capítulo 35).</p>' +
        '<div class="row"><a class="btn sm" href="#/diagnostico">' + ic('pulse', 'sm') + 'Diagnóstico por síntomas</a><a class="btn sm" href="#/defectos">' + ic('grid', 'sm') + 'Galería de defectos</a><a class="btn sm" href="#/errores">' + ic('alert', 'sm') + 'Mensajes de error</a><a class="btn sm" href="#/cap/35">' + ic('help', 'sm') + 'Soporte técnico</a></div>';
    }
    let h = '';
    if (A.corr.length) h += '<p class="small ar-fix">' + ic('sparkle', 'sm') + ' Entendí: «<b>' + esc(A.fixed) + '</b>» <span class="muted">(corregido: ' + A.corr.map((c) => '<s>' + esc(c[0]) + '</s> → ' + esc(c[1])).join(', ') + ')</span></p>';
    if (A.con.length) h += '<div class="chip-row ar-con"><span class="small muted">Tema:</span>' + A.con.map((t) => '<span class="chip static">' + esc(t.c.n) + '</span>').join('') + '</div>';
    const notas = []; A.con.forEach((t) => { if (t.c.seg) notas.push(['danger', NOTAS.seg]); if (t.c.nota && NOTAS[t.c.nota]) notas.push(['warning', NOTAS[t.c.nota]]); });
    notas.slice(0, 2).forEach((n) => { h += '<div class="callout ' + n[0] + '"><div class="ico">' + ic(n[0] === 'info' ? 'info' : 'alert', 'sm') + '</div><div>' + n[1] + '</div></div>'; });
    const b = A.mejor;
    h += '<p>' + (A.con[0] && A.con[0].c.seg ? 'Primero atienda el aviso de seguridad. Después, ' : '') + 'le recomiendo empezar por:</p>' +
      '<a class="ar-best" ' + link(b) + '><span class="ar-img">' + imgTag(b) + '</span><span class="ar-txt"><span class="eyebrow">' + esc(TIPO[b.g] || b.g) + '</span><b>' + esc(b.t) + '</b><span class="small muted">' + esc(b.s || '') + '</span><span class="btn sm primary">' + ic('arrowR', 'sm') + 'Abrir</span></span></a>' + explica(b, A);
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
  const SUG = ['no hay ninguna pieza en la plataforma', 'me cayó resina en la piel', 'cómo limpio el release texture', 'cuánto tiempo lavo y curo Grey Resin', 'el tanque tiene la película turbia', 'error del mezclador', 'cómo cambio el alcohol del Form Wash', 'las piezas quedan pegajosas', 'cómo hago mi primera impresión', 'se derramó resina'];
  const form = (ph) => '<form class="ask-form" autocomplete="off"><span class="ask-in">' + ic('search', 'sm') + '<input type="search" name="q" placeholder="' + esc(ph) + '" aria-label="Consulta para el asistente" enterkeyhint="search"></span>' +
    '<button type="button" class="icon-btn mic" data-mic aria-pressed="false" title="Dictar por voz (opcional)" aria-label="Dictar por voz">' + ic('mic') + '</button><button type="submit" class="btn primary">' + ic('send', 'sm') + '<span>Buscar</span></button></form>';

  W.asistente = function (el, o) {
    o = o || {};
    if (o.compact) {
      el.innerHTML = form('Ej.: «no hay pieza en la plataforma» o «cómo limpio el tanque»') +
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
