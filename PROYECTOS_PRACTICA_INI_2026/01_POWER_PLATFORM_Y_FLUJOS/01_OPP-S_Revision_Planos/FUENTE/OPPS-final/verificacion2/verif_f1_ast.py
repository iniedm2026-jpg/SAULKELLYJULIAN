import re, sys
exec(open('verif_f1_expr.py', encoding='utf-8').read().split("print('balance")[0])
def parse(s):
    i = 0
    def ws():
        nonlocal i
        while i < len(s) and s[i] == ' ': i += 1
    def expr():
        nonlocal i
        ws()
        if s[i] == "'":
            j = i + 1
            while True:
                if s[j] == "'" and (j + 1 >= len(s) or s[j+1] != "'"): break
                j += 2 if s[j] == "'" else 1
            node = ('str', s[i+1:j]); i = j + 1
        else:
            m = re.match(r'-?\d+(\.\d+)?', s[i:])
            if m:
                node = ('num', m.group(0)); i += len(m.group(0))
            else:
                m = re.match(r'[A-Za-z_][A-Za-z0-9_]*', s[i:])
                name = m.group(0); i += len(name); ws()
                assert s[i] == '(', (name, s[i:i+20])
                i += 1; args = []
                ws()
                if s[i] != ')':
                    while True:
                        args.append(expr()); ws()
                        if s[i] == ',': i += 1; continue
                        assert s[i] == ')', s[i:i+30]; break
                i += 1
                node = (name, args)
        ws()
        while i < len(s) and s[i:i+2] == "?[":
            i += 2; k = expr(); ws(); assert s[i] == ']'; i += 1
            node = ('?[]', [node, k])
        return node
    assert s[0] == '@'; i = 1
    n = expr(); ws()
    assert i == len(s), s[i:]
    return n
def show(n, d=0, maxd=3):
    if n[0] in ('str', 'num'): return repr(n[1])
    name, args = n
    if d >= maxd: return name + '(...)'
    return name + '(' + ', '.join(show(a, d + 1, maxd) for a in args) + ')'
for label, e in (('original', expr), ('corregida', fixed)):
    t = parse(e)
    cond = t[1][0]
    print(label, '| if args:', len(t[1]), '| cond:', show(cond, 0, 2))
    orn = cond[1][2]
    print('   or con', len(orn[1]), 'argumentos:')
    for a in orn[1]: print('     -', show(a, 0, 4))
