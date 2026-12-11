# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Seleccion central, compartida por el mapa y por todas las tablas.

QUE ESTABA MAL
--------------
Al tocar el barco y cambiar a una pestaña de datos, la fila no aparecia
resaltada. Eran tres fallos encadenados, no uno:

1. La tabla buscaba la fila **por identidad de objeto** (`candidata is fila`).
   Funcionaba de casualidad mientras el mapa y la tabla compartian los mismos
   diccionarios; en cuanto una fila se construye al vuelo -o se vuelve a
   filtrar- deja de haber identidad y no se encontraba nada.

2. La busqueda era **lineal** sobre toda la tabla. Con 681 146 filas de
   trafico en un solo transito, cada seleccion recorria el lote entero.

3. **Nadie reaplicaba la seleccion al cambiar de pestaña.** Se seleccionaba en
   la tabla que estaba oculta y ahi se quedaba, sin desplazar ni resaltar.

COMO SE RESUELVE
----------------
Hay UNA seleccion, viva en la ventana, y todas las vistas la consultan. Se
identifica con una clave ESTABLE formada por el archivo de origen y la linea
o el indice del mensaje:

    <nombre del archivo>#L<numero de linea>      si la fila viene de una linea
    <nombre del archivo>#N<indice de navegacion> si se armo con varios mensajes

No se usa la marca de tiempo -se repite- ni el numero de fila visible -cambia
al filtrar y al ordenar-. Cuando una muestra de navegacion se construye con
varios mensajes, se conservan las lineas que la componen en 'lineas'.

Si la posicion es interpolada, 'estimada' lo dice y 'entre' guarda las dos
muestras que la delimitan, para no presentar jamas una fila aproximada como
una coincidencia exacta.
"""


def clave_de(fila):
    """
    Clave estable de una fila. Devuelve None si la fila no permite formarla.

    Se prefiere el numero de linea del archivo, que es unico e inmutable. Las
    filas de navegacion armadas a partir de varias sentencias no tienen una
    sola linea; para esas se usa su indice dentro del transito, que tampoco
    cambia al filtrar porque lo asigna el lector, no la tabla.
    """
    if not fila:
        return None
    archivo = fila.get("File_Name") or fila.get("Archivo") or ""
    propio = fila.get("Registro_ID")
    if propio:
        return propio
    linea = fila.get("Line_No") or fila.get("Linea_Origen")
    if linea:
        clave = u"%s#L%s" % (archivo, linea)
        # Un mensaje MQTT puede contener varios MMSI y fuentes. Esas filas
        # comparten línea de origen pero son muestras diferentes.
        if fila.get('Fuente') or fila.get('Feed'):
            clave += '#%s/%s/%s/%s/%s' % (fila.get('MMSI'),fila.get('Fuente'),
                fila.get('Feed'),fila.get('Row_Index') or '',fila.get('Timestamp_Local') or '')
        return clave
    indice = fila.get("Row_Index")
    if indice:
        return u"%s#N%s" % (archivo, indice)
    return None


class Seleccion(object):
    """
    Lo que el usuario tiene seleccionado, sea cual sea la vista desde la que
    lo eligio.
    """

    __slots__ = ("clave", "mmsi", "fuente", "feed", "instante", "fila",
                 "pista", "indice", "estimada", "entre", "lineas", "origen", "instante_mapa")

    def __init__(self, **kw):
        self.clave = kw.get("clave")
        self.mmsi = kw.get("mmsi")
        self.fuente = kw.get("fuente")
        self.feed = kw.get("feed")
        self.instante = kw.get("instante")
        self.fila = kw.get("fila")
        self.pista = kw.get("pista")
        self.indice = kw.get("indice")
        self.estimada = kw.get("estimada", False)
        self.entre = kw.get("entre")
        self.lineas = kw.get("lineas") or []
        # De donde salio: "mapa" o "tabla". Sirve para no devolver el evento
        # a quien lo origino y montar un bucle.
        self.origen = kw.get("origen", "")
        self.instante_mapa = kw.get('instante_mapa')

    @classmethod
    def desde_fila(cls, fila, origen="tabla", pista=None, indice=None,
                   estimada=False, entre=None):
        if not fila:
            return None
        clave = clave_de(fila)
        if clave is None:
            return None
        linea = fila.get("Line_No") or fila.get("Linea_Origen")
        return cls(clave=clave,
                   mmsi=str(fila.get("MMSI") or ""),
                   fuente=fila.get("Fuente"),
                   feed=fila.get("Feed"),
                   instante=fila.get("Timestamp_Local"),
                   fila=fila, pista=pista, indice=indice,
                   estimada=estimada, entre=entre,
                   lineas=[linea] if linea else [],
                   origen=origen)

    def descripcion(self):
        """Una linea legible, para la barra de estado."""
        partes = []
        if self.mmsi:
            partes.append(u"MMSI %s" % self.mmsi)
        if self.fuente:
            partes.append(self.fuente if not self.feed
                          else u"%s/%s" % (self.fuente, self.feed))
        if self.instante:
            partes.append(self.instante)
        if self.lineas:
            partes.append(u"línea %s" % self.lineas[0])
        if self.estimada:
            partes.append(u"posición estimada entre dos muestras")
        if self.instante_mapa:
            partes.append('instante del mapa %s' % self.instante_mapa)
        return u"  ·  ".join(partes) if partes else u"(sin selección)"

    def __eq__(self, otra):
        return isinstance(otra, Seleccion) and otra.clave == self.clave

    def __ne__(self, otra):
        return not self.__eq__(otra)
