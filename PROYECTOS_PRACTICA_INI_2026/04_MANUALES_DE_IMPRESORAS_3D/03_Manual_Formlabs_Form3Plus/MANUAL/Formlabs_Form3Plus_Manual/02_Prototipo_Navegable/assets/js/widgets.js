/* =====================================================================
   Componentes de contenido: avisos de seguridad, figuras, procedimientos
   con pasos marcables, listas de verificación, tablas, enlaces internos y
   montaje de los módulos interactivos dentro de los capítulos.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, $, $$ } = H;

  /* ---------- Registro de módulos interactivos ---------- */
  H.modules = {};
  /** id: identificador usado en data-mod; def: { t: título, icon, href: página propia, render(el, opts) } */
  H.registerModule = (id, def) => { H.modules[id] = def; };
  H.mount = function (el) {
    const id = el.dataset.mod; const def = H.modules[id];
    if (!def) { el.innerHTML = '<p class="muted small">Módulo «' + esc(id) + '» no disponible.</p>'; return; }
    const opts = Object.assign({}, el.dataset, { embedded: true });
    el.innerHTML = '<div class="row mod-head">' + H.icon(def.icon || 'sparkle', 'sm') + '<b>' + esc(def.t) + '</b>' +
      (def.href ? '<a class="btn sm ghost" style="margin-left:auto" href="' + def.href + '">Abrir en pantalla completa ' + H.icon('arrowR', 'sm') + '</a>' : '') + '</div><div class="mod-body"></div>';
    try { def.render($('.mod-body', el), opts); } catch (err) { console.error(err); $('.mod-body', el).innerHTML = '<p class="muted">No se pudo cargar el módulo: ' + esc(err.message) + '</p>'; }
  };

  /* ---------- Avisos ---------- */
  const SIG = {
    danger: ['PELIGRO', 'alert'], warning: ['ADVERTENCIA', 'alert'], caution: ['PRECAUCIÓN', 'alert'], notice: ['AVISO', 'info'],
    tip: ['CONSEJO', 'star'], verificar: ['PENDIENTE DE CONFIRMAR', 'clipboard'], acp: ['RECOMENDACIÓN DEL LABORATORIO', 'user'], oficial: ['INDICACIÓN OFICIAL', 'shield']
  };
  H.SIG = SIG;
  function enhanceCallout(c) {
    if (c.dataset.done) return; c.dataset.done = '1';
    const type = Object.keys(SIG).find((k) => c.classList.contains(k)) || 'notice';
    const body = document.createElement('div'); while (c.firstChild) body.appendChild(c.firstChild);
    const sig = document.createElement('b'); sig.className = 'sig'; sig.textContent = SIG[type][0] + (c.dataset.t ? ' · ' + c.dataset.t : '');
    body.insertBefore(sig, body.firstChild);
    const ico = document.createElement('div'); ico.className = 'ico'; ico.innerHTML = H.icon(SIG[type][1], 'sm');
    c.appendChild(ico); c.appendChild(body);
  }

  /* ---------- Secciones ---------- */
  function enhanceSection(sec, ch) {
    const h2 = sec.querySelector(':scope > h2'); if (!h2 || sec.querySelector('.sec-head')) return;
    const m = h2.textContent.match(/^\s*(\d+(?:\.\d+)*)\s+(.*)$/);
    const head = document.createElement('div'); head.className = 'sec-head';
    const id = sec.id;
    head.innerHTML = '<span class="n">' + esc(m ? m[1] : '') + '</span><h2>' + esc(m ? m[2] : h2.textContent) + '</h2>' +
      '<button class="icon-btn no-print" data-bm="' + esc(id) + '" data-bml="' + esc((ch ? 'Cap. ' + ch.n + ' · ' : '') + h2.textContent.trim()) + '" aria-pressed="' + H.isBookmarked(id) + '" aria-label="Marcador" title="Agregar o quitar marcador">' + H.icon(H.isBookmarked(id) ? 'bookmarkFill' : 'bookmark', 'sm') + '</button>';
    h2.replaceWith(head);
  }

  /* ---------- Procedimientos ---------- */
  function enhanceProc(p) {
    if (p.dataset.done) return; p.dataset.done = '1';
    const id = p.id || ('proc-' + H.uid());
    const key = 'pasos.' + id;
    const done = H.store.get(key, {});
    const meta = p.querySelector('dl.proc-meta');
    const head = document.createElement('div'); head.className = 'proc-head';
    const nivel = meta ? (meta.querySelector('.tag[class*="nivel-"]') || {}).outerHTML || '' : '';
    head.innerHTML = '<span class="proc-ico">' + H.icon('wrench', 'sm') + '</span><div class="proc-title"><small>Procedimiento</small><b>' + esc(p.dataset.t || 'Procedimiento') + '</b></div>' + nivel +
      '<span class="proc-prog no-print" aria-live="polite"></span>' +
      '<button class="btn sm ghost no-print" data-proc-reset title="Desmarcar todos los pasos">' + H.icon('refresh', 'sm') + ' Reiniciar</button>';
    p.insertBefore(head, p.firstChild);
    if (meta) {
      meta.classList.add('kv');
      const pairs = []; let dt = null;
      Array.from(meta.children).forEach((n) => { if (n.tagName === 'DT') dt = n; else if (n.tagName === 'DD' && dt) { pairs.push([dt, n]); dt = null; } });
      meta.innerHTML = '';
      pairs.forEach(([a, b]) => { const d = document.createElement('div'); d.appendChild(a); d.appendChild(b); meta.appendChild(d); });
    }
    const steps = $$(':scope > ol.steps > li', p);
    steps.forEach((li, i) => {
      li.classList.add('step');
      const ck = document.createElement('label'); ck.className = 'step-check no-print';
      ck.innerHTML = '<input type="checkbox" ' + (done[i] ? 'checked' : '') + ' aria-label="Paso ' + (i + 1) + ' hecho"><span>Hecho</span>';
      li.insertBefore(ck, li.firstChild);
      if (done[i]) li.classList.add('is-done');
    });
    const prog = $('.proc-prog', head);
    const upd = () => { const n = steps.filter((li) => li.classList.contains('is-done')).length; prog.textContent = steps.length ? n + ' / ' + steps.length + ' pasos' : ''; prog.classList.toggle('ok', n === steps.length && n > 0); };
    upd();
    p.addEventListener('change', (e) => {
      const li = e.target.closest('li.step'); if (!li || !e.target.matches('.step-check input')) return;
      const i = steps.indexOf(li); const d = H.store.get(key, {}); if (e.target.checked) d[i] = 1; else delete d[i];
      H.store.set(key, d); li.classList.toggle('is-done', e.target.checked); upd();
    });
    p.addEventListener('click', (e) => {
      if (!e.target.closest('[data-proc-reset]')) return;
      H.store.set(key, {}); steps.forEach((li) => { li.classList.remove('is-done'); const c = li.querySelector('.step-check input'); if (c) c.checked = false; }); upd();
    });
    const v = p.querySelector(':scope > .verify'); if (v && !v.querySelector('.vh')) v.insertAdjacentHTML('afterbegin', '<b class="vh">' + H.icon('check', 'sm') + ' Cómo comprobar el resultado</b>');
    const s = p.querySelector(':scope > .stop'); if (s && !s.querySelector('.vh')) s.insertAdjacentHTML('afterbegin', '<b class="vh">' + H.icon('stop', 'sm') + ' Detenga el trabajo y pida asistencia si…</b>');
  }

  /* ---------- Listas de verificación ---------- */
  H.checklistState = (id) => H.store.get('cl.' + id, {});
  function enhanceChecklist(ul) {
    if (ul.dataset.done) return; ul.dataset.done = '1';
    const id = ul.id || ('cl-' + H.uid());
    const st = H.checklistState(id);
    const items = $$(':scope > li', ul);
    items.forEach((li, i) => {
      const txt = li.innerHTML;
      li.innerHTML = '<label class="cl-item"><input type="checkbox" ' + (st[i] ? 'checked' : '') + '><span>' + txt + '</span></label>';
      if (st[i]) li.classList.add('is-done');
    });
    const wrap = document.createElement('div'); wrap.className = 'checklist-box';
    ul.parentNode.insertBefore(wrap, ul);
    wrap.innerHTML = '<div class="cl-head"><span class="proc-ico">' + H.icon('checkSq', 'sm') + '</span><div class="proc-title"><small>Lista de verificación</small><b>' + esc(ul.dataset.t || 'Lista') + '</b></div><span class="cl-prog"></span>' +
      '<button class="btn sm ghost no-print" data-cl-reset title="Desmarcar todo">' + H.icon('refresh', 'sm') + ' Reiniciar</button>' +
      '<button class="btn sm ghost no-print" data-cl-print title="Imprimir esta lista">' + H.icon('print', 'sm') + ' Imprimir</button></div>';
    wrap.appendChild(ul);
    const prog = $('.cl-prog', wrap);
    const upd = () => { const n = items.filter((li) => li.classList.contains('is-done')).length; prog.innerHTML = '<span class="meter"><i style="width:' + (items.length ? n / items.length * 100 : 0) + '%"></i></span> ' + n + '/' + items.length; };
    upd();
    wrap.addEventListener('change', (e) => {
      const li = e.target.closest('li'); if (!li) return; const i = items.indexOf(li);
      const s = H.checklistState(id); if (e.target.checked) s[i] = 1; else delete s[i]; H.store.set('cl.' + id, s);
      li.classList.toggle('is-done', e.target.checked); upd();
    });
    wrap.addEventListener('click', (e) => {
      if (e.target.closest('[data-cl-reset]')) { H.store.set('cl.' + id, {}); items.forEach((li) => { li.classList.remove('is-done'); li.querySelector('input').checked = false; }); upd(); }
      if (e.target.closest('[data-cl-print]')) H.printElement(wrap, ul.dataset.t);
    });
  }

  /** Imprime solo un bloque (lista, tabla, registro). */
  H.printElement = function (el, title) {
    const w = document.createElement('div'); w.className = 'print-scope';
    w.innerHTML = '<div class="print-head"><b>' + esc(H.cfg.titulo || 'Manual Formlabs Form 3+') + '</b><span>' + esc(title || '') + '</span><span>' + H.fmtDate(H.today()) + '</span></div>' + el.outerHTML;
    document.body.appendChild(w); document.body.classList.add('printing-scope');
    const done = () => { w.remove(); document.body.classList.remove('printing-scope'); window.removeEventListener('afterprint', done); };
    window.addEventListener('afterprint', done);
    setTimeout(() => { window.print(); setTimeout(done, 1500); }, 60);
  };

  /* ---------- Enlaces ---------- */
  function enhanceLinks(root) {
    $$('a[href]', root).forEach((a) => {
      const h = a.getAttribute('href');
      if (/^https?:/i.test(h)) { a.target = '_blank'; a.rel = 'noopener'; a.classList.add('ext'); }
      else if (/^#(s\d+-|proc-|cl-|cap-)/.test(h)) { const r = H.routeFor(h); if (r) a.setAttribute('href', r); }
    });
  }

  /* ---------- Mejora de un bloque de contenido ---------- */
  H.enhance = function (root, ch) {
    $$('section.sec', root).forEach((s) => enhanceSection(s, ch));
    $$('.callout', root).forEach(enhanceCallout);
    $$('figure.fig[data-img]', root).forEach((f) => {
      const cap = f.querySelector('figcaption'); const cls = Array.from(f.classList).filter((c) => c !== 'fig').join(' ');
      const tmp = document.createElement('div'); tmp.innerHTML = H.figure(f.dataset.img, { caption: cap ? cap.textContent.trim() : '', cls });
      f.replaceWith(tmp.firstChild);
    });
    $$('figure.fig.diagram', root).forEach((f) => { f.classList.add('diagram-fig'); });
    $$('dl.kv', root).forEach((dl) => {
      if (dl.closest('.proc-meta') || dl.dataset.done) return; dl.dataset.done = '1';
      const pairs = []; let dt = null;
      Array.from(dl.children).forEach((n) => { if (n.tagName === 'DT') dt = n; else if (n.tagName === 'DD' && dt) { pairs.push([dt, n]); dt = null; } });
      if (!pairs.length) return; dl.innerHTML = ''; pairs.forEach(([a, b]) => { const d = document.createElement('div'); d.appendChild(a); d.appendChild(b); dl.appendChild(d); });
    });
    $$('.proc', root).forEach(enhanceProc);
    $$('ul.checklist', root).forEach(enhanceChecklist);
    $$('table.t', root).forEach((t) => { if (!t.closest('.table-wrap')) { const w = document.createElement('div'); w.className = 'table-wrap'; t.parentNode.insertBefore(w, t); w.appendChild(t); } });
    enhanceLinks(root);
    $$('.module-embed[data-mod]', root).forEach(H.mount);
  };

  /* Marcadores en secciones (delegado) */
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-bm]'); if (!b) return;
    const on = H.toggleBookmark(b.dataset.bm, b.dataset.bml);
    b.setAttribute('aria-pressed', on); b.innerHTML = H.icon(on ? 'bookmarkFill' : 'bookmark', 'sm');
  });

  /* ---------- Pequeñas piezas reutilizables ---------- */
  H.sevHTML = (n) => '<span class="sev s' + n + '" title="Gravedad ' + n + ' de 3"><i></i><i></i><i></i></span>';
  H.srcLink = (url, label) => url ? '<a class="ext" href="' + esc(url) + '" target="_blank" rel="noopener">' + esc(label || 'Fuente oficial') + '</a>' : '';
  H.chips = (opts, cur, attr) => '<div class="chip-row" role="group">' + opts.map((o) => '<button type="button" class="chip" ' + attr + '="' + esc(o[0]) + '" aria-pressed="' + (o[0] === cur) + '">' + esc(o[1]) + '</button>').join('') + '</div>';
  H.list = (arr, cls) => (arr && arr.length ? '<ul class="' + (cls || '') + '">' + arr.map((x) => '<li>' + esc(x) + '</li>').join('') + '</ul>' : '');
  H.pageHead = (eyebrowIcon, eyebrow, title, lead) => '<nav class="breadcrumb" aria-label="Ruta de navegación"><a href="#/">' + H.icon('home', 'sm') + ' Inicio</a>' + H.icon('chevR', 'sm') + '<span>' + esc(title) + '</span></nav>' +
    '<div class="eyebrow">' + H.icon(eyebrowIcon, 'sm') + esc(eyebrow) + '</div><h1>' + esc(title) + '</h1>' + (lead ? '<p class="lead">' + lead + '</p>' : '');
})();
