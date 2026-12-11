# -*- coding: utf-8 -*-
"""Tiempo de fotograma durante la reproduccion, con y sin la capa."""
import os, sys, time
from datetime import timedelta
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from PySide6 import QtGui, QtWidgets
app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
from mapview import pistas as mod_pistas, render as mod_render, suavizado as mod_su
from processing import esclusas, parser

r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
esclusas.cargar()
escena = mod_pistas.Escena(ps, r.events)
print(u"%d pistas, %d puntos" % (len(ps), sum(len(p) for p in ps)))


class Vista(object):
    def __init__(self, ancho, alto):
        self.ancho, self.alto = ancho, alto
        pts = escena.puntos_para_encuadre()
        self.mx = sum(p[0] for p in pts) / len(pts)
        self.my = sum(p[1] for p in pts) / len(pts)
        self.escala = 0.02
    def proyectar(self, mx, my):
        return (self.ancho/2.0 + (mx-self.mx)*self.escala,
                self.alto/2.0 - (my-self.my)*self.escala)
    def metros_por_pixel(self):
        return 1.0/self.escala
    def redimensionar(self, a, b):
        self.ancho, self.alto = a, b


def medir(realismo, n=40):
    for p in ps:
        for campo in ("_suave", "_realista", "_camino", "_rumbos"):
            try: setattr(p, campo, None)
            except AttributeError: pass
    aj = mod_su.Ajuste()
    aj.realismo = realismo
    op = mod_render.Opciones(suavizado=aj, fichas=r.vessels, modo_buque="casco")
    vista = Vista(1400, 850)
    lienzo = QtGui.QPixmap(1400, 850)
    t_ini, t_fin = escena.t_min, escena.t_max
    dur = (t_fin - t_ini).total_seconds()
    # primer fotograma: incluye construir todo
    p0 = QtGui.QPainter(lienzo)
    t0 = time.perf_counter()
    mod_render.dibujar(p0, escena, vista, op, t_ini)
    primero = (time.perf_counter()-t0)*1000
    p0.end()
    tiempos = []
    for i in range(n):
        t = t_ini + timedelta(seconds=dur*i/n)
        pin = QtGui.QPainter(lienzo)
        t0 = time.perf_counter()
        mod_render.dibujar(pin, escena, vista, op, t)
        tiempos.append((time.perf_counter()-t0)*1000)
        pin.end()
    tiempos.sort()
    return primero, tiempos[len(tiempos)//2], tiempos[int(len(tiempos)*0.95)]

for etiqueta, flag in ((u"SIN la capa", False), (u"CON la capa", True)):
    a, b, c = medir(flag)
    print(u"%-12s  primer fotograma %7.0f ms   mediana %6.1f ms   p95 %6.1f ms"
          % (etiqueta, a, b, c))
