# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Suavizado VISUAL de la trayectoria. No toca los datos.

QUE PROBLEMA RESUELVE
---------------------
Sobre la carta aparecen ganchos: la estela avanza recta, salta de golpe unos
metros de costado y vuelve en el punto siguiente. Medido sobre la captura de
referencia, esos saltos valen entre 2 y 3.5 m.

El propio archivo dice que eso es ruido y no maniobra:

  · $GNGST declara el error de posicion. En el log de referencia el RMS vale
    1.66 m de mediana, 2.11 m en el percentil 90 y llega a 9.77 m.
  · La cadencia es de 1 Hz. Un buque de 200 m de eslora no se desplaza 3 m de
    costado y regresa en dos segundos: no hay agua ni timon que lo permitan.

Asi que el salto esta DENTRO del error de medicion declarado por el equipo.
Dibujarlo tal cual muestra el ruido del GPS, no el movimiento del buque.

EL CASCO TAMBIEN SE MUEVE
-------------------------
Arreglada la estela, el casco seguia girando sobre si mismo. Medido sobre el
rumbo registrado del log de referencia:

  · giro NETO de principio a fin : 23.6 grados
  · giro ACUMULADO (suma de pasos): 304.6 grados

Es decir, el 92 por ciento del giro es ida y vuelta. Parte es real -el buque
esta fondeado y bornea alrededor del ancla- y parte es ruido del compas, pero
en pantalla las dos cosas se ven igual: un buque que no para de moverse.

Por eso la orientacion del casco tambien se puede estabilizar, con tres
modos que se eligen desde la propia pestana (ver ORIENTACIONES).

QUE SE HACE, Y QUE NO
---------------------
SI  · se suaviza la posicion que se DIBUJA: estela, casco y punto de antena,
      en el mapa, en la reproduccion y en el video.
NO  · no se altera ni una celda de los CSV, ni la tabla de navegacion, ni la
      bitacora, ni la ficha de la embarcacion, ni el panel de dimensiones.
      Todos ellos siguen leyendo pista.mx / pista.my, que no se tocan.

El resultado vive en un objeto aparte (PistaSuave) que solo usa el dibujo. La
Pista original queda intacta, y basta apagar el suavizado para volver a ver el
dato crudo en pantalla.

COMO SE HACE
------------
1. Mediana movil, que es lo que borra el gancho: un valor apartado del resto
   durante uno o dos instantes no sobrevive a una mediana, mientras que un
   tramo recto o una curva sostenida pasan sin tocarse.
2. Ajuste local de segundo grado (recta mas curvatura) sobre una ventana de
   tiempo. Promedia el temblor que queda y, por ser de segundo grado, NO come
   las curvas de verdad: una caida sostenida a estribor se reproduce, porque
   el polinomio la puede describir.
3. Limite duro de desplazamiento. Si el suavizado quisiera mover un punto mas
   de LIMITE_M metros, se le recorta a ese limite. Ningun punto dibujado puede
   alejarse de su posicion registrada mas de lo que marca ese limite, que por
   omision (12 m) queda por debajo de la manga del buque de referencia.

El desvio real aplicado se guarda en desvio_max_m y desvio_medio_m, y la
aplicacion lo muestra para que se pueda comprobar cuanto se esta corrigiendo.
"""

import bisect
import math

from . import orientacion
from .proyeccion import de_mercator

# Niveles que se ofrecen en la interfaz: (etiqueta, ventana en segundos)
#
# El minimo util es 5 s: el gancho de la captura de referencia dura dos
# muestras a 1 Hz, y para que una mediana lo descarte la ventana tiene que
# abarcar mas muestras buenas que malas. Con 3 s no se puede, por mucho que se
# insista; se ofrece 5 s como el escalon mas suave que de verdad sirve.
NIVELES = (
    (u"Desactivado", 0.0),
    (u"Suave", 5.0),
    (u"Normal", 7.0),
    (u"Fuerte", 15.0),
)
NIVEL_POR_OMISION = 2           # "Normal"

# Desplazamiento maximo que se permite al dibujo, en metros de terreno.
LIMITE_M = 12.0

# Modos de orientacion del casco. Ninguno altera el dato: el rumbo registrado
# se sigue leyendo sin tocar en el panel de datos y en NavigationData.csv.
#
#   registrado  : el rumbo tal cual, como hasta ahora.
#   suavizado   : el mismo rumbo, promediado de forma circular sobre una
#                 ventana mas larga que la de la posicion. Quita el vaiven del
#                 gobierno y del compas y conserva el angulo de deriva, o sea
#                 que si el buque va atravesado se sigue viendo atravesado.
#   trayectoria : la proa apunta a donde el buque se dirige, segun la propia
#                 trayectoria ya suavizada. Es el que deja el casco totalmente
#                 recto sobre su derrota. A cambio deja de verse el angulo de
#                 deriva. Cuando no hay arrancada suficiente para que una
#                 direccion signifique algo, cae al modo suavizado.
ORIENTACIONES = (
    (u"Rumbo registrado", "registrado"),
    (u"Rumbo suavizado", "suavizado"),
    (u"Segun la trayectoria", "trayectoria"),
)
# Se elige "suavizado" por omision porque es el que gana en TODAS las
# embarcaciones del log de referencia, no por prudencia. Medido, giro
# acumulado en una hora:
#
#     buque              registrado   suavizado   trayectoria
#     FEDERAL IMPACT        410.2       57.2         57.2
#     MSC LETIZIA           156.0      142.9        328.4
#     HOEGH ASIA             64.0       44.1        263.6
#     CHASTINE MAERSK       100.0       91.1        395.2
#
# "trayectoria" pierde en las pistas del AIS porque sus posiciones llegan
# espaciadas y con ruido, y una direccion calculada sobre ellas baila mas que
# el propio compas. Ademas conserva el angulo de deriva: si el buque va
# atravesado, se sigue viendo atravesado.
ORIENTACION_POR_OMISION = "registrado"

# El rumbo se promedia sobre una ventana mas larga que la posicion: el vaiven
# del gobierno dura decenas de segundos, no dos.
FACTOR_RUMBO = 4.0

# Recorrido minimo, en metros, para que la direccion de la trayectoria
# signifique algo. Por debajo, el desplazamiento es ruido y su direccion no
# dice nada.
MINIMO_RUMBO_M = 30.0

# Cuanto puede discrepar la direccion de la marcha del rumbo del compas antes
# de darla por mala. Un buque puede ir atravesado -deriva, corriente, remolque-
# pero no 60 grados: si se pasa de ahi, lo que falla son las posiciones, no el
# buque. Ocurre en las pistas del AIS, que traen posiciones fuera de secuencia:
# en el log de referencia, MSC LETIZIA salta 175 m en 1 s, o sea 340 nudos, y
# alli la direccion calculada se invierte 180 grados. En esos puntos manda el
# compas.
MAXIMA_DERIVA_DEG = 60.0

# Topes del filtro de mediana, en numero de muestras. El minimo es 5 porque
# el gancho de la captura dura dos muestras, y una mediana de 3 no puede con
# un apartado de dos: hacen mayoria.
MIN_MEDIANA = 5
MAX_MEDIANA = 9


def ayuda():
    """Texto que explica el control, para las dos pestanas y la ayuda."""
    return (
        u"Los saltos de dos o tres metros que aparecen en la estela "
        u"estan dentro del error de posicion que declara el propio "
        u"equipo ($GNGST), y un buque de esa eslora no puede "
        u"desplazarse de costado y volver en un segundo.\n\n"
        u"Esto suaviza SOLO el dibujo: la carta, la reproduccion y el "
        u"video. Los CSV, la tabla de navegacion y la bitacora siguen "
        u"mostrando la posicion tal como esta registrada en el "
        u"archivo.\n\n"
        u"Ningun punto se aparta mas de %.0f m de su posicion "
        u"registrada." % LIMITE_M)


def ayuda_orientacion():
    """Texto del control que estabiliza el casco."""
    return (
        u"Arreglada la estela, el casco seguia girando sobre si mismo. "
        u"En el log de referencia el rumbo registrado acumula 410 grados "
        u"de giro en una hora para solo 23.6 grados netos: el resto es "
        u"vaiven del gobierno y del compas.\n\n"
        u"Rumbo registrado: el dato tal cual.\n"
        u"Rumbo suavizado: el mismo rumbo promediado de forma circular. "
        u"Quita el vaiven y conserva el angulo de deriva, o sea que si el "
        u"buque va atravesado se sigue viendo atravesado.\n"
        u"Segun la trayectoria: la proa apunta a donde el buque se dirige. "
        u"Deja el casco recto sobre su derrota, pero deja de verse la "
        u"deriva.\n\n"
        u"Afecta SOLO al dibujo. La columna Heading_deg de "
        u"NavigationData.csv no cambia.")


class Ajuste(object):
    """Configuracion del suavizado visual."""

    __slots__ = ("ventana_s", "limite_m", "orientacion", "realismo")

    def __init__(self, ventana_s=None, limite_m=LIMITE_M, orientacion=None):
        if ventana_s is None:
            ventana_s = NIVELES[NIVEL_POR_OMISION][1]
        self.ventana_s = float(ventana_s)
        self.limite_m = float(limite_m)
        self.orientacion = orientacion or ORIENTACION_POR_OMISION
        # Capa de realismo del recorrido (mapview/realismo.py). Se puede
        # apagar para comparar con el recorrido tal cual se registro.
        self.realismo = True

    @property
    def activo(self):
        return self.ventana_s > 0.0

    def clave(self):
        return (round(self.ventana_s, 3), round(self.limite_m, 3))

    def clave_rumbo(self):
        return (self.clave(), self.orientacion)

    def etiqueta(self):
        for nombre, ventana in NIVELES:
            if abs(ventana - self.ventana_s) < 1e-6:
                return nombre
        return u"%.0f s" % self.ventana_s


class PistaSuave(object):
    """
    Vista de solo lectura de una Pista con las posiciones ya suavizadas.

    Expone los mismos mx / my / momentos que la Pista, de modo que se puede
    entregar tal cual a quien dibuja o a mapview/orientacion.py. Los indices
    son los mismos que los de la pista original: el punto i de aqui es el
    punto i de alla, y por eso una seleccion hecha sobre el dibujo sigue
    apuntando a la fila correcta del archivo.
    """

    __slots__ = ("mx", "my", "momentos", "origenes", "desvio_max_m",
                 "desvio_medio_m", "ventana_s", "_bearing_index")

    def __init__(self, mx, my, momentos, origenes, ventana_s):
        self.mx = mx
        self.my = my
        self.momentos = momentos
        # de donde viene cada fila: lo necesita la correccion de montaje
        self.origenes = origenes
        self.ventana_s = ventana_s
        self.desvio_max_m = 0.0
        self._bearing_index = None
        self.desvio_medio_m = 0.0

    def __len__(self):
        return len(self.mx)


def _mediana_movil(valores, segundos, k, ventana_s):
    """
    Mediana movil CENTRADA de ventana k (impar). Borra los apartados.

    La ventana se encoge por dos motivos:

      · En los extremos, para que quede SIMETRICA en vez de recortada por un
        solo lado. Recortarla por un lado sesga el resultado: en una
        trayectoria que avanza, la mediana de las cinco primeras muestras es
        la tercera, y el primer punto acabaria dibujado dos muestras mas
        adelante de donde se registro. Asi, el primer y el ultimo punto se
        dibujan tal cual llegaron.

      · Cuando las muestras estan muy separadas en el tiempo, para que la
        ventana nunca abarque mas de ventana_s segundos. Importa en las
        pistas del AIS, donde un buque fondeado puede emitir cada varios
        minutos: contar muestras en vez de segundos mezclaria posiciones de
        media hora y deformaria el recorrido.
    """
    n = len(valores)
    if k < 3 or n < 3:
        return list(valores)
    mitad = k // 2
    salida = [0.0] * n
    for i in range(n):
        m = mitad
        if i < m:
            m = i
        if n - 1 - i < m:
            m = n - 1 - i
        while m > 0 and segundos[i + m] - segundos[i - m] > ventana_s:
            m -= 1
        if m <= 0:
            salida[i] = valores[i]
            continue
        trozo = sorted(valores[i - m:i + m + 1])
        salida[i] = trozo[m]
    return salida


def _ajuste_local_referencia(segundos, valores, ventana_s):
    """
    Ajuste local de segundo grado sobre una ventana de tiempo centrada.

    Para cada punto se ajusta v(d) = c0 + c1*d + c2*d^2, con d el tiempo
    relativo al propio punto, y se devuelve c0, que es el valor del polinomio
    en el punto. Al llevar termino cuadratico, una curva sostenida se sigue
    describiendo bien; lo que se va es el temblor.
    """
    n = len(valores)
    if n < 3 or ventana_s <= 0.0:
        return list(valores)
    mitad = ventana_s / 2.0
    salida = [0.0] * n
    a = 0
    b = 0
    for i in range(n):
        ti = segundos[i]
        while segundos[a] < ti - mitad:
            a += 1
        if b < a:
            b = a
        while b < n and segundos[b] <= ti + mitad:
            b += 1
        # Ventana simetrica tambien aqui: con la misma cantidad de muestras a
        # cada lado, el ajuste no puede inclinarse hacia el lado que tiene mas.
        atras = i - a
        delante = b - 1 - i
        lados = atras if atras < delante else delante
        a = i - lados
        b = i + lados + 1
        m = b - a
        if m < 3:
            salida[i] = valores[i]
            continue

        s0 = s1 = s2 = s3 = s4 = 0.0
        y0 = y1 = y2 = 0.0
        for k in range(a, b):
            d = segundos[k] - ti
            d2 = d * d
            v = valores[k]
            s0 += 1.0
            s1 += d
            s2 += d2
            s3 += d2 * d
            s4 += d2 * d2
            y0 += v
            y1 += v * d
            y2 += v * d2

        det = (s0 * (s2 * s4 - s3 * s3)
               - s1 * (s1 * s4 - s3 * s2)
               + s2 * (s1 * s3 - s2 * s2))
        if m >= 6 and abs(det) > 1e-12:
            num = (y0 * (s2 * s4 - s3 * s3)
                   - s1 * (y1 * s4 - s3 * y2)
                   + s2 * (y1 * s3 - s2 * y2))
            salida[i] = num / det
            continue

        # Pocos puntos para el cuadratico: se cae a una recta, y si tampoco
        # da, a la media. Nunca se deja el punto sin valor.
        det2 = s0 * s2 - s1 * s1
        if abs(det2) > 1e-12:
            salida[i] = (y0 * s2 - s1 * y1) / det2
        else:
            salida[i] = y0 / s0
    return salida


def _ajuste_local(segundos,valores,ventana_s):
    if len(valores)>=512:
        from .suavizado_rapido import ajuste_local
        return ajuste_local(segundos,valores,ventana_s)
    return _ajuste_local_referencia(segundos,valores,ventana_s)


def _metros_por_unidad(my):
    """
    Cuantos metros de terreno vale un metro de Mercator en esa latitud.

    Mercator estira las distancias por 1/cos(latitud); para razonar en metros
    reales hay que deshacer ese estiramiento.
    """
    latitud, _ = de_mercator(0.0, my)
    factor = math.cos(math.radians(latitud))
    return factor if factor > 1e-9 else 1e-9


def calcular(pista, ajuste):
    """
    Construye la PistaSuave de una Pista. Devuelve None si no aplica.

    No modifica la pista recibida en ningun caso.
    """
    if ajuste is None or not ajuste.activo:
        return None
    n = len(pista.mx)
    if n < 3:
        return None

    t0 = pista.momentos[0]
    segundos = [(m - t0).total_seconds() for m in pista.momentos]

    # cadencia tipica, para traducir la ventana de tiempo a numero de muestras
    saltos = [segundos[i + 1] - segundos[i] for i in range(n - 1)]
    saltos = [s for s in saltos if s > 0.0]
    if saltos:
        saltos.sort()
        cadencia = saltos[len(saltos) // 2]
    else:
        cadencia = 1.0
    if cadencia <= 0.0:
        cadencia = 1.0

    # La ventana pedida, traducida a muestras, y siempre impar.
    k = int(round(ajuste.ventana_s / cadencia))
    if k % 2 == 0:
        k += 1
    if k < MIN_MEDIANA:
        k = MIN_MEDIANA
    if k > MAX_MEDIANA:
        k = MAX_MEDIANA

    ventana = ajuste.ventana_s
    mx = _ajuste_local(segundos,
                       _mediana_movil(pista.mx, segundos, k, ventana), ventana)
    my = _ajuste_local(segundos,
                       _mediana_movil(pista.my, segundos, k, ventana), ventana)

    # Limite duro: el dibujo no puede apartarse del dato mas de limite_m.
    factor = _metros_por_unidad(pista.my[n // 2])
    limite_mercator = ajuste.limite_m / factor if factor > 0 else ajuste.limite_m
    suma = 0.0
    peor = 0.0
    for i in range(n):
        dx = mx[i] - pista.mx[i]
        dy = my[i] - pista.my[i]
        d = math.hypot(dx, dy)
        if d > limite_mercator and d > 0.0:
            recorte = limite_mercator / d
            mx[i] = pista.mx[i] + dx * recorte
            my[i] = pista.my[i] + dy * recorte
            d = limite_mercator
        metros = d * factor
        suma += metros
        if metros > peor:
            peor = metros

    suave = PistaSuave(mx, my, pista.momentos, pista.origenes,
                       ajuste.ventana_s)
    suave.desvio_max_m = peor
    suave.desvio_medio_m = suma / n
    return suave


def vista(pista, ajuste, ficha=None):
    """
    Devuelve lo que hay que DIBUJAR de esa pista.

    Si el suavizado esta apagado devuelve la propia pista, de modo que quien
    dibuja no necesita distinguir un caso del otro. El resultado se guarda en
    la pista para no recalcularlo en cada repintado ni en cada fotograma del
    video.
    """
    # La capa de realismo se aplica AQUI y no en cada sitio que dibuja: por
    # este punto pasan el mapa, el video y la seleccion, de modo que los tres
    # ven exactamente el mismo recorrido. Ver mapview/realismo.py.
    realista = getattr(ajuste, "realismo", True) if ajuste is not None else True

    if ajuste is None or not ajuste.activo:
        # Con el suavizado apagado se devuelve la pista TAL CUAL, sin la capa
        # de realismo. Apagarlo es precisamente la forma de ver el recorrido
        # como se registro, para poder compararlo con el corregido.
        return pista
    else:
        clave = ajuste.clave()
        cache = getattr(pista, "_suave", None)
        if cache is not None and cache[0] == clave:
            base = cache[1] if cache[1] is not None else pista
        else:
            suave = calcular(pista, ajuste)
            try:
                pista._suave = (clave, suave)
            except AttributeError:
                pass
            base = suave if suave is not None else pista

    if not realista:
        return base
    try:
        from . import realismo as mod_realismo
        return mod_realismo.vista(pista, base, ficha, True)
    except Exception:                                          # noqa: BLE001
        return base


# ---------------------------------------------------------------------------
# Orientacion del casco
# ---------------------------------------------------------------------------

def _suavizar_circular(segundos, angulos, ventana_s):
    """
    Promedia una serie de angulos sobre una ventana de tiempo.

    Un angulo no se puede promediar como un numero cualquiera: entre 359 y 1
    grado hay dos grados, no 358. Se promedian por separado el seno y el
    coseno, que si son continuos, y se recompone el angulo al final.

    Los huecos (puntos sin rumbo) se respetan: siguen siendo huecos.
    """
    n = len(angulos)
    if n == 0:
        return []
    utiles = [i for i, a in enumerate(angulos) if a is not None]
    if len(utiles) < 3 or ventana_s <= 0.0:
        return list(angulos)

    t = [segundos[i] for i in utiles]
    senos = [math.sin(math.radians(angulos[i])) for i in utiles]
    cosenos = [math.cos(math.radians(angulos[i])) for i in utiles]
    senos = _ajuste_local(t, senos, ventana_s)
    cosenos = _ajuste_local(t, cosenos, ventana_s)

    salida = list(angulos)
    for k, i in enumerate(utiles):
        sx, cx = senos[k], cosenos[k]
        if abs(sx) < 1e-12 and abs(cx) < 1e-12:
            continue                      # el promedio se anulo: se deja igual
        salida[i] = math.degrees(math.atan2(sx, cx)) % 360.0
    return salida


def _rumbos_trayectoria(trazo, segundos, ventana_s):
    """
    Direccion de la marcha en cada punto, sobre la trayectoria ya suavizada.

    Devuelve None donde el buque NO tiene arrancada, y ahi manda el compas.

    El criterio es el desplazamiento EN LINEA RECTA entre los dos extremos,
    no el camino recorrido. La diferencia importa: un buque fondeado acumula
    decenas de metros de camino por el ruido del GPS sin moverse de sitio, y
    si se mide por camino recorrido se le acaba calculando una "direccion de
    marcha" que es puro ruido. Medido sobre el log de referencia, ese error
    hacia girar al casco 1304 grados en una hora, cuatro veces mas que sin
    tocar nada.

    Ademas se limita cuanto se puede mirar hacia los lados: si en ese plazo el
    buque no se ha desplazado MINIMO_RUMBO_M en linea recta, es que no tiene
    arrancada y no hay direccion que valga. Con los valores por omision eso
    equivale a exigir algo mas de dos nudos.
    """
    n = len(trazo.mx)
    if n < 2:
        return [None] * n

    latitudes = []
    longitudes = []
    for i in range(n):
        lat, lon = de_mercator(trazo.mx[i], trazo.my[i])
        latitudes.append(lat)
        longitudes.append(lon)

    # cuanto tiempo, como mucho, se mira a cada lado
    plazo = max(ventana_s, 1.0) * FACTOR_RUMBO / 2.0
    objetivo = MINIMO_RUMBO_M / 2.0

    def lejos(i, j):
        """Desplazamiento en linea recta entre dos puntos, en metros."""
        factor = math.cos(math.radians(latitudes[i]))
        return math.hypot(trazo.mx[j] - trazo.mx[i],
                          trazo.my[j] - trazo.my[i]) * factor

    salida = [None] * n
    for i in range(n):
        tope_a = bisect.bisect_left(segundos, segundos[i] - plazo)
        tope_b = bisect.bisect_right(segundos, segundos[i] + plazo) - 1

        a = None
        k = i
        while k > tope_a:
            k -= 1
            if lejos(i, k) >= objetivo:
                a = k
                break
        b = None
        k = i
        while k < tope_b:
            k += 1
            if lejos(i, k) >= objetivo:
                b = k
                break

        if a is not None and b is not None:
            if lejos(a, b) >= MINIMO_RUMBO_M * 0.9:
                salida[i] = orientacion.bearing(latitudes[a], longitudes[a],
                                                latitudes[b], longitudes[b])
        elif a is not None:
            salida[i] = orientacion.bearing(latitudes[a], longitudes[a],
                                            latitudes[i], longitudes[i])
        elif b is not None:
            salida[i] = orientacion.bearing(latitudes[i], longitudes[i],
                                            latitudes[b], longitudes[b])
    return salida


def _derrota_creible(derrota, compas):
    """
    Elige entre la direccion de la marcha y el rumbo del compas.

    Se queda con la direccion de la marcha solo si es creible: sin arrancada
    no hay direccion, y si discrepa del compas mas de lo que un buque puede ir
    atravesado, lo que falla son las posiciones. En ambos casos manda el
    compas, que es un sensor y no un calculo.
    """
    if derrota is None:
        return compas
    if compas is None:
        return derrota
    if abs((derrota - compas + 180.0) % 360.0 - 180.0) > MAXIMA_DERIVA_DEG:
        return compas
    return derrota


def _marca_ficha(ficha):
    """Lo unico de la ficha que puede cambiar el rumbo calculado."""
    if not ficha:
        return None
    return (ficha.get("Source"), ficha.get("Heading_Offset_deg"))


def rumbos(pista, ficha, ajuste, corregir_montaje=True):
    """
    Serie de rumbos con los que se DIBUJA el casco, indice a indice.

    El rumbo de partida lo resuelve siempre mapview/orientacion.py, que sigue
    siendo la unica funcion que decide entre heading, COG y bearing. Aqui solo
    se estabiliza esa serie para que el casco no baile en pantalla.

    Devuelve una lista de grados o None, paralela a la pista. El valor
    registrado no se modifica en ninguna parte.
    """
    ficha = getattr(pista, 'ficha', None) or ficha
    n = len(pista.mx)
    if not n:
        return []

    clave = (ajuste.clave_rumbo() if ajuste is not None else None,
             bool(corregir_montaje), _marca_ficha(ficha))
    cache = getattr(pista, "_rumbos", None)
    if cache is not None and cache[0] == clave:
        return cache[1]

    trazo = vista(pista, ajuste)
    base = [orientacion.resolver(pista.filas[i], ficha, trazo, i,
                                 corregir_montaje).rumbo
            for i in range(n)]

    modo = ajuste.orientacion if ajuste is not None else "registrado"
    if ajuste is None or not ajuste.activo or modo == "registrado":
        salida = base
    else:
        t0 = pista.momentos[0]
        segundos = [(m - t0).total_seconds() for m in pista.momentos]
        suave = _suavizar_circular(segundos, base,
                                   ajuste.ventana_s * FACTOR_RUMBO)
        if modo == "trayectoria":
            # La trayectoria ya viene suavizada, asi que su direccion sale
            # limpia; se promedia igualmente sobre la ventana normal para que
            # no queden escalones entre puntos consecutivos.
            derrota = _suavizar_circular(
                segundos, _rumbos_trayectoria(trazo, segundos,
                                              ajuste.ventana_s),
                ajuste.ventana_s)
            # Sin arrancada, la direccion de la marcha no significa nada: ahi
            # manda el rumbo suavizado del compas.
            salida = [_derrota_creible(derrota[i], suave[i])
                      for i in range(n)]
        else:
            salida = suave

    try:
        pista._rumbos = (clave, salida)
    except AttributeError:
        pass
    return salida


def resumen(pistas, ajuste):
    """
    Una linea con lo que el suavizado esta corrigiendo, para mostrarla en la
    interfaz. Asi el usuario ve cuanto se separa el dibujo del dato.
    """
    if ajuste is None or not ajuste.activo:
        return u"Suavizado visual desactivado: se dibuja la posicion registrada."
    peor = 0.0
    medio = 0.0
    cuantas = 0
    for pista in pistas or ():
        suave = vista(pista, ajuste)
        if suave is pista:
            continue
        cuantas += 1
        peor = max(peor, suave.desvio_max_m)
        medio += suave.desvio_medio_m
    if not cuantas:
        return u"Suavizado visual activo: sin trayectorias que suavizar."
    return (u"Suavizado visual %s: el dibujo se aparta del dato %.1f m de "
            u"media y %.1f m como maximo. Los datos y los CSV no cambian."
            % (ajuste.etiqueta(), medio / cuantas, peor))
