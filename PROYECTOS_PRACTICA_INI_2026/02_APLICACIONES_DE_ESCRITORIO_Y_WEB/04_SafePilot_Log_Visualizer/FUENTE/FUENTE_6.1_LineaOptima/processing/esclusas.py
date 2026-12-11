# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).
"""
Geometría de las cámaras de las esclusas, extraída de la cartografía incluida.

De dónde sale
-------------
De `Fuentes_del_mapa/datos_render.geojson.gz`, que acompaña al paquete y es la
misma fuente con la que se generaron las teselas. Se toman únicamente los
elementos etiquetados `lock=yes` con su `lock_name`, que son las cámaras
propiamente dichas; no se usa ninguna otra línea cercana. Ajustar el buque a
una orilla o a una vía de servicio porque pase cerca sería inventar precisión.

Qué se deduce de cada cámara
----------------------------
Su EJE y su ANCHO, por la dirección principal del polígono:

  · el eje es la recta que pasa por el centro del polígono en la dirección en
    que más se extiende, que en una cámara rectangular es su eje longitudinal;
  · el ancho es la extensión perpendicular a ese eje.

Ambos se calculan en metros de terreno, deshaciendo el estiramiento de Web
Mercator con el coseno de la latitud. No se redondea a valores "de catálogo":
si el polígono mide 32,8 m, el ancho es 32,8 m.

Para qué sirve
--------------
Para saber si una posición está dentro de una cámara y a qué distancia de su
eje. No coloca ningún buque: esa decisión es de quien dibuja.
"""

import gzip
import json
import math
import os

R_TIERRA = 6378137.0


def _metros_por_grado(lat):
    """Metros de terreno por grado de latitud y de longitud a esa latitud."""
    por_lat = math.pi * R_TIERRA / 180.0
    return por_lat, por_lat * math.cos(math.radians(lat))


class Camara(object):
    """Una cámara de esclusa: su eje, su ancho y su extensión."""

    __slots__ = ("nombre", "lat", "lon", "ux", "uy", "largo_m", "ancho_m",
                 "rumbo_deg")

    def __init__(self, nombre, lat, lon, ux, uy, largo_m, ancho_m):
        self.nombre = nombre
        self.lat = lat                 # centro
        self.lon = lon
        self.ux = ux                   # dirección del eje, en metros locales
        self.uy = uy
        self.largo_m = largo_m
        self.ancho_m = ancho_m
        # Rumbo náutico del eje: 0 = norte, horario.
        self.rumbo_deg = (math.degrees(math.atan2(ux, uy)) + 360.0) % 360.0

    def coordenadas_locales(self, lat, lon):
        """
        (a lo largo, de través) en metros respecto al centro de la cámara.

        «De través» es positivo hacia estribor del sentido del eje.
        """
        m_lat, m_lon = _metros_por_grado(self.lat)
        dx = (lon - self.lon) * m_lon
        dy = (lat - self.lat) * m_lat
        largo = dx * self.ux + dy * self.uy
        trav = dx * (-self.uy) + dy * self.ux
        return largo, trav

    def contiene(self, lat, lon, margen_m=0.0):
        largo, trav = self.coordenadas_locales(lat, lon)
        return (abs(largo) <= self.largo_m / 2.0 + margen_m
                and abs(trav) <= self.ancho_m / 2.0 + margen_m)

    def __repr__(self):
        return ("<Camara %s %.1f x %.1f m rumbo %.1f>"
                % (self.nombre, self.largo_m, self.ancho_m, self.rumbo_deg))


def _puntos_de(geometria):
    """Todos los vértices de una geometría GeoJSON, como (lon, lat)."""
    t = geometria.get("type")
    c = geometria.get("coordinates")
    if t == "Polygon":
        return [tuple(p) for anillo in c for p in anillo]
    if t == "LineString":
        return [tuple(p) for p in c]
    if t == "MultiPolygon":
        return [tuple(p) for poli in c for anillo in poli for p in anillo]
    if t == "MultiLineString":
        return [tuple(p) for linea in c for p in linea]
    if t == "Point":
        return [tuple(c)]
    return []


# Ancho útil de una cámara, en metros. La cartografía trae el EJE de cada
# cámara, no su contorno, así que el ancho no se puede medir de ella. Este es
# el valor publicado de las esclusas Panamax; las cámaras nuevas (Agua Clara,
# Cocolí) miden 55 m. Se deja configurable a propósito: la cartografía no
# permite deducirlo y no se va a inventar precisión.
ANCHO_CAMARA_M = 33.53
ANCHO_CAMARA_NUEVA_M = 55.0


def _camara_de(nombre, puntos, ancho_m=None):
    """
    Eje y ancho de una cámara a partir de sus vértices.

    La cartografía incluida da las cámaras como LÍNEAS: el eje longitudinal de
    cada una, de unos 335 m. De ahí salen la posición y la dirección, que es
    lo que hace falta para saber si un buque está dentro y a qué distancia del
    centro. El ancho no está en los datos y se recibe aparte.
    """
    if len(puntos) < 2:
        return None
    lat0 = sum(p[1] for p in puntos) / len(puntos)
    lon0 = sum(p[0] for p in puntos) / len(puntos)
    m_lat, m_lon = _metros_por_grado(lat0)
    xs = [(p[0] - lon0) * m_lon for p in puntos]
    ys = [(p[1] - lat0) * m_lat for p in puntos]

    # Dirección principal: autovector mayor de la covarianza. Es estable
    # aunque la cámara esté orientada en cualquier ángulo.
    sxx = sum(x * x for x in xs)
    syy = sum(y * y for y in ys)
    sxy = sum(x * y for x, y in zip(xs, ys))
    theta = 0.5 * math.atan2(2.0 * sxy, sxx - syy)
    ux, uy = math.cos(theta), math.sin(theta)

    largos = [x * ux + y * uy for x, y in zip(xs, ys)]
    travs = [x * (-uy) + y * ux for x, y in zip(xs, ys)]
    largo = max(largos) - min(largos)
    medido = max(travs) - min(travs)
    if largo < medido:                # el eje debe ser el lado mayor
        ux, uy = -uy, ux
        largos, travs = travs, largos
        largo, medido = medido, largo
    # Si el elemento es una línea -que es como viene la cartografía-, su
    # anchura medida es prácticamente cero y no significa nada: manda el ancho
    # declarado. Si alguna vez llega un contorno cerrado, se respeta el suyo.
    ancho = ancho_m if ancho_m else (medido if medido > 5.0 else ANCHO_CAMARA_M)

    # El centro geométrico del recuadro, no el de los vértices: un polígono
    # con más vértices en un extremo desplazaría la media.
    cl = (max(largos) + min(largos)) / 2.0
    ct = (max(travs) + min(travs)) / 2.0
    cx = cl * ux + ct * (-uy)
    cy = cl * uy + ct * ux
    return Camara(nombre, lat0 + cy / m_lat, lon0 + cx / m_lon,
                  ux, uy, largo, ancho)


_CAMARAS = []
_CARGADO = [False]


def _rutas_posibles():
    """Dónde puede estar la cartografía, relativo a la aplicación."""
    rutas = []
    try:
        from app import recursos
        rutas.append(recursos.ruta("assets", "maps", "datos_render.geojson.gz"))
        rutas.append(recursos.ruta("Fuentes_del_mapa", "datos_render.geojson.gz"))
    except Exception:                                          # noqa: BLE001
        pass
    import sys
    base = os.path.dirname(os.path.abspath(
        sys.executable if getattr(sys, "frozen", False) else __file__))
    for subida in (base, os.path.dirname(base), os.path.dirname(
            os.path.dirname(base))):
        rutas.append(os.path.join(subida, "Fuentes_del_mapa",
                                  "datos_render.geojson.gz"))
        rutas.append(os.path.join(subida, "assets", "maps",
                                  "datos_render.geojson.gz"))
    return rutas


def _cargar_precalculadas():
    """
    Lee los ejes ya extraidos de assets/maps/esclusas.json.

    Es la via normal en la aplicacion empaquetada: la cartografia de origen
    pesa 11 MB y de ella solo hacen falta nueve ejes.
    """
    rutas = []
    try:
        from app import recursos
        rutas.append(recursos.ruta("assets", "maps", "esclusas.json"))
    except Exception:                                          # noqa: BLE001
        pass
    rutas.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "..", "assets", "maps", "esclusas.json"))
    for r in rutas:
        if not r or not os.path.isfile(r):
            continue
        try:
            with open(r, "r", encoding="utf-8") as fh:
                datos = json.load(fh)
        except Exception:                                      # noqa: BLE001
            continue
        salida = []
        for c in datos.get("camaras", []):
            salida.append(Camara(c["nombre"], c["lat"], c["lon"],
                                 c["ux"], c["uy"], c["largo_m"], c["ancho_m"]))
        if salida:
            return salida
    return []


def cargar(ruta=None):
    """
    Lee las cámaras de la cartografía. Devuelve la lista, posiblemente vacía.

    Si no se encuentra el archivo no es un error: la aplicación sigue sin
    conocer la geometría de las esclusas, que es como funcionaba antes.
    """
    if _CARGADO[0] and ruta is None:
        return _CAMARAS
    if ruta is None:
        # Primero los ejes ya extraidos; la cartografia completa solo se lee
        # si aquellos no estan.
        previas = _cargar_precalculadas()
        if previas:
            _CAMARAS.extend(previas)
            _CARGADO[0] = True
            return _CAMARAS
    candidatas = [ruta] if ruta else _rutas_posibles()
    for r in candidatas:
        if not r or not os.path.isfile(r):
            continue
        try:
            abrir = gzip.open if r.endswith(".gz") else open
            with abrir(r, "rt", encoding="utf-8") as fh:
                datos = json.load(fh)
        except Exception:                                      # noqa: BLE001
            continue
        for f in datos.get("features", []):
            etiquetas = (f.get("properties") or {}).get("osm_tags") or {}
            if str(etiquetas.get("lock", "")).lower() != "yes":
                continue
            nombre = (etiquetas.get("lock_name")
                      or etiquetas.get("name") or u"cámara")
            c = _camara_de(nombre, _puntos_de(f.get("geometry") or {}))
            # Se exige un largo de cámara de verdad: así se descartan los
            # tramos de dos vértices que sólo marcan una compuerta.
            if c is not None and c.largo_m > 150.0:
                _CAMARAS.append(c)
        break
    _CARGADO[0] = True
    return _CAMARAS


def camara_en(lat, lon, margen_m=5.0):
    """La cámara que contiene esa posición, o None."""
    for c in cargar():
        if c.contiene(lat, lon, margen_m):
            return c
    return None


# ---------------------------------------------------------------------------
# Estabilización dentro de una cámara
# ---------------------------------------------------------------------------
#
# Qué resuelve: dentro de una cámara el casco aparecía desplazado de través y
# montado sobre el muro. Las causas medidas sobre los registros reales son dos,
# y ninguna es ruido del GPS:
#
#   · El punto de referencia de la antena llega mal declarado. MUHUT SILVER
#     declara babor 32,00 y estribor 0,00 sobre una manga de 32 m, y JAG
#     AANCHAL declara CUATRO valores distintos de desplazamiento transversal en
#     el mismo archivo (+4,00, -3,96, +15,24 y -15,24).
#   · Con el buque casi parado y sin rumbo válido, el casco se orientaba por el
#     rumbo de la trayectoria, que a esa velocidad es ruido.
#
# Qué se hace: dentro de una cámara VERIFICADA se limita lo que el dibujo puede
# apartarse del eje, al hueco que de verdad queda entre la cámara y la manga
# del buque. No se mueve el buque a ninguna parte: se le impide ocupar un sitio
# donde geométricamente no cabe.
#
# Qué NO se hace: no se fija un rumbo para todo el Canal, no se pega el buque
# al centro del carril, no se toca la posición registrada y no se aplica nada
# fuera de una cámara reconocida.

# Cuánto se tolera por encima del hueco geométrico, en metros. Da cuenta de la
# precisión de la cartografía y del propio GPS: pegar el casco al milímetro del
# muro sería fingir una precisión que no se tiene.
HOLGURA_M = 1.5


class Ajuste(object):
    """Resultado de estabilizar una posición dentro de una cámara."""

    __slots__ = ("lat", "lon", "rumbo", "camara", "traves_original_m",
                 "traves_aplicado_m", "activo")

    def __init__(self, lat, lon, rumbo, camara=None, original=0.0,
                 aplicado=0.0, activo=False):
        self.lat = lat
        self.lon = lon
        self.rumbo = rumbo
        self.camara = camara
        self.traves_original_m = original
        self.traves_aplicado_m = aplicado
        self.activo = activo

    def descripcion(self):
        if not self.activo:
            return u"sin ajuste de esclusa"
        return (u"%s: de través %.2f m → %.2f m (hueco %.2f m)"
                % (self.camara.nombre, self.traves_original_m,
                   self.traves_aplicado_m, self.camara.ancho_m / 2.0))


def estabilizar(lat, lon, rumbo, manga_m, margen_m=5.0):
    """
    Limita el desvío de través cuando la posición está dentro de una cámara.

    `manga_m` es la manga del buque; con ella se calcula el hueco real que
    queda a cada banda. Si el buque no cabe en la cámara -porque es de los que
    usan las esclusas nuevas- no se ajusta nada: significaría que la cámara
    reconocida no es la suya.

    Devuelve siempre un `Ajuste`; con `activo` a falso cuando no se tocó nada.
    """
    c = camara_en(lat, lon, margen_m)
    if c is None:
        return Ajuste(lat, lon, rumbo)
    hueco = (c.ancho_m - (manga_m or 0.0)) / 2.0
    if hueco <= 0.0:
        # El buque no cabe: esta no es su cámara. No se inventa nada.
        return Ajuste(lat, lon, rumbo, c)
    tope = hueco + HOLGURA_M

    largo, trav = c.coordenadas_locales(lat, lon)
    if abs(trav) <= tope:
        return Ajuste(lat, lon, rumbo, c, trav, trav)

    nuevo = tope if trav > 0 else -tope
    m_lat, m_lon = _metros_por_grado(c.lat)
    dx = largo * c.ux + nuevo * (-c.uy)
    dy = largo * c.uy + nuevo * c.ux
    return Ajuste(c.lat + dy / m_lat, c.lon + dx / m_lon, rumbo, c,
                  trav, nuevo, True)
