# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Mapa base (imagen de fondo) para el mapa del recorrido.

De dónde sale
-------------
De los servicios públicos de Esri (`server.arcgisonline.com`), por su punto de
acceso de teselas `/MapServer/tile/z/y/x`. Las teselas son de 256x256 px en
Web Mercator, el mismo sistema en que dibuja el mapa, así que encajan sin
deformación.

Se usan teselas y no el punto de acceso `export` porque `export` devuelve
error 500 en cuanto el recuadro pedido es pequeño (comprobado sobre el área del
Canal: falla a 0.23 m/píxel y responde bien a 1.4 m/píxel), mientras que las
teselas responden en todos los niveles de acercamiento.

Las teselas vienen en JPEG, que Tk no sabe mostrar, así que se recomponen con
Pillow. Si Pillow no está disponible, el mapa de fondo se desactiva solo y la
aplicación sigue funcionando igual.

ADVERTENCIA DE USO DE INFORMACIÓN
---------------------------------
Pedir el mapa de fondo envía a Esri, un servicio externo a la ACP, las
coordenadas de las teselas que se están mirando. No se envían los datos del
log, ni el nombre del buque, ni las posiciones del recorrido, pero sí queda
expuesta el área de interés. Por eso el fondo viene DESACTIVADO de fábrica y
hay que encenderlo a propósito.

Lo descargado se guarda en una caché en disco, de modo que volver a la misma
zona funciona después sin conexión.

Atribución
----------
Los mapas base son de Esri y sus proveedores; la aplicación muestra la
atribución correspondiente en la esquina del mapa, como exigen sus condiciones
de uso.
"""

import math
import os
import queue
import threading
from . import teselas_locales

try:
    from concurrent.futures import ThreadPoolExecutor
except ImportError:                                   # pragma: no cover
    ThreadPoolExecutor = None

import urllib.request

try:
    from PIL import Image
    HAY_PILLOW = True
except ImportError:                                   # pragma: no cover
    Image = None
    HAY_PILLOW = False

SERVIDOR = "https://server.arcgisonline.com/ArcGIS/rest/services"
TAM_TESELA = 256
R_TIERRA = 6378137.0
CIRCUNFERENCIA = 2 * math.pi * R_TIERRA
TIEMPO_ESPERA = 20
HILOS = 6

SIN_FONDO = "Sin mapa de fondo"

# (nombre visible, ruta del servicio, atribución, nivel máximo de acercamiento)
SERVICIOS = [
    (SIN_FONDO, None, "", 0),
    ("Mapa local incluido", "Local_Map", "Cartografia local", 19),
    ("Satélite (Esri World Imagery)", "World_Imagery",
     "Mapa base: Esri, Maxar, Earthstar Geographics", 19),
    ("Calles (Esri World Street Map)", "World_Street_Map",
     "Mapa base: Esri, HERE, Garmin, OpenStreetMap y otros", 19),
    ("Topográfico (Esri World Topo Map)", "World_Topo_Map",
     "Mapa base: Esri, HERE, Garmin, FAO, NOAA, USGS", 19),
    ("Gris claro (Esri Light Gray Canvas)", "Canvas/World_Light_Gray_Base",
     "Mapa base: Esri, HERE, Garmin, OpenStreetMap y otros", 16),
]

# Topes comprobados sobre el área del Canal: más allá de estos niveles Esri
# devuelve teselas de relleno con el texto "Map data not yet available" en vez
# de imagen real. Al acercarse más, la imagen se amplía (se ve algo borrosa,
# como en cualquier visor GIS) pero siempre es imagen verdadera.

_POR_NOMBRE = {s[0]: s for s in SERVICIOS}


def nombres():
    """Nombres para el desplegable. Sin Pillow sólo se ofrece 'sin fondo'."""
    if not HAY_PILLOW:
        return [SIN_FONDO]
    return [s[0] for s in SERVICIOS]


def servicio_de(nombre):
    """Devuelve (ruta, atribución, zoom_máximo) o (None, '', 0)."""
    entrada = _POR_NOMBRE.get(nombre)
    if not entrada or not entrada[1] or not HAY_PILLOW:
        return (None, "", 0)
    if entrada[1] == 'Local_Map':
        path = teselas_locales.buscar('Local_Map')
        if path is not None:
            try:
                meta = teselas_locales.inspeccionar(path)
                return ('Local_Map', meta.get('attribution') or meta.get('name')
                        or 'Cartografia local', meta['maxzoom'])
            except Exception:
                return (None, '', 0)
    return (entrada[1], entrada[2], entrada[3])


# Modo LOCAL. Con esto activado la aplicacion no sale a la red: usa solo lo
# que ya hay en disco. Es lo que permite trabajar sin conexion despues de
# pregrabar el area (ver processing/mapa_local.py). Lo que falte se dibuja
# como hueco, no se descarga.
_SOLO_LOCAL = [True]


def solo_local(activo=None):
    """Consulta o fija el modo sin conexion."""
    if activo is not None:
        _SOLO_LOCAL[0] = bool(activo)
    return _SOLO_LOCAL[0]


def carpeta_cache():
    base = (os.environ.get("LOCALAPPDATA") or os.environ.get("TEMP")
            or os.path.expanduser("~"))
    ruta = os.path.join(base, "SafePilotLogCSV", "teselas")
    try:
        os.makedirs(ruta, exist_ok=True)
    except OSError:
        pass
    return ruta


# ---------------------------------------------------------------------------
# Conversión entre Mercator y píxeles del mundo
# ---------------------------------------------------------------------------

def nivel_para(escala, zoom_maximo):
    """
    Elige el nivel de teselas cuya resolución se acerca más a la de la vista.

    'escala' son píxeles de pantalla por metro de Mercator.
    """
    if escala <= 0:
        return 0
    ideal = math.log2(escala * CIRCUNFERENCIA / TAM_TESELA)
    return max(0, min(zoom_maximo, int(math.ceil(ideal))))


def pixeles_mundo(mx, my, z):
    """Metros de Mercator -> píxeles absolutos del mundo en ese nivel."""
    lado = TAM_TESELA * (2 ** z)
    return ((mx + CIRCUNFERENCIA / 2.0) / CIRCUNFERENCIA * lado,
            (CIRCUNFERENCIA / 2.0 - my) / CIRCUNFERENCIA * lado)


# ---------------------------------------------------------------------------
# Descarga y composición
# ---------------------------------------------------------------------------

class DescargadorFondo(object):
    """
    Arma la imagen de fondo del recuadro visible, en un hilo aparte.

        d = DescargadorFondo()
        d.pedir(id, servicio, zoom_max, mx0, my0, escala, ancho, alto)
        ...
        resultado = d.recoger()     # (id, imagen_PIL, error) o None
    """

    def __init__(self, permitir_red=False):
        self.entradas = queue.Queue()
        self.salidas = queue.Queue()
        self.carpeta = carpeta_cache()
        self._hilo = None
        self._piscina = None
        self.permitir_red = permitir_red

    # -- API --------------------------------------------------------------

    def pedir(self, peticion, servicio, zoom_maximo, mx0, my0, escala,
              ancho, alto, velo=0.0):
        if not HAY_PILLOW:
            self.salidas.put((peticion, None, "Pillow no está instalado"))
            return
        if self._hilo is None or not self._hilo.is_alive():
            self._hilo = threading.Thread(target=self._trabajar, daemon=True)
            self._hilo.start()
        self.entradas.put((peticion, servicio, zoom_maximo, mx0, my0, escala,
                           ancho, alto, velo))

    def recoger(self):
        try:
            return self.salidas.get_nowait()
        except queue.Empty:
            return None

    # -- hilo de trabajo ---------------------------------------------------

    def _trabajar(self):
        while True:
            try:
                tarea = self.entradas.get(timeout=60)
            except queue.Empty:
                return
            # si entraron peticiones más nuevas, descarta las viejas: sólo
            # interesa la vista actual
            while not self.entradas.empty():
                try:
                    tarea = self.entradas.get_nowait()
                except queue.Empty:
                    break
            peticion = tarea[0]
            try:
                self.salidas.put((peticion, self._componer(*tarea[1:]), None))
            except Exception as err:
                self.salidas.put((peticion, None, "%s: %s"
                                  % (type(err).__name__, err)))

    def _componer(self, servicio, zoom_maximo, mx0, my0, escala, ancho, alto,
                  velo=0.0):
        z = nivel_para(escala, zoom_maximo)
        # píxeles del mundo por píxel de pantalla en ese nivel
        k = (TAM_TESELA * (2 ** z) / CIRCUNFERENCIA) / escala
        cx, cy = pixeles_mundo(mx0, my0, z)
        izq = cx - ancho / 2.0 * k
        arr = cy - alto / 2.0 * k
        der = izq + ancho * k
        aba = arr + alto * k

        lado_mundo = TAM_TESELA * (2 ** z)
        tx0, tx1 = int(math.floor(izq / TAM_TESELA)), int(math.floor((der - 1e-6) / TAM_TESELA))
        ty0, ty1 = int(math.floor(arr / TAM_TESELA)), int(math.floor((aba - 1e-6) / TAM_TESELA))
        maximo = 2 ** z

        piezas = []
        for ty in range(ty0, ty1 + 1):
            for tx in range(tx0, tx1 + 1):
                if ty < 0 or ty >= maximo:
                    continue
                piezas.append((tx % maximo, ty, tx, ty))    # envuelve en longitud

        mosaico = Image.new("RGB",
                            ((tx1 - tx0 + 1) * TAM_TESELA,
                             (ty1 - ty0 + 1) * TAM_TESELA),
                            (236, 236, 232))

        def traer(pieza):
            tx_real, ty_real, tx, ty = pieza
            try:
                return (tx, ty, self._tesela(servicio, z, tx_real, ty_real))
            except Exception:
                return (tx, ty, None)

        if ThreadPoolExecutor is not None and len(piezas) > 1:
            with ThreadPoolExecutor(max_workers=HILOS) as piscina:
                resultados = list(piscina.map(traer, piezas))
        else:
            resultados = [traer(p) for p in piezas]

        alguna = False
        for tx, ty, ruta in resultados:
            if not ruta:
                continue
            try:
                with Image.open(ruta) as tesela:
                    mosaico.paste(tesela.convert("RGB"),
                                  ((tx - tx0) * TAM_TESELA,
                                   (ty - ty0) * TAM_TESELA))
                alguna = True
            except Exception:
                continue
        if not alguna:
            raise IOError("no se pudo traer ninguna tesela")

        recorte = (izq - tx0 * TAM_TESELA, arr - ty0 * TAM_TESELA,
                   der - tx0 * TAM_TESELA, aba - ty0 * TAM_TESELA)
        # resize con 'box' en coma flotante recorta y escala a la vez, sin
        # desalinear la imagen ni medio píxel
        imagen = mosaico.resize((int(ancho), int(alto)), Image.BILINEAR,
                                box=recorte)

        # Velo claro: la imagen es el contexto, el recorrido es el asunto.
        # Sin esto, sobre el agua oscura del satélite los azules de la ruta
        # se pierden.
        if velo > 0:
            blanco = Image.new("RGB", imagen.size, (255, 255, 255))
            imagen = Image.blend(imagen, blanco, min(0.85, velo))
        return imagen

    def _tesela(self, servicio, z, x, y):
        local = teselas_locales.leer(servicio, z, x, y)
        if local is not None:
            return local
        destino = os.path.join(self.carpeta, servicio.replace("/", "_"),
                               str(z), str(y))
        archivo = os.path.join(destino, "%d.img" % x)
        if os.path.isfile(archivo) and os.path.getsize(archivo) > 0:
            return archivo

        if (_SOLO_LOCAL[0] and not self.permitir_red) or servicio == 'Local_Map':
            # En modo local no se pide nada: lo que no este pregrabado se
            # queda sin dibujar, y punto. Asi la aplicacion no se queda
            # esperando a una red que puede no existir.
            raise IOError("tesela no pregrabada")

        url = "%s/%s/MapServer/tile/%d/%d/%d" % (SERVIDOR, servicio, z, y, x)
        peticion = urllib.request.Request(
            url, headers={"User-Agent": "SafePilotLogCSV/1.0"})
        with urllib.request.urlopen(peticion, timeout=TIEMPO_ESPERA) as respuesta:
            datos = respuesta.read()
        if not datos:
            raise IOError("tesela vacía")

        try:
            os.makedirs(destino, exist_ok=True)
        except OSError:
            pass
        temporal = archivo + ".parcial"
        with open(temporal, "wb") as fh:
            fh.write(datos)
        os.replace(temporal, archivo)
        return archivo
