/* =====================================================================
   Materiales: selector de resinas, matriz comparativa y asistente de
   lavado y curado con parámetros oficiales por material, versión y
   generación de equipo (sin extrapolar entre resinas).
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $, $$, norm } = H;
  const ic = H.icon;
  const FAM = { general: 'Propósito general', ingenieria: 'Ingeniería', especial: 'Especializados' };
  const mats = () => H.materials || [];
  const post = () => H.post || { lavado: [], curado: [], secado: [] };
  /** ¿La fila de parámetros corresponde a este material? (por id o por nombre) */
  H.matMatch = (row, m) => { const r = norm(row.material); return r === norm(m.id) || r === norm(m.nombre) || r === norm(m.nombre + ' ' + (m.version || '')); };
  H.matById = (id) => mats().find((m) => m.id === id);
  const fmtMin = (n) => n == null || n === '' ? '—' : esc(n) + ' min';
  const link = (u) => u ? '<a class="ext" href="' + esc(u) + '" target="_blank" rel="noopener">Fuente</a>' : '';

  function washRows(m, filter) { return (post().lavado || []).filter((r) => H.matMatch(r, m) && (!filter || filter(r))); }
  function cureRows(m, filter) { return (post().curado || []).filter((r) => H.matMatch(r, m) && (!filter || filter(r))); }
  function dryRows(m) { return (post().secado || []).filter((r) => H.matMatch(r, m)); }

  function washTable(rows) {
    return rows.length ? '<div class="table-wrap"><table class="t"><thead><tr><th>Versión</th><th>Equipo</th><th>Solvente</th><th>Tiempo</th><th>Notas</th></tr></thead><tbody>' +
      rows.map((r) => '<tr><td>' + esc(r.version || '—') + '</td><td>' + esc(r.equipo) + '</td><td>' + esc(r.solvente) + '</td><td><b>' + fmtMin(r.tiempo_min) + '</b></td><td class="small">' + esc(r.notas || '') + ' ' + link(r.fuente) + '</td></tr>').join('') + '</tbody></table></div>' : '<p class="muted small">Sin parámetros oficiales de lavado registrados para este material.</p>';
  }
  function cureTable(rows) {
    return rows.length ? '<div class="table-wrap"><table class="t"><thead><tr><th>Versión</th><th>Equipo</th><th>Temperatura</th><th>Tiempo</th><th>Notas</th></tr></thead><tbody>' +
      rows.map((r) => '<tr><td>' + esc(r.version || '—') + '</td><td>' + esc(r.equipo) + '</td><td><b>' + (r.temp_c != null && r.temp_c !== '' ? esc(r.temp_c) + ' °C' : '—') + '</b></td><td><b>' + fmtMin(r.tiempo_min) + '</b></td><td class="small">' + esc(r.notas || '') + ' ' + link(r.fuente) + '</td></tr>').join('') + '</tbody></table></div>' : '<p class="muted small">Sin parámetros oficiales de curado registrados para este material.</p>';
  }
  H.washTable = washTable; H.cureTable = cureTable;

  function detail(m) {
    const props = (m.propiedades || []).map((p) => '<div><dt>' + esc(p.k) + '</dt><dd>' + esc(p.v) + '</dd></div>').join('');
    const dry = dryRows(m);
    return '<div class="mat-head"><span class="mat-swatch big" style="background:' + esc(m.color || '#888') + '"></span><div><div class="eyebrow">' + esc(FAM[m.familia] || m.familia || '') + '</div><h2>' + esc(m.nombre) + (m.version ? ' <span class="badge blue">' + esc(m.version) + '</span>' : '') + '</h2>' +
      '<p>' + esc(m.descripcion || '') + '</p><div class="row">' + (m.compatible === 'si' ? '<span class="badge green">' + ic('check', 'sm') + ' Compatible con Form 3+</span>' : '<span class="badge amber">Compatibilidad pendiente de confirmar</span>') +
      (m.tds_url ? '<a class="btn sm" href="' + esc(m.tds_url) + '" target="_blank" rel="noopener">' + ic('file', 'sm') + ' TDS</a>' : '') + (m.sds_url ? '<a class="btn sm" href="' + esc(m.sds_url) + '" target="_blank" rel="noopener">' + ic('shield', 'sm') + ' SDS</a>' : '') +
      (m.compra_url ? '<a class="btn sm" href="' + esc(m.compra_url) + '" target="_blank" rel="noopener">' + ic('cart', 'sm') + ' Comprar</a>' : '') + '</div></div>' + (m.img && H.P(m.img) ? '<div class="mat-img">' + H.figure(m.img, { noCaption: true }) + '</div>' : '') + '</div>' +
      '<dl class="kv">' + [['Alturas de capa', (m.alturas_capa_um || []).map((x) => x + ' µm').join(' · ')], ['Tanque', m.tanque], ['Plataforma', m.plataforma], ['Configuración en PreForm', m.preform], ['Solventes autorizados', (m.solventes || []).join(' · ')], ['Secado', m.secado || (dry[0] && dry[0].indicacion)], ['Almacenamiento', m.almacenamiento], ['Vida útil', m.vida_util], ['Precio', m.precio && m.precio.valor != null ? H.priceHTML(m.precio) : 'Precio no publicado o no verificado']]
        .filter((x) => x[1]).map((x) => '<div><dt>' + esc(x[0]) + '</dt><dd>' + (x[0] === 'Precio' ? x[1] : esc(x[1])) + '</dd></div>').join('') + '</dl>' +
      (m.aplicaciones && m.aplicaciones.length ? '<h3>Aplicaciones</h3>' + H.list(m.aplicaciones) : '') +
      '<div class="grid c2"><div>' + (m.ventajas && m.ventajas.length ? '<h3>Ventajas</h3>' + H.list(m.ventajas) : '') + '</div><div>' + (m.limitaciones && m.limitaciones.length ? '<h3>Limitaciones y precauciones</h3>' + H.list(m.limitaciones) : '') + '</div></div>' +
      (props ? '<h3>Propiedades (según TDS)</h3><dl class="kv">' + props + '</dl>' : '') +
      '<h3>Lavado</h3>' + washTable(washRows(m)) + '<h3>Curado</h3>' + cureTable(cureRows(m)) +
      ((m.fuentes || []).length ? '<p class="fuente small">Fuentes: ' + m.fuentes.map((u, i) => '<a class="ext" href="' + esc(u) + '" target="_blank" rel="noopener">[' + (i + 1) + ']</a>').join(' ') + '</p>' : '');
  }

  /* ---------- Selector de resinas ---------- */
  H.registerModule('selector-resinas', {
    t: 'Selector de resinas', icon: 'flask', href: '#/resinas',
    render(el, o) {
      const list = mats();
      if (!list.length) { el.innerHTML = '<p class="muted">Sin datos de materiales.</p>'; return; }
      let cur = o.m || o.material || (list.find((m) => /grey/i.test(m.id)) || list[0]).id, fam = '';
      el.innerHTML = '<div class="row filters">' + H.chips([['', 'Todas']].concat(Object.keys(FAM).filter((k) => list.some((m) => m.familia === k)).map((k) => [k, FAM[k]])), '', 'data-fam') + '</div><div class="mat-layout"><div class="mat-list" role="listbox" aria-label="Resinas"></div><div class="card mat-detail"></div></div>';
      const draw = () => {
        $('.mat-list', el).innerHTML = list.filter((m) => !fam || m.familia === fam).map((m) => '<button type="button" class="' + (m.id === cur ? 'active' : '') + '" data-mat="' + esc(m.id) + '"><span class="mat-swatch" style="background:' + esc(m.color || '#888') + '"></span>' + esc(m.nombre) + (m.version ? ' <span class="small muted">' + esc(m.version) + '</span>' : '') + '</button>').join('');
        const m = H.matById(cur); $('.mat-detail', el).innerHTML = m ? detail(m) : '';
        H.enhance($('.mat-detail', el));
      };
      el.addEventListener('click', (e) => {
        const b = e.target.closest('[data-mat]'); if (b) { cur = b.dataset.mat; draw(); if (!o.embedded) H.setHash('#/resinas?m=' + cur); }
        const f = e.target.closest('[data-fam]'); if (f) { fam = f.dataset.fam; $$('[data-fam]', el).forEach((x) => x.setAttribute('aria-pressed', x === f)); draw(); }
      });
      draw();
    }
  });

  /* ---------- Matriz comparativa ---------- */
  H.registerModule('matriz-materiales', {
    t: 'Matriz comparativa de materiales', icon: 'grid', href: '#/resinas?vista=matriz',
    render(el) {
      const list = mats();
      el.innerHTML = '<p class="small muted">Comparación orientativa basada en la descripción y aplicaciones oficiales de cada resina. Para valores numéricos consulte la TDS de cada material.</p><div class="table-wrap"><table class="t matrix"><thead><tr><th>Material</th><th>Familia</th><th>Uso típico</th><th>Alturas de capa</th><th>Tanque</th><th>Solventes</th></tr></thead><tbody>' +
        list.map((m) => '<tr><td><a href="#/resinas?m=' + esc(m.id) + '"><span class="mat-swatch" style="background:' + esc(m.color || '#888') + '"></span> <b>' + esc(m.nombre) + '</b></a> <span class="small muted">' + esc(m.version || '') + '</span></td><td>' + esc(FAM[m.familia] || '') + '</td><td class="small">' + esc((m.aplicaciones || []).slice(0, 3).join('; ')) + '</td><td class="small">' + esc((m.alturas_capa_um || []).join(', ')) + ' µm</td><td class="small">' + esc(m.tanque || '') + '</td><td class="small">' + esc((m.solventes || []).join(', ')) + '</td></tr>').join('') + '</tbody></table></div>';
    }
  });
  H.route(/^\/resinas$/, (main) => {
    const p = H.params();
    main.innerHTML = '<div class="page wide">' + H.pageHead('flask', 'Capítulo 12', 'Selector de resinas', 'Resinas con compatibilidad confirmada para la Form 3+: aplicaciones, tanque, alturas de capa, lavado, curado, precauciones y documentación oficial.') +
      '<div class="segmented sm" role="tablist"><button role="tab" data-v="sel" aria-selected="' + (p.vista !== 'matriz') + '">' + ic('flask', 'sm') + ' Selector</button><button role="tab" data-v="matriz" aria-selected="' + (p.vista === 'matriz') + '">' + ic('grid', 'sm') + ' Matriz comparativa</button></div><div class="tool-body" style="margin-top:14px"></div></div>';
    const body = $('.tool-body', main);
    const show = (v) => { body.innerHTML = ''; H.modules[v === 'matriz' ? 'matriz-materiales' : 'selector-resinas'].render(body, Object.assign({}, p, { embedded: false })); $$('[data-v]', main).forEach((b) => b.setAttribute('aria-selected', b.dataset.v === v)); };
    main.addEventListener('click', (e) => { const b = e.target.closest('[data-v]'); if (b) { show(b.dataset.v); H.setHash('#/resinas' + (b.dataset.v === 'matriz' ? '?vista=matriz' : '')); } });
    show(p.vista === 'matriz' ? 'matriz' : 'sel');
  });

  /* ---------- Tablas de lavado y curado (con filtro opcional por material) ---------- */
  /* Filtro por material: si el término coincide con un id exacto, solo ese material (así «grey» no incluye Grey Pro);
     si no, coincidencia dentro del nombre («Grey Resin»). */
  function filteredMats(o) { const f = (o.material || '').split(',').map((s) => s.trim()).filter(Boolean); if (!f.length) return mats(); const all = mats(); const ids = all.map((m) => norm(m.id));
    return all.filter((m) => f.some((x) => (ids.indexOf(norm(x)) >= 0 ? norm(x) === norm(m.id) : norm(m.nombre).indexOf(norm(x)) >= 0))); }
  H.filteredMats = filteredMats;
  H.registerModule('tabla-lavado', {
    t: 'Parámetros oficiales de lavado', icon: 'wash', href: '#/posprocesado',
    render(el, o) {
      const ms = filteredMats(o).filter((m) => washRows(m).length);
      el.innerHTML = ms.length ? '<div class="table-wrap"><table class="t"><thead><tr><th>Material</th><th>Versión</th><th>Equipo</th><th>Solvente</th><th>Tiempo</th><th>Notas</th></tr></thead><tbody>' +
        ms.map((m) => washRows(m).map((r, i) => '<tr>' + (i === 0 ? '<td rowspan="' + washRows(m).length + '"><b>' + esc(m.nombre) + '</b></td>' : '') + '<td>' + esc(r.version || '—') + '</td><td>' + esc(r.equipo) + '</td><td>' + esc(r.solvente) + '</td><td><b>' + fmtMin(r.tiempo_min) + '</b></td><td class="small">' + esc(r.notas || '') + ' ' + link(r.fuente) + '</td></tr>').join('')).join('') + '</tbody></table></div>' : '<p class="muted">Sin parámetros registrados.</p>';
    }
  });
  H.registerModule('tabla-curado', {
    t: 'Parámetros oficiales de curado', icon: 'sun', href: '#/posprocesado',
    render(el, o) {
      const ms = filteredMats(o).filter((m) => cureRows(m).length);
      el.innerHTML = ms.length ? '<div class="table-wrap"><table class="t"><thead><tr><th>Material</th><th>Versión</th><th>Equipo</th><th>Temperatura</th><th>Tiempo</th><th>Notas</th></tr></thead><tbody>' +
        ms.map((m) => cureRows(m).map((r, i) => '<tr>' + (i === 0 ? '<td rowspan="' + cureRows(m).length + '"><b>' + esc(m.nombre) + '</b></td>' : '') + '<td>' + esc(r.version || '—') + '</td><td>' + esc(r.equipo) + '</td><td><b>' + (r.temp_c != null && r.temp_c !== '' ? esc(r.temp_c) + ' °C' : '—') + '</b></td><td><b>' + fmtMin(r.tiempo_min) + '</b></td><td class="small">' + esc(r.notas || '') + ' ' + link(r.fuente) + '</td></tr>').join('')).join('') + '</tbody></table></div>' : '<p class="muted">Sin parámetros registrados.</p>';
    }
  });

  /* ---------- Asistente de lavado y curado ---------- */
  H.registerModule('asistente-posprocesado', {
    t: 'Asistente de lavado y curado', icon: 'wash', href: '#/posprocesado',
    render(el, o) {
      const list = mats().filter((m) => washRows(m).length || cureRows(m).length);
      if (!list.length) { el.innerHTML = '<p class="muted">Sin datos de posprocesado.</p>'; return; }
      const st = { mat: o.material && H.matById(o.material) ? o.material : (list.find((m) => /grey/i.test(m.id)) || list[0]).id, ver: '', wash: '', solv: '', cure: '' };
      const uniq = (a) => Array.from(new Set(a.filter(Boolean)));
      const sel = (k, lab, opts, cur) => '<label class="field">' + esc(lab) + '<select class="input" data-k="' + k + '">' + opts.map((x) => '<option value="' + esc(x[0]) + '"' + (x[0] === cur ? ' selected' : '') + '>' + esc(x[1]) + '</option>').join('') + '</select></label>';
      const draw = () => {
        const m = H.matById(st.mat); const W = washRows(m), C = cureRows(m);
        const vers = uniq(W.map((r) => r.version).concat(C.map((r) => r.version)));
        if (st.ver && vers.indexOf(st.ver) < 0) st.ver = '';
        const okV = (r) => !st.ver || !r.version || r.version === st.ver;
        const washEq = uniq(W.filter(okV).map((r) => r.equipo)); if (st.wash && washEq.indexOf(st.wash) < 0) st.wash = '';
        const solvs = uniq(W.filter(okV).filter((r) => !st.wash || r.equipo === st.wash).map((r) => r.solvente)); if (st.solv && solvs.indexOf(st.solv) < 0) st.solv = '';
        const cureEq = uniq(C.filter(okV).map((r) => r.equipo)); if (st.cure && cureEq.indexOf(st.cure) < 0) st.cure = '';
        const allWashEq = ['Form Wash (1.ª gen.)', 'Form Wash (2.ª gen.)', 'Form Wash L', 'Finish Kit / manual'];
        const allCureEq = ['Form Cure (1.ª gen.)', 'Form Cure (2.ª gen.)', 'Form Cure L'];
        const wr = W.filter(okV).filter((r) => (!st.wash || r.equipo === st.wash) && (!st.solv || r.solvente === st.solv));
        const cr = C.filter(okV).filter((r) => !st.cure || r.equipo === st.cure);
        el.innerHTML = '<div class="form-grid">' +
          sel('mat', 'Material', list.map((x) => [x.id, x.nombre]), st.mat) +
          sel('ver', 'Versión del material', [['', vers.length ? 'Todas las versiones publicadas' : 'Sin versión indicada']].concat(vers.map((v) => [v, v])), st.ver) +
          sel('wash', 'Equipo de lavado', [['', 'Cualquiera']].concat(uniq(allWashEq.concat(washEq)).map((x) => [x, x + (washEq.indexOf(x) < 0 ? ' (sin dato oficial)' : '')])), st.wash) +
          sel('solv', 'Solvente', [['', 'Cualquiera']].concat(solvs.map((x) => [x, x])), st.solv) +
          sel('cure', 'Equipo de curado', [['', 'Cualquiera']].concat(uniq(allCureEq.concat(cureEq)).map((x) => [x, x + (cureEq.indexOf(x) < 0 ? ' (sin dato oficial)' : '')])), st.cure) + '</div>' +
          '<div class="grid c2" style="margin-top:16px"><div class="card flat"><h3>' + ic('wash', 'sm') + ' Lavado</h3>' + (wr.length ? washTable(wr) : noCombo('lavado')) + '</div>' +
          '<div class="card flat"><h3>' + ic('sun', 'sm') + ' Curado</h3>' + (cr.length ? cureTable(cr) : noCombo('curado')) + '</div></div>' +
          (dryRows(m).length ? '<div class="callout notice"><div class="ico">' + ic('info', 'sm') + '</div><div><b class="sig">SECADO</b><p>' + dryRows(m).map((r) => esc(r.indicacion) + ' ' + link(r.fuente)).join(' ') + '</p></div></div>' : '') +
          '<div class="callout warning"><div class="ico">' + ic('alert', 'sm') + '</div><div><b class="sig">ADVERTENCIA</b><p>Use solo los parámetros publicados para la versión exacta del material (vea la etiqueta del cartucho) y la generación de su equipo. No copie tiempos ni temperaturas de otra resina. Las piezas deben estar secas y sin solvente antes de entrar en la Form Cure.</p></div></div>';
      };
      const noCombo = (t) => '<div class="callout verificar"><div class="ico">' + ic('clipboard', 'sm') + '</div><div><b class="sig">SIN PROCEDIMIENTO CONFIRMADO</b><p>No se dispone de parámetros oficiales de ' + t + ' para esta combinación de material, versión y equipo. No los extrapole: consulte la documentación de Formlabs o al soporte técnico.</p></div></div>';
      el.addEventListener('change', (e) => { const k = e.target.dataset.k; if (!k) return; st[k] = e.target.value; if (k === 'mat') { st.ver = st.wash = st.solv = st.cure = ''; } draw(); });
      draw();
    }
  });
  H.toolPage(/^\/posprocesado$/, 'asistente-posprocesado', 'wash', 'Capítulos 21 y 22', 'Asistente de lavado y curado', 'Elija material, versión, equipo de lavado, solvente y equipo de curado para ver los parámetros oficiales. Si una combinación no está documentada, el asistente lo indica.');
})();
