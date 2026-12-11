// Assemble the UltiMaker S5 manual
const fs = require('fs');
const path = require('path');
const L = require('./lib');
const { d, C, S, P, small, spacer, cell, bd, allB, NB } = L;
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, WidthType, AlignmentType, LevelFormat,
  PageOrientation, Header, Footer, PageNumber, TableOfContents, BorderStyle, VerticalAlign,
} = d;
const R = require('./refs');
const A = require('./content_a');
const B = require('./content_b');
const Cc = require('./content_c');

const FIG = path.join(__dirname, '..', 'work', 'fig');
const TITLE = 'Manual de uso, mantenimiento y solución de problemas de la UltiMaker S5';

function cover() {
  const [pw, ph] = JSON.parse(fs.readFileSync(path.join(__dirname, 'dims.json'), 'utf8'))['foto_portada.jpg'];
  const wIn = 4.2; const wpx = Math.round(wIn * 96); const hpx = Math.round(wpx * ph / pw);
  const lw = 2500; const vw = S.W - lw;
  const fields = [
    ['Institución', '[Escriba el nombre de la institución]'],
    ['Departamento', '[Escriba el departamento o taller]'],
    ['Elaborado por', '[Escriba el nombre de quien elabora o revisa]'],
    ['Fecha', '[Seleccione la fecha]'],
    ['Versión', '[Escriba la versión del documento, p. ej. 1.0]'],
  ];
  const fb = { top: bd('BFC8D2', 4), bottom: bd('BFC8D2', 4), left: NB, right: NB };
  const rows = fields.map(([k, v]) => new TableRow({
    cantSplit: true,
    children: [
      cell(k, lw, { fill: C.light, borders: fb, vAlign: VerticalAlign.CENTER, base: { size: 20, bold: true, color: C.navy } }),
      cell(v, vw, { borders: fb, vAlign: VerticalAlign.CENTER, base: { size: 20, color: '7F7F7F' } }),
    ],
  }));
  return [
    new Paragraph({ spacing: { before: 0, after: 80 }, children: [new TextRun({ text: 'MANUAL TÉCNICO DE TALLER', bold: true, color: C.teal, size: 20, characterSpacing: 40 })] }),
    new Paragraph({ spacing: { after: 120, line: 240 }, children: [new TextRun({ text: TITLE, bold: true, color: C.navy, size: 50 })] }),
    new Paragraph({
      spacing: { after: 200 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 18, color: C.navy, space: 6 } },
      children: [new TextRun({ text: 'Modelo: UltiMaker S5 (versiones R1 y R2) · Impresora 3D FFF de doble extrusión Bowden · Filamento de 2,85 mm', color: C.grey, size: 22 })],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER, spacing: { before: 120, after: 40 },
      children: [new ImageRun({ type: 'jpg', data: fs.readFileSync(path.join(FIG, 'foto_portada.jpg')), transformation: { width: wpx, height: hpx }, altText: { title: 'UltiMaker S5', description: 'Fotografía de una impresora UltiMaker S5 en una feria (formnext 2018).', name: 'portada' } })],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER, spacing: { after: 220 },
      children: L.runs(`Foto de referencia: UltiMaker S5 en formnext 2018. ${R.CR.fmn} — [fuente](${R.URL.fmn})`, { size: 15, color: C.grey }),
    }),
    new Table({ width: { size: S.W, type: WidthType.DXA }, columnWidths: [lw, vw], rows }),
    new Paragraph({ spacing: { before: 100 }, children: [new TextRun({ text: 'Haga clic en cada campo para completarlo. El índice se actualiza con clic derecho → Actualizar campos.', italics: true, size: 16, color: C.grey })] }),
  ];
}

function tocBlock() {
  return [
    new Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, children: [new TextRun({ text: 'Contenido', bold: true, color: C.navy, size: 36 })] }),
    new TableOfContents('Contenido', { hyperlink: true, headingStyleRange: '1-2' }),
  ];
}

function header() {
  return new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: 'BFC8D2', space: 4 } }, children: [new TextRun({ text: 'Manual de la UltiMaker S5 — Uso, mantenimiento y diagnóstico', size: 16, color: C.grey })] })] });
}
function footer() {
  return new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ size: 17, color: C.grey, children: ['Página ', PageNumber.CURRENT, ' de ', PageNumber.TOTAL_PAGES] })] })] });
}
const emptyHF = () => ({ headers: { default: new Header({ children: [new Paragraph('')] }) }, footers: { default: new Footer({ children: [new Paragraph('')] }) } });

const PORTRAIT = { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1300, left: 1440, right: 1440, header: 600, footer: 560 } } };
const LANDSCAPE = { page: { size: { width: 12240, height: 15840, orientation: PageOrientation.LANDSCAPE }, margin: { top: 1080, bottom: 1080, left: 1080, right: 1080, header: 500, footer: 480 } } };

const flat = (a) => a.flat(Infinity);

function build(prev) {
  L.reset(prev);
  const sCover = flat(cover());
  const s1 = flat([A.intro(), tocBlock(), A.quickGuide(), A.ch1(), A.ch2(), B.ch3a()]);
  S.width = S.WL;
  const s2 = flat([B.ch3table()]);
  S.width = S.W;
  const s3 = flat([B.ch3b(), B.ch4(), B.ch5(), Cc.ch6(), Cc.ch7(), Cc.refs()]);
  return { sCover, s1, s2, s3 };
}

build({});
const nums = { ...S.figNums };
const { sCover, s1, s2, s3 } = build(nums);
console.log('figures:', S.figs.length);

const hf = { headers: { default: header() }, footers: { default: footer() } };
const doc = new Document({
  title: TITLE,
  description: 'Manual de taller de la impresora 3D UltiMaker S5',
  creator: 'Manual de taller UltiMaker S5',
  styles: {
    default: { document: { run: { font: 'Calibri', size: 22 }, paragraph: { spacing: { after: 120, line: 264 } } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 36, bold: true, color: C.navy }, paragraph: { spacing: { before: 120, after: 200 }, keepNext: true, keepLines: true, outlineLevel: 0, border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: C.teal, space: 4 } } } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 28, bold: true, color: C.navy }, paragraph: { spacing: { before: 300, after: 120 }, keepNext: true, keepLines: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'Calibri', size: 24, bold: true, color: C.teal }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, keepLines: true, outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: 'bul', levels: [
        { level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 240 } }, run: { color: C.teal } } },
        { level: 1, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 800, hanging: 240 } }, run: { color: C.teal } } },
      ] },
      { reference: 'steps', levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 440, hanging: 440 } }, run: { bold: true, color: C.navy } } },
      ] },
    ],
  },
  features: { updateFields: false },
  sections: [
    { properties: { ...PORTRAIT }, ...emptyHF(), children: sCover },
    { properties: { ...PORTRAIT }, ...hf, children: s1 },
    { properties: { ...LANDSCAPE }, ...hf, children: s2 },
    { properties: { ...PORTRAIT }, ...hf, children: s3 },
  ],
});

Packer.toBuffer(doc).then((buf) => {
  const out = path.join(__dirname, 'out.docx');
  fs.writeFileSync(out, buf);
  console.log('written', out, buf.length);
});
