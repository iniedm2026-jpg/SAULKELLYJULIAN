# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Ventana principal de SafePilot Log Visualizer.

Reconecta la interfaz nueva con el motor de siempre: el parser, el
decodificador AIS, el registro de embarcaciones y la exportacion a CSV son los
mismos modulos que ya estaban validados. Aqui solo se orquesta.
"""

import os
import subprocess
import sys
from datetime import datetime, timedelta

from PySide6 import QtCore, QtGui, QtWidgets

from processing import (AIS_COLUMNS, EVENT_COLUMNS, NAV_COLUMNS,
                        VESSEL_COLUMNS, ParseOptions, buques, export_all,
                        write_csv)
from mapview import pistas as mod_pistas
from mapview import teselas
from mapview import suavizado as mod_suave
from mapview.widget_mapa import WidgetMapa

from . import recursos, registro, theme
from .dialogs.dialogo_ayuda import DialogoAyuda, DialogoConfig
from .dialogs.dialogo_video import DialogoVideo
from .widgets.barra_reproduccion import BarraReproduccion
from .widgets.cabecera import Cabecera
from .widgets.comunes import Panel, Tarjeta, icono
from .widgets.panel_bitacora import PanelBitacora
from .widgets.panel_buques import PanelBuques
from .widgets.panel_escala import PanelEscala
from .widgets.resumen import PanelResumen
from .widgets.tabla import TablaDatos
from .widgets.zona_archivos import ZonaArchivos
from .workers.worker_indexado import WorkerProceso
from .workers.worker_filtro import WorkerFiltro
from .workers.worker_exportacion import WorkerExportacion

TITULO = "SafePilot Log Visualizer · 6.0"

NAV_VISTA = ["Row_Index", "Timestamp_Local", "Timestamp_UTC", "Vessel_Name",
             "MMSI", "Latitude", "Longitude", "SOG_kn", "COG_deg",
             "Heading_deg", "ROT_deg_min", "Distance_From_Previous_m",
             "Distance_From_Start_m", "Acceleration_m_s2", "Heading_Change_deg",
             "Fix_Type", "Satellites_Used", "HDOP", "PDOP", "VDOP",
             "RMS_Error_m"]
EVENT_VISTA = ["Line_No", "Timestamp_Local", "Vessel", "MMSI", "Category",
               "Sentence", "Description", "Latitude", "Longitude"]
AIS_VISTA = ["Timestamp_Local", "Vessel", "MMSI", "Vessel_Name", "Vessel_Type",
             "Latitude", "Longitude", "SOG_kn", "COG_deg", "Heading_deg",
             "Nav_Status", "IMO", "Call_Sign", "Message_Type_Desc"]
BUQUE_VISTA = ["Vessel", "MMSI", "Vessel_Name", "IMO", "Call_Sign",
               "Vessel_Type", "Source", "Positions", "Length_m", "Beam_m",
               "Draft_m", "Destino", "First_Seen_Local", "Last_Seen_Local"]


def _orden(preferidas, todas):
    """Las columnas preferidas primero y despues el resto: no se pierde ninguna."""
    vistas = [c for c in preferidas if c in todas]
    return vistas + [c for c in todas if c not in vistas]


class VentanaPrincipal(QtWidgets.QMainWindow):

    def __init__(self):
        super().__init__()
        self._log = registro.obtener("SafePilot.ventana")
        self.setWindowTitle(TITULO)
        self.setMinimumSize(800, 470)
        if os.path.isfile(recursos.icono()):
            self.setWindowIcon(QtGui.QIcon(recursos.icono()))

        self.resultados = []
        self.vessels = {}
        self.nav_rows = []
        self.event_rows = []
        self.ais_rows = []
        self.nav_filtradas = []
        self.event_filtradas = []
        self.ais_filtradas = []
        self.buques_filtrados = []
        self.escena = mod_pistas.Escena()
        self.worker = None
        self.limite_tablas = 5000
        self._sincronizando = False
        # Seleccion central: una sola, compartida por el mapa y por
        # todas las tablas. Ver app/seleccion.py.
        self.seleccion = None
        self._preparado_inicial = None
        self._rango_preparado = None
        self.sesion_ram = None
        self._filtro_worker = None
        self._filtro_pendiente = None
        self._filtro_generacion = 0
        self._tablas_pendientes = set()
        self._export_worker = None

        self._construir()
        self._conectar()
        self._estado_inicial()

    # ------------------------------------------------------------------
    # Construccion
    # ------------------------------------------------------------------

    def _construir(self):
        from .diseno import construir_ventana
        construir_ventana(self)

    def _tarjeta_archivos(self):
        tarjeta = Tarjeta("1. Archivos de log (.log / .txt)")
        self.zona_archivos = ZonaArchivos()
        tarjeta.cuerpo.addWidget(self.zona_archivos)
        return tarjeta

    def _tarjeta_opciones(self):
        tarjeta = Tarjeta("2. Opciones de procesamiento")

        fila1 = QtWidgets.QHBoxLayout()
        fila1.setSpacing(8)
        fila1.addWidget(QtWidgets.QLabel("Hora local (UTC):"))
        self.combo_utc = QtWidgets.QComboBox()
        for v in ("-8", "-7", "-6", "-5", "-4", "-3", "0"):
            self.combo_utc.addItem(v, float(v))
        self.combo_utc.setCurrentText("-5")
        self.combo_utc.setFixedWidth(72)
        fila1.addWidget(self.combo_utc)

        fila1.addSpacing(6)
        fila1.addWidget(QtWidgets.QLabel("Ventana de asociación (s):"))
        self.combo_ventana = QtWidgets.QComboBox()
        for v in ("0.5", "1.0", "1.5", "2.0", "3.0"):
            self.combo_ventana.addItem(v, float(v))
        self.combo_ventana.setCurrentText("1.5")
        self.combo_ventana.setFixedWidth(72)
        fila1.addWidget(self.combo_ventana)
        fila1.addSpacing(10)

        self.chk_ais = QtWidgets.QCheckBox(
            "Incluir AIS de otros buques en la bitácora")
        self.chk_ais.setChecked(True)
        self.chk_gsv = QtWidgets.QCheckBox("Incluir satélites a la vista (GSV)")
        self.chk_prop = QtWidgets.QCheckBox("Incluir sentencias propietarias")
        self.chk_prop.setChecked(True)
        fila1.addWidget(self.chk_ais)
        fila1.addWidget(self.chk_gsv)
        fila1.addStretch(1)
        tarjeta.cuerpo.addLayout(fila1)

        fila2 = QtWidgets.QHBoxLayout()
        fila2.setSpacing(8)
        fila2.addWidget(self.chk_prop)
        fila2.addStretch(1)
        tarjeta.cuerpo.addLayout(fila2)

        fila3 = QtWidgets.QHBoxLayout()
        fila3.setSpacing(8)
        fila3.addWidget(QtWidgets.QLabel("Carpeta de salida:"))
        self.campo_salida = QtWidgets.QLineEdit(
            recursos.carpeta_salida_por_defecto())
        fila3.addWidget(self.campo_salida, 1)
        self.btn_elegir_salida = QtWidgets.QPushButton("Elegir…")
        fila3.addWidget(self.btn_elegir_salida)
        self.chk_unico = QtWidgets.QCheckBox(
            "Un solo juego de CSV para todos los tránsitos")
        self.chk_unico.setChecked(True)
        fila3.addWidget(self.chk_unico)
        tarjeta.cuerpo.addLayout(fila3)

        fila4 = QtWidgets.QHBoxLayout()
        fila4.setSpacing(8)
        self.btn_procesar = QtWidgets.QPushButton("  Procesar")
        self.btn_procesar.setObjectName("primario")
        self.btn_procesar.setIcon(icono("play", "#FFFFFF"))
        self.btn_procesar.setCursor(QtCore.Qt.PointingHandCursor)
        fila4.addWidget(self.btn_procesar)

        self.btn_cancelar = QtWidgets.QPushButton("Cancelar")
        self.btn_cancelar.setObjectName("peligro")
        self.btn_cancelar.setVisible(False)
        fila4.addWidget(self.btn_cancelar)

        self.btn_exportar = QtWidgets.QPushButton("  Exportar los CSV completos")
        self.btn_exportar.setIcon(icono("exportar"))
        fila4.addWidget(self.btn_exportar)

        self.btn_exportar_filtro = QtWidgets.QPushButton("  Exportar sólo lo filtrado")
        self.btn_exportar_filtro.setIcon(icono("exportar"))
        fila4.addWidget(self.btn_exportar_filtro)

        self.btn_abrir_salida = QtWidgets.QPushButton("  Abrir carpeta de salida")
        self.btn_abrir_salida.setIcon(icono("carpeta"))
        fila4.addWidget(self.btn_abrir_salida)
        fila4.addStretch(1)
        tarjeta.cuerpo.addLayout(fila4)

        self.barra_progreso = QtWidgets.QProgressBar()
        self.barra_progreso.setVisible(False)
        tarjeta.cuerpo.addWidget(self.barra_progreso)

        self.lbl_progreso = QtWidgets.QLabel("")
        self.lbl_progreso.setStyleSheet("color: %s;" % theme.TEXTO_SEC)
        self.lbl_progreso.setVisible(False)
        tarjeta.cuerpo.addWidget(self.lbl_progreso)
        return tarjeta

    def _tarjeta_busqueda(self):
        tarjeta = Tarjeta("3. Búsqueda y filtros")

        fila1 = QtWidgets.QHBoxLayout()
        fila1.setSpacing(8)
        fila1.addWidget(QtWidgets.QLabel("Desde:"))
        self.desde = QtWidgets.QDateTimeEdit()
        self.hasta = QtWidgets.QDateTimeEdit()
        for campo in (self.desde, self.hasta):
            campo.setCalendarPopup(True)
            campo.setDisplayFormat("yyyy-MM-dd HH:mm:ss")
            campo.setFixedWidth(168)
        fila1.addWidget(self.desde)
        fila1.addWidget(QtWidgets.QLabel("Hasta:"))
        fila1.addWidget(self.hasta)

        self.chk_usar_fecha = QtWidgets.QCheckBox("Filtrar por fecha")
        fila1.addWidget(self.chk_usar_fecha)
        self.chk_utc = QtWidgets.QCheckBox("Comparar contra UTC")
        fila1.addWidget(self.chk_utc)
        self.btn_todo = QtWidgets.QPushButton("Todo el registro")
        fila1.addWidget(self.btn_todo)
        fila1.addStretch(1)
        tarjeta.cuerpo.addLayout(fila1)

        fila2 = QtWidgets.QHBoxLayout()
        fila2.setSpacing(6)
        self.lat_min = QtWidgets.QLineEdit()
        self.lat_max = QtWidgets.QLineEdit()
        self.lon_min = QtWidgets.QLineEdit()
        self.lon_max = QtWidgets.QLineEdit()
        for campo in (self.lat_min, self.lat_max, self.lon_min, self.lon_max):
            campo.setFixedWidth(96)
            campo.setValidator(QtGui.QDoubleValidator(-180.0, 180.0, 8))
        fila2.addWidget(QtWidgets.QLabel("Latitud mín:"))
        fila2.addWidget(self.lat_min)
        fila2.addWidget(QtWidgets.QLabel("máx:"))
        fila2.addWidget(self.lat_max)
        fila2.addSpacing(8)
        fila2.addWidget(QtWidgets.QLabel("Longitud mín:"))
        fila2.addWidget(self.lon_min)
        fila2.addWidget(QtWidgets.QLabel("máx:"))
        fila2.addWidget(self.lon_max)
        fila2.addSpacing(10)

        fila2.addWidget(QtWidgets.QLabel("Categoría (bitácora):"))
        self.combo_categoria = QtWidgets.QComboBox()
        self.combo_categoria.addItem("(todas)")
        self.combo_categoria.setMinimumWidth(140)
        fila2.addWidget(self.combo_categoria)

        fila2.addSpacing(8)
        self.campo_texto = QtWidgets.QLineEdit()
        self.campo_texto.setPlaceholderText("El texto contiene…")
        self.campo_texto.setClearButtonEnabled(True)
        self.campo_texto.setMinimumWidth(190)
        fila2.addWidget(self.campo_texto, 1)

        self.btn_buscar = QtWidgets.QPushButton("  Aplicar búsqueda")
        self.btn_buscar.setObjectName("azul")
        self.btn_buscar.setIcon(icono("buscar", "#FFFFFF"))
        self.btn_buscar.setCursor(QtCore.Qt.PointingHandCursor)
        fila2.addWidget(self.btn_buscar)

        self.btn_limpiar_filtro = QtWidgets.QPushButton("  Limpiar")
        self.btn_limpiar_filtro.setIcon(icono("limpiar"))
        fila2.addWidget(self.btn_limpiar_filtro)
        tarjeta.cuerpo.addLayout(fila2)
        return tarjeta

    def _pestanas(self):
        self.pestanas = QtWidgets.QTabWidget()
        self.pestanas.setIconSize(QtCore.QSize(16, 16))

        # --- Mapa de Navegacion ---
        # La aplicacion tiene UN SOLO mapa. La pestaña «Mapa del recorrido» se
        # retiro: mantenia una segunda instancia del widget, con su propia
        # camara, su propia seleccion, su propio hilo de teselas y su propia
        # copia del estado, que se desincronizaba de esta. Los nombres que
        # usaba el resto de la ventana apuntan ahora a los controles de esta
        # unica pestaña, de modo que no hay dos estados que puedan discrepar.
        self.panel_escala = PanelEscala()
        self.pestanas.addTab(self.panel_escala,
                             icono("mapa", theme.AZUL_PROFUNDO),
                             "  Mapa de Navegación")
        self.mapa = self.panel_escala.mapa
        self.panel_buques = self.panel_escala.panel_buques
        self.panel_bitacora = self.panel_escala.panel_bitacora
        self.barra_replay = self.panel_escala.barra_replay
        self.chk_atenuar = self.panel_escala.chk_atenuar
        self.chk_nombres = self.panel_escala.chk_nombres
        self.chk_velocidad = self.panel_escala.chk_velocidad
        self.chk_rumbo = self.panel_escala.chk_rumbo
        self.combo_suave = self.panel_escala.combo_suave
        self.combo_orient = self.panel_escala.combo_orient
        self.btn_fondo_sat = self.panel_escala.btn_fondo_sat
        self.btn_fondo_mapa = self.panel_escala.btn_fondo_mapa
        self.btn_fondo_sin = self.panel_escala.btn_fondo_sin

        # --- tablas ---
        self.tabla_nav = TablaDatos(_orden(NAV_VISTA, NAV_COLUMNS))
        self.pestanas.addTab(self.tabla_nav, icono("brujula", theme.AZUL_PROFUNDO),
                             "  Navegación")

        self.tabla_eventos = TablaDatos(_orden(EVENT_VISTA, EVENT_COLUMNS),
                                        ancho_columna=160)
        self.pestanas.addTab(self.tabla_eventos,
                             icono("bitacora", theme.AZUL_PROFUNDO),
                             "  Bitácora traducida")

        self.tabla_ais = TablaDatos(_orden(AIS_VISTA, AIS_COLUMNS))
        self.pestanas.addTab(self.tabla_ais, icono("antena", theme.AZUL_PROFUNDO),
                             "  Tráfico AIS")

        self.tabla_buques = TablaDatos(_orden(BUQUE_VISTA, VESSEL_COLUMNS))
        self.pestanas.addTab(self.tabla_buques, icono("buque", theme.AZUL_PROFUNDO),
                             "  Embarcaciones")

        self.panel_resumen = PanelResumen()
        self.pestanas.addTab(self.panel_resumen,
                             icono("estadistica", theme.AZUL_PROFUNDO),
                             "  Resumen")
        return self.pestanas

    def _barra_estado(self):
        barra = self.statusBar()
        barra.setSizeGripEnabled(False)

        contenedor = QtWidgets.QWidget()
        fila = QtWidgets.QHBoxLayout(contenedor)
        fila.setContentsMargins(4, 0, 4, 0)
        fila.setSpacing(16)

        self.contadores = {}
        for clave, nombre_icono, titulo in (("buques", "buque", "Buques"),
                                            ("nav", "brujula", "Navegación"),
                                            ("ais", "antena", "AIS"),
                                            ("bitacora", "bitacora", "Bitácora")):
            marca = QtWidgets.QLabel()
            marca.setPixmap(icono(nombre_icono, theme.AZUL, 14).pixmap(14, 14))
            fila.addWidget(marca)
            etiqueta = QtWidgets.QLabel("%s: —" % titulo)
            etiqueta.setStyleSheet("color: %s;" % theme.TEXTO_SEC)
            fila.addWidget(etiqueta)
            self.contadores[clave] = (etiqueta, titulo)

        fila.addSpacing(10)
        self.lbl_estado = QtWidgets.QLabel(
            "Agrega uno o más archivos de log y pulsa Procesar.")
        self.lbl_estado.setStyleSheet("color: %s;" % theme.TEXTO)
        fila.addWidget(self.lbl_estado, 1)
        barra.addWidget(contenedor, 1)

        aviso = QtWidgets.QLabel(
            "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)")
        aviso.setStyleSheet("color: %s;" % theme.TEXTO_TENUE)
        barra.addPermanentWidget(aviso)

    # ------------------------------------------------------------------
    # Conexiones
    # ------------------------------------------------------------------

    def _conectar(self):
        self.cabecera.ayuda_pedida.connect(self.mostrar_ayuda)
        self.cabecera.config_pedida.connect(self.mostrar_config)

        self.zona_archivos.aviso.connect(self.lbl_estado.setText)
        self.zona_archivos.cambio.connect(self._actualizar_botones)

        self.btn_elegir_salida.clicked.connect(self._elegir_salida)
        self.btn_procesar.clicked.connect(self.procesar)
        self.btn_cancelar.clicked.connect(self._cancelar_proceso)
        self.btn_exportar.clicked.connect(self.exportar_todo)
        self.btn_exportar_filtro.clicked.connect(self.exportar_filtrado)
        self.btn_abrir_salida.clicked.connect(self.abrir_salida)

        self.btn_buscar.clicked.connect(self.aplicar_filtro)
        self.btn_limpiar_filtro.clicked.connect(self.limpiar_filtro)
        self.btn_todo.clicked.connect(self._todo_el_registro)
        self.campo_texto.returnPressed.connect(self.aplicar_filtro)
        self.combo_categoria.currentIndexChanged.connect(self.aplicar_filtro)
        self.chk_usar_fecha.toggled.connect(self.aplicar_filtro)

        # Los controles del mapa los conecta PanelEscala, que es quien los
        # crea. Aqui solo se enlaza lo que necesita la ventana: resaltar un
        # buque y sincronizar el mapa con las tablas.
        self.panel_buques.buque_destacado.connect(self._destacar_buque)
        self.mapa.punto_seleccionado.connect(self._punto_del_mapa)
        self.mapa.aviso_fondo.connect(
            lambda m: self.lbl_estado.setText(
                "Mapa de fondo no disponible: %s" % m))

        self.tabla_nav.fila_elegida.connect(self._fila_tabla)
        self.tabla_nav.fila_activada.connect(self._fila_al_mapa)
        self.tabla_ais.fila_elegida.connect(self._fila_tabla)
        self.tabla_ais.fila_activada.connect(self._fila_al_mapa)
        self.tabla_buques.fila_activada.connect(self._solo_este_buque)

        self.panel_escala.video_pedido.connect(self.generar_video_escala)
        self.panel_escala.seleccion_buques.connect(self._buques_desde_escala)
        self.panel_escala.mapa_local_pedido.connect(self.pregrabar_mapa)
        self.panel_escala.fuentes_cambiadas.connect(
            lambda _f: self.aplicar_filtro())
        self.pestanas.currentChanged.connect(self._cambio_pestana)

        QtGui.QShortcut(QtGui.QKeySequence("F1"), self, self.mostrar_ayuda)
        QtGui.QShortcut(QtGui.QKeySequence("F5"), self, self.procesar)

    def _estado_inicial(self):
        self._actualizar_botones()
        self._actualizar_estado()
        if not teselas.disponible():
            self.btn_fondo_sat.setEnabled(False)
            self.btn_fondo_mapa.setEnabled(False)

    # ------------------------------------------------------------------
    # Procesamiento
    # ------------------------------------------------------------------

    def _opciones(self):
        return ParseOptions(
            utc_offset_hours=self.combo_utc.currentData(),
            match_window_s=self.combo_ventana.currentData(),
            decode_ais=True,
            log_ais=self.chk_ais.isChecked(),
            log_satellites=self.chk_gsv.isChecked(),
            log_proprietary=self.chk_prop.isChecked())

    def procesar(self):
        if self.worker is not None and self.worker.isRunning():
            return
        rutas = self.zona_archivos.rutas()
        if not rutas:
            QtWidgets.QMessageBox.information(
                self, TITULO, "Primero agrega al menos un archivo de log.")
            return

        self.mapa.detener()
        self.btn_procesar.setEnabled(False)
        self.btn_cancelar.setVisible(True)
        self.barra_progreso.setVisible(True)
        self.barra_progreso.setValue(0)
        self.lbl_progreso.setVisible(True)
        self.lbl_progreso.setText("Preparando…")
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.BusyCursor)

        self.worker = WorkerProceso(rutas, self._opciones(), self)
        self.worker.progreso.connect(self._progreso)
        self.worker.archivo_iniciado.connect(self._archivo_iniciado)
        self.worker.terminado.connect(self._proceso_listo)
        self.worker.fallo.connect(self._proceso_fallo)
        self.worker.cancelado.connect(self._proceso_cancelado)
        self.worker.aviso.connect(self.lbl_estado.setText)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.start()

    def _cancelar_proceso(self):
        if self.worker is not None:
            self.btn_cancelar.setEnabled(False)
            self.lbl_progreso.setText("Cancelando…")
            self.worker.cancelar()

    @QtCore.Slot(int, str)
    def _progreso(self, porcentaje, texto):
        self.barra_progreso.setValue(porcentaje)
        self.lbl_progreso.setText("%s  —  %d %%" % (texto, porcentaje))

    @QtCore.Slot(str, int, int)
    def _archivo_iniciado(self, nombre, i, total):
        self.lbl_estado.setText("Procesando archivo %d de %d: %s"
                                % (i, total, nombre))

    def _fin_proceso(self):
        QtWidgets.QApplication.restoreOverrideCursor()
        self.btn_procesar.setEnabled(True)
        self.btn_cancelar.setVisible(False)
        self.btn_cancelar.setEnabled(True)
        self.barra_progreso.setVisible(False)
        self.lbl_progreso.setVisible(False)
        self.worker = None

    @QtCore.Slot(list)
    def _proceso_listo(self, resultados):
        preparado = getattr(self.worker, 'preparado', None)
        self._fin_proceso()
        if not resultados:
            QtWidgets.QMessageBox.warning(
                self, TITULO,
                "No se pudo procesar ningún archivo. Revisa el registro en "
                "Ayuda → Abrir el registro de la aplicación.")
            return

        self.resultados = resultados
        if preparado is None:
            from processing.sesion import preparar_ram
            preparado = preparar_ram(resultados)
        self.sesion_ram = preparado['session']
        self._rango_preparado = preparado['range'] if preparado else None
        self.nav_rows = preparado['nav'] if preparado else [f for r in resultados for f in r.navigation]
        self.event_rows = preparado['events'] if preparado else [e for r in resultados for e in r.events]
        self.ais_rows = preparado['ais'] if preparado else [a for r in resultados for a in r.ais]
        self.vessels = preparado['vessels'] if preparado else self._combinar_buques(resultados)

        ordenadas = buques.ordenar(list(self.vessels.values()))
        self.panel_escala.fichas = self.vessels
        self.panel_buques.top3 = self.sesion_ram.top3
        self.panel_buques.cargar(ordenadas)
        bloqueo = self.panel_buques.blockSignals(True)
        self.panel_buques.marcar(self.sesion_ram.top3)
        self.panel_buques.blockSignals(bloqueo)

        categorias = preparado['categories'] if preparado else sorted({
            e.get("Category") for e in self.event_rows if e.get("Category")})
        self.combo_categoria.blockSignals(True)
        self.combo_categoria.clear()
        self.combo_categoria.addItem("(todas)")
        for c in categorias:
            self.combo_categoria.addItem(c)
        self.combo_categoria.blockSignals(False)

        rango = self._rango_datos()
        if rango[0]:
            for campo, valor in ((self.desde, rango[0]), (self.hasta, rango[1])):
                campo.blockSignals(True)
                campo.setDateTime(QtCore.QDateTime(valor))
                campo.blockSignals(False)

        self.chk_usar_fecha.blockSignals(True)
        self.chk_usar_fecha.setChecked(False)
        self.chk_usar_fecha.blockSignals(False)
        for campo in (self.lat_min,self.lat_max,self.lon_min,self.lon_max,self.campo_texto):
            campo.clear()
        self.dialogo_datos.hide()
        self._aplicar_vista(preparado['initial'],True)
        self.panel_resumen.poner(resultados, self.vessels, self.nav_rows,
                                 self.ais_rows, self.event_rows)
        self.barra_replay.habilitar(True)
        self._actualizar_botones()
        self.lbl_estado.setText(
            "Listo: %d archivo(s) procesado(s)." % len(resultados))
        self.lbl_sesion.setText('%d archivos · %s registros · Top 3 inicial · Datos locales' % (
            len(resultados),f'{len(self.nav_rows)+len(self.ais_rows)+len(self.event_rows):,}'.replace(',','.')))
        self.btn_panel_datos.setChecked(False)

    @QtCore.Slot(str)
    def _proceso_fallo(self, detalle):
        self._fin_proceso()
        QtWidgets.QMessageBox.critical(
            self, TITULO,
            "Error al procesar los archivos.\n\n%s" % detalle.strip().split("\n")[-1])

    @QtCore.Slot()
    def _proceso_cancelado(self):
        self._fin_proceso()
        self.lbl_estado.setText("Procesamiento cancelado.")

    def _combinar_buques(self, resultados):
        """Une el registro de embarcaciones de todos los archivos cargados."""
        union = {}
        for resultado in resultados:
            for clave, ficha in resultado.vessels.items():
                previa = union.get(clave)
                if previa is None:
                    union[clave] = dict(ficha)
                    continue
                previa["Positions"] = ((previa.get("Positions") or 0)
                                       + (ficha.get("Positions") or 0))
                for campo, valor in ficha.items():
                    if valor not in (None, "") and previa.get(campo) in (None, ""):
                        previa[campo] = valor
                if ficha.get("Source") == "Buque propio":
                    previa["Source"] = "Buque propio"
        buques.asignar_colores(list(union.values()))
        for ficha in union.values():
            ficha["Vessel"] = ficha.get("Vessel") or buques.etiqueta(ficha)
        return union

    # ------------------------------------------------------------------
    # Filtros
    # ------------------------------------------------------------------

    def _rango_datos(self):
        if self._rango_preparado is not None:
            return self._rango_preparado
        momentos = []
        for fuente in (self.nav_rows, self.ais_rows, self.event_rows):
            for fila in (fuente[:1] + fuente[-1:]) if fuente else []:
                m = mod_pistas.a_momento(fila.get("Timestamp_Local"))
                if m:
                    momentos.append(m)
        if not momentos:
            return (None, None)
        todos = [m for m in (mod_pistas.a_momento(f.get("Timestamp_Local"))
                             for f in self.nav_rows + self.ais_rows) if m]
        if todos:
            return (min(todos), max(todos))
        return (min(momentos), max(momentos))

    def _numero(self, campo):
        texto = campo.text().strip().replace(",", ".")
        if not texto:
            return None
        try:
            return float(texto)
        except ValueError:
            return None

    def _acepta(self, fila, es_evento, criterios):
        claves, desde, hasta, campo_fecha, lat, lon, texto, categoria = criterios

        if claves is not None:
            mmsi = fila.get("MMSI")
            if mmsi in (None, "") or str(mmsi) not in claves:
                return False

        if desde is not None or hasta is not None:
            momento = mod_pistas.a_momento(fila.get(campo_fecha))
            if momento is None:
                return False
            if desde is not None and momento < desde:
                return False
            if hasta is not None and momento > hasta:
                return False

        if lat[0] is not None or lat[1] is not None:
            valor = mod_pistas.numero(fila.get("Latitude"))
            if valor is None:
                return False
            if lat[0] is not None and valor < lat[0]:
                return False
            if lat[1] is not None and valor > lat[1]:
                return False

        if lon[0] is not None or lon[1] is not None:
            valor = mod_pistas.numero(fila.get("Longitude"))
            if valor is None:
                return False
            if lon[0] is not None and valor < lon[0]:
                return False
            if lon[1] is not None and valor > lon[1]:
                return False

        if es_evento and categoria not in (None, "(todas)"):
            if fila.get("Category") != categoria:
                return False

        if texto:
            for valor in fila.values():
                if valor is not None and texto in str(valor).lower():
                    break
            else:
                return False
        return True

    def aplicar_filtro(self, reencuadrar=False):
        if not self.resultados:
            return

        claves = self.panel_buques.seleccion()
        desde = hasta = None
        if self.chk_usar_fecha.isChecked():
            desde = self.desde.dateTime().toPython()
            hasta = self.hasta.dateTime().toPython()
        campo_fecha = "Timestamp_UTC" if self.chk_utc.isChecked() \
            else "Timestamp_Local"
        criterios = (claves, desde, hasta, campo_fecha,
                     (self._numero(self.lat_min), self._numero(self.lat_max)),
                     (self._numero(self.lon_min), self._numero(self.lon_max)),
                     self.campo_texto.text().strip().lower(),
                     self.combo_categoria.currentText())

        self._filtro_generacion += 1
        self._filtro_pendiente = (self._filtro_generacion, criterios,
                                  self.panel_escala.fuentes(),
                                  self.mapa.opciones.suavizado, bool(reencuadrar))
        if self._filtro_worker is not None:
            self._filtro_worker.requestInterruption()
        else:
            self._iniciar_filtro()

    def _iniciar_filtro(self):
        if self._filtro_pendiente is None or self.sesion_ram is None:
            return
        args = self._filtro_pendiente
        self._filtro_pendiente = None
        worker = WorkerFiltro(self.sesion_ram,*args,padre=self)
        self._filtro_worker = worker
        self.lbl_estado.setText('Preparando selección de embarcaciones…')
        worker.listo.connect(self._filtro_listo)
        worker.fallo.connect(self._filtro_fallo)
        worker.finished.connect(self._filtro_terminado)
        worker.start()

    def _filtro_listo(self,generacion,datos,reencuadrar):
        if generacion == self._filtro_generacion:
            self._aplicar_vista(datos,reencuadrar)
            self.lbl_estado.setText('Selección actualizada.')

    def _filtro_fallo(self,generacion,texto):
        if generacion == self._filtro_generacion:
            self._log.error('Filtro: %s',texto)
            self.lbl_estado.setText('No se pudo aplicar el filtro; revisa el registro.')

    def _filtro_terminado(self):
        worker = self._filtro_worker
        self._filtro_worker = None
        if worker is not None:
            worker.deleteLater()
        self._iniciar_filtro()

    def _aplicar_vista(self,datos,reencuadrar=False):
        self.nav_filtradas,self.ais_filtradas = datos['nav'],datos['ais']
        self.event_filtradas,self.buques_filtrados = datos['events'],datos['vessels']
        self.escena = datos['scene']
        self._coincidencias_seleccion = {}
        self.refrescar_tablas()
        self.panel_escala.cargar(self.escena,self.vessels,self.sesion_ram.ordenadas,
                                 reencuadrar=bool(reencuadrar))
        self.barra_replay.habilitar(bool(self.escena.pistas))
        self.panel_bitacora.limpiar()
        self._actualizar_estado()
        self._aplicar_seleccion_a_tablas(desplazar=True)

    def refrescar_tablas(self):
        self._tablas_pendientes = {'nav','ais','eventos','buques'}
        self._refrescar_tabla_visible()

    def _refrescar_tabla_visible(self):
        tablas = (('nav',self.tabla_nav,self.nav_filtradas),
                  ('ais',self.tabla_ais,self.ais_filtradas),
                  ('eventos',self.tabla_eventos,self.event_filtradas),
                  ('buques',self.tabla_buques,self.buques_filtrados))
        for clave,tabla,filas in tablas:
            if clave in self._tablas_pendientes and tabla.isVisible():
                tabla.poner_paginado(filas,self.limite_tablas)
                self._tablas_pendientes.discard(clave)

    def limpiar_filtro(self):
        self.panel_buques.marcar(self.sesion_ram.top3 if self.sesion_ram else ())
        for campo in (self.lat_min, self.lat_max, self.lon_min, self.lon_max):
            campo.clear()
        self.campo_texto.clear()
        self.combo_categoria.blockSignals(True)
        self.combo_categoria.setCurrentIndex(0)
        self.combo_categoria.blockSignals(False)
        self.chk_usar_fecha.blockSignals(True)
        self.chk_usar_fecha.setChecked(False)
        self.chk_usar_fecha.blockSignals(False)
        self.chk_utc.setChecked(False)
        self.aplicar_filtro(reencuadrar=True)

    def _todo_el_registro(self):
        rango = self._rango_datos()
        if not rango[0]:
            return
        self.desde.setDateTime(QtCore.QDateTime(rango[0]))
        self.hasta.setDateTime(QtCore.QDateTime(
            rango[1] + timedelta(seconds=1)))
        self.chk_usar_fecha.setChecked(True)
        self.aplicar_filtro()

    def _actualizar_estado(self):
        if not self.resultados:
            return
        def par(a, b):
            return "%s de %s" % (f"{a:,}".replace(",", " "),
                                 f"{b:,}".replace(",", " "))
        valores = {
            "buques": par(len(self.buques_filtrados), len(self.vessels)),
            "nav": par(len(self.nav_filtradas), len(self.nav_rows)),
            "ais": par(len(self.ais_filtradas), len(self.ais_rows)),
            "bitacora": par(len(self.event_filtradas), len(self.event_rows)),
        }
        for clave, (etiqueta, titulo) in self.contadores.items():
            etiqueta.setText("%s: %s" % (titulo, valores[clave]))

    def _actualizar_botones(self):
        hay_datos = bool(self.resultados)
        self.btn_exportar.setEnabled(hay_datos and self._export_worker is None)
        self.btn_exportar_filtro.setEnabled(hay_datos and self._export_worker is None)
        self.btn_procesar.setEnabled(bool(self.zona_archivos.rutas()))

    # ------------------------------------------------------------------
    # Mapa
    # ------------------------------------------------------------------

    def _fondo(self, tipo):
        nombres = teselas.nombres()
        if tipo == "Sin":
            nombre = teselas.SIN_FONDO
        elif tipo == "Satélite":
            nombre = next((n for n in nombres if "Satélite" in n),
                          teselas.SIN_FONDO)
        else:
            nombre = next((n for n in nombres if "Calles" in n),
                          teselas.SIN_FONDO)
        self.mapa.fijar_fondo(nombre, self.chk_atenuar.isChecked())

    def _suavizado(self, _indice):
        """
        Cambia el suavizado VISUAL de la trayectoria.

        Solo afecta a lo que se dibuja en esta carta y a los videos que salgan
        de ella. Ni los CSV ni la tabla de navegacion ni la bitacora cambian.
        """
        ventana = self.combo_suave.currentData()
        self.mapa.opciones.suavizado = mod_suave.Ajuste(
            ventana, orientacion=self.combo_orient.currentData())
        self.mapa.update()
        self.statusBar().showMessage(
            mod_suave.resumen(self.escena.pistas if self.escena else [],
                              self.mapa.opciones.suavizado), 8000)

    def _alternar_rotulos(self, _activo=None):
        """Velocidad y rumbo junto al nombre. Solo cambia lo que se escribe."""
        self.mapa.opciones.velocidad = self.chk_velocidad.isChecked()
        self.mapa.opciones.rumbo = self.chk_rumbo.isChecked()
        self.mapa.update()

    def _alternar_nombres(self, activo):
        self.mapa.opciones.rotulos = activo
        self.mapa.update()

    def _zoom(self, factor):
        self.mapa.vista.acercar(factor)
        self.mapa._auto_ajuste = False
        self.mapa._invalidar_fondo()
        self.mapa.update()

    def _detener_replay(self):
        self.mapa.detener()
        self.mapa.ir_a(self.escena.t_min)

    @QtCore.Slot(object, int)
    def _punto_del_mapa(self, pista, indice):
        self.panel_bitacora.mostrar(pista, indice, self.escena)
        if self._sincronizando:
            return
        from .seleccion import Seleccion
        sel = Seleccion.desde_fila(pista.filas[indice], origen="mapa",
                                   pista=pista, indice=indice)
        if sel is not None:
            instante = self.mapa.seleccion_instante or {}
            sel.estimada = instante.get('estimada',False)
            sel.entre = instante.get('entre')
            momento = instante.get('momento')
            sel.instante_mapa = momento.isoformat(sep=' ',timespec='milliseconds') if momento else None
            self.fijar_seleccion(sel, desplazar=True)

    @QtCore.Slot(object)
    def _tiempo_del_mapa(self, momento):
        self.barra_replay.poner_reloj(momento)
        self.barra_replay.poner_fraccion(self.mapa.fraccion_actual())

    @QtCore.Slot(object)
    def _destacar_buque(self, clave):
        self.mapa.destacar(clave)

    @QtCore.Slot(object)
    def _fila_tabla(self, fila):
        if self._sincronizando:
            return
        from .seleccion import Seleccion
        sel = Seleccion.desde_fila(fila, origen="tabla")
        if sel is not None:
            self.fijar_seleccion(sel, desplazar=False)

    @QtCore.Slot(object)
    def _fila_al_mapa(self, fila):
        from .seleccion import Seleccion
        self.pestanas.setCurrentIndex(0)
        sel = Seleccion.desde_fila(fila, origen="tabla")
        self.mapa.seleccionar_fila(fila, centrar=True)
        if sel is not None:
            self.fijar_seleccion(sel,desplazar=True)
        if self.mapa.seleccion:
            pista, i = self.mapa.seleccion
            self.panel_bitacora.mostrar(pista, i, self.escena)
            self._refrescar_tabla_visible()
        self._aplicar_seleccion_a_tablas(desplazar=True)

    @QtCore.Slot(object)
    def _solo_este_buque(self, ficha):
        mmsi = ficha.get("MMSI")
        if mmsi not in (None, ""):
            self.panel_buques.marcar({str(mmsi)})
            self.pestanas.setCurrentIndex(0)

    # ------------------------------------------------------------------
    # Exportacion
    # ------------------------------------------------------------------

    def _carpeta_salida(self):
        carpeta = self.campo_salida.text().strip()
        if not carpeta:
            carpeta = recursos.carpeta_salida_por_defecto()
            self.campo_salida.setText(carpeta)
        return carpeta

    def _elegir_salida(self):
        carpeta = QtWidgets.QFileDialog.getExistingDirectory(
            self, "Carpeta de salida", self._carpeta_salida())
        if carpeta:
            self.campo_salida.setText(carpeta)

    def _prefijo(self):
        from processing.export import _safe
        if len(self.resultados) == 1:
            nombre = (self.resultados[0].metadata or {}).get("Vessel_Name")
            if nombre:
                return _safe(nombre.replace(" ", "_")).replace('\x00','')
            return _safe(self.resultados[0].transit_id).replace('\x00','')
        return "SafePilot"

    def exportar_todo(self):
        if self.resultados and self._export_worker is None:
            self._iniciar_exportacion(WorkerExportacion(self._carpeta_salida(),
                tuple(self.resultados),self._prefijo(),self.chk_unico.isChecked(),padre=self))

    def exportar_filtrado(self):
        if not self.resultados or self._export_worker is not None:
            return
        marca=datetime.now().strftime('%Y%m%d_%H%M%S')
        base=self._prefijo()
        jobs=[('%s_%s_filtrado_%s.csv' % (base,name,marca),cols,rows)
              for name,cols,rows in (('NavigationData',NAV_COLUMNS,self.nav_filtradas),
                                    ('AISTraffic',AIS_COLUMNS,self.ais_filtradas),
                                    ('VesselMetadata',VESSEL_COLUMNS,self.buques_filtrados),
                                    ('EventLog',EVENT_COLUMNS,self.event_filtradas))]
        self._iniciar_exportacion(WorkerExportacion(self._carpeta_salida(),jobs=jobs,padre=self))

    def _iniciar_exportacion(self,worker):
        self._export_worker=worker
        self.btn_exportar.setEnabled(False)
        self.btn_exportar_filtro.setEnabled(False)
        self.lbl_estado.setText('Exportando los CSV... Puedes seguir usando el mapa.')
        worker.listo.connect(self._exportacion_lista)
        worker.fallo.connect(self._error_escritura)
        worker.finished.connect(self._exportacion_fin)
        worker.start()

    def _exportacion_lista(self,rutas):
        self.lbl_estado.setText('Exportacion terminada: %d CSV.' % len(rutas))
        QtWidgets.QMessageBox.information(self,TITULO,
            'Archivos generados:\n\n'+'\n'.join(os.path.basename(r) for r in rutas))

    def _exportacion_fin(self):
        worker=self._export_worker
        self._export_worker=None
        if worker is not None:
            worker.deleteLater()
        self._actualizar_botones()

    def _error_escritura(self, err):
        self._log.error("Error escribiendo CSV: %s", err)
        QtWidgets.QMessageBox.critical(
            self, TITULO,
            "No se pudieron escribir los archivos.\n\n%s\n\nComprueba que la "
            "carpeta existe y que tienes permisos de escritura." % err)

    def abrir_salida(self):
        carpeta = self._carpeta_salida()
        if not os.path.isdir(carpeta):
            try:
                os.makedirs(carpeta, exist_ok=True)
            except OSError as err:
                self._error_escritura(err)
                return
        if sys.platform.startswith("win"):
            try:
                subprocess.Popen(["explorer", os.path.normpath(carpeta)])
                return
            except Exception:
                pass
        QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(carpeta))

    # ------------------------------------------------------------------
    # Video, ayuda y cierre
    # ------------------------------------------------------------------

    def generar_video(self):
        if self.escena.vacia():
            QtWidgets.QMessageBox.information(
                self, TITULO,
                "Primero procesa un archivo: no hay recorrido que exportar.")
            return
        self.mapa.detener()
        contexto = {
            "destacada": self.panel_buques.destacada(),
            "fondo": (self.mapa.nombre_fondo()
                      if self.mapa.nombre_fondo() != teselas.SIN_FONDO else ""),
            "atenuar": self.chk_atenuar.isChecked(),
            "tamano_mapa": (self.mapa.width(), self.mapa.height()),
            "velocidad": self.barra_replay.velocidad(),
            "vista_actual": (self.mapa.vista.mx, self.mapa.vista.my,
                             self.mapa.vista.escala, self.mapa.vista.ancho,
                             self.mapa.vista.alto),
            "suavizado": self.mapa.opciones.suavizado,
            "mostrar_velocidad": self.chk_velocidad.isChecked(),
            "rumbo": self.chk_rumbo.isChecked(),
            "series": dict(self.mapa.opciones.series),
            "rango_filtrado": ((self.desde.dateTime().toPython(),
                                self.hasta.dateTime().toPython())
                               if self.chk_usar_fecha.isChecked() else None),
        }
        DialogoVideo(self.escena, contexto, self).exec()

    def generar_video_escala(self):
        """Genera el video desde la pestaña «Buque a escala»."""
        if self.escena.vacia():
            QtWidgets.QMessageBox.information(
                self, TITULO,
                "Primero procesa un archivo: no hay recorrido que exportar.")
            return
        self.panel_escala.detener()
        contexto = self.panel_escala.contexto_video()
        contexto["rango_filtrado"] = ((self.desde.dateTime().toPython(),
                                       self.hasta.dateTime().toPython())
                                      if self.chk_usar_fecha.isChecked()
                                      else None)
        DialogoVideo(self.escena, contexto, self).exec()

    @QtCore.Slot(object)
    def _buques_desde_escala(self, claves):
        # El panel de buques es compartido: no volver a marcarlo ni repintarlo.
        if not self._sincronizando:
            self.aplicar_filtro()

    @QtCore.Slot(int)
    def _cambio_pestana(self, indice):
        """
        Solo reproduce la pestaña visible, y REAPLICA la seleccion.

        Lo segundo es lo que faltaba: al abrir una pestaña de datos hay que
        volver a buscar el registro seleccionado y desplazar hasta el. Antes
        se seleccionaba en una tabla oculta y el desplazamiento no llegaba a
        aplicarse nunca.
        """
        if indice != 0:
            self.mapa.detener()
        self._refrescar_tabla_visible()
        self._aplicar_seleccion_a_tablas(desplazar=True)

    # ------------------------------------------------------------------
    # Seleccion central
    # ------------------------------------------------------------------

    def _tablas_de_datos(self):
        return (self.tabla_nav, self.tabla_ais, self.tabla_eventos)

    def fijar_seleccion(self, sel, desplazar=True):
        """
        Unica puerta de entrada de la seleccion: la guarda y la reparte.

        Todas las vistas leen de aqui, asi que no pueden discrepar. El
        guardia '_sincronizando' evita que el eco de una vista vuelva a
        disparar a la otra y se monte un bucle.
        """
        if sel is None or self._sincronizando:
            return
        self._sincronizando = True
        try:
            self.seleccion = sel
            self._coincidencias_seleccion = {}
            self._aplicar_seleccion_a_tablas(desplazar=desplazar)
            if sel.origen != "mapa" and sel.fila is not None:
                self.mapa.seleccionar_fila(sel.fila)
            if self.mapa.seleccion:
                pista, i = self.mapa.seleccion
                if sel.origen != 'mapa':
                    self.panel_escala._punto_del_mapa(pista,i)
                self.panel_bitacora.mostrar(pista, i, self.escena)
            self.lbl_estado.setText("Seleccionado: %s" % sel.descripcion())
        finally:
            self._sincronizando = False

    def _aplicar_seleccion_a_tablas(self, desplazar=False):
        sel = getattr(self, "seleccion", None)
        if sel is None or not sel.clave:
            return
        from .correspondencia import muestra_relacionada
        for tipo, tabla in (('nav',self.tabla_nav),('ais',self.tabla_ais),('eventos',self.tabla_eventos)):
            if not tabla.isVisible():
                continue
            cache = getattr(self,'_coincidencias_seleccion',{})
            if tipo not in cache:
                cache[tipo] = muestra_relacionada(self.escena,sel,tipo)
                self._coincidencias_seleccion = cache
            fila, detalle = cache[tipo]
            if fila is not None and tabla.seleccionar(fila,desplazar=desplazar):
                indice = tabla.vista.selectionModel().selectedRows()[0].row()
                numero = tabla.modelo.headerData(indice,QtCore.Qt.Vertical,QtCore.Qt.DisplayRole)
                texto = 'MMSI %s · Instante del mapa: %s · Fila %s · %s' % (
                    sel.mmsi,sel.instante_mapa or sel.instante,numero,detalle)
                if fila.get('Row_Index') is not None:
                    texto += ' · Row_Index %s' % fila['Row_Index']
                if fila.get('Line_No') is not None:
                    texto += ' · Línea %s' % fila['Line_No']
                if fila.get('File_Name'):
                    texto += ' · '+fila['File_Name']
                if sel.estimada:
                    texto += ' · Posición interpolada; se resalta una muestra real.'
                if tabla.busqueda_despejada:
                    texto += ' · Búsqueda de esta tabla despejada para mostrar la fila.'
                tabla.mostrar_seleccion(texto)
                self.lbl_estado.setText(texto)
            else:
                tabla.limpiar_seleccion()
                tabla.mostrar_seleccion('MMSI %s · %s' % (sel.mmsi,
                    detalle if fila is None else 'La muestra está fuera de los filtros actuales.'))
        if self.tabla_buques.isVisible():
            ficha = next((f for f in self.buques_filtrados if str(f.get('MMSI') or '') == sel.mmsi),None)
            if ficha is not None and self.tabla_buques.seleccionar(ficha,desplazar):
                self.tabla_buques.mostrar_seleccion('Ficha del buque MMSI %s · Instante del mapa: %s' % (
                    sel.mmsi,sel.instante_mapa or sel.instante))
            else:
                self.tabla_buques.limpiar_seleccion()
                self.tabla_buques.mostrar_seleccion('La ficha del MMSI %s no aparece con los filtros actuales.' % sel.mmsi)

    def pregrabar_mapa(self):
        """Abre el pregrabado del mapa base para trabajar sin conexion."""
        from .dialogs.dialogo_mapa_local import DialogoMapaLocal
        puntos = []
        for fuente in (self.nav_filtradas, self.ais_filtradas):
            for f in fuente:
                lat, lon = f.get("Latitude"), f.get("Longitude")
                if lat is not None and lon is not None:
                    try:
                        puntos.append((float(lat), float(lon)))
                    except (TypeError, ValueError):
                        pass
        nombre = self.mapa.nombre_fondo()
        DialogoMapaLocal(self, puntos, nombre).exec()

    def mostrar_ayuda(self):
        DialogoAyuda(self).exec()

    def mostrar_config(self):
        from .diseno import configurar_memoria
        configurar_memoria(self)

    def closeEvent(self, evento):
        if self._export_worker is not None and self._export_worker.isRunning():
            self._export_worker.requestInterruption()
            evento.ignore()
            QtCore.QTimer.singleShot(150,self.close)
            return
        self._filtro_pendiente = None
        if self._filtro_worker is not None and self._filtro_worker.isRunning():
            self._filtro_worker.requestInterruption()
            if not self._filtro_worker.wait(100):
                evento.ignore()
                QtCore.QTimer.singleShot(150,self.close)
                return
        importador = self.panel_escala._importador_mapa
        if importador is not None and importador.isRunning():
            evento.ignore()
            self.lbl_estado.setText('Cerrando: esperando la copia del mapa local…')
            QtCore.QTimer.singleShot(200, self.close)
            return
        if self.worker is not None and self.worker.isRunning():
            self.worker.cancelar()
            if not self.worker.wait(150):
                evento.ignore()
                self.lbl_estado.setText('Cerrando: esperando la cancelación del proceso…')
                QtCore.QTimer.singleShot(200, self.close)
                return
        self.mapa.detener()
        self.mapa._espera_fondo.stop()
        if not self.mapa._servicio.detener():
            evento.ignore()
            QtCore.QTimer.singleShot(200, self.close)
            return
        self.panel_escala.detener()
        super().closeEvent(evento)
