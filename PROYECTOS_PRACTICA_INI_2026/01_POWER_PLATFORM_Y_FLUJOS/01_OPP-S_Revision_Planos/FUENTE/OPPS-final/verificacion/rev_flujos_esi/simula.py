import sys
sys.stdout.reconfigure(encoding="utf-8")
def tipo(dias, guardado, trans):
    g = 0 if guardado == "" else float(guardado)
    if dias <= 7 and dias >= 0 and (dias == 7 or g > 7): return "semana"
    if trans > 0 and trans % 7 == 0: return "atraso" if dias < 0 else "semanal"
    return ""
def simular(N, dias_sim=40, saltar=(), dobles=()):
    # día 0 = creación (después de las 6:00); la app guarda N
    guardado = str(N); out = []
    for d in range(1, dias_sim + 1):
        for rep in range(2 if d in dobles else 1):
            if d in saltar: continue
            dias = N - d; trans = d
            if guardado != str(dias):
                t = tipo(dias, guardado, trans)
                guardado = str(dias)
                if t: out.append((d, dias, t))
    return out
for N in (5, 6, 7, 8, 14, 21):
    r = simular(N)
    print(f"plazo {N:2d}: ", ", ".join(f"d{d}({dias}):{t}" for d, dias, t in r))
print("salta día con 7 faltantes (N=14, d=7):", simular(14, saltar=(7,)))
print("doble ejecución diaria (N=14):", simular(14, dobles=tuple(range(1, 30))) == simular(14))
