/* =====================================================================
   Manual interactivo Modix BIG-Meter V4 — asistente local.
   Responde ÚNICAMENTE con el contenido de este manual. No usa servicios
   externos, inteligencia artificial en línea ni claves de API. Si la
   información no está en el manual, lo dice claramente.
   ===================================================================== */
(function () {
  'use strict';
  var M = window.MDX, esc = M.esc, I = M.icon, norm = M.norm;
  var STOP = {};
  ('a al algo alguien algun alguna alguno ante como con cual cuales cuando cuanto cuanta cuantos cuantas de del debo debe deben deberia donde el ella ellos en entre era es esa ese eso esta estan este esto estos fue ha hace hacer hacerlo hago han hay he la las le les lo los me mas mi mis muy necesito nos o os otra otro para pero poder por porque pregunta puedo puede pueden que quien quiero saber se sea segun ser si sin sobre son su sus tal te tengo tiene tienen todo tu un una uno unos unas usar uso y ya yo explica explicame explicar aparece aparecer pasa ocurre significa sirve correctamente bien forma manera hace hago usan usa dime decir ayuda ayudame manual impresora maquina modix bigmeter big meter v4 favor gracias hola buenas ' +
    'the is are how what which when where why do does i to of and an in on my for with can should').split(' ').forEach(function (w) { STOP[w] = 1; });
  var FAQ = ['¿Cómo cargo filamento en T1?', '¿Qué hago si no sale filamento?', '¿Cada cuánto se lubrican los husillos?', '¿Qué es ZC0 y ZC1?', '¿Cómo se calibra el BLTouch?', '¿Para qué sirve M119?', '¿Cómo se usa la herramienta IDEX Auto Dual?', '¿Qué hago si aparece «Halted»?', '¿Cómo apago la impresora correctamente?', '¿Qué diferencia hay entre Bed Tilt y Bed Leveling?', '¿Cómo reviso la tensión de las correas?', '¿Qué lubricante usan las guías lineales?', 'La cama no calienta', 'Una boquilla imprime más alta que la otra'];
  var conv = []; // conversación de la sesión (solo en memoria; no se guarda)
  var DF = null, N = 0;

  function tokens(q) { return norm(q).replace(/[^a-z0-9.\s-]/g, ' ').split(/\s+/).filter(function (t) { return t && !STOP[t] && (t.length > 2 || /\d/.test(t)); }); }
  function idf(t) {
    var I0 = M.searchIndex(); if (!DF) { DF = {}; N = I0.length; }
    if (DF[t] == null) { var n = 0; I0.forEach(function (x) { if (x.nt.indexOf(t) >= 0 || x.nk.indexOf(t) >= 0) n++; }); DF[t] = n; }
    return Math.log(1 + N / (1 + DF[t]));
  }
  /** Puntuación tipo «O» ponderada: tolera preguntas en lenguaje natural. */
  function pref(h, st) { var i = h.indexOf(st); while (i >= 0) { if (i === 0 || !/[a-z0-9]/.test(h.charAt(i - 1))) return true; i = h.indexOf(st, i + 1); } return false; }
  function rank(q) {
    var toks = tokens(q); if (!toks.length) return [];
    var frases = M.variantes(toks.join(' ')).concat(M.variantes(norm(q).replace(/[^a-z0-9.\s-]/g, ' ').replace(/\s+/g, ' ').trim())).filter(function (v, i, a) { return a.indexOf(v) === i && (v.indexOf(' ') > 0 || v.length > 4); });
    var tv = toks.map(function (t) { return { t: t, w: idf(t), st: t.length >= 5 && !/\d/.test(t) ? t.slice(0, Math.max(4, t.length - 2)) : null, v: M.variantes(t).filter(function (v) { return v !== t && v.length > 2; }) }; });
    var tot = tv.reduce(function (a, b) { return a + b.w; }, 0) || 1, out = [];
    M.searchIndex().forEach(function (x) {
      var sc = 0, cub = 0, enTit = 0;
      tv.forEach(function (o) {
        if (x.nt.indexOf(o.t) >= 0) { sc += 6 * o.w; cub += o.w; enTit++; }
        else if (x.nk.indexOf(o.t) >= 0) { sc += 2 * o.w; cub += o.w; }
        else if (o.v.some(function (v) { return x.nt.indexOf(v) >= 0; })) { sc += 3 * o.w; cub += o.w * .8; }
        else if (o.v.some(function (v) { return x.nk.indexOf(v) >= 0; })) { sc += 1 * o.w; cub += o.w * .6; }
        else if (o.st && pref(x.nt, o.st)) { sc += 4 * o.w; cub += o.w * .9; enTit++; }
        else if (o.st && pref(x.nk, o.st)) { sc += 1.5 * o.w; cub += o.w * .8; }
      });
      frases.forEach(function (f) { if (f.indexOf(' ') > 0) { if (x.nt.indexOf(f) >= 0) sc += 10; else if (x.nk.indexOf(f) >= 0) sc += 3; } });
      if (!sc) return;
      var c = cub / tot, ft = enTit / tv.length; sc = sc * (0.35 + c * c) + (x.w || 0) + (ft >= 0.66 ? 8 * ft : 0);
      out.push(Object.assign({ sc: sc, cub: c }, x));
    });
    return out.sort(function (a, b) { return b.sc - a.sc; });
  }
  function capSec(h) { var m = /^#\/cap\/([\w-]+)\/([\w-]+)/.exec(h || ''); if (!m) return null; var c = M.capById[m[1]]; if (!c) return null; var s = c.secs.find(function (x) { return x.id === m[2]; }); return s ? { c: c, s: s } : null; }
  /** Oraciones más pertinentes de una sección, en el orden en que aparecen. */
  function oraciones(sec, q, n) {
    var toks = tokens(q), vs = M.variantes(toks.join(' ')).filter(function (v) { return v.length > 3; }), L = [];
    (sec.b || []).forEach(function (b) {
      if (['p', 'ul', 'ol', 'dl', 'pasos', 'tabla', 'check'].indexOf(b[0]) < 0) return;
      var parts = b[0] === 'pasos' ? (b[1] || []).map(function (p, i) { return 'Paso ' + (i + 1) + ': ' + M.plain(p.t) + (p.d ? '. ' + M.plain(p.d) : ''); }) : b[0] === 'ul' || b[0] === 'ol' ? (b[1] || []).map(M.plain) : M.textoBloque(b).split(/(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡0-9])/);
      parts.forEach(function (t) { t = (t || '').trim(); if (t.length < 12) return; var nt = norm(t), sc = 0; toks.forEach(function (k) { if (nt.indexOf(k) >= 0) sc += idf(k); }); vs.forEach(function (v) { if (nt.indexOf(v) >= 0) sc += .6; }); L.push({ t: t, sc: sc, i: L.length }); });
    });
    var best = L.filter(function (x) { return x.sc > 0; }).sort(function (a, b) { return b.sc - a.sc; }).slice(0, n || 4);
    if (!best.length) best = L.slice(0, 2);
    return best.sort(function (a, b) { return a.i - b.i; }).map(function (x) { return x.t.length > 420 ? x.t.slice(0, 417) + '…' : x.t; });
  }
  function avisos(sec) { return (sec.b || []).filter(function (b) { return b[0] === 'av' && (b[1] === 'peligro' || b[1] === 'advertencia' || b[1] === 'precaucion'); }).slice(0, 2); }
  function imagenes(sec) {
    var ks = [];
    (sec.b || []).forEach(function (b) { if (b[0] === 'fig' && b[1]) ks.push(b[1]); if (b[0] === 'figs') (b[1] || []).forEach(function (x) { ks.push(x[0]); }); if (b[0] === 'pasos') (b[1] || []).forEach(function (p) { if (p.img) ks.push(p.img); }); });
    return ks.filter(function (k) { return M.foto(k); }).slice(0, 4);
  }

  function responder(q) {
    var res = { q: q, html: '', txt: '' }, parts = [], speak = [];
    var code = (q.match(/\b([gmt]\d{1,3}(?:\.\d+)?)\b/i) || [])[1];
    var g = code && M.gcodeById[code.toUpperCase()];
    if (g) {
      parts.push('<div class="hit"><span class="crumb">Biblioteca de comandos · ' + esc(g.cat) + '</span><a class="t" href="#/comandos/' + esc(g.c) + '"><code>' + esc(g.c) + '</code> · ' + esc(g.n) + '</a><p>' + M.md(g.fn || '') + '</p>' + (g.v4 ? '<p class="small">' + M.md(g.v4) + '</p>' : '') + '<p class="small"><span class="risk-lbl ' + esc(g.riesgo) + '">Riesgo ' + esc(g.riesgo) + '</span> ' + (g.aut === 'TECNICO' ? '<span class="aut-chip TECNICO">Técnico autorizado</span>' : '') + '</p>' + (g.av ? M.callout('advertencia', g.av) : '') + '</div>');
      speak.push(g.c + ': ' + g.n + '. ' + M.plain(g.fn || ''));
    } else if (code && /^[gm]/i.test(code)) {
      parts.push('<div class="hit"><p>El comando <code>' + esc(code.toUpperCase()) + '</code> no tiene ficha en la biblioteca de este manual. Consulte la <a href="#/comandos">biblioteca de comandos</a> o la documentación oficial de Duet3D citada allí; no lo ejecute sin conocer su efecto.</p></div>');
    }
    var R = rank(q), top = R[0];
    if (!R.length || ((top.sc < 6 || top.cub < 0.5) && !g)) {
      res.html = '<div class="ans-h">' + I('help', 'sm') + '<span class="sp">Sin coincidencias en el manual</span></div>' + parts.join('') +
        (g ? '' : '<p>No encontré información sobre «' + esc(q) + '» en este manual. No respondo con datos que no estén documentados aquí.</p><p class="small">Pruebe con otras palabras (por ejemplo, el nombre del componente o el síntoma), use el <a href="#/diagnostico">diagnóstico interactivo</a>, la <a href="#" data-open-search="' + esc(q) + '">búsqueda general</a> o consulte la lista de <a href="#/verificar">datos por verificar</a>. Ante cualquier duda de seguridad, consulte al técnico autorizado.</p>');
      res.txt = g ? speak.join(' ') : 'No encontré información sobre esa consulta en este manual.';
      return res;
    }
    // 1. Respuesta principal: la sección más pertinente.
    var secHits = R.filter(function (x) { return (x.g === 'Secciones' || x.g === 'Procedimientos') && (x.cub >= 0.6 || x.sc >= top.sc * 0.35); });
    var vistos = {}, principal = null;
    secHits.forEach(function (x) { var cs = capSec(x.h); if (!cs || vistos[x.h] || principal) return; vistos[x.h] = 1; principal = { x: x, cs: cs }; });
    var guiaTop = R.find(function (x) { return x.g === 'Guías paso a paso'; }), diagTop = R.find(function (x) { return x.g === 'Problemas y diagnóstico'; });
    var esProblema = /(^|\s)((no|falla|fallo|falló|error|problema|ruido|halted)(?![a-záéíóúñ])|atasc|desplaz|despeg|vibra|se pausa|se detiene|qu[eé] hago)/i.test(q);
    var diagPrimero = esProblema && diagTop && diagTop.cub >= 0.6;
    var diagCard = diagTop ? '<a class="linkcard" href="' + esc(diagTop.h) + '" style="margin:10px 0 0"><span class="lc-ico" style="background:var(--warning)">' + I('pulse') + '</span><span class="lc-txt"><small>Diagnóstico interactivo</small><b>' + esc(diagTop.t) + '</b><span>' + esc(diagTop.s || '') + '</span></span>' + I('chevR') + '</a>' : '';
    if (diagPrimero) { parts.push('<p style="margin:0 0 6px">Para este problema, el manual tiene un diagnóstico guiado paso a paso:</p>' + diagCard); speak.push('Para este problema hay un diagnóstico guiado: ' + diagTop.t + '.'); }
    if (principal) {
      var cs = principal.cs, ors = oraciones(cs.s, q, 4);
      parts.push('<div class="hit"><span class="crumb">Capítulo ' + cs.c.n + ' · ' + esc(cs.c.t) + '</span><a class="t" href="' + esc(principal.x.h) + '">' + esc(cs.s.t) + '</a>' +
        (ors.length ? '<ul style="margin:6px 0 0;padding-left:20px">' + ors.map(function (o) { return '<li>' + M.highlight(o, q) + '</li>'; }).join('') + '</ul>' : '') + '</div>');
      speak.push('Según el capítulo ' + cs.c.n + ', ' + cs.s.t + '. ' + ors.join(' '));
      avisos(cs.s).forEach(function (b) { parts.push(M.callout(b[1], b[2], b[3])); speak.push((M.AVISOS[b[1]] || [''])[0] + ': ' + M.plain(b[2])); });
      var ims = imagenes(cs.s);
      if (ims.length) parts.push('<div class="rel-imgs" data-gallery>' + ims.map(function (k) { var p = M.foto(k); return '<img src="' + esc(M.fotoSrc(p)) + '" alt="' + esc(p.t) + '" data-k="' + esc(p.k) + '" loading="lazy" title="' + esc(p.c + ' · ' + p.t) + '">'; }).join('') + '</div>');
    }
    // 2. Guía, diagnóstico y otros resultados directos.
    if (guiaTop && guiaTop.sc >= top.sc * 0.45) { var gu = M.guiaById[guiaTop.h.split('/').pop()]; if (gu) { parts.push('<a class="linkcard" href="' + esc(guiaTop.h) + '" style="margin:10px 0 0"><span class="lc-ico" style="background:var(--brand)">' + I('graduation') + '</span><span class="lc-txt"><small>Guía paso a paso</small><b>' + esc(gu.t) + '</b><span>' + (gu.pasos || []).length + ' pasos · ' + (gu.aut === 'TECNICO' ? 'técnico autorizado' : 'operador') + '</span></span>' + I('chevR') + '</a>'); speak.push('Hay una guía paso a paso: ' + gu.t + '.'); } }
    if (!diagPrimero && diagTop && diagTop.sc >= top.sc * 0.45) parts.push(diagCard);
    if (!principal) {
      var otros = R.filter(function (x) { return x.g !== 'Guías paso a paso' && x.g !== 'Problemas y diagnóstico' && x.g !== 'Fotografías'; }).slice(0, 3);
      otros.forEach(function (x) { parts.push('<div class="hit"><span class="crumb">' + esc(x.g) + '</span>' + (x.h ? '<a class="t" href="' + esc(x.h) + '">' + M.highlight(x.t, q) + '</a>' : '<b>' + esc(x.t) + '</b>') + '<p>' + M.highlight(x.body ? M.snippet(x.body, q) : (x.s || ''), q) + '</p></div>'); speak.push(x.t + '. ' + (x.s || '')); });
    }
    // 3. Relacionados.
    var rel = function (grp, n, min) { return R.filter(function (x) { return x.g === grp && x.sc >= top.sc * (min || 0.3) && !(principal && x.h === principal.x.h) && x !== guiaTop && x !== diagTop; }).slice(0, n); };
    var relS = rel('Secciones', 3), relC = g ? [] : rel('Comandos', 3), relV = rel('Videos', 2), relV2 = rel('Datos por verificar', 2, 0.35), relG = rel('Guías paso a paso', 2), relD = rel('Problemas y diagnóstico', 2);
    var chips = [].concat(relS.map(function (x) { return ['file', x.t, x.h]; }), relG.map(function (x) { return ['graduation', x.t, x.h]; }), relD.map(function (x) { return ['pulse', x.t, x.h]; }), relC.map(function (x) { return ['terminal', x.t, x.h]; }), relV.map(function (x) { return ['video', x.t, x.h]; }), relV2.map(function (x) { return ['flag', 'Por verificar: ' + x.t, x.h]; }));
    if (chips.length) parts.push('<div class="small muted" style="margin-top:12px">Contenido relacionado</div><div class="rel">' + chips.map(function (c) { return '<a class="chip" href="' + esc(c[2]) + '">' + I(c[0], 'sm') + ' ' + esc(c[1].length > 60 ? c[1].slice(0, 58) + '…' : c[1]) + '</a>'; }).join('') + '</div>');
    var conf = top.cub >= 0.75 ? 'Respuesta del manual' : 'Coincidencia parcial: revise la sección indicada';
    res.html = '<div class="ans-h">' + I('book', 'sm') + '<span class="sp">' + conf + '</span><button class="icon-btn" data-say title="Leer en voz alta" aria-label="Leer la respuesta en voz alta">' + I('speaker', 'sm') + '</button></div>' + parts.join('') +
      '<p class="small muted" style="margin-top:10px">Respuesta compuesta solo con texto de este manual. Verifique siempre el procedimiento completo antes de actuar.</p>';
    res.txt = speak.join(' ');
    return res;
  }
  M.asistenteResponder = responder;

  function burbuja(m, i) {
    return m.u ? '<div class="msg user">' + esc(m.q) + '</div>' : '<div class="msg bot" data-i="' + i + '">' + m.html + '</div>';
  }
  M.route(/^\/asistente$/, function (main) {
    var p = M.params();
    var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    main.innerHTML = '<div class="page wide">' + M.crumbs([['Asistente']]) + '<div class="page-head"><div class="kicker">' + I('sparkle', 'sm') + ' Asistente local</div><h1>Pregunte al manual</h1><p class="lead">Escriba una pregunta en español (o en inglés). El asistente busca la respuesta solo en el contenido de este manual: no usa internet, inteligencia artificial en línea ni claves de API. Si la información no está documentada, se lo dirá.</p></div>' +
      '<div class="chat"><div class="chat-box"><div class="chat-log" id="clog" aria-live="polite"></div><form class="chat-in" id="cform" autocomplete="off"><input class="input" id="cq" placeholder="Ej.: ¿cómo cargo filamento en T1?" aria-label="Pregunta">' +
      (SR ? '<button class="btn" type="button" id="cmic" title="Dictar la pregunta" aria-label="Dictar la pregunta">' + I('mic', 'sm') + '</button>' : '') + '<button class="btn primary" type="submit">' + I('send', 'sm') + '<span class="hide-sm"> Preguntar</span></button></form></div>' +
      '<aside><div class="card"><h4>Preguntas frecuentes</h4><div class="sugs">' + FAQ.map(function (f) { return '<button class="chip" data-faq="' + esc(f) + '">' + esc(f) + '</button>'; }).join('') + '</div></div>' +
      '<div class="card" style="margin-top:12px"><h4>Cómo funciona</h4><ul class="small" style="padding-left:18px;margin:0"><li>Busca en capítulos, guías, diagnósticos, comandos, componentes, mantenimiento, videos y datos por verificar.</li><li>Entiende sinónimos y términos en inglés (sinfín = husillo, hotend = fusor…).</li><li>Muestra la sección de origen para que lea el procedimiento completo.</li><li>La conversación no se guarda: desaparece al cerrar la página.</li></ul><button class="btn sm" id="cclr" style="margin-top:10px">' + I('trash', 'sm') + ' Limpiar conversación</button></div></aside></div></div>';
    var log = M.$('#clog', main), inp = M.$('#cq', main);
    function draw() {
      log.innerHTML = conv.length ? conv.map(burbuja).join('') : '<div class="msg bot"><div class="ans-h">' + I('sparkle', 'sm') + '<span class="sp">Asistente del manual</span></div><p>Hola. Puedo orientarle sobre la operación, el mantenimiento, la calibración y los problemas de la Modix BIG-Meter V4 usando únicamente este manual. Elija una pregunta frecuente o escriba la suya.</p></div>';
      var us = log.querySelectorAll('.msg.user'); log.scrollTop = us.length ? us[us.length - 1].offsetTop - log.offsetTop - 8 : 0;
      M.afterRender(log);
    }
    function preguntar(q) {
      q = (q || '').trim(); if (!q) return;
      var r = responder(q); conv.push({ u: 1, q: q }); conv.push({ html: r.html, txt: r.txt });
      if (conv.length > 40) conv = conv.slice(-40);
      inp.value = ''; draw();
    }
    M.$('#cform', main).addEventListener('submit', function (e) { e.preventDefault(); preguntar(inp.value); });
    main.addEventListener('click', function (e) {
      var b;
      if ((b = e.target.closest('[data-faq]'))) { preguntar(b.dataset.faq); return; }
      if ((b = e.target.closest('[data-say]'))) { var m = b.closest('.msg'), c = conv[+m.dataset.i]; if (c) M.speak(c.txt, b); return; }
      if ((b = e.target.closest('[data-open-search]'))) { e.preventDefault(); M.openSearch(b.dataset.openSearch); return; }
      if (e.target.closest('#cclr')) { M.stopSpeak(); conv = []; draw(); }
    });
    var mic = M.$('#cmic', main);
    if (mic) mic.addEventListener('click', function () {
      var go = function () {
        try {
          var rec = new SR(); rec.lang = 'es-PA'; rec.interimResults = false; rec.maxAlternatives = 1;
          mic.classList.add('primary'); rec.onresult = function (ev) { inp.value = ev.results[0][0].transcript; inp.focus(); };
          rec.onerror = function () { M.toast('No se pudo usar el dictado en este navegador'); }; rec.onend = function () { mic.classList.remove('primary'); };
          rec.start();
        } catch (err) { M.toast('El dictado no está disponible'); }
      };
      if (M.store.get('asis.dictado')) return go();
      var md = M.modal({ title: 'Dictado por voz', body: M.callout('info', 'El dictado usa el servicio de reconocimiento de voz del navegador. Según el navegador, el audio puede procesarse en servidores del fabricante del navegador (no de este manual). No dicte información sensible ni datos personales. El dictado es opcional: puede escribir la pregunta.'), foot: '<button class="btn" data-close>Cancelar</button><button class="btn primary" id="dOK">Entendido, usar dictado</button>' });
      M.$('#dOK', md.el).addEventListener('click', function () { M.store.set('asis.dictado', 1); md.close(); go(); });
    });
    draw();
    if (p.q) preguntar(p.q); else inp.focus();
  });
})();
