import sys, re
def bloque(lineas, nombre):
    for i, l in enumerate(lineas):
        m = re.match(r'^( *)- ' + re.escape(nombre) + r':\s*$', l)
        if m:
            ind = len(m.group(1))
            j = i + 1
            while j < len(lineas) and (lineas[j].strip() == '' or len(lineas[j]) - len(lineas[j].lstrip(' ')) > ind):
                j += 1
            return [x[ind:] if x.strip() else '' for x in lineas[i:j]]
    raise SystemExit('no está ' + nombre)
yaml = open(sys.argv[1], encoding='utf-8').read().splitlines()
pegado = open('pegado_usuario.yaml', encoding='utf-8').read().splitlines()
for n in ('btnConfEnviar_2', 'Button1'):
    a, b = bloque(yaml, n), bloque(pegado, n)
    while a and a[-1] == '': a.pop()
    while b and b[-1] == '': b.pop()
    print(n, 'IGUAL' if a == b else 'DISTINTO', len(a), len(b))
    if a != b:
        import difflib
        print('\n'.join(difflib.unified_diff(a, b, 'v', 'pegado', lineterm='', n=1)))
