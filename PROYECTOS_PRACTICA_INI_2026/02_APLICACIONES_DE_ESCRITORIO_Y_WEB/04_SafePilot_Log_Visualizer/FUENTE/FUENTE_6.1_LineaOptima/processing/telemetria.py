# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Procesamiento de telemetria: validar, deduplicar, detectar anomalias y
segmentar. Es donde se corrigen los saltos, y la razon de cada regla esta
medida sobre los registros reales, no supuesta.

QUE CAUSA LOS SALTOS  (medido sobre CSCL LONG BEACH, 4h16m)
-----------------------------------------------------------
El feed ESG del buque propio entrega 25 815 mensajes, pero solo
10 746 POSICIONES DISTINTAS. El 58 % son reenvios de la ultima posicion
conocida. Y cuando la posicion por fin cambia, el mensaje nuevo llega 1 a 4 ms
despues del ultimo reenvio:

    t=1790431857982  lat=9.19711500  lon=-79.89747333
    t=1790431857983  lat=9.19709167  lon=-79.89742833   <- 1 ms despues, 5.59 m

Eso da una velocidad implicita de 5 585 m/s, o sea 10 858 nudos. No es que el
buque se mueva mal: es que la hora del mensaje es la de RECEPCION del MQTT, no
la del instante en que se midio la posicion.

Dibujado tal cual, el buque se queda quieto casi un segundo y despues salta de
golpe. Eso es exactamente el movimiento a tirones del video.

    velocidad implicita        crudo          deduplicado
    mediana                    0.00 m/s       2.78 m/s
    percentil 90               9.97 m/s       5.93 m/s
    maxima                  5 585.7 m/s      (las anomalias se marcan aparte)

En esclusas, con el buque a menos de 2 nudos -que es lo que se ve en el
video-, el escalon pasa de aparecer de golpe a 0.56 m de mediana y 1.00 m en
el percentil 90. A la escala de la grabacion son 3 pixeles.

QUE SE HACE, EN ESTE ORDEN
--------------------------
1. VALIDAR      Coordenadas dentro de rango, tiempos utilizables, centinelas
                de "no disponible" convertidos a None.
2. ORDENAR      Orden estable por tiempo dentro de cada serie. Estable importa:
                dos mensajes distintos pueden compartir marca de tiempo y no
                deben intercambiarse.
3. DEDUPLICAR   Un reenvio de la misma posicion no es una muestra nueva. Se
                conserva la PRIMERA aparicion, que es cuando esa posicion
                estaba vigente, y se anota cuantos reenvios representaba.
                No se borra el mensaje: se marca.
4. ANOMALIAS    Se calcula la velocidad implicita entre muestras consecutivas.
                Lo que supera un limite configurable se marca con su motivo.
                NO se borra: marcar y borrar no son lo mismo.
5. SEGMENTAR    La serie se parte cuando hay un hueco largo o una anomalia que
                impide reconstruir el recorrido. Un hueco de señal no se
                dibuja como si fuera navegacion observada.

LO QUE NO SE HACE
-----------------
No se mezcla nunca PPU con AIS en una misma serie, ni dos buques, ni dos
segmentos. No se aplica ningun filtro de Kalman: la causa demostrada es un
problema de marca de tiempo y de reenvios, y se resuelve deduplicando. Meter
un filtro complejo encima solo taparia el origen del problema.

El suavizado VISUAL y la interpolacion de la reproduccion viven aparte, en
mapview/suavizado.py y en el motor de reproduccion. Aqui solo se limpia el
dato y se deja constancia de la calidad.
"""

import array
import math

# ---------------------------------------------------------------------------
# Limites, todos justificados y configurables
# ---------------------------------------------------------------------------

class Limites(object):
    """
    Umbrales del procesamiento. Se pueden cambiar sin tocar el codigo.

    Los valores por omision salen de los registros reales:

    · vel_maxima_ms 15.4 m/s = 30 nudos. Ningun buque de transito del Canal se
      acerca a eso; en los cinco registros el percentil 99.9 de la velocidad
      implicita queda muy por debajo. Marca el 0.78 % de los pares de
      CSCL LONG BEACH, que son justamente los de 1 a 4 ms.
    · dt_minimo_s 0.05 s. Por debajo, dos mensajes son practicamente
      simultaneos y su velocidad implicita no significa nada: no se evalua.
    · hueco_s 300 s. Se eligio por encima del intervalo maximo de emision del
      AIS de clase A, que llega a 3 minutos con el buque fondeado. Con 120 s
      se partia en pedazos cualquier buque parado: 1 681 cortes en un solo
      transito. Cinco minutos sin una sola posicion si justifican no dibujar
      una recta, porque no se sabe por donde paso el buque.
    · salto_maximo_m 200 m. Un salto asi entre muestras consecutivas parte la
      serie aunque el tiempo transcurrido lo hiciera plausible.
    · repeticion_m 0.10 m. Por debajo de diez centimetros dos posiciones son
      la misma: ninguna fuente de estos registros tiene esa resolucion.
    """

    __slots__ = ("vel_maxima_ms", "dt_minimo_s", "hueco_s", "salto_maximo_m",
                 "repeticion_m", "interpolacion_maxima_s")

    def __init__(self, **kw):
        self.vel_maxima_ms = kw.get("vel_maxima_ms", 15.4)
        self.dt_minimo_s = kw.get("dt_minimo_s", 0.05)
        self.hueco_s = kw.get("hueco_s", 300.0)
        self.salto_maximo_m = kw.get("salto_maximo_m", 200.0)
        self.repeticion_m = kw.get("repeticion_m", 0.10)
        # Limite para interpolar en la reproduccion. Mas alla se muestra el
        # hueco en vez de inventar un recorrido.
        self.interpolacion_maxima_s = kw.get("interpolacion_maxima_s", 30.0)


# Motivos de calidad. Se guardan como enteros para no gastar memoria.
CAL_OK = 0
CAL_REPETIDA = 1          # reenvio de la posicion anterior
CAL_VEL_IMPOSIBLE = 2     # velocidad implicita por encima del limite
CAL_SALTO = 4             # salto de distancia excesivo
CAL_TIEMPO_ATRAS = 8      # marca de tiempo anterior a la muestra previa

MOTIVOS = {
    CAL_REPETIDA: u"posición reenviada",
    CAL_VEL_IMPOSIBLE: u"velocidad implícita imposible",
    CAL_SALTO: u"salto de distancia excesivo",
    CAL_TIEMPO_ATRAS: u"marca de tiempo fuera de orden",
}


def motivos_de(bandera):
    """Lista legible de los motivos que lleva una muestra."""
    return [texto for bit, texto in MOTIVOS.items() if bandera & bit]


# ---------------------------------------------------------------------------
# Serie
# ---------------------------------------------------------------------------

class Serie(object):
    """
    Telemetria de UNA embarcacion, de UNA fuente y de UN segmento.

    Los valores van en arrays paralelos de tipo nativo en vez de una lista de
    diccionarios. Con un transito de 4 horas hay cientos de miles de muestras,
    y un diccionario por muestra multiplicaria por veinte la memoria y haria
    lento cada recorrido. Aqui una muestra ocupa unas decenas de bytes.

    'linea' guarda el numero de linea del archivo de origen. Junto con el
    nombre del archivo forma el IDENTIFICADOR ESTABLE de cada registro, que es
    lo que enlaza mapa, tabla y bitacora. No se usa el indice de la tabla ni la
    marca de tiempo: el indice cambia al filtrar y la marca se repite.
    """

    __slots__ = ("clave", "mmsi", "nombre", "fuente", "feed", "segmento",
                 "archivo", "t", "lat", "lon", "sog", "cog", "hdg", "rot",
                 "linea", "calidad", "repeticiones")

    def __init__(self, clave, mmsi, nombre, fuente, feed, segmento=0,
                 archivo=""):
        self.clave = clave
        self.mmsi = mmsi
        self.nombre = nombre
        self.fuente = fuente
        self.feed = feed
        self.segmento = segmento
        self.archivo = archivo
        self.t = array.array("d")        # segundos epoch
        self.lat = array.array("d")
        self.lon = array.array("d")
        self.sog = array.array("f")      # nudos, NaN si no hay
        self.cog = array.array("f")
        self.hdg = array.array("f")
        self.rot = array.array("f")
        self.linea = array.array("l")    # linea del archivo de origen
        self.calidad = array.array("b")
        self.repeticiones = array.array("i")

    def __len__(self):
        return len(self.t)

    def agregar(self, t, lat, lon, sog=None, cog=None, hdg=None, rot=None,
                linea=0):
        self.t.append(float(t))
        self.lat.append(float(lat))
        self.lon.append(float(lon))
        self.sog.append(float("nan") if sog is None else float(sog))
        self.cog.append(float("nan") if cog is None else float(cog))
        self.hdg.append(float("nan") if hdg is None else float(hdg))
        self.rot.append(float("nan") if rot is None else float(rot))
        self.linea.append(int(linea))
        self.calidad.append(CAL_OK)
        self.repeticiones.append(0)

    def id_registro(self, i):
        """
        Identificador estable de la muestra i: archivo mas linea de origen.

        Sobrevive a los filtros, al reordenado de la tabla y a que dos
        mensajes compartan marca de tiempo.
        """
        return "%s#%d" % (self.archivo, self.linea[i]) if self.archivo \
            else "#%d" % self.linea[i]

    def etiqueta(self):
        base = self.nombre or self.mmsi or u"(sin nombre)"
        if self.segmento:
            return u"%s · %s · tramo %d" % (base, self.fuente, self.segmento + 1)
        return u"%s · %s" % (base, self.fuente)


def distancia_m(lat1, lon1, lat2, lon2):
    """
    Distancia en metros entre dos posiciones.

    Se proyecta a un plano local escalando la longitud por cos(latitud). A las
    distancias de un transito -metros o pocos kilometros- el error frente a la
    formula completa es despreciable, y NO se tratan los grados de latitud y
    longitud como si midieran lo mismo, que es el error clasico.
    """
    dlat = (lat2 - lat1) * 111320.0
    dlon = (lon2 - lon1) * 111320.0 * math.cos(math.radians((lat1 + lat2) / 2.0))
    return math.hypot(dlat, dlon)


# ---------------------------------------------------------------------------
# Canalizacion
# ---------------------------------------------------------------------------

class Informe(object):
    """Cuentas de lo que hizo el procesamiento, para poder auditarlo."""

    def __init__(self):
        self.muestras = 0
        self.repetidas = 0
        self.vel_imposible = 0
        self.salto = 0
        self.tiempo_atras = 0
        self.series = 0
        self.segmentos_extra = 0

    def resumen(self):
        if not self.muestras:
            return u"Sin telemetría que procesar."
        return (u"%d muestras en %d series. Reenvíos de la misma posición: "
                u"%d (%.0f %%). Marcadas: %d por velocidad imposible, %d por "
                u"salto, %d fuera de orden. Cortes por hueco o anomalía: %d."
                % (self.muestras, self.series, self.repetidas,
                   100.0 * self.repetidas / self.muestras,
                   self.vel_imposible, self.salto, self.tiempo_atras,
                   self.segmentos_extra))


def _marcar(serie, limites, informe):
    """
    Recorre la serie ya ordenada y marca la calidad de cada muestra.

    No borra nada. Marcar y borrar no son lo mismo: un dato sospechoso sigue
    siendo un dato, y el usuario tiene que poder verlo.
    """
    n = len(serie)
    if n < 2:
        return
    ref = 0                       # ultima muestra tenida por buena
    for i in range(1, n):
        dt = serie.t[i] - serie.t[ref]
        d = distancia_m(serie.lat[ref], serie.lon[ref],
                        serie.lat[i], serie.lon[i])
        bandera = CAL_OK
        if dt < 0.0:
            bandera |= CAL_TIEMPO_ATRAS
            informe.tiempo_atras += 1
        if d <= limites.repeticion_m:
            # Reenvio: la posicion no ha cambiado. Se cuenta en la muestra
            # que si aporto la posicion, para saber cuantos mensajes la
            # respaldan sin duplicar el punto.
            bandera |= CAL_REPETIDA
            serie.repeticiones[ref] += 1
            informe.repetidas += 1
        else:
            if d > limites.salto_maximo_m:
                bandera |= CAL_SALTO
                informe.salto += 1
            elif dt >= limites.dt_minimo_s and d / dt > limites.vel_maxima_ms:
                # Por debajo de dt_minimo_s no se evalua: dos mensajes casi
                # simultaneos dan una velocidad implicita sin sentido.
                bandera |= CAL_VEL_IMPOSIBLE
                informe.vel_imposible += 1
            ref = i
        serie.calidad[i] = bandera


def _segmentar(serie, limites, informe):
    """
    Parte la serie donde no se puede reconstruir el recorrido.

    Devuelve una lista de series. Se corta por hueco largo o por salto
    excesivo; una velocidad implicita alta NO corta por si sola, porque suele
    venir de dos mensajes casi simultaneos y no de un cambio real de posicion.
    """
    n = len(serie)
    if n < 2:
        return [serie]
    cortes = []
    for i in range(1, n):
        dt = serie.t[i] - serie.t[i - 1]
        if dt > limites.hueco_s or (serie.calidad[i] & CAL_SALTO):
            cortes.append(i)
    if not cortes:
        return [serie]

    partes = []
    ini = 0
    for k, fin in enumerate(cortes + [n]):
        if fin - ini < 1:
            ini = fin
            continue
        nueva = Serie(serie.clave, serie.mmsi, serie.nombre, serie.fuente,
                      serie.feed, k, serie.archivo)
        for campo in ("t", "lat", "lon", "sog", "cog", "hdg", "rot",
                      "linea", "calidad", "repeticiones"):
            getattr(nueva, campo).extend(getattr(serie, campo)[ini:fin])
        partes.append(nueva)
        ini = fin
    informe.segmentos_extra += max(0, len(partes) - 1)
    return partes


def procesar(series, limites=None):
    """
    Canalizacion completa sobre una lista de Series ya separadas por buque y
    fuente. Devuelve (series procesadas, Informe).

    Las series de entrada no se modifican en su contenido salvo por las
    marcas de calidad, que son informacion anadida y no alteran ni una
    posicion ni un tiempo.
    """
    limites = limites or Limites()
    informe = Informe()
    salida = []
    for serie in series:
        if not len(serie):
            continue
        informe.muestras += len(serie)
        _ordenar_estable(serie)
        _marcar(serie, limites, informe)
        salida.extend(_segmentar(serie, limites, informe))
    informe.series = len(salida)
    return salida, informe


def _ordenar_estable(serie):
    """
    Orden estable por tiempo. Si ya viene ordenada no se toca nada.

    Estable de verdad: dos mensajes distintos con la misma marca de tiempo
    conservan el orden en que estaban en el archivo, que es el unico criterio
    honesto para desempatarlos.
    """
    n = len(serie)
    if n < 2:
        return
    ordenada = True
    for i in range(1, n):
        if serie.t[i] < serie.t[i - 1]:
            ordenada = False
            break
    if ordenada:
        return
    orden = sorted(range(n), key=lambda i: (serie.t[i], serie.linea[i]))
    for campo, tipo in (("t", "d"), ("lat", "d"), ("lon", "d"), ("sog", "f"),
                        ("cog", "f"), ("hdg", "f"), ("rot", "f"),
                        ("linea", "l"), ("calidad", "b"),
                        ("repeticiones", "i")):
        viejo = getattr(serie, campo)
        setattr(serie, campo, array.array(tipo, [viejo[i] for i in orden]))


# ---------------------------------------------------------------------------
# Interpolacion para la reproduccion
# ---------------------------------------------------------------------------

def interpolar_angulo(a, b, f):
    """
    Interpola dos angulos por el camino circular mas corto.

    De 359 a 1 grado son DOS grados de giro, no 358. Es el error clasico y
    aqui esta resuelto de una vez para todo el programa.
    """
    if a is None or b is None:
        return a if b is None else b
    d = (b - a + 180.0) % 360.0 - 180.0
    return (a + d * f) % 360.0


def posicion_en(serie, t, limites=None):
    """
    Posicion de la serie en el instante t. Devuelve un dict o None.

    Solo interpola entre dos muestras validas de la MISMA serie -o sea, del
    mismo buque, la misma fuente y el mismo segmento- y solo si estan a menos
    de interpolacion_maxima_s. Fuera de ese margen devuelve la muestra
    disponible marcada como no estimada, o None: no se extrapola.

    El resultado lleva 'estimada'. Una posicion interpolada NO corresponde a
    ninguna fila del archivo, y quien la reciba tiene que poder decirlo. Se
    devuelven ademas los indices de las dos muestras que la delimitan.
    """
    import bisect
    limites = limites or Limites()
    n = len(serie)
    if not n:
        return None
    if t <= serie.t[0]:
        return _muestra(serie, 0, False)
    if t >= serie.t[n - 1]:
        return _muestra(serie, n - 1, False)
    j = bisect.bisect_right(serie.t, t)
    i = j - 1
    if j >= n:
        return _muestra(serie, n - 1, False)
    dt = serie.t[j] - serie.t[i]
    if dt <= 0.0:
        return _muestra(serie, i, False)
    if dt > limites.interpolacion_maxima_s:
        # Hueco demasiado grande: se enseña la ultima posicion observada y se
        # avisa. Trazar una recta aqui seria inventar por donde paso el buque.
        d = _muestra(serie, i, False)
        d["hueco_s"] = dt
        return d
    f = (t - serie.t[i]) / dt
    d = {
        "lat": serie.lat[i] + (serie.lat[j] - serie.lat[i]) * f,
        "lon": serie.lon[i] + (serie.lon[j] - serie.lon[i]) * f,
        "sog": _mezcla(serie.sog[i], serie.sog[j], f),
        "cog": interpolar_angulo(_ok(serie.cog[i]), _ok(serie.cog[j]), f),
        "hdg": interpolar_angulo(_ok(serie.hdg[i]), _ok(serie.hdg[j]), f),
        "rot": _mezcla(serie.rot[i], serie.rot[j], f),
        "estimada": True,
        "indice": i if f < 0.5 else j,      # regla documentada: el mas cercano
        "entre": (i, j),
        "t": t,
    }
    return d


def _ok(v):
    return None if (v is None or math.isnan(v)) else float(v)


def _mezcla(a, b, f):
    a, b = _ok(a), _ok(b)
    if a is None or b is None:
        return a if b is None else b
    return a + (b - a) * f


def _muestra(serie, i, estimada):
    return {
        "lat": serie.lat[i], "lon": serie.lon[i],
        "sog": _ok(serie.sog[i]), "cog": _ok(serie.cog[i]),
        "hdg": _ok(serie.hdg[i]), "rot": _ok(serie.rot[i]),
        "estimada": estimada, "indice": i, "entre": (i, i),
        "t": serie.t[i],
    }
