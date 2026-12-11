/* =====================================================================
   Biblioteca de contenido del manual UltiMaker S5.
   Cada función devuelve "bloques" (objetos JSON) que luego se dibujan
   en la versión web (02_Prototipo_Navegable) y en el PDF (Fuente_Editable).
   Marcas en línea: **negrita** y [texto](url).
   ===================================================================== */
'use strict';

const S = {
  oldChapter: 0,     // capítulo de origen (numeración del manual Word anterior)
  oldTab: 0,
  oldProc: 0,
  figs: {},          // id -> {id, file, caption, kind, credit, url}
  figNums: new Proxy({}, { get: (t, k) => (typeof k === 'string' ? `{{fignum:${k}}}` : undefined) }),
};
function reset() { S.oldChapter = 0; S.oldTab = 0; S.oldProc = 0; }

const KB = (id) => `https://support.ultimaker.com/s/article/${id}`;

// ---------- títulos ----------
function H1(text, opts = {}) {
  if (opts.chapter) { S.oldChapter = opts.chapter; S.oldTab = 0; S.oldProc = 0; }
  return { t: 'h1', x: text };
}
function H2(text) {
  const m = /^(\d+\.\d+)\s+(.*)$/.exec(text);
  return m ? { t: 'h2', old: m[1], x: m[2] } : { t: 'h2', x: text };
}
function H3(text) { return { t: 'h3', x: text }; }

// ---------- texto ----------
function P(text, opts = {}) { return { t: 'p', x: text, small: !!(opts.size && opts.size < 20), keep: !!opts.keepNext }; }
function small(text) { return { t: 'p', x: text, small: true }; }
function spacer() { return null; }
function pageBreak() { return { t: 'break' }; }

// ---------- listas ----------
function bullets(items, opts = {}) {
  return [{ t: 'ul', items: items.map((it) => (typeof it === 'object' && Array.isArray(it.sub) ? { x: it.t || it.x, sub: it.sub } : it)), level: opts.level || 0 }];
}
// pasos: cadenas u objetos {t, sub}, {warn}, {danger}, {info}, {tip}, {adv}, {fig:[...]}, {pend:{...}}
function stepItem(it) {
  if (typeof it === 'string') return { x: it };
  if (it.t) return { x: it.t, sub: Array.isArray(it.sub) ? it.sub : undefined };
  if (it.warn) return { call: callout('warn', it.title, it.warn)[0] };
  if (it.adv) return { call: callout('adv', it.title, it.adv)[0] };
  if (it.danger) return { call: callout('danger', it.title, it.danger)[0] };
  if (it.info) return { call: callout('info', it.title, it.info)[0] };
  if (it.tip) return { call: callout('tip', it.title, it.tip)[0] };
  if (it.fig) return { fig: figure(...it.fig)[0] };
  if (it.pend) return { pend: pending(it.pend)[0] };
  return { x: String(it) };
}
function steps(list) { return [{ t: 'steps', items: list.map(stepItem) }]; }

// ---------- tablas ----------
function dataTable(headers, rows, widths, opts = {}) {
  let old = null;
  if (opts.title) { S.oldTab += 1; old = S.oldChapter ? `${S.oldChapter}.${S.oldTab}` : null; }
  return [{ t: 'table', title: opts.title || '', old, head: headers, rows, w: widths, size: opts.size, firstCol: !!(opts.firstColBold || opts.firstColFill), wide: !!opts.wide, form: opts.zebra === false }];
}
function cell(content) { return content; }

// ---------- avisos ----------
// kinds: info (NOTA), tip (RECOMENDACIÓN), warn (PRECAUCIÓN), adv (ADVERTENCIA), danger (PELIGRO)
function callout(kind, title, text) { return [{ t: 'call', k: kind, title: title || '', lines: Array.isArray(text) ? text : [text] }]; }

// ---------- toma pendiente (fotografía del taller) ----------
// {what, frame, where, comp, visible, when, id}
function pending(o) { return [Object.assign({ t: 'pend' }, o)]; }

// ---------- figuras ----------
const KIND = {
  foto: 'Fotografía de referencia',
  oficial: 'Imagen oficial de UltiMaker',
  captura: 'Captura de pantalla real de UltiMaker Cura 5.1.0',
  esquema: 'Esquema explicativo (no es una fotografía)',
};
function figure(id, file, wIn, caption, kind, credit, url) {
  if (!S.figs[id]) S.figs[id] = { id, file, caption, kind, credit, url, w: wIn };
  return [{ t: 'fig', id, w: wIn }];
}
function figRef(id) { return `{{fig:${id}}}`; }

// ---------- procedimiento ----------
// proc({title, intro, when, tools, pre, steps, result, ifnot, src:[[t,u]], level, who, video, id})
function proc(o) {
  let title = o.title, oldNum = null, code = null;
  const m = /^Procedimiento (\d+\.\d+) — (.*)$/.exec(title);
  if (m) { oldNum = m[1]; title = m[2]; }
  const mc = /^(M\d+) — (.*)$/.exec(title);
  if (mc) { code = mc[1]; title = mc[2]; }
  return [{
    t: 'proc', id: o.id || null, old: oldNum, code, title, intro: o.intro || '', when: o.when || '', tools: o.tools || '', pre: o.pre || '',
    steps: (o.steps || []).map(stepItem), result: o.result || '', ifnot: o.ifnot || '', src: o.src || [], level: o.level || '', who: o.who || '', video: o.video || '',
  }];
}

// Todas las funciones de bloque devuelven listas; el generador aplana con .flat(Infinity).
// ---------- extras para los capítulos nuevos ----------
function cards(items, cols) { return { t: 'cards', items, cols: cols || 3 }; }   // [{title, x, icon, tag}]
function mod(name, opts) { return Object.assign({ t: 'mod', m: name }, opts || {}); }   // módulo interactivo
function check(id, title, items) { return { t: 'check', id, title, items }; }
function kv(rows) { return { t: 'kv', rows }; }   // [[clave, valor]]
function quote(x) { return { t: 'p', x, lead: true }; }

// stubs para compatibilidad con el código anterior
const d = new Proxy({}, { get: () => function () { return null; } });
const C = { navy: '1F3A5F', teal: '2A7F8E', grey: '595959', light: 'E8EEF5' };
const bd = () => null, allB = () => null, NB = null;
const runs = (t) => t;

module.exports = { d, C, S, reset, runs, P, small, spacer, pageBreak, H1, H2, H3, bullets, steps, dataTable, cell, callout, pending, figure, figRef, proc, KB, bd, allB, NB, cards, mod, check, kv, quote, KIND };

// ---------- galerías de fotos del inventario (fotos.js) ----------
// gal(['um.vidrio_abrir', 'um.vidrio_retirar'], {title}) — cada imagen lleva su propio número de figura
function gal(keys, opts = {}) { return [{ t: 'gal', keys, title: opts.title || '', cols: opts.cols || Math.min(keys.length, 3) }]; }
// referencia cruzada a otro capítulo o apartado: ref('8.3') -> enlace «apartado 8.3»
function ref(id, text) { return `{{ref:${id}${text ? '|' + text : ''}}}`; }
module.exports.gal = gal;
module.exports.ref = ref;
