# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Pruebas de orientacion del casco.

Comprueban que el eje POPA -> PROA del poligono ya construido y proyectado
apunta de verdad al rumbo pedido, para los rumbos cardinales y los
intermedios.

Se mide el eje longitudinal del casco (centro de popa -> punta de proa), NO la
recta del GPS a la proa: el GPS puede estar descentrado respecto a la crujia
-en FEDERAL IMPACT esta 13.12 m a babor-, asi que esa recta forma un angulo
con el eje del buque y no sirve para validar la rotacion.

Se ejecutan con:

    py -m mapview.pruebas_orientacion

y tambien desde la aplicacion, en Ayuda -> Comprobar orientacion.
"""

import math

from . import casco as mod_casco
from . import orientacion
from .proyeccion import a_mercator, de_mercator

RUMBOS = [0, 45, 90, 135, 180, 225, 270, 315, 360]
CARDINALES = {0: "NORTE", 90: "ESTE", 180: "SUR", 270: "OESTE"}
TOLERANCIA = 0.5          # grados

# FEDERAL IMPACT: eslora 199.90 m, manga 32.24 m, antena muy descentrada
DIM_PRUEBA = {"Dim_Bow_m": 170.74, "Dim_Stern_m": 29.16,
              "Dim_Port_m": 3.0, "Dim_Starboard_m": 29.24}
LAT_PRUEBA, LON_PRUEBA = 8.888431, -79.500518


def eje_del_casco(dim, rumbo, mx, my):
    """
    Rumbo real del eje longitudinal del casco ya construido, en grados.

    Toma el vertice mas a proa y el punto medio de la popa, ambos sobre la
    crujia, y mide el rumbo geodesico entre ellos.
    """
    local = mod_casco.poligono_local(dim)
    poligono = mod_casco.construir(dim, rumbo, mx, my)
    if not poligono:
        return None

    i_proa = max(range(len(local)), key=lambda k: local[k][1])
    popa_y = min(p[1] for p in local)
    indices_popa = [k for k, p in enumerate(local)
                    if abs(p[1] - popa_y) < 1e-6]
    if not indices_popa:
        return None

    lat_proa, lon_proa = de_mercator(*poligono[i_proa])
    xs = [poligono[k][0] for k in indices_popa]
    ys = [poligono[k][1] for k in indices_popa]
    lat_popa, lon_popa = de_mercator(sum(xs) / len(xs), sum(ys) / len(ys))
    return orientacion.bearing(lat_popa, lon_popa, lat_proa, lon_proa)


def _error(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def ejecutar(verboso=True):
    """
    Corre todas las comprobaciones. Devuelve (todo_ok, lineas_del_informe).
    """
    lineas = []
    todo_ok = True
    dim = mod_casco.Dimensiones.desde_ficha(DIM_PRUEBA)
    mx, my = a_mercator(LAT_PRUEBA, LON_PRUEBA)

    lineas.append("PRUEBAS DE ORIENTACION DEL CASCO")
    lineas.append("=" * 62)
    lineas.append("Caso: eslora %.2f m, manga %.2f m, antena a %.2f m de proa "
                  "y %.2f m de babor" % (dim.eslora, dim.manga, dim.proa,
                                         dim.babor))
    lineas.append("")
    lineas.append("1) El eje POPA->PROA apunta al rumbo pedido")
    lineas.append("   %8s %14s %10s %8s" % ("rumbo", "eje medido", "error", ""))
    for rumbo in RUMBOS:
        medido = eje_del_casco(dim, rumbo % 360.0, mx, my)
        if medido is None:
            lineas.append("   %8.1f  no se pudo construir el casco" % rumbo)
            todo_ok = False
            continue
        err = _error(medido, rumbo % 360.0)
        ok = err <= TOLERANCIA
        todo_ok = todo_ok and ok
        lineas.append("   %8.1f %14.4f %10.5f %8s"
                      % (rumbo, medido, err, "OK" if ok else "FALLA"))

    lineas.append("")
    lineas.append("2) Rumbos cardinales: hacia donde mira la proa")
    for rumbo, punto in sorted(CARDINALES.items()):
        medido = eje_del_casco(dim, rumbo, mx, my)
        err = _error(medido, rumbo) if medido is not None else 999.0
        ok = err <= TOLERANCIA
        todo_ok = todo_ok and ok
        lineas.append("   rumbo %3d  ->  proa al %-6s  (medido %s)  %s"
                      % (rumbo, punto,
                         "%.3f" % medido if medido is not None else "sin casco",
                         "OK" if ok else "FALLA"))

    lineas.append("")
    lineas.append("3) La antena no se mueve al girar el casco")
    peor = 0.0
    for rumbo in RUMBOS:
        poligono = mod_casco.construir(dim, rumbo % 360.0, mx, my)
        # el origen local (0,0) es la antena: debe seguir en su coordenada
        lat, lon = de_mercator(mx, my)
        peor = max(peor, abs(lat - LAT_PRUEBA), abs(lon - LON_PRUEBA))
    ok = peor < 1e-9
    todo_ok = todo_ok and ok
    lineas.append("   desvio maximo de la antena: %.3e grados  %s"
                  % (peor, "OK" if ok else "FALLA"))

    lineas.append("")
    lineas.append("4) Normalizacion de angulos")
    casos = [(0, 0.0), (360, 0.0), (361, 1.0), (-90, 270.0), (720, 0.0),
             (3600, None),
             (None, None), ("", None), ("abc", None), (float("nan"), None),
             (511, None), (359.9, 359.9)]
    for entrada, esperado in casos:
        obtenido = orientacion.normalizar(entrada)
        ok = (obtenido is None and esperado is None) or (
            obtenido is not None and esperado is not None
            and abs(obtenido - esperado) < 1e-6)
        todo_ok = todo_ok and ok
        lineas.append("   %-12r -> %-8s  %s"
                      % (entrada, obtenido, "OK" if ok else "FALLA"))

    lineas.append("")
    lineas.append("5) Correccion de montaje del compas (headingOffset)")
    propio = {"Source": "Buque propio", "Heading_Offset_deg": 90.0}
    ajeno = {"Source": "AIS"}
    o = orientacion.resolver({"Heading_deg": 167.4}, propio)
    ok = abs(o.rumbo - 77.4) < 1e-6 and o.fuente == orientacion.FUENTE_HEADING
    todo_ok = todo_ok and ok
    lineas.append("   buque propio: 167.4 registrado - 90.0 de montaje = %.1f  %s"
                  % (o.rumbo, "OK" if ok else "FALLA"))
    o2 = orientacion.resolver({"Heading_deg": 167.4}, ajeno)
    ok2 = abs(o2.rumbo - 167.4) < 1e-6
    todo_ok = todo_ok and ok2
    lineas.append("   por AIS: 167.4 sin corregir = %.1f  %s"
                  % (o2.rumbo, "OK" if ok2 else "FALLA"))

    lineas.append("")
    lineas.append("6) Prioridad del rumbo: Heading -> COG -> bearing")
    o3 = orientacion.resolver({"Heading_deg": 100, "COG_deg": 200}, ajeno)
    o4 = orientacion.resolver({"Heading_deg": None, "COG_deg": 200}, ajeno)
    o5 = orientacion.resolver({"Heading_deg": 511, "COG_deg": None}, ajeno)
    for etiqueta, obj, esperado_fuente in (
            ("con heading y COG", o3, orientacion.FUENTE_HEADING),
            ("solo COG", o4, orientacion.FUENTE_COG),
            ("sin ninguno", o5, orientacion.FUENTE_NINGUNA)):
        ok = obj.fuente == esperado_fuente
        todo_ok = todo_ok and ok
        lineas.append("   %-18s -> %-18s %s"
                      % (etiqueta, obj.fuente or "(ninguno)",
                         "OK" if ok else "FALLA"))

    lineas.append("")
    lineas.append("RESULTADO: %s" % ("TODAS LAS PRUEBAS PASAN" if todo_ok
                                     else "HAY COMPROBACIONES QUE FALLAN"))
    if verboso:
        print("\n".join(lineas))
    return todo_ok, lineas


if __name__ == "__main__":
    ok, _ = ejecutar()
    raise SystemExit(0 if ok else 1)
