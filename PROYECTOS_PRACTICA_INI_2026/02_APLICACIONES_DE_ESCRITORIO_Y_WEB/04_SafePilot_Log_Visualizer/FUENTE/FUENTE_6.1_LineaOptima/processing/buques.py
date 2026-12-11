# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Registro de embarcaciones y asignación de colores.

Cuántos colores se pueden usar
------------------------------
Sobre fondo claro, y exigiendo que CUALQUIER pareja de colores se distinga
(en un mapa dos trayectorias cualesquiera pueden cruzarse), sólo **cuatro**
tonos superan el validador de paletas: azul, naranja, aguamarina y violeta.
Al añadir un quinto, alguna pareja baja del umbral incluso para visión normal.

Para poder comparar más de cuatro buques a la vez se combina el color con el
**trazo**: los cuatro primeros van en línea continua y los cuatro siguientes
repiten los mismos tonos en línea discontinua. Son ocho identidades
distinguibles sin bajar de los umbrales. A partir del noveno, el buque se
dibuja en gris y se identifica por el rótulo con su nombre.
"""

PALETA = ["#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"]   # azul, naranja, aguamarina, violeta
NOMBRES_COLOR = ["azul", "naranja", "aguamarina", "violeta"]
TRAZOS = [(), (7, 5)]                                    # continuo, discontinuo
COLOR_OTROS = "#898781"
MAX_DESTACADOS = len(PALETA) * len(TRAZOS)               # 8


def estilo(indice):
    """
    Devuelve (color, trazo, descripción) para el puesto 'indice' (desde 0).
    Más allá del octavo, gris y sin trazo especial.
    """
    if indice is None or indice < 0 or indice >= MAX_DESTACADOS:
        return (COLOR_OTROS, (), "gris")
    color = PALETA[indice % len(PALETA)]
    trazo = TRAZOS[indice // len(PALETA)]
    nombre = NOMBRES_COLOR[indice % len(PALETA)]
    return (color, trazo, nombre if not trazo else "%s discontinuo" % nombre)


def etiqueta(registro):
    """Texto con el que se muestra una embarcación en toda la aplicación."""
    nombre = (registro.get("Vessel_Name") or "").strip()
    mmsi = registro.get("MMSI")
    if nombre and mmsi:
        return "%s (%s)" % (nombre, mmsi)
    if nombre:
        return nombre
    if mmsi:
        return "MMSI %s" % mmsi
    return "(sin identificar)"


def clave(mmsi):
    """La identidad de una embarcación es su MMSI, siempre como texto."""
    return None if mmsi in (None, "") else str(mmsi)


def ordenar(registros):
    """
    Orden estable para la lista y para el reparto de colores:
    primero los buques propios, después el resto por número de posiciones
    (de más a menos) y, a igualdad, por MMSI. Que sea estable importa: el
    color sigue a la embarcación, no al puesto que ocupe en un filtro.
    """
    def orden(registro):
        propio = 0 if registro.get("Source") == "Buque propio" else 1
        return (propio, -(registro.get("Positions") or 0),
                str(registro.get("MMSI") or ""))
    return sorted(registros, key=orden)


def asignar_colores(registros):
    """
    Reparte los puestos de color entre todas las embarcaciones conocidas.
    Devuelve {clave: indice} y deja 'Color_Index' escrito en cada registro.
    """
    indices = {}
    for puesto, registro in enumerate(ordenar(registros)):
        k = clave(registro.get("MMSI"))
        if k is None:
            continue
        indices[k] = puesto
        registro["Color_Index"] = puesto
        registro["Color"] = estilo(puesto)[0]
    return indices
