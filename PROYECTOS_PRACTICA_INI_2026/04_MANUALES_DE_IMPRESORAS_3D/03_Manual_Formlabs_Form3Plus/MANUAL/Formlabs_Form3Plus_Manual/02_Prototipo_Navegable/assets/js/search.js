/* =====================================================================
   Búsqueda global: índice local de capítulos, secciones, procedimientos,
   componentes, resinas, errores, defectos, diagnósticos, mantenimiento,
   accesorios, vídeos, glosario y referencias. Tolera tildes y errores
   de escritura leves. Funciona sin conexión.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P;
  const { esc, norm, strip, $, $$ } = H;
  let INDEX = null;

  function add(I, o) { o.nt = norm(o.t); o.nk = norm(o.k || ''); I.push(o); }
  function buildIndex() {
    const I = [];
    (H.chapters || []).forEach((c) => {
      add(I, { g: 'Capítulos', icon: c.icon || 'book', t: c.n + '. ' + c.titulo, s: c.resumen, href: '#/cap/' + c.n, k: c.titulo + ' ' + c.resumen, w: 3 });
      // Secciones con su texto completo
      const parts = String(c.html || '').split(/<section\b/i).slice(1);
      parts.forEach((chunk) => {
        const id = (chunk.match(/id="([^"]+)"/) || [])[1];
        const t = strip((chunk.match(/<h2[^>]*>([\s\S]*?)<\/h2>/i) || [])[1] || '');
        if (id && t) add(I, { g: 'Secciones', icon: 'file', t: t, s: 'Cap. ' + c.n + ' · ' + c.titulo, href: '#/cap/' + c.n + '/' + id, k: strip(chunk).slice(0, 6000), w: 2 });
        const re = /<div class="proc"[^>]*id="([^"]+)"[^>]*data-t="([^"]+)"/g; let m;
        while ((m = re.exec(chunk))) add(I, { g: 'Procedimientos', icon: 'wrench', t: m[2], s: 'Cap. ' + c.n + ' · ' + c.titulo, href: '#/cap/' + c.n + '/' + m[1], k: m[2], w: 3 });
        const rc = /<ul class="checklist"[^>]*id="([^"]+)"[^>]*data-t="([^"]+)"/g;
        while ((m = rc.exec(chunk))) add(I, { g: 'Listas de verificación', icon: 'checkSq', t: m[2], s: 'Cap. ' + c.n, href: '#/cap/' + c.n + '/' + m[1], k: m[2], w: 2 });
      });
    });
    ((H.componentes && H.componentes.componentes) || []).forEach((c) => add(I, { g: 'Componentes', icon: 'target', t: c.nombre, s: c.en || '', href: '#/componentes?c=' + c.id, k: [c.nombre, c.en, c.funcion, c.ubicacion, (c.problemas || []).join(' ')].join(' '), w: 3 }));
    (H.materiales || []).forEach((m) => add(I, { g: 'Resinas', icon: 'flask', t: m.nombre + (m.version ? ' ' + m.version : ''), s: m.descripcion, href: '#/resinas?m=' + m.id, k: [m.nombre, m.descripcion, (m.aplicaciones || []).join(' ')].join(' '), w: 3 }));
    (H.errors || []).forEach((e) => add(I, { g: 'Errores y mensajes', icon: 'hash', t: (e.codigo ? e.codigo + ' · ' : '') + (e.mensaje || e.titulo_es), s: e.titulo_es || e.descripcion, href: '#/errores?e=' + e.id, k: [e.codigo, e.mensaje, e.titulo_es, e.descripcion, (e.causas || []).join(' '), e.componente].join(' '), w: 3 }));
    (H.defects || []).forEach((d) => add(I, { g: 'Defectos de impresión', icon: 'grid', t: d.t, s: d.desc, href: '#/defectos?d=' + d.id, k: [d.t, (d.alias || []).join(' '), d.desc, d.reconocer, (d.causas || []).join(' ')].join(' '), w: 3 }));
    ((H.diag && H.diag.arboles) || []).forEach((d) => add(I, { g: 'Diagnóstico', icon: 'pulse', t: d.titulo, s: d.categoria, href: '#/diagnostico/' + d.id, k: d.titulo + ' ' + (d.sintomas || []).join(' '), w: 4 }));
    ((H.maint && H.maint.actividades) || []).forEach((a) => add(I, { g: 'Mantenimiento', icon: 'calendar', t: a.nombre, s: a.frecuencia + ' · ' + (a.equipo || ''), href: '#/mantenimiento?a=' + a.id, k: [a.nombre, a.componente, a.equipo, a.herramientas].join(' '), w: 2 }));
    (H.accesorios || []).forEach((a) => add(I, { g: 'Accesorios y repuestos', icon: 'cart', t: a.nombre, s: (a.fabricante || '') + (a.pn ? ' · ' + a.pn : ''), href: '#/accesorios?a=' + a.id, k: [a.nombre, a.pn, a.funcion, a.grupo, a.compatibilidad].join(' '), w: 2 }));
    (H.videos || []).forEach((v) => add(I, { g: 'Vídeos', icon: 'video', t: v.t, s: (v.dur || '') + ' · ' + (v.canal || ''), href: '#/videos?v=' + v.id, k: [v.t, v.orig, v.tema].join(' '), w: 1 }));
    (H.glossary || []).forEach((g) => add(I, { g: 'Glosario', icon: 'book-open', t: g.t + (g.en && g.en !== g.t ? ' (' + g.en + ')' : ''), s: g.def, href: '#/glosario?t=' + encodeURIComponent(g.t), k: g.t + ' ' + (g.en || '') + ' ' + g.def, w: 2 }));
    (H.refs || []).forEach((r) => add(I, { g: 'Referencias', icon: 'link', t: r.titulo, s: r.autor, href: '#/referencias?r=' + r.id, k: r.titulo + ' ' + (r.descripcion || ''), w: 1 }));
    return I;
  }
  H.searchIndex = () => (INDEX = INDEX || buildIndex());

  // Distancia de edición limitada (para errores de escritura leves)
  function near(a, b) {
    if (Math.abs(a.length - b.length) > 1) return false;
    let i = 0, j = 0, d = 0;
    while (i < a.length && j < b.length) {
      if (a[i] === b[j]) { i++; j++; continue; }
      if (++d > 1) return false;
      if (a.length > b.length) i++; else if (b.length > a.length) j++; else { i++; j++; }
    }
    return d + (a.length - i) + (b.length - j) <= 1;
  }
  const STOP = { de: 1, la: 1, el: 1, los: 1, las: 1, un: 1, una: 1, y: 1, o: 1, en: 1, se: 1, no: 0, que: 1, con: 1, por: 1, para: 1, del: 1, al: 1, mi: 1, me: 1, le: 1, lo: 1, es: 1 };
  H.search = function (q, limitPerGroup) {
    INDEX = INDEX || buildIndex();
    const toks = norm(q).split(/[^a-z0-9+.-]+/).filter((t) => t && !STOP[t]); if (!toks.length) return [];
    const out = [];
    INDEX.forEach((x) => {
      let sc = 0, miss = 0;
      for (const t of toks) {
        const it = x.nt.indexOf(t);
        if (it >= 0) sc += it === 0 ? 7 : 5;
        else if (x.nk.indexOf(t) >= 0) sc += 1.5;
        else if (t.length >= 5 && (x.nt + ' ' + x.nk.slice(0, 1500)).split(/[^a-z0-9]+/).some((w) => w.length >= 4 && near(w, t))) sc += 0.8;
        else miss++;
      }
      if (miss > Math.floor(toks.length / 3)) return;
      sc = sc * (x.w || 1) - miss * 2;
      if (sc > 0) out.push(Object.assign({ sc }, x));
    });
    out.sort((a, b) => b.sc - a.sc);
    const per = {}; return out.filter((x) => { per[x.g] = (per[x.g] || 0) + 1; return per[x.g] <= (limitPerGroup || 6); });
  };
  H.highlight = function (text, q) {
    const toks = norm(q).split(/\s+/).filter((t) => t.length > 1); if (!toks.length) return esc(text);
    const n = norm(text); const marks = [];
    toks.forEach((t) => { const i = n.indexOf(t); if (i >= 0) marks.push([i, i + t.length]); });
    if (!marks.length) return esc(text);
    marks.sort((a, b) => a[0] - b[0]);
    let r = '', last = 0;
    marks.forEach(([a, b]) => { if (a < last) return; r += esc(text.slice(last, a)) + '<mark>' + esc(text.slice(a, b)) + '</mark>'; last = b; });
    return r + esc(text.slice(last));
  };
  H.SUGERENCIAS = ['la pieza no se pega a la plataforma', 'tanque no detectado', 'cambiar resina', 'limpiar ventana óptica', 'curado Grey Resin', 'Flame Retardant lavado', 'pieza pegajosa', 'impresión fallida', 'cartucho no baja resina', 'actualizar firmware'];

  /** Paleta de búsqueda (Ctrl + K). */
  H.openSearch = function (initial) {
    const m = H.modal({
      raw: true, title: 'Buscar en el manual',
      body: '<div class="cmd"><div class="cmd-in">' + H.icon('search') + '<input type="search" placeholder="Buscar componentes, resinas, procedimientos, problemas, errores…" aria-label="Buscar en el manual" autocomplete="off"></div>' +
        '<div class="cmd-results" role="listbox"></div><div class="cmd-foot"><span><kbd>↑</kbd> <kbd>↓</kbd> navegar</span><span><kbd>Enter</kbd> abrir</span><span><kbd>Esc</kbd> cerrar</span></div></div>'
    });
    const input = $('input', m.el), box = $('.cmd-results', m.el); let sel = 0, items = [];
    function draw() {
      const q = input.value.trim();
      if (!q) {
        box.innerHTML = '<div class="cmd-group">Sugerencias</div>' + H.SUGERENCIAS.map((s) => '<a class="cmd-item" data-sug="' + esc(s) + '"><span class="ci">' + H.icon('search', 'sm') + '</span><span class="ct"><b>' + esc(s) + '</b></span></a>').join('');
        items = $$('.cmd-item', box); sel = 0; mark(); return;
      }
      const res = H.search(q, 5);
      const all = '<a class="cmd-item ask" href="#/buscar?q=' + encodeURIComponent(q) + '"><span class="ci">' + H.icon('list', 'sm') + '</span><span class="ct"><b>Ver todos los resultados de «' + esc(q) + '»</b><small>Página de resultados agrupados por tipo</small></span></a>';
      if (!res.length) { box.innerHTML = '<div class="empty-state">' + H.icon('search') + '<p>Sin coincidencias para «' + esc(q) + '». Pruebe con otras palabras o abra el diagnóstico interactivo.</p></div>'; items = []; return; }
      let g = '', html = all;
      res.forEach((r, i) => {
        if (r.g !== g) { g = r.g; html += '<div class="cmd-group">' + esc(g) + '</div>'; }
        html += '<a class="cmd-item" href="' + r.href + '" data-i="' + i + '"><span class="ci">' + H.icon(r.icon || 'file', 'sm') + '</span><span class="ct"><b>' + H.highlight(r.t, q) + '</b><small>' + esc((r.s || '').slice(0, 140)) + '</small></span></a>';
      });
      box.innerHTML = html; items = $$('.cmd-item', box); sel = 0; mark();
    }
    function mark() { items.forEach((it, i) => it.classList.toggle('sel', i === sel)); const it = items[sel]; if (it) it.scrollIntoView({ block: 'nearest' }); }
    function go(it) {
      if (!it) return;
      if (it.dataset.sug) { input.value = it.dataset.sug; draw(); input.focus(); return; }
      m.close(); location.hash = it.getAttribute('href');
    }
    input.addEventListener('input', draw);
    input.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, items.length - 1); mark(); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); mark(); e.preventDefault(); }
      else if (e.key === 'Enter') { go(items[sel]); e.preventDefault(); }
    });
    box.addEventListener('click', (e) => { const it = e.target.closest('.cmd-item'); if (it) { e.preventDefault(); go(it); } });
    input.value = initial || ''; draw();
  };

  /** Lista de resultados agrupados (página «Buscar» y buscador de síntomas del inicio). */
  H.resultsHTML = function (q, per) {
    const res = H.search(q, per || 8);
    if (!res.length) return '<div class="empty-state">' + H.icon('search') + '<p>Sin coincidencias para «' + esc(q) + '».</p><p><a class="btn" href="#/diagnostico">' + H.icon('pulse', 'sm') + ' Abrir el diagnóstico interactivo</a></p></div>';
    const order = ['Diagnóstico', 'Errores y mensajes', 'Defectos de impresión', 'Procedimientos', 'Secciones', 'Componentes', 'Resinas', 'Mantenimiento', 'Listas de verificación', 'Capítulos', 'Accesorios y repuestos', 'Glosario', 'Vídeos', 'Referencias'];
    const groups = {}; res.forEach((r) => { (groups[r.g] = groups[r.g] || []).push(r); });
    return Object.keys(groups).sort((a, b) => order.indexOf(a) - order.indexOf(b)).map((g) =>
      '<div class="res-group"><h3>' + esc(g) + ' <span class="badge">' + groups[g].length + '</span></h3><div class="res-list">' +
      groups[g].map((r) => '<a class="res-item" href="' + r.href + '"><span class="ci">' + H.icon(r.icon || 'file', 'sm') + '</span><span class="ct"><b>' + H.highlight(r.t, q) + '</b><small>' + esc((r.s || '').slice(0, 180)) + '</small></span>' + H.icon('chevR', 'sm') + '</a>').join('') + '</div></div>').join('');
  };
})();
