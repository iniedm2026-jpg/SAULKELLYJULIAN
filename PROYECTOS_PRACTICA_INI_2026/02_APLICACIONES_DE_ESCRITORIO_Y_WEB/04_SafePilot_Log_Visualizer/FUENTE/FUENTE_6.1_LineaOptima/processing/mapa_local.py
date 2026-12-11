# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Mapa base LOCAL: pregrabado, georreferenciado y sin conexion.

QUE SE PIDIO Y QUE SE PUEDE ENTREGAR
------------------------------------
Se pidio incluir en la aplicacion una imagen cartografica georreferenciada de
la zona de operacion, para que el mapa no dependa de descargar nada mientras
se usa.

Hay que decirlo con claridad: **no dispongo de cartografia de la ACP ni de
imagenes satelitales que pueda empaquetar dentro del programa**. Inventar una
imagen, o meter una captura de pantalla sin georreferenciar, seria
exactamente lo que el encargo prohibe.

Lo que si se puede hacer, y es lo que hace este modulo, es **pregrabar** el
area de operacion una sola vez y dejarla en disco, de modo que a partir de ese
momento el mapa funcione **sin conexion y sin pedir nada**:

  1. El usuario pregraba el area una vez (Mapa -> Pregrabar area).
  2. Las teselas quedan en %LOCALAPPDATA%/SafePilotLogCSV/teselas.
  3. A partir de ahi la aplicacion trabaja en MODO LOCAL: no sale a la red.

La georreferenciacion es exacta porque no se inventa nada: son las mismas
teselas Web Mercator de 256x256 px que la aplicacion ya sabia colocar, con la
misma transformacion de siempre (processing/fondo.pixeles_mundo). No hay
ningun ajuste visual aproximado.

COMO INCORPORAR CARTOGRAFIA PROPIA DE LA ACP
--------------------------------------------
Si la ACP facilita su cartografia, encaja aqui sin tocar el resto del
programa, con una sola condicion: que venga en teselas Web Mercator
(EPSG:3857) de 256x256 px, organizadas como z/y/x. Basta con copiarlas en la
carpeta de teselas bajo un nombre de servicio propio y anadirlo a SERVICIOS en
processing/fondo.py. La proyeccion, la extension y la resolucion ya quedan
definidas por ese esquema de teselas, que es el mismo que usa el dibujo.

PRESUPUESTO DE DESCARGA
-----------------------
Una tesela JPEG de 256x256 ocupa entre 10 y 30 KB. El numero de teselas de un
area crece por cuatro con cada nivel de acercamiento, asi que se calcula antes
de empezar y se avisa: pregrabar de mas llena el disco sin aportar nada.
"""

import math
import os
import time

from . import fondo as mod_fondo


# Area de operacion por omision: el Canal de Panama de entrada a entrada, con
# margen. Sale de las posiciones de los propios transitos, no de un mapa
# generico: los cinco registros se mueven entre 8.85 y 9.42 de latitud y entre
# -79.95 y -79.48 de longitud.
AREA_CANAL = (8.82, -80.00, 9.46, -79.44)      # lat0, lon0, lat1, lon1

# Niveles de acercamiento utiles. 12 es el Canal entero en pantalla; 17 permite
# ver el buque a escala dentro de una esclusa.
ZOOM_MINIMO = 12
ZOOM_MAXIMO = 17

# Peso tipico de una tesela JPEG de este servicio, medido sobre la cache.
BYTES_POR_TESELA = 22000


def _tesela_de(lat, lon, z):
    """Indices (x, y) de la tesela que contiene esa posicion en el nivel z."""
    lat = max(-85.05112878, min(85.05112878, lat))
    n = 2 ** z
    x = int((lon + 180.0) / 360.0 * n)
    rad = math.radians(lat)
    y = int((1.0 - math.log(math.tan(rad) + 1.0 / math.cos(rad)) / math.pi)
            / 2.0 * n)
    return max(0, min(n - 1, x)), max(0, min(n - 1, y))


def teselas_de_area(lat0, lon0, lat1, lon1, z):
    """Lista de (x, y) que cubren el area en ese nivel."""
    x0, y0 = _tesela_de(max(lat0, lat1), min(lon0, lon1), z)
    x1, y1 = _tesela_de(min(lat0, lat1), max(lon0, lon1), z)
    return [(x, y)
            for y in range(min(y0, y1), max(y0, y1) + 1)
            for x in range(min(x0, x1), max(x0, x1) + 1)]


def teselas_de_ruta(puntos, z, anillo=1):
    """
    Teselas que cubren un recorrido, con un anillo de margen alrededor.

    Es muchisimo mas economico que pregrabar el rectangulo que contiene el
    Canal: el Canal es una linea de unos 80 km y menos de uno de ancho, asi
    que su rectangulo envolvente es casi todo tierra y mar que nadie va a
    mirar. Medido en el nivel 17, el rectangulo pide 48 585 teselas -mas de un
    gigabyte- y el corredor de la ruta unas pocas miles.
    """
    vistas = set()
    for lat, lon in puntos:
        x, y = _tesela_de(lat, lon, z)
        for dy in range(-anillo, anillo + 1):
            for dx in range(-anillo, anillo + 1):
                vistas.add((x + dx, y + dy))
    n = 2 ** z
    return [(x, y) for x, y in vistas if 0 <= x < n and 0 <= y < n]


def muestrear_ruta(puntos, z, maximo=20000):
    """
    Reduce una lista de posiciones a las que hacen falta para cubrir su ruta.

    Un transito trae decenas de miles de posiciones separadas pocos metros;
    en un nivel dado, muchisimas caen en la misma tesela. Se queda con una por
    tesela.
    """
    vistas = set()
    salida = []
    for lat, lon in puntos:
        clave = _tesela_de(lat, lon, z)
        if clave in vistas:
            continue
        vistas.add(clave)
        salida.append((lat, lon))
        if len(salida) >= maximo:
            break
    return salida


def presupuesto(area=None, z_min=ZOOM_MINIMO, z_max=ZOOM_MAXIMO):
    """
    (numero de teselas, bytes estimados) de un pregrabado, antes de hacerlo.

    Se calcula siempre antes de empezar: cada nivel de acercamiento multiplica
    por cuatro, y conviene saber en que se esta metiendo uno.
    """
    lat0, lon0, lat1, lon1 = area or AREA_CANAL
    total = 0
    for z in range(z_min, z_max + 1):
        total += len(teselas_de_area(lat0, lon0, lat1, lon1, z))
    return total, total * BYTES_POR_TESELA


def ya_guardadas(servicio, area=None, z_min=ZOOM_MINIMO, z_max=ZOOM_MAXIMO):
    """Cuantas teselas del area estan ya en disco."""
    lat0, lon0, lat1, lon1 = area or AREA_CANAL
    carpeta = mod_fondo.carpeta_cache()
    marca = servicio.replace("/", "_")
    hechas = 0
    for z in range(z_min, z_max + 1):
        for x, y in teselas_de_area(lat0, lon0, lat1, lon1, z):
            ruta = os.path.join(carpeta, marca, str(z), str(y), "%d.img" % x)
            if os.path.isfile(ruta) and os.path.getsize(ruta) > 0:
                hechas += 1
    return hechas


class Pregrabador(object):
    """
    Descarga una sola vez el area de operacion y la deja en disco.

    Se puede cancelar y avisa del avance. No vuelve a pedir lo que ya tiene,
    asi que repetirlo despues de una interrupcion continua donde se quedo.
    """

    def __init__(self, servicio, area=None, z_min=ZOOM_MINIMO,
                 z_max=ZOOM_MAXIMO, ruta=None, anillo=1):
        self.servicio = servicio
        self.area = area or AREA_CANAL
        self.z_min = z_min
        self.z_max = z_max
        # Si se pasa una ruta, se pregraba su corredor en vez del rectangulo.
        self.ruta = list(ruta) if ruta else None
        self.anillo = anillo
        self.descargadas = 0
        self.reutilizadas = 0
        self.fallidas = 0
        self.bytes = 0
        self.segundos = 0.0

    def ejecutar(self, progreso=None, cancelado=None):
        """
        progreso(hechas, total, mensaje); cancelado() -> bool.
        Devuelve True si termino, False si se cancelo.
        """
        trabajo = self.plan()
        total = len(trabajo)
        descargador = mod_fondo.DescargadorFondo(permitir_red=True)
        t0 = time.time()

        for i, (z, x, y) in enumerate(trabajo):
            if cancelado is not None and cancelado():
                self.segundos = time.time() - t0
                return False
            carpeta = os.path.join(descargador.carpeta,
                                   self.servicio.replace("/", "_"),
                                   str(z), str(y))
            archivo = os.path.join(carpeta, "%d.img" % x)
            if os.path.isfile(archivo) and os.path.getsize(archivo) > 0:
                self.reutilizadas += 1
            else:
                try:
                    ruta = descargador._tesela(self.servicio, z, x, y)
                    self.descargadas += 1
                    self.bytes += os.path.getsize(ruta)
                except Exception:                              # noqa: BLE001
                    # Una tesela que falla no detiene el pregrabado: se anota
                    # y se sigue. El mapa se vera con un hueco ahi.
                    self.fallidas += 1
            if progreso is not None and (i % 10 == 0 or i == total - 1):
                progreso(i + 1, total,
                         u"Pregrabando nivel %d  ·  %d descargadas, "
                         u"%d ya guardadas" % (z, self.descargadas,
                                               self.reutilizadas))
        self.segundos = time.time() - t0
        return True

    def plan(self):
        """Lista de (z, x, y) que hay que tener. No descarga nada."""
        trabajo = []
        for z in range(self.z_min, self.z_max + 1):
            if self.ruta:
                puntos = muestrear_ruta(self.ruta, z)
                piezas = teselas_de_ruta(puntos, z, self.anillo)
            else:
                lat0, lon0, lat1, lon1 = self.area
                piezas = teselas_de_area(lat0, lon0, lat1, lon1, z)
            for x, y in piezas:
                trabajo.append((z, x, y))
        return trabajo

    def resumen(self):
        mb = self.bytes / 1e6
        return (u"%d teselas descargadas (%.1f MB), %d ya estaban, %d no se "
                u"pudieron traer, en %.0f s."
                % (self.descargadas, mb, self.reutilizadas, self.fallidas,
                   self.segundos))
