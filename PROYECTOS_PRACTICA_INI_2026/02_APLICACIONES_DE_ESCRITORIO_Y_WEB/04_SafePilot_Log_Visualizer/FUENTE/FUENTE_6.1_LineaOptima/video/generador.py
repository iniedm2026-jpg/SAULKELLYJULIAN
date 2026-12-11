# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Generacion del video del transito.

Cada fotograma se pinta con mapview/render.py -el mismo codigo que dibuja el
mapa en pantalla- sobre un QImage fuera de pantalla, y se envia a FFmpeg por
la entrada estandar. Por eso el MP4 se parece a lo que ve el usuario al pulsar
Reproducir: no es una animacion aparte, es la misma escena.

Corre en un QThread: la ventana no se congela y se puede cancelar.
"""

import os
import time
from datetime import timedelta

from PySide6 import QtCore, QtGui

from mapview import render, teselas
from mapview.proyeccion import Vista

RESOLUCIONES = [
    ("1280 × 720 (HD)", (1280, 720)),
    ("1920 × 1080 (Full HD)", (1920, 1080)),
    ("2560 × 1440 (2K)", (2560, 1440)),
    ("Resolución actual del mapa", None),
]
FPS = [24, 30, 60]
VELOCIDADES = [1, 2, 5, 10, 20, 30, 50, 100, 200, 500]
ESTELAS = [("Sin estela", 0), ("1 min", 60), ("5 min", 300),
           ("10 min", 600), ("30 min", 1800), ("Completa", None)]


class Ajustes(object):
    """Lo que el usuario elige en el dialogo."""

    def __init__(self):
        self.destino = ""
        self.t_inicio = None
        self.t_fin = None
        self.ancho = 1920
        self.alto = 1080
        self.fps = 30
        self.velocidad = 30
        self.estela_s = 300
        self.calidad = "Alta"
        self.claves = None            # None = todas las visibles
        self.mostrar_reloj = True
        self.mostrar_nombres = True
        self.mostrar_velocidad = False
        self.mostrar_rumbo = False
        self.mostrar_rutas = True
        self.mostrar_escala = True
        self.mostrar_logo = True
        self.fondo = ""               # nombre del servicio, "" = sin fondo
        self.atenuar_fondo = True
        self.ruta_logo = ""
        # representacion de las embarcaciones: "punto" (la de siempre) o
        # "casco" (poligono a escala real con dimensiones, offsets y rumbo)
        self.modo_buque = "punto"
        self.fichas = {}
        self.punto_gps = True
        self.corregir_montaje = True
        # Ajuste de suavizado visual, o None para el dato crudo.
        self.suavizado = None
        self.series = {}
        # "auto"   -> encuadra todo el recorrido elegido
        # "actual" -> conserva el encuadre que tiene el mapa en pantalla, que
        #             es lo que hace falta para que los cascos a escala se
        #             vean: encuadrando toda la bahia no llegan ni a un pixel
        self.encuadre = "auto"
        self.vista_actual = None      # (mx, my, escala, ancho, alto)

    def total_fotogramas(self):
        if not (self.t_inicio and self.t_fin):
            return 0
        segundos_reales = max(0.0, (self.t_fin - self.t_inicio).total_seconds())
        if self.velocidad <= 0:
            return 0
        return max(1, int(round(segundos_reales / self.velocidad * self.fps)))

    def duracion_video_s(self):
        total = self.total_fotogramas()
        return total / float(self.fps) if self.fps else 0.0


class GeneradorVideo(QtCore.QThread):

    progreso = QtCore.Signal(int, int, float)   # hecho, total, segundos restantes
    etapa = QtCore.Signal(str)
    terminado = QtCore.Signal(str)              # ruta del archivo
    fallo = QtCore.Signal(str)
    cancelado = QtCore.Signal()

    def __init__(self, escena, ajustes: Ajustes, padre=None):
        super().__init__(padre)
        self.escena = escena
        self.ajustes = ajustes
        self._cancelar = False

    def cancelar(self):
        self._cancelar = True

    # -- hilo -------------------------------------------------------------

    def run(self):
        from . import ffmpeg
        codificador = None
        parcial = False
        try:
            aj = self.ajustes
            total = aj.total_fotogramas()
            if total <= 0:
                self.fallo.emit(
                    "El rango elegido no contiene movimiento suficiente para "
                    "generar un video.")
                return
            if not self.escena.pistas:
                self.fallo.emit(
                    "No hay embarcaciones visibles con los filtros actuales.")
                return

            self.etapa.emit("Preparando el encuadre…")
            vista = Vista(aj.ancho, aj.alto)
            if aj.encuadre == "actual" and aj.vista_actual:
                mx, my, escala, ancho_in, alto_in = aj.vista_actual
                vista.centrar_en(mx, my)
                # se conserva la misma porcion de terreno que se ve en pantalla
                vista.escala = escala * min(aj.ancho / float(ancho_in),
                                            aj.alto / float(alto_in))
            else:
                puntos = self._puntos_encuadre()
                if not vista.ajustar_a(puntos, margen=120):
                    self.fallo.emit(
                        "Las embarcaciones elegidas no tienen posiciones.")
                    return

            fondo = None
            if aj.fondo:
                self.etapa.emit("Preparando fotogramas…")
                fondo = teselas.componer_sincrono(aj.fondo, vista,
                                                  aj.atenuar_fondo)
                if fondo is None:
                    # sin conexion se sigue: el video sale sin mapa base
                    self.etapa.emit("Sin mapa de fondo; se continúa sin él.")

            logo = None
            if aj.mostrar_logo and aj.ruta_logo and os.path.isfile(aj.ruta_logo):
                logo = QtGui.QImage(aj.ruta_logo)
                if logo.isNull():
                    logo = None

            opciones = render.Opciones(
                rotulos=aj.mostrar_nombres,
                velocidad=aj.mostrar_velocidad,
                rumbo=aj.mostrar_rumbo,
                leyenda=True,
                escala=aj.mostrar_escala,
                reloj=aj.mostrar_reloj,
                rutas=aj.mostrar_rutas,
                logo=aj.mostrar_logo and logo is not None,
                imagen_logo=logo,
                estela_s=aj.estela_s,
                atribucion=teselas.servicio_de(aj.fondo)[1] if aj.fondo else "",
                modo_buque=aj.modo_buque,
                fichas=aj.fichas,
                punto_gps=aj.punto_gps,
                corregir_montaje=aj.corregir_montaje,
                suavizado=aj.suavizado,
                series=aj.series,
            )

            self.etapa.emit("Codificando…")
            codificador = ffmpeg.Codificador(aj.destino, vista.ancho,
                                             vista.alto, aj.fps, aj.calidad)
            vista.redimensionar(codificador.ancho, codificador.alto)
            codificador.abrir()

            imagen = QtGui.QImage(vista.ancho, vista.alto,
                                  QtGui.QImage.Format_ARGB32_Premultiplied)
            inicio = time.time()
            paso = aj.velocidad / float(aj.fps)

            for k in range(total):
                if self._cancelar:
                    parcial = True
                    break
                momento = aj.t_inicio + timedelta(seconds=paso * k)
                imagen.fill(QtGui.QColor(render.SUPERFICIE))
                pintor = QtGui.QPainter(imagen)
                try:
                    render.dibujar(pintor, self.escena, vista, opciones,
                                   momento, fondo, None)
                finally:
                    # Un error de datos no debe destruir un QImage con un
                    # QPainter activo: Qt abortaría todo el proceso.
                    pintor.end()

                codificador.escribir(imagen.constBits().tobytes())

                if k % 5 == 0 or k == total - 1:
                    transcurrido = time.time() - inicio
                    restantes = 0.0
                    if k > 0:
                        restantes = transcurrido / (k + 1) * (total - k - 1)
                    self.progreso.emit(k + 1, total, restantes)

            codigo = codificador.cerrar()
            codificador = None

            if parcial:
                self._borrar(aj.destino)
                self.cancelado.emit()
                return
            if codigo != 0:
                self.fallo.emit("FFmpeg termino con codigo %d.\n\n%s"
                                % (codigo, ""))
                return
            if not os.path.isfile(aj.destino) or os.path.getsize(aj.destino) == 0:
                self.fallo.emit("FFmpeg no genero el archivo de video.")
                return
            self.terminado.emit(aj.destino)

        except Exception as err:
            detalle = str(err)
            if codificador is not None:
                extra = codificador.mensaje_error()
                if extra:
                    detalle += "\n\n" + extra
                codificador.abortar()
            self.fallo.emit(detalle)

    # -- apoyo ------------------------------------------------------------

    def _puntos_encuadre(self):
        """
        El encuadre se calcula con TODO el recorrido de las embarcaciones
        elegidas, no con el primer fotograma: asi la camara no se mueve y
        nada se sale del cuadro a mitad del video.
        """
        aj = self.ajustes
        puntos = []
        from mapview.representacion import pistas_unicas
        for pista in pistas_unicas(self.escena,aj.series):
            if aj.claves is not None and pista.clave not in aj.claves:
                continue
            desde = pista.desde(aj.t_inicio) if aj.t_inicio else 0
            hasta = pista.hasta(aj.t_fin) if aj.t_fin else len(pista) - 1
            desde = max(0, min(desde, len(pista) - 1))
            hasta = max(-1, min(hasta, len(pista) - 1))
            for i in range(desde, hasta + 1):
                puntos.append((pista.mx[i], pista.my[i]))
        return puntos

    @staticmethod
    def _borrar(ruta):
        try:
            if ruta and os.path.isfile(ruta):
                os.remove(ruta)
        except OSError:
            pass


def nombre_por_defecto(carpeta=None):
    """SafePilot_Transit_YYYY-MM-DD_HH-MM-SS.mp4"""
    from datetime import datetime
    nombre = "SafePilot_Transit_%s.mp4" % datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S")
    return os.path.join(carpeta, nombre) if carpeta else nombre
