/* =====================================================================
   Calculadora de costos de impresión (estimación).
   Ningún precio se inventa: los campos empiezan vacíos o con el precio
   publicado que figure en los datos verificados (con fecha y fuente).
   Moneda: USD o balboas (B/.); el balboa está a la par con el dólar.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $, norm } = H;
  const ic = H.icon;
  const KEY = 'calc.ultimo', SAVED = 'calc.guardados';
  const num = (v) => { const n = parseFloat(String(v == null ? '' : v).replace(',', '.')); return isFinite(n) ? n : 0; };
  const fmt = (v, cur) => (cur === 'PAB' ? 'B/. ' : 'USD ') + v.toLocaleString('es-PA', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const accBy = (re) => (H.accesorios || []).find((a) => a.precio && a.precio.valor && re.test(norm(a.id + ' ' + a.nombre)));

  const FIELDS = [
    { g: 'Resina', f: [
      ['material', 'Material', 'mat'],
      ['precio_l', 'Precio de la resina por litro', 'money', 'Precio de compra del cartucho de 1 L, con envío e impuestos si los conoce.'],
      ['vol', 'Volumen estimado de la impresión (mL)', 'n', 'Cifra que muestra PreForm para el trabajo.'],
      ['sop_aparte', 'Sumar soportes y base por separado', 'chk', 'Márquelo solo si el volumen anterior no incluye soportes ni base. Compruebe en el resumen de PreForm qué incluye la cifra para no contarlos dos veces.'],
      ['vol_sop', 'Volumen de soportes y base (mL)', 'n'],
      ['desperdicio', 'Margen por desperdicio (%)', 'n', 'Supuesto del laboratorio (resina que queda en piezas fallidas, goteo y limpieza). Ajústelo con su experiencia.']
    ] },
    { g: 'Desgaste del tanque', f: [
      ['tanque_precio', 'Precio del tanque', 'money'],
      ['tanque_vida', 'Vida útil de referencia del tanque (horas de impresión)', 'n', 'Formlabs la expresa en horas de impresión o días con resina según el material (capítulo 8). Se reparte según el tiempo de impresión del trabajo.']
    ] },
    { g: 'Lavado', f: [
      ['solv_precio', 'Precio del solvente por litro', 'money'],
      ['solv_litros', 'Litros por llenado del equipo de lavado', 'n'],
      ['solv_lavados', 'Trabajos lavados por llenado (estimado)', 'n']
    ] },
    { g: 'Energía y mano de obra', f: [
      ['horas', 'Tiempo de impresión (h)', 'n', 'Estimación de PreForm. Se usa para la energía y el desgaste del tanque.'],
      ['kw', 'Consumo medio estimado del sistema (kW)', 'n', 'Si no lo ha medido, deje 0 en lugar de suponer un valor.'],
      ['kwh', 'Tarifa eléctrica por kWh', 'money'],
      ['mo_horas', 'Horas de trabajo del operador', 'n', 'Preparación, retirada, lavado, curado y acabado.'],
      ['mo_tarifa', 'Costo por hora del operador', 'money']
    ] },
    { g: 'Otros', f: [
      ['otros', 'Otros consumibles (guantes, papel, lija…)', 'money'],
      ['piezas', 'Número de piezas en el trabajo', 'n']
    ] }
  ];

  function compute(v) {
    const ml = num(v.vol) + (v.sop_aparte ? num(v.vol_sop) : 0);
    const mlT = ml * (1 + num(v.desperdicio) / 100);
    const r = {
      resina: mlT / 1000 * num(v.precio_l),
      tanque: num(v.tanque_vida) > 0 ? num(v.tanque_precio) * num(v.horas) / num(v.tanque_vida) : 0,
      lavado: num(v.solv_lavados) > 0 ? num(v.solv_precio) * num(v.solv_litros) / num(v.solv_lavados) : 0,
      energia: num(v.horas) * num(v.kw) * num(v.kwh),
      mano: num(v.mo_horas) * num(v.mo_tarifa),
      otros: num(v.otros)
    };
    r.total = Object.values(r).reduce((a, b) => a + b, 0);
    r.pieza = num(v.piezas) > 0 ? r.total / num(v.piezas) : r.total;
    r.ml = mlT;
    return r;
  }

  H.registerModule('calculadora-costos', {
    t: 'Calculadora de costos', icon: 'calc', href: '#/calculadora',
    render(el0) {
      el0.innerHTML = '<div class="calc-root"></div>'; const el = el0.firstChild;
      const v = Object.assign({ cur: 'USD', piezas: 1, desperdicio: '' }, H.store.get(KEY, {}));
      const mats = (H.materiales || []);
      const tank = accBy(/tanque|tank/);
      const ipa = accBy(/\bipa\b|isopropil/);
      const input = (k, lab, type, hint) => {
        let i;
        if (type === 'mat') i = '<select class="input" name="material"><option value="">— Elija o escriba el precio manualmente —</option>' + mats.map((m) => '<option value="' + esc(m.id) + '"' + (v.material === m.id ? ' selected' : '') + '>' + esc(m.nombre + (m.version ? ' ' + m.version : '')) + '</option>').join('') + '</select>';
        else if (type === 'chk') i = '<input type="checkbox" name="' + k + '"' + (v[k] ? ' checked' : '') + '>';
        else i = '<input class="input" name="' + k + '" inputmode="decimal" type="number" min="0" step="any" value="' + esc(v[k] == null ? '' : v[k]) + '">';
        return '<label class="field' + (type === 'chk' ? ' chk-field' : '') + '" data-f="' + k + '">' + (type === 'chk' ? i + ' <span>' + esc(lab) + '</span>' : '<span>' + esc(lab) + (type === 'money' ? ' (<span data-cur-lab>' + (v.cur === 'PAB' ? 'B/.' : 'USD') + '</span>)' : '') + '</span>' + i) + (hint ? '<span class="small muted">' + esc(hint) + '</span>' : '') + '</label>';
      };
      el.innerHTML = '<div class="calc"><div class="calc-form"><div class="row" style="margin-bottom:12px"><span class="small muted">Moneda</span><div class="segmented sm" role="radiogroup" aria-label="Moneda"><button type="button" data-cur="USD" aria-checked="' + (v.cur === 'USD') + '" aria-selected="' + (v.cur === 'USD') + '">Dólares (USD)</button><button type="button" data-cur="PAB" aria-checked="' + (v.cur === 'PAB') + '" aria-selected="' + (v.cur === 'PAB') + '">Balboas (B/.)</button></div><span class="small muted">El balboa está a la par con el dólar (1 B/. = 1 USD).</span></div>' +
        '<form>' + FIELDS.map((g) => '<fieldset class="card flat"><legend>' + esc(g.g) + '</legend><div class="form-grid">' + g.f.map((f) => input.apply(null, f)).join('') + '</div><div class="calc-src small" data-src="' + esc(g.g) + '"></div></fieldset>').join('') + '</form></div>' +
        '<aside class="calc-out card"><h3>' + ic('calc', 'sm') + ' Estimación</h3><div data-out></div><div class="row" style="margin-top:12px"><button class="btn sm" data-c="save">' + ic('bookmark', 'sm') + ' Guardar estimación</button><button class="btn sm ghost" data-c="print">' + ic('print', 'sm') + ' Imprimir</button><button class="btn sm ghost" data-c="reset">' + ic('refresh', 'sm') + ' Limpiar</button></div>' +
        '<p class="small muted">Estimación orientativa. No incluye depreciación del equipo, plataformas, mantenimiento ni gestión de residuos. Los precios cambian: anote la fecha de cada precio.</p></aside></div>' +
        '<h4 style="margin-top:22px">Estimaciones guardadas</h4><div data-saved></div>';
      const fm = $('form', el);
      const src = (g, html) => { const x = el.querySelector('[data-src="' + g + '"]'); if (x) x.innerHTML = html; };
      const refreshSrc = () => {
        const m = mats.find((x) => x.id === v.material);
        src('Resina', m && m.precio && m.precio.valor ? 'Precio publicado: <b>' + esc(m.precio.moneda || 'USD') + ' ' + esc(m.precio.valor) + '</b> (' + esc(m.precio.fecha || '') + ') ' + H.srcLink(m.precio.url, 'fuente') + ' <button type="button" class="btn sm ghost" data-use="precio_l" data-val="' + esc(m.precio.valor) + '">Usar este precio</button><br><span class="muted">Precio de lista del fabricante; no incluye envío, impuestos ni recargos de importación a Panamá.</span>' : m ? 'No hay precio verificado para este material en el manual: anote el precio de su cotización.' : '');
        const tv = (H.tanques && H.tanques.versiones || []).filter((t) => t.vida_util).map((t) => esc(t.nombre) + ': ' + esc(t.vida_util)).join(' · ');
        src('Desgaste del tanque', (tank ? 'Precio publicado del ' + esc(tank.nombre) + ': <b>' + esc(tank.precio.moneda || 'USD') + ' ' + esc(tank.precio.valor) + '</b> (' + esc(tank.precio.fecha || '') + ') ' + H.srcLink(tank.precio.url, 'fuente') + ' <button type="button" class="btn sm ghost" data-use="tanque_precio" data-val="' + esc(tank.precio.valor) + '">Usar</button><br>' : '') + (tv ? '<span class="muted">Referencia de vida útil: ' + tv + '</span>' : ''));
        src('Lavado', ipa ? 'Precio publicado de ' + esc(ipa.nombre) + ': <b>' + esc(ipa.precio.moneda || 'USD') + ' ' + esc(ipa.precio.valor) + '</b> (' + esc(ipa.precio.fecha || '') + ') ' + H.srcLink(ipa.precio.url, 'fuente') + ' · Verifique a qué volumen corresponde antes de usarlo como precio por litro.' : '');
      };
      const out = () => {
        const r = compute(v); const cur = v.cur;
        $('[data-out]', el).innerHTML = '<table class="t calc-t"><tbody>' +
          [['Resina (' + r.ml.toFixed(1) + ' mL con margen)', r.resina], ['Desgaste del tanque', r.tanque], ['Lavado (solvente)', r.lavado], ['Energía', r.energia], ['Mano de obra', r.mano], ['Otros consumibles', r.otros]].map((x) => '<tr><td>' + esc(x[0]) + '</td><td class="num">' + fmt(x[1], cur) + '</td></tr>').join('') +
          '<tr class="tot"><td><b>Total del trabajo</b></td><td class="num"><b>' + fmt(r.total, cur) + '</b></td></tr>' + (num(v.piezas) > 1 ? '<tr class="tot"><td><b>Costo por pieza</b> (' + num(v.piezas) + ')</td><td class="num"><b>' + fmt(r.pieza, cur) + '</b></td></tr>' : '') + '</tbody></table>' +
          (r.total > 0 ? '<div class="calc-bar" aria-hidden="true">' + [['resina', 'c1'], ['tanque', 'c2'], ['lavado', 'c3'], ['energia', 'c4'], ['mano', 'c5'], ['otros', 'c6']].map((x) => r[x[0]] > 0 ? '<i class="' + x[1] + '" style="width:' + (r[x[0]] / r.total * 100).toFixed(2) + '%" title="' + x[0] + '"></i>' : '').join('') + '</div>' : '<p class="small muted">Complete al menos el precio de la resina y el volumen.</p>');
        el.querySelector('[data-f="vol_sop"]').style.display = v.sop_aparte ? '' : 'none';
        $$c('[data-cur-lab]').forEach((x) => { x.textContent = cur === 'PAB' ? 'B/.' : 'USD'; });
        H.store.set(KEY, v);
      };
      const $$c = (s) => Array.from(el.querySelectorAll(s));
      const savedList = () => {
        const l = H.store.get(SAVED, []);
        $('[data-saved]', el).innerHTML = l.length ? '<div class="table-wrap saved-table"><table class="t"><thead><tr><th>Fecha</th><th>Nombre</th><th>Material</th><th>Volumen</th><th>Total</th><th class="no-print"></th></tr></thead><tbody>' + l.map((s) => { const r = compute(s.v); const m = mats.find((x) => x.id === s.v.material); return '<tr><td>' + H.fmtDate(s.f) + '</td><td>' + esc(s.n) + '</td><td>' + esc(m ? m.nombre : '—') + '</td><td>' + r.ml.toFixed(1) + ' mL</td><td>' + fmt(r.total, s.v.cur) + '</td><td class="no-print nowrap"><button class="btn sm ghost" data-load="' + esc(s.id) + '">Cargar</button><button class="icon-btn" data-dels="' + esc(s.id) + '" aria-label="Eliminar">' + ic('trash', 'sm') + '</button></td></tr>'; }).join('') + '</tbody></table></div><div class="row" style="margin-top:8px"><button class="btn sm" data-c="csv">' + ic('download', 'sm') + ' Exportar CSV</button></div>' : '<p class="small muted">Aún no hay estimaciones guardadas en este navegador.</p>';
      };
      fm.addEventListener('input', (e) => { const t = e.target; if (!t.name) return; v[t.name] = t.type === 'checkbox' ? t.checked : t.value; if (t.name === 'material') refreshSrc(); out(); });
      fm.addEventListener('change', (e) => { const t = e.target; if (t.name === 'material' || t.type === 'checkbox') { v[t.name] = t.type === 'checkbox' ? t.checked : t.value; refreshSrc(); out(); } });
      el.addEventListener('click', (e) => {
        const t = e.target.closest('[data-cur],[data-use],[data-c],[data-load],[data-dels]'); if (!t) return;
        if (t.dataset.cur) { v.cur = t.dataset.cur; $$c('[data-cur]').forEach((b) => { b.setAttribute('aria-selected', b === t); b.setAttribute('aria-checked', b === t); }); out(); savedList(); }
        else if (t.dataset.use) { v[t.dataset.use] = t.dataset.val; fm[t.dataset.use].value = t.dataset.val; out(); }
        else if (t.dataset.c === 'reset') H.confirm('¿Limpiar todos los campos de la calculadora?', () => { H.store.set(KEY, { cur: v.cur, piezas: 1 }); H.modules['calculadora-costos'].render(el0); }, 'Limpiar');
        else if (t.dataset.c === 'print') H.printElement($('.calc-out', el), 'Estimación de costos de impresión');
        else if (t.dataset.c === 'save') {
          const m = H.modal({ title: 'Guardar estimación', body: '<form><label class="field">Nombre o referencia del trabajo<input class="input" name="n" required></label><div class="row" style="justify-content:flex-end;margin-top:12px"><button type="button" class="btn" data-close>Cancelar</button><button class="btn primary">Guardar</button></div></form>' });
          $('form', m.el).addEventListener('submit', (ev) => { ev.preventDefault(); const n = ev.target.n.value.trim(); if (!n) return; const l = H.store.get(SAVED, []); l.unshift({ id: H.uid(), f: H.today(), n, v: Object.assign({}, v) }); H.store.set(SAVED, l); m.close(); savedList(); H.toast('Estimación guardada'); });
        }
        else if (t.dataset.c === 'csv') { const l = H.store.get(SAVED, []); H.download('estimaciones_costos_form3plus_' + H.today() + '.csv', H.toCSV([['Fecha', 'Nombre', 'Moneda', 'Material', 'Volumen con margen (mL)', 'Resina', 'Tanque', 'Lavado', 'Energía', 'Mano de obra', 'Otros', 'Total', 'Piezas', 'Costo por pieza']].concat(l.map((s) => { const r = compute(s.v); const m = mats.find((x) => x.id === s.v.material); return [s.f, s.n, s.v.cur, m ? m.nombre : '', r.ml.toFixed(1), r.resina.toFixed(2), r.tanque.toFixed(2), r.lavado.toFixed(2), r.energia.toFixed(2), r.mano.toFixed(2), r.otros.toFixed(2), r.total.toFixed(2), s.v.piezas || 1, r.pieza.toFixed(2)]; }))), 'text/csv'); }
        else if (t.dataset.load) { const s = H.store.get(SAVED, []).find((x) => x.id === t.dataset.load); if (s) { H.store.set(KEY, s.v); H.modules['calculadora-costos'].render(el0); H.toast('Estimación cargada'); } }
        else if (t.dataset.dels) H.confirm('¿Eliminar esta estimación guardada?', () => { H.store.set(SAVED, H.store.get(SAVED, []).filter((x) => x.id !== t.dataset.dels)); savedList(); });
      });
      refreshSrc(); out(); savedList();
    }
  });
  H.calcCompute = compute;
  H.toolPage(/^\/calculadora$/, 'calculadora-costos', 'calc', 'Capítulo 36', 'Calculadora de costos de impresión', 'Estime el costo de un trabajo en dólares o balboas a partir del volumen de PreForm, el precio de la resina, el desgaste del tanque, el solvente, la energía y la mano de obra. Es una estimación: use precios de sus propias cotizaciones.');
})();
