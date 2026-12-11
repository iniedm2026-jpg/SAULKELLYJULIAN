# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Pestaña «Mapa de Navegación».

Es la misma experiencia de visualización que la pestaña original —mismo mapa,
mismos controles, mismos colores, misma reproducción y la misma generación de
vídeo—, con una única diferencia: cada embarcación se dibuja como el polígono
de su casco a escala geográfica real en vez de como un punto.

No duplica lógica: reutiliza los mismos componentes que la pestaña original
(PanelBuques, WidgetMapa, BarraReproduccion) y la misma Escena ya construida
por la ventana principal. Lo único propio es la capa de representación
(`modo_buque="casco"`) y el panel de dimensiones.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from mapview import suavizado as mod_suave
from mapview import teselas
from mapview.widget_mapa import WidgetMapa

from .. import theme
from .barra_reproduccion import BarraReproduccion
from .comunes import icono
from .panel_bitacora import PanelBitacora
from .panel_buques import PanelBuques
from .panel_dimensiones import PanelDimensiones


class _ImportarMapa(QtCore.QThread):
    listo = QtCore.Signal(object)
    fallo = QtCore.Signal(str)

    def __init__(self, ruta, padre):
        super().__init__(padre)
        self.ruta = ruta

    def run(self):
        from processing import teselas_locales
        try:
            self.listo.emit(teselas_locales.instalar(self.ruta))
        except Exception as err:
            self.fallo.emit(str(err))


class PanelEscala(QtWidgets.QWidget):

    video_pedido = QtCore.Signal()
    seleccion_buques = QtCore.Signal(object)     # set de claves o None
    fuentes_cambiadas = QtCore.Signal(object)    # set con "PPU" y/o "AIS"
    mapa_local_pedido = QtCore.Signal()

    def __init__(self, padre=None):
        super().__init__(padre)
        self.escena = None
        self.fichas = {}
        self._sincronizando = False
        self._importador_mapa = None
        self._registro_cargado = None
        self._fuente_preferida = {}

        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(10, 10, 10, 10)
        raiz.setSpacing(8)

        division = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        self.division = division
        self._tamanos_previos = None

        self.panel_buques = PanelBuques()
        division.addWidget(self.panel_buques)

        centro = QtWidgets.QWidget()
        centro_v = QtWidgets.QVBoxLayout(centro)
        centro_v.setContentsMargins(0, 0, 0, 0)
        centro_v.setSpacing(8)
        centro_v.addLayout(self._barra_mapa())

        self.mapa = WidgetMapa(modo_buque="casco")
        centro_v.addWidget(self.mapa, 1)
        division.addWidget(centro)

        # Panel derecho: los datos del buque y la bitacora del instante, en
        # pestañas. Antes la bitacora vivia en la pestaña que se retiro.
        self.derecha = QtWidgets.QTabWidget()
        self.panel_dimensiones = PanelDimensiones()
        self.panel_bitacora = PanelBitacora()
        self.derecha.addTab(self.panel_dimensiones, "Buque")
        self.derecha.addTab(self.panel_bitacora, "Bitácora")
        division.addWidget(self.derecha)

        division.setStretchFactor(0, 0)
        division.setStretchFactor(1, 1)
        division.setStretchFactor(2, 0)
        division.setSizes([250, 860, 380])
        seguimiento = QtWidgets.QHBoxLayout()
        seguimiento.setSpacing(8)
        seguimiento.addWidget(QtWidgets.QLabel('Buque a seguir:'))
        self.combo_seguido = QtWidgets.QComboBox()
        self.combo_seguido.setMinimumWidth(190)
        self.combo_seguido.setMaximumWidth(300)
        self.combo_seguido.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.combo_seguido.setMinimumContentsLength(22)
        seguimiento.addWidget(self.combo_seguido,1)
        self.combo_fuente_seguida = QtWidgets.QComboBox()
        self.combo_fuente_seguida.setFixedWidth(135)
        self.combo_fuente_seguida.setToolTip('Una sola fuente representa este buque en el mapa y durante el seguimiento. Las demás muestras siguen disponibles en las tablas.')
        seguimiento.addWidget(self.combo_fuente_seguida)
        self.chk_seguir.setText('Seguir cámara')
        seguimiento.addWidget(self.chk_seguir)
        self.btn_centrar_buque = QtWidgets.QPushButton('Centrar buque')
        seguimiento.addWidget(self.btn_centrar_buque)
        self.btn_seguir_reproducir = QtWidgets.QPushButton('Seguir y reproducir')
        self.btn_seguir_reproducir.setObjectName('primario')
        seguimiento.addWidget(self.btn_seguir_reproducir)
        self.btn_centrar.setText('Ver recorrido')
        seguimiento.addWidget(self.btn_centrar)
        raiz.addLayout(seguimiento)
        raiz.addWidget(division, 1)

        self.barra_replay = BarraReproduccion()
        raiz.addWidget(self.barra_replay)
        self.lbl_seguimiento = QtWidgets.QLabel('Selecciona un buque para seguir su movimiento.')
        self.lbl_seguimiento.setStyleSheet('color: #315c7c; font-size: 11px;')
        raiz.addWidget(self.lbl_seguimiento)

        self._conectar()
        self._habilitar_seguimiento(False)
        from mapview import mapa_incluido
        if mapa_incluido.disponible():
            self.btn_fondo_mapa.setChecked(True)
            self.mapa.fijar_fondo(mapa_incluido.NOMBRE,False)
        for control in (self.btn_cargar_mapa,self.btn_pregrabar,self.chk_local,self.btn_fondo_sat):
            control.setVisible(False)
        from processing import teselas_locales
        if not mapa_incluido.disponible() and teselas_locales.buscar('Local_Map') is not None:
            self.btn_fondo_mapa.setChecked(True)
            self.mapa.fijar_fondo('Mapa local incluido', self.chk_atenuar.isChecked())

        from ..diseno import modernizar_panel
        modernizar_panel(self)

    # ------------------------------------------------------------------

    def _barra_mapa(self):
        fila = QtWidgets.QHBoxLayout()
        fila.setSpacing(8)

        # --- fuentes -------------------------------------------------
        # PPU y AIS son mediciones distintas del mismo transito. Se eligen por
        # separado y nunca se dibujan como una sola señal continua: cada una
        # tiene su propia trayectoria.
        self.chk_ppu = QtWidgets.QCheckBox("PPU")
        self.chk_ppu.setChecked(True)
        self.chk_ppu.setToolTip(
            "Pilot Portable Unit: el GNSS del propio equipo y el mismo dato "
            "redistribuido por el sistema de tierra. Trazo continuo.")
        self.chk_ais = QtWidgets.QCheckBox("AIS")
        self.chk_ais.setChecked(True)
        self.chk_ais.setToolTip(
            "Automatic Identification System: lo que emite cada buque. "
            "Trazo discontinuo.")
        fila.addWidget(QtWidgets.QLabel("Fuente:"))
        fila.addWidget(self.chk_ppu)
        fila.addWidget(self.chk_ais)
        fila.addSpacing(12)

        self.btn_fondo_sat = QtWidgets.QPushButton("Satélite")
        self.btn_fondo_mapa = QtWidgets.QPushButton("Mapa")
        self.btn_fondo_sin = QtWidgets.QPushButton("Sin fondo")
        grupo = QtWidgets.QButtonGroup(self)
        grupo.setExclusive(True)
        for boton in (self.btn_fondo_sat, self.btn_fondo_mapa, self.btn_fondo_sin):
            boton.setCheckable(True)
            boton.setCursor(QtCore.Qt.PointingHandCursor)
            grupo.addButton(boton)
            fila.addWidget(boton)
        self.btn_fondo_sin.setChecked(True)
        self._grupo_fondo = grupo

        self.chk_local = QtWidgets.QCheckBox("Mapa local")
        self.chk_local.setChecked(True)
        self.chk_local.setToolTip(
            "Trabaja sólo con el mapa ya pregrabado en disco: no pide nada a "
            "la red mientras usas el mapa. Pregraba el área con el botón de "
            "al lado.")
        fila.addWidget(self.chk_local)
        self.btn_pregrabar = QtWidgets.QPushButton("Pregrabar…")
        self.btn_pregrabar.setToolTip(
            "Descarga una vez el corredor de los tránsitos cargados para "
            "poder trabajar sin conexión")
        fila.addWidget(self.btn_pregrabar)
        self.btn_cargar_mapa = QtWidgets.QPushButton("Cargar mapa…")
        self.btn_cargar_mapa.setToolTip("Incorporar cartografia raster MBTiles del equipo")
        fila.addWidget(self.btn_cargar_mapa)
        fila.addSpacing(8)

        self.chk_atenuar = QtWidgets.QCheckBox("Atenuar")
        self.chk_atenuar.setChecked(True)
        fila.addWidget(self.chk_atenuar)

        self.chk_nombres = QtWidgets.QCheckBox("Nombres sobre el mapa")
        self.chk_nombres.setChecked(True)
        fila.addWidget(self.chk_nombres)
        self.chk_velocidad = QtWidgets.QCheckBox("Velocidad")
        self.chk_velocidad.setToolTip(
            "Escribe la velocidad sobre el fondo (SOG_kn) junto a la embarcación")
        fila.addWidget(self.chk_velocidad)
        self.chk_rumbo = QtWidgets.QCheckBox("Heading")
        self.chk_rumbo.setToolTip(
            "Escribe el rumbo junto a la embarcación. Es el mismo con el que se orienta el casco, así que el número y el buque dibujado nunca se contradicen")
        fila.addWidget(self.chk_rumbo)

        self.chk_gps = QtWidgets.QCheckBox("Punto de la PPU")
        self.chk_gps.setChecked(True)
        self.chk_gps.setToolTip(
            "Marca dentro del casco el punto al que corresponde la posición "
            "registrada, que es la antena de la PPU (Pilot Portable Unit)")
        fila.addWidget(self.chk_gps)

        fila.addSpacing(10)
        self.chk_casco = QtWidgets.QCheckBox("Casco a escala")
        self.chk_casco.setChecked(True)
        self.chk_casco.setToolTip(
            "Desactívalo para ver aquí la representación por puntos, igual "
            "que en la pestaña de la visualización actual")
        fila.addWidget(self.chk_casco)

        self.chk_montaje = QtWidgets.QCheckBox("Corregir montaje del compás")
        self.chk_montaje.setChecked(True)
        self.chk_montaje.setToolTip(
            "El log declara en headingOffset que el compás de doble antena "
            "va montado girado respecto al eje del buque. Activado dibuja "
            "el rumbo del buque; desactivado, el dato crudo del sensor.")
        fila.addWidget(self.chk_montaje)

        fila.addSpacing(10)
        fila.addWidget(QtWidgets.QLabel("Suavizar trayectoria:"))
        self.combo_suave = QtWidgets.QComboBox()
        for nombre, ventana in mod_suave.NIVELES:
            self.combo_suave.addItem(
                nombre if ventana <= 0 else "%s (%.0f s)" % (nombre, ventana),
                ventana)
        self.combo_suave.setCurrentIndex(mod_suave.NIVEL_POR_OMISION)
        self.combo_suave.setToolTip(mod_suave.ayuda())
        fila.addWidget(self.combo_suave)

        fila.addSpacing(10)
        fila.addWidget(QtWidgets.QLabel("Casco:"))
        self.combo_orient = QtWidgets.QComboBox()
        for nombre, modo in mod_suave.ORIENTACIONES:
            self.combo_orient.addItem(nombre, modo)
        self.combo_orient.setCurrentIndex(
            [m for _, m in mod_suave.ORIENTACIONES].index(
                mod_suave.ORIENTACION_POR_OMISION))
        self.combo_orient.setToolTip(mod_suave.ayuda_orientacion())
        fila.addWidget(self.combo_orient)

        fila.addStretch(1)
        self.btn_centrar = QtWidgets.QPushButton("  Centrar mapa")
        self.btn_centrar.setIcon(icono("mapa"))
        fila.addWidget(self.btn_centrar)
        self.chk_seguir = QtWidgets.QCheckBox("Seguir buque")
        self.chk_seguir.setToolTip(
            "La cámara acompaña a la embarcación durante la reproducción. "
            "Si mueves el mapa a mano, el seguimiento se suspende solo; "
            "vuelve a activarse con esta casilla.")
        fila.addWidget(self.chk_seguir)

        self.btn_ampliar = QtWidgets.QPushButton("  Ampliar mapa")
        self.btn_ampliar.setCheckable(True)
        self.btn_ampliar.setIcon(icono("mapa"))
        self.btn_ampliar.setToolTip(
            "Ocupa toda la pestaña con el mapa. Es el MISMO mapa: conserva "
            "centro, zoom, capas, selección e instante de reproducción.")
        fila.addWidget(self.btn_ampliar)
        self.btn_mas = QtWidgets.QPushButton("+")
        self.btn_menos = QtWidgets.QPushButton("−")
        for boton in (self.btn_mas, self.btn_menos):
            boton.setFixedWidth(34)
            fila.addWidget(boton)
        # Los controles originales quedaban comprimidos hasta perder su
        # texto en pantallas de 1366/1400 px. Dos filas y un menu mantienen
        # accesibles las capas sin aumentar el ancho minimo del mapa.
        while fila.count():
            elemento = fila.takeAt(0)
            widget = elemento.widget()
            if isinstance(widget, QtWidgets.QLabel):
                widget.deleteLater()
        arriba = QtWidgets.QHBoxLayout()
        arriba.setSpacing(6)
        for widget in (self.btn_fondo_sat, self.btn_fondo_mapa,
                       self.btn_fondo_sin, self.chk_local,
                       self.btn_pregrabar, self.btn_cargar_mapa):
            arriba.addWidget(widget)
        arriba.addStretch(1)
        menu = QtWidgets.QMenu(self)
        self._menu_capas = menu
        self._acciones_capas = []
        self.chk_leyenda_detallada = QtWidgets.QCheckBox('Leyenda con cada fuente')
        for widget in (self.chk_ppu, self.chk_ais, self.chk_atenuar,
                       self.chk_nombres, self.chk_velocidad, self.chk_rumbo,
                       self.chk_gps, self.chk_casco, self.chk_montaje,self.chk_leyenda_detallada):
            # Acciones nativas: no transferir repetidamente la propiedad de
            # QCheckBox a QWidgetAction durante la reconstrucción del panel.
            widget.setParent(self)
            widget.hide()
            accion = QtGui.QAction(widget.text(), menu)
            accion.setCheckable(True)
            accion.setChecked(widget.isChecked())
            accion.toggled.connect(widget.setChecked)
            widget.toggled.connect(accion.setChecked)
            self._acciones_capas.append(accion)
            menu.addAction(accion)
        self.btn_opciones_mapa = QtWidgets.QToolButton(self)
        self.btn_opciones_mapa.setText('Capas y rótulos')
        self.btn_opciones_mapa.setMenu(menu)
        self.btn_opciones_mapa.setPopupMode(QtWidgets.QToolButton.InstantPopup)
        abajo = QtWidgets.QHBoxLayout()
        abajo.setSpacing(6)
        self.combo_suave.setToolTip('Suavizar trayectoria')
        self.combo_orient.setToolTip('Orientacion del casco')
        for widget in (self.btn_opciones_mapa, self.combo_suave,
                       self.combo_orient, self.btn_ampliar,
                       self.btn_mas, self.btn_menos):
            abajo.addWidget(widget)
        abajo.addStretch(1)
        contenedor = QtWidgets.QVBoxLayout()
        contenedor.setSpacing(5)
        contenedor.addLayout(arriba)
        contenedor.addLayout(abajo)
        return contenedor

    def _conectar(self):
        self.btn_fondo_sat.clicked.connect(lambda: self._fondo("Satélite"))
        self.btn_fondo_mapa.clicked.connect(lambda: self._fondo("Mapa"))
        self.btn_fondo_sin.clicked.connect(lambda: self._fondo("Sin"))
        self.chk_atenuar.toggled.connect(
            lambda _: self.mapa.fijar_fondo(self.mapa.nombre_fondo(),
                                            self.chk_atenuar.isChecked()))
        self.chk_nombres.toggled.connect(self._alternar_nombres)
        self.chk_velocidad.toggled.connect(self._alternar_rotulos)
        self.chk_rumbo.toggled.connect(self._alternar_rotulos)
        self.chk_gps.toggled.connect(self._alternar_gps)
        self.chk_casco.toggled.connect(self._alternar_casco)
        self.chk_montaje.toggled.connect(self._alternar_montaje)
        self.chk_leyenda_detallada.toggled.connect(self._leyenda_detallada)
        self.combo_suave.currentIndexChanged.connect(self._suavizado)
        self.combo_orient.currentIndexChanged.connect(self._suavizado)
        self.chk_ppu.toggled.connect(self._fuentes)
        self.chk_ais.toggled.connect(self._fuentes)
        self.btn_ampliar.toggled.connect(self._ampliar)
        self.chk_seguir.toggled.connect(self.mapa.fijar_seguir)
        self.chk_local.toggled.connect(self._modo_local)
        self.btn_pregrabar.clicked.connect(self.mapa_local_pedido.emit)
        self.btn_cargar_mapa.clicked.connect(self._cargar_mapa_local)
        # Si el usuario mueve el mapa, el propio widget avisa de que ha
        # dejado de seguir y la casilla se destilda sola.
        self.mapa.seguimiento_cambiado.connect(self._seguimiento_externo)
        self.btn_centrar.clicked.connect(self.mapa.ajustar)
        self.btn_centrar_buque.clicked.connect(self._centrar_buque)
        self.btn_seguir_reproducir.clicked.connect(self._seguir_reproducir)
        self.combo_seguido.currentIndexChanged.connect(self._cambiar_seguido)
        self.combo_fuente_seguida.currentIndexChanged.connect(self._cambiar_fuente_seguida)
        self.btn_mas.clicked.connect(lambda: self._zoom(1.4))
        self.btn_menos.clicked.connect(lambda: self._zoom(1 / 1.4))

        self.panel_buques.seleccion_cambiada.connect(self.seleccion_buques)
        self.panel_buques.buque_destacado.connect(self._destacar)

        self.mapa.punto_seleccionado.connect(self._punto_del_mapa)
        self.mapa.tiempo_cambiado.connect(self._tiempo)
        self.mapa.reproduccion_cambiada.connect(self.barra_replay.poner_estado)

        self.barra_replay.reproducir.connect(self.mapa.reproducir)
        self.barra_replay.pausar.connect(self.mapa.detener)
        self.barra_replay.detener.connect(self._detener)
        self.barra_replay.ir_al_inicio.connect(
            lambda: self.mapa.ir_a(self.mapa.rango_visible()[0]))
        self.barra_replay.ir_al_final.connect(
            lambda: self.mapa.ir_a(self.mapa.rango_visible()[1]))
        self.barra_replay.fraccion_pedida.connect(self.mapa.ir_a_fraccion)
        self.barra_replay.velocidad_cambiada.connect(self.mapa.fijar_velocidad)
        self.barra_replay.estela_cambiada.connect(self.mapa.fijar_estela)
        self.barra_replay.video_pedido.connect(self.video_pedido)

        self.mapa.fijar_velocidad(self.barra_replay.velocidad())
        self.mapa.fijar_estela(self.barra_replay.estela())
        self.barra_replay.habilitar(False)

    # ------------------------------------------------------------------
    # API que usa la ventana principal
    # ------------------------------------------------------------------

    def cargar(self, escena, fichas, ordenadas, reencuadrar=False):
        """Recibe la MISMA escena y el mismo registro que la pestaña original."""
        conservar = fichas is self._registro_cargado and self.escena is not None
        self._registro_cargado = fichas
        self.escena = escena
        if fichas is not self.fichas:
            self.fichas = fichas or {}
            self.panel_buques.cargar(ordenadas)
        self.mapa.fijar_fichas(self.fichas)
        self.mapa.cargar(escena, reencuadrar=reencuadrar,conservar=conservar)
        self.barra_replay.habilitar(bool(escena and escena.pistas))
        self.panel_dimensiones.limpiar()
        anterior = self.combo_seguido.currentData()
        claves = {p.clave for p in escena.pistas if len(p)}
        claves = sorted(claves,key=lambda k:(
            (self.fichas.get(k) or {}).get('Source')!='Buque propio',
            -((self.fichas.get(k) or {}).get('Positions') or 0),str(k)))
        bloqueo = self.combo_seguido.blockSignals(True)
        self.combo_seguido.clear()
        for clave in claves:
            ficha = self.fichas.get(clave) or {}
            self.combo_seguido.addItem(ficha.get('Vessel') or ficha.get('Vessel_Name') or str(clave),clave)
        indice = self.combo_seguido.findData(anterior)
        self.combo_seguido.setCurrentIndex(indice if indice>=0 else (0 if claves else -1))
        self.combo_seguido.blockSignals(bloqueo)
        self._habilitar_seguimiento(bool(claves))
        self._cambiar_seguido()

    def _habilitar_seguimiento(self,activo):
        for control in (self.combo_seguido,self.combo_fuente_seguida,self.chk_seguir,self.btn_centrar_buque,
                        self.btn_seguir_reproducir,self.btn_centrar):
            control.setEnabled(activo)

    def _cambiar_seguido(self,*_):
        self._destacar(self.combo_seguido.currentData())
        self._estado_seguimiento()

    def _cambiar_fuente_seguida(self,*_):
        clave = self.combo_seguido.currentData()
        serie = self.combo_fuente_seguida.currentData()
        serie = tuple(serie) if serie is not None else None
        self._fuente_preferida[clave] = serie
        self.mapa.fijar_serie_seguida(serie)
        self._destacar(clave)

    def _centrar_buque(self,*_):
        pista = self.mapa.pista_seguida()
        if pista is None:
            return
        indice = max(0,pista.hasta(self.mapa.t_actual)) if self.mapa.t_actual else len(pista)-1
        self.mapa.centrar_en_pista(pista,indice)
        if self.mapa.seguir:
            self.mapa._centrar_en_seguido(inmediato=True)

    def _seguir_reproducir(self,*_):
        pista = self.mapa.pista_seguida()
        if pista is None:
            return
        if self.mapa.t_actual is None or not pista.momentos[0]<=self.mapa.t_actual<pista.momentos[-1]:
            self.mapa.ir_a(pista.momentos[0])
        self.mapa.vista.escala = max(self.mapa.vista.escala,.12)
        self.chk_seguir.setChecked(True)
        self.mapa.fijar_seguir(True)
        self.mapa.reproducir()
        self._estado_seguimiento()

    def _estado_seguimiento(self):
        pista = self.mapa.pista_seguida()
        if pista is None:
            self.lbl_seguimiento.setText('No hay buques visibles. Marca una embarcación para reproducirla.')
            return
        from mapview.movimiento import posicion
        from mapview.proyeccion import de_mercator
        trazo = mod_suave.vista(pista,self.mapa.opciones.suavizado)
        _,x,y,_,fraccion = posicion(pista,trazo,self.mapa.t_actual)
        lat,lon = de_mercator(x,y)
        estado = 'Cámara siguiendo' if self.mapa.seguir else 'Cámara libre'
        muestra = 'Posición visual interpolada' if fraccion else 'Posición registrada'
        self.lbl_seguimiento.setText('%s · %s · %s/%s · %.6f, %.6f · %s' % (
            estado,pista.nombre,pista.fuente,pista.feed,lat,lon,muestra))

    def marcar_buques(self, claves):
        """Refleja aquí la selección hecha en la otra pestaña."""
        bloqueo = self.panel_buques.blockSignals(True)
        self.panel_buques.marcar(claves)
        self.panel_buques.blockSignals(bloqueo)

    def detener(self):
        self.mapa.detener()

    def contexto_video(self):
        return {
            "destacada": self.combo_seguido.currentData(),
            "fondo": (self.mapa.nombre_fondo()
                      if self.mapa.nombre_fondo() != teselas.SIN_FONDO else ""),
            "atenuar": self.chk_atenuar.isChecked(),
            "tamano_mapa": (self.mapa.width(), self.mapa.height()),
            "velocidad": self.barra_replay.velocidad(),
            "modo_buque": "casco" if self.chk_casco.isChecked() else "punto",
            "fichas": self.fichas,
            "punto_gps": self.chk_gps.isChecked(),
            "corregir_montaje": self.chk_montaje.isChecked(),
            "suavizado": self.mapa.opciones.suavizado,
            "mostrar_velocidad": self.chk_velocidad.isChecked(),
            "rumbo": self.chk_rumbo.isChecked(),
            "series": dict(self.mapa.opciones.series),
            "vista_actual": (self.mapa.vista.mx, self.mapa.vista.my,
                             self.mapa.vista.escala, self.mapa.vista.ancho,
                             self.mapa.vista.alto),
            "rango_filtrado": None,
        }

    # ------------------------------------------------------------------
    # Interno
    # ------------------------------------------------------------------

    def _fondo(self, tipo):
        nombres = teselas.nombres()
        from processing import teselas_locales
        if tipo == "Sin":
            nombre = teselas.SIN_FONDO
        elif tipo == 'Mapa':
            from mapview import mapa_incluido
            nombre = mapa_incluido.NOMBRE
        elif tipo == 'Mapa' and teselas_locales.buscar('Local_Map') is not None:
            nombre = 'Mapa local incluido'
        elif tipo == "Satélite":
            nombre = next((n for n in nombres if "Satélite" in n),
                          teselas.SIN_FONDO)
        else:
            nombre = next((n for n in nombres if "Calles" in n),
                          teselas.SIN_FONDO)
        self.mapa.fijar_fondo(nombre, self.chk_atenuar.isChecked())

    def _alternar_rotulos(self, _activo=None):
        """Velocidad y rumbo junto al nombre. Solo cambia lo que se escribe."""
        self.mapa.opciones.velocidad = self.chk_velocidad.isChecked()
        self.mapa.opciones.rumbo = self.chk_rumbo.isChecked()
        self.mapa.update()

    def _leyenda_detallada(self,activo):
        self.mapa.opciones.leyenda_detallada = activo
        self.mapa.update()

    def _alternar_nombres(self, activo):
        self.mapa.opciones.rotulos = activo
        self.mapa.update()

    def _alternar_gps(self, activo):
        self.mapa.opciones.punto_gps = activo
        self.mapa.update()

    def fuentes(self):
        """Fuentes activas. Conjunto vacio = no mostrar ninguna."""
        activas = set()
        if self.chk_ppu.isChecked():
            activas.add("PPU")
        if self.chk_ais.isChecked():
            activas.add("AIS")
        return activas

    def _modo_local(self, activo):
        """Enciende o apaga el trabajo sin conexion del mapa base."""
        from processing import fondo as mod_fondo
        mod_fondo.solo_local(activo)
        self.mapa._invalidar_fondo()
        self.mapa.update()

    def _cargar_mapa_local(self):
        ruta, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Cargar mapa local", "", "Mapas raster MBTiles (*.mbtiles)")
        if not ruta:
            return
        self.btn_cargar_mapa.setEnabled(False)
        self.btn_cargar_mapa.setText('Cargando…')
        self._importador_mapa = _ImportarMapa(ruta, self)
        self._importador_mapa.listo.connect(self._mapa_local_listo)
        self._importador_mapa.fallo.connect(self._mapa_local_fallo)
        self._importador_mapa.start()

    def _restaurar_importacion(self):
        self.btn_cargar_mapa.setEnabled(True)
        self.btn_cargar_mapa.setText('Cargar mapa…')

    def _mapa_local_fallo(self, error):
        self._restaurar_importacion()
        QtWidgets.QMessageBox.warning(self, 'Mapa local', error)

    def _mapa_local_listo(self, meta):
        self._restaurar_importacion()
        self.chk_local.setChecked(True)
        self.mapa.fijar_fondo('Mapa local incluido', self.chk_atenuar.isChecked())
        self.btn_fondo_mapa.setChecked(True)
        self.mapa.opciones.aviso = 'Mapa local: ' + (meta.get('name') or 'MBTiles')
        self.mapa.update()

    def _seguimiento_externo(self, activo):
        """El mapa dejo de seguir por su cuenta: se refleja en la casilla."""
        bloqueo = self.chk_seguir.blockSignals(True)
        self.chk_seguir.setChecked(activo)
        self.chk_seguir.blockSignals(bloqueo)
        self._estado_seguimiento()

    def _fuentes(self, _activo=None):
        self.fuentes_cambiadas.emit(self.fuentes())

    def _ampliar(self, activo):
        """
        Ocupa toda la pestaña con el mapa, y vuelve al tamaño anterior.

        NO se crea un segundo mapa ni se recarga nada: solo se ocultan los
        paneles laterales del mismo divisor. Por eso el centro, el zoom, las
        capas, la selección y el instante de reproducción siguen intactos al
        volver.
        """
        if activo:
            self._tamanos_previos = self.division.sizes()
            self.panel_buques.setVisible(False)
            self.derecha.setVisible(False)
            self.btn_ampliar.setText("  Restaurar")
        else:
            self.panel_buques.setVisible(True)
            self.derecha.setVisible(not getattr(self,'_compact_layout',False))
            if getattr(self, "_tamanos_previos", None):
                self.division.setSizes(self._tamanos_previos)
            self.btn_ampliar.setText("⛶")
        self.btn_ampliar.setToolTip('Restaurar paneles' if activo else 'Ampliar mapa')

    def _suavizado(self, _indice):
        """Cambia el suavizado VISUAL. No toca ni un dato del archivo."""
        ventana = self.combo_suave.currentData()
        self.mapa.opciones.suavizado = mod_suave.Ajuste(
            ventana, orientacion=self.combo_orient.currentData())
        self.mapa.update()
        seleccion = self.mapa.seleccion
        if seleccion is not None:
            pista, i = seleccion
            self.panel_dimensiones.mostrar(
                pista, i, self.fichas.get(pista.clave), self.escena,
                self.chk_montaje.isChecked(), self.mapa.opciones.suavizado)

    def _alternar_casco(self, activo):
        self.mapa.fijar_modo_buque("casco" if activo else "punto")

    def _alternar_montaje(self, activo):
        self.mapa.opciones.corregir_montaje = activo
        self.mapa.update()
        seleccion = self.mapa.seleccion
        if seleccion is not None:
            pista, i = seleccion
            self.panel_dimensiones.mostrar(
                pista, i, self.fichas.get(pista.clave), self.escena,
                activo, self.mapa.opciones.suavizado)

    def _zoom(self, factor):
        self.mapa.vista.acercar(factor)
        self.mapa._auto_ajuste = False
        self.mapa._invalidar_fondo()
        self.mapa.update()

    def _detener(self):
        self.mapa.detener()
        if self.escena:
            self.mapa.ir_a(self.mapa.rango_visible()[0])

    @QtCore.Slot(object)
    def _destacar(self, clave):
        indice_combo = self.combo_seguido.findData(clave)
        if indice_combo>=0 and indice_combo!=self.combo_seguido.currentIndex():
            bloqueo = self.combo_seguido.blockSignals(True)
            self.combo_seguido.setCurrentIndex(indice_combo)
            self.combo_seguido.blockSignals(bloqueo)
        self.mapa.fijar_buque_seguido(clave)
        if not clave or not self.escena:
            self.combo_fuente_seguida.clear()
            return
        candidatas = [p for p in self.escena.pistas if p.clave==clave and len(p)]
        from mapview.representacion import serie as serie_de
        fuentes = sorted({serie_de(p) for p in candidatas})
        preferida = self._fuente_preferida.get(clave)
        if preferida not in fuentes:
            from mapview.representacion import elegir
            p = elegir(candidatas)
            preferida = serie_de(p) if p is not None else None
        bloqueo_fuente = self.combo_fuente_seguida.blockSignals(True)
        self.combo_fuente_seguida.clear()
        for serie in fuentes:
            texto = '%s · %s' % serie[:2]
            if len(serie)>3:
                texto += ' · '+serie[3]
            self.combo_fuente_seguida.addItem(texto,list(serie))
        self.combo_fuente_seguida.view().setMinimumWidth(520)
        self.combo_fuente_seguida.setCurrentIndex(self.combo_fuente_seguida.findData(list(preferida)) if preferida is not None else -1)
        self.combo_fuente_seguida.blockSignals(bloqueo_fuente)
        self.mapa.fijar_serie_seguida(preferida)
        # al elegir una embarcacion en la lista, mostrar su ficha
        pista = self.mapa.pista_seguida()
        if pista is not None:
                indice = pista.hasta(self.mapa.t_actual) \
                    if self.mapa.en_replay() else len(pista) - 1
                if indice < 0:
                    indice = 0
                self.mapa.seleccion = (pista, indice)
                self.panel_dimensiones.mostrar(
                    pista, indice, self.fichas.get(clave), self.escena,
                    self.chk_montaje.isChecked(),
                    self.mapa.opciones.suavizado)
                self.mapa.update()
        self._estado_seguimiento()

    @QtCore.Slot(object, int)
    def _punto_del_mapa(self, pista, indice):
        indice_combo = self.combo_seguido.findData(pista.clave)
        bloqueo = self.combo_seguido.blockSignals(True)
        if indice_combo>=0:
            self.combo_seguido.setCurrentIndex(indice_combo)
        self.combo_seguido.blockSignals(bloqueo)
        self.mapa.fijar_buque_seguido(pista.clave)
        from mapview.representacion import serie
        self._fuente_preferida[pista.clave] = serie(pista)
        self._destacar(pista.clave)
        self.panel_dimensiones.mostrar(
            pista, indice, self.fichas.get(pista.clave), self.escena,
            self.chk_montaje.isChecked(), self.mapa.opciones.suavizado)

    @QtCore.Slot(object)
    def _tiempo(self, momento):
        self.panel_dimensiones.momento_visual = momento
        self.barra_replay.poner_reloj(momento)
        self.barra_replay.poner_fraccion(self.mapa.fraccion_actual())
        # durante la reproduccion la ficha sigue al buque destacado
        import time
        now = time.monotonic()
        if now-getattr(self,'_ultimo_panel',0) < .15:
            return
        self._ultimo_panel = now
        seleccion = self.mapa.seleccion
        if seleccion is not None and momento is not None:
            pista, _ = seleccion
            indice = pista.hasta(self.mapa.t_actual)
            if indice >= 0:
                self.mapa.seleccion = (pista, indice)
                self.panel_dimensiones.mostrar(
                    pista, indice, self.fichas.get(pista.clave),
                    self.escena, self.chk_montaje.isChecked(),
                    self.mapa.opciones.suavizado)
        self._estado_seguimiento()
