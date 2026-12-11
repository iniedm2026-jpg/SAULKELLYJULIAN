# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Modelo de tabla para listas grandes.

Las tablas pueden tener cientos de miles de filas (en el log de referencia la
bitacora pasa de 75.000 y con varios archivos crece mucho mas). Por eso:

  - el modelo trabaja sobre la lista de diccionarios tal cual, sin copiarla
  - solo se formatea la celda que Qt pide para pintar
  - el ordenamiento se hace sobre la lista, no con un proxy que duplicaria
    la memoria

Ninguna columna se elimina: la tabla muestra exactamente las mismas que se
exportan al CSV.
"""

from PySide6 import QtCore, QtGui


class ModeloTabla(QtCore.QAbstractTableModel):

    def __init__(self, columnas, filas=None, padre=None):
        super().__init__(padre)
        self._columnas = list(columnas)
        self._filas = filas if filas is not None else []
        self._orden_col = -1
        self._orden_desc = False
        # Indice clave estable -> posicion. Se arma una sola vez por lote y
        # convierte la busqueda de una seleccion en una consulta directa. Antes
        # se recorria la lista entera comparando por identidad de objeto: con
        # 681 146 filas de trafico en un transito, cada clic recorria el lote.
        self._indice = None
        # Clave de la fila resaltada, para pintarle un fondo propio.
        self._clave_seleccion = None
        self._numeros = {}

    # -- Qt ---------------------------------------------------------------

    def rowCount(self, padre=QtCore.QModelIndex()):
        return 0 if padre.isValid() else len(self._filas)

    def columnCount(self, padre=QtCore.QModelIndex()):
        return 0 if padre.isValid() else len(self._columnas)

    def headerData(self, seccion, orientacion, rol=QtCore.Qt.DisplayRole):
        if orientacion == QtCore.Qt.Horizontal:
            if rol == QtCore.Qt.DisplayRole:
                return self._columnas[seccion]
            if rol == QtCore.Qt.ToolTipRole:
                return self._columnas[seccion]
        elif rol == QtCore.Qt.DisplayRole:
            return self._numeros.get(id(self._filas[seccion]),seccion+1) if 0 <= seccion < len(self._filas) else seccion+1
        return None

    def data(self, indice, rol=QtCore.Qt.DisplayRole):
        if not indice.isValid():
            return None
        if rol in (QtCore.Qt.DisplayRole, QtCore.Qt.ToolTipRole,
                   QtCore.Qt.EditRole):
            fila = self._filas[indice.row()]
            valor = fila.get(self._columnas[indice.column()])
            return self.formatear(valor)
        if rol == QtCore.Qt.BackgroundRole and self._clave_seleccion is not None:
            from ..seleccion import clave_de
            if clave_de(self._filas[indice.row()]) == self._clave_seleccion:
                # Fondo de contraste, no un subrayado fino: el encargo pedia
                # que se vea.
                return QtGui.QBrush(QtGui.QColor("#FFE08A"))
        if rol == QtCore.Qt.ForegroundRole and self._clave_seleccion is not None:
            from ..seleccion import clave_de
            if clave_de(self._filas[indice.row()]) == self._clave_seleccion:
                return QtGui.QBrush(QtGui.QColor("#1A2430"))
        if rol == QtCore.Qt.TextAlignmentRole:
            fila = self._filas[indice.row()]
            valor = fila.get(self._columnas[indice.column()])
            if isinstance(valor, (int, float)):
                return int(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
            return int(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        return None

    def sort(self, columna, orden=QtCore.Qt.AscendingOrder):
        if not self._filas or columna < 0 or columna >= len(self._columnas):
            return
        nombre = self._columnas[columna]
        descendente = orden == QtCore.Qt.DescendingOrder

        def clave(fila):
            valor = fila.get(nombre)
            if valor is None or valor == "":
                return (2, 0.0, "")
            if isinstance(valor, (int, float)):
                return (0, float(valor), "")
            texto = str(valor)
            try:
                return (0, float(texto), "")
            except ValueError:
                return (1, 0.0, texto.lower())

        self.layoutAboutToBeChanged.emit()
        self._filas.sort(key=clave, reverse=descendente)
        self._indice = None
        self._orden_col, self._orden_desc = columna, descendente
        self.layoutChanged.emit()

    # -- API ---------------------------------------------------------------

    @staticmethod
    def formatear(valor):
        if valor is None:
            return ""
        if isinstance(valor, float):
            texto = "%.7f" % valor
            return texto.rstrip("0").rstrip(".") if "." in texto else texto
        return str(valor)

    def poner(self, filas):
        self.beginResetModel()
        self._filas = filas if filas is not None else []
        self._indice = None
        self.endResetModel()
        if self._orden_col >= 0:
            self.sort(self._orden_col,
                      QtCore.Qt.DescendingOrder if self._orden_desc
                      else QtCore.Qt.AscendingOrder)

    def filas(self):
        return self._filas

    def fila(self, indice):
        if 0 <= indice < len(self._filas):
            return self._filas[indice]
        return None

    def columnas(self):
        return list(self._columnas)

    def _construir_indice(self):
        from ..seleccion import clave_de
        self._indice = {}
        for i, f in enumerate(self._filas):
            k = clave_de(f)
            if k is not None and k not in self._indice:
                self._indice[k] = i

    def posicion_de_clave(self, clave):
        """Posicion de la fila con esa clave estable, o -1."""
        if clave is None:
            return -1
        if self._indice is None:
            self._construir_indice()
        return self._indice.get(clave, -1)

    def indice_de(self, fila):
        """
        Posicion de una fila, por su CLAVE ESTABLE.

        Antes se comparaba por identidad de objeto, lo que fallaba en cuanto
        la fila se reconstruia o se volvia a filtrar. La clave es archivo mas
        linea: sobrevive a los filtros y al ordenamiento.
        """
        from ..seleccion import clave_de
        pos = self.posicion_de_clave(clave_de(fila))
        if pos >= 0:
            return pos
        # Ultimo recurso para filas sin clave: la identidad de siempre.
        for i, candidata in enumerate(self._filas):
            if candidata is fila:
                return i
        return -1

    def resaltar(self, clave):
        """Marca una fila como seleccionada, para pintarla distinta."""
        if clave == self._clave_seleccion:
            return
        self._clave_seleccion = clave
        if self._filas:
            self.dataChanged.emit(
                self.index(0, 0),
                self.index(len(self._filas) - 1, len(self._columnas) - 1),
                [QtCore.Qt.BackgroundRole, QtCore.Qt.ForegroundRole])

    def clave_resaltada(self):
        return self._clave_seleccion

    def texto_de(self, indices):
        """Celdas seleccionadas como texto tabulado, para copiar al portapapeles."""
        if not indices:
            return ""
        filas = sorted({i.row() for i in indices})
        columnas = sorted({i.column() for i in indices})
        lineas = ["\t".join(self._columnas[c] for c in columnas)]
        for f in filas:
            dato = self._filas[f]
            lineas.append("\t".join(
                self.formatear(dato.get(self._columnas[c])) for c in columnas))
        return "\n".join(lineas)
