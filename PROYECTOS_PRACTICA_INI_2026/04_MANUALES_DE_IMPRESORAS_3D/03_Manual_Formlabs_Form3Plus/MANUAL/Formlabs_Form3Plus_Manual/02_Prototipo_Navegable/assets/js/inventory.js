/* =====================================================================
   Control de tanques, cartuchos y solvente (registro manual).
   Ningún dato se lee de la impresora: el usuario los anota a partir de la
   pantalla táctil, Dashboard o PreForm. Se guardan solo en este navegador.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $, norm } = H;
  const ic = H.icon;
  const T = () => H.tanques || { versiones: [], vida_por_material: [] };
  const mats = () => (H.materiales || []).map((m) => m.nombre + (m.version ? ' ' + m.version : ''));
  const AVISO = '<div class="callout notice"><p>Registro manual. El manual no se conecta con la impresora ni lee sensores: anote los datos que muestra la pantalla táctil, PreForm o Dashboard. Los datos quedan solo en este navegador y no se sincronizan entre computadoras; exporte respaldos periódicos. Los umbrales de las alertas (30 días sin inspección o desde el llenado del solvente, 150 mL restantes y 30 días para el vencimiento) son criterios internos del laboratorio. Los avisos de 75 días con resina y 600 h de impresión solo invitan a comparar con la vida útil oficial del tanque según el material (capítulo 8).</p></div>';

  /* Definición de cada inventario */
  const KINDS = {
    tanques: {
      t: 'Control de tanques de resina', icon: 'tank', key: 'inv.tanques', label: 'tanque',
      cols: [['codigo', 'Identificador', 'text', true], ['version', 'Versión del tanque', 'tversion'], ['material', 'Material asignado', 'material', true], ['lleno', 'Fecha en que se llenó con resina', 'date'], ['horas', 'Horas de impresión acumuladas (si se registran)', 'number'], ['ultima', 'Última inspección', 'date'], ['estado', 'Estado', ['En uso', 'Almacenado con resina', 'Almacenado vacío', 'En observación', 'Retirado']], ['ubicacion', 'Ubicación', 'text'], ['obs', 'Observaciones (rayas, nubosidad, residuos)', 'textarea']],
      alerts(r) {
        const a = []; if (r.estado === 'Retirado') return a;
        if (r.ultima && H.daysBetween(r.ultima, H.today()) > 30) a.push(['amber', 'Sin inspección registrada en más de 30 días']);
        if (r.lleno && H.daysBetween(r.lleno, H.today()) > 75) a.push(['amber', H.daysBetween(r.lleno, H.today()) + ' días con resina: compare con la vida máxima indicada por Formlabs para este material (capítulo 8)']);
        if (+r.horas >= 600) a.push(['amber', r.horas + ' h de impresión: compare con la vida de referencia del tanque para este material (capítulo 8)']);
        if (r.estado === 'En observación') a.push(['amber', 'Marcado en observación: revise la película antes de imprimir']);
        if (/raya|nubos|turbi|perfor|fuga|daño|dañad/i.test(r.obs || '')) a.push(['red', 'Las observaciones mencionan daño: verifique según el capítulo 8 antes de usarlo']);
        return a;
      }
    },
    cartuchos: {
      t: 'Control de cartuchos de resina', icon: 'cartridge', key: 'inv.cartuchos', label: 'cartucho',
      cols: [['codigo', 'Identificador interno', 'text', true], ['material', 'Material', 'material', true], ['lote', 'Lote (etiqueta)', 'text'], ['vence', 'Fecha de vencimiento (etiqueta)', 'date'], ['abierto', 'Fecha de apertura / primer uso', 'date'], ['restante', 'Resina restante estimada (mL)', 'number'], ['estado', 'Estado', ['Sin abrir', 'En uso', 'Almacenado abierto', 'Vacío', 'Desechado según SDS']], ['ubicacion', 'Ubicación', 'text'], ['obs', 'Observaciones', 'textarea']],
      alerts(r) {
        const a = []; if (/Vacío|Desechado/.test(r.estado || '')) return a;
        if (r.vence) { const d = H.daysBetween(H.today(), r.vence); if (d < 0) a.push(['red', 'Vencido según la etiqueta (' + H.fmtDate(r.vence) + '). Consulte la SDS y al proveedor antes de usarlo']); else if (d <= 30) a.push(['amber', 'Vence en ' + d + ' días']); }
        if (r.restante !== '' && r.restante != null && +r.restante <= 150) a.push(['amber', 'Poca resina registrada: prepare un cartucho de reemplazo']);
        return a;
      }
    },
    solventes: {
      t: 'Control de solvente (Form Wash)', icon: 'flask', key: 'inv.solventes', label: 'registro de solvente',
      cols: [['equipo', 'Equipo de lavado', ['Form Wash (1.ª gen.)', 'Form Wash (2.ª gen.)', 'Lavado manual / Finish Kit', 'Otro']], ['solvente', 'Solvente', ['IPA (alcohol isopropílico)', 'TPM', 'Otro (ver observaciones)']], ['llenado', 'Fecha de llenado o cambio', 'date', true], ['concentracion', 'Medición de concentración (si se mide)', 'text'], ['metodo', 'Método de medición', ['', 'Hidrómetro', 'Otro']], ['materiales', 'Materiales lavados', 'text'], ['estado', 'Estado', ['En uso', 'Pendiente de cambio', 'Retirado para disposición']], ['obs', 'Observaciones (color, turbidez, olor)', 'textarea']],
      alerts(r) {
        const a = []; if (/Retirado/.test(r.estado || '')) return a;
        if (r.estado === 'Pendiente de cambio') a.push(['amber', 'Pendiente de cambio de solvente (ver capítulo 21)']);
        if (r.llenado && H.daysBetween(r.llenado, H.today()) > 30) a.push(['amber', 'Más de 30 días desde el llenado: mida la concentración o revise su estado']);
        if (/turbi|lechos|opac/i.test(r.obs || '')) a.push(['amber', 'Solvente turbio o saturado: reemplácelo según el capítulo 21']);
        return a;
      }
    }
  };
  const getL = (k) => H.store.get(KINDS[k].key, []);
  const setL = (k, l) => H.store.set(KINDS[k].key, l);

  function field(c, r) {
    const [k, lab, type, req] = c; const v = r[k] == null ? '' : r[k];
    let input;
    if (Array.isArray(type)) input = '<select class="input" name="' + k + '">' + type.map((o) => '<option value="' + esc(o) + '"' + (o === v ? ' selected' : '') + '>' + esc(o || '—') + '</option>').join('') + '</select>';
    else if (type === 'textarea') input = '<textarea class="input" name="' + k + '">' + esc(v) + '</textarea>';
    else if (type === 'material') input = '<input class="input" name="' + k + '" list="dl-mats" value="' + esc(v) + '"' + (req ? ' required' : '') + '><datalist id="dl-mats">' + mats().map((m) => '<option value="' + esc(m) + '">').join('') + '</datalist>';
    else if (type === 'tversion') input = '<input class="input" name="' + k + '" list="dl-tv" value="' + esc(v) + '"><datalist id="dl-tv">' + T().versiones.map((x) => '<option value="' + esc(x.nombre) + '">').join('') + '</datalist>';
    else input = '<input class="input" name="' + k + '" type="' + type + '" value="' + esc(v) + '"' + (req ? ' required' : '') + (type === 'number' ? ' min="0" step="any"' : '') + '>';
    return '<label class="field' + (type === 'textarea' ? ' span2' : '') + '">' + esc(lab) + (req ? ' *' : '') + input + '</label>';
  }
  function form(k, rec, done) {
    const K = KINDS[k]; rec = rec || {};
    const m = H.modal({ title: (rec.id ? 'Editar ' : 'Agregar ') + K.label, size: 'lg', body: '<form class="mform"><div class="form-grid">' + K.cols.map((c) => field(c, rec)).join('') + '</div><div class="row" style="justify-content:flex-end;margin-top:12px"><button type="button" class="btn" data-close>Cancelar</button><button class="btn primary" type="submit">' + ic('check', 'sm') + ' Guardar</button></div></form>' });
    const fm = $('form', m.el);
    fm.addEventListener('submit', (e) => {
      e.preventDefault(); const o = {}; new FormData(fm).forEach((v, kk) => { o[kk] = String(v).trim(); });
      if (K.cols.some((c) => c[3] && !o[c[0]])) { H.toast('Complete los campos obligatorios (*)'); return; }
      o.id = rec.id || H.uid(); o.act = new Date().toISOString();
      const l = getL(k).filter((x) => x.id !== o.id); l.push(o); setL(k, l); m.close(); H.toast('Guardado'); done();
    });
  }

  function renderKind(k, el, o) {
    const K = KINDS[k]; let q = '', fe = '';
    const shown = K.cols.slice(0, 7);
    const draw = () => {
      const all = getL(k);
      const l = all.filter((r) => (!fe || r.estado === fe) && (!q || norm(K.cols.map((c) => r[c[0]] || '').join(' ')).indexOf(norm(q)) >= 0));
      const nAl = all.filter((r) => K.alerts(r).length).length;
      const estados = (K.cols.find((c) => c[0] === 'estado') || [])[2] || [];
      el.innerHTML = (o.embedded ? '' : AVISO) +
        '<div class="row filters"><button class="btn primary" data-iv="new">' + ic('plus', 'sm') + ' Agregar ' + K.label + '</button><input class="input" type="search" data-iq placeholder="Buscar…" value="' + esc(q) + '" style="max-width:240px" aria-label="Buscar"><select class="input" data-ife style="max-width:220px" aria-label="Estado"><option value="">Todos los estados</option>' + estados.map((s) => '<option' + (s === fe ? ' selected' : '') + '>' + esc(s) + '</option>').join('') + '</select>' +
        '<span class="small muted">' + l.length + ' de ' + all.length + (nAl ? ' · <b class="txt-amber">' + nAl + ' con alertas</b>' : '') + '</span>' +
        '<span style="margin-left:auto" class="row"><button class="btn sm" data-iv="csv">' + ic('download', 'sm') + ' CSV</button><button class="btn sm" data-iv="json">' + ic('download', 'sm') + ' JSON</button><button class="btn sm" data-iv="imp">' + ic('upload', 'sm') + ' Importar</button><button class="btn sm ghost" data-iv="print">' + ic('print', 'sm') + ' Imprimir</button></span></div>' +
        '<div class="table-wrap inv-table"><table class="t"><thead><tr>' + shown.map((c) => '<th>' + esc(c[1]) + '</th>').join('') + '<th>Alertas</th><th class="no-print"></th></tr></thead><tbody>' +
        (l.map((r) => { const al = K.alerts(r); return '<tr>' + shown.map((c) => '<td>' + (c[2] === 'date' ? H.fmtDate(r[c[0]]) : esc(r[c[0]] || '')) + '</td>').join('') + '<td>' + (al.map((a) => '<span class="badge ' + a[0] + '">' + esc(a[1]) + '</span>').join(' ') || '<span class="small muted">—</span>') + (r.obs ? '<div class="small muted">' + esc(r.obs) + '</div>' : '') + '</td><td class="no-print nowrap"><button class="icon-btn" data-ied="' + esc(r.id) + '" aria-label="Editar">' + ic('edit', 'sm') + '</button><button class="icon-btn" data-idel="' + esc(r.id) + '" aria-label="Eliminar">' + ic('trash', 'sm') + '</button></td></tr>'; }).join('') ||
          '<tr><td colspan="' + (shown.length + 2) + '" class="muted">Sin registros.</td></tr>') + '</tbody></table></div>';
    };
    el.addEventListener('click', (e) => {
      const t = e.target.closest('[data-iv],[data-ied],[data-idel]'); if (!t) return;
      const v = t.dataset.iv;
      if (v === 'new') form(k, {}, draw);
      else if (v === 'csv') H.download(k + '_form3plus_' + H.today() + '.csv', H.toCSV([K.cols.map((c) => c[1])].concat(getL(k).map((r) => K.cols.map((c) => r[c[0]] || '')))), 'text/csv');
      else if (v === 'json') H.download(k + '_form3plus_' + H.today() + '.json', JSON.stringify({ tipo: 'f3p-' + k, version: 1, exportado: new Date().toISOString(), registros: getL(k) }, null, 2), 'application/json');
      else if (v === 'imp') H.pickFile('.json', (txt) => { try { const d = JSON.parse(txt); const recs = Array.isArray(d) ? d : d.registros; if (!Array.isArray(recs)) throw new Error('formato no válido'); const l = getL(k); recs.forEach((r) => { r.id = r.id || H.uid(); const i = l.findIndex((x) => x.id === r.id); if (i >= 0) l[i] = r; else l.push(r); }); setL(k, l); H.toast(recs.length + ' registros importados'); draw(); } catch (err) { H.toast('No se pudo importar: ' + err.message); } });
      else if (v === 'print') H.printElement($('.inv-table', el), K.t);
      else if (t.dataset.ied) form(k, getL(k).find((r) => r.id === t.dataset.ied), draw);
      else if (t.dataset.idel) H.confirm('¿Eliminar este registro? Esta acción no se puede deshacer.', () => { setL(k, getL(k).filter((r) => r.id !== t.dataset.idel)); draw(); });
    });
    el.addEventListener('input', (e) => { if (e.target.matches('[data-iq]')) { q = e.target.value; const p = e.target.selectionStart; draw(); const n = $('[data-iq]', el); n.focus(); n.setSelectionRange(p, p); } });
    el.addEventListener('change', (e) => { if (e.target.matches('[data-ife]')) { fe = e.target.value; draw(); } });
    draw();
  }
  Object.keys(KINDS).forEach((k) => H.registerModule('control-' + k, { t: KINDS[k].t, icon: KINDS[k].icon, href: '#/inventario?vista=' + k, render: (el, o) => renderKind(k, el, o) }));

  /** Resumen de alertas para Inicio. */
  H.invSummary = () => Object.keys(KINDS).reduce((n, k) => n + getL(k).filter((r) => KINDS[k].alerts(r).length).length, 0);

  /* ---------- Tabla de versiones y vida útil de tanques ---------- */
  H.registerModule('tabla-vida-tanques', {
    t: 'Versiones y vida útil de tanques', icon: 'tank', href: '',
    render(el, o) {
      const d = T(); const f = o.material ? o.material.split(',').map((x) => norm(x.trim())) : null;
      const nombres = f && H.filteredMats ? H.filteredMats({ material: o.material }).map((m) => norm(m.nombre)) : [];
      const terms = nombres.length ? nombres : (f || []);
      const vida = d.vida_por_material.filter((v) => !f || terms.some((x) => norm(v.material).indexOf(x.replace(/-/g, ' ')) >= 0 || norm(v.material).indexOf(x) >= 0));
      el.innerHTML = (d.versiones.length ? '<div class="table-wrap"><table class="t"><thead><tr><th>Tanque</th><th>Compatibilidad</th><th>Características</th><th>Vida útil indicada</th><th>Fuente</th></tr></thead><tbody>' +
        d.versiones.map((v) => '<tr><td><b>' + esc(v.nombre) + '</b>' + (v.notas ? '<br><span class="small muted">' + esc(v.notas) + '</span>' : '') + '</td><td>' + esc(v.compatibilidad || '') + '</td><td>' + H.list(v.caracteristicas) + '</td><td>' + esc(v.vida_util || '') + '</td><td>' + H.srcLink(v.fuente, 'Formlabs') + '</td></tr>').join('') + '</tbody></table></div>' : '') +
        (vida.length ? '<h4>Indicaciones por material</h4><div class="table-wrap"><table class="t"><thead><tr><th>Material</th><th>Tanque</th><th>Indicación</th><th>Fuente</th></tr></thead><tbody>' +
          vida.map((v) => '<tr><td>' + esc(v.material) + '</td><td>' + esc(v.tanque || '') + '</td><td>' + esc(v.indicacion || '') + '</td><td>' + H.srcLink(v.fuente, 'Formlabs') + '</td></tr>').join('') + '</tbody></table></div>' : '') ||
        '<p class="muted">Sin datos de tanques.</p>';
    }
  });

  H.route(/^\/inventario$/, (main) => {
    const p = H.params(); let v = KINDS[p.vista] ? p.vista : 'tanques';
    main.innerHTML = '<div class="page wide">' + H.pageHead('inventory', 'Capítulos 8, 7, 21 y 35', 'Control de tanques, cartuchos y solvente', 'Inventario local para seguir el estado de tanques, cartuchos y solvente de lavado, con alertas calculadas a partir de los datos que usted registra.') +
      AVISO + '<div class="segmented" role="tablist" style="margin:8px 0 14px">' + Object.keys(KINDS).map((k) => '<button role="tab" data-ivk="' + k + '" aria-selected="' + (k === v) + '">' + ic(KINDS[k].icon, 'sm') + ' ' + esc(KINDS[k].t.replace(/^Control de /, '').replace(/^./, (c) => c.toUpperCase())) + '</button>').join('') + '</div><div class="tool-body"></div></div>';
    const box = $('.tool-body', main);
    let boxRef = box;
    main.addEventListener('click', (e) => {
      const b = e.target.closest('[data-ivk]'); if (!b) return; v = b.dataset.ivk;
      main.querySelectorAll('[data-ivk]').forEach((x) => x.setAttribute('aria-selected', x === b));
      const n = boxRef.cloneNode(false); boxRef.replaceWith(n); boxRef = n; renderKind(v, n, { embedded: true });
      history.replaceState(null, '', '#/inventario?vista=' + v);
    });
    renderKind(v, boxRef, { embedded: true });
  });
})();
