// Helpers for the UltiMaker S5 manual (docx-js v9)
const fs = require('fs');
const path = require('path');
const d = require('docx');
const {
  Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType,
  AlignmentType, HeadingLevel, ExternalHyperlink, VerticalAlign, PageBreak,
} = d;

const FIG = path.join(__dirname, '..', 'work', 'fig');
const DIMS = JSON.parse(fs.readFileSync(path.join(__dirname, 'dims.json'), 'utf8'));

const C = {
  navy: '1F3A5F', teal: '2A7F8E', grey: '595959', light: 'E8EEF5', link: '0563C1',
  warnBg: 'FFF4D6', warnBd: 'E0A100', warnTx: '7A5600',
  dangBg: 'FDECEA', dangBd: 'C62828',
  infoBg: 'E8F1FA', infoBd: '1565C0',
  tipBg: 'EAF5EA', tipBd: '2E7D32',
};

const S = {
  W: 9360,            // portrait text width (Letter, 1" margins)
  WL: 13680,          // landscape text width (Letter, 1.08" margins)
  width: 9360,
  stepInstance: 0,
  bulInstance: 0,
  chapter: 0,
  figInChapter: 0,
  figs: [],           // {num, id, caption, kind, credit, url}
  figNums: {},        // id -> num (from previous pass)
  tabInChapter: 0,
};

function reset(prevFigNums) {
  S.stepInstance = 0; S.bulInstance = 0; S.chapter = 0; S.figInChapter = 0; S.figs = []; S.tabInChapter = 0;
  S.figNums = prevFigNums || {};
  S.width = S.W;
}

// ---------- inline markup: **bold**, [text](url) ----------
function runs(text, base = {}) {
  if (Array.isArray(text)) return text;
  const out = [];
  const re = /(\*\*[^*]+\*\*|\[[^\]]+\]\([^)\s]+\))/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const tok = m[0];
    if (tok.startsWith('**')) {
      out.push(new TextRun({ text: tok.slice(2, -2), ...base, bold: true }));
    } else {
      const mm = /^\[([^\]]+)\]\(([^)\s]+)\)$/.exec(tok);
      out.push(new ExternalHyperlink({
        link: mm[2],
        children: [new TextRun({ text: mm[1], ...base, color: C.link, underline: { type: 'single', color: C.link } })],
      }));
    }
    last = m.index + tok.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

function P(text, opts = {}) {
  const { size, color, italics, bold, align, keepNext, after = 120, before = 0, indent } = opts;
  const base = {};
  if (size) base.size = size;
  if (color) base.color = color;
  if (italics) base.italics = true;
  if (bold) base.bold = true;
  return new Paragraph({
    children: runs(text, base),
    alignment: align,
    keepNext: !!keepNext,
    keepLines: !!opts.keepLines,
    spacing: { after, before, line: opts.line || 264 },
    indent,
  });
}

function small(text, opts = {}) { return P(text, { size: 17, color: C.grey, after: 120, ...opts }); }
function spacer(after = 60) { return new Paragraph({ children: [], spacing: { after, before: 0, line: 120 } }); }
function pageBreak() { return new Paragraph({ children: [new PageBreak()] }); }

function H1(text, opts = {}) {
  if (opts.chapter) { S.chapter = opts.chapter; S.figInChapter = 0; S.tabInChapter = 0; }
  return new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(text)], pageBreakBefore: opts.pageBreak !== false });
}
function H2(text, opts = {}) { return new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(text)], pageBreakBefore: !!opts.pageBreak }); }
function H3(text) { return new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(text)] }); }

// ---------- lists ----------
function bullets(items, opts = {}) {
  return items.map((t) => new Paragraph({
    numbering: { reference: 'bul', level: opts.level || 0 },
    children: runs(t, opts.size ? { size: opts.size } : {}),
    spacing: { after: 60, line: 252 },
    keepNext: !!opts.keepNext,
  }));
}

// steps: array of strings or objects:
//   {t:'text', sub:['bullet', ...]}, {warn:..}, {danger:..}, {info:..}, {tip:..}, {fig:[...figure args]}, {pend:{...}}
function steps(list) {
  S.stepInstance += 1;
  const inst = S.stepInstance;
  const out = [];
  for (const it of list) {
    if (typeof it === 'string' || it.t) {
      const t = typeof it === 'string' ? it : it.t;
      out.push(new Paragraph({
        numbering: { reference: 'steps', level: 0, instance: inst },
        children: runs(t),
        spacing: { after: 80, line: 264 },
        keepNext: !!(it.keepNext),
      }));
      if (typeof it === 'object' && Array.isArray(it.sub)) out.push(...bullets(it.sub, { level: 1 }));
    } else if (it.warn) out.push(...callout('warn', it.title, it.warn));
    else if (it.danger) out.push(...callout('danger', it.title, it.danger));
    else if (it.info) out.push(...callout('info', it.title, it.info));
    else if (it.tip) out.push(...callout('tip', it.title, it.tip));
    else if (it.fig) out.push(...figure(...it.fig));
    else if (it.pend) out.push(...pending(it.pend));
  }
  return out;
}

// ---------- tables ----------
const NB = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
function bd(color = 'BFC8D2', size = 4, style = BorderStyle.SINGLE) { return { style, size, color }; }
function allB(b) { return { top: b, bottom: b, left: b, right: b }; }

function cellParas(content, base = {}, kn = false) {
  if (content === null || content === undefined) content = '';
  if (Array.isArray(content)) {
    // array of strings => paragraphs; strings starting with '- ' => bullet
    return content.map((s) => (s.startsWith('- ')
      ? new Paragraph({ numbering: { reference: 'bul', level: 0 }, children: runs(s.slice(2), base), spacing: { after: 30, line: 240 }, keepNext: kn })
      : new Paragraph({ children: runs(s, base), spacing: { after: 40, line: 240 }, keepNext: kn })));
  }
  return String(content).split('\n').map((s) => new Paragraph({ children: runs(s, base), spacing: { after: 40, line: 240 }, keepNext: kn }));
}

function cell(content, w, opts = {}) {
  return new TableCell({
    width: { size: w, type: WidthType.DXA },
    shading: opts.fill ? { type: ShadingType.CLEAR, fill: opts.fill, color: 'auto' } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    verticalAlign: opts.vAlign || VerticalAlign.TOP,
    borders: opts.borders || allB(bd()),
    columnSpan: opts.span,
    children: cellParas(content, opts.base || { size: opts.size || 19 }, !!opts.keepNext),
  });
}

function dataTable(headers, rows, widths, opts = {}) {
  const W = widths.reduce((a, b) => a + b, 0);
  const size = opts.size || 18;
  const kt = opts.keep !== undefined ? !!opts.keep : rows.length <= 10;
  const hdr = new TableRow({
    tableHeader: true, cantSplit: true,
    children: headers.map((h, i) => cell(h, widths[i], { fill: C.navy, keepNext: kt, base: { size, bold: true, color: 'FFFFFF' } })),
  });
  const body = rows.map((r, ri) => new TableRow({
    cantSplit: opts.cantSplit !== false,
    children: r.map((c, i) => cell(c, widths[i], {
      fill: (opts.firstColFill && i === 0) ? C.light : (ri % 2 === 1 && opts.zebra !== false ? 'F7F9FB' : undefined),
      keepNext: (kt && ri < rows.length - 1) || (!!opts.keepAfter && ri === rows.length - 1),
      base: { size, bold: (opts.firstColBold && i === 0) || undefined },
    })),
  }));
  const out = [];
  if (opts.title) {
    S.tabInChapter += 1;
    out.push(P(`**Tabla ${S.chapter ? S.chapter + '.' : ''}${S.tabInChapter}. ${opts.title}**`, { size: 19, color: C.navy, keepNext: true, after: 60, before: 120 }));
  }
  out.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: widths, rows: [hdr, ...body] }));
  out.push(new Paragraph({ children: [], spacing: { after: opts.after || 120, before: 0, line: 120 }, keepNext: !!opts.keepAfter }));
  return out;
}

// ---------- callouts ----------
const CK = {
  warn: { bg: C.warnBg, bd: C.warnBd, tx: C.warnTx, lab: 'PRECAUCIÓN' },
  danger: { bg: C.dangBg, bd: C.dangBd, tx: C.dangBd, lab: 'PELIGRO' },
  info: { bg: C.infoBg, bd: C.infoBd, tx: C.infoBd, lab: 'NOTA' },
  tip: { bg: C.tipBg, bd: C.tipBd, tx: C.tipBd, lab: 'CONSEJO' },
};
function callout(kind, title, text) {
  const k = CK[kind];
  const W = S.width;
  const lines = Array.isArray(text) ? text : [text];
  const children = [
    new Paragraph({ children: [new TextRun({ text: k.lab + (title ? ' — ' + title : ''), bold: true, color: k.tx, size: 19 })], spacing: { after: 40 }, keepNext: true }),
    ...lines.map((s, i) => (s.startsWith('- ')
      ? new Paragraph({ numbering: { reference: 'bul', level: 0 }, children: runs(s.slice(2), { size: 19 }), spacing: { after: 30, line: 240 } })
      : new Paragraph({ children: runs(s, { size: 19 }), spacing: { after: 40, line: 240 }, keepNext: i < lines.length - 1 }))),
  ];
  return [
    new Table({
      width: { size: W, type: WidthType.DXA }, columnWidths: [W],
      rows: [new TableRow({
        cantSplit: true,
        children: [new TableCell({
          width: { size: W, type: WidthType.DXA },
          shading: { type: ShadingType.CLEAR, fill: k.bg, color: 'auto' },
          margins: { top: 80, bottom: 60, left: 160, right: 120 },
          borders: { left: bd(k.bd, 24), top: bd(k.bd, 4), bottom: bd(k.bd, 4), right: bd(k.bd, 4) },
          children,
        })],
      })],
    }),
    spacer(80),
  ];
}

// ---------- pending photo box ----------
function pending({ what, frame, where }) {
  const W = S.width;
  const b = bd('8C8C8C', 8, BorderStyle.DASHED);
  const children = [
    new Paragraph({ children: [new TextRun({ text: 'TOMA PENDIENTE — fotografía del taller', bold: true, color: '404040', size: 19 })], spacing: { after: 40 }, keepNext: true }),
    new Paragraph({ children: runs('**Qué fotografiar:** ' + what, { size: 18 }), spacing: { after: 30 }, keepNext: true }),
  ];
  if (frame) children.push(new Paragraph({ children: runs('**Encuadre sugerido:** ' + frame, { size: 18 }), spacing: { after: 30 }, keepNext: true }));
  children.push(new Paragraph({ children: runs((where ? where + ' ' : '') + 'Inserte aquí la foto (Insertar → Imágenes), añada flechas si hace falta y borre este recuadro.', { size: 17, italics: true, color: C.grey }), spacing: { after: 0 } }));
  return [
    new Table({
      width: { size: W, type: WidthType.DXA }, columnWidths: [W],
      rows: [new TableRow({ cantSplit: true, children: [new TableCell({ width: { size: W, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: 'F4F4F4', color: 'auto' }, margins: { top: 100, bottom: 100, left: 160, right: 120 }, borders: allB(b), children })] })],
    }),
    spacer(100),
  ];
}

// ---------- figures ----------
const KIND = {
  foto: 'Foto de referencia',
  captura: 'Captura de pantalla real de UltiMaker Cura 5.1.0',
  esquema: 'Esquema explicativo (no es una fotografía)',
};
function figRef(id) { return S.figNums[id] ? `Figura ${S.figNums[id]}` : 'la figura correspondiente'; }

// figure(id, file, widthInches, caption, kind, credit, url)
function figure(id, file, wIn, caption, kind, credit, url) {
  S.figInChapter += 1;
  const num = `${S.chapter}.${S.figInChapter}`;
  S.figNums[id] = num;
  S.figs.push({ num, id, file, caption, kind, credit, url });
  const [pw, ph] = DIMS[file];
  const maxW = (S.width / 1440);
  const w = Math.min(wIn, maxW);
  let wpx = Math.round(w * 96);
  let hpx = Math.round(wpx * ph / pw);
  const maxH = 6.3 * 96;
  if (hpx > maxH) { hpx = Math.round(maxH); wpx = Math.round(hpx * pw / ph); }
  const ext = file.endsWith('.png') ? 'png' : 'jpg';
  const img = new Paragraph({
    alignment: AlignmentType.CENTER, keepNext: true, keepLines: true, spacing: { before: 120, after: 40 },
    children: [new ImageRun({ type: ext, data: fs.readFileSync(path.join(FIG, file)), transformation: { width: wpx, height: hpx }, altText: { title: caption, description: caption, name: id } })],
  });
  const cap = new Paragraph({
    alignment: AlignmentType.CENTER, keepNext: true, spacing: { after: 20 },
    children: [new TextRun({ text: `Figura ${num}. `, bold: true, color: C.navy, size: 18 }), ...runs(caption, { size: 18, color: '262626' })],
  });
  const creditRuns = [new TextRun({ text: `[${KIND[kind]}] `, size: 15, color: C.teal, bold: true })];
  creditRuns.push(...runs(credit + (url ? ` — [fuente](${url})` : ''), { size: 15, color: C.grey }));
  const cr = new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 }, children: creditRuns });
  return [img, cap, cr];
}

// ---------- procedure template ----------
// proc({title, when, tools, pre, steps, result, ifnot, src:[[text,url],...], note})
function proc(o) {
  const out = [H3(o.title)];
  if (o.intro) out.push(P(o.intro));
  const W = S.width; const lw = 2300; const vw = W - lw;
  const lab = (t, kn = true) => cell(t, lw, { fill: C.light, keepNext: kn, base: { size: 19, bold: true, color: C.navy } });
  const val = (t, kn = true) => cell(t, vw, { keepNext: kn, base: { size: 19 } });
  const rows = [['Cuándo hacerlo', o.when], ['Herramientas y consumibles', o.tools], ['Condiciones previas', o.pre]]
    .filter((r) => r[1])
    .map((r, i, a) => new TableRow({ cantSplit: true, children: [lab(r[0], i < a.length - 1), val(r[1], i < a.length - 1)] }));
  out.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [lw, vw], rows }));
  out.push(spacer(80));
  out.push(P('**Pasos**', { color: C.navy, keepNext: true, after: 60 }));
  const st = o.steps.slice();
  if (o.result && st.length) {
    const li = st.length - 1; const it = st[li];
    if (typeof it === 'string') st[li] = { t: it, keepNext: true };
    else if (it && it.t && !Array.isArray(it.sub)) st[li] = { ...it, keepNext: true };
  }
  out.push(...steps(st));
  const rr = [];
  if (o.result) rr.push(new TableRow({ cantSplit: true, children: [cell('Resultado esperado', lw, { fill: C.tipBg, keepNext: !!(o.ifnot || o.src), base: { size: 19, bold: true, color: C.tipBd } }), val(o.result, !!(o.ifnot || o.src))] }));
  if (o.ifnot) rr.push(new TableRow({ cantSplit: true, children: [cell('Si el resultado no es el esperado, revise', lw, { fill: C.warnBg, keepNext: !!o.src, base: { size: 19, bold: true, color: C.warnTx } }), val(o.ifnot, !!o.src)] }));
  if (rr.length) { out.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [lw, vw], rows: rr })); out.push(new Paragraph({ children: [], spacing: { after: 80, before: 0, line: 120 }, keepNext: !!o.src })); }
  if (o.src) out.push(small('Fuente: ' + o.src.map(([t, u]) => `[${t}](${u})`).join(' · ')));
  return out;
}

// support article URL
const KB = (id) => `https://support.ultimaker.com/articles/Knowledge/${id}`;

module.exports = { d, C, S, reset, runs, P, small, spacer, pageBreak, H1, H2, H3, bullets, steps, dataTable, cell, callout, pending, figure, figRef, proc, KB, bd, allB, NB };
