/* =====================================================================
   Generador del Manual UltiMaker S5 (v1.0)
   Lee el contenido de ./contenido y produce:
     - 02_Prototipo_Navegable/data/*.js y *.json   (manual interactivo)
     - 02_Prototipo_Navegable/assets/images/...     (imágenes optimizadas)
     - Fuente_Editable/manual_s5_impresion.html     (fuente del PDF; ver generar_pdf.py)
     - 04_Documentacion/Fotografias_Pendientes.md
     - Fuente_Editable/_informe_generacion.txt      (referencias remapeadas y avisos)
   Uso:  node generar.js
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const cp = require('child_process');

const FE = __dirname;
const ROOT = path.resolve(FE, '..', '..');
const WEB = path.join(ROOT, '02_Prototipo_Navegable');
const DOCS = path.join(ROOT, '04_Documentacion');
const CFG = JSON.parse(fs.readFileSync(path.join(FE, 'config.json'), 'utf8'));

const { makeRenderer, esc, strip } = require('./render');
const E = require('./contenido/estructura');
const L = E.L;
const chapters = [
  ...require('./contenido/cap_a')(), ...require('./contenido/cap_b')(),
  ...require('./contenido/cap_c')(), ...require('./contenido/cap_d')(),
];
const fotos = require('./contenido/fotos');
const EQ = require('./contenido/datos_equipo');
const MT = require('./contenido/datos_mant');
const ER = require('./contenido/datos_errores');
const DG = require('./contenido/datos_diag');
const FL = require('./contenido/datos_fallos');
const RF = require('./contenido/datos_ref');
const VID = JSON.parse(fs.readFileSync(path.join(FE, 'contenido', 'datos_videos.json'), 'utf8'));
const ACC = JSON.parse(fs.readFileSync(path.join(FE, 'contenido', 'datos_accesorios.json'), 'utf8'));

const LOG = [];
const report = (m) => LOG.push(m);

/* ------------------------------------------------------------------ partes */
const PARTS = [
  { id: 'I', titulo: 'Fundamentos', caps: [1, 2, 3, 4] },
  { id: 'II', titulo: 'Puesta en marcha', caps: [5, 6, 7] },
  { id: 'III', titulo: 'Sistema de extrusión', caps: [8, 9, 10, 11] },
  { id: 'IV', titulo: 'Software e impresión', caps: [12, 13, 14] },
  { id: 'V', titulo: 'Mantenimiento', caps: [15, 16, 17] },
  { id: 'VI', titulo: 'Calidad y diagnóstico', caps: [18, 19, 20, 21] },
  { id: 'VII', titulo: 'Accesorios y gestión', caps: [22, 23, 24, 25] },
  { id: 'VIII', titulo: 'Recursos', caps: [26, 27, 28] },
];
const partOf = (n) => PARTS.find((p) => p.caps.includes(n));
if (chapters.length !== 28 || chapters.some((c, i) => c.n !== i + 1)) throw new Error('Se esperaban 28 capítulos numerados 1–28');

/* ------------------------------------------------- listas de comprobación */
const CHECK = Object.fromEntries(MT.checklists.map((c) => [c.id, c]));
const INJECT = { '7.1': 'cambio-filamento', '8.3': 'limpieza-alimentador', '10.6': 'limpieza-printcore', '16.1': 'preventivo' };

/* ------------------------------------------------------ 1. identificadores */
const SEC = {};
chapters.forEach((c) => {
  c.part = partOf(c.n).id;
  c.secs.forEach((s, i) => { s.id = c.n + '.' + (i + 1); SEC[s.id] = { n: c.n, t: s.t }; });
});
Object.entries(INJECT).forEach(([sid, cid]) => {
  const c = chapters[+sid.split('.')[0] - 1]; const s = c.secs.find((x) => x.id === sid);
  s.blocks.push(L.check(cid, 'Lista de comprobación: ' + CHECK[cid].t.toLowerCase(), null));
});

// Bloques compartidos: si un mismo objeto aparece dos veces, la segunda aparición se clona
const seen = new Set();
const clone = (b) => { const x = JSON.parse(JSON.stringify(b)); if (b._old) x._old = true; return x; };
chapters.forEach((c) => c.secs.forEach((s) => { s.blocks = s.blocks.map((b) => { if (seen.has(b)) { report('Bloque repetido clonado en ' + s.id + ' (' + b.t + ')'); return clone(b); } seen.add(b); return b; }); }));

/* ----------------------------------------- 2. correspondencias del manual anterior */
const OLDSEC = { '1.1': '1.4', '1.2': '2.1', '1.3': '3.1', '6.2': '16.1', '6.4': '15.1', '6.5': '25.2', '7.3': '20.2', '7.4': '18.2' };
chapters.forEach((c) => c.secs.forEach((s) => { if (s.old) OLDSEC[s.old] = s.id; }));
const OLDCH = { 1: 5, 2: 13, 3: 7, 4: 11, 5: 12, 6: 15, 7: 17 };

/* --------------------------------- 3. numeración: procedimientos, tablas, figuras */
const NUM = new Map();          // bloque (o [galería, i]) -> número
const OLDPROC = {}; const OLDTAB = {}; const MSEC = { M4: '10.7', M16: '15.13', M17: '15.4' };
const PROCS = {};               // ancla -> datos para el modo paso a paso
const FIGFIRST = {};            // clave de foto -> 'Figura n.k'
const PEND = [];                // fotografías pendientes
const GALN = new Map();         // galería -> [números]
const USED_PHOTOS = {};         // clave -> [figuras]
chapters.forEach((c) => {
  let f = 0; let t = 0; let p = 0;
  const fig = (key, blk, i) => {
    const num = 'Figura ' + c.n + '.' + (++f);
    if (i == null) NUM.set(blk, num); else { if (!GALN.has(blk)) GALN.set(blk, []); GALN.get(blk)[i] = num; }
    if (!FIGFIRST[key]) FIGFIRST[key] = num;
    (USED_PHOTOS[key] = USED_PHOTOS[key] || []).push(num);
  };
  const pend = (b, sid) => { const code = 'FP-' + String(PEND.length + 1).padStart(2, '0'); NUM.set(b, code); PEND.push(Object.assign({ code, sec: sid, cap: c.n }, b)); };
  const items = (list, sid) => list.forEach((it) => { if (it.fig) fig('fig.' + it.fig.id, it.fig); if (it.pend) pend(it.pend, sid); });
  c.secs.forEach((s) => s.blocks.forEach((b) => {
    if (b.t === 'fig') fig('fig.' + b.id, b);
    else if (b.t === 'gal') b.keys.forEach((k, i) => fig(k, b, i));
    else if (b.t === 'steps') items(b.items, s.id);
    else if (b.t === 'pend') pend(b, s.id);
    else if (b.t === 'table' && b.title) {
      const anchor = 't-' + c.n + '-' + (++t); NUM.set(b, { num: 'Tabla ' + c.n + '.' + t, n: c.n + '.' + t, anchor, sec: s.id });
      if (b.old) OLDTAB[b.old] = anchor;
    } else if (b.t === 'proc') {
      const anchor = 'p-' + c.n + '-' + (++p); const o = { num: 'Procedimiento ' + c.n + '.' + p, n: c.n + '.' + p, anchor, sec: s.id };
      NUM.set(b, o); if (b.old) OLDPROC[b.old] = anchor; if (b.code && !MSEC[b.code]) MSEC[b.code] = s.id;
      items(b.steps, s.id);
    }
  }));
});
const ANCH = {};   // ancla -> {num, n, sec}
for (const v of NUM.values()) if (v && v.anchor) ANCH[v.anchor] = v;

/* ------------------------------- 4. remapeo de referencias en el texto antiguo */
const remapped = new WeakSet();
// Títulos de los procedimientos antiguos: el manual anterior numeraba apartados y procedimientos con los mismos números
const OLDPT = {};
for (const k of Object.keys(E.OLD)) for (const b of E.OLD[k].blocks) if (b.t === 'proc' && b.old) OLDPT[b.old] = b.title;
if (!OLDPROC['3.5'] && OLDPROC['3.4']) OLDPROC['3.5'] = OLDPROC['3.4'];   // errata del manual anterior: «procedimiento 3.5» = sacar un filamento (3.4)
const nrm = (x) => String(x || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const STOP = new Set(['para', 'como', 'desde', 'hasta', 'sobre', 'entre', 'antes', 'despues', 'cuando', 'este', 'esta', 'impresora', 'revise', 'haga', 'vea', 'ver']);
const words = (x) => nrm(x).split(/[^a-z0-9]+/).filter((w) => w.length > 3 && !STOP.has(w));
const score = (before, title) => { const tw = words(title); return words(before).filter((w) => tw.some((x) => x.startsWith(w.slice(0, 5)))).length; };
function remapStr(s, sid, isTitle) {
  if (typeof s !== 'string' || /^https?:/.test(s)) return s;
  const orig = s;
  // Destino de una referencia antigua X.Y según el contexto (apartado o procedimiento con el mismo número)
  const sec = (o, before) => {
    if (o === '7.3') { const c = nrm(before); return /er32/.test(c) ? '20.3' : /er33/.test(c) ? '20.4' : /nivelac/.test(c) ? '20.5' : /firmware/.test(c) ? '21.6' : /er28|er29|er31|er34|contacto|temperatura/.test(c) ? '20.6' : '20.2'; }
    const id = OLDSEC[o]; const pa = OLDPROC[o];
    if (pa && OLDPT[o] && score(before, OLDPT[o]) > score(before, (E.OLD[o] || {}).title || '')) return ANCH[pa].sec;
    if (!id) { report('Sin destino: «' + o + '» en ' + sid + ': …' + before.slice(-90)); return null; }
    return id;
  };
  // (6.4, M3) y (6.4, M3/M5/M8): el número de capítulo antiguo sobra; se cita el apartado de cada procedimiento M
  s = s.replace(/\b6\.4,\s*(M\d+(?:\s*[\/,]\s*M\d+)*)/g, (m, list) => list.split(/\s*[\/,]\s*/).map((c) => (MSEC[c] ? c + ' en {{ref:' + MSEC[c] + '}}' : c)).join(', '));
  // figura citada con su capítulo antiguo
  s = s.replace(/(\{\{fig:[^}]+\}\})\s*\(cap[ií]tulo \d\)/g, '$1');
  // Procedimiento X.Y
  s = s.replace(/([Pp]rocedimientos?)\s+([1-7]\.\d{1,2})(?![.,]\d)((?:\s*(?:,|y)\s*[1-7]\.\d{1,2}(?![.,]\d))*)/g, (m, w, a, rest) => {
    const one = (x) => (OLDPROC[x] ? '{{proc:' + OLDPROC[x] + '}}' : (report('Procedimiento antiguo sin destino ' + x + ' en ' + sid), x));
    return w + ' ' + one(a) + rest.replace(/[1-7]\.\d{1,2}/g, one);
  });
  // Tabla X.Y (la antigua Tabla 7.3 era la lista de códigos de error)
  s = s.replace(/(Tablas?)\s+([1-7]\.\d{1,2})(?![.,]\d)/g, (m, w, a) => (OLDTAB[a] ? w + ' {{tab:' + OLDTAB[a] + '}}' : a === '7.3' ? 'lista de códigos de error ({{ref:20.2}})' : (report('Tabla antigua sin destino ' + a + ' en ' + sid), m)));
  // apartado / ver / vea / flujo X.Y [y X.Z]
  s = s.replace(/((?:apartados?|[Vv]er|[Vv]éase|[Vv]ea|[Ff]lujo|[Ss]ecci[oó]n)\s+)(\*\*)?([1-7]\.\d{1,2})(?![.,]\d)((?:\s*(?:,|y)\s*[1-7]\.\d{1,2}(?![.,]\d))*)/g, (m, w, b, a, rest, off, all) => {
    const before = all.slice(Math.max(0, off - 60), off);
    const one = (x) => { const id = sec(x, before); return id ? '{{ref:' + id + '}}' : x; };
    return w + (b || '') + one(a) + rest.replace(/[1-7]\.\d{1,2}/g, one);
  });
  // **X.Y**
  s = s.replace(/\*\*([1-7]\.\d{1,2})\*\*/g, (m, a, off, all) => { const id = sec(a, all.slice(Math.max(0, off - 60), off)); return id ? '**{{ref:' + id + '}}**' : m; });
  // (X.Y), (X.Y, ER34), (X.Y y X.Z)
  s = s.replace(/\(([^()]*)\)/g, (m, inner, off, all) => '(' + inner.replace(/(?<![\w.,/:]|cap\. |p\. |v|Cura |firmware |versión |ER)([1-7])\.(\d{1,2})(?![.,]?\d)(?![^\[]*\]\()/g, (mm, a, b, o2) => {
    const before = all.slice(Math.max(0, off - 60), off) + ' ' + inner.slice(0, o2);
    const id = sec(a + '.' + b, before); return id ? '{{ref:' + id + '}}' : mm;
  }) + ')');
  // capítulo N (numeración antigua 1–7)
  s = s.replace(/([Cc]ap[ií]tulos?)\s+([1-7])(?![.\d])((?:\s*(?:,|y)\s*[1-7](?![.\d]))*)/g, (m, w, a, rest) => {
    const one = (x) => '{{ref:' + OLDCH[x] + '}}';
    report('Capítulo antiguo «' + m + '» → ' + OLDCH[a] + ' en ' + sid + ': …' + s.slice(Math.max(0, s.indexOf(m) - 50), s.indexOf(m) + 40));
    return w + ' ' + one(a) + rest.replace(/[1-7]/g, one);
  });
  // Mn → Mn (apartado)
  if (!isTitle) {
    s = s.replace(/\bM(\d{1,2})\b(?!\s*\(\{\{ref)(?!\s*en \{\{ref)(?!\s*—)/g, (m, d) => {
      const id = MSEC['M' + d]; if (!id) { report('Código M sin destino: ' + m + ' en ' + sid); return m; }
      return id === sid ? m : m + ' ({{ref:' + id + '}})';
    });
  }
  // taller → laboratorio
  s = s.replace(/\b([Tt])aller(es)?\b/g, (m, t, pl) => (t === 'T' ? 'L' : 'l') + 'aboratorio' + (pl ? 's' : ''));
  if (s !== orig) report('Remapeo ' + sid + ': ' + orig.slice(0, 140).replace(/\n/g, ' ') + '  ⇒  ' + s.slice(0, 160).replace(/\n/g, ' '));
  return s;
}
function remapDeep(o, sid, key) {
  if (typeof o === 'string') return remapStr(o, sid, key === 'title' || key === 'x_h3');
  if (Array.isArray(o)) return o.map((x) => remapDeep(x, sid, key));
  if (o && typeof o === 'object') {
    for (const k of Object.keys(o)) {
      if (['t', 'id', 'old', 'code', 'k', 'w', 'keys', 'src', '_old', 'file', 'url', 'size', 'cols', 'level'].includes(k)) {
        if (k === 'src' && Array.isArray(o.src)) o.src = o.src.map((x) => (Array.isArray(x) ? [remapStr(x[0], sid, true), x[1]] : x));
        continue;
      }
      o[k] = remapDeep(o[k], sid, o.t === 'h3' && k === 'x' ? 'x_h3' : k);
    }
  }
  return o;
}
chapters.forEach((c) => c.secs.forEach((s) => s.blocks.forEach((b) => { if (b._old && !remapped.has(b)) { remapped.add(b); remapDeep(b, s.id); } })));

/* ------------------------------------------------------------- 5. imágenes */
const FOT = fotos.all();
for (const f of Object.values(L.S.figs)) {
  const sub = f.kind === 'captura' ? 'cura/' : f.kind === 'esquema' ? 'diagramas/' : 'fotos/';
  const cred = f.credit || (f.kind === 'esquema' ? 'Esquema de elaboración propia.' : f.kind === 'captura' ? 'Captura propia de UltiMaker Cura 5.1.0 (software LGPLv3).' : '');
  FOT['fig.' + f.id] = { k: 'fig.' + f.id, src: fotos.figSrc(f.file), out: sub + f.file, cap: f.caption, tipo: f.kind, credito: cred, url: f.url || '' };
}
for (const [k, v] of Object.entries(FOT)) v.out = v.out.replace(/\.jpeg$/i, '.jpg');
chapters.forEach((c) => { if (!FOT[c.portada]) report('Portada inexistente cap. ' + c.n + ': ' + c.portada); });

/* ------------------------------------------------------------- 6. renderers */
const ICONS = (() => { const code = fs.readFileSync(path.join(WEB, 'js', 'icons.js'), 'utf8'); const w = {}; new Function('window', code)(w); return w.S5.icon; })();
function G(mode) {
  const web = mode === 'web';
  return {
    mode, report,
    ico: ICONS,
    numOf: (b, i) => (i == null ? NUM.get(b) : (GALN.get(b) || [])[i]),
    photo: (k) => FOT[k],
    imgPath: (out) => (web ? 'assets/images/' : '../../02_Prototipo_Navegable/assets/images/') + out,
    xref: (id, t) => {
      if (!id.includes('.')) {
        const n = +id; if (!chapters[n - 1]) { report('Referencia a capítulo inexistente: ' + id); return esc(t || id); }
        return '<a class="xref" href="' + (web ? '#/cap/' + n : '#c-' + n) + '">' + esc(t || id) + '</a>';
      }
      if (!SEC[id]) { report('Referencia a apartado inexistente: ' + id); return esc(t || id); }
      return '<a class="xref" href="' + (web ? '#/cap/' + SEC[id].n + '/' + id : '#s-' + id) + '">' + esc(t || id) + '</a>';
    },
    procRef: (a, t) => { const p = ANCH[a]; if (!p) { report('Procedimiento inexistente ' + a); return esc(t || a); } return '<a class="xref" href="' + (web ? '#/cap/' + SEC[p.sec].n + '/' + p.sec + '?p=' + a : '#' + a) + '">' + esc(t || p.n) + '</a>'; },
    tabRef: (a, t) => { const p = ANCH[a]; if (!p) { report('Tabla inexistente ' + a); return esc(t || a); } return '<a class="xref" href="' + (web ? '#/cap/' + SEC[p.sec].n + '/' + p.sec : '#' + a) + '">' + esc(t || p.n) + '</a>'; },
    figLabel: (id, numOnly) => { const n = FIGFIRST['fig.' + id] || FIGFIRST[id]; if (!n) { report('Figura citada sin número: ' + id); return 'la figura'; } return numOnly ? n.replace('Figura ', '') : n; },
    mod: (ctx, b) => (web ? webMod(b) : require('./modulos_print').render(b, ctx, DATA, PR)),
    check: (ctx, b) => {
      const cl = CHECK[b.id]; if (!cl) { report('Lista inexistente ' + b.id); return ''; }
      const title = b.title || cl.t;
      if (web) return '<div class="module-embed s5-checkwrap"><div class="s5-check" data-check="' + esc(b.id) + '" data-title="' + esc(title) + '"></div></div>';
      return '<div class="chkbox"><h4>' + esc(title) + '</h4><ul class="chk">' + cl.items.map((i) => '<li>' + RW.inl(i) + '</li>').join('') + '</ul></div>';
    },
  };
}
const RW = makeRenderer(G('web'));
const PR = makeRenderer(G('print'));
const MODT = {
  componentes: ['Visor de componentes', 'target', '#/componentes'], 'fichas-componentes': ['Fichas de componentes', 'list', '#/componentes'],
  'fichas-printcores': ['Fichas de print cores', 'nozzle', null], 'fichas-materiales': ['Fichas de materiales', 'spool', '#/materiales'],
  'matriz-materiales': ['Matriz comparativa de materiales', 'grid', '#/materiales'], 'selector-materiales': ['Selector de materiales', 'sliders', '#/materiales'],
  'plan-mantenimiento': ['Plan de mantenimiento', 'wrench', '#/mantenimiento'], calendario: ['Calendario de mantenimiento', 'calendar', '#/mantenimiento'],
  correctivo: ['Catálogo de averías', 'hand', '#/averias'], defectos: ['Biblioteca de defectos', 'eye', '#/defectos'],
  diagnostico: ['Asistente de diagnóstico', 'pulse', '#/diagnostico'], errores: ['Códigos de error', 'alert', '#/errores'],
  accesorios: ['Catálogo de accesorios', 'tag', '#/accesorios'], videos: ['Biblioteca de vídeos', 'video', '#/videos'],
  glosario: ['Glosario', 'hash', null], referencias: ['Referencias', 'link', null], creditos: ['Créditos de las imágenes', 'image', '#/multimedia'],
  registro: ['Registro de mantenimiento', 'list', '#/registro'],
};
function webMod(b) {
  const t = MODT[b.m] || [b.m, 'grid', null];
  return '<div class="module-embed s5-mod"><div class="row" style="justify-content:space-between"><b>' + ICONS(t[1], 'sm') + ' ' + esc(b.title || t[0]) + '</b>' +
    (t[2] ? '<a class="btn sm ghost no-print" href="' + t[2] + '">Abrir en pantalla completa' + ICONS('arrowR', 'sm') + '</a>' : '') + '</div>' +
    (b.nota ? '<p class="small muted">' + RW.inl(b.nota) + '</p>' : '') + '<div data-mod="' + esc(b.m) + '"></div></div>';
}

/* -------------------------------------------------------------- 7. datos */
const TOPIC = {
  instalacion: [5], 'primer-encendido': [5, 6], 'cambio-filamento': [7], 'limpieza-feeders': [8, 15], bowden: [9], 'limpieza-printcore': [10],
  'hot-cold-pull': [10], 'nivelacion-manual': [11], 'nivelacion-activa': [11], 'calibracion-xy': [11], 'limpieza-placa': [15], 'lubricacion-z': [15],
  ejes: [15], cura: [12], 'doble-extrusion': [12], pva: [14], 'air-manager': [22], 'material-station': [22, 7], diagnostico: [17, 19], ventilador: [15], 'cubierta-boquilla': [15],
};
const LANG = { en: 'Inglés', es: 'Español', fr: 'Francés', ja: 'Japonés', nl: 'Neerlandés', de: 'Alemán' };
const videos = VID.map((v) => ({ id: v.id, url: v.url, t: v.title, canal: v.channel, oficial: !!v.official, dur: v.duration || '', lang: LANG[v.language] || v.language,
  topic: v.topic, tema: v.chapter_es, desc: v.desc_es, nota: v.applies_s5_note, caps: TOPIC[v.topic] || [26], lista: /playlist/.test(v.url) }));
const ACC_CAT = { ampliacion: 'Ampliación', impresion: 'Impresión', repuesto: 'Repuesto', herramientas: 'Herramientas y consumibles' };
const ACC_PRIO = { 'esencial-mantenimiento': 'Esencial para mantenimiento', 'repuesto-emergencia': 'Repuesto de emergencia', recomendado: 'Recomendado', 'mejora-opcional': 'Mejora opcional', especializado: 'Especializado' };
const accesorios = ACC.map((a) => ({ id: a.id, n: a.name, fab: a.manufacturer, original: !!a.original, cat: a.category, catT: ACC_CAT[a.category] || a.category,
  prio: a.priority, prioT: ACC_PRIO[a.priority] || a.priority, pn: a.part_number || '', pnSrc: a.part_number_source || '', funcion: a.function_es, beneficios: a.benefits_es || [],
  compat: a.compatibility_es, caract: a.features_es || [], inst: a.install_es || '', dif: a.difficulty || '', precio: a.price || null, buy: a.buy_url || '', doc: a.doc_url || '',
  disp: a.availability || '', notas: a.notes || '' }));
const num = (c) => { const m = /(\d+)/.exec(c); return m ? +m[1] : 99999; };
const errores = ER.errores.slice().sort((a, b) => num(a.c) - num(b.c) || a.c.localeCompare(b.c));

const photosUsed = new Set([...Object.keys(USED_PHOTOS), ...chapters.map((c) => c.portada), ...EQ.vistas.map((v) => v.foto), ...EQ.componentes.map((c) => c.foto).filter(Boolean), 'web.producto', 'web.laboratorio', 'lib.frontal_anotada']);
FL.defectos.forEach((d) => d.foto && photosUsed.add(d.foto));
const photos = {};
[...photosUsed].forEach((k) => { const p = FOT[k]; if (!p) { report('Foto usada pero no inventariada: ' + k); return; } photos[k] = { k, src: 'assets/images/' + p.out, cap: p.cap, tipo: p.tipo, credito: p.credito, url: p.url || '', figs: USED_PHOTOS[k] || [] }; });

const DATA = {
  meta: { titulo: 'ULTIMAKER S5', subtitulo: 'Manual de Operación, Mantenimiento Preventivo, Correctivo y Diagnóstico', org: 'Autoridad del Canal de Panamá', div: 'División de Ingeniería', lab: 'Laboratorio de impresión 3D', autor: CFG.autor, version: CFG.version, fecha: CFG.fecha, url: CFG.url_publicada || '' },
  parts: PARTS, vistas: EQ.vistas, componentes: EQ.componentes, printcores: EQ.printcores, materiales: EQ.materiales, aplicaciones: EQ.aplicaciones, fuentesMateriales: EQ.fuentesMateriales,
  frecuencias: MT.frecuencias, actividades: MT.actividades, checklists: MT.checklists,
  errores, arboles: DG.arboles, defectos: FL.defectos, correctivo: FL.correctivo, accesorios, videos, glosario: RF.glosario, referencias: RF.referencias, fechaRef: RF.FECHA,
  photos, pendientes: PEND.map((p) => ({ code: p.code, cap: p.cap, sec: p.sec, what: p.what, frame: p.frame || '', comp: p.comp || '', visible: p.visible || '', when: p.when || '' })),
};

/* ------------------------------------------------- 8. HTML de los capítulos */
const webChapters = chapters.map((c) => ({
  n: c.n, id: c.id, icon: c.icon, nivel: c.nivel, portada: c.portada, titulo: c.titulo, resumen: c.resumen, part: c.part,
  secs: c.secs.map((s) => { const ctx = { n: c.n, sec: s.id }; return { id: s.id, t: s.t, html: s.blocks.map((b) => RW.block(ctx, b)).join('\n') }; }),
}));
// Procedimientos para el modo paso a paso
chapters.forEach((c) => c.secs.forEach((s) => s.blocks.forEach((b) => {
  if (b.t !== 'proc') return; const o = NUM.get(b);
  PROCS[o.anchor] = { num: o.num, code: b.code || '', title: strip(b.title), sec: s.id, n: c.n, when: RW.inl(b.when), tools: RW.inl(b.tools), pre: RW.inl(b.pre), result: RW.inl(b.result), ifnot: RW.inl(b.ifnot),
    steps: b.steps.filter((x) => x.x).map((x) => RW.inl(x.x) + (x.sub ? '<ul>' + x.sub.map((y) => '<li>' + RW.inl(y) + '</li>').join('') + '</ul>' : '')) };
})));
DATA.procs = PROCS;

/* --------------------------------------------- 9. índice de búsqueda */
const plain = (h) => h.replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, ' ').trim();
const SEARCH = [];
webChapters.forEach((c) => {
  SEARCH.push({ g: 'Capítulos', icon: c.icon, t: c.n + '. ' + c.titulo, s: c.resumen, href: '#/cap/' + c.n, k: c.titulo + ' ' + c.resumen });
  c.secs.forEach((s) => SEARCH.push({ g: 'Apartados', icon: 'file', t: s.id + ' ' + s.t, s: 'Cap. ' + c.n + ' · ' + c.titulo, href: '#/cap/' + c.n + '/' + s.id, k: s.t + ' ' + plain(s.html).slice(0, 4000) }));
});
Object.entries(PROCS).forEach(([a, p]) => SEARCH.push({ g: 'Procedimientos', icon: 'wrench', t: p.num.replace('Procedimiento ', 'Proc. ') + (p.code ? ' (' + p.code + ')' : '') + ' — ' + p.title, s: 'Apartado ' + p.sec, href: '#/cap/' + p.n + '/' + p.sec + '?p=' + a, k: p.title + ' ' + p.code }));
errores.forEach((e) => SEARCH.push({ g: 'Códigos de error', icon: 'alert', t: e.c + ' — ' + e.msg, s: e.en, href: '#/errores?q=' + encodeURIComponent(e.c), k: e.c + ' ' + e.msg + ' ' + e.en + ' ' + e.causa }));
FL.defectos.forEach((d) => SEARCH.push({ g: 'Defectos de impresión', icon: 'eye', t: d.n, s: d.sintoma, href: '#/defectos?d=' + d.id, k: d.n + ' ' + d.sintoma + ' ' + d.causas.join(' ') }));
FL.correctivo.forEach((d) => SEARCH.push({ g: 'Averías', icon: 'hand', t: d.t, s: d.sintoma, href: '#/averias?a=' + d.id, k: d.t + ' ' + d.sintoma + ' ' + d.causas.join(' ') }));
DG.arboles.forEach((a) => SEARCH.push({ g: 'Diagnóstico', icon: 'pulse', t: a.t, s: 'Asistente de diagnóstico', href: '#/diagnostico/' + a.id, k: a.t + ' ' + Object.values(a.nodes).map((n) => n.q || n.fin).join(' ') }));
EQ.componentes.forEach((c) => SEARCH.push({ g: 'Componentes', icon: 'target', t: c.nombre, s: c.ubicacion, href: '#/componentes?c=' + c.id, k: c.nombre + ' ' + c.funcion }));
EQ.materiales.forEach((m) => SEARCH.push({ g: 'Materiales', icon: 'spool', t: m.n, s: m.desc, href: '#/materiales?m=' + m.id, k: m.n + ' ' + m.desc + ' ' + m.usos }));
MT.actividades.forEach((a) => SEARCH.push({ g: 'Mantenimiento', icon: 'calendar', t: a.act, s: a.comp + ' · ' + a.f, href: '#/mantenimiento?a=' + a.id, k: a.act + ' ' + a.comp + ' ' + a.id }));
accesorios.forEach((a) => SEARCH.push({ g: 'Accesorios', icon: 'tag', t: a.n, s: a.catT + (a.pn ? ' · ' + a.pn : ''), href: '#/accesorios?q=' + encodeURIComponent(a.n), k: a.n + ' ' + a.pn + ' ' + a.funcion }));
videos.forEach((v) => SEARCH.push({ g: 'Vídeos', icon: 'video', t: v.t, s: v.canal + ' · ' + v.lang, href: '#/videos?v=' + v.id, k: v.t + ' ' + v.tema + ' ' + v.desc }));
RF.glosario.forEach((g) => SEARCH.push({ g: 'Glosario', icon: 'hash', t: g.t, s: g.en, href: '#/cap/27/27.1?q=' + encodeURIComponent(g.t), k: g.t + ' ' + g.en + ' ' + g.d }));

/* --------------------------------------------- 10. escritura de la web */
const wjs = (name, varname, obj) => fs.writeFileSync(path.join(WEB, 'data', name), '/* Generado por Fuente_Editable/generar.js. No editar a mano. */\nwindow.S5 = window.S5 || {};\n' + varname + ' = ' + JSON.stringify(obj) + ';\n');
const wjson = (name, obj) => fs.writeFileSync(path.join(WEB, 'data', name), JSON.stringify(obj, null, 1));
fs.mkdirSync(path.join(WEB, 'data'), { recursive: true });
wjs('chapters.js', 'S5.chapters', webChapters);
wjs('modules.js', 'S5.data', DATA);
wjs('search-index.js', 'S5.searchData', SEARCH);
wjson('chapters.json', webChapters.map((c) => Object.assign({}, c, { secs: c.secs.map((s) => ({ id: s.id, t: s.t, texto: plain(s.html) })) })));
wjson('errores.json', errores); wjson('materiales.json', { materiales: EQ.materiales, printcores: EQ.printcores, aplicaciones: EQ.aplicaciones });
wjson('accesorios.json', accesorios); wjson('mantenimiento.json', { frecuencias: MT.frecuencias, actividades: MT.actividades, checklists: MT.checklists });
wjson('referencias.json', RF.referencias); wjson('componentes.json', { vistas: EQ.vistas, componentes: EQ.componentes });
wjson('diagnostico.json', DG.arboles); wjson('defectos.json', FL.defectos); wjson('correctivo.json', FL.correctivo); wjson('videos.json', videos);
wjson('fotos.json', photos); wjson('glosario.json', RF.glosario); wjson('busqueda.json', SEARCH); wjson('pendientes.json', DATA.pendientes);

/* --------------------------------------------- 11. HTML de impresión */
const printChapters = chapters.map((c) => ({ c, secs: c.secs.map((s) => ({ s, html: s.blocks.map((b) => PR.block({ n: c.n, sec: s.id }, b)).join('\n') })) }));
const html = require('./plantilla_pdf').documento({ chapters: printChapters, PARTS, DATA, CFG, FOT, PR, esc });
fs.writeFileSync(path.join(FE, 'manual_s5_impresion.html'), html);

/* --------------------------------------------- 12. imágenes optimizadas */
const manifest = [];
const needImg = new Set([...photosUsed, ...Object.keys(USED_PHOTOS)]);
needImg.forEach((k) => {
  const p = FOT[k]; if (!p) return;
  const src = path.join(ROOT, p.src);
  if (!fs.existsSync(src)) { report('Imagen de origen inexistente: ' + p.src); return; }
  manifest.push({ src, out: path.join(WEB, 'assets', 'images', p.out), max: /^cura\//.test(p.out) ? 1800 : 1600 });
});
fs.writeFileSync(path.join(FE, '_imagenes.json'), JSON.stringify(manifest, null, 1));
if (!process.argv.includes('--sin-imagenes')) {
  const r = cp.spawnSync('py', ['-I', path.join(FE, 'optimizar_imagenes.py'), path.join(FE, '_imagenes.json')], { encoding: 'utf8' });
  if (r.status !== 0) { console.error(r.stdout, r.stderr); throw new Error('Falló la optimización de imágenes'); }
  process.stdout.write(r.stdout);
}

/* --------------------------------------------- 13. fotografías pendientes */
const pendMd = ['# Fotografías pendientes del laboratorio', '', 'Manual UltiMaker S5 · v' + CFG.version + ' · generado el ' + CFG.fecha + '.', '',
  'Cada fila corresponde a un espacio reservado en el manual (código **FP-nn**). Al tomar la foto, guárdela en `03_Recursos_Visuales/Fotografias/Laboratorio/` con el nombre `FP-nn.jpg` y siga la `Guia_Actualizacion.md` para sustituir el espacio reservado.', '',
  '| Código | Apartado | Qué fotografiar | Encuadre | Componente | Debe verse | Momento |', '|---|---|---|---|---|---|---|',
  ...PEND.map((p) => '| ' + [p.code, p.sec + ' ' + SEC[p.sec].t, strip(p.what), strip(p.frame || ''), strip(p.comp || ''), strip(p.visible || ''), strip(p.when || '')].map((x) => String(x).replace(/\|/g, '/')).join(' | ') + ' |'), ''];
fs.mkdirSync(DOCS, { recursive: true });
fs.writeFileSync(path.join(DOCS, 'Fotografias_Pendientes.md'), pendMd.join('\n'));

/* --------------------------------------------- 14. informe */
fs.writeFileSync(path.join(FE, '_informe_generacion.txt'), LOG.join('\n') + '\n');
const avisos = LOG.filter((l) => !/^Remapeo |^Capítulo antiguo/.test(l));
console.log('Capítulos: %d · apartados: %d · procedimientos: %d · tablas numeradas: %d · figuras: %d · pendientes: %d · fotos usadas: %d',
  chapters.length, Object.keys(SEC).length, Object.keys(PROCS).length, Object.keys(ANCH).filter((x) => x.startsWith("t-")).length,
  Object.values(USED_PHOTOS).reduce((a, x) => a + x.length, 0), PEND.length, Object.keys(photos).length);
console.log('Remapeos: %d · avisos: %d (ver _informe_generacion.txt)', LOG.length - avisos.length, avisos.length);
avisos.slice(0, 60).forEach((a) => console.log('  ! ' + a));
