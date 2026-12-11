/* =====================================================================
   Manual interactivo Formlabs Form 4 — Núcleo de la aplicación
   Utilidades, almacenamiento local, imágenes, enrutador por hash,
   menú lateral, búsqueda global, tema y modales.
   No se comunica con la impresora ni con servicios externos.
   Misma arquitectura que el manual interactivo institucional de referencia de la División.
   ===================================================================== */
(function () {
  'use strict';
  const H = window.FL4;
  H.VERSION = '1.0';

  /* ---------- Utilidades ---------- */
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const norm = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  Object.assign(H, { $, $$, esc, norm });

  /* ---------- Almacenamiento local (tolerante a fallos) ----------
     Todo se guarda en este navegador (localStorage, prefijo «fl4.»).
     No se sincroniza entre computadoras: exporte respaldos. */
  const mem = {};
  H.store = {
    get(k, d) {
      try { const v = localStorage.getItem('fl4.' + k); return v == null ? (k in mem ? mem[k] : d) : JSON.parse(v); }
      catch (e) { return k in mem ? mem[k] : d; }
    },
    set(k, v) {
      mem[k] = v;
      try { localStorage.setItem('fl4.' + k, JSON.stringify(v)); return true; } catch (e) { return false; }
    }
  };

  /* ---------- Descargas, CSV e importación ---------- */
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
  H.readJSONFile = function (file, cb) {
    const rd = new FileReader();
    rd.onload = () => { try { cb(null, JSON.parse(rd.result)); } catch (e) { cb(e); } };
    rd.readAsText(file);
  };
  H.today = () => { const d = new Date(); return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10); };
  H.uid = (p) => (p || 'r') + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);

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

  /* ---------- Etiquetas de origen del contenido (sección 47) ---------- */
  H.TAGS = {
    oficial: ['OFICIAL FORMLABS', 'tag-of'], SDS: ['DOCUMENTACIÓN SDS', 'tag-sds'], TDS: ['DOCUMENTACIÓN TDS', 'tag-tds'],
    ACP: ['RECOMENDACIÓN ACP PROPUESTA', 'tag-acp'], opcional: ['OPCIONAL', 'tag-opt'], verificar: ['POR VERIFICAR', 'tag-ver'], tecnico: ['TÉCNICO AUTORIZADO', 'tag-tec']
  };
  H.tagBadges = (s) => esc(s)
    .replace(/\[verificar:? ([^\]]+)\]/g, '<span class="tg tag-ver" title="Por verificar">POR VERIFICAR: $1</span>')
    .replace(/\[(oficial|SDS|TDS|ACP|opcional|verificar|tecnico)\]/g, (m, t) => '<span class="tg ' + H.TAGS[t][1] + '">' + H.TAGS[t][0] + '</span>');
  H.stripTags = (s) => String(s || '').replace(/\s*\[(oficial|SDS|TDS|ACP|opcional|verificar|tecnico)[^\]]*\]/g, '');

  /* ---------- Catálogos de imágenes ---------- */
  H.TIPOS = {
    F: 'Vista general', D: 'Detalle de componente', S: 'Paso de procedimiento', P: 'Pantalla táctil', W: 'Captura de PreForm o Dashboard',
    M: 'Material o pieza impresa', E: 'Equipo complementario (Form Wash, Form Cure, accesorios)', I: 'Ilustración educativa propia', L: 'Logotipo', X: 'Fotografía pendiente del equipo institucional'
  };

  /* ---------- Imágenes: índice y espacios reservados ---------- */
  H.PHOTO_ROOT = 'assets/img/';
  H.photoByCode = {}; H.photoByKey = {};
  (H.photos || []).forEach((p) => { H.photoByCode[p.c] = p; H.photoByKey[p.k] = p; });
  H.P = (kc) => (kc ? H.photoByCode[kc] || H.photoByKey[kc] : null);
  H.detected = {};
  H.photoSrc = (p) => H.PHOTO_ROOT + p.d + '/' + p.f;
  H.photoThumb = (p) => (p.vid && p.poster ? H.PHOTO_ROOT + p.d + '/' + p.poster : H.photoSrc(p));
  H.isTaken = (c) => !!(H.store.get('fotosTomadas', {})[c]);
  H.credit = (p) => p.logo ? (p.origen || 'Autoridad del Canal de Panamá') : p.tipo === 'I' ? 'Ilustración educativa del manual' : p.inst ? 'Fotografía institucional · ACP' : '© Formlabs';

  /** Imagen oficial que se muestra para un código: la propia o, si es una fotografía institucional pendiente, su imagen oficial de referencia. */
  H.refPhoto = (code) => { let p = H.P(code); if (p && p.pend && p.ref) p = H.P(p.ref); return p && !p.pend ? p : null; };
  H.thumbImg = (code, alt) => { const p = H.refPhoto(code); return p ? '<img src="' + esc(H.photoThumb(p)) + '" alt="' + esc(alt || '') + '" loading="lazy">' : ''; };

  H.photoSlot = function (code, o) {
    o = o || {};
    const p = H.P(code);
    if (!code || !p) return '<figure class="photo-slot none"><div class="ph-frame"><div class="ph-placeholder">' + H.icon('image', 'lg') + '<span>Sin imagen oficial específica</span></div></div></figure>';
    if (p.pend && p.ref && H.P(p.ref) && !H.P(p.ref).pend) return H.photoSlot(p.ref, Object.assign({}, o, { refDe: p }));
    if (p.pend) {
      return '<figure class="photo-slot pending" data-code="' + p.c + '"><div class="ph-frame"><div class="ph-placeholder">' + H.icon('camera', 'lg') +
        '<span class="ph-code">' + p.c + '</span><b>Fotografía pendiente del equipo institucional</b>' + (o.compact ? '' : '<span>' + esc(p.t) + '</span>') + '</div>' +
        (o.noOpen ? '' : '<button type="button" class="icon-btn ph-open no-print" data-photo="' + p.c + '" title="Ver ficha de la fotografía pendiente" aria-label="Ficha de ' + p.c + '">' + H.icon('info', 'sm') + '</button>') + '</div>' +
        (o.noCaption ? '' : '<figcaption><span class="code">' + p.c + '</span>' + esc(p.t) + ' <span class="badge amber">Pendiente</span></figcaption>') + '</figure>';
    }
    const screen = p.tipo === 'P' || p.tipo === 'W';
    const cls = ['photo-slot', o.reuse ? 'reuse' : '', H.detected[p.c] ? 'loaded' : '', p.tipo === 'I' ? 'illus' : '', o.refDe ? 'ref-pend' : ''].join(' ');
    return '<figure class="' + cls + '" data-code="' + p.c + '">' +
      '<div class="ph-frame' + (screen ? ' screen' : '') + '">' +
      (p.vid ? '<video data-code="' + p.c + '" src="' + esc(H.photoSrc(p)) + '" muted loop autoplay playsinline preload="metadata" aria-label="Animación oficial: ' + esc(p.t) + '"' + (p.poster ? ' poster="' + esc(H.PHOTO_ROOT + p.d + '/' + p.poster) + '"' : '') + '></video>' : '<img data-code="' + p.c + '" src="' + esc(H.photoSrc(p)) + '" alt="' + esc(p.t) + '" loading="lazy" draggable="false">') +
      '<div class="ph-placeholder">' + H.icon(screen ? 'monitor' : 'image', 'lg') + '<span class="ph-code">' + p.c + '</span><span>' + esc(p.t) + '</span></div>' +
      (o.noOpen ? '' : '<button type="button" class="icon-btn ph-open no-print" data-photo="' + p.c + '" title="Ver ficha de la imagen" aria-label="Ver ficha de la imagen ' + p.c + '">' + H.icon('info', 'sm') + '</button>') +
      (o.refDe ? '<span class="ph-pendtag" title="' + esc('Fotografía institucional pendiente (' + o.refDe.c + '): ' + o.refDe.t) + '">' + H.icon('camera', 'sm') + (o.refDe.refGen ? 'Imagen general de la guía · foto ACP pendiente' : 'Referencia oficial · foto ACP pendiente') + '</span>' : '') +
      '</div>' +
      (o.noCaption ? '' : '<figcaption>' + esc(o.caption || p.t) + ' <span class="src">' + (o.refDe ? (o.refDe.refGen ? 'Imagen oficial general de la guía · ' : 'Imagen oficial de referencia · ') : '') + esc(H.credit(p)) + '</span>' + (o.reuse ? ' <span class="badge">Reutilizada</span>' : '') + (o.refDe ? ' <span class="badge amber">Foto institucional pendiente · ' + o.refDe.c + '</span>' : '') + '</figcaption>') +
      '</figure>';
  };

  // Si la imagen carga, se marca la ranura como «cargada» (habilita el visor ampliado).
  document.addEventListener('load', (e) => {
    const t = e.target;
    if ((t.tagName === 'IMG' || t.tagName === 'VIDEO') && t.dataset.code) {
      H.detected[t.dataset.code] = true;
      const f = t.closest('.photo-slot'); if (f) f.classList.add('loaded');
    }
  }, true);
  document.addEventListener('loadeddata', (e) => { const t = e.target; if (t.tagName === 'VIDEO' && t.dataset.code) { const f = t.closest('.photo-slot'); if (f) f.classList.add('loaded', 'is-video'); } }, true);

  H.sectionTitle = function (id) {
    const n = parseInt(id, 10);
    const ch = H.chapterByNum[n]; if (!ch) return id;
    const s = ch.secciones.find((x) => x.id === id);
    return s ? s.id + ' ' + s.t : 'Cap. ' + n + ' · ' + ch.titulo;
  };

  H.photoCard = function (code) {
    const p = H.P(code); if (!p) return; code = p.c;
    const taken = H.isTaken(code);
    const gu = p.guia && H.guias && H.guias[p.guia];
    const usos = (gu ? '<li><a href="#/guia/' + esc(p.guia) + '" data-close>Guía: ' + esc(gu.t) + (p.paso ? ' (paso ' + p.paso + ')' : '') + '</a></li>' : '') +
      (p.usos || []).map((s) => '<li><a href="#/cap/' + parseInt(s, 10) + (String(s).indexOf('.') > 0 ? '/' + s : '') + '" data-close>' + esc(H.sectionTitle(String(s))) + '</a></li>').join('');
    const body =
      '<div class="grid c2" style="align-items:start">' + H.photoSlot(code, { noOpen: true, noCaption: true }) +
      '<div><div class="row" style="margin-bottom:8px"><span class="badge blue">' + p.c + '</span><span class="badge">' + esc(H.TIPOS[p.tipo] || '') + '</span>' + (p.pend ? '<span class="badge amber">Pendiente</span>' : '') + '</div>' +
      '<h3>' + esc(p.t) + '</h3>' + (p.pend ? '' : '<p class="mono small" style="word-break:break-all">img/' + esc(p.d) + '/' + esc(p.f) + '</p>') +
      '<label class="check"><input type="checkbox" data-take="' + code + '" ' + (taken ? 'checked' : '') + '> ' + (p.pend ? 'Marcar como fotografiada' : 'Marcar como revisada') + '</label></div></div>' +
      (p.comp ? '<p style="margin-top:14px"><b>Qué muestra:</b> ' + esc(p.comp) + '</p>' : '') +
      (p.pag ? '<p class="small"><b>Origen:</b> ' + esc(p.origen || 'Formlabs') + ' · <span class="mono" style="word-break:break-all">' + esc(p.pag) + '</span><br><span class="muted">' + (p.logo ? 'Identidad institucional. Su uso debe ajustarse al manual de marca vigente.' : 'Imagen © Formlabs, usada con fines internos de capacitación y referencia. Antes de distribuir el manual fuera de la institución, confirme los permisos de uso.') + '</span></p>' : '') +
      (p.pend ? '<div class="callout notice"><div class="ico">' + H.icon('camera', 'sm') + '</div><div><b class="sig">AVISO</b><p>Esta fotografía debe tomarse en la impresora institucional porque no existe una imagen oficial equivalente. Evite que aparezcan números de serie, pantallas con datos de red, etiquetas de activo o personas identificables. Guárdela con el nombre indicado en el checklist de fotografías.</p></div></div>' : '') +
      (usos ? '<h4 style="margin-top:16px">Dónde se usa</h4><ul class="small">' + usos + '</ul>' : '');
    const m = H.modal({ title: (p.pend ? 'Fotografía pendiente ' : 'Ficha de la imagen ') + p.c, body, size: 'lg' });
    m.el.addEventListener('change', (e) => { const c = e.target.dataset.take; if (c) H.setTaken(c, e.target.checked); });
  };

  /* ---------- Visor de imágenes a pantalla completa ---------- */
  H.lightbox = function (codes, start) {
    codes = codes.filter((c) => H.P(c) && !H.P(c).pend); if (!codes.length) return;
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
        '<div class="lb-cap">' + esc(p.comp || '') + ' · <span class="src">' + esc(H.credit(p)) + '</span></div>';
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
    H.modal({ title: title || 'Código QR', body: '<div class="qr-big">' + H.qr(url, 260) + '<p><b>Escanee con la cámara del teléfono</b></p><p class="small muted">' + esc(sub || 'Abre el enlace oficial en el teléfono. Requiere internet en el teléfono.') + '</p><p class="mono small" style="word-break:break-all">' + esc(url) + '</p></div>' });
  };

  /* ---------- Lectura en voz alta (voces instaladas en el equipo) ---------- */
  H.canSpeak = !!(window.speechSynthesis && window.SpeechSynthesisUtterance);
  H.speak = function (text, btn) {
    if (!H.canSpeak) { H.toast('Este navegador no permite la lectura en voz alta'); return; }
    const ss = window.speechSynthesis;
    if (ss.speaking) { ss.cancel(); if (btn) btn.classList.remove('speaking'); return; }
    const u = new SpeechSynthesisUtterance(H.stripTags(String(text)).replace(/[«»›]/g, ' '));
    const vs = ss.getVoices().filter((v) => /^es/i.test(v.lang));
    u.voice = vs.find((v) => v.localService && /PA|MX|US|419/.test(v.lang)) || vs.find((v) => v.localService) || vs[0] || null;
    u.lang = u.voice ? u.voice.lang : 'es-ES'; u.rate = 0.98;
    if (btn) { btn.classList.add('speaking'); u.onend = u.onerror = () => btn.classList.remove('speaking'); }
    ss.speak(u);
  };

  H.setTaken = function (code, val) {
    const m = H.store.get('fotosTomadas', {}); if (val) m[code] = H.today(); else delete m[code];
    H.store.set('fotosTomadas', m); H.toast(val ? code + ' marcada' : code + ' desmarcada');
  };

  /* ---------- Guías paso a paso ---------- */
  H.guias = H.guias || {};
  H.allGuides = () => Object.keys(H.guias).map((id) => Object.assign({ id: id }, H.guias[id]));
  H.guide = (id) => (H.guias[id] ? Object.assign({ id: id }, H.guias[id]) : null);
  H.guideCover = (g) => { const s = (g.pasos || []).find((p) => p.foto && H.P(p.foto) && !H.P(p.foto).pend); return s ? s.foto : (g.portada || ''); };
  H.guidesForChapter = (n) => H.allGuides().filter((g) => +g.cap === +n || (g.caps || []).indexOf(+n) >= 0);
  H.videosForChapter = (n) => (H.videos || []).filter((v) => (v.caps || []).indexOf(+n) >= 0);

  /* ---------- Capítulos ---------- */
  H.chapterByNum = {};
  (H.chapters || []).forEach((c) => { H.chapterByNum[c.n] = c; });
  H.photosForSection = (id) => (H.photos || []).filter((p) => (p.usos || []).indexOf(id) >= 0 && !p.guia);

  /* ---------- Marcadores y lectura ---------- */
  H.isBookmarked = (id) => H.store.get('marcadores', []).some((b) => b.id === id);
  H.toggleBookmark = function (id) {
    let b = H.store.get('marcadores', []);
    if (b.some((x) => x.id === id)) { b = b.filter((x) => x.id !== id); H.toast('Marcador eliminado'); }
    else { b.unshift({ id: id, fecha: H.today() }); H.toast('Marcador agregado'); }
    H.store.set('marcadores', b); H.renderSidebar(); return H.isBookmarked(id);
  };
  H.markRead = function (n) { const r = H.store.get('leidos', {}); if (!r[n]) { r[n] = H.today(); H.store.set('leidos', r); H.renderSidebar(); } };

  /* ---------- Tema: automático → claro → oscuro ---------- */
  const sysDark = () => !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
  function applyTheme() {
    const t = H.store.get('tema', null);
    if (t) document.documentElement.setAttribute('data-theme', t); else document.documentElement.removeAttribute('data-theme');
    const b = $('#themeBtn');
    if (b) {
      const lab = t === 'light' ? 'Tema claro (pulse para oscuro)' : t === 'dark' ? 'Tema oscuro (pulse para automático)' : 'Tema automático según el sistema (pulse para claro)';
      b.innerHTML = H.icon(t === 'light' ? 'sun' : t === 'dark' ? 'moon' : 'contrast');
      b.setAttribute('aria-label', lab); b.title = lab;
    }
  }
  H.toggleTheme = function () {
    const t = H.store.get('tema', null), n = t === null ? 'light' : t === 'light' ? 'dark' : null;
    H.store.set('tema', n); applyTheme(); H.toast(n === 'light' ? 'Tema claro' : n === 'dark' ? 'Tema oscuro' : 'Tema automático (' + (sysDark() ? 'oscuro' : 'claro') + ')');
  };

  /* ---------- Menú lateral (sección 8 del requerimiento) ---------- */
  const C = (n, label) => ['#/cap/' + n, String(n), label];
  const M = (href, icon, label) => [href, '@' + icon, label];
  H.NAV = [
    { id: 'pp', t: 'Primeros pasos', items: [M('#/', 'home', 'Inicio'), C(1, 'Introducción'), C(2, 'Seguridad'), C(3, 'Especificaciones'), M('#/componentes', 'target', 'Componentes (mapa interactivo)'), C(4, 'Componentes y tecnología LFD'), C(5, 'Instalación'), C(6, 'Encendido y apagado'), C(7, 'Pantalla y configuración'), C(8, 'Conexión de red y PreForm')] },
    { id: 'op', t: 'Operación', items: [C(9, 'Resinas'), M('#/materiales', 'drop', 'Catálogo y comparador de resinas'), C(10, 'Cartuchos'), C(11, 'Tanques'), C(12, 'Mezclador'), C(13, 'Plataforma de impresión'), C(14, 'PreForm y preparación de modelos'), C(15, 'Primera impresión'), C(16, 'Monitoreo y retiro de piezas')] },
    { id: 'pos', t: 'Posprocesamiento', items: [C(17, 'Form Wash y lavado manual'), C(18, 'Secado'), C(19, 'Form Cure'), M('#/lavado-curado', 'sun', 'Tabla de lavado y curado'), C(20, 'Retiro de soportes y acabados'), C(21, 'Calibración y precisión'), C(22, 'Inspección de calidad y defectos')] },
    { id: 'mant', t: 'Mantenimiento', items: [C(23, 'Programa de mantenimiento'), C(24, 'Limpieza general'), C(25, 'Tanque y mezclador'), C(26, 'Plataforma'), C(27, 'Sistema óptico'), C(28, 'Eje Z y mecánica'), C(29, 'Form Wash y Form Cure'), M('#/mantenimiento', 'calendar', 'Calendario de mantenimiento'), M('#/bitacora', 'clipboard', 'Bitácora'), M('#/inventario', 'package', 'Inventario de resinas'), M('#/tanques', 'layers', 'Control de tanques')] },
    { id: 'sop', t: 'Soporte técnico', items: [M('#/diagnostico', 'pulse', 'Diagnóstico interactivo'), M('#/defectos', 'grid', 'Defectos de impresión'), M('#/errores', 'alert', 'Mensajes de error'), C(30, 'Derrames'), C(31, 'Errores y método de diagnóstico'), C(32, 'Firmware'), M('#/herramientas', 'wrench', 'Herramientas y repuestos'), C(33, 'Consumibles y repuestos'), M('#/verificar', 'checkSq', 'Datos por verificar'), C(35, 'Contacto con soporte')] },
    { id: 'rec', t: 'Recursos', items: [M('#/guias', 'graduation', 'Guías paso a paso'), M('#/videos', 'video', 'Videoteca'), M('#/fotos', 'camera', 'Fotografías'), M('#/asistente', 'sparkle', 'Asistente'), M('#/marcadores', 'bookmark', 'Marcadores'), C(34, 'Registros locales'), M('#/referencias', 'link', 'Referencias'), M('#/indice', 'list', 'Índice completo'), M('#/acerca', 'info', 'Acerca del manual')] }
  ];
  H.renderSidebar = function () {
    const sb = $('#sidebar'); if (!sb) return;
    const leidos = H.store.get('leidos', {}), marks = H.store.get('marcadores', []).map((b) => b.id);
    const saved = H.store.get('gruposCerrados', {}), cur = location.hash || '#/';
    const curPath = cur.split('?')[0];
    const isActive = (href) => curPath === href || (href !== '#/' && curPath.indexOf(href + '/') === 0);
    let html = '<div class="side-filter">' + H.icon('search', 'sm') + '<input id="sideFilter" type="search" placeholder="Filtrar el menú" aria-label="Filtrar el menú"></div>';
    H.NAV.forEach((g) => {
      const hasActive = g.items.some((it) => isActive(it[0]));
      const collapsed = g.id in saved ? saved[g.id] && !hasActive : !hasActive && g.id !== 'pp';
      html += '<div class="side-group' + (collapsed ? ' collapsed' : '') + '" data-g="' + g.id + '"><button type="button" aria-expanded="' + !collapsed + '">' + esc(g.t) + H.icon('chevD', 'sm') + '</button><ul>' +
        g.items.map((it) => {
          const href = it[0], num = it[1], label = it[2], n = /^\d+$/.test(num) ? num : '';
          if (n && !H.chapterByNum[n]) return '';
          const dot = n ? '<span class="dot ' + (marks.indexOf(n) >= 0 ? 'mark' : leidos[n] ? 'read' : '') + '" title="' + (leidos[n] ? 'Visitado' : '') + '"></span>' : '';
          return '<li><a class="side-link' + (isActive(href) ? ' active' : '') + '" href="' + href + '"' + (isActive(href) ? ' aria-current="page"' : '') + '><span class="num">' + (n || H.icon(num.slice(1), 'sm')) + '</span><span>' + esc(label) + '</span>' + dot + '</a></li>';
        }).join('') + '</ul></div>';
    });
    sb.innerHTML = html;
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

  /* ---------- Búsqueda global: ver buscador.js (H.searchIndex, H.search, H.openSearch) ---------- */

  /* ---------- Enrutador ---------- */
  H.routes = [];
  H.route = (re, fn) => H.routes.push([re, fn]);
  H.setHash = (h) => { try { history.replaceState(null, '', location.href.split('#')[0] + h); } catch (e) { /* sin historial */ } };
  H.params = () => { const q = location.hash.split('?')[1] || ''; const o = {}; q.split('&').forEach((kv) => { const [k, v] = kv.split('='); if (k) o[decodeURIComponent(k)] = decodeURIComponent(v || ''); }); return o; };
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
    main.insertAdjacentHTML('beforeend', '<footer class="footer"><span>Manual interactivo Formlabs Form 4 · División de Ingeniería · Autoridad del Canal de Panamá · v' + H.VERSION + ' · Material de consulta interna</span><span>Herramienta de consulta: no se conecta con la impresora ni envía comandos. Imágenes y procedimientos © Formlabs, traducidos y adaptados para capacitación interna. Las recomendaciones ACP son propuestas y no constituyen una política aprobada.</span></footer>');
    H.renderSidebar();
    const sec = path.match(/^\/cap\/\d+\/([\d.]+)$/);
    if (!sec) window.scrollTo(0, 0);
    $('#readProgress').style.width = '0';
    document.title = (main.querySelector('h1') ? main.querySelector('h1').textContent + ' · ' : '') + 'Manual Formlabs Form 4';
    const h1 = main.querySelector('h1'); if (h1) h1.setAttribute('tabindex', '-1');
  }
  H.render = render;

  /* ---------- Inicio ---------- */
  function init() {
    applyTheme();
    bindSidebar();
    $('#themeBtn').addEventListener('click', H.toggleTheme);
    $('#searchBtn').addEventListener('click', () => H.openSearch());
    $('#menuBtn').addEventListener('click', () => { const o = document.body.classList.toggle('nav-open'); $('#menuBtn').setAttribute('aria-expanded', o); });
    $('#scrim').addEventListener('click', () => document.body.classList.remove('nav-open'));
    document.addEventListener('keydown', (e) => {
      const typing = /INPUT|TEXTAREA|SELECT/.test((e.target.tagName || '')) || e.target.isContentEditable;
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); H.openSearch(); }
      else if (e.key === '/' && !typing && !$('.modal-backdrop')) { e.preventDefault(); H.openSearch(); }
      else if (e.key === 'Escape' && document.body.classList.contains('nav-open')) document.body.classList.remove('nav-open');
    });
    document.addEventListener('click', (e) => {
      const ph = e.target.closest('[data-photo]'); if (ph) { e.preventDefault(); H.photoCard(ph.dataset.photo); return; }
      const img = e.target.closest('.photo-slot.loaded .ph-frame > img');
      if (img && !img.closest('a, button, .no-zoom, .viewer-stage, .lightbox')) {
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
    H.logoSrc = 'assets/img/marca/logo-acp.png'; H.logoBlanco = 'assets/img/marca/logo-acp-blanco.png';
    render();
  }
  document.addEventListener('DOMContentLoaded', init);
})();
