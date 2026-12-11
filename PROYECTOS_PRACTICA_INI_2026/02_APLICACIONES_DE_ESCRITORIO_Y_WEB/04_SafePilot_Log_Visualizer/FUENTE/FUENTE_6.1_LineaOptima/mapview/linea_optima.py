# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
La linea mas proxima a los puntos que un buque podria haber recorrido.

El problema
-----------
La linea que une los puntos registrados hace esquinas: sigue el ruido muestra
a muestra. Medido sobre MUHUT SILVER, aparecian quiebros de hasta 172 grados y
radios de giro de cuatro metros para un buque de 183. Un buque no hace eso:
tiene inercia y un radio de giro.

El planteamiento
----------------
En vez de filtrar el ruido con reglas sueltas, se busca directamente la linea
que mejor equilibra dos exigencias contrarias:

    pegarse a los puntos      +      no hacer esquinas

Formalmente, de todas las lineas posibles q se elige la que minimiza

    SUMA w_i * |q_i - p_i|^2   +   lambda * SUMA |q_{i-1} - 2 q_i + q_{i+1}|^2

El primer termino mide cuanto se aparta de lo registrado. El segundo mide la
curvatura: la segunda diferencia es grande justo donde hay un quiebro. El
parametro lambda decide el equilibrio, y los pesos w_i permiten fiarse mas de
unos puntos que de otros.

Por que esta formulacion y no un suavizado corriente
----------------------------------------------------
Un promedio movil tambien quita ruido, pero no distingue una esquina de una
curva: redondea las dos por igual y retrasa el recorrido. Aqui lo que se
penaliza es exactamente lo que molesta -el cambio brusco de direccion-, de
modo que una curva sostenida y real sobrevive mientras que un pico se borra.

Es ademas un problema con solucion UNICA y exacta: la condicion de minimo es
un sistema lineal (W + lambda D'D) q = W p, donde la matriz es pentadiagonal
-sus coeficientes son el patron 1, -4, 6, -4, 1- y se resuelve de un tiron, en
tiempo proporcional al numero de puntos. No hay iteraciones ni convergencia
que vigilar.

Lo que NO hace
--------------
No toca ningun dato: devuelve una linea para DIBUJAR. Las coordenadas, horas y
medidas del archivo quedan como estan, y los indices se conservan, de modo que
el punto i de la linea sigue correspondiendo al punto i del archivo.
"""

import math


def _resolver_pentadiagonal(d0, d1, d2, b):
    """
    Resuelve A q = b con A simetrica, definida positiva y pentadiagonal.

    `d0` es la diagonal, `d1` la primera subdiagonal y `d2` la segunda. Se usa
    una descomposicion LDL' por bandas: el mismo metodo de Cholesky, sin
    raices cuadradas. Coste proporcional al numero de puntos.
    """
    n = len(d0)
    # Factorizacion: L es unitaria inferior con dos bandas, D es diagonal.
    D = [0.0] * n
    L1 = [0.0] * n          # L[i][i-1]
    L2 = [0.0] * n          # L[i][i-2]
    for i in range(n):
        t2 = d2[i] if i >= 2 else 0.0
        t1 = d1[i] if i >= 1 else 0.0
        l2 = (t2 / D[i - 2]) if i >= 2 and D[i - 2] != 0.0 else 0.0
        l1 = 0.0
        if i >= 1 and D[i - 1] != 0.0:
            l1 = (t1 - (l2 * L1[i - 1] * D[i - 2] if i >= 2 else 0.0)) / D[i - 1]
        L2[i], L1[i] = l2, l1
        D[i] = d0[i]
        if i >= 1:
            D[i] -= l1 * l1 * D[i - 1]
        if i >= 2:
            D[i] -= l2 * l2 * D[i - 2]
        if D[i] == 0.0:
            D[i] = 1e-12

    # Sustitucion hacia delante: L z = b
    z = [0.0] * n
    for i in range(n):
        s = b[i]
        if i >= 1:
            s -= L1[i] * z[i - 1]
        if i >= 2:
            s -= L2[i] * z[i - 2]
        z[i] = s
    # D y sustitucion hacia atras: L' q = z / D
    q = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = z[i] / D[i]
        if i + 1 < n:
            s -= L1[i + 1] * q[i + 1]
        if i + 2 < n:
            s -= L2[i + 2] * q[i + 2]
        q[i] = s
    return q


# Hueco de tiempo, en segundos, a partir del cual se corta la serie. A ambos
# lados de un hueco asi no hay continuidad que suavizar: lo que ocurrio en
# medio no se registro, y unirlos arrastraria la linea cientos de metros.
HUECO_CORTE_S = 60.0


# Velocidad por encima de la cual el paso entre dos muestras no es movimiento
# sino un salto de la posicion. Treinta metros por segundo son casi sesenta
# nudos: ningun buque mercante los alcanza.
SALTO_CORTE_MS = 30.0


def _tramos(tiempos, saltos=None):
    """
    Trozos continuos de la serie.

    Se corta por dos motivos, y los dos hacen falta:

      · HUECOS DE TIEMPO. A ambos lados de un silencio largo no hay
        continuidad que suavizar.
      · SALTOS DE POSICION. En los registros reales aparecen teletransportes:
        la traza de un buque da un paso de 1.194 m sin que pase el tiempo. No
        es movimiento, es la posicion que se reinicia, y suavizar a traves de
        eso arrastraba la linea casi dos kilometros.
    """
    cortes = [0]
    for i in range(1, len(tiempos)):
        dt = tiempos[i] - tiempos[i - 1]
        if dt > HUECO_CORTE_S:
            cortes.append(i)
        elif saltos is not None and dt > 0 and saltos[i] / dt > SALTO_CORTE_MS:
            cortes.append(i)
    cortes.append(len(tiempos))
    return [(cortes[i], cortes[i + 1]) for i in range(len(cortes) - 1)]


def ajustar(valores, pesos, lam, tiempos=None, saltos=None):
    """
    La serie que minimiza fidelidad mas curvatura.

    `tiempos`, en segundos, es lo que hace que el resultado no dependa de cada
    cuanto llegaron las muestras. Sin el, una pista con una muestra por segundo
    se suavizaria muchisimo mas que otra con una cada diez, aunque describan el
    mismo movimiento: la curvatura se mediria entre indices en vez de entre
    instantes. Medido sobre un transito real, esa confusion llegaba a aplanar
    112 metros de avance hasta dejarlos en dos.

    La serie se corta ademas por los huecos largos: a ambos lados de un hueco
    no hay nada que suavizar, y unirlos desplazaba la linea casi dos
    kilometros.
    """
    n = len(valores)
    if n < 5 or lam <= 0.0:
        return list(valores)
    if tiempos is None:
        tiempos = [float(i) for i in range(n)]

    salida = list(valores)
    for ini_t, fin_t in _tramos(tiempos, saltos):
        largo = fin_t - ini_t
        if largo < 5:
            continue
        v = valores[ini_t:fin_t]
        w = pesos[ini_t:fin_t]
        t = tiempos[ini_t:fin_t]
        salida[ini_t:fin_t] = _ajustar_tramo(v, w, lam, t)
    return salida


def _ajustar_tramo(valores, pesos, lam, tiempos):
    n = len(valores)
    d0 = [0.0] * n
    d1 = [0.0] * n
    d2 = [0.0] * n
    for i in range(1, n - 1):
        h1 = tiempos[i] - tiempos[i - 1]
        h2 = tiempos[i + 1] - tiempos[i]
        if h1 <= 0.0 or h2 <= 0.0:
            continue
        # Segunda derivada respecto al TIEMPO, no al indice.
        a = 2.0 / (h1 * (h1 + h2))
        c = 2.0 / (h2 * (h1 + h2))
        b = -(a + c)
        # Aportacion de esta fila a D'D, por bandas.
        d0[i - 1] += a * a
        d0[i] += b * b
        d0[i + 1] += c * c
        d1[i] += a * b
        d1[i + 1] += b * c
        d2[i + 1] += a * c

    A0 = [pesos[i] + lam * d0[i] for i in range(n)]
    A1 = [lam * d1[i] for i in range(n)]
    A2 = [lam * d2[i] for i in range(n)]
    b = [pesos[i] * valores[i] for i in range(n)]
    return _resolver_pentadiagonal(A0, A1, A2, b)


def comprobar(verboso=True):
    """Comprobaciones del ajuste. Devuelve (todas_pasan, fallos)."""
    fallos = []

    def mirar(nombre, condicion, detalle=""):
        if not condicion:
            fallos.append(nombre)
        if verboso:
            print(u"  %-6s %-54s %s"
                  % ("OK" if condicion else "FALLA", nombre, detalle))

    # Una recta no tiene curvatura: el ajuste debe devolverla intacta.
    recta = [3.0 * i + 7.0 for i in range(40)]
    r = ajustar(recta, [1.0] * 40, 100.0)
    peor = max(abs(a - b) for a, b in zip(r, recta))
    mirar(u"una recta se devuelve sin tocar", peor < 1e-6,
          u"mayor desvio %.2e" % peor)

    # Un pico aislado se borra, y el resto se queda donde estaba.
    con_pico = list(recta)
    con_pico[20] += 50.0
    r = ajustar(con_pico, [1.0] * 40, 100.0)
    # Se mide la PROPORCION absorbida, no un umbral en metros: cuanto queda
    # depende de lambda, y lo que se comprueba es que el pico se va, no que
    # se vaya hasta una cifra concreta.
    resto = abs(r[20] - recta[20]) / 50.0
    mirar(u"un pico aislado se absorbe", resto < 0.25,
          u"queda el %.0f%% del pico" % (100.0 * resto))
    r_fuerte = ajustar(con_pico, [1.0] * 40, 10000.0)
    resto_fuerte = abs(r_fuerte[20] - recta[20]) / 50.0
    mirar(u"y se absorbe mas cuanto mayor es la penalizacion",
          resto_fuerte < resto,
          u"del %.0f%% al %.0f%%" % (100.0 * resto, 100.0 * resto_fuerte))
    mirar(u"y no arrastra a los puntos lejanos",
          abs(r[5] - recta[5]) < 0.5 and abs(r[35] - recta[35]) < 0.5)

    # Con lambda muy pequena, el ajuste se pega a los datos.
    r = ajustar(con_pico, [1.0] * 40, 1e-6)
    mirar(u"con poca penalizacion se respeta el dato",
          abs(r[20] - con_pico[20]) < 1.0)

    # Una curva sostenida sobrevive: no se endereza.
    curva = [0.02 * i * i for i in range(40)]
    r = ajustar(curva, [1.0] * 40, 10.0)
    recorrido = max(curva) - min(curva)
    queda = max(r) - min(r)
    mirar(u"una curva real no se endereza", queda > recorrido * 0.9,
          u"conserva el %.0f%% del recorrido" % (100.0 * queda / recorrido))

    # Series cortas y degeneradas no rompen.
    mirar(u"una serie corta se devuelve tal cual",
          ajustar([1.0, 2.0], [1.0, 1.0], 10.0) == [1.0, 2.0])

    if verboso:
        print()
        print(u"%d fallos" % len(fallos))
    return (not fallos), fallos


if __name__ == "__main__":
    import sys
    ok, _ = comprobar()
    sys.exit(0 if ok else 1)
