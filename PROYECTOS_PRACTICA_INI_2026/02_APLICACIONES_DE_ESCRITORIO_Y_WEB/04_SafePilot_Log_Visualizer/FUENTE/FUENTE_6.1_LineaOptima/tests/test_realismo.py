# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Regresion de la capa de realismo del recorrido.

Fija lo que NO debe pasar nunca: que la correccion invente posiciones, que se
aleje de donde el buque estuvo, o que toque un recorrido que ya era realista.

    python tests/test_realismo.py
"""
import math
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from mapview import realismo as mod_real                       # noqa: E402
from mapview.pistas import Pista                               # noqa: E402

fallos = []


def comprobar(nombre, condicion, detalle=""):
    if not condicion:
        fallos.append(nombre)
    print(u"  %-6s %-58s %s"
          % ("OK" if condicion else "FALLA", nombre, detalle))


T0 = datetime(2026, 9, 26, 12, 0, 0)


def pista_de(puntos, paso_s=1.0):
    p = Pista({"MMSI": "1", "Vessel": "PRUEBA"}, "propio", "#fff", None, 0)
    for i, (x, y) in enumerate(puntos):
        p.mx.append(x)
        p.my.append(y)
        p.filas.append({})
        p.momentos.append(T0 + timedelta(seconds=paso_s * i))
        p.origenes.append("propio")
    return p


print(u"Capa de realismo del recorrido")

# --- un buque parado con ruido: se queda quieto ---------------------------
import random
random.seed(7)
# Ruido de +-2,5 m, que es el orden de un GPS marino en buenas condiciones.
# Mas alla de unos metros ya no es ruido sino movimiento, y la capa no debe
# tocarlo: eso lo comprueba la prueba del recorrido con avance real.
ruido = [(random.uniform(-2.5, 2.5), random.uniform(-2.5, 2.5))
         for _ in range(60)]
p1 = pista_de(ruido)
r1 = mod_real.aplicar(p1, p1)
extension_antes = max(x for x, _ in ruido) - min(x for x, _ in ruido)
extension_despues = max(r1.mx) - min(r1.mx)
comprobar(u"un buque parado serpentea menos",
          extension_despues < extension_antes * 0.8,
          u"extension %.1f -> %.1f m" % (extension_antes, extension_despues))

# --- la linea se queda DENTRO de lo medido --------------------------------
#
# Antes se exigia que cada punto dibujado fuese una muestra real. Ese contrato
# se cambio a proposito: lo que se dibuja ahora es la linea optima mas proxima
# a los puntos, que por definicion es una curva ajustada y no una de las
# muestras. La garantia que importa, y que se comprueba aqui, es que esa linea
# no se sale de donde el buque estuvo.
x0, x1 = min(x for x, _ in ruido), max(x for x, _ in ruido)
y0, y1 = min(y for _, y in ruido), max(y for _, y in ruido)
dentro = all(x0 <= x <= x1 and y0 <= y <= y1
             for x, y in zip(r1.mx, r1.my))
comprobar(u"la linea no se sale de la nube de puntos medidos", dentro)

# --- y no hace esquinas ---------------------------------------------------
def quiebro_maximo(xs, ys):
    peor, prev = 0.0, None
    for i in range(1, len(xs)):
        dx, dy = xs[i] - xs[i - 1], ys[i] - ys[i - 1]
        if math.hypot(dx, dy) < 0.05:
            continue
        d = math.degrees(math.atan2(dx, dy))
        if prev is not None:
            peor = max(peor, abs(((d - prev + 180) % 360) - 180))
        prev = d
    return peor

q_antes = quiebro_maximo([x for x, _ in ruido], [y for _, y in ruido])
q_despues = quiebro_maximo(r1.mx, r1.my)
comprobar(u"la linea dibujada hace menos esquinas que los puntos",
          q_despues < q_antes,
          u"quiebro maximo %.0f° -> %.0f°" % (q_antes, q_despues))

# --- la correccion esta acotada -------------------------------------------
comprobar(u"la correccion no se va de la nube de puntos",
          r1.desplazamiento_max_m <= extension_antes,
          u"maximo %.2f m, extension de la nube %.2f m"
          % (r1.desplazamiento_max_m, extension_antes))

# --- un buque que avanza de verdad NO se toca -----------------------------
recto = [(0.0, i * 20.0) for i in range(60)]
p2 = pista_de(recto)
r2 = mod_real.aplicar(p2, p2)
# La criba previa devuelve la pista TAL CUAL cuando no hay nada que corregir:
# es la via rapida, y que la tome es parte de lo que se comprueba.
sin_tocar = r2 is p2
iguales = sin_tocar or all(
    abs(a - b) < 1e-9 and abs(c - d) < 1e-9
    for a, b, c, d in zip(r2.mx, p2.mx, r2.my, p2.my))
comprobar(u"un recorrido con avance real no se modifica", iguales,
          u"devuelto sin tocar" if sin_tocar
          else u"%d puntos corregidos" % r2.corregidos)

# --- los indices y los instantes no cambian -------------------------------
comprobar(u"el punto i sigue siendo el punto i del archivo",
          len(r1.mx) == len(p1.mx) and r1.momentos is p1.momentos)

# --- pistas demasiado cortas no rompen ------------------------------------
p3 = pista_de([(0.0, 0.0), (1.0, 1.0)])
comprobar(u"una pista de dos puntos se devuelve tal cual",
          mod_real.aplicar(p3, p3) is p3)

# --- apagada, no hace nada ------------------------------------------------
comprobar(u"apagada devuelve el recorrido sin tocar",
          mod_real.aplicar(p1, p1, activo=False) is p1)

print()
print(u"%d fallos" % len(fallos))
sys.exit(1 if fallos else 0)
