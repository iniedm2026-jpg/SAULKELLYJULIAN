# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Orientacion del buque: una unica funcion para todo.

La usan por igual el mapa, la reproduccion y la generacion de video, para que
el buque nunca salga bien en pantalla y mal en el video.

CONVENCION
----------
Rumbo nautico: 0 = Norte, 90 = Este, 180 = Sur, 270 = Oeste, sentido horario.
Es la de $HEHDT y la del AIS, y es la que usa esta aplicacion de principio a
fin. El sistema local del buque es x = estribor, y = proa, con el origen en la
ANTENA (ver mapview/casco.py).

CORRECCION DE MONTAJE  (el error que se corrige aqui)
-----------------------------------------------------
El compas GNSS de doble antena de SafePilot puede ir montado girado respecto
al eje del buque. En ese caso $HEHDT entrega el rumbo de la LINEA BASE entre
antenas, no el del buque, y el casco sale atravesado.

El propio log declara ese montaje en #OwnVes:

    headingOffset = 90.00      (y headingOffsetGPS = 90.00)

Comprobado sobre el log de referencia: FEDERAL IMPACT transmite por AIS, desde
su propio girocompas, un rumbo de 79 grados, mientras que $HEHDT registra
167.4. La diferencia es de -88.6 grados de mediana sobre 36 parejas
comparables (entre -89.2 y -86.8), que es justo el headingOffset declarado.

    rumbo del buque = rumbo registrado - headingOffset

    167.4 - 90 = 77.4, que coincide con los 77..79 que emite por AIS.

La correccion se aplica SOLO a lo que entrega ESE equipo, es decir a las filas
de navegacion del buque propio. El rumbo que llega por AIS ya viene del
girocompas de cada buque, referido a su eje, y no lleva ninguna correccion.

Esto ultimo incluye al propio buque: FEDERAL IMPACT tambien se oye a si mismo
por AIS, y esas filas traen 79 grados, que es el rumbo bueno. Restarles
tambien el offset las dejaba en 349, es decir 88 grados atravesadas, y el
casco daba un tiron 36 veces por hora. Por eso la correccion mira el ORIGEN DE
LA FILA y no solo de que buque es.

PRIORIDAD DEL RUMBO
-------------------
    1. Heading valido (orientacion fisica del casco)
    2. COG (direccion de desplazamiento sobre el terreno)
    3. Bearing calculado entre la posicion anterior y la actual

La estela NUNCA se usa como rumbo: solo sirve de comprobacion visual.
"""

import math

from .proyeccion import de_mercator

FUENTE_HEADING = "HEADING"
FUENTE_COG = "COG"
FUENTE_BEARING = "BEARING CALCULADO"
FUENTE_NINGUNA = ""

# Separacion minima entre dos posiciones para que su bearing signifique algo.
# Por debajo, el desplazamiento es ruido del GPS y no una direccion real.
MINIMO_BEARING_M = 12.0

# Origen de una fila que viene del equipo de a bordo. Es el mismo valor que
# usa mapview/pistas.ORIGEN_PROPIO; se repite aqui para no importar pistas y
# montar una dependencia circular.
ORIGEN_ABORDO = "propio"


def normalizar(angulo):
    """
    Devuelve el angulo en [0, 360) o None si no es utilizable.

    Trata correctamente None, cadenas vacias, texto no numerico, NaN, valores
    negativos y 360 (que es 0). El AIS usa 511 para 'no disponible'.
    """
    if angulo is None or angulo == "":
        return None
    try:
        valor = float(angulo)
    except (TypeError, ValueError):
        return None
    if math.isnan(valor) or math.isinf(valor):
        return None
    # Centinelas de "no disponible" definidos por ITU-R M.1371: 511 para el
    # rumbo verdadero y 3600 (decimas) para el COG. El decodificador ya los
    # convierte a None, pero si alguno se colara no debe pasar por un modulo
    # y acabar como un rumbo cualquiera.
    if valor in (511.0, 3600.0):
        return None
    # Cualquier otro valor se normaliza: 360 -> 0, 720 -> 0, -90 -> 270.
    return valor % 360.0


def bearing(lat1, lon1, lat2, lon2):
    """Rumbo geodesico del punto 1 al 2, en grados (0 = Norte, horario)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


# Un buque que navega NO puede llevar el casco exactamente de traves respecto
# a su propio desplazamiento. Cuando el rumbo recibido difiere del COG en algo
# muy proximo a un cuarto de vuelta, y ademas el buque esta haciendo camino, lo
# que llega no es la orientacion del casco.
#
# De donde sale el criterio: sobre los registros reales, el feed ESG entrega
# para ALGUNAS embarcaciones un rumbo girado exactamente +-90 grados. Medido
# sobre MSC LEILA y MUHUT SILVER, la mediana del desfase entre el rumbo y el
# COG del MISMO mensaje es de -0,6 y -0,1 grados -o sea, correcto en general-,
# pero los extremos caen en -90,5 y +90,5. Comprobado contra el AIS del mismo
# buque y la misma hora: TALOS da por AIS heading 142 con COG 142, y por ESG
# da 52,5 con COG 142,9. Un buque de 369 metros no navega de costado.
#
# La banda es estrecha a proposito. Un remolcador dando atras lleva el casco a
# 180 grados de su COG y eso es REAL; un buque abatido por la corriente puede
# ir a 20 o 30 grados y tambien es real. Lo unico que se descarta es el cuarto
# de vuelta exacto con el buque haciendo camino.
TRAVES_MINIMO_DEG = 85.0
TRAVES_MAXIMO_DEG = 95.0

# Por debajo de esta velocidad no se descarta nada: un buque girando sobre si
# mismo o empujado por remolcadores SI puede quedar de traves un rato, y ahi el
# COG tampoco significa gran cosa.
TRAVES_SOG_MINIMO_KN = 3.0


# ---------------------------------------------------------------------------
# Rumbo girado un cuarto de vuelta por el feed
# ---------------------------------------------------------------------------
#
# Medido sobre los registros reales: el feed ESG entrega a ALGUNAS
# embarcaciones el rumbo girado exactamente +-90 grados durante todo el
# transito. Sobre MSC LEILA, comparando el rumbo con el COG del MISMO mensaje
# y solo con el buque haciendo camino:
#
#   TALOS            1240 muestras   mediana -90,6   entre -90,9 y -90,4
#   CAPE TAINARO     1139 muestras   mediana -89,8   entre -90,0 y -89,7
#   MAERSK SHIVLING   765 muestras   mediana +89,8   entre  89,5 y  90,4
#
# Lo que distingue esto de una maniobra real es la DISPERSION. Un remolcador
# de la ACP dando atras tiene mediana ~176 grados, pero sus cuartiles van de
# -178 a +178: cambia todo el rato, porque esta maniobrando de verdad. Una
# rotacion del feed es constante: medio grado de dispersion en mas de mil
# muestras. Un buque de 369 metros no navega de costado durante todo un
# transito.
#
# Por eso el diagnostico se hace POR BUQUE y una sola vez, no muestra a
# muestra: asi tambien vale cuando el buque esta parado dentro de una esclusa,
# que es justo donde no hay COG con el que comparar.

# Cuantas muestras utiles hacen falta para pronunciarse.
GIRO_MINIMO_MUESTRAS = 10
# Banda en la que se considera un cuarto de vuelta.
GIRO_MINIMO_DEG = 85.0
GIRO_MAXIMO_DEG = 95.0
# Dispersion maxima entre cuartiles. Por encima de esto el buque esta
# maniobrando, no hay una rotacion constante.
GIRO_DISPERSION_MAXIMA_DEG = 20.0
# Velocidad por debajo de la cual el COG no significa nada.
GIRO_SOG_MINIMO_KN = 3.0


def giro_del_feed(pista):
    """
    Grados que hay que RESTAR al rumbo de esa pista, o 0,0.

    Se calcula una vez por pista y se guarda en ella. Devuelve 0,0 cuando no
    hay motivo para tocar nada, que es el caso de casi todas.
    """
    if pista is None:
        return 0.0
    guardado = getattr(pista, "_giro_feed", None)
    if guardado is not None:
        return guardado

    difs = []
    for fila in getattr(pista, "filas", ()):
        h = fila.get("Heading_deg")
        c = fila.get("COG_deg")
        s = fila.get("SOG_kn")
        if h is None or c is None:
            continue
        try:
            if float(s) < GIRO_SOG_MINIMO_KN:
                continue
            d = ((float(h) - float(c) + 180.0) % 360.0) - 180.0
        except (TypeError, ValueError):
            continue
        difs.append(d)

    giro = 0.0
    if len(difs) >= GIRO_MINIMO_MUESTRAS:
        difs.sort()
        mediana = difs[len(difs) // 2]
        dispersion = difs[3 * len(difs) // 4] - difs[len(difs) // 4]
        if (GIRO_MINIMO_DEG <= abs(mediana) <= GIRO_MAXIMO_DEG
                and dispersion < GIRO_DISPERSION_MAXIMA_DEG):
            # Se deshace el cuarto de vuelta exacto, no la mediana medida: lo
            # que el feed tiene mal es la referencia, y la diferencia entre
            # 89,8 y 90 es el propio abatimiento del buque, que es real.
            giro = 90.0 if mediana > 0 else -90.0
    try:
        pista._giro_feed = giro
    except AttributeError:
        pass
    return giro


def _de_traves(heading, cog, fila):
    """Si ese rumbo va de traves respecto al COG con el buque haciendo camino."""
    try:
        sog = float(fila.get("SOG_kn"))
    except (TypeError, ValueError):
        return False
    if sog < TRAVES_SOG_MINIMO_KN:
        return False
    dif = abs(((heading - cog + 180.0) % 360.0) - 180.0)
    return TRAVES_MINIMO_DEG <= dif <= TRAVES_MAXIMO_DEG


def correccion_montaje(ficha, origen=None):
    """
    Grados a restar al rumbo registrado por el equipo de a bordo.

    Sale del campo headingOffset de #OwnVes y describe como va montado ESE
    equipo, asi que solo afecta a lo que ESE equipo entrega: las filas de
    navegacion del buque propio.

    Vale 0 para las demas embarcaciones, cuyo rumbo llega por AIS ya referido
    a su eje, y tambien para las filas que llegan por AIS DEL PROPIO BUQUE,
    que salen de su girocompas y no del compas de doble antena de SafePilot.
    Corregirlas tambien las dejaria 90 grados atravesadas.
    """
    if not ficha:
        return 0.0
    if ficha.get("Source") != "Buque propio":
        return 0.0
    if origen is not None and origen != ORIGEN_ABORDO:
        return 0.0
    valor = normalizar(ficha.get("Heading_Offset_deg"))
    return 0.0 if valor is None else valor


class Orientacion(object):
    """Todo lo que se ha usado para orientar el casco, para poder auditarlo."""

    __slots__ = ("rumbo", "fuente", "heading_bruto", "heading_normalizado",
                 "correccion", "heading_corregido", "cog", "bearing_trayectoria",
                 "origen", "heading_descartado", "giro_feed")

    def __init__(self):
        self.rumbo = None
        self.fuente = FUENTE_NINGUNA
        self.heading_bruto = None
        self.heading_normalizado = None
        self.correccion = 0.0
        self.heading_corregido = None
        self.cog = None
        self.bearing_trayectoria = None
        self.origen = None
        # Rumbo que se recibio pero no se uso por ir de traves. Se guarda para
        # que la ficha de diagnostico pueda mostrarlo en vez de ocultarlo.
        self.heading_descartado = None
        # Cuarto de vuelta que el feed traia mal y se ha deshecho, si lo hubo.
        self.giro_feed = 0.0

    def valido(self):
        return self.rumbo is not None


def _bearing_trayectoria_referencia(pista, indice):
    """
    Rumbo de la trayectoria alrededor de un punto, si hay recorrido bastante.

    Se mira hacia atras y hacia delante hasta juntar unos metros: con menos, el
    desplazamiento es ruido del GPS y su direccion no significa nada.
    """
    if pista is None or indice is None or len(pista) < 2:
        return None
    lat_a = lon_a = lat_b = lon_b = None
    # el punto de referencia no cambia: se convierte una sola vez
    lat_c, lon_c = de_mercator(pista.mx[indice], pista.my[indice])

    i = indice
    while i > 0:
        i -= 1
        lat_a, lon_a = de_mercator(pista.mx[i], pista.my[i])
        if _distancia(lat_a, lon_a, lat_c, lon_c) >= MINIMO_BEARING_M:
            break
    else:
        lat_a = None

    j = indice
    while j < len(pista) - 1:
        j += 1
        lat_b, lon_b = de_mercator(pista.mx[j], pista.my[j])
        if _distancia(lat_b, lon_b, lat_c, lon_c) >= MINIMO_BEARING_M:
            break
    else:
        lat_b = None

    if lat_a is not None and lat_b is not None:
        return bearing(lat_a, lon_a, lat_b, lon_b)
    if lat_a is not None:
        return bearing(lat_a, lon_a, lat_c, lon_c)
    if lat_b is not None:
        return bearing(lat_c, lon_c, lat_b, lon_b)
    return None


def _bearing_trayectoria(pista,indice):
    if pista is None or indice is None or len(pista)<512:
        return _bearing_trayectoria_referencia(pista,indice)
    from .indice_bearing import IndiceBearing
    tree=getattr(pista,'_bearing_index',None)
    if tree is None:
        tree=IndiceBearing(pista)
        pista._bearing_index=tree
    a=tree.cercano_fuera(indice,0,indice,MINIMO_BEARING_M,True)
    b=tree.cercano_fuera(indice,indice+1,len(pista),MINIMO_BEARING_M)
    center=tree.points[indice]
    if a is not None and b is not None:
        return bearing(*tree.points[a],*tree.points[b])
    if a is not None:
        return bearing(*tree.points[a],*center)
    if b is not None:
        return bearing(*center,*tree.points[b])
    return None


def _distancia(lat1, lon1, lat2, lon2):
    return math.hypot((lat2 - lat1) * 111320.0,
                      (lon2 - lon1) * 111320.0 * math.cos(math.radians(lat1)))


def resolver(fila, ficha=None, pista=None, indice=None,
             corregir_montaje=True):
    """
    Decide con que rumbo se orienta el casco y deja constancia de todo.

    Es la UNICA funcion que calcula esto. La usan el mapa, la reproduccion y
    la generacion de video.
    """
    o = Orientacion()
    fila = fila or {}

    o.heading_bruto = fila.get("Heading_deg")
    o.heading_normalizado = normalizar(o.heading_bruto)
    try:
        if not 0 <= float(o.heading_bruto) <= 360:
            o.heading_normalizado = None
    except (TypeError, ValueError):
        o.heading_normalizado = None
    # De donde sale esta fila: del equipo de a bordo o del AIS. Decide si le
    # toca la correccion de montaje.
    origenes = getattr(pista, "origenes", None) if pista is not None else None
    if origenes is not None and indice is not None and 0 <= indice < len(origenes):
        o.origen = origenes[indice]
    o.correccion = (correccion_montaje(ficha, o.origen) if corregir_montaje
                    else 0.0)
    # Rotacion constante del feed, diagnosticada sobre la pista entera. Se
    # suma a la correccion de montaje porque las dos son lo mismo: grados que
    # hay que quitarle al dato recibido para obtener el rumbo del casco.
    o.giro_feed = giro_del_feed(pista)
    if o.giro_feed:
        o.correccion = (o.correccion + o.giro_feed) % 360.0
    if o.heading_normalizado is not None:
        o.heading_corregido = (o.heading_normalizado - o.correccion) % 360.0

    raw_cog = fila.get("COG_deg")
    o.cog = normalizar(raw_cog)
    try:
        if not 0 <= float(raw_cog) < 360:
            o.cog = None
    except (TypeError, ValueError):
        o.cog = None
    try:
        detenido = 0 <= float(fila.get('SOG_kn')) < .3
    except (TypeError, ValueError):
        detenido = False
    if detenido:
        o.cog = None

    # El bearing se calcula SOLO si no hay nada mejor. Recorrer la trayectoria
    # hasta juntar metros cuesta, y hacerlo para cada punto de una pista larga
    # se notaba al cargar. La eleccion del rumbo es exactamente la misma: el
    # bearing nunca gana a un heading ni a un COG validos. Cuando se quiera
    # ver el dato aunque no se use -el panel de datos lo muestra-, se pide
    # aparte con bearing_de().
    # Rumbo de travÃ©s: el casco no puede ir exactamente de costado.
    if (o.heading_corregido is not None and o.cog is not None
            and _de_traves(o.heading_corregido, o.cog, fila)):
        o.heading_descartado = o.heading_corregido
        o.heading_corregido = None

    if o.heading_corregido is not None:
        o.rumbo, o.fuente = o.heading_corregido, FUENTE_HEADING
    elif o.cog is not None:
        o.rumbo, o.fuente = o.cog, FUENTE_COG
    elif not detenido:
        o.bearing_trayectoria = _bearing_trayectoria(pista, indice)
        if o.bearing_trayectoria is not None:
            o.rumbo, o.fuente = o.bearing_trayectoria, FUENTE_BEARING
    return o


def bearing_de(pista, indice):
    """Rumbo de la trayectoria en un punto, se use o no para orientar."""
    return _bearing_trayectoria(pista, indice)


def rumbo_de(fila, ficha=None, pista=None, indice=None,
             corregir_montaje=True):
    """Atajo: (grados, fuente). Devuelve (None, '') si no hay ninguno."""
    o = resolver(fila, ficha, pista, indice, corregir_montaje)
    return o.rumbo, o.fuente
