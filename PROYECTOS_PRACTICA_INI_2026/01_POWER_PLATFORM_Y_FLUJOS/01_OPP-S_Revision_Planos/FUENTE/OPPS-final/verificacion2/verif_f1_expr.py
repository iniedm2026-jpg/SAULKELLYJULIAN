import json, sys
d = json.load(open(r'D:/ClaudeTemp/OPPS-final/borradores/flujos/OPPSdiasFaltantesDiario__nuevo.json', encoding='utf-8'))
def find(acts, name):
    for n, a in (acts or {}).items():
        if n == name: return a
        for sub in (a.get('actions'), (a.get('else') or {}).get('actions')):
            r = find(sub, name)
            if r: return r
expr = find(d['definition']['actions'], 'Tipo_de_aviso')['inputs']
old = "lessOrEquals(outputs('Dias_transcurridos'), 1))), 'semana'"
new = "lessOrEquals(outputs('Dias_transcurridos'), 1), equals(outputs('Datos_proyecto')?['diasGuardados'], string(add(outputs('Dias_faltantes'), outputs('Dias_transcurridos')))))), 'semana'"
print('ocurrencias del ancla:', expr.count(old))
fixed = expr.replace(old, new)
def bal(s):
    depth = 0; q = False
    for ch in s:
        if ch == "'": q = not q
        elif not q:
            if ch == '(': depth += 1
            elif ch == ')':
                depth -= 1
                if depth < 0: return False
    return depth == 0 and not q
print('balance original:', bal(expr), ' corregida:', bal(fixed))
print(fixed)
