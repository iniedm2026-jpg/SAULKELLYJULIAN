# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Dialogo «Generar video del tránsito».

Reune las opciones, lanza el generador en un hilo, muestra progreso real
(fotograma actual y tiempo restante estimado) y, al terminar, permite
reproducir el video, guardarlo donde el usuario quiera o abrir su ubicacion.

El archivo se escribe primero en la carpeta de trabajo y el boton Guardar lo
copia a donde el usuario decida con el dialogo estandar de Windows.
"""

import os
import shutil
import subprocess
import sys
from datetime import datetime

from PySide6 import QtCore, QtGui, QtWidgets

from .. import recursos, registro, theme
from ..widgets.comunes import icono
from video import ffmpeg
from video.generador import (Ajustes, GeneradorVideo, ESTELAS, FPS,
                             RESOLUCIONES, VELOCIDADES, nombre_por_defecto)


class DialogoVideo(QtWidgets.QDialog):

    def __init__(self, escena, contexto, padre=None):
        """
        escena   : mapview.pistas.Escena ya filtrada
        contexto : dict con claves 'destacada', 'fondo', 'atenuar',
                   'tamano_mapa', 'rango_filtrado'
        """
        super().__init__(padre)
        self.escena = escena
        self.contexto = contexto or {}
        self.generador = None
        self.ruta_generada = ""
        self._log = registro.obtener("SafePilot.video")

        self.setWindowTitle("Generar video del tránsito")
        self.setMinimumWidth(620)
        self.setModal(True)

        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(16, 14, 16, 14)
        raiz.setSpacing(12)

        titulo = QtWidgets.QLabel("Generar video del tránsito")
        titulo.setStyleSheet("color: %s; font-size: 15px; font-weight: 700;"
                             % theme.AZUL_PROFUNDO)
        raiz.addWidget(titulo)

        self.pila = QtWidgets.QStackedWidget()
        self.pila.addWidget(self._pagina_opciones())
        self.pila.addWidget(self._pagina_progreso())
        self.pila.addWidget(self._pagina_final())
        raiz.addWidget(self.pila)

        self._comprobar_ffmpeg()
        self._actualizar_estimacion()

    # ------------------------------------------------------------------
    # Pagina 1: opciones
    # ------------------------------------------------------------------

    def _pagina_opciones(self):
        pagina = QtWidgets.QWidget()
        raiz = QtWidgets.QVBoxLayout(pagina)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(10)

        columnas = QtWidgets.QHBoxLayout()
        columnas.setSpacing(14)

        # --- rango ---
        caja_rango = QtWidgets.QGroupBox("Rango")
        v = QtWidgets.QVBoxLayout(caja_rango)
        self.rb_todo = QtWidgets.QRadioButton("Todo el tránsito")
        self.rb_filtrado = QtWidgets.QRadioButton("Rango actualmente filtrado")
        self.rb_manual = QtWidgets.QRadioButton("Desde / Hasta")
        self.rb_todo.setChecked(True)
        v.addWidget(self.rb_todo)
        v.addWidget(self.rb_filtrado)
        v.addWidget(self.rb_manual)

        self.desde = QtWidgets.QDateTimeEdit()
        self.hasta = QtWidgets.QDateTimeEdit()
        for campo in (self.desde, self.hasta):
            campo.setCalendarPopup(True)
            campo.setDisplayFormat("yyyy-MM-dd HH:mm:ss")
            campo.setEnabled(False)
        from mapview.representacion import rango
        inicio,fin = rango(self.escena,self.contexto.get('series'))
        if inicio:
            self.desde.setDateTime(QtCore.QDateTime(inicio))
            self.hasta.setDateTime(QtCore.QDateTime(fin))
        rejilla = QtWidgets.QFormLayout()
        rejilla.setContentsMargins(20, 2, 0, 0)
        rejilla.addRow("Desde:", self.desde)
        rejilla.addRow("Hasta:", self.hasta)
        v.addLayout(rejilla)
        self.rb_manual.toggled.connect(self.desde.setEnabled)
        self.rb_manual.toggled.connect(self.hasta.setEnabled)
        for rb in (self.rb_todo, self.rb_filtrado, self.rb_manual):
            rb.toggled.connect(self._actualizar_estimacion)
        columnas.addWidget(caja_rango, 1)

        # --- embarcaciones ---
        caja_buques = QtWidgets.QGroupBox("Embarcaciones")
        v2 = QtWidgets.QVBoxLayout(caja_buques)
        self.rb_visibles = QtWidgets.QRadioButton("Todas las visibles")
        self.rb_destacada = QtWidgets.QRadioButton("Sólo la embarcación seleccionada")
        self.rb_elegir = QtWidgets.QRadioButton("Seleccionar embarcaciones")
        self.rb_visibles.setChecked(True)
        v2.addWidget(self.rb_visibles)
        v2.addWidget(self.rb_destacada)
        v2.addWidget(self.rb_elegir)
        if not self.contexto.get("destacada"):
            self.rb_destacada.setEnabled(False)
            self.rb_destacada.setToolTip(
                "Elige una embarcación en el panel izquierdo del mapa")

        self.lista_buques = QtWidgets.QListWidget()
        self.lista_buques.setMaximumHeight(112)
        self.lista_buques.setEnabled(False)
        for pista in self.escena.pistas:
            elemento = QtWidgets.QListWidgetItem(pista.etiqueta)
            elemento.setFlags(elemento.flags() | QtCore.Qt.ItemIsUserCheckable)
            elemento.setCheckState(QtCore.Qt.Unchecked)
            elemento.setData(QtCore.Qt.UserRole, pista.clave)
            self.lista_buques.addItem(elemento)
        v2.addWidget(self.lista_buques)
        self.rb_elegir.toggled.connect(self.lista_buques.setEnabled)
        for rb in (self.rb_visibles, self.rb_destacada, self.rb_elegir):
            rb.toggled.connect(self._actualizar_estimacion)
        columnas.addWidget(caja_buques, 1)
        raiz.addLayout(columnas)

        # --- parametros ---
        caja = QtWidgets.QGroupBox("Video")
        rejilla = QtWidgets.QGridLayout(caja)
        rejilla.setHorizontalSpacing(14)
        rejilla.setVerticalSpacing(8)

        self.combo_velocidad = QtWidgets.QComboBox()
        for v_ in VELOCIDADES:
            self.combo_velocidad.addItem("%dx" % v_, v_)
        self.combo_velocidad.setCurrentIndex(VELOCIDADES.index(
            self.contexto.get("velocidad", 30)
            if self.contexto.get("velocidad", 30) in VELOCIDADES else 30))
        self.combo_velocidad.currentIndexChanged.connect(self._actualizar_estimacion)

        self.combo_estela = QtWidgets.QComboBox()
        for etiqueta, seg in ESTELAS:
            self.combo_estela.addItem(etiqueta, seg)
        self.combo_estela.setCurrentIndex(2)

        self.combo_resolucion = QtWidgets.QComboBox()
        for etiqueta, tam in RESOLUCIONES:
            self.combo_resolucion.addItem(etiqueta, tam)
        self.combo_resolucion.setCurrentIndex(1)

        self.combo_fps = QtWidgets.QComboBox()
        for f in FPS:
            self.combo_fps.addItem(str(f), f)
        self.combo_fps.setCurrentIndex(1)
        self.combo_fps.currentIndexChanged.connect(self._actualizar_estimacion)

        self.combo_calidad = QtWidgets.QComboBox()
        for c in ("Alta", "Media", "Optimizada"):
            self.combo_calidad.addItem(c, c)

        rejilla.addWidget(QtWidgets.QLabel("Velocidad:"), 0, 0)
        rejilla.addWidget(self.combo_velocidad, 0, 1)
        rejilla.addWidget(QtWidgets.QLabel("Estela:"), 0, 2)
        rejilla.addWidget(self.combo_estela, 0, 3)
        rejilla.addWidget(QtWidgets.QLabel("Resolución:"), 1, 0)
        rejilla.addWidget(self.combo_resolucion, 1, 1)
        rejilla.addWidget(QtWidgets.QLabel("FPS:"), 1, 2)
        rejilla.addWidget(self.combo_fps, 1, 3)
        self.combo_encuadre = QtWidgets.QComboBox()
        self.combo_encuadre.addItem("Ajustar a todo el recorrido", "auto")
        self.combo_encuadre.addItem("Conservar el encuadre actual del mapa",
                                    "actual")
        if self.contexto.get("vista_actual"):
            self.combo_encuadre.setCurrentIndex(
                1 if self.contexto.get("modo_buque") == "casco" else 0)
        else:
            self.combo_encuadre.setEnabled(False)
        self.combo_encuadre.setToolTip(
            "Con los cascos a escala conviene conservar el encuadre: "
            "encuadrando todo el recorrido el buque no llega a un píxel")

        rejilla.addWidget(QtWidgets.QLabel("Calidad:"), 2, 0)
        rejilla.addWidget(self.combo_calidad, 2, 1)
        rejilla.addWidget(QtWidgets.QLabel("Encuadre:"), 2, 2)
        rejilla.addWidget(self.combo_encuadre, 2, 3)
        raiz.addWidget(caja)

        # --- casillas ---
        caja_op = QtWidgets.QGroupBox("Mostrar en el video")
        rej = QtWidgets.QGridLayout(caja_op)
        self.chk_reloj = QtWidgets.QCheckBox("Fecha y hora")
        self.chk_nombres = QtWidgets.QCheckBox("Nombre de embarcaciones")
        self.chk_rutas = QtWidgets.QCheckBox("Rutas")
        self.chk_escala = QtWidgets.QCheckBox("Escala")
        self.chk_logo = QtWidgets.QCheckBox("Logo del Canal de Panamá")
        self.chk_fondo = QtWidgets.QCheckBox("Mapa de fondo")
        self.chk_velocidad = QtWidgets.QCheckBox("Velocidad")
        self.chk_rumbo = QtWidgets.QCheckBox("Rumbo")
        # Llegan encendidas o apagadas segun como estuviera la pestana
        # desde la que se pide el video.
        self.chk_velocidad.setChecked(
            bool(self.contexto.get("mostrar_velocidad", False)))
        self.chk_rumbo.setChecked(bool(self.contexto.get("rumbo", False)))
        for c in (self.chk_reloj, self.chk_nombres, self.chk_rutas,
                  self.chk_escala, self.chk_logo):
            c.setChecked(True)
        self._hay_casco = self.contexto.get("modo_buque") == "casco"
        self.chk_casco = QtWidgets.QCheckBox("Buques a escala (casco)")
        self.chk_casco.setChecked(self._hay_casco)
        self.chk_casco.setEnabled(self._hay_casco)
        if not self._hay_casco:
            self.chk_casco.setToolTip(
                "Disponible al generar el vídeo desde la pestaña «Buque a "
                "escala»")
        self.chk_fondo.setChecked(bool(self.contexto.get("fondo")))
        self.chk_fondo.setEnabled(bool(self.contexto.get("fondo")))
        if not self.contexto.get("fondo"):
            self.chk_fondo.setToolTip(
                "Activa un mapa de fondo en el mapa antes de generar el video")
        rej.addWidget(self.chk_reloj, 0, 0)
        rej.addWidget(self.chk_nombres, 0, 1)
        rej.addWidget(self.chk_rutas, 0, 2)
        rej.addWidget(self.chk_escala, 1, 0)
        rej.addWidget(self.chk_logo, 1, 1)
        rej.addWidget(self.chk_fondo, 1, 2)
        rej.addWidget(self.chk_casco, 2, 0)
        rej.addWidget(self.chk_velocidad, 2, 1)
        rej.addWidget(self.chk_rumbo, 2, 2)
        raiz.addWidget(caja_op)

        self.lbl_estimacion = QtWidgets.QLabel("")
        self.lbl_estimacion.setStyleSheet("color: %s;" % theme.TEXTO_SEC)
        raiz.addWidget(self.lbl_estimacion)

        self.lbl_ffmpeg = QtWidgets.QLabel("")
        self.lbl_ffmpeg.setWordWrap(True)
        raiz.addWidget(self.lbl_ffmpeg)

        botones = QtWidgets.QHBoxLayout()
        botones.addStretch(1)
        cancelar = QtWidgets.QPushButton("Cancelar")
        cancelar.clicked.connect(self.reject)
        botones.addWidget(cancelar)
        self.btn_generar = QtWidgets.QPushButton("  GENERAR VIDEO")
        self.btn_generar.setObjectName("primario")
        self.btn_generar.setIcon(icono("video", "#FFFFFF"))
        self.btn_generar.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_generar.clicked.connect(self._generar)
        botones.addWidget(self.btn_generar)
        raiz.addLayout(botones)
        return pagina

    # ------------------------------------------------------------------
    # Pagina 2: progreso
    # ------------------------------------------------------------------

    def _pagina_progreso(self):
        pagina = QtWidgets.QWidget()
        raiz = QtWidgets.QVBoxLayout(pagina)
        raiz.setSpacing(10)

        self.lbl_etapa = QtWidgets.QLabel("Generando video…")
        self.lbl_etapa.setStyleSheet("font-size: 12px; font-weight: 600;")
        raiz.addWidget(self.lbl_etapa)

        self.barra = QtWidgets.QProgressBar()
        self.barra.setRange(0, 100)
        raiz.addWidget(self.barra)

        rejilla = QtWidgets.QFormLayout()
        self.lbl_frames = QtWidgets.QLabel("—")
        self.lbl_restante = QtWidgets.QLabel("—")
        self.lbl_frames.setFont(QtGui.QFont("Consolas", 10))
        self.lbl_restante.setFont(QtGui.QFont("Consolas", 10))
        rejilla.addRow("Fotograma:", self.lbl_frames)
        rejilla.addRow("Tiempo restante estimado:", self.lbl_restante)
        raiz.addLayout(rejilla)
        raiz.addStretch(1)

        botones = QtWidgets.QHBoxLayout()
        botones.addStretch(1)
        self.btn_cancelar_video = QtWidgets.QPushButton("Cancelar generación")
        self.btn_cancelar_video.setObjectName("peligro")
        self.btn_cancelar_video.clicked.connect(self._cancelar)
        botones.addWidget(self.btn_cancelar_video)
        raiz.addLayout(botones)
        return pagina

    # ------------------------------------------------------------------
    # Pagina 3: resultado
    # ------------------------------------------------------------------

    def _pagina_final(self):
        pagina = QtWidgets.QWidget()
        raiz = QtWidgets.QVBoxLayout(pagina)
        raiz.setSpacing(12)

        self.lbl_exito = QtWidgets.QLabel("✅  Video generado correctamente")
        self.lbl_exito.setStyleSheet("color: %s; font-size: 14px;"
                                     " font-weight: 700;" % theme.VERDE)
        raiz.addWidget(self.lbl_exito)

        self.lbl_archivo = QtWidgets.QLabel("")
        self.lbl_archivo.setWordWrap(True)
        self.lbl_archivo.setTextInteractionFlags(
            QtCore.Qt.TextSelectableByMouse)
        self.lbl_archivo.setStyleSheet("color: %s;" % theme.TEXTO_SEC)
        raiz.addWidget(self.lbl_archivo)
        raiz.addStretch(1)

        botones = QtWidgets.QHBoxLayout()
        self.btn_reproducir = QtWidgets.QPushButton("  Reproducir video")
        self.btn_reproducir.setIcon(icono("play", theme.AZUL_PROFUNDO))
        self.btn_reproducir.clicked.connect(self._reproducir)
        botones.addWidget(self.btn_reproducir)

        self.btn_guardar = QtWidgets.QPushButton("  Guardar / Descargar video")
        self.btn_guardar.setObjectName("azul")
        self.btn_guardar.setIcon(icono("guardar", "#FFFFFF"))
        self.btn_guardar.clicked.connect(self._guardar_como)
        botones.addWidget(self.btn_guardar)

        self.btn_ubicacion = QtWidgets.QPushButton("  Abrir ubicación")
        self.btn_ubicacion.setIcon(icono("carpeta"))
        self.btn_ubicacion.clicked.connect(self._abrir_ubicacion)
        botones.addWidget(self.btn_ubicacion)

        botones.addStretch(1)
        cerrar = QtWidgets.QPushButton("Cerrar")
        cerrar.clicked.connect(self.accept)
        botones.addWidget(cerrar)
        raiz.addLayout(botones)
        return pagina

    # ------------------------------------------------------------------
    # Logica
    # ------------------------------------------------------------------

    def _comprobar_ffmpeg(self):
        if ffmpeg.disponible():
            self.lbl_ffmpeg.setText("")
            return
        self.lbl_ffmpeg.setStyleSheet(
            "color: %s; background: %s; border: 1px solid #EFC6CF;"
            " border-radius: 6px; padding: 8px;" % (theme.ROJO, theme.ROJO_CLARO))
        self.lbl_ffmpeg.setText(
            "No se encontró FFmpeg en este equipo, así que no se puede generar "
            "el video. En el ejecutable distribuido, FFmpeg viaja incluido.")
        self.btn_generar.setEnabled(False)

    def _rango(self):
        if self.rb_manual.isChecked():
            return (self.desde.dateTime().toPython(),
                    self.hasta.dateTime().toPython())
        if self.rb_filtrado.isChecked():
            rango = self.contexto.get("rango_filtrado")
            if rango and rango[0] and rango[1]:
                return rango
        from mapview.representacion import rango
        return rango(self.escena,self.contexto.get('series'))

    def _claves(self):
        if self.rb_destacada.isChecked():
            clave = self.contexto.get("destacada")
            return {clave} if clave else None
        if self.rb_elegir.isChecked():
            marcadas = set()
            for i in range(self.lista_buques.count()):
                item = self.lista_buques.item(i)
                if item.checkState() == QtCore.Qt.Checked:
                    marcadas.add(item.data(QtCore.Qt.UserRole))
            return marcadas or None
        return None

    def _resolucion(self):
        tam = self.combo_resolucion.currentData()
        if tam is None:
            tam = self.contexto.get("tamano_mapa") or (1280, 720)
        return int(tam[0]), int(tam[1])

    def _ajustes(self):
        aj = Ajustes()
        aj.t_inicio, aj.t_fin = self._rango()
        aj.ancho, aj.alto = self._resolucion()
        aj.fps = self.combo_fps.currentData()
        aj.velocidad = self.combo_velocidad.currentData()
        aj.estela_s = self.combo_estela.currentData()
        aj.calidad = self.combo_calidad.currentData()
        aj.claves = self._claves()
        aj.mostrar_reloj = self.chk_reloj.isChecked()
        aj.mostrar_nombres = self.chk_nombres.isChecked()
        aj.mostrar_velocidad = self.chk_velocidad.isChecked()
        aj.mostrar_rumbo = self.chk_rumbo.isChecked()
        aj.mostrar_rutas = self.chk_rutas.isChecked()
        aj.mostrar_escala = self.chk_escala.isChecked()
        aj.mostrar_logo = self.chk_logo.isChecked()
        aj.ruta_logo = recursos.logo()
        aj.fondo = self.contexto.get("fondo", "") if self.chk_fondo.isChecked() else ""
        aj.atenuar_fondo = bool(self.contexto.get("atenuar", True))
        # el video hereda la representacion de la pestaña desde la que se pidio
        aj.modo_buque = ("casco" if self.chk_casco.isChecked()
                         else "punto") if self._hay_casco else "punto"
        aj.fichas = self.contexto.get("fichas", {})
        aj.punto_gps = bool(self.contexto.get("punto_gps", True))
        aj.corregir_montaje = bool(
            self.contexto.get("corregir_montaje", True))
        # El video sale igual que lo que se esta viendo en pantalla.
        aj.suavizado = self.contexto.get("suavizado")
        aj.series = dict(self.contexto.get('series') or {})
        aj.encuadre = self.combo_encuadre.currentData() or "auto"
        aj.vista_actual = self.contexto.get("vista_actual")
        aj.destino = nombre_por_defecto(recursos.carpeta_datos())
        return aj

    def _actualizar_estimacion(self):
        try:
            aj = self._ajustes()
        except Exception:
            return
        total = aj.total_fotogramas()
        if total <= 0:
            self.lbl_estimacion.setText(
                "El rango elegido no contiene movimiento suficiente.")
            return
        duracion = aj.duracion_video_s()
        self.lbl_estimacion.setText(
            "Resultado: %d fotogramas · %s de video a %d fps · %d × %d"
            % (total, _mmss(duracion), aj.fps, aj.ancho, aj.alto))

    def _generar(self):
        aj = self._ajustes()
        if aj.total_fotogramas() <= 0:
            QtWidgets.QMessageBox.warning(
                self, "Generar video",
                "El rango elegido no contiene movimiento suficiente para "
                "generar un video.")
            return

        escena = self._escena_filtrada(aj.claves)
        if not escena.pistas:
            QtWidgets.QMessageBox.warning(
                self, "Generar video",
                "No hay embarcaciones seleccionadas con posiciones en ese rango.")
            return

        self.pila.setCurrentIndex(1)
        self.barra.setValue(0)
        self.lbl_frames.setText("0 / %d" % aj.total_fotogramas())
        self.lbl_restante.setText("calculando…")

        self.generador = GeneradorVideo(escena, aj, self)
        self.generador.progreso.connect(self._progreso)
        self.generador.etapa.connect(self.lbl_etapa.setText)
        self.generador.terminado.connect(self._terminado)
        self.generador.fallo.connect(self._fallo)
        self.generador.cancelado.connect(self._cancelado)
        self.generador.start()

    def _escena_filtrada(self, claves):
        if claves is None:
            return self.escena
        from mapview.pistas import Escena
        pistas = [p for p in self.escena.pistas if p.clave in claves]
        # El video no consulta bitacora; no materializar millones de eventos
        # en la ventana solo para abrir el exportador.
        escena = Escena(pistas, [])
        return escena

    @QtCore.Slot(int, int, float)
    def _progreso(self, hecho, total, restantes):
        self.barra.setValue(int(hecho / total * 100) if total else 0)
        self.lbl_frames.setText("%d / %d" % (hecho, total))
        self.lbl_restante.setText(_hhmmss(restantes))

    @QtCore.Slot(str)
    def _terminado(self, ruta):
        self.ruta_generada = ruta
        tamano = os.path.getsize(ruta) / 1e6 if os.path.isfile(ruta) else 0
        self.lbl_archivo.setText(
            "%s\n%.1f MB\n\nEl archivo está en la carpeta de trabajo. Usa "
            "«Guardar / Descargar video» para colocarlo donde quieras."
            % (ruta, tamano))
        self.pila.setCurrentIndex(2)
        self._log.info("Video generado: %s", ruta)

    @QtCore.Slot(str)
    def _fallo(self, detalle):
        self._log.error("Fallo al generar el video: %s", detalle)
        QtWidgets.QMessageBox.critical(
            self, "Generar video",
            "No se pudo generar el video.\n\n%s" % detalle)
        self.pila.setCurrentIndex(0)

    @QtCore.Slot()
    def _cancelado(self):
        self.pila.setCurrentIndex(0)

    def _cancelar(self):
        if self.generador is not None:
            self.btn_cancelar_video.setEnabled(False)
            self.lbl_etapa.setText("Cancelando…")
            self.generador.cancelar()

    # -- resultado ---------------------------------------------------------

    def _reproducir(self):
        if self.ruta_generada and os.path.isfile(self.ruta_generada):
            QtGui.QDesktopServices.openUrl(
                QtCore.QUrl.fromLocalFile(self.ruta_generada))

    def _guardar_como(self):
        if not self.ruta_generada or not os.path.isfile(self.ruta_generada):
            return
        sugerido = os.path.join(
            os.path.join(os.path.expanduser("~"), "Videos")
            if os.path.isdir(os.path.join(os.path.expanduser("~"), "Videos"))
            else os.path.expanduser("~"),
            os.path.basename(self.ruta_generada))
        destino, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Guardar video", sugerido, "Video MP4 (*.mp4)")
        if not destino:
            return
        try:
            shutil.copy2(self.ruta_generada, destino)
        except OSError as err:
            QtWidgets.QMessageBox.critical(
                self, "Guardar video",
                "No se pudo guardar el archivo:\n%s" % err)
            return
        self.ruta_generada = destino
        self.lbl_archivo.setText("%s\n\nGuardado correctamente." % destino)

    def _abrir_ubicacion(self):
        if not self.ruta_generada:
            return
        carpeta = os.path.dirname(os.path.abspath(self.ruta_generada))
        if sys.platform.startswith("win"):
            try:
                subprocess.Popen(["explorer", "/select,",
                                  os.path.normpath(self.ruta_generada)])
                return
            except Exception:
                pass
        QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(carpeta))

    def closeEvent(self, evento):
        if self.generador is not None and self.generador.isRunning():
            self.generador.cancelar()
            self.generador.wait(4000)
        super().closeEvent(evento)


def _mmss(segundos):
    segundos = int(round(segundos))
    return "%d:%02d" % (segundos // 60, segundos % 60)


def _hhmmss(segundos):
    if segundos <= 0:
        return "00:00:00"
    segundos = int(round(segundos))
    return "%02d:%02d:%02d" % (segundos // 3600, (segundos % 3600) // 60,
                               segundos % 60)
