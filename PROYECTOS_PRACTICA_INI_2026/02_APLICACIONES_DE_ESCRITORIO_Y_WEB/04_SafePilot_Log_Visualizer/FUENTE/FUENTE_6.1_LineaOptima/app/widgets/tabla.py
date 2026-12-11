# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Tabla de datos: encabezado fijo, filas alternas, ordenamiento, seleccion,
ajuste de columnas, copiado al portapapeles y filtro rapido sobre la vista.

No se oculta ninguna columna: son las mismas que van al CSV.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from .. import theme
from ..models.modelo_tabla import ModeloTabla
from .comunes import icono


class TablaDatos(QtWidgets.QWidget):

    fila_elegida = QtCore.Signal(object)          # dict de la fila
    fila_activada = QtCore.Signal(object)         # doble clic

    def __init__(self, columnas, padre=None, ancho_columna=130):
        super().__init__(padre)
        self._ancho_columna = ancho_columna

        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(6)

        barra = QtWidgets.QHBoxLayout()
        barra.setContentsMargins(10, 8, 10, 0)
        barra.setSpacing(8)
        lupa = QtWidgets.QLabel()
        lupa.setPixmap(icono("buscar", theme.TEXTO_TENUE, 15).pixmap(15, 15))
        barra.addWidget(lupa)
        self.filtro = QtWidgets.QLineEdit()
        self.filtro.setPlaceholderText("Filtrar dentro de esta tabla…")
        self.filtro.setClearButtonEnabled(True)
        self.filtro.setMaximumWidth(320)
        self._espera_filtro = QtCore.QTimer(self)
        self._espera_filtro.setSingleShot(True)
        self._espera_filtro.setInterval(220)
        self._espera_filtro.timeout.connect(
            lambda: self._aplicar_filtro(self.filtro.text()))
        self.filtro.textChanged.connect(lambda _: self._espera_filtro.start())
        barra.addWidget(self.filtro)

        self.lbl_conteo = QtWidgets.QLabel("")
        self.lbl_conteo.setStyleSheet("color: %s;" % theme.TEXTO_SEC)
        barra.addWidget(self.lbl_conteo)
        self._coleccion = None
        self._indice_coleccion = None
        self._inicio_pagina = 0
        self.busqueda_despejada = False
        self._scroll_objetivo = None
        self._pagina_tamano = 5000
        self.btn_anterior = QtWidgets.QPushButton('‹')
        self.btn_siguiente = QtWidgets.QPushButton('›')
        self.pagina = QtWidgets.QSpinBox()
        self.pagina.setPrefix('Página ')
        self.pagina.setMinimum(1)
        self.pagina.setMaximumWidth(135)
        self.pagina.valueChanged.connect(self._mostrar_pagina)
        self.btn_anterior.clicked.connect(lambda:self.pagina.setValue(self.pagina.value()-1))
        self.btn_siguiente.clicked.connect(lambda:self.pagina.setValue(self.pagina.value()+1))
        for control in (self.btn_anterior,self.pagina,self.btn_siguiente):
            barra.addWidget(control)
        barra.addStretch(1)

        self.btn_copiar = QtWidgets.QPushButton("  Copiar selección")
        self.btn_copiar.setIcon(icono("tabla"))
        self.btn_copiar.setToolTip("Copiar las celdas seleccionadas (Ctrl+C)")
        self.btn_copiar.clicked.connect(self.copiar)
        barra.addWidget(self.btn_copiar)

        self.btn_ancho = QtWidgets.QPushButton("Ajustar columnas")
        self.btn_ancho.clicked.connect(self.ajustar_columnas)
        barra.addWidget(self.btn_ancho)
        raiz.addLayout(barra)
        self.lbl_seleccion = QtWidgets.QLabel('')
        self.lbl_seleccion.setWordWrap(True)
        self.lbl_seleccion.setStyleSheet('color: #063764; background: #fff2c5; padding: 6px;')
        self.lbl_seleccion.hide()
        raiz.addWidget(self.lbl_seleccion)

        self.modelo = ModeloTabla(columnas, [])
        self.vista = QtWidgets.QTableView(self)
        self.vista.setModel(self.modelo)
        self.vista.setAlternatingRowColors(True)
        self.vista.setSortingEnabled(True)
        self.vista.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.vista.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.vista.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.vista.setWordWrap(False)
        self.vista.setShowGrid(True)
        self.vista.setCornerButtonEnabled(False)
        self.vista.verticalHeader().setDefaultSectionSize(23)
        self.vista.verticalHeader().setVisible(True)
        cabecera = self.vista.horizontalHeader()
        cabecera.setSectionResizeMode(QtWidgets.QHeaderView.Interactive)
        cabecera.setStretchLastSection(True)
        cabecera.setHighlightSections(False)
        cabecera.setDefaultSectionSize(ancho_columna)
        self.vista.setHorizontalScrollMode(
            QtWidgets.QAbstractItemView.ScrollPerPixel)
        self.vista.setVerticalScrollMode(
            QtWidgets.QAbstractItemView.ScrollPerPixel)
        raiz.addWidget(self.vista, 1)

        self.vista.selectionModel().selectionChanged.connect(self._cambio)
        self.vista.doubleClicked.connect(self._doble)

        atajo = QtGui.QShortcut(QtGui.QKeySequence.Copy, self.vista)
        atajo.activated.connect(self.copiar)

        self._todas = []

    # -- datos -------------------------------------------------------------

    def poner(self, filas):
        self._espera_filtro.stop()
        self._todas = filas if filas is not None else []
        self._aplicar_filtro(self.filtro.text())

    def poner_paginado(self,filas,tamano=5000):
        from ..indice_filas import IndiceFilas
        self._coleccion=filas
        self._indice_coleccion = IndiceFilas(filas)
        self._pagina_tamano=tamano or max(1,len(filas))
        total=max(1,(len(filas)+self._pagina_tamano-1)//self._pagina_tamano)
        self.pagina.blockSignals(True)
        self.pagina.setRange(1,total)
        self.pagina.setValue(1)
        self.pagina.blockSignals(False)
        self._mostrar_pagina()

    def _mostrar_pagina(self,*_):
        if self._coleccion is None:
            return
        start=(self.pagina.value()-1)*self._pagina_tamano
        self._inicio_pagina = start
        self.poner(self._coleccion[start:start+self._pagina_tamano])
        self.btn_anterior.setEnabled(self.pagina.value()>1)
        self.btn_siguiente.setEnabled(self.pagina.value()<self.pagina.maximum())

    def filas_visibles(self):
        return self.modelo.filas()

    def _aplicar_filtro(self, texto):
        texto = (texto or "").strip().lower()
        if not texto:
            visibles = list(self._todas)
        else:
            columnas = self.modelo.columnas()
            visibles = []
            for fila in self._todas:
                for columna in columnas:
                    valor = fila.get(columna)
                    if valor is not None and texto in str(valor).lower():
                        visibles.append(fila)
                        break
        self.modelo._numeros = {id(row):self._inicio_pagina+i+1 for i,row in enumerate(self._todas)}
        self.modelo.poner(visibles)
        if len(visibles) == len(self._todas):
            self.lbl_conteo.setText("%s filas" % f"{len(visibles):,}".replace(",", " "))
        else:
            self.lbl_conteo.setText(
                "%s de %s filas" % (f"{len(visibles):,}".replace(",", " "),
                                    f"{len(self._todas):,}".replace(",", " ")))
        if self._coleccion is not None:
            self.lbl_conteo.setText(self.lbl_conteo.text()+' · %s en total' % f'{len(self._coleccion):,}')

    # -- interaccion --------------------------------------------------------

    def _cambio(self, *_):
        fila = self.fila_seleccionada()
        if fila is not None:
            self.fila_elegida.emit(fila)

    def _doble(self, indice):
        fila = self.modelo.fila(indice.row())
        if fila is not None:
            self.fila_activada.emit(fila)

    def fila_seleccionada(self):
        indices = self.vista.selectionModel().selectedRows()
        if not indices:
            return None
        return self.modelo.fila(indices[0].row())

    def seleccionar(self, fila, desplazar=True):
        """Selecciona y desplaza hasta una fila concreta."""
        from ..seleccion import clave_de
        if self.seleccionar_clave(clave_de(fila), desplazar):
            return True
        self.busqueda_despejada = False
        if self._indice_coleccion is not None:
            position=self._indice_coleccion.buscar(fila)
            if position>=0:
                page=position//self._pagina_tamano+1
                if self.pagina.value()!=page:
                    self.pagina.setValue(page)
                if self.modelo.posicion_de_clave(clave_de(fila)) < 0 and self.filtro.text():
                    self._espera_filtro.stop()
                    bloqueo = self.filtro.blockSignals(True)
                    self.filtro.clear()
                    self.filtro.blockSignals(bloqueo)
                    self._aplicar_filtro('')
                    self.busqueda_despejada = True
                if self.seleccionar_clave(clave_de(fila),desplazar):
                    return True
        return self._seleccionar_por_objeto(fila, desplazar)

    def mostrar_seleccion(self, texto):
        self.lbl_seleccion.setText(texto)
        self.lbl_seleccion.setVisible(bool(texto))

    def limpiar_seleccion(self):
        sel = self.vista.selectionModel()
        bloqueo = sel.blockSignals(True)
        sel.clearSelection()
        sel.blockSignals(bloqueo)
        self.modelo.resaltar(None)

    def seleccionar_clave(self, clave, desplazar=True):
        """
        Selecciona la fila con esa clave estable.

        Resalta SIEMPRE, aunque la tabla no este visible: cuando el usuario
        abra la pestaña la vera marcada y centrada. Antes se seleccionaba en
        una tabla oculta y el desplazamiento se perdia por el camino.
        """
        if clave is None:
            return False
        self.modelo.resaltar(clave)
        posicion = self.modelo.posicion_de_clave(clave)
        if posicion < 0:
            return False
        indice = self.modelo.index(posicion, 0)
        sel = self.vista.selectionModel()
        sel.blockSignals(True)
        self.vista.selectRow(posicion)
        sel.blockSignals(False)
        if desplazar:
            self._desplazar(posicion)
        return True

    def _seleccionar_por_objeto(self, fila, desplazar):
        posicion = self.modelo.indice_de(fila)
        if posicion < 0:
            return False
        indice = self.modelo.index(posicion, 0)
        sel = self.vista.selectionModel()
        sel.blockSignals(True)
        self.vista.selectRow(posicion)
        sel.blockSignals(False)
        if desplazar:
            self._desplazar(posicion)
        return True

    def _desplazar(self, posicion):
        fila = self.modelo.fila(posicion)
        self._scroll_objetivo = fila
        def mostrar():
            if not self.isVisible() or fila is not self._scroll_objetivo:
                return
            i = self.modelo.indice_de(fila)
            if i < 0:
                return
            self.vista.doItemsLayout()
            sel = self.vista.selectionModel()
            bloqueo = sel.blockSignals(True)
            self.vista.selectRow(i)
            sel.blockSignals(bloqueo)
            self.vista.scrollTo(self.modelo.index(i,0),QtWidgets.QAbstractItemView.PositionAtCenter)
        mostrar()
        # La pestaña y el modelo pueden tener un ajuste de geometría pendiente.
        # El desplazamiento se reaplica cuando Qt termina ese ajuste.
        QtCore.QTimer.singleShot(0,self,mostrar)

    def clave_resaltada(self):
        return self.modelo.clave_resaltada()

    def copiar(self):
        indices = self.vista.selectionModel().selectedIndexes()
        texto = self.modelo.texto_de(indices)
        if texto:
            QtWidgets.QApplication.clipboard().setText(texto)

    def ajustar_columnas(self):
        """Ajusta al contenido mirando solo las primeras filas, por rapidez."""
        self.vista.resizeColumnsToContents()
        cabecera = self.vista.horizontalHeader()
        for i in range(self.modelo.columnCount()):
            ancho = cabecera.sectionSize(i)
            cabecera.resizeSection(i, max(70, min(ancho + 12, 320)))
