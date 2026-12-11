# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Widget del mapa: dibuja la escena, deja navegarla y reproduce el transito.

El dibujo lo hace mapview/render.py, el mismo que usa el generador de video.
Aqui solo estan la interaccion (zoom, arrastre, clic), el mapa de fondo y el
reloj de la reproduccion.
"""

import time
from datetime import datetime, timedelta

from PySide6 import QtCore, QtGui, QtWidgets

from . import render
from . import suavizado as mod_suave, teselas
from .pistas import Escena, a_momento
from .representacion import elegir, pistas_unicas, serie, rango
from .proyeccion import Vista, a_mercator
from . import mapa_incluido

RETARDO_FONDO_MS = 350


class WidgetMapa(QtWidgets.QWidget):

    punto_seleccionado = QtCore.Signal(object, int)   # pista, indice
    tiempo_cambiado = QtCore.Signal(object)           # datetime
    reproduccion_cambiada = QtCore.Signal(bool)
    aviso_fondo = QtCore.Signal(str)
    seguimiento_cambiado = QtCore.Signal(bool)

    def __init__(self, padre=None, modo_buque="punto"):
        super().__init__(padre)
        self.setMinimumSize(420, 300)
        self.setMouseTracking(True)
        self.setFocusPolicy(QtCore.Qt.StrongFocus)
        self.setCursor(QtCore.Qt.CrossCursor)
        self.setAutoFillBackground(False)

        self.escena = Escena()
        self.vista = Vista(self.width(), self.height())
        # Suavizado visual encendido de salida: los saltos de un par de
        # metros que trae el GPS no son movimiento del buque. Se apaga desde
        # la propia pestana para ver el dato crudo.
        self.opciones = render.Opciones(suavizado=mod_suave.Ajuste(),
                                        rotulos=True, leyenda=True,
                                        escala=True, rutas=True,
                                        modo_buque=modo_buque)
        self.seleccion = None
        self.seleccion_instante = None
        self._auto_ajuste = True
        self._arrastrando = False
        self._hubo_arrastre = False
        self._ultimo_raton = QtCore.QPoint()

        # reproduccion
        self.t_actual = None
        self._reproduciendo = False
        self._velocidad = 30
        self._reloj_real = None
        # La camara sigue a la embarcacion durante la reproduccion.
        self.seguir = False
        self._clave_seguida = None
        self._serie_seguida = None
        self._temporizador = QtCore.QTimer(self)
        self._temporizador.setTimerType(QtCore.Qt.PreciseTimer)
        self._temporizador.setInterval(33)
        self._temporizador.timeout.connect(self._tic)

        # mapa de fondo
        self._nombre_fondo = teselas.SIN_FONDO
        self._atenuar_fondo = True
        self._imagen_fondo = None
        # Ultimo fotograma rasterizado, con la firma de lo que representaba.
        self._cuadro = None
        self._cuadro_firma = None
        self._cuadro_vista = None
        self._fondo_centro = None
        self._fondo_escala = None
        self._servicio = teselas.ServicioFondo(self)
        self._servicio.imagen_lista.connect(self._fondo_recibido)
        self._servicio.fallo.connect(self._fondo_fallo)
        self._espera_fondo = QtCore.QTimer(self)
        self._espera_fondo.setSingleShot(True)
        self._espera_fondo.setInterval(RETARDO_FONDO_MS)
        self._espera_fondo.timeout.connect(self._pedir_fondo)
        self._mapa_incluido = mapa_incluido.MapaIncluido() if mapa_incluido.disponible() else None
        if self._mapa_incluido is not None:
            self.vista.ajustar_a([a_mercator(8.84,-79.59),a_mercator(9.42,-79.96)],30)
            self.fijar_fondo(mapa_incluido.NOMBRE,False)

    # -- datos -----------------------------------------------------------

    def fijar_fichas(self, fichas):
        """Registro de embarcaciones: de ahi salen dimensiones y offsets."""
        self.opciones.fichas = fichas or {}
        self.update()

    def fijar_modo_buque(self, modo):
        """'punto' (representacion de siempre) o 'casco' (a escala real)."""
        self.opciones.modo_buque = modo
        self.update()

    def cargar(self, escena: Escena, reencuadrar=True, conservar=False):
        anterior = self.t_actual
        reproduciendo = self._reproduciendo
        clave = self._clave_seguida
        self.escena = escena
        self.seleccion = None
        self.seleccion_instante = None
        if not conservar:
            self.opciones.series.clear()
        self.detener()
        minimo,maximo = self.rango_visible()
        self.t_actual = (max(minimo,min(maximo,anterior))
                         if conservar and anterior is not None and minimo is not None
                         else maximo)
        if clave not in {p.clave for p in escena.pistas}:
            self._clave_seguida = None
            self._serie_seguida = None
        if not escena.pistas:
            self.fijar_seguir(False)
        if reencuadrar:
            self.ajustar()
        else:
            self.update()
        self.tiempo_cambiado.emit(self.t_actual)
        if conservar and reproduciendo and escena.pistas and self.t_actual < maximo:
            self.reproducir()

    def ajustar(self):
        if self.seguir:
            self.fijar_seguir(False)
        self._auto_ajuste = True
        self.vista.redimensionar(self.width(), self.height())
        if self.vista.ajustar_a(Escena(pistas_unicas(self.escena,self.opciones.series)).puntos_para_encuadre()):
            self._invalidar_fondo()
        self.update()

    def centrar_en_pista(self, pista, indice=None):
        if pista is None or not len(pista):
            return
        i = len(pista) - 1 if indice is None else max(0, min(indice, len(pista) - 1))
        trazo = mod_suave.vista(pista,self.opciones.suavizado)
        if self.t_actual is not None and i == pista.hasta(self.t_actual):
            from .movimiento import posicion
            _,mx,my,_,_ = posicion(pista,trazo,self.t_actual)
        else:
            mx,my = trazo.mx[i],trazo.my[i]
        self.vista.centrar_en(mx,my)
        self._auto_ajuste = False
        self._invalidar_fondo()
        self.update()

    def destacar(self, clave):
        self.opciones.destacada = clave
        self.update()

    # -- reproduccion -----------------------------------------------------

    def en_replay(self):
        _,maximo = self.rango_visible()
        return self.t_actual is not None and maximo is not None and self.t_actual < maximo

    def rango_visible(self):
        return rango(self.escena,self.opciones.series)

    def reproduciendo(self):
        return self._reproduciendo

    def fijar_velocidad(self, factor):
        if self._reproduciendo and self._reloj_real is not None:
            self._tic()
        self._velocidad = max(1, int(factor))

    def fijar_estela(self, segundos):
        self.opciones.estela_s = segundos
        self.update()

    def reproducir(self):
        minimo,maximo = self.rango_visible()
        if minimo is None or maximo <= minimo:
            return
        if self.t_actual is None or self.t_actual >= maximo:
            pista = self.pista_seguida() if self.seguir else None
            self.t_actual = pista.momentos[0] if pista is not None else minimo
        self._reproduciendo = True
        self._reloj_real = time.monotonic()
        if self.seguir:
            self._centrar_en_seguido(inmediato=True)
        self.tiempo_cambiado.emit(self.t_actual)
        self.update()
        self._temporizador.start()
        self.reproduccion_cambiada.emit(True)

    def detener(self):
        if self._temporizador.isActive():
            self._temporizador.stop()
        if self._reproduciendo:
            self._reproduciendo = False
            self.reproduccion_cambiada.emit(False)

    def alternar(self):
        self.detener() if self._reproduciendo else self.reproducir()

    def ir_a(self, momento):
        if momento is None:
            return
        minimo,maximo = self.rango_visible()
        if minimo is not None:
            momento = max(minimo,min(maximo,momento))
        self.t_actual = momento
        if self._reproduciendo:
            self._reloj_real = time.monotonic()
        if self.seguir:
            self._centrar_en_seguido(inmediato=True)
        self.tiempo_cambiado.emit(momento)
        self.update()

    def ir_a_fraccion(self, fraccion):
        minimo,maximo = self.rango_visible()
        if minimo is None:
            return
        total = (maximo-minimo).total_seconds()
        self.ir_a(minimo + timedelta(seconds=total * fraccion))

    def fraccion_actual(self):
        minimo,maximo = self.rango_visible()
        total = (maximo-minimo).total_seconds() if minimo is not None else 0
        if total <= 0 or self.t_actual is None:
            return 1.0
        return (self.t_actual-minimo).total_seconds() / total

    def _tic(self):
        """
        Avanza la reproduccion con el tiempo REAL transcurrido.

        Se mide con un reloj monotonico y no con la hora del sistema: la hora
        del sistema puede saltar hacia atras con un ajuste de NTP o un cambio
        de horario, y la reproduccion daria un tiron o se quedaria clavada.

        Tampoco se avanza "una fila por tic": los mensajes no llegan a
        intervalos regulares, asi que eso deformaria la velocidad real del
        transito. A velocidad 1x, un segundo de reloj es un segundo de
        registro, vengan dos muestras o veinte.
        """
        ahora = time.monotonic()
        _,maximo = self.rango_visible()
        if not self._reproduciendo or self.t_actual is None or maximo is None:
            return
        if self._reloj_real is not None:
            avance = (ahora - self._reloj_real) * self._velocidad
            nuevo = self.t_actual + timedelta(seconds=avance)
            if nuevo >= maximo:
                self._reloj_real = ahora
                self.ir_a(maximo)
                self.detener()
                return
            self.t_actual = nuevo
            self.tiempo_cambiado.emit(self.t_actual)
            if self.seguir:
                self._centrar_en_seguido()
            self.update()
        self._reloj_real = ahora

    # -- seguimiento de camara -------------------------------------------

    def fijar_seguir(self, activo):
        """Activa o desactiva el seguimiento de la camara."""
        self.seguir = bool(activo)
        if self.seguir:
            self._centrar_en_seguido(inmediato=True)
            self.update()
        self.seguimiento_cambiado.emit(self.seguir)

    def fijar_buque_seguido(self, clave):
        if clave != self._clave_seguida:
            self._serie_seguida = None
        self._clave_seguida = clave
        self.destacar(clave)
        if self.seguir:
            self._centrar_en_seguido(inmediato=True)

    def fijar_serie_seguida(self,serie):
        self._serie_seguida = tuple(serie) if serie is not None else None
        if self._clave_seguida is not None:
            if self._serie_seguida is None:
                self.opciones.series.pop(self._clave_seguida,None)
            else:
                self.opciones.series[self._clave_seguida] = self._serie_seguida
        minimo,maximo = self.rango_visible()
        if minimo is not None and self.t_actual is not None:
            self.ir_a(max(minimo,min(maximo,self.t_actual)))
        if self.seguir:
            self._centrar_en_seguido(inmediato=True)
        self.update()

    def pista_para_clave(self, clave,serie=None):
        candidatas = [p for p in self.escena.pistas if p.clave == clave and len(p)]
        return elegir(candidatas, serie if serie is not None else self.opciones.series.get(clave))

    def pista_seguida(self):
        """
        Que embarcacion sigue la camara: la seleccionada, o si no la primera
        de la escena, que es la del transito.
        """
        if self._clave_seguida is not None:
            pista = self.pista_para_clave(self._clave_seguida,self._serie_seguida)
            if pista is not None:
                return pista
        if self.seleccion is not None and self.seleccion[0] in self.escena.pistas:
            return self.seleccion[0]
        if self.escena and self.escena.pistas:
            return pistas_unicas(self.escena,self.opciones.series)[0]
        return None

    def _centrar_en_seguido(self,inmediato=False):
        """
        Centra la camara en la embarcacion seguida, sin tirones.

        El centro se mueve una fraccion de la distancia que falta, de modo que
        la camara acompaña en vez de saltar. Es UNA sola cosa la que mueve la
        camara: no hay un temporizador aparte que compita con este.
        """
        pista = self.pista_seguida()
        if pista is None or not len(pista):
            return
        from . import suavizado as _suave
        from .movimiento import posicion
        trazo = _suave.vista(pista, self.opciones.suavizado)
        _, destino_x, destino_y, _, _ = posicion(pista,trazo,self.t_actual)
        suavidad = 1.0 if inmediato else 0.25
        self.vista.mx += (destino_x - self.vista.mx) * suavidad
        self.vista.my += (destino_y - self.vista.my) * suavidad
        self._auto_ajuste = False
        self._invalidar_fondo()

    # -- mapa de fondo ----------------------------------------------------

    def fijar_fondo(self, nombre, atenuar=True):
        self._nombre_fondo = nombre
        self._atenuar_fondo = atenuar
        self._invalidar_fondo()
        servicio, atribucion, _ = teselas.servicio_de(nombre)
        self.opciones.atribucion = mapa_incluido.ATRIBUCION if nombre == mapa_incluido.NOMBRE else atribucion if servicio else ""
        self.opciones.aviso = ""
        self.update()

    def nombre_fondo(self):
        return self._nombre_fondo

    def _invalidar_fondo(self):
        """
        Marca el fondo como caducado, pero NO lo borra.

        Antes se ponia a None en cada desplazamiento y en cada cambio de
        zoom, asi que el mapa se quedaba en blanco hasta que llegaba la
        imagen nueva. Ahora la imagen anterior se sigue dibujando -desplazada
        o reescalada segun haga falta- y se sustituye cuando la nueva esta
        lista. Es lo que hace cualquier mapa: mejor una imagen un poco
        estirada que un hueco blanco.
        """
        if self._nombre_fondo == mapa_incluido.NOMBRE:
            self._espera_fondo.stop()
            return
        servicio, _, _ = teselas.servicio_de(self._nombre_fondo)
        if servicio:
            self._espera_fondo.start()
        else:
            self._imagen_fondo = None

    def _pedir_fondo(self):
        """
        Pide el fondo nuevo, pero NO mientras el usuario arrastra.

        Durante un arrastre la vista cambia en cada movimiento del raton.
        Pedir una composicion por cada uno saturaba el hilo de teselas y el
        disco con trabajo que se tiraba al movimiento siguiente, y era parte
        de por que el mapa iba a tirones. Se espera a soltar.
        """
        if self._nombre_fondo == mapa_incluido.NOMBRE:
            return
        if self._arrastrando:
            self._espera_fondo.start()
            return
        self.vista.redimensionar(self.width(), self.height())
        self._servicio.pedir(self._nombre_fondo, self.vista, self._atenuar_fondo)

    @QtCore.Slot(object, float, float, float)
    def _fondo_recibido(self, imagen, mx, my, escala):
        self._imagen_fondo = imagen
        self._fondo_centro = (mx, my)
        self._fondo_escala = escala
        self.opciones.aviso = ""
        self.update()

    @QtCore.Slot(str)
    def _fondo_fallo(self, mensaje):
        self._imagen_fondo = None
        # Sin conexion la aplicacion sigue: se avisa y se dibujan las rutas.
        self.opciones.aviso = "Sin mapa de fondo (%s)" % mensaje
        self.aviso_fondo.emit(mensaje)
        self.update()

    # Mas alla de este factor de zoom, estirar la imagen anterior se ve peor
    # que no ponerla: se deja el fondo liso y se espera a la nueva.
    MAXIMO_ESTIRADO = 6.0

    def _fondo_alineado(self):
        """
        Fondo listo para pintar, SIEMPRE que haya alguno utilizable.

        Al desplazar, la imagen anterior se mueve con el mapa. Al cambiar el
        zoom se reescala -queda momentaneamente menos nitida- en vez de
        desaparecer. La georreferencia se respeta en los dos casos: la imagen
        se coloca por su centro en metros de Mercator y se escala por la
        razon entre la escala con la que se compuso y la actual, de modo que
        el buque y su estela siguen cayendo donde les toca.
        """
        if self._nombre_fondo == mapa_incluido.NOMBRE and self._mapa_incluido is not None:
            return self._mapa_incluido.componer_movimiento(self.vista,self._atenuar_fondo)
        if self._imagen_fondo is None or self._fondo_escala is None:
            return None
        img = self._imagen_fondo
        razon = self.vista.escala / self._fondo_escala
        if razon <= 0 or razon > self.MAXIMO_ESTIRADO or razon < 1.0 / self.MAXIMO_ESTIRADO:
            return None

        cx, cy = self.vista.proyectar(*self._fondo_centro)
        ancho = img.width() * razon
        alto = img.height() * razon
        izq = cx - ancho / 2.0
        arr = cy - alto / 2.0

        if abs(razon - 1.0) < 1e-9:
            dx = int(round(izq))
            dy = int(round(arr))
            if dx == 0 and dy == 0 and img.width() == self.vista.ancho                     and img.height() == self.vista.alto:
                return img

        lienzo = QtGui.QImage(self.vista.ancho, self.vista.alto,
                              QtGui.QImage.Format_RGB32)
        lienzo.fill(QtGui.QColor(render.SUPERFICIE))
        pintor = QtGui.QPainter(lienzo)
        pintor.setRenderHint(QtGui.QPainter.SmoothPixmapTransform, True)
        pintor.drawImage(QtCore.QRectF(izq, arr, ancho, alto), img,
                         QtCore.QRectF(0, 0, img.width(), img.height()))
        pintor.end()
        return lienzo

    # -- Qt ---------------------------------------------------------------

    def resizeEvent(self, evento):
        self.vista.redimensionar(self.width(), self.height())
        if self._auto_ajuste:
            self.vista.ajustar_a(Escena(pistas_unicas(self.escena,self.opciones.series)).puntos_para_encuadre())
        self._invalidar_fondo()
        super().resizeEvent(evento)

    def _firma_cuadro(self):
        """
        Identifica el fotograma. Si no ha cambiado nada, el anterior sirve.

        Entra todo lo que puede alterar lo que se ve: el encuadre, el instante
        de la reproduccion, la seleccion, el fondo y las opciones de dibujo.
        """
        op = self.opciones
        fondo = self._imagen_fondo
        return (self.vista.mx, self.vista.my, self.vista.escala,
                self.vista.ancho, self.vista.alto,
                self.t_actual, id(self.escena), getattr(op,'vector_cog',True),
                None if self.seleccion is None
                else (id(self.seleccion[0]), self.seleccion[1]),
                id(fondo) if fondo is not None else 0,
                self._fondo_escala,
                op.rotulos, op.velocidad, op.rumbo, op.leyenda, op.leyenda_detallada, op.escala,
                op.rutas, op.estela_s, op.destacada, op.modo_buque,
                tuple(sorted(op.series.items())),
                op.punto_gps, op.corregir_montaje, op.aviso, op.atribucion,
                op.suavizado.clave_rumbo() if op.suavizado is not None else None)

    def paintEvent(self, _evento):
        self.vista.redimensionar(self.width(), self.height())
        ancho, alto = self.vista.ancho, self.vista.alto
        with QtGui.QPainter(self) as pintor:
            try:
                if self._arrastrando and self._cuadro is not None and self._cuadro_vista is not None:
                    mx0, my0, escala0 = self._cuadro_vista
                    if abs(escala0-self.vista.escala)<1e-12:
                        dx=(mx0-self.vista.mx)*self.vista.escala
                        dy=-(my0-self.vista.my)*self.vista.escala
                        pintor.fillRect(0,0,ancho,alto,render.SUPERFICIE)
                        pintor.drawPixmap(int(round(dx)),int(round(dy)),self._cuadro)
                        return
                firma=self._firma_cuadro()
                if self._cuadro is None or self._cuadro_firma!=firma or self._cuadro.size()!=self.size():
                    cuadro=QtGui.QPixmap(ancho,alto)
                    cuadro.fill(render.SUPERFICIE)
                    with QtGui.QPainter(cuadro) as p2:
                        render.dibujar(p2,self.escena,self.vista,self.opciones,
                            self.t_actual if self.en_replay() else None,
                            self._fondo_alineado(),self.seleccion)
                    self._cuadro=cuadro
                    self._cuadro_firma=firma
                    self._cuadro_vista=(self.vista.mx,self.vista.my,self.vista.escala)
                pintor.drawPixmap(0,0,self._cuadro)
            except Exception:
                import logging
                logging.getLogger('SafePilot.mapa').exception('No se pudo dibujar el mapa')
                self.detener()
                pintor.fillRect(self.rect(),QtGui.QColor('#edf2f8'))
                pintor.setPen(QtGui.QColor('#7d2341'))
                pintor.drawText(self.rect(),QtCore.Qt.AlignCenter,'No se pudo dibujar esta selección. Revisa el registro o vuelve a cargar el archivo.')
                self.aviso_fondo.emit('Error de representación; reproducción pausada.')

    def wheelEvent(self, evento):
        pasos = evento.angleDelta().y() / 120.0
        if not pasos:
            return
        pos = evento.position()
        self.vista.acercar(1.25 ** pasos, pos.x(), pos.y())
        self._auto_ajuste = False
        self._invalidar_fondo()
        self.update()

    def mousePressEvent(self, evento):
        if evento.button() == QtCore.Qt.LeftButton:
            self._arrastrando = True
            self._hubo_arrastre = False
            self._ultimo_raton = evento.position().toPoint()
            self.setCursor(QtCore.Qt.ClosedHandCursor)

    def mouseMoveEvent(self, evento):
        pos = evento.position()
        lat, lon = self.vista.latlon_en(pos.x(), pos.y())
        self.setToolTip("lat %.6f   lon %.6f" % (lat, lon))
        if not self._arrastrando:
            return
        punto = pos.toPoint()
        dx = punto.x() - self._ultimo_raton.x()
        dy = punto.y() - self._ultimo_raton.y()
        if abs(dx) > 2 or abs(dy) > 2:
            self._hubo_arrastre = True
            self._auto_ajuste = False
            # Mover el mapa a mano suspende el seguimiento: si no, la camara
            # pelearia con el usuario. Se vuelve a activar con su casilla.
            if self.seguir:
                self.seguir = False
                self.seguimiento_cambiado.emit(False)
        self._ultimo_raton = punto
        self.vista.desplazar_pixeles(dx, dy)
        self.update()

    def mouseReleaseEvent(self, evento):
        if evento.button() != QtCore.Qt.LeftButton:
            return
        self._arrastrando = False
        self.setCursor(QtCore.Qt.CrossCursor)
        if self._hubo_arrastre:
            # Al soltar se pide el fondo de la posicion definitiva.
            self._espera_fondo.start()
        if self._hubo_arrastre:
            self._invalidar_fondo()
            return
        pos = evento.position()
        encontrado = render.punto_mas_cercano(
            self.escena, self.vista, pos.x(), pos.y(),
            self.t_actual, self.opciones.estela_s,
            suavizado=self.opciones.suavizado, opciones=self.opciones, detallar=True)
        self.seleccion = encontrado[:2] if encontrado is not None else None
        self.seleccion_instante = None
        if encontrado is not None:
            from .movimiento import posicion
            pista, indice, actual = encontrado
            self.detener()
            if not actual:
                self.ir_a(pista.momentos[indice])
            muestra = posicion(pista,mod_suave.vista(pista,self.opciones.suavizado),self.t_actual)
            self.seleccion_instante = dict(momento=self.t_actual, estimada=muestra[4]>0,
                                           entre=(muestra[0],muestra[3]))
        self.update()
        if encontrado is not None:
            self.punto_seleccionado.emit(encontrado[0], encontrado[1])

    def mouseDoubleClickEvent(self, evento):
        pos = evento.position()
        self.vista.acercar(1.8, pos.x(), pos.y())
        self._auto_ajuste = False
        self._invalidar_fondo()
        self.update()

    def keyPressEvent(self, evento):
        tecla = evento.key()
        if tecla == QtCore.Qt.Key_Space:
            self.alternar()
        elif tecla in (QtCore.Qt.Key_Plus, QtCore.Qt.Key_Equal):
            self.vista.acercar(1.4); self._auto_ajuste = False
            self._invalidar_fondo(); self.update()
        elif tecla == QtCore.Qt.Key_Minus:
            self.vista.acercar(1 / 1.4); self._auto_ajuste = False
            self._invalidar_fondo(); self.update()
        elif tecla == QtCore.Qt.Key_Home:
            self.ajustar()
        else:
            super().keyPressEvent(evento)

    def seleccionar_fila(self, fila, centrar=False):
        """Marca en el mapa la fila elegida en una tabla."""
        from app.seleccion import clave_de
        import bisect
        clave = clave_de(fila)
        momento = a_momento(fila.get('Timestamp_Local'))
        for pista in self.escena.pistas:
            if str(fila.get('MMSI') or '') != pista.clave:
                continue
            if fila.get('Fuente') and fila.get('Fuente') != pista.fuente:
                continue
            if fila.get('Feed') and fila.get('Feed') != pista.feed:
                continue
            if momento is None:
                indices = range(len(pista))
            else:
                indices = range(bisect.bisect_left(pista.momentos,momento),
                                bisect.bisect_right(pista.momentos,momento))
            for i in indices:
                candidata = pista.filas[i]
                if candidata is fila or (clave is not None and clave_de(candidata)==clave):
                    self.detener()
                    self.fijar_buque_seguido(pista.clave)
                    self.fijar_serie_seguida(serie(pista))
                    self.ir_a(pista.momentos[i])
                    self.seleccion = (pista, i)
                    self.seleccion_instante = dict(momento=pista.momentos[i],estimada=False,entre=(i,i))
                    if centrar or not self._visible(pista, i):
                        trazo = mod_suave.vista(pista,self.opciones.suavizado)
                        self.vista.centrar_en(trazo.mx[i], trazo.my[i])
                        self._auto_ajuste = False
                        self._invalidar_fondo()
                    self.update()
                    return True
        return False

    def _visible(self, pista, i, margen=40):
        x, y = self.vista.proyectar(pista.mx[i], pista.my[i])
        return (margen <= x <= self.vista.ancho - margen
                and margen <= y <= self.vista.alto - margen)

    def closeEvent(self, evento):
        self._servicio.detener()
        super().closeEvent(evento)
