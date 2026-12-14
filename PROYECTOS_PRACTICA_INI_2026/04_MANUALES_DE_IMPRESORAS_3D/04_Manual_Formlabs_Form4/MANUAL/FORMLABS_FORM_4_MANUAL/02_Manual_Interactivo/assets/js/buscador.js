/* =====================================================================
   Buscador del manual Formlabs Form 4 (sin conexión)
   - Índice invertido con raíces del español (limpiar, limpieza, limpio → «limpi»).
   - Sinónimos español/inglés y expresiones («no se pega» → adhesión).
   - Corrección de errores de escritura (fonética y distancia de edición).
   - Autocompletado por prefijo mientras se escribe.
   - Ranking BM25F: título > nombres y códigos > contenido; bonificación por
     frase exacta, por cobertura de la consulta y por código de error exacto.
   - Resultados con miniatura, filtros por tipo y búsquedas recientes
     (guardadas solo en este navegador).
   ===================================================================== */
(function () {
  'use strict';
  const H = window.FL4, $ = H.$, $$ = H.$$, esc = H.esc, norm = H.norm;

  /* ---------- Texto ---------- */
  const STOP = new Set(('no not a al algo alguna alguno algunos ante antes aqui asi aun cada como con contra cual cuales cuando de del desde donde dos el ella ellas ellos en entre era es esa ese eso esta estan este esto estoy fue ha han hace hacer hago hay la las le les lo los mas me mi mis mucho muy necesito ni nos o os otra otro para pero poco por porque puedo puede pueden que quiero se sea ser si sin sobre solo son su sus tambien tengo tiene todo tu un una uno unos unas y ya yo favor ayuda hola quisiera saber deberia debo cosa cosas ' +
    'the of to and or in on for with how what is are do does my an at by from it this that can why when where which').split(' '));
  /* Palabras normalizadas; las compuestas con guion dan sus partes y la forma unida (Wi-Fi → wi, fi, wifi). */
  const tokens = (s) => {
    const n = norm(s), out = [], re = /\d+(?:\.\d+)+|[a-z0-9]+(?:-[a-z0-9]+)*/g; let m;
    while ((m = re.exec(n))) { const w = m[0]; if (w.indexOf('-') > 0) { w.split('-').forEach((p) => p && out.push(p)); out.push(w.replace(/-/g, '')); } else out.push(w); }
    return out;
  };
  const stem = (w) => {
    if (w.length <= 3 || /\d/.test(w)) return w;
    let r = w.replace(/(amientos|imientos|amiento|imiento|aciones|uciones|adoras|adores|ciones|mente|acion|ucion|adora|ador|ando|iendo|aron|ieron|ados|adas|idos|idas|ado|ada|ido|ida|cion|ar|er|ir|an|en|es|os|as|a|o|e|s)$/, '');
    if (r.length < 3) r = w.replace(/(es|s)$/, '').replace(/[aeo]$/, '');
    return r.length >= 2 ? r : w;
  };
  const phon = (w) => w.replace(/h/g, '').replace(/qu/g, 'k').replace(/c(?=[aou])/g, 'k').replace(/[zc](?=[ei])/g, 's').replace(/z/g, 's')
    .replace(/v/g, 'b').replace(/ll/g, 'y').replace(/x/g, 'ks').replace(/(.)\1+/g, '$1');
  function dist(a, b, max) { // Damerau-Levenshtein restringida, con corte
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
  H.txt = { STOP, tokens, stem, phon, dist };

  /* ---------- Sinónimos (español / inglés / forma coloquial) ---------- */
  H.SINONIMOS = [
    ['tanque', 'tank', 'resin tank', 'bandeja'], ['mezclador', 'mixer', 'agitador', 'wiper'], ['plataforma', 'build platform', 'base de impresion', 'cama'],
    ['cartucho', 'cartridge', 'botella'], ['valvula', 'valve', 'bite valve'], ['resina', 'resin', 'material'], ['lavado', 'wash', 'lavar', 'form wash'],
    ['curado', 'cure', 'poscurado', 'post-cure', 'post curado', 'curar', 'form cure'], ['alcohol', 'ipa', 'isopropilico', 'isopropanol', 'isopropyl'],
    ['soporte', 'supports', 'soportes', 'support'], ['pelicula', 'film', 'membrana'], ['release texture', 'textura de liberacion'],
    ['lpu', 'light processing unit', 'unidad de procesamiento de luz', 'pantalla lcd'], ['retroiluminacion', 'backlight', 'blu'], ['derrame', 'spill', 'fuga', 'goteo', 'derramo', 'regue'],
    ['error', 'mensaje', 'alerta', 'fallo', 'falla', 'aviso', 'codigo'], ['adhesion', 'adherencia', 'adhiere', 'desprendimiento', 'despega', 'non-adhesion', 'no se pega', 'no se adhiere', 'no hay pieza', 'se despego', 'no se pego', 'plataforma vacia', 'no salio nada'],
    ['wifi', 'wi-fi', 'red inalambrica', 'inalambrico'], ['ethernet', 'cable de red', 'lan'], ['firmware', 'actualizacion', 'update', 'actualizar', 'software interno'],
    ['preform', 'laminador', 'slicer'], ['encender', 'prender', 'arrancar', 'power', 'encendido', 'no prende', 'no enciende'], ['apagar', 'apagado', 'shutdown', 'shut down'],
    ['guantes', 'nitrilo', 'epp', 'gloves', 'ppe'], ['gafas', 'lentes', 'proteccion ocular', 'safety glasses', 'goggles'], ['piel', 'skin'],
    ['ojos', 'eye', 'eyes', 'salpicadura'], ['eje z', 'z axis', 'husillo', 'lead screw', 'tornillo'], ['lubricar', 'lubricacion', 'grasa', 'lubricant', 'engrasar'],
    ['filtro', 'filter', 'malla', 'mesh'], ['pantalla', 'touchscreen', 'tactil', 'display', 'screen'], ['camara', 'camera'], ['paralelismo', 'alineacion', 'nivelar', 'nivelacion', 'align', 'alinear'],
    ['lamina de limpieza', 'cleaning sheet', 'cleaning print', 'hoja de limpieza'], ['pegajoso', 'pegajosa', 'tacky', 'sticky'], ['secado', 'secar', 'dry', 'drying'],
    ['ventosa', 'suction cup', 'succion'], ['hueco', 'hollow', 'vaciado', 'drenaje', 'orificio'], ['orientacion', 'orientar', 'orient', 'rotar', 'girar'],
    ['tolerancia', 'precision', 'dimensional', 'fit tuning', 'medidas', 'encaje'], ['mantenimiento', 'maintenance'], ['limpiar', 'limpieza', 'cleaning', 'clean', 'limpio'],
    ['residuo', 'desecho', 'disposal', 'eliminacion', 'basura', 'botar', 'desechar'], ['tpm', 'tripropilenglicol', 'tripropylene'], ['solvente', 'solvent', 'disolvente'],
    ['grey', 'gris'], ['clear', 'transparente'], ['black', 'negra', 'negro'], ['white', 'blanca', 'blanco'], ['flame retardant', 'retardante de llama', 'ignifuga'],
    ['inventario', 'stock', 'existencias'], ['bitacora', 'registro', 'log', 'historial'], ['instalar', 'instalacion', 'colocar', 'montar', 'insertar', 'install', 'poner'],
    ['retirar', 'quitar', 'sacar', 'extraer', 'remove', 'despegar'], ['cambiar', 'reemplazar', 'sustituir', 'replace', 'cambio', 'reemplazo'],
    ['inspeccionar', 'revisar', 'inspeccion', 'comprobar', 'inspect', 'check'], ['danado', 'roto', 'rayado', 'perforado', 'damaged', 'dano', 'rota'],
    ['ruido', 'sonido', 'chirrido', 'noise', 'rechina'], ['olor', 'huele', 'vapores', 'odor', 'smell'], ['temperatura', 'calor', 'frio', 'temperature', 'heat'],
    ['tiempo', 'duracion', 'minutos', 'time', 'cuanto tiempo'], ['calibrar', 'calibracion', 'calibration'], ['cubierta', 'tapa', 'puerta', 'cover', 'lid'],
    ['espatula', 'raspador', 'rascador', 'scraper'], ['alicate', 'cortador', 'flush cutter', 'cutter', 'pinza'], ['toalla', 'toallita', 'papel', 'wipe', 'pano'],
    ['lijar', 'lija', 'sanding', 'sand', 'pulir'], ['pintar', 'pintura', 'paint', 'imprimacion'], ['garantia', 'warranty'], ['soporte tecnico', 'servicio tecnico', 'ticket', 'contactar formlabs'],
    ['sensor', 'detector', 'deteccion', 'detectado', 'detecta'], ['nivel de resina', 'resin level', 'sin resina'], ['impresion fallida', 'failed print', 'fallo la impresion', 'restos curados'],
    ['primera impresion', 'first print', 'primera vez'], ['emergencia', 'incendio', 'humo', 'fuego', 'chispas'], ['primeros auxilios', 'first aid'],
    ['energia', 'alimentacion', 'corriente', 'enchufe', 'tomacorriente', 'power supply'], ['usb', 'puerto', 'port'], ['agua', 'jabon', 'water', 'soap']
  ];
  const GRUPOS = H.SINONIMOS.map((g) => g.map((m) => tokens(m)));
  const SYN1 = new Map(); // raíz → índices de grupos (miembros de una palabra)
  GRUPOS.forEach((g, gi) => g.forEach((ws) => { if (ws.length === 1) { const s = stem(ws[0]); if (!SYN1.has(s)) SYN1.set(s, []); if (SYN1.get(s).indexOf(gi) < 0) SYN1.get(s).push(gi); } }));
  const synStems = (gi) => GRUPOS[gi].filter((ws) => ws.length === 1).map((ws) => stem(ws[0]));

  /* ---------- Índice ---------- */
  const PESO = { 'Guías paso a paso': 1.15, 'Diagnóstico': 1.1, 'Mensajes de error': 1.1, 'Capítulos': 1.1, 'Secciones': 1.0, 'Defectos de impresión': 1.05, 'Componentes': 1.0, 'Resinas': 1.0, 'Lavado y curado': 1.0,
    'Herramientas y repuestos': 0.92, 'Mantenimiento': 0.95, 'Videos': 0.85, 'Datos por verificar': 0.55, 'Fotografías': 0.5 };
  const FW = { T: 4, A: 2.5, K: 1 }, K1 = 1.4, B = 0.6;
  let INDEX = null, POST = null, VOC = null, VOCARR = null, PHONM = null, AVGL = 1, N = 1;
  const SURF = new Map(); // raíz → formas escritas que la producen

  const J = (v) => (Array.isArray(v) ? v.map((x) => (typeof x === 'string' ? x : JSON.stringify(x))).join(' ') : typeof v === 'string' ? v : v ? JSON.stringify(v) : '');
  function buildIndex() {
    const I = [];
    const add = (g, icon, t, s, href, k, extra, alias) => I.push(Object.assign({ g, icon, t, s, href, k: H.stripTags(k || ''), al: alias || '' }, extra || {}));
    (H.chapters || []).forEach((c) => {
      add('Capítulos', c.icon, c.n + '. ' + c.titulo, c.resumen, '#/cap/' + c.n, c.titulo + ' ' + c.resumen + ' ' + c.secciones.map((s) => s.t).join(' '), null, 'capitulo ' + c.n);
      c.secciones.forEach((s) => add('Secciones', 'file', s.id + ' ' + s.t, 'Cap. ' + c.n + ' · ' + c.titulo, '#/cap/' + c.n + '/' + s.id,
        s.t + ' ' + (s.p || '') + ' ' + J(s.items) + ' ' + (s.av || []).map((a) => a.txt).join(' ') + ' ' + (s.tabla ? s.tabla.filas.map((r) => r.join(' ')).join(' ') : ''), null, c.titulo));
    });
    H.allGuides().forEach((g) => add('Guías paso a paso', 'graduation', g.t, g.pasos.length + ' pasos · cap. ' + g.cap, '#/guia/' + g.id,
      g.t + ' ' + (g.objetivo || '') + ' ' + (g.cuando || '') + ' ' + g.pasos.map((p) => p.t + ' ' + p.txt).join(' '), null, 'guia procedimiento paso a paso'));
    (H.errors || []).forEach((e) => add('Mensajes de error', 'alert', (e.codigo ? e.codigo + ' · ' : '') + e.es + (e.en ? ' — «' + e.en + '»' : ''), e.comp || '', '#/errores?e=' + e.id,
      [e.sint, e.significado, J(e.causas), J(e.comprobaciones), e.cat].join(' '), null, [e.codigo, e.en, e.comp].join(' ')));
    (H.diagTrees || []).forEach((d) => add('Diagnóstico', 'pulse', d.titulo, (Array.isArray(d.sintomas) ? d.sintomas.slice(0, 3).join(' · ') : d.sintomas || ''), '#/diagnostico/' + d.id, d.titulo + ' ' + J(d.sintomas) + ' ' + (d.cat || ''), null, 'diagnostico problema'));
    (H.defects || []).forEach((d) => add('Defectos de impresión', 'grid', d.nombre, d.sintomas, '#/defectos?d=' + d.id, [d.sintomas, J(d.causas), J(d.soluciones)].join(' '), null, [d.en, 'defecto'].join(' ')));
    (H.components || []).forEach((c) => add('Componentes', 'target', c.nombre, c.en || '', '#/componentes?c=' + c.id, [c.funcion, c.ubicacion, J(c.precauciones), J(c.fallos)].join(' '), null, [c.en, 'componente pieza'].join(' ')));
    (H.materials || []).forEach((m) => add('Resinas', 'drop', m.nombre + (m.version ? ' ' + m.version : ''), m.familia_es || m.familia, '#/materiales?m=' + m.id, [m.descripcion, J(m.aplicaciones), m.familia, m.familia_es].join(' '), null, 'resina material ' + (m.familia || '')));
    (H.washCure || []).forEach((w) => add('Lavado y curado', 'sun', 'Lavado y curado: ' + w.material, 'Tiempos y temperaturas oficiales', '#/lavado-curado?m=' + encodeURIComponent(w.material),
      [(w.wash || []).map((x) => [x.equipo, x.solvente, x.tiempo, x.nota].join(' ')).join(' '), (w.cure || []).map((x) => [x.equipo, x.ajuste, x.tiempo, x.temp, x.nota].join(' ')).join(' '), w.notas].join(' '), { wc: w.material }, 'lavado curado tiempo temperatura ' + w.material));
    (H.tools || []).forEach((t) => add('Herramientas y repuestos', 'wrench', t.nombre, t.cat, '#/herramientas?t=' + t.id, [t.funcion, t.cuando, J(t.precauciones)].join(' '), null, [t.en, t.cat].join(' ')));
    (H.maintActivities || []).forEach((a) => add('Mantenimiento', 'calendar', a.nombre, a.frecuencia, '#/mantenimiento?a=' + a.id, [a.criterio, a.notas, a.g].join(' '), { mfoto: a.foto }, [a.comp, a.frecuencia, 'mantenimiento'].join(' ')));
    (H.videos || []).forEach((v) => add('Videos', 'video', v.t, v.dur + ' · ' + v.cat, '#/videos?v=' + v.id, [v.tema, v.cat].join(' '), { thumb: v.thumb }, [v.orig, 'video'].join(' ')));
    (H.verify || []).forEach((v) => add('Datos por verificar', 'checkSq', v.dato, v.cat, '#/verificar', v.dato + ' ' + v.cat + ' ' + v.ref));
    (H.photos || []).forEach((p) => { if (!p.logo) add('Fotografías', p.pend ? 'camera' : 'image', p.c + ' · ' + p.t, p.pend ? 'Fotografía institucional pendiente' : p.d, null, p.t + ' ' + (p.comp || ''), { photo: p.c }, p.c); });
    I.forEach((x) => { x.nt = norm(x.t); x.nk = norm(x.k); });
    return I;
  }

  function buildInverted() {
    INDEX = INDEX || buildIndex();
    POST = new Map(); VOC = new Map(); PHONM = new Map();
    let tot = 0;
    INDEX.forEach((x, di) => {
      const tf = new Map(); let len = 0;
      const put = (s, w) => { tf.set(s, (tf.get(s) || 0) + w); len += w; };
      [['T', x.t], ['A', x.al], ['K', x.k]].forEach(([f, txt]) => tokens(txt).forEach((w) => {
        if (STOP.has(w)) return;
        const s = stem(w); put(s, FW[f]);
        const v = VOC.get(w); if (v) v.df++; else VOC.set(w, { s, df: 1 });
        if (!SURF.has(s)) SURF.set(s, new Set()); SURF.get(s).add(w);
      }));
      x.len = len; tot += len; x.ts = new Set(tokens(x.t).map(stem));
      tf.forEach((v, s) => { if (!POST.has(s)) POST.set(s, []); POST.get(s).push(di, v); });
    });
    N = INDEX.length; AVGL = tot / Math.max(1, N);
    VOCARR = Array.from(VOC.keys()).filter((w) => w.length >= 3).sort();
    VOCARR.forEach((w) => { if (/\d/.test(w)) return; const p = phon(w); const o = PHONM.get(p); if (!o || VOC.get(w).df > VOC.get(o).df) PHONM.set(p, w); });
  }
  H.searchIndex = () => (INDEX = INDEX || buildIndex());

  const idf = (s) => { const p = POST.get(s); const df = p ? p.length / 2 : 0; return Math.log(1 + (N - df + 0.5) / (df + 0.5)); };
  function prefijos(t, lim) { // palabras del vocabulario que empiezan por t (las más frecuentes)
    let lo = 0, hi = VOCARR.length;
    while (lo < hi) { const m = (lo + hi) >> 1; if (VOCARR[m] < t) lo = m + 1; else hi = m; }
    const out = [];
    for (let i = lo; i < VOCARR.length && VOCARR[i].indexOf(t) === 0; i++) out.push(VOCARR[i]);
    return out.sort((a, b) => VOC.get(b).df - VOC.get(a).df).slice(0, lim);
  }
  function corregir(t) {
    if (t.length < 4 || /\d/.test(t)) return null;
    const p = PHONM.get(phon(t)); if (p && p !== t) return p;
    const max = t.length <= 5 ? 1 : t.length <= 8 ? 2 : 3;
    let best = null, bd = max + 1, bdf = 0;
    VOCARR.forEach((w) => {
      if (Math.abs(w.length - t.length) > max || /\d/.test(w)) return;
      let d = dist(t, w, max); if (d > max) return;
      if (w[0] !== t[0]) d += 0.5;
      const df = VOC.get(w).df;
      if (d < bd || (d === bd && df > bdf)) { bd = d; best = w; bdf = df; }
    });
    return bd <= max ? best : null;
  }

  /* ---------- Análisis de la consulta ---------- */
  function analizar(q, exacta) {
    if (!POST) buildInverted();
    const qn = norm(q).trim(), todos = tokens(q);
    const escribiendo = !/\s$/.test(q);
    const corr = [], terms = [], cubierto = todos.map(() => false);
    // Expresiones de varias palabras. Las coloquiales («no se pega», «cable de red») sustituyen a sus palabras;
    // las técnicas («release texture», «eje z») se suman como concepto opcional.
    GRUPOS.forEach((g, gi) => g.forEach((ws) => {
      if (ws.length < 2) return;
      for (let i = 0; i + ws.length <= todos.length; i++) {
        if (!ws.every((w, j) => todos[i + j] === w)) continue;
        const colo = ws.some((w) => STOP.has(w));
        if (!terms.some((t) => t.gi === gi)) {
          const ex = Array.from(new Set(synStems(gi))).filter((st) => POST.has(st)).map((st) => ({ s: st, w: colo ? 0.95 : 0.8 }));
          if (ex.length) terms.push({ tok: ws.join(' '), frase: ws.join(' '), gi, ex, opc: !colo });
        }
        if (colo && terms.some((t) => t.gi === gi)) ws.forEach((w, j) => { cubierto[i + j] = true; });
      }
    }));
    let toks = todos.filter((w, i) => !cubierto[i] && !STOP.has(w));
    if (!toks.length && !terms.length) toks = todos.slice();
    toks.forEach((t, i) => {
      const ultimo = i === toks.length - 1 && escribiendo;
      const ex = [], seen = new Set();
      const push = (s, w, forma, cap) => { if (!POST.has(s)) return; if (seen.has(s)) { const e = ex.find((x) => x.s === s); if (e.w < w) { e.w = w; e.cap = cap; } return; } seen.add(s); ex.push({ s, w, forma, cap }); };
      const s0 = stem(t);
      push(s0, 1);
      if (t.length >= 2 && (ultimo || !ex.length || t.length >= 5)) prefijos(t, ultimo ? 14 : 8).forEach((w) => push(VOC.get(w).s, ultimo ? 0.9 : 0.72, w));
      (SYN1.get(s0) || []).forEach((gi) => synStems(gi).forEach((s) => push(s, 0.7, null, s0))); // un sinónimo raro no pesa más que la palabra buscada
      if (!ex.length && !exacta) {
        const c = corregir(t);
        if (c) { corr.push([t, c]); push(VOC.get(c).s, 0.85, c); (SYN1.get(VOC.get(c).s) || []).forEach((gi) => synStems(gi).forEach((s) => push(s, 0.6, null, VOC.get(c).s))); }
      }
      terms.push({ tok: t, ex });
    });
    const codigo = (qn.match(/\d+\.\d+\.\d+/) || [])[0] || '';
    return { q, qn, toks, terms, corr, codigo, frase: todos.filter((w) => !STOP.has(w)).join(' ') };
  }

  function puntuar(A) {
    const nt = A.terms.filter((t) => !t.opc).length || A.terms.length;
    const acc = new Map();
    const idfE = (e) => (e.cap && POST.has(e.cap) ? Math.min(idf(e.s), idf(e.cap)) : idf(e.s));
    const peso = A.terms.map((t) => t.ex.reduce((m, e) => Math.max(m, e.w * idfE(e)), 0)); // importancia de cada término (rareza)
    const pesoT = A.terms.reduce((a, t, i) => a + (t.opc ? 0 : peso[i]), 0);
    A.terms.forEach((t, ti) => t.ex.forEach((e) => {
      const p = POST.get(e.s); if (!p) return; const id = idfE(e);
      for (let i = 0; i < p.length; i += 2) {
        const d = p[i], tf = p[i + 1], x = INDEX[d];
        const sc = e.w * id * (tf * (K1 + 1)) / (tf + K1 * (1 - B + B * x.len / AVGL));
        let r = acc.get(d); if (!r) { r = { sc: new Float32Array(A.terms.length), st: new Set() }; acc.set(d, r); }
        if (sc > r.sc[ti]) r.sc[ti] = sc;
        r.st.add(e.s);
      }
    }));
    const out = [];
    acc.forEach((r, d) => {
      const x = INDEX[d];
      let base = 0, hits = 0;
      A.terms.forEach((t, ti) => { if (r.sc[ti] > 0) { base += r.sc[ti]; if (!t.opc) hits++; } });
      const cov = nt ? Math.min(1, hits / nt) : 1;
      if (nt >= 3 && cov < 0.34) return;
      let sc = base * (0.3 + 0.7 * cov * cov);
      // Todas las palabras de la consulta en el título: el resultado trata justo de eso.
      const tit = A.terms.reduce((a, t, i) => a + (!t.opc && t.ex.some((e) => x.ts.has(e.s)) ? peso[i] : 0), 0);
      if (pesoT) sc *= 1 + 0.8 * Math.pow(tit / pesoT, 2);
      if (A.qn.length > 2 && x.nt.indexOf(A.qn) >= 0) sc *= 1.6; else if (A.frase.length > 2 && x.nt.indexOf(A.frase) >= 0) sc *= 1.35;
      else if (A.frase.length > 4 && x.nk.indexOf(A.frase) >= 0) sc *= 1.15;
      if (x.nt === A.qn || x.nt.replace(/^[\d.]+\s+/, '') === A.qn) sc *= 1.4;
      if (A.codigo && norm(x.al).split(/\s+/).indexOf(A.codigo) >= 0) sc += 60;
      sc *= PESO[x.g] || 1;
      out.push(Object.assign({}, x, { sc, cov, st: r.st }));
    });
    out.sort((a, b) => b.sc - a.sc);
    const top = out.length ? out[0].sc : 0;
    return out.filter((r) => r.sc >= top * 0.06);
  }

  H.buscar = function (q, exacta) { const A = analizar(q, exacta); A.res = A.terms.length ? puntuar(A) : []; return A; };
  /** Compatibilidad: lista plana limitada por grupo. */
  H.search = function (q, limitPerGroup) {
    const per = {}; return H.buscar(q).res.filter((x) => { per[x.g] = (per[x.g] || 0) + 1; return per[x.g] <= (limitPerGroup || 6); });
  };

  /* ---------- Fragmento y resaltado ---------- */
  const formas = (r) => { const f = new Set(); r.st && r.st.forEach((s) => (SURF.get(s) || []).forEach((w) => f.add(w))); return f; };
  function marcar(text, fs, pref) {
    const n = norm(text), re = /\d+(?:\.\d+)+|[a-z0-9]+(?:-[a-z0-9]+)*/g, marks = []; let m;
    const ok = (w) => fs.has(w) || (pref && pref.some((p) => p.length >= 2 && w.indexOf(p) === 0));
    while ((m = re.exec(n))) { const w = m[0]; if (ok(w) || (w.indexOf('-') > 0 && (ok(w.replace(/-/g, '')) || w.split('-').some(ok)))) marks.push([m.index, m.index + w.length]); }
    if (!marks.length) return esc(text);
    let r = '', last = 0; marks.forEach(([a, b]) => { r += esc(text.slice(last, a)) + '<mark>' + esc(text.slice(a, b)) + '</mark>'; last = b; });
    return r + esc(text.slice(last));
  }
  H.snippetDe = function (r, A) {
    const fs = formas(r); if (!fs.size || !r.k) return '';
    const re = /[a-z0-9]+/g; let m, pos = -1;
    while ((m = re.exec(r.nk))) { if (fs.has(m[0])) { pos = m.index; break; } }
    if (pos < 0) return '';
    const raw = r.k, a = Math.max(0, pos - 60), b = Math.min(raw.length, pos + 130);
    return (a > 0 ? '…' : '') + marcar(raw.slice(a, b).replace(/\s+/g, ' '), fs, A && A.toks) + (b < raw.length ? '…' : '');
  };
  H.highlight = function (text, q) { const A = typeof q === 'string' ? analizar(q) : q; const fs = new Set(); A.terms.forEach((t) => t.ex.forEach((e) => (SURF.get(e.s) || []).forEach((w) => fs.add(w)))); return marcar(text, fs, A.toks); };
  H.snippet = function (r) { return H.snippetDe(r).replace(/<[^>]+>/g, ''); };

  /* ---------- Imagen de cada resultado ---------- */
  const fotoDe = (arr, id) => { const o = (arr || []).find((y) => y.id === id); return o ? o.foto : ''; };
  H.itemFoto = function (x) {
    const h = x.href || ''; let m;
    if (x.photo) return x.photo;
    if (x.mfoto) return x.mfoto;
    if ((m = h.match(/^#\/guia\/(.+)$/))) { const g = H.guide(m[1]); return g ? H.guideCover(g) : ''; }
    if ((m = h.match(/^#\/defectos\?d=(.+)$/))) return fotoDe(H.defects, m[1]);
    if ((m = h.match(/^#\/componentes\?c=(.+)$/))) return fotoDe(H.components, m[1]);
    if ((m = h.match(/^#\/materiales\?m=(.+)$/))) return fotoDe(H.materials, m[1]);
    if ((m = h.match(/^#\/errores\?e=(.+)$/))) return fotoDe(H.errors, m[1]);
    if ((m = h.match(/^#\/herramientas\?t=(.+)$/))) return fotoDe(H.tools, m[1]);
    if ((m = h.match(/^#\/diagnostico\/(.+)$/))) return fotoDe(H.diagTrees, m[1]);
    if (x.wc) { const mt = (H.materials || []).find((y) => norm(x.wc).indexOf(norm(y.nombre)) === 0 || norm(y.nombre).indexOf(norm(x.wc)) === 0); return mt ? mt.foto : fotoDe(H.tools, 'form-wash'); } // otra versión de la resina: imagen genérica de Form Wash
    if ((m = h.match(/^#\/cap\/(\d+)\/([\d.]+)$/))) { const p = H.photosForSection(m[2]).filter((y) => !y.pend); return p.length ? p[0].c : ''; }
    if ((m = h.match(/^#\/cap\/(\d+)$/))) { const c = H.chapterByNum[m[1]]; if (c && c.portada) return c.portada; const p = (H.photos || []).find((y) => !y.pend && (y.usos || []).some((u) => parseInt(u, 10) === +m[1])); return p ? p.c : ''; }
    return '';
  };
  const thumb = (r) => {
    const k = H.itemFoto(r); let p = k && H.P(k);
    if (p && p.pend && p.ref) p = H.P(p.ref);
    const src = p && !p.pend ? H.photoThumb(p) : r.thumb;
    return src ? '<span class="ci img"><img src="' + esc(src) + '" alt="" loading="lazy"></span>' : '<span class="ci">' + H.icon(r.icon || 'file', 'sm') + '</span>';
  };

  /* ---------- Ventana de búsqueda ---------- */
  const SUG = ['tanque dañado', 'release texture', 'resina en la piel', 'Grey Resin', 'mezclador no detectado', 'no hay pieza en la plataforma', 'tiempo de curado', 'cambiar el IPA', 'paralelismo', '1.1.17'];
  const recientes = () => H.store.get('busquedas', []);
  function guardarReciente(q) { q = q.trim(); if (q.length < 2) return; H.store.set('busquedas', [q].concat(recientes().filter((x) => x.toLowerCase() !== q.toLowerCase())).slice(0, 8)); }
  const PREGUNTA = /^(como|cuando|cuanto|cuantos|cuantas|que|cual|cuales|donde|por que|porque|puedo|debo|se puede|es normal|hay que|necesito|mi |la impresora|el tanque|la pieza)\b|\?/;

  H.openSearch = function (initial) {
    const m = H.modal({
      raw: true, title: 'Buscar en el manual',
      body: '<div class="cmd"><div class="cmd-in">' + H.icon('search') + '<input type="search" placeholder="Busque por tema, pieza, síntoma, código de error o material (español o inglés)" aria-label="Buscar en el manual" autocomplete="off" spellcheck="false"></div>' +
        '<div class="cmd-chips chip-row" role="tablist" aria-label="Filtrar por tipo"></div><div class="cmd-results" role="listbox"></div>' +
        '<div class="cmd-foot"><span><kbd>↑</kbd> <kbd>↓</kbd> navegar</span><span><kbd>Enter</kbd> abrir</span><span><kbd>Esc</kbd> cerrar</span><span>Tolera errores de escritura y sinónimos · funciona sin conexión</span></div></div>'
    });
    const input = $('input', m.el), box = $('.cmd-results', m.el), chips = $('.cmd-chips', m.el);
    let sel = 0, items = [], filtro = '', exacta = false, ultimo = '';
    const askRow = (q) => '<a class="cmd-item ask" href="#/asistente?q=' + encodeURIComponent(q) + '"><span class="ci">' + H.icon('sparkle', 'sm') + '</span><span class="ct"><b>Preguntar al asistente: «' + esc(q) + '»</b><small>Explica el problema y propone el procedimiento, solo con el contenido del manual</small></span></a>';
    const fila = (r, A, i) => {
      const sn = H.snippetDe(r, A);
      return '<a class="cmd-item" ' + (r.photo && !r.href ? 'data-photo-open="' + esc(r.photo) + '"' : 'href="' + esc(r.href) + '"') + ' data-i="' + i + '">' + thumb(r) + '<span class="ct"><b>' + H.highlight(r.t, A) + '</b><small>' + esc(r.s || '') + '</small>' + (sn ? '<small class="snip">' + sn + '</small>' : '') + '</span></a>';
    };
    function draw() {
      const q = input.value;
      if (q !== ultimo) { exacta = false; ultimo = q; }
      if (!q.trim()) {
        chips.innerHTML = ''; const rec = recientes();
        box.innerHTML = (rec.length ? '<div class="cmd-group">Búsquedas recientes <button class="link-btn" data-clear-rec>Borrar</button></div>' + rec.map((s) => '<a class="cmd-item" data-sug="' + esc(s) + '"><span class="ci">' + H.icon('clock', 'sm') + '</span><span class="ct"><b>' + esc(s) + '</b></span></a>').join('') : '') +
          '<div class="cmd-group">Sugerencias</div>' + SUG.map((s) => '<a class="cmd-item" data-sug="' + esc(s) + '"><span class="ci">' + H.icon('search', 'sm') + '</span><span class="ct"><b>' + esc(s) + '</b></span></a>').join('');
        items = $$('.cmd-item', box); sel = 0; mark(); return;
      }
      const A = H.buscar(q, exacta), res = A.res;
      const grupos = {}; res.forEach((r) => { (grupos[r.g] = grupos[r.g] || []).push(r); });
      const orden = Object.keys(grupos).sort((a, b) => grupos[b][0].sc - grupos[a][0].sc);
      if (filtro && !grupos[filtro]) filtro = '';
      chips.innerHTML = res.length ? '<button class="chip" data-f="" aria-pressed="' + !filtro + '">Todo <span>' + res.length + '</span></button>' + orden.map((g) => '<button class="chip" data-f="' + esc(g) + '" aria-pressed="' + (filtro === g) + '">' + esc(g) + ' <span>' + grupos[g].length + '</span></button>').join('') : '';
      const nota = A.corr.length ? '<div class="cmd-note">' + H.icon('sparkle', 'sm') + ' Mostrando resultados para «' + esc(A.corr.reduce((s, c) => s.replace(new RegExp('(^|[^a-z0-9])' + c[0] + '(?![a-z0-9])', 'i'), '$1' + c[1]), norm(q))) + '». <button class="link-btn" data-exacta>Buscar solo «' + esc(q.trim()) + '»</button></div>' : '';
      const pregunta = PREGUNTA.test(norm(q).trim()) || A.toks.length >= 4;
      if (!res.length) { box.innerHTML = nota + askRow(q.trim()) + '<div class="empty-state">' + H.icon('search') + '<p>Sin coincidencias para «' + esc(q.trim()) + '». Pruebe con otras palabras, el nombre en inglés o el asistente.</p></div>'; items = $$('.cmd-item', box); sel = 0; mark(); return; }
      let html = nota + (pregunta ? askRow(q.trim()) : ''), i = 0;
      if (!filtro) {
        const b = res[0], sn = H.snippetDe(b, A);
        html += '<div class="cmd-group">Mejor resultado</div><a class="cmd-item cmd-best" ' + (b.photo && !b.href ? 'data-photo-open="' + esc(b.photo) + '"' : 'href="' + esc(b.href) + '"') + ' data-i="' + (i++) + '">' + thumb(b) +
          '<span class="ct"><span class="cmd-kind">' + esc(b.g) + '</span><b>' + H.highlight(b.t, A) + '</b><small>' + esc(b.s || '') + '</small>' + (sn ? '<small class="snip">' + sn + '</small>' : '') + '</span></a>';
        orden.forEach((g) => {
          const lst = grupos[g].filter((r) => r !== b).slice(0, 5); if (!lst.length) return;
          html += '<div class="cmd-group">' + esc(g) + (grupos[g].length > 5 ? ' <button class="link-btn" data-f="' + esc(g) + '">Ver ' + grupos[g].length + '</button>' : '') + '</div>' + lst.map((r) => fila(r, A, i++)).join('');
        });
      } else {
        html += '<div class="cmd-group">' + esc(filtro) + '</div>' + grupos[filtro].slice(0, 60).map((r) => fila(r, A, i++)).join('');
      }
      if (!pregunta) html += askRow(q.trim());
      box.innerHTML = html; items = $$('.cmd-item', box); sel = 0; mark();
    }
    function mark() { items.forEach((it, i) => { it.classList.toggle('sel', i === sel); it.setAttribute('aria-selected', i === sel); }); const it = items[sel]; if (it) it.scrollIntoView({ block: 'nearest' }); }
    function go(it) {
      if (!it) return;
      if (it.dataset.sug) { input.value = it.dataset.sug; draw(); input.focus(); return; }
      guardarReciente(input.value);
      m.close();
      if (it.dataset.photoOpen) H.photoCard(it.dataset.photoOpen); else location.hash = it.getAttribute('href');
    }
    input.addEventListener('input', draw);
    input.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, items.length - 1); mark(); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); mark(); e.preventDefault(); }
      else if (e.key === 'Enter') { go(items[sel]); e.preventDefault(); }
    });
    chips.addEventListener('click', (e) => { const c = e.target.closest('[data-f]'); if (c) { filtro = c.dataset.f; draw(); input.focus(); } });
    box.addEventListener('click', (e) => {
      if (e.target.closest('[data-clear-rec]')) { H.store.set('busquedas', []); draw(); input.focus(); return; }
      if (e.target.closest('[data-exacta]')) { exacta = true; ultimo = input.value; draw(); input.focus(); return; }
      const f = e.target.closest('button[data-f]'); if (f) { filtro = f.dataset.f; draw(); input.focus(); return; }
      const it = e.target.closest('.cmd-item'); if (it) { e.preventDefault(); go(it); }
    });
    input.value = initial || ''; draw();
  };
})();
