# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Procesamiento de los logs en un hilo aparte.

La ventana nunca se queda en "No responde": el parser corre en un QThread y va
informando de que archivo analiza y cuanto lleva. Se puede cancelar entre
archivos y tambien a mitad de uno, porque el progreso se consulta desde dentro
de la lectura.
"""

import os
import traceback

from PySide6 import QtCore

from processing import ParseOptions, parse_log_file
from processing.cache import parse_cached
from processing.preparacion import preparar
from .. import registro


class _Cancelado(Exception):
    """Senal interna para abandonar la lectura de forma ordenada."""


class WorkerProceso(QtCore.QThread):

    progreso = QtCore.Signal(int, str)          # porcentaje 0-100, descripcion
    archivo_iniciado = QtCore.Signal(str, int, int)   # nombre, i, total
    terminado = QtCore.Signal(list)             # [ParseResult]
    fallo = QtCore.Signal(str)
    cancelado = QtCore.Signal()
    aviso = QtCore.Signal(str)

    def __init__(self, rutas, opciones: ParseOptions, padre=None):
        super().__init__(padre)
        self.rutas = list(rutas)
        self.opciones = opciones
        self._cancelar = False
        self.preparado = None
        self._log = registro.obtener("SafePilot.proceso")

    def cancelar(self):
        self._cancelar = True

    def run(self):
        resultados = []
        total = len(self.rutas)
        try:
            for i, ruta in enumerate(self.rutas):
                if self._cancelar:
                    raise _Cancelado()
                nombre = os.path.basename(ruta)
                self.archivo_iniciado.emit(nombre, i + 1, total)
                self._log.info("Procesando %s", ruta)

                def avance(leidos, totales, mensaje, _i=i, _n=nombre):
                    if self._cancelar:
                        raise _Cancelado()
                    parte = (leidos / totales) if totales else 1.0
                    porcentaje = int((_i + parte) / total * 100)
                    self.progreso.emit(min(99, porcentaje),
                                       "Analizando %s" % _n)

                try:
                    resultado = parse_cached(ruta, self.opciones, avance)
                except _Cancelado:
                    raise
                except Exception as err:
                    # un archivo dañado no debe tumbar todo el lote
                    self._log.exception("Error al procesar %s", ruta)
                    self.aviso.emit(
                        "No se pudo procesar «%s»: %s" % (nombre, err))
                    continue

                resultados.append(resultado)
                for texto in resultado.warnings:
                    self.aviso.emit(texto)
                self._log.info("%s -> %d nav, %d AIS, %d eventos, %d buques",
                               nombre, len(resultado.navigation),
                               len(resultado.ais), len(resultado.events),
                               len(resultado.vessels))

            if self._cancelar:
                raise _Cancelado()

            def comprobar_cancelacion():
                if self._cancelar:
                    raise _Cancelado()

            self.progreso.emit(99, "Preparando tablas y trayectorias...")
            self.preparado = preparar(resultados, comprobar_cancelacion)
            self.progreso.emit(100, "Listo")
            self.terminado.emit(resultados)

        except _Cancelado:
            self._log.info("Procesamiento cancelado por el usuario")
            self.cancelado.emit()
        except Exception:
            detalle = traceback.format_exc()
            self._log.critical("Fallo del procesamiento:\n%s", detalle)
            self.fallo.emit(detalle)
