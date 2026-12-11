# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Puente entre la telemetria procesada y el dibujo del mapa.

Convierte las Serie de processing/telemetria.py en las Pista que ya sabe
dibujar mapview/render.py, SIN copiar los datos a diccionarios: una Pista con
cien mil muestras en forma de diccionario ocuparia cientos de megabytes y se
recorreria despacio. Aqui las filas se construyen solo cuando alguien pide una.

REGLAS QUE SE RESPETAN AL CONVERTIR
-----------------------------------
· Una Serie es una Pista. Nunca se juntan dos series en una pista, asi que no
  se pueden mezclar dos buques, dos fuentes ni dos segmentos.
· El color distingue la EMBARCACION; el trazo distingue la FUENTE. Asi, con
  PPU y AIS a la vez, las dos trayectorias del mismo buque se ven del mismo
  color pero se distinguen entre si, y no se confunden con las de otro buque.
· El indice de la pista es el indice de la serie, y de ahi sale el
  identificador estable archivo#linea que enlaza mapa, tabla y bitacora.
"""

from . import pistas as mod_pistas
from .proyeccion import a_mercator

# Trazo segun la fuente. Es la misma idea que ya usaba processing/buques.py:
# la identidad nunca queda solo en el color.
TRAZO_FUENTE = {
    "PPU": (),                 # linea continua
    "AIS": (7, 5),             # linea a trazos
}
TRAZO_DESCONOCIDO = (2, 4)


class FilasDeSerie(object):
    """
    Vista de solo lectura que presenta cada muestra de una Serie como si fuera
    la fila de diccionario que espera el resto de la aplicacion.

    No se guarda ningun diccionario: se arma en el momento en que se pide uno,
    que es cuando el usuario selecciona un punto o cuando se dibuja el buque
    en el instante actual. Son unos pocos por fotograma, no cien mil.
    """

    __slots__ = ("serie",)

    def __init__(self, serie):
        self.serie = serie

    def __len__(self):
        return len(self.serie)

    def __getitem__(self, i):
        s = self.serie
        if i < 0:
            i += len(s)
        if not (0 <= i < len(s)):
            raise IndexError(i)
        from processing import telemetria as mod_tel
        import datetime
        d = {
            "Registro_ID": s.id_registro(i),
            "Archivo": s.archivo,
            "Linea_Origen": s.linea[i],
            "MMSI": s.mmsi,
            "Vessel_Name": s.nombre,
            "Fuente": s.fuente,
            "Feed": s.feed,
            "Tramo": s.segmento + 1,
            "Latitude": s.lat[i],
            "Longitude": s.lon[i],
            "Timestamp_Local": datetime.datetime.fromtimestamp(
                s.t[i]).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            "Epoch_s": s.t[i],
            "Mensajes_Repetidos": s.repeticiones[i],
        }
        for campo, arr in (("SOG_kn", s.sog), ("COG_deg", s.cog),
                           ("Heading_deg", s.hdg), ("ROT_deg_min", s.rot)):
            v = arr[i]
            d[campo] = None if v != v else round(float(v), 3)
        motivos = mod_tel.motivos_de(s.calidad[i])
        d["Calidad"] = u"correcta" if not motivos else u", ".join(motivos)
        return d

    def __iter__(self):
        for i in range(len(self.serie)):
            yield self[i]


def pista_de(serie, color, indice_color):
    """Construye la Pista de una Serie. No copia posiciones a diccionarios."""
    ficha = {"MMSI": serie.mmsi, "Vessel": serie.nombre or serie.mmsi,
             "Vessel_Name": serie.nombre, "Color_Index": indice_color}
    trazo = TRAZO_FUENTE.get(serie.fuente, TRAZO_DESCONOCIDO)
    origen = (mod_pistas.ORIGEN_PROPIO if serie.fuente == "PPU"
              else mod_pistas.ORIGEN_AIS)
    p = mod_pistas.Pista(ficha, origen, color, trazo, indice_color)
    # La clave lleva la fuente y el tramo: dos series del mismo buque son dos
    # pistas distintas y no se pueden confundir al filtrar ni al seleccionar.
    p.clave = u"%s|%s|%s|%d" % (serie.mmsi, serie.fuente, serie.feed,
                                serie.segmento)
    p.etiqueta = serie.etiqueta()
    p.nombre = serie.nombre or serie.mmsi or u"(sin nombre)"

    import datetime
    n = len(serie)
    p.mx = [0.0] * n
    p.my = [0.0] * n
    for i in range(n):
        mx, my = a_mercator(serie.lat[i], serie.lon[i])
        p.mx[i] = mx
        p.my[i] = my
    p.momentos = [datetime.datetime.fromtimestamp(t) for t in serie.t]
    p.origenes = [origen] * n
    p.filas = FilasDeSerie(serie)
    p.serie = serie
    return p


def escena_de(resultado, fuentes=None, claves=None, registro=None):
    """
    Escena lista para dibujar a partir de un processing.carga.Resultado.

    'fuentes' filtra por PPU / AIS / Origen desconocido; 'claves' por MMSI.
    Si no se pasa ninguno se muestra todo.
    """
    from processing import buques as mod_buques
    colores = {}
    listas = []
    series = resultado.series_de(fuentes, None)
    # el buque del transito primero, y el resto por numero de muestras
    series.sort(key=lambda s: (0 if s.clave == resultado.propio else 1,
                               -len(s)))
    for serie in series:
        if claves is not None and serie.clave not in claves:
            continue
        if serie.clave not in colores:
            colores[serie.clave] = len(colores)
        indice = colores[serie.clave]
        color, _trazo, _ = mod_buques.estilo(
            indice if indice < mod_buques.MAX_DESTACADOS else None)
        listas.append(pista_de(serie, color, indice))
    return mod_pistas.Escena(listas, [])
