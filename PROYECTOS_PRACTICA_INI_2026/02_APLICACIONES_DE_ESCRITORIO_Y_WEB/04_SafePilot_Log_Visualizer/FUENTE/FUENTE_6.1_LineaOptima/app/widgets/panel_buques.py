# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Panel de embarcaciones, a la izquierda del mapa.

Lista todas las embarcaciones del log -el buque propio y las vistas por AIS-
con su color, buscador y seleccion multiple mediante casillas. Elegir una la
resalta en el mapa y filtra el resto de la aplicacion.

Los colores los reparte processing/buques.py: las ocho primeras llevan color
propio (cuatro tonos, continuo y discontinuo) y las demas van en gris, con su
nombre siempre visible. Esa limitacion no es estetica: son los unicos tonos
que superan los umbrales de separacion entre cualquier pareja.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from .. import theme
from .comunes import icono

ROL_CLAVE = QtCore.Qt.UserRole + 1
ROL_FICHA = QtCore.Qt.UserRole + 2


def _punto(color, trazo=None, lado=14):
    """Circulo de color; si el trazo es discontinuo, aro en vez de disco."""
    imagen = QtGui.QPixmap(lado, lado)
    imagen.fill(QtCore.Qt.transparent)
    pintor = QtGui.QPainter(imagen)
    pintor.setRenderHint(QtGui.QPainter.Antialiasing, True)
    if trazo:
        pintor.setPen(QtGui.QPen(QtGui.QColor(color), 2.6))
        pintor.setBrush(QtCore.Qt.NoBrush)
        pintor.drawEllipse(QtCore.QRectF(2, 2, lado - 4, lado - 4))
    else:
        pintor.setPen(QtCore.Qt.NoPen)
        pintor.setBrush(QtGui.QBrush(QtGui.QColor(color)))
        pintor.drawEllipse(QtCore.QRectF(2, 2, lado - 4, lado - 4))
    pintor.end()
    return QtGui.QIcon(imagen)


class PanelBuques(QtWidgets.QFrame):

    seleccion_cambiada = QtCore.Signal(object)   # set de claves o None
    buque_destacado = QtCore.Signal(object)      # clave o None

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setObjectName("tarjeta")
        self.setMinimumWidth(252)
        self.setMaximumWidth(330)

        self._fichas = []
        self._marcadas = set()
        self._destacada = None
        self._bloqueo = False
        self.top3 = set()

        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(10, 10, 10, 10)
        raiz.setSpacing(7)

        fila = QtWidgets.QHBoxLayout()
        fila.setSpacing(6)
        marca = QtWidgets.QLabel()
        marca.setPixmap(icono("buque", theme.AZUL_PROFUNDO, 17).pixmap(17, 17))
        fila.addWidget(marca)
        self.titulo = QtWidgets.QLabel("EMBARCACIONES")
        self.titulo.setStyleSheet(
            "color: %s; font-weight: 700; font-size: 11px;"
            % theme.AZUL_PROFUNDO)
        fila.addWidget(self.titulo)
        fila.addStretch(1)
        raiz.addLayout(fila)

        self.busqueda = QtWidgets.QLineEdit()
        self.busqueda.setPlaceholderText("Filtrar embarcaciones…")
        self.busqueda.setClearButtonEnabled(True)
        self.busqueda.addAction(icono("buscar", theme.TEXTO_TENUE, 15),
                                QtWidgets.QLineEdit.LeadingPosition)
        self.busqueda.textChanged.connect(self._buscar)
        raiz.addWidget(self.busqueda)

        self.lista = QtWidgets.QListWidget()
        self.lista.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.lista.setUniformItemSizes(True)
        self.lista.itemChanged.connect(self._marca_cambiada)
        self.lista.currentItemChanged.connect(self._actual_cambiado)
        raiz.addWidget(self.lista, 1)

        botones = QtWidgets.QHBoxLayout()
        botones.setSpacing(5)
        self.btn_todas = QtWidgets.QPushButton("Todas")
        self.btn_todas.clicked.connect(lambda: self._marcar_visibles(True))
        self.btn_ninguna = QtWidgets.QPushButton("Ninguna")
        self.btn_ninguna.clicked.connect(lambda: self._marcar_visibles(False))
        self.btn_ocho = QtWidgets.QPushButton("Top 3")
        self.btn_ocho.setToolTip("Mostrar los tres buques con más posiciones")
        self.btn_ocho.clicked.connect(self._marcar_ocho)
        for boton in (self.btn_todas, self.btn_ninguna, self.btn_ocho):
            boton.setCursor(QtCore.Qt.PointingHandCursor)
            botones.addWidget(boton)
        raiz.addLayout(botones)

        self.pie = QtWidgets.QLabel("")
        self.pie.setWordWrap(True)
        self.pie.setStyleSheet("color: %s; font-size: 10px;" % theme.TEXTO_TENUE)
        raiz.addWidget(self.pie)

    # -- API ---------------------------------------------------------------

    def cargar(self, fichas):
        self._fichas = list(fichas)
        validas = {str(f.get("MMSI")) for f in self._fichas
                   if f.get("MMSI") not in (None, "")}
        self._marcadas &= validas
        self.titulo.setText("EMBARCACIONES (%d)" % len(self._fichas))
        self._pintar()

    def seleccion(self):
        """Claves marcadas, o None si valen todas."""
        return set(self._marcadas)

    def marcar(self, claves):
        self._marcadas = set(claves or ())
        self._actualizar_marcas()
        self.seleccion_cambiada.emit(self.seleccion())

    def limpiar_seleccion(self):
        self.marcar(())

    def destacada(self):
        return self._destacada

    # -- interno ------------------------------------------------------------

    def _pintar(self, *_):
        from processing import buques

        aguja = self.busqueda.text().strip().lower()
        self._bloqueo = True
        self.lista.clear()
        visibles = 0
        for ficha in self._fichas:
            etiqueta = ficha.get("Vessel") or ""
            tipo = ficha.get("Vessel_Type") or ""
            visibles += 1
            clave = str(ficha.get("MMSI"))
            color, trazo, _ = buques.estilo(ficha.get("Color_Index"))

            elemento = QtWidgets.QListWidgetItem(_punto(color, trazo), etiqueta)
            elemento.setFlags(elemento.flags() | QtCore.Qt.ItemIsUserCheckable)
            elemento.setCheckState(QtCore.Qt.Checked if clave in self._marcadas
                                   else QtCore.Qt.Unchecked)
            elemento.setData(ROL_CLAVE, clave)
            elemento.setData(ROL_FICHA, ficha)
            elemento.setToolTip(
                "%s\nTipo: %s\nPosiciones: %s\nOrigen: %s"
                % (etiqueta, tipo or "no declarado",
                   ficha.get("Positions") or 0, ficha.get("Source") or ""))
            if ficha.get("Color_Index") is not None and \
                    ficha["Color_Index"] >= buques.MAX_DESTACADOS:
                elemento.setForeground(QtGui.QBrush(QtGui.QColor(theme.TEXTO_SEC)))
            self.lista.addItem(elemento)
        self._bloqueo = False

        self._buscar()
        self._actualizar_marcas()

    def _buscar(self,*_):
        aguja = self.busqueda.text().strip().lower()
        for i in range(self.lista.count()):
            item = self.lista.item(i)
            ficha = item.data(ROL_FICHA)
            texto = ' '.join(str(ficha.get(k) or '') for k in ('Vessel','Vessel_Type','MMSI')).lower()
            item.setHidden(bool(aguja and aguja not in texto))

    def _actualizar_marcas(self):
        self._bloqueo = True
        self.lista.setUpdatesEnabled(False)
        for i in range(self.lista.count()):
            item = self.lista.item(i)
            estado = QtCore.Qt.Checked if item.data(ROL_CLAVE) in self._marcadas else QtCore.Qt.Unchecked
            if item.checkState()!=estado:
                item.setCheckState(estado)
        self.lista.setUpdatesEnabled(True)
        self._bloqueo = False
        self.pie.setText('%d seleccionados de %d. Puedes agregar o quitar buques.' % (len(self._marcadas),len(self._fichas)))

    def _marca_cambiada(self, elemento):
        if self._bloqueo:
            return
        clave = elemento.data(ROL_CLAVE)
        if elemento.checkState() == QtCore.Qt.Checked:
            self._marcadas.add(clave)
        else:
            self._marcadas.discard(clave)
        self.pie.setText("%d marcada(s) de %d."
                         % (len(self._marcadas), len(self._fichas)))
        self.seleccion_cambiada.emit(self.seleccion())

    def _actual_cambiado(self, actual, _anterior):
        clave = actual.data(ROL_CLAVE) if actual is not None else None
        self._destacada = clave
        self.buque_destacado.emit(clave)

    def _marcar_visibles(self, marcar):
        for i in range(self.lista.count()):
            if self.lista.item(i).isHidden():
                continue
            clave = self.lista.item(i).data(ROL_CLAVE)
            if marcar:
                self._marcadas.add(clave)
            else:
                self._marcadas.discard(clave)
        self._actualizar_marcas()
        self.seleccion_cambiada.emit(self.seleccion())

    def _marcar_ocho(self):
        claves = self.top3 or {str(f.get('MMSI')) for f in sorted(self._fichas,key=lambda f:-(f.get('Positions') or 0))[:3]}
        self.marcar(claves)
