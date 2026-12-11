# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Geometria del casco a escala geografica real.

El poligono NO es un icono de tamano fijo: se construye en METROS a partir de
las dimensiones declaradas en el archivo y se proyecta al mapa. Al acercarse
se ve mas grande y al alejarse mas pequeno, pero sus dimensiones sobre el
terreno son siempre las mismas.

SISTEMA DE REFERENCIA DEL BUQUE
-------------------------------
Origen = la ANTENA (la posicion que da el archivo), no el centro del casco.

                        PROA
                         ^
                         |  +y
             ┌───────────┴───────────┐
             │                       │
    babor ───┤          ● GPS        ├─── estribor
      -x     │                       │      +x
             └───────────────────────┘
                        POPA

    x = hacia estribor (metros)
    y = hacia proa (metros)

CONVENCION DE LOS DATOS (comprobada, no supuesta)
-------------------------------------------------
  · AIS (ITU-R M.1371): el mensaje entrega directamente las cuatro distancias
    desde la antena a proa, popa, babor y estribor.
  · SafePilot #OwnVes: lengthOffsetGPS se mide desde la PROA y widthOffsetGPS
    desde el costado que indica widthOffsetOriginGPS. Se verifico contra el
    mensaje AIS tipo 5 del propio buque (ver processing/parser.py,
    dimensiones_buque_propio).

RUMBO
-----
0° = Norte, 90° = Este, 180° = Sur, 270° = Oeste (NMEA $HEHDT y AIS). El eje
longitudinal del casco apunta al rumbo. Se prefiere el rumbo verdadero; si
falta, se usa el rumbo sobre el fondo (COG) y se deja constancia de ello.

ESCALA
------
En Web Mercator un metro de terreno no mide lo mismo en pantalla segun la
latitud: hay que dividir por cos(latitud). Sin esa correccion el buque saldria
mas grande de lo que es. verificar_escala() comprueba que el poligono
construido mide de verdad la eslora y la manga declaradas.
"""

import math

from . import orientacion
from .proyeccion import R_TIERRA, de_mercator

SEGMENTOS_PROA = 9          # suavidad del afinamiento de proa


class Dimensiones(object):
    """Las cuatro distancias desde la antena, en metros."""

    __slots__ = ("proa", "popa", "babor", "estribor", "origen")

    def __init__(self, proa, popa, babor, estribor, origen=""):
        self.proa = float(proa)
        self.popa = float(popa)
        self.babor = float(babor)
        self.estribor = float(estribor)
        self.origen = origen

    @property
    def eslora(self):
        return self.proa + self.popa

    @property
    def manga(self):
        return self.babor + self.estribor

    def valida(self):
        return self.eslora > 0.5 and self.manga > 0.2

    @classmethod
    def desde_ficha(cls, ficha):
        """
        Construye las dimensiones a partir de la ficha de la embarcacion.
        Devuelve None si el archivo no trae lo necesario: nunca se inventan
        medidas ni se usan las de otra embarcacion.
        """
        if not ficha:
            return None
        proa = _numero(ficha.get("Dim_Bow_m"))
        popa = _numero(ficha.get("Dim_Stern_m"))
        babor = _numero(ficha.get("Dim_Port_m"))
        estribor = _numero(ficha.get("Dim_Starboard_m"))
        if None not in (proa, popa, babor, estribor):
            origen = ficha.get("Dim_Source") or "archivo"
            babor, estribor, nota = _lado_corregido(babor, estribor, ficha)
            if not nota:
                babor, estribor, nota = _referencia_lateral(
                    babor, estribor, ficha)
            if nota:
                origen = "%s (%s)" % (origen, nota)
            dim = cls(proa, popa, babor, estribor, origen)
            return dim if dim.valida() else None
        return None


# Tolerancia para dar por "sin configurar" una referencia lateral, en metros.
# Medio metro: por debajo de eso no hay instalacion real que distinga nada, y
# por encima se respeta lo declarado.
TOLERANCIA_REFERENCIA_M = 0.5


def _lado_corregido(babor, estribor, ficha):
    """
    Corrige el lado del desplazamiento transversal en las medidas de SafePilot.

    Lo que se midio, y contra que
    -----------------------------
    La cartografia incluida trae el EJE de las doce camaras de las esclusas
    (ver processing/esclusas.py). Dentro de una camara de 33,53 m, un buque de
    32 m de manga tiene 0,77 m de hueco por banda: no hay sitio para estar mas
    lejos del eje. Eso convierte el eje en una regla con la que medir.

    Probadas las dos hipotesis sobre los dos buques del juego de pruebas que
    pasan por camaras Panamax, con 5.184 y 7.843 muestras dentro de camara, se
    obtiene la distancia MEDIANA del eje del casco al eje de la camara:

                      declarado   hueco   con el signo    invirtiendo
                                           declarado       el lado
        JAG AANCHAL     +3,96 m   0,77 m      7,78 m         0,14 m
        MUHUT SILVER   -16,00 m   0,77 m     29,47 m         2,52 m

    Con el lado invertido, JAG AANCHAL queda clavado en el eje. Con el
    declarado, el casco se va a casi ocho metros, que es lo que se veia como
    un buque montado sobre el muro.

    Alcance
    -------
    Solo se aplica a las medidas que deriva SafePilot de su propio #OwnVes o
    del feed ESG. Las que vienen del AIS siguen su norma, que esta bien
    definida y no da senales de estar invertida.

    El registro no se toca: las columnas Dim_Port_m y Dim_Starboard_m de las
    tablas y de los CSV conservan el valor del archivo. Lo que cambia es de
    que lado del punto GPS se DIBUJA el casco.
    """
    origen = (ficha.get("Dim_Source") or "").lower()
    if "safepilot" not in origen:
        return babor, estribor, ""
    if abs(babor - estribor) < 0.01:
        return babor, estribor, ""          # centrado: invertir no cambia nada
    return estribor, babor, "lado transversal corregido contra la esclusa"


def _referencia_lateral(babor, estribor, ficha):
    """
    Corrige la referencia lateral cuando el archivo la deja SIN CONFIGURAR.

    El problema, medido sobre los registros reales: MUHUT SILVER declara, por
    el feed ESG, babor = 32,00 m y estribor = 0,00 m sobre una manga de 32 m.
    Es decir, la antena estaria justo en el canto de estribor. Eso hace que el
    casco se dibuje con su eje 16 m a babor del punto GPS, y dentro de una
    camara de 33,53 m -donde a ese buque le quedan 0,77 m por banda- el casco
    aparece atravesando la pared.

    Que no es una medida real lo dice el propio archivo: su linea #OwnVes
    declara `widthOffsetOriginGPS = center`, o sea que el origen del
    desplazamiento transversal ES la crujia. La pareja (manga, 0) del feed es
    la firma de un punto de referencia que nadie configuro, no una antena
    montada en el costado.

    Dos casos se corrigen:

      · La referencia cae sobre un canto: uno de los dos valores es cero -o
        casi- y el otro vale la manga entera.
      · El archivo declara explicitamente que el origen es la crujia y no da
        ningun desplazamiento transversal.

    En ambos se centra la referencia y se DEJA CONSTANCIA en el origen de las
    dimensiones, que es lo que ve la ficha de diagnostico. No se toca el
    registro: las columnas Dim_Port_m y Dim_Starboard_m de las tablas y de los
    CSV siguen con el valor del archivo. Lo que cambia es donde se DIBUJA el
    casco, que es una representacion, no una medida.
    """
    manga = (babor or 0.0) + (estribor or 0.0)
    if manga <= 0.2:
        return babor, estribor, ""

    t = TOLERANCIA_REFERENCIA_M
    en_el_canto = ((babor <= t and estribor >= manga - t)
                   or (estribor <= t and babor >= manga - t))

    origen_declarado = (ficha.get("Width_Offset_GPS_Origen") or "").strip().lower()
    sin_desplazamiento = (ficha.get("Width_Offset_m") is None
                          and ficha.get("Width_Offset_GPS_m") is None)
    dice_crujia = origen_declarado in ("center", "centre", "crujia", "centro")

    if en_el_canto or (dice_crujia and sin_desplazamiento):
        mitad = manga / 2.0
        motivo = ("referencia lateral sin configurar, centrada"
                  if en_el_canto else
                  "origen declarado en crujia, centrada")
        return mitad, mitad, motivo
    return babor, estribor, ""


def _numero(valor):
    if valor is None or valor == "":
        return None
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def rumbo_de(fila, ficha=None, pista=None, indice=None,
             corregir_montaje=True):
    """
    Rumbo con el que se orienta el casco, en grados (0 = Norte).

    El calculo vive en mapview/orientacion.py, que es la unica funcion que lo
    resuelve: la usan igual el mapa, la reproduccion y el video. Aqui solo se
    reexporta para no romper a quien ya llamaba a casco.rumbo_de().
    """
    return orientacion.rumbo_de(fila, ficha, pista, indice,
                                corregir_montaje)


_CACHE_POLIGONO = {}


def poligono_local(dim):
    """
    Contorno del casco visto desde arriba, en metros y en el sistema del
    buque. Popa recta con las esquinas matadas, cuerpo paralelo y proa
    afinada. No se alteran las dimensiones reales para que quede mas bonito:
    el contorno se inscribe exactamente en eslora x manga.
    """
    # El contorno solo depende de las cuatro distancias, que no cambian en
    # todo el transito. Se recalculaba una vez por embarcacion y por
    # fotograma: con cientos en pantalla, cientos de veces por segundo.
    clave = (dim.proa, dim.popa, dim.babor, dim.estribor)
    guardado = _CACHE_POLIGONO.get(clave)
    if guardado is not None:
        return guardado

    babor, estribor = -dim.babor, dim.estribor
    proa, popa = dim.proa, -dim.popa
    eslora, manga = dim.eslora, dim.manga
    centro = (estribor + babor) / 2.0

    largo_proa = min(0.30 * eslora, 2.2 * manga)
    chaflan = min(0.10 * eslora, 0.22 * manga)
    inicio_proa = proa - largo_proa

    puntos = []
    # popa, de babor a estribor, con las esquinas matadas
    puntos.append((babor, popa + chaflan))
    puntos.append((babor + chaflan * 0.8, popa))
    puntos.append((estribor - chaflan * 0.8, popa))
    puntos.append((estribor, popa + chaflan))
    # costado de estribor hasta donde empieza a afinar la proa
    puntos.append((estribor, inicio_proa))
    # afinamiento de proa: perfil eliptico, de manga completa a punta
    for k in range(1, SEGMENTOS_PROA + 1):
        t = k / float(SEGMENTOS_PROA)
        factor = math.sqrt(max(0.0, 1.0 - t * t))
        y = inicio_proa + largo_proa * t
        puntos.append((centro + (estribor - centro) * factor, y))
    # bajada por babor, simetrica
    for k in range(SEGMENTOS_PROA - 1, 0, -1):
        t = k / float(SEGMENTOS_PROA)
        factor = math.sqrt(max(0.0, 1.0 - t * t))
        y = inicio_proa + largo_proa * t
        puntos.append((centro + (babor - centro) * factor, y))
    puntos.append((babor, inicio_proa))
    if len(_CACHE_POLIGONO) > 4000:
        _CACHE_POLIGONO.clear()
    _CACHE_POLIGONO[clave] = puntos
    return puntos


def girar(puntos, rumbo_grados):
    """
    Del sistema del buque (x=estribor, y=proa) a (este, norte), en metros.

    Con rumbo 0 la proa va al norte; con 90, al este. Comprobacion rapida:
    rumbo 90 -> este = y (la proa apunta al este) y norte = -x (estribor
    queda al sur), que es lo correcto.
    """
    radianes = math.radians(rumbo_grados)
    seno, coseno = math.sin(radianes), math.cos(radianes)
    return [(x * coseno + y * seno, -x * seno + y * coseno) for x, y in puntos]


def a_mercator(puntos_en_metros, mx, my, latitud):
    """
    De metros de terreno (este, norte) a metros de Mercator alrededor de la
    posicion (mx, my). En Mercator las distancias estan ampliadas por
    1/cos(latitud): sin esta correccion el casco saldria mas grande de lo que
    mide en realidad.
    """
    factor = math.cos(math.radians(latitud))
    if factor <= 1e-9:
        factor = 1e-9
    return [(mx + este / factor, my + norte / factor)
            for este, norte in puntos_en_metros]


def construir(dim, rumbo_grados, mx, my):
    """
    Poligono del casco listo para dibujar, en metros de Mercator.
    Devuelve [] si no hay dimensiones o rumbo utilizables.
    """
    if dim is None or not dim.valida() or rumbo_grados is None:
        return []
    latitud, _ = de_mercator(mx, my)
    return a_mercator(girar(poligono_local(dim), rumbo_grados), mx, my, latitud)


# ---------------------------------------------------------------------------
# Comprobacion de escala (requisito 19 del encargo)
# ---------------------------------------------------------------------------

def _distancia_terreno(a, b, latitud):
    """Distancia real en metros entre dos puntos dados en metros de Mercator."""
    factor = math.cos(math.radians(latitud))
    return math.hypot(b[0] - a[0], b[1] - a[1]) * factor


def verificar_escala(dim, rumbo_grados, mx, my, tolerancia=0.02):
    """
    Comprueba que el poligono construido mide de verdad la eslora y la manga
    declaradas. Sirve para detectar el error clasico de tratar metros como
    grados, o de olvidar la correccion por latitud de Mercator.

    Devuelve un dict con lo medido, lo declarado, el error relativo y si pasa.
    """
    if dim is None or not dim.valida() or rumbo_grados is None:
        return {"ok": False, "motivo": "sin dimensiones o sin rumbo"}

    latitud, _ = de_mercator(mx, my)
    proa_popa = girar([(0.0, dim.proa), (0.0, -dim.popa)], rumbo_grados)
    babor_estribor = girar([(-dim.babor, 0.0), (dim.estribor, 0.0)],
                           rumbo_grados)
    p = a_mercator(proa_popa, mx, my, latitud)
    b = a_mercator(babor_estribor, mx, my, latitud)

    eslora_medida = _distancia_terreno(p[0], p[1], latitud)
    manga_medida = _distancia_terreno(b[0], b[1], latitud)
    error_eslora = abs(eslora_medida - dim.eslora) / dim.eslora
    error_manga = abs(manga_medida - dim.manga) / dim.manga

    return {
        "ok": error_eslora <= tolerancia and error_manga <= tolerancia,
        "eslora_declarada": dim.eslora,
        "eslora_medida": eslora_medida,
        "error_eslora": error_eslora,
        "manga_declarada": dim.manga,
        "manga_medida": manga_medida,
        "error_manga": error_manga,
        "latitud": latitud,
    }
