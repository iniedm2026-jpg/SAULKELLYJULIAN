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
    # proc: keep the result table with its "Fuente" line
    ("cell('Resultado esperado', lw, { fill: C.tipBg, keepNext: !!o.ifnot, base: { size: 19, bold: true, color: C.tipBd } }), val(o.result, !!o.ifnot)",
     "cell('Resultado esperado', lw, { fill: C.tipBg, keepNext: !!(o.ifnot || o.src), base: { size: 19, bold: true, color: C.tipBd } }), val(o.result, !!(o.ifnot || o.src))"),
    ("cell('Si el resultado no es el esperado, revise', lw, { fill: C.warnBg, base: { size: 19, bold: true, color: C.warnTx } }), val(o.ifnot, false)",
     "cell('Si el resultado no es el esperado, revise', lw, { fill: C.warnBg, keepNext: !!o.src, base: { size: 19, bold: true, color: C.warnTx } }), val(o.ifnot, !!o.src)"),
    ("rows: rr })); out.push(spacer(80)); }",
     "rows: rr })); out.push(new Paragraph({ children: [], spacing: { after: 80, before: 0, line: 120 }, keepNext: !!o.src })); }"),
    # dataTable: optional keepAfter ties the table to the following line (e.g. sources)
    ("      keepNext: kt && ri < rows.length - 1,",
     "      keepNext: (kt && ri < rows.length - 1) || (!!opts.keepAfter && ri === rows.length - 1),"),
    ("  out.push(spacer(opts.after || 120));\n  return out;",
     "  out.push(new Paragraph({ children: [], spacing: { after: opts.after || 120, before: 0, line: 120 }, keepNext: !!opts.keepAfter }));\n  return out;"),
])

patch('content_c.js', [
    ("    P('Vídeos de terceros verificados para la S5 o la serie S. Úselos como apoyo visual; si contradicen este manual o la documentación oficial, siga la documentación oficial.', { size: 19 }),",
     "    P('Vídeos de terceros verificados para la S5 o la serie S. Úselos como apoyo visual; si contradicen este manual o la documentación oficial, siga la documentación oficial.', { size: 19, keepNext: true }),"),
])
