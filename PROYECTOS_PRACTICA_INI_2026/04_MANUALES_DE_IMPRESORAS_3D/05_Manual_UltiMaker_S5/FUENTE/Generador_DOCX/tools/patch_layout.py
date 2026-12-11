import sys, os
B = sys.argv[1]

def patch(fn, R):
    p = os.path.join(B, fn)
    s = open(p, encoding='utf-8').read()
    for a, b in R:
        n = s.count(a)
        if n != 1:
            print('COUNT', n, fn, a[:70]); continue
        s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
    print('ok', fn)

patch('lib.js', [
    # H2 with optional page break
    ("function H2(text) { return new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(text)] }); }",
     "function H2(text, opts = {}) { return new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(text)], pageBreakBefore: !!opts.pageBreak }); }"),
    # dataTable: keep small tables (or opts.keep) on one page
    ("  const size = opts.size || 18;\n  const hdr = new TableRow({\n    tableHeader: true, cantSplit: true,\n    children: headers.map((h, i) => cell(h, widths[i], { fill: C.navy, base: { size, bold: true, color: 'FFFFFF' } })),",
     "  const size = opts.size || 18;\n  const kt = opts.keep !== undefined ? !!opts.keep : rows.length <= 10;\n  const hdr = new TableRow({\n    tableHeader: true, cantSplit: true,\n    children: headers.map((h, i) => cell(h, widths[i], { fill: C.navy, keepNext: kt, base: { size, bold: true, color: 'FFFFFF' } })),"),
    ("      fill: (opts.firstColFill && i === 0) ? C.light : (ri % 2 === 1 && opts.zebra !== false ? 'F7F9FB' : undefined),\n      base:",
     "      fill: (opts.firstColFill && i === 0) ? C.light : (ri % 2 === 1 && opts.zebra !== false ? 'F7F9FB' : undefined),\n      keepNext: kt && ri < rows.length - 1,\n      base:"),
    # proc: keep the last step with the result table
    ("  out.push(...steps(o.steps));",
     "  const st = o.steps.slice();\n  if (o.result && st.length) {\n    const li = st.length - 1; const it = st[li];\n    if (typeof it === 'string') st[li] = { t: it, keepNext: true };\n    else if (it && it.t && !Array.isArray(it.sub)) st[li] = { ...it, keepNext: true };\n  }\n  out.push(...steps(st));"),
])

patch('content_c.js', [
    ("    H2('6.5 Registro de mantenimiento'),", "    H2('6.5 Registro de mantenimiento', { pageBreak: true }),"),
    ("      Array.from({ length: 18 }, () => ['', '', '', '', '']),\n      [1300, 1400, 1900, 1700, 3060], { title: 'Registro de mantenimiento', zebra: false, size: 20 }),",
     "      Array.from({ length: 21 }, () => ['', '', '', '', '']),\n      [1300, 1400, 1900, 1700, 3060], { title: 'Registro de mantenimiento', zebra: false, size: 20, keep: true }),"),
    ("      Array.from({ length: 12 }, () => ['', '', '', '', '', '', '']),\n      [1000, 1500, 1100, 1000, 1300, 900, 2560], { title: 'Registro de fallos', zebra: false, size: 17 }),",
     "      Array.from({ length: 10 }, () => ['', '', '', '', '', '', '']),\n      [1000, 1500, 1100, 1000, 1300, 900, 2560], { title: 'Registro de fallos', zebra: false, size: 17, keep: true }),"),
])

patch('content_b.js', [
    ("      { size: 15, title: 'Materiales UltiMaker y compuestos abrasivos compatibles con la S5', firstColFill: true },",
     "      { size: 16, title: 'Materiales UltiMaker y compuestos abrasivos compatibles con la S5', firstColFill: true },"),
])

patch('refs.js', [
    ("31st_MXG_innovates_through_3D_printing_(7346192).jpg", "31st_MXG_innovates_through_3D_printing_%287346192%29.jpg"),
    ("31st_MXG_innovates_through_3D_printing_(7346193).jpg", "31st_MXG_innovates_through_3D_printing_%287346193%29.jpg"),
    ("Le_French_POC_(Miribel)_imprimante_3D_(septembre_2022).JPG", "Le_French_POC_%28Miribel%29_imprimante_3D_%28septembre_2022%29.JPG"),
])
