# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Geometria del dibujo: recorte, simplificacion y agrupacion de trazos.

POR QUE EXISTE ESTE MODULO
--------------------------
Con todas las embarcaciones a la vez el mapa iba a tirones. Medido sobre el
transito de MSC LEILA, 913 trayectorias y 57 550 puntos, en una ventana de
1400x800:

    construir la escena ..........  0.73 s
    primer dibujo ................  1381 ms
    redibujado en caliente .......   307 ms      <- unos 3 fotogramas por segundo

El perfil senalaba tres cosas, no una:

    5 442 llamadas a QPainter.drawPath ..... 0.506 s   (1 814 por fotograma)
    222 585 llamadas a Vista.proyectar ..... 0.060 s   (74 195 por fotograma)
    172 650 llamadas a QPainterPath.lineTo . 0.047 s

Es decir: se proyectaba y se dibujaba TODO, estuviera o no dentro de la
pantalla, punto por punto, y con una llamada de dibujo por trayectoria.

LAS TRES MEDIDAS QUE SE APLICAN AQUI
------------------------------------
1. RECORTE POR VISTA. Cada trayectoria guarda su rectangulo envolvente. Si no
   toca el rectangulo visible, no se proyecta ni un punto. Al acercarse al
   buque propio esto descarta casi todas las demas de un golpe, que es
   justamente el caso en el que la aplicacion iba mas lenta.

2. SIMPLIFICACION POR ZOOM. Dos puntos que caen en el mismo pixel no aportan
   nada al dibujo. Se saltan mientras se proyecta, con una comparacion de
   enteros. Los datos completos no se tocan: la seleccion, las tablas y los
   calculos siguen viendo todas las muestras. Solo se dibuja menos.

3. UN TRAZO POR PLUMA. Las trayectorias que comparten color y estilo se juntan
   en un unico QPainterPath. Se pasa de una llamada de dibujo por trayectoria
   a una por pluma distinta, que son unas pocas.

TODO ESTO ES SOLO DIBUJO
------------------------
Ni una posicion, ni un instante, ni una fila cambian. Lo unico que cambia es
cuanto trabajo se hace para pintar lo que de verdad se ve.
"""

from PySide6 import QtCore, QtGui

# Margen en pixeles alrededor de la ventana. Una trayectoria que pasa justo
# por fuera puede tener un tramo que entra: con el margen no se corta en seco.
MARGEN_PX = 96

# Separacion minima en pixeles entre dos puntos dibujados. Por debajo caen en
# el mismo pixel y no se distinguen.
MINIMO_PX = 1.0

# Tope de puntos por trayectoria, como ultima red de seguridad.
MAX_PUNTOS = 6000


def caja_de(trazo, pista=None, clave=None):
    """
    Rectangulo envolvente de una trayectoria en metros de Mercator.

    Se calcula una sola vez por trayectoria y se guarda en la propia pista: el
    recorrido no cambia mientras no cambie el suavizado, y recorrer cien mil
    puntos en cada fotograma solo para saber si hay que dibujarlos seria peor
    que dibujarlos.
    """
    if pista is not None:
        cache = getattr(pista, "_caja", None)
        if cache is not None and cache[0] == clave:
            return cache[1]
    mx, my = trazo.mx, trazo.my
    if not mx:
        caja = None
    else:
        caja = (min(mx), min(my), max(mx), max(my))
    if pista is not None:
        try:
            pista._caja = (clave, caja)
        except AttributeError:
            pass
    return caja


def recuadro_visible(vista):
    """Rectangulo de la pantalla en metros de Mercator, con su margen."""
    escala = vista.escala or 1.0
    semi_x = (vista.ancho / 2.0 + MARGEN_PX) / escala
    semi_y = (vista.alto / 2.0 + MARGEN_PX) / escala
    return (vista.mx - semi_x, vista.my - semi_y,
            vista.mx + semi_x, vista.my + semi_y)


def fuera(caja, recuadro):
    """Verdadero si el rectangulo de la trayectoria no toca el de la vista."""
    if caja is None:
        return True
    return (caja[2] < recuadro[0] or caja[0] > recuadro[2]
            or caja[3] < recuadro[1] or caja[1] > recuadro[3])


def firma_vista(vista):
    """
    Identifica el encuadre. Si no ha cambiado, el camino proyectado sigue
    valiendo tal cual y no hay que volver a calcularlo.
    """
    return (vista.mx, vista.my, vista.escala, vista.ancho, vista.alto)


def camino_cacheado(trazo, desde, hasta, vista, pista=None, firma=None):
    """
    Camino proyectado, reutilizando el del fotograma anterior si vale.

    Durante la reproduccion la camara suele estar quieta y la mayoria de las
    trayectorias no cambian de un fotograma al siguiente: una embarcacion que
    emite por AIS cada varios segundos conserva el mismo tramo visible durante
    decenas de fotogramas. Volver a proyectar sus puntos cada vez era trabajo
    repetido.

    La clave incluye el encuadre y el tramo visible, asi que en cuanto
    cualquiera de los dos cambia se recalcula. No se devuelve nunca un camino
    que no corresponda a lo que se esta mirando.
    """
    if firma is None:
        firma = firma_vista(vista)
    clave = (firma, desde, hasta)
    if pista is not None:
        guardado = getattr(pista, "_camino", None)
        if guardado is not None and guardado[0] == clave:
            return guardado[1]
        if guardado is not None:
            firma_anterior, inicio_anterior, fin_anterior = guardado[0]
            if (inicio_anterior == desde and fin_anterior == hasta
                    and firma_anterior[2:] == firma[2:]):
                # El seguimiento desplaza la cámara una fracción de píxel
                # por frame. Trasladar un QPainterPath en C++ conserva la
                # georreferenciación y evita reproyectar miles de puntos en
                # Python en cada tick. El margen asegura bordes completos.
                dx = (firma_anterior[0] - firma[0]) * firma[2]
                dy = (firma[1] - firma_anterior[1]) * firma[2]
                if abs(dx) < MARGEN_PX/2 and abs(dy) < MARGEN_PX/2:
                    path, xf, yf, count = guardado[1]
                    moved = QtGui.QTransform.fromTranslate(dx,dy).map(path)
                    return moved, (xf+dx if xf is not None else None), (yf+dy if yf is not None else None), count
    resultado = construir_camino(trazo, desde, hasta, vista)
    if pista is not None:
        try:
            pista._camino = (clave, resultado)
        except AttributeError:
            pass
    return resultado


def construir_camino(trazo, desde, hasta, vista, camino=None):
    """
    Polilinea proyectada, recortada a la pantalla y simplificada.

    Devuelve (camino, x_final, y_final, puntos_dibujados).

    Tres cosas a la vez, y las tres importan:

    · La transformacion va escrita aqui dentro en vez de llamar a
      Vista.proyectar por cada punto. Con decenas de miles de puntos por
      fotograma, el coste de la llamada pesa mas que la multiplicacion.

    · RECORTE. Un recorrido que cruza la pantalla tiene casi todos sus puntos
      fuera de ella. Un tramo cuyos dos extremos quedan del mismo lado del
      recuadro no puede verse, asi que no se anade: se levanta el lapiz y se
      vuelve a bajar al reentrar. Sin esto, con mucho zoom se construian
      caminos de miles de pixeles de largo para dibujar un trocito.

    · SIMPLIFICACION. Dos puntos que caen en el mismo pixel no se distinguen.
      Se saltan con una comparacion.

    Los datos completos no se tocan: la seleccion y los calculos siguen viendo
    todas las muestras.
    """
    mx, my = trazo.mx, trazo.my
    escala = vista.escala or 1.0
    cx = vista.ancho / 2.0
    cy = vista.alto / 2.0
    vmx, vmy = vista.mx, vista.my

    # recuadro de recorte en pixeles, con margen
    x0 = -MARGEN_PX
    y0 = -MARGEN_PX
    x1 = vista.ancho + MARGEN_PX
    y1 = vista.alto + MARGEN_PX

    n = hasta - desde + 1
    paso = 1
    if n > MAX_PUNTOS:
        paso = n // MAX_PUNTOS + 1

    if camino is None:
        camino = QtGui.QPainterPath()
    else:
        camino.clear()

    minimo = MINIMO_PX
    ultimo_x = ultimo_y = None       # ultimo punto ANADIDO al camino
    prev_x = prev_y = None           # punto anterior, dentro o fuera
    lapiz_abajo = False
    dibujados = 0

    for i in range(desde, hasta + 1, paso):
        x = cx + (mx[i] - vmx) * escala
        y = cy - (my[i] - vmy) * escala

        if prev_x is None:
            prev_x, prev_y = x, y
            dentro = x0 <= x <= x1 and y0 <= y <= y1
            if dentro:
                camino.moveTo(x, y)
                ultimo_x, ultimo_y = x, y
                lapiz_abajo = True
                dibujados = 1
            continue

        # El tramo prev->actual se ve si no queda entero a un lado.
        if ((prev_x < x0 and x < x0) or (prev_x > x1 and x > x1)
                or (prev_y < y0 and y < y0) or (prev_y > y1 and y > y1)):
            lapiz_abajo = False
            prev_x, prev_y = x, y
            continue

        if not lapiz_abajo:
            # Se reentra: se arranca en el punto anterior para no perder el
            # tramo que cruza el borde.
            camino.moveTo(prev_x, prev_y)
            ultimo_x, ultimo_y = prev_x, prev_y
            lapiz_abajo = True
            dibujados += 1

        dx = x - ultimo_x
        dy = y - ultimo_y
        if (dx if dx >= 0 else -dx) >= minimo or (dy if dy >= 0 else -dy) >= minimo:
            camino.lineTo(x, y)
            ultimo_x, ultimo_y = x, y
            dibujados += 1
        prev_x, prev_y = x, y

    # El ultimo punto es donde esta el buque ahora: siempre se devuelve, y se
    # anade al camino si cae en pantalla.
    xf = cx + (mx[hasta] - vmx) * escala
    yf = cy - (my[hasta] - vmy) * escala
    if x0 <= xf <= x1 and y0 <= yf <= y1:
        if not lapiz_abajo:
            camino.moveTo(xf, yf)
            dibujados += 1
        elif xf != ultimo_x or yf != ultimo_y:
            camino.lineTo(xf, yf)
            dibujados += 1
    return camino, xf, yf, dibujados


class Agrupador(object):
    """
    Junta en un solo trazo las trayectorias que comparten pluma.

    Antes se hacia una llamada de dibujo por trayectoria -1 814 por fotograma
    con 913 embarcaciones-. Las plumas distintas son unas pocas: cuatro
    colores por dos estilos de linea, mas el ribete. Agrupando, el numero de
    llamadas deja de depender de cuantas embarcaciones haya.
    """

    __slots__ = ("grupos", "orden")

    def __init__(self):
        self.grupos = {}
        self.orden = []

    def agregar(self, clave, pluma, camino):
        g = self.grupos.get(clave)
        if g is None:
            g = (pluma, QtGui.QPainterPath())
            self.grupos[clave] = g
            self.orden.append(clave)
        g[1].addPath(camino)

    def pintar(self, pintor):
        """Dibuja los grupos en el orden en que aparecieron."""
        for clave in self.orden:
            pluma, camino = self.grupos[clave]
            pintor.setPen(pluma)
            pintor.drawPath(camino)
        return len(self.orden)

    def __len__(self):
        return len(self.orden)
