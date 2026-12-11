# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Proyeccion Web Mercator (EPSG:3857) y encuadre de la vista.

Es la misma proyeccion que usan las teselas del mapa de fondo, asi que la
imagen calza con las trayectorias sin deformarlas. La barra de escala corrige
la latitud: en Mercator un metro de pantalla no vale lo mismo en el ecuador
que en Panama.

Este modulo no sabe nada de Qt a proposito: lo usan por igual el widget del
mapa y el generador de video.
"""

import math

R_TIERRA = 6378137.0
CIRCUNFERENCIA = 2 * math.pi * R_TIERRA
EXTENSION_MINIMA_M = 25.0


def a_mercator(lat, lon):
    lat = max(-85.05, min(85.05, lat))
    return (R_TIERRA * math.radians(lon),
            R_TIERRA * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def de_mercator(mx, my):
    return (math.degrees(2 * math.atan(math.exp(my / R_TIERRA)) - math.pi / 2),
            math.degrees(mx / R_TIERRA))


class Vista(object):
    """
    Que trozo del mundo se ve y a que tamano.

    centro    : (mx, my) en metros de Mercator
    escala    : pixeles por metro de Mercator
    ancho/alto: tamano del lienzo en pixeles
    """

    def __init__(self, ancho=800, alto=600):
        self.mx = 0.0
        self.my = 0.0
        self.escala = 1.0
        self.ancho = max(1, ancho)
        self.alto = max(1, alto)

    def copia(self):
        otra = Vista(self.ancho, self.alto)
        otra.mx, otra.my, otra.escala = self.mx, self.my, self.escala
        return otra

    def redimensionar(self, ancho, alto):
        self.ancho = max(1, int(ancho))
        self.alto = max(1, int(alto))

    # -- conversiones ----------------------------------------------------

    def proyectar(self, mx, my):
        return (self.ancho / 2.0 + (mx - self.mx) * self.escala,
                self.alto / 2.0 - (my - self.my) * self.escala)

    def desproyectar(self, x, y):
        return (self.mx + (x - self.ancho / 2.0) / self.escala,
                self.my + (self.alto / 2.0 - y) / self.escala)

    def latlon_en(self, x, y):
        return de_mercator(*self.desproyectar(x, y))

    def metros_por_pixel(self):
        """Metros reales de terreno por pixel, corregidos por la latitud."""
        lat, _ = de_mercator(self.mx, self.my)
        return math.cos(math.radians(lat)) / self.escala

    # -- encuadre --------------------------------------------------------

    def ajustar_a(self, puntos, margen=90):
        """Encuadra una lista de (mx, my). Devuelve False si no hay nada."""
        if not puntos:
            return False
        xs = [p[0] for p in puntos]
        ys = [p[1] for p in puntos]
        self.mx = (min(xs) + max(xs)) / 2.0
        self.my = (min(ys) + max(ys)) / 2.0

        lat, _ = de_mercator(self.mx, self.my)
        factor = math.cos(math.radians(lat)) or 1.0
        minimo = EXTENSION_MINIMA_M / factor
        ancho_m = max(max(xs) - min(xs), minimo)
        alto_m = max(max(ys) - min(ys), minimo)

        self.escala = min(max(self.ancho - margen, 50) / ancho_m,
                          max(self.alto - margen, 50) / alto_m)
        return True

    def acercar(self, factor, x=None, y=None):
        """Acerca dejando quieto el punto geografico bajo (x, y)."""
        if x is None:
            x, y = self.ancho / 2.0, self.alto / 2.0
        antes = self.desproyectar(x, y)
        self.escala = max(1e-9, self.escala * factor)
        despues = self.desproyectar(x, y)
        self.mx += antes[0] - despues[0]
        self.my += antes[1] - despues[1]

    def desplazar_pixeles(self, dx, dy):
        self.mx -= dx / self.escala
        self.my += dy / self.escala

    def centrar_en(self, mx, my):
        self.mx, self.my = mx, my

    def recuadro_mercator(self):
        """(izq, abajo, der, arriba) del area visible, en metros Mercator."""
        mitad_x = self.ancho / 2.0 / self.escala
        mitad_y = self.alto / 2.0 / self.escala
        return (self.mx - mitad_x, self.my - mitad_y,
                self.mx + mitad_x, self.my + mitad_y)


def escala_bonita(metros_por_pixel, pixeles_objetivo=140.0):
    """Devuelve (metros, pixeles, etiqueta) para la barra de escala."""
    bonitos = (1, 2, 5, 10, 20, 50, 100, 200, 500,
               1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000)
    objetivo = pixeles_objetivo * metros_por_pixel
    metros = bonitos[-1]
    for m in bonitos:
        if m >= objetivo:
            metros = m
            break
    etiqueta = ("%d m" % metros) if metros < 1000 else ("%g km" % (metros / 1000.0))
    return metros, metros / metros_por_pixel, etiqueta
