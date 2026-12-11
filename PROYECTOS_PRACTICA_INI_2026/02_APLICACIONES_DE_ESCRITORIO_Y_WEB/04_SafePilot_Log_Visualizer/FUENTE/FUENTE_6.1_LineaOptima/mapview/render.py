# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Dibujo del mapa sobre un QPainter.

Este modulo es el unico sitio donde se pinta la escena. Lo usan por igual:

  - el widget del mapa, en su paintEvent
  - el generador de video, pintando sobre un QImage fuera de pantalla

Por eso el MP4 se parece a lo que ve el usuario cuando pulsa Reproducir: es
literalmente el mismo codigo de dibujo, con el mismo encuadre y las mismas
opciones.

Criterios de legibilidad (los mismos que ya estaban validados):
  - cada trayectoria lleva un ribete claro debajo, para no perderse sobre la
    imagen de satelite
  - la identidad nunca queda solo en el color: hay leyenda y rotulos con el
    nombre de cada embarcacion
  - los rotulos y la barra de escala van sobre un panel claro
"""

from datetime import timedelta
import math

from PySide6 import QtCore, QtGui

from . import casco as mod_casco
from . import geometria as mod_geo
from . import suavizado as mod_suave
from .proyeccion import escala_bonita
from .movimiento import posicion, rumbo as rumbo_interpolado
from .representacion import pistas_unicas

SUPERFICIE = QtGui.QColor("#FCFCFB")
RIBETE = QtGui.QColor("#FCFCFB")
TINTA = QtGui.QColor("#0B0B0B")
TINTA_SEC = QtGui.QColor("#52514E")
TINTA_TENUE = QtGui.QColor("#898781")
BORDE_PANEL = QtGui.QColor("#C3C2B7")
SELECCION = QtGui.QColor("#0B0B0B")

MAX_ROTULOS = 16
MAX_LEYENDA = 12
MAX_PUNTOS_TRAZO = 6000
MINIMO_CASCO_PX = 7      # por debajo de esto el casco no se distingue
MAX_RIBETES = 24         # ribete claro solo cuando hay pocas trayectorias
# Margen para dar por visible la posicion del instante. Se toma holgado para
# que el casco de un buque grande siga saliendo aunque su antena quede justo
# fuera del borde.
MARGEN_BUQUE_PX = 400


class Opciones(object):
    """Que se dibuja. El dialogo de video expone las mismas casillas."""

    def __init__(self, **kw):
        self.rotulos = kw.get("rotulos", True)
        # Datos que acompanan al nombre sobre el mapa. Van apagados de salida
        # para no recargar la carta; se encienden desde la propia pestana.
        self.velocidad = kw.get("velocidad", False)   # SOG en nudos
        self.rumbo = kw.get("rumbo", False)           # rumbo en grados
        self.leyenda = kw.get("leyenda", True)
        self.leyenda_detallada = kw.get('leyenda_detallada',False)
        self.escala = kw.get("escala", True)
        self.reloj = kw.get("reloj", False)
        self.rutas = kw.get("rutas", True)
        self.logo = kw.get("logo", False)
        self.atribucion = kw.get("atribucion", "")
        self.aviso = kw.get("aviso", "")
        self.estela_s = kw.get("estela_s", 300)      # None = completa
        self.destacada = kw.get("destacada", None)   # clave MMSI a resaltar
        self.imagen_logo = kw.get("imagen_logo", None)
        # "punto"  -> representacion de siempre (circulo de tamano fijo)
        # "casco"  -> poligono a escala geografica real con las dimensiones
        #             y los offsets del archivo, orientado por el rumbo
        self.modo_buque = kw.get("modo_buque", "punto")
        self.fichas = kw.get("fichas", {})           # clave MMSI -> ficha
        self.punto_gps = kw.get("punto_gps", True)   # marca de la antena
        # Resta al rumbo el headingOffset que declara el log cuando el
        # compas va montado girado respecto al eje del buque. Se puede
        # apagar para comparar con el dato crudo del sensor.
        self.corregir_montaje = kw.get("corregir_montaje", True)
        # Suavizado VISUAL de la trayectoria (mapview/suavizado.py): un
        # Ajuste, o None para dibujar la posicion tal cual se registro. No
        # altera los datos; solo lo que se pinta aqui y en el video.
        self.suavizado = kw.get("suavizado", None)
        self.series = dict(kw.get('series') or {})


_CACHE_PLUMAS = {}


def _pluma(color, ancho, trazo=None, punta=QtCore.Qt.RoundCap):
    """
    Pluma lista para dibujar, reutilizada.

    Las plumas distintas son unas pocas -cuatro colores por dos estilos, mas
    el ribete- pero se creaba una nueva por trayectoria y por fotograma: con
    913 embarcaciones, casi diez mil objetos QPen por segundo que habia que
    construir y tirar.
    """
    clave = (color.rgba() if hasattr(color, "rgba") else color,
             ancho, trazo, punta)
    guardada = _CACHE_PLUMAS.get(clave)
    if guardada is not None:
        return guardada
    pluma = QtGui.QPen(QtGui.QColor(color), ancho)
    pluma.setCapStyle(punta)
    pluma.setJoinStyle(QtCore.Qt.RoundJoin)
    if trazo:
        # el patron de Qt va en multiplos del ancho de la pluma
        pluma.setDashPattern([max(1.0, v / float(ancho)) for v in trazo])
    if len(_CACHE_PLUMAS) > 512:
        _CACHE_PLUMAS.clear()
    _CACHE_PLUMAS[clave] = pluma
    return pluma


def _rango_visible(pista, t_actual, estela_s):
    """(desde, hasta) de los puntos que toca dibujar en este instante."""
    if t_actual is None:
        return 0, len(pista) - 1
    hasta = pista.hasta(t_actual)
    if hasta < 0:
        return 0, -1
    if estela_s is None:
        return 0, hasta
    desde = pista.desde(t_actual - timedelta(seconds=estela_s))
    return min(desde, hasta), hasta


def dibujar(pintor, escena, vista, opciones, t_actual=None, fondo=None,
            seleccion=None):
    """
    Pinta la escena completa.

    pintor    : QPainter ya activo
    escena    : mapview.pistas.Escena
    vista     : mapview.proyeccion.Vista (su ancho/alto manda)
    opciones  : Opciones
    t_actual  : instante de la reproduccion, o None para verlo todo
    fondo     : QImage/QPixmap del mapa base ya alineado, o None
    seleccion : (pista, indice) resaltado, o None
    """
    pintor.setRenderHint(QtGui.QPainter.Antialiasing, True)
    pintor.setRenderHint(QtGui.QPainter.TextAntialiasing, True)

    ancho, alto = vista.ancho, vista.alto
    pintor.fillRect(0, 0, ancho, alto, SUPERFICIE)
    if fondo is not None:
        pintor.drawImage(0, 0, fondo)

    if escena.vacia():
        pintor.setPen(TINTA_TENUE)
        pintor.setFont(QtGui.QFont("Segoe UI", 11))
        pintor.drawText(QtCore.QRect(0, 0, ancho, alto), QtCore.Qt.AlignCenter,
                        "No hay trayectorias para esta selección." if hasattr(escena,'indices') else "Procesa un archivo para ver el recorrido.")
        _pie(pintor, vista, opciones)
        return

    destacada = opciones.destacada
    rotulos = []
    visibles = []
    # Rectangulo visible, para descartar de un golpe lo que no se ve.
    recuadro = mod_geo.recuadro_visible(vista)
    firma = mod_geo.firma_vista(vista)
    clave_suave = (opciones.suavizado.clave()
                   if opciones.suavizado is not None else None)
    trazos = mod_geo.Agrupador()
    ribetes = mod_geo.Agrupador()
    cascos = []
    # El nombre, la velocidad y el rumbo comparten rotulo: basta con que se
    # pida uno de los tres para que haya algo que escribir.
    hay_rotulo = opciones.rotulos or opciones.velocidad or opciones.rumbo

    for pista in pistas_unicas(escena, opciones.series):
        desde, hasta = _rango_visible(pista, t_actual, opciones.estela_s)
        if hasta < desde:
            continue
        visibles.append(pista)

        # Lo que se DIBUJA. Con el suavizado apagado es la propia pista.
        # Los indices son los mismos en ambos casos, asi que una seleccion
        # hecha sobre el dibujo sigue apuntando a la fila real del archivo.
        trazo = mod_suave.vista(pista, opciones.suavizado,
                                (opciones.fichas or {}).get(pista.clave))

        # Recorte: si la trayectoria no toca la pantalla no se proyecta ni un
        # punto. Es lo que hace que ver todas las embarcaciones a la vez deje
        # de costar lo mismo que verlas una a una.
        caja = mod_geo.caja_de(trazo, pista, clave_suave)
        if mod_geo.fuera(caja, recuadro):
            continue

        atenuada = destacada is not None and pista.clave != destacada
        color = QtGui.QColor(pista.color)
        if atenuada:
            color.setAlpha(90)

        n = hasta - desde + 1
        camino, xf, yf, _puntos = mod_geo.camino_cacheado(
            trazo, desde, hasta, vista, pista, firma)
        muestra = posicion(pista,trazo,t_actual)
        _, mx_actual, my_actual, _, _ = muestra
        xf, yf = vista.proyectar(mx_actual,my_actual)
        if muestra[4] > 0:
            # La estela llega a la posición interpolada; la caché de la
            # trayectoria registrada permanece intacta.
            camino = QtGui.QPainterPath(camino)
            camino.moveTo(*vista.proyectar(trazo.mx[hasta], trazo.my[hasta]))
            camino.lineTo(xf, yf)

        if opciones.rutas and (n >= 2 or muestra[4] > 0):
            grosor = 4 if (destacada is not None and not atenuada) else 3
            # El ribete claro es una segunda pasada de 6 o 7 pixeles de ancho
            # por debajo de cada trayectoria, para que se vean sobre el
            # satelite. Con cientos de trayectorias a la vez duplicaba el
            # coste de rasterizado sin aportar nada: amontonadas, el ribete de
            # una tapa el color de la de al lado. Se reserva para cuando hay
            # pocas, que es cuando de verdad se distingue.
            if not atenuada and len(cascos) < MAX_RIBETES:
                ribetes.agregar("ribete", _pluma(RIBETE, grosor + 3), camino)
            trazos.agregar((pista.color, atenuada, grosor, pista.trazo),
                           _pluma(color, grosor, pista.trazo), camino)

        # El buque del instante se pinta despues de los trazos, para que
        # ninguna trayectoria le pase por encima. Si la posicion de ESTE
        # instante cae fuera de la pantalla no se dibuja: el rectangulo
        # envolvente de la trayectoria entera puede tocar la vista aunque el
        # buque este ahora mismo muy lejos, y con mucho zoom eso hacia
        # construir cientos de cascos que nadie veia.
        dentro = (-MARGEN_BUQUE_PX <= xf <= ancho + MARGEN_BUQUE_PX
                  and -MARGEN_BUQUE_PX <= yf <= alto + MARGEN_BUQUE_PX)
        if dentro:
            cascos.append((pista, trazo, hasta, color, atenuada, xf, yf, muestra))
        if dentro and not atenuada and hay_rotulo:
            texto = _rotulo(pista, hasta, opciones, muestra)
            if texto:
                rotulos.append((xf, yf, texto))

    # Primero todos los ribetes y despues todos los trazos: asi el ribete de
    # una trayectoria no tapa el color de la de al lado.
    ribetes.pintar(pintor)
    trazos.pintar(pintor)

    # Los puntos de posicion se juntan por color en un solo trazo. Antes se
    # hacia una llamada drawEllipse por embarcacion: 913 por fotograma.
    puntos = {}
    for pista, trazo, hasta, color, atenuada, xf, yf, muestra in cascos:
        # El vector COG expresa desplazamiento, independientemente del
        # heading que orienta físicamente el casco (deriva o marcha atrás).
        if getattr(opciones,'vector_cog',True) and not atenuada:
            row=pista.filas[hasta]
            cog=_numero(row.get('COG_deg'))
            sog=_numero(row.get('SOG_kn'))
            if cog is not None and 0<=cog<360 and sog is not None and sog>=.3:
                rad=math.radians(cog)
                dx,dy=math.sin(rad),-math.cos(rad)
                tip=QtCore.QPointF(xf+dx*36,yf+dy*36)
                pintor.setPen(_pluma('#006e91',1.5,(5,3)))
                pintor.drawLine(QtCore.QPointF(xf,yf),tip)
                pintor.setPen(_pluma('#006e91',1.5))
                for sign in (-1,1):
                    pintor.drawLine(tip,QtCore.QPointF(tip.x()-dx*7+sign*dy*3,tip.y()-dy*7-sign*dx*3))
        dibujado = False
        if opciones.modo_buque == "casco":
            dibujado = _casco(pintor, pista, trazo, hasta, vista, opciones,
                              color, atenuada, muestra[1:3], muestra)
        if not dibujado:
            radio = 7 if pista.origen == "propio" else 5
            if destacada is not None and not atenuada:
                radio += 2
            clave = (color.rgba(), radio)
            grupo = puntos.get(clave)
            if grupo is None:
                grupo = (color, QtGui.QPainterPath())
                puntos[clave] = grupo
            ficha = getattr(pista, 'ficha', None) or (opciones.fichas or {}).get(pista.clave)
            serie = mod_suave.rumbos(pista,ficha,opciones.suavizado,opciones.corregir_montaje)
            heading = rumbo_interpolado(serie, muestra)
            if heading is None:
                grupo[1].addEllipse(QtCore.QPointF(xf, yf), radio, radio)
            else:
                forma = QtGui.QPainterPath()
                forma.addPolygon(QtGui.QPolygonF([
                    QtCore.QPointF(0,-radio*1.5),QtCore.QPointF(radio,radio),
                    QtCore.QPointF(0,radio*.5),QtCore.QPointF(-radio,radio)]))
                forma.closeSubpath()
                transformacion = QtGui.QTransform().translate(xf,yf).rotate(heading)
                grupo[1].addPath(transformacion.map(forma))

    if puntos:
        pintor.setPen(_pluma(RIBETE, 2, punta=QtCore.Qt.FlatCap))
        for color, camino in puntos.values():
            pintor.setBrush(QtGui.QBrush(color))
            pintor.drawPath(camino)

    pintor.setBrush(QtCore.Qt.NoBrush)

    if rotulos and len(rotulos) <= MAX_ROTULOS:
        pintor.setFont(QtGui.QFont("Segoe UI", 8, QtGui.QFont.Bold))
        for x, y, nombre in rotulos:
            _texto_con_halo(pintor, x + 11, y - 9, nombre)

    if seleccion is not None:
        pista, i = seleccion
        if 0 <= i < len(pista) and pista in pistas_unicas(escena, opciones.series):
            trazo = mod_suave.vista(pista, opciones.suavizado,
                                (opciones.fichas or {}).get(pista.clave))
            mx,my = trazo.mx[i],trazo.my[i]
            if t_actual is not None and i == pista.hasta(t_actual):
                _,mx,my,_,_ = posicion(pista,trazo,t_actual)
            x, y = vista.proyectar(mx,my)
            pintor.setPen(QtGui.QPen(RIBETE, 5))
            pintor.drawEllipse(QtCore.QPointF(x, y), 11, 11)
            pintor.setPen(QtGui.QPen(SELECCION, 2))
            pintor.drawEllipse(QtCore.QPointF(x, y), 11, 11)

    if opciones.escala:
        _barra_escala(pintor, vista)
    if opciones.leyenda:
        _leyenda(pintor, visibles, destacada,opciones.leyenda_detallada)
    if opciones.reloj and t_actual is not None:
        _reloj(pintor, vista, t_actual)
    if opciones.logo and opciones.imagen_logo is not None:
        _logo(pintor, vista, opciones.imagen_logo)
    _pie(pintor, vista, opciones)


def _numero(valor):
    if valor is None or valor == "":
        return None
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def _rotulo(pista, indice, opciones, muestra=None):
    """
    Texto que acompana a la embarcacion: nombre, velocidad y rumbo.

    Cada pieza se puede encender por separado. La velocidad sale de la
    columna SOG_kn, que traen tanto las filas de navegacion como las del AIS.
    El rumbo es EL MISMO que orienta el casco -sale de la misma funcion- para
    que el numero escrito y el buque dibujado no puedan contradecirse.

    Cuando el dato no esta se escribe una raya, nunca un cero: no tener
    velocidad y estar parado no son lo mismo.
    """
    partes = []
    if opciones.rotulos:
        partes.append(pista.nombre)

    fila = pista.filas[indice] if indice < len(pista.filas) else {}
    if opciones.velocidad:
        sog = _numero(fila.get("SOG_kn"))
        partes.append(u"—" if sog is None else "%.1f kn" % sog)

    if opciones.rumbo:
        ficha = getattr(pista, 'ficha', None) or (opciones.fichas or {}).get(pista.clave)
        serie = mod_suave.rumbos(pista, ficha, opciones.suavizado,
                                 opciones.corregir_montaje)
        valor = (rumbo_interpolado(serie, muestra) if muestra is not None
                 else serie[indice] if indice < len(serie) else None)
        partes.append(u"—" if valor is None
                      else "%03d°" % (int(round(valor)) % 360))
    return "  ".join(partes)


def _ajuste_esclusa(mx, my, rumbo, manga_m):
    """
    Posicion corregida dentro de una camara, o None si no hay que tocar nada.

    Trabaja en coordenadas de Mercator porque es lo que usa el dibujo, pero la
    decision se toma en grados y en metros de terreno, que es donde la
    geometria de la camara significa algo.
    """
    try:
        from processing import esclusas as mod_esclusas
        from .proyeccion import a_mercator, de_mercator
    except Exception:                                          # noqa: BLE001
        return None
    if not mod_esclusas.cargar():
        return None
    lat, lon = de_mercator(mx, my)
    ajuste = mod_esclusas.estabilizar(lat, lon, rumbo, manga_m)
    if not ajuste.activo:
        return None
    return a_mercator(ajuste.lat, ajuste.lon)


def _casco(pintor, pista, trazo, indice, vista, opciones, color, atenuada, posicion_actual=None, muestra=None):
    """
    Dibuja el buque como poligono a escala geografica real.

    Devuelve False cuando no se puede (faltan dimensiones o rumbo, o a este
    nivel de acercamiento el casco no llegaria ni a unos pocos pixeles); en
    ese caso quien llama pinta el punto de siempre. Nunca se inventan medidas.
    """
    ficha = getattr(pista, 'ficha', None) or (opciones.fichas or {}).get(pista.clave)
    dim = mod_casco.Dimensiones.desde_ficha(ficha)
    if dim is None:
        return False

    # Descarte temprano por tamano. Antes se construia el poligono entero, se
    # proyectaba y DESPUES se miraba si cabia en unos pocos pixeles; con
    # cientos de embarcaciones en pantalla eso era trabajo tirado. La eslora
    # en pixeles sale de una division: si no llega, se deja el punto y ya.
    metros_px = vista.metros_por_pixel()
    if metros_px > 0 and dim.eslora / metros_px < MINIMO_CASCO_PX:
        return False

    # Rumbo con el que se dibuja. La decision de fondo (heading, COG o
    # bearing) la sigue tomando mapview/orientacion.py, que es la unica
    # funcion que la resuelve; mapview/suavizado.py solo estabiliza esa
    # serie para que el casco no baile. El valor registrado no se toca.
    serie = mod_suave.rumbos(pista, ficha, opciones.suavizado,
                             opciones.corregir_montaje)
    rumbo = (rumbo_interpolado(serie, muestra) if muestra is not None
             else serie[indice] if indice < len(serie) else None)
    if rumbo is None:
        return False

    mx, my = posicion_actual if posicion_actual is not None else (trazo.mx[indice],trazo.my[indice])

    # Estabilizacion dentro de una camara de esclusa.
    #
    # Dentro de una camara el casco aparecia montado sobre el muro. Las causas,
    # medidas sobre los registros reales, estan en processing/esclusas.py: el
    # punto de referencia de la antena llega mal declarado -MUHUT SILVER dice
    # babor 32,00 y estribor 0,00 sobre 32 m de manga; JAG AANCHAL declara
    # cuatro desplazamientos transversales distintos en el mismo archivo-.
    #
    # Aqui se limita lo que el DIBUJO puede apartarse del eje de la camara, al
    # hueco que de verdad queda entre la camara y la manga del buque. No se
    # mueve el buque a ninguna parte: se le impide ocupar un sitio donde no
    # cabe. Solo actua dentro de una camara reconocida en la cartografia; fuera
    # no se toca nada, y la posicion registrada queda intacta.
    # DESACTIVADO POR OMISION, y con motivo medido.
    #
    # Pegar el casco al eje de la camara exige fiarse de ese eje. Medido sobre
    # MUHUT SILVER (manga 32 m, camara de 33,53 m, hueco real 0,77 m por
    # banda), con 7.843 muestras dentro de camara:
    #
    #   eje del casco con el dato declarado (32/0) .... 29,47 m del eje
    #   eje del casco con la referencia centrada ...... 13,47 m del eje
    #
    # El dato declarado queda descartado: empeora. Pero incluso centrado
    # quedan 13,47 m, y un buque de 32 m en una camara de 33,53 m no puede
    # estar a 13 m del eje. Es decir: o la traza o el eje de la cartografia
    # estan corridos unos 13 m, y con los datos disponibles no se puede saber
    # cual. Mover todos los cascos 13 m hacia una linea sin verificar seria
    # inventar precision cartografica.
    #
    # Se deja la maquinaria lista y apagada: quien disponga de la geometria
    # autorizada de las camaras puede ajustar assets/maps/esclusas.json y
    # encenderla con `opciones.estabilizar_esclusa = True`.
    if getattr(opciones, "estabilizar_esclusa", False):
        ajuste = _ajuste_esclusa(mx, my, rumbo, dim.manga)
        if ajuste is not None:
            mx, my = ajuste

    poligono = mod_casco.construir(dim, rumbo, mx, my)
    if not poligono:
        return False

    puntos = [QtCore.QPointF(*vista.proyectar(px, py)) for px, py in poligono]
    xs = [p.x() for p in puntos]
    ys = [p.y() for p in puntos]
    if max(max(xs) - min(xs), max(ys) - min(ys)) < MINIMO_CASCO_PX:
        # a esta escala el casco real seria un borron: mejor el punto
        return False

    relleno = QtGui.QColor(color)
    relleno.setAlpha(70 if atenuada else 150)
    borde = QtGui.QColor(color)
    if atenuada:
        borde.setAlpha(110)

    forma = QtGui.QPolygonF(puntos)
    # ribete claro debajo, para que el casco no se pierda sobre el satelite
    pintor.setPen(QtGui.QPen(RIBETE, 3.0, QtCore.Qt.SolidLine,
                             QtCore.Qt.RoundCap, QtCore.Qt.RoundJoin))
    pintor.setBrush(QtCore.Qt.NoBrush)
    pintor.drawPolygon(forma)
    pintor.setPen(QtGui.QPen(borde, 1.6, QtCore.Qt.SolidLine,
                             QtCore.Qt.RoundCap, QtCore.Qt.RoundJoin))
    pintor.setBrush(QtGui.QBrush(relleno))
    pintor.drawPolygon(forma)

    # Marca de la antena. Va en el mismo punto sobre el que se ha montado el
    # casco: con el suavizado apagado es exactamente la posicion del archivo;
    # con el suavizado activo, la posicion dibujada. El valor registrado se
    # sigue leyendo sin tocar en el panel de datos y en los CSV.
    if opciones.punto_gps and not atenuada:
        x, y = vista.proyectar(mx, my)
        radio = 3.0
        pintor.setPen(QtGui.QPen(RIBETE, 2.0))
        pintor.setBrush(QtCore.Qt.NoBrush)
        pintor.drawEllipse(QtCore.QPointF(x, y), radio, radio)
        pintor.setPen(QtCore.Qt.NoPen)
        pintor.setBrush(QtGui.QBrush(TINTA))
        pintor.drawEllipse(QtCore.QPointF(x, y), radio, radio)

    pintor.setBrush(QtCore.Qt.NoBrush)
    return True


# ---------------------------------------------------------------------------
# Piezas
# ---------------------------------------------------------------------------

def _texto_con_halo(pintor, x, y, texto):
    pintor.setPen(RIBETE)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        pintor.drawText(QtCore.QPointF(x + dx, y + dy), texto)
    pintor.setPen(TINTA)
    pintor.drawText(QtCore.QPointF(x, y), texto)


def _panel(pintor, x0, y0, x1, y1):
    pintor.setPen(QtGui.QPen(BORDE_PANEL, 1))
    pintor.setBrush(QtGui.QBrush(SUPERFICIE))
    pintor.drawRoundedRect(QtCore.QRectF(x0, y0, x1 - x0, y1 - y0), 4, 4)
    pintor.setBrush(QtCore.Qt.NoBrush)


def _barra_escala(pintor, vista):
    metros, largo, etiqueta = escala_bonita(vista.metros_por_pixel())
    x0, y0 = 16, vista.alto - 26
    _panel(pintor, x0 - 9, y0 - 23, x0 + largo + 11, y0 + 11)
    pintor.setPen(QtGui.QPen(TINTA_SEC, 2))
    pintor.drawLine(QtCore.QPointF(x0, y0), QtCore.QPointF(x0 + largo, y0))
    for x in (x0, x0 + largo):
        pintor.drawLine(QtCore.QPointF(x, y0 - 4), QtCore.QPointF(x, y0 + 4))
    pintor.setFont(QtGui.QFont("Segoe UI", 8))
    pintor.setPen(TINTA_SEC)
    pintor.drawText(QtCore.QRectF(x0, y0 - 20, largo, 15),
                    QtCore.Qt.AlignCenter, etiqueta)


def _leyenda(pintor, pistas, destacada,detallada=False):
    if not pistas:
        return
    grupos = {}
    for pista in pistas:
        grupos.setdefault(pista.clave,[]).append(pista)
    entradas = pistas if detallada else [grupo[0] for grupo in grupos.values()]
    mostradas = entradas[:MAX_LEYENDA]
    sobran = len(entradas) - len(mostradas)
    x, y = 16, 16
    alto = 24 + 16 * len(mostradas) + (16 if sobran else 0)
    _panel(pintor, x - 9, y - 9, x + 272, y + alto)

    pintor.setFont(QtGui.QFont("Segoe UI", 8, QtGui.QFont.Bold))
    pintor.setPen(TINTA_SEC)
    buques = len({pista.clave for pista in pistas})
    pintor.drawText(QtCore.QPointF(x, y + 9),
                    "%d buques · %d trayectorias" % (buques, len(pistas)))
    y += 22
    pintor.setFont(QtGui.QFont("Segoe UI", 8))
    for pista in mostradas:
        color = QtGui.QColor(pista.color)
        if destacada is not None and pista.clave != destacada:
            color.setAlpha(110)
        pintor.setPen(_pluma(color, 3, pista.trazo, QtCore.Qt.FlatCap))
        pintor.drawLine(QtCore.QPointF(x, y + 5), QtCore.QPointF(x + 18, y + 5))
        pintor.setPen(TINTA_SEC)
        texto = pista.etiqueta if detallada else pista.nombre + ' · ' + '/'.join(sorted({p.fuente or p.origen for p in grupos[pista.clave]}))
        if len(texto) > 36:
            texto = texto[:35] + "…"
        pintor.drawText(QtCore.QPointF(x + 25, y + 9), texto)
        y += 16
    if sobran:
        pintor.setPen(TINTA_TENUE)
        cursiva = QtGui.QFont("Segoe UI", 8)
        cursiva.setItalic(True)
        pintor.setFont(cursiva)
        pintor.drawText(QtCore.QPointF(x, y + 9), "y %d más, en gris" % sobran)


def _reloj(pintor, vista, t_actual):
    texto = t_actual.strftime("%Y-%m-%d  %H:%M:%S")
    fuente = QtGui.QFont("Consolas", 13, QtGui.QFont.Bold)
    pintor.setFont(fuente)
    ancho = QtGui.QFontMetrics(fuente).horizontalAdvance(texto)
    x1 = vista.ancho - 16
    x0 = x1 - ancho - 20
    _panel(pintor, x0, 14, x1, 46)
    pintor.setPen(TINTA)
    pintor.drawText(QtCore.QRectF(x0, 14, x1 - x0, 32),
                    QtCore.Qt.AlignCenter, texto)


def _logo(pintor, vista, imagen):
    """Marca discreta en la esquina, sin deformar el logotipo."""
    alto = max(34, int(vista.alto * 0.062))
    escalada = imagen.scaledToHeight(alto, QtCore.Qt.SmoothTransformation)
    x = vista.ancho - escalada.width() - 16
    y = vista.alto - escalada.height() - 42
    pintor.save()
    pintor.setOpacity(0.92)
    pintor.drawImage(QtCore.QPointF(x, y), escalada)
    pintor.restore()


def _pie(pintor, vista, opciones):
    textos = [t for t in (opciones.aviso, opciones.atribucion) if t]
    if not textos:
        return
    texto = "   ·   ".join(textos)
    fuente = QtGui.QFont("Segoe UI", 7)
    pintor.setFont(fuente)
    ancho = QtGui.QFontMetrics(fuente).horizontalAdvance(texto)
    x1, y1 = vista.ancho - 8, vista.alto - 6
    x0, y0 = x1 - ancho - 10, y1 - 16
    pintor.setPen(QtCore.Qt.NoPen)
    pintor.setBrush(QtGui.QBrush(SUPERFICIE))
    pintor.drawRect(QtCore.QRectF(x0, y0, x1 - x0, y1 - y0))
    pintor.setBrush(QtCore.Qt.NoBrush)
    pintor.setPen(TINTA_SEC)
    pintor.drawText(QtCore.QRectF(x0, y0, x1 - x0, y1 - y0),
                    QtCore.Qt.AlignCenter, texto)


def punto_mas_cercano(escena, vista, x, y, t_actual=None, estela_s=None,
                      tolerancia=18.0, suavizado=None, opciones=None, detallar=False):
    """
    Busca el punto dibujado mas cercano al clic. Devuelve (pista, i) o None.

    Se busca sobre las coordenadas que se han DIBUJADO, para que el clic caiga
    donde el usuario ve la linea. El indice que se devuelve es el de la pista
    original, de modo que lo que se muestre despues sale del archivo.
    """
    unicas = pistas_unicas(escena, opciones.series if opciones is not None else None)
    # El casco actual tiene prioridad sobre muestras antiguas de la estela,
    # incluso cuando está detenido encima de cientos de posiciones pasadas.
    mejor, mejor_d = None, tolerancia ** 2
    for pista in unicas:
        if t_actual is not None and pista.hasta(t_actual) < 0:
            continue
        trazo = mod_suave.vista(pista, suavizado)
        muestra = posicion(pista, trazo, t_actual)
        i, mx, my, _, _ = muestra
        px, py = vista.proyectar(mx, my)
        d = (px-x)**2 + (py-y)**2
        dentro_casco = False
        if opciones is not None and opciones.modo_buque == 'casco':
            ficha = getattr(pista, 'ficha', None) or (opciones.fichas or {}).get(pista.clave)
            dim = mod_casco.Dimensiones.desde_ficha(ficha)
            if dim is not None and dim.eslora * vista.escala >= MINIMO_CASCO_PX:
                heading = rumbo_interpolado(mod_suave.rumbos(
                    pista, ficha, suavizado, opciones.corregir_montaje), muestra)
                if heading is not None:
                    poligono = mod_casco.construir(dim, heading, mx, my)
                    forma = QtGui.QPolygonF([QtCore.QPointF(*vista.proyectar(*p)) for p in poligono])
                    dentro_casco = forma.containsPoint(QtCore.QPointF(x,y), QtCore.Qt.OddEvenFill)
        if (d < tolerancia**2 or dentro_casco) and (mejor is None or d < mejor_d):
            mejor, mejor_d = (pista, i), d
    if mejor is not None:
        return (*mejor, True) if detallar else mejor
    for pista in unicas:
        desde, hasta = _rango_visible(pista, t_actual, estela_s)
        trazo = mod_suave.vista(pista, suavizado)
        for i in range(desde, hasta + 1):
            px, py = vista.proyectar(trazo.mx[i], trazo.my[i])
            d = (px - x) ** 2 + (py - y) ** 2
            if d < mejor_d:
                mejor, mejor_d = (pista, i), d
    return (*mejor, False) if detallar and mejor is not None else mejor
