/* =====================================================================
   Vistas (rutas) del manual Formlabs Form 4. Cada ruta construye su
   página dentro de #main y monta los widgets de widgets.js / registros.js.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.FL4, esc = H.esc, ic = H.icon, W = H.W, tb = H.tagBadges;

  const page = (inner, wide) => '<div class="page' + (wide ? ' wide' : '') + '">' + inner + '</div>';
  const crumb = (items) => '<nav class="breadcrumb" aria-label="Ruta de navegación"><a href="#/">' + ic('home', 'sm') + ' Inicio</a>' +
    items.map((x) => ic('chevR', 'sm') + (x[1] ? '<a href="' + x[1] + '">' + esc(x[0]) + '</a>' : '<span aria-current="page">' + esc(x[0]) + '</span>')).join('') + '</nav>';
  const head = (eyebrow, title, lead) => '<div class="eyebrow">' + eyebrow + '</div><h1>' + esc(title) + '</h1>' + (lead ? '<p class="lead">' + lead + '</p>' : '');
  const partOf = (n) => (H.parts || []).find((p) => p.caps.indexOf(n) >= 0);
  const mountAll = (root) => H.$$('[data-mod]', root).forEach((el) => mount(el, el.dataset.mod));

  /* ---------- Módulos incrustados en capítulos ---------- */
  const MOD_INFO = {
    senales: ['Simbología de seguridad y etiquetas', 'shield'], componentes: ['Mapa interactivo de componentes', 'target', '#/componentes'], lfd: ['Cómo funciona la tecnología LFD', 'layers'],
    materiales: ['Catálogo y comparador de resinas', 'drop', '#/materiales'], 'lavado-curado': ['Tabla oficial de lavado y curado', 'sun', '#/lavado-curado'], defectos: ['Galería de defectos', 'grid', '#/defectos'],
    diagnostico: ['Diagnóstico interactivo', 'pulse', '#/diagnostico'], errores: ['Biblioteca de mensajes de error', 'alert', '#/errores'], mantenimiento: ['Calendario de mantenimiento', 'calendar', '#/mantenimiento'],
    herramientas: ['Herramientas, consumibles y repuestos', 'wrench', '#/herramientas'], flujo: ['Flujo de trabajo completo', 'workflow', '#/flujo'], ficha: ['Ficha técnica descargable', 'file', '#/ficha'],
    inventario: ['Inventario de resinas', 'package', '#/inventario'], tanques: ['Control de tanques', 'tank', '#/tanques'], bitacora: ['Bitácora', 'clipboard', '#/bitacora'], verificar: ['Datos por verificar', 'checkSq', '#/verificar']
  };
  function modTitle(m) { if (m.indexOf('checklist:') === 0) { const c = (H.checklists || {})[m.slice(10)]; return ['Checklist: ' + (c ? c.t : ''), 'checkSq']; } return MOD_INFO[m] || [m, 'grid']; }
  function mount(el, m) {
    if (m.indexOf('checklist:') === 0) return W.checklist(el, m.slice(10));
    const map = { senales: W.senales, componentes: W.componentes, lfd: W.lfd, materiales: W.materiales, 'lavado-curado': W.lavadoCurado, defectos: W.defectos, diagnostico: W.diagnosticoHome, errores: W.errores, mantenimiento: W.mantenimiento, herramientas: W.herramientas, flujo: (e) => W.flujo(e, true), ficha: fichaResumen, inventario: W.inventario, tanques: W.tanques, bitacora: W.bitacora, verificar: W.verificar };
    if (map[m]) map[m](el); else el.innerHTML = '<p class="small muted">Módulo «' + esc(m) + '» no disponible.</p>';
  }
  function fichaResumen(el) { el.innerHTML = '<p class="small">Versión visual y descargable de las especificaciones oficiales (imprimir o guardar como PDF).</p><a class="btn sm primary" href="#/ficha">' + ic('file', 'sm') + 'Abrir la ficha técnica</a>'; }

  /* ======================= TARJETAS ======================= */
  const imgOf = (k) => { const p = H.P(k); return p && !p.pend ? '<img src="' + esc(H.photoThumb(p)) + '" alt="" loading="lazy">' : ''; };
  const imgCard = (o) => '<a class="icard" href="' + o.href + '"><span class="icard-img">' + (imgOf(o.foto) || '<span class="icard-ico">' + ic(o.icon || 'book', 'lg') + '</span>') +
    (o.tag ? '<span class="icard-tag' + (o.tagCls ? ' ' + o.tagCls : '') + '">' + esc(o.tag) + '</span>' : '') + '</span><span class="icard-body"><b>' + esc(o.t) + '</b>' + (o.d ? '<span>' + esc(o.d) + '</span>' : '') + '</span></a>';
  const guideCard = (g) => imgCard({ href: '#/guia/' + g.id, foto: H.guideCover(g), icon: 'graduation', t: g.t, d: g.pasos.length + ' pasos · ' + (g.autorizacion || g.nivel) + (g.tiempo && !/No indicado/i.test(g.tiempo) ? ' · ' + g.tiempo : ''), tag: g.oficial ? 'Oficial' : 'Compuesta ACP', tagCls: g.oficial ? 'green' : '' });
  H.guideCard = guideCard; H.imgCard = imgCard;
  const videoCard = (v) => '<article class="vcard" id="' + esc(v.id) + '"><button class="vthumb" data-play="' + esc(v.id) + '" title="Reproducir (requiere internet)">' + (v.thumb ? '<img src="' + esc(v.thumb) + '" alt="" loading="lazy">' : '') + '<span class="play">' + ic('play') + '</span><span class="dur">' + esc(v.dur) + '</span></button>' +
    '<div class="vc-body"><div class="row"><span class="badge ' + (/Form 4/.test(v.modelo) ? 'blue' : 'gray') + '">' + esc(v.modelo) + '</span><span class="badge outline">' + esc(v.cat) + '</span>' + (v.tecnico ? '<span class="tg tag-tec">TÉCNICO AUTORIZADO</span>' : '') + '</div><h3>' + esc(v.t) + '</h3><p class="small muted vc-orig">«' + esc(v.orig) + '» · ' + esc(v.canal) + ' · ' + esc(v.idioma) + '</p><p class="small">' + esc(v.tema) + '</p>' +
    '<div class="row"><button class="btn sm primary" data-play="' + esc(v.id) + '">' + ic('play', 'sm') + 'Reproducir</button><a class="btn sm" href="' + esc(v.url) + '" target="_blank" rel="noopener">' + ic('link', 'sm') + 'YouTube</a><button class="btn sm" data-qr="' + esc(v.id) + '">' + ic('qr', 'sm') + 'QR</button></div>' +
    '<div class="small muted vc-caps">' + (v.caps || []).map((c) => H.chapterByNum[c] ? '<a href="#/cap/' + c + '">Cap. ' + c + '</a>' : '').join(' · ') + '</div></div></article>';
  H.videoCard = videoCard;
  // Reproducción integrada (opcional): YouTube sin cookies de seguimiento, solo al pulsar. Requiere internet.
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-play]'); if (!b) return;
    const v = (H.videos || []).find((x) => x.id === b.dataset.play); if (!v) return;
    e.preventDefault();
    H.modal({ title: v.t, size: 'xl', body: '<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/' + esc(v.yt) + '?rel=0" title="' + esc(v.t) + '" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>' +
      '<p class="small muted">Video oficial de ' + esc(v.canal) + ' (' + esc(v.idioma) + ', ' + esc(v.dur) + '). La reproducción integrada requiere internet y que la red institucional permita YouTube; si no carga, use el enlace externo o el código QR. <a href="' + esc(v.url) + '" target="_blank" rel="noopener">Abrir en YouTube</a></p>' });
  });

  /* =============================== INICIO =============================== */
  const CARDS = [
    { href: '#/componentes', icon: 'target', t: 'Conoce tu Form 4', d: 'Mapa interactivo de componentes y tecnología LFD', foto: 'hero' },
    { href: '#/cap/2', icon: 'shield', t: 'Seguridad', d: 'Resina, solventes, EPP, primeros auxilios y residuos', tag: 'Prioritario', tagCls: 'red' },
    { href: '#/materiales', icon: 'drop', t: 'Resinas', d: 'Catálogo, comparador y datos oficiales' },
    { href: '#/cap/14', icon: 'monitor', t: 'PreForm', d: 'Preparación de modelos, soportes y envío' },
    { href: '#/guia/primera-impresion', icon: 'play', t: 'Primera impresión', d: 'Paso a paso, desde el cartucho hasta la pieza' },
    { href: '#/cap/17', icon: 'wash', t: 'Form Wash', d: 'Lavado de piezas y manejo del solvente' },
    { href: '#/cap/19', icon: 'sun', t: 'Form Cure', d: 'Poscurado con tiempos y temperaturas oficiales' },
    { href: '#/cap/23', icon: 'wrench', t: 'Mantenimiento', d: 'Programa oficial y procedimientos' },
    { href: '#/diagnostico', icon: 'pulse', t: 'Diagnóstico', d: 'Preguntas guiadas con parada de seguridad' },
    { href: '#/guias', icon: 'graduation', t: 'Guías visuales', d: 'Procedimientos con imagen en cada paso' },
    { href: '#/videos', icon: 'video', t: 'Videoteca', d: 'Videos oficiales de Formlabs con QR' },
    { href: '#/mantenimiento', icon: 'calendar', t: 'Calendario', d: 'Estado del mantenimiento y registros' },
    { href: '#/asistente', icon: 'sparkle', t: 'Asistente', d: 'Pregunte con sus palabras; responde con el manual' }
  ];
  H.route(/^\/$/, (main) => {
    const hero = H.P('hero'), lfdP = H.P('lfd');
    const c = { green: 0, yellow: 0, red: 0, gray: 0, tech: 0, ev: 0 }; (H.maintActivities || []).forEach((a) => { c[H.maintStatus(a).cls]++; });
    const leidos = Object.keys(H.store.get('leidos', {})).length, total = (H.chapters || []).length;
    const last = H.store.get('ultimo', null), lastCh = last && H.chapterByNum[last];
    const guias = H.allGuides(), pres = (H.videos || []).find((v) => v.yt === 'ch1T15LZeIU');
    const PRINC = ['primera-impresion', 'instalar-cartucho', 'instalar-tanque', 'usar-form-wash', 'usar-form-cure', 'limpiar-release-texture', 'inspeccionar-tanque', 'imprimir-lamina-limpieza', 'derrame', 'ajustar-paralelismo'];
    main.innerHTML = page(
      '<section class="hero fl"><div class="hero-copy"><div class="inst"><img class="inst-logo-img" src="' + esc(H.logoBlanco) + '" alt="Autoridad del Canal de Panamá"><span class="inst-sep"></span><img class="inst-logo-img fl-logo" src="assets/img/marca/formlabs-logo-blanco.svg" alt="Formlabs"><div class="inst-txt"><b>División de Ingeniería</b>Material de consulta interna</div></div>' +
      '<div class="eyebrow">Manual interactivo · Operación y mantenimiento</div><h1>Formlabs Form 4</h1>' +
      '<p class="hero-tech"><span class="badge amber">LFD · Low Force Display™</span><span class="badge outline-w">Impresión 3D de resina (MSLA)</span><span class="badge outline-w">PreForm</span></p>' +
      '<p>Guía de capacitación y consulta para operar, imprimir, posprocesar, mantener y diagnosticar la impresora de resina Form 4 de forma segura, con procedimientos e imágenes oficiales de Formlabs.</p>' +
      '<div class="hero-actions"><a class="btn primary lg" href="#/' + (lastCh ? 'cap/' + last : 'cap/1') + '">' + ic('play', 'sm') + (lastCh ? 'Continuar: cap. ' + last : 'Comenzar recorrido') + '</a><a class="btn glass lg" href="#/mantenimiento">' + ic('calendar', 'sm') + 'Consultar mantenimiento</a><a class="btn glass lg" href="#/diagnostico">' + ic('pulse', 'sm') + 'Resolver un problema</a></div>' +
      '<button class="hero-search" data-search>' + ic('search', 'sm') + '<span>Buscar en el manual…</span><kbd>Ctrl K</kbd></button>' +
      '<div class="hero-prog"><span class="small">Progreso de lectura: ' + leidos + ' de ' + total + ' capítulos</span><div class="meter"><i style="width:' + (total ? leidos / total * 100 : 0) + '%"></i></div></div></div>' +
      '<div class="hero-media">' + (hero ? H.photoSlot('hero', { noOpen: true, noCaption: true }) : '') + '<span class="hero-credit">Imagen oficial © Formlabs</span></div></section>' +
      W.callout({ nivel: 'PELIGRO', txt: 'La resina líquida y los solventes son peligrosos: use siempre guantes de nitrilo y gafas de seguridad, trabaje con ventilación y lea la SDS de cada material antes de manipularlo. Lea el capítulo 2 antes de operar el equipo.' }) +
      '<section class="ask-box"><div class="ask-head"><span class="ask-ico">' + ic('sparkle') + '</span><div><b>¿Qué necesita hacer o qué le pasa a la impresora?</b><span>Escríbalo con sus palabras. El asistente responde solo con el contenido documentado del manual.</span></div></div><div id="askHome"></div></section>' +
      '<div class="section-head"><h2>' + ic('workflow') + ' Flujo de trabajo completo</h2><a class="btn sm ghost" href="#/flujo">Ver detalle' + ic('arrowR', 'sm') + '</a></div><div id="flowHome"></div>' +
      '<div class="section-head"><h2>' + ic('grid') + ' Explorar el manual</h2></div><div class="icards home-cards">' + CARDS.map((x) => imgCard(Object.assign({}, x, { foto: x.foto === 'hero' ? 'componentes-portada' : x.foto }))).join('') + '</div>' +
      '<div class="section-head"><h2>' + ic('graduation') + ' Guías principales</h2><a class="btn sm ghost" href="#/guias">Ver las ' + guias.length + ' guías' + ic('arrowR', 'sm') + '</a></div>' +
      '<div class="hscroll">' + PRINC.map((id) => H.guide(id)).filter(Boolean).map(guideCard).join('') + '</div>' +
      (pres ? '<div class="section-head"><h2>' + ic('video') + ' Presentación audiovisual</h2><a class="btn sm ghost" href="#/videos">Videoteca (' + H.videos.length + ')' + ic('arrowR', 'sm') + '</a></div><div class="grid c2 pres">' + videoCard(pres) + '<div class="card"><h3>' + ic('layers', 'sm') + ' Tecnología LFD</h3><div id="lfdMini"></div></div></div>' : '') +
      '<div class="grid c2 home-status"><a class="card link" href="#/mantenimiento"><div class="row" style="justify-content:space-between"><h3 style="margin:0">' + ic('calendar', 'sm') + ' Estado del mantenimiento</h3>' + ic('chevR', 'sm') + '</div><div class="legend" style="margin-top:12px">' +
      [['green', 'Al día'], ['yellow', 'Próximo a vencer'], ['red', 'Vencido'], ['gray', 'Pendiente de inspección'], ['tech', 'Requiere servicio técnico']].map((x) => '<span><span class="status-dot st-' + x[0] + '"></span>' + c[x[0]] + ' ' + x[1] + '</span>').join('') + '</div><p class="small muted" style="margin:8px 0 0">Calculado con los registros de este navegador.</p></a>' +
      '<a class="card link" href="#/verificar"><div class="row" style="justify-content:space-between"><h3 style="margin:0">' + ic('checkSq', 'sm') + ' Configuración institucional</h3>' + ic('chevR', 'sm') + '</div><div class="small" style="margin-top:12px">Datos verificados: <b>' + (H.verify || []).filter((v) => (H.store.get('verif', {})[v.id] || {}).ok).length + ' / ' + (H.verify || []).length + '</b> · Fotografías pendientes del equipo: <b>' + (H.photos || []).filter((p) => p.pend).length + '</b></div></a></div>', true);
    if (W.asistente) W.asistente(H.$('#askHome', main), { compact: true });
    W.flujo(H.$('#flowHome', main));
    const lm = H.$('#lfdMini', main); if (lm) lm.innerHTML = '<p class="small">La Form 4 cura cada capa completa a la vez con una pantalla LCD (Light Processing Unit) y una unidad de retroiluminación, bajo un tanque de película flexible que reduce las fuerzas de despegue.</p><a class="btn sm" href="#/cap/4">' + ic('book', 'sm') + 'Capítulo 4</a> <a class="btn sm ghost" href="#/componentes">' + ic('target', 'sm') + 'Mapa de componentes</a>';
    main.addEventListener('click', (e) => { if (e.target.closest('[data-search]')) H.openSearch(); });
  });

  /* ============================== CAPÍTULO ============================== */
  function tabla(t) {
    return '<div class="table-wrap"><table class="t small">' + (t.cab ? '<thead><tr>' + t.cab.map((c) => '<th>' + esc(c) + '</th>').join('') + '</tr></thead>' : '') + '<tbody>' +
      t.filas.map((r) => '<tr>' + r.map((c) => '<td>' + tb(c) + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>' + (t.nota ? '<p class="small muted">' + tb(t.nota) + '</p>' : '');
  }
  H.route(/^\/cap\/(\d+)(?:\/([\d.]+))?$/, (main, m) => {
    const n = +m[1], c = H.chapterByNum[n];
    if (!c) { main.innerHTML = page('<div class="empty-state">' + ic('help') + '<h2>Capítulo no encontrado</h2><p><a href="#/indice">Ver índice</a></p></div>'); return; }
    H.store.set('ultimo', n);
    const pt = partOf(n) || { id: '', titulo: '', caps: [n] }, prev = H.chapterByNum[n - 1], next = H.chapterByNum[n + 1];
    const fotosCap = (H.photos || []).filter((p) => (p.usos || []).some((u) => parseInt(u, 10) === n) && !p.guia);
    const guias = H.guidesForChapter(n), vids = H.videosForChapter(n);
    const cover = c.portada || (fotosCap.find((p) => !p.pend) || {}).c || 'hero';
    const bm = (id) => '<button class="icon-btn" data-bm="' + id + '" aria-pressed="' + H.isBookmarked(id) + '" aria-label="Marcador" title="Agregar o quitar marcador">' + ic(H.isBookmarked(id) ? 'bookmarkFill' : 'bookmark', 'sm') + '</button>';
    const li = (it) => '<li class="' + (/\[verificar/.test(it) ? 'tag-v' : '') + '">' + ic(/\[verificar/.test(it) ? 'alert' : /\[tecnico\]/.test(it) ? 'lock' : 'check', 'sm') + '<span>' + tb(it) + '</span></li>';
    const mods = c.modulos || [];
    let cur = m[2] && c.secciones.some((s) => s.id === m[2]) ? m[2] : c.secciones[0].id;
    const tabs = [['contenido', 'Contenido', 'book', c.secciones.length], ['guias', 'Guías paso a paso', 'graduation', guias.length], ['videos', 'Videos', 'video', vids.length], ['imagenes', 'Imágenes', 'image', fotosCap.length]].filter((t) => t[0] === 'contenido' || t[3]);
    main.innerHTML = page(
      crumb([[pt.titulo, '#/cap/' + pt.caps[0]], ['Capítulo ' + n, null]]) +
      '<header class="ch-hero"><div class="ch-hero-txt"><div class="ch-num">' + n + '</div><div><div class="eyebrow">' + ic(c.icon, 'sm') + esc(pt.titulo) + '</div><h1>' + esc(c.titulo) + '</h1><p class="lead">' + esc(c.resumen) + '</p>' +
      '<div class="ch-meta"><span class="badge blue">Nivel: ' + esc(c.nivel) + '</span><span class="badge">' + c.secciones.length + ' secciones</span>' + (guias.length ? '<span class="badge">' + guias.length + ' guías</span>' : '') + '</div>' +
      '<div class="ch-actions"><button class="btn sm" data-bm="' + n + '" aria-pressed="' + H.isBookmarked(String(n)) + '">' + ic(H.isBookmarked(String(n)) ? 'bookmarkFill' : 'bookmark', 'sm') + (H.isBookmarked(String(n)) ? 'Quitar marcador' : 'Marcar capítulo') + '</button>' +
      '<button class="btn sm" data-printall>' + ic('printer', 'sm') + 'Imprimir capítulo</button>' + (H.canSpeak ? '<button class="btn sm ghost" data-speak-sec>' + ic('speaker', 'sm') + 'Escuchar sección</button>' : '') + '</div></div></div>' +
      '<div class="ch-hero-img" data-gallery>' + H.photoSlot(cover, { noCaption: true, noOpen: true }) + '</div></header>' +
      '<div class="ch-tabs segmented" role="tablist" aria-label="Partes del capítulo">' + tabs.map((t, i) => '<button role="tab" data-tab="' + t[0] + '" aria-selected="' + (i === 0) + '">' + ic(t[2], 'sm') + '<span>' + t[1] + '</span><span class="cnt">' + t[3] + '</span></button>').join('') + '</div>' +
      '<div data-panel="contenido"><div class="ch-body"><nav class="sec-nav" aria-label="Secciones del capítulo"><ol>' +
      c.secciones.map((s) => '<li><button data-sec-go="' + s.id + '" class="' + (s.id === cur ? 'active' : '') + '"><span class="sn">' + s.id + '</span><span class="st">' + esc(s.t) + '</span></button></li>').join('') + '</ol>' +
      '<button class="btn sm ghost" data-all>' + ic('list', 'sm') + 'Ver todas las secciones</button></nav><div class="sec-stage">' +
      c.secciones.map((s) => {
        const ph = (s.fotos || []).filter((k) => H.P(k)), md = mods.filter((x) => x.sec === s.id), sg = (s.guias || []).map((g) => H.guide(g)).filter(Boolean);
        return '<section class="sec" id="s-' + s.id + '" data-sec="' + s.id + '"' + (s.id === cur ? '' : ' hidden') + '><div class="sec-head"><span class="n">' + s.id + '</span><h2>' + esc(s.t) + '</h2>' + bm(s.id) + '</div>' +
          (s.p ? '<p class="sec-p">' + tb(s.p) + '</p>' : '') +
          '<div class="sec-grid' + (ph.length ? '' : ' noimg') + '"><div>' + ((s.items || []).length ? '<ul class="plan-list">' + s.items.map(li).join('') + '</ul>' : '') + (s.av || []).map(W.callout).join('') + '</div>' +
          (ph.length ? '<div class="photo-grid big' + (ph.length === 1 ? ' one' : '') + '" data-gallery>' + ph.map((k) => H.photoSlot(k, { compact: true })).join('') + '</div>' : '') + '</div>' +
          (s.tabla ? tabla(s.tabla) : '') +
          (sg.length ? '<div class="sec-guides"><b class="small">' + ic('graduation', 'sm') + ' Procedimientos relacionados</b><div class="icards">' + sg.map(guideCard).join('') + '</div></div>' : '') +
          md.map((x) => { const t = modTitle(x.m); return '<div class="module-embed"><div class="row" style="justify-content:space-between"><b>' + ic(t[1], 'sm') + ' ' + esc(t[0]) + '</b>' + (t[2] ? '<a class="btn sm ghost" href="' + t[2] + '">Abrir en pantalla completa' + ic('arrowR', 'sm') + '</a>' : '') + '</div><div data-mod="' + esc(x.m) + '"></div></div>'; }).join('') +
          ((s.fuentes || []).length ? '<p class="small muted sec-src">' + ic('link', 'sm') + ' Fuentes: ' + s.fuentes.map((u) => H.extLink(u)).join(' · ') + '</p>' : '') + '</section>';
      }).join('') + '<nav class="sec-pager" aria-label="Secciones"></nav></div></div>' +
      '<details class="phase-mini"><summary>' + ic('info', 'sm') + 'Cómo leer las etiquetas de este capítulo</summary><div style="margin-top:8px">' + Object.keys(H.TAGS).map((k) => '<span class="tg ' + H.TAGS[k][1] + '">' + H.TAGS[k][0] + '</span>').join(' ') + '<p class="small">Las fuentes oficiales se abren en internet; las copias consultadas están en la carpeta 06_Fuentes_y_Referencias. Imágenes © Formlabs, usadas con fines internos de capacitación.</p></div></details></div>' +
      (guias.length ? '<div data-panel="guias" hidden><div class="icards">' + guias.map(guideCard).join('') + '</div></div>' : '') +
      (vids.length ? '<div data-panel="videos" hidden><p class="small muted">' + ic('info', 'sm') + ' Los videos requieren internet. Si la red no permite YouTube, use el código QR con un teléfono.</p><div class="vgrid">' + vids.map(videoCard).join('') + '</div></div>' : '') +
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
      pg.innerHTML = all ? '' : (P ? '<button class="btn" data-sec-go="' + P.id + '">' + ic('chevL', 'sm') + P.id + ' ' + esc(P.t) + '</button>' : '<span></span>') + (N ? '<button class="btn primary" data-sec-go="' + N.id + '">' + N.id + ' ' + esc(N.t) + ic('chevR', 'sm') + '</button>' : (next ? '<a class="btn primary" href="#/cap/' + next.n + '">Capítulo ' + next.n + ic('chevR', 'sm') + '</a>' : '<span></span>'));
      const b = H.$('[data-all]', main); b.innerHTML = ic('list', 'sm') + (all ? 'Ver una sección a la vez' : 'Ver todas las secciones');
      if (scroll) { const st = H.$('.ch-tabs', main); if (st) st.scrollIntoView({ block: 'start', behavior: 'smooth' }); }
    }
    showSec(cur, !!m[2]);
    main.addEventListener('click', (e) => {
      const g = e.target.closest('[data-sec-go]'); if (g) { all = false; showSec(g.dataset.secGo, true); H.setHash('#/cap/' + n + '/' + g.dataset.secGo); return; }
      if (e.target.closest('[data-all]')) { all = !all; showSec(cur, false); return; }
      if (e.target.closest('[data-printall]')) { all = true; showSec(cur, false); setTimeout(() => window.print(), 150); return; }
      const sp = e.target.closest('[data-speak-sec]'); if (sp) { const s = c.secciones.find((x) => x.id === cur); H.speak(s.t + '. ' + (s.p || '') + ' ' + (s.items || []).join('. ') + ' ' + (s.av || []).map((a) => a.nivel + ': ' + a.txt).join('. '), sp); return; }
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
    const TAGS = [['', 'Todos'], ['verificar', 'Por verificar'], ['tecnico', 'Técnico autorizado'], ['ACP', 'Recomendación ACP'], ['opcional', 'Opcional'], ['SDS', 'SDS'], ['TDS', 'TDS']];
    main.innerHTML = page(crumb([['Índice completo', null]]) + head(ic('list', 'sm') + 'Estructura', 'Índice completo del manual', H.parts.length + ' partes · ' + H.chapters.length + ' capítulos · ' + total + ' secciones · ' + H.allGuides().length + ' guías paso a paso.') +
      '<div class="row" style="justify-content:space-between;margin:14px 0"><div class="chip-row" id="tagF">' + TAGS.map((t) => '<button class="chip" data-tag="' + t[0] + '" aria-pressed="' + (t[0] === '') + '">' + t[1] + '</button>').join('') + '</div>' +
      '<div class="row"><button class="btn sm" data-open-all>' + ic('chevD', 'sm') + 'Expandir todo</button><a class="btn sm ghost" href="../01_Documentos/01_Indice_Completo.html" target="_blank" rel="noopener">' + ic('printer', 'sm') + 'Versión imprimible</a></div></div><div id="idx"></div>');
    const box = H.$('#idx', main);
    function draw(openAll) {
      box.innerHTML = H.parts.map((p) => '<h2 style="margin-top:28px">' + esc(p.titulo) + '</h2>' + p.caps.map((n) => {
        const c = H.chapterByNum[n]; if (!c) return '';
        const secs = c.secciones.map((s) => ({ s, items: (s.items || []).filter((it) => !tag || it.indexOf('[' + tag) >= 0) })).filter((x) => !tag || x.items.length);
        if (tag && !secs.length) return '';
        return '<details class="card flat idx-ch"' + (openAll || tag ? ' open' : '') + '><summary><span class="badge blue">' + n + '</span> <b>' + esc(c.titulo) + '</b> <span class="small muted">· ' + c.secciones.length + ' secciones</span></summary>' +
          '<div style="margin-top:10px">' + secs.map((x) => '<div style="margin:10px 0"><a href="#/cap/' + n + '/' + x.s.id + '"><b>' + x.s.id + ' ' + esc(x.s.t) + '</b></a>' + (tag ? '<ul class="small" style="margin:4px 0 0">' + x.items.map((it) => '<li>' + tb(it) + '</li>').join('') + '</ul>' : '') + '</div>').join('') +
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
  simple(/^\/componentes$/, 'Mapa de componentes', ic('target', 'sm') + 'Capítulo 4', 'Mapa interactivo de componentes', 'Seleccione un punto sobre la imagen oficial o un nombre de la lista para ver su nombre oficial, ubicación, función, precauciones, mantenimiento, fallos frecuentes y procedimientos relacionados.', (el, p) => W.componentes(el, p.c), true);
  simple(/^\/materiales$/, 'Resinas', ic('drop', 'sm') + 'Capítulo 9', 'Catálogo y comparador de resinas', 'Resinas compatibles con la Form 4 según Formlabs, con propiedades de la TDS, tiempos oficiales de lavado y curado, y enlaces a las hojas técnicas y de seguridad.', (el, p) => W.materiales(el, p.m), true);
  simple(/^\/lavado-curado$/, 'Lavado y curado', ic('sun', 'sm') + 'Capítulos 17 y 19', 'Tabla oficial de lavado y poscurado', 'Tiempos y temperaturas por material según las tablas oficiales de Formlabs para Form Wash y Form Cure.', (el, p) => W.lavadoCurado(el, p.m), true);
  simple(/^\/defectos$/, 'Defectos de impresión', ic('grid', 'sm') + 'Capítulo 22', 'Galería de defectos de impresión', 'Defectos documentados por Formlabs, con síntomas, causas posibles y qué hacer.', (el, p) => W.defectos(el, p.d), true);
  simple(/^\/diagnostico$/, 'Diagnóstico', ic('pulse', 'sm') + 'Capítulo 31', '¿Qué problema presenta la impresora?', 'Elija un caso: el asistente pregunta paso a paso, propone causas y procedimientos seguros y se detiene ante condiciones peligrosas.', (el, p) => W.diagnosticoHome(el, p.q), true);
  simple(/^\/errores$/, 'Mensajes de error', ic('alert', 'sm') + 'Capítulo 31', 'Biblioteca de mensajes de error de la Form 4', 'Mensajes documentados por Formlabs para la generación Form 4: texto original, traducción, significado, causas, comprobaciones y cuándo llamar al soporte.', (el, p) => W.errores(el, p.e), true);
  simple(/^\/herramientas$/, 'Herramientas y repuestos', ic('wrench', 'sm') + 'Capítulo 33', 'Herramientas, consumibles y repuestos', 'Galería de EPP, herramientas, consumibles, accesorios y repuestos documentados por Formlabs.', (el, p) => W.herramientas(el, p.t), true);
  simple(/^\/fotos$/, 'Fotografías', ic('camera', 'sm') + 'Recursos', 'Fotografías del manual', 'Lista maestra de las imágenes oficiales de Formlabs usadas en el manual y de las fotografías que deben tomarse en el equipo institucional.', (el, p) => W.fotos(el, { d: p.d || '' }), true);
  simple(/^\/verificar$/, 'Datos por verificar', ic('checkSq', 'sm') + 'Capítulo 35', 'Datos de la configuración institucional por verificar', 'Elementos que no pueden asumirse desde la documentación oficial. Registre el valor observado y márquelos como verificados.', (el) => W.verificar(el), true);
  simple(/^\/inventario$/, 'Inventario de resinas', ic('package', 'sm') + 'Capítulo 34', 'Inventario de resinas', 'Registro local de cartuchos y envases: lote, fechas, cantidad estimada, tanque asignado, ubicación y estado.', (el) => W.inventario(el), true);
  simple(/^\/tanques$/, 'Control de tanques', ic('tank', 'sm') + 'Capítulo 34', 'Control de tanques', 'Registro local de cada tanque: material, uso, inspecciones, estado de la película y del mezclador.', (el) => W.tanques(el), true);
  simple(/^\/bitacora$/, 'Bitácora', ic('clipboard', 'sm') + 'Capítulo 34', 'Bitácora de impresiones y mantenimiento', 'Registro local de cada impresión y de cada mantenimiento, con estadísticas calculadas solo con los datos ingresados.', (el, p) => W.bitacora(el, p), true);
  simple(/^\/flujo$/, 'Flujo de trabajo', ic('workflow', 'sm') + 'Visión general', 'Flujo de trabajo completo', 'Del modelo 3D a la pieza terminada. Pulse una etapa para abrir su capítulo.', (el) => { W.flujo(el); el.insertAdjacentHTML('beforeend', '<div class="module-embed" style="margin-top:24px"><b>' + ic('layers', 'sm') + ' Qué ocurre dentro de la Form 4</b><div id="lfdF" style="margin-top:12px"></div></div>'); W.lfd(H.$('#lfdF', el)); }, true);

  H.route(/^\/diagnostico\/([\w-]+)$/, (main, m) => {
    const T = (H.diagTrees || []).find((t) => t.id === m[1]);
    main.innerHTML = page(crumb([['Diagnóstico', '#/diagnostico'], [T ? T.titulo : m[1], null]]) + head(ic('pulse', 'sm') + 'Diagnóstico interactivo', T ? T.titulo : 'Caso no encontrado', T ? 'Síntomas: ' + esc((T.sintomas || []).join(' · ')) : '') +
      W.callout({ nivel: 'ADVERTENCIA', txt: 'No abra cubiertas, no desmonte la LPU ni componentes eléctricos y no puentee sensores. Si el diagnóstico indica detener el uso, hágalo y avise al técnico autorizado.' }) + '<div id="mod"></div>');
    W.diagnostico(H.$('#mod', main), m[1]);
  });

  /* ========================= GUÍA PASO A PASO ========================= */
  H.route(/^\/guia\/([\w-]+)$/, (main, m) => {
    const G = H.guide(m[1]), cap = G ? parseInt(G.cap, 10) : 0, ch = H.chapterByNum[cap];
    main.innerHTML = page(crumb([['Guías paso a paso', '#/guias']].concat(ch ? [['Cap. ' + cap + ' · ' + ch.titulo, '#/cap/' + cap]] : []).concat([[G ? G.t : 'Guía', null]])) +
      head(ic('graduation', 'sm') + 'Guía paso a paso', G ? G.t : 'Guía no encontrada', '') + '<div id="mod" style="margin-top:14px"></div>', true);
    if (G) W.tutorial(H.$('#mod', main), m[1]);
    else H.$('#mod', main).innerHTML = '<div class="empty-state">' + ic('help') + '<p>No existe la guía «' + esc(m[1]) + '». <a href="#/guias">Ver todas las guías</a></p></div>';
  });

  H.route(/^\/guias$/, (main) => {
    const all = H.allGuides();
    const GR = [['', 'Todas'], ['ins', 'Instalación y operación', [5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16]], ['pre', 'PreForm', [14]], ['pos', 'Posprocesamiento', [17, 18, 19, 20, 21]], ['man', 'Mantenimiento', [23, 24, 25, 26, 27, 28, 29, 30, 32]], ['sop', 'Diagnóstico y soporte', [22, 31, 33, 34, 35]]].filter((g) => !g[2] || all.some((x) => g[2].indexOf(+x.cap) >= 0));
    const p = H.params(); let grupo = p.g || '', q = p.q || '', aut = '';
    main.innerHTML = page(crumb([['Guías paso a paso', null]]) + head(ic('graduation', 'sm') + 'Aprender haciendo', 'Guías paso a paso', all.length + ' guías (' + all.filter((g) => g.oficial).length + ' traducen procedimientos oficiales de Formlabs). Cada paso tiene su imagen o la fotografía pendiente correspondiente, avisos de seguridad, progreso guardado, «Modo taller» e impresión.') +
      '<div class="filters"><div class="segmented sm" role="tablist">' + GR.map((g) => '<button role="tab" data-g="' + g[0] + '" aria-selected="' + (g[0] === grupo) + '">' + esc(g[1]) + '</button>').join('') + '</div>' +
      '<div class="row"><label class="field-inline">' + ic('search', 'sm') + '<input type="search" id="gq" placeholder="Filtrar guías…" value="' + esc(q) + '" aria-label="Filtrar guías"></label>' +
      '<select id="ga" class="input" style="width:auto" aria-label="Autorización"><option value="">Todas las autorizaciones</option><option>Usuario nuevo</option><option>Operador capacitado</option><option>Técnico autorizado</option></select></div></div><div id="glist"></div>', true);
    const box = H.$('#glist', main);
    function draw() {
      const nq = H.norm(q.trim()), gr = GR.find((g) => g[0] === grupo);
      const lst = all.filter((g) => (!gr || !gr[2] || gr[2].indexOf(+g.cap) >= 0) && (!aut || g.autorizacion === aut) && (!nq || H.norm(g.t + ' ' + (g.objetivo || '') + ' ' + g.pasos.map((s) => s.t).join(' ')).indexOf(nq) >= 0));
      if (!lst.length) { box.innerHTML = '<div class="empty-state">' + ic('search') + '<p>Ninguna guía coincide. <a href="#/asistente?q=' + encodeURIComponent(q) + '">Preguntar al asistente</a></p></div>'; return; }
      const caps = Array.from(new Set(lst.map((g) => +g.cap))).sort((a, b) => a - b);
      box.innerHTML = caps.map((n) => { const gs = lst.filter((g) => +g.cap === n), ch = H.chapterByNum[n]; return '<div class="section-head"><h2><span class="badge blue">' + n + '</span> ' + esc(ch ? ch.titulo : 'Capítulo ' + n) + '</h2></div><div class="icards">' + gs.map(guideCard).join('') + '</div>'; }).join('');
    }
    main.addEventListener('click', (e) => { const b = e.target.closest('[data-g]'); if (!b) return; grupo = b.dataset.g; H.$$('[data-g]', main).forEach((x) => x.setAttribute('aria-selected', x === b)); draw(); });
    H.$('#gq', main).addEventListener('input', (e) => { q = e.target.value; draw(); });
    H.$('#ga', main).addEventListener('change', (e) => { aut = e.target.value; draw(); });
    draw();
  });

  /* ================================ VIDEOTECA ================================ */
  H.route(/^\/videos$/, (main) => {
    const V = H.videos || [], p = H.params();
    const cats = Array.from(new Set(V.map((v) => v.cat)));
    let q = '', cat = '';
    main.innerHTML = page(crumb([['Videoteca', null]]) + head(ic('video', 'sm') + 'Videos oficiales', 'Videoteca Formlabs', V.length + ' videos de los canales oficiales «Formlabs» y «Formlabs Support» en YouTube, verificados el ' + esc((V[0] || {}).verificado || '') + '. Títulos y descripciones traducidos; audio en inglés.') +
      W.callout({ nivel: 'NOTA', txt: 'Los videos requieren internet; el resto del manual funciona sin conexión. «Reproducir» los abre dentro del manual (YouTube sin cookies, solo al pulsar). Si la red institucional no permite YouTube, use el código QR con un teléfono. No se descargan ni redistribuyen videos.' }) +
      '<div class="filters"><div class="chip-row" id="vc"><button class="chip" data-vc="" aria-pressed="true">Todos</button>' + cats.map((c) => '<button class="chip" data-vc="' + esc(c) + '" aria-pressed="false">' + esc(c) + '</button>').join('') + '</div>' +
      '<div class="row"><label class="field-inline">' + ic('search', 'sm') + '<input type="search" id="vq" placeholder="Buscar video…" aria-label="Buscar video"></label><a class="btn sm ghost" href="../01_Documentos/07_Tarjetas_QR_Videos.html" target="_blank" rel="noopener">' + ic('printer', 'sm') + 'Tarjetas QR imprimibles</a></div></div><div class="vgrid" id="vg"></div>', true);
    const g = H.$('#vg', main);
    function draw() {
      const n = H.norm(q);
      const lst = V.filter((v) => (!cat || v.cat === cat) && (!n || H.norm([v.t, v.orig, v.tema, v.cat, v.modelo].join(' ')).indexOf(n) >= 0));
      g.innerHTML = lst.map(videoCard).join('') || '<div class="empty-state">' + ic('search') + '<p>Ningún video coincide.</p></div>';
    }
    main.addEventListener('click', (e) => { const b = e.target.closest('[data-vc]'); if (b) { cat = b.dataset.vc; H.$$('[data-vc]', main).forEach((x) => x.setAttribute('aria-pressed', x === b)); draw(); } });
    H.$('#vq', main).addEventListener('input', (e) => { q = e.target.value; draw(); });
    draw();
    if (p.v) { const el = document.getElementById(p.v); if (el) { el.classList.add('flash'); setTimeout(() => el.scrollIntoView({ block: 'center' }), 60); } }
  });

  /* =============================== ASISTENTE =============================== */
  H.route(/^\/asistente$/, (main) => {
    main.innerHTML = page(crumb([['Asistente', null]]) + head(ic('sparkle', 'sm') + 'Consulta en lenguaje natural', 'Asistente del manual', 'Describa lo que necesita o lo que le pasa a la impresora. El asistente busca solo en el contenido documentado del manual y muestra explicación, procedimiento, avisos, capítulo, imágenes, videos, fuente y nivel de autorización. Si el manual no cubre el caso, lo indica. Funciona sin internet.') +
      '<div id="chat" style="margin-top:16px"></div>', true);
    W.asistente(H.$('#chat', main), { q: H.params().q || '' });
  });

  /* ============================ MANTENIMIENTO ============================ */
  H.route(/^\/mantenimiento$/, (main) => {
    main.innerHTML = page(crumb([['Calendario de mantenimiento', null]]) + head(ic('calendar', 'sm') + 'Capítulos 23 y 34', 'Calendario interactivo de mantenimiento', 'Actividades del programa oficial de mantenimiento de Formlabs y recomendaciones ACP propuestas, claramente diferenciadas. Las tareas de tanques, mezcladores y cartuchos se controlan por uso, desgaste o evento, no por fechas inventadas.') +
      '<div class="legend" style="margin:14px 0">' + [['green', 'Al día'], ['yellow', 'Próximo a vencer (menos del 15 % del intervalo)'], ['red', 'Vencido'], ['gray', 'Pendiente de inspección (sin registro)'], ['tech', 'Requiere servicio técnico'], ['ev', 'Según uso o evento (con registro)']].map((x) => '<span><span class="status-dot st-' + x[0] + '"></span>' + x[1] + '</span>').join('') + '</div>' +
      '<div id="mod"></div><div class="section-head"><h2>' + ic('checkSq') + ' Checklists de operación</h2><a class="btn sm ghost" href="../05_PDF/Checklist_Operacion.pdf" target="_blank" rel="noopener">' + ic('printer', 'sm') + 'Versión PDF</a></div><div class="grid c2" id="cks"></div>', true);
    W.mantenimiento(H.$('#mod', main), H.params().a);
    const ck = H.$('#cks', main); Object.keys(H.checklists || {}).forEach((k) => { const d = document.createElement('div'); d.className = 'card'; ck.appendChild(d); W.checklist(d, k); });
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

  /* ============================= REFERENCIAS ============================= */
  H.route(/^\/referencias$/, (main) => {
    const R = H.referencias || [];
    const grupos = Array.from(new Set(R.map((r) => r.g)));
    main.innerHTML = page(crumb([['Referencias', null]]) + head(ic('link', 'sm') + 'Fuentes', 'Referencias y documentación oficial', R.length + ' fuentes oficiales consultadas para elaborar el manual (consultadas en diciembre de 2026). Los enlaces requieren internet; las copias de las hojas SDS y TDS están en la carpeta 06_Fuentes_y_Referencias.') +
      W.callout({ nivel: 'NOTA', txt: 'Este manual es material de consulta interna elaborado a partir de documentación oficial de Formlabs. No sustituye la documentación del fabricante ni constituye aprobación institucional o del fabricante. Ante discrepancias, prevalece la documentación oficial vigente.' }) +
      grupos.map((g) => '<h2 style="margin-top:22px">' + esc(g) + '</h2><div class="table-wrap"><table class="t small"><tbody>' + R.filter((r) => r.g === g).map((r) => '<tr><td><b>' + esc(r.t) + '</b></td><td>' + H.extLink(r.u) + '</td></tr>').join('') + '</tbody></table></div>').join(''), true);
  });

  /* ============================= FICHA TÉCNICA ============================= */
  H.route(/^\/ficha$/, (main) => {
    const S = H.specs || { grupos: [] };
    main.innerHTML = page(crumb([['Capítulo 3', '#/cap/3'], ['Ficha técnica', null]]) +
      '<div class="ficha"><div class="ficha-head"><div><div class="eyebrow">' + ic('file', 'sm') + 'Ficha técnica · Material de consulta interna</div><h1>Formlabs Form 4</h1><p class="lead">Impresora 3D de resina con tecnología Low Force Display (LFD). Valores oficiales publicados por Formlabs' + (S.fecha ? ' (consultados el ' + esc(S.fecha) + ')' : '') + '.</p></div>' +
      '<div class="ficha-img">' + H.photoSlot('hero', { noCaption: true, noOpen: true }) + '</div></div>' +
      '<div class="row no-print" style="margin:10px 0 16px"><button class="btn primary" onclick="window.print()">' + ic('printer', 'sm') + 'Imprimir o guardar como PDF</button><a class="btn" href="#/cap/3">' + ic('book', 'sm') + 'Capítulo 3</a></div>' +
      '<div class="ficha-grid">' + S.grupos.map((g) => '<div class="card flat"><h3>' + esc(g.t) + '</h3><table class="t small"><tbody>' + g.filas.map((r) => '<tr><th>' + esc(r[0]) + '</th><td>' + tb(r[1]) + '</td></tr>').join('') + '</tbody></table></div>').join('') + '</div>' +
      '<p class="small muted" style="margin-top:12px">' + tb(S.nota || 'Valores máximos anunciados por el fabricante; el desempeño real depende del material, la geometría y la configuración. [oficial]') + ' Fuente: ' + H.extLink(S.fuente || 'https://formlabs.com/3d-printers/resin/tech-specs/') + '</p></div>', true);
  });

  /* =============================== ACERCA =============================== */
  H.route(/^\/acerca$/, (main) => {
    const docs = [['01_Indice_Completo.html', 'Índice completo'], ['02_Lista_Maestra_Imagenes.html', 'Lista maestra de imágenes'], ['03_Checklist_Fotografias.html', 'Checklist de fotografías pendientes'], ['04_Guia_Imagenes_Fuentes.md', 'Guía de imágenes y fuentes'], ['05_Datos_Por_Verificar.csv', 'Datos por verificar (CSV)'], ['06_Investigacion_Tecnica.md', 'Investigación técnica'], ['07_Tarjetas_QR_Videos.html', 'Tarjetas QR de videos']];
    const nPend = (H.photos || []).filter((p) => p.pend).length, nOf = (H.photos || []).length - nPend;
    main.innerHTML = page(crumb([['Acerca del manual', null]]) + head(ic('info', 'sm') + 'Versión ' + H.VERSION, 'Acerca del manual', 'Aplicación web local (HTML, CSS y JavaScript) sin dependencias externas obligatorias. Funciona sin conexión al abrir index.html; también puede publicarse como sitio estático.') +
      '<div class="grid c2" style="margin-top:18px"><div class="card"><h3>' + ic('check', 'sm') + ' Contenido</h3><ul class="small"><li>' + H.chapters.length + ' capítulos y ' + H.chapters.reduce((a, c) => a + c.secciones.length, 0) + ' secciones.</li><li>' + H.allGuides().length + ' guías paso a paso.</li><li>' + (H.materials || []).length + ' resinas en el catálogo y ' + (H.washCure || []).length + ' materiales en la tabla de lavado y curado.</li><li>' + (H.errors || []).length + ' mensajes de error, ' + (H.diagTrees || []).length + ' árboles de diagnóstico y ' + (H.defects || []).length + ' defectos.</li><li>' + (H.videos || []).length + ' videos oficiales y ' + nOf + ' imágenes oficiales; ' + nPend + ' fotografías pendientes del equipo institucional.</li><li>' + (H.maintActivities || []).length + ' actividades de mantenimiento y ' + (H.verify || []).length + ' datos por verificar.</li></ul></div>' +
      '<div class="card"><h3>' + ic('lock', 'sm') + ' Privacidad y límites</h3><ul class="small"><li>No se conecta con la impresora, no ejecuta trabajos ni modifica configuraciones.</li><li>No requiere cuentas, no usa cookies propias ni rastreadores, y no envía datos institucionales.</li><li>Solo los videos (al pulsar «Reproducir» o «YouTube»), los enlaces a fuentes oficiales y el dictado por voz opcional usan internet.</li><li>Los registros se guardan solo en este navegador (localStorage) y no se sincronizan entre computadoras: exporte respaldos.</li><li>Las simulaciones son educativas.</li></ul>' +
      '<div class="row" style="margin-top:12px"><button class="btn sm" data-exp>' + ic('download', 'sm') + 'Exportar todos los datos locales</button><label class="btn sm">' + ic('upload', 'sm') + 'Importar<input type="file" accept=".json,application/json" data-imp hidden></label><button class="btn sm ghost" data-reset>' + ic('trash', 'sm') + 'Borrar datos locales</button></div></div></div>' +
      '<div class="card" style="margin-top:16px"><h3>' + ic('info', 'sm') + ' Identidad visual</h3><p class="small">La paleta (ámbar #E99A17, ámbar oscuro #B96808, ámbar brillante #FFB42A, negro #141414, gris oscuro #25272B, gris claro #F4F5F7 y blanco) es una <b>propuesta</b> inspirada en la identidad de Formlabs, no una guía oficial de marca de Formlabs. Los colores de seguridad (PELIGRO, ADVERTENCIA, PRECAUCIÓN, AVISO) se mantienen separados de los colores de marca. Los logotipos de la ACP y de Formlabs deben confirmarse con comunicación corporativa antes de una distribución externa.</p></div>' +
      '<div class="section-head"><h2>Documentos complementarios</h2></div><div class="grid c3">' + docs.map((d) => '<a class="card link" href="../01_Documentos/' + d[0] + '" target="_blank" rel="noopener"><div class="eyebrow">' + ic('file', 'sm') + 'Documento</div><b>' + esc(d[1]) + '</b><p class="small muted mono" style="word-break:break-all">' + d[0] + '</p></a>').join('') + '</div>');
    const KEYS = ['mantRegistros', 'inventario', 'tanques', 'bitacora', 'marcadores', 'leidos', 'fotosTomadas', 'verif', 'hotspots', 'tema', 'gruposCerrados', 'ultimo', 'comparar'];
    const allKeys = () => { const ks = KEYS.slice(); try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && k.indexOf('fl4.') === 0 && ks.indexOf(k.slice(4)) < 0) ks.push(k.slice(4)); } } catch (e) { /* sin acceso */ } return ks; };
    main.addEventListener('click', (e) => {
      if (e.target.closest('[data-exp]')) { const o = {}; allKeys().forEach((k) => { const v = H.store.get(k, undefined); if (v !== undefined) o[k] = v; }); H.download('datos_manual_Form4_' + H.today() + '.json', JSON.stringify({ app: 'manual-form4', tipo: 'completo', exportado: new Date().toISOString(), datos: o }, null, 2), 'application/json'); }
      if (e.target.closest('[data-reset]') && confirm('¿Borrar todos los datos guardados por el manual en este navegador (mantenimiento, inventario, tanques, bitácora, marcadores, verificaciones)? Exporte antes un respaldo.')) {
        allKeys().forEach((k) => { try { localStorage.removeItem('fl4.' + k); } catch (er) { /* sin acceso */ } });
        H.toast('Datos locales borrados'); setTimeout(() => location.reload(), 600);
      }
    });
    main.addEventListener('change', (e) => {
      if (!e.target.matches('[data-imp]')) return; const f = e.target.files[0]; if (!f) return;
      H.readJSONFile(f, (er, d) => {
        if (er || !d || d.app !== 'manual-form4' || d.tipo !== 'completo' || !d.datos) { alert('No es un respaldo completo del manual. Para respaldos de un módulo, use «Restaurar» dentro de ese módulo.'); return; }
        if (!confirm('Esto reemplazará los datos locales actuales por los del archivo. ¿Continuar?')) return;
        Object.keys(d.datos).forEach((k) => H.store.set(k, d.datos[k])); H.toast('Datos importados'); setTimeout(() => location.reload(), 600);
      });
    });
  });
})();
