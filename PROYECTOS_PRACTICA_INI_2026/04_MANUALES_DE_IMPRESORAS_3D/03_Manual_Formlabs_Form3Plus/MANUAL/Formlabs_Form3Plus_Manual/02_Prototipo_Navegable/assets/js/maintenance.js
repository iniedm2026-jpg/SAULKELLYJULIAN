/* =====================================================================
   Mantenimiento: calendario (pendientes, próximas y vencidas), registro
   e historial (crear, editar, eliminar con confirmación, buscar, filtrar,
   exportar CSV/JSON, importar e imprimir) y tabla del programa.
   Los datos se guardan solo en este navegador (localStorage).
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $, $$, norm } = H;
  const ic = H.icon;
  const M = () => H.maint || { grupos: [], actividades: [] };
  const LOG = 'mant.log';
  const getLog = () => H.store.get(LOG, []);
  const setLog = (l) => H.store.set(LOG, l);
  const EVENTOS = [['ev-tanque', 'Instalación o cambio de tanque'], ['ev-cartucho', 'Instalación o cambio de cartucho'], ['ev-solvente', 'Cambio de solvente (Form Wash)'], ['ev-reparacion', 'Reparación o mantenimiento correctivo'], ['ev-otro', 'Otra actividad']];
  const ESTADOS = ['Completado', 'Completado con observaciones', 'Pendiente de repuesto', 'Requiere servicio técnico', 'Equipo fuera de servicio'];
  const EQUIPOS = ['Form 3+', 'Form Wash', 'Form Cure', 'Tanque de resina', 'Cartucho', 'Plataforma', 'Otro'];
  const actName = (id) => { const a = M().actividades.find((x) => x.id === id); if (a) return a.nombre; const e = EVENTOS.find((x) => x[0] === id); return e ? e[1] : id; };

  /** Estado de una actividad programada a partir del historial. */
  H.maintStatus = function (a, log) {
    log = log || getLog();
    const recs = log.filter((r) => r.actividadId === a.id && r.fecha).sort((x, y) => (x.fecha < y.fecha ? 1 : -1));
    const last = recs[0];
    if (!a.dias) return { st: 'evento', last: last && last.fecha };
    if (!last) return { st: 'sin', last: null, next: null };
    const next = last.proxima || H.addDays(last.fecha, a.dias);
    const left = H.daysBetween(H.today(), next);
    const st = left < 0 ? 'vencido' : left <= Math.max(1, Math.round(a.dias * 0.15)) ? 'proximo' : 'ok';
    return { st, last: last.fecha, next, left };
  };
  H.maintSummary = function () {
    const log = getLog(); const out = { ok: 0, proximas: 0, vencidas: 0, sin: 0 };
    M().actividades.filter((a) => a.dias).forEach((a) => { const s = H.maintStatus(a, log).st; if (s === 'ok') out.ok++; else if (s === 'proximo') out.proximas++; else if (s === 'vencido') out.vencidas++; else out.sin++; });
    return out;
  };
  const DOT = { ok: ['st-green', 'Al día'], proximo: ['st-yellow', 'Próxima'], vencido: ['st-red', 'Vencida'], sin: ['st-gray', 'Sin registro inicial'], evento: ['st-gray', 'Por evento o condición'] };

  /* ---------- Formulario de registro ---------- */
  function form(rec, onSave) {
    rec = rec || {};
    const acts = M().actividades;
    const f = (k, lab, input) => '<label class="field">' + esc(lab) + input + '</label>';
    const inp = (k, type, extra) => '<input class="input" name="' + k + '" type="' + (type || 'text') + '" value="' + esc(rec[k] || '') + '" ' + (extra || '') + '>';
    const sel = (k, opts) => '<select class="input" name="' + k + '">' + opts.map((o) => { const v = Array.isArray(o) ? o[0] : o, t = Array.isArray(o) ? o[1] : o; return '<option value="' + esc(v) + '"' + (rec[k] === v ? ' selected' : '') + '>' + esc(t) + '</option>'; }).join('') + '</select>';
    const cfg = H.store.get('mant.equipo', {});
    const body = '<form class="mform"><div class="form-grid">' +
      f('fecha', 'Fecha *', inp('fecha', 'date', 'required value="' + esc(rec.fecha || H.today()) + '"')) +
      f('actividadId', 'Actividad *', '<select class="input" name="actividadId" required><option value="">Elija…</option><optgroup label="Programa de mantenimiento">' + acts.map((a) => '<option value="' + esc(a.id) + '"' + (rec.actividadId === a.id ? ' selected' : '') + '>' + esc(a.nombre + ' (' + (a.equipo || '') + ')') + '</option>').join('') + '</optgroup><optgroup label="Eventos">' + EVENTOS.map((e) => '<option value="' + e[0] + '"' + (rec.actividadId === e[0] ? ' selected' : '') + '>' + esc(e[1]) + '</option>').join('') + '</optgroup></select>') +
      f('equipo', 'Equipo', sel('equipo', EQUIPOS)) +
      f('serie', 'Número de serie (uso interno)', '<input class="input" name="serie" value="' + esc(rec.serie || cfg.serie || '') + '">') +
      f('horas', 'Horas de impresión acumuladas', inp('horas', 'number', 'min="0" step="0.1"')) +
      f('responsable', 'Responsable *', '<input class="input" name="responsable" required value="' + esc(rec.responsable || cfg.responsable || '') + '">') +
      f('componente', 'Componente', inp('componente')) +
      f('material', 'Material utilizado', inp('material')) +
      f('tanque', 'Tanque asignado (identificador)', inp('tanque')) +
      f('repuesto', 'Repuesto utilizado', inp('repuesto')) +
      f('estado', 'Estado final', sel('estado', ESTADOS)) +
      f('proxima', 'Próxima revisión (opcional)', inp('proxima', 'date')) + '</div>' +
      '<div class="form-grid" style="grid-template-columns:1fr;margin-top:12px">' +
      f('problema', 'Problema detectado', '<textarea class="input" name="problema">' + esc(rec.problema || '') + '</textarea>') +
      f('procedimiento', 'Procedimiento aplicado', '<textarea class="input" name="procedimiento">' + esc(rec.procedimiento || '') + '</textarea>') +
      f('observaciones', 'Observaciones', '<textarea class="input" name="observaciones">' + esc(rec.observaciones || '') + '</textarea>') +
      f('firma', 'Firma (nombre de quien registra)', inp('firma')) + '</div>' +
      '<p class="small muted">Si deja vacía la próxima revisión, se calcula con la frecuencia de la actividad.</p>' +
      '<div class="row" style="justify-content:flex-end;margin-top:10px"><button type="button" class="btn" data-close>Cancelar</button><button class="btn primary" type="submit">' + ic('check', 'sm') + ' Guardar registro</button></div></form>';
    const m = H.modal({ title: rec.id ? 'Editar registro' : 'Registrar actividad de mantenimiento', body, size: 'lg' });
    const fm = $('form', m.el);
    fm.addEventListener('change', (e) => { if (e.target.name === 'actividadId') { const a = acts.find((x) => x.id === e.target.value); if (a) { if (!fm.componente.value) fm.componente.value = a.componente || ''; const eq = EQUIPOS.find((q) => (a.equipo || '').indexOf(q) >= 0); if (eq) fm.equipo.value = eq; } } });
    fm.addEventListener('submit', (e) => {
      e.preventDefault();
      const o = {}; new FormData(fm).forEach((v, k) => { o[k] = String(v).trim(); });
      if (!o.fecha || !o.actividadId || !o.responsable) { H.toast('Complete fecha, actividad y responsable'); return; }
      o.id = rec.id || H.uid(); o.creado = rec.creado || new Date().toISOString(); o.actividad = actName(o.actividadId);
      const l = getLog().filter((x) => x.id !== o.id); l.push(o); setLog(l);
      H.store.set('mant.equipo', { serie: o.serie, responsable: o.responsable });
      if (o.horas) H.store.set('mant.horas', o.horas);
      m.close(); H.toast('Registro guardado'); onSave && onSave();
    });
  }
  H.maintForm = form;

  /* ---------- Exportación e importación ---------- */
  const COLS = [['fecha', 'Fecha'], ['equipo', 'Equipo'], ['serie', 'Número de serie'], ['horas', 'Horas de impresión'], ['responsable', 'Responsable'], ['actividad', 'Actividad'], ['componente', 'Componente'], ['material', 'Material utilizado'], ['tanque', 'Tanque asignado'], ['repuesto', 'Repuesto'], ['problema', 'Problema detectado'], ['procedimiento', 'Procedimiento'], ['observaciones', 'Observaciones'], ['estado', 'Estado final'], ['proxima', 'Próxima revisión'], ['firma', 'Firma']];
  H.maintCSV = () => H.download('registro_mantenimiento_form3plus_' + H.today() + '.csv', H.toCSV([COLS.map((c) => c[1])].concat(getLog().sort((a, b) => (a.fecha < b.fecha ? 1 : -1)).map((r) => COLS.map((c) => r[c[0]] || '')))), 'text/csv');
  H.maintJSON = () => H.download('registro_mantenimiento_form3plus_' + H.today() + '.json', JSON.stringify({ tipo: 'f3p-mantenimiento', version: 1, exportado: new Date().toISOString(), horas: H.store.get('mant.horas', ''), registros: getLog() }, null, 2), 'application/json');
  H.maintImport = (done) => H.pickFile('.json', (txt) => {
    try {
      const d = JSON.parse(txt); const recs = Array.isArray(d) ? d : d.registros;
      if (!Array.isArray(recs)) throw new Error('El archivo no contiene registros');
      const l = getLog(); const ids = {}; l.forEach((r, i) => { ids[r.id] = i; });
      let n = 0; recs.forEach((r) => { if (!r || !r.fecha) return; r.id = r.id || H.uid(); if (r.id in ids) l[ids[r.id]] = r; else l.push(r); n++; });
      setLog(l); if (d.horas) H.store.set('mant.horas', d.horas); H.toast(n + ' registros importados'); done && done();
    } catch (err) { H.toast('No se pudo importar: ' + err.message); }
  });

  /* ---------- Calendario de mantenimiento ---------- */
  H.registerModule('calendario-mantenimiento', {
    t: 'Calendario de mantenimiento', icon: 'calendar', href: '#/mantenimiento',
    render(el, o) {
      let grupo = o.g || '', vista = o.vista || 'lista', mes = H.today().slice(0, 7);
      const draw = () => {
        const log = getLog(); const acts = M().actividades; const s = H.maintSummary();
        let html = '<div class="legend">' + ['ok', 'proximo', 'vencido', 'sin'].map((k) => '<span><i class="status-dot ' + DOT[k][0] + '"></i>' + DOT[k][1] + '</span>').join('') + '</div>' +
          '<div class="grid c4" style="margin:12px 0"><div class="card"><div class="stat"><b>' + s.ok + '</b><span>Al día</span></div></div><div class="card"><div class="stat"><b>' + s.proximas + '</b><span>Próximas (menos del 15 % del intervalo)</span></div></div><div class="card"><div class="stat"><b>' + s.vencidas + '</b><span>Vencidas</span></div></div><div class="card"><div class="stat"><b>' + s.sin + '</b><span>Sin registro inicial</span></div></div></div>' +
          '<div class="card flat mt-tools"><div class="row"><button class="btn primary" data-mt="new">' + ic('plus', 'sm') + ' Registrar actividad</button><button class="btn" data-mt="csv">' + ic('download', 'sm') + ' Historial CSV</button><button class="btn" data-mt="json">' + ic('download', 'sm') + ' Respaldo JSON</button><button class="btn" data-mt="imp">' + ic('upload', 'sm') + ' Importar JSON</button><button class="btn ghost" data-mt="print">' + ic('print', 'sm') + ' Imprimir</button>' +
          '<label class="field field-inline" style="margin-left:auto">Horas de impresión acumuladas<input class="input" data-horas type="number" min="0" step="0.1" value="' + esc(H.store.get('mant.horas', '')) + '" placeholder="0.0" title="Léalas en la impresora o en Dashboard"></label></div></div>' +
          '<div class="row" style="margin:14px 0 8px">' + H.chips([['', 'Todas']].concat(M().grupos.filter((g) => acts.some((a) => a.g === g.id)).map((g) => [g.id, g.t])), grupo, 'data-mg') +
          '<div class="segmented sm" style="margin-left:auto"><button data-vw="lista" aria-selected="' + (vista === 'lista') + '">' + ic('list', 'sm') + ' Lista</button><button data-vw="mes" aria-selected="' + (vista === 'mes') + '">' + ic('calendar', 'sm') + ' Mes</button><button data-vw="hist" aria-selected="' + (vista === 'hist') + '">' + ic('clock', 'sm') + ' Historial (' + log.length + ')</button></div></div>';
        if (vista === 'lista') {
          const list = acts.filter((a) => !grupo || a.g === grupo);
          html += '<div class="act-list">' + list.map((a) => {
            const st = H.maintStatus(a, log); const d = DOT[st.st];
            return '<div class="card act-row" id="act-' + esc(a.id) + '"><i class="status-dot ' + d[0] + '" title="' + d[1] + '"></i><div><b>' + esc(a.nombre) + '</b><div class="small muted">' +
              '<span class="badge ' + (a.fuente === 'oficial' ? 'green' : 'blue') + '">' + (a.fuente === 'oficial' ? 'Oficial' : 'Laboratorio') + '</span> ' + esc(a.frecuencia || '') + ' · ' + esc(a.equipo || '') + (a.componente ? ' · ' + esc(a.componente) : '') + (a.responsable ? ' · ' + esc(a.responsable) : '') +
              (a.proc ? ' · <a href="' + esc(H.routeFor(a.proc) || a.proc) + '">Procedimiento</a>' : '') + (a.fuente_url ? ' · ' + H.srcLink(a.fuente_url, 'Fuente') : '') + '</div>' + (a.nota ? '<div class="small">' + esc(a.nota) + '</div>' : '') + '</div>' +
              '<div class="when small">' + (st.st === 'evento' ? (st.last ? 'Último: ' + H.fmtDate(st.last) : d[1]) : st.last ? 'Último: ' + H.fmtDate(st.last) + '<br><b>Próximo: ' + H.fmtDate(st.next) + '</b>' + (st.left < 0 ? ' <span class="badge red">' + (-st.left) + ' días de atraso</span>' : '') : 'Sin registro inicial') +
              '<br><button class="btn sm" data-reg="' + esc(a.id) + '">' + ic('plus', 'sm') + ' Registrar</button></div></div>';
          }).join('') + '</div>';
        } else if (vista === 'mes') {
          const [y, mo] = mes.split('-').map(Number); const first = new Date(y, mo - 1, 1); const days = new Date(y, mo, 0).getDate(); const off = (first.getDay() + 6) % 7;
          const due = {}; acts.forEach((a) => { const st = H.maintStatus(a, log); if (st.next) (due[st.next] = due[st.next] || []).push([a, st]); });
          const done = {}; log.forEach((r) => { (done[r.fecha] = done[r.fecha] || []).push(r); });
          const name = first.toLocaleDateString('es-PA', { month: 'long', year: 'numeric' });
          html += '<div class="cal"><div class="row cal-nav"><button class="btn sm" data-mon="-1" aria-label="Mes anterior">' + ic('chevL', 'sm') + '</button><b style="text-transform:capitalize">' + esc(name) + '</b><button class="btn sm" data-mon="1" aria-label="Mes siguiente">' + ic('chevR', 'sm') + '</button><button class="btn sm ghost" data-mon="0">Hoy</button></div><div class="cal-grid">' +
            ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'].map((d) => '<div class="cal-h">' + d + '</div>').join('') + '<div class="cal-d empty"></div>'.repeat(off);
          for (let d = 1; d <= days; d++) {
            const iso = mes + '-' + String(d).padStart(2, '0');
            html += '<div class="cal-d' + (iso === H.today() ? ' today' : '') + '"><span class="cal-n">' + d + '</span>' + (due[iso] || []).map(([a, st]) => '<span class="cal-ev ' + DOT[st.st][0] + '" title="' + esc(a.nombre) + '">' + esc(a.nombre) + '</span>').join('') + (done[iso] || []).map((r) => '<span class="cal-ev done" title="Realizado: ' + esc(r.actividad) + '">✓ ' + esc(r.actividad) + '</span>').join('') + '</div>';
          }
          html += '</div><p class="small muted">Se muestran las próximas revisiones calculadas (color según estado) y las actividades realizadas (✓).</p></div>';
        } else {
          html += histHTML();
        }
        el.innerHTML = html;
      };
      const histHTML = () => {
        const q = norm(el._q || ''), eq = el._eq || '';
        const l = getLog().filter((r) => (!eq || r.equipo === eq) && (!q || norm(COLS.map((c) => r[c[0]] || '').join(' ')).indexOf(q) >= 0)).sort((a, b) => (a.fecha < b.fecha ? 1 : -1));
        return '<div class="row filters"><input class="input" data-hq type="search" placeholder="Buscar en el historial…" value="' + esc(el._q || '') + '" style="max-width:300px" aria-label="Buscar en el historial"><select class="input" data-heq style="max-width:200px" aria-label="Equipo"><option value="">Todos los equipos</option>' + EQUIPOS.map((x) => '<option' + (x === eq ? ' selected' : '') + '>' + x + '</option>').join('') + '</select><span class="small muted">' + l.length + ' registros</span></div>' +
          '<div class="table-wrap hist-table"><table class="t"><thead><tr><th>Fecha</th><th>Actividad</th><th>Equipo / componente</th><th>Responsable</th><th>Estado</th><th>Próxima</th><th class="no-print"></th></tr></thead><tbody>' +
          (l.map((r) => '<tr><td>' + H.fmtDate(r.fecha) + '</td><td><b>' + esc(r.actividad || actName(r.actividadId)) + '</b>' + (r.problema ? '<br><span class="small muted">' + esc(r.problema) + '</span>' : '') + (r.observaciones ? '<br><span class="small">' + esc(r.observaciones) + '</span>' : '') + '</td><td>' + esc(r.equipo || '') + (r.componente ? '<br><span class="small muted">' + esc(r.componente) + '</span>' : '') + '</td><td>' + esc(r.responsable || '') + (r.horas ? '<br><span class="small muted">' + esc(r.horas) + ' h</span>' : '') + '</td><td>' + esc(r.estado || '') + '</td><td>' + H.fmtDate(r.proxima) + '</td><td class="no-print"><button class="icon-btn" data-edit="' + esc(r.id) + '" aria-label="Editar">' + ic('edit', 'sm') + '</button><button class="icon-btn" data-delr="' + esc(r.id) + '" aria-label="Eliminar">' + ic('trash', 'sm') + '</button></td></tr>').join('') || '<tr><td colspan="7" class="muted">Sin registros. Use «Registrar actividad».</td></tr>') + '</tbody></table></div>' +
          '<p class="small muted">Los datos se guardan solo en este navegador y no se sincronizan entre computadoras. Exporte un respaldo JSON con regularidad.</p>';
      };
      el.addEventListener('click', (e) => {
        const t = e.target.closest('[data-mt],[data-reg],[data-mg],[data-vw],[data-mon],[data-edit],[data-delr]'); if (!t) return;
        if (t.dataset.mt === 'new') form({}, draw);
        else if (t.dataset.mt === 'csv') H.maintCSV();
        else if (t.dataset.mt === 'json') H.maintJSON();
        else if (t.dataset.mt === 'imp') H.maintImport(draw);
        else if (t.dataset.mt === 'print') { if (vista !== 'hist') { vista = 'hist'; draw(); } H.printElement($('.hist-table', el), 'Historial de mantenimiento'); }
        else if (t.dataset.reg) form({ actividadId: t.dataset.reg }, draw);
        else if ('mg' in t.dataset) { grupo = t.dataset.mg; vista = 'lista'; draw(); }
        else if (t.dataset.vw) { vista = t.dataset.vw; draw(); }
        else if (t.dataset.mon) { const d = t.dataset.mon === '0' ? new Date() : new Date(+mes.slice(0, 4), +mes.slice(5) - 1 + (+t.dataset.mon), 1); mes = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0'); draw(); }
        else if (t.dataset.edit) form(getLog().find((r) => r.id === t.dataset.edit), draw);
        else if (t.dataset.delr) H.confirm('¿Eliminar este registro del historial? Esta acción no se puede deshacer.', () => { setLog(getLog().filter((r) => r.id !== t.dataset.delr)); H.toast('Registro eliminado'); draw(); });
      });
      el.addEventListener('input', (e) => {
        if (e.target.matches('[data-hq]')) { el._q = e.target.value; const p = e.target.selectionStart; draw(); const n = $('[data-hq]', el); n.focus(); n.setSelectionRange(p, p); }
        if (e.target.matches('[data-horas]')) H.store.set('mant.horas', e.target.value);
      });
      el.addEventListener('change', (e) => { if (e.target.matches('[data-heq]')) { el._eq = e.target.value; draw(); } });
      draw();
      if (o.a) setTimeout(() => { const x = document.getElementById('act-' + o.a); if (x) { x.scrollIntoView({ block: 'center' }); x.classList.add('flash'); } }, 80);
    }
  });
  H.registerModule('registro-mantenimiento', Object.assign({}, H.modules['calendario-mantenimiento'], { t: 'Registro e historial de mantenimiento', icon: 'clipboard', render(el, o) { H.modules['calendario-mantenimiento'].render(el, Object.assign({}, o, { vista: 'hist' })); } }));

  /* ---------- Tabla del programa (estática) ---------- */
  H.registerModule('tabla-mantenimiento', {
    t: 'Programa de mantenimiento', icon: 'calendar', href: '#/mantenimiento',
    render(el) {
      const log = getLog();
      el.innerHTML = M().grupos.map((g) => { const acts = M().actividades.filter((a) => a.g === g.id); if (!acts.length) return ''; return '<h4>' + esc(g.t) + '</h4><div class="table-wrap"><table class="t"><thead><tr><th>Actividad</th><th>Equipo · componente</th><th>Frecuencia</th><th>Responsable</th><th>Fuente</th><th>Estado</th></tr></thead><tbody>' +
        acts.map((a) => { const st = H.maintStatus(a, log); return '<tr><td><b>' + esc(a.nombre) + '</b>' + (a.herramientas ? '<br><span class="small muted">Herramientas: ' + esc(a.herramientas) + '</span>' : '') + (a.proc ? '<br><a class="small" href="' + esc(H.routeFor(a.proc) || a.proc) + '">Procedimiento</a>' : '') + '</td><td>' + esc(a.equipo || '') + (a.componente ? ' · ' + esc(a.componente) : '') + '</td><td>' + esc(a.frecuencia || '') + (a.tiempo ? '<br><span class="small muted">' + esc(a.tiempo) + '</span>' : '') + '</td><td>' + esc(a.responsable || '') + '</td><td>' + (a.fuente === 'oficial' ? '<span class="badge green">Oficial</span>' : '<span class="badge blue">Laboratorio</span>') + (a.fuente_url ? '<br>' + H.srcLink(a.fuente_url, 'ver') : '') + '</td><td><i class="status-dot ' + DOT[st.st][0] + '"></i> ' + DOT[st.st][1] + (st.next ? '<br><span class="small">' + H.fmtDate(st.next) + '</span>' : '') + '</td></tr>'; }).join('') + '</tbody></table></div>'; }).join('');
    }
  });

  H.route(/^\/mantenimiento$/, (main) => {
    main.innerHTML = '<div class="page wide">' + H.pageHead('calendar', 'Capítulos 26 y 38', 'Calendario y registro de mantenimiento', 'Frecuencias oficiales de Formlabs y recomendaciones del laboratorio, claramente diferenciadas. Registre cada actividad para calcular las próximas revisiones. Los datos se guardan solo en este navegador: exporte respaldos periódicos.') + '<div class="tool-body"></div></div>';
    H.modules['calendario-mantenimiento'].render($('.tool-body', main), Object.assign({ embedded: false }, H.params()));
  });
})();
