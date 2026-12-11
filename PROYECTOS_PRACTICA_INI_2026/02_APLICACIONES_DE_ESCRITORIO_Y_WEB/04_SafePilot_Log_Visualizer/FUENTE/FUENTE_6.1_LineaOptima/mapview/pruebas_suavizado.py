# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Pruebas del suavizado visual de la trayectoria.

Comprueban las tres cosas que importan:

  1. que el gancho del GPS desaparezca,
  2. que una maniobra de verdad NO se la lleve por delante,
  3. que los datos de la pista original queden exactamente igual,
  4. que el casco deje de bailar sin perder el giro real,
  5. que la correccion de montaje del compas mire el ORIGEN de cada fila,
  6. que con el buque parado la trayectoria no dicte el rumbo.

Se ejecutan con:

    py -m mapview.pruebas_suavizado

y tambien desde la aplicacion, en Ayuda -> Comprobar suavizado.
"""

import math
from datetime import datetime, timedelta

from . import suavizado
from .pistas import Pista
from .proyeccion import a_mercator, de_mercator

LAT0, LON0 = 8.978381, -79.579024        # el punto de la captura de referencia
TOLERANCIA_GANCHO_M = 0.8                 # gancho residual admisible
TOLERANCIA_MANIOBRA_M = 6.0               # cuanto puede recortar una curva real


def _ficha():
    return {"MMSI": "538010091", "Vessel": "PRUEBA", "Color_Index": 0}


def _pista_desde(puntos, cadencia_s=1.0):
    """Crea una Pista con esos (lat, lon), a una muestra por segundo."""
    p = Pista(_ficha(), "propio", "#2a78d6", (), 0)
    t = datetime(2026, 7, 12, 13, 0, 0)
    for k, (lat, lon) in enumerate(puntos):
        p.agregar(lat, lon, {}, t + timedelta(seconds=k * cadencia_s), "propio")
    return p


def _metros(dlat, dlon, lat=LAT0):
    return (dlat * 111320.0, dlon * 111320.0 * math.cos(math.radians(lat)))


def _desplazar(lat, lon, este_m, norte_m):
    return (lat + norte_m / 111320.0,
            lon + este_m / (111320.0 * math.cos(math.radians(lat))))


def _distancia_m(a, b):
    """Distancia en metros entre dos puntos dados en metros de Mercator."""
    lat, _ = de_mercator(a[0], a[1])
    factor = math.cos(math.radians(lat))
    return math.hypot(b[0] - a[0], b[1] - a[1]) * factor


def _desvio_de_la_recta(mx, my, i0, i1):
    """Mayor separacion de los puntos i0..i1 respecto de la recta i0-i1."""
    ax, ay = mx[i0], my[i0]
    bx, by = mx[i1], my[i1]
    largo = math.hypot(bx - ax, by - ay)
    if largo < 1e-12:
        return 0.0
    lat, _ = de_mercator(ax, ay)
    factor = math.cos(math.radians(lat))
    peor = 0.0
    for i in range(i0, i1 + 1):
        d = abs((bx - ax) * (ay - my[i]) - (ax - mx[i]) * (by - ay)) / largo
        peor = max(peor, d * factor)
    return peor


# ---------------------------------------------------------------------------

def _caso_gancho(lineas):
    """
    Tramo recto de 60 s con dos ganchos como los de la captura: el buque se
    aparta 3 m de costado durante dos segundos y vuelve.
    """
    ok_total = True
    puntos = []
    for k in range(60):
        lat, lon = _desplazar(LAT0, LON0, 0.0, -k * 6.0)     # 6 m/s al sur
        if k in (20, 21):
            lat, lon = _desplazar(lat, lon, 3.0, 0.0)        # gancho a estribor
        if k in (40, 41):
            lat, lon = _desplazar(lat, lon, -3.0, 0.0)       # gancho a babor
        puntos.append((lat, lon))
    pista = _pista_desde(puntos)

    crudo = _desvio_de_la_recta(pista.mx, pista.my, 10, 50)
    lineas.append(u"1) Gancho del GPS de 3 m sobre un tramo recto")
    lineas.append(u"   sin suavizar, el trazo se aparta de la recta %.2f m"
                  % crudo)
    for nombre, ventana in suavizado.NIVELES:
        aj = suavizado.Ajuste(ventana)
        s = suavizado.vista(pista, aj)
        d = _desvio_de_la_recta(s.mx, s.my, 10, 50)
        if ventana == 0.0:
            lineas.append(u"   %-12s %6.2f m  (dato crudo, referencia)"
                          % (nombre, d))
            continue
        ok = d <= TOLERANCIA_GANCHO_M
        ok_total = ok_total and ok
        lineas.append(u"   %-12s %6.2f m  <= %.2f  %s"
                      % (nombre, d, TOLERANCIA_GANCHO_M,
                         u"OK" if ok else u"FALLA"))
    return ok_total


def _caso_maniobra(lineas):
    """
    Caida a estribor de verdad: 90 grados en 90 s, radio unos 344 m. El
    suavizado no puede recortarla mas de unos pocos metros.
    """
    radio = 344.0
    puntos = []
    for k in range(120):
        if k < 15:
            este, norte = 0.0, k * 6.0
        else:
            a = math.radians(min(90.0, (k - 15) * 1.0))
            este = radio * (1.0 - math.cos(a))
            norte = 15 * 6.0 + radio * math.sin(a)
        puntos.append(_desplazar(LAT0, LON0, este, norte))
    pista = _pista_desde(puntos)

    lineas.append(u"")
    lineas.append(u"2) Maniobra real: caida de 90 grados a estribor en 90 s")
    ok_total = True
    for nombre, ventana in suavizado.NIVELES:
        if ventana == 0.0:
            continue
        aj = suavizado.Ajuste(ventana)
        s = suavizado.vista(pista, aj)
        peor = 0.0
        for i in range(len(pista.mx)):
            peor = max(peor, _distancia_m((pista.mx[i], pista.my[i]),
                                          (s.mx[i], s.my[i])))
        ok = peor <= TOLERANCIA_MANIOBRA_M
        ok_total = ok_total and ok
        lineas.append(u"   %-12s la curva se recorta %5.2f m como maximo "
                      u"<= %.1f  %s"
                      % (nombre, peor, TOLERANCIA_MANIOBRA_M,
                         u"OK" if ok else u"FALLA"))
    return ok_total


def _caso_limite(lineas):
    """El desplazamiento nunca supera el limite declarado, pase lo que pase."""
    puntos = []
    for k in range(80):
        lat, lon = _desplazar(LAT0, LON0, 0.0, -k * 6.0)
        if k == 40:
            lat, lon = _desplazar(lat, lon, 400.0, 0.0)   # salto absurdo
        puntos.append((lat, lon))
    pista = _pista_desde(puntos)

    lineas.append(u"")
    lineas.append(u"3) Limite duro de desplazamiento (%.1f m)"
                  % suavizado.LIMITE_M)
    aj = suavizado.Ajuste(7.0)
    s = suavizado.vista(pista, aj)
    peor = 0.0
    for i in range(len(pista.mx)):
        peor = max(peor, _distancia_m((pista.mx[i], pista.my[i]),
                                      (s.mx[i], s.my[i])))
    ok = peor <= suavizado.LIMITE_M + 0.01
    lineas.append(u"   con un salto de 400 m, el dibujo se aparta %.2f m  %s"
                  % (peor, u"OK" if ok else u"FALLA"))
    lineas.append(u"   desvio que declara el modulo: max %.2f m, medio %.2f m"
                  % (s.desvio_max_m, s.desvio_medio_m))
    return ok


def _caso_datos_intactos(lineas):
    """La Pista original no cambia ni un valor, ni su longitud, ni sus filas."""
    puntos = [_desplazar(LAT0, LON0, (k % 3) * 2.0, -k * 6.0)
              for k in range(60)]
    pista = _pista_desde(puntos)
    copia_mx = list(pista.mx)
    copia_my = list(pista.my)
    copia_t = list(pista.momentos)

    for _, ventana in suavizado.NIVELES:
        suavizado.vista(pista, suavizado.Ajuste(ventana))

    lineas.append(u"")
    lineas.append(u"4) Los datos de la pista no se tocan")
    iguales = (pista.mx == copia_mx and pista.my == copia_my
               and pista.momentos == copia_t
               and len(pista.filas) == len(copia_mx))
    lineas.append(u"   mx, my, momentos y filas intactos tras suavizar "
                  u"en los %d niveles  %s"
                  % (len(suavizado.NIVELES), u"OK" if iguales else u"FALLA"))

    s = suavizado.vista(pista, suavizado.Ajuste(7.0))
    mismo_largo = len(s) == len(pista)
    lineas.append(u"   la vista suavizada conserva los %d indices  %s"
                  % (len(pista), u"OK" if mismo_largo else u"FALLA"))
    return iguales and mismo_largo


def _caso_degenerados(lineas):
    """Pistas cortas, tiempos repetidos y suavizado apagado."""
    lineas.append(u"")
    lineas.append(u"5) Casos limite")
    ok_total = True

    for n in (0, 1, 2, 3):
        pista = _pista_desde([_desplazar(LAT0, LON0, 0.0, -k * 6.0)
                              for k in range(n)])
        try:
            s = suavizado.vista(pista, suavizado.Ajuste(7.0))
            ok = len(s) == n
        except Exception as exc:                          # noqa: BLE001
            ok = False
            lineas.append(u"   %d puntos -> %s" % (n, exc))
        ok_total = ok_total and ok
        lineas.append(u"   %d punto(s) -> %s" % (n, u"OK" if ok else u"FALLA"))

    pista = _pista_desde([_desplazar(LAT0, LON0, 0.0, -k * 6.0)
                          for k in range(20)], cadencia_s=0.0)
    try:
        s = suavizado.vista(pista, suavizado.Ajuste(7.0))
        ok = len(s) == 20
    except Exception as exc:                              # noqa: BLE001
        ok = False
        lineas.append(u"   tiempos repetidos -> %s" % exc)
    ok_total = ok_total and ok
    lineas.append(u"   todas las muestras en el mismo instante -> %s"
                  % (u"OK" if ok else u"FALLA"))

    pista = _pista_desde([_desplazar(LAT0, LON0, 0.0, -k * 6.0)
                          for k in range(20)])
    s = suavizado.vista(pista, suavizado.Ajuste(0.0))
    ok = s is pista
    ok_total = ok_total and ok
    lineas.append(u"   apagado -> devuelve la pista original sin copiarla  %s"
                  % (u"OK" if ok else u"FALLA"))
    return ok_total


def _rumbo_acumulado(serie):
    """(giro acumulado, giro neto, peor paso) de una serie de rumbos."""
    u = [v for v in serie if v is not None]
    if len(u) < 2:
        return 0.0, 0.0, 0.0
    paso = [abs((u[i + 1] - u[i] + 180.0) % 360.0 - 180.0)
            for i in range(len(u) - 1)]
    neto = abs((u[-1] - u[0] + 180.0) % 360.0 - 180.0)
    return sum(paso), neto, max(paso)


def _caso_rumbo_estable(lineas):
    """
    Un buque que cae 20 grados en 10 minutos con el compas temblando 1 grado
    de un segundo a otro. La derrota se construye integrando el rumbo real,
    para que posicion y rumbo sean coherentes: si la trayectoria fuera recta
    mientras el rumbo gira, el caso no representaria a ningun buque.

    El giro real tiene que quedar; el temblor no.
    """
    import random
    random.seed(7)
    velocidad = 6.0            # m/s
    este = norte = 0.0
    puntos = []
    rumbos = []
    for k in range(600):
        real = 40.0 + 20.0 * (k / 599.0)
        rumbos.append(real + random.uniform(-1.0, 1.0))
        puntos.append(_desplazar(LAT0, LON0, este, norte))
        a = math.radians(real)
        este += velocidad * math.sin(a)
        norte += velocidad * math.cos(a)
    pista = _pista_desde(puntos)
    for k in range(len(pista.filas)):
        pista.filas[k] = {"Heading_deg": rumbos[k]}
    ficha = {"Source": "AIS", "MMSI": "1"}

    lineas.append(u"")
    lineas.append(u"6) El casco deja de bailar (giro real de 20 grados "
                  u"+ temblor de 1 grado)")
    ok_total = True
    topes = {"registrado": None, "suavizado": 60.0, "trayectoria": 60.0}
    for nombre, modo in suavizado.ORIENTACIONES:
        pista._rumbos = None
        pista._suave = None
        serie = suavizado.rumbos(pista, ficha,
                                 suavizado.Ajuste(7.0, orientacion=modo), True)
        acum, neto, peor = _rumbo_acumulado(serie)
        tope = topes[modo]
        ok = True if tope is None else (acum <= tope and 17.0 <= neto <= 23.0)
        ok_total = ok_total and ok
        lineas.append(u"   %-20s acumulado %7.1f  neto %5.1f  peor paso "
                      u"%5.2f  %s"
                      % (nombre, acum, neto, peor,
                         u"(referencia)" if tope is None
                         else (u"OK" if ok else u"FALLA")))
    return ok_total


def _caso_montaje_por_origen(lineas):
    """
    El buque propio se oye a si mismo por AIS. Esas filas NO llevan la
    correccion de montaje: su rumbo sale del girocompas del buque, no del
    compas de doble antena de SafePilot.
    """
    from . import orientacion as mod_orient

    lineas.append(u"")
    lineas.append(u"7) La correccion de montaje mira el origen de la fila")
    ficha = {"Source": "Buque propio", "Heading_Offset_deg": 90.0}
    casos = [
        (u"fila del equipo de a bordo", "propio", 167.4, 77.4, 90.0),
        (u"fila del AIS del mismo buque", "ais", 79.0, 79.0, 0.0),
    ]
    ok_total = True
    for etiqueta, origen, registrado, esperado, correccion in casos:
        pista = _pista_desde([_desplazar(LAT0, LON0, 0.0, -k * 6.0)
                              for k in range(5)])
        for k in range(len(pista.origenes)):
            pista.origenes[k] = origen
            pista.filas[k] = {"Heading_deg": registrado}
        o = mod_orient.resolver(pista.filas[2], ficha, pista, 2, True)
        ok = (abs(o.rumbo - esperado) < 1e-6
              and abs(o.correccion - correccion) < 1e-6)
        ok_total = ok_total and ok
        lineas.append(u"   %-30s %5.1f - %4.1f = %5.1f  (se esperaba %.1f)  %s"
                      % (etiqueta, registrado, o.correccion, o.rumbo,
                         esperado, u"OK" if ok else u"FALLA"))

    o2 = mod_orient.resolver({"Heading_deg": 167.4},
                             {"Source": "AIS"}, None, None, True)
    ok = abs(o2.rumbo - 167.4) < 1e-6
    ok_total = ok_total and ok
    lineas.append(u"   %-30s %5.1f sin corregir = %5.1f              %s"
                  % (u"otra embarcacion, por AIS", 167.4, o2.rumbo,
                     u"OK" if ok else u"FALLA"))
    return ok_total


def _caso_sin_arrancada(lineas):
    """
    Un buque parado no tiene direccion de marcha: el modo «trayectoria» tiene
    que caer al compas y no inventarse un rumbo con el ruido del GPS.
    """
    import random
    random.seed(11)
    puntos = [_desplazar(LAT0, LON0, random.uniform(-2, 2),
                         random.uniform(-2, 2)) for _ in range(300)]
    pista = _pista_desde(puntos)
    for k in range(len(pista.filas)):
        pista.filas[k] = {"Heading_deg": 77.4}
    ficha = {"Source": "AIS", "MMSI": "1"}

    lineas.append(u"")
    lineas.append(u"8) Buque parado: la trayectoria no dicta el rumbo")
    pista._rumbos = None
    serie = suavizado.rumbos(
        pista, ficha, suavizado.Ajuste(7.0, orientacion="trayectoria"), True)
    acum, _neto, peor = _rumbo_acumulado(serie)
    desvio = max(abs((v - 77.4 + 180.0) % 360.0 - 180.0)
                 for v in serie if v is not None)
    ok = acum <= 5.0 and desvio <= 5.0
    lineas.append(u"   con el buque moviendose solo por el ruido del GPS, el "
                  u"casco gira %.1f grados en total" % acum)
    lineas.append(u"   y no se aparta del compas mas de %.2f grados  %s"
                  % (desvio, u"OK" if ok else u"FALLA"))
    return ok


def ejecutar(verboso=True):
    """Corre todas las comprobaciones. Devuelve (todo_ok, lineas)."""
    lineas = [u"PRUEBAS DEL SUAVIZADO VISUAL DE LA TRAYECTORIA",
              u"=" * 62,
              u"El suavizado afecta SOLO al dibujo: mapa, reproduccion y "
              u"video.",
              u"Los CSV, la tabla de navegacion y la bitacora siguen "
              u"mostrando el dato del archivo.",
              u""]
    todo_ok = True
    for caso in (_caso_gancho, _caso_maniobra, _caso_limite,
                 _caso_datos_intactos, _caso_degenerados,
                 _caso_rumbo_estable, _caso_montaje_por_origen,
                 _caso_sin_arrancada):
        todo_ok = caso(lineas) and todo_ok

    lineas.append(u"")
    lineas.append(u"RESULTADO: %s"
                  % (u"TODAS LAS PRUEBAS PASAN" if todo_ok
                     else u"HAY COMPROBACIONES QUE FALLAN"))
    if verboso:
        print(u"\n".join(lineas))
    return todo_ok, lineas


if __name__ == "__main__":
    ok, _ = ejecutar()
    raise SystemExit(0 if ok else 1)
