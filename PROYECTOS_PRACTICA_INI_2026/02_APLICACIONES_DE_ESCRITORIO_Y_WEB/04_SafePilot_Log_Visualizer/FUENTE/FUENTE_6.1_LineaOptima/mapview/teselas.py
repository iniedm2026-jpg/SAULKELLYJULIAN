# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Mapa de fondo para Qt.

Envuelve processing/fondo.py (que trae las teselas de Esri y las compone con
Pillow) en un hilo de Qt, y entrega el resultado ya convertido a QImage.

PRIVACIDAD: lo unico que sale del equipo son las coordenadas de las teselas
que se estan mirando. Los datos del log -posiciones, nombres, bitacora- NUNCA
se transmiten. El fondo viene apagado de fabrica y hay que encenderlo a
proposito. Lo descargado queda en cache en disco, asi que volver a la misma
zona funciona despues sin conexion.
"""

from PySide6 import QtCore, QtGui
from functools import lru_cache

from processing import fondo as motor_fondo

SIN_FONDO = motor_fondo.SIN_FONDO


def nombres():
    from . import mapa_incluido
    return [mapa_incluido.NOMBRE] + motor_fondo.nombres()


def servicio_de(nombre):
    from . import mapa_incluido
    if nombre == mapa_incluido.NOMBRE:
        return 'Incluido_Vector',mapa_incluido.ATRIBUCION,22
    return motor_fondo.servicio_de(nombre)


def disponible():
    return motor_fondo.HAY_PILLOW


def _a_qimage(imagen_pil):
    """Convierte una imagen de Pillow a QImage copiando los bytes."""
    if imagen_pil.mode != "RGB":
        imagen_pil = imagen_pil.convert("RGB")
    ancho, alto = imagen_pil.size
    datos = imagen_pil.tobytes("raw", "RGB")
    qimagen = QtGui.QImage(datos, ancho, alto, ancho * 3,
                           QtGui.QImage.Format_RGB888)
    # copy() es imprescindible: QImage no se queda con los bytes de Pillow
    return qimagen.copy()


class _Trabajo(QtCore.QObject):
    listo = QtCore.Signal(int, object, str)      # peticion, QImage|None, error

    @QtCore.Slot(int, str, int, float, float, float, int, int, float)
    def componer(self, peticion, servicio, zoom_maximo, mx, my, escala,
                 ancho, alto, velo):
        try:
            descargador = motor_fondo.DescargadorFondo()
            imagen = descargador._componer(servicio, zoom_maximo, mx, my,
                                           escala, ancho, alto, velo)
            self.listo.emit(peticion, _a_qimage(imagen), "")
        except Exception as err:
            self.listo.emit(peticion, None, "%s: %s" % (type(err).__name__, err))


class ServicioFondo(QtCore.QObject):
    """
    Pide el fondo sin bloquear la ventana.

    Uso:
        servicio = ServicioFondo(padre)
        servicio.imagen_lista.connect(...)
        servicio.pedir(nombre_servicio, vista, atenuar)
    """

    imagen_lista = QtCore.Signal(object, float, float, float)   # img, mx, my, escala
    fallo = QtCore.Signal(str)

    _solicitar = QtCore.Signal(int, str, int, float, float, float, int, int, float)

    def __init__(self, padre=None, velo=0.30):
        super().__init__(padre)
        self.velo = velo
        self._peticion = 0
        self._pendiente = None
        self._ocupado = False
        self._siguiente = None

        self._hilo = QtCore.QThread(self)
        self._hilo.setObjectName("fondo-mapa")
        self._trabajo = _Trabajo()
        self._trabajo.moveToThread(self._hilo)
        self._solicitar.connect(self._trabajo.componer)
        self._trabajo.listo.connect(self._recibir)

    def detener(self):
        self._siguiente = None
        if self._hilo.isRunning():
            self._hilo.quit()
            return self._hilo.wait(150)
        return True

    def pedir(self, nombre_servicio, vista, atenuar=True):
        servicio, _, zoom_maximo = servicio_de(nombre_servicio)
        if not servicio or vista.ancho < 10 or vista.alto < 10:
            return False
        if not self._hilo.isRunning():
            self._hilo.start()
        self._peticion += 1
        self._pendiente = (vista.mx, vista.my, vista.escala)
        tarea = (self._peticion, servicio, zoom_maximo,
                 vista.mx, vista.my, vista.escala,
                 int(vista.ancho), int(vista.alto),
                 self.velo if atenuar else 0.0)
        if self._ocupado:
            self._siguiente = tarea
        else:
            self._ocupado = True
            self._solicitar.emit(*tarea)
        return True

    @QtCore.Slot(int, object, str)
    def _recibir(self, peticion, imagen, error):
        self._ocupado = False
        if self._siguiente is not None:
            tarea, self._siguiente = self._siguiente, None
            self._ocupado = True
            self._solicitar.emit(*tarea)
        if peticion != self._peticion:
            return          # llego tarde: la vista ya cambio
        if error or imagen is None:
            self.fallo.emit(error or "sin imagen")
            return
        mx, my, escala = self._pendiente
        self.imagen_lista.emit(imagen, mx, my, escala)


def componer_sincrono(nombre_servicio, vista, atenuar=True):
    """
    Version bloqueante, para el generador de video: alli si conviene esperar
    a que el fondo este antes de pintar el fotograma.
    Devuelve QImage o None.
    """
    from . import mapa_incluido
    if nombre_servicio == mapa_incluido.NOMBRE:
        return _mapa_para_video().componer(vista,atenuar)
    servicio, _, zoom_maximo = servicio_de(nombre_servicio)
    if not servicio:
        return None
    try:
        descargador = motor_fondo.DescargadorFondo()
        imagen = descargador._componer(servicio, zoom_maximo, vista.mx, vista.my,
                                       vista.escala, int(vista.ancho),
                                       int(vista.alto), 0.30 if atenuar else 0.0)
        return _a_qimage(imagen)
    except Exception:
        return None


@lru_cache(maxsize=1)
def _mapa_para_video():
    from .mapa_incluido import MapaIncluido
    return MapaIncluido()
