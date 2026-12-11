/* =====================================================================
   Núcleo de la aplicación: utilidades, almacenamiento local, fotos,
   enrutador por hash, barra lateral, búsqueda global, tema y modales.
   No se comunica con la impresora ni con servicios externos.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.H2S;

  /* ---------- Utilidades ---------- */
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  Object.assign(H, { $, $$, esc, norm });

  /* ---------- Almacenamiento local (tolerante a fallos) ---------- */
  const mem = {};
  H.store = {
    get(k, d) {
      try { const v = localStorage.getItem('h2s.' + k); return v == null ? (k in mem ? mem[k] : d) : JSON.parse(v); }
      catch (e) { return k in mem ? mem[k] : d; }
    },
    set(k, v) {
      mem[k] = v;
      try { localStorage.setItem('h2s.' + k, JSON.stringify(v)); return true; } catch (e) { return false; }
    }
  };

  /* ---------- Descargas y CSV ---------- */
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
  H.today = () => new Date().toISOString().slice(0, 10);

  /* ---------- Toasts y modales ---------- */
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

  /* ---------- Catálogos de referencia ---------- */
  H.TIPOS = {
    F: 'Vista general', D: 'Detalle', S: 'Paso de procedimiento',
    P: 'Pantalla táctil', B: 'Captura de Bambu Studio', H: 'Captura de Bambu Handy (opcional)',
    M: 'Pieza impresa de referencia', L: 'Archivo institucional (logotipo)'
  };
  H.PRIORIDADES = {
    A: { t: 'Alta', d: 'Imprescindible para el manual', cls: 'blue' },
    M: { t: 'Media', d: 'Recomendable', cls: 'gray' },
    B: { t: 'Baja', d: 'Complementaria', cls: 'outline' },
    O: { t: 'Oportunista', d: 'Solo si ocurre de forma natural. No provocar fallas', cls: 'amber' }
  };

  /* ---------- Imágenes: índice y espacios reservados ---------- */
  H.PHOTO_ROOT = '../BAMBULAB_H2S_MANUAL/';
  H.photoByCode = {}; H.photoByKey = {};
  (H.photos || []).forEach((p) => { H.photoByCode[p.c] = p; H.photoByKey[p.k] = p; });
  // Imágenes propias de las guías paso a paso (carpeta 30_Guias_Paso_a_Paso); no forman parte de la lista maestra.
  (H.guiaFotos || []).forEach((p) => { H.photoByCode[p.c] = p; H.photoByKey[p.k] = p; });
  /** Devuelve la ficha de una foto a partir de su código (H2S_###) o de su clave estable. */
  H.P = (kc) => H.photoByCode[kc] || H.photoByKey[kc];
  H.detected = {};
  H.photoSrc = (p) => H.PHOTO_ROOT + p.d + '/' + p.f;
  /** Imagen revisada y aprobada por el usuario (se guarda en este navegador). */
  H.isTaken = (c) => !!(H.store.get('fotosTomadas', {})[c]);

  H.photoSlot = function (code, o) {
    o = o || {};
    if (!code) return '<figure class="photo-slot none"><div class="ph-frame"><div class="ph-placeholder">' + H.icon('image', 'lg') + '<span>Sin imagen oficial de referencia</span>' + (o.compact ? '' : '<span class="ph-file">Se agregará cuando exista una imagen adecuada</span>') + '</div></div></figure>';
    const p = H.P(code);
    if (!p) return '<figure class="photo-slot"><div class="ph-frame"><div class="ph-placeholder">Código ' + esc(code) + ' no definido</div></div></figure>';
    const screen = p.tipo === 'P' || p.tipo === 'B' || p.tipo === 'H';
    const ratio = o.ratio || (p.tipo === 'B' ? 'r169' : '');
    const cls = ['photo-slot', 'prio-' + p.p, o.reuse ? 'reuse' : '', H.detected[p.c] ? 'loaded' : ''].join(' ');
    return '<figure class="' + cls + '" data-code="' + p.c + '">' +
      '<div class="ph-frame ' + ratio + (screen ? ' screen' : '') + '">' +
      '<img data-code="' + p.c + '" src="' + esc(H.photoSrc(p)) + '" alt="' + esc(p.t) + '" loading="lazy" draggable="false">' +
      '<div class="ph-placeholder">' + H.icon(screen ? 'monitor' : 'camera', 'lg') +
      '<span class="ph-code">' + p.c + '</span><span>' + esc(p.t) + '</span>' +
      (o.compact ? '' : '<span class="ph-file">' + esc(p.d) + '/' + esc(p.f) + '</span>') + '</div>' +
      (o.noOpen ? '' : '<button type="button" class="icon-btn ph-open no-print" data-photo="' + p.c + '" title="Ver ficha de la imagen" aria-label="Ver ficha de la imagen ' + p.c + '">' + H.icon('info', 'sm') + '</button>') +
      '</div>' +
      (o.noCaption ? '' : '<figcaption><span class="code">' + p.c + '</span>' + esc(p.t) + (p.pag ? ' <span class="src">© Bambu Lab</span>' : '') + (o.reuse ? ' <span class="badge blue">Reutilizada</span>' : '') + '</figcaption>') +
      '</figure>';
  };

  // Detección automática: si la imagen existe en su carpeta, se muestra y se marca como detectada.
  document.addEventListener('load', (e) => {
    const t = e.target;
    if (t.tagName === 'IMG' && t.dataset.code) {
      H.detected[t.dataset.code] = true;
      const f = t.closest('.photo-slot'); if (f) f.classList.add('loaded');
      document.dispatchEvent(new CustomEvent('h2s:photo', { detail: t.dataset.code }));
    }
  }, true);

  H.sectionTitle = function (id) {
    const n = parseInt(id, 10);
    const ch = H.chapterByNum[n]; if (!ch) return id;
    const s = ch.secciones.find((x) => x.id === id);
    return s ? s.id + ' ' + s.t : 'Cap. ' + n + ' ' + ch.titulo;
  };

  H.photoCard = function (code) {
    const p = H.P(code); if (!p) return; code = p.c;
    const taken = H.isTaken(code);
    const gu = p.guia && H.guias && H.guias[p.guia];
    const usos = gu ? '<li><a href="#/guia/' + esc(p.guia) + '" data-close>Guía: ' + esc(gu.t) + '</a></li>'
      : [p.sec].concat(p.usos || []).map((s) => '<li><a href="#/cap/' + parseInt(s, 10) + '/' + s + '" data-close>' + esc(H.sectionTitle(s)) + '</a></li>').join('');
    const body =
      '<div class="grid c2" style="align-items:start">' + H.photoSlot(code, { noOpen: true, noCaption: true }) +
      '<div><div class="row" style="margin-bottom:8px"><span class="badge blue">' + p.c + '</span><span class="badge ' + H.PRIORIDADES[p.p].cls + '">Prioridad ' + H.PRIORIDADES[p.p].t + '</span>' +
      (H.detected[code] ? '<span class="badge green">Detectada en carpeta</span>' : '') + '</div>' +
      '<h3>' + esc(p.t) + '</h3><p class="mono small" style="word-break:break-all">' + esc(p.d) + '/' + esc(p.f) + '</p>' +
      '<label class="check"><input type="checkbox" data-take="' + code + '" ' + (taken ? 'checked' : '') + '> Marcar como revisada</label></div></div>' +
      '<div class="kv" style="margin-top:16px">' +
      [['Tipo', H.TIPOS[p.tipo]], ['Capítulo', 'Cap. ' + parseInt(p.sec, 10) + ' · ' + (H.chapterByNum[parseInt(p.sec, 10)] || {}).titulo], ['Contenido de la imagen', p.comp], ['Vista o ángulo', p.ang], ['Estado de la impresora', H.ESTADOS[p.est] || p.est], ['Finalidad', p.fin]]
        .map((kv) => '<div><dt>' + kv[0] + '</dt><dd>' + esc(kv[1]) + '</dd></div>').join('') + '</div>' +
      (p.pag ? '<p class="small" style="margin-top:12px"><b>Origen:</b> ' + esc(p.origen) + (p.logo ? '' : ' · página «' + esc(p.pag.replace(/^https?:\/\/[^/]+\/(en\/)?/, '')) + '»') + '.<br><span class="muted">' + (p.logo ? 'Identidad institucional de la Autoridad del Canal de Panamá. Su uso debe ajustarse al manual de marca.' : 'Imagen © Bambu Lab, usada con fines internos de capacitación. Antes de distribuir el manual fuera de la institución, confirme los permisos de uso.') + '</span></p>' : '') +
      (p.nota ? '<div class="callout notice" style="margin-top:14px"><div class="ico">' + H.icon('info', 'sm') + '</div><div><b class="sig">AVISO</b><p>' + esc(p.nota) + '</p></div></div>' : '') +
      '<h4 style="margin-top:16px">' + (gu ? 'Dónde se usa' : 'Espacio reservado en el manual') + '</h4><ul class="small">' + usos + '</ul>';
    const m = H.modal({ title: 'Ficha de la imagen ' + p.c, body, size: 'lg' });
    m.el.addEventListener('change', (e) => { const c = e.target.dataset.take; if (c) { H.setTaken(c, e.target.checked); } });
  };
  /* ---------- Visor de imágenes a pantalla completa ---------- */
  H.lightbox = function (codes, start) {
    codes = codes.filter((c) => H.P(c)); if (!codes.length) return;
    let i = Math.max(0, Math.min(start || 0, codes.length - 1)), zoom = false;
    const prev = document.activeElement;
    const bd = document.createElement('div'); bd.className = 'lightbox'; bd.setAttribute('role', 'dialog'); bd.setAttribute('aria-modal', 'true'); bd.setAttribute('aria-label', 'Imagen ampliada');
    function draw() {
      const p = H.P(codes[i]);
      bd.innerHTML = '<div class="lb-top"><span class="lb-count">' + (codes.length > 1 ? (i + 1) + ' / ' + codes.length : '') + '</span><span class="lb-title">' + esc(p.t) + '</span>' +
        '<button class="lb-btn" data-lb="zoom" aria-label="Acercar o alejar" title="Acercar o alejar">' + H.icon(zoom ? 'minus' : 'plus') + '</button>' +
        '<button class="lb-btn" data-lb="info" aria-label="Ficha de la imagen" title="Ficha de la imagen">' + H.icon('info') + '</button>' +
        '<button class="lb-btn" data-lb="close" aria-label="Cerrar (Esc)" title="Cerrar (Esc)">' + H.icon('x') + '</button></div>' +
        '<div class="lb-stage' + (zoom ? ' zoom' : '') + '"><img src="' + esc(H.photoSrc(p)) + '" alt="' + esc(p.t) + '" data-lb="zoom"></div>' +
        (codes.length > 1 ? '<button class="lb-nav prev" data-lb="prev" aria-label="Imagen anterior">' + H.icon('chevL') + '</button><button class="lb-nav next" data-lb="next" aria-label="Imagen siguiente">' + H.icon('chevR') + '</button>' : '') +
        '<div class="lb-cap">' + esc(p.comp || '') + (p.pag ? ' · <span class="src">' + (p.logo ? 'Autoridad del Canal de Panamá' : '© Bambu Lab') + '</span>' : '') + '</div>';
    }
    const close = () => { bd.remove(); document.removeEventListener('keydown', onKey); document.body.classList.remove('lb-open'); if (prev && prev.focus) prev.focus(); };
    const move = (d) => { i = (i + d + codes.length) % codes.length; zoom = false; draw(); };
    const onKey = (e) => { if (e.key === 'Escape') close(); else if (e.key === 'ArrowRight') move(1); else if (e.key === 'ArrowLeft') move(-1); };
    bd.addEventListener('click', (e) => {
      const b = e.target.closest('[data-lb]');
      if (!b) { if (e.target === bd || e.target.classList.contains('lb-stage')) close(); return; }
      const a = b.dataset.lb;
      if (a === 'close') close(); else if (a === 'prev') move(-1); else if (a === 'next') move(1);
      else if (a === 'zoom') { zoom = !zoom; draw(); } else if (a === 'info') { const c = codes[i]; close(); H.photoCard(c); }
    });
    let x0 = null;
    bd.addEventListener('touchstart', (e) => { x0 = e.touches[0].clientX; }, { passive: true });
    bd.addEventListener('touchend', (e) => { if (x0 == null || zoom) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) move(dx < 0 ? 1 : -1); x0 = null; });
    document.addEventListener('keydown', onKey);
    document.body.appendChild(bd); document.body.classList.add('lb-open'); draw();
    const c = bd.querySelector('[data-lb="close"]'); if (c) c.focus();
  };

  /* ---------- Códigos QR (generados localmente, sin servicios externos) ---------- */
  H.qr = function (text, size) {
    if (typeof window.qrcode !== 'function') return '';
    try {
      const q = window.qrcode(0, 'M'); q.addData(text); q.make();
      return '<span class="qr" style="width:' + (size || 120) + 'px;height:' + (size || 120) + 'px">' + q.createSvgTag({ cellSize: 4, margin: 2, scalable: true, alt: 'Código QR', title: 'Escanee con la cámara del teléfono' }) + '</span>';
    } catch (e) { return ''; }
  };
  H.qrModal = function (url, title, sub) {
    H.modal({ title: title || 'Código QR', body: '<div class="qr-big">' + H.qr(url, 260) + '<p><b>Escanee con la cámara del teléfono</b></p><p class="small muted">' + esc(sub || 'Abre el video en el teléfono. Requiere internet en el teléfono.') + '</p><p class="mono small" style="word-break:break-all">' + esc(url) + '</p></div>' });
  };

  /* ---------- Lectura en voz alta (voces instaladas en el equipo) ---------- */
  H.canSpeak = !!(window.speechSynthesis && window.SpeechSynthesisUtterance);
  H.speak = function (text, btn) {
    if (!H.canSpeak) { H.toast('Este navegador no permite la lectura en voz alta'); return; }
    const ss = window.speechSynthesis;
    if (ss.speaking) { ss.cancel(); if (btn) btn.classList.remove('speaking'); return; }
    const u = new SpeechSynthesisUtterance(String(text).replace(/[«»›]/g, ' '));
    const vs = ss.getVoices().filter((v) => /^es/i.test(v.lang));
    u.voice = vs.find((v) => v.localService && /PA|MX|US|419/.test(v.lang)) || vs.find((v) => v.localService) || vs[0] || null;
    u.lang = u.voice ? u.voice.lang : 'es-ES'; u.rate = 0.98;
    if (btn) { btn.classList.add('speaking'); u.onend = u.onerror = () => btn.classList.remove('speaking'); }
    ss.speak(u);
  };

  H.setTaken = function (code, val) {
    const m = H.store.get('fotosTomadas', {}); if (val) m[code] = H.today(); else delete m[code];
    H.store.set('fotosTomadas', m); H.toast(val ? code + ' marcada como revisada' : code + ' desmarcada');
    document.dispatchEvent(new CustomEvent('h2s:photo', { detail: code }));
  };

  /* ---------- Guías paso a paso (oficiales traducidas) y tutoriales ---------- */
  H.guias = H.guias || {};
  H.allGuides = () => Object.keys(H.guias).map((id) => Object.assign({ id: id, oficial: true }, H.guias[id]))
    .concat(Object.keys(H.tutorials || {}).map((id) => Object.assign({ id: id, oficial: false }, H.tutorials[id])));
  H.guide = (id) => (H.guias[id] ? Object.assign({ id: id, oficial: true }, H.guias[id]) : H.tutorials && H.tutorials[id] ? Object.assign({ id: id, oficial: false }, H.tutorials[id]) : null);
  H.guideCover = (g) => { const s = (g.pasos || []).find((p) => p.foto && H.P(p.foto)); return s ? s.foto : (g.portada || ''); };
  H.guidesForChapter = (n) => H.allGuides().filter((g) => +g.cap === +n || (g.caps || []).indexOf(+n) >= 0);
  H.videosForChapter = (n) => (H.videos || []).filter((v) => (v.caps || []).indexOf(+n) >= 0);

  /* ---------- Capítulos ---------- */
  H.chapterByNum = {};
  (H.chapters || []).forEach((c) => { H.chapterByNum[c.n] = c; });
  H.photosForSection = (id) => (H.photos || []).filter((p) => p.sec === id || (p.usos || []).indexOf(id) >= 0);

  /* ---------- Marcadores y lectura ---------- */
  H.isBookmarked = (id) => H.store.get('marcadores', []).some((b) => b.id === id);
  H.toggleBookmark = function (id) {
    let b = H.store.get('marcadores', []);
    if (b.some((x) => x.id === id)) { b = b.filter((x) => x.id !== id); H.toast('Marcador eliminado'); }
    else { b.unshift({ id: id, fecha: H.today() }); H.toast('Marcador agregado'); }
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
  H.renderSidebar = function () {
    const sb = $('#sidebar'); if (!sb) return;
    const leidos = H.store.get('leidos', {});
    const marks = H.store.get('marcadores', []).map((b) => b.id);
    // Grupos plegados por defecto (menos carga visual); el usuario puede abrirlos y se recuerda su elección.
    const saved = H.store.get('gruposCerrados', {});
    const curCap = +((location.hash.match(/^#\/cap\/(\d+)/) || [])[1] || 0);
    const DEF_CERRADO = { mod: true, f1: true };
    (H.parts || []).forEach((pt) => { DEF_CERRADO['p' + pt.id] = pt.caps.indexOf(curCap) < 0; });
    const collapsed = {};
    Object.keys(DEF_CERRADO).concat(Object.keys(saved)).forEach((k) => { collapsed[k] = k in saved ? saved[k] : DEF_CERRADO[k]; });
    (H.parts || []).forEach((pt) => { if (pt.caps.indexOf(curCap) >= 0) collapsed['p' + pt.id] = false; });
    const cur = location.hash;
    const link = (href, num, label, extra) => '<li><a class="side-link' + (cur === href || (href !== '#/' && cur.indexOf(href + '/') === 0) ? ' active' : '') + '" href="' + href + '">' + num + '<span>' + esc(label) + '</span>' + (extra || '') + '</a></li>';
    let html = '<div class="side-filter">' + H.icon('search', 'sm') + '<input id="sideFilter" type="search" placeholder="Filtrar capítulos" aria-label="Filtrar capítulos"></div>';
    html += group('herr', 'Navegación', [
      link('#/', '<span class="num">' + H.icon('home', 'sm') + '</span>', 'Inicio'),
      link('#/asistente', '<span class="num">' + H.icon('sparkle', 'sm') + '</span>', 'Asistente: pregunte o hable'),
      link('#/guias', '<span class="num">' + H.icon('graduation', 'sm') + '</span>', 'Guías paso a paso'),
      link('#/videos', '<span class="num">' + H.icon('video', 'sm') + '</span>', 'Videos oficiales'),
      link('#/diagnostico', '<span class="num">' + H.icon('pulse', 'sm') + '</span>', '¿Qué problema presenta?'),
      link('#/mantenimiento', '<span class="num">' + H.icon('calendar', 'sm') + '</span>', 'Registro de mantenimiento'),
      link('#/indice', '<span class="num">' + H.icon('list', 'sm') + '</span>', 'Índice completo'),
      link('#/marcadores', '<span class="num">' + H.icon('bookmark', 'sm') + '</span>', 'Marcadores', marks.length ? '<span class="badge" style="margin-left:auto">' + marks.length + '</span>' : '')
    ].join(''));
    (H.parts || []).forEach((pt) => {
      html += group('p' + pt.id, 'Parte ' + pt.id + ' · ' + pt.titulo, pt.caps.map((n) => {
        const c = H.chapterByNum[n]; if (!c) return '';
        const dot ='<span class="dot ' + (marks.indexOf(String(n)) >= 0 ? 'mark' : leidos[n] ? 'read' : '') + '" title="' + (leidos[n] ? 'Visitado' : '') + '"></span>';
        return link('#/cap/' + n, '<span class="num">' + n + '</span>', c.titulo, dot);
      }).join(''));
    });
    html += group('mod', 'Módulos interactivos', [
      link('#/componentes', '<span class="num">' + H.icon('target', 'sm') + '</span>', 'Visor de componentes'),
      link('#/materiales', '<span class="num">' + H.icon('spool', 'sm') + '</span>', 'Selector de materiales'),
      link('#/defectos', '<span class="num">' + H.icon('grid', 'sm') + '</span>', 'Galería de defectos'),
      link('#/comparador', '<span class="num">' + H.icon('compare', 'sm') + '</span>', 'Comparador de calidad')
    ].join(''));
    html += group('f1', 'Fase 1 · Planificación', [
      link('#/fotos', '<span class="num">' + H.icon('camera', 'sm') + '</span>', 'Imágenes del manual'),
      link('#/verificar', '<span class="num">' + H.icon('clipboard', 'sm') + '</span>', 'Datos por verificar'),
      link('#/acerca', '<span class="num">' + H.icon('info', 'sm') + '</span>', 'Acerca del prototipo')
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

  /* ---------- Búsqueda global ---------- */
  let INDEX = null;
  function buildIndex() {
    const I = [];
    (H.chapters || []).forEach((c) => {
      I.push({ g: 'Capítulos', icon: c.icon, t: c.n + '. ' + c.titulo, s: c.resumen, href: '#/cap/' + c.n, k: c.titulo + ' ' + c.resumen });
      c.secciones.forEach((s) => I.push({ g: 'Secciones', icon: 'file', t: s.id + ' ' + s.t, s: 'Cap. ' + c.n + ' · ' + c.titulo, href: '#/cap/' + c.n + '/' + s.id, k: s.t + ' ' + (s.items || []).join(' ') }));
    });
    H.allGuides().forEach((g) => I.push({ g: 'Guías paso a paso', icon: 'graduation', t: g.t, s: g.pasos.length + ' pasos · cap. ' + g.cap, href: '#/guia/' + g.id, k: g.t + ' ' + (g.intro || '') + ' ' + g.pasos.map((p) => p.t).join(' ') }));
    (H.videos || []).forEach((v) => I.push({ g: 'Videos', icon: 'video', t: v.t, s: v.dur + ' · ' + v.modelo, href: '#/videos?v=' + v.id, k: v.t + ' ' + v.tema + ' ' + v.orig }));
    (H.diagTrees || []).forEach((d) => I.push({ g: 'Diagnóstico', icon: 'pulse', t: d.titulo, s: d.categoria, href: '#/diagnostico/' + d.id, k: d.titulo + ' ' + (d.sintomas || []).join(' ') }));
    (H.defects || []).forEach((d) => I.push({ g: 'Defectos de impresión', icon: 'grid', t: d.t, s: d.desc, href: '#/defectos?d=' + d.id, k: d.t + ' ' + d.alias + ' ' + d.desc }));
    (H.components || []).forEach((c) => I.push({ g: 'Componentes', icon: 'target', t: c.nombre, s: c.en || '', href: '#/componentes?c=' + c.id, k: c.nombre + ' ' + (c.en || '') + ' ' + c.funcion }));
    (H.materials || []).forEach((m) => I.push({ g: 'Materiales', icon: 'spool', t: m.nombre, s: m.familia, href: '#/materiales?m=' + m.id, k: m.nombre + ' ' + m.familia + ' ' + (m.aplicaciones || '') }));
    (H.maintActivities || []).forEach((a) => I.push({ g: 'Mantenimiento', icon: 'wrench', t: a.nombre, s: a.frecuencia, href: '#/mantenimiento?a=' + a.id, k: a.nombre + ' ' + (a.componente || '') }));
    (H.photos || []).forEach((p) => I.push({ g: 'Imágenes', icon: 'camera', t: p.c + ' · ' + p.t, s: p.d + '/' + p.f, photo: p.c, k: p.c + ' ' + p.t + ' ' + p.comp + ' ' + p.f }));
    (H.verify || []).forEach((v) => I.push({ g: 'Datos por verificar', icon: 'clipboard', t: v.dato, s: v.cat, href: '#/verificar', k: v.dato + ' ' + v.cat }));
    I.forEach((x) => { x.nt = norm(x.t); x.nk = norm(x.k); });
    return I;
  }
  H.searchIndex = () => (INDEX = INDEX || buildIndex());
  H.search = function (q, limitPerGroup) {
    INDEX = INDEX || buildIndex();
    const toks = norm(q).split(/\s+/).filter(Boolean); if (!toks.length) return [];
    const out = [];
    INDEX.forEach((x) => {
      let sc = 0;
      for (const t of toks) {
        if (x.nt.indexOf(t) >= 0) sc += x.nt.indexOf(t) === 0 ? 6 : 4;
        else if (x.nk.indexOf(t) >= 0) sc += 1;
        else return;
      }
      out.push(Object.assign({ sc }, x));
    });
    out.sort((a, b) => b.sc - a.sc);
    const per = {}; return out.filter((x) => { per[x.g] = (per[x.g] || 0) + 1; return per[x.g] <= (limitPerGroup || 6); });
  };
  H.highlight = function (text, q) {
    let s = esc(text); const toks = norm(q).split(/\s+/).filter((t) => t.length > 1); if (!toks.length) return s;
    const n = norm(text); const marks = [];
    toks.forEach((t) => { let i = n.indexOf(t); if (i >= 0) marks.push([i, i + t.length]); });
    if (!marks.length) return s;
    marks.sort((a, b) => a[0] - b[0]);
    let r = '', last = 0;
    marks.forEach(([a, b]) => { if (a < last) return; r += esc(text.slice(last, a)) + '<mark>' + esc(text.slice(a, b)) + '</mark>'; last = b; });
    return r + esc(text.slice(last));
  };
  H.openSearch = function (initial) {
    const m = H.modal({
      raw: true, title: 'Buscar en el manual',
      body: '<div class="cmd"><div class="cmd-in">' + H.icon('search') + '<input type="search" placeholder="Buscar capítulos, problemas, componentes, imágenes…" aria-label="Buscar en el manual" autocomplete="off"></div>' +
        '<div class="cmd-results" role="listbox"></div><div class="cmd-foot"><span><kbd>↑</kbd> <kbd>↓</kbd> navegar</span><span><kbd>Enter</kbd> abrir</span><span><kbd>Esc</kbd> cerrar</span></div></div>'
    });
    const input = $('input', m.el), box = $('.cmd-results', m.el); let sel = 0, items = [];
    function draw() {
      const q = input.value.trim();
      if (!q) {
        box.innerHTML = '<div class="cmd-group">Sugerencias</div>' + ['boquilla no extruye', 'warping', 'lubricación', 'cambio de hotend', 'filamento húmedo', 'calibración', 'HMS'].map((s) => '<a class="cmd-item" data-sug="' + esc(s) + '"><span class="ci">' + H.icon('search', 'sm') + '</span><span class="ct"><b>' + esc(s) + '</b></span></a>').join('');
        items = $$('.cmd-item', box); sel = 0; mark(); return;
      }
      const res = H.search(q, 5);
      const ask = '<a class="cmd-item ask" href="#/asistente?q=' + encodeURIComponent(q) + '"><span class="ci">' + H.icon('sparkle', 'sm') + '</span><span class="ct"><b>Preguntar al asistente: «' + esc(q) + '»</b><small>Entiende errores de escritura y descripciones con sus palabras</small></span></a>';
      if (!res.length) { box.innerHTML = ask + '<div class="empty-state">' + H.icon('search') + '<p>Sin coincidencias exactas para «' + esc(q) + '». Pruebe con el asistente.</p></div>'; items = $$('.cmd-item', box); sel = 0; mark(); return; }
      let g = '', html = ask;
      res.forEach((r, i) => {
        if (r.g !== g) { g = r.g; html += '<div class="cmd-group">' + esc(g) + '</div>'; }
        html += '<a class="cmd-item" ' + (r.photo ? 'data-photo-open="' + r.photo + '"' : 'href="' + r.href + '"') + ' data-i="' + i + '"><span class="ci">' + H.icon(r.icon || 'file', 'sm') + '</span><span class="ct"><b>' + H.highlight(r.t, q) + '</b><small>' + esc(r.s || '') + '</small></span></a>';
      });
      box.innerHTML = html; items = $$('.cmd-item', box); sel = 0; mark();
    }
    function mark() { items.forEach((it, i) => it.classList.toggle('sel', i === sel)); const it = items[sel]; if (it) it.scrollIntoView({ block: 'nearest' }); }
    function go(it) {
      if (!it) return;
      if (it.dataset.sug) { input.value = it.dataset.sug; draw(); input.focus(); return; }
      m.close();
      if (it.dataset.photoOpen) H.photoCard(it.dataset.photoOpen); else location.hash = it.getAttribute('href');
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

  /* ---------- Enrutador ---------- */
  H.routes = [];
  H.route = (re, fn) => H.routes.push([re, fn]);
  /** Cambia el hash sin volver a dibujar la página (no falla si el navegador lo impide). */
  H.setHash = (h) => { try { history.replaceState(null, '', location.href.split('#')[0] + h); } catch (e) { /* sin historial */ } };
  H.params = () => { const q = location.hash.split('?')[1] || ''; const o = {}; q.split('&').forEach((kv) => { const [k, v] = kv.split('='); if (k) o[decodeURIComponent(k)] = decodeURIComponent(v || ''); }); return o; };
  function render() {
    const path = (location.hash.slice(1) || '/').split('?')[0];
    // Se reemplaza #main por un nodo limpio para descartar los listeners de la vista anterior.
    const old = $('#main'); const main = old.cloneNode(false); old.replaceWith(main);
    let found = false;
    for (const [re, fn] of H.routes) {
      const m = path.match(re);
      if (m) {
        found = true;
        main.innerHTML = '';
        try { fn(main, m); } catch (err) { console.error(err); main.innerHTML = '<div class="page"><div class="callout danger"><div class="ico">' + H.icon('alert', 'sm') + '</div><div><b class="sig">ERROR</b><p>No se pudo mostrar esta sección: ' + esc(err.message) + '</p></div></div></div>'; }
        break;
      }
    }
    if (!found) main.innerHTML = '<div class="page"><div class="empty-state">' + H.icon('help') + '<h2>Página no encontrada</h2><p><a href="#/">Volver al inicio</a></p></div></div>';
    main.insertAdjacentHTML('beforeend', '<footer class="footer"><span>Manual interactivo Bambu Lab H2S · División de Ingeniería · Autoridad del Canal de Panamá · v0.2</span><span>Herramienta de consulta. No controla la impresora ni envía comandos. Imágenes y procedimientos © Bambu Lab, traducidos para uso interno.</span></footer>');
    H.renderSidebar();
    const sec = path.match(/^\/cap\/\d+\/([\d.]+)$/);
    if (sec) { const el = document.getElementById('s-' + sec[1]); if (el) setTimeout(() => el.scrollIntoView({ behavior: 'smooth', block: 'start' }), 60); }
    else window.scrollTo(0, 0);
    $('#readProgress').style.width = '0';
    document.title = (main.querySelector('h1') ? main.querySelector('h1').textContent + ' · ' : '') + 'Manual Bambu Lab H2S';
    const h1 = main.querySelector('h1'); if (h1) { h1.setAttribute('tabindex', '-1'); }
  }
  H.render = render;

  /* ---------- Inicio ---------- */
  function init() {
    applyTheme();
    bindSidebar();
    $('#themeBtn').addEventListener('click', H.toggleTheme);
    $('#searchBtn').addEventListener('click', () => H.openSearch());
    $('#menuBtn').addEventListener('click', () => document.body.classList.toggle('nav-open'));
    $('#scrim').addEventListener('click', () => document.body.classList.remove('nav-open'));
    document.addEventListener('keydown', (e) => {
      const typing = /INPUT|TEXTAREA|SELECT/.test((e.target.tagName || '')) || e.target.isContentEditable;
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); H.openSearch(); }
      else if (e.key === '/' && !typing && !$('.modal-backdrop')) { e.preventDefault(); H.openSearch(); }
    });
    document.addEventListener('click', (e) => {
      const ph = e.target.closest('[data-photo]'); if (ph) { e.preventDefault(); H.photoCard(ph.dataset.photo); return; }
      // Clic en una imagen: se abre en grande. Recorre las imágenes del mismo grupo.
      const img = e.target.closest('.photo-slot.loaded .ph-frame > img');
      if (img && !img.closest('a, button, .no-zoom, .compare, .viewer-stage, .lightbox')) {
        const scope = img.closest('[data-gallery]') || img.closest('.photo-grid') || img.closest('.photo-slot');
        const codes = []; H.$$('.photo-slot.loaded img[data-code]', scope).forEach((x) => { if (codes.indexOf(x.dataset.code) < 0) codes.push(x.dataset.code); });
        H.lightbox(codes, codes.indexOf(img.dataset.code));
      }
    });
    window.addEventListener('scroll', () => {
      const h = document.documentElement; const max = h.scrollHeight - h.clientHeight;
      const p = max > 0 ? Math.min(1, h.scrollTop / max) : 0; $('#readProgress').style.width = (p * 100) + '%';
      const m = location.hash.match(/^#\/cap\/(\d+)/); if (m && p > 0.9) H.markRead(m[1]);
    }, { passive: true });
    window.addEventListener('hashchange', render);
    if (window.matchMedia) window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyTheme);
    // Logotipo institucional: copia local en assets/img (original en la carpeta 25 de imágenes).
    H.logoSrc = 'assets/img/logo-acp.png'; H.logoBlanco = 'assets/img/logo-acp-blanco.png';
    render();
  }
  document.addEventListener('DOMContentLoaded', init);
})();
