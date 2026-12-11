"""Interpolación visual. Nunca cambia las muestras ni sus datos exportados."""

def posicion(pista, trazo, momento):
    if not len(pista):
        return None
    i = len(pista)-1 if momento is None else max(0, pista.hasta(momento))
    j, fraccion = i, 0.0
    if momento is not None and i+1 < len(pista):
        segundos = (pista.momentos[i+1]-pista.momentos[i]).total_seconds()
        # No dibujar movimiento inventado a través de un hueco largo.
        import math
        desplazamiento = math.hypot(trazo.mx[i+1]-trazo.mx[i],trazo.my[i+1]-trazo.my[i])
        if 0 < segundos <= 120 and desplazamiento/segundos <= 60:
            fraccion = max(0.0, min(1.0, (momento-pista.momentos[i]).total_seconds()/segundos))
            j = i+1
    x = trazo.mx[i] + (trazo.mx[j]-trazo.mx[i])*fraccion
    y = trazo.my[i] + (trazo.my[j]-trazo.my[i])*fraccion
    return i, x, y, j, fraccion


def rumbo(serie, muestra):
    i, _, _, j, fraccion = muestra
    a = serie[i] if i < len(serie) else None
    b = serie[j] if j < len(serie) else None
    if a is None or b is None or not fraccion:
        return a
    return (a + ((b-a+180)%360-180)*fraccion)%360
