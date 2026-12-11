# Simula Tipo_de_aviso del flujo diario (lógica copiada de la expresión del borrador).
def tipo(DF, DT, dg):
    dgv = 0 if dg == '' else float(dg)
    if 0 <= DF <= 7 and (DF == 7 or dgv > 7 or DT <= 1):
        return 'semana'
    if DT > 0 and DT % 7 == 0:
        return 'atraso' if DF < 0 else 'semanal'
    return ''

def titulo(DF):
    return 'Falta una semana' if DF == 7 else 'Hoy vence' if DF == 0 else 'Falta 1 dia' if DF == 1 else f'Faltan {DF} dias'

def simular(N, antes6=False, saltos=(), dias=30, dg0=None):
    # Proyecto creado el día 0 con plazo N (la app guarda N). antes6: creado antes de la corrida de las 6:00 del día 0.
    dg = str(N if dg0 is None else dg0)
    eventos = []
    for d in range(0 if antes6 else 1, dias):
        if d in saltos: continue
        DF = N - d; DT = d
        if dg == str(DF):
            continue
        dg_prev = dg
        dg = str(DF)
        t = tipo(DF, DT, dg_prev)
        if t:
            eventos.append((d, DF, t, titulo(DF) if t == 'semana' else ''))
    return eventos

for N in (5, 6, 7, 8, 14, 21):
    for antes6 in (False, True):
        print(f'N={N:2d} antes6={antes6!s:5}:', simular(N, antes6))
print('--- salto del primer día tras crear ---')
for N in (5, 6, 7, 8, 9, 14):
    print(f'N={N:2d} salta d=1:', simular(N, False, saltos=(1,)))
print('--- salto del día DF=7 ---')
for N in (8, 14, 21):
    print(f'N={N:2d} salta DF=7:', simular(N, False, saltos=(N-7,)))
print('--- salto de dos días seguidos ---')
for N in (9, 14):
    print(f'N={N:2d} salta DF=8,7:', simular(N, False, saltos=(N-8, N-7)))
