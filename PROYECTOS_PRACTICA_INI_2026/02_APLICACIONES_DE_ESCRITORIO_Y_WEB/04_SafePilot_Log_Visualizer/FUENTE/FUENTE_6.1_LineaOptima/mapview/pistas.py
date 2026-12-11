# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Trayectorias: agrupa por embarcacion las filas que dejo pasar la busqueda.

Una Pista son los puntos de una embarcacion, ya proyectados a Mercator, con
el color y el trazo que le asigno processing/buques.py. La Escena es el
conjunto de pistas mas la bitacora y el rango de tiempo; es lo unico que
necesitan tanto el widget del mapa como el generador de video.
"""

import bisect
from datetime import datetime

from .proyeccion import a_mercator

ORIGEN_PROPIO = "propio"
ORIGEN_AIS = "ais"


def a_momento(texto):
    if not texto:
        return None
    # ISO se convierte en codigo nativo; strptime repetia el analisis de
    # formato por cada muestra, por cada filtro y por cada vista.
    try:
        return datetime.fromisoformat(texto[:23])
    except ValueError:
        pass
    try:
        return datetime.strptime(texto[:23], "%Y-%m-%d %H:%M:%S.%f")
    except ValueError:
        try:
            return datetime.strptime(texto[:19], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return None


def numero(valor):
    if valor is None or valor == "":
        return None
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


class Pista(object):
    """La trayectoria de una embarcacion."""

    # _suave guarda el resultado del suavizado VISUAL (mapview/suavizado.py).
    # Es solo para dibujar: mx / my nunca se modifican.
    __slots__ = ("clave", "etiqueta", "nombre", "indice", "color", "trazo",
                 "origen", "mx", "my", "filas", "momentos", "origenes",
                 "_suave", "_rumbos", "serie", "fuente", "feed", "archivo", "_caja", "_camino", "_bearing_index", "ficha",
                 # Resultados que se calculan una vez por pista y se guardan.
                 # Sin declararlos aqui, asignarlos lanza AttributeError y la
                 # cache nunca llega a guardar nada: el calculo se repetia en
                 # CADA repintado, que es lo que frenaba la reproduccion.
                 "_realista", "_giro_feed")

    def __init__(self, ficha, origen, color, trazo, indice):
        self.ficha = None
        from processing import buques
        self.clave = buques.clave(ficha.get("MMSI"))
        self.etiqueta = ficha.get("Vessel") or buques.etiqueta(ficha)
        self.nombre = ficha.get("Vessel_Name") or self.etiqueta
        self.indice = indice
        self.color = color
        self.trazo = trazo
        self.origen = origen
        # listas paralelas: mucho mas rapido de recorrer al dibujar
        self.mx = []
        self.my = []
        self.filas = []
        self.momentos = []
        self.origenes = []
        self._suave = None
        self._rumbos = None
        self._bearing_index = None
        # Serie de telemetria de la que sale esta pista, cuando
        # viene del lector nuevo. Da acceso a la calidad y al
        # identificador estable de cada muestra.
        self.serie = None
        # Rectangulo envolvente, para descartar la pista cuando
        # no toca la pantalla. Se calcula una vez.
        self._caja = None
        # Camino proyectado del ultimo fotograma, con la firma
        # del encuadre y del tramo visible.
        self._camino = None
        # Procedencia de la pista: PPU / AIS y el feed concreto. Una pista
        # nunca mezcla dos.
        self.fuente = ""
        self.feed = ""
        self.archivo = ''

    def __len__(self):
        return len(self.mx)

    def agregar(self, lat, lon, fila, momento, origen):
        if not self.archivo:
            self.archivo = fila.get('File_Name') or ''
        mx, my = a_mercator(lat, lon)
        self.mx.append(mx)
        self.my.append(my)
        self.filas.append(fila)
        self.momentos.append(momento)
        self.origenes.append(origen)

    def ordenar(self):
        if not self.momentos:
            return
        orden = sorted(range(len(self.momentos)), key=self.momentos.__getitem__)
        if orden == list(range(len(orden))):
            return
        self.mx = [self.mx[i] for i in orden]
        self.my = [self.my[i] for i in orden]
        self.filas = [self.filas[i] for i in orden]
        self.momentos = [self.momentos[i] for i in orden]
        self.origenes = [self.origenes[i] for i in orden]
        self._suave = None
        self._rumbos = None
        self._bearing_index = None

    def hasta(self, momento):
        """Indice del ultimo punto cuyo instante es <= momento (-1 si ninguno)."""
        return bisect.bisect_right(self.momentos, momento) - 1

    def desde(self, momento):
        """Indice del primer punto cuyo instante es >= momento."""
        return bisect.bisect_left(self.momentos, momento)

    def punto(self, i):
        return (self.mx[i], self.my[i], self.filas[i], self.momentos[i],
                self.origenes[i])


class Escena(object):
    """Todo lo que hace falta para dibujar un instante del transito."""

    def __init__(self, pistas=None, eventos=None):
        self.pistas = pistas or []
        self.eventos = eventos or []
        self._horas = [a_momento(e.get("Timestamp_Local")) for e in self.eventos]
        pares = [(h, e) for h, e in zip(self._horas, self.eventos) if h]
        pares.sort(key=lambda p: p[0])
        self._horas = [p[0] for p in pares]
        self.eventos = [p[1] for p in pares]

        momentos = []
        for pista in self.pistas:
            if pista.momentos:
                momentos.append(pista.momentos[0])
                momentos.append(pista.momentos[-1])
        self.t_min = min(momentos) if momentos else None
        self.t_max = max(momentos) if momentos else None

    def vacia(self):
        return not self.pistas

    def puntos_para_encuadre(self):
        # El encuadre solo necesita extremos. No crear un tuple por muestra.
        puntos = []
        for pista in self.pistas:
            if pista.mx:
                puntos.extend(((min(pista.mx), min(pista.my)),
                               (max(pista.mx), max(pista.my))))
        return puntos

    def duracion_s(self):
        if self.t_min is None or self.t_max is None:
            return 0.0
        return max(0.0, (self.t_max - self.t_min).total_seconds())

    def eventos_en(self, momento, mmsi=None, antes=0.5, despues=1.0):
        """Mensajes de la bitacora alrededor de un instante."""
        if momento is None or not self._horas:
            return []
        i = bisect.bisect_left(self._horas, momento)
        desde = i
        while desde > 0 and (momento - self._horas[desde - 1]).total_seconds() <= antes:
            desde -= 1
        hasta = i
        while (hasta < len(self._horas)
               and (self._horas[hasta] - momento).total_seconds() <= despues):
            hasta += 1
        seleccion = self.eventos[desde:hasta]
        if mmsi is not None:
            objetivo = str(mmsi)
            seleccion = [e for e in seleccion if str(e.get("MMSI")) == objetivo]
        return seleccion


def construir(filas_nav, filas_ais, registro_buques):
    """
    Arma las pistas a partir de las filas ya filtradas.

    'registro_buques' es el diccionario {clave MMSI: ficha} que produjo el
    motor, con el color ya repartido.
    """
    from processing import buques as mod_buques

    pistas = {}

    def pista_de(mmsi, origen, fuente, feed, archivo):
        """
        Una pista por embarcacion Y POR PROCEDENCIA.

        Nunca se juntan en una misma linea dos mediciones distintas. Un buque
        puede llegar a la vez por PPU y por AIS, y dentro de PPU por el GNSS
        del propio equipo (NMEA) y por el feed que lo redistribuye (ESG).
        Cada uno tiene su cadencia y su error; alternarlos como si fueran una
        sola señal continua produce un zigzag que no ocurrio.

        El color sigue a la EMBARCACION, de modo que las dos trayectorias de
        un mismo buque se reconocen; el trazo las distingue entre si.
        """
        clave = mod_buques.clave(mmsi)
        if clave is None:
            return None
        k = (clave, fuente or "", feed or "", origen, archivo or '')
        existente = pistas.get(k)
        if existente is None:
            ficha = registro_buques.get(clave) or {"MMSI": mmsi}
            color, trazo, _ = mod_buques.estilo(ficha.get("Color_Index"))
            if fuente == "AIS":
                trazo = (7, 5)
            elif feed and feed != "NMEA":
                trazo = (2, 3)
            existente = Pista(ficha, origen, color, trazo,
                              ficha.get("Color_Index"))
            # La clave de la pista lleva la procedencia: al filtrar o al
            # seleccionar no se pueden confundir dos series del mismo buque.
            existente.clave = clave
            existente.fuente = fuente or ""
            existente.feed = feed or ""
            existente.archivo = archivo or ''
            if fuente or feed:
                existente.etiqueta = u"%s · %s" % (
                    existente.etiqueta, u" ".join(x for x in (fuente, feed) if x))
            pistas[k] = existente
        return existente

    for fuente, origen in ((filas_nav, ORIGEN_PROPIO), (filas_ais, ORIGEN_AIS)):
        for fila in fuente:
            lat = numero(fila.get("Latitude"))
            lon = numero(fila.get("Longitude"))
            if lat is None or lon is None:
                continue
            momento = a_momento(fila.get("Timestamp_Local"))
            if momento is None:
                continue
            pista = pista_de(fila.get("MMSI"), origen,
                             fila.get("Fuente"), fila.get("Feed"),fila.get('File_Name'))
            if pista is not None:
                pista.agregar(lat, lon, fila, momento, origen)

    listas = [p for p in pistas.values() if len(p)]
    for pista in listas:
        pista.ordenar()
    # el buque propio primero, y el resto por cantidad de puntos
    listas.sort(key=lambda p: (0 if p.origen == ORIGEN_PROPIO else 1, -len(p)))
    return listas
