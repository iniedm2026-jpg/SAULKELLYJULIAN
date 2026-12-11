import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
R = [
    ("function cellParas(content, base = {}) {", "function cellParas(content, base = {}, kn = false) {"),
    ("? new Paragraph({ numbering: { reference: 'bul', level: 0 }, children: runs(s.slice(2), base), spacing: { after: 30, line: 240 } })\n      : new Paragraph({ children: runs(s, base), spacing: { after: 40, line: 240 } })));",
     "? new Paragraph({ numbering: { reference: 'bul', level: 0 }, children: runs(s.slice(2), base), spacing: { after: 30, line: 240 }, keepNext: kn })\n      : new Paragraph({ children: runs(s, base), spacing: { after: 40, line: 240 }, keepNext: kn })));"),
    ("return String(content).split('\\n').map((s) => new Paragraph({ children: runs(s, base), spacing: { after: 40, line: 240 } }));",
     "return String(content).split('\\n').map((s) => new Paragraph({ children: runs(s, base), spacing: { after: 40, line: 240 }, keepNext: kn }));"),
    ("children: cellParas(content, opts.base || { size: opts.size || 19 }),", "children: cellParas(content, opts.base || { size: opts.size || 19 }, !!opts.keepNext),"),
    ("const lab = (t) => cell(t, lw, { fill: C.light, base: { size: 19, bold: true, color: C.navy } });\n  const val = (t) => cell(t, vw, { base: { size: 19 } });",
     "const lab = (t, kn = true) => cell(t, lw, { fill: C.light, keepNext: kn, base: { size: 19, bold: true, color: C.navy } });\n  const val = (t, kn = true) => cell(t, vw, { keepNext: kn, base: { size: 19 } });"),
    (".map((r) => new TableRow({ cantSplit: true, children: [lab(r[0]), val(r[1])] }));",
     ".map((r, i, a) => new TableRow({ cantSplit: true, children: [lab(r[0], i < a.length - 1), val(r[1], i < a.length - 1)] }));"),
    ("if (o.result) rr.push(new TableRow({ cantSplit: true, children: [cell('Resultado esperado', lw, { fill: C.tipBg, base: { size: 19, bold: true, color: C.tipBd } }), val(o.result)] }));",
     "if (o.result) rr.push(new TableRow({ cantSplit: true, children: [cell('Resultado esperado', lw, { fill: C.tipBg, keepNext: !!o.ifnot, base: { size: 19, bold: true, color: C.tipBd } }), val(o.result, !!o.ifnot)] }));"),
    ("if (o.ifnot) rr.push(new TableRow({ cantSplit: true, children: [cell('Si el resultado no es el esperado, revise', lw, { fill: C.warnBg, base: { size: 19, bold: true, color: C.warnTx } }), val(o.ifnot)] }));",
     "if (o.ifnot) rr.push(new TableRow({ cantSplit: true, children: [cell('Si el resultado no es el esperado, revise', lw, { fill: C.warnBg, base: { size: 19, bold: true, color: C.warnTx } }), val(o.ifnot, false)] }));"),
]
for a, b in R:
    if a not in s:
        print('MISSING', a[:80]); continue
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('done')
