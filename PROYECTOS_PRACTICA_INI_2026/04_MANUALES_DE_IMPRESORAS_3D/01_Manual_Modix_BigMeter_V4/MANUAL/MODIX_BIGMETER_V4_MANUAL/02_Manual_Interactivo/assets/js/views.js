/* =====================================================================
   Manual interactivo Modix BIG-Meter V4 — vistas.
   Inicio, índice, capítulos (renderizador de bloques), guías paso a paso,
   videoteca, fotografías, referencias, marcadores, historial y acerca de.
   Los módulos interactivos (diagnóstico, calendario, bitácora, comandos,
   componentes, etc.) están en widgets.js.
   ===================================================================== */
(function () {
  'use strict';
  var M = window.MDX, esc = M.esc, I = M.icon;

  /* ---------- Renderizador de bloques ---------- */
  M.mods = M.mods || {};
  function callout(nivel, txt, ttl) {
    var a = M.AVISOS[nivel] || M.AVISOS.nota;
    return '<div class="callout ' + nivel + '" role="note"><div class="ico">' + I(a[1], 'sm') + '</div><div><b class="sig">' + a[0] + '</b>' + (ttl ? '<div class="ttl">' + M.md(ttl) + '</div>' : '') + '<div>' + M.md(txt) + '</div></div></div>';
  }
  M.callout = callout;
  M.guiaCard = function (id) {
    var g = M.guiaById[id]; if (!g) return '';
    var cov = M.foto(g.portada || ((g.pasos || []).find(function (p) { return p.img; }) || {}).img);
    return '<a class="linkcard" href="#/guia/' + esc(id) + '">' + (cov ? '<img class="lc-thumb" src="' + esc(M.fotoSrc(cov)) + '" alt="" loading="lazy">' : '<span class="lc-ico">' + I('graduation') + '</span>') +
      '<span class="lc-txt"><small>Guía paso a paso · ' + (g.pasos || []).length + ' pasos · ' + (g.aut === 'TECNICO' ? 'técnico autorizado' : 'operador') + '</small><b>' + esc(g.t) + '</b><span>' + esc(g.obj || '') + '</span></span>' + I('chevR') + '</a>';
  };
  M.diagCard = function (id) {
    var d = M.diagById[id]; if (!d) return '';
    return '<a class="linkcard" href="#/diagnostico/' + esc(id) + '"><span class="lc-ico" style="background:var(--info)">' + I('pulse') + '</span><span class="lc-txt"><small>Diagnóstico interactivo · ' + esc(d.cat) + '</small><b>' + esc(d.t) + '</b><span>Responda unas preguntas y obtenga las causas probables y los pasos seguros.</span></span>' + I('chevR') + '</a>';
  };
  M.videoThumb = function (v) { return 'assets/img/videos/' + v.id + '.jpg'; };
  M.videoCard = function (id) {
    var v = M.videoById[id]; if (!v) return '';
    return '<a class="linkcard" href="#/videos?v=' + esc(id) + '" data-video="' + esc(id) + '"><img class="lc-thumb" src="' + esc(M.videoThumb(v)) + '" alt="" loading="lazy"><span class="lc-txt"><small>Video · ' + esc(v.canal || '') + ' · ' + esc(v.dur || '') + ' · ' + (v.lang === 'es' ? 'español' : 'inglés') + '</small><b>' + esc(v.t) + '</b><span>' + esc(v.orig || '') + '</span></span>' + I('play') + '</a>';
  };
  M.videoModal = function (id) {
    var v = M.videoById[id]; if (!v) return;
    var url = 'https://www.youtube.com/watch?v=' + v.id;
    var m = M.modal({ title: v.t, size: 'lg', body:
      '<div class="video-embed" id="vEmb"><button class="v-thumb" style="position:absolute;inset:0;border:0;padding:0;cursor:pointer;background:#000" aria-label="Reproducir el video (requiere internet)"><img src="' + esc(M.videoThumb(v)) + '" alt="" style="width:100%;height:100%;object-fit:cover;opacity:.85"><span class="pl" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:68px;height:48px;border-radius:12px;background:var(--brand);color:#fff;display:flex;align-items:center;justify-content:center">' + I('play') + '</span></button></div>' +
      '<p class="small muted" style="margin-top:8px">La reproducción se carga desde YouTube solo al pulsar el botón y requiere conexión a internet. Si el video no permite la reproducción integrada, use «Abrir en YouTube».</p>' +
      '<div class="grid c2" style="margin-top:10px;align-items:start"><div><p><b>Título original:</b> ' + esc(v.orig || '') + '<br><b>Canal:</b> ' + esc(v.canal || '') + (v.oficial ? ' <span class="badge red">Oficial Modix</span>' : ' <span class="badge outline">Tercero</span>') + '<br><b>Duración:</b> ' + esc(v.dur || 'No indicada') + ' · <b>Idioma:</b> ' + (v.lang === 'es' ? 'español' : 'inglés') + '<br><b>Categoría:</b> ' + esc(v.cat || '') + '</p>' +
      (v.desc ? '<p>' + M.md(v.desc) + '</p>' : '') + ((v.caps || []).length ? '<p class="small"><b>Capítulos relacionados:</b> ' + v.caps.map(function (c) { return M.capById[c] ? '<a href="#/cap/' + c + '" data-close>' + esc(M.capById[c].n + '. ' + M.capById[c].t) + '</a>' : ''; }).filter(Boolean).join(' · ') + '</p>' : '') + '</div>' +
      '<div style="text-align:center">' + M.qr(url, 160) + '<p class="small muted">Escanee para verlo en el teléfono</p></div></div>',
      foot: '<a class="btn" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">' + I('external', 'sm') + ' Abrir en YouTube</a><button class="btn" data-close>Cerrar</button>' });
    m.el.querySelector('.v-thumb').addEventListener('click', function () {
      m.el.querySelector('#vEmb').innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + esc(v.id) + '?autoplay=1&rel=0" title="' + esc(v.t) + '" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>';
    });
  };
  M.cmdCard = function (c, txt) {
    var g = M.gcodeById[c];
    return '<div class="cmdcard"><code class="big">' + esc(c) + '</code><div class="cc-txt"><b>' + esc(g ? g.n : 'Comando') + (g ? ' <span class="risk-lbl ' + g.riesgo + '">riesgo ' + g.riesgo + '</span>' : '') + '</b>' + (txt ? '<span>' + M.md(txt) + '</span>' : '') + '</div>' +
      '<button class="copy-btn" data-copy="' + esc(c) + '" title="Copiar ' + esc(c) + '">' + I('copy', 'sm') + ' Copiar</button>' + (g ? '<a class="btn sm" href="#/comandos/' + esc(c) + '">Ficha ' + I('chevR', 'sm') + '</a>' : '') + '</div>';
  };
  M.checklistHTML = function (id, items, titulo) {
    var st = M.store.get('check.' + id, {});
    var n = items.filter(function (x, i) { return st[i]; }).length;
    return '<div class="checklist" data-check="' + esc(id) + '">' + '<div class="cl-head">' + I('checkSq', 'sm') + '<b>' + esc(titulo || 'Lista de verificación') + '</b><div class="progress ok"><span style="width:' + (items.length ? n * 100 / items.length : 0) + '%"></span></div><span class="cl-n">' + n + '/' + items.length + '</span><button class="btn sm ghost no-print" data-check-reset="' + esc(id) + '">' + I('refresh', 'sm') + ' Reiniciar</button></div>' +
      items.map(function (x, i) { return '<label class="check' + (st[i] ? ' done' : '') + '"><input type="checkbox" data-ci="' + i + '"' + (st[i] ? ' checked' : '') + '><span>' + M.md(x) + '</span></label>'; }).join('') + '</div>';
  };
  // Persistencia de listas de verificación en cualquier vista.
  document.addEventListener('change', function (e) {
    var inp = e.target; if (!inp.matches || !inp.matches('[data-check] input[data-ci]')) return;
    var box = inp.closest('[data-check]'), id = box.dataset.check, st = M.store.get('check.' + id, {});
    if (inp.checked) st[inp.dataset.ci] = M.today(); else delete st[inp.dataset.ci];
    M.store.set('check.' + id, st);
    inp.closest('label').classList.toggle('done', inp.checked);
    var all = box.querySelectorAll('input[data-ci]').length, n = box.querySelectorAll('input[data-ci]:checked').length;
    box.querySelector('.progress span').style.width = (n * 100 / all) + '%'; box.querySelector('.cl-n').textContent = n + '/' + all;
    if (n === all) M.toast('Lista completada');
  });
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-check-reset]'); if (!b) return;
    var id = b.dataset.checkReset; M.store.set('check.' + id, {});
    var box = b.closest('[data-check]'); box.querySelectorAll('input[data-ci]').forEach(function (x) { x.checked = false; x.closest('label').classList.remove('done'); });
    box.querySelector('.progress span').style.width = '0'; box.querySelector('.cl-n').textContent = '0/' + box.querySelectorAll('input[data-ci]').length;
  });
  document.addEventListener('click', function (e) {
    var v = e.target.closest('[data-video]'); if (!v) return; e.preventDefault(); M.videoModal(v.dataset.video);
  });

  M.bloque = function (b, ctx) {
    var t = b[0], a = b[1], c = b[2];
    switch (t) {
      case 'p': return '<p>' + M.md(a) + '</p>';
      case 'h': return '<h3 class="sub">' + M.md(a) + '</h3>';
      case 'ul': return '<ul>' + (a || []).map(function (x) { return '<li>' + M.md(x) + '</li>'; }).join('') + '</ul>';
      case 'ol': return '<ol>' + (a || []).map(function (x) { return '<li>' + M.md(x) + '</li>'; }).join('') + '</ol>';
      case 'dl': return '<dl class="dl">' + (a || []).map(function (x) { return '<dt>' + M.md(x[0]) + '</dt><dd>' + M.md(x[1]) + '</dd>'; }).join('') + '</dl>';
      case 'tabla': return '<div class="tbl-wrap"><table class="tbl">' + (b[3] ? '<caption>' + M.md(b[3]) + '</caption>' : '') + '<thead><tr>' + (a || []).map(function (h) { return '<th scope="col">' + M.md(h) + '</th>'; }).join('') + '</tr></thead><tbody>' +
        (c || []).map(function (r) { return '<tr>' + r.map(function (x) { return '<td>' + M.md(String(x)) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
      case 'pasos': return '<ol class="steps">' + (a || []).map(function (p) {
        return '<li><b class="st-t">' + M.md(p.t) + '</b><div class="st-body' + (p.img ? ' has-img' : '') + '"><div>' + (p.d ? '<p>' + M.md(p.d) + '</p>' : '') + (p.cmd ? M.cmdCard(p.cmd) : '') + (p.av ? callout(p.av[0], p.av[1]) : '') + '</div>' + (p.img ? M.figura(p.img, p.t, { noCap: false }) : '') + '</div></li>';
      }).join('') + '</ol>';
      case 'av': return callout(a, c, b[3]);
      case 'fig': return M.figura(a, c);
      case 'figs': return '<div class="figs" data-gallery>' + (a || []).map(function (x) { return M.figura(x[0], x[1]); }).join('') + '</div>';
      case 'pendiente': return ''; // las fotografías institucionales por tomar se gestionan en 01_Documentos/03_Checklist_Imagenes.html
      case 'ilus':
        var svg = M.ilustraciones[a];
        return '<figure class="ilus"><div class="ilus-frame"><span class="ilus-lbl">' + M.tag('ILUS') + '</span>' + (svg || '<div class="empty-state small">Ilustración no disponible</div>') + '</div>' + (c ? '<figcaption>' + M.md(c) + ' <span class="src">Ilustración educativa propia basada en documentación verificada; no es una fotografía.</span></figcaption>' : '') + '</figure>';
      case 'cmd': return M.cmdCard(a, c);
      case 'guia': return M.guiaCard(a) || '';
      case 'diag': return M.diagCard(a) || '';
      case 'video': return M.videoCard(a) || '';
      case 'mod': return '<div class="modwrap" data-mod="' + esc(a) + '"><div class="mod-body"></div></div>';
      case 'check': return M.checklistHTML(a, c || [], b[3]);
      case 'code': return '<div class="codeblock">' + (c ? '<span class="cb-lbl">' + esc(c) + '</span>' : '') + '<pre>' + esc(a) + '</pre><button class="copy-btn" data-copy="' + esc(a) + '">' + I('copy', 'sm') + ' Copiar</button></div>';
      default: return '';
    }
  };
  /* Inicializa los módulos incrustados tras cada vista. */
  M.afterRender = function (main) {
    M.$$('[data-mod]', main).forEach(function (w) {
      var f = M.mods[w.dataset.mod], body = w.querySelector('.mod-body') || w;
      if (f) { try { f(body, { embed: true }); } catch (err) { body.innerHTML = '<p class="muted">No se pudo cargar el módulo: ' + esc(err.message) + '</p>'; } }
      else body.innerHTML = '<p class="muted">Módulo no disponible.</p>';
    });
  };

  /* ---------- Inicio ---------- */
  M.route(/^\/$/, function (main) {
    var pr = M.progresoLectura();
    var hist = M.store.get('historial', []);
    var ultimo = hist.find(function (h) { return /^#\/(cap|guia)\//.test(h.h); });
    var R = 2 * Math.PI * 30, off = R * (1 - pr.pct / 100);
    var qa = [
      ['#/cap/seguridad', 'shield', 'Seguridad', 'Riesgos, paro de emergencia, EPP y tareas permitidas por nivel.', 'safety'],
      ['#/calendario', 'calendar', 'Mantenimiento', 'Calendario con fechas, estados, responsables y respaldos.', 'accent'],
      ['#/diagnostico', 'pulse', 'Diagnóstico', M.diags.length + ' árboles de preguntas para problemas frecuentes.', ''],
      ['#/cap/calibracion', 'gauge', 'Calibraciones', 'Orden Modix: BLTouch, PID, Bed Tilt, malla y Z offset.', ''],
      ['#/cap/idex', 'idex', 'Sistema IDEX', 'T0 y T1, herramienta de calibración Auto Dual, ZC0/ZC1.', 'accent'],
      ['#/guias', 'graduation', 'Guías paso a paso', M.guias.length + ' procedimientos con imagen, voz y comprobación final.', ''],
      ['#/videos', 'video', 'Videos', M.videos.length + ' videos verificados con código QR.', ''],
      ['#/asistente', 'sparkle', 'Asistente', 'Pregunte con sus palabras; responde solo con el manual.', ''],
      ['#/comandos', 'terminal', 'Comandos G-code', M.gcodes.length + ' fichas con nivel de riesgo y botón copiar.', ''],
      ['#/componentes', 'target', 'Componentes', 'Visor con puntos interactivos sobre imágenes oficiales.', ''],
      ['#/bitacora', 'clipboard', 'Bitácora', 'Registro local de intervenciones, exportable a CSV.', ''],
      ['#/verificar', 'flag', 'Datos por verificar', M.vers.length + ' datos a confirmar en el equipo instalado.', '']
    ];
    var vistas = (M.vistasComp || []).slice(0, 4);
    main.innerHTML = '<div class="page wide">' +
      '<section class="home-hero" aria-label="Presentación">' +
      '<div class="hero-txt"><div class="hero-logos"><span class="brand-chip"><img src="assets/img/logos/logo-modix.png" alt="Modix — Large Scale 3D Printers"></span><img class="acp" src="assets/img/logos/logo-acp-blanco.png" alt="Autoridad del Canal de Panamá"><span class="div">División de Ingeniería<br>Material de consulta interna</span></div>' +
      '<div class="kicker">Manual interactivo de operación y mantenimiento</div><h1>Modix <span>BIG-Meter V4</span></h1>' +
      '<p class="sub">Impresora 3D industrial de gran formato, generación 4, con sistema <b>IDEX</b> de dos cabezales independientes y controlador <b>Duet 2 WiFi</b> con placa de expansión Duex 5.</p>' +
      '<div class="hero-chips"><span class="hc">' + I('cube', 'sm') + '<b>1010 × 1010 × 1010 mm</b> volumen nominal</span><span class="hc">' + I('idex', 'sm') + '<b>IDEX</b> T0 delantero · T1 trasero</span><span class="hc">' + I('cpu', 'sm') + '<b>Duet 2 WiFi</b> + Duex 5</span><span class="hc">' + I('chip', 'sm') + '<b>RepRapFirmware 3.5.3</b> soportado por Modix</span></div>' +
      '<div class="hero-actions"><a class="btn primary" href="' + (ultimo ? esc(ultimo.h) : '#/cap/intro') + '">' + I('play', 'sm') + (ultimo ? ' Continuar lectura' : ' Comenzar') + '</a><button class="btn" id="heroSearch">' + I('search', 'sm') + ' Buscar <kbd>Ctrl K</kbd></button><a class="btn" href="#/diagnostico">' + I('pulse', 'sm') + ' Tengo un problema</a></div>' +
      '</div>' +
      '<div class="hero-img"><div class="hero-frame"><img src="assets/img/hero-bigmeter-v4.jpg" alt="Impresora 3D Modix BIG-Meter de gran formato en un taller" width="815" height="660"><span class="tag-off">Imagen de Modix · © Modix</span></div></div></section>' +
      '<div class="home-progress card"><svg class="ring" viewBox="0 0 74 74" role="img" aria-label="Progreso de lectura ' + pr.pct + '%"><circle class="bg" cx="37" cy="37" r="30"/><circle class="fg" cx="37" cy="37" r="30" stroke-dasharray="' + R.toFixed(1) + '" stroke-dashoffset="' + off.toFixed(1) + '"/><text x="37" y="43" text-anchor="middle">' + pr.pct + '%</text></svg>' +
      '<div><b>Progreso de lectura</b><div class="small muted">' + pr.n + ' de ' + pr.total + ' capítulos leídos en este navegador. Un capítulo se marca como leído al llegar a su final.</div>' + (ultimo ? '<div class="small" style="margin-top:4px">Último visitado: <a href="' + esc(ultimo.h) + '">' + esc(ultimo.t) + '</a></div>' : '') + '</div>' +
      '<a class="btn" href="#/historial">' + I('history', 'sm') + ' Historial</a></div>' +
      '<div class="section-title"><h2>Accesos rápidos</h2><span class="line"></span></div><div class="qa-grid">' +
      qa.map(function (q, i) { return '<a class="qa ' + q[4] + '" href="' + q[0] + '"><span class="qa-n">' + String(i + 1).padStart(2, '0') + '</span><span class="qa-ico">' + I(q[1]) + '</span><b>' + q[2] + '</b><span>' + esc(q[3]) + '</span></a>'; }).join('') + '</div>' +
      '<div class="section-title"><h2>Datos clave de fábrica</h2><span class="line"></span><a class="btn sm" href="#/cap/especificaciones">Especificaciones ' + I('chevR', 'sm') + '</a></div>' +
      '<div class="spec-strip"><div><small>Volumen de impresión</small><b>1010 × 1010 × 1010 mm</b></div><div><small>Movimiento</small><b>Guías HIWIN · 4 husillos de bolas en Z</b></div><div><small>Cabezales</small><b>2 × Griffin (IDEX)</b></div><div><small>Electrónica</small><b>Duet 2 WiFi + Duex 5 · PanelDue 7i</b></div></div>' +
      '<p class="small muted" style="margin-top:6px">Datos de fábrica de la generación 4 según la ficha técnica de Modix archivada (2023). La configuración real del equipo de la ACP se confirma en <a href="#/verificar">Datos por verificar</a>.</p>' +
      (vistas.length ? '<div class="section-title"><h2>Conozca la impresora</h2><span class="line"></span><a class="btn sm" href="#/componentes">Visor de componentes ' + I('chevR', 'sm') + '</a></div><div class="photo-cards">' +
        vistas.map(function (v) { var p = M.foto(v.img); var n = M.comps.filter(function (c) { return c.vista === v.id; }).length; return '<a class="pc" href="#/componentes?v=' + esc(v.id) + '"><div class="pc-img">' + (p ? '<img src="' + esc(M.fotoSrc(p)) + '" alt="' + esc(v.t) + '" loading="lazy">' : I('image', 'xl')) + '</div><div class="pc-t"><span>' + esc(v.t) + '</span><span class="badge">' + n + ' puntos</span></div></a>'; }).join('') + '</div>' : '') +
      '<div class="section-title"><h2>Contenido del manual</h2><span class="line"></span><a class="btn sm" href="#/indice">Índice completo ' + I('chevR', 'sm') + '</a></div>' + partesHTML() + '</div>';
    M.$('#heroSearch', main).addEventListener('click', function () { M.openSearch(); });
  });
  function partesHTML() {
    var leidos = M.store.get('leidos', {});
    return '<div class="parts-grid">' + M.partes.map(function (p) {
      return '<div class="part-card"><h3>Parte ' + p.id + ' · ' + esc(p.t) + '</h3><ul>' + p.caps.map(function (id) { var c = M.capById[id]; if (!c) return ''; return '<li><a href="#/cap/' + id + '"><span class="n">' + c.n + '</span><span>' + esc(c.t) + '</span>' + (leidos[id] ? '<span class="ok" title="Leído">' + I('check', 'sm') + '</span>' : '') + '</a></li>'; }).join('') + '</ul></div>';
    }).join('') + '</div>';
  }

  /* ---------- Índice completo ---------- */
  M.route(/^\/indice$/, function (main) {
    var nPasos = 0; M.caps.forEach(function (c) { c.secs.forEach(function (s) { (s.b || []).forEach(function (b) { if (b[0] === 'pasos') nPasos++; }); }); });
    main.innerHTML = '<div class="page">' + M.crumbs([['Índice completo']]) + '<div class="page-head"><div class="kicker">' + I('list', 'sm') + ' Índice</div><h1>Índice completo del manual</h1><p class="lead">' + M.caps.length + ' capítulos en ' + M.partes.length + ' partes, ' + M.caps.reduce(function (a, c) { return a + c.secs.length; }, 0) + ' secciones, ' + nPasos + ' procedimientos dentro de los capítulos y ' + M.guias.length + ' guías interactivas.</p>' +
      '<div class="head-actions"><button class="btn" data-print>' + I('print', 'sm') + ' Imprimir índice</button><a class="btn" href="#/referencias">' + I('link', 'sm') + ' Referencias</a></div></div>' +
      M.partes.map(function (p) {
        return '<div class="idx-part"><h2>Parte ' + p.id + ' · ' + esc(p.t) + '</h2>' + p.caps.map(function (id) {
          var c = M.capById[id]; if (!c) return '';
          return '<div class="idx-cap"><a href="#/cap/' + id + '"><span class="n">' + c.n + '</span>' + esc(c.t) + '</a><ol>' + c.secs.map(function (s, i) { return '<li><a href="#/cap/' + id + '/' + s.id + '">' + c.n + '.' + (i + 1) + ' ' + esc(s.t) + '</a></li>'; }).join('') + '</ol></div>';
        }).join('') + '</div>';
      }).join('') +
      '<div class="idx-part"><h2>Módulos interactivos</h2><div class="idx-cap"><ol>' + [['#/componentes', 'Visor de componentes'], ['#/materiales', 'Comparador de materiales'], ['#/defectos', 'Galería de defectos'], ['#/diagnostico', 'Diagnóstico interactivo'], ['#/comandos', 'Biblioteca de comandos'], ['#/guias', 'Guías paso a paso'], ['#/videos', 'Videoteca'], ['#/calendario', 'Calendario de mantenimiento'], ['#/bitacora', 'Bitácora'], ['#/checklists', 'Listas de verificación'], ['#/herramientas-galeria', 'Herramientas y repuestos'], ['#/asistente', 'Asistente'], ['#/fotos', 'Fotografías'], ['#/verificar', 'Datos por verificar'], ['#/referencias', 'Referencias'], ['#/marcadores', 'Marcadores'], ['#/historial', 'Historial de lectura'], ['#/acerca', 'Acerca del manual']].map(function (x) { return '<li><a href="' + x[0] + '">' + x[1] + '</a></li>'; }).join('') + '</ol></div></div></div>';
  });

  /* ---------- Capítulo ---------- */
  M.route(/^\/cap\/([\w-]+)(?:\/([\w-]+))?$/, function (main, m) {
    var c = M.capById[m[1]];
    if (!c) { main.innerHTML = '<div class="page"><div class="empty-state">' + I('help', 'xl') + '<h2>Capítulo no encontrado</h2><p><a href="#/indice">Ver índice</a></p></div></div>'; return; }
    var parte = M.parteDe(c.id), idx = M.caps.indexOf(c), prev = M.caps[idx - 1], next = M.caps[idx + 1];
    var guias = M.guias.filter(function (g) { return g.cap === c.id; });
    var vids = M.videos.filter(function (v) { return (v.caps || []).indexOf(c.id) >= 0; });
    var href = '#/cap/' + c.id;
    var cover = c.portada && M.foto(c.portada);
    var autTxt = { OPERADOR: 'Operador', TECNICO: 'Técnico autorizado', MIXTO: 'Operador y técnico' };
    main.innerHTML = '<article class="page">' + M.crumbs([[parte ? 'Parte ' + parte.id + ' · ' + parte.t : 'Capítulos', '#/indice'], ['Cap. ' + c.n + ' · ' + c.t]]) +
      '<header class="chap-hero' + (cover ? '' : ' nocover') + '"><div><div class="chap-num">CAPÍTULO ' + c.n + (parte ? ' · PARTE ' + parte.id : '') + '</div><h1>' + esc(c.t) + '</h1><p class="lead" style="margin:0">' + M.md(c.resumen) + '</p>' +
      '<div class="meta-row">' + (c.aut ? '<span class="aut-chip ' + c.aut + '">' + (autTxt[c.aut] || c.aut) + '</span>' : '') + '<span class="badge">' + c.secs.length + ' secciones</span>' + (guias.length ? '<span class="badge blue">' + guias.length + ' guías</span>' : '') + (vids.length ? '<span class="badge">' + vids.length + ' videos</span>' : '') + '</div>' +
      '<div class="head-actions">' + M.bmBtn(href, 'Cap. ' + c.n + ' · ' + c.t) + '<button class="btn sm" data-speak-sel="#capBody">' + I('speaker', 'sm') + ' Escuchar</button><button class="btn sm" data-print>' + I('print', 'sm') + ' Imprimir</button><button class="btn sm" id="markRead">' + I('check', 'sm') + ' Marcar como leído</button></div></div>' +
      (cover ? '<div class="cover"><img src="' + esc(M.fotoSrc(cover)) + '" alt="' + esc(cover.t) + '" data-k="' + esc(cover.k) + '"></div>' : '') + '</header>' +
      '<nav class="toc-inline" aria-label="Secciones del capítulo"><h2>En este capítulo</h2><ol>' + c.secs.map(function (s, i) { return '<li><a href="#/cap/' + c.id + '/' + s.id + '"><span class="n">' + c.n + '.' + (i + 1) + '</span><span>' + esc(s.t) + '</span></a></li>'; }).join('') + '</ol></nav>' +
      '<div id="capBody">' + c.secs.map(function (s, i) {
        var sh = '#/cap/' + c.id + '/' + s.id;
        return '<section class="sec" id="s-' + esc(s.id) + '" aria-labelledby="h-' + esc(s.id) + '"><h2 id="h-' + esc(s.id) + '"><span class="n">' + c.n + '.' + (i + 1) + '</span><span class="t">' + esc(s.t) + '</span>' + (s.aut && s.aut !== c.aut ? '<span class="aut-chip ' + s.aut + '">' + (autTxt[s.aut] || s.aut) + '</span>' : '') +
          '<span class="sec-tools no-print"><button class="icon-btn" data-speak-sel="#s-' + esc(s.id) + '" title="Escuchar esta sección" aria-label="Escuchar esta sección">' + I('speaker', 'sm') + '</button><button class="icon-btn" data-bm="' + esc(sh) + '" data-bmt="' + esc(M.secTitle(c.id, s.id)) + '" title="Marcar esta sección" aria-label="Marcar esta sección">' + I(M.isBookmarked(sh) ? 'bookmarkFill' : 'bookmark', 'sm') + '</button><button class="icon-btn" data-link="' + esc(sh) + '" title="Copiar enlace directo" aria-label="Copiar enlace directo">' + I('link', 'sm') + '</button></span></h2>' +
          (s.b || []).map(function (b) { return M.bloque(b, { cap: c, sec: s }); }).join('') + '</section>';
      }).join('') + '</div>' +
      (guias.length ? '<section class="sec"><h2><span class="t">Guías paso a paso de este capítulo</span></h2>' + guias.map(function (g) { return M.guiaCard(g.id); }).join('') + '</section>' : '') +
      (vids.length ? '<section class="sec"><h2><span class="t">Videos relacionados</span></h2>' + vids.slice(0, 8).map(function (v) { return M.videoCard(v.id); }).join('') + (vids.length > 8 ? '<p><a href="#/videos?cap=' + c.id + '">Ver los ' + vids.length + ' videos</a></p>' : '') + '</section>' : '') +
      ((c.fuentes || []).length ? '<section class="sec" id="s-fuentes"><h2><span class="t">Fuentes de este capítulo</span></h2><ul class="ref-list">' + c.fuentes.map(function (f) {
        return '<li><div class="rt">' + esc(f.t) + '</div><div class="rm"><span>' + esc(f.a || '') + '</span>' + (f.v ? '<span>Versión: ' + esc(f.v) + '</span>' : '') + '<span>Consultado: ' + M.fmtFecha(f.fecha || M.fecha) + '</span></div><a class="ru" href="' + esc(f.u) + '" target="_blank" rel="noopener noreferrer">' + esc(f.u) + '</a></li>';
      }).join('') + '</ul></section>' : '') +
      '<nav class="prevnext" aria-label="Capítulo anterior y siguiente">' + (prev ? '<a href="#/cap/' + prev.id + '"><small>' + I('chevL', 'sm') + ' Anterior</small><b>' + prev.n + '. ' + esc(prev.t) + '</b></a>' : '<span></span>') +
      (next ? '<a class="next" href="#/cap/' + next.id + '"><small>Siguiente ' + I('chevR', 'sm') + '</small><b>' + next.n + '. ' + esc(next.t) + '</b></a>' : '') + '</nav></article>';
    M.$('#markRead', main).addEventListener('click', function () { M.markRead(c.id); M.toast('Capítulo marcado como leído'); });
    main.addEventListener('click', function (e) { var l = e.target.closest('[data-link]'); if (l) { e.preventDefault(); M.copy(location.href.split('#')[0] + l.dataset.link, l); } });
  });

  /* ---------- Guías paso a paso ---------- */
  var NIVEL = { 'Básico': 1, 'Intermedio': 2, 'Avanzado': 3 };
  M.route(/^\/guias$/, function (main) {
    var hechas = M.store.get('guiasHechas', {});
    var p = M.params(), f = { q: p.q || '', aut: p.aut || '', nivel: '' };
    main.innerHTML = '<div class="page wide">' + M.crumbs([['Guías paso a paso']]) + '<div class="page-head"><div class="kicker">' + I('graduation', 'sm') + ' Procedimientos interactivos</div><h1>Guías paso a paso</h1><p class="lead">' + M.guias.length + ' procedimientos basados en la documentación oficial de Modix para la V4 y de Duet3D. Cada guía muestra objetivo, autorización, herramientas, advertencias, condiciones iniciales, un paso por pantalla con su imagen, lectura por voz y una lista de comprobación final.</p></div>' +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="gq" type="search" placeholder="Filtrar guías" value="' + esc(f.q) + '" aria-label="Filtrar guías"></div>' +
      '<div class="chips" id="gaut" style="margin:0"><button class="chip active" data-v="">Todas</button><button class="chip" data-v="OPERADOR">Operador</button><button class="chip" data-v="TECNICO">Técnico autorizado</button></div>' +
      '<div class="chips" id="gniv" style="margin:0"><button class="chip active" data-v="">Toda dificultad</button><button class="chip" data-v="Básico">Básico</button><button class="chip" data-v="Intermedio">Intermedio</button><button class="chip" data-v="Avanzado">Avanzado</button></div></div><div class="guide-grid" id="glist"></div></div>';
    function draw() {
      var q = M.norm(f.q);
      var list = M.guias.filter(function (g) { return (!f.aut || g.aut === f.aut) && (!f.nivel || g.nivel === f.nivel) && (!q || M.norm(g.t + ' ' + (g.obj || '') + ' ' + (g.pasos || []).map(function (s) { return s.t; }).join(' ')).indexOf(q) >= 0); });
      M.$('#glist', main).innerHTML = list.length ? list.map(function (g) {
        var cov = M.foto(g.portada || ((g.pasos || []).find(function (s) { return s.img; }) || {}).img), cap = M.capById[g.cap];
        return '<a class="guide-card" href="#/guia/' + esc(g.id) + '"><div class="gc-img">' + (cov ? '<img src="' + esc(M.fotoSrc(cov)) + '" alt="" loading="lazy">' : '') + '<span class="aut aut-chip ' + g.aut + '">' + (g.aut === 'TECNICO' ? 'Técnico' : 'Operador') + '</span>' + (hechas[g.id] ? '<span class="done">Completada</span>' : '') + '</div>' +
          '<div class="gc-b"><b>' + esc(g.t) + '</b><span>' + esc(g.obj || '') + '</span><div class="gc-meta"><span>' + I('list', 'sm') + ' ' + (g.pasos || []).length + ' pasos</span><span>' + I('gauge', 'sm') + ' ' + esc(g.nivel || '') + '</span>' + ((g.tiempo && !/^no indicad/i.test(g.tiempo)) ? '<span>' + I('clock', 'sm') + ' ' + esc(g.tiempo) + '</span>' : '') + '' + (cap ? '<span>' + I('book', 'sm') + ' Cap. ' + cap.n + '</span>' : '') + '</div></div></a>';
      }).join('') : '<div class="empty-state">' + I('search') + '<p>Ninguna guía coincide con el filtro.</p></div>';
    }
    M.$('#gq', main).addEventListener('input', function (e) { f.q = e.target.value; draw(); });
    [['#gaut', 'aut'], ['#gniv', 'nivel']].forEach(function (x) {
      M.$(x[0], main).addEventListener('click', function (e) { var b = e.target.closest('.chip'); if (!b) return; f[x[1]] = b.dataset.v; M.$$('.chip', M.$(x[0], main)).forEach(function (c) { c.classList.toggle('active', c === b); }); draw(); });
    });
    if (f.aut) { var b = M.$('#gaut [data-v="' + f.aut + '"]', main); if (b) b.click(); } else draw();
  });

  M.route(/^\/guia\/([\w-]+)$/, function (main, m) {
    var g = M.guiaById[m[1]];
    if (!g) { main.innerHTML = '<div class="page"><div class="empty-state">' + I('help', 'xl') + '<h2>Guía no encontrada</h2><p><a href="#/guias">Ver todas las guías</a></p></div></div>'; return; }
    var pasos = g.pasos || [], N = pasos.length, cap = M.capById[g.cap];
    var vistos = {}, i = Math.max(0, Math.min(N, +(M.params().paso || 1) - 1));
    var cov = M.foto(g.portada || ((pasos.find(function (s) { return s.img; }) || {}).img));
    var href = '#/guia/' + g.id;
    var lista = function (arr) { return (arr || []).length ? '<ul>' + arr.map(function (x) { return '<li>' + M.md(x) + '</li>'; }).join('') + '</ul>' : '<p class="muted small">No se requieren.</p>'; };
    main.innerHTML = '<div class="page wide">' + M.crumbs([['Guías paso a paso', '#/guias'], [g.t]]) +
      '<div class="guide-intro"><div><div class="page-head" style="margin-bottom:10px"><div class="kicker">' + I('graduation', 'sm') + ' Guía paso a paso · ' + (g.aut === 'TECNICO' ? 'técnico autorizado' : 'operador') + '</div><h1>' + esc(g.t) + '</h1><p class="lead">' + M.md(g.obj || '') + '</p>' +
      '<div class="head-actions">' + M.bmBtn(href, 'Guía: ' + g.t) + '<button class="btn sm" data-print>' + I('print', 'sm') + ' Imprimir procedimiento</button>' + (cap ? '<a class="btn sm" href="#/cap/' + cap.id + '">' + I('book', 'sm') + ' Cap. ' + cap.n + ' · ' + esc(cap.t) + '</a>' : '') + '</div></div>' +
      '<div class="facts"><div><small>Dificultad</small><b>' + esc(g.nivel || '—') + '</b></div><div><small>Autorización</small><b>' + (g.aut === 'TECNICO' ? 'Técnico autorizado' : 'Operador') + '</b></div>' + ((g.tiempo && !/^no indicad/i.test(g.tiempo)) ? '<div><small>Duración</small><b>' + esc(g.tiempo) + '</b></div>' : '') + '<div><small>Pasos</small><b>' + N + '</b></div></div>' +
      (g.av || []).map(function (a) { return callout(a[0], a[1]); }).join('') + '</div>' +
      '<div>' + (cov ? M.figura(cov.k, 'Portada de la guía') : '') + '<div class="card" style="padding:14px 16px"><h4>Herramientas y materiales</h4>' + lista(g.herr) + ((g.epp || []).length ? '<h4>Equipo de protección personal</h4>' + lista(g.epp) : '') + '<h4>Condiciones iniciales</h4>' + lista(g.cond) + '</div></div></div>' +
      '<div class="gp" id="gp" tabindex="-1"><div class="gp-head"><span class="gp-count" id="gpCount"></span><div class="progress"><span id="gpBar"></span></div><button class="icon-btn" id="gpSpeak" title="Leer el paso en voz alta" aria-label="Leer el paso en voz alta">' + I('speaker') + '</button></div>' +
      '<div class="gp-dots" id="gpDots"></div><div id="gpStage"></div><div class="gp-nav"><button class="btn" id="gpPrev">' + I('chevL', 'sm') + ' Anterior</button><span class="sp"></span><span class="small muted no-print">Teclas ← → · deslizar en el celular</span><button class="btn primary" id="gpNext">Siguiente ' + I('chevR', 'sm') + '</button></div></div>' +
      '<div class="g-print" style="display:none">' + pasos.map(function (p, k) { return '<div class="sec"><h3>Paso ' + (k + 1) + '. ' + M.md(p.t) + '</h3>' + (p.img ? M.figura(p.img, p.t) : '') + '<p>' + M.md(p.d || '') + '</p>' + (p.av ? callout(p.av[0], p.av[1]) : '') + '</div>'; }).join('') + '</div>' +
      ((g.rel || []).length ? '<div class="section-title"><h2>Procedimientos relacionados</h2><span class="line"></span></div>' + g.rel.map(M.guiaCard).join('') : '') +
      ((g.fuente || []).length ? '<div class="section-title"><h2>Fuente oficial</h2><span class="line"></span></div><ul class="ref-list card">' + g.fuente.map(function (f) { return '<li><div class="rt">' + esc(f.t) + '</div><a class="ru" href="' + esc(f.u) + '" target="_blank" rel="noopener noreferrer">' + esc(f.u) + '</a></li>'; }).join('') + '</ul>' : '') + '</div>';
    var stage = M.$('#gpStage', main);
    function draw() {
      vistos[i] = true;
      var fin = i >= N;
      M.$('#gpCount', main).textContent = fin ? 'Comprobación final' : 'Paso ' + (i + 1) + ' de ' + N;
      M.$('#gpBar', main).style.width = ((fin ? N : i + 1) * 100 / (N + 1)) + '%';
      M.$('#gpDots', main).innerHTML = pasos.map(function (p, k) { return '<button class="' + (k === i ? 'cur' : vistos[k] ? 'seen' : '') + '" data-go="' + k + '" aria-label="Ir al paso ' + (k + 1) + '"' + (k === i ? ' aria-current="step"' : '') + '>' + (k + 1) + '</button>'; }).join('') + '<button class="final ' + (fin ? 'cur' : '') + '" data-go="' + N + '">' + I('check', 'sm') + '</button>';
      if (fin) {
        var hecha = M.store.get('guiasHechas', {})[g.id];
        stage.innerHTML = '<div style="padding:22px 24px"><h2>' + I('checkSq') + ' Comprobación final</h2><p>Verifique cada punto antes de dar por terminado el procedimiento. Lo marcado se guarda en este navegador.</p>' +
          M.checklistHTML('guia.' + g.id, g.check || ['Procedimiento completado según los pasos.'], 'Comprobación final') +
          '<div class="btn-row"><button class="btn primary" id="gDone">' + I('check', 'sm') + (hecha ? ' Completada el ' + M.fmtFecha(hecha) : ' Marcar guía como completada') + '</button><a class="btn" href="#/bitacora?guia=' + esc(g.id) + '">' + I('clipboard', 'sm') + ' Registrar en la bitácora</a><button class="btn" id="gRestart">' + I('refresh', 'sm') + ' Volver al paso 1</button></div></div>';
        M.$('#gDone', main).addEventListener('click', function () { var h = M.store.get('guiasHechas', {}); h[g.id] = M.today(); M.store.set('guiasHechas', h); M.toast('Guía marcada como completada'); draw(); });
        M.$('#gRestart', main).addEventListener('click', function () { i = 0; draw(); });
      } else {
        var p = pasos[i], ph = p.img && M.foto(p.img);
        stage.innerHTML = '<div class="gp-stage' + (ph ? '' : ' solo-txt') + '">' + (ph ? '<div class="gp-img"><img src="' + esc(M.fotoSrc(ph)) + '" alt="' + esc(M.plain(p.t)) + '" data-k="' + esc(ph.k) + '"></div>' : '') +
          '<div class="gp-txt" id="gpTxt"><span class="st-n">Paso ' + (i + 1) + '</span><h2>' + M.md(p.t) + '</h2><div class="gp-d">' + M.md(p.d || '') + '</div>' + (p.cmd ? M.cmdCard(p.cmd) : '') + (p.av ? callout(p.av[0], p.av[1]) : '') +
          (ph ? '<p class="small muted">' + esc(ph.c) + ' · ' + esc(M.creditoCorto(ph)) + ' · clic en la imagen para ampliarla</p>' : '') + '</div></div>';
      }
      M.$('#gpPrev', main).disabled = i === 0; M.$('#gpNext', main).disabled = fin;
      M.$('#gpNext', main).innerHTML = i === N - 1 ? 'Comprobación final ' + I('chevR', 'sm') : 'Siguiente ' + I('chevR', 'sm');
      M.setHash(href + (i ? '?paso=' + (i + 1) : ''));
      M.stopSpeak();
    }
    var go = function (k) { i = Math.max(0, Math.min(N, k)); draw(); };
    M.$('#gpPrev', main).addEventListener('click', function () { go(i - 1); });
    M.$('#gpNext', main).addEventListener('click', function () { go(i + 1); });
    M.$('#gpDots', main).addEventListener('click', function (e) { var b = e.target.closest('[data-go]'); if (b) go(+b.dataset.go); });
    M.$('#gpSpeak', main).addEventListener('click', function (e) { var t = M.$('#gpTxt', main); M.speak(t ? t.innerText : 'Comprobación final. ' + (g.check || []).join('. '), e.currentTarget); });
    var gp = M.$('#gp', main);
    gp.addEventListener('keydown', function (e) { if (/INPUT|TEXTAREA/.test(e.target.tagName)) return; if (e.key === 'ArrowRight') { go(i + 1); e.preventDefault(); } else if (e.key === 'ArrowLeft') { go(i - 1); e.preventDefault(); } });
    document.addEventListener('keydown', function onK(e) { if (!document.body.contains(gp)) { document.removeEventListener('keydown', onK); return; } if (M.$('.modal-backdrop') || M.$('.lightbox') || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return; if (e.key === 'ArrowRight') go(i + 1); else if (e.key === 'ArrowLeft') go(i - 1); });
    var x0 = null;
    stage.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    stage.addEventListener('touchend', function (e) { if (x0 == null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 60) go(i + (dx < 0 ? 1 : -1)); x0 = null; });
    window.addEventListener('beforeprint', function bp() { if (!document.body.contains(gp)) { window.removeEventListener('beforeprint', bp); return; } M.$('.g-print', main).style.display = 'block'; gp.style.display = 'none'; });
    window.addEventListener('afterprint', function ap() { if (!document.body.contains(gp)) { window.removeEventListener('afterprint', ap); return; } M.$('.g-print', main).style.display = 'none'; gp.style.display = ''; });
    draw();
  });

  /* ---------- Videoteca ---------- */
  M.route(/^\/videos$/, function (main) {
    var p = M.params(), f = { q: '', cat: '', lang: '', cap: p.cap || '' };
    var cats = []; M.videos.forEach(function (v) { if (v.cat && cats.indexOf(v.cat) < 0) cats.push(v.cat); });
    main.innerHTML = '<div class="page wide">' + M.crumbs([['Videos']]) + '<div class="page-head"><div class="kicker">' + I('video', 'sm') + ' Videoteca</div><h1>Videos de referencia</h1><p class="lead">' + M.videos.length + ' videos verificados (identificadores comprobados en las páginas oficiales de Modix o en los canales de origen). Se reproducen desde YouTube solo cuando usted lo solicita; cada uno tiene su código QR para abrirlo en el teléfono.</p>' +
      '<div class="head-actions"><a class="btn sm" href="documentos/Tarjetas_QR_Videos.html" target="_blank" rel="noopener">' + I('qr', 'sm') + ' Tarjetas QR imprimibles</a></div></div>' +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="vq" type="search" placeholder="Buscar videos (título, tema, canal)" aria-label="Buscar videos"></div><select class="input" id="vlang" style="max-width:180px" aria-label="Idioma"><option value="">Todos los idiomas</option><option value="es">Español</option><option value="en">Inglés</option></select>' +
      (f.cap && M.capById[f.cap] ? '<span class="badge blue">Capítulo ' + M.capById[f.cap].n + ' <a href="#/videos" aria-label="Quitar filtro de capítulo">' + I('x', 'sm') + '</a></span>' : '') + '</div>' +
      '<div class="chips" id="vcats"><button class="chip active" data-v="">Todas <span class="n">' + M.videos.length + '</span></button>' + cats.map(function (c) { return '<button class="chip" data-v="' + esc(c) + '">' + esc(c) + ' <span class="n">' + M.videos.filter(function (v) { return v.cat === c; }).length + '</span></button>'; }).join('') + '</div><div class="video-grid" id="vlist"></div></div>';
    function draw() {
      var q = M.norm(f.q);
      var list = M.videos.filter(function (v) { return (!f.cat || v.cat === f.cat) && (!f.lang || v.lang === f.lang) && (!f.cap || (v.caps || []).indexOf(f.cap) >= 0) && (!q || M.norm(v.t + ' ' + v.orig + ' ' + v.canal + ' ' + v.cat + ' ' + (v.desc || '')).indexOf(q) >= 0); });
      M.$('#vlist', main).innerHTML = list.length ? list.map(function (v) {
        var url = 'https://www.youtube.com/watch?v=' + v.id;
        return '<div class="vcard"><button class="v-thumb" data-video="' + esc(v.id) + '" aria-label="Ver ' + esc(v.t) + '"><img src="' + esc(M.videoThumb(v)) + '" alt="" loading="lazy"><span class="pl">' + I('play') + '</span><span class="dur">' + esc(v.dur || '') + '</span><span class="lang">' + esc(v.lang || '') + '</span></button>' +
          '<div class="v-b"><b>' + esc(v.t) + '</b><span class="orig">' + esc(v.orig || '') + '</span><span class="small muted">' + esc(v.canal || '') + ' · ' + esc(v.cat || '') + (v.oficial ? ' · <span class="badge red">Modix</span>' : '') + '</span>' + (v.desc ? '<p>' + M.md(v.desc) + '</p>' : '') + '</div>' +
          '<div class="v-f"><button class="btn sm" data-video="' + esc(v.id) + '">' + I('play', 'sm') + ' Ver</button><button class="btn sm" data-qr="' + esc(url) + '" data-qrt="' + esc(v.t) + '">' + I('qr', 'sm') + ' QR</button><span class="sp"></span><a class="btn sm ghost" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer" title="Abrir en YouTube">' + I('external', 'sm') + '</a></div></div>';
      }).join('') : '<div class="empty-state">' + I('search') + '<p>Ningún video coincide con el filtro.</p></div>';
    }
    M.$('#vq', main).addEventListener('input', function (e) { f.q = e.target.value; draw(); });
    M.$('#vlang', main).addEventListener('change', function (e) { f.lang = e.target.value; draw(); });
    M.$('#vcats', main).addEventListener('click', function (e) { var b = e.target.closest('.chip'); if (!b) return; f.cat = b.dataset.v; M.$$('.chip', M.$('#vcats', main)).forEach(function (c) { c.classList.toggle('active', c === b); }); draw(); });
    draw();
    if (p.v && M.videoById[p.v]) setTimeout(function () { M.videoModal(p.v); }, 50);
  });

  /* ---------- Fotografías ---------- */
  M.route(/^\/fotos$/, function (main) {
    var fotos = M.fotos || [];
    var carpetas = []; fotos.forEach(function (p) { if (carpetas.indexOf(p.d) < 0) carpetas.push(p.d); }); carpetas.sort();
    var f = { q: '', d: '' };
    main.innerHTML = '<div class="page wide">' + M.crumbs([['Fotografías']]) + '<div class="page-head"><div class="kicker">' + I('camera', 'sm') + ' Material gráfico</div><h1>Fotografías e imágenes</h1><p class="lead">' + fotos.length + ' imágenes oficiales de Modix (área de clientes y sitio público) organizadas por código. Cada imagen tiene su ficha con fuente, URL de origen, fecha de consulta, derechos y usos.</p>' +
      '</div>' +
      M.callout('info', 'Imágenes © Modix Modular Technologies, usadas con fines internos de capacitación. Antes de publicar el manual fuera de la red institucional (por ejemplo, en un repositorio público), confirme con Modix el permiso de redistribución del material del área de clientes.') +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="fq" type="search" placeholder="Buscar por código o descripción" aria-label="Buscar imágenes"></div><select class="input" id="fd" style="max-width:280px" aria-label="Carpeta"><option value="">Todas las carpetas</option>' + carpetas.map(function (d) { return '<option value="' + esc(d) + '">' + esc(d.split('/').pop()) + '</option>'; }).join('') + '</select></div>' +
      '<div class="photo-grid" id="flist" data-gallery></div></div>';
    function draw() {
      var q = M.norm(f.q);
      var list = fotos.filter(function (p) { return (!f.d || p.d === f.d) && (!q || M.norm(p.c + ' ' + p.t + ' ' + p.k).indexOf(q) >= 0); });
      M.$('#flist', main).innerHTML = list.map(function (p) { return '<div class="ptile"><div class="pt-img"><img src="' + esc(M.fotoSrc(p)) + '" alt="' + esc(p.t) + '" data-k="' + esc(p.k) + '" loading="lazy"></div><div class="pt-b"><b>' + esc(p.c) + '</b><span>' + esc(p.t) + '</span><button class="btn sm ghost" data-photo="' + esc(p.c) + '">' + I('info', 'sm') + ' Ficha</button></div></div>'; }).join('') || '<div class="empty-state">Sin resultados.</div>';
    }
    M.$('#fq', main).addEventListener('input', function (e) { f.q = e.target.value; draw(); });
    M.$('#fd', main).addEventListener('change', function (e) { f.d = e.target.value; draw(); });
    draw();
  });

  /* ---------- Referencias ---------- */
  M.referencias = function () {
    var by = {};
    var addRef = function (f, capId) {
      if (!f || !f.u) return; var k = f.u.replace(/#.*$/, '').replace(/\/$/, '');
      if (!by[k]) by[k] = { t: f.t, a: f.a || '', u: f.u, v: f.v || '', cat: f.cat || 'Otras', caps: [], fecha: f.fecha || M.fecha };
      if (capId && by[k].caps.indexOf(capId) < 0) by[k].caps.push(capId);
    };
    M.caps.forEach(function (c) { (c.fuentes || []).forEach(function (f) { addRef(f, c.id); }); });
    M.guias.forEach(function (g) { (g.fuente || []).forEach(function (f) { addRef({ t: f.t, a: f.a || 'Modix Modular Technologies', u: f.u, cat: f.cat || (/duet3d/.test(f.u) ? 'Duet' : 'Modix') }, g.cap); }); });
    M.gcodes.forEach(function (g) { if (g.u) addRef({ t: 'Referencia G-code de RepRapFirmware: ' + g.c, a: 'Duet3D', u: g.u.replace(/#.*$/, ''), cat: 'RepRapFirmware', v: 'RepRapFirmware 3.x' }, 'gcode'); });
    M.videos.forEach(function (v) { addRef({ t: v.orig || v.t, a: v.canal, u: 'https://www.youtube.com/watch?v=' + v.id, cat: 'Videos' }, (v.caps || [])[0]); });
    var pags = {}; (M.fotos || []).forEach(function (p) { if (p.pag && !pags[p.pag]) { pags[p.pag] = 1; addRef({ t: 'Imágenes de la página ' + p.pag.replace(/^https?:\/\/[^/]+\//, '').replace(/\/$/, ''), a: 'Modix Modular Technologies', u: p.pag, cat: 'Fotografías' }); } });
    return Object.keys(by).map(function (k) { return by[k]; });
  };
  M.route(/^\/referencias$/, function (main) {
    var refs = M.referencias(), ORDEN = ['Modix', 'Ensamblaje', 'IDEX', 'Duet', 'RepRapFirmware', 'BLTouch', 'Mecánica', 'Laminadores', 'Filamentos', 'Mantenimiento', 'Videos', 'Fotografías', 'Otras'];
    var cats = {}; refs.forEach(function (r) { var c = ORDEN.indexOf(r.cat) >= 0 ? r.cat : 'Otras'; (cats[c] = cats[c] || []).push(r); });
    var TIT = { Modix: 'Documentación oficial Modix', Ensamblaje: 'Guía de ensamblaje BIG-Meter V4', IDEX: 'Sistema IDEX', Duet: 'Controlador Duet', RepRapFirmware: 'RepRapFirmware', BLTouch: 'BLTouch', 'Mecánica': 'Componentes mecánicos', Laminadores: 'Laminadores', Filamentos: 'Filamentos', Mantenimiento: 'Mantenimiento', Videos: 'Videos', 'Fotografías': 'Fotografías', Otras: 'Otras fuentes' };
    main.innerHTML = '<div class="page">' + M.crumbs([['Referencias']]) + '<div class="page-head"><div class="kicker">' + I('link', 'sm') + ' Fuentes</div><h1>Referencias y fuentes</h1><p class="lead">' + refs.length + ' fuentes organizadas por categoría, con fabricante o autor, URL exacta, fecha de consulta y capítulos relacionados. Las fotografías y los procedimientos tienen además su propia referencia en su ficha o al pie de cada capítulo y guía.</p>' +
      '<div class="head-actions"><button class="btn sm" id="refCsv">' + I('download', 'sm') + ' Exportar CSV</button><button class="btn sm" data-print>' + I('print', 'sm') + ' Imprimir</button></div></div>' +
      M.callout('nota', 'Las páginas de support.modix3d.com pertenecen al área de clientes de Modix y pueden requerir inicio de sesión. Se consultaron con el acceso autorizado de la institución el ' + M.fmtFecha(M.fecha) + '.') +
      ORDEN.filter(function (c) { return cats[c]; }).map(function (c) {
        return '<section class="sec"><h2><span class="t">' + TIT[c] + '</span><span class="badge">' + cats[c].length + '</span></h2><ul class="ref-list">' + cats[c].map(function (r) {
          return '<li><div class="rt">' + esc(r.t) + '</div><div class="rm"><span>' + esc(r.a) + '</span>' + (r.v ? '<span>Versión: ' + esc(r.v) + '</span>' : '') + '<span>Consultado: ' + M.fmtFecha(r.fecha) + '</span>' + (r.caps.length ? '<span>Capítulos: ' + r.caps.map(function (id) { var cc = M.capById[id]; return cc ? '<a href="#/cap/' + id + '">' + cc.n + '</a>' : ''; }).join(', ') + '</span>' : '') + '</div><a class="ru" href="' + esc(r.u) + '" target="_blank" rel="noopener noreferrer">' + esc(r.u) + '</a></li>';
        }).join('') + '</ul></section>';
      }).join('') + '</div>';
    M.$('#refCsv', main).addEventListener('click', function () {
      M.download('Referencias_Modix_BigMeter_V4.csv', M.toCSV([['Categoría', 'Título', 'Fabricante o autor', 'URL', 'Fecha de consulta', 'Capítulos', 'Versión']].concat(refs.map(function (r) { return [r.cat, r.t, r.a, r.u, r.fecha, r.caps.map(function (id) { return M.capById[id] ? M.capById[id].n : id; }).join(' '), r.v]; }))), 'text/csv');
    });
  });

  /* ---------- Marcadores e historial ---------- */
  M.route(/^\/marcadores$/, function (main) {
    function draw() {
      var b = M.store.get('marcadores', []);
      main.innerHTML = '<div class="page">' + M.crumbs([['Marcadores']]) + '<div class="page-head"><div class="kicker">' + I('bookmark', 'sm') + ' Favoritos</div><h1>Marcadores</h1><p class="lead">Capítulos, secciones, guías y comandos guardados con el botón «Marcar». Se conservan en este navegador.</p></div>' +
        (b.length ? '<ul class="list-rows">' + b.map(function (x, i) { return '<li>' + I('bookmarkFill', 'sm') + '<a href="' + esc(x.h) + '">' + esc(x.t) + '</a><small>' + M.fmtFecha(x.fecha) + '</small><button class="icon-btn" data-del="' + i + '" aria-label="Quitar marcador">' + I('trash', 'sm') + '</button></li>'; }).join('') + '</ul>'
          : '<div class="empty-state card">' + I('bookmark', 'xl') + '<p>Aún no hay marcadores. Use el botón «Marcar» en un capítulo, una sección, una guía o un comando.</p></div>') + '</div>';
    }
    draw();
    main.addEventListener('click', function (e) { var d = e.target.closest('[data-del]'); if (!d) return; var b = M.store.get('marcadores', []); b.splice(+d.dataset.del, 1); M.store.set('marcadores', b); M.renderSidebar(); draw(); });
  });
  M.route(/^\/historial$/, function (main) {
    function draw() {
      var h = M.store.get('historial', []);
      main.innerHTML = '<div class="page">' + M.crumbs([['Historial de lectura']]) + '<div class="page-head"><div class="kicker">' + I('history', 'sm') + ' Historial</div><h1>Historial de lectura</h1><p class="lead">Últimas ' + h.length + ' páginas visitadas en este navegador.</p><div class="head-actions">' + (h.length ? '<button class="btn sm" id="hClear">' + I('trash', 'sm') + ' Borrar historial</button>' : '') + '</div></div>' +
        (h.length ? '<ul class="list-rows">' + h.map(function (x) { var d = new Date(x.ts); return '<li>' + I('history', 'sm') + '<a href="' + esc(x.h) + '">' + esc(x.t) + '</a><small>' + d.toLocaleDateString('es-PA') + ' ' + d.toLocaleTimeString('es-PA', { hour: '2-digit', minute: '2-digit' }) + '</small></li>'; }).join('') + '</ul>' : '<div class="empty-state card">' + I('history', 'xl') + '<p>Sin historial todavía.</p></div>') + '</div>';
      var c = M.$('#hClear', main); if (c) c.addEventListener('click', function () { M.confirmar('¿Borrar el historial de lectura de este navegador?', function () { M.store.set('historial', []); draw(); }, 'Borrar'); });
    }
    draw();
  });

  /* ---------- Acerca del manual ---------- */
  M.route(/^\/acerca$/, function (main) {
    main.innerHTML = '<div class="page">' + M.crumbs([['Acerca del manual']]) + '<div class="page-head"><div class="kicker">' + I('info', 'sm') + ' Acerca de</div><h1>Acerca de este manual</h1></div>' +
      '<section class="sec"><h2><span class="t">Identificación</span></h2><dl class="dl"><dt>Documento</dt><dd>Manual interactivo de operación y mantenimiento Modix BIG-Meter V4 (IDEX, Duet 2 WiFi)</dd><dt>Versión</dt><dd>' + M.version + ' · ' + M.fmtFecha(M.fecha) + '</dd><dt>Elaborado para</dt><dd>División de Ingeniería, Autoridad del Canal de Panamá</dd><dt>Carácter</dt><dd>Material de consulta interna. No es una publicación aprobada oficialmente por la ACP ni por Modix.</dd><dt>Contenido</dt><dd>' + M.caps.length + ' capítulos · ' + M.guias.length + ' guías · ' + M.diags.length + ' diagnósticos · ' + M.gcodes.length + ' comandos · ' + M.videos.length + ' videos · ' + (M.fotos || []).length + ' imágenes</dd></dl></section>' +
      '<section class="sec"><h2><span class="t">Leyenda de etiquetas</span></h2><div class="legend-tags">' + Object.keys(M.TAGS).map(function (k) { return '<span>' + M.tag(k) + ' ' + esc(M.TAGS[k][1]) + '</span>'; }).join('') + '</div>' +
      '<h3 class="sub">Colores de los avisos</h3>' + ['peligro', 'advertencia', 'precaucion', 'info', 'ok', 'opcional'].map(function (n) { return callout(n, { peligro: 'Riesgo de lesión grave o daño mayor. Rojo intenso con borde de franjas: no se confunde con el rojo de la marca Modix.', advertencia: 'Riesgo de lesión o de daño al equipo si no se sigue la indicación.', precaucion: 'Situación que requiere atención para evitar errores o desgaste.', info: 'Dato técnico o explicación de apoyo.', ok: 'Resultado correcto o condición verificada.', opcional: 'Accesorio u opción que puede no estar instalada.' }[n]); }).join('') + '</section>' +
      '<section class="sec"><h2><span class="t">Privacidad y seguridad</span></h2><ul><li>Funciona sin servidor y sin conexión; los videos de YouTube se cargan solo cuando el usuario los reproduce.</li><li>No se conecta a la impresora, no envía comandos, no activa calentadores ni motores, no cambia configuraciones.</li><li>No usa cookies, analíticas ni rastreadores; no recopila datos personales. El progreso, los marcadores, el calendario y la bitácora se guardan solo en el almacenamiento local de este navegador (claves con prefijo «mdx.»).</li><li>No contiene direcciones IP, nombres de red, contraseñas ni credenciales institucionales.</li><li>Los módulos DWC, malla de nivelación, modos IDEX y finales de carrera son simulaciones educativas identificadas como tales.</li></ul></section>' +
      '<section class="sec"><h2><span class="t">Datos locales</span></h2><p>Puede exportar o restaurar todos los datos guardados por este manual en este navegador (calendario, bitácora, listas, datos por verificar, marcadores).</p><div class="btn-row"><button class="btn" id="bkAll">' + I('download', 'sm') + ' Respaldo completo (JSON)</button><button class="btn" id="rsAll">' + I('upload', 'sm') + ' Restaurar respaldo</button></div></section></div>';
    M.$('#bkAll', main).addEventListener('click', M.backupAll);
    M.$('#rsAll', main).addEventListener('click', function () { M.restoreAll(null); });
  });
  /* Respaldo completo / parcial de los datos locales. */
  M.backupAll = function (prefijos) {
    var keys = M.store.keys().filter(function (k) { return !prefijos || !prefijos.length || prefijos.some(function (p) { return k.indexOf(p) === 0; }); });
    var data = { app: 'Manual Modix BIG-Meter V4', version: M.version, fecha: new Date().toISOString(), datos: {} };
    keys.forEach(function (k) { data.datos[k] = M.store.get(k); });
    M.download('Respaldo_Manual_Modix_' + M.today() + '.json', JSON.stringify(data, null, 2), 'application/json');
    M.toast('Respaldo descargado (' + keys.length + ' conjuntos de datos)');
  };
  M.restoreAll = function (prefijos, done) {
    M.readFile('.json,application/json', function (txt) {
      var d; try { d = JSON.parse(txt); } catch (e) { M.toast('El archivo no es un respaldo JSON válido'); return; }
      if (!d || d.app !== 'Manual Modix BIG-Meter V4' || !d.datos) { M.toast('El archivo no corresponde a un respaldo de este manual'); return; }
      var keys = Object.keys(d.datos).filter(function (k) { return !prefijos || !prefijos.length || prefijos.some(function (p) { return k.indexOf(p) === 0; }); });
      M.confirmar('Se restaurarán ' + keys.length + ' conjuntos de datos del respaldo del ' + M.fmtFecha(String(d.fecha).slice(0, 10)) + '. Los datos actuales de esos conjuntos se reemplazarán. ¿Continuar?', function () {
        keys.forEach(function (k) { M.store.set(k, d.datos[k]); }); M.toast('Respaldo restaurado'); if (done) done(); else M.render();
      }, 'Restaurar');
    });
  };
})();
