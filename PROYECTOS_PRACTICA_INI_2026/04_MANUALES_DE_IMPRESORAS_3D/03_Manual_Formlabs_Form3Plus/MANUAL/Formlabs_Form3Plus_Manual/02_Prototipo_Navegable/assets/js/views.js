/* =====================================================================
   Vistas principales: inicio, capítulos, índice, guía rápida, búsqueda,
   marcadores, listas de verificación, imágenes, PDF e información del
   documento. Las herramientas interactivas se registran en sus archivos.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $, $$, norm } = H;
  const ic = H.icon;
  const page = (inner, wide) => '<div class="page' + (wide ? ' wide' : '') + '">' + inner + '</div>';
  const crumb = (items) => '<nav class="breadcrumb" aria-label="Ruta de navegación"><a href="#/">' + ic('home', 'sm') + ' Inicio</a>' +
    items.map((it) => ic('chevR', 'sm') + (it[1] ? '<a href="' + it[1] + '">' + esc(it[0]) + '</a>' : '<span>' + esc(it[0]) + '</span>')).join('') + '</nav>';
  const cfg = H.cfg;

  /* ---------- Páginas de herramientas (módulo a pantalla completa) ---------- */
  H.toolPage = function (re, modId, eyebrowIcon, eyebrow, title, lead, wide) {
    H.route(re, (main) => {
      main.innerHTML = page(H.pageHead(eyebrowIcon, eyebrow, title, lead) + '<div class="tool-body"></div>', wide !== false);
      const def = H.modules[modId]; const box = $('.tool-body', main);
      if (!def) { box.innerHTML = '<p class="muted">Módulo no disponible.</p>'; return; }
      def.render(box, Object.assign({ embedded: false }, H.params()));
    });
  };

  /* ---------- Inicio ---------- */
  const SEGMENTOS = [
    ['empezar', 'cube', 'Empezar', [[5, 'Instalación y primer encendido'], [4, 'Seguridad y manipulación de resinas'], [3, 'Identificación de componentes'], [6, 'Pantalla táctil'], [15, 'Instalar PreForm']]],
    ['imprimir', 'play', 'Imprimir', [[19, 'Proceso completo de impresión'], [16, 'Uso completo de PreForm'], [11, 'Cambio de resina'], [13, 'Grey Resin'], [14, 'Flame Retardant Resin']]],
    ['posprocesar', 'wash', 'Posprocesar', [[20, 'Retirada segura de piezas'], [21, 'Form Wash: lavado'], [22, 'Form Cure: curado'], [23, 'Soportes y acabado']]],
    ['mantener', 'wrench', 'Mantener', [[25, 'Mantenimiento preventivo'], [26, 'Calendario de mantenimiento'], [8, 'Tanque de resina'], [24, 'Calibración y verificación']]],
    ['resolver', 'pulse', 'Resolver problemas', [[29, 'Recuperación tras una impresión fallida'], [28, 'Problemas de calidad'], [30, 'Diagnóstico interactivo'], [31, 'Códigos de error'], [27, 'Mantenimiento correctivo']]]
  ];
  function firstImage(c) { const m = String(c.html || '').match(/data-img="([^"]+)"/g) || []; for (const x of m) { const id = x.slice(10, -1); const p = H.P(id); if (p && p.tipo !== 'pendiente') return id; } return null; }
  const icard = (href, imgId, icon, t, d, tag) => '<a class="icard" href="' + href + '"><span class="icard-img">' +
    (imgId && H.P(imgId) ? '<img src="' + esc(H.photoSrc(H.P(imgId))) + '" alt="" loading="lazy">' : '<span class="icard-ico">' + ic(icon, 'lg') + '</span>') +
    (tag ? '<span class="icard-tag">' + esc(tag) + '</span>' : '') + '</span><span class="icard-body"><b>' + esc(t) + '</b>' + (d ? '<span>' + esc(d) + '</span>' : '') + '</span></a>';

  H.route(/^\/$/, (main) => {
    const leidos = H.store.get('leidos', {}); const nLe = Object.keys(leidos).length; const nCap = (H.chapters || []).length;
    const due = H.maintSummary ? H.maintSummary() : null;
    const hero = cfg.portada && H.P(cfg.portada) ? H.figure(cfg.portada, { noCaption: true }) : '';
    let html = '<section class="hero"><div class="hero-copy">' +
      '<div class="inst"><img class="inst-logo-img" src="assets/img/logo-acp-blanco.png" alt="Canal de Panamá"><div class="inst-txt"><b>' + esc(cfg.division || 'División de Ingeniería') + '</b>' + esc(cfg.laboratorio || 'Laboratorio de impresión 3D') + '</div></div>' +
      '<div class="eyebrow">Manual interactivo · Operación, mantenimiento y diagnóstico</div>' +
      '<h1>Formlabs Form 3+</h1>' +
      '<p>' + esc(cfg.subtitulo || '') + '. Procedimientos verificados con la documentación oficial de Formlabs, para quien empieza y para el técnico experimentado.</p>' +
      '<div class="hero-actions"><a class="btn primary lg" href="#/guia-rapida">' + ic('play', 'sm') + ' Guía rápida de impresión</a>' +
      '<a class="btn glass lg" href="' + esc(H.PDF_URL) + '" target="_blank" rel="noopener">' + ic('pdf', 'sm') + ' Abrir el PDF</a></div></div>' +
      '<div class="hero-media">' + hero + '</div></section>';
    html += '<div class="ask-box" role="search"><div class="ask-head"><span class="ask-ico">' + ic('search') + '</span><div><b>¿Qué necesita hacer o qué le pasa a la impresora?</b><span>Escriba un síntoma, un mensaje de la pantalla, un componente o una tarea. El buscador revisa todo el manual.</span></div></div>' +
      '<form class="ask-form" id="askForm"><label class="ask-in">' + ic('search', 'sm') + '<input id="askIn" type="search" placeholder="Ej.: «la pieza se quedó pegada en el tanque» o «Resin Tank not detected»" aria-label="Buscar síntoma o tarea"></label><button class="btn primary" type="submit">' + ic('arrowR', 'sm') + ' Buscar</button></form>' +
      '<div class="ask-sug chip-row">' + H.SUGERENCIAS.slice(0, 6).map((s) => '<button type="button" class="chip" data-q="' + esc(s) + '">' + esc(s) + '</button>').join('') + '</div><div id="askRes"></div></div>';
    html += '<div class="seg-wrap"><div class="segmented" role="tablist">' + SEGMENTOS.map((s, i) => '<button role="tab" aria-selected="' + (i === 0) + '" data-seg="' + s[0] + '">' + ic(s[1], 'sm') + s[2] + '</button>').join('') + '</div><div class="seg-panel" id="segPanel"></div></div>';
    html += '<div class="section-head"><h2>Herramientas interactivas</h2><span class="muted small">Funcionan sin conexión; los registros se guardan en este navegador.</span></div><div class="grid c4">' +
      H.TOOLS.map((t, i) => '<a class="tile ' + ['', 'green', 'amber', ''][i % 4] + '" href="' + t[0] + '"><span class="t-ico">' + ic(t[1]) + '</span><b>' + esc(t[2]) + '</b>' + ic('arrowR', 'sm').replace('class="i sm"', 'class="i sm arrow"') + '</a>').join('') + '</div>';
    html += '<div class="section-head"><h2>Contenido del manual</h2><a class="btn sm" href="#/indice">' + ic('list', 'sm') + ' Índice completo</a></div><div class="parts">' +
      (H.parts || []).map((p) => '<a class="part-row" href="#/cap/' + p.caps[0] + '"><span class="roman">' + p.id + '</span><span><b>' + esc(p.titulo) + '</b><span class="chs">' +
        p.caps.map((n) => '<span class="badge' + (leidos[n] ? ' green' : '') + '">' + n + '</span>').join('') + '</span></span>' + ic('chevR') + '</a>').join('') + '</div>';
    html += '<div class="grid c3 home-status"><div class="card"><div class="stat"><b>' + nLe + ' / ' + nCap + '</b><span>Capítulos leídos en este navegador</span></div><div class="meter" style="margin-top:10px"><i style="width:' + (nCap ? nLe / nCap * 100 : 0) + '%"></i></div></div>' +
      '<div class="card"><div class="stat"><b>' + (due ? due.vencidas : 0) + '</b><span>Tareas de mantenimiento vencidas · ' + (due ? due.proximas : 0) + ' próximas</span></div><a class="btn sm" style="margin-top:10px" href="#/mantenimiento">' + ic('calendar', 'sm') + ' Abrir calendario</a></div>' +
      '<div class="card"><div class="stat"><b>v' + esc(cfg.version || '1.0') + '</b><span>' + esc(cfg.institucion || '') + ' · Elaborado por ' + esc(cfg.autor || '') + ' · ' + H.fmtDate(cfg.fecha) + '</span></div><a class="btn sm" style="margin-top:10px" href="#/acerca">' + ic('info', 'sm') + ' Información del documento</a></div></div>';
    main.innerHTML = page(html, true);
    const drawSeg = (id) => {
      const s = SEGMENTOS.find((x) => x[0] === id) || SEGMENTOS[0];
      $('#segPanel').innerHTML = '<div class="icards">' + s[3].map((it) => { const c = H.chapterByNum[it[0]]; return c ? icard('#/cap/' + c.n, firstImage(c), c.icon || 'book', it[1], 'Capítulo ' + c.n + ' · ' + c.resumen.slice(0, 110) + (c.resumen.length > 110 ? '…' : '')) : ''; }).join('') + '</div>';
      $$('[data-seg]', main).forEach((b) => b.setAttribute('aria-selected', b.dataset.seg === s[0]));
      H.store.set('segmento', s[0]);
    };
    drawSeg(H.store.get('segmento', 'empezar'));
    main.addEventListener('click', (e) => {
      const b = e.target.closest('[data-seg]'); if (b) drawSeg(b.dataset.seg);
      const q = e.target.closest('[data-q]'); if (q) { $('#askIn').value = q.dataset.q; showAsk(); }
    });
    const showAsk = () => { const q = $('#askIn').value.trim(); $('#askRes').innerHTML = q ? '<div class="ask-results">' + H.resultsHTML(q, 4) + '<p class="small"><a href="#/buscar?q=' + encodeURIComponent(q) + '">Ver todos los resultados ' + ic('arrowR', 'sm') + '</a></p></div>' : ''; };
    $('#askForm').addEventListener('submit', (e) => { e.preventDefault(); showAsk(); });
    let t = null; $('#askIn').addEventListener('input', () => { clearTimeout(t); t = setTimeout(showAsk, 220); });
  });

  /* ---------- Capítulo ---------- */
  H.route(/^\/cap\/(\d+)(?:\/(.+))?$/, (main, m) => {
    const n = +m[1]; const c = H.chapterByNum[n];
    if (!c) { main.innerHTML = page('<div class="empty-state"><h2>Capítulo no encontrado</h2><p><a href="#/indice">Ver índice</a></p></div>'); return; }
    const pt = H.partOf(n);
    const prev = H.chapterByNum[n - 1], next = H.chapterByNum[n + 1];
    const vids = (H.videos || []).filter((v) => (v.caps || []).indexOf(n) >= 0);
    const imgs = []; String(c.html).replace(/data-img="([^"]+)"/g, (x, id) => { if (imgs.indexOf(id) < 0 && H.P(id)) imgs.push(id); });
    const nProc = (String(c.html).match(/class="proc"/g) || []).length;
    const nCl = (String(c.html).match(/class="checklist"/g) || []).length;
    const fi = firstImage(c);
    let html = crumb([[pt ? 'Parte ' + pt.id + ' · ' + pt.titulo : 'Capítulos', '#/indice'], ['Capítulo ' + n]]);
    html += '<div class="ch-hero' + (fi ? '' : ' no-img') + '"><div class="ch-hero-txt"><div class="ch-header"><div class="ch-num">' + n + '</div><div>' +
      '<div class="eyebrow">' + ic(c.icon || 'book', 'sm') + esc(pt ? 'Parte ' + pt.id + ' · ' + pt.titulo : '') + '</div><h1>' + esc(c.titulo) + '</h1>' +
      '<p class="lead">' + esc(c.resumen) + '</p><div class="ch-meta"><span class="badge blue">Nivel: ' + esc(c.nivel || 'Todos') + '</span><span class="badge">' + (c.secciones || []).length + ' secciones</span>' +
      (nProc ? '<span class="badge">' + nProc + ' procedimientos</span>' : '') + (nCl ? '<span class="badge">' + nCl + ' listas de verificación</span>' : '') + '</div>' +
      '<div class="ch-actions"><button class="btn" data-bm="cap-' + n + '" data-bml="Capítulo ' + n + ' · ' + esc(c.titulo) + '" aria-pressed="' + H.isBookmarked('cap-' + n) + '">' + ic(H.isBookmarked('cap-' + n) ? 'bookmarkFill' : 'bookmark', 'sm') + '</button>' +
      '<button class="btn" id="printCh">' + ic('print', 'sm') + ' Imprimir capítulo</button><a class="btn" href="' + esc(H.PDF_URL) + '" target="_blank" rel="noopener">' + ic('pdf', 'sm') + ' PDF</a></div></div></div></div>' +
      (fi ? '<div class="ch-hero-img">' + H.figure(fi, { noCaption: true }) + '</div>' : '') + '</div>';
    html += '<div class="seg-wrap"><div class="segmented ch-tabs" role="tablist">' +
      '<button role="tab" aria-selected="true" data-tab="contenido">' + ic('book', 'sm') + 'Contenido <span class="cnt">' + (c.secciones || []).length + '</span></button>' +
      '<button role="tab" aria-selected="false" data-tab="videos">' + ic('video', 'sm') + 'Vídeos <span class="cnt">' + vids.length + '</span></button>' +
      '<button role="tab" aria-selected="false" data-tab="imagenes">' + ic('image', 'sm') + 'Imágenes <span class="cnt">' + imgs.length + '</span></button></div>';
    html += '<div class="seg-panel" data-panel="contenido"><nav class="toc" aria-label="Secciones del capítulo"><div class="toc-head"><b>En este capítulo</b></div><ol>' +
      (c.secciones || []).map((s) => '<li><a href="#/cap/' + n + '/' + s.sid + '"><span>' + esc(s.id) + '</span>' + esc(s.t) + '</a></li>').join('') + '</ol></nav>' +
      '<div class="ch-body content">' + c.html + '</div></div>';
    html += '<div class="seg-panel" data-panel="videos" hidden>' + (vids.length ? '<div class="vgrid">' + vids.map(H.videoCard).join('') + '</div>' : '<p class="muted">No hay vídeos asociados a este capítulo.</p>') + '</div>';
    html += '<div class="seg-panel" data-panel="imagenes" hidden><div class="photo-grid" data-gallery>' + imgs.map((id) => H.figure(id)).join('') + '</div></div></div>';
    html += '<nav class="pager">' + (prev ? '<a class="prev" href="#/cap/' + prev.n + '"><small>' + ic('arrowL', 'sm') + ' Anterior</small>' + prev.n + '. ' + esc(prev.titulo) + '</a>' : '<span class="empty"></span>') +
      (next ? '<a class="next" href="#/cap/' + next.n + '"><small>Siguiente ' + ic('arrowR', 'sm') + '</small>' + next.n + '. ' + esc(next.titulo) + '</a>' : '<span class="empty"></span>') + '</nav>';
    main.innerHTML = page(html);
    H.enhance($('.ch-body', main), c);
    main.addEventListener('click', (e) => {
      const t = e.target.closest('[data-tab]');
      if (t) { $$('[data-tab]', main).forEach((b) => b.setAttribute('aria-selected', b === t)); $$('.seg-panel', main).forEach((p) => { p.hidden = p.dataset.panel !== t.dataset.tab; }); }
      if (e.target.closest('#printCh')) window.print();
    });
    const sig = (c.secciones || []).length; if (!sig) H.markRead(n);
  });

  /* ---------- Índice completo ---------- */
  H.route(/^\/indice$/, (main) => {
    let html = H.pageHead('list', 'Índice', 'Índice completo del manual', 'Todas las partes, capítulos y secciones. Use el filtro para encontrar un tema.');
    html += '<div class="field-inline" style="margin:8px 0 16px"><input class="input" id="idxF" type="search" placeholder="Filtrar el índice…" aria-label="Filtrar el índice"></div>';
    html += (H.parts || []).map((p) => '<h2 class="idx-part">Parte ' + p.id + ' · ' + esc(p.titulo) + '</h2>' + p.caps.map((n) => {
      const c = H.chapterByNum[n]; if (!c) return '';
      return '<details class="card idx-ch" open><summary><span class="badge blue">' + n + '</span><a href="#/cap/' + n + '"><b>' + esc(c.titulo) + '</b></a><span class="muted small">' + esc(c.resumen) + '</span></summary><ul>' +
        (c.secciones || []).map((s) => '<li><a href="#/cap/' + n + '/' + s.sid + '">' + esc(s.id + ' ' + s.t) + '</a></li>').join('') + '</ul></details>';
    }).join('')).join('');
    main.innerHTML = page(html);
    $('#idxF').addEventListener('input', (e) => {
      const q = norm(e.target.value.trim());
      $$('.idx-ch', main).forEach((d) => { let any = !q || norm(d.querySelector('summary').textContent).indexOf(q) >= 0; $$('li', d).forEach((li) => { const ok = !q || norm(li.textContent).indexOf(q) >= 0 || any; li.style.display = ok ? '' : 'none'; if (ok && q) any = true; }); d.style.display = any ? '' : 'none'; });
    });
  });

  /* ---------- Guía rápida de impresión ---------- */
  H.route(/^\/guia-rapida$/, (main) => {
    const pasos = cfg.guiaRapida || [];
    let html = H.pageHead('play', 'Guía rápida', 'Guía rápida: del archivo a la pieza terminada', 'Secuencia resumida para el operador. Cada paso enlaza al procedimiento completo, con sus advertencias. Si algo no coincide con lo descrito, deténgase y consulte el capítulo correspondiente.');
    html += '<ol class="quick-steps">' + pasos.map((p, i) => '<li><span class="qn">' + (i + 1) + '</span><div><b>' + esc(p.t) + '</b><p>' + esc(p.d) + '</p>' + (p.ref ? '<a class="small" href="' + esc(H.routeFor(p.ref) || p.ref) + '">' + esc(p.refT || 'Ver procedimiento') + ' ' + ic('arrowR', 'sm') + '</a>' : '') + '</div></li>').join('') + '</ol>';
    html += '<div class="callout danger"><div class="ico">' + ic('alert', 'sm') + '</div><div><b class="sig">PELIGRO · DETÉNGASE Y AVISE</b><p>' + esc(cfg.detengase || '') + '</p></div></div>';
    main.innerHTML = page(html);
  });

  /* ---------- Resultados de búsqueda ---------- */
  H.route(/^\/buscar$/, (main) => {
    const q = H.params().q || '';
    main.innerHTML = page(H.pageHead('search', 'Búsqueda', 'Buscar en el manual', 'Resultados agrupados por tipo: diagnóstico, errores, defectos, procedimientos, componentes, resinas y más.') +
      '<form class="ask-form" id="sf" style="margin-bottom:18px"><label class="ask-in">' + ic('search', 'sm') + '<input id="sq" type="search" value="' + esc(q) + '" aria-label="Texto a buscar"></label><button class="btn primary">Buscar</button></form><div id="sr"></div>');
    const draw = () => { const v = $('#sq').value.trim(); $('#sr').innerHTML = v ? H.resultsHTML(v, 12) : ''; H.setHash('#/buscar?q=' + encodeURIComponent(v)); };
    $('#sf').addEventListener('submit', (e) => { e.preventDefault(); draw(); }); draw();
  });

  /* ---------- Marcadores ---------- */
  H.route(/^\/marcadores$/, (main) => {
    const b = H.store.get('marcadores', []);
    main.innerHTML = page(H.pageHead('bookmark', 'Marcadores', 'Marcadores', 'Secciones y capítulos guardados en este navegador.') +
      (b.length ? '<div class="res-list">' + b.map((x) => '<div class="res-item"><span class="ci">' + ic('bookmarkFill', 'sm') + '</span><a class="ct" href="' + esc(H.routeFor(x.id) || '#/') + '"><b>' + esc(x.t || x.id) + '</b><small>Guardado el ' + H.fmtDate(x.fecha) + '</small></a><button class="icon-btn" data-del="' + esc(x.id) + '" aria-label="Quitar marcador">' + ic('trash', 'sm') + '</button></div>').join('') + '</div>'
        : '<div class="empty-state">' + ic('bookmark') + '<p>Aún no hay marcadores. Use el icono ' + ic('bookmark', 'sm') + ' junto a cada sección.</p></div>'));
    main.addEventListener('click', (e) => { const d = e.target.closest('[data-del]'); if (d) { H.toggleBookmark(d.dataset.del); H.render(); } });
  });

  /* ---------- Listas de verificación (todas) ---------- */
  H.route(/^\/checklists$/, (main) => {
    const lists = [];
    (H.chapters || []).forEach((c) => { const re = /<ul([^>]*class="checklist"[^>]*)>([\s\S]*?)<\/ul>/g; let m; while ((m = re.exec(c.html))) { const id = (m[1].match(/id="([^"]+)"/) || [])[1]; const t = (m[1].match(/data-t="([^"]+)"/) || [])[1]; if (id) lists.push({ c, id, t: t || 'Lista de verificación', html: m[0] }); } });
    let html = H.pageHead('checkSq', 'Listas de verificación', 'Listas de verificación', 'Seguridad, preparación, impresión, cambio de resina, recuperación de fallos, lavado, curado, limpieza y mantenimiento. Se guardan en este navegador; puede imprimir cada una.');
    html += '<div class="chip-row" style="margin-bottom:14px">' + lists.map((l) => '<a class="chip" href="#cl-jump-' + esc(l.id) + '" data-jump="' + esc(l.id) + '">' + esc(l.t) + '</a>').join('') + '</div>';
    html += lists.map((l) => '<div class="cl-wrap" id="cl-jump-' + esc(l.id) + '"><p class="small muted">Capítulo ' + l.c.n + ' · <a href="#/cap/' + l.c.n + '/' + esc(l.id) + '">' + esc(l.c.titulo) + '</a></p>' + l.html + '</div>').join('');
    main.innerHTML = page(html);
    H.enhance(main);
    main.addEventListener('click', (e) => { const j = e.target.closest('[data-jump]'); if (j) { e.preventDefault(); const el = document.getElementById('cl-jump-' + j.dataset.jump); if (el) el.scrollIntoView({ behavior: 'smooth' }); } });
  });

  /* ---------- PDF ---------- */
  H.route(/^\/pdf$/, (main) => {
    main.innerHTML = page(H.pageHead('pdf', 'Documento', 'Manual en PDF', 'Versión imprimible con el mismo contenido técnico, índice navegable, marcadores y enlaces.') +
      '<div class="card pdf-card"><span class="t-ico">' + ic('pdf', 'xl') + '</span><div><b>Manual_Formlabs_Form3Plus_V1.0.pdf</b><p class="muted small">Ubicación: 01_Manual_PDF/ (junto a esta carpeta). Si el botón no abre el archivo, ábralo directamente desde esa carpeta.</p>' +
      '<div class="row"><a class="btn primary" href="' + esc(H.PDF_URL) + '" target="_blank" rel="noopener">' + ic('eye', 'sm') + ' Abrir</a><a class="btn" href="' + esc(H.PDF_URL) + '" download>' + ic('download', 'sm') + ' Descargar</a></div></div></div>');
  });

  /* ---------- Imágenes del manual y fotos pendientes ---------- */
  H.route(/^\/fotos$/, (main) => {
    const all = H.photos || [];
    const ofi = all.filter((p) => p.tipo !== 'pendiente'); const lab = all.filter((p) => p.tipo === 'pendiente');
    const tom = H.store.get('fotosTomadas', {});
    let html = H.pageHead('camera', 'Documento', 'Imágenes del manual y fotografías pendientes', 'Imágenes oficiales con su crédito y la lista de fotografías que tomará el laboratorio. Las fotos pendientes aparecen automáticamente en el manual al guardarlas con el nombre indicado en <span class="mono">assets/images/laboratorio/</span>.');
    html += '<div class="grid c3" style="margin-bottom:18px"><div class="card"><div class="stat"><b>' + ofi.length + '</b><span>Imágenes oficiales e ilustraciones</span></div></div><div class="card"><div class="stat"><b>' + lab.length + '</b><span>Fotografías pendientes del laboratorio</span></div></div><div class="card"><div class="stat"><b>' + Object.keys(tom).length + '</b><span>Marcadas como tomadas</span></div></div></div>';
    html += '<div class="segmented sm" role="tablist"><button role="tab" aria-selected="true" data-ft="lab">Fotos pendientes</button><button role="tab" aria-selected="false" data-ft="ofi">Imágenes oficiales</button></div>';
    html += '<div data-fp="lab" class="seg-panel"><div class="row" style="margin:12px 0"><button class="btn sm" id="labCsv">' + ic('download', 'sm') + ' Exportar lista (CSV)</button><button class="btn sm" id="labPrint">' + ic('print', 'sm') + ' Imprimir lista</button></div><div class="table-wrap" id="labTable"><table class="t"><thead><tr><th>Tomada</th><th>Archivo</th><th>Cap.</th><th>Componente y encuadre</th><th>Objetivo y seguridad</th></tr></thead><tbody>' +
      lab.map((p) => '<tr class="' + (tom[p.id] ? 'is-done' : '') + '"><td><input type="checkbox" data-take="' + esc(p.id) + '" ' + (tom[p.id] ? 'checked' : '') + ' aria-label="Tomada"></td><td class="mono fname"><a href="#" data-photo="' + esc(p.id) + '">' + esc(p.archivo) + '</a></td><td>' + esc((p.caps || [p.cap]).join(', ')) + '</td><td><b>' + esc(p.componente || '') + '</b><br><span class="small">' + esc([p.angulo, p.distancia, p.elementos].filter(Boolean).join(' · ')) + '</span></td><td class="small">' + esc(p.objetivo || '') + (p.seguridad ? '<br><span class="muted">Seguridad: ' + esc(p.seguridad) + '</span>' : '') + '</td></tr>').join('') + '</tbody></table></div></div>';
    html += '<div data-fp="ofi" class="seg-panel" hidden><div class="photo-grid" data-gallery>' + ofi.map((p) => H.figure(p.id)).join('') + '</div></div>';
    main.innerHTML = page(html, true);
    main.addEventListener('click', (e) => {
      const t = e.target.closest('[data-ft]'); if (t) { $$('[data-ft]', main).forEach((b) => b.setAttribute('aria-selected', b === t)); $$('[data-fp]', main).forEach((p) => { p.hidden = p.dataset.fp !== t.dataset.ft; }); }
      if (e.target.closest('#labCsv')) H.download('fotos_pendientes_form3plus.csv', H.toCSV([['Archivo', 'Capítulos', 'Componente', 'Ángulo', 'Distancia', 'Elementos visibles', 'Objetivo', 'Seguridad', 'Tomada']].concat(lab.map((p) => [p.archivo, (p.caps || [p.cap]).join(' '), p.componente, p.angulo, p.distancia, p.elementos, p.objetivo, p.seguridad, tom[p.id] || '']))), 'text/csv');
      if (e.target.closest('#labPrint')) H.printElement($('#labTable'), 'Fotografías pendientes');
    });
    main.addEventListener('change', (e) => { const c = e.target.dataset.take; if (c) { H.setTaken(c, e.target.checked); e.target.closest('tr').classList.toggle('is-done', e.target.checked); } });
  });

  /* ---------- Información del documento ---------- */
  H.route(/^\/acerca$/, (main) => {
    const ver = cfg.versiones || [];
    let html = H.pageHead('info', 'Documento', 'Información del documento', '');
    html += '<dl class="kv">' + [['Título', cfg.titulo], ['Subtítulo', cfg.subtitulo], ['Institución', cfg.institucion], ['Dependencia', cfg.division], ['Área', cfg.laboratorio], ['Elaborado por', cfg.autor], ['Versión', cfg.version], ['Fecha de elaboración', H.fmtDate(cfg.fecha)], ['Idioma', 'Español'], ['Equipo', 'Formlabs Form 3+ (generación Form 3)']]
      .map((kv) => '<div><dt>' + esc(kv[0]) + '</dt><dd>' + esc(kv[1] || '—') + '</dd></div>').join('') + '</dl>';
    html += '<h2 style="margin-top:28px">Control de versiones</h2><div class="table-wrap"><table class="t"><thead><tr><th>Versión</th><th>Fecha</th><th>Descripción</th><th>Responsable</th></tr></thead><tbody>' +
      ver.map((v) => '<tr><td>' + esc(v.v) + '</td><td>' + H.fmtDate(v.f) + '</td><td>' + esc(v.d) + '</td><td>' + esc(v.r) + '</td></tr>').join('') + '</tbody></table></div>';
    html += '<h2 style="margin-top:28px">Cómo usar este manual</h2>' + (cfg.comoUsar || '');
    html += '<h2 style="margin-top:28px">Avisos</h2>' + (cfg.avisos || '');
    html += '<div class="card" style="margin-top:20px"><h3>Código QR del manual en línea</h3>' + (cfg.url_publicacion ? H.qr(cfg.url_publicacion, 160) : '<p class="muted small">Pendiente: el QR se generará cuando se defina la dirección de publicación (ver 04_Documentacion/Guia_QR.md).</p>') + '</div>';
    main.innerHTML = page(html);
    H.enhance(main);
  });
})();
