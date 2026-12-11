/* =====================================================================
   Manual interactivo Modix BIG-Meter V4 — módulos interactivos.
   Diagnóstico, comandos, componentes, materiales, defectos, herramientas,
   calendario de mantenimiento, bitácora, datos por verificar, listas,
   y simulaciones educativas (DWC, malla de nivelación, modos IDEX,
   finales de carrera). Ninguno se conecta a la impresora.
   ===================================================================== */
(function () {
  'use strict';
  var M = window.MDX, esc = M.esc, I = M.icon, $ = M.$, $$ = M.$$;
  M.mods = M.mods || {};
  var linkMod = function (href, icon, t, d) { return '<a class="linkcard" href="' + href + '"><span class="lc-ico" style="background:var(--brand)">' + I(icon) + '</span><span class="lc-txt"><small>Módulo interactivo</small><b>' + esc(t) + '</b><span>' + esc(d) + '</span></span>' + I('chevR') + '</a>'; };
  var notFound = function (main, t, back, txt) { main.innerHTML = '<div class="page"><div class="empty-state">' + I('help', 'xl') + '<h2>' + esc(t) + '</h2><p><a href="' + back + '">' + esc(txt) + '</a></p></div></div>'; };
  var head = function (crumbs, kicker, icon, h1, lead, actions) {
    return M.crumbs(crumbs) + '<div class="page-head"><div class="kicker">' + I(icon, 'sm') + ' ' + esc(kicker) + '</div><h1>' + esc(h1) + '</h1>' + (lead ? '<p class="lead">' + lead + '</p>' : '') + (actions ? '<div class="head-actions">' + actions + '</div>' : '') + '</div>';
  };

  /* =========================== Diagnóstico =========================== */
  var DCAT_ICON = { 'Energía y arranque': 'power', 'Red y comunicación': 'wifi', 'Temperatura': 'thermo', 'Extrusión': 'nozzle', 'Movimiento y ejes': 'move', 'Sensores y calibración': 'sensor', 'IDEX': 'idex', 'Errores del firmware': 'alert', 'Calidad': 'grid' };
  var dIcon = function (c) { var x = (M.diagCats || []).find(function (k) { return k.id === c; }); return (x && x.icon) || DCAT_ICON[c] || 'pulse'; };
  M.mods.diagnostico = function (el, o) {
    if (o && o.embed) { el.innerHTML = linkMod('#/diagnostico', 'pulse', 'Diagnóstico interactivo', M.diags.length + ' árboles de preguntas para encontrar la causa probable y el procedimiento seguro.'); return; }
  };
  M.route(/^\/diagnostico$/, function (main) {
    var cats = (M.diagCats || []).map(function (c) { return c.id; });
    M.diags.forEach(function (d) { if (cats.indexOf(d.cat) < 0) cats.push(d.cat); });
    main.innerHTML = '<div class="page wide">' + head([['Diagnóstico']], 'Diagnóstico interactivo', 'pulse', '¿Qué problema presenta la impresora?',
      'Elija el síntoma. El sistema le hará preguntas sencillas y le indicará las causas probables, las comprobaciones seguras y los procedimientos del manual. Ante una condición peligrosa, el diagnóstico se detiene y pide la intervención del personal autorizado.') +
      M.callout('peligro', 'Si hay humo, olor a quemado, chispas, cables dañados o calentamiento anormal: pulse el paro de emergencia, desconecte la alimentación si puede hacerlo con seguridad y avise al personal técnico. No continúe con el diagnóstico.', 'Antes de empezar') +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="dq" type="search" placeholder="Describa el síntoma: no calienta, no conecta, capas desplazadas…" aria-label="Buscar síntoma"></div></div><div class="diag-cats" id="dcats"></div></div>';
    function draw(q) {
      q = M.norm(q || '');
      var vars = q ? M.variantes(q) : [];
      M.$('#dcats', main).innerHTML = cats.map(function (c) {
        var list = M.diags.filter(function (d) { if (d.cat !== c) return false; if (!q) return true; var t = M.norm(d.t + ' ' + (d.sint || []).join(' ')); return t.indexOf(q) >= 0 || vars.some(function (v) { return v.length > 2 && t.indexOf(v) >= 0; }); });
        if (!list.length) return '';
        return '<div class="diag-cat"><h3>' + I(dIcon(c)) + esc(c) + '</h3>' + list.map(function (d) { return '<a href="#/diagnostico/' + esc(d.id) + '">' + I('chevR', 'sm') + '<span>' + esc(d.t) + '</span></a>'; }).join('') + '</div>';
      }).join('') || '<div class="empty-state">' + I('search') + '<p>No se encontró un árbol para ese síntoma. Pruebe con <a href="#/asistente?q=' + encodeURIComponent(q) + '">el asistente</a> o revise <a href="#/cap/resolucion">Resolución de problemas</a>.</p></div>';
    }
    M.$('#dq', main).addEventListener('input', function (e) { draw(e.target.value); });
    draw('');
  });
  M.route(/^\/diagnostico\/([\w-]+)$/, function (main, m) {
    var d = M.diagById[m[1]]; if (!d) return notFound(main, 'Diagnóstico no encontrado', '#/diagnostico', 'Ver todos los diagnósticos');
    var path = [], cur = d.ini;
    var FIN = { ok: ['ok', 'check', 'Resultado'], accion: ['accion', 'wrench', 'Acción recomendada'], stop: ['stop', 'alert', 'DETENGA EL TRABAJO'], tecnico: ['tecnico', 'user', 'Requiere técnico autorizado'] };
    main.innerHTML = '<div class="page wide">' + head([['Diagnóstico', '#/diagnostico'], [d.t]], 'Diagnóstico · ' + d.cat, dIcon(d.cat), d.t, (d.sint || []).length ? 'Síntomas: ' + esc(d.sint.join(' · ')) : '', M.bmBtn('#/diagnostico/' + d.id, 'Diagnóstico: ' + d.t) + '<button class="btn sm" data-print>' + I('print', 'sm') + ' Imprimir</button>') +
      '<div class="dg"><div class="dg-card" id="dgc" aria-live="polite"></div><aside class="card"><h4>Recorrido</h4><ol class="dg-path" id="dgp"></ol><div class="btn-row" style="margin-top:12px"><button class="btn sm" id="dgBack">' + I('arrowL', 'sm') + ' Atrás</button><button class="btn sm" id="dgReset">' + I('refresh', 'sm') + ' Reiniciar</button></div></aside></div></div>';
    function draw() {
      var n = d.nodos[cur], box = M.$('#dgc', main);
      if (!n) { box.innerHTML = '<p>Nodo no definido.</p>'; return; }
      if (n.fin) {
        var f = FIN[n.fin] || FIN.accion;
        box.innerHTML = '<div class="dg-end ' + f[0] + '"><h3>' + I(f[1]) + f[2] + '</h3><div>' + M.md(n.t) + '</div>' +
          ((n.cmd || []).length ? '<h4 style="margin-top:12px">Comandos de consulta útiles</h4>' + n.cmd.map(function (c) { return M.cmdCard(c); }).join('') : '') +
          ((n.links || []).length ? '<h4 style="margin-top:12px">Procedimientos del manual</h4><ul>' + n.links.map(function (h) { return '<li><a href="' + esc(h) + '">' + esc(M.hrefTitle(h)) + '</a></li>'; }).join('') + '</ul>' : '') + '</div>' +
          '<div class="btn-row" style="margin-top:14px"><button class="btn" id="dgAgain">' + I('refresh', 'sm') + ' Volver a empezar</button><a class="btn" href="#/bitacora?diag=' + esc(d.id) + '">' + I('clipboard', 'sm') + ' Registrar en la bitácora</a><a class="btn ghost" href="#/diagnostico">Otro problema</a></div>';
        M.$('#dgAgain', main).addEventListener('click', reset);
      } else {
        box.innerHTML = '<div class="small muted" style="margin-bottom:6px">Pregunta ' + (path.length + 1) + '</div><div class="dg-q">' + M.md(n.q) + '</div>' + (n.ayuda ? '<p class="small muted">' + M.md(n.ayuda) + '</p>' : '') +
          '<div class="dg-ops">' + n.op.map(function (o, i) { return '<button data-op="' + i + '"><span class="k">' + (i + 1) + '</span><span>' + M.md(o[0]) + '</span></button>'; }).join('') + '</div>';
      }
      M.$('#dgp', main).innerHTML = path.length ? path.map(function (p) { return '<li><b>' + esc(M.plain(d.nodos[p.n].q)) + '</b>' + esc(M.plain(p.a)) + '</li>'; }).join('') : '<li class="muted">Aún sin respuestas.</li>';
      M.$('#dgBack', main).disabled = !path.length;
    }
    function reset() { path = []; cur = d.ini; draw(); }
    main.addEventListener('click', function (e) {
      var b = e.target.closest('[data-op]'); if (!b) return;
      var o = d.nodos[cur].op[+b.dataset.op]; path.push({ n: cur, a: o[0] }); cur = o[1]; draw();
    });
    M.$('#dgBack', main).addEventListener('click', function () { var p = path.pop(); if (p) { cur = p.n; draw(); } });
    M.$('#dgReset', main).addEventListener('click', reset);
    document.addEventListener('keydown', function onK(e) {
      if (!document.body.contains(main)) { document.removeEventListener('keydown', onK); return; }
      if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName) || M.$('.modal-backdrop')) return;
      var k = +e.key; if (k >= 1 && k <= 9) { var b = M.$('[data-op="' + (k - 1) + '"]', main); if (b) b.click(); }
    });
    draw();
  });

  /* =========================== Biblioteca de comandos =========================== */
  var GC_CATS = ['Movimiento', 'Motores', 'Temperaturas', 'Calibración', 'Sensores', 'Red', 'Diagnóstico', 'Archivos', 'Macros', 'Emergencias'];
  var TIPO = { consulta: ['Consulta', 'Solo lee información; no cambia nada.', 'green'], modifica: ['Modifica configuración', 'Cambia parámetros o archivos.', 'orange'], movimiento: ['Provoca movimiento', 'Mueve ejes o motores.', 'amber'], calor: ['Activa calentadores', 'Enciende o cambia temperaturas.', 'danger'], emergencia: ['Emergencia', 'Detiene o reinicia el sistema.', 'danger'], red: ['Red', 'Cambia o consulta la conexión de red.', 'blue'], archivo: ['Archivos y macros', 'Ejecuta o maneja archivos.', 'purple'] };
  M.mods.comandos = function (el, o) {
    if (o && o.embed) {
      el.innerHTML = linkMod('#/comandos', 'terminal', 'Biblioteca de comandos G-code', M.gcodes.length + ' fichas verificadas con sintaxis, parámetros, nivel de riesgo, autorización y botón copiar.') +
        '<div class="chips">' + GC_CATS.map(function (c) { var n = M.gcodes.filter(function (g) { return g.cat === c; }).length; return n ? '<a class="chip" href="#/comandos?cat=' + encodeURIComponent(c) + '">' + c + ' <span class="n">' + n + '</span></a>' : ''; }).join('') + '</div>';
    }
  };
  function gcRoute(main, m) {
    var p = M.params(), f = { q: '', cat: p.cat || '', riesgo: '' };
    var sel = m && m[1] ? m[1].toUpperCase() : null;
    if (sel && !M.gcodeById[sel]) return notFound(main, 'Comando no encontrado', '#/comandos', 'Ver la biblioteca');
    main.innerHTML = '<div class="page wide">' + head(sel ? [['Comandos G-code', '#/comandos'], [sel]] : [['Comandos G-code']], 'Biblioteca de comandos · RepRapFirmware', 'terminal', 'Comandos G-code y RepRapFirmware',
      M.gcodes.length + ' comandos verificados con la referencia oficial de Duet3D para RepRapFirmware 3.x. Las fichas distinguen los comandos de consulta de los que modifican la configuración, mueven ejes o activan calentadores.') +
      M.callout('advertencia', 'Este manual **no envía comandos** a la impresora. El botón «Copiar» solo copia el texto. Ejecute un comando en la consola de Duet Web Control o de la pantalla únicamente si está autorizado y entiende su efecto; los de riesgo alto o crítico, solo el técnico autorizado.') +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="gq" type="search" placeholder="Buscar: M119, motores, WiFi, temperatura…" aria-label="Buscar comandos"></div><select class="input" id="grisk" style="max-width:200px" aria-label="Nivel de riesgo"><option value="">Todo riesgo</option><option value="bajo">Riesgo bajo</option><option value="medio">Riesgo medio</option><option value="alto">Riesgo alto</option><option value="critico">Riesgo crítico</option></select></div>' +
      '<div class="chips" id="gcats"><button class="chip' + (!f.cat ? ' active' : '') + '" data-v="">Todas</button>' + GC_CATS.map(function (c) { var n = M.gcodes.filter(function (g) { return g.cat === c; }).length; return n ? '<button class="chip' + (f.cat === c ? ' active' : '') + '" data-v="' + esc(c) + '">' + c + ' <span class="n">' + n + '</span></button>' : ''; }).join('') + '</div>' +
      '<div class="gc-layout"><nav class="gc-list" id="glist" aria-label="Lista de comandos"></nav><div id="gdet"></div></div></div>';
    function list() {
      var q = M.norm(f.q), vars = q ? M.variantes(q) : [];
      var L = M.gcodes.filter(function (g) { var t = M.norm(g.c + ' ' + g.n + ' ' + g.cat + ' ' + M.plain(g.fn || '') + ' ' + (g.v4 || '')); return (!f.cat || g.cat === f.cat) && (!f.riesgo || g.riesgo === f.riesgo) && (!q || t.indexOf(q) >= 0 || vars.some(function (v) { return v.length > 2 && t.indexOf(v) >= 0; })); });
      var html = '';
      GC_CATS.concat(['Otros']).forEach(function (c) {
        var g = L.filter(function (x) { return x.cat === c || (c === 'Otros' && GC_CATS.indexOf(x.cat) < 0); }); if (!g.length) return;
        html += '<div class="gc-cat">' + esc(c) + '</div>' + g.map(function (x) { return '<a class="gc-item' + (x.c === sel ? ' active' : '') + '" href="#/comandos/' + esc(x.c) + '"><code>' + esc(x.c) + '</code><span>' + esc(x.n) + '</span><i class="risk ' + x.riesgo + '" title="Riesgo ' + x.riesgo + '"></i></a>'; }).join('');
      });
      M.$('#glist', main).innerHTML = html || '<div class="empty-state small">Sin resultados.</div>';
    }
    function detail() {
      var box = M.$('#gdet', main);
      if (!sel) {
        box.innerHTML = '<div class="gc-detail"><h2>Cómo leer las fichas</h2><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Tipo</th><th>Significado</th></tr></thead><tbody>' + Object.keys(TIPO).map(function (k) { return '<tr><td><span class="badge ' + TIPO[k][2] + '">' + TIPO[k][0] + '</span></td><td>' + TIPO[k][1] + '</td></tr>'; }).join('') + '</tbody></table></div>' +
          '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Riesgo</th><th>Criterio</th></tr></thead><tbody><tr><td><span class="risk-lbl bajo">bajo</span></td><td>Consulta; no cambia el estado de la máquina.</td></tr><tr><td><span class="risk-lbl medio">medio</span></td><td>Cambia un estado temporal o ejecuta una acción reversible bajo supervisión.</td></tr><tr><td><span class="risk-lbl alto">alto</span></td><td>Mueve ejes, calienta, cambia la red o la configuración. Técnico autorizado o supervisión directa.</td></tr><tr><td><span class="risk-lbl critico">crítico</span></td><td>Detiene o reinicia el sistema, borra o sobrescribe configuración. Solo técnico autorizado y con motivo justificado.</td></tr></tbody></table></div>' +
          '<p class="small muted">Seleccione un comando en la lista para ver su ficha completa.</p></div>';
        return;
      }
      var g = M.gcodeById[sel], tp = TIPO[g.tipo] || TIPO.consulta;
      box.innerHTML = '<div class="gc-detail"><div class="gc-top"><code>' + esc(g.c) + '</code><div style="flex:1;min-width:200px"><h2>' + esc(g.n) + '</h2><div class="row" style="margin-top:6px"><span class="risk-lbl ' + g.riesgo + '">Riesgo ' + esc(g.riesgo) + '</span><span class="badge ' + tp[2] + '">' + tp[0] + '</span><span class="aut-chip ' + (g.aut || 'OPERADOR') + '">' + (g.aut === 'TECNICO' ? 'Técnico autorizado' : 'Operador') + '</span><span class="badge outline">' + esc(g.cat) + '</span></div></div>' + M.bmBtn('#/comandos/' + g.c, 'Comando ' + g.c + ' · ' + g.n) + '</div>' +
        '<h4>Sintaxis</h4><div class="gc-syntax"><span>' + esc(g.sint || g.c) + '</span><button class="copy-btn" data-copy="' + esc(g.sint || g.c) + '">' + I('copy', 'sm') + ' Copiar</button></div>' +
        '<h4>Función</h4><p>' + M.md(g.fn || '') + '</p>' +
        ((g.params || []).length ? '<h4>Parámetros</h4><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Parámetro</th><th>Descripción</th></tr></thead><tbody>' + g.params.map(function (x) { return '<tr><td><code>' + esc(x[0]) + '</code></td><td>' + M.md(x[1]) + '</td></tr>'; }).join('') + '</tbody></table></div>' : '') +
        (g.ej ? '<h4>Ejemplo compatible</h4><div class="gc-syntax"><span>' + esc(g.ej) + '</span><button class="copy-btn" data-copy="' + esc(g.ej) + '">' + I('copy', 'sm') + ' Copiar</button></div>' : '') +
        (g.res ? '<h4>Resultado esperado</h4><p>' + M.md(g.res) + '</p>' : '') +
        (g.v4 ? M.callout('info', g.v4, 'Uso en la BIG-Meter V4') : '') +
        (g.av ? M.callout(g.riesgo === 'critico' || g.riesgo === 'alto' ? 'advertencia' : 'precaucion', g.av, 'Advertencias') : '') +
        '<dl class="dl" style="margin-top:12px"><dt>Versiones compatibles</dt><dd>' + M.md(g.ver || 'RepRapFirmware 3.x') + '</dd><dt>Fuente oficial</dt><dd>' + (g.u ? '<a href="' + esc(g.u) + '" target="_blank" rel="noopener noreferrer">' + esc(g.u) + '</a>' : '—') + '</dd></dl>' +
        '<p class="gc-note">' + I('lock', 'sm') + '<span>Copiar no ejecuta. Este manual no tiene ningún mecanismo para enviar comandos a la impresora.</span></p></div>';
    }
    M.$('#gq', main).addEventListener('input', function (e) { f.q = e.target.value; list(); });
    M.$('#grisk', main).addEventListener('change', function (e) { f.riesgo = e.target.value; list(); });
    M.$('#gcats', main).addEventListener('click', function (e) { var b = e.target.closest('.chip'); if (!b) return; f.cat = b.dataset.v; M.$$('.chip', M.$('#gcats', main)).forEach(function (c) { c.classList.toggle('active', c === b); }); list(); });
    list(); detail();
    if (sel) { var a = M.$('.gc-item.active', main); if (a && a.scrollIntoView) a.scrollIntoView({ block: 'nearest' }); }
  }
  M.route(/^\/comandos$/, gcRoute);
  M.route(/^\/comandos\/([\w.]+)$/, gcRoute);

  /* =========================== Visor de componentes =========================== */
  M.mods.componentes = function (el, o) {
    if (o && o.embed) { el.innerHTML = linkMod('#/componentes', 'target', 'Visor de componentes', M.comps.length + ' componentes con ubicación, función, precauciones, mantenimiento y problemas frecuentes.'); return; }
  };
  M.route(/^\/componentes$/, function (main) {
    var vistas = M.vistasComp || [], p = M.params();
    var selC = p.c && M.compById[p.c] ? M.compById[p.c] : null;
    var vista = selC ? selC.vista : (p.v || (vistas[0] || {}).id);
    main.innerHTML = '<div class="page wide">' + head([['Componentes']], 'Conoce tu Modix', 'target', 'Visor interactivo de componentes',
      'Seleccione una vista y pulse un punto numerado para ver el nombre, la ubicación, la función, las precauciones, el mantenimiento, los problemas frecuentes y los procedimientos relacionados de cada componente.') +
      '<div class="vtabs chips" id="vt">' + vistas.map(function (v) { return '<button class="chip' + (v.id === vista ? ' active' : '') + '" data-v="' + esc(v.id) + '">' + esc(v.t) + ' <span class="n">' + M.comps.filter(function (c) { return c.vista === v.id; }).length + '</span></button>'; }).join('') + '</div>' +
      '<div class="viewer"><div><div class="viewer-stage" id="vs"></div><p class="small muted" id="vcap" style="margin-top:6px"></p><h4 style="margin-top:14px">Todos los componentes</h4><div class="comp-list" id="clist"></div></div><aside class="comp-panel" id="cp" aria-live="polite"></aside></div></div>';
    function drawStage() {
      var v = vistas.find(function (x) { return x.id === vista; }) || vistas[0]; if (!v) { M.$('#vs', main).innerHTML = '<div class="empty-state">Sin vistas definidas.</div>'; return; }
      var ph = M.foto(v.img), list = M.comps.filter(function (c) { return c.vista === v.id; });
      M.$('#vs', main).innerHTML = (ph ? '<img src="' + esc(M.fotoSrc(ph)) + '" alt="' + esc(v.t) + '" class="no-zoom">' : '<div class="empty-state">' + I('image', 'xl') + '</div>') +
        list.map(function (c, i) { return '<button class="hotspot' + (selC && selC.id === c.id ? ' active' : '') + '" style="left:' + c.x + '%;top:' + c.y + '%" data-c="' + esc(c.id) + '" title="' + esc(c.n) + '" aria-label="' + (i + 1) + '. ' + esc(c.n) + '">' + (i + 1) + '</button>'; }).join('');
      M.$('#vcap', main).innerHTML = ph ? esc(ph.c) + ' · ' + esc(ph.t) + ' · ' + esc(M.creditoCorto(ph)) + '. Puntos ubicados de forma aproximada con fines educativos.' : '';
      M.$$('.chip', M.$('#vt', main)).forEach(function (b) { b.classList.toggle('active', b.dataset.v === v.id); });
    }
    function drawList() { M.$('#clist', main).innerHTML = M.comps.map(function (c) { return '<button class="chip' + (selC && selC.id === c.id ? ' active' : '') + '" data-c="' + esc(c.id) + '">' + esc(c.n) + '</button>'; }).join(''); }
    function drawPanel() {
      var box = M.$('#cp', main);
      if (!selC) { box.innerHTML = '<div class="empty-state">' + I('target', 'xl') + '<p>Pulse un punto numerado o un nombre de la lista.</p></div>'; return; }
      var c = selC, ph = M.foto(c.img), sec = function (t, x) { return x ? '<h4>' + t + '</h4><div>' + M.md(x) + '</div>' : ''; };
      box.innerHTML = (ph ? '<div class="cp-img"><img src="' + esc(M.fotoSrc(ph)) + '" alt="' + esc(c.n) + '" data-k="' + esc(ph.k) + '"></div>' : '') +
        '<div class="row"><h3 style="margin:0">' + esc(c.n) + '</h3>' + (c.fuente ? M.tag(c.fuente) : '') + '</div>' + (c.en ? '<div class="small muted">' + esc(c.en) + '</div>' : '') +
        sec('Ubicación', c.ubic) + sec('Función', c.fn) + sec('Precauciones', c.prec) + sec('Mantenimiento', c.mant) + sec('Problemas frecuentes', c.prob) +
        ((c.rel || []).length ? '<h4>Procedimientos relacionados</h4><ul class="small">' + c.rel.map(function (h) { return '<li><a href="' + esc(h) + '">' + esc(M.hrefTitle(h)) + '</a></li>'; }).join('') + '</ul>' : '');
      M.setHash('#/componentes?c=' + c.id);
    }
    main.addEventListener('click', function (e) {
      var t = e.target.closest('[data-c]');
      if (t) { selC = M.compById[t.dataset.c]; if (selC.vista !== vista) { vista = selC.vista; } drawStage(); drawList(); drawPanel(); if (window.innerWidth < 1100) M.$('#cp', main).scrollIntoView({ behavior: 'smooth', block: 'start' }); return; }
      var v = e.target.closest('#vt [data-v]'); if (v) { vista = v.dataset.v; selC = null; drawStage(); drawList(); drawPanel(); M.setHash('#/componentes?v=' + vista); }
    });
    drawStage(); drawList(); drawPanel();
  });

  /* =========================== Materiales =========================== */
  var MAT_COL = ['#C00000', '#1565C0', '#2E7D32', '#6A3FB5', '#D35400', '#00838F', '#5D4037', '#AD1457', '#455A64', '#827717', '#283593', '#4E342E'];
  function difHTML(n) { n = +n || 0; var s = '<span class="dif" title="Dificultad ' + n + ' de 5">'; for (var i = 1; i <= 5; i++) s += '<i class="' + (i <= n ? 'on' : '') + '"></i>'; return s + '</span>'; }
  function matDetalle(m) {
    var rows = [['Familia', m.fam], ['Dificultad', difHTML(m.dif) + ' ' + (m.dif || '') + '/5'], ['Temperatura de boquilla', m.temp], ['Temperatura de cama', m.cama], ['Boquilla', m.boq], ['Velocidad orientativa', m.vel], ['Secado', m.secado], ['Ventilación', m.vent], ['Adhesión', m.adh], ['Problemas frecuentes', m.prob], ['Aplicaciones', m.apps], ['Fuente', m.fuente]];
    return '<dl class="dl">' + rows.filter(function (r) { return r[1]; }).map(function (r) { return '<dt>' + r[0] + '</dt><dd>' + (r[0] === 'Dificultad' ? r[1] : M.md(r[1])) + '</dd>'; }).join('') + '</dl>' + (m.nota ? M.callout('precaucion', m.nota) : '');
  }
  M.mods.materiales = function (el, o) {
    if (o && o.embed) {
      el.innerHTML = linkMod('#/materiales', 'spool', 'Comparador de materiales', M.materiales.length + ' fichas: temperaturas, boquilla, secado, ventilación, adhesión y aplicaciones. Compare hasta tres.') +
        '<div class="chips">' + M.materiales.map(function (m) { return '<a class="chip" href="#/materiales?m=' + esc(m.id) + '">' + esc(m.n) + '</a>'; }).join('') + '</div>';
    }
  };
  M.route(/^\/materiales$/, function (main) {
    var sel = [], p = M.params();
    main.innerHTML = '<div class="page wide">' + head([['Filamentos y materiales', '#/cap/materiales'], ['Comparador']], 'Filamentos y materiales', 'spool', 'Comparador de materiales',
      'Fichas orientativas basadas en los fabricantes y ajustadas al cabezal Griffin de la V4. Seleccione hasta tres materiales para compararlos. Las temperaturas exactas son las del fabricante del filamento que se use.') +
      M.callout('precaucion', 'Los rangos son orientativos. Use siempre la ficha técnica del filamento concreto, la boquilla instalada (latón o endurecida) y los límites de temperatura del equipo indicados en el capítulo de especificaciones.') +
      '<div class="mat-grid" id="mg"></div><div id="mcmp" style="margin-top:20px"></div></div>';
    function draw() {
      M.$('#mg', main).innerHTML = M.materiales.map(function (m, i) {
        return '<div class="mat-card' + (sel.indexOf(m.id) >= 0 ? ' sel' : '') + '"><div class="mat-top"><span class="mat-sw" style="background:' + MAT_COL[i % MAT_COL.length] + '">' + esc((m.n || '').slice(0, 4).toUpperCase()) + '</span><div><b>' + esc(m.n) + '</b><div class="small muted">' + esc(m.fam || '') + '</div></div></div>' +
          '<dl><dt>Dificultad</dt><dd>' + difHTML(m.dif) + '</dd><dt>Boquilla</dt><dd>' + esc(M.plain(m.temp || '—')) + '</dd><dt>Cama</dt><dd>' + esc(M.plain(m.cama || '—')) + '</dd></dl>' +
          '<div class="btn-row" style="margin-top:auto"><button class="btn sm" data-ver="' + esc(m.id) + '">' + I('eye', 'sm') + ' Ficha</button><label class="check" style="padding:0"><input type="checkbox" data-cmp="' + esc(m.id) + '"' + (sel.indexOf(m.id) >= 0 ? ' checked' : '') + '> Comparar</label></div></div>';
      }).join('');
      var ms = sel.map(function (id) { return M.materiales.find(function (m) { return m.id === id; }); }).filter(Boolean);
      M.$('#mcmp', main).innerHTML = ms.length >= 2 ? '<div class="section-title"><h2>Comparación</h2><span class="line"></span><button class="btn sm" id="mclr">Limpiar</button></div><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Característica</th>' + ms.map(function (m) { return '<th>' + esc(m.n) + '</th>'; }).join('') + '</tr></thead><tbody>' +
        [['Familia', 'fam'], ['Dificultad', 'dif'], ['Boquilla', 'temp'], ['Cama', 'cama'], ['Tipo de boquilla', 'boq'], ['Velocidad', 'vel'], ['Secado', 'secado'], ['Ventilación', 'vent'], ['Adhesión', 'adh'], ['Problemas frecuentes', 'prob'], ['Aplicaciones', 'apps']].map(function (r) {
          return '<tr><td><b>' + r[0] + '</b></td>' + ms.map(function (m) { return '<td>' + (r[1] === 'dif' ? difHTML(m.dif) : M.md(m[r[1]] || '—')) + '</td>'; }).join('') + '</tr>';
        }).join('') + '</tbody></table></div>' : (ms.length === 1 ? '<p class="muted">Seleccione al menos otro material para comparar.</p>' : '');
      var c = M.$('#mclr', main); if (c) c.addEventListener('click', function () { sel = []; draw(); });
    }
    main.addEventListener('change', function (e) { var id = e.target.dataset.cmp; if (!id) return; if (e.target.checked) { if (sel.length >= 3) { e.target.checked = false; M.toast('Máximo tres materiales'); return; } sel.push(id); } else sel = sel.filter(function (x) { return x !== id; }); draw(); });
    main.addEventListener('click', function (e) { var b = e.target.closest('[data-ver]'); if (!b) return; var m = M.materiales.find(function (x) { return x.id === b.dataset.ver; }); M.modal({ title: m.n, size: 'lg', body: matDetalle(m) }); });
    draw();
    if (p.m) { var m = M.materiales.find(function (x) { return x.id === p.m; }); if (m) setTimeout(function () { M.modal({ title: m.n, size: 'lg', body: matDetalle(m) }); }, 40); }
  });

  /* =========================== Galería de defectos =========================== */
  function defVisual(d) { var ph = d.img && M.foto(d.img); return ph ? '<img src="' + esc(M.fotoSrc(ph)) + '" alt="' + esc(d.t) + '" loading="lazy">' : (M.ilustraciones[d.ilus] || I('grid', 'xl')); }
  function defDetalle(d) {
    var sec = function (t, x) { return x ? '<h4 style="margin-top:12px">' + t + '</h4><div>' + M.md(Array.isArray(x) ? x.join('\n') : x).replace(/\n/g, '<br>') + '</div>' : ''; };
    var lista = function (t, arr) { return (arr || []).length ? '<h4 style="margin-top:12px">' + t + '</h4><ul>' + arr.map(function (x) { return '<li>' + M.md(x) + '</li>'; }).join('') + '</ul>' : ''; };
    var ph = d.img && M.foto(d.img);
    return '<div class="grid c2" style="align-items:start"><div>' + (d.ilus && M.ilustraciones[d.ilus] ? '<figure class="ilus" style="margin:0"><div class="ilus-frame"><span class="ilus-lbl">' + M.tag('ILUS') + '</span>' + M.ilustraciones[d.ilus] + '</div><figcaption class="small muted">Ilustración educativa propia; no es una fotografía.</figcaption></figure>' : '') +
      (ph ? M.figura(ph.k, d.imgPie || ('Ejemplo real: ' + d.t)) : '') + '</div>' +
      '<div>' + (d.en ? '<p class="small muted">En inglés: ' + esc(d.en) + '</p>' : '') + '<p>' + M.md(d.desc || '') + '</p>' + (d.aut ? '<span class="aut-chip ' + d.aut + '">' + (d.aut === 'TECNICO' ? 'Técnico autorizado' : d.aut === 'MIXTO' ? 'Operador y técnico' : 'Operador') + '</span>' : '') +
      (Array.isArray(d.sint) ? lista('Síntomas', d.sint) : sec('Síntomas', d.sint)) + (Array.isArray(d.causas) ? lista('Causas posibles', d.causas) : sec('Causas posibles', d.causas)) + (Array.isArray(d.comprobar) ? lista('Cómo comprobar la causa', d.comprobar) : sec('Cómo comprobar la causa', d.comprobar)) + '</div></div>' +
      (Array.isArray(d.sol1) ? lista('Solución inicial (operador)', d.sol1) : sec('Solución inicial', d.sol1)) + (Array.isArray(d.sol2) ? lista('Solución avanzada', d.sol2) : sec('Solución avanzada', d.sol2)) + (Array.isArray(d.prev) ? lista('Prevención', d.prev) : sec('Prevención', d.prev)) +
      ((d.rel || []).length ? '<h4 style="margin-top:12px">Procedimientos relacionados</h4><ul>' + d.rel.map(function (h) { return '<li><a href="' + esc(h) + '" data-close>' + esc(M.hrefTitle(h)) + '</a></li>'; }).join('') + '</ul>' : '') +
      ((d.figs || []).length ? '<h4 style="margin-top:12px">Imágenes de referencia para la comprobación</h4><div class="figs" data-gallery>' + d.figs.filter(function (x) { return M.foto(x[0]); }).map(function (x) { return M.figura(x[0], x[1]); }).join('') + '</div>' : '') +
      ((d.videos || []).length ? '<h4 style="margin-top:12px">Videos</h4>' + d.videos.map(function (v) { return M.videoCard(typeof v === 'string' ? v : v.id); }).join('') : '') +
      ((d.fuente || []).length ? '<h4 style="margin-top:12px">Fuentes</h4><ul class="small">' + [].concat(d.fuente).map(function (f) { return f && f.u ? '<li><a href="' + esc(f.u) + '" target="_blank" rel="noopener noreferrer">' + esc(f.t || f.u) + '</a></li>' : ''; }).join('') + '</ul>' : '');
  }
  M.mods.defectos = function (el, o) {
    if (o && o.embed) {
      el.innerHTML = linkMod('#/defectos', 'grid', 'Galería interactiva de defectos', M.defectos.length + ' defectos con síntomas, causas, comprobación, soluciones, prevención y nivel de autorización.') +
        '<div class="def-grid">' + M.defectos.slice(0, 8).map(function (d) { return '<a class="def-card" href="#/defectos?d=' + esc(d.id) + '"><div class="d-img">' + defVisual(d) + '</div><div class="d-b"><b>' + esc(d.t) + '</b><span>' + esc(d.en || '') + '</span></div></a>'; }).join('') + '</div>';
    }
  };
  M.route(/^\/defectos$/, function (main) {
    var p = M.params(), q = '';
    main.innerHTML = '<div class="page wide">' + head([['Calidad de impresión', '#/cap/calidad'], ['Galería de defectos']], 'Calidad de impresión', 'grid', 'Galería de defectos de impresión',
      M.defectos.length + ' defectos frecuentes en piezas de gran formato y con dos cabezales. Las ilustraciones son esquemas educativos propios; las fotografías reales se indican como tales.') +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="dq" type="search" placeholder="Buscar defecto o síntoma (hilos, se levanta, capas corridas…)" aria-label="Buscar defecto"></div></div><div class="def-grid" id="dg"></div></div>';
    function draw() {
      var n = M.norm(q), vars = n ? M.variantes(n) : [];
      M.$('#dg', main).innerHTML = M.defectos.filter(function (d) { var t = M.norm(d.t + ' ' + (d.en || '') + ' ' + M.plain(d.desc || '') + ' ' + [].concat(d.sint || []).join(' ')); return !n || t.indexOf(n) >= 0 || vars.some(function (v) { return v.length > 2 && t.indexOf(v) >= 0; }); })
        .map(function (d) { return '<button class="def-card" data-d="' + esc(d.id) + '"><div class="d-img">' + defVisual(d) + '</div><div class="d-b"><b>' + esc(d.t) + '</b><span>' + esc(d.en || '') + '</span></div></button>'; }).join('') || '<div class="empty-state">Sin resultados.</div>';
    }
    function open(id) { var d = M.defectos.find(function (x) { return x.id === id; }); if (d) M.modal({ title: d.t, size: 'xl', body: defDetalle(d) }); }
    M.$('#dq', main).addEventListener('input', function (e) { q = e.target.value; draw(); });
    main.addEventListener('click', function (e) { var b = e.target.closest('[data-d]'); if (b) open(b.dataset.d); });
    draw(); if (p.d) setTimeout(function () { open(p.d); }, 40);
  });

  /* =========================== Herramientas y repuestos =========================== */
  function toolDet(h) {
    var ph = h.img && M.foto(h.img);
    return (ph ? M.figura(ph.k, h.n) : '') + '<dl class="dl">' + [['Categoría', h.cat], ['Para qué sirve', h.uso], ['Cuándo se utiliza', h.cuando], ['Precauciones', h.prec], ['Inventario institucional', h.inv || 'POR VERIFICAR']].filter(function (r) { return r[1]; }).map(function (r) { return '<dt>' + r[0] + '</dt><dd>' + M.md(r[1]) + '</dd>'; }).join('') + '</dl>';
  }
  M.mods.herramientas = function (el, o) {
    if (o && o.embed) { el.innerHTML = linkMod('#/herramientas-galeria', 'tool', 'Galería de herramientas y repuestos', M.herramientas.length + ' fichas con uso, momento de uso, precauciones y estado del inventario institucional.'); }
  };
  M.route(/^\/herramientas-galeria$/, function (main) {
    var cats = []; M.herramientas.forEach(function (h) { if (cats.indexOf(h.cat) < 0) cats.push(h.cat); });
    var f = { cat: '', q: '' }, p = M.params();
    main.innerHTML = '<div class="page wide">' + head([['Herramientas y repuestos', '#/cap/herramientas'], ['Galería']], 'Referencia técnica', 'tool', 'Herramientas y repuestos',
      'Herramientas, consumibles y repuestos de la BIG-Meter V4. Se distingue lo recomendado por Modix de lo realmente disponible en el inventario institucional, que debe confirmarse ' + M.tag('VERIFICAR') + '.') +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="hq" type="search" placeholder="Buscar herramienta o repuesto" aria-label="Buscar"></div></div>' +
      '<div class="chips" id="hc"><button class="chip active" data-v="">Todas</button>' + cats.map(function (c) { return '<button class="chip" data-v="' + esc(c) + '">' + esc(c) + '</button>'; }).join('') + '</div><div class="tool-grid" id="hg" data-gallery></div></div>';
    function draw() {
      var q = M.norm(f.q);
      M.$('#hg', main).innerHTML = M.herramientas.filter(function (h) { return (!f.cat || h.cat === f.cat) && (!q || M.norm(h.n + ' ' + M.plain(h.uso || '')).indexOf(q) >= 0); }).map(function (h) {
        var ph = h.img && M.foto(h.img);
        return '<div class="tool-card' + (ph ? '' : ' sin-img') + '">' + (ph ? '<div class="t-img"><img src="' + esc(M.fotoSrc(ph)) + '" alt="' + esc(h.n) + '" data-k="' + esc(ph.k) + '" loading="lazy"></div>' : '') + '<div class="t-b"><span class="badge outline">' + esc(h.cat) + '</span><b>' + esc(h.n) + '</b><p>' + M.md(h.uso || '') + '</p><button class="btn sm" data-h="' + esc(h.id) + '" style="align-self:flex-start">' + I('info', 'sm') + ' Ficha</button></div></div>';
      }).join('') || '<div class="empty-state">Sin resultados.</div>';
    }
    function open(id) { var h = M.herramientas.find(function (x) { return x.id === id; }); if (h) M.modal({ title: h.n, size: 'lg', body: toolDet(h) }); }
    M.$('#hq', main).addEventListener('input', function (e) { f.q = e.target.value; draw(); });
    M.$('#hc', main).addEventListener('click', function (e) { var b = e.target.closest('.chip'); if (!b) return; f.cat = b.dataset.v; M.$$('.chip', M.$('#hc', main)).forEach(function (c) { c.classList.toggle('active', c === b); }); draw(); });
    main.addEventListener('click', function (e) { var b = e.target.closest('[data-h]'); if (b) open(b.dataset.h); });
    draw(); if (p.h) setTimeout(function () { open(p.h); }, 40);
  });

  /* =========================== Calendario de mantenimiento =========================== */
  var GRUPOS = [['antes', 'Antes de cada impresión'], ['despues', 'Después de cada impresión'], ['semanal', 'Semanal'], ['mensual', 'Mensual'], ['trimestral', 'Trimestral'], ['semestral', 'Semestral'], ['anual', 'Anual'], ['horas', 'Por horas de funcionamiento'], ['desgaste', 'Según desgaste'], ['reparacion', 'Después de reparaciones'], ['traslado', 'Después de traslados']];
  var GRUPO_T = {}; GRUPOS.forEach(function (g) { GRUPO_T[g[0]] = g[1]; });
  M.mantReg = function () { return M.store.get('mant.reg', {}); };
  M.mantCfg = function () { return M.store.get('mant.cfg', {}); };
  M.mantEstado = function (a) {
    var reg = (M.mantReg()[a.id] || []).slice().sort(function (x, y) { return x.fecha < y.fecha ? 1 : -1; }), last = reg[0];
    var horasAct = +M.store.get('mant.horas', 0) || 0, r = { last: last, prox: null, est: 'sin', txt: 'Sin registro', dias: null, hrest: null };
    if (a.dias) {
      if (last) { r.prox = M.addDays(last.fecha, a.dias); r.dias = M.daysBetween(M.today(), r.prox); r.est = r.dias < 0 ? 'vencida' : r.dias <= Math.min(14, Math.max(2, Math.round(a.dias / 4))) ? 'pronto' : 'ok'; r.txt = r.dias < 0 ? 'Vencida hace ' + (-r.dias) + ' d' : r.dias === 0 ? 'Vence hoy' : 'En ' + r.dias + ' d'; }
    } else if (a.horas) {
      if (last && last.horas !== '' && last.horas != null && horasAct) { var ph = +last.horas + a.horas; r.hrest = ph - horasAct; r.prox = ph + ' h'; r.est = r.hrest < 0 ? 'vencida' : r.hrest <= a.horas * 0.15 ? 'pronto' : 'ok'; r.txt = r.hrest < 0 ? 'Excedida en ' + (-r.hrest) + ' h' : 'Faltan ' + r.hrest + ' h'; }
      else if (last) { r.est = 'evento'; r.txt = 'Registre las horas'; }
    } else { r.est = last ? 'evento' : 'sin'; r.txt = last ? 'Según evento' : 'Sin registro'; }
    return r;
  };
  function regModal(a, done) {
    var cfg = M.mantCfg()[a.id] || {};
    var m = M.modal({ title: 'Registrar: ' + a.n, body:
      '<div class="form-grid"><label class="fld">Fecha de realización<input class="input" type="date" id="rf" value="' + M.today() + '" max="' + M.today() + '"></label><label class="fld">Responsable<input class="input" id="rr" value="' + esc(cfg.resp || '') + '" placeholder="Nombre o cargo"></label>' +
      '<label class="fld">Horas de funcionamiento (opcional)<input class="input" type="number" min="0" step="1" id="rh" value="' + esc(M.store.get('mant.horas', '') || '') + '"></label><label class="fld full">Observaciones<textarea class="input" id="ro" placeholder="Estado encontrado, repuestos, anomalías…"></textarea></label></div>' +
      '<p class="small muted">Puede registrar fechas anteriores. El registro se guarda en este navegador.</p>',
      foot: '<button class="btn" data-close>Cancelar</button><button class="btn primary" id="rok">' + I('check', 'sm') + ' Guardar registro</button>' });
    $('#rok', m.el).addEventListener('click', function () {
      var fecha = $('#rf', m.el).value; if (!fecha) { M.toast('Indique la fecha'); return; }
      if (fecha > M.today()) { M.toast('La fecha no puede ser futura'); return; }
      var reg = M.mantReg(); (reg[a.id] = reg[a.id] || []).push({ fecha: fecha, resp: $('#rr', m.el).value.trim(), horas: $('#rh', m.el).value, obs: $('#ro', m.el).value.trim(), ts: new Date().toISOString() });
      M.store.set('mant.reg', reg);
      var cfgAll = M.mantCfg(); cfgAll[a.id] = Object.assign({}, cfgAll[a.id], { resp: $('#rr', m.el).value.trim() }); M.store.set('mant.cfg', cfgAll);
      var h = +$('#rh', m.el).value; if (h && h > (+M.store.get('mant.horas', 0) || 0)) M.store.set('mant.horas', h);
      m.close(); M.toast('Mantenimiento registrado'); if (done) done();
    });
  }
  function histModal(a, done) {
    var reg = (M.mantReg()[a.id] || []).slice().sort(function (x, y) { return x.fecha < y.fecha ? 1 : -1; });
    var m = M.modal({ title: 'Historial: ' + a.n, size: 'lg', body: reg.length ? '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Fecha</th><th>Responsable</th><th>Horas</th><th>Observaciones</th><th></th></tr></thead><tbody>' +
      reg.map(function (r) { return '<tr><td class="num">' + M.fmtFecha(r.fecha) + '</td><td>' + esc(r.resp || '—') + '</td><td class="num">' + esc(r.horas || '—') + '</td><td>' + esc(r.obs || '') + '</td><td><button class="icon-btn" data-del="' + esc(r.ts) + '" aria-label="Eliminar registro">' + I('trash', 'sm') + '</button></td></tr>'; }).join('') + '</tbody></table></div>' : '<p class="muted">Sin registros.</p>' });
    m.el.addEventListener('click', function (e) {
      var d = e.target.closest('[data-del]'); if (!d) return;
      M.confirmar('¿Eliminar este registro del historial?', function () { var all = M.mantReg(); all[a.id] = (all[a.id] || []).filter(function (r) { return r.ts !== d.dataset.del; }); M.store.set('mant.reg', all); m.close(); if (done) done(); histModal(a, done); }, 'Eliminar');
    });
  }
  M.mods.calendario = function (el, o) {
    if (o && o.embed) {
      var c = { vencida: 0, pronto: 0, ok: 0, sin: 0 }; M.mants.forEach(function (a) { var e = M.mantEstado(a).est; if (c[e] != null) c[e]++; });
      el.innerHTML = linkMod('#/calendario', 'calendar', 'Calendario interactivo de mantenimiento', M.mants.length + ' actividades: vencidas ' + c.vencida + ', próximas ' + c.pronto + ', al día ' + c.ok + ', sin registro ' + c.sin + '.');
    }
  };
  M.route(/^\/calendario$/, function (main) {
    var p = M.params(), f = { grupo: '', comp: '', est: '', q: '' };
    var comps = []; M.mants.forEach(function (a) { if (a.comp && comps.indexOf(a.comp) < 0) comps.push(a.comp); }); comps.sort();
    main.innerHTML = '<div class="page wide">' + head([['Mantenimiento', '#/cap/mant-plan'], ['Calendario']], 'Mantenimiento preventivo', 'calendar', 'Calendario de mantenimiento',
      'Actividades por frecuencia con su fuente (Modix, fabricante del componente o propuesta ACP). Registre cada intervención para calcular la próxima fecha. Los datos se guardan solo en este navegador: exporte respaldos con regularidad.',
      '<button class="btn sm" id="cCsv">' + I('download', 'sm') + ' Exportar CSV</button><button class="btn sm" id="cBk">' + I('save', 'sm') + ' Respaldo JSON</button><button class="btn sm" id="cRs">' + I('upload', 'sm') + ' Restaurar</button><button class="btn sm" data-print>' + I('print', 'sm') + ' Imprimir</button><a class="btn sm" href="documentos/Calendario_Mantenimiento.pdf" target="_blank" rel="noopener">' + I('file', 'sm') + ' Calendario en PDF</a>') +
      M.callout('nota', 'Este calendario no envía alertas ni se sincroniza entre computadoras. Las frecuencias marcadas {ACP} son una propuesta de la División (clima húmedo de Panamá) y no requisitos del fabricante.') +
      '<div class="kpis" id="ck"></div>' +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="cq" type="search" placeholder="Buscar actividad" aria-label="Buscar actividad"></div>' +
      '<select class="input" id="cc" style="max-width:220px" aria-label="Componente"><option value="">Todos los componentes</option>' + comps.map(function (c) { return '<option>' + esc(c) + '</option>'; }).join('') + '</select>' +
      '<select class="input" id="ce" style="max-width:180px" aria-label="Estado"><option value="">Todo estado</option><option value="vencida">Vencidas</option><option value="pronto">Próximas</option><option value="ok">Al día</option><option value="sin">Sin registro</option><option value="evento">Según evento</option></select>' +
      '<label class="fld" style="flex-direction:row;align-items:center;gap:8px">Horas de funcionamiento actuales <input class="input" type="number" min="0" id="ch" style="width:110px" value="' + esc(M.store.get('mant.horas', '') || '') + '"></label></div>' +
      '<div class="chips" id="cg"><button class="chip active" data-v="">Todas</button>' + GRUPOS.map(function (g) { var n = M.mants.filter(function (a) { return a.grupo === g[0]; }).length; return n ? '<button class="chip" data-v="' + g[0] + '">' + g[1] + ' <span class="n">' + n + '</span></button>' : ''; }).join('') + '</div><div id="cl"></div></div>';
    function draw() {
      var cfg = M.mantCfg(), q = M.norm(f.q), cnt = { vencida: 0, pronto: 0, ok: 0, sin: 0 };
      M.mants.forEach(function (a) { var e = M.mantEstado(a).est; if (cnt[e] != null) cnt[e]++; });
      M.$('#ck', main).innerHTML = [['vencida', 'Vencidas'], ['pronto', 'Próximas'], ['ok', 'Al día'], ['sin', 'Sin registro']].map(function (k) { return '<button class="kpi ' + k[0] + '" data-est="' + k[0] + '" style="text-align:left;cursor:pointer;font:inherit;color:inherit"><b>' + cnt[k[0]] + '</b><small>' + k[1] + '</small></button>'; }).join('');
      M.$('#cl', main).innerHTML = GRUPOS.map(function (g) {
        var L = M.mants.filter(function (a) { if (a.grupo !== g[0]) return false; if (f.grupo && a.grupo !== f.grupo) return false; if (f.comp && a.comp !== f.comp) return false; var e = M.mantEstado(a); if (f.est && e.est !== f.est) return false; return !q || M.norm(a.n + ' ' + (a.comp || '') + ' ' + (a.obs || '')).indexOf(q) >= 0; });
        if (!L.length) return '';
        return '<div class="cal-group"><h3>' + I('calendar', 'sm') + esc(g[1]) + ' <span class="badge">' + L.length + '</span></h3><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Actividad</th><th>Frecuencia y fuente</th><th>Última</th><th>Próxima</th><th>Estado</th><th>Responsable</th><th class="no-print">Acciones</th></tr></thead><tbody>' +
          L.map(function (a) {
            var e = M.mantEstado(a), resp = (cfg[a.id] || {}).resp || (e.last && e.last.resp) || '';
            return '<tr id="a-' + esc(a.id) + '"' + (p.a === a.id ? ' style="outline:2px solid var(--brand)"' : '') + '><td><span class="act-n">' + esc(a.n) + '</span><span class="act-s">' + esc(a.comp || '') + (a.aut === 'TECNICO' ? ' · ' + M.tag('TEC') : '') + '</span>' + (a.obs ? '<span class="act-s">' + M.md(a.obs) + '</span>' : '') + '</td>' +
              '<td class="small">' + esc(a.dias ? 'Cada ' + a.dias + ' días' : a.horas ? 'Cada ' + a.horas + ' h' : GRUPO_T[a.grupo]) + '<br>' + M.tag(a.fuente === 'COMP' ? 'COMP' : a.fuente === 'ACP' ? 'ACP' : 'MODIX') + ' <span class="muted">' + esc(a.fuenteTxt || '') + '</span></td>' +
              '<td class="num">' + (e.last ? M.fmtFecha(e.last.fecha) : '—') + '</td><td class="num">' + (e.prox ? (/h$/.test(e.prox) ? esc(e.prox) : M.fmtFecha(e.prox)) : '—') + '</td><td><span class="st ' + e.est + '">' + esc(e.txt) + '</span></td><td class="small">' + esc(resp || '—') + '</td>' +
              '<td class="no-print"><div class="row"><button class="btn sm primary" data-reg="' + esc(a.id) + '" title="Registrar realización">' + I('check', 'sm') + '</button><button class="btn sm" data-his="' + esc(a.id) + '" title="Historial">' + I('history', 'sm') + '</button>' + (a.proc ? '<a class="btn sm" href="' + esc(a.proc) + '" title="Procedimiento">' + I('book', 'sm') + '</a>' : '') + '</div></td></tr>';
          }).join('') + '</tbody></table></div></div>';
      }).join('') || '<div class="empty-state">Ninguna actividad coincide con el filtro.</div>';
    }
    var byId = function (id) { return M.mants.find(function (a) { return a.id === id; }); };
    main.addEventListener('click', function (e) {
      var b;
      if ((b = e.target.closest('[data-reg]'))) regModal(byId(b.dataset.reg), draw);
      else if ((b = e.target.closest('[data-his]'))) histModal(byId(b.dataset.his), draw);
      else if ((b = e.target.closest('[data-est]'))) { f.est = f.est === b.dataset.est ? '' : b.dataset.est; M.$('#ce', main).value = f.est; draw(); }
      else if ((b = e.target.closest('#cg .chip'))) { f.grupo = b.dataset.v; M.$$('#cg .chip', main).forEach(function (c) { c.classList.toggle('active', c === b); }); draw(); }
    });
    M.$('#cq', main).addEventListener('input', function (e) { f.q = e.target.value; draw(); });
    M.$('#cc', main).addEventListener('change', function (e) { f.comp = e.target.value; draw(); });
    M.$('#ce', main).addEventListener('change', function (e) { f.est = e.target.value; draw(); });
    M.$('#ch', main).addEventListener('change', function (e) { var v = Math.max(0, +e.target.value || 0); M.store.set('mant.horas', v || ''); draw(); M.toast('Horas de funcionamiento actualizadas'); });
    M.$('#cCsv', main).addEventListener('click', function () {
      var cfg = M.mantCfg(), rows = [['Grupo', 'Actividad', 'Componente', 'Frecuencia', 'Fuente', 'Fuente de la frecuencia', 'Autorización', 'Última fecha', 'Próxima', 'Estado', 'Responsable', 'Procedimiento', 'Observaciones']];
      M.mants.forEach(function (a) { var e = M.mantEstado(a); rows.push([GRUPO_T[a.grupo], a.n, a.comp, a.dias ? a.dias + ' días' : a.horas ? a.horas + ' h' : GRUPO_T[a.grupo], a.fuente, a.fuenteTxt, a.aut, e.last ? e.last.fecha : '', e.prox || '', e.txt, (cfg[a.id] || {}).resp || '', a.proc ? M.hrefTitle(a.proc) : '', M.plain(a.obs || '')]); });
      rows.push([]); rows.push(['Historial']); rows.push(['Actividad', 'Fecha', 'Responsable', 'Horas', 'Observaciones']);
      var reg = M.mantReg(); Object.keys(reg).forEach(function (id) { var a = byId(id); (reg[id] || []).forEach(function (r) { rows.push([a ? a.n : id, r.fecha, r.resp, r.horas, r.obs]); }); });
      M.download('Calendario_Mantenimiento_Modix_' + M.today() + '.csv', M.toCSV(rows), 'text/csv');
    });
    M.$('#cBk', main).addEventListener('click', function () { M.backupAll(['mant.']); });
    M.$('#cRs', main).addEventListener('click', function () { M.restoreAll(['mant.'], draw); });
    draw();
    if (p.a) setTimeout(function () { var r = document.getElementById('a-' + p.a); if (r) r.scrollIntoView({ block: 'center' }); }, 60);
  });

  /* =========================== Bitácora =========================== */
  var TIPOS_B = ['Inspección', 'Limpieza', 'Lubricación', 'Calibración', 'Mantenimiento preventivo', 'Mantenimiento correctivo', 'Sustitución de repuesto', 'Reparación', 'Cambio de configuración (técnico)', 'Incidente o falla', 'Otro'];
  var CAMPOS_B = [['fecha', 'Fecha'], ['tipo', 'Tipo de actividad'], ['comp', 'Componente'], ['desc', 'Descripción'], ['resp', 'Responsable'], ['prob', 'Problema encontrado'], ['accion', 'Acción realizada'], ['rep', 'Repuestos utilizados'], ['horas', 'Horas de funcionamiento'], ['res', 'Resultado'], ['prox', 'Próxima revisión'], ['obs', 'Observaciones']];
  M.mods.bitacora = function (el, o) {
    if (o && o.embed) { el.innerHTML = linkMod('#/bitacora', 'clipboard', 'Bitácora de mantenimiento', M.store.get('bitacora', []).length + ' registros guardados en este navegador. Registre, edite, filtre y exporte.'); }
  };
  M.route(/^\/bitacora$/, function (main) {
    var p = M.params(), editId = null, f = { q: '', tipo: '' };
    var comps = ['General'].concat(M.comps.map(function (c) { return c.n; }));
    var pre = p.guia && M.guiaById[p.guia] ? 'Guía completada: ' + M.guiaById[p.guia].t : p.diag && M.diagById[p.diag] ? 'Diagnóstico: ' + M.diagById[p.diag].t : '';
    main.innerHTML = '<div class="page wide">' + head([['Bitácora']], 'Mantenimiento', 'clipboard', 'Bitácora de mantenimiento',
      'Registro local de inspecciones, intervenciones, calibraciones e incidentes. Los datos se guardan solo en este navegador; exporte el CSV o un respaldo JSON para conservarlos.',
      '<button class="btn sm" id="bCsv">' + I('download', 'sm') + ' Exportar CSV</button><button class="btn sm" id="bBk">' + I('save', 'sm') + ' Respaldo JSON</button><button class="btn sm" id="bRs">' + I('upload', 'sm') + ' Restaurar</button><button class="btn sm" data-print>' + I('print', 'sm') + ' Imprimir</button>') +
      '<form class="card no-print" id="bf" autocomplete="off"><h3 id="bft">Nuevo registro</h3><div class="form-grid">' +
      '<label class="fld">Fecha *<input class="input" type="date" name="fecha" required max="' + M.today() + '" value="' + M.today() + '"></label>' +
      '<label class="fld">Tipo de actividad *<select class="input" name="tipo" required>' + TIPOS_B.map(function (t) { return '<option>' + t + '</option>'; }).join('') + '</select></label>' +
      '<label class="fld">Componente<input class="input" name="comp" list="bcomps" placeholder="General"><datalist id="bcomps">' + comps.map(function (c) { return '<option value="' + esc(c) + '">'; }).join('') + '</datalist></label>' +
      '<label class="fld">Responsable *<input class="input" name="resp" required placeholder="Nombre o cargo"></label>' +
      '<label class="fld full">Descripción *<input class="input" name="desc" required value="' + esc(pre) + '"></label>' +
      '<label class="fld">Problema encontrado<textarea class="input" name="prob"></textarea></label><label class="fld">Acción realizada<textarea class="input" name="accion"></textarea></label>' +
      '<label class="fld">Repuestos utilizados<input class="input" name="rep"></label><label class="fld">Horas de funcionamiento<input class="input" type="number" min="0" name="horas"></label>' +
      '<label class="fld">Resultado<select class="input" name="res"><option>Satisfactorio</option><option>Parcial: requiere seguimiento</option><option>No satisfactorio</option><option>Escalado a técnico autorizado</option></select></label>' +
      '<label class="fld">Próxima revisión<input class="input" type="date" name="prox"></label><label class="fld full">Observaciones<textarea class="input" name="obs"></textarea></label></div>' +
      '<div class="btn-row" style="margin-top:12px"><button class="btn primary" type="submit">' + I('save', 'sm') + ' <span id="bsv">Guardar registro</span></button><button class="btn" type="button" id="bcancel" style="display:none">Cancelar edición</button></div></form>' +
      '<div class="toolbar" style="margin-top:18px"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="bq" type="search" placeholder="Filtrar registros" aria-label="Filtrar registros"></div><select class="input" id="bt" style="max-width:240px" aria-label="Tipo"><option value="">Todos los tipos</option>' + TIPOS_B.map(function (t) { return '<option>' + t + '</option>'; }).join('') + '</select></div><div id="bl"></div></div>';
    var form = M.$('#bf', main);
    function all() { return M.store.get('bitacora', []); }
    function draw() {
      var q = M.norm(f.q), L = all().filter(function (r) { return (!f.tipo || r.tipo === f.tipo) && (!q || M.norm(CAMPOS_B.map(function (c) { return r[c[0]] || ''; }).join(' ')).indexOf(q) >= 0); }).sort(function (a, b) { return a.fecha < b.fecha ? 1 : -1; });
      M.$('#bl', main).innerHTML = L.length ? '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Fecha</th><th>Tipo</th><th>Componente</th><th>Descripción y acción</th><th>Responsable</th><th>Resultado</th><th>Próxima</th><th class="no-print"></th></tr></thead><tbody>' + L.map(function (r) {
        return '<tr><td class="num">' + M.fmtFecha(r.fecha) + '</td><td>' + esc(r.tipo) + '</td><td>' + esc(r.comp || 'General') + '</td><td><b>' + esc(r.desc) + '</b>' + (r.prob ? '<br><span class="small">Problema: ' + esc(r.prob) + '</span>' : '') + (r.accion ? '<br><span class="small">Acción: ' + esc(r.accion) + '</span>' : '') + (r.rep ? '<br><span class="small">Repuestos: ' + esc(r.rep) + '</span>' : '') + (r.horas ? '<br><span class="small">Horas: ' + esc(r.horas) + '</span>' : '') + (r.obs ? '<br><span class="small muted">' + esc(r.obs) + '</span>' : '') + '</td><td>' + esc(r.resp) + '</td><td class="small">' + esc(r.res || '') + '</td><td class="num">' + (r.prox ? M.fmtFecha(r.prox) : '—') + '</td>' +
          '<td class="no-print"><div class="row"><button class="btn sm" data-ed="' + esc(r.id) + '" title="Editar">' + I('edit', 'sm') + '</button><button class="btn sm danger" data-rm="' + esc(r.id) + '" title="Eliminar">' + I('trash', 'sm') + '</button></div></td></tr>';
      }).join('') + '</tbody></table></div><p class="small muted">' + L.length + ' de ' + all().length + ' registros.</p>' : '<div class="empty-state card">' + I('clipboard', 'xl') + '<p>' + (all().length ? 'Ningún registro coincide con el filtro.' : 'Aún no hay registros en la bitácora.') + '</p></div>';
    }
    function resetForm() { form.reset(); form.fecha.value = M.today(); editId = null; M.$('#bft', main).textContent = 'Nuevo registro'; M.$('#bsv', main).textContent = 'Guardar registro'; M.$('#bcancel', main).style.display = 'none'; }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var r = {}; CAMPOS_B.forEach(function (c) { r[c[0]] = (form[c[0]].value || '').trim(); });
      if (!r.fecha || !r.desc || !r.resp) { M.toast('Complete fecha, descripción y responsable'); return; }
      if (r.fecha > M.today()) { M.toast('La fecha no puede ser futura'); return; }
      var L = all();
      if (editId) { L = L.map(function (x) { return x.id === editId ? Object.assign({}, x, r, { editado: new Date().toISOString() }) : x; }); M.toast('Registro actualizado'); }
      else { r.id = M.uid(); r.creado = new Date().toISOString(); L.push(r); M.toast('Registro guardado'); }
      M.store.set('bitacora', L); resetForm(); draw();
    });
    M.$('#bcancel', main).addEventListener('click', resetForm);
    main.addEventListener('click', function (e) {
      var b;
      if ((b = e.target.closest('[data-ed]'))) { var r = all().find(function (x) { return x.id === b.dataset.ed; }); if (!r) return; CAMPOS_B.forEach(function (c) { form[c[0]].value = r[c[0]] || ''; }); editId = r.id; M.$('#bft', main).textContent = 'Editar registro del ' + M.fmtFecha(r.fecha); M.$('#bsv', main).textContent = 'Guardar cambios'; M.$('#bcancel', main).style.display = ''; form.scrollIntoView({ behavior: 'smooth' }); }
      else if ((b = e.target.closest('[data-rm]'))) { M.confirmar('¿Eliminar este registro de la bitácora? Esta acción no se puede deshacer (salvo desde un respaldo).', function () { M.store.set('bitacora', all().filter(function (x) { return x.id !== b.dataset.rm; })); draw(); M.toast('Registro eliminado'); }, 'Eliminar'); }
    });
    M.$('#bq', main).addEventListener('input', function (e) { f.q = e.target.value; draw(); });
    M.$('#bt', main).addEventListener('change', function (e) { f.tipo = e.target.value; draw(); });
    M.$('#bCsv', main).addEventListener('click', function () { M.download('Bitacora_Modix_BigMeter_V4_' + M.today() + '.csv', M.toCSV([CAMPOS_B.map(function (c) { return c[1]; })].concat(all().map(function (r) { return CAMPOS_B.map(function (c) { return r[c[0]] || ''; }); }))), 'text/csv'); });
    M.$('#bBk', main).addEventListener('click', function () { M.backupAll(['bitacora']); });
    M.$('#bRs', main).addEventListener('click', function () { M.restoreAll(['bitacora'], draw); });
    draw();
  });

  /* =========================== Datos por verificar =========================== */
  var VCATS = [['POR VERIFICAR', 'amber', 'Dato que debe comprobarse físicamente en el equipo instalado.'], ['OFICIAL MODIX', 'red', 'Dato documentado por Modix para la V4.'], ['OFICIAL DUET3D', 'blue', 'Dato de la documentación oficial de Duet3D.'], ['OFICIAL DEL COMPONENTE', 'outline', 'Dato del fabricante del componente.'], ['RECOMENDACIÓN ACP PROPUESTA', 'green', 'Propuesta de la División; no es una política institucional aprobada.'], ['OPCIONAL', 'purple', 'Accesorio u opción que puede no estar instalada.'], ['TÉCNICO AUTORIZADO', 'orange', 'Solo debe comprobarlo o modificarlo el técnico autorizado.']];
  M.route(/^\/verificar$/, function (main) {
    var st = M.store.get('ver.estado', {}), f = { cat: '', q: '', pend: false };
    main.innerHTML = '<div class="page wide">' + head([['Datos por verificar']], 'Control de datos', 'flag', 'Datos por verificar en el equipo',
      'Datos de la impresora instalada que deben confirmarse antes de considerarlos definitivos. Marque cada dato como revisado, anote el valor encontrado y sus observaciones, y exporte el resultado.',
      '<button class="btn sm" id="vCsv">' + I('download', 'sm') + ' Exportar CSV</button><button class="btn sm" id="vBk">' + I('save', 'sm') + ' Respaldo JSON</button><button class="btn sm" id="vRs">' + I('upload', 'sm') + ' Restaurar</button><button class="btn sm" data-print>' + I('print', 'sm') + ' Imprimir</button>') +
      '<div class="card" style="margin-bottom:14px"><h4>Categorías</h4><div class="legend-tags">' + VCATS.map(function (c) { return '<span><span class="badge ' + c[1] + '">' + c[0] + '</span>' + esc(c[2]) + '</span>'; }).join('') + '</div></div>' +
      '<div class="toolbar"><div class="search-box">' + I('search', 'sm') + '<input class="input" id="vq" type="search" placeholder="Buscar dato" aria-label="Buscar dato"></div><label class="check"><input type="checkbox" id="vp"> Solo pendientes</label><span class="badge" id="vcount"></span></div>' +
      '<div class="chips" id="vc"><button class="chip active" data-v="">Todas</button>' + VCATS.map(function (c) { var n = M.vers.filter(function (v) { return v.cat === c[0]; }).length; return n ? '<button class="chip" data-v="' + esc(c[0]) + '">' + esc(c[0]) + ' <span class="n">' + n + '</span></button>' : ''; }).join('') + '</div><div id="vl"></div></div>';
    function draw() {
      var q = M.norm(f.q), rev = M.vers.filter(function (v) { return st[v.id] && st[v.id].rev; }).length;
      M.$('#vcount', main).textContent = rev + ' de ' + M.vers.length + ' revisados';
      var L = M.vers.filter(function (v) { return (!f.cat || v.cat === f.cat) && (!f.pend || !(st[v.id] && st[v.id].rev)) && (!q || M.norm(v.dato + ' ' + (v.doc || '') + ' ' + (v.como || '')).indexOf(q) >= 0); });
      var p = M.params().v;
      M.$('#vl', main).innerHTML = L.length ? '<div class="tbl-wrap"><table class="tbl"><thead><tr><th style="width:40px">Rev.</th><th>Dato</th><th>Categoría</th><th>Documentación</th><th>Cómo verificar</th><th style="min-width:200px">Valor encontrado y observaciones</th></tr></thead><tbody>' + L.map(function (v) {
        var s = st[v.id] || {}, cat = VCATS.find(function (c) { return c[0] === v.cat; }) || VCATS[0];
        return '<tr id="v-' + esc(v.id) + '"' + (p === v.id ? ' style="outline:2px solid var(--brand)"' : '') + '><td><input type="checkbox" data-rev="' + esc(v.id) + '"' + (s.rev ? ' checked' : '') + ' aria-label="Marcar revisado" style="width:18px;height:18px;accent-color:var(--ok)">' + (s.rev ? '<div class="small muted">' + M.fmtFecha(s.rev) + '</div>' : '') + '</td>' +
          '<td><b>' + esc(v.dato) + '</b>' + (v.cap && M.capById[v.cap] ? '<br><a class="small" href="#/cap/' + esc(v.cap) + '">Cap. ' + M.capById[v.cap].n + '</a>' : '') + '</td><td><span class="badge ' + cat[1] + '">' + esc(v.cat) + '</span></td><td class="small">' + M.md(v.doc || '') + '</td><td class="small">' + M.md(v.como || '') + '</td>' +
          '<td><input class="input" data-val="' + esc(v.id) + '" placeholder="Valor encontrado" value="' + esc(s.val || '') + '" style="margin-bottom:4px"><textarea class="input" data-obs="' + esc(v.id) + '" placeholder="Observaciones" style="min-height:44px">' + esc(s.obs || '') + '</textarea></td></tr>';
      }).join('') + '</tbody></table></div>' : '<div class="empty-state">Sin datos con ese filtro.</div>';
    }
    function save() { M.store.set('ver.estado', st); }
    main.addEventListener('change', function (e) {
      var t = e.target;
      if (t.dataset.rev) { st[t.dataset.rev] = Object.assign({}, st[t.dataset.rev], { rev: t.checked ? M.today() : '' }); save(); draw(); }
      else if (t.dataset.val) { st[t.dataset.val] = Object.assign({}, st[t.dataset.val], { val: t.value }); save(); M.toast('Valor guardado'); }
      else if (t.dataset.obs) { st[t.dataset.obs] = Object.assign({}, st[t.dataset.obs], { obs: t.value }); save(); M.toast('Observación guardada'); }
      else if (t.id === 'vp') { f.pend = t.checked; draw(); }
    });
    M.$('#vq', main).addEventListener('input', function (e) { f.q = e.target.value; draw(); });
    M.$('#vc', main).addEventListener('click', function (e) { var b = e.target.closest('.chip'); if (!b) return; f.cat = b.dataset.v; M.$$('#vc .chip', main).forEach(function (c) { c.classList.toggle('active', c === b); }); draw(); });
    M.$('#vCsv', main).addEventListener('click', function () { M.download('Datos_por_verificar_Modix_' + M.today() + '.csv', M.toCSV([['Id', 'Dato', 'Categoría', 'Documentación', 'Cómo verificar', 'Capítulo', 'Revisado', 'Valor encontrado', 'Observaciones']].concat(M.vers.map(function (v) { var s = st[v.id] || {}; return [v.id, v.dato, v.cat, M.plain(v.doc || ''), M.plain(v.como || ''), v.cap || '', s.rev || '', s.val || '', s.obs || '']; }))), 'text/csv'); });
    M.$('#vBk', main).addEventListener('click', function () { M.backupAll(['ver.']); });
    M.$('#vRs', main).addEventListener('click', function () { M.restoreAll(['ver.'], function () { st = M.store.get('ver.estado', {}); draw(); }); });
    draw();
    var pv = M.params().v; if (pv) setTimeout(function () { var r = document.getElementById('v-' + pv); if (r) r.scrollIntoView({ block: 'center' }); }, 60);
  });

  /* =========================== Listas de verificación =========================== */
  M.route(/^\/checklists$/, function (main) {
    var p = M.params();
    main.innerHTML = '<div class="page">' + head([['Listas de verificación']], 'Operación', 'checkSq', 'Listas de verificación', M.checklists.length + ' listas para antes, durante y después de imprimir, y para situaciones especiales. Lo marcado se guarda en este navegador; use «Reiniciar» para empezar de nuevo.', '<button class="btn sm" data-print>' + I('print', 'sm') + ' Imprimir</button><a class="btn sm" href="documentos/Checklist_Operacion.pdf" target="_blank" rel="noopener">' + I('file', 'sm') + ' Versión PDF</a>') +
      M.checklists.map(function (c) { return '<section class="sec" id="l-' + esc(c.id) + '"><h2><span class="t">' + esc(c.t) + '</span>' + (c.grupo ? '<span class="badge">' + esc(c.grupo) + '</span>' : '') + '</h2>' + M.checklistHTML('lista.' + c.id, c.items || [], c.t) + '</section>'; }).join('') + '</div>';
    if (p.l) setTimeout(function () { var s = document.getElementById('l-' + p.l); if (s) s.scrollIntoView({ block: 'start' }); }, 60);
  });

  /* =========================== Simulación educativa de Duet Web Control =========================== */
  M.mods.dwc = function (el) {
    var TABS = [
      ['dash', 'Dashboard', 'gauge', 'Panel principal: estado, posición de los ejes, temperaturas de las herramientas, movimiento manual y macros.'],
      ['console', 'Console', 'terminal', 'Consola: envío de comandos G-code y registro de respuestas y mensajes del firmware.'],
      ['jobs', 'Jobs', 'file', 'Archivos de trabajo (G-code) en la tarjeta SD: subir, simular, imprimir, renombrar o borrar.'],
      ['macros', 'Macros', 'list', 'Carpeta /macros: macros oficiales de Modix (calibraciones, carga de filamento, etc.).'],
      ['system', 'System', 'folder', 'Carpeta /sys: archivos de configuración (config.g, homeall.g, bed.g…). Solo técnico autorizado.'],
      ['hmap', 'Height Map', 'grid', 'Mapa de alturas de la cama generado por la compensación (G29).'],
      ['settings', 'Settings', 'sliders', 'Ajustes de la interfaz y de la máquina (General / Machine-Specific), incluida la información del firmware.']
    ];
    var PINS = {
      dash: [['Estado de la máquina', 'Indica si está inactiva (Idle), imprimiendo, en pausa, «Halted», etc. En la simulación siempre muestra «Idle».'], ['Posición de los ejes', 'Muestra X, Y, U (cabezal T1) y Z. Si no se ha hecho referencia (Home), los valores no son confiables.'], ['Herramientas y temperaturas', 'T0 y T1 con temperatura actual, activa y en espera. La cama de la BIG-Meter se gobierna con un controlador Autonics externo según Modix: su presencia en DWC depende de config.g {VERIFICAR}.'], ['Movimiento manual', 'Botones de desplazamiento y «Home». Mover ejes solo con la zona libre y bajo supervisión.'], ['Macros', 'Accesos directos a las macros de /macros, organizados por carpetas.']],
      console: [['Línea de comando', 'Aquí se escriben los comandos (p. ej. `M115`). En la máquina real se ejecutan al pulsar Enviar.'], ['Registro', 'Respuestas del firmware, advertencias y errores con fecha y hora.']],
      jobs: [['Lista de archivos', 'Archivos .gcode en /gcodes. Menú contextual: imprimir, simular, descargar, renombrar, borrar.'], ['Subir G-code', 'Botón «Upload G-Code File(s)» para transferir el archivo laminado.']],
      macros: [['Carpetas de macros', 'Modix organiza sus macros en carpetas (calibración, filamento, etc.). Ejecutar una macro equivale a enviar `M98 P"…"`.']],
      system: [['Archivos del sistema', 'config.g y demás archivos de /sys. Editar o borrar puede dejar la máquina inoperativa: respaldar antes y solo técnico autorizado.']],
      hmap: [['Mapa 3D', 'Representación de heightmap.csv. Use el módulo «malla de nivelación» de este manual para aprender a interpretarlo.']],
      settings: [['Información del firmware', 'En Settings › General / Machine-Specific se consultan las versiones de firmware, DWC y placas. Equivale a `M115`.']]
    };
    var log = ['[SIMULACIÓN] Duet Web Control educativo. Nada de lo que haga aquí llega a una impresora.'];
    var tab = 'dash', pin = null;
    function panel(t, i, inner) { return '<div class="dwc-panel"><span class="pin" data-pin="' + i + '" title="Explicación" role="button" tabindex="0" aria-label="Explicación ' + (i + 1) + '">' + (i + 1) + '</span><h5>' + t + '</h5>' + inner + '</div>'; }
    function body() {
      if (tab === 'dash') return panel('Machine Status', 0, '<table><tr><th>Estado</th><td><span class="dwc-st" style="background:#2E7D32;color:#fff;border-radius:4px;padding:0 6px">Idle</span></td></tr></table>') +
        panel('Axes', 1, '<table><tr><th>X</th><th>Y</th><th>U</th><th>Z</th></tr><tr><td>—</td><td>—</td><td>—</td><td>—</td></tr></table><p class="small" style="margin:6px 0 0;color:#9FB3C8">Sin referencia (Home) en la simulación.</p>') +
        panel('Tools', 2, '<table><tr><th>Herramienta</th><th>Actual</th><th>Activa</th><th>Espera</th></tr><tr><td>T0 (delantero)</td><td>24 °C</td><td>0</td><td>0</td></tr><tr><td>T1 (trasero)</td><td>24 °C</td><td>0</td><td>0</td></tr></table>') +
        panel('Machine Movement', 3, '<div class="dwc-btns"><button data-sim="G28">Home All</button><button data-sim="G91 G1 X10">X+10</button><button data-sim="G91 G1 Y10">Y+10</button><button data-sim="G91 G1 Z5">Z+5</button></div>') +
        panel('Macros', 4, '<div class="dwc-btns"><button data-sim="M98 P&quot;/macros/…&quot;">Calibration</button><button data-sim="M98 P&quot;/macros/…&quot;">Filament</button></div>');
      if (tab === 'console') return panel('Console', 0, '<div class="dwc-in"><input id="dwcIn" placeholder="Escriba un comando, p. ej. M115" aria-label="Comando simulado"><div class="dwc-btns"><button id="dwcSend">Send</button></div></div>') + panel('Log', 1, '<div class="dwc-console" id="dwcLog">' + esc(log.join('\n')) + '</div>');
      if (tab === 'jobs') return panel('G-Code Files', 0, '<table><tr><th>Nombre</th><th>Tamaño</th></tr><tr><td>ejemplo_pieza.gcode</td><td>—</td></tr></table>') + panel('Upload', 1, '<div class="dwc-btns"><button data-sim="upload">Upload G-Code File(s)</button></div>');
      if (tab === 'macros') return panel('Macros', 0, '<table><tr><th>Carpeta o archivo</th></tr><tr><td>📁 Calibration</td></tr><tr><td>📁 Filament</td></tr><tr><td class="small" style="color:#9FB3C8">Nombres reales: ver capítulo 33 ' + M.tag('VERIFICAR') + '</td></tr></table>');
      if (tab === 'system') return panel('System Files', 0, '<table><tr><th>Archivo</th></tr><tr><td>config.g</td></tr><tr><td>homeall.g</td></tr><tr><td>bed.g</td></tr><tr><td>…</td></tr></table>');
      if (tab === 'hmap') return panel('Height Map', 0, '<p class="small" style="margin:0">Vea el módulo interactivo de malla en el capítulo 12.</p><div class="dwc-btns" style="margin-top:6px"><button data-go="#/cap/calibracion">Abrir capítulo 12</button></div>');
      return panel('Firmware', 0, '<table><tr><th>Elemento</th><th>Versión</th></tr><tr><td>Placa</td><td>Duet 2 WiFi + Duex 5</td></tr><tr><td>Firmware</td><td>' + M.tag('VERIFICAR') + ' (soportado: 3.5.3)</td></tr><tr><td>DWC</td><td>' + M.tag('VERIFICAR') + '</td></tr></table>');
    }
    function draw() {
      var t = TABS.find(function (x) { return x[0] === tab; });
      el.innerHTML = '<div class="sim-banner">' + I('alert', 'sm') + ' SIMULACIÓN EDUCATIVA: no se conecta a la impresora ni envía comandos. Pulse los números para ver la explicación.</div>' +
        '<div class="dwc"><div class="dwc-top"><span class="dwc-name">BIG-Meter V4</span><span class="dwc-st">Idle</span><span class="small" style="color:#9FB3C8">Duet Web Control (representación)</span><button class="dwc-estop" data-sim="M112">EMERGENCY STOP</button></div>' +
        '<div class="dwc-body"><nav class="dwc-nav" aria-label="Menú de DWC simulado">' + TABS.map(function (x) { return '<button class="' + (x[0] === tab ? 'on' : '') + '" data-tab="' + x[0] + '">' + I(x[2], 'sm') + x[1] + '</button>'; }).join('') + '</nav><div class="dwc-main">' + body() + '</div></div></div>' +
        '<div class="dwc-explain card"><b>' + esc(t[1]) + ':</b> ' + esc(t[3]) + (pin != null && PINS[tab][pin] ? '<div class="callout info" style="margin:10px 0 0"><div class="ico">' + I('info', 'sm') + '</div><div><b class="sig">' + (pin + 1) + '. ' + esc(PINS[tab][pin][0]) + '</b><div>' + M.md(PINS[tab][pin][1]) + '</div></div></div>' : '') + '</div>';
    }
    function simCmd(c) {
      c = String(c || '').trim(); if (!c) return;
      var code = (c.toUpperCase().match(/^([GM]\d+)/) || [])[1], g = code && M.gcodeById[code];
      log.push('> ' + c, '[SIMULACIÓN] No enviado. ' + (g ? code + ': ' + M.plain(g.n) + ' — riesgo ' + g.riesgo + '. ' + M.plain(g.res || '') : 'Comando sin ficha en este manual.'));
      if (tab !== 'console') { M.toast('Simulación: «' + c + '» no se envía a ninguna impresora'); }
    }
    el.addEventListener('click', function (e) {
      var b;
      if ((b = e.target.closest('[data-tab]'))) { tab = b.dataset.tab; pin = null; draw(); }
      else if ((b = e.target.closest('[data-pin]'))) { pin = +b.dataset.pin; draw(); }
      else if ((b = e.target.closest('[data-go]'))) { location.hash = b.dataset.go; }
      else if ((b = e.target.closest('[data-sim]'))) { var c = b.dataset.sim; if (c === 'M112') { M.modal({ title: 'Paro de emergencia (simulado)', body: M.callout('peligro', 'En DWC real, **EMERGENCY STOP** envía `M112`: detiene de inmediato motores y calentadores y deja el firmware en estado detenido; luego hay que reiniciar (`M999` o el botón Reset). Úselo solo ante una emergencia real. En esta simulación no ocurre nada.') + '<p><a href="#/cap/seguridad" data-close>Ver diferencias entre pausa, cancelación, paro y aislamiento eléctrico</a></p>' }); return; } simCmd(c === 'upload' ? 'Subida de archivo' : c); if (tab === 'console') draw(); }
      else if (e.target.id === 'dwcSend') { var inp = $('#dwcIn', el); simCmd(inp.value); draw(); var ni = $('#dwcIn', el); if (ni) ni.focus(); }
    });
    el.addEventListener('keydown', function (e) { if (e.target.id === 'dwcIn' && e.key === 'Enter') { simCmd(e.target.value); draw(); var ni = $('#dwcIn', el); if (ni) ni.focus(); } else if (e.target.dataset && e.target.dataset.pin != null && (e.key === 'Enter' || e.key === ' ')) { pin = +e.target.dataset.pin; draw(); e.preventDefault(); } });
    draw();
  };

  /* =========================== Intérprete educativo de la malla de nivelación =========================== */
  M.mods.heightmap = function (el) {
    var N = 9, data = null, preset = 'plana';
    function gen(tipo) {
      var g = [], r = function (s) { var x = Math.sin(s * 12.9898) * 43758.5453; return x - Math.floor(x); };
      for (var j = 0; j < N; j++) { var row = []; for (var i = 0; i < N; i++) {
        var u = i / (N - 1) - 0.5, v = j / (N - 1) - 0.5, z = 0, n = (r(i * 31 + j * 7 + 1) - 0.5) * 0.03;
        if (tipo === 'plana') z = n; else if (tipo === 'inclinada') z = 0.45 * u + 0.15 * v + n; else if (tipo === 'combada') z = -0.35 * (1 - 4 * (u * u + v * v)) + n; else if (tipo === 'esquina') z = 0.5 * Math.max(0, u + v) * Math.max(0, u + v) * 2 + n; else if (tipo === 'ruido') z = (r(i * 13 + j * 17) - 0.5) * 0.25;
        row.push(+z.toFixed(3)); } g.push(row); }
      return g;
    }
    function col(z, lo, hi) {
      var t = hi > lo ? (z - lo) / (hi - lo) : 0.5, stops = [[46, 91, 255], [70, 199, 240], [76, 194, 119], [245, 211, 59], [240, 138, 36], [224, 38, 47]];
      var p = t * (stops.length - 1), k = Math.min(stops.length - 2, Math.floor(p)), f = p - k, a = stops[k], b = stops[k + 1];
      return 'rgb(' + [0, 1, 2].map(function (c) { return Math.round(a[c] + (b[c] - a[c]) * f); }).join(',') + ')';
    }
    function stats(g) { var v = [].concat.apply([], g).filter(function (x) { return x != null && !isNaN(x); }); var mn = Math.min.apply(null, v), mx = Math.max.apply(null, v), me = v.reduce(function (a, b) { return a + b; }, 0) / v.length; var sd = Math.sqrt(v.reduce(function (a, b) { return a + (b - me) * (b - me); }, 0) / v.length); return { mn: mn, mx: mx, me: me, sd: sd, rg: mx - mn, n: v.length }; }
    function diagnose(g, s) {
      var rows = g.length, cols = g[0].length, left = 0, right = 0, front = 0, back = 0, mid = 0, edge = 0, cl = 0, ce = 0;
      g.forEach(function (r, j) { r.forEach(function (z, i) { if (z == null) return; if (i < cols / 3) left += z; if (i >= cols * 2 / 3) right += z; if (j < rows / 3) front += z; if (j >= rows * 2 / 3) back += z; var c = Math.abs(i - (cols - 1) / 2) <= cols / 4 && Math.abs(j - (rows - 1) / 2) <= rows / 4; if (c) { mid += z; cl++; } else { edge += z; ce++; } }); });
      var dx = Math.abs(right - left) / (rows * cols / 3), dy = Math.abs(back - front) / (rows * cols / 3), bow = cl && ce ? (mid / cl - edge / ce) : 0, out = [];
      if (Math.max(dx, dy) > 0.12) out.push(['advertencia', 'El patrón muestra un **plano inclinado** (un lado más alto que el opuesto). Antes de confiar en la compensación, ejecute la calibración de inclinación (**Bed Tilt**, `G32`) y vuelva a medir la malla.']);
      if (Math.abs(bow) > 0.12) out.push(['precaucion', 'El centro está ' + (bow < 0 ? 'más bajo' : 'más alto') + ' que los bordes (cama **combada**). La compensación de malla puede corregir parte del efecto; si la diferencia es grande, revise la superficie y la temperatura de medición y consulte al técnico.']);
      if (s.sd > 0.06 && !out.length) out.push(['precaucion', 'Variación **irregular** sin patrón claro: puede deberse a suciedad bajo la sonda o en la superficie, a la sonda o a una superficie dañada. Limpie, repita la medición y compare.']);
      if (!out.length) out.push(['ok', 'Superficie **uniforme** dentro del rango del ejemplo. La compensación de malla trabajará sobre correcciones pequeñas.']);
      out.push(['info', 'Los criterios de esta simulación son educativos {ACP}. Los valores de aceptación de su equipo deben confirmarse con la documentación de Modix y el técnico {VERIFICAR}.']);
      return out;
    }
    function parseCSV(txt) {
      var lines = txt.split(/\r?\n/).map(function (l) { return l.trim(); }).filter(Boolean), rows = [];
      lines.forEach(function (l) { if (/[a-df-z]/i.test(l.replace(/e-?\d/gi, ''))) return; var nums = l.split(/[,;\t]/).map(function (x) { x = x.trim(); return x === '' ? null : +x; }); if (nums.length > 2 && nums.every(function (x) { return x === null || !isNaN(x); })) rows.push(nums); });
      var w = rows.length ? Math.max.apply(null, rows.map(function (r) { return r.length; })) : 0;
      return rows.length > 1 && w > 1 ? rows.map(function (r) { while (r.length < w) r.push(null); return r.map(function (x) { return x === 0 && false ? null : x; }); }) : null;
    }
    function draw() {
      var g = data || gen(preset), s = stats(g), cols = g[0].length;
      el.innerHTML = '<div class="sim-banner">' + I('alert', 'sm') + ' SIMULACIÓN EDUCATIVA: mapas de ejemplo generados por el manual. No lee datos de la impresora.</div>' +
        '<div class="hm"><div><div class="chips" style="margin-top:0">' + [['plana', 'Superficie uniforme'], ['inclinada', 'Plano inclinado'], ['combada', 'Centro hundido'], ['esquina', 'Esquina alta'], ['ruido', 'Mediciones irregulares']].map(function (x) { return '<button class="chip' + (!data && preset === x[0] ? ' active' : '') + '" data-p="' + x[0] + '">' + x[1] + '</button>'; }).join('') + (data ? '<button class="chip active">Archivo pegado</button>' : '') + '</div>' +
        '<div class="hm-grid" style="grid-template-columns:repeat(' + cols + ',1fr)" role="img" aria-label="Mapa de alturas de ejemplo">' + g.slice().reverse().map(function (r) { return r.map(function (z) { return '<div style="background:' + (z == null ? 'var(--surface-3)' : col(z, s.mn, s.mx)) + '" title="' + (z == null ? 'sin medición' : z.toFixed(3) + ' mm') + '">' + (z == null ? '' : z.toFixed(2)) + '</div>'; }).join(''); }).join('') + '</div>' +
        '<div class="small muted" style="display:flex;justify-content:space-between;margin-top:4px"><span>Frente de la cama (abajo) · vista superior</span><span>Atrás (arriba)</span></div></div>' +
        '<div><div class="hm-legend"></div><div class="hm-scale"><span>' + s.mn.toFixed(3) + '</span><span>mm</span><span>' + s.mx.toFixed(3) + '</span></div>' +
        '<div class="hm-stats"><div><small>Mínimo</small><b>' + s.mn.toFixed(3) + '</b></div><div><small>Máximo</small><b>' + s.mx.toFixed(3) + '</b></div><div><small>Rango (máx − mín)</small><b>' + s.rg.toFixed(3) + '</b></div><div><small>Desviación estándar</small><b>' + s.sd.toFixed(3) + '</b></div></div>' +
        diagnose(g, s).map(function (x) { return M.callout(x[0], x[1]); }).join('') +
        '<details style="margin-top:8px"><summary class="small" style="cursor:pointer">Visualizar un heightmap.csv propio (local)</summary><p class="small muted">Pegue el contenido del archivo heightmap.csv descargado desde DWC (Files › System). Se procesa solo en este navegador; el manual no se conecta a la impresora.</p><textarea class="input" id="hmIn" style="min-height:90px;font-family:var(--mono);font-size:.78rem"></textarea><div class="btn-row" style="margin-top:6px"><button class="btn sm" id="hmGo">Visualizar</button>' + (data ? '<button class="btn sm" id="hmClr">Volver a los ejemplos</button>' : '') + '</div></details></div></div>';
    }
    el.addEventListener('click', function (e) {
      var b = e.target.closest('[data-p]'); if (b) { preset = b.dataset.p; data = null; draw(); return; }
      if (e.target.id === 'hmGo') { var g = parseCSV($('#hmIn', el).value); if (!g) { M.toast('No se reconocieron filas numéricas en el texto pegado'); return; } data = g; draw(); }
      if (e.target.id === 'hmClr') { data = null; draw(); }
    });
    draw();
  };

  /* =========================== Animación de los modos IDEX =========================== */
  M.mods['idex-modos'] = function (el) {
    var MODOS = (M.idexModos && M.idexModos.length) ? M.idexModos : [
      { id: 't0', t: 'Solo cabezal principal (T0)', act: ['t0'], doc: true, d: 'Imprime T0 (delantero, eje Y). T1 permanece estacionado en el extremo trasero de la viga.' },
      { id: 't1', t: 'Solo cabezal secundario (T1)', act: ['t1'], doc: true, d: 'Imprime T1 (trasero, eje U). T0 permanece estacionado en el extremo delantero.' },
      { id: 'dual', t: 'Dos materiales o soporte', act: ['t0', 't1'], alt: true, doc: true, d: 'Los cabezales se alternan con cambios de herramienta: el que no imprime se estaciona. Se usa para dos colores, dos materiales o material de soporte (p. ej. soluble).' },
      { id: 'dup', t: 'Duplicación / espejo', act: [], doc: false, d: 'Modo en que ambos cabezales imprimen a la vez copias iguales o simétricas. No se encontró documentación de Modix que lo respalde para la BIG-Meter V4 con Duet 2 {VERIFICAR}: no se presenta como disponible.' }
    ];
    var modo = MODOS[0], raf = null, t0 = performance.now(), playing = true;
    function svg() {
      return '<svg viewBox="0 0 420 300" role="img" aria-label="Vista superior esquemática de la viga X con los cabezales T0 y T1"><defs><pattern id="hg" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M10 0H0V10" fill="none" stroke="currentColor" stroke-opacity=".08"/></pattern></defs>' +
        '<rect x="40" y="30" width="340" height="240" rx="6" fill="url(#hg)" stroke="currentColor" stroke-opacity=".35"/>' +
        '<text x="210" y="290" text-anchor="middle" font-size="11" fill="currentColor" opacity=".7">FRENTE (puertas)</text><text x="210" y="22" text-anchor="middle" font-size="11" fill="currentColor" opacity=".7">ATRÁS</text>' +
        '<text x="22" y="154" font-size="11" fill="currentColor" opacity=".7" transform="rotate(-90 22 154)">IZQUIERDA</text>' +
        '<g id="ia-print"></g><g id="ia-beam"><rect x="-6" y="34" width="12" height="232" rx="3" fill="var(--graphite)"/><text x="0" y="48" text-anchor="middle" font-size="9" fill="#fff">X</text>' +
        '<g id="ia-t1"><rect x="-17" y="0" width="34" height="26" rx="4" fill="var(--info)"/><text x="0" y="17" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">T1</text></g>' +
        '<g id="ia-t0"><rect x="-17" y="0" width="34" height="26" rx="4" fill="var(--brand)"/><text x="0" y="17" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">T0</text></g></g>' +
        '<text x="392" y="60" font-size="10" fill="currentColor" opacity=".75">U</text><text x="392" y="250" font-size="10" fill="currentColor" opacity=".75">Y</text></svg>';
    }
    function frame(now) {
      if (!document.body.contains(el)) { cancelAnimationFrame(raf); return; }
      var s = (now - t0) / 1000, beam = $('#ia-beam', el); if (!beam) return;
      var x = 210 + Math.sin(s * 0.9) * 120;
      var act = modo.act, cur = modo.alt ? (Math.floor(s / 4) % 2 === 0 ? 't0' : 't1') : act[0];
      var yT0 = 234, yT1 = 40; // estacionados: T0 al frente, T1 atrás (posiciones esquemáticas)
      var scan = (Math.sin(s * 2.3) + 1) / 2;
      if (cur === 't0') yT0 = 160 + scan * 70; if (cur === 't1') yT1 = 50 + scan * 70;
      if (!act.length) { x = 210; yT0 = 234; yT1 = 40; }
      beam.setAttribute('transform', 'translate(' + x.toFixed(1) + ',0)');
      $('#ia-t0', el).setAttribute('transform', 'translate(0,' + yT0.toFixed(1) + ')');
      $('#ia-t1', el).setAttribute('transform', 'translate(0,' + yT1.toFixed(1) + ')');
      $('#ia-t0', el).style.opacity = cur === 't0' ? 1 : .55; $('#ia-t1', el).style.opacity = cur === 't1' ? 1 : .55;
      var st = $('#ia-state', el); if (st) st.innerHTML = act.length ? 'Imprimiendo: <b>' + cur.toUpperCase() + '</b> · estacionado: <b>' + (cur === 't0' ? 'T1 (atrás)' : 'T0 (frente)') + '</b>' : '<b>Modo no documentado: animación desactivada.</b>';
      if (playing) raf = requestAnimationFrame(frame);
    }
    function draw() {
      el.innerHTML = '<div class="sim-banner">' + I('alert', 'sm') + ' ANIMACIÓN EDUCATIVA ESQUEMÁTICA: proporciones y posiciones aproximadas.</div><div class="idexa"><div>' + svg() + '<p class="small" id="ia-state" style="margin-top:6px"></p></div><div>' +
        '<div class="chips" style="margin-top:0;flex-direction:column;align-items:stretch">' + MODOS.map(function (m) { return '<button class="chip' + (m === modo ? ' active' : '') + '" data-m="' + m.id + '" style="justify-content:space-between">' + esc(m.t) + (m.doc ? '' : ' <span class="badge amber">no documentado</span>') + '</button>'; }).join('') + '</div>' +
        M.callout(modo.doc ? 'info' : 'precaucion', modo.d, modo.t) + '<button class="btn sm" id="iaPlay">' + I(playing ? 'pause' : 'play', 'sm') + (playing ? ' Pausar' : ' Reproducir') + '</button>' +
        '<p class="small muted" style="margin-top:10px">La viga (eje X, dos motores) se desplaza de izquierda a derecha; T0 se mueve en el eje Y por la mitad delantera y T1 en el eje U por la mitad trasera. Ambos comparten la viga, por lo que nunca deben cruzarse: el firmware y las macros de cambio de herramienta estacionan el cabezal inactivo.</p></div></div>';
      cancelAnimationFrame(raf); raf = requestAnimationFrame(frame);
    }
    el.addEventListener('click', function (e) {
      var b = e.target.closest('[data-m]'); if (b) { modo = MODOS.find(function (m) { return m.id === b.dataset.m; }); draw(); return; }
      if (e.target.closest('#iaPlay')) { playing = !playing; draw(); }
    });
    draw();
  };

  /* =========================== Finales de carrera: ubicación e intérprete de M119 =========================== */
  M.mods.finales = function (el) {
    var ilus = M.ilustraciones['e-finales-ubicacion'];
    var ejemplo = 'Endstops - X: not stopped, Y: not stopped, Z: not stopped, U: not stopped, Z probe: not stopped';
    function interp(txt) {
      var m = String(txt || '').match(/([A-Za-z][A-Za-z ]*?):\s*(not stopped|at min stop|at max stop|stopped|at min|at max)/gi);
      if (!m) return '<p class="muted small">No se reconoció una respuesta de M119. Ejemplo: <code>' + esc(ejemplo) + '</code></p>';
      return '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Entrada</th><th>Estado</th><th>Interpretación</th></tr></thead><tbody>' + m.map(function (p) {
        var k = p.split(':')[0].trim(), v = p.split(':').slice(1).join(':').trim().toLowerCase(), act = !/not/.test(v);
        var nombre = { X: 'Eje X (viga)', Y: 'Eje Y (cabezal T0)', U: 'Eje U (cabezal T1)', Z: 'Eje Z (cama)', 'Z probe': 'Sonda Z (BLTouch o herramienta activa)' }[k] || k;
        return '<tr><td><b>' + esc(nombre) + '</b></td><td><span class="st ' + (act ? 'pronto' : 'ok') + '">' + (act ? 'ACTIVADO' : 'no activado') + '</span></td><td class="small">' + (act ? 'El sensor indica que el eje está en su tope (o que algo bloquea el sensor). Si el eje NO está en su tope, revise suciedad, obstáculos, cable o conector del sensor.' : 'Estado normal con el eje lejos de su tope. Si el eje SÍ está en el tope y aparece así, el sensor no detecta: revise alineación, cable y conector.') + '</td></tr>';
      }).join('') + '</tbody></table></div>';
    }
    el.innerHTML = '<div class="sim-banner">' + I('alert', 'sm') + ' HERRAMIENTA EDUCATIVA: interpreta el texto que usted pegue. No se conecta a la impresora.</div>' +
      (ilus ? '<figure class="ilus" style="margin-top:0"><div class="ilus-frame"><span class="ilus-lbl">' + M.tag('ILUS') + '</span>' + ilus + '</div><figcaption class="small muted">Ubicación esquemática de los finales de carrera según el cableado oficial de Modix (ver capítulo 30).</figcaption></figure>' : '') +
      '<h4>Intérprete de la respuesta de <code>M119</code></h4><p class="small">Envíe <code>M119</code> en la consola de DWC (operación de solo consulta), copie la respuesta y péguela aquí. Pruebe accionando el sensor con la mano (con los motores en reposo) para ver si cambia de estado.</p>' +
      '<textarea class="input" id="m119" style="font-family:var(--mono);min-height:60px">' + esc(ejemplo) + '</textarea><div class="btn-row" style="margin:8px 0"><button class="btn sm primary" id="m119go">Interpretar</button><button class="copy-btn" data-copy="M119">' + I('copy', 'sm') + ' Copiar M119</button></div><div id="m119out"></div>' +
      M.callout('nota', 'Los nombres exactos que devuelve el firmware dependen de config.g de su máquina (por ejemplo, si U aparece y cómo se nombra la sonda) {VERIFICAR}.');
    var go = function () { $('#m119out', el).innerHTML = interp($('#m119', el).value); };
    $('#m119go', el).addEventListener('click', go); go();
  };
})();
