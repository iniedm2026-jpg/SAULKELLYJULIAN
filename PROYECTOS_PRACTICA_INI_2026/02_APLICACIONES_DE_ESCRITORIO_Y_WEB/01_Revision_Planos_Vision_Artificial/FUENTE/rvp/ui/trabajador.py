"""Ejecución del análisis en segundo plano para no bloquear la interfaz."""
import traceback
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from .. import motor
from ..datos import BaseDatos
from ..rutas import carpeta_datos


class TrabajoAnalisis(QThread):
    progreso = Signal(str, int)
    archivo_listo = Signal(int, str)
    archivo_error = Signal(str, str)
    juego_listo = Signal(int)

    def __init__(self, config, archivos, opciones, reanalizar_id=None, juego=False, reanalizar_juego=False):
        super().__init__()
        self.config = config
        self.archivos = list(archivos)
        self.opciones = dict(opciones)
        self.reanalizar_id = reanalizar_id
        self.juego = juego
        self.reanalizar_juego = reanalizar_juego
        self._cancelado = False
        self.resultados = []

    def cancelar(self):
        self._cancelado = True

    def run(self):
        db = BaseDatos(carpeta_datos(self.config))
        if self.reanalizar_juego:
            self._juego(db)
            db.con.close()
            return
        total = len(self.archivos)
        for i, ruta in enumerate(self.archivos):
            if self._cancelado:
                break
            nombre = Path(ruta).name

            def avisar(texto, avance=None, i=i, nombre=nombre):
                base = int(95 * i / total)
                parcial = int(95 * (avance or 0) / 100 / total)
                self.progreso.emit(f"[{i + 1}/{total}] {nombre}: {texto}", min(95, base + parcial))

            try:
                aid = motor.ejecutar(db, self.config, ruta, self.opciones, avisar, lambda: self._cancelado,
                                     analisis_id=self.reanalizar_id)
                self.resultados.append(aid)
                self.archivo_listo.emit(aid, nombre)
            except motor.Cancelado:
                break
            except Exception as exc:
                detalle = "".join(traceback.format_exception_only(type(exc), exc)).strip()
                self.archivo_error.emit(nombre, detalle)
        if self.juego and not self._cancelado and len(self.resultados) >= 2:
            self._juego(db)
        self.progreso.emit("Análisis cancelado." if self._cancelado else "Análisis finalizado.", 100)
        db.con.close()

    def _juego(self, db):
        try:
            self.progreso.emit("Cruzando los planos del juego (lista de planos, materiales, referencias)", 96)
            jid = motor.ejecutar_juego(db, self.config, self.opciones.get("lote", ""), self.opciones,
                                       lambda t, a=None: self.progreso.emit(t, 96), analisis_id=self.reanalizar_id
                                       if self.reanalizar_juego else None)
            self.juego_listo.emit(jid)
        except Exception as exc:
            self.archivo_error.emit("Análisis del juego", "".join(traceback.format_exception_only(type(exc), exc)).strip())
