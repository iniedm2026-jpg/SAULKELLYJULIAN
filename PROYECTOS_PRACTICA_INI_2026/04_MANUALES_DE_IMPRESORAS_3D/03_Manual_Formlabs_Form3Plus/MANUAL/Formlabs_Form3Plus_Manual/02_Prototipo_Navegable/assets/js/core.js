/* =====================================================================
   Manual interactivo Formlabs Form 3+ — Núcleo de la aplicación
   Utilidades, almacenamiento local, imágenes, visor ampliado, QR, tema,
   barra lateral, enrutador por hash y arranque.
   Arquitectura heredada del manual Bambu Lab H2S (División de Ingeniería).
   No se comunica con la impresora ni con servicios externos.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.F3P = window.F3P || {};

  /* ---------- Utilidades ---------- */
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const strip = (html) => String(html || '').replace(/<svg[\s\S]*?<\/svg>/gi, ' ').replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, ' ').trim();
  Object.assign(H, { $, $$, esc, norm, strip });
  H.cfg = H.config || {};

  /* ---------- Almacenamiento local (tolerante a fallos) ---------- */
  const mem = {};
  const PREFIX = 'f3p.';
  H.store = {
    get(k, d) {
      try { const v = localStorage.getItem(PREFIX + k); return v == null ? (k in mem ? mem[k] : d) : JSON.parse(v); }
      catch (e) { return k in mem ? mem[k] : d; }
    },
    set(k, v) {
      mem[k] = v;
      try { localStorage.setItem(PREFIX + k, JSON.stringify(v)); return true; } catch (e) { return false; }
    },
    keys() { const out = []; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && k.indexOf(PREFIX) === 0) out.push(k.slice(PREFIX.length)); } } catch (e) { return Object.keys(mem); } return out; }
  };

  /* ---------- Descargas, CSV y fechas ---------- */
  H.download = function (name, content, mime) {
    const blob = new Blob([content], { type: (mime || 'text/plain') + ';charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 400);
  };
  H.toCSV = function (rows) {
    const q = (v) => { const s = String(v == null ? '' : v); return /[",\n;]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
    return '﻿' + rows.map((r) => r.map(q).join(',')).join('\r\n');
  };
  H.today = () => { const d = new Date(); return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10); };
  H.addDays = (iso, n) => { const d = new Date(iso + 'T12:00:00'); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10); };
  H.daysBetween = (a, b) => Math.round((new Date(b + 'T12:00:00') - new Date(a + 'T12:00:00')) / 86400000);
  H.fmtDate = (iso) => { if (!iso) return '—'; const p = String(iso).split('-'); return p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : iso; };
  H.uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  /** Lee un archivo elegido por el usuario y devuelve su texto. */
  H.pickFile = function (accept, cb) {
    const inp = document.createElement('input'); inp.type = 'file'; inp.accept = accept || '.json';
    inp.addEventListener('change', () => { const f = inp.files && inp.files[0]; if (!f) return; const r = new FileReader(); r.onload = () => cb(String(r.result), f.name); r.readAsText(f); });
    inp.click();
  };

  /* ---------- Avisos breves y ventanas modales ---------- */
  H.toast = function (msg) {
    let z = $('.toast-zone');
    if (!z) { z = document.createElement('div'); z.className = 'toast-zone'; z.setAttribute('role', 'status'); document.body.appendChild(z); }
    const t = document.createElement('div'); t.className = 'toast'; t.innerHTML = H.icon('check', 'sm') + '<span>' + esc(msg) + '</span>';
    z.appendChild(t); setTimeout(() => t.remove(), 2800);
  };
  H.modal = function (o) {
    const prev = document.activeElement;
    const bd = document.createElement('div'); bd.className = 'modal-backdrop';
    bd.innerHTML = '<div class="modal ' + (o.size || '') + '" role="dialog" aria-modal="true" aria-label="' + esc(o.title || '') + '">' +
      (o.raw ? o.body : '<div class="modal-head"><h2>' + esc(o.title || '') + '</h2><button class="icon-btn" data-close aria-label="Cerrar">' + H.icon('x') + '</button></div><div class="modal-body">' + o.body + '</div>') + '</div>';
    const close = () => { bd.remove(); document.removeEventListener('keydown', onKey); if (prev && prev.focus) prev.focus(); if (o.onClose) o.onClose(); };
    const onKey = (e) => { if (e.key === 'Escape') close(); };
    bd.addEventListener('mousedown', (e) => { if (e.target === bd) close(); });
    bd.addEventListener('click', (e) => { if (e.target.closest('[data-close]')) close(); });
    document.addEventListener('keydown', onKey);
    document.body.appendChild(bd);
    const f = bd.querySelector('input, select, textarea, button:not([data-close])') || bd.querySelector('button');
    if (f) setTimeout(() => f.focus(), 30);
    return { el: bd, close };
  };
  /** Confirmación accesible (sustituye a window.confirm). */
  H.confirm = function (msg, onYes, yesLabel) {
    const m = H.modal({ title: 'Confirmar', body: '<p>' + esc(msg) + '</p><div class="row" style="justify-content:flex-end"><button class="btn" data-close>Cancelar</button><button class="btn danger-btn" data-yes>' + esc(yesLabel || 'Eliminar') + '</button></div>' });
    m.el.querySelector('[data-yes]').addEventListener('click', () => { m.close(); onYes(); });
  };

  /* ---------- Imágenes: registro, figuras y fotos pendientes ---------- */
  H.IMG_ROOT = 'assets/images/';
  H.LAB_ROOT = 'assets/images/laboratorio/';
  H.photoById = {};
  (H.photos || []).forEach((p) => { H.photoById[p.id] = p; });
  H.P = (id) => H.photoById[id];
  H.photoSrc = (p) => (p.tipo === 'pendiente' ? H.LAB_ROOT + p.archivo : H.IMG_ROOT + (p.web || ''));
  H.isLabDone = (id) => !!(H.store.get('fotosTomadas', {})[id]);
  H.labPhotos = () => (H.photos || []).filter((p) => p.tipo === 'pendiente');

  /** HTML de una figura a partir del registro de imágenes. o: {caption, cls, compact} */
  H.figure = function (id, o) {
    o = o || {};
    const p = H.P(id);
    if (!p) return '<figure class="photo-slot natural none"><div class="ph-frame"><div class="ph-placeholder">' + H.icon('image', 'lg') + '<span>Imagen «' + esc(id) + '» no registrada</span></div></div></figure>';
    const cap = o.caption || p.descripcion || '';
    if (p.tipo === 'pendiente') {
      return '<figure class="photo-slot lab-slot ' + (o.cls || '') + '" data-img="' + esc(p.id) + '">' +
        '<div class="ph-frame"><img data-lab="' + esc(p.id) + '" src="' + esc(H.photoSrc(p)) + '" alt="' + esc(cap) + '" loading="lazy" draggable="false">' +
        '<div class="ph-placeholder">' + H.icon('camera', 'lg') + '<span class="ph-code">Foto pendiente del laboratorio</span><span><b>' + esc(p.componente || cap) + '</b></span>' +
        (o.compact ? '' : '<span>' + esc([p.angulo, p.distancia].filter(Boolean).join(' · ')) + '</span><span class="ph-file">' + esc(p.archivo) + '</span>') + '</div>' +
        '<button type="button" class="icon-btn ph-open no-print" data-photo="' + esc(p.id) + '" title="Ver indicaciones para tomar la foto" aria-label="Indicaciones para la foto ' + esc(p.archivo) + '">' + H.icon('info', 'sm') + '</button></div>' +
        (o.noCaption ? '' : '<figcaption>' + esc(cap) + ' <span class="badge amber">Pendiente</span></figcaption>') + '</figure>';
    }
    return '<figure class="photo-slot natural loaded ' + (o.cls || '') + '" data-img="' + esc(p.id) + '">' +
      '<div class="ph-frame"><img data-code="' + esc(p.id) + '" src="' + esc(H.photoSrc(p)) + '" alt="' + esc(cap) + '" loading="lazy" draggable="false"' + (p.w ? ' width="' + p.w + '" height="' + p.h + '"' : '') + '>' +
      '<button type="button" class="icon-btn ph-open no-print" data-zoom="' + esc(p.id) + '" title="Ampliar imagen" aria-label="Ampliar imagen">' + H.icon('expand', 'sm') + '</button></div>' +
      (o.noCaption ? '' : '<figcaption>' + esc(cap) + (p.credito ? ' <span class="src">' + esc(p.credito) + (p.tipo === 'diagrama' ? '' : '') + '</span>' : '') + '</figcaption>') + '</figure>';
  };

  // Detección automática de las fotos del laboratorio: si el archivo existe en assets/images/laboratorio, se muestra.
  document.addEventListener('load', (e) => {
    const t = e.target;
    if (t.tagName === 'IMG' && t.dataset.lab) { const f = t.closest('.photo-slot'); if (f) { f.classList.add('loaded', 'lab-found'); } }
  }, true);

  H.photoCard = function (id) {
    const p = H.P(id); if (!p) return;
    if (p.tipo !== 'pendiente') { H.lightbox([id], 0); return; }
    const done = H.isLabDone(id);
    const caps = (p.caps || [p.cap]).filter(Boolean).map((n) => '<a href="#/cap/' + parseInt(n, 10) + '" data-close>Capítulo ' + parseInt(n, 10) + '</a>').join(', ');
    const body = '<div class="grid c2" style="align-items:start">' + H.figure(id, { noCaption: true }) +
      '<div><div class="row" style="margin-bottom:8px"><span class="badge amber">Foto pendiente</span>' + (done ? '<span class="badge green">Marcada como tomada</span>' : '') + '</div>' +
      '<h3>' + esc(p.componente || p.descripcion) + '</h3><p class="mono small" style="word-break:break-all">' + esc(p.archivo) + '</p>' +
      '<label class="check"><input type="checkbox" data-take="' + esc(id) + '" ' + (done ? 'checked' : '') + '> Marcar como tomada</label></div></div>' +
      '<dl class="kv" style="margin-top:16px">' + [['Capítulo', caps], ['Ángulo', esc(p.angulo)], ['Distancia aproximada', esc(p.distancia)], ['Elementos visibles', esc(p.elementos)], ['Objetivo', esc(p.objetivo)], ['Condiciones de seguridad', esc(p.seguridad)]]
        .filter((kv) => kv[1]).map((kv) => '<div><dt>' + kv[0] + '</dt><dd>' + kv[1] + '</dd></div>').join('') + '</dl>' +
      '<div class="callout notice" style="margin-top:14px"><div class="ico">' + H.icon('info', 'sm') + '</div><div><b class="sig">CÓMO INCORPORARLA</b><p>Guarde la fotografía con el nombre exacto <b>' + esc(p.archivo) + '</b> en <span class="mono">02_Prototipo_Navegable/assets/images/laboratorio/</span>. El manual la mostrará automáticamente. Para el PDF, siga la «Guía para reemplazar imágenes».</p></div></div>';
    const m = H.modal({ title: 'Fotografía por tomar', body, size: 'lg' });
    m.el.addEventListener('change', (e) => { const c = e.target.dataset.take; if (c) H.setTaken(c, e.target.checked); });
  };
  H.setTaken = function (id, val) {
    const m = H.store.get('fotosTomadas', {}); if (val) m[id] = H.today(); else delete m[id];
    H.store.set('fotosTomadas', m); H.toast(val ? 'Foto marcada como tomada' : 'Marca retirada');
  };

  /* ---------- Visor de imágenes a pantalla completa (con zoom) ---------- */
  H.lightbox = function (ids, start) {
    ids = ids.filter((c) => H.P(c)); if (!ids.length) return;
    let i = Math.max(0, Math.min(start || 0, ids.length - 1)), zoom = false;
    const prev = document.activeElement;
    const bd = document.createElement('div'); bd.className = 'lightbox'; bd.setAttribute('role', 'dialog'); bd.setAttribute('aria-modal', 'true'); bd.setAttribute('aria-label', 'Imagen ampliada');
    function draw() {
      const p = H.P(ids[i]);
      bd.innerHTML = '<div class="lb-top"><span class="lb-count">' + (ids.length > 1 ? (i + 1) + ' / ' + ids.length : '') + '</span><span class="lb-title">' + esc(p.descripcion || '') + '</span>' +
        '<button class="lb-btn" data-lb="zoom" aria-label="Acercar o alejar" title="Acercar o alejar">' + H.icon(zoom ? 'minus' : 'plus') + '</button>' +
        '<button class="lb-btn" data-lb="close" aria-label="Cerrar (Esc)" title="Cerrar (Esc)">' + H.icon('x') + '</button></div>' +
        '<div class="lb-stage' + (zoom ? ' zoom' : '') + '"><img src="' + esc(H.photoSrc(p)) + '" alt="' + esc(p.descripcion || '') + '" data-lb="zoom"></div>' +
        (ids.length > 1 ? '<button class="lb-nav prev" data-lb="prev" aria-label="Imagen anterior">' + H.icon('chevL') + '</button><button class="lb-nav next" data-lb="next" aria-label="Imagen siguiente">' + H.icon('chevR') + '</button>' : '') +
        '<div class="lb-cap">' + esc(p.modelo ? 'Equipo: ' + p.modelo : '') + (p.credito ? ' · <span class="src">' + esc(p.credito) + '</span>' : '') + (p.pagina ? ' · <a href="' + esc(p.pagina) + '" target="_blank" rel="noopener">Fuente</a>' : '') + '</div>';
    }
    const close = () => { bd.remove(); document.removeEventListener('keydown', onKey); document.body.classList.remove('lb-open'); if (prev && prev.focus) prev.focus(); };
    const move = (d) => { i = (i + d + ids.length) % ids.length; zoom = false; draw(); };
    const onKey = (e) => { if (e.key === 'Escape') close(); else if (e.key === 'ArrowRight') move(1); else if (e.key === 'ArrowLeft') move(-1); };
    bd.addEventListener('click', (e) => {
      const b = e.target.closest('[data-lb]');
      if (!b) { if (e.target === bd || e.target.classList.contains('lb-stage')) close(); return; }
      const a = b.dataset.lb;
      if (a === 'close') close(); else if (a === 'prev') move(-1); else if (a === 'next') move(1); else if (a === 'zoom') { zoom = !zoom; draw(); }
    });
    let x0 = null;
    bd.addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; }, { passive: true });
    bd.addEventListener('touchend', (e) => { if (x0 == null || zoom) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) move(dx < 0 ? 1 : -1); x0 = null; });
    document.addEventListener('keydown', onKey);
    document.body.appendChild(bd); document.body.classList.add('lb-open'); draw();
    const c = bd.querySelector('[data-lb="close"]'); if (c) c.focus();
  };

  /* ---------- Códigos QR (generados localmente) ---------- */
  H.qr = function (text, size) {
    if (typeof window.qrcode !== 'function' || !text) return '';
    try {
      const q = window.qrcode(0, 'M'); q.addData(text); q.make();
      return '<span class="qr" style="width:' + (size || 120) + 'px;height:' + (size || 120) + 'px">' + q.createSvgTag({ cellSize: 4, margin: 2, scalable: true, alt: 'Código QR', title: 'Escanee con la cámara del teléfono' }) + '</span>';
    } catch (e) { return ''; }
  };
  H.qrModal = function (url, title, sub) {
    H.modal({ title: title || 'Código QR', body: '<div class="qr-big">' + H.qr(url, 260) + '<p><b>Escanee con la cámara del teléfono</b></p><p class="small muted">' + esc(sub || 'Abre el enlace en el teléfono. Requiere internet en el teléfono.') + '</p></div>' });
  };

  /* ---------- Capítulos y partes ---------- */
  H.chapterByNum = {};
  (H.chapters || []).forEach((c) => { H.chapterByNum[c.n] = c; });
  H.partOf = (n) => (H.parts || []).find((p) => p.caps.indexOf(+n) >= 0);
  /** Ubica un ancla de contenido (sección, procedimiento o lista) en su capítulo. */
  H.anchorIndex = {};
  (H.chapters || []).forEach((c) => {
    (c.secciones || []).forEach((s) => { H.anchorIndex[s.sid] = c.n; });
    (c.anclas || []).forEach((a) => { H.anchorIndex[a] = c.n; });
  });
  /** Convierte un ancla del contenido (#s8-4, #proc-x, #cl-x, #cap-8) en una ruta de la aplicación. */
  H.routeFor = function (anchor) {
    const a = String(anchor || '').replace(/^#/, '');
    let m = a.match(/^cap-(\d+)$/); if (m) return '#/cap/' + m[1];
    m = a.match(/^s(\d+)-\d+/); if (m) return '#/cap/' + m[1] + '/' + a;
    const n = H.anchorIndex[a]; if (n) return '#/cap/' + n + '/' + a;
    return null;
  };

  /* ---------- Marcadores y lectura ---------- */
  H.isBookmarked = (id) => H.store.get('marcadores', []).some((b) => b.id === id);
  H.toggleBookmark = function (id, label) {
    let b = H.store.get('marcadores', []);
    if (b.some((x) => x.id === id)) { b = b.filter((x) => x.id !== id); H.toast('Marcador eliminado'); }
    else { b.unshift({ id: id, t: label || id, fecha: H.today() }); H.toast('Marcador agregado'); }
    H.store.set('marcadores', b); H.renderSidebar(); return H.isBookmarked(id);
  };
  H.markRead = function (n) { const r = H.store.get('leidos', {}); if (!r[n]) { r[n] = H.today(); H.store.set('leidos', r); H.renderSidebar(); } };

  /* ---------- Tema claro / oscuro ---------- */
  function effectiveTheme() {
    const t = H.store.get('tema', null);
    if (t) return t;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  function applyTheme() {
    const t = H.store.get('tema', null);
    if (t) document.documentElement.setAttribute('data-theme', t); else document.documentElement.removeAttribute('data-theme');
    const b = $('#themeBtn'); if (b) { const d = effectiveTheme() === 'dark'; b.innerHTML = H.icon(d ? 'sun' : 'moon'); b.setAttribute('aria-label', d ? 'Cambiar a tema claro' : 'Cambiar a tema oscuro'); b.title = b.getAttribute('aria-label'); }
  }
  H.toggleTheme = function () { H.store.set('tema', effectiveTheme() === 'dark' ? 'light' : 'dark'); applyTheme(); };

  /* ---------- Barra lateral ---------- */
  H.TOOLS = [
    ['#/componentes', 'target', 'Mapa de componentes'],
    ['#/simulador', 'sim', 'Simulador del proceso LFS'],
    ['#/resinas', 'flask', 'Selector de resinas'],
    ['#/posprocesado', 'wash', 'Asistente de lavado y curado'],
    ['#/diagnostico', 'pulse', 'Diagnóstico interactivo'],
    ['#/errores', 'hash', 'Códigos de error y mensajes'],
    ['#/defectos', 'grid', 'Biblioteca de defectos'],
    ['#/mantenimiento', 'calendar', 'Calendario y registro de mantenimiento'],
    ['#/inventario', 'inventory', 'Inventario: resinas, tanques y solventes'],
    ['#/accesorios', 'cart', 'Catálogo de accesorios'],
    ['#/calculadora', 'calc', 'Calculadora de costos'],
    ['#/checklists', 'checkSq', 'Listas de verificación'],
    ['#/videos', 'video', 'Biblioteca de vídeos'],
    ['#/glosario', 'book-open', 'Glosario'],
    ['#/referencias', 'link', 'Referencias técnicas']
  ];
  H.renderSidebar = function () {
    const sb = $('#sidebar'); if (!sb) return;
    const leidos = H.store.get('leidos', {});
    const marks = H.store.get('marcadores', []);
    const saved = H.store.get('gruposCerrados', {});
    const curCap = +((location.hash.match(/^#\/cap\/(\d+)/) || [])[1] || 0);
    const DEF = { mod: false, doc: true };
    (H.parts || []).forEach((pt) => { DEF['p' + pt.id] = pt.caps.indexOf(curCap) < 0; });
    const collapsed = {};
    Object.keys(DEF).concat(Object.keys(saved)).forEach((k) => { collapsed[k] = k in saved ? saved[k] : DEF[k]; });
    (H.parts || []).forEach((pt) => { if (pt.caps.indexOf(curCap) >= 0) collapsed['p' + pt.id] = false; });
    const cur = location.hash.split('?')[0] || '#/';
    const link = (href, num, label, extra) => '<li><a class="side-link' + (cur === href || (href !== '#/' && cur.indexOf(href + '/') === 0) ? ' active' : '') + '" href="' + href + '">' + num + '<span>' + esc(label) + '</span>' + (extra || '') + '</a></li>';
    const ico = (n) => '<span class="num">' + H.icon(n, 'sm') + '</span>';
    let html = '<div class="side-filter">' + H.icon('search', 'sm') + '<input id="sideFilter" type="search" placeholder="Filtrar capítulos" aria-label="Filtrar capítulos"></div>';
    html += group('nav', 'Navegación', [
      link('#/', ico('home'), 'Inicio'),
      link('#/guia-rapida', ico('play'), 'Guía rápida de impresión'),
      link('#/indice', ico('list'), 'Índice completo'),
      link('#/marcadores', ico('bookmark'), 'Marcadores', marks.length ? '<span class="badge" style="margin-left:auto">' + marks.length + '</span>' : ''),
      link('#/pdf', ico('pdf'), 'Manual en PDF')
    ].join(''));
    (H.parts || []).forEach((pt) => {
      html += group('p' + pt.id, 'Parte ' + pt.id + ' · ' + pt.titulo, pt.caps.map((n) => {
        const c = H.chapterByNum[n]; if (!c) return '';
        const dot = '<span class="dot ' + (marks.some((b) => b.id === 'cap-' + n) ? 'mark' : leidos[n] ? 'read' : '') + '" title="' + (leidos[n] ? 'Leído' : '') + '"></span>';
        return link('#/cap/' + n, '<span class="num">' + n + '</span>', c.titulo, dot);
      }).join(''));
    });
    html += group('mod', 'Herramientas interactivas', H.TOOLS.map((t) => link(t[0], ico(t[1]), t[2])).join(''));
    html += group('doc', 'Documento', [
      link('#/fotos', ico('camera'), 'Imágenes y fotos pendientes'),
      link('#/acerca', ico('info', 'sm'), 'Información del documento')
    ].join(''));
    sb.innerHTML = html;
    function group(id, title, inner) {
      return '<div class="side-group' + (collapsed[id] ? ' collapsed' : '') + '" data-g="' + id + '"><button type="button" aria-expanded="' + !collapsed[id] + '">' + esc(title) + H.icon('chevD', 'sm') + '</button><ul>' + inner + '</ul></div>';
    }
  };
  function bindSidebar() {
    const sb = $('#sidebar');
    sb.addEventListener('click', (e) => {
      const g = e.target.closest('.side-group > button');
      if (g) {
        const box = g.parentElement; box.classList.toggle('collapsed');
        const c = H.store.get('gruposCerrados', {}); c[box.dataset.g] = box.classList.contains('collapsed'); H.store.set('gruposCerrados', c);
        g.setAttribute('aria-expanded', !box.classList.contains('collapsed'));
      }
      if (e.target.closest('.side-link')) document.body.classList.remove('nav-open');
    });
    sb.addEventListener('input', (e) => {
      if (e.target.id !== 'sideFilter') return;
      const q = norm(e.target.value.trim());
      $$('.side-link', sb).forEach((a) => { a.parentElement.style.display = !q || norm(a.textContent).indexOf(q) >= 0 ? '' : 'none'; });
      $$('.side-group', sb).forEach((g) => { if (q) g.classList.remove('collapsed'); });
    });
  }

  /* ---------- Enrutador ---------- */
  H.routes = [];
  H.route = (re, fn) => H.routes.push([re, fn]);
  H.setHash = (h) => { try { history.replaceState(null, '', location.href.split('#')[0] + h); } catch (e) { /* sin historial */ } };
  H.params = () => { const q = location.hash.split('?')[1] || ''; const o = {}; q.split('&').forEach((kv) => { const i = kv.indexOf('='); const k = i < 0 ? kv : kv.slice(0, i); if (k) o[decodeURIComponent(k)] = decodeURIComponent(i < 0 ? '' : kv.slice(i + 1)); }); return o; };
  H.PDF_URL = '../01_Manual_PDF/Manual_Formlabs_Form3Plus_V1.0.pdf';
  function render() {
    const path = (location.hash.slice(1) || '/').split('?')[0];
    const old = $('#main'); const main = old.cloneNode(false); old.replaceWith(main);
    let found = false;
    for (const [re, fn] of H.routes) {
      const m = path.match(re);
      if (m) {
        found = true; main.innerHTML = '';
        try { fn(main, m); } catch (err) { console.error(err); main.innerHTML = '<div class="page"><div class="callout danger"><div class="ico">' + H.icon('alert', 'sm') + '</div><div><b class="sig">ERROR</b><p>No se pudo mostrar esta sección: ' + esc(err.message) + '</p></div></div></div>'; }
        break;
      }
    }
    if (!found) main.innerHTML = '<div class="page"><div class="empty-state">' + H.icon('help') + '<h2>Página no encontrada</h2><p><a href="#/">Volver al inicio</a></p></div></div>';
    main.insertAdjacentHTML('beforeend', '<footer class="footer"><span>' + esc((H.cfg.titulo || 'Manual Formlabs Form 3+') + ' · ' + (H.cfg.division || 'División de Ingeniería') + ' · ' + (H.cfg.institucion || 'Autoridad del Canal de Panamá') + ' · v' + (H.cfg.version || '1.0')) + '</span><span>Herramienta de consulta. No controla la impresora ni envía comandos. Formlabs, Form 3+, PreForm, Form Wash y Form Cure son marcas de Formlabs. Imágenes oficiales © Formlabs, uso interno de capacitación.</span></footer>');
    H.renderSidebar();
    const anchor = path.match(/^\/cap\/\d+\/(.+)$/);
    if (anchor) {
      const el = document.getElementById(anchor[1]);
      if (el) setTimeout(() => { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 1600); }, 80);
    } else window.scrollTo(0, 0);
    $('#readProgress').style.width = '0';
    const h1 = main.querySelector('h1');
    document.title = (h1 ? h1.textContent + ' · ' : '') + 'Manual Formlabs Form 3+';
    if (h1) h1.setAttribute('tabindex', '-1');
  }
  H.render = render;

  /* ---------- Arranque ---------- */
  function init() {
    applyTheme();
    bindSidebar();
    $('#themeBtn').addEventListener('click', H.toggleTheme);
    $('#searchBtn').addEventListener('click', () => H.openSearch());
    $('#menuBtn').addEventListener('click', () => document.body.classList.toggle('nav-open'));
    $('#scrim').addEventListener('click', () => document.body.classList.remove('nav-open'));
    const top = $('#toTop');
    if (top) top.addEventListener('click', () => { window.scrollTo({ top: 0, behavior: 'smooth' }); const h1 = $('#main h1'); if (h1) h1.focus({ preventScroll: true }); });
    document.addEventListener('keydown', (e) => {
      const typing = /INPUT|TEXTAREA|SELECT/.test((e.target.tagName || '')) || e.target.isContentEditable;
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); H.openSearch(); }
      else if (e.key === '/' && !typing && !$('.modal-backdrop')) { e.preventDefault(); H.openSearch(); }
    });
    document.addEventListener('click', (e) => {
      const ph = e.target.closest('[data-photo]'); if (ph) { e.preventDefault(); H.photoCard(ph.dataset.photo); return; }
      const zb = e.target.closest('[data-zoom]');
      const img = zb ? null : e.target.closest('.photo-slot.loaded .ph-frame > img');
      if (zb || (img && !img.closest('a, button, .no-zoom, .viewer-stage, .lightbox'))) {
        const fig = (zb || img).closest('.photo-slot');
        if (fig && fig.classList.contains('lab-slot') && !fig.classList.contains('lab-found')) { H.photoCard(fig.dataset.img); return; }
        const scope = fig.closest('[data-gallery]') || fig.closest('.sec') || fig.closest('.page') || fig;
        const ids = []; H.$$('.photo-slot.loaded[data-img]', scope).forEach((x) => { if (!x.classList.contains('lab-slot') && ids.indexOf(x.dataset.img) < 0) ids.push(x.dataset.img); });
        if (fig.classList.contains('lab-slot')) { window.open(fig.querySelector('img').src, '_blank'); return; }
        H.lightbox(ids, Math.max(0, ids.indexOf(fig.dataset.img)));
      }
    });
    window.addEventListener('scroll', () => {
      const h = document.documentElement; const max = h.scrollHeight - h.clientHeight;
      const p = max > 0 ? Math.min(1, h.scrollTop / max) : 0; $('#readProgress').style.width = (p * 100) + '%';
      if (top) top.classList.toggle('show', h.scrollTop > 600);
      const m = location.hash.match(/^#\/cap\/(\d+)/); if (m && p > 0.85) H.markRead(m[1]);
    }, { passive: true });
    window.addEventListener('hashchange', render);
    if (window.matchMedia) window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyTheme);
    render();
  }
  document.addEventListener('DOMContentLoaded', init);
})();
