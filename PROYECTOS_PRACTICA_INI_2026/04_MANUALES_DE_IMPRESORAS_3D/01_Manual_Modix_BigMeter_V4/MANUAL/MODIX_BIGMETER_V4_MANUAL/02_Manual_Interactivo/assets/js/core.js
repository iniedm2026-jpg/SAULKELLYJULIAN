/* =====================================================================
   Manual interactivo Modix BIG-Meter V4 — núcleo.
   Utilidades, almacenamiento local, marcado en línea, imágenes, visor,
   QR, voz, enrutador por hash, barra lateral, búsqueda, marcadores,
   historial y tema. No se comunica con la impresora ni con servicios
   externos: todo funciona en el navegador.
   ===================================================================== */
(function () {
  'use strict';
  var M = window.MDX;

  /* ---------- Utilidades ---------- */
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var norm = function (s) { return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); };
  M.$ = $; M.$$ = $$; M.esc = esc; M.norm = norm;
  M.today = function () { var d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  M.fmtFecha = function (iso) { if (!iso) return '—'; var p = String(iso).slice(0, 10).split('-'); return p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : iso; };
  M.addDays = function (iso, n) { var d = new Date(iso + 'T12:00:00'); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10); };
  M.daysBetween = function (a, b) { return Math.round((new Date(b + 'T12:00:00') - new Date(a + 'T12:00:00')) / 864e5); };
  M.uid = function () { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7); };

  /* ---------- Almacenamiento local (tolerante a fallos y a modo privado) ---------- */
  var mem = {};
  M.store = {
    get: function (k, d) {
      try { var v = localStorage.getItem('mdx.' + k); return v == null ? (k in mem ? mem[k] : d) : JSON.parse(v); }
      catch (e) { return k in mem ? mem[k] : d; }
    },
    set: function (k, v) {
      mem[k] = v;
      try { localStorage.setItem('mdx.' + k, JSON.stringify(v)); return true; } catch (e) { return false; }
    },
    keys: function () { var o = []; try { for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k.indexOf('mdx.') === 0) o.push(k.slice(4)); } } catch (e) { o = Object.keys(mem); } return o; }
  };

  /* ---------- Descargas, CSV y portapapeles ---------- */
  M.download = function (name, content, mime) {
    var blob = new Blob([content], { type: (mime || 'text/plain') + ';charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 400);
  };
  M.toCSV = function (rows) {
    var q = function (v) { var s = String(v == null ? '' : v); return /[",\n;]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
    return '﻿' + rows.map(function (r) { return r.map(q).join(','); }).join('\r\n');
  };
  M.parseCSV = function (txt) {
    var rows = [], row = [], cur = '', q = false; txt = txt.replace(/^﻿/, '');
    for (var i = 0; i < txt.length; i++) {
      var c = txt[i];
      if (q) { if (c === '"') { if (txt[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
      else if (c === '"') q = true; else if (c === ',') { row.push(cur); cur = ''; }
      else if (c === '\n' || c === '\r') { if (c === '\r' && txt[i + 1] === '\n') i++; row.push(cur); rows.push(row); row = []; cur = ''; }
      else cur += c;
    }
    if (cur || row.length) { row.push(cur); rows.push(row); }
    return rows;
  };
  M.copy = function (text, btn) {
    var ok = function () { M.toast('Copiado al portapapeles'); if (btn) { btn.classList.add('done'); setTimeout(function () { btn.classList.remove('done'); }, 1400); } };
    var fallback = function () {
      var ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); ok(); } catch (e) { M.toast('No se pudo copiar: selecciónelo y copie con Ctrl+C'); }
      ta.remove();
    };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(ok, fallback); else fallback();
  };
  M.readFile = function (accept, cb) {
    var inp = document.createElement('input'); inp.type = 'file'; inp.accept = accept || '';
    inp.addEventListener('change', function () { var f = inp.files[0]; if (!f) return; var r = new FileReader(); r.onload = function () { cb(String(r.result), f.name); }; r.readAsText(f, 'utf-8'); });
    inp.click();
  };

  /* ---------- Avisos, modales y confirmaciones (sin diálogos nativos) ---------- */
  M.toast = function (msg) {
    var z = $('.toast-zone');
    if (!z) { z = document.createElement('div'); z.className = 'toast-zone'; z.setAttribute('role', 'status'); z.setAttribute('aria-live', 'polite'); document.body.appendChild(z); }
    var t = document.createElement('div'); t.className = 'toast'; t.innerHTML = M.icon('check', 'sm') + '<span>' + esc(msg) + '</span>';
    z.appendChild(t); setTimeout(function () { t.remove(); }, 2800);
  };
  M.modal = function (o) {
    var prev = document.activeElement;
    var bd = document.createElement('div'); bd.className = 'modal-backdrop';
    bd.innerHTML = '<div class="modal ' + (o.size || '') + '" role="dialog" aria-modal="true" aria-label="' + esc(o.title || '') + '">' +
      (o.raw ? o.body : '<div class="modal-head"><h2>' + esc(o.title || '') + '</h2><button class="icon-btn" data-close aria-label="Cerrar">' + M.icon('x') + '</button></div><div class="modal-body">' + o.body + '</div>' + (o.foot ? '<div class="modal-foot">' + o.foot + '</div>' : '')) + '</div>';
    var onKey = function (e) {
      if (e.key === 'Escape') { e.stopPropagation(); close(); }
      else if (e.key === 'Tab') { // mantiene el foco dentro del modal
        var f = $$('a[href], button:not([disabled]), input, select, textarea, [tabindex]:not([tabindex="-1"])', bd).filter(function (x) { return x.offsetParent !== null; });
        if (!f.length) return; var a = f[0], z = f[f.length - 1];
        if (e.shiftKey && document.activeElement === a) { z.focus(); e.preventDefault(); } else if (!e.shiftKey && document.activeElement === z) { a.focus(); e.preventDefault(); }
      }
    };
    var close = function () { bd.remove(); document.removeEventListener('keydown', onKey, true); if (prev && prev.focus) prev.focus(); if (o.onClose) o.onClose(); };
    bd.addEventListener('mousedown', function (e) { if (e.target === bd) close(); });
    bd.addEventListener('click', function (e) { if (e.target.closest('[data-close]')) close(); });
    document.addEventListener('keydown', onKey, true);
    document.body.appendChild(bd);
    var f = bd.querySelector('input, select, textarea, button:not([data-close])') || bd.querySelector('button');
    if (f) setTimeout(function () { f.focus(); }, 30);
    return { el: bd, close: close };
  };
  M.confirmar = function (msg, onYes, txtYes) {
    var m = M.modal({ title: 'Confirmar', size: 'sm', body: '<p>' + esc(msg) + '</p>',
      foot: '<button class="btn" data-close>Cancelar</button><button class="btn primary" data-yes>' + esc(txtYes || 'Aceptar') + '</button>' });
    m.el.querySelector('[data-yes]').addEventListener('click', function () { m.close(); onYes(); });
  };

  /* ---------- Marcado en línea ---------- */
  var TAGS = {
    MODIX: ['MODIX', 'Oficial Modix'], DUET: ['DUET3D', 'Oficial Duet3D'], COMP: ['COMPONENTE', 'Oficial del fabricante del componente'],
    ACP: ['ACP PROPUESTA', 'Recomendación ACP propuesta: no es una política institucional aprobada'], OPC: ['OPCIONAL', 'Accesorio u opción no incluida en todas las unidades'],
    VERIFICAR: ['POR VERIFICAR', 'Dato pendiente de comprobar en el equipo instalado'], TEC: ['TÉCNICO AUTORIZADO', 'Solo personal técnico autorizado'],
    SIM: ['SIMULACIÓN', 'Simulación educativa: no se conecta a la impresora'], ILUS: ['ILUSTRACIÓN', 'Ilustración educativa propia, no es una fotografía']
  };
  M.TAGS = TAGS;
  M.tag = function (k) { var t = TAGS[k]; return t ? '<span class="src-tag ' + k + '" title="' + esc(t[1]) + '">' + t[0] + '</span>' : ''; };
  M.md = function (s) {
    if (s == null) return '';
    var codes = [];
    var t = esc(String(s)).replace(/`([^`]+)`/g, function (m, c) { codes.push(c); return '\u0001' + (codes.length - 1) + '\u0001'; });
    t = t.replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
      .replace(/\[([^\]]+)\]\((#\/[^)\s]*)\)/g, '<a href="$2">$1</a>')
      .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1 ' + M.icon('external', 'sm') + '</a>')
      .replace(/\{(MODIX|DUET|COMP|ACP|OPC|VERIFICAR|TEC|SIM|ILUS)\}/g, function (m, k) { return M.tag(k); });
    return t.replace(/\u0001(\d+)\u0001/g, function (m, i) {
      var c = codes[+i], cmd = (c.match(/^([GMT]\d+(?:\.\d+)?)\b/) || [])[1];
      if (cmd && M.gcodeById && M.gcodeById[cmd]) return '<a class="gc-link" href="#/comandos/' + cmd + '" title="Ver ficha del comando ' + cmd + '"><code>' + c + '</code></a>';
      return '<code>' + c + '</code>';
    });
  };
  M.plain = function (s) { return String(s || '').replace(/\*\*|`/g, '').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/\{(MODIX|DUET|COMP|ACP|OPC|VERIFICAR|TEC|SIM|ILUS)\}/g, function (m, k) { return '[' + TAGS[k][0] + ']'; }); };

  /* ---------- Imágenes ---------- */
  M.fotoPorClave = {}; M.fotoPorCodigo = {};
  (M.fotos || []).forEach(function (p) { M.fotoPorClave[p.k] = p; M.fotoPorCodigo[p.c] = p; });
  M.foto = function (k) { return M.fotoPorClave[k] || M.fotoPorCodigo[k] || null; };
  M.fotoSrc = function (p) { return 'assets/img/fotos/' + p.f; };
  M.creditoCorto = function (p) { return p.fuente === 'ACP' ? 'Autoridad del Canal de Panamá' : (p.autor || '© Modix'); };
  M.figura = function (k, cap, o) {
    o = o || {};
    var p = M.foto(k);
    if (!p) return '<figure class="fig"><div class="fig-frame"><div class="empty-state small">' + M.icon('image', 'lg') + '<p>Imagen no disponible (' + esc(k) + ')</p></div></div>' + (cap ? '<figcaption>' + M.md(cap) + '</figcaption>' : '') + '</figure>';
    return '<figure class="fig' + (o.cls ? ' ' + o.cls : '') + '"><div class="fig-frame"><img src="' + esc(M.fotoSrc(p)) + '" alt="' + esc(M.plain(cap || p.t)) + '" data-k="' + esc(p.k) + '" loading="lazy" width="' + (p.w || '') + '" height="' + (p.h || '') + '">' +
      '<span class="zoom-ico">' + M.icon('expand', 'sm') + '</span></div>' +
      (o.noCap ? '' : '<figcaption><button type="button" class="code" data-photo="' + esc(p.c) + '" title="Ficha de la imagen">' + esc(p.c) + '</button><span>' + M.md(cap || p.t) + '</span><span class="src">' + esc(M.creditoCorto(p)) + '</span></figcaption>') + '</figure>';
  };
  M.fichaFoto = function (k) {
    var p = M.foto(k); if (!p) return;
    var usos = (p.usos || []).map(function (u) { return '<li><a href="' + esc(u.h) + '" data-close>' + esc(u.t) + '</a></li>'; }).join('');
    M.modal({ title: 'Ficha de la imagen ' + p.c, size: 'lg', body:
      '<div class="grid c2" style="align-items:start">' + M.figura(p.k, p.t, { noCap: true }) +
      '<div><div class="row" style="margin-bottom:8px"><span class="badge red">' + esc(p.c) + '</span><span class="badge ' + (p.est === 'Verificada' ? 'green' : 'amber') + '">' + esc(p.est) + '</span></div>' +
      '<h3>' + esc(p.t) + '</h3><dl class="dl" style="font-size:.86rem">' +
      [['Archivo', p.d + '/' + p.f], ['Fuente', p.fuente_txt || p.fuente], ['Página de origen', p.pag ? '<a href="' + esc(p.pag) + '" target="_blank" rel="noopener noreferrer">' + esc(p.pag) + '</a>' : '—'],
        ['URL de la imagen', p.url ? '<span style="word-break:break-all">' + esc(p.url) + '</span>' : '—'], ['Fecha de consulta', M.fmtFecha(p.fecha)], ['Derechos de uso', esc(p.der || '')], ['Capítulos', esc((p.caps || []).join(', '))]]
        .map(function (kv) { return '<dt>' + kv[0] + '</dt><dd>' + (kv[0] === 'Página de origen' || kv[0] === 'URL de la imagen' ? kv[1] : esc(kv[1])) + '</dd>'; }).join('') + '</dl></div></div>' +
      (usos ? '<h4 style="margin-top:14px">Dónde se usa</h4><ul class="small">' + usos + '</ul>' : '') });
  };
  M.lightbox = function (keys, start) {
    keys = keys.filter(function (k) { return M.foto(k); }); if (!keys.length) return;
    var i = Math.max(0, Math.min(start || 0, keys.length - 1)), zoom = false;
    var prev = document.activeElement;
    var bd = document.createElement('div'); bd.className = 'lightbox'; bd.setAttribute('role', 'dialog'); bd.setAttribute('aria-modal', 'true'); bd.setAttribute('aria-label', 'Imagen ampliada');
    function draw() {
      var p = M.foto(keys[i]);
      bd.innerHTML = '<div class="lb-top"><span class="lb-count">' + (keys.length > 1 ? (i + 1) + ' / ' + keys.length : '') + '</span><span class="lb-title">' + esc(p.c + ' · ' + p.t) + '</span>' +
        '<button class="lb-btn" data-lb="zoom" aria-label="Acercar o alejar" title="Acercar o alejar">' + M.icon(zoom ? 'minus' : 'plus') + '</button>' +
        '<button class="lb-btn" data-lb="info" aria-label="Ficha de la imagen" title="Ficha de la imagen">' + M.icon('info') + '</button>' +
        '<button class="lb-btn" data-lb="close" aria-label="Cerrar (Esc)" title="Cerrar (Esc)">' + M.icon('x') + '</button></div>' +
        '<div class="lb-stage' + (zoom ? ' zoom' : '') + '"><img src="' + esc(M.fotoSrc(p)) + '" alt="' + esc(p.t) + '" data-lb="zoom"></div>' +
        (keys.length > 1 ? '<button class="lb-nav prev" data-lb="prev" aria-label="Imagen anterior">' + M.icon('chevL') + '</button><button class="lb-nav next" data-lb="next" aria-label="Imagen siguiente">' + M.icon('chevR') + '</button>' : '') +
        '<div class="lb-cap">' + esc(M.creditoCorto(p)) + (p.pag ? ' · fuente: ' + esc(p.pag.replace(/^https?:\/\//, '')) : '') + '</div>';
    }
    var close = function () { bd.remove(); document.removeEventListener('keydown', onKey, true); document.body.classList.remove('lb-open'); if (prev && prev.focus) prev.focus(); };
    var move = function (d) { i = (i + d + keys.length) % keys.length; zoom = false; draw(); };
    var onKey = function (e) { if (e.key === 'Escape') { e.stopPropagation(); close(); } else if (e.key === 'ArrowRight') move(1); else if (e.key === 'ArrowLeft') move(-1); };
    bd.addEventListener('click', function (e) {
      var b = e.target.closest('[data-lb]');
      if (!b) { if (e.target === bd || e.target.classList.contains('lb-stage')) close(); return; }
      var a = b.dataset.lb;
      if (a === 'close') close(); else if (a === 'prev') move(-1); else if (a === 'next') move(1);
      else if (a === 'zoom') { zoom = !zoom; draw(); } else if (a === 'info') { var k = keys[i]; close(); M.fichaFoto(k); }
    });
    var x0 = null;
    bd.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    bd.addEventListener('touchend', function (e) { if (x0 == null || zoom) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) move(dx < 0 ? 1 : -1); x0 = null; });
    document.addEventListener('keydown', onKey, true);
    document.body.appendChild(bd); document.body.classList.add('lb-open'); draw();
    var c = bd.querySelector('[data-lb="close"]'); if (c) c.focus();
  };

  /* ---------- Códigos QR (generados en el navegador) ---------- */
  M.qr = function (text, size) {
    if (typeof window.qrcode !== 'function') return '';
    try {
      var q = window.qrcode(0, 'M'); q.addData(text); q.make();
      return '<span class="qr" style="width:' + (size || 120) + 'px;height:' + (size || 120) + 'px">' + q.createSvgTag({ cellSize: 4, margin: 2, scalable: true, alt: 'Código QR', title: 'Escanee con la cámara del teléfono' }) + '</span>';
    } catch (e) { return ''; }
  };
  M.qrModal = function (url, title, sub) {
    M.modal({ title: title || 'Código QR', body: '<div class="qr-big">' + M.qr(url, 260) + '<p><b>Escanee con la cámara del teléfono</b></p><p class="small muted">' + esc(sub || 'Abre el enlace en el teléfono. Requiere conexión a internet en el teléfono.') + '</p><p class="mono small" style="word-break:break-all">' + esc(url) + '</p></div>' });
  };

  /* ---------- Lectura en voz alta (voces instaladas en el equipo) ---------- */
  M.canSpeak = !!(window.speechSynthesis && window.SpeechSynthesisUtterance);
  M.speak = function (text, btn) {
    if (!M.canSpeak) { M.toast('Este navegador no permite la lectura en voz alta'); return; }
    var ss = window.speechSynthesis;
    if (ss.speaking) { ss.cancel(); $$('.speaking').forEach(function (b) { b.classList.remove('speaking'); }); if (btn && btn.dataset.wasSpeaking) return; }
    var u = new SpeechSynthesisUtterance(M.plain(text).replace(/[«»›•]/g, ' ').replace(/\bG(\d+)/g, 'G $1').replace(/\bM(\d+)/g, 'M $1'));
    var vs = ss.getVoices().filter(function (v) { return /^es/i.test(v.lang); });
    u.voice = vs.find(function (v) { return v.localService && /PA|MX|US|419/.test(v.lang); }) || vs.find(function (v) { return v.localService; }) || vs[0] || null;
    u.lang = u.voice ? u.voice.lang : 'es-ES'; u.rate = 0.98;
    if (btn) { btn.classList.add('speaking'); u.onend = u.onerror = function () { btn.classList.remove('speaking'); }; }
    ss.speak(u);
  };
  M.stopSpeak = function () { if (M.canSpeak) window.speechSynthesis.cancel(); };

  /* ---------- Capítulos, partes e índices ---------- */
  M.partes = [
    { id: 'I', t: 'Conoce tu Modix', caps: ['intro', 'seguridad', 'especificaciones'] },
    { id: 'II', t: 'Instalación y puesta en marcha', caps: ['ensamblaje', 'encendido', 'pantalla', 'dwc', 'red'] },
    { id: 'III', t: 'Materiales y filamento', caps: ['materiales', 'filamento'] },
    { id: 'IV', t: 'Calibración', caps: ['bltouch', 'calibracion', 'idex', 'modos-idex', 'cama'] },
    { id: 'V', t: 'Laminado e impresión', caps: ['laminador', 'laminado', 'primera-impresion', 'monitoreo', 'calidad'] },
    { id: 'VI', t: 'Mantenimiento', caps: ['mant-plan', 'mant-extrusores', 'mant-hotends', 'mant-guias', 'mant-husillos', 'mant-correas', 'mant-sensores', 'mant-electronica', 'mant-estructura'] },
    { id: 'VII', t: 'Diagnóstico', caps: ['finales', 'resolucion'] },
    { id: 'VIII', t: 'Referencia técnica', caps: ['gcode', 'archivos', 'firmware', 'herramientas'] }
  ];
  M.caps.sort(function (a, b) { return a.n - b.n; });
  M.capById = {}; M.caps.forEach(function (c) { M.capById[c.id] = c; });
  M.parteDe = function (id) { return M.partes.find(function (p) { return p.caps.indexOf(id) >= 0; }); };
  M.guiaById = {}; M.guias.forEach(function (g) { M.guiaById[g.id] = g; });
  M.diagById = {}; M.diags.forEach(function (d) { M.diagById[d.id] = d; });
  M.gcodeById = {}; M.gcodes.forEach(function (g) { M.gcodeById[g.c] = g; });
  M.videoById = {}; M.videos.forEach(function (v) { M.videoById[v.id] = v; });
  M.compById = {}; M.comps.forEach(function (c) { M.compById[c.id] = c; });
  M.secTitle = function (capId, secId) { var c = M.capById[capId]; if (!c) return capId; var i = c.secs.findIndex(function (s) { return s.id === secId; }); return i < 0 ? c.t : c.n + '.' + (i + 1) + ' ' + c.secs[i].t; };
  M.hrefTitle = function (h) {
    var m;
    if ((m = h.match(/^#\/cap\/([\w-]+)(?:\/([\w-]+))?/))) { var c = M.capById[m[1]]; return c ? (m[2] ? M.secTitle(m[1], m[2]) : 'Cap. ' + c.n + ' · ' + c.t) : h; }
    if ((m = h.match(/^#\/guia\/([\w-]+)/))) return M.guiaById[m[1]] ? 'Guía: ' + M.guiaById[m[1]].t : h;
    if ((m = h.match(/^#\/diagnostico\/([\w-]+)/))) return M.diagById[m[1]] ? 'Diagnóstico: ' + M.diagById[m[1]].t : h;
    if ((m = h.match(/^#\/comandos\/([\w.]+)/))) return M.gcodeById[m[1]] ? 'Comando ' + m[1] + ' · ' + M.gcodeById[m[1]].n : h;
    var fijos = { '#/': 'Inicio', '#/indice': 'Índice completo', '#/componentes': 'Visor de componentes', '#/materiales': 'Comparador de materiales', '#/defectos': 'Galería de defectos',
      '#/diagnostico': 'Diagnóstico interactivo', '#/comandos': 'Biblioteca de comandos', '#/guias': 'Guías paso a paso', '#/videos': 'Videoteca', '#/calendario': 'Calendario de mantenimiento',
      '#/bitacora': 'Bitácora de mantenimiento', '#/marcadores': 'Marcadores', '#/asistente': 'Asistente', '#/fotos': 'Fotografías', '#/verificar': 'Datos por verificar',
      '#/referencias': 'Referencias', '#/herramientas-galeria': 'Herramientas y repuestos', '#/descargas': 'Descargas de Modix', '#/checklists': 'Listas de verificación', '#/historial': 'Historial de lectura', '#/acerca': 'Acerca del manual' };
    return fijos[h.split('?')[0]] || h;
  };
  /* Texto plano de los bloques (para el buscador, el asistente y la voz). */
  var unir = function (arr) { return (arr || []).map(function (x) { x = String(x || '').trim(); return !x || /[.!?:;]$/.test(x) ? x : x + '.'; }).filter(Boolean).join(' '); };
  M.textoBloque = function (b) {
    var t = b[0], a = b[1], c = b[2];
    switch (t) {
      case 'p': case 'h': return M.plain(a);
      case 'pendiente': return '';
      case 'ul': case 'ol': return unir((a || []).map(M.plain));
      case 'dl': return unir((a || []).map(function (x) { return M.plain(x[0]) + ': ' + M.plain(x[1]); }));
      case 'tabla': return (b[3] ? b[3] + '. ' : '') + (a || []).join(', ') + '. ' + (c || []).map(function (r) { return r.map(M.plain).join(', '); }).join('. ');
      case 'pasos': return unir((a || []).map(function (p, i) { return unir(['Paso ' + (i + 1) + ': ' + M.plain(p.t), M.plain(p.d || '')]); }));
      case 'av': return (M.AVISOS[a] ? M.AVISOS[a][0] + ': ' : '') + (b[3] ? b[3] + '. ' : '') + M.plain(c);
      case 'fig': case 'ilus': return M.plain(c || '');
      case 'figs': return unir((a || []).map(function (x) { return M.plain(x[1]); }));
      case 'check': return unir((c || []).map(M.plain));
      case 'cmd': return a + ' ' + M.plain(c || '');
      case 'code': return c || '';
      default: return '';
    }
  };
  M.AVISOS = {
    peligro: ['PELIGRO', 'alert'], advertencia: ['ADVERTENCIA', 'alert'], precaucion: ['PRECAUCIÓN', 'alert'], info: ['INFORMACIÓN TÉCNICA', 'info'],
    ok: ['CORRECTO', 'check'], opcional: ['OPCIONAL', 'tag'], nota: ['NOTA', 'info']
  };

  /* ---------- Marcadores, historial y progreso ---------- */
  M.isBookmarked = function (h) { return M.store.get('marcadores', []).some(function (b) { return b.h === h; }); };
  M.toggleBookmark = function (h, t) {
    var b = M.store.get('marcadores', []);
    if (b.some(function (x) { return x.h === h; })) { b = b.filter(function (x) { return x.h !== h; }); M.toast('Marcador eliminado'); }
    else { b.unshift({ h: h, t: t || M.hrefTitle(h), fecha: M.today() }); M.toast('Marcador agregado'); }
    M.store.set('marcadores', b); M.renderSidebar(); return M.isBookmarked(h);
  };
  M.markRead = function (id) { var r = M.store.get('leidos', {}); if (!r[id]) { r[id] = M.today(); M.store.set('leidos', r); M.renderSidebar(); } };
  M.progresoLectura = function () { var r = M.store.get('leidos', {}); var n = M.caps.filter(function (c) { return r[c.id]; }).length; return { n: n, total: M.caps.length, pct: M.caps.length ? Math.round(n * 100 / M.caps.length) : 0 }; };
  function registrarHistorial(h, t) {
    if (h === '#/' || h === '#/historial') return;
    var hist = M.store.get('historial', []).filter(function (x) { return x.h !== h; });
    hist.unshift({ h: h, t: t, ts: new Date().toISOString() }); M.store.set('historial', hist.slice(0, 60));
  }

  /* ---------- Tema: automático → claro → oscuro ---------- */
  function effectiveTheme() { var t = M.store.get('tema', null); if (t) return t; return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'; }
  function applyTheme() {
    var t = M.store.get('tema', null);
    if (t) document.documentElement.setAttribute('data-theme', t); else document.documentElement.removeAttribute('data-theme');
    var b = $('#themeBtn'); if (!b) return;
    var lbl = t === 'light' ? 'Tema claro (clic: oscuro)' : t === 'dark' ? 'Tema oscuro (clic: automático)' : 'Tema automático según el sistema (clic: claro)';
    b.innerHTML = M.icon(t === 'light' ? 'sun' : t === 'dark' ? 'moon' : 'auto'); b.setAttribute('aria-label', lbl); b.title = lbl;
    var mt = $('meta[name="theme-color"]'); if (mt) mt.setAttribute('content', effectiveTheme() === 'dark' ? '#0B0C0D' : '#151515');
  }
  M.cycleTheme = function () { var t = M.store.get('tema', null); M.store.set('tema', t === null ? 'light' : t === 'light' ? 'dark' : null); applyTheme(); M.toast(M.store.get('tema', null) === 'light' ? 'Tema claro' : M.store.get('tema', null) === 'dark' ? 'Tema oscuro' : 'Tema automático'); };
  M.effectiveTheme = effectiveTheme;

  /* ---------- Barra lateral (orden solicitado por la División de Ingeniería) ---------- */
  M.NAV = [
    { h: '#/', t: 'Inicio', icon: 'home' },
    { h: '#/indice', t: 'Índice completo', icon: 'list' },
    { cap: 'seguridad', t: 'Seguridad', icon: 'shield' },
    { t: 'Conoce tu Modix', icon: 'book', caps: ['intro', 'especificaciones'] },
    { h: '#/componentes', t: 'Componentes', icon: 'target' },
    { cap: 'ensamblaje', t: 'Ensamblaje e instalación', icon: 'tool' },
    { cap: 'encendido', t: 'Encendido y apagado', icon: 'power' },
    { cap: 'pantalla', t: 'Pantalla táctil', icon: 'touch' },
    { cap: 'dwc', t: 'Duet Web Control', icon: 'monitor' },
    { cap: 'red', t: 'Conexión de red', icon: 'wifi' },
    { t: 'Filamentos y materiales', icon: 'spool', caps: ['materiales'], extra: [['#/materiales', 'Comparador de materiales']] },
    { cap: 'filamento', t: 'Carga y descarga de filamento', icon: 'filament' },
    { t: 'Calibración', icon: 'gauge', caps: ['bltouch', 'calibracion', 'cama'] },
    { t: 'Sistema IDEX', icon: 'idex', caps: ['idex', 'modos-idex'] },
    { t: 'Laminadores', icon: 'layers', caps: ['laminador', 'laminado'] },
    { cap: 'primera-impresion', t: 'Primera impresión', icon: 'play' },
    { cap: 'monitoreo', t: 'Monitoreo', icon: 'eye' },
    { t: 'Calidad de impresión', icon: 'grid', caps: ['calidad'], extra: [['#/defectos', 'Galería de defectos']] },
    { t: 'Mantenimiento', icon: 'wrench', caps: ['mant-plan', 'mant-extrusores', 'mant-hotends', 'mant-guias', 'mant-husillos', 'mant-correas', 'mant-sensores', 'mant-electronica', 'mant-estructura'] },
    { t: 'Diagnóstico', icon: 'pulse', caps: ['finales', 'resolucion'], extra: [['#/diagnostico', 'Diagnóstico interactivo']], h: '#/diagnostico' },
    { h: '#/comandos', t: 'Comandos G-code', icon: 'terminal', caps: ['gcode'] },
    { t: 'Firmware y archivos', icon: 'cpu', caps: ['archivos', 'firmware'] },
    { h: '#/herramientas-galeria', t: 'Herramientas y repuestos', icon: 'tool', caps: ['herramientas'] },
    { h: '#/descargas', t: 'Descargas de Modix', icon: 'download', count: function () { return (M.descargas || []).length; } },
    { h: '#/guias', t: 'Guías paso a paso', icon: 'graduation', count: function () { return M.guias.length; } },
    { h: '#/videos', t: 'Videos', icon: 'video', count: function () { return M.videos.length; } },
    { h: '#/calendario', t: 'Calendario de mantenimiento', icon: 'calendar' },
    { h: '#/bitacora', t: 'Bitácora', icon: 'clipboard' },
    { h: '#/marcadores', t: 'Marcadores', icon: 'bookmark', count: function () { return M.store.get('marcadores', []).length; } },
    { h: '#/asistente', t: 'Asistente', icon: 'sparkle' },
    { h: '#/fotos', t: 'Fotografías', icon: 'camera', count: function () { return (M.fotos || []).length; } },
    { h: '#/verificar', t: 'Datos por verificar', icon: 'flag', count: function () { return M.vers.length; } },
    { h: '#/referencias', t: 'Referencias', icon: 'link' }
  ];
  M.renderSidebar = function () {
    var sb = $('#sidebar'); if (!sb) return;
    var leidos = M.store.get('leidos', {}), marks = M.store.get('marcadores', []).map(function (b) { return b.h; });
    var abiertos = M.store.get('navAbiertos', {});
    var cur = location.hash || '#/';
    var curCap = (cur.match(/^#\/cap\/([\w-]+)/) || [])[1];
    var curSec = (cur.match(/^#\/cap\/[\w-]+\/([\w-]+)/) || [])[1];
    var isActive = function (h) { var base = cur.split('?')[0]; return base === h || (h !== '#/' && base.indexOf(h + '/') === 0); };
    var link = function (h, num, label, extra, cls) { return '<a class="side-link' + (isActive(h) ? ' active' : '') + (cls ? ' ' + cls : '') + '" href="' + h + '"' + (isActive(h) ? ' aria-current="page"' : '') + '>' + num + '<span>' + esc(label) + '</span>' + (extra || '') + '</a>'; };
    var capLink = function (id, sub) {
      var c = M.capById[id]; if (!c) return '';
      var dot = '<span class="dot ' + (marks.indexOf('#/cap/' + id) >= 0 ? 'mark' : leidos[id] ? 'read' : '') + '" title="' + (leidos[id] ? 'Leído' : '') + '"></span>';
      var secs = '';
      if (curCap === id) secs = '<ul class="side-sub">' + c.secs.map(function (s, i) { var h = '#/cap/' + id + '/' + s.id; return '<li>' + '<a class="side-link' + (curSec === s.id ? ' active' : '') + '" href="' + h + '"><span class="num">' + (i + 1) + '</span><span>' + esc(s.t) + '</span></a></li>'; }).join('') + '</ul>';
      var open = curCap === id;
      return '<li class="side-item' + (open ? ' open' : '') + '"><div class="side-row">' + link('#/cap/' + id, '<span class="num">' + c.n + '</span>', c.t, dot) + '</div>' + secs + '</li>';
    };
    var html = '<div class="side-filter">' + M.icon('search', 'sm') + '<input id="sideFilter" type="search" placeholder="Filtrar el menú" aria-label="Filtrar el menú"></div><ul class="side-list" role="list">';
    M.NAV.forEach(function (n, idx) {
      var key = 'n' + idx;
      var kids = (n.caps || []).filter(function (id) { return M.capById[id]; });
      var count = n.count ? n.count() : 0;
      var badge = count ? '<span class="cnt">' + count + '</span>' : '';
      if (n.cap && !kids.length) { // capítulo único
        var c = M.capById[n.cap];
        if (!c) { html += '<li class="side-item"><div class="side-row">' + link('#/cap/' + n.cap, '<span class="num">' + M.icon(n.icon, 'sm') + '</span>', n.t) + '</div></li>'; return; }
        var open1 = curCap === n.cap;
        html += '<li class="side-item' + (open1 ? ' open' : '') + '" data-k="' + key + '"><div class="side-row">' + link('#/cap/' + n.cap, '<span class="num">' + c.n + '</span>', n.t, '<span class="dot ' + (marks.indexOf('#/cap/' + n.cap) >= 0 ? 'mark' : leidos[n.cap] ? 'read' : '') + '"></span>') +
          '<button class="side-tog" data-tog="' + key + '" aria-expanded="' + open1 + '" aria-label="Mostrar secciones de ' + esc(n.t) + '">' + M.icon('chevD', 'sm') + '</button></div>' +
          '<ul class="side-sub">' + c.secs.map(function (s, i) { var h = '#/cap/' + c.id + '/' + s.id; return '<li><a class="side-link' + (open1 && curSec === s.id ? ' active' : '') + '" href="' + h + '"><span class="num">' + (i + 1) + '</span><span>' + esc(s.t) + '</span></a></li>'; }).join('') + '</ul></li>';
        return;
      }
      if (!kids.length && !n.extra) { html += '<li class="side-item"><div class="side-row">' + link(n.h, '<span class="num">' + M.icon(n.icon, 'sm') + '</span>', n.t, badge) + '</div></li>'; return; }
      var contains = kids.indexOf(curCap) >= 0 || (n.extra || []).some(function (e) { return isActive(e[0]); }) || (n.h && isActive(n.h));
      var open = key in abiertos ? abiertos[key] || contains : contains;
      var head = n.h ? link(n.h, '<span class="num">' + M.icon(n.icon, 'sm') + '</span>', n.t, badge)
        : '<a class="side-link" href="#/cap/' + kids[0] + '"><span class="num">' + M.icon(n.icon, 'sm') + '</span><span>' + esc(n.t) + '</span></a>';
      html += '<li class="side-item' + (open ? ' open' : '') + '" data-k="' + key + '"><div class="side-row">' + head +
        '<button class="side-tog" data-tog="' + key + '" aria-expanded="' + open + '" aria-label="Expandir ' + esc(n.t) + '">' + M.icon('chevD', 'sm') + '</button></div><ul class="side-sub">' +
        (n.extra || []).map(function (e) { return '<li>' + link(e[0], '<span class="num">' + M.icon('arrowR', 'sm') + '</span>', e[1]) + '</li>'; }).join('') +
        kids.map(function (id) { return capLink(id, true); }).join('') + '</ul></li>';
    });
    html += '</ul><div class="side-foot">Manual Modix BIG-Meter V4 · v' + M.version + '</div>';
    sb.innerHTML = html;
  };
  function bindSidebar() {
    var sb = $('#sidebar');
    sb.addEventListener('click', function (e) {
      var t = e.target.closest('[data-tog]');
      if (t) {
        var li = t.closest('.side-item'); li.classList.toggle('open');
        var ab = M.store.get('navAbiertos', {}); ab[t.dataset.tog] = li.classList.contains('open'); M.store.set('navAbiertos', ab);
        t.setAttribute('aria-expanded', li.classList.contains('open')); return;
      }
      if (e.target.closest('.side-link')) document.body.classList.remove('nav-open');
    });
    sb.addEventListener('input', function (e) {
      if (e.target.id !== 'sideFilter') return;
      var q = norm(e.target.value.trim());
      $$('.side-item', sb).forEach(function (li) {
        var own = norm(li.querySelector('.side-row').textContent).indexOf(q) >= 0;
        var subs = $$('.side-sub > li', li); var anySub = false;
        subs.forEach(function (s) { var m = !q || norm(s.textContent).indexOf(q) >= 0; s.style.display = m ? '' : 'none'; anySub = anySub || (q && m); });
        li.style.display = !q || own || anySub ? '' : 'none';
        if (q && anySub) li.classList.add('open');
      });
    });
  }

  /* ---------- Sinónimos técnicos (español / inglés) compartidos por buscador y asistente ---------- */
  M.SINONIMOS = [
    ['husillo', 'husillos', 'sinfin', 'sinfines', 'tornillo de bolas', 'ball screw', 'ballscrew', 'leadscrew', 'lead screw', 'tornillo', 'sfu1204', 'eje z'],
    ['guia lineal', 'guias lineales', 'riel', 'rieles', 'rail', 'rails', 'linear rail', 'carril', 'hiwin', 'mgw9h', 'patin', 'carro'],
    ['boquilla', 'boquillas', 'nozzle', 'nozzles', 'punta', 'tobera'],
    ['extrusor', 'extrusores', 'extruder', 'bondtech', 'engranaje', 'engranajes', 'alimentador'],
    ['hotend', 'hot end', 'fusor', 'bloque calefactor', 'heater block', 'heatbreak', 'disipador', 'griffin', 'cabezal', 'printhead'],
    ['cama', 'bed', 'plataforma', 'superficie', 'pei', 'mic6', 'placa de impresion', 'build plate'],
    ['nivelacion', 'nivelar', 'leveling', 'levelling', 'bed leveling', 'compensacion', 'malla', 'mesh', 'heightmap', 'mapa de alturas', 'g29', 'desnivelada', 'desnivel'],
    ['inclinacion', 'tilt', 'bed tilt', 'g32', 'alineacion de z', 'motores z'],
    ['final de carrera', 'finales de carrera', 'fin de carrera', 'endstop', 'endstops', 'limit switch', 'sensor final de carrera', 'optico', 'm119', 'homing'],
    ['sensor de filamento', 'detector de atasco', 'clog', 'clog detector', 'runout', 'filament sensor', 'filament monitor', 'encoder', 'm591'],
    ['detector de choque', 'crash', 'crash detector', 'colision', 'choque', 'inductivo'],
    ['bltouch', 'bl touch', 'sonda', 'probe', 'palpador', 'sensor de nivelacion', 'm280', 'g31'],
    ['herramienta idex', 'idex tool', 'calibration tool', 'herramienta de calibracion', 'auto dual', 'dual auto', 'idex auto', 'puck', 'zc0', 'zc1', 'e2_stop', 'e2 stop'],
    ['idex', 'dual', 'doble cabezal', 'dos cabezales', 'dos boquillas', 't0', 't1', 'cabezal secundario', 'cabezal principal', 'eje u'],
    ['z offset', 'zoffset', 'offset z', 'altura de boquilla', 'primera capa', 'g10', 'babystepping', 'mas alta', 'mas baja', 'altura'],
    ['boquilla secundaria mas alta', 'boquilla mas alta', 'boquilla mas baja', 'una boquilla imprime mas alta', 'imprime mas alta', 'imprime mas baja', 'diferencia de altura entre boquillas', 'altura entre cabezales', 'boquilla secundaria mas baja'],
    ['wifi', 'wi-fi', 'red', 'wireless', 'conexion', 'conectar', 'internet', 'network', 'm552', 'm587', 'm588', 'm589', 'ip', 'direccion ip', 'ssid'],
    ['pantalla', 'touchscreen', 'paneldue', 'display', 'lcd', 'tactil', 'pantalla tactil'],
    ['dwc', 'duet web control', 'interfaz web', 'navegador', 'web control', 'panel web'],
    ['duet', 'controlador', 'placa', 'duet 2', 'duex', 'duex 5', 'electronica', 'board', 'tarjeta'],
    ['calibracion', 'calibrar', 'calibration', 'calibrate', 'ajuste'],
    ['lubricacion', 'lubricar', 'lubricante', 'aceite', 'oil', 'grasa', 'grease', 'engrasar', 'vactra', 'mobil'],
    ['limpieza', 'limpiar', 'clean', 'cleaning', 'limpio', 'suciedad', 'polvo'],
    ['correa', 'correas', 'belt', 'belts', 'gt2', 'banda', 'tension'],
    ['polea', 'poleas', 'pulley', 'prisionero', 'grub screw', 'set screw'],
    ['motor', 'motores', 'stepper', 'paso a paso', 'nema', 'driver', 'tmc2660'],
    ['deshabilitar motores', 'desactivar motores', 'apagar motores', 'disable motors', 'motors off', 'm18', 'm84', 'm17', 'activar motores', 'habilitar motores'],
    ['paro de emergencia', 'parada de emergencia', 'emergencia', 'emergency stop', 'e-stop', 'estop', 'm112', 'boton rojo', 'hongo', 'stop'],
    ['pausa', 'pause', 'pausar', 'm25', 'm226', 'reanudar', 'resume', 'm24'],
    ['no sale filamento', 'no extruye', 'subextrusion', 'under extrusion', 'underextrusion', 'atasco', 'atascado', 'obstruccion', 'tapada', 'clogged', 'no sale'],
    ['warping', 'deformacion', 'se levanta', 'despegue', 'curling', 'esquinas levantadas'],
    ['stringing', 'hilos', 'telarana', 'pelos', 'oozing', 'goteo'],
    ['homing', 'home', 'referencia', 'g28', 'origen', 'hacer home'],
    ['firmware', 'rrf', 'reprapfirmware', 'version', 'actualizar', 'actualizacion', 'update', 'm115', 'm997'],
    ['laminador', 'slicer', 'cura', 'prusaslicer', 'simplify3d', 'orca', 'orcaslicer', 'rebanador', 'laminar', 'slicing'],
    ['filamento', 'material', 'materiales', 'filament', 'pla', 'petg', 'abs', 'asa', 'tpu', 'nylon', 'policarbonato'],
    ['humedad', 'humedo', 'secar', 'secado', 'dryer', 'secador', 'moisture', 'burbujas'],
    ['temperatura', 'temp', 'calor', 'calentar', 'calentador', 'heater', 'termistor', 'pt1000', 'pid', 'm303', 'no calienta'],
    ['halted', 'detenido', 'detenida', 'error', 'fallo', 'falla', 'm999', 'reinicio', 'reset', 'reiniciar'],
    ['macro', 'macros', 'm98', 'archivo', 'config.g', 'sys', 'respaldo', 'backup', 'copia de seguridad'],
    ['primera impresion', 'imprimir', 'print', 'impresion de prueba', 'test print'],
    ['ventilador', 'ventiladores', 'fan', 'fans', 'enfriamiento', 'cooling'],
    ['cadena portacables', 'portacables', 'drag chain', 'cable chain', 'igus', 'cables', 'cableado'],
    ['vibracion', 'vibraciones', 'ruido', 'ruidos', 'ghosting', 'ringing', 'zumbido'],
    ['desplazamiento de capas', 'layer shift', 'capas desplazadas', 'capas corridas', 'saltos de capa'],
    ['estacionamiento', 'parking', 'estacionar', 'aparcar', 'park', 'no se estaciona']
  ];
  var SIN = {};
  M.SINONIMOS.forEach(function (g, gi) { g.forEach(function (w) { (SIN[norm(w)] = SIN[norm(w)] || []).push(gi); }); });
  /** Devuelve las variantes de una frase (sinónimos del mismo grupo). */
  M.variantes = function (q) {
    var n = norm(q).trim(), out = [n];
    Object.keys(SIN).forEach(function (w) {
      if (w.length < 3) return;
      if ((' ' + n + ' ').indexOf(' ' + w + ' ') >= 0) SIN[w].forEach(function (gi) { M.SINONIMOS[gi].forEach(function (x) { var nx = norm(x); if (out.indexOf(nx) < 0) out.push(nx); }); });
    });
    return out;
  };

  /* ---------- Índice global de búsqueda ---------- */
  var INDEX = null;
  function add(I, o) { o.nt = norm(o.t); o.nk = norm(o.k || ''); I.push(o); }
  function buildIndex() {
    var I = [];
    M.caps.forEach(function (c) {
      add(I, { g: 'Capítulos', icon: c.icon || 'book', t: c.n + '. ' + c.t, s: c.resumen, h: '#/cap/' + c.id, k: c.t + ' ' + c.resumen, w: 3 });
      c.secs.forEach(function (s, i) {
        var txt = (s.b || []).map(M.textoBloque).join(' ');
        add(I, { g: 'Secciones', icon: 'file', t: c.n + '.' + (i + 1) + ' ' + s.t, s: 'Cap. ' + c.n + ' · ' + c.t, h: '#/cap/' + c.id + '/' + s.id, k: s.t + ' ' + txt, body: txt, w: 2 });
        (s.b || []).forEach(function (b) {
          if (b[0] === 'pasos') add(I, { g: 'Procedimientos', icon: 'list', t: s.t, s: 'Cap. ' + c.n + ' · ' + (b[1] || []).length + ' pasos', h: '#/cap/' + c.id + '/' + s.id, k: M.textoBloque(b), body: M.textoBloque(b), w: 2 });
          if (b[0] === 'av' && (b[1] === 'peligro' || b[1] === 'advertencia')) add(I, { g: 'Advertencias', icon: 'alert', t: (b[3] || M.AVISOS[b[1]][0]) + ' · ' + s.t, s: M.plain(b[2]).slice(0, 140), h: '#/cap/' + c.id + '/' + s.id, k: M.plain(b[2]), w: 1 });
        });
      });
    });
    M.guias.forEach(function (g) { add(I, { g: 'Guías paso a paso', icon: 'graduation', t: g.t, s: (g.pasos || []).length + ' pasos · ' + (g.aut === 'TECNICO' ? 'técnico autorizado' : 'operador'), h: '#/guia/' + g.id, k: g.t + ' ' + (g.obj || '') + ' ' + (g.pasos || []).map(function (p) { return p.t + ' ' + M.plain(p.d || ''); }).join(' '), w: 3 }); });
    M.diags.forEach(function (d) { add(I, { g: 'Problemas y diagnóstico', icon: 'pulse', t: d.t, s: d.cat, h: '#/diagnostico/' + d.id, k: d.t + ' ' + (d.sint || []).join(' ') + ' ' + Object.keys(d.nodos || {}).map(function (k) { var n = d.nodos[k]; return (n.q || '') + ' ' + M.plain(n.t || ''); }).join(' '), w: 3 }); });
    M.gcodes.forEach(function (g) { add(I, { g: 'Comandos', icon: 'terminal', t: g.c + ' · ' + g.n, s: g.cat + ' · riesgo ' + g.riesgo, h: '#/comandos/' + g.c, k: g.c + ' ' + g.n + ' ' + M.plain(g.fn || '') + ' ' + (g.v4 || ''), w: 3 }); });
    M.comps.forEach(function (c) { add(I, { g: 'Componentes', icon: 'target', t: c.n, s: c.en || '', h: '#/componentes?c=' + c.id, k: c.n + ' ' + (c.en || '') + ' ' + M.plain(c.fn || '') + ' ' + M.plain(c.ubic || ''), w: 2 }); });
    M.mants.forEach(function (a) { add(I, { g: 'Mantenimiento', icon: 'wrench', t: a.n, s: (a.comp || '') + ' · ' + (a.fuenteTxt || ''), h: '#/calendario?a=' + a.id, k: a.n + ' ' + (a.comp || '') + ' ' + (a.obs || ''), w: 2 }); });
    M.videos.forEach(function (v) { add(I, { g: 'Videos', icon: 'video', t: v.t, s: (v.canal || '') + ' · ' + (v.dur || ''), h: '#/videos?v=' + v.id, k: v.t + ' ' + (v.orig || '') + ' ' + (v.cat || '') + ' ' + (v.desc || ''), w: 1 }); });
    M.materiales.forEach(function (m) { add(I, { g: 'Materiales', icon: 'spool', t: m.n, s: m.fam || '', h: '#/materiales?m=' + m.id, k: m.n + ' ' + (m.fam || '') + ' ' + (m.apps || '') + ' ' + (m.prob || ''), w: 2 }); });
    M.defectos.forEach(function (d) { add(I, { g: 'Defectos de impresión', icon: 'grid', t: d.t, s: d.en || '', h: '#/defectos?d=' + d.id, k: d.t + ' ' + (d.en || '') + ' ' + M.plain(d.desc || '') + ' ' + M.plain(d.sint || ''), w: 2 }); });
    (M.descargas || []).forEach(function (d) { add(I, { g: 'Descargas de Modix', icon: 'download', t: d.n, s: d.g, h: '#/descargas?m=' + d.id, k: d.n + ' ' + d.d + ' macro descargar' }); });
    M.herramientas.forEach(function (h) { add(I, { g: 'Herramientas y repuestos', icon: 'tool', t: h.n, s: h.cat, h: '#/herramientas-galeria?h=' + h.id, k: h.n + ' ' + M.plain(h.uso || ''), w: 1 }); });
    M.checklists.forEach(function (c) { add(I, { g: 'Listas de verificación', icon: 'checkSq', t: c.t, s: (c.items || []).length + ' puntos', h: '#/checklists?l=' + c.id, k: c.t + ' ' + (c.items || []).join(' '), w: 1 }); });
    (M.fotos || []).forEach(function (p) { add(I, { g: 'Fotografías', icon: 'camera', t: p.c + ' · ' + p.t, s: (p.caps || []).join(', '), photo: p.k, k: p.c + ' ' + p.t + ' ' + p.k, w: 0 }); });
    M.vers.forEach(function (v) { add(I, { g: 'Datos por verificar', icon: 'flag', t: v.dato, s: v.cat, h: '#/verificar?v=' + v.id, k: v.dato + ' ' + (v.doc || '') + ' ' + (v.como || ''), w: 1 }); });
    return I;
  }
  M.searchIndex = function () { return (INDEX = INDEX || buildIndex()); };
  /** Búsqueda con tolerancia a acentos, mayúsculas y sinónimos. Cada término debe aparecer (o un sinónimo suyo). */
  M.search = function (q, perGroup) {
    INDEX = INDEX || buildIndex();
    var nq = norm(q).trim(); if (!nq) return [];
    var toks = nq.split(/\s+/).filter(function (t) { return t.length > 1 || /\d/.test(t); });
    if (!toks.length) return [];
    var vars = M.variantes(nq).filter(function (v) { return v !== nq && v.length > 2; });
    var out = [];
    INDEX.forEach(function (x) {
      var sc = 0, ok = true;
      if (x.nt.indexOf(nq) >= 0) sc += 25; else if (x.nk.indexOf(nq) >= 0) sc += 10;
      toks.forEach(function (t) {
        var tv = M.variantes(t);
        if (x.nt.indexOf(t) >= 0) sc += new RegExp('(^|[^a-z0-9])' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).test(x.nt) ? 7 : 4;
        else if (x.nk.indexOf(t) >= 0) sc += 1.5;
        else if (tv.some(function (v) { return v !== t && v.length > 2 && (x.nt.indexOf(v) >= 0 || x.nk.indexOf(v) >= 0); })) sc += 1;
        else ok = false;
      });
      if (!ok) { // la frase completa puede coincidir por sinónimo (p. ej. «sinfines» → husillos)
        var hit = vars.some(function (v) { return x.nt.indexOf(v) >= 0; }) ? 5 : vars.some(function (v) { return x.nk.indexOf(v) >= 0; }) ? 1 : 0;
        if (!hit) return; sc = hit;
      }
      out.push(Object.assign({ sc: sc + (x.w || 0) }, x));
    });
    out.sort(function (a, b) { return b.sc - a.sc; });
    var per = {}; return out.filter(function (x) { per[x.g] = (per[x.g] || 0) + 1; return per[x.g] <= (perGroup || 6); });
  };
  /** Resalta los términos buscados en un texto. */
  M.highlight = function (text, q) {
    var toks = norm(q).split(/\s+/).filter(function (t) { return t.length > 1; }); if (!toks.length) return esc(text);
    var n = norm(text), marks = [];
    toks.concat(M.variantes(q).filter(function (v) { return v.length > 3; })).forEach(function (t) { var i = n.indexOf(t); if (i >= 0) marks.push([i, i + t.length]); });
    if (!marks.length) return esc(text);
    marks.sort(function (a, b) { return a[0] - b[0]; });
    var r = '', last = 0;
    marks.forEach(function (m) { if (m[0] < last) return; r += esc(text.slice(last, m[0])) + '<mark>' + esc(text.slice(m[0], m[1])) + '</mark>'; last = m[1]; });
    return r + esc(text.slice(last));
  };
  /** Fragmento de texto alrededor de la primera coincidencia. */
  M.snippet = function (body, q, len) {
    len = len || 150; if (!body) return '';
    var n = norm(body), toks = norm(q).split(/\s+/).filter(function (t) { return t.length > 2; }).concat(M.variantes(q).filter(function (v) { return v.length > 3; }));
    var pos = -1; toks.some(function (t) { pos = n.indexOf(t); return pos >= 0; });
    if (pos < 0) return body.slice(0, len) + (body.length > len ? '…' : '');
    var a = Math.max(0, pos - 50), s = body.slice(a, a + len);
    return (a > 0 ? '…' : '') + s + (a + len < body.length ? '…' : '');
  };
  M.SUGERENCIAS = ['No sale filamento', 'BLTouch', 'IDEX Auto Dual', 'ZC0', 'Bed leveling', 'Sensor final de carrera', 'La cama está desnivelada', 'M112', 'M18', 'M552', 'Cómo limpiar los sinfines', 'La impresora no conecta al WiFi', 'Una boquilla imprime más alta que la otra'];
  M.openSearch = function (initial) {
    var m = M.modal({ raw: true, title: 'Buscar en el manual',
      body: '<div class="cmdk"><div class="cmdk-in">' + M.icon('search') + '<input type="search" placeholder="Buscar procedimientos, problemas, comandos, componentes…" aria-label="Buscar en el manual" autocomplete="off" role="combobox" aria-expanded="true" aria-controls="cmdkRes"><button class="icon-btn" data-close aria-label="Cerrar">' + M.icon('x') + '</button></div>' +
        '<div class="cmdk-results" id="cmdkRes" role="listbox"></div><div class="cmdk-foot"><span><kbd>↑</kbd> <kbd>↓</kbd> navegar</span><span><kbd>Enter</kbd> abrir</span><span><kbd>Esc</kbd> cerrar</span><span>Busca en español o inglés, con o sin acentos</span></div></div>' });
    var input = $('input', m.el), box = $('.cmdk-results', m.el), sel = 0, items = [];
    function draw() {
      var q = input.value.trim();
      if (!q) {
        var hist = M.store.get('historial', []).slice(0, 4);
        box.innerHTML = (hist.length ? '<div class="cmdk-group">Visitado recientemente</div>' + hist.map(function (h) { return '<a class="cmdk-item" href="' + esc(h.h) + '"><span class="ci">' + M.icon('history', 'sm') + '</span><span class="ct"><b>' + esc(h.t) + '</b></span></a>'; }).join('') : '') +
          '<div class="cmdk-group">Ejemplos de búsqueda</div>' + M.SUGERENCIAS.map(function (s) { return '<a class="cmdk-item" data-sug="' + esc(s) + '"><span class="ci">' + M.icon('search', 'sm') + '</span><span class="ct"><b>' + esc(s) + '</b></span></a>'; }).join('');
        items = $$('.cmdk-item', box); sel = 0; mark(); return;
      }
      var res = M.search(q, 5);
      var ask = '<a class="cmdk-item ask" href="#/asistente?q=' + encodeURIComponent(q) + '"><span class="ci">' + M.icon('sparkle', 'sm') + '</span><span class="ct"><b>Preguntar al asistente: «' + esc(q) + '»</b><small>Respuesta con procedimientos, advertencias, imágenes y videos del manual</small></span></a>';
      if (!res.length) { box.innerHTML = ask + '<div class="empty-state">' + M.icon('search') + '<p>Sin coincidencias para «' + esc(q) + '». Pruebe otra palabra o consulte al asistente.</p></div>'; items = $$('.cmdk-item', box); sel = 0; mark(); return; }
      var g = '', html = ask, counts = {};
      res.forEach(function (r) { counts[r.g] = (counts[r.g] || 0) + 1; });
      res.forEach(function (r) {
        if (r.g !== g) { g = r.g; html += '<div class="cmdk-group"><span>' + esc(g) + '</span><span>' + counts[g] + '</span></div>'; }
        var sub = r.body ? M.snippet(r.body, q) : (r.s || '');
        html += '<a class="cmdk-item" role="option" ' + (r.photo ? 'data-photo-open="' + esc(r.photo) + '"' : 'href="' + esc(r.h) + '"') + '><span class="ci">' + M.icon(r.icon || 'file', 'sm') + '</span><span class="ct"><b>' + M.highlight(r.t, q) + '</b><small>' + M.highlight(sub, q) + '</small></span></a>';
      });
      box.innerHTML = html; items = $$('.cmdk-item', box); sel = items.length > 1 ? 1 : 0; mark();
    }
    function mark() { items.forEach(function (it, i) { it.classList.toggle('sel', i === sel); it.setAttribute('aria-selected', i === sel); }); var it = items[sel]; if (it) it.scrollIntoView({ block: 'nearest' }); }
    function go(it) {
      if (!it) return;
      if (it.dataset.sug) { input.value = it.dataset.sug; draw(); input.focus(); return; }
      m.close();
      if (it.dataset.photoOpen) M.fichaFoto(it.dataset.photoOpen); else location.hash = it.getAttribute('href');
    }
    var tmr; input.addEventListener('input', function () { clearTimeout(tmr); tmr = setTimeout(draw, 60); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, items.length - 1); mark(); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); mark(); e.preventDefault(); }
      else if (e.key === 'Enter') { go(items[sel]); e.preventDefault(); }
    });
    box.addEventListener('click', function (e) { var it = e.target.closest('.cmdk-item'); if (it) { e.preventDefault(); go(it); } });
    input.value = initial || ''; draw();
  };

  /* ---------- Enrutador por hash ---------- */
  M.routes = [];
  M.route = function (re, fn) { M.routes.push([re, fn]); };
  M.params = function () { var q = location.hash.split('?')[1] || '', o = {}; q.split('&').forEach(function (kv) { var p = kv.split('='); if (p[0]) o[decodeURIComponent(p[0])] = decodeURIComponent((p[1] || '').replace(/\+/g, ' ')); }); return o; };
  M.setHash = function (h) { try { history.replaceState(null, '', location.href.split('#')[0] + h); } catch (e) { /* sin historial */ } };
  M.crumbs = function (arr) {
    return '<nav class="crumbs" aria-label="Ruta de navegación"><a href="#/">' + M.icon('home', 'sm') + ' Inicio</a>' + arr.map(function (x) { return M.icon('chevR', 'sm') + (x[1] ? '<a href="' + x[1] + '">' + esc(x[0]) + '</a>' : '<span aria-current="page">' + esc(x[0]) + '</span>'); }).join('') + '</nav>';
  };
  M.bmBtn = function (h, t) { var on = M.isBookmarked(h); return '<button class="btn sm" data-bm="' + esc(h) + '" data-bmt="' + esc(t) + '" aria-pressed="' + on + '">' + M.icon(on ? 'bookmarkFill' : 'bookmark', 'sm') + (on ? ' Marcado' : ' Marcar') + '</button>'; };
  function render() {
    M.stopSpeak();
    var full = location.hash || '#/';
    var path = (full.slice(1) || '/').split('?')[0];
    var old = $('#main'), main = old.cloneNode(false); old.replaceWith(main); // descarta listeners de la vista anterior
    var found = false;
    for (var i = 0; i < M.routes.length; i++) {
      var m = path.match(M.routes[i][0]);
      if (m) {
        found = true;
        try { M.routes[i][1](main, m); } catch (err) { if (window.console) console.error(err); main.innerHTML = '<div class="page"><div class="callout peligro"><div class="ico">' + M.icon('alert', 'sm') + '</div><div><b class="sig">ERROR</b><p>No se pudo mostrar esta sección: ' + esc(err.message) + '</p></div></div></div>'; }
        break;
      }
    }
    if (!found) main.innerHTML = '<div class="page"><div class="empty-state">' + M.icon('help', 'xl') + '<h2>Página no encontrada</h2><p>La dirección «' + esc(full) + '» no existe en este manual.</p><p><a class="btn primary" href="#/">Volver al inicio</a></p></div></div>';
    main.insertAdjacentHTML('beforeend', '<footer class="footer"><span>Manual interactivo Modix BIG-Meter V4 · División de Ingeniería · v' + M.version + '</span></footer>');
    M.renderSidebar();
    var sec = path.match(/^\/cap\/[\w-]+\/([\w-]+)$/);
    if (sec) { var el = document.getElementById('s-' + sec[1]); if (el) setTimeout(function () { el.scrollIntoView({ block: 'start' }); }, 40); }
    else window.scrollTo(0, 0);
    $('#readProgress').style.width = '0';
    var h1 = main.querySelector('h1');
    var titulo = h1 ? h1.textContent.trim() : M.hrefTitle(full);
    document.title = titulo + ' · Manual Modix BIG-Meter V4';
    if (h1) h1.setAttribute('tabindex', '-1');
    registrarHistorial(full.split('?')[0] === '#/videos' || full.split('?')[0] === '#/asistente' ? full.split('?')[0] : full, M.hrefTitle(full.split('?')[0]) !== full.split('?')[0] ? M.hrefTitle(full.split('?')[0]) : titulo);
    if (M.afterRender) M.afterRender(main, path);
  }
  M.render = render;

  /* ---------- Arranque ---------- */
  function init() {
    applyTheme();
    bindSidebar();
    $('#themeBtn').addEventListener('click', M.cycleTheme);
    $('#searchBtn').addEventListener('click', function () { M.openSearch(); });
    $('#menuBtn').addEventListener('click', function () { var o = document.body.classList.toggle('nav-open'); $('#menuBtn').setAttribute('aria-expanded', o); });
    $('#scrim').addEventListener('click', function () { document.body.classList.remove('nav-open'); });
    document.addEventListener('keydown', function (e) {
      var typing = /INPUT|TEXTAREA|SELECT/.test(e.target.tagName || '') || e.target.isContentEditable;
      if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K')) { e.preventDefault(); if (!$('.cmdk')) M.openSearch(); }
      else if (e.key === '/' && !typing && !$('.modal-backdrop')) { e.preventDefault(); M.openSearch(); }
      else if (e.key === 'Escape' && document.body.classList.contains('nav-open')) document.body.classList.remove('nav-open');
    });
    document.addEventListener('click', function (e) {
      var t;
      if ((t = e.target.closest('[data-photo]'))) { e.preventDefault(); M.fichaFoto(t.dataset.photo); return; }
      if ((t = e.target.closest('[data-copy]'))) { e.preventDefault(); M.copy(t.dataset.copy, t); return; }
      if ((t = e.target.closest('[data-bm]'))) { e.preventDefault(); var on = M.toggleBookmark(t.dataset.bm, t.dataset.bmt); t.setAttribute('aria-pressed', on); t.innerHTML = M.icon(on ? 'bookmarkFill' : 'bookmark', 'sm') + (t.classList.contains('icon-btn') ? '' : on ? ' Marcado' : ' Marcar'); return; }
      if ((t = e.target.closest('[data-qr]'))) { e.preventDefault(); M.qrModal(t.dataset.qr, t.dataset.qrt, t.dataset.qrs); return; }
      if ((t = e.target.closest('[data-print]'))) { e.preventDefault(); window.print(); return; }
      if ((t = e.target.closest('[data-speak-sel]'))) { e.preventDefault(); var src = document.querySelector(t.dataset.speakSel); if (src) M.speak(src.innerText, t); return; }
      var img = e.target.closest('img[data-k]');
      if (img && !img.closest('a, button, .no-zoom, .lightbox')) {
        var scope = img.closest('[data-gallery]') || img.closest('.sec') || img.closest('.figs') || img.parentElement;
        var keys = []; $$('img[data-k]', scope).forEach(function (x) { if (keys.indexOf(x.dataset.k) < 0) keys.push(x.dataset.k); });
        M.lightbox(keys, keys.indexOf(img.dataset.k));
      }
    });
    window.addEventListener('scroll', function () {
      var h = document.documentElement, max = h.scrollHeight - h.clientHeight;
      var p = max > 0 ? Math.min(1, h.scrollTop / max) : 0; $('#readProgress').style.width = (p * 100) + '%';
      var m = location.hash.match(/^#\/cap\/([\w-]+)/); if (m && (p > 0.92 || max < 40)) M.markRead(m[1]);
    }, { passive: true });
    window.addEventListener('hashchange', render);
    if (window.matchMedia) { var mq = window.matchMedia('(prefers-color-scheme: dark)'); if (mq.addEventListener) mq.addEventListener('change', applyTheme); }
    render();
  }
  document.addEventListener('DOMContentLoaded', init);
})();
