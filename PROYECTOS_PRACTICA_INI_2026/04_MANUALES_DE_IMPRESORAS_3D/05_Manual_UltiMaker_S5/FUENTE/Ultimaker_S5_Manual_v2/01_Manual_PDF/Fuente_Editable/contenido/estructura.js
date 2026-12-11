/* Carga el contenido verificado del manual anterior y lo indexa por apartado
   para que los capítulos nuevos puedan reutilizarlo. */
'use strict';
const L = require('./lib');
const A = require('./old_a');
const B = require('./old_b');
const C = require('./old_c');

const flat = (x) => [x].flat(Infinity).filter((b) => b && typeof b === 'object');

// Se ejecutan en el orden original para que la numeración antigua de tablas sea coherente.
const runs = [A.intro(), A.ch1(), A.ch2(), B.ch3a(), B.ch3table(), B.ch3b(), B.ch4(), B.ch5(), C.ch6(), C.ch7()];

const OLD = {};   // '1.2' | 'Alcance' -> { old, title, blocks }
const PRE = {};   // texto de entrada de cada capítulo antiguo, antes del primer apartado
runs.forEach((list) => {
  let cur = null; let chap = null;
  flat(list).forEach((b) => {
    if (b.t === 'h1') { chap = (/^(\d+)\./.exec(b.x) || [])[1] || b.x; cur = null; PRE[chap] = []; return; }
    if (b.t === 'h2') { cur = { old: b.old || null, title: b.x, blocks: [] }; OLD[b.old || b.x] = cur; return; }
    b._old = true;
    if (cur) cur.blocks.push(b); else if (chap) PRE[chap].push(b);
  });
});

const used = new Set();
function O(key, opts = {}) {
  const s = OLD[key];
  if (!s) throw new Error('Apartado antiguo inexistente: ' + key);
  used.add(key);
  let blocks = s.blocks.slice();
  if (opts.drop) blocks = blocks.filter((b, i) => !opts.drop(b, i));
  return { t: opts.title || s.title, old: s.old, blocks: flat([opts.before || [], blocks, opts.after || []]) };
}
// solo los bloques de un apartado antiguo (para insertarlos dentro de otro)
function OB(key, filter) { used.add(key); const s = OLD[key]; if (!s) throw new Error('Apartado antiguo inexistente: ' + key); return filter ? s.blocks.filter(filter) : s.blocks.slice(); }
// procedimiento antiguo por su código (M6) o número (3.2)
function P_(key) {
  for (const k of Object.keys(OLD)) {
    for (const b of OLD[k].blocks) if (b.t === 'proc' && (b.code === key || b.old === key)) return b;
  }
  throw new Error('Procedimiento antiguo inexistente: ' + key);
}
// bloques de un subapartado H3 antiguo (desde el H3 hasta el siguiente H3 o procedimiento)
function H3seg(key, prefix, keepTitle) {
  used.add(key);
  const bl = OLD[key].blocks; const i = bl.findIndex((b) => b.t === 'h3' && b.x.startsWith(prefix));
  if (i < 0) throw new Error('H3 inexistente: ' + key + ' ' + prefix);
  const out = keepTitle ? [bl[i]] : [];
  for (let j = i + 1; j < bl.length && bl[j].t !== 'h3' && bl[j].t !== 'proc'; j++) out.push(bl[j]);
  return out;
}
function sec(t, ...blocks) { return { t, blocks: flat(blocks) }; }
function ch(o) { return o; }

module.exports = { L, OLD, PRE, O, OB, P_: P_, H3seg, sec, ch, flat, used };
