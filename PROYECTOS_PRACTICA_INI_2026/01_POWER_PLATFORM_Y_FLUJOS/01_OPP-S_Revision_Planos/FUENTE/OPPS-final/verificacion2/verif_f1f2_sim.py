# Verificacion adversarial de F1/F2: simula Tipo_de_aviso del flujo diario (actual y con las correcciones propuestas).
import itertools

ABR = {'semana': 'SEM', 'semanal': 'sml', 'atraso': 'atr'}

def fl(dg):
    return 0.0 if dg == '' else float(dg)

def tipo_actual(DF, DT, dg):
    if 0 <= DF <= 7 and (DF == 7 or fl(dg) > 7 or DT <= 1):
        return 'semana'
    if DT > 0 and DT % 7 == 0:
        return 'atraso' if DF < 0 else 'semanal'
    return ''

def tipo_f1(DF, DT, dg):
    if 0 <= DF <= 7 and (DF == 7 or fl(dg) > 7 or DT <= 1 or dg == str(DF + DT)):
        return 'semana'
    if DT > 0 and DT % 7 == 0:
        return 'atraso' if DF < 0 else 'semanal'
    return ''

def tipo_f1f2(DF, DT, dg):
    if 0 <= DF <= 7 and (DF == 7 or fl(dg) > 7 or DT <= 1 or dg == str(DF + DT)):
        return 'semana'
    tope = min(1 if dg == '' else fl(dg) - DF, DT)
    if DT > 0 and (DT % 7) < tope:
        return 'atraso' if DF < 0 else 'semanal'
    return ''

def simular(fn, N, dg0=None, antes6=False, saltos=(), dias=36, inicio_flujo=None):
    dg = str(N if dg0 is None else dg0)
    ev = []
    for d in range(0 if antes6 else 1, dias):
        if d in saltos or (inicio_flujo is not None and d < inicio_flujo):
            continue
        DF, DT = N - d, d
        if dg == str(DF):
            continue
        prev, dg = dg, str(DF)
        t = fn(DF, DT, prev)
        if t:
            ev.append((d, DF, t))
    return ev

def resumen(ev):
    return ' '.join(f'd{d}:{ABR[t]}({DF})' for d, DF, t in ev)

for fn in (tipo_actual, tipo_f1, tipo_f1f2):
    print('=====', fn.__name__)
    for N in (5, 6, 7, 8, 14, 21):
        print(f'  N={N:2d} normal          : {resumen(simular(fn, N))}')
    for N in (5, 6, 7, 8, 9, 14, 21):
        print(f'  N={N:2d} salta d1        : {resumen(simular(fn, N, saltos=(1,)))}')
    for N in (5, 6, 7):
        print(f'  N={N:2d} flujo inicia d3 : {resumen(simular(fn, N, inicio_flujo=3))}')
    for N in (14, 21):
        for s in (7, 14, 21, 28):
            print(f'  N={N:2d} salta d{s:<2d}       : {resumen(simular(fn, N, saltos=(s,)))}')
    for N in (5, 7, 14):
        print(f'  N={N:2d} dg0=N+1 (app ant): {resumen(simular(fn, N, dg0=N+1))}')

def categorias(fn, N, saltos, antes6, dg0):
    ev = simular(fn, N, dg0=dg0, antes6=antes6, saltos=saltos)
    sem = [e for e in ev if e[2] == 'semana']
    rec = [e for e in ev if e[2] in ('semanal', 'atraso')]
    out = set()
    if len(sem) > 1:
        out.add('semana_repetida')
    hubo = any(0 <= N - d <= 7 for d in range(1, 31) if d not in saltos)
    if hubo and not sem:
        out.add('sin_semana')
    # recordatorio en dos ejecuciones consecutivas sin cruzar un nuevo multiplo de 7
    for (a, _, _), (b, _, _) in zip(rec, rec[1:]):
        if b // 7 == a // 7:
            out.add('recordatorio_duplicado')
    # semanas cuyo multiplo de 7 cayo en un dia sin ejecucion y no se recupero (sin contar las tapadas por 'semana')
    enviados = {e[0] for e in ev}
    for w in range(1, 5):
        d = 7 * w
        if d in saltos:
            prox = [e for e in ev if e[0] > d]
            if not prox or prox[0][0] >= d + 7:
                out.add('recordatorio_perdido')
    return out

print('===== comparacion exhaustiva (N=5..21, 0..2 saltos en dias 1..30, creado antes/despues de las 6, dg0 = N o N+1)')
for fn in (tipo_actual, tipo_f1, tipo_f1f2):
    cuenta = {}
    ejemplo = {}
    for N in range(5, 22):
        for k in range(0, 3):
            for saltos in itertools.combinations(range(1, 31), k):
                for antes6 in (False, True):
                    for dg0 in (None, N + 1):
                        for c in categorias(fn, N, saltos, antes6, dg0):
                            cuenta[c] = cuenta.get(c, 0) + 1
                            ejemplo.setdefault((c, dg0 is None, antes6), (N, saltos))
    print(' ', fn.__name__, cuenta)
    for k, v in sorted(ejemplo.items(), key=str):
        print('     ej', k, v)
