/* =====================================================================
   Vistas (rutas) del manual. Cada ruta construye su página dentro de
   #main y monta los widgets interactivos definidos en widgets.js.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.H2S, esc = H.esc, ic = H.icon, W = H.W;

  const page = (inner, wide) => '<div class="page' + (wide ? ' wide' : '') + '">' + inner + '</div>';
  const crumb = (items) => '<nav class="breadcrumb" aria-label="Ruta de navegación"><a href="#/">' + ic('home', 'sm') + ' Inicio</a>' +
    items.map((x) => ic('chevR', 'sm') + (x[1] ? '<a href="' + x[1] + '">' + esc(x[0]) + '</a>' : '<span>' + esc(x[0]) + '</span>')).join('') + '</nav>';
  const head = (eyebrow, title, lead) => '<div class="eyebrow">' + eyebrow + '</div><h1>' + esc(title) + '</h1>' + (lead ? '<p class="lead">' + lead + '</p>' : '');
  const partOf = (n) => (H.parts || []).find((p) => p.caps.indexOf(n) >= 0);
  const mountAll = (root) => H.$$('[data-mod]', root).forEach((el) => mount(el, el.dataset.mod));

  /* ---------- Módulos incrustados en capítulos ---------- */
  const MOD_INFO = {
    senales: ['Simbología de seguridad', 'shield'], calibraciones: ['Calibraciones disponibles', 'target'], lubricacion: ['Matriz de lubricación', 'drop'],
    'menu-pantalla': ['Menús de la pantalla táctil', 'monitor'], componentes: ['Visor interactivo de componentes', 'target', '#/componentes'],
    materiales: ['Selector de materiales', 'spool', '#/materiales'], defectos: ['Galería visual de defectos', 'grid', '#/defectos'],
    comparador: ['Comparador de calidad', 'compare', '#/comparador'], diagnostico: ['Asistente de diagnóstico', 'pulse', '#/diagnostico'],
    mantenimiento: ['Calendario y registro de mantenimiento', 'calendar', '#/mantenimiento'],
    'laser-materiales': ['Materiales para el módulo láser', 'laser']
  };
  function modTitle(m) {
    if (m.indexOf('checklist:') === 0) return ['Checklist interactiva', 'checkSq'];
    if (m.indexOf('tutorial:') === 0) { const t = H.tutorials[m.slice(9)]; return ['Tutorial: ' + (t ? t.t : ''), 'graduation', '#/guia/' + m.slice(9)]; }
    return MOD_INFO[m] || [m, 'grid'];
  }
  function mount(el, m) {
    if (m.indexOf('checklist:') === 0) return W.checklist(el, m.slice(10));
    if (m.indexOf('tutorial:') === 0) return tutorialCard(el, m.slice(9));
    const map = { 'laser-materiales': laserMateriales, senales: W.senales, calibraciones: W.calibraciones, lubricacion: W.lubricacion, 'menu-pantalla': W.menuPantalla, componentes: W.componentes, materiales: W.materiales, defectos: W.defectos, comparador: W.comparador, diagnostico: W.diagnosticoHome, mantenimiento: W.mantenimiento };
    if (map[m]) map[m](el); else el.innerHTML = '<p class="small muted">Módulo «' + esc(m) + '» no disponible.</p>';
  }
  /* Tabla de materiales del módulo láser (lista oficial de la serie H2, solo de referencia). */
  function laserMateriales(el) {
    const L = H.laser || { materiales: [], prohibidos: [] };
    const F = [['', 'Todos'], ['corte', 'Grabado y corte'], ['grabado', 'Solo grabado'], ['no', 'No procesables']];
    let f = '';
    const si = (v) => /^s[ií]/i.test(v);
    function draw() {
      const rows = L.materiales.filter((m) => !f || (f === 'corte' ? si(m.corte) : f === 'grabado' ? si(m.grabado) && !si(m.corte) : !si(m.grabado) && !si(m.corte)));
      el.innerHTML = '<div class="callout danger"><div class="ico">' + ic('alert', 'sm') + '</div><div><b class="sig">PELIGRO</b><p>Nunca procese estos materiales:</p><ul class="small">' + L.prohibidos.map((p) => '<li>' + esc(p) + '</li>').join('') + '</ul></div></div>' +
        '<div class="chip-row" style="margin:14px 0 10px">' + F.map((x) => '<button class="chip" data-lf="' + x[0] + '" aria-pressed="' + (x[0] === f) + '">' + x[1] + '</button>').join('') + '</div>' +
        '<div class="table-wrap"><table class="t"><thead><tr><th>Material</th><th>Grabado láser</th><th>Corte láser</th><th>Nota</th></tr></thead><tbody>' +
        rows.map((m) => '<tr><td><b>' + esc(m.material) + '</b></td><td>' + (si(m.grabado) ? '<span class="badge green">Sí</span>' : '<span class="badge red">No</span>') + '</td><td>' + (si(m.corte) ? '<span class="badge green">Sí</span>' : '<span class="badge red">No</span>') + '</td><td class="small muted">' + esc(m.nota || '') + '</td></tr>').join('') +
        '</tbody></table></div><p class="small muted" style="margin-top:8px">' + rows.length + ' de ' + L.materiales.length + ' materiales. Lista oficial de Bambu Lab para la serie H2, solo de referencia. Sugerencia ACP: usar únicamente materiales de esta lista con «Sí».</p>';
    }
    el.addEventListener('click', (e) => { const b = e.target.closest('[data-lf]'); if (b) { f = b.dataset.lf; draw(); } });
    draw();
  }
  function tutorialCard(el, id) {
    const T = H.tutorials[id]; if (!T) return;
    const st = H.store.get('tut.' + id, { done: {} }), n = Object.keys(st.done || {}).length;
    el.innerHTML = '<div class="row" style="margin-bottom:10px"><span class="badge blue">' + esc(T.nivel) + '</span><span class="badge">' + ic('clock', 'sm') + esc(T.tiempo) + '</span><span class="badge">' + T.pasos.length + ' pasos</span><span class="small muted">' + n + ' completados</span></div>' +
      '<ol class="small" style="columns:2 260px;margin:0 0 12px">' + T.pasos.map((p) => '<li>' + esc(p.t) + '</li>').join('') + '</ol>' +
      '<a class="btn primary sm" href="#/guia/' + id + '">' + ic('play', 'sm') + (n ? 'Continuar tutorial' : 'Iniciar tutorial') + '</a>';
  }

  /* ======================= TARJETAS CON IMAGEN ======================= */
  const imgOf = (k) => { const p = k && H.P(k); return p ? '<img src="' + esc(H.photoSrc(p)) + '" alt="" loading="lazy">' : ''; };
  const imgCard = (o) => '<a class="icard" href="' + o.href + '"><span class="icard-img">' + (imgOf(o.foto) || '<span class="icard-ico">' + ic(o.icon || 'book', 'lg') + '</span>') +
    (o.tag ? '<span class="icard-tag' + (o.tagCls ? ' ' + o.tagCls : '') + '">' + esc(o.tag) + '</span>' : '') + '</span><span class="icard-body"><b>' + esc(o.t) + '</b>' + (o.d ? '<span>' + esc(o.d) + '</span>' : '') + '</span></a>';
  const guideCard = (g) => imgCard({ href: '#/guia/' + g.id, foto: H.guideCover(g), t: g.t, d: g.pasos.length + ' pasos' + (g.tiempo && !/No indicado/i.test(g.tiempo) ? ' · ' + g.tiempo : ''), tag: g.oficial ? 'Guía oficial' : 'Tutorial', tagCls: g.oficial ? 'green' : '' });
  H.guideCard = guideCard; H.imgCard = imgCard;
  const videoCard = (v) => '<article class="vcard" id="v-' + esc(v.id) + '"><a class="vthumb" href="' + esc(v.url) + '" target="_blank" rel="noopener" title="Abrir en YouTube (requiere internet)">' + (v.thumb ? '<img src="' + esc(v.thumb) + '" alt="" loading="lazy">' : '') + '<span class="play">' + ic('play') + '</span><span class="dur">' + esc(v.dur) + '</span></a>' +
    '<div class="vc-body"><div class="row"><span class="badge ' + (/H2S/.test(v.modelo) ? 'blue' : 'gray') + '">' + esc(v.modelo) + '</span><span class="small muted">' + esc(v.canal) + '</span></div><h3>' + esc(v.t) + '</h3><p class="small muted">' + esc(v.tema) + '</p>' +
    '<div class="row"><a class="btn sm primary" href="' + esc(v.url) + '" target="_blank" rel="noopener">' + ic('play', 'sm') + 'Ver video</a><button class="btn sm" data-qr="' + esc(v.id) + '">' + ic('qr', 'sm') + 'En el teléfono</button></div>' +
    '<div class="small muted vc-caps">' + (v.caps || []).map((c) => H.chapterByNum[c] ? '<a href="#/cap/' + c + '">Cap. ' + c + '</a>' : '').join(' · ') + '</div></div></article>';
  H.videoCard = videoCard;

  /* =============================== INICIO =============================== */
  function segmentos() {
    const G = (id, alt) => { const g = H.guide(id); return g ? guideCard(g) : alt ? imgCard(alt) : ''; };
    const L = (o) => imgCard(o);
    const segs = [
      { id: 'empezar', t: 'Empezar', icon: 'box', html: [
        G('desembalaje-instalacion', { href: '#/cap/4', foto: 'ins.bridas', t: 'Instalación y preparación', d: 'Desembalaje, sujeciones de transporte y configuración inicial' }),
        L({ href: '#/cap/2', foto: 'seg.llave_insertada', t: 'Seguridad', d: 'Riesgos, protección y emergencias' }),
        L({ href: '#/componentes', foto: 'gen.frontal', t: 'Conozca la impresora', d: 'Visor interactivo de componentes' }),
        L({ href: '#/cap/5', foto: 'enc.interruptor_on', t: 'Encendido y apagado', d: 'Llave de seguridad, cable e interruptor' }),
        L({ href: '#/cap/6', foto: 'pt.home', t: 'Pantalla táctil', d: 'Menús y funciones principales' }),
        G('contenido-caja', { href: '#/cap/25', foto: 'man.productos', t: 'Herramientas y consumibles', d: 'Lo que conviene tener a mano' })] },
      { id: 'imprimir', t: 'Imprimir', icon: 'printer3d', html: [
        G('primera-impresion-ams', { href: '#/guia/primera-impresion', foto: 'pri.inicio', t: 'Primera impresión', d: 'Paso a paso' }), G('primera-impresion-externa', { href: '#/guia/carga-externa', foto: 'fil.ptfe_entrada', t: 'Carga de filamento externo', d: 'Portabobinas externo' }),
        G('ams-conexion', { href: '#/cap/9', foto: 'ams.abierto', t: 'Filamento en el AMS', d: 'Ranuras, carga automática y cambio de bobinas' }),
        L({ href: '#/cap/13', foto: 'lam.capas', t: 'Laminar en Bambu Studio', d: 'Perfiles, soportes y vista previa' }),
        L({ href: '#/materiales', foto: 'fil.ptfe_entrada', t: 'Elegir el material', d: 'Selector de materiales y secado' }),
        L({ href: '#/cap/15', foto: 'pri.supervision', t: 'Supervisar la impresión', d: 'Cámara, pantalla y Bambu Studio' })] },
      { id: 'mantener', t: 'Mantener', icon: 'wrench', html: [
        G('limpieza-puerta-pantalla-cama', { href: '#/cap/19', foto: 'man.cama', t: 'Limpieza periódica', d: 'Cama, cabezal, extrusor y filtros' }),
        G('limpieza-lubricacion-ejes', { href: '#/cap/20', foto: 'eje.x_aceite', t: 'Lubricar los ejes', d: 'Guías X/Y y husillos Z' }),
        G('cambio-hotend-oficial', null) || G('cambio-hotend'),
        G('cold-pull', { href: '#/cap/18', foto: 'hot.cortar', t: 'Limpieza de la boquilla', d: 'Hotend y boquillas' }),
        L({ href: '#/mantenimiento', foto: 'man.productos', t: 'Calendario y registro', d: 'Qué toca hacer y cuándo' }),
        G('cambio-filtro-aire', null)] },
      { id: 'resolver', t: 'Resolver problemas', icon: 'pulse', html: [
        L({ href: '#/diagnostico', foto: 'pt.hms', t: '¿Qué problema presenta?', d: 'Diagnóstico por síntomas y códigos HMS' }),
        L({ href: '#/defectos', foto: 'def.warping', t: 'Galería de defectos', d: H.defects.length + ' defectos, todos con imagen de referencia' }),
        G('boquilla-obstruida', { href: '#/defectos?d=obstruida', foto: 'def.obstruida', t: 'Boquilla obstruida', d: 'Síntomas y causas' }),
        G('optimizar-primera-capa', { href: '#/cap/16', foto: 'def.adhesion', t: 'Problemas de primera capa', d: 'Adhesión y altura de la primera capa' }),
        G('no-enciende', { href: '#/diagnostico', foto: 'enc.interruptor_on', t: 'La impresora no enciende', d: 'Comprobaciones seguras' }),
        G('acumulacion-hotend', { href: '#/comparador', foto: 'def.subextrusion', t: 'Comparador de calidad', d: 'Correcto frente a incorrecto' })] }
    ];
    const c27 = H.chapterByNum[27];
    if (c27) {
      const lg = H.guidesForChapter(27);
      segs.push({ id: 'laser', t: 'Láser (opcional)', icon: 'laser', note: 'Accesorio opcional: la ACP no lo ha adquirido. Contenido informativo para evaluar su compra y operarlo con seguridad.', html: [
        L({ href: '#/cap/27', foto: c27.portada || ((H.photos.find((p) => /^27\./.test(p.sec)) || {}).k) || '', icon: 'laser', t: c27.titulo, d: c27.resumen })].concat(lg.map(guideCard)) });
    }
    segs.forEach((s) => { s.html = s.html.filter(Boolean); });
    return segs;
  }

  H.route(/^\/$/, (main) => {
    const hero = H.photos.find((p) => p.hero) || H.photos[0];
    const c = { green: 0, yellow: 0, red: 0, gray: 0 }; H.maintActivities.forEach((a) => { const s = H.maintStatus(a); if (c[s.cls] != null) c[s.cls]++; });
    const revisadas = H.photos.filter((p) => H.isTaken(p.c)).length, verif = H.verify.filter((v) => (H.store.get('verif', {})[v.id] || {}).ok).length;
    const last = H.store.get('ultimo', null), lastCh = last && H.chapterByNum[last];
    const segs = segmentos(); let segAct = H.store.get('segInicio', 'empezar'); if (!segs.some((s) => s.id === segAct)) segAct = 'empezar';
    const guias = H.allGuides();
    main.innerHTML = page(
      '<section class="hero"><div class="hero-copy"><div class="inst"><img class="inst-logo-img" src="' + esc(H.logoBlanco || 'assets/img/logo-acp-blanco.png') + '" alt="Canal de Panamá"><div class="inst-txt"><b>División de Ingeniería</b>Manual de uso interno</div></div>' +
      '<div class="eyebrow">Manual interactivo · Uso, operación y mantenimiento</div><h1>Bambu Lab H2S</h1>' +
      '<p>Todo lo necesario para operar, imprimir, mantener y diagnosticar la impresora 3D H2S de una sola boquilla, con guías paso a paso e imágenes oficiales.</p>' +
      '<div class="hero-actions"><a class="btn primary lg" href="#/' + (lastCh ? 'cap/' + last : 'guia/primera-impresion') + '">' + ic('play', 'sm') + (lastCh ? 'Continuar: cap. ' + last : 'Primera impresión guiada') + '</a><a class="btn glass lg" href="#/guias">' + ic('graduation', 'sm') + 'Guías paso a paso</a></div></div>' +
      '<div class="hero-media">' + H.photoSlot(hero.c, { noOpen: true }) + '</div></section>' +
      '<section class="ask-box"><div class="ask-head"><span class="ask-ico">' + ic('sparkle') + '</span><div><b>¿Qué necesita hacer o qué le pasa a la impresora?</b><span>Escríbalo con sus palabras, aunque tenga errores, o dígalo en voz alta. El asistente busca en todo el manual.</span></div></div><div id="askHome"></div></section>' +
      '<section class="seg-wrap"><div class="segmented" role="tablist" aria-label="Temas">' + segs.map((s) => '<button role="tab" data-seg="' + s.id + '" aria-selected="' + (s.id === segAct) + '">' + ic(s.icon, 'sm') + '<span>' + esc(s.t) + '</span></button>').join('') + '</div>' +
      segs.map((s) => '<div class="seg-panel" data-seg-panel="' + s.id + '"' + (s.id === segAct ? '' : ' hidden') + '>' + (s.note ? '<p class="small seg-note">' + ic('info', 'sm') + esc(s.note) + '</p>' : '') + '<div class="icards">' + s.html.join('') + '</div></div>').join('') + '</section>' +
      '<div class="section-head"><h2>' + ic('graduation') + ' Guías paso a paso</h2><a class="btn sm ghost" href="#/guias">Ver las ' + guias.length + ' guías' + ic('arrowR', 'sm') + '</a></div>' +
      '<div class="hscroll">' + guias.slice(0, 10).map(guideCard).join('') + '</div>' +
      ((H.videos || []).length ? '<div class="section-head"><h2>' + ic('video') + ' Videos oficiales</h2><a class="btn sm ghost" href="#/videos">Ver los ' + H.videos.length + ' videos' + ic('arrowR', 'sm') + '</a></div>' +
        '<div class="hscroll vids">' + H.videos.filter((v) => /H2S/.test(v.modelo)).concat(H.videos.filter((v) => !/H2S/.test(v.modelo))).slice(0, 6).map(videoCard).join('') + '</div>' : '') +
      '<div class="grid c2 home-status">' +
      '<a class="card link" href="#/mantenimiento"><div class="row" style="justify-content:space-between"><h3 style="margin:0">' + ic('calendar', 'sm') + ' Estado del mantenimiento</h3>' + ic('chevR', 'sm') + '</div><div class="legend" style="margin-top:12px">' +
      [['green', 'Al día'], ['yellow', 'Próximo'], ['red', 'Vencido'], ['gray', 'Pendiente']].map((x) => '<span><span class="status-dot st-' + x[0] + '"></span>' + c[x[0]] + ' ' + x[1] + '</span>').join('') + '</div></a>' +
      '<a class="card link" href="#/verificar"><div class="row" style="justify-content:space-between"><h3 style="margin:0">' + ic('clipboard', 'sm') + ' Revisión del contenido</h3>' + ic('chevR', 'sm') + '</div>' +
      '<div class="small" style="margin-top:12px">Datos verificados en el equipo: <b>' + verif + ' / ' + H.verify.length + '</b> · Imágenes revisadas: <b>' + revisadas + ' / ' + H.photos.length + '</b></div><div class="meter" style="margin-top:8px"><i style="width:' + (verif / H.verify.length * 100) + '%"></i></div></a></div>' +
      '<details class="parts-acc"><summary>' + ic('list', 'sm') + 'Contenido completo del manual (' + H.chapters.length + ' capítulos)</summary><div class="parts">' +
      H.parts.map((p) => '<a class="part-row" href="#/cap/' + p.caps[0] + '"><span class="roman">' + p.id + '</span><div><b>' + esc(p.titulo) + '</b><div class="chs">' + p.caps.filter((n) => H.chapterByNum[n]).map((n) => '<span class="badge">' + n + '. ' + esc(H.chapterByNum[n].titulo) + '</span>').join('') + '</div></div>' + ic('chevR') + '</a>').join('') + '</div></details>', true);
    if (W.asistente) W.asistente(H.$('#askHome', main), { compact: true });
    main.addEventListener('click', (e) => {
      const b = e.target.closest('[data-seg]'); if (!b) return;
      H.store.set('segInicio', b.dataset.seg);
      H.$$('[data-seg]', main).forEach((x) => x.setAttribute('aria-selected', x === b));
      H.$$('[data-seg-panel]', main).forEach((p) => { p.hidden = p.dataset.segPanel !== b.dataset.seg; });
    });
  });

  /* ============================== CAPÍTULO ============================== */
  const PORTADAS = { 8: 'fil.ptfe_entrada', 22: 'pt.firmware', 24: 'man.productos', 26: 'gen.hero' };
  H.route(/^\/cap\/(\d+)(?:\/([\d.]+))?$/, (main, m) => {
    const n = +m[1], c = H.chapterByNum[n];
    if (!c) { main.innerHTML = page('<div class="empty-state">' + ic('help') + '<h2>Capítulo no encontrado</h2><p><a href="#/indice">Ver índice</a></p></div>'); return; }
    H.store.set('ultimo', n);
    const pt = partOf(n) || { id: '', titulo: '', caps: [n] }, prev = H.chapterByNum[n - 1], next = H.chapterByNum[n + 1];
    const fotosCap = H.photos.filter((p) => parseInt(p.sec, 10) === n || (p.usos || []).some((u) => parseInt(u, 10) === n));
    const guias = H.guidesForChapter(n), vids = H.videosForChapter(n);
    const cover = c.portada || (fotosCap.find((p) => parseInt(p.sec, 10) === n && p.tipo !== 'L') || fotosCap[0] || {}).k || PORTADAS[n] || 'gen.hero';
    const bm = (id) => '<button class="icon-btn" data-bm="' + id + '" aria-pressed="' + H.isBookmarked(id) + '" aria-label="Marcador" title="Agregar o quitar marcador">' + ic(H.isBookmarked(id) ? 'bookmarkFill' : 'bookmark', 'sm') + '</button>';
    const li = (it) => '<li class="' + (/\[opcional\]/.test(it) ? 'tag-opt' : '') + '">' + ic(/\[verificar/.test(it) ? 'alert' : 'check', 'sm') + '<span>' + H.tagBadges(it) + '</span></li>';
    const mods = c.modulos || [];
    const words = (t) => H.norm(t).split(/[^a-z0-9]+/).filter((w) => w.length > 4);
    const related = (s) => {
      const ws = words(s.t + ' ' + (s.items || []).join(' ')); let best = null, bs = 0;
      fotosCap.forEach((p) => { if (p.tipo === 'L') return; const t = H.norm(p.t + ' ' + p.comp); const sc = ws.filter((w) => t.indexOf(w) >= 0).length; if (sc > bs) { bs = sc; best = p; } });
      return best ? best.k : cover;
    };
    let cur = m[2] && c.secciones.some((s) => s.id === m[2]) ? m[2] : c.secciones[0].id;
    const secGuides = (s) => guias.filter((g) => g.sec === s.id);
    const tabs = [['contenido', 'Contenido', 'book', c.secciones.length], ['guias', 'Guías paso a paso', 'graduation', guias.length], ['videos', 'Videos', 'video', vids.length], ['imagenes', 'Imágenes', 'image', fotosCap.length]].filter((t) => t[0] === 'contenido' || t[3]);
    main.innerHTML = page(
      crumb([['Parte ' + pt.id + ' · ' + pt.titulo, '#/cap/' + pt.caps[0]], ['Capítulo ' + n, null]]) +
      '<header class="ch-hero"><div class="ch-hero-txt"><div class="ch-num">' + n + '</div><div><div class="eyebrow">' + ic(c.icon, 'sm') + 'Parte ' + pt.id + ' · ' + esc(pt.titulo) + '</div><h1>' + esc(c.titulo) + '</h1><p class="lead">' + esc(c.resumen) + '</p>' +
      '<div class="ch-meta"><span class="badge blue">Nivel: ' + esc(c.nivel) + '</span>' + (c.opcional ? '<span class="badge amber">Accesorio opcional · no adquirido</span>' : '') + '</div>' +
      '<div class="ch-actions"><button class="btn sm" data-bm="' + n + '" aria-pressed="' + H.isBookmarked(String(n)) + '">' + ic(H.isBookmarked(String(n)) ? 'bookmarkFill' : 'bookmark', 'sm') + (H.isBookmarked(String(n)) ? 'Quitar marcador' : 'Marcar capítulo') + '</button>' +
      '<button class="btn sm" onclick="window.print()">' + ic('printer', 'sm') + 'Imprimir</button></div></div></div>' +
      '<div class="ch-hero-img" data-gallery>' + H.photoSlot(cover, { noCaption: true, noOpen: true }) + '</div></header>' +
      '<div class="ch-tabs segmented" role="tablist" aria-label="Partes del capítulo">' + tabs.map((t, i) => '<button role="tab" data-tab="' + t[0] + '" aria-selected="' + (i === 0) + '">' + ic(t[2], 'sm') + '<span>' + t[1] + '</span><span class="cnt">' + t[3] + '</span></button>').join('') + '</div>' +
      // ---- Contenido: una sección a la vez
      '<div data-panel="contenido"><div class="ch-body"><nav class="sec-nav" aria-label="Secciones del capítulo"><ol>' +
      c.secciones.map((s) => '<li><button data-sec-go="' + s.id + '" class="' + (s.id === cur ? 'active' : '') + '"><span class="sn">' + s.id + '</span><span class="st">' + esc(s.t) + '</span></button></li>').join('') + '</ol>' +
      '<button class="btn sm ghost" data-all>' + ic('list', 'sm') + 'Ver todas las secciones</button></nav><div class="sec-stage">' +
      c.secciones.map((s) => {
        const ph = H.photosForSection(s.id), md = mods.filter((x) => x.sec === s.id), sg = secGuides(s);
        const imgs = ph.length ? '<div class="photo-grid big" data-gallery>' + ph.map((p) => H.photoSlot(p.c, { compact: true, reuse: p.sec !== s.id })).join('') + '</div>'
          : '<div class="photo-grid big one" data-gallery>' + H.photoSlot(related(s), { compact: true, reuse: true }) + '</div>';
        return '<section class="sec" id="s-' + s.id + '" data-sec="' + s.id + '"' + (s.id === cur ? '' : ' hidden') + '><div class="sec-head"><span class="n">' + s.id + '</span><h2>' + esc(s.t) + '</h2>' + bm(s.id) + '</div>' +
          '<div class="sec-grid"><ul class="plan-list">' + (s.items || []).map(li).join('') + '</ul>' + imgs + '</div>' +
          sg.map((g) => '<div class="sec-guide">' + guideCard(g) + '</div>').join('') +
          md.map((x) => { const t = modTitle(x.m); return '<div class="module-embed"><div class="row" style="justify-content:space-between"><b>' + ic(t[1], 'sm') + ' ' + esc(t[0]) + '</b>' + (t[2] ? '<a class="btn sm ghost" href="' + t[2] + '">Abrir en pantalla completa' + ic('arrowR', 'sm') + '</a>' : '') + '</div><div data-mod="' + esc(x.m) + '"></div></div>'; }).join('') + '</section>';
      }).join('') + '<nav class="sec-pager" aria-label="Secciones"></nav></div></div>' +
      '<details class="phase-mini"><summary>' + ic('info', 'sm') + 'Sobre el contenido de este capítulo</summary><p>Las etiquetas indican el origen de cada dato: [oficial] procede de Bambu Lab; [ACP] es una recomendación institucional; [verificar] debe confirmarse en el equipo de la ACP; [opcional] es un accesorio o función opcional. Las guías paso a paso oficiales son traducciones internas de la wiki de Bambu Lab.</p></details></div>' +
      (guias.length ? '<div data-panel="guias" hidden><div class="icards">' + guias.map(guideCard).join('') + '</div></div>' : '') +
      (vids.length ? '<div data-panel="videos" hidden><p class="small muted">' + ic('info', 'sm') + ' Los videos requieren internet. Si la red no permite YouTube, use «En el teléfono» y escanee el código QR.</p><div class="vgrid">' + vids.map(videoCard).join('') + '</div></div>' : '') +
      (fotosCap.length ? '<div data-panel="imagenes" hidden><div class="photo-grid big" data-gallery>' + fotosCap.map((p) => H.photoSlot(p.c, { compact: true })).join('') + '</div></div>' : '') +
      '<nav class="pager" aria-label="Capítulos">' + (prev ? '<a href="#/cap/' + prev.n + '"><small>' + ic('chevL', 'sm') + 'Anterior</small><b>' + prev.n + '. ' + esc(prev.titulo) + '</b></a>' : '<span class="empty"></span>') +
      (next ? '<a class="next" href="#/cap/' + next.n + '"><small>Siguiente' + ic('chevR', 'sm') + '</small><b>' + next.n + '. ' + esc(next.titulo) + '</b></a>' : '<span class="empty"></span>') + '</nav>');
    mountAll(main);
    let all = false;
    const ids = c.secciones.map((s) => s.id);
    function showSec(id, scroll) {
      cur = id;
      H.$$('.sec', main).forEach((s) => { s.hidden = !all && s.dataset.sec !== id; });
      H.$$('[data-sec-go]', main).forEach((b) => b.classList.toggle('active', !all && b.dataset.secGo === id));
      const k = ids.indexOf(id), pg = H.$('.sec-pager', main), P = c.secciones[k - 1], N = c.secciones[k + 1];
      pg.innerHTML = all ? '' : (P ? '<button class="btn" data-sec-go="' + P.id + '">' + ic('chevL', 'sm') + P.id + ' ' + esc(P.t) + '</button>' : '<span></span>') + (N ? '<button class="btn primary" data-sec-go="' + N.id + '">' + N.id + ' ' + esc(N.t) + ic('chevR', 'sm') + '</button>' : '<span></span>');
      const b = H.$('[data-all]', main); b.innerHTML = ic('list', 'sm') + (all ? 'Ver una sección a la vez' : 'Ver todas las secciones');
      if (scroll) { const st = H.$('.ch-tabs', main); if (st) st.scrollIntoView({ block: 'start', behavior: 'smooth' }); }
    }
    showSec(cur, false);
    main.addEventListener('click', (e) => {
      const g = e.target.closest('[data-sec-go]'); if (g) { all = false; showSec(g.dataset.secGo, true); H.setHash('#/cap/' + n + '/' + g.dataset.secGo); return; }
      if (e.target.closest('[data-all]')) { all = !all; showSec(cur, false); return; }
      const t = e.target.closest('[data-tab]');
      if (t) { H.$$('[data-tab]', main).forEach((x) => x.setAttribute('aria-selected', x === t)); H.$$('[data-panel]', main).forEach((p) => { p.hidden = p.dataset.panel !== t.dataset.tab; }); return; }
      const b = e.target.closest('[data-bm]'); if (!b) return;
      const on = H.toggleBookmark(b.dataset.bm);
      H.$$('[data-bm="' + b.dataset.bm + '"]', main).forEach((x) => {
        x.setAttribute('aria-pressed', on);
        if (x.classList.contains('btn')) x.innerHTML = ic(on ? 'bookmarkFill' : 'bookmark', 'sm') + (on ? 'Quitar marcador' : 'Marcar capítulo');
        else x.innerHTML = ic(on ? 'bookmarkFill' : 'bookmark', 'sm');
      });
    });
    setTimeout(() => { const d = document.documentElement; if (d.scrollHeight <= d.clientHeight + 40) H.markRead(n); }, 300);
  });

  /* =============================== ÍNDICE =============================== */
  H.route(/^\/indice$/, (main) => {
    let tag = '';
    const total = H.chapters.reduce((a, c) => a + c.secciones.length, 0);
    const TAGS = [['', 'Todos'], ['verificar', 'Por verificar'], ['opcional', 'Opcional'], ['oficial', 'Oficial'], ['ACP', 'Sugerencia ACP']];
    main.innerHTML = page(crumb([['Índice completo', null]]) + head(ic('list', 'sm') + 'Estructura', 'Índice completo del manual', H.parts.length + ' partes · ' + H.chapters.length + ' capítulos · ' + total + ' secciones. Las etiquetas muestran el origen de cada contenido.') +
      '<div class="row" style="justify-content:space-between;margin:14px 0"><div class="chip-row" id="tagF">' + TAGS.map((t) => '<button class="chip" data-tag="' + t[0] + '" aria-pressed="' + (t[0] === '') + '">' + t[1] + '</button>').join('') + '</div>' +
      '<div class="row"><button class="btn sm" data-open-all>' + ic('chevD', 'sm') + 'Expandir todo</button><a class="btn sm ghost" href="../01_Documentos_Fase1/01_Indice_Completo_Manual.html" target="_blank" rel="noopener">' + ic('printer', 'sm') + 'Versión imprimible</a></div></div><div id="idx"></div>');
    const box = H.$('#idx', main);
    function draw(openAll) {
      box.innerHTML = H.parts.map((p) => '<h2 style="margin-top:28px">Parte ' + p.id + ' · ' + esc(p.titulo) + '</h2>' + p.caps.map((n) => {
        const c = H.chapterByNum[n];
        const secs = c.secciones.map((s) => ({ s, items: (s.items || []).filter((it) => !tag || it.indexOf('[' + tag) >= 0) })).filter((x) => !tag || x.items.length);
        if (tag && !secs.length) return '';
        return '<details class="card flat idx-ch"' + (openAll || tag ? ' open' : '') + '><summary><span class="badge blue">' + n + '</span> <b>' + esc(c.titulo) + '</b> <span class="small muted">· ' + c.secciones.length + ' secciones</span></summary>' +
          '<div style="margin-top:10px">' + secs.map((x) => '<div style="margin:10px 0"><a href="#/cap/' + n + '/' + x.s.id + '"><b>' + x.s.id + ' ' + esc(x.s.t) + '</b></a><ul class="small" style="margin:4px 0 0">' + x.items.map((it) => '<li>' + H.tagBadges(it) + '</li>').join('') + '</ul></div>').join('') +
          '<a class="btn sm" href="#/cap/' + n + '">Abrir capítulo ' + ic('arrowR', 'sm') + '</a></div></details>';
      }).join('')).join('');
    }
    main.addEventListener('click', (e) => {
      const t = e.target.closest('[data-tag]'); if (t) { tag = t.dataset.tag; H.$$('#tagF .chip', main).forEach((c) => c.setAttribute('aria-pressed', c === t)); draw(); return; }
      if (e.target.closest('[data-open-all]')) { const any = H.$$('details', box).some((d) => !d.open); H.$$('details', box).forEach((d) => { d.open = any; }); }
    });
    draw();
  });

  /* ========================= MÓDULOS A PANTALLA ========================= */
  const simple = (re, crumbT, eyebrow, title, lead, fn, wide) => H.route(re, (main, m) => {
    main.innerHTML = page(crumb([[crumbT, null]]) + head(eyebrow, title, lead) + '<div id="mod" style="margin-top:18px"></div>', wide);
    fn(H.$('#mod', main), H.params(), m);
  });
  simple(/^\/componentes$/, 'Visor de componentes', ic('target', 'sm') + 'Capítulo 3', 'Visor interactivo de componentes', 'Seleccione un punto sobre la imagen o un nombre de la lista para ver su función, ubicación, mantenimiento y problemas relacionados.', (el, p) => W.componentes(el, p.c), true);
  simple(/^\/materiales$/, 'Selector de materiales', ic('spool', 'sm') + 'Capítulo 8', 'Selector de materiales', 'Requisitos de cámara, ventilación, compatibilidad con AMS y boquillas, secado y precauciones por material.', (el, p) => W.materiales(el, p.m), true);
  simple(/^\/defectos$/, 'Galería de defectos', ic('grid', 'sm') + 'Capítulo 16', 'Galería visual de defectos de impresión', H.defects.length + ' defectos; ' + H.defects.filter((d) => d.foto).length + ' con imagen de referencia oficial. Filtre por categoría o gravedad y abra la ficha de cada defecto.', (el, p) => W.defectos(el, p.d), true);
  simple(/^\/comparador$/, 'Comparador de calidad', ic('compare', 'sm') + 'Capítulos 11, 16, 17, 18 y 20', 'Comparador de calidad', 'Compare un estado correcto con uno incorrecto deslizando el control.', (el) => W.comparador(el), true);
  simple(/^\/diagnostico$/, 'Diagnóstico', ic('pulse', 'sm') + 'Capítulo 23', '¿Qué problema presenta tu impresora?', 'Busque por síntoma, compare por imagen o interprete un código HMS. Cada caso guía con preguntas de sí/no y se detiene cuando hay un riesgo.', (el, p) => W.diagnosticoHome(el, p.q), true);
  simple(/^\/fotos$/, 'Imágenes del manual', ic('camera', 'sm') + 'Fase 1 · Planificación', 'Imágenes del manual', 'Lista maestra de las imágenes oficiales que ilustran el manual: dónde está cada archivo, de qué página de Bambu Lab proviene y en qué capítulos se usa. Marque cada una como revisada al aprobarla.', (el, p) => W.fotos(el, { d: p.d || '' }), true);
  simple(/^\/verificar$/, 'Datos por verificar', ic('clipboard', 'sm') + 'Fase 1 · Planificación', 'Datos técnicos por confirmar en el equipo', 'Datos que no se pueden asumir desde la documentación oficial o que presentan discrepancias. Anote el valor observado en la impresora de la ACP.', (el) => W.verificar(el), true);

  H.route(/^\/diagnostico\/([\w-]+)$/, (main, m) => {
    const T = H.diagTrees.find((t) => t.id === m[1]);
    main.innerHTML = page(crumb([['Diagnóstico', '#/diagnostico'], [T ? T.titulo : m[1], null]]) + head(ic('pulse', 'sm') + 'Asistente de diagnóstico', T ? T.titulo : 'Caso no encontrado', T ? 'Síntomas: ' + esc(T.sintomas.join(' · ')) : '') +
      '<div class="callout warning" style="margin-top:14px"><div class="ico">' + ic('alert', 'sm') + '</div><div><b class="sig">ADVERTENCIA</b><p>No abra cubiertas eléctricas, no puentee sensores ni desactive mecanismos de seguridad. Si el asistente indica detener el uso, apague la impresora y avise al técnico autorizado.</p></div></div><div id="mod"></div>');
    W.diagnostico(H.$('#mod', main), m[1]);
  });

  /* ========================= GUÍA PASO A PASO ========================= */
  H.route(/^\/(?:tutorial|guia)\/([\w-]+)$/, (main, m) => {
    const G = H.guide(m[1]), cap = G ? parseInt(G.cap, 10) : 0, ch = H.chapterByNum[cap];
    main.innerHTML = page(crumb([['Guías paso a paso', '#/guias']].concat(ch ? [['Cap. ' + cap + ' · ' + ch.titulo, '#/cap/' + cap]] : []).concat([[G ? G.t : 'Guía', null]])) +
      head(ic('graduation', 'sm') + (G && G.oficial ? 'Guía oficial paso a paso' : 'Tutorial paso a paso'), G ? G.t : 'Guía no encontrada', '') +
      '<div id="mod" style="margin-top:14px"></div>', true);
    if (G) W.tutorial(H.$('#mod', main), m[1]);
    else H.$('#mod', main).innerHTML = '<div class="empty-state">' + ic('help') + '<p>No existe la guía «' + esc(m[1]) + '». <a href="#/guias">Ver todas las guías</a></p></div>';
  });

  /* ============================ TODAS LAS GUÍAS ============================ */
  H.route(/^\/guias$/, (main) => {
    const all = H.allGuides();
    const capsUsed = Array.from(new Set(all.map((g) => parseInt(g.cap, 10)))).filter((n) => H.chapterByNum[n]).sort((a, b) => a - b);
    const GRUPOS = [['', 'Todas'], ['empezar', 'Empezar', [1, 2, 3, 4, 5, 6, 7]], ['imprimir', 'Imprimir', [8, 9, 10, 11, 12, 13, 14, 15]], ['calidad', 'Calidad y fallas', [16, 17, 23]], ['mantener', 'Mantener', [18, 19, 20, 21, 22, 24, 25]], ['laser', 'Láser (opcional)', [27]]].filter((g) => !g[2] || all.some((x) => g[2].indexOf(parseInt(x.cap, 10)) >= 0));
    const p = H.params(); let grupo = p.g || '', q = p.q || '', solo = '';
    main.innerHTML = page(crumb([['Guías paso a paso', null]]) + head(ic('graduation', 'sm') + 'Aprender haciendo', 'Guías paso a paso', all.filter((g) => g.oficial).length + ' guías oficiales de Bambu Lab traducidas y ' + all.filter((g) => !g.oficial).length + ' tutoriales del manual. Cada paso tiene imagen, avisos de seguridad y se puede seguir en «Modo taller» junto a la impresora.') +
      '<div class="filters"><div class="segmented sm" role="tablist">' + GRUPOS.map((g) => '<button role="tab" data-g="' + g[0] + '" aria-selected="' + (g[0] === grupo) + '">' + esc(g[1]) + '</button>').join('') + '</div>' +
      '<div class="row"><label class="field-inline">' + ic('search', 'sm') + '<input type="search" id="gq" placeholder="Filtrar guías…" value="' + esc(q) + '" aria-label="Filtrar guías"></label>' +
      '<select id="gs" aria-label="Origen"><option value="">Oficiales y tutoriales</option><option value="of">Solo oficiales</option><option value="tu">Solo tutoriales</option></select></div></div>' +
      '<div id="glist"></div>', true);
    const box = H.$('#glist', main);
    function draw() {
      const nq = H.norm(q.trim()), gr = GRUPOS.find((g) => g[0] === grupo);
      const list = all.filter((g) => (!gr || !gr[2] || gr[2].indexOf(parseInt(g.cap, 10)) >= 0) && (!solo || (solo === 'of') === g.oficial) &&
        (!nq || H.norm(g.t + ' ' + (g.intro || '') + ' ' + g.pasos.map((s) => s.t).join(' ')).indexOf(nq) >= 0));
      if (!list.length) { box.innerHTML = '<div class="empty-state">' + ic('search') + '<p>Ninguna guía coincide. <a href="#/asistente?q=' + encodeURIComponent(q) + '">Preguntar al asistente</a></p></div>'; return; }
      box.innerHTML = capsUsed.map((n) => {
        const gs = list.filter((g) => parseInt(g.cap, 10) === n); if (!gs.length) return '';
        return '<div class="section-head"><h2><span class="badge blue">' + n + '</span> ' + esc(H.chapterByNum[n].titulo) + '</h2>' + (H.chapterByNum[n].opcional ? '<span class="badge amber">Accesorio opcional</span>' : '') + '</div><div class="icards">' + gs.map(H.guideCard).join('') + '</div>';
      }).join('');
    }
    main.addEventListener('click', (e) => { const b = e.target.closest('[data-g]'); if (!b) return; grupo = b.dataset.g; H.$$('[data-g]', main).forEach((x) => x.setAttribute('aria-selected', x === b)); draw(); });
    H.$('#gq', main).addEventListener('input', (e) => { q = e.target.value; draw(); });
    H.$('#gs', main).addEventListener('change', (e) => { solo = e.target.value; draw(); });
    draw();
  });

  /* ================================ VIDEOS ================================ */
  H.route(/^\/videos$/, (main) => {
    const V = H.videos || [], p = H.params();
    const h2s = V.filter((v) => /H2S/.test(v.modelo)), otros = V.filter((v) => !/H2S/.test(v.modelo));
    main.innerHTML = page(crumb([['Videos oficiales', null]]) + head(ic('video', 'sm') + 'Para saber cómo', 'Videos oficiales de Bambu Lab', V.length + ' videos verificados de los canales oficiales de Bambu Lab en YouTube, traducidos y ordenados por tema.') +
      '<div class="callout info"><div class="ico">' + ic('info', 'sm') + '</div><div><p><b>Los videos necesitan internet.</b> El resto del manual funciona sin conexión. Si la red institucional no permite YouTube, pulse «En el teléfono» y escanee el código QR con la cámara de un teléfono con datos. Los videos están en inglés; los títulos y descripciones están traducidos.</p>' +
      '<p class="small"><a href="../01_Documentos_Fase1/08_Tarjetas_QR_Videos.html" target="_blank" rel="noopener">' + ic('printer', 'sm') + ' Tarjetas QR imprimibles para colocar junto a la impresora</a></p></div></div>' +
      (h2s.length ? '<div class="section-head"><h2>' + ic('printer3d') + ' De la H2S</h2></div><div class="vgrid">' + h2s.map(H.videoCard).join('') + '</div>' : '') +
      (otros.length ? '<div class="section-head"><h2>' + ic('book') + ' Bambu Studio y procedimientos generales</h2></div><p class="small muted">Muestran otra impresora (normalmente la X1 Carbon) o una versión anterior de Bambu Studio. El procedimiento explicado es el mismo, pero los menús y la máquina pueden verse distintos.</p><div class="vgrid">' + otros.map(H.videoCard).join('') + '</div>' : ''), true);
    if (p.v) { const el = H.$('#v-' + CSS.escape(p.v), main); if (el) { el.classList.add('flash'); setTimeout(() => el.scrollIntoView({ block: 'center' }), 60); } }
  });

  /* =============================== ASISTENTE =============================== */
  H.route(/^\/asistente$/, (main) => {
    main.innerHTML = page(crumb([['Asistente', null]]) + head(ic('sparkle', 'sm') + 'Buscar con sus palabras', 'Asistente del manual', 'Describa lo que necesita o lo que le pasa a la impresora, aunque lo escriba con errores. El asistente busca en todo el manual y le recomienda guías, capítulos y soluciones. Funciona sin internet.') +
      '<div id="chat" style="margin-top:16px"></div>', true);
    W.asistente(H.$('#chat', main), { q: H.params().q || '' });
  });

  H.route(/^\/mantenimiento$/, (main) => {
    main.innerHTML = page(crumb([['Registro de mantenimiento', null]]) + head(ic('calendar', 'sm') + 'Capítulo 24', 'Calendario y registro de mantenimiento', 'Frecuencias oficiales de Bambu Lab y sugerencias institucionales claramente diferenciadas. El historial se guarda solo en este navegador: exporte respaldos periódicos.') +
      '<div class="legend" style="margin:14px 0"><span><span class="status-dot st-green"></span>Al día</span><span><span class="status-dot st-yellow"></span>Próximo (menos del 15 % del intervalo)</span><span><span class="status-dot st-red"></span>Vencido</span><span><span class="status-dot st-gray"></span>Pendiente de verificación o sin registro inicial</span></div>' +
      '<div id="mod"></div><div class="section-head"><h2>Checklists de uso diario</h2></div><div class="grid c2"><div class="card" id="ck1"></div><div class="card" id="ck2"></div></div>', true);
    W.mantenimiento(H.$('#mod', main), H.params().a);
    W.checklist(H.$('#ck1', main), 'antes-imprimir'); W.checklist(H.$('#ck2', main), 'despues-imprimir');
  });

  /* ============================= MARCADORES ============================= */
  H.route(/^\/marcadores$/, (main) => {
    function draw() {
      const b = H.store.get('marcadores', []);
      main.innerHTML = page(crumb([['Marcadores', null]]) + head(ic('bookmark', 'sm') + 'Personal', 'Marcadores', 'Capítulos y secciones guardados en este navegador.') +
        (b.length ? '<div style="display:grid;gap:8px;margin-top:16px">' + b.map((x) => { const n = parseInt(x.id, 10); return '<div class="card flat row" style="justify-content:space-between"><a href="#/cap/' + n + (x.id.indexOf('.') > 0 ? '/' + x.id : '') + '"><b>' + esc(H.sectionTitle(x.id)) + '</b></a><span class="row"><span class="small muted">' + esc(x.fecha) + '</span><button class="icon-btn" data-rm="' + esc(x.id) + '" aria-label="Quitar marcador">' + ic('trash', 'sm') + '</button></span></div>'; }).join('') + '</div>'
          : '<div class="empty-state">' + ic('bookmark') + '<p>Aún no hay marcadores. Use el icono ' + ic('bookmark', 'sm') + ' junto a cada sección.</p></div>'));
    }
    main.addEventListener('click', (e) => { const r = e.target.closest('[data-rm]'); if (r) { H.toggleBookmark(r.dataset.rm); draw(); } });
    draw();
  });

  /* =============================== ACERCA =============================== */
  H.route(/^\/acerca$/, (main) => {
    const docs = [['01_Indice_Completo_Manual.html', 'Índice completo del manual'], ['02_Bocetos_Interfaz.html', 'Bocetos de la interfaz'], ['03_Lista_Maestra_Imagenes.html', 'Lista maestra de imágenes (fichas)'], ['04_Checklist_Imprimible_Imagenes.html', 'Checklist imprimible de imágenes'], ['05_Guia_Imagenes_y_Fuentes.html', 'Guía de imágenes y fuentes'], ['06_Datos_Tecnicos_Por_Verificar.html', 'Datos técnicos por verificar'], ['08_Tarjetas_QR_Videos.html', 'Tarjetas QR de los videos oficiales'], ['09_Revision_Guias_Paso_a_Paso.html', 'Revisión de las guías paso a paso']];
    main.innerHTML = page(crumb([['Acerca del prototipo', null]]) + head(ic('info', 'sm') + 'Fase 1 · v0.2', 'Acerca del prototipo', 'Manual interactivo local: HTML, CSS y JavaScript sin servicios externos obligatorios. Funciona sin conexión abriendo index.html.') +
      '<div class="grid c2" style="margin-top:18px"><div class="card"><h3>' + ic('check', 'sm') + ' Qué funciona en este prototipo</h3><ul class="small"><li>' + H.chapters.length + ' capítulos en ' + H.parts.length + ' partes, con una sección a la vez, pestañas de guías, videos e imágenes, y anterior/siguiente.</li><li>' + Object.keys(H.guias || {}).length + ' guías oficiales paso a paso traducidas, con imagen en cada paso, avisos de seguridad, progreso guardado, lectura en voz alta y «Modo taller».</li><li>Asistente que entiende errores de escritura y frases coloquiales; dictado por voz opcional (con aviso previo).</li><li>' + (H.videos || []).length + ' videos oficiales de Bambu Lab con código QR para abrirlos en el teléfono.</li><li>Visor de imágenes a pantalla completa con zoom; ' + H.photos.length + ' imágenes de la lista maestra y ' + (H.guiaFotos || []).length + ' de las guías.</li><li>Diagnóstico por síntomas, intérprete de códigos HMS, galería de defectos (todos con imagen), comparador y selector de materiales.</li><li>Capítulo 27 del módulo láser como accesorio opcional (no adquirido por la ACP), con tabla de materiales.</li><li>Registro de mantenimiento con estados, enlace a la guía de cada tarea y exportación CSV/JSON.</li><li>Búsqueda global (Ctrl + K o «/»), marcadores, progreso de lectura y tema claro/oscuro.</li></ul></div>' +
      '<div class="card"><h3>' + ic('lock', 'sm') + ' Privacidad y límites</h3><ul class="small"><li>No se conecta con la impresora ni envía comandos.</li><li>No requiere cuentas. Solo los videos (YouTube) y el dictado por voz opcional usan internet; todo lo demás funciona sin conexión.</li><li>Los datos (historial, marcadores, verificaciones) se guardan solo en este navegador mediante almacenamiento local.</li><li>Si se borran los datos del navegador, se pierde el historial: exporte respaldos.</li></ul>' +
      '<div class="row" style="margin-top:12px"><button class="btn sm" data-exp>' + ic('download', 'sm') + 'Exportar todos los datos locales</button><label class="btn sm">' + ic('upload', 'sm') + 'Importar<input type="file" accept=".json,application/json" data-imp hidden></label><button class="btn sm ghost" data-reset>' + ic('trash', 'sm') + 'Borrar datos locales</button></div></div></div>' +
      '<div class="section-head"><h2>Documentos de la Fase 1</h2></div><div class="grid c3">' + docs.map((d) => '<a class="card link" href="../01_Documentos_Fase1/' + d[0] + '" target="_blank" rel="noopener"><div class="eyebrow">' + ic('file', 'sm') + 'Documento</div><b>' + esc(d[1]) + '</b><p class="small muted mono" style="word-break:break-all">' + d[0] + '</p></a>').join('') + '</div>' +
      '<div class="section-head"><h2>Flujo de trabajo de las imágenes</h2></div><ol class="small"><li>Las imágenes oficiales están en <span class="mono">BAMBULAB_H2S_MANUAL/&lt;carpeta&gt;/</span> con su nombre exacto; las de las guías, en <span class="mono">30_Guias_Paso_a_Paso</span>. El logotipo se tomó de pancanal.com: confirme con comunicación corporativa que es la versión vigente.</li><li>Revise las dudas de cada guía en «Revisión de las guías paso a paso» antes de usarla en el equipo.</li><li>Revise cada imagen en «Imágenes del manual» o con la checklist imprimible y márquela como revisada.</li><li>Para sustituir una imagen por una fotografía propia, guárdela con el mismo nombre de archivo (vea la guía de imágenes).</li><li>Complete «Datos por verificar» con los valores observados en el equipo.</li><li>Con la revisión y los datos completos se inicia la Fase 2.</li></ol>');
    const KEYS = ['mantRegistros', 'horas', 'marcadores', 'leidos', 'fotosTomadas', 'verif', 'hotspots', 'tema', 'gruposCerrados', 'ultimo'];
    const allKeys = () => { const ks = KEYS.slice(); try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && k.indexOf('h2s.') === 0 && ks.indexOf(k.slice(4)) < 0) ks.push(k.slice(4)); } } catch (e) { /* sin acceso */ } return ks; };
    main.addEventListener('click', (e) => {
      if (e.target.closest('[data-exp]')) { const o = {}; allKeys().forEach((k) => { const v = H.store.get(k, undefined); if (v !== undefined) o[k] = v; }); H.download('datos_manual_H2S_' + H.today() + '.json', JSON.stringify({ app: 'manual-h2s', tipo: 'completo', exportado: new Date().toISOString(), datos: o }, null, 2), 'application/json'); }
      if (e.target.closest('[data-reset]') && confirm('¿Borrar todos los datos guardados por el manual en este navegador (historial, marcadores, verificaciones, imágenes revisadas)? Exporte antes un respaldo.')) {
        allKeys().forEach((k) => { try { localStorage.removeItem('h2s.' + k); } catch (er) { /* sin acceso */ } });
        H.toast('Datos locales borrados'); setTimeout(() => location.reload(), 600);
      }
    });
    main.addEventListener('change', (e) => {
      if (!e.target.matches('[data-imp]')) return; const f = e.target.files[0]; if (!f) return;
      const rd = new FileReader(); rd.onload = () => {
        try { const d = JSON.parse(rd.result); if (!d || d.app !== 'manual-h2s' || !d.datos) throw new Error('No es un respaldo completo del manual (use «Importar JSON» del módulo de mantenimiento para respaldos de historial).'); if (!confirm('Esto reemplazará los datos locales actuales por los del archivo. ¿Continuar?')) return; Object.keys(d.datos).forEach((k) => H.store.set(k, d.datos[k])); H.toast('Datos importados'); setTimeout(() => location.reload(), 600); }
        catch (er) { alert('No se pudo importar: ' + er.message); }
      }; rd.readAsText(f);
    });
  });
})();
