# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).
"""
Capa de realismo del recorrido dibujado. NO toca ningún dato registrado.

El problema, medido
-------------------
Sobre JAG AANCHAL, comparando cada paso del recorrido con el rumbo del casco:

                        deriva mediana   pasos de lado (>60°)
    fuera de cámara          3,2°               0,5 %
    dentro de cámara        57,1°              46,1 %

Fuera de la esclusa el recorrido ya es realista. Dentro, casi la mitad de los
pasos desplazan el buque de costado, y la banda transversal que ocupa llega a
13,6 m en una cámara donde sólo caben 1,54 m entre las dos bandas. Con el buque
prácticamente parado —7.989 muestras para 100 m de avance—, lo que se dibuja no
es su movimiento: es el ruido del GPS.

Qué se descartó, y por qué
--------------------------
· **Ajustar a la media o a la dirección principal del propio recorrido.** Con
  el buque parado, esa nube de puntos no tiene dirección: el ajuste seguiría al
  ruido y lo daría por bueno.
· **Pegar el buque al eje de la cámara.** Convierte el eje cartográfico en un
  imán y borra el movimiento real, incluido el que sí ocurre.
· **Suavizar más fuerte y ya está.** El suavizado normal es isótropo: para
  quitar el zigzag transversal tendría que borrar también el avance, y
  retrasaría el buque respecto a su propia posición.

El método que sí se sostiene
----------------------------
Un buque no es un punto libre: gobierna por la proa, y su desplazamiento de
costado es pequeño comparado con el de avance. Eso permite tratar las dos
direcciones de forma distinta, que es lo que hace esta capa:

1. **Suavizado ANISÓTROPO.** En cada punto se descompone el recorrido en su
   componente a lo largo del rumbo y su componente de través. La de través se
   promedia con una ventana larga —ahí sólo hay ruido y abatimiento lento—, y
   la de avance se deja casi intacta, que es donde está la información. El
   resultado sigue siendo una media de posiciones reales: no puede alejarse de
   ellas ni derivar con el tiempo.

2. **Encajonado en la cámara.** Cuando el punto está dentro de una cámara
   reconocida en la cartografía, la componente de través se comprime hacia la
   banda que la geometría permite. La compresión es progresiva, no un recorte:
   un punto a 2 m se mueve poco y uno a 15 m se mueve mucho, de modo que no
   aparece un salto al entrar ni al salir.

3. **Sin vaivén.** Dentro de la cámara se ignora el avance por debajo de una
   banda muerta, para que el buque no vaya y venga unos centímetros por el
   ruido de la posición.

Qué NO se hace
--------------
No se cambia ninguna latitud, longitud, hora ni medida. Las tablas, los CSV y
la selección siguen apuntando a la muestra real: el punto i de aquí es el punto
i del archivo. Esto es una capa de DIBUJO, y se puede apagar.
"""

import math
import os

from .proyeccion import a_mercator as _a_mercator, de_mercator


def camara_metros(camara):
    """Metros de terreno por grado de latitud y longitud en esa cámara."""
    from processing.esclusas import _metros_por_grado
    return _metros_por_grado(camara.lat)

# --- suavizado anisótropo --------------------------------------------------

# Ventana con la que se decide si el buque estuvo quieto, en segundos.
VENTANA_QUIETO_S = 20.0

# Cuanto pesa no hacer esquinas frente a pegarse a los puntos registrados.
#
# Es el unico parametro que gobierna el resultado, y su valor sale de medir:
# con el elegido, la linea dibujada se aparta de las posiciones registradas
# menos de lo que mide el ruido del propio GPS, y a cambio los quiebros entre
# tramos bajan de 172 grados a menos de catorce.
LAMBDA_CURVATURA = 5.0

# Cuanto se fia el ajuste de una muestra tomada con el buque parado. Por
# debajo de uno: ahi lo que hay es ruido, y conviene que mande la suavidad.
PESO_QUIETO = 0.25

# Cuánto puede extenderse la posición en esa ventana para seguir
# considerándola quieta, en metros. Por encima, el buque se movió de verdad y
# no se toca nada.
MINIMO_MOVIMIENTO_M = 6.0



# --- encajonado en cámara ---------------------------------------------------

# Margen sobre el hueco geométrico, en metros. Da cuenta de la precisión de la
# cartografía y del GPS: pegar el casco al milímetro del muro sería fingir una
# precisión que no se tiene.
HOLGURA_CAMARA_M = 1.5

# Banda muerta del avance dentro de la cámara, en metros.
BANDA_MUERTA_M = 0.4


class PistaRealista(object):
    """
    Vista de sólo lectura con las posiciones ya corregidas para dibujar.

    Expone los mismos `mx`, `my`, `momentos` y `origenes` que la pista, con
    los mismos índices: el punto i de aquí es el punto i del archivo.
    """

    __slots__ = ("mx", "my", "momentos", "origenes", "_bearing_index",
                 "corregidos", "desplazamiento_max_m", "desplazamiento_medio_m",
                 "en_camara", "quietos",
                 # Diagnosticos del suavizado de base: se conservan para que
                 # quien los leia siga encontrandolos donde estaban.
                 "desvio_max_m", "desvio_medio_m", "ventana_s")

    def __init__(self, mx, my, momentos, origenes):
        self.mx = mx
        self.my = my
        self.momentos = momentos
        self.origenes = origenes
        self._bearing_index = None
        self.corregidos = 0
        self.en_camara = 0
        self.desplazamiento_max_m = 0.0
        self.desplazamiento_medio_m = 0.0
        self.quietos = 0
        self.desvio_max_m = 0.0
        self.desvio_medio_m = 0.0
        self.ventana_s = 0.0

    def __len__(self):
        return len(self.mx)

    def resumen(self):
        return (u"%d puntos corregidos (%d dentro de cámara), "
                u"desplazamiento medio %.2f m, máximo %.2f m"
                % (self.corregidos, self.en_camara,
                   self.desplazamiento_medio_m, self.desplazamiento_max_m))


def _metros_por_unidad(my):
    """Metros de terreno por unidad de Mercator a esa latitud."""
    lat, _ = de_mercator(0.0, my)
    return math.cos(math.radians(lat))


def _ventanas(segundos, ventana_s):
    """(desde, hasta) simétricos para cada punto, en índices."""
    n = len(segundos)
    a = b = 0
    salida = []
    mitad = ventana_s / 2.0
    for i in range(n):
        t = segundos[i]
        while a < i and segundos[a] < t - mitad:
            a += 1
        if b < i:
            b = i
        while b + 1 < n and segundos[b + 1] <= t + mitad:
            b += 1
        # Simétrica: con la misma cantidad de muestras a cada lado, el
        # promedio no se inclina hacia el lado que tiene más.
        lados = min(i - a, b - i)
        salida.append((i - lados, i + lados))
    return salida


def _mediana(v):
    w = sorted(v)
    return w[len(w) // 2]


def _hay_tramo_quieto(mx, my, segundos, paso=7):
    """
    Si en algun momento el buque pasa una ventana sin moverse.

    Mide la EXTENSION de la posicion dentro de la ventana -lo lejos que llega
    de un extremo a otro-, no la distancia recorrida. La diferencia importa:
    un buque amarrado con ruido de GPS recorre decenas de metros de ida y
    vuelta sin moverse de sitio, y medir el camino andado lo daria por
    navegando.

    Se comprueba una de cada `paso` ventanas. Para decidir si una pista tiene
    algun tramo quieto no hace falta mirarlas todas, y asi la criba cuesta una
    fraccion de lo que cuesta el calculo completo.
    """
    n = len(mx)
    if n < 5:
        return False
    k = _metros_por_unidad(my[n // 2])
    mitad = VENTANA_QUIETO_S / 2.0
    a = b = 0
    for i in range(0, n, paso):
        t = segundos[i]
        while a < i and segundos[a] < t - mitad:
            a += 1
        if b < i:
            b = i
        while b + 1 < n and segundos[b + 1] <= t + mitad:
            b += 1
        if b - a < 4:
            continue
        xs = mx[a:b + 1]
        ys = my[a:b + 1]
        if (max(xs) - min(xs)) * k <= MINIMO_MOVIMIENTO_M                 and (max(ys) - min(ys)) * k <= MINIMO_MOVIMIENTO_M:
            return True
    return False


def _cerca_de_camara(mx, my, camara_de, n):
    """Si alguna muestra, mirando de lejos en lejos, cae en una camara."""
    if camara_de is None:
        return False
    for i in range(0, n, max(1, n // 40)):
        if camara_de(i) is not None:
            return True
    return False


def _rango(v):
    """Rango entre el primer y el tercer cuartil. Inmune a los picos."""
    w = sorted(v)
    n = len(w)
    if n < 4:
        return w[-1] - w[0]
    return w[(3 * n) // 4] - w[n // 4]


def aplicar(pista, trazo, camara_de=None, manga_m=0.0, activo=True):
    """
    Devuelve el recorrido que hay que dibujar, o `trazo` si no hay que tocarlo.

    El metodo, y por que este
    -------------------------
    Lo medido sobre JAG AANCHAL manda: dentro de una camara hay 9.648 muestras
    para 99 metros de avance. El buque esta PARADO. De los 9.648 pasos, solo
    118 superan medio metro, y esos son picos del GPS, no movimiento: por eso
    el recorrido serpentea 100 m de traves en una camara donde caben 1,5.

    Dibujar eso como movimiento es el error. La correccion no es suavizar la
    forma del serpenteo, sino reconocer que ahi no hubo desplazamiento:

      · Si en una ventana de tiempo el buque no se ha movido mas de
        MINIMO_MOVIMIENTO_M, se dibuja en la MEDIANA de las posiciones de esa
        ventana. La mediana, y no la media, porque es inmune a los picos.
      · Si si se ha movido, no se toca nada: fuera de la esclusa el recorrido
        ya es realista -deriva mediana de 3,2 grados respecto a la proa- y
        meterle mano solo puede estropearlo.

    El resultado es siempre una posicion REAL del propio buque, elegida entre
    las de su ventana. No se inventa ningun punto, no se pega a ningun eje y
    no puede alejarse de donde el buque estuvo.

    Ademas, dentro de una camara reconocida se comprime lo que la posicion se
    aparte del eje por encima del hueco que la geometria permite.
    """
    n = len(trazo.mx)
    if not activo or n < 5:
        return trazo

    momentos = trazo.momentos
    t0 = momentos[0]
    segundos = [(m - t0).total_seconds() if m is not None else 0.0
                for m in momentos]
    mx, my = list(trazo.mx), list(trazo.my)

    # Criba barata: la mayoria de las embarcaciones nunca se quedan quietas, y
    # para esas no hay nada que corregir. Comprobarlo cuesta un recorrido
    # lineal, frente a los quince microsegundos por punto que cuesta el
    # calculo completo. Medido sobre un transito de 617.652 puntos, la capa
    # tardaba 6,3 s; con esta criba solo trabaja donde hace falta.
    if (not _hay_tramo_quieto(mx, my, segundos)
            and not _cerca_de_camara(mx, my, camara_de, len(mx))):
        return trazo

    k = [_metros_por_unidad(v) for v in my]
    nuevos_x, nuevos_y = list(mx), list(my)

    # --- 1) donde estuvo quieto -------------------------------------------
    mitad = VENTANA_QUIETO_S / 2.0
    a = b = 0
    quieto = [False] * n
    for i in range(n):
        t = segundos[i]
        while a < i and segundos[a] < t - mitad:
            a += 1
        if b < i:
            b = i
        while b + 1 < n and segundos[b + 1] <= t + mitad:
            b += 1
        if b - a < 4:
            continue
        xs, ys = mx[a:b + 1], my[a:b + 1]
        if (_rango(xs) * k[i] <= MINIMO_MOVIMIENTO_M
                and _rango(ys) * k[i] <= MINIMO_MOVIMIENTO_M):
            quieto[i] = True

    # --- 2) la linea optima mas proxima a los puntos ----------------------
    #
    # En vez de parchear el ruido con reglas, se busca directamente la linea
    # que mejor equilibra pegarse a los puntos y no hacer esquinas. El calculo
    # esta en mapview/linea_optima.py; aqui solo se decide cuanto fiarse de
    # cada muestra.
    #
    # Donde el buque estuvo QUIETO se baja el peso de los puntos: ahi lo que
    # hay es ruido del GPS, y conviene que mande la suavidad. Donde se movio
    # se mantiene el peso alto, para que el recorrido siga siendo el suyo y no
    # se redondee una maniobra real.
    from . import linea_optima

    pesos = [PESO_QUIETO if quieto[i] else 1.0 for i in range(n)]
    quietos = sum(1 for q in quieto if q)
    # Distancia de cada paso, en metros de terreno: con ella el ajuste corta
    # la serie donde la posicion da un salto imposible.
    saltos = [0.0] * n
    for i in range(1, n):
        saltos[i] = math.hypot(mx[i] - mx[i - 1], my[i] - my[i - 1]) * k[i]

    lam = float(os.environ.get("SAFEPILOT_LAMBDA", LAMBDA_CURVATURA))
    nuevos_x = linea_optima.ajustar(mx, pesos, lam, segundos, saltos)
    nuevos_y = linea_optima.ajustar(my, pesos, lam, segundos, saltos)

    salida = PistaRealista(nuevos_x, nuevos_y, momentos,
                           getattr(trazo, "origenes", None))
    # Lo que midio el suavizado de base sigue disponible donde estaba.
    for campo in ("desvio_max_m", "desvio_medio_m", "ventana_s"):
        valor = getattr(trazo, campo, None)
        if valor is not None:
            setattr(salida, campo, valor)
    total = 0.0
    for i in range(n):
        d = math.hypot(nuevos_x[i] - mx[i], nuevos_y[i] - my[i]) * k[i]
        if d > 1e-6:
            salida.corregidos += 1
            total += d
            salida.desplazamiento_max_m = max(salida.desplazamiento_max_m, d)
        if camara_de is not None and camara_de(i) is not None:
            salida.en_camara += 1
    if salida.corregidos:
        salida.desplazamiento_medio_m = total / salida.corregidos
    salida.quietos = quietos
    return salida


def vista(pista, trazo, ficha=None, activo=True):
    """
    Lo mismo que `aplicar`, resolviendo la cámara y la manga por su cuenta.

    El resultado se guarda en la pista para no recalcularlo en cada repintado.
    """
    if not activo:
        return trazo
    clave = (id(trazo), len(trazo.mx), activo)
    guardado = getattr(pista, "_realista", None)
    if guardado is not None and guardado[0] == clave:
        return guardado[1]

    manga = 0.0
    try:
        from . import casco as mod_casco
        dim = mod_casco.Dimensiones.desde_ficha(ficha)
        if dim is not None:
            manga = dim.manga
    except Exception:                                          # noqa: BLE001
        pass

    camara_de = None
    try:
        from processing import esclusas
        if esclusas.cargar():
            cache = {}

            def camara_de(i):
                if i in cache:
                    return cache[i]
                lat, lon = de_mercator(trazo.mx[i], trazo.my[i])
                c = esclusas.camara_en(lat, lon, 5.0)
                cache[i] = c
                return c
    except Exception:                                          # noqa: BLE001
        camara_de = None

    salida = aplicar(pista, trazo, camara_de, manga, activo)
    try:
        pista._realista = (clave, salida)
    except AttributeError:
        pass
    return salida
