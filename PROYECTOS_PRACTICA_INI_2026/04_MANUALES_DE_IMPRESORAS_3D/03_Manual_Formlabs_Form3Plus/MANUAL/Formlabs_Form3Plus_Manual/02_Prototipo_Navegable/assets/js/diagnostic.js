/* =====================================================================
   Diagnóstico: asistente por árboles de decisión, biblioteca de códigos
   de error y mensajes, y galería de defectos con filtros por categoría.
   No se conecta con la impresora: el diagnóstico depende de las
   respuestas del usuario.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $, $$, norm } = H;
  const ic = H.icon;
  const D = () => H.diag || { categorias: [], arboles: [] };
  const GRAV = { baja: ['Baja', 'green'], media: ['Media', 'amber'], alta: ['Alta', 'red'] };

  /* ---------- Asistente por árboles ---------- */
  function catalog(el) {
    const d = D();
    el.innerHTML = '<div class="grid c3" style="margin-bottom:16px"><div class="card"><h3>' + ic('search', 'sm') + ' Por síntoma</h3><input class="input" id="dgq" type="search" placeholder="Ej.: no se adhiere, tanque no detectado…" aria-label="Filtrar por síntoma"><p class="small muted" style="margin-top:8px">Filtra los diagnósticos de abajo.</p></div>' +
      '<div class="card"><h3>' + ic('grid', 'sm') + ' Por imagen</h3><p class="small">Compare su pieza con la biblioteca visual de defectos.</p><a class="btn sm" href="#/defectos">' + ic('grid', 'sm') + ' Abrir biblioteca</a></div>' +
      '<div class="card"><h3>' + ic('hash', 'sm') + ' Por mensaje</h3><p class="small">Busque el texto que muestra la pantalla o PreForm.</p><a class="btn sm" href="#/errores">' + ic('hash', 'sm') + ' Códigos y mensajes</a></div></div>' +
      '<div class="diag-cats">' + d.categorias.map((c) => { const ts = d.arboles.filter((t) => t.categoria === c.id); if (!ts.length) return ''; return '<div class="card diag-cat" data-cat="' + esc(c.id) + '"><h3>' + ic(c.icon || 'pulse', 'sm') + esc(c.t) + '</h3><ul>' +
        ts.map((t) => '<li data-k="' + esc(norm(t.titulo + ' ' + (t.sintomas || []).join(' '))) + '"><button type="button" data-tree="' + esc(t.id) + '">' + ic('chevR', 'sm') + esc(t.titulo) + '</button></li>').join('') + '</ul></div>'; }).join('') + '</div>' +
      '<div class="callout notice" style="margin-top:16px"><div class="ico">' + ic('info', 'sm') + '</div><div><b class="sig">AVISO</b><p>El asistente no se conecta con la impresora: sus conclusiones dependen de sus respuestas. Ante humo, olor a quemado, derrame sobre la electrónica o cables dañados, desconecte la alimentación si es seguro hacerlo y avise al responsable.</p></div></div>';
    $('#dgq', el).addEventListener('input', (e) => {
      const q = norm(e.target.value.trim());
      $$('.diag-cat', el).forEach((c) => { let any = false; $$('li', c).forEach((li) => { const ok = !q || q.split(/\s+/).every((t) => li.dataset.k.indexOf(t) >= 0); li.style.display = ok ? '' : 'none'; any = any || ok; }); c.style.display = any ? '' : 'none'; });
    });
  }
  function resultHTML(r) {
    const tipo = r.tipo || 'accion';
    const cls = tipo === 'stop' ? 'stop' : tipo === 'ok' ? 'ok' : tipo === 'escalar' ? 'escalate' : '';
    const g = GRAV[r.gravedad] || null;
    const titles = { stop: 'Detenga el uso', ok: 'Causa identificada', escalar: 'Solicite asistencia', accion: 'Acción recomendada' };
    const vids = (r.videos || []).map((id) => (H.videos || []).find((v) => v.id === id || v.yt === id)).filter(Boolean);
    return '<div class="wiz-result ' + cls + '"><div class="row"><b style="font-size:1.1rem">' + ic(tipo === 'stop' ? 'stop' : tipo === 'ok' ? 'check' : 'alert', 'sm') + ' ' + esc(titles[tipo] || 'Resultado') + '</b>' + (g ? '<span class="badge ' + g[1] + '">Gravedad ' + g[0] + '</span>' : '') + '</div>' +
      (r.causa ? '<p><b>Causa probable:</b> ' + esc(r.causa) + '</p>' : '') + (r.txt ? '<p>' + esc(r.txt) + '</p>' : '') +
      '<dl class="kv">' + [['Comprobación siguiente', r.siguiente], ['Herramientas', r.herr], ['Advertencias', r.adv], ['Cuándo contactar soporte', r.soporte]].filter((x) => x[1]).map((x) => '<div><dt>' + esc(x[0]) + '</dt><dd>' + esc(x[1]) + '</dd></div>').join('') + '</dl>' +
      '<div class="row" style="margin-top:12px">' + (r.proc ? '<a class="btn primary" href="' + esc(H.routeFor(r.proc) || r.proc) + '">' + ic('wrench', 'sm') + ' Ver procedimiento</a>' : '') +
      vids.map((v) => '<a class="btn" href="' + esc(v.url) + '" target="_blank" rel="noopener">' + ic('video', 'sm') + ' ' + esc(v.t) + '</a>').join('') + '</div></div>';
  }
  function runTree(el, t, onBack) {
    let cur = t.inicio || Object.keys(t.nodos)[0]; const trail = [];
    const draw = () => {
      const n = t.nodos[cur];
      let html = '<div class="wizard"><div class="row" style="justify-content:space-between;margin-bottom:10px"><button class="btn sm ghost" data-wz="cat">' + ic('arrowL', 'sm') + ' Todos los diagnósticos</button><span class="badge blue">' + esc(t.titulo) + '</span></div>' +
        '<div class="wiz-trail">' + trail.map((s) => '<span>' + esc(s.q.replace(/^¿|\?$/g, '')) + ': <b>' + esc(s.a) + '</b></span>').join('') + '</div>';
      if (!n) html += '<p class="muted">Nodo «' + esc(cur) + '» no encontrado.</p>';
      else if (n.q) html += '<p class="wiz-q">' + esc(n.q) + '</p>' + (n.ayuda ? '<p class="small muted">' + esc(n.ayuda) + '</p>' : '') + '<div class="wiz-opts">' + n.op.map((o, i) => '<button class="wiz-opt" data-op="' + i + '">' + esc(o.t) + ic('chevR', 'sm') + '</button>').join('') + '</div>';
      else html += resultHTML(n);
      html += '<div class="row" style="margin-top:14px">' + (trail.length ? '<button class="btn sm" data-wz="back">' + ic('arrowL', 'sm') + ' Pregunta anterior</button>' : '') + '<button class="btn sm ghost" data-wz="restart">' + ic('refresh', 'sm') + ' Reiniciar</button></div></div>';
      el.innerHTML = html;
    };
    el.onclick = (e) => {
      const o = e.target.closest('[data-op]');
      if (o) { const n = t.nodos[cur]; const op = n.op[+o.dataset.op]; trail.push({ q: n.q, a: op.t, from: cur }); cur = op.go; draw(); return; }
      const w = e.target.closest('[data-wz]'); if (!w) return;
      if (w.dataset.wz === 'back' && trail.length) { cur = trail.pop().from; draw(); }
      if (w.dataset.wz === 'restart') { trail.length = 0; cur = t.inicio || Object.keys(t.nodos)[0]; draw(); }
      if (w.dataset.wz === 'cat') onBack();
    };
    draw();
  }
  H.registerModule('diagnostico', {
    t: 'Diagnóstico interactivo', icon: 'pulse', href: '#/diagnostico',
    render(el, o) {
      const show = (id) => {
        const t = id && D().arboles.find((x) => x.id === id);
        el.onclick = null;
        if (t) { runTree(el, t, () => { show(null); if (!o.embedded) H.setHash('#/diagnostico'); }); if (!o.embedded) H.setHash('#/diagnostico/' + id); }
        else catalog(el);
      };
      el.addEventListener('click', (e) => { const b = e.target.closest('[data-tree]'); if (b) show(b.dataset.tree); });
      show(o.arbol || null);
    }
  });
  H.route(/^\/diagnostico(?:\/([\w-]+))?$/, (main, m) => {
    main.innerHTML = '<div class="page wide">' + H.pageHead('pulse', 'Capítulo 30', '¿Qué problema presenta la impresora?', 'Elija un síntoma y responda las preguntas. Cada camino termina en una causa probable, su gravedad, la siguiente comprobación, el procedimiento y cuándo pedir soporte.') + '<div class="tool-body"></div></div>';
    H.modules.diagnostico.render($('.tool-body', main), { embedded: false, arbol: m[1] || null });
  });

  /* ---------- Códigos de error y mensajes ---------- */
  const GE = { info: ['Información', 'blue'], aviso: ['Aviso', 'amber'], critico: ['Crítico', 'red'] };
  function errCard(e) {
    const g = GE[e.gravedad] || GE.aviso;
    return '<details class="card err-card" id="err-' + esc(e.id) + '"><summary><span class="badge ' + g[1] + '">' + g[0] + '</span>' + (e.codigo ? '<span class="mono err-code">' + esc(e.codigo) + '</span>' : '') +
      '<span class="err-msg"><b>' + esc(e.mensaje || e.titulo_es) + '</b>' + (e.titulo_es && e.mensaje ? '<small>' + esc(e.titulo_es) + '</small>' : '') + '</span>' + (e.componente ? '<span class="badge outline">' + esc(e.componente) + '</span>' : '') + '</summary>' +
      '<p>' + esc(e.descripcion || '') + '</p><div class="grid c2"><div>' + (e.causas && e.causas.length ? '<h4>Posibles causas</h4>' + H.list(e.causas) : '') + (e.comprobaciones && e.comprobaciones.length ? '<h4>Comprobaciones</h4>' + H.list(e.comprobaciones) : '') + '</div>' +
      '<div>' + (e.solucion && e.solucion.length ? '<h4>Solución autorizada</h4>' + '<ol>' + e.solucion.map((s) => '<li>' + esc(s) + '</li>').join('') + '</ol>' : '') + '</div></div>' +
      (e.detener ? '<div class="callout warning"><div class="ico">' + ic('stop', 'sm') + '</div><div><b class="sig">CUÁNDO DETENER LA IMPRESORA</b><p>' + esc(e.detener) + '</p></div></div>' : '') +
      (e.soporte ? '<div class="callout notice"><div class="ico">' + ic('help', 'sm') + '</div><div><b class="sig">CUÁNDO SOLICITAR SOPORTE</b><p>' + esc(e.soporte) + '</p></div></div>' : '') +
      (e.url ? '<p class="fuente small">Fuente: ' + H.srcLink(e.url, 'artículo oficial de Formlabs') + '</p>' : '') + '</details>';
  }
  H.registerModule('codigos-error', {
    t: 'Códigos de error y mensajes', icon: 'hash', href: '#/errores',
    render(el, o) {
      const E = H.errors || [];
      const comps = Array.from(new Set(E.map((e) => e.componente).filter(Boolean))).sort();
      el.innerHTML = '<div class="row filters"><input class="input mono" type="search" placeholder="Escriba el mensaje o código tal como aparece…" aria-label="Buscar error" style="max-width:420px"><select class="input" style="max-width:220px" aria-label="Componente"><option value="">Todos los componentes</option>' + comps.map((c) => '<option>' + esc(c) + '</option>').join('') + '</select>' +
        H.chips([['', 'Toda gravedad'], ['critico', 'Crítico'], ['aviso', 'Aviso'], ['info', 'Información']], '', 'data-gv') + '<span class="muted small cnt"></span></div><div class="err-list"></div>';
      let gv = '';
      const draw = () => {
        const q = norm($('input', el).value.trim()), c = $('select', el).value;
        const list = E.filter((e) => (!c || e.componente === c) && (!gv || e.gravedad === gv) && (!q || q.split(/\s+/).every((t) => norm([e.codigo, e.mensaje, e.titulo_es, e.descripcion, (e.causas || []).join(' ')].join(' ')).indexOf(t) >= 0)));
        $('.err-list', el).innerHTML = list.map(errCard).join('') || '<div class="empty-state">' + ic('search') + '<p>Sin coincidencias. Revise el texto exacto o use el <a href="#/diagnostico">diagnóstico interactivo</a>.</p></div>';
        $('.cnt', el).textContent = list.length + ' de ' + E.length;
      };
      el.addEventListener('input', draw); el.addEventListener('change', draw);
      el.addEventListener('click', (e) => { const b = e.target.closest('[data-gv]'); if (b) { gv = b.dataset.gv; $$('[data-gv]', el).forEach((x) => x.setAttribute('aria-pressed', x === b)); draw(); } });
      draw();
      if (o.e) setTimeout(() => { const x = document.getElementById('err-' + o.e); if (x) { x.open = true; x.scrollIntoView({ block: 'center' }); x.classList.add('flash'); } }, 80);
    }
  });
  H.toolPage(/^\/errores$/, 'codigos-error', 'hash', 'Capítulo 31', 'Códigos de error y mensajes', 'Mensajes oficiales aplicables a la Form 3+, con causa, componente, gravedad, comprobaciones, solución autorizada y cuándo pedir soporte.');

  /* ---------- Galería de defectos ---------- */
  const CAT = { impresion: 'Impresión', lavado: 'Lavado', curado: 'Curado', diseno: 'Diseño y preparación' };
  function defectDetail(d) {
    H.modal({
      title: d.t, size: 'lg', body: '<div class="grid c2" style="align-items:start">' + (d.img && H.P(d.img) ? H.figure(d.img) : '<div class="card flat center">' + ic('image', 'xl') + '<p class="small muted">Sin imagen</p></div>') +
        '<div><div class="row"><span class="badge blue">' + esc(CAT[d.cat] || d.cat) + '</span>' + H.sevHTML(d.sev || 1) + (d.alias && d.alias.length ? '<span class="small muted">También: ' + esc(d.alias.join(', ')) + '</span>' : '') + '</div><p style="margin-top:10px">' + esc(d.desc || '') + '</p>' +
        (d.reconocer ? '<p><b>Cómo reconocerlo:</b> ' + esc(d.reconocer) + '</p>' : '') + '</div></div>' +
        '<div class="grid c2" style="margin-top:12px"><div>' + (d.causas && d.causas.length ? '<h4>Causas posibles</h4>' + H.list(d.causas) : '') + (d.preform && d.preform.length ? '<h4>Revisar en PreForm</h4>' + H.list(d.preform) : '') + (d.inspeccionar && d.inspeccionar.length ? '<h4>Componentes a inspeccionar</h4>' + H.list(d.inspeccionar) : '') + '</div>' +
        '<div>' + (d.solucion && d.solucion.length ? '<h4>Solución</h4>' + H.list(d.solucion) : '') + (d.prevencion && d.prevencion.length ? '<h4>Prevención</h4>' + H.list(d.prevencion) : '') + (d.prueba ? '<h4>Prueba de verificación</h4><p>' + esc(d.prueba) + '</p>' : '') + '</div></div>' +
        (d.ref ? '<p class="fuente small">Referencia: ' + H.srcLink(d.ref, 'documentación de Formlabs') + '</p>' : '')
    });
  }
  H.registerModule('galeria-defectos', {
    t: 'Biblioteca visual de defectos', icon: 'grid', href: '#/defectos',
    render(el, o) {
      const L = H.defects || [];
      let cat = '';
      el.innerHTML = '<div class="row filters">' + H.chips([['', 'Todos']].concat(Object.keys(CAT).filter((k) => L.some((d) => d.cat === k)).map((k) => [k, CAT[k]])), '', 'data-dc') + '<input class="input" type="search" placeholder="Buscar defecto…" aria-label="Buscar defecto" style="max-width:280px"><span class="muted small cnt"></span></div><div class="grid c3 def-grid" data-gallery></div>';
      const draw = () => {
        const q = norm($('input', el).value.trim());
        const list = L.filter((d) => (!cat || d.cat === cat) && (!q || norm([d.t, (d.alias || []).join(' '), d.desc, d.reconocer].join(' ')).indexOf(q) >= 0));
        $('.def-grid', el).innerHTML = list.map((d) => '<button type="button" class="card defect-card link" data-def="' + esc(d.id) + '">' + (d.img && H.P(d.img) ? H.figure(d.img, { noCaption: true, compact: true }) : '<div class="ph-frame"><div class="ph-placeholder">' + ic('image', 'lg') + '</div></div>') +
          '<div class="body"><div class="row"><span class="badge blue">' + esc(CAT[d.cat] || d.cat) + '</span>' + H.sevHTML(d.sev || 1) + '</div><b>' + esc(d.t) + '</b><p>' + esc((d.desc || '').slice(0, 150)) + '</p></div></button>').join('') || '<p class="muted">Sin defectos para ese filtro.</p>';
        $('.cnt', el).textContent = list.length + ' defectos';
      };
      el.addEventListener('click', (e) => {
        const b = e.target.closest('[data-dc]'); if (b) { cat = b.dataset.dc; $$('[data-dc]', el).forEach((x) => x.setAttribute('aria-pressed', x === b)); draw(); return; }
        const d = e.target.closest('[data-def]'); if (d) { e.preventDefault(); e.stopPropagation(); defectDetail(L.find((x) => x.id === d.dataset.def)); }
      }, true);
      $('input', el).addEventListener('input', draw); draw();
      if (o.d) { const d = L.find((x) => x.id === o.d); if (d) defectDetail(d); }
    }
  });
  H.toolPage(/^\/defectos$/, 'galeria-defectos', 'grid', 'Capítulo 28', 'Biblioteca de defectos de impresión', 'Defectos de SLA/LFS clasificados en fallos de impresión, de lavado, de curado y de diseño: cómo reconocerlos, causas, solución y prevención.');
})();
