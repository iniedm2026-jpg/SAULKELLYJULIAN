"""Hallazgos: los planos analizados y, del elegido, sus hallazgos sobre la hoja para validarlos.

A la izquierda, los planos analizados (los más recientes arriba) con sus hallazgos por prioridad y los que faltan validar.
A la derecha, el plano elegido: el visor con el número de cada hallazgo en la hoja (marcas.py), la lista de hallazgos con
su detalle y los botones para validarlos, y como apoyo los datos del cajetín y las cotas tal como se leyeron, con su
origen y la lectura OCR de contraste. Los reportes PDF y Excel traen todo lo leído.
"""
import html
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QFrame, QHBoxLayout, QInputDialog, QLabel, QLineEdit,
                               QProgressDialog, QScrollArea, QSplitter, QStackedWidget, QTabWidget, QVBoxLayout, QWidget)

from .. import motor, referencia, reporte
from ..marcas import de_la_hoja, zonas as zonas_hallazgo
from ..modelos import PRIORIDADES
from ..reporte import origen_de, responsables_de
from ..rutas import usuario_actual
from .comunes import abrir, boton, celda, confirmar, dato_fila, error, etiqueta, fila_botones, informar, llenar, tabla
from .estilo import (AZUL, COLOR_CERTEZA, COLOR_DATO, COLOR_HALLAZGO, COLOR_OCR, COLOR_PRIORIDAD, COLOR_RESULTADO,
                     COLOR_VALIDACION, color_origen)
from .trabajador import TrabajoAnalisis
from .visor import Visor

# primero los errores: la lista muestra de entrada solo los hallazgos (lo que el plano modelo hace no es un error,
# referencia.PRACTICAS_MODELO); lo demás queda a un cambio de filtro
FILTROS_RESULTADO = ["Solo hallazgos (errores)", "Hallazgos y no verificables", "Solo no verificables", "Cumple", "No aplica",
                     "Todas las verificaciones"]
RESULTADOS_FILTRO = {0: ("Hallazgo",), 1: ("Hallazgo", "No verificable"), 2: ("No verificable",), 3: ("Cumple",),
                     4: ("No aplica",)}
AYUDA_OCR = ("Lectura OCR de contraste: lo que el OCR de Windows lee impreso en la zona del dato, comparado con el texto del "
             "PDF. «Difiere»: confirme en el plano que el dato es el que se ve impreso.")


def celda_origen(origen):
    return celda(origen or "—", color_origen(origen))


def celda_ocr(x):
    """Resultado de la lectura OCR de contraste de un dato (contraste.py), con lo leído en la ayuda."""
    if not x:
        c = celda("—", "#9AA5B1")
        c.setToolTip("Sin lectura OCR de contraste: la hoja ya se leyó con OCR, el texto es del CAD (.idw) o el dato no "
                     "tiene una zona en la hoja.")
        return c
    c = celda(x["estado"], COLOR_OCR.get(x["estado"]), x["estado"] == "Difiere")
    c.setToolTip(f"El OCR lee en la hoja impresa: «{x.get('texto') or '(nada)'}»\n{AYUDA_OCR}")
    return c


def linea_ocr(x):
    """Renglón «Lectura OCR» de la tarjeta de un dato."""
    if not x:
        return ""
    color = COLOR_OCR.get(x["estado"], AZUL)
    return (f"<b>Lectura OCR (contraste):</b> «{html.escape(x.get('texto') or '')}» · "
            f"<span style='color:{color};font-weight:600'>{html.escape(x['estado'])}</span>"
            + (" — confirme en el plano que el dato es el que se ve impreso" if x["estado"] == "Difiere" else ""))


def tarjeta(capa, texto, estirar=2):
    """Recuadro blanco con un texto enriquecido (detalle de la fila elegida)."""
    marco = QFrame()
    marco.setObjectName("tarjeta")
    cm = QVBoxLayout(marco)
    etiqueta_texto = QLabel(texto)
    etiqueta_texto.setWordWrap(True)
    etiqueta_texto.setTextFormat(Qt.RichText)
    etiqueta_texto.setTextInteractionFlags(Qt.TextSelectableByMouse)
    etiqueta_texto.setAlignment(Qt.AlignTop | Qt.AlignLeft)
    cm.addWidget(etiqueta_texto)
    capa.addWidget(marco, estirar)
    return etiqueta_texto, marco


class PaginaHallazgos(QWidget):
    analizar_mas = Signal()
    cambiado = Signal()

    def __init__(self, ventana):
        super().__init__()
        self.ventana = ventana
        self.aid = None
        self.a = None
        self.hallazgos = []
        self.trabajo = None
        capa = QHBoxLayout(self)
        capa.setContentsMargins(12, 12, 12, 12)
        principal = QSplitter(Qt.Horizontal)
        capa.addWidget(principal)

        # ---------------------------------------------------------- planos analizados
        izquierda = QWidget()
        ci = QVBoxLayout(izquierda)
        ci.setContentsMargins(0, 0, 6, 0)
        ci.addWidget(etiqueta("Planos analizados", "titulo"))
        self.buscar = QLineEdit()
        self.buscar.setPlaceholderText("Buscar por archivo o número de plano")
        self.buscar.textChanged.connect(lambda: self.refrescar_planos())
        ci.addWidget(self.buscar)
        self.t_planos = tabla(["Plano", "A", "M", "B", "Pend."], [150, 30, 30, 30, 44], estirar=0)
        for i, ayuda in enumerate(("Plano o juego analizado", "Hallazgos de prioridad alta", "Hallazgos de prioridad media",
                                   "Hallazgos de prioridad baja", "Hallazgos pendientes de validar")):
            self.t_planos.horizontalHeaderItem(i).setToolTip(ayuda)
        self.t_planos.setWordWrap(False)
        self.t_planos.verticalHeader().setDefaultSectionSize(30)
        self.t_planos.itemSelectionChanged.connect(self._plano_elegido)
        ci.addWidget(self.t_planos, 1)
        ci.addWidget(fila_botones(boton("Analizar planos", self.analizar_mas.emit, "primario"), "estirar",
                                  boton("Eliminar", self._eliminar, "peligro", "Elimina el análisis elegido y sus hallazgos")))
        principal.addWidget(izquierda)

        # ---------------------------------------------------------- plano elegido
        self.derecha = QStackedWidget()
        vacio = QWidget()
        cv = QVBoxLayout(vacio)
        self.l_vacio = etiqueta("Todavía no hay planos analizados. Use «Analizar planos» para revisar uno o varios planos.",
                                "subtitulo", True)
        self.l_vacio.setAlignment(Qt.AlignCenter)
        cv.addWidget(self.l_vacio)
        self.derecha.addWidget(vacio)
        self.derecha.addWidget(self._panel_plano())
        principal.addWidget(self.derecha)
        principal.setSizes([290, 1130])
        principal.setStretchFactor(1, 1)

    # ---------------------------------------------------------- construcción
    def _panel_plano(self):
        panel = QWidget()
        capa = QVBoxLayout(panel)
        capa.setContentsMargins(6, 0, 0, 0)
        capa.setSpacing(8)
        cabecera = QFrame()
        cabecera.setObjectName("tarjeta")
        ch = QHBoxLayout(cabecera)
        ch.setContentsMargins(14, 8, 14, 8)
        cabecera.setMinimumHeight(74)
        datos = QVBoxLayout()
        datos.setSpacing(2)
        self.l_titulo = etiqueta("", "titulo")
        self.l_sub = etiqueta("", "subtitulo")
        datos.addWidget(self.l_titulo)
        datos.addWidget(self.l_sub)
        ch.addLayout(datos, 1)
        self.l_resultado = QLabel()
        self.l_resultado.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        ch.addWidget(self.l_resultado, 0)
        capa.addWidget(cabecera)
        self.b_original = boton("Abrir plano original", lambda: abrir(self.a and self.a["archivo_ruta"]))
        capa.addWidget(fila_botones(
            self.b_original, boton("Reanalizar", self._reanalizar, tooltip="Vuelve a analizar el plano con la versión actual"),
            "estirar", boton("Excel", self._excel, tooltip="Todos los hallazgos y todo lo leído del plano"),
            boton("Reporte PDF", self._pdf, "primario", "Reporte con los hallazgos señalados en la hoja")))

        division = QSplitter(Qt.Vertical)
        izquierda = QWidget()
        ci = QVBoxLayout(izquierda)
        ci.setContentsMargins(0, 0, 0, 0)
        self.c_hoja = QComboBox()
        self.c_hoja.setMinimumWidth(150)
        self.c_hoja.currentIndexChanged.connect(self._mostrar_hoja)
        self.marcas = QCheckBox("Marcas")
        self.marcas.setChecked(True)
        self.visor = Visor()
        self.marcas.toggled.connect(self.visor.alternar_marcas)
        self.visor.hallazgo_seleccionado.connect(self._seleccionar_por_id)
        ci.addWidget(fila_botones(etiqueta("Hoja"), self.c_hoja, boton("−", lambda: self.visor.zoom(1 / 1.25)),
                                  boton("+", lambda: self.visor.zoom(1.25)), boton("Ajustar", self.visor.ajustar),
                                  self.marcas, "estirar"))
        ci.addWidget(self.visor, 1)
        division.addWidget(izquierda)

        self.pestanas = QTabWidget()
        self.pestanas.addTab(self._pestana_hallazgos(), "Hallazgos")
        self.pestanas.addTab(self._pestana_general(), "Información general")
        self.pestanas.addTab(self._pestana_cajetin(), "Cajetín y fechas")
        self.pestanas.addTab(self._pestana_cotas(), "Cotas")
        division.addWidget(self.pestanas)
        division.setSizes([360, 440])
        capa.addWidget(division, 1)
        return panel

    def _pestana_hallazgos(self):
        caja = QWidget()
        capa = QVBoxLayout(caja)
        self.f_resultado = QComboBox()
        self.f_resultado.addItems(FILTROS_RESULTADO)
        self.f_prioridad = QComboBox()
        self.f_prioridad.addItems(["Todas las prioridades"] + PRIORIDADES)
        self.f_hoja = QComboBox()
        for combo in (self.f_resultado, self.f_prioridad, self.f_hoja):
            combo.currentIndexChanged.connect(self._llenar_hallazgos)
        self.f_resultado.currentIndexChanged.connect(self._mostrar_hoja)  # la hoja marca lo que muestra la lista
        capa.addWidget(fila_botones(self.f_resultado, self.f_prioridad, self.f_hoja, "estirar"))
        lado = QSplitter(Qt.Horizontal)
        self.t_hallazgos = tabla(["#", "Hoja", "Código", "Prioridad", "Resultado", "Evidencia", "Validación"],
                                 [32, 44, 48, 60, 86, 260, 84], estirar=5)
        self.t_hallazgos.setWordWrap(False)
        self.t_hallazgos.verticalHeader().setDefaultSectionSize(28)
        self.t_hallazgos.itemSelectionChanged.connect(self._seleccion)
        lado.addWidget(self.t_hallazgos)
        detalle = QFrame()
        detalle.setObjectName("tarjeta")
        cd = QVBoxLayout(detalle)
        self.l_detalle = QLabel("Seleccione un hallazgo (en la lista o su número en la hoja) para ver su detalle.")
        self.l_detalle.setWordWrap(True)
        self.l_detalle.setTextFormat(Qt.RichText)
        self.l_detalle.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.l_detalle.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        desplazable = QScrollArea()
        desplazable.setWidgetResizable(True)
        desplazable.setFrameShape(QScrollArea.NoFrame)
        desplazable.setWidget(self.l_detalle)
        desplazable.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { background: white; }")
        self.comentario = QLineEdit()
        self.comentario.setPlaceholderText("Motivo de la decisión (obligatorio para descartar o pedir datos)")
        cd.addWidget(desplazable, 1)
        cd.addWidget(self.comentario)
        cd.addWidget(fila_botones(
            boton("Confirmar", lambda: self._validar("Confirmado"), "peligro", "El hallazgo es correcto y debe atenderse"),
            boton("Descartar", lambda: self._validar("Descartado"), "exito",
                  "El hallazgo no aplica; indique el motivo: sirve para mejorar la regla"), "estirar"))
        cd.addWidget(fila_botones(
            boton("Requiere datos", lambda: self._validar("Requiere datos"),
                  tooltip="No se puede decidir sin información adicional"),
            boton("Pendiente", lambda: self._validar("Pendiente"), tooltip="Deshace la decisión"), "estirar"))
        lado.addWidget(detalle)
        lado.setSizes([700, 360])
        capa.addWidget(lado, 1)
        return caja

    def _pestana_general(self):
        """Información general del plano (referencia.informacion_general): identificación, responsables con su nombre en
        español y en inglés, sello y firma, contenido y resultado, y la comparación con el plano modelo."""
        caja = QWidget()
        capa = QVBoxLayout(caja)
        capa.addWidget(etiqueta(f"Resumen del plano leído, con cada dato en español y en inglés. Plano modelo de la "
                                f"aplicación: {referencia.PLANO_MODELO} ({referencia.FORMATO_MODELO}).", "subtitulo", True))
        self.t_general = tabla(["Grupo", "Dato / Item", "Valor / Value"], [150, 250], estirar=2)
        self.t_general.setWordWrap(True)
        capa.addWidget(self.t_general, 1)
        return caja

    def _llenar_general(self):
        filas, previo = [], None
        for grupo, es, en, valor in referencia.informacion_general(self.a, self.hallazgos):
            filas.append([celda(grupo if grupo != previo else "", "#1F4E79", True), celda(f"{es} / {en}", negrita=True),
                          celda(valor, "#6B6B6B" if valor in ("—", referencia.EN_BLANCO, referencia.SIN_CASILLA) else None)])
            previo = grupo
        llenar(self.t_general, filas)

    def _pestana_cajetin(self):
        caja = QWidget()
        capa = QVBoxLayout(caja)
        capa.addWidget(etiqueta("Cada dato del cajetín, las fechas y la tolerancia general con su origen, la lectura OCR de "
                                "contraste y lo que se comprobó. Seleccione una fila para verlo en la hoja.", "subtitulo", True))
        self.t_rotulo = tabla(["Hoja", "Dato", "Valor leído", "Origen", "OCR", "Estado", "Comprobaciones"],
                              [45, 125, 170, 125, 85, 80], estirar=6)
        self.t_rotulo.setWordWrap(False)
        self.t_rotulo.verticalHeader().setDefaultSectionSize(28)
        self.t_rotulo.itemSelectionChanged.connect(lambda: self._seleccion_dato(self.t_rotulo, self.l_dato))
        capa.addWidget(self.t_rotulo, 4)
        self.l_dato, _ = tarjeta(capa, "Seleccione un dato para ver sus comprobaciones.")
        self.l_revisiones = etiqueta("Tabla de revisiones", "subtitulo", True)
        capa.addWidget(self.l_revisiones)
        self.t_revisiones = tabla(["Hoja", "Rev.", "Fecha", "Descripción", "Responsables", "OCR"], [45, 45, 95, 250, 200], estirar=3)
        self.t_revisiones.itemSelectionChanged.connect(lambda: self._seleccion_zona(self.t_revisiones))
        capa.addWidget(self.t_revisiones, 2)
        return caja

    def _pestana_cotas(self):
        caja = QWidget()
        capa = QVBoxLayout(caja)
        self.f_cotas = QComboBox()
        self.f_cotas.addItems(["Todas las cotas", "Para revisar", "Con dudas", "Correctas", "Sin comprobaciones"])
        self.f_cotas.currentIndexChanged.connect(self._llenar_cotas)
        capa.addWidget(fila_botones(self.f_cotas, "estirar"))
        self.l_resumen_cotas = etiqueta("", "subtitulo", True)
        capa.addWidget(self.l_resumen_cotas)
        # «Estado» con ancho para «Sin comprobaciones» (pies y pulgadas que ninguna regla revisa aún)
        self.t_cotas = tabla(["Hoja", "Cota", "Tipo", "Estado", "OCR", "Comprobaciones"], [45, 180, 95, 125, 85], estirar=5)
        self.t_cotas.setWordWrap(False)
        self.t_cotas.verticalHeader().setDefaultSectionSize(28)
        self.t_cotas.itemSelectionChanged.connect(lambda: self._seleccion_dato(self.t_cotas, self.l_cota))
        capa.addWidget(self.t_cotas, 4)
        self.l_cota, _ = tarjeta(capa, "Seleccione una cota para ver sus comprobaciones y ubicarla en la hoja.")
        return caja

    # ---------------------------------------------------------- planos analizados
    def refrescar_planos(self, seleccionar=None):
        """Llena la lista de planos (los más recientes arriba) y elige ``seleccionar`` o el que estaba elegido."""
        elegido = seleccionar or self.aid
        db = self.ventana.db
        filas = db.analisis(self.buscar.text().strip())
        pendientes = db.pendientes_por_analisis()
        self.t_planos.blockSignals(True)
        llenar(self.t_planos, [self._fila_plano(a, pendientes.get(a["id"], 0)) for a in filas], ajustar_filas=False)
        self.t_planos.blockSignals(False)
        if not filas:
            if not self.buscar.text().strip():  # sin análisis guardados (una búsqueda sin resultados deja el plano a la vista)
                self.derecha.setCurrentIndex(0)
                self.aid, self.a = None, None
            return
        ids = [a["id"] for a in filas]
        if elegido not in ids:
            if elegido is not None and not seleccionar and self.ventana.db.obtener_analisis(elegido):
                return  # el elegido existe pero no está en la búsqueda: se deja a la vista
            elegido = ids[0]  # sin elegido, o el elegido se eliminó: el más reciente
        fila = ids.index(elegido)
        self.t_planos.blockSignals(True)
        self.t_planos.selectRow(fila)
        self.t_planos.blockSignals(False)
        aid = self.t_planos.item(fila, 0).data(Qt.UserRole)
        if aid != self.aid or seleccionar:
            self.cargar(aid)

    @staticmethod
    def _fila_plano(a, pendientes):
        nombre = Path(a["archivo_nombre"]).stem if a["tipo"] != "juego" else a["archivo_nombre"]
        if a["tipo"] != "juego" and a.get("numero_plano") and a["numero_plano"] not in nombre:
            nombre = f"{a['numero_plano']} · {nombre}"
        c = celda(nombre, AZUL if a["tipo"] == "juego" else None, a["tipo"] == "juego", dato=a["id"])
        c.setToolTip(f"{a['archivo_nombre']}\n{a['codigo']} · {a['fecha']}\nLista: {a.get('lista') or '—'}\n{a['resultado']}")
        return [c, celda(a.get("altas") or 0, COLOR_PRIORIDAD["Alta"] if a.get("altas") else "#9AA5B1", bool(a.get("altas")), centrar=True),
                celda(a.get("medias") or 0, COLOR_PRIORIDAD["Media"] if a.get("medias") else "#9AA5B1", centrar=True),
                celda(a.get("bajas") or 0, COLOR_PRIORIDAD["Baja"] if a.get("bajas") else "#9AA5B1", centrar=True),
                celda(pendientes or "—", "#262626" if pendientes else "#38761D", centrar=True)]

    def _plano_elegido(self):
        aid = dato_fila(self.t_planos)
        if aid and aid != self.aid:
            self.cargar(aid)

    def _eliminar(self):
        aid = dato_fila(self.t_planos)
        if not aid:
            return
        a = self.ventana.db.obtener_analisis(aid)
        if confirmar(self, f"¿Eliminar el análisis de «{a['archivo_nombre']}» y sus hallazgos?\n"
                           "La copia del plano permanece en la carpeta de datos."):
            self.ventana.db.eliminar_analisis(aid)
            if aid == self.aid:
                self.aid, self.a = None, None
            self.refrescar_planos()

    # ---------------------------------------------------------- carga del plano elegido
    def es_juego(self):
        return bool(self.a and self.a["tipo"] == "juego")

    def cargar(self, aid):
        self.aid = aid
        self.a = self.ventana.db.obtener_analisis(aid)
        if not self.a:
            return
        self.derecha.setCurrentIndex(1)
        self.hallazgos = self.ventana.db.hallazgos(aid)
        self.l_detalle.setText("Seleccione un hallazgo (en la lista o su número en la hoja) para ver su detalle.")
        self.comentario.clear()
        self._encabezado()
        nombres = {k: d.get("texto", "") for k, d in (self.a["datos_rotulo"] or {}).items()}
        hojas = self.a["hojas"] or 1
        self.c_hoja.blockSignals(True)
        self.c_hoja.clear()
        for n in range(1, hojas + 1):
            self.c_hoja.addItem((nombres.get(str(n), "") if self.es_juego() else f"{n} de {hojas}") or str(n), n)
        self.c_hoja.blockSignals(False)
        self.f_hoja.blockSignals(True)
        self.f_hoja.clear()
        self.f_hoja.addItem("Todas las hojas", None)
        for n in range(1, hojas + 1):
            self.f_hoja.addItem((nombres.get(str(n)) or f"Hoja {n}")[:40] if self.es_juego() else f"Hoja {n}", n)
        self.f_hoja.blockSignals(False)
        self.f_hoja.setVisible(hojas > 1)
        self.t_hallazgos.setColumnHidden(1, hojas == 1)
        self.b_original.setEnabled(bool(self.a["archivo_ruta"]))
        self._llenar_hallazgos()
        self._mostrar_hoja()
        self._llenar_datos()
        self._llenar_general()
        self.pestanas.setTabEnabled(2, not self.es_juego())
        self.pestanas.setTabEnabled(3, not self.es_juego() and bool(self._cotas))
        if not self.pestanas.isTabEnabled(self.pestanas.currentIndex()):
            self.pestanas.setCurrentIndex(0)

    def _encabezado(self):
        a = self.a
        self.l_titulo.setText(a["archivo_nombre"])
        numero = a.get("numero_plano") or a["numero_declarado"] or "—"
        detalle = f"{a['hojas']} plano(s) del juego" if self.es_juego() else f"Plano {numero} · {a['hojas']} hoja(s)"
        lista = (a.get("lista") or "—").split("·")[-1].strip()  # «Diseño de Máquinas · Planos históricos» → «Planos históricos»
        self.l_sub.setText(f"{detalle} · {lista} · {a['fecha'][:16]} · {a['estado']}")
        self.l_sub.setToolTip(f"Lista de verificación: {a.get('lista') or '—'}\nCódigo: {a['codigo']}")
        color = COLOR_RESULTADO.get(a["resultado"], AZUL)
        por_validar = [h for h in self.hallazgos if h["resultado"] == "Hallazgo"]
        pendientes = sum(1 for h in por_validar if h["validacion"] == "Pendiente")
        self.l_resultado.setText(
            f"<div align='right'><span style='font-size:13pt;font-weight:600;color:{color}'>{a['resultado']}</span><br>"
            f"<span style='color:{COLOR_PRIORIDAD['Alta']};font-weight:700'>Alta {a.get('altas') or 0}</span> · "
            f"<span style='color:{COLOR_PRIORIDAD['Media']};font-weight:700'>Media {a.get('medias') or 0}</span> · "
            f"<span style='color:{COLOR_PRIORIDAD['Baja']};font-weight:700'>Baja {a.get('bajas') or 0}</span> · "
            f"No verificables {a['no_verificables']}<br>"
            f"<span style='color:#5F6B76;font-size:8pt'>Por validar {pendientes} de {len(por_validar)} · resumen, no dictamen</span></div>")

    def _filtrados(self):
        filtro = self.f_resultado.currentIndex()
        salida = []
        for h in self.hallazgos:
            if filtro in RESULTADOS_FILTRO and h["resultado"] not in RESULTADOS_FILTRO[filtro]:
                continue
            if self.f_prioridad.currentIndex() > 0 and h["prioridad"] != self.f_prioridad.currentText():
                continue
            if self.f_hoja.currentData() is not None and h["hoja"] != self.f_hoja.currentData():
                continue
            salida.append(h)
        return salida

    def _llenar_hallazgos(self):
        seleccionado = dato_fila(self.t_hallazgos)
        self.t_hallazgos.blockSignals(True)
        llenar(self.t_hallazgos, [[
            celda(h["numero"], dato=h["id"], centrar=True, negrita=True),
            celda(h["hoja"] or ("Juego" if self.es_juego() else "Doc."), centrar=True),
            h["criterio_codigo"], celda(h["prioridad"], COLOR_PRIORIDAD.get(h["prioridad"]), h["resultado"] == "Hallazgo"),
            celda(h["resultado"], COLOR_HALLAZGO.get(h["resultado"])),
            (h["plano"][:18] + ": " if h.get("plano") and self.es_juego() else "") + h["evidencia"],
            celda(h["validacion"], COLOR_VALIDACION.get(h["validacion"]), h["validacion"] != "Pendiente")]
            for h in self._filtrados()], ajustar_filas=False)
        self.t_hallazgos.blockSignals(False)
        if seleccionado:
            self._seleccionar_por_id(seleccionado, mover=False)

    def _llenar_datos(self):
        """Cajetín, fechas, tolerancia general, revisiones y cotas de cada hoja, con su origen y la lectura OCR."""
        filas, revisiones, cotas, espacios = [], [], [], []
        for hoja, d in (self.a["datos_rotulo"] or {}).items():
            if not str(hoja).isdigit() or self.es_juego():
                continue
            n_hoja = int(hoja)
            base = reporte.origen_base(d)
            verificados = (d.get("verificacion") or {}).get("datos")
            for f in verificados or []:
                valores = f.get("valores") or []
                valor = " · ".join(valores) if len(valores) > 1 else f["valor"]
                filas.append([celda(hoja, dato=(n_hoja, f), centrar=True), celda(referencia.bilingue(f["dato"]), negrita=True),
                              celda(valor or "(sin valor)", None if f["valor"] else "#6B6B6B"),
                              celda_origen(origen_de(f.get("origen"), f.get("lectura"))), celda_ocr(f.get("ocr")),
                              celda(f["estado"], COLOR_DATO.get(f["estado"]), True),
                              "; ".join(c["texto"] for c in f["comprobaciones"])])
            if verificados is None:  # análisis de versiones anteriores: solo los valores leídos
                cajetin = d.get("cajetin") or {}
                for clave, valor in d.get("campos", {}).items():
                    origen = (cajetin.get(clave) or {}).get("origen") or (base if valor else "")
                    filas.append([celda(hoja, dato=(n_hoja, {"dato": reporte.nombre_campo(clave), "valor": valor, "estado": "—",
                                                             "origen": origen, "caja": (cajetin.get(clave) or {}).get("caja")}),
                                        centrar=True), referencia.bilingue(reporte.nombre_campo(clave)),
                                  celda(valor or "(sin valor)", None if valor else "#C00000"), celda_origen(origen),
                                  celda_ocr(None), "—", "Reanalice el plano para ver las comprobaciones de cada dato."])
            for c in (d.get("verificacion") or {}).get("cotas", []):
                cotas.append((hoja, c))
            for i, r in enumerate(d.get("revisiones", [])):
                revisiones.append([celda(hoja, dato=(n_hoja, {"caja": r.get("caja"), "nombre": f"Revisión {r.get('revision', '')}"})),
                                   r.get("revision", ""), r.get("fecha") or "—", r.get("descripcion") or "—",
                                   ", ".join(responsables_de(d, i, r)) or "—", celda_ocr(r.get("ocr"))])
            espacio = d.get("espacio_revisiones") or {}
            if espacio:
                espacios.append(espacio)
            if espacio and not d.get("revisiones"):
                # sin filas: la tabla vacía (o la casilla REV.) igual se lista y se marca en la hoja al elegirla
                aviso = {"tabla vacía": "(tabla ubicada, sin revisiones registradas)",
                         "solo casilla": "(casilla REV. del cajetín; el plano no tiene tabla de revisiones)",
                         "no encontrado": "(no se encontró la tabla de revisiones ni la casilla REV.)"}.get(espacio.get("estado"), "")
                revisiones.append([celda(hoja, dato=(n_hoja, {"caja": espacio.get("caja"), "nombre": "Espacio de revisiones"})),
                                   espacio.get("vigente") or "—", "—",
                                   celda(aviso, "#C00000" if espacio.get("estado") == "no encontrado" else "#6B6B6B"),
                                   "—", celda_ocr(None)])
        llenar(self.t_rotulo, filas, ajustar_filas=False)
        self.l_dato.setText("Seleccione un dato para ver sus comprobaciones.")
        llenar(self.t_revisiones, revisiones)
        self.l_revisiones.setText(self._resumen_revisiones(espacios, revisiones))
        self._cotas = cotas
        self._llenar_cotas()

    @staticmethod
    def _resumen_revisiones(espacios, filas):
        """Título de la tabla de revisiones: dónde están las revisiones y qué dicen. Un análisis de una versión anterior
        (sin «espacio_revisiones») solo cuenta las filas leídas."""
        if not espacios:
            return (f"Tabla de revisiones: {len(filas)} revisión(es), con sus responsables" if filas
                    else "Tabla de revisiones: sin revisiones leídas (reanalice el plano para ubicar la tabla)")
        if len(espacios) == 1:
            return "Revisiones: " + (espacios[0].get("texto") or "—")
        ubicadas = sum(1 for e in espacios if e.get("encontrado"))
        con = sum(1 for e in espacios if e.get("estado") == "con revisiones")
        vacias = sum(1 for e in espacios if e.get("estado") == "tabla vacía")
        texto = f"Revisiones: espacio ubicado en {ubicadas} de {len(espacios)} hojas"
        detalle = [x for x in (f"{con} con revisiones" if con else "", f"{vacias} con la tabla vacía" if vacias else "") if x]
        return texto + (f" ({', '.join(detalle)})" if detalle else "") + "."

    def _llenar_cotas(self, *_):
        # cada cota en fracciones con la comprobación del punto E-06 y la validación vigente de su hallazgo
        cotas = reporte.con_fracciones(getattr(self, "_cotas", []), self.hallazgos)
        filtro = {1: "Revisar", 2: "Con dudas", 3: "Correcto", 4: "Sin comprobaciones"}.get(self.f_cotas.currentIndex())
        visibles = [(h, c) for h, c in cotas if not filtro or c["estado"] == filtro]
        llenar(self.t_cotas, [[celda(h, dato=(int(h), c), centrar=True), celda(c["cota"], negrita=True), c["tipo"],
                               celda(c["estado"], COLOR_DATO.get(c["estado"]), True), celda_ocr(c.get("ocr")),
                               "; ".join(f"{x['nombre']}: {x['texto']}" for x in c["comprobaciones"])] for h, c in visibles],
               ajustar_filas=False)
        texto = reporte.resumen_cotas(cotas).split(" Comparadas con lo dibujado")[0] if cotas else "No se leyeron cotas."
        dibujo = {e: sum(1 for _, c in cotas if c.get("dibujo") == e) for e in ("coincide", "distinta")}
        if dibujo["coincide"] or dibujo["distinta"]:
            texto += f" Frente a lo dibujado en el .idw: {dibujo['coincide']} coinciden y {dibujo['distinta']} no coinciden."
        self.l_resumen_cotas.setText(texto)
        self.l_cota.setText("Seleccione una cota para ver sus comprobaciones y ubicarla en la hoja.")

    def _mostrar_hoja(self, *_):
        if not self.a:
            return
        n = self.c_hoja.currentData() or 1
        ruta = Path(self.a["carpeta"]) / "hojas" / f"hoja_{n:03d}.png"
        if ruta.exists():  # cada número de la lista en la hoja; los del documento completo, en la primera
            # se marcan los que muestra la lista con su filtro (de entrada, solo los hallazgos)
            resultados = RESULTADOS_FILTRO.get(self.f_resultado.currentIndex(), ("Hallazgo", "No verificable", "Cumple", "No aplica"))
            self.visor.cargar(ruta, de_la_hoja(self.hallazgos, n, primera=n == (self.c_hoja.itemData(0) or 1),
                                               resultados=resultados))
            actual = self._actual()
            if actual:
                self.visor.resaltar(actual["id"])

    # ---------------------------------------------------------- selección
    def _ir_a_hoja(self, hoja):
        if hoja and self.c_hoja.currentData() != hoja:
            self.c_hoja.setCurrentIndex(max(0, self.c_hoja.findData(hoja)))

    def _seleccion_zona(self, tabla_datos):
        """Fila con {caja, nombre}: muestra su zona en la hoja."""
        dato = dato_fila(tabla_datos)
        if not dato:
            return
        hoja, info = dato
        self._ir_a_hoja(hoja)
        self.visor.mostrar_zona(info.get("caja"), info.get("nombre", ""), info.get("cajas"))

    def _seleccion_dato(self, tabla_datos, etiqueta_detalle):
        dato = dato_fila(tabla_datos)
        if not dato:
            return
        hoja, f = dato
        nombre = f.get("dato") or f.get("cota", "")
        lineas = [f"<b style='color:{AZUL}'>{html.escape(nombre)}</b> · hoja {hoja} · "
                  f"<span style='color:{COLOR_DATO.get(f['estado'], AZUL)};font-weight:600'>{html.escape(f['estado'])}</span>"]
        if f.get("valor") is not None and "dato" in f:
            lineas.append(f"<b>Valor leído:</b> {html.escape(f['valor'] or '(sin valor)')}")
        if len(f.get("valores") or []) > 1:
            lineas.append(f"<b>Todos los valores del campo:</b> {html.escape(', '.join(f['valores']))}")
        origen = origen_de(f.get("origen"), f.get("lectura"))
        if origen:
            lineas.append(f"<b>Origen:</b> <span style='color:{color_origen(origen) or AZUL}'>{html.escape(origen)}</span>"
                          + (f" · {html.escape(f['como'])}" if f.get("como") else ""))
        if f.get("ocr"):
            lineas.append(linea_ocr(f["ocr"]))
        if f.get("tipo"):
            lineas.append(f"<b>Tipo:</b> {html.escape(f['tipo'])}" + (f" · <b>Tolerancia:</b> {html.escape(f['tolerancia'])}"
                                                                     if f.get("tolerancia") else ""))
        for c in f.get("comprobaciones", []):
            color = COLOR_DATO.get(c["estado"], AZUL)
            titulo = f"{c['nombre']}: " if c.get("nombre") else ""
            codigo = f" ({c['codigo']})" if c.get("codigo") else ""
            lineas.append(f"• <span style='color:{color}'>{html.escape(titulo + c['texto'])}</span>{codigo}")
        if f.get("codigos"):
            lineas.append(f"<b>Puntos de la lista:</b> {', '.join(f['codigos'])}")
        etiqueta_detalle.setText("<br>".join(lineas) + ("" if f.get("caja") else "<br><i>Sin zona para mostrar en la hoja.</i>"))
        self._ir_a_hoja(hoja)
        self.visor.mostrar_zona(f.get("caja"), nombre)

    def _actual(self):
        hid = dato_fila(self.t_hallazgos)
        return next((h for h in self.hallazgos if h["id"] == hid), None)

    def _seleccion(self):
        h = self._actual()
        if not h:
            return
        color = COLOR_PRIORIDAD.get(h["prioridad"], "#000")
        validado = (f"<br><b>Validación:</b> {h['validacion']} por {h['validado_por']} el {h['fecha_validacion']}"
                    if h["validacion"] != "Pendiente" else "")
        extra = "".join(f"<br><b>{n}:</b> {html.escape(str(h[k]))}" for n, k in (
            ("Consecuencia", "consecuencia"), ("Corrección propuesta", "recomendacion"), ("Lo que aprende el autor", "aprendizaje"))
            if h.get(k))
        certeza = h.get("certeza") or ""
        self.l_detalle.setText(
            f"<b>#{h['numero']} · {h['criterio_codigo']}</b> — {html.escape(h['criterio'])}<br>"
            f"<span style='color:{color};font-weight:600'>Prioridad {h['prioridad']}</span> · {h['resultado']} · "
            f"Certeza: <span style='color:{COLOR_CERTEZA.get(certeza, '#262626')}'>{certeza}</span><br>"
            + (f"<b>Plano:</b> {html.escape(h['plano'])}<br>" if h.get("plano") else "")
            + f"<b>Evidencia:</b> {html.escape(h['evidencia'] or '')}<br><b>Ubicación:</b> "
            f"{('Hoja ' + str(h['hoja'])) if h['hoja'] else 'Documento'}"
            f"{' · ' + h['zona'] if h.get('zona') else ''} · {h['ubicacion']}" + self._donde_marca(h) + extra
            + (f"<br><b>Fundamento:</b> {html.escape(h['fundamento'])}" if h.get("fundamento") else "") + validado)
        self.comentario.setText(h["comentario"] or "")
        self._ir_a_hoja(h["hoja"] or self.c_hoja.itemData(0))  # uno del documento completo está en la primera hoja
        self.visor.resaltar(h["id"])

    @staticmethod
    def _donde_marca(h):
        """Dónde está el número del hallazgo en la hoja (el mismo de la lista)."""
        if h["resultado"] not in ("Hallazgo", "No verificable"):
            return ""
        n = len(zonas_hallazgo(h))
        if n > 1:
            return f"<br><i>En la hoja: {n} recuadros con el número {h['numero']}.</i>"
        if n == 1:
            return f"<br><i>En la hoja: recuadro con el número {h['numero']}.</i>"
        return (f"<br><i>En la hoja: sin una zona que señalar; el número {h['numero']} está en la franja de arriba de la "
                f"{'primera hoja' if not h['hoja'] else 'hoja'}.</i>")

    def _seleccionar_por_id(self, hid, mover=True):
        for fila in range(self.t_hallazgos.rowCount()):
            if self.t_hallazgos.item(fila, 0).data(Qt.UserRole) == hid:
                self.pestanas.setCurrentIndex(0)
                self.t_hallazgos.selectRow(fila)
                if mover:
                    self.t_hallazgos.scrollToItem(self.t_hallazgos.item(fila, 0))
                return
        if mover:  # no está en el filtro actual: se muestran todos
            self.f_resultado.setCurrentIndex(len(FILTROS_RESULTADO) - 1)
            self.f_prioridad.setCurrentIndex(0)
            self.f_hoja.setCurrentIndex(0)
            self._seleccionar_por_id(hid, False)

    # ---------------------------------------------------------- validación
    def _validar(self, validacion):
        h = self._actual()
        if not h:
            informar(self, "Seleccione un hallazgo.")
            return
        comentario = self.comentario.text().strip()
        if validacion in ("Descartado", "Requiere datos") and not comentario:
            error(self, "Indique el motivo en el comentario: queda en el registro de decisiones y ayuda a mejorar la regla.")
            return
        self.ventana.db.validar(h["id"], validacion, comentario, usuario_actual(self.ventana.config))
        motor.recalcular(self.ventana.db, self.aid)
        self.a = self.ventana.db.obtener_analisis(self.aid)
        self.hallazgos = self.ventana.db.hallazgos(self.aid)
        # el plano queda validado cuando se decidió cada hallazgo (los errores); los no verificables son de apoyo
        pendientes = sum(1 for x in self.hallazgos if x["resultado"] == "Hallazgo" and x["validacion"] == "Pendiente")
        if pendientes == 0 and self.a["estado"] == "Pendiente de validación":
            self.ventana.db.cambiar_estado(self.aid, "Validado", "Todos los hallazgos fueron validados.",
                                           usuario_actual(self.ventana.config))
            self.a = self.ventana.db.obtener_analisis(self.aid)
        self._encabezado()
        self._llenar_hallazgos()
        self._llenar_cotas()  # la comprobación «Fracción» de las cotas sigue la validación del hallazgo E-06
        self._mostrar_hoja()
        self._seleccion()
        self.refrescar_planos()
        self.cambiado.emit()

    # ---------------------------------------------------------- reportes y reanálisis
    def _ruta_salida(self, extension, descripcion):
        base = Path(self.a["archivo_nombre"]).stem
        carpeta = Path(self.ventana.config.get("carpeta_resultados") or Path.home() / "Documents")
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar", str(carpeta / f"Revision_{base}_{self.a['codigo']}{extension}"),
                                              descripcion)
        return ruta

    def _pdf(self):
        ruta = self._ruta_salida(".pdf", "Documento PDF (*.pdf)")
        if not ruta:
            return
        try:
            motor.anotar_validados(self.ventana.db, self.aid)
            reporte.generar_pdf(self.ventana.db, self.aid, ruta)
            self.ventana.db.registrar(self.aid, usuario_actual(self.ventana.config), "Reporte", f"PDF generado: {Path(ruta).name}")
            self.ventana.db.con.commit()
            abrir(ruta)
        except Exception as exc:
            error(self, f"No fue posible generar el reporte PDF: {exc}")

    def _excel(self):
        ruta = self._ruta_salida(".xlsx", "Libro de Excel (*.xlsx)")
        if not ruta:
            return
        try:
            reporte.generar_excel(self.ventana.db, self.aid, ruta)
            abrir(ruta)
        except Exception as exc:
            error(self, f"No fue posible exportar a Excel: {exc}")

    def _reanalizar(self):
        if not self.a:
            return
        validados = sum(1 for h in self.hallazgos if h["validacion"] != "Pendiente")
        aviso = f"\nSe perderán {validados} validaciones registradas." if validados else ""
        listas = self.ventana.db.listas(solo_activas=True)
        nombres = [l["nombre"] for l in listas]
        actual = next((i for i, l in enumerate(listas) if l["id"] == self.a["lista_id"]), None)
        if actual is None:  # hecho con una lista retirada (la general de la versión 1): se propone la predeterminada
            if self.a.get("lista"):
                aviso += f"\nSe hizo con «{self.a['lista']}», que ya no se usa: elija una lista de Diseño de Máquinas."
            actual = 0
        nombre, ok = QInputDialog.getItem(self, "Reanalizar", "Lista de verificación a aplicar:" + aviso, nombres, actual, False)
        if not ok:
            return
        opciones = {"proyecto_id": self.a["proyecto_id"], "lista_id": listas[nombres.index(nombre)]["id"],
                    "numero": self.a["numero_declarado"], "revision": self.a["revision_declarada"],
                    "disciplina": self.a["disciplina"], "notas": self.a["notas"], "usar_ia": False, "lote": self.a["lote"]}
        dialogo = QProgressDialog("Reanalizando…", "Cancelar", 0, 100, self)
        dialogo.setWindowTitle("Reanalizar")
        dialogo.setWindowModality(Qt.WindowModal)
        dialogo.setMinimumDuration(0)
        if self.es_juego():
            self.trabajo = TrabajoAnalisis(self.ventana.config, [], opciones, reanalizar_id=self.aid, reanalizar_juego=True)
        else:
            self.trabajo = TrabajoAnalisis(self.ventana.config, [self.a["archivo_ruta"]], opciones, reanalizar_id=self.aid)
        self.trabajo.progreso.connect(lambda t, v: (dialogo.setLabelText(t), dialogo.setValue(v)))
        self.trabajo.archivo_error.connect(lambda n, d: error(self, f"No fue posible reanalizar: {d}"))
        dialogo.canceled.connect(self.trabajo.cancelar)
        self.trabajo.finished.connect(lambda: (dialogo.close(), self.cargar(self.aid), self.refrescar_planos(), self.cambiado.emit()))
        self.trabajo.start()
