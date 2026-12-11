/* =====================================================================
   Dibujo de los bloques de contenido en HTML.
   mode 'web'   → vocabulario de clases del manual interactivo (styles.css)
   mode 'print' → HTML para el PDF (plantilla_pdf.js)
   ===================================================================== */
'use strict';

const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const strip = (s) => String(s == null ? '' : s)
  .replace(/\{\{ref:([\d.]+)(?:\|([^}]*))?\}\}/g, (m, id, t) => t || id)
  .replace(/\{\{(?:proc|tab|fig|fignum):([^}|]+)(?:\|([^}]*))?\}\}/g, (m, id, t) => t || '')
  .replace(/\[([^\]]+)\]\([^)\s]+\)/g, '$1').replace(/\*\*/g, '');

// Palabras de señal (capítulo 4): Información, Recomendación, Precaución, Advertencia, Peligro
const SIG = {
  info: { cls: 'notice', pcls: 'nota', t: 'INFORMACIÓN', icon: 'info' },
  tip: { cls: 'tip', pcls: 'tip', t: 'RECOMENDACIÓN', icon: 'star' },
  warn: { cls: 'caution', pcls: 'prec', t: 'PRECAUCIÓN', icon: 'alert' },
  adv: { cls: 'warning', pcls: 'adv', t: 'ADVERTENCIA', icon: 'alert' },
  danger: { cls: 'danger', pcls: 'peligro', t: 'PELIGRO', icon: 'alert' },
};

function makeRenderer(G) {
  /* G: { mode, ico(name, cls), xref(id, text), procRef(id, text), tabRef(id, text), figLabel(id),
          photo(key) -> {src, cap, credito, tipo, url}, figNum(ctx, key) -> 'Figura n.k', tabNum(ctx) -> 'Tabla n.k',
          procNum(ctx, block) -> {num, anchor}, pend(ctx, block) -> code, mod(ctx, block) -> html, check(ctx, block) -> html,
          imgPath(out) -> ruta, report(msg) } */
  const web = G.mode === 'web';
  const ic = (n, c) => (web ? G.ico(n, c) : '');

  function inl(s) {
    if (s == null) return '';
    let h = esc(String(s));
    h = h.replace(/\{\{ref:([\d.]+)(?:\|([^}]*))?\}\}/g, (m, id, t) => G.xref(id, t));
    h = h.replace(/\{\{proc:([^}|]+)(?:\|([^}]*))?\}\}/g, (m, id, t) => G.procRef(id, t));
    h = h.replace(/\{\{tab:([^}|]+)(?:\|([^}]*))?\}\}/g, (m, id, t) => G.tabRef(id, t));
    h = h.replace(/\{\{fig:([^}]+)\}\}/g, (m, id) => G.figLabel(id, false));
    h = h.replace(/\{\{fignum:([^}]+)\}\}/g, (m, id) => G.figLabel(id, true));
    h = h.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, t, u) => '<a href="' + u + '" target="_blank" rel="noopener">' + t + '</a>');
    h = h.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
    return h;
  }

  /* ---------------- figuras ---------------- */
  function figure(ctx, key, opts) {
    opts = opts || {};
    const p = G.photo(key);
    if (!p) { G.report('Figura sin imagen: ' + key + ' (' + ctx.sec + ')'); return ''; }
    const num = opts.num || 'Figura';
    const cap = '<b>' + num + '.</b> ' + inl(p.cap);
    const cr = p.credito ? '<span class="src">' + esc(p.credito) + '</span>' : '';
    if (web) {
      return '<figure class="photo-slot loaded s5-fig' + (p.tipo === 'captura' ? ' s5-screen' : '') + '" data-key="' + esc(key) + '">' +
        '<div class="ph-frame"><img src="' + esc(G.imgPath(p.out)) + '" alt="' + esc(strip(p.cap)) + '" loading="lazy" decoding="async" data-key="' + esc(key) + '"></div>' +
        '<figcaption>' + cap + ' ' + cr + '</figcaption></figure>';
    }
    const w = opts.w ? ' style="max-width:' + Math.min(100, Math.round(opts.w / 7.2 * 100)) + '%"' : '';
    return '<figure class="fig"' + w + '><img src="' + esc(G.imgPath(p.out)) + '" alt="' + esc(strip(p.cap)) + '"><figcaption>' + cap + (cr ? '<br>' + cr : '') + '</figcaption></figure>';
  }
  function gallery(ctx, b) {
    const keys = b.keys.filter((k) => G.photo(k) || (G.report('Galería: imagen inexistente ' + k + ' (' + ctx.sec + ')'), false));
    if (!keys.length) return '';
    const cols = Math.min(b.cols || 3, keys.length);
    const inner = b.keys.map((k, i) => (G.photo(k) ? figure(ctx, k, { num: G.numOf(b, i) }) : '')).join('');
    if (web) return (b.title ? '<h4 class="s5-gal-t">' + inl(b.title) + '</h4>' : '') + '<div class="photo-grid big s5-gal c' + cols + (keys.length === 1 ? ' one' : '') + '" data-gallery>' + inner + '</div>';
    return (b.title ? '<h4>' + inl(b.title) + '</h4>' : '') + '<div class="gal g' + cols + '">' + inner + '</div>';
  }

  /* ---------------- avisos ---------------- */
  function callout(b) {
    const s = SIG[b.k] || SIG.info;
    const lines = (b.lines || []).map((l) => '<p>' + inl(l) + '</p>').join('');
    if (web) return '<div class="callout ' + s.cls + '"><div class="ico">' + ic(s.icon, 'sm') + '</div><div><b class="sig">' + s.t + '</b>' + (b.title ? ' <b>' + inl(b.title) + '</b>' : '') + lines + '</div></div>';
    return '<div class="av ' + s.pcls + '"><span class="s">' + s.t + '</span>' + (b.title ? '<b>' + inl(b.title) + '</b>' : '') + lines + '</div>';
  }

  /* ---------------- foto pendiente ---------------- */
  function pending(ctx, b) {
    const code = G.numOf(b);
    const det = [b.frame && ['Encuadre', b.frame], b.comp && ['Componente', b.comp], b.visible && ['Debe verse', b.visible], b.when && ['Momento', b.when]].filter(Boolean);
    if (web) {
      return '<figure class="photo-slot none s5-pend"><div class="ph-frame"><div class="ph-placeholder">' + ic('camera', 'lg') +
        '<span class="ph-code">' + code + '</span><span><b>Fotografía pendiente del laboratorio:</b> ' + inl(b.what) + '</span>' +
        (det.length ? '<span class="ph-file">' + det.map((d) => d[0] + ': ' + inl(d[1])).join(' · ') + '</span>' : '') + '</div></div></figure>';
    }
    return '<div class="pend"><div class="pend-ico">' + code + '</div><div><b>Fotografía pendiente del laboratorio:</b> ' + inl(b.what) +
      (det.length ? '<div class="pend-d">' + det.map((d) => '<b>' + d[0] + ':</b> ' + inl(d[1])).join(' · ') + '</div>' : '') + '</div></div>';
  }

  /* ---------------- listas y pasos ---------------- */
  function ul(b) {
    return '<ul class="' + (web ? 's5-ul' : 'ul') + '">' + b.items.map((it) => {
      if (it && typeof it === 'object') return '<li>' + inl(it.x) + (it.sub ? '<ul>' + it.sub.map((s) => '<li>' + inl(s) + '</li>').join('') + '</ul>' : '') + '</li>';
      return '<li>' + inl(it) + '</li>';
    }).join('') + '</ul>';
  }
  function stepItems(ctx, items) {
    return items.map((it) => {
      if (it.call) return '<li class="nostep">' + callout(it.call) + '</li>';
      if (it.fig) return '<li class="nostep">' + figure(ctx, 'fig.' + it.fig.id, { w: it.fig.w, num: G.numOf(it.fig) }) + '</li>';
      if (it.pend) return '<li class="nostep">' + pending(ctx, it.pend) + '</li>';
      return '<li>' + inl(it.x) + (it.sub ? '<ul>' + it.sub.map((s) => '<li>' + inl(s) + '</li>').join('') + '</ul>' : '') + '</li>';
    }).join('');
  }
  function steps(ctx, b) { return '<ol class="' + (web ? 's5-steps' : 'pasos') + '">' + stepItems(ctx, b.items) + '</ol>'; }

  /* ---------------- tablas ---------------- */
  function cellHtml(c) {
    if (Array.isArray(c)) return c.map((x) => (x === '' ? '<div class="blank"></div>' : '<div>' + inl(x) + '</div>')).join('');
    if (c && typeof c === 'object') return inl(c.x || c.t || '');
    return inl(c);
  }
  function table(ctx, b) {
    const T = b.title ? G.numOf(b) : null;
    const num = T ? T.num : '';
    const tot = (b.w || []).reduce((a, x) => a + x, 0);
    const cols = b.w && tot ? '<colgroup>' + b.w.map((x) => '<col style="width:' + (x / tot * 100).toFixed(1) + '%">').join('') + '</colgroup>' : '';
    const head = b.head && b.head.length ? '<thead><tr>' + b.head.map((h) => '<th>' + inl(h) + '</th>').join('') + '</tr></thead>' : '';
    const body = '<tbody>' + b.rows.map((r) => '<tr>' + r.map((c, i) => '<td' + (i === 0 && b.firstCol ? ' class="k"' : '') + (c === '' && b.form ? ' class="blank"' : '') + '>' + cellHtml(c) + '</td>').join('') + '</tr>').join('') + '</tbody>';
    const cap = b.title ? (web ? '<div class="s5-tcap"><b>' + num + '.</b> ' + inl(b.title) + '</div>' : '<div class="tcap"><b>' + num + '.</b> ' + inl(b.title) + '</div>') : '';
    const anchor = T ? ' id="' + T.anchor + '"' : '';
    if (web) return '<div class="s5-table"' + anchor + '>' + cap + '<div class="table-wrap"><table class="t' + (b.form ? ' s5-form' : '') + '">' + cols + head + body + '</table></div></div>';
    return '<div class="tbl' + (b.form ? ' form' : '') + ((b.rows || []).length <= 8 ? ' nb' : '') + (b.size && b.size <= 15 ? ' xs' : b.size && b.size <= 16 ? ' sm' : '') + '"' + anchor + '>' + cap + '<table>' + cols + head + body + '</table></div>';
  }

  /* ---------------- procedimiento ---------------- */
  function proc(ctx, b) {
    const P = G.numOf(b);
    const meta = [b.level && ['Nivel', b.level], b.who && ['Quién', b.who], b.when && ['Cuándo', b.when], b.tools && ['Herramientas y materiales', b.tools], b.pre && ['Antes de empezar', b.pre]].filter(Boolean);
    const src = (b.src || []).length ? '<p class="' + (web ? 'small muted s5-src' : 'srcs') + '">Fuente: ' + b.src.map((s) => '<a href="' + esc(s[1]) + '" target="_blank" rel="noopener">' + esc(s[0]) + '</a>').join(' · ') + '</p>' : '';
    const vid = b.video ? '<p class="small">Vídeo: ' + inl(b.video) + '</p>' : '';
    const nSteps = b.steps.filter((s) => s.x).length;
    if (web) {
      return '<section class="s5-proc" id="' + P.anchor + '" data-proc="' + P.anchor + '"><header class="s5-proc-h"><div><span class="badge blue">' + P.num + '</span>' + (b.code ? ' <span class="badge green">' + esc(b.code) + '</span>' : '') +
        '<h3>' + inl(b.title) + '</h3></div>' + (nSteps > 1 ? '<button class="btn sm primary no-print" data-stepper="' + P.anchor + '">' + ic('play', 'sm') + 'Paso a paso</button>' : '') + '</header>' +
        (b.intro ? '<p>' + inl(b.intro) + '</p>' : '') +
        (meta.length ? '<dl class="kv s5-proc-meta">' + meta.map((m) => '<div><dt>' + m[0] + '</dt><dd>' + inl(m[1]) + '</dd></div>').join('') + '</dl>' : '') +
        '<ol class="s5-steps">' + stepItems(ctx, b.steps) + '</ol>' +
        (b.result ? '<div class="s5-res ok">' + ic('check', 'sm') + '<div><b>Resultado esperado:</b> ' + inl(b.result) + '</div></div>' : '') +
        (b.ifnot ? '<div class="s5-res no">' + ic('alert', 'sm') + '<div><b>Si no se obtiene:</b> ' + inl(b.ifnot) + '</div></div>' : '') + vid + src + '</section>';
    }
    return '<div class="proc" id="' + P.anchor + '"><h4><span class="pn">' + P.num + '</span>' + (b.code ? '<span class="code">' + esc(b.code) + '</span>' : '') + '<span>' + inl(b.title) + '</span></h4>' +
      (b.intro ? '<p>' + inl(b.intro) + '</p>' : '') +
      (meta.length ? '<table class="meta">' + meta.map((m) => '<tr><th>' + m[0] + '</th><td>' + inl(m[1]) + '</td></tr>').join('') + '</table>' : '') +
      '<ol class="pasos">' + stepItems(ctx, b.steps) + '</ol>' +
      (b.result ? '<p class="res ok"><b>Resultado esperado:</b> ' + inl(b.result) + '</p>' : '') +
      (b.ifnot ? '<p class="res no"><b>Si no se obtiene:</b> ' + inl(b.ifnot) + '</p>' : '') + vid + src + '</div>';
  }

  /* ---------------- otros ---------------- */
  function cards(b) {
    const items = b.items.map((c) => web
      ? '<div class="card s5-card">' + (c.icon ? '<div class="s5-card-ico">' + ic(c.icon) + '</div>' : '') + '<h3>' + inl(c.title) + '</h3>' + (c.tag ? '<span class="badge blue">' + esc(c.tag) + '</span>' : '') + '<p>' + inl(c.x) + '</p></div>'
      : '<div class="caja"><h4>' + inl(c.title) + '</h4><p>' + inl(c.x) + '</p></div>').join('');
    return web ? '<div class="grid c' + (b.cols || 3) + ' s5-cards">' + items + '</div>' : '<div class="g' + (b.cols || 3) + '">' + items + '</div>';
  }
  function kv(b) {
    return web ? '<dl class="kv">' + b.rows.map((r) => '<div><dt>' + inl(r[0]) + '</dt><dd>' + inl(r[1]) + '</dd></div>').join('') + '</dl>'
      : '<table class="kvt">' + b.rows.map((r) => '<tr><th>' + inl(r[0]) + '</th><td>' + inl(r[1]) + '</td></tr>').join('') + '</table>';
  }

  function block(ctx, b) {
    switch (b.t) {
      case 'p': return '<p' + (b.lead ? ' class="lead"' : b.small ? ' class="small' + (web ? ' muted' : '') + '"' : '') + '>' + inl(b.x) + '</p>';
      case 'h3': return '<h3 class="' + (web ? 's5-h3' : 'h3') + '">' + inl(b.x) + '</h3>';
      case 'h2': return '<h3 class="' + (web ? 's5-h3' : 'h3') + '">' + inl(b.x) + '</h3>';
      case 'ul': return ul(b);
      case 'steps': return steps(ctx, b);
      case 'table': return table(ctx, b);
      case 'call': return callout(b);
      case 'pend': return pending(ctx, b);
      case 'fig': return figure(ctx, 'fig.' + b.id, { w: b.w, num: G.numOf(b) });
      case 'gal': return gallery(ctx, b);
      case 'proc': return proc(ctx, b);
      case 'cards': return cards(b);
      case 'kv': return kv(b);
      case 'mod': return G.mod(ctx, b);
      case 'check': return G.check(ctx, b);
      case 'break': return web ? '' : '<div class="pb"></div>';
      default: G.report('Tipo de bloque desconocido: ' + b.t + ' (' + ctx.sec + ')'); return '';
    }
  }
  return { block, inl, figure, callout, table, esc, strip };
}

module.exports = { makeRenderer, esc, strip, SIG };
