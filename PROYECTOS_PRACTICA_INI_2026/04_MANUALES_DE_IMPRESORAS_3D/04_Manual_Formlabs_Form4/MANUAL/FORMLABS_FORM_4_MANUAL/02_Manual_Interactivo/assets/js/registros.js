/* =====================================================================
   Registros locales: calendario de mantenimiento, checklists,
   inventario de resinas, control de tanques y bitácora.
   Todo se guarda solo en este navegador (localStorage). No se sincroniza
   entre computadoras, no se conecta con la impresora y no lee sensores:
   los datos se registran manualmente. Exporte respaldos periódicos.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.FL4, esc = H.esc, ic = H.icon, W = H.W, tb = H.tagBadges;
  const DAY = 86400000;
  const LOCAL_NOTE = '<p class="small muted local-note">' + ic('lock', 'sm') + ' Los registros se guardan solo en este navegador y en esta computadora. No se sincronizan con otros equipos ni con la impresora. Exporte un respaldo JSON con regularidad.</p>';
  H.LOCAL_NOTE = LOCAL_NOTE;
  const daysTo = (d) => d ? Math.round((new Date(d + 'T00:00:00').getTime() - new Date(H.today() + 'T00:00:00').getTime()) / DAY) : null;

  /* ================= Calendario de mantenimiento ================= */
  H.maintGroups = [
    { id: 'entre-impresiones', t: 'Entre impresiones' }, { id: 'cambio-resina', t: 'Al cambiar de tipo de resina' }, { id: 'periodica', t: 'Periódica' },
    { id: 'uso', t: 'Por uso o desgaste' }, { id: 'incidental', t: 'Incidental (cuando ocurre)' }, { id: 'area', t: 'Área de trabajo' }, { id: 'almacenamiento', t: 'Almacenamiento de resinas' }
  ];
  H.ESTADOS_MANT = { green: 'Al día', yellow: 'Próximo a vencer', red: 'Vencido', gray: 'Pendiente de inspección', tech: 'Requiere servicio técnico', ev: 'Según uso o evento' };
  H.maintStatus = function (a) {
    const regs = H.store.get('mantRegistros', []).filter((r) => r.actividad === a.id).sort((x, y) => (y.fecha > x.fecha ? 1 : -1));
    const last = regs[0];
    if (last && last.resultado === 'Requiere servicio técnico') return { cls: 'tech', t: H.ESTADOS_MANT.tech, last };
    if (!a.dias) return last ? { cls: 'ev', t: H.ESTADOS_MANT.ev, last } : { cls: 'gray', t: H.ESTADOS_MANT.gray, last };
    if (!last) return { cls: 'gray', t: H.ESTADOS_MANT.gray, last };
    const due = new Date(last.fecha + 'T00:00:00').getTime() + a.dias * DAY, left = (due - new Date(H.today() + 'T00:00:00').getTime()) / DAY;
    const next = new Date(due).toISOString().slice(0, 10);
    if (left < 0) return { cls: 'red', t: H.ESTADOS_MANT.red, last, next };
    if (left / a.dias < 0.15 || left <= 2) return { cls: 'yellow', t: H.ESTADOS_MANT.yellow, last, next };
    return { cls: 'green', t: H.ESTADOS_MANT.green, last, next };
  };
  W.mantenimiento = function (el, focus) {
    const AA = H.maintActivities || [];
    let g = '', comp = '', tab = 'lista';
    if (focus) { const a = AA.find((x) => x.id === focus); if (a) g = a.g; }
    const comps = Array.from(new Set(AA.map((a) => a.comp))).filter(Boolean);
    function counts() { const c = { green: 0, yellow: 0, red: 0, gray: 0, tech: 0, ev: 0 }; AA.forEach((a) => { c[H.maintStatus(a).cls]++; }); return c; }
    function row(a) {
      const s = H.maintStatus(a), gg = a.guia && H.guias[a.guia];
      return '<div class="act-row" id="act-' + a.id + '"' + (focus === a.id ? ' style="border-color:var(--blue);box-shadow:0 0 0 3px var(--blue-soft)"' : '') + '>' +
        '<span class="status-dot st-' + s.cls + '" title="' + s.t + '"></span>' + (H.refPhoto(a.foto) ? '<span class="act-thumb">' + H.thumbImg(a.foto, '') + '</span>' : '') +
        '<div class="info"><b>' + esc(a.nombre) + '</b><small><span class="badge">' + esc(a.comp) + '</span> ' + (a.fuente === 'oficial' ? '<span class="tg tag-of">OFICIAL FORMLABS</span> ' : '<span class="tg tag-acp">RECOMENDACIÓN ACP PROPUESTA</span> ') + (/t[ée]cnico/i.test(a.autorizacion || '') ? '<span class="tg tag-tec">TÉCNICO AUTORIZADO</span> ' : '') +
        esc(a.frecuencia) + (a.cap ? ' · <a href="#/cap/' + a.cap + '">Cap. ' + a.cap + '</a>' : '') + '</small>' + (a.notas ? '<small class="muted">' + tb(a.notas) + '</small>' : '') + '</div>' +
        '<div class="when"><div><b>' + esc(s.t) + '</b></div>' + (s.last ? 'Última: ' + esc(s.last.fecha) + (s.last.responsable ? ' · ' + esc(s.last.responsable) : '') + '<br>' : '') + (s.next ? 'Próxima: ' + esc(s.next) + '<br>' : '') +
        (gg ? '<a class="btn sm ghost" href="#/guia/' + a.guia + '" style="margin-top:6px" title="' + esc(gg.t) + '">' + ic('graduation', 'sm') + 'Procedimiento</a> ' : (a.ref ? '<a class="btn sm ghost" href="' + esc(a.ref) + '" target="_blank" rel="noopener" style="margin-top:6px">' + ic('link', 'sm') + 'Fuente</a> ' : '')) +
        '<button class="btn sm" data-reg="' + a.id + '" style="margin-top:6px">' + ic('check', 'sm') + 'Registrar</button></div></div>';
    }
    function draw() {
      const c = counts(), regs = H.store.get('mantRegistros', []);
      const lst = AA.filter((a) => (!g || a.g === g) && (!comp || a.comp === comp));
      el.innerHTML =
        '<div class="grid c6 maint-stats" style="margin-bottom:16px">' +
        [['green', 'Al día'], ['yellow', 'Próximo a vencer'], ['red', 'Vencido'], ['gray', 'Pendiente de inspección'], ['tech', 'Requiere servicio técnico'], ['ev', 'Según uso o evento']].map((x) => '<div class="card flat"><div class="row"><span class="status-dot st-' + x[0] + '"></span><span class="small muted">' + x[1] + '</span></div><div class="stat"><b>' + c[x[0]] + '</b></div></div>').join('') + '</div>' +
        '<div class="card flat no-print" style="margin-bottom:14px"><div class="form-grid" style="align-items:end">' +
        '<label class="field">Componente<select class="input" data-fc><option value="">Todos</option>' + comps.map((x) => '<option' + (x === comp ? ' selected' : '') + '>' + esc(x) + '</option>').join('') + '</select></label>' +
        '<label class="field">Frecuencia<select class="input" data-fg><option value="">Todas</option>' + H.maintGroups.filter((x) => AA.some((a) => a.g === x.id)).map((x) => '<option value="' + x.id + '"' + (x.id === g ? ' selected' : '') + '>' + esc(x.t) + '</option>').join('') + '</select></label>' +
        '<div class="row" style="grid-column:span 2"><button class="btn primary" data-reg="">' + ic('plus', 'sm') + 'Registrar actividad</button><button class="btn" data-exp-list>' + ic('download', 'sm') + 'Calendario CSV</button><button class="btn" data-exp-csv>' + ic('download', 'sm') + 'Historial CSV</button><button class="btn" data-exp-json>' + ic('download', 'sm') + 'Respaldo JSON</button><label class="btn">' + ic('upload', 'sm') + 'Importar JSON<input type="file" accept="application/json,.json" data-imp hidden></label><button class="btn ghost" onclick="window.print()">' + ic('printer', 'sm') + 'Imprimir</button></div></div></div>' +
        '<div class="chip-row" role="tablist" style="margin-bottom:10px"><button class="chip" data-tab="lista" aria-pressed="' + (tab === 'lista') + '">' + ic('calendar', 'sm') + 'Actividades (' + lst.length + ')</button><button class="chip" data-tab="hist" aria-pressed="' + (tab === 'hist') + '">' + ic('clock', 'sm') + 'Historial (' + regs.length + ')</button></div>' +
        (tab === 'hist' ? hist(regs) : H.maintGroups.map((gr) => { const xs = lst.filter((a) => a.g === gr.id); return xs.length ? '<h3 class="mt-group">' + esc(gr.t) + '</h3>' + xs.map(row).join('') : ''; }).join('') || '<div class="empty-state">Sin actividades con estos filtros.</div>') + LOCAL_NOTE;
      if (focus) { const f = el.querySelector('#act-' + focus); if (f) setTimeout(() => f.scrollIntoView({ block: 'center', behavior: 'smooth' }), 80); focus = null; }
    }
    const name = (id) => (AA.find((a) => a.id === id) || {}).nombre || id;
    function hist(regs) {
      if (!regs.length) return '<div class="empty-state">' + ic('calendar') + '<p>Aún no hay registros. Use «Registrar actividad».</p></div>';
      return '<div class="table-wrap"><table class="t"><thead><tr><th>Fecha</th><th>Actividad</th><th>Responsable</th><th>Resultado</th><th>Observaciones</th><th class="no-print"></th></tr></thead><tbody>' +
        regs.slice().sort((a, b) => (b.fecha > a.fecha ? 1 : -1)).map((r) => '<tr><td class="mono">' + esc(r.fecha) + '</td><td>' + esc(name(r.actividad)) + '</td><td>' + esc(r.responsable) + '</td><td>' + esc(r.resultado) + '</td><td>' + esc(r.obs) + '</td><td class="no-print"><button class="icon-btn" data-del="' + r.id + '" aria-label="Eliminar registro">' + ic('trash', 'sm') + '</button></td></tr>').join('') + '</tbody></table></div>';
    }
    function form(actId) {
      const m = H.modal({
        title: 'Registrar actividad de mantenimiento',
        body: '<form id="fReg" class="form-grid"><label class="field" style="grid-column:1/-1">Actividad<select class="input" name="actividad" required>' + H.maintGroups.map((gr) => '<optgroup label="' + esc(gr.t) + '">' + AA.filter((a) => a.g === gr.id).map((a) => '<option value="' + a.id + '"' + (a.id === actId ? ' selected' : '') + '>' + esc(a.comp + ' · ' + a.nombre) + '</option>').join('') + '</optgroup>').join('') + '</select></label>' +
          '<label class="field">Fecha<input class="input" type="date" name="fecha" required value="' + H.today() + '"></label><label class="field">Responsable<input class="input" name="responsable" required placeholder="Nombre o iniciales"></label>' +
          '<label class="field" style="grid-column:1/-1">Resultado<select class="input" name="resultado"><option>Correcto</option><option>Con observaciones</option><option>Requiere servicio técnico</option></select></label>' +
          '<label class="field" style="grid-column:1/-1">Observaciones<textarea class="input" name="obs" placeholder="Hallazgos, piezas sustituidas, tanque o plataforma involucrados…"></textarea></label>' +
          '<div class="row" style="grid-column:1/-1;justify-content:flex-end"><button type="button" class="btn ghost" data-close>Cancelar</button><button class="btn primary" type="submit">' + ic('check', 'sm') + 'Guardar registro</button></div></form>'
      });
      m.el.querySelector('#fReg').addEventListener('submit', (e) => {
        e.preventDefault(); const f = new FormData(e.target); const r = { id: H.uid('m') };
        f.forEach((v, k) => { r[k] = String(v).trim(); });
        const regs = H.store.get('mantRegistros', []); regs.push(r); H.store.set('mantRegistros', regs);
        m.close(); H.toast('Registro guardado'); draw();
      });
    }
    el.addEventListener('click', (e) => {
      const t = e.target;
      const tbn = t.closest('[data-tab]'); if (tbn) { tab = tbn.dataset.tab; draw(); return; }
      const rg = t.closest('[data-reg]'); if (rg) { form(rg.dataset.reg); return; }
      const dl = t.closest('[data-del]'); if (dl) { if (confirm('¿Eliminar este registro del historial?')) { H.store.set('mantRegistros', H.store.get('mantRegistros', []).filter((r) => r.id !== dl.dataset.del)); draw(); } return; }
      if (t.closest('[data-exp-csv]')) { H.download('historial_mantenimiento_Form4_' + H.today() + '.csv', H.toCSV([['Fecha', 'Componente', 'Actividad', 'Responsable', 'Resultado', 'Observaciones']].concat(H.store.get('mantRegistros', []).map((r) => { const a = AA.find((x) => x.id === r.actividad) || {}; return [r.fecha, a.comp || '', name(r.actividad), r.responsable, r.resultado, r.obs]; }))), 'text/csv'); return; }
      if (t.closest('[data-exp-list]')) { H.download('calendario_mantenimiento_Form4_' + H.today() + '.csv', H.toCSV([['Componente', 'Actividad', 'Frecuencia', 'Grupo', 'Fuente', 'Autorización', 'Estado', 'Última ejecución', 'Responsable', 'Próxima revisión', 'Procedimiento', 'Observaciones']].concat(AA.map((a) => { const s = H.maintStatus(a); return [a.comp, a.nombre, a.frecuencia, (H.maintGroups.find((x) => x.id === a.g) || {}).t, a.fuente === 'oficial' ? 'Oficial Formlabs' : 'Recomendación ACP propuesta', a.autorizacion || '', s.t, s.last ? s.last.fecha : '', s.last ? s.last.responsable : '', s.next || '', a.guia ? (H.guias[a.guia] || {}).t || a.guia : a.ref || '', H.stripTags(a.notas || '')]; }))), 'text/csv'); return; }
      if (t.closest('[data-exp-json]')) H.download('respaldo_mantenimiento_Form4_' + H.today() + '.json', JSON.stringify({ app: 'manual-form4', tipo: 'mantenimiento', version: 1, exportado: new Date().toISOString(), registros: H.store.get('mantRegistros', []) }, null, 2), 'application/json');
    });
    el.addEventListener('change', (e) => {
      if (e.target.matches('[data-fc]')) { comp = e.target.value; draw(); return; }
      if (e.target.matches('[data-fg]')) { g = e.target.value; draw(); return; }
      if (!e.target.matches('[data-imp]')) return;
      const file = e.target.files[0]; if (!file) return;
      H.readJSONFile(file, (err, d) => {
        if (err || !d || !Array.isArray(d.registros)) { alert('No se pudo importar: el archivo no contiene un arreglo «registros».'); return; }
        const cur = H.store.get('mantRegistros', []), ids = new Set(cur.map((r) => r.id)); let n = 0;
        d.registros.forEach((r) => { if (r && r.id && r.actividad && r.fecha && !ids.has(r.id)) { cur.push(r); n++; } });
        H.store.set('mantRegistros', cur); H.toast(n + ' registros importados'); draw();
      });
    });
    draw();
  };

  /* ================= Checklists interactivas ================= */
  W.checklist = function (el, id) {
    const C = (H.checklists || {})[id]; if (!C) { el.innerHTML = ''; return; }
    const key = 'chk.' + id;
    function draw() {
      const st = H.store.get(key, {}); const n = C.items.filter((x, i) => st[i]).length;
      el.innerHTML = '<div class="row" style="justify-content:space-between;margin-bottom:8px"><b>' + ic('checkSq', 'sm') + ' ' + esc(C.t) + '</b><span class="small muted">' + n + ' / ' + C.items.length + '</span></div><div class="meter" style="margin-bottom:12px"><i style="width:' + (n / C.items.length * 100) + '%"></i></div>' +
        (C.nota ? '<p class="small muted">' + tb(C.nota) + '</p>' : '') +
        '<div class="chk-items">' + C.items.map((it, i) => '<label class="check chk-item"><input type="checkbox" data-i="' + i + '" ' + (st[i] ? 'checked' : '') + '> <span>' + tb(it) + '</span></label>').join('') + '</div>' +
        '<div class="row" style="margin-top:12px"><button class="btn sm" data-clear>' + ic('refresh', 'sm') + 'Reiniciar</button><button class="btn sm ghost" onclick="window.print()">' + ic('printer', 'sm') + 'Imprimir</button></div>';
    }
    el.addEventListener('change', (e) => { const i = e.target.dataset.i; if (i == null) return; const st = H.store.get(key, {}); if (e.target.checked) st[i] = 1; else delete st[i]; H.store.set(key, st); draw(); });
    el.addEventListener('click', (e) => { if (e.target.closest('[data-clear]')) { H.store.set(key, {}); draw(); } });
    draw();
  };

  /* ================= Registro genérico (inventario, tanques, bitácora) ================= */
  W.registro = function (el, cfg) {
    let q = '', fEstado = '', editing = null;
    const all = () => H.store.get(cfg.key, []);
    const save = (rows) => H.store.set(cfg.key, rows);
    const val = (r, c) => r[c.k] == null ? '' : r[c.k];
    function field(c, r) {
      const v = r ? val(r, c) : (c.def != null ? (typeof c.def === 'function' ? c.def() : c.def) : '');
      const lab = '<span>' + esc(c.t) + (c.req ? ' *' : '') + (c.ayuda ? ' <small class="muted">' + esc(c.ayuda) + '</small>' : '') + '</span>';
      const span = c.wide ? ' style="grid-column:1/-1"' : '';
      if (c.type === 'select') return '<label class="field"' + span + '>' + lab + '<select class="input" name="' + c.k + '"' + (c.req ? ' required' : '') + '><option value=""></option>' + (typeof c.opts === 'function' ? c.opts() : c.opts).map((o) => '<option' + (o === v ? ' selected' : '') + '>' + esc(o) + '</option>').join('') + '</select></label>';
      if (c.type === 'textarea') return '<label class="field" style="grid-column:1/-1">' + lab + '<textarea class="input" name="' + c.k + '" rows="2">' + esc(v) + '</textarea></label>';
      if (c.type === 'datalist') return '<label class="field"' + span + '>' + lab + '<input class="input" name="' + c.k + '" list="dl-' + c.k + '" value="' + esc(v) + '"' + (c.req ? ' required' : '') + '><datalist id="dl-' + c.k + '">' + (typeof c.opts === 'function' ? c.opts() : c.opts).map((o) => '<option value="' + esc(o) + '">').join('') + '</datalist></label>';
      return '<label class="field"' + span + '>' + lab + '<input class="input" type="' + (c.type || 'text') + '" name="' + c.k + '" value="' + esc(v) + '"' + (c.req ? ' required' : '') + (c.type === 'number' ? ' min="0" step="any"' : '') + '></label>';
    }
    function form(r, preset) {
      editing = r ? r.id : null;
      const base = r || preset || null;
      const m = H.modal({
        title: (r ? 'Editar ' : 'Nuevo ') + cfg.item, size: 'lg',
        body: '<form class="form-grid" id="fR">' + cfg.campos.map((c) => field(c, base)).join('') +
          '<div class="row" style="grid-column:1/-1;justify-content:flex-end"><button type="button" class="btn ghost" data-close>Cancelar</button><button class="btn primary" type="submit">' + ic('check', 'sm') + 'Guardar</button></div></form>'
      });
      m.el.querySelector('#fR').addEventListener('submit', (e) => {
        e.preventDefault(); const f = new FormData(e.target), rows = all();
        const o = editing ? rows.find((x) => x.id === editing) : { id: H.uid(cfg.prefix || 'r'), creado: H.today() };
        f.forEach((v, k) => { o[k] = String(v).trim(); });
        if (!editing) rows.push(o); save(rows); m.close(); H.toast('Registro guardado'); draw();
      });
    }
    function draw() {
      const rows = all(), n = H.norm(q);
      const lst = rows.filter((r) => (!fEstado || cfg.estado(r).t === fEstado) && (!n || H.norm(cfg.campos.map((c) => val(r, c)).join(' ')).indexOf(n) >= 0))
        .sort(cfg.orden || ((a, b) => (b.creado || '') > (a.creado || '') ? 1 : -1));
      const ests = cfg.estados || [];
      el.innerHTML = (cfg.resumen ? cfg.resumen(rows) : '') +
        '<div class="card flat no-print" style="margin:14px 0"><div class="row" style="justify-content:space-between"><div class="row"><label class="field-inline">' + ic('search', 'sm') + '<input type="search" id="rq" placeholder="Buscar…" value="' + esc(q) + '" aria-label="Buscar en los registros"></label>' +
        (ests.length ? '<select class="input" id="re" aria-label="Filtrar por estado" style="width:auto"><option value="">Todos los estados</option>' + ests.map((s) => '<option' + (s === fEstado ? ' selected' : '') + '>' + esc(s) + '</option>').join('') + '</select>' : '') + '</div>' +
        '<div class="row"><button class="btn primary" data-new>' + ic('plus', 'sm') + 'Agregar</button><button class="btn" data-csv>' + ic('download', 'sm') + 'CSV</button><button class="btn" data-json>' + ic('download', 'sm') + 'Respaldo JSON</button><label class="btn">' + ic('upload', 'sm') + 'Restaurar<input type="file" accept=".json,application/json" data-imp hidden></label><button class="btn ghost" onclick="window.print()">' + ic('printer', 'sm') + 'Imprimir</button></div></div></div>' +
        (cfg.tablero ? cfg.tablero(rows) : '') +
        (lst.length ? '<div class="table-wrap"><table class="t small reg"><thead><tr><th>Estado</th>' + cfg.campos.filter((c) => c.list).map((c) => '<th>' + esc(c.t) + '</th>').join('') + '<th class="no-print"></th></tr></thead><tbody>' +
          lst.map((r) => { const s = cfg.estado(r); return '<tr><td><span class="pill ' + s.cls + '">' + (cfg.swatch ? '<span class="mat-swatch" style="background:' + esc(cfg.swatch(r)) + '"></span>' : '') + esc(s.t) + '</span></td>' + cfg.campos.filter((c) => c.list).map((c) => '<td>' + esc(val(r, c)) + '</td>').join('') +
            '<td class="no-print nowrap"><button class="icon-btn" data-edit="' + r.id + '" aria-label="Editar">' + ic('edit', 'sm') + '</button><button class="icon-btn" data-del="' + r.id + '" aria-label="Eliminar">' + ic('trash', 'sm') + '</button></td></tr>'; }).join('') + '</tbody></table></div>'
          : '<div class="empty-state">' + ic(cfg.icon || 'clipboard') + '<p>' + (rows.length ? 'Ningún registro coincide con el filtro.' : 'Aún no hay registros. Use «Agregar».') + '</p></div>') + LOCAL_NOTE;
      const i = el.querySelector('#rq'); i.addEventListener('input', () => { q = i.value; draw(); const j = el.querySelector('#rq'); j.focus(); j.setSelectionRange(q.length, q.length); });
      const s = el.querySelector('#re'); if (s) s.addEventListener('change', () => { fEstado = s.value; draw(); });
    }
    el.addEventListener('click', (e) => {
      if (e.target.closest('[data-new]')) { form(null); return; }
      const ed = e.target.closest('[data-edit]'); if (ed) { form(all().find((r) => r.id === ed.dataset.edit)); return; }
      const dl = e.target.closest('[data-del]'); if (dl) { if (confirm('¿Eliminar este registro? Esta acción no se puede deshacer (salvo que tenga un respaldo).')) { save(all().filter((r) => r.id !== dl.dataset.del)); H.toast('Registro eliminado'); draw(); } return; }
      const ef = e.target.closest('[data-estado-f]'); if (ef) { fEstado = fEstado === ef.dataset.estadoF ? '' : ef.dataset.estadoF; draw(); return; }
      if (e.target.closest('[data-csv]')) { H.download(cfg.archivo + '_' + H.today() + '.csv', H.toCSV([['ID', 'Estado'].concat(cfg.campos.map((c) => c.t))].concat(all().map((r) => [r.id, cfg.estado(r).t].concat(cfg.campos.map((c) => val(r, c)))))), 'text/csv'); return; }
      if (e.target.closest('[data-json]')) H.download(cfg.archivo + '_' + H.today() + '.json', JSON.stringify({ app: 'manual-form4', tipo: cfg.key, version: 1, exportado: new Date().toISOString(), registros: all() }, null, 2), 'application/json');
    });
    el.addEventListener('change', (e) => {
      if (!e.target.matches('[data-imp]')) return; const file = e.target.files[0]; if (!file) return;
      H.readJSONFile(file, (err, d) => {
        if (err || !d || d.tipo !== cfg.key || !Array.isArray(d.registros)) { alert('No se pudo restaurar: el archivo no es un respaldo de «' + cfg.titulo + '».'); return; }
        const cur = all(), ids = new Set(cur.map((r) => r.id)); let n = 0;
        d.registros.forEach((r) => { if (r && r.id && !ids.has(r.id)) { cur.push(r); n++; } });
        save(cur); H.toast(n + ' registros restaurados'); draw();
      });
    });
    draw();
    return { form };
  };
  const matNames = () => (H.materials || []).map((m) => m.nombre);
  const matColor = (name) => { const m = (H.materials || []).find((x) => x.nombre === name); return m ? m.color : '#9aa0a6'; };
  const tankIds = () => H.store.get('tanques', []).map((t) => t.codigo).filter(Boolean);

  /* ---- Inventario de resinas (sección 41) ---- */
  W.inventario = function (el) {
    const estado = (r) => {
      if (r.estado === 'Agotado' || r.estado === 'Desechado') return { t: r.estado, cls: 'gray' };
      if (r.estado === 'En cuarentena') return { t: 'En cuarentena', cls: 'tech' };
      const d = daysTo(r.vencimiento);
      if (d != null && d < 0) return { t: 'Vencido', cls: 'red' };
      if (d != null && d <= 60) return { t: 'Próximo a vencer', cls: 'yellow' };
      return { t: r.estado || 'Sin abrir', cls: r.estado === 'En uso' ? 'blue' : 'green' };
    };
    W.registro(el, {
      key: 'inventario', titulo: 'Inventario de resinas', item: 'cartucho o envase', prefix: 'inv', archivo: 'inventario_resinas_Form4', icon: 'package', swatch: (r) => matColor(r.resina),
      estados: ['Sin abrir', 'En uso', 'Próximo a vencer', 'Vencido', 'En cuarentena', 'Agotado', 'Desechado'], estado,
      campos: [
        { k: 'resina', t: 'Resina', type: 'datalist', opts: matNames, req: true, list: true }, { k: 'version', t: 'Versión', list: true, ayuda: 'p. ej. V5' }, { k: 'color', t: 'Color' },
        { k: 'lote', t: 'Código de lote', list: true }, { k: 'recepcion', t: 'Fecha de recepción', type: 'date', def: H.today }, { k: 'apertura', t: 'Fecha de apertura', type: 'date' },
        { k: 'vencimiento', t: 'Fecha de vencimiento', type: 'date', list: true, ayuda: 'según la etiqueta del cartucho' }, { k: 'cantidad', t: 'Cantidad estimada (mL)', type: 'number', list: true, ayuda: 'registro manual' },
        { k: 'tanque', t: 'Tanque asignado', type: 'datalist', opts: tankIds, list: true }, { k: 'ubicacion', t: 'Ubicación de almacenamiento', list: true },
        { k: 'estado', t: 'Estado', type: 'select', opts: ['Sin abrir', 'En uso', 'En cuarentena', 'Agotado', 'Desechado'], def: 'Sin abrir' }, { k: 'obs', t: 'Observaciones', type: 'textarea' }
      ],
      resumen: (rows) => {
        const c = (t) => rows.filter((r) => estado(r).t === t).length;
        const ml = rows.filter((r) => ['Sin abrir', 'En uso', 'Próximo a vencer'].indexOf(estado(r).t) >= 0).reduce((a, r) => a + (+r.cantidad || 0), 0);
        return '<div class="grid c4"><div class="card flat"><div class="stat"><b>' + rows.length + '</b><span>registros</span></div></div><div class="card flat"><div class="stat"><b>' + Math.round(ml) + ' mL</b><span>cantidad estimada disponible (manual)</span></div></div>' +
          '<div class="card flat link" data-estado-f="Próximo a vencer"><div class="stat"><b class="c-yellow">' + c('Próximo a vencer') + '</b><span>vencen en 60 días o menos</span></div></div><div class="card flat link" data-estado-f="Vencido"><div class="stat"><b class="c-red">' + c('Vencido') + '</b><span>vencidos</span></div></div></div>' +
          '<p class="small muted" style="margin-top:8px">' + ic('info', 'sm') + ' El manual no lee los sensores de la impresora: los consumos se registran manualmente. El umbral de 60 días para «próximo a vencer» es una recomendación ACP propuesta.</p>';
      }
    });
  };

  /* ---- Control de tanques (sección 42) ---- */
  W.tanques = function (el) {
    const ESTADOS = ['Disponible', 'En uso', 'Pendiente de limpieza', 'Pendiente de inspección', 'Dañado', 'Retirado'];
    const CLS = { 'Disponible': 'green', 'En uso': 'blue', 'Pendiente de limpieza': 'yellow', 'Pendiente de inspección': 'gray', 'Dañado': 'red', 'Retirado': 'gray' };
    const estado = (r) => ({ t: r.estado || 'Pendiente de inspección', cls: CLS[r.estado] || 'gray' });
    W.registro(el, {
      key: 'tanques', titulo: 'Control de tanques', item: 'tanque', prefix: 'tq', archivo: 'control_tanques_Form4', icon: 'tank', swatch: (r) => matColor(r.material),
      estados: ESTADOS, estado, orden: (a, b) => (a.codigo || '') > (b.codigo || '') ? 1 : -1,
      campos: [
        { k: 'codigo', t: 'Identificador interno', req: true, list: true, ayuda: 'p. ej. TQ-01 (no use el número de serie)' }, { k: 'material', t: 'Material asignado', type: 'datalist', opts: matNames, list: true },
        { k: 'estado', t: 'Estado', type: 'select', opts: ESTADOS, req: true, def: 'Disponible' }, { k: 'instalacion', t: 'Fecha de instalación o recepción', type: 'date' }, { k: 'primer_uso', t: 'Fecha de primera utilización', type: 'date' },
        { k: 'horas', t: 'Horas de uso registradas', type: 'number', list: true, ayuda: 'si se dispone del dato' }, { k: 'capas', t: 'Capas', type: 'number', ayuda: 'si se dispone del dato' }, { k: 'impresiones', t: 'Impresiones realizadas', type: 'number', list: true },
        { k: 'pelicula', t: 'Estado de la película', type: 'select', opts: ['Sin daños visibles', 'Marcas o turbidez leves', 'Daño visible (no usar)', 'No inspeccionada'], list: true },
        { k: 'bandas', t: 'Bandas o zonas de desgaste', type: 'select', opts: ['No aplica / no identificadas', 'Sin desgaste visible', 'Desgaste visible', 'No inspeccionadas'], ayuda: 'según la guía oficial de daño y desgaste [verificar]' },
        { k: 'mezclador', t: 'Estado del mezclador', type: 'select', opts: ['Correcto', 'Requiere limpieza', 'Dañado', 'No inspeccionado'] },
        { k: 'inspeccion', t: 'Última inspección', type: 'date', list: true }, { k: 'limpieza', t: 'Última limpieza', type: 'date', list: true }, { k: 'sustitucion', t: 'Fecha de sustitución o retiro', type: 'date' }, { k: 'obs', t: 'Observaciones e historial de inspecciones', type: 'textarea' }
      ],
      tablero: (rows) => '<div class="tank-board">' + ESTADOS.map((s) => { const xs = rows.filter((r) => estado(r).t === s); return '<div class="tb-col st-' + CLS[s] + '"><button class="tb-head" data-estado-f="' + esc(s) + '"><span class="status-dot st-' + CLS[s] + '"></span>' + esc(s) + ' <b>' + xs.length + '</b></button>' + xs.map((r) => '<div class="tb-card"><span class="mat-swatch" style="background:' + esc(matColor(r.material)) + '"></span><b>' + esc(r.codigo) + '</b><small>' + esc(r.material || 'Sin material') + '</small></div>').join('') + '</div>'; }).join('') + '</div>' +
        '<p class="small muted">' + ic('info', 'sm') + ' La vida útil del tanque depende del uso, del material y del estado de la película. Formlabs no establece un número universal de impresiones: el reemplazo se decide por inspección según la guía oficial de daño y desgaste. El manual no calcula porcentajes de vida útil.</p>'
    });
  };

  /* ---- Bitácora de impresiones y mantenimiento (sección 43) ---- */
  W.bitacora = function (el, params) {
    const RES = ['Exitosa', 'Exitosa con observaciones', 'Parcial', 'Fallida', 'Mantenimiento'];
    const CLS = { 'Exitosa': 'green', 'Exitosa con observaciones': 'yellow', 'Parcial': 'yellow', 'Fallida': 'red', 'Mantenimiento': 'blue' };
    const estado = (r) => ({ t: r.resultado || '—', cls: CLS[r.resultado] || 'gray' });
    const api = W.registro(el, {
      key: 'bitacora', titulo: 'Bitácora', item: 'registro de bitácora', prefix: 'bt', archivo: 'bitacora_Form4', icon: 'clipboard', swatch: (r) => matColor(r.resina),
      estados: RES, estado, orden: (a, b) => (b.fecha || '') > (a.fecha || '') ? 1 : -1,
      campos: [
        { k: 'fecha', t: 'Fecha', type: 'date', req: true, list: true, def: H.today }, { k: 'proyecto', t: 'Proyecto', list: true }, { k: 'pieza', t: 'Nombre de pieza', list: true },
        { k: 'resina', t: 'Resina', type: 'datalist', opts: matNames, list: true }, { k: 'version', t: 'Versión de resina' }, { k: 'capa', t: 'Altura de capa (mm)', type: 'datalist', opts: ['0.025', '0.050', '0.100', '0.160', '0.200'] },
        { k: 'tiempo', t: 'Tiempo de impresión (h)', type: 'number' }, { k: 'consumo', t: 'Consumo estimado (mL)', type: 'number', ayuda: 'según PreForm' }, { k: 'tanque', t: 'Tanque', type: 'datalist', opts: tankIds, list: true },
        { k: 'plataforma', t: 'Plataforma', type: 'datalist', opts: ['Form 4 Build Platform', 'Form 4 Flex Build Platform'] }, { k: 'operador', t: 'Operador', list: true }, { k: 'resultado', t: 'Resultado', type: 'select', opts: RES, req: true },
        { k: 'lavado_t', t: 'Tiempo de lavado (min)', type: 'number' }, { k: 'lavado_eq', t: 'Equipo y solvente de lavado', type: 'datalist', opts: ['Form Wash (2.ª gen.) · IPA', 'Form Wash (1.ª gen.) · IPA', 'Form Wash · Resin Washing Solution', 'Form Wash · TPM', 'Lavado manual · IPA'] },
        { k: 'curado_t', t: 'Tiempo de curado (min)', type: 'number' }, { k: 'curado_temp', t: 'Temperatura de curado (°C)', type: 'number' }, { k: 'curado_eq', t: 'Equipo de curado', type: 'datalist', opts: ['Form Cure (2.ª gen.)', 'Form Cure (1.ª gen.)', 'Sin poscurado'] },
        { k: 'incidencias', t: 'Incidencias', type: 'textarea' }, { k: 'mant', t: 'Mantenimiento realizado', type: 'textarea' }, { k: 'obs', t: 'Observaciones', type: 'textarea' }
      ],
      resumen: (rows) => {
        const imp = rows.filter((r) => r.resultado && r.resultado !== 'Mantenimiento');
        if (!rows.length) return '<div class="card flat"><p class="small muted" style="margin:0">' + ic('info', 'sm') + ' Las estadísticas se calculan exclusivamente con los registros que ingrese aquí. No hay datos de producción precargados.</p></div>';
        const ok = imp.filter((r) => /^Exitosa/.test(r.resultado)).length, fail = imp.filter((r) => r.resultado === 'Fallida').length;
        const ml = imp.reduce((a, r) => a + (+r.consumo || 0), 0), hrs = imp.reduce((a, r) => a + (+r.tiempo || 0), 0);
        const byRes = {}; imp.forEach((r) => { const k = r.resina || 'Sin especificar'; byRes[k] = (byRes[k] || 0) + 1; });
        const byMonth = {}; imp.forEach((r) => { const k = (r.fecha || '').slice(0, 7); if (k) byMonth[k] = (byMonth[k] || 0) + 1; });
        const months = Object.keys(byMonth).sort().slice(-12), maxM = Math.max.apply(null, months.map((k) => byMonth[k]).concat(1));
        const resK = Object.keys(byRes).sort((a, b) => byRes[b] - byRes[a]).slice(0, 8), maxR = Math.max.apply(null, resK.map((k) => byRes[k]).concat(1));
        return '<div class="grid c4"><div class="card flat"><div class="stat"><b>' + imp.length + '</b><span>impresiones registradas</span></div></div><div class="card flat"><div class="stat"><b>' + (imp.length ? Math.round(ok / imp.length * 100) : 0) + ' %</b><span>exitosas (' + ok + ') · fallidas: ' + fail + '</span></div></div>' +
          '<div class="card flat"><div class="stat"><b>' + Math.round(ml) + ' mL</b><span>consumo estimado registrado</span></div></div><div class="card flat"><div class="stat"><b>' + (Math.round(hrs * 10) / 10) + ' h</b><span>tiempo de impresión registrado</span></div></div></div>' +
          '<div class="grid c2" style="margin-top:12px"><div class="card flat"><b class="small">Impresiones por mes</b><div class="bars">' + months.map((k) => '<div class="bar-row"><span>' + k + '</span><i style="width:' + (byMonth[k] / maxM * 100) + '%"></i><b>' + byMonth[k] + '</b></div>').join('') + '</div></div>' +
          '<div class="card flat"><b class="small">Impresiones por resina</b><div class="bars">' + resK.map((k) => '<div class="bar-row"><span>' + esc(k) + '</span><i style="width:' + (byRes[k] / maxR * 100) + '%;background:' + esc(matColor(k)) + '"></i><b>' + byRes[k] + '</b></div>').join('') + '</div></div></div>' +
          '<p class="small muted" style="margin-top:8px">' + ic('info', 'sm') + ' Estadísticas calculadas solo con los ' + rows.length + ' registros ingresados en este navegador.</p>';
      }
    });
    if (params && params.nuevo === 'mant') { const g = params.guia && H.guias[params.guia]; api.form(null, { fecha: H.today(), resultado: 'Mantenimiento', mant: g ? 'Guía completada: ' + g.t : '' }); }
  };
})();
