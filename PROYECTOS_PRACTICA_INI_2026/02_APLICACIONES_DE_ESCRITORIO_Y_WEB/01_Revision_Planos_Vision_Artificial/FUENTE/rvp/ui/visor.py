"""Visor de hojas con los hallazgos señalados sobre el plano.

Las marcas salen de marcas.disponer, igual que las hojas anotadas del reporte: cada número de la lista aparece en la hoja
(un recuadro compartido por los hallazgos de la misma zona, con una etiqueta por hallazgo, y una franja sobre la hoja con
los que no tienen zona). Al elegir un hallazgo se resaltan su recuadro y su etiqueta, y el visor se acerca a su zona.
Las líneas y los números tienen tamaño fijo en la pantalla (2.7.1): al acercarse a una cota chica no la tapan.
"""
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QFont, QFontMetricsF, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QGraphicsItem, QGraphicsRectItem, QGraphicsScene, QGraphicsSimpleTextItem, QGraphicsView

from .. import marcas as disposicion
from .estilo import COLOR_SEVERIDAD, qcolor

GRIS_NO_VERIFICABLE = "#6B6B6B"

# Grosor de las líneas en pixeles de la pantalla (2.7.1). La pluma es cosmética: no engorda al acercarse, así una cota
# chica se sigue leyendo dentro de su recuadro (antes el grosor era de pixeles de la hoja y al acercarse la tapaba).
LINEA = 1.5
LINEA_FINA = 1.0
LINEA_RESALTADA = 2.0
# Números de los hallazgos de tamaño fijo en la pantalla (2.7.1). Se ubican como siempre (marcas.disponer) con la hoja
# entera a la vista; al acercarse no crecen y quedan pegados a su recuadro: no tapan las cotas vecinas.
LETRA_NUMERO = 12


def _pluma(color, ancho, estilo=Qt.SolidLine):
    pluma = QPen(color, ancho, estilo)
    pluma.setCosmetic(True)
    return pluma


def color_de(h):
    if h.get("resultado") == "No verificable":
        return GRIS_NO_VERIFICABLE
    return COLOR_SEVERIDAD.get(h.get("prioridad") or h.get("severidad"), "#666666")


def _ayuda(h):
    return (f"#{h['numero']} {h['criterio_codigo']} · {h.get('resultado', '')} · {h.get('prioridad') or h.get('severidad')}\n"
            f"{h.get('evidencia', '')}")


class _Clicable(QGraphicsRectItem):
    def __init__(self, rect, hallazgo_id, al_hacer_clic):
        super().__init__(rect)
        self.hallazgo_id = hallazgo_id
        self.al_hacer_clic = al_hacer_clic
        self.setAcceptHoverEvents(True)
        self.setCursor(Qt.PointingHandCursor)

    def mousePressEvent(self, evento):
        if self.hallazgo_id is not None:
            self.al_hacer_clic(self.hallazgo_id)
        super().mousePressEvent(evento)


class Visor(QGraphicsView):
    hallazgo_seleccionado = Signal(int)

    def __init__(self):
        super().__init__()
        self.escena = QGraphicsScene(self)
        self.setScene(self.escena)
        self.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setBackgroundBrush(QBrush(qcolor("#5A6570")))
        self.marcas = {}  # id del hallazgo → [recuadros y etiquetas que lo señalan]
        self._recuadros = []  # (item, ids de sus hallazgos)
        self._etiquetas = {}  # id → [etiquetas]
        self._capas = []  # todo lo que se oculta con «Marcas»
        self.mostrar_marcas = True
        self._pixmap = None
        self._zona = None
        self._holgura = 2.0
        self._seleccionado = None

    def cargar(self, ruta_imagen, hallazgos):
        self.escena.clear()
        self.marcas, self._recuadros, self._etiquetas, self._capas = {}, [], {}, []
        self._zona = None
        self._seleccionado = None
        pix = QPixmap(str(ruta_imagen))
        self._pixmap = self.escena.addPixmap(pix)
        ancho, alto = pix.width(), pix.height()
        # el recuadro queda un poco por fuera de lo marcado: la línea no pisa el texto de la cota
        self._holgura = holgura = max(2.0, ancho / 2500)
        fuente = QFont("Segoe UI")
        fuente.setPixelSize(LETRA_NUMERO)
        fuente.setBold(True)
        metrica = QFontMetricsF(fuente)
        escala = self._escala_ajustada(ancho, alto)

        def medir(texto):  # en pixeles de la hoja con la hoja entera a la vista: ahí se reparten sin taparse
            return metrica.horizontalAdvance(texto) / escala, metrica.height() / escala
        d = disposicion.disponer(hallazgos, ancho, alto, medir)
        if d["alto_franja"]:  # con la franja la hoja entera queda algo más chica: se reparten de nuevo a esa escala
            escala = self._escala_ajustada(ancho, alto + d["alto_franja"])
            d = disposicion.disponer(hallazgos, ancho, alto, medir)  # medir lee la escala nueva
        for r in d["recuadros"]:
            x0, y0, x1, y1 = r["rect"]
            primero = r["hallazgos"][0]
            item = _Clicable(QRectF(x0 - holgura, y0 - holgura, max(6, x1 - x0) + 2 * holgura, max(6, y1 - y0) + 2 * holgura),
                             primero.get("id"), self.hallazgo_seleccionado.emit)
            color = qcolor(color_de(primero))
            pluma = _pluma(color, LINEA_FINA if r.get("fino") else LINEA)
            if all(h.get("validacion") == "Descartado" for h in r["hallazgos"]):
                pluma.setStyle(Qt.DashLine)
                color.setAlpha(120)
                pluma.setColor(color)
            item.setPen(pluma)
            item.setBrush(QBrush(Qt.NoBrush) if r.get("fino") else QBrush(qcolor(color_de(primero), 28)))
            item.fino = bool(r.get("fino"))
            item.setToolTip("\n\n".join(_ayuda(h) for h in r["hallazgos"]))
            self.escena.addItem(item)
            ids = [h.get("id") for h in r["hallazgos"]]
            self._recuadros.append((item, ids))
            self._capas.append(item)
            for hid in ids:
                self.marcas.setdefault(hid, []).append(item)
        # cada fila de números se ancla al punto de su recuadro (con la holgura) más cercano a donde empieza la fila; los
        # de la franja, a su propio lugar
        filas = {}
        for e in d["etiquetas"]:
            x, y = e["rect"][0], e["rect"][1]
            if e["grupo"] not in filas or x < filas[e["grupo"]][0]:
                filas[e["grupo"]] = (x, y)
        for e in d["etiquetas"]:
            x0, y0, x1, y1 = d["recuadros"][e["grupo"]]["rect"]
            fx, fy = filas[e["grupo"]]
            ancla = (min(max(fx, x0 - holgura), x1 + holgura), min(max(fy, y0 - holgura), y1 + holgura))
            self._etiqueta(e, fuente, ancla, escala)
        for e in d["franja"]:
            self._etiqueta(e, fuente, e["rect"][:2], escala)
        if d["alto_franja"]:  # fondo de la franja de hallazgos sin zona, sobre la hoja
            fondo = QGraphicsRectItem(QRectF(0, -d["alto_franja"], ancho, d["alto_franja"]))
            fondo.setBrush(QBrush(qcolor("#FFFFFF")))
            fondo.setPen(QPen(qcolor("#9AA5B1"), 1))
            fondo.setZValue(-1)
            self.escena.addItem(fondo)
            self._capas.append(fondo)
        for item in self._capas:
            item.setVisible(self.mostrar_marcas)
        self.escena.setSceneRect(QRectF(0, -d["alto_franja"], ancho, alto + d["alto_franja"]))
        self._franja = d["alto_franja"]
        self.ajustar()

    def _escala_ajustada(self, ancho, alto):
        """Escala con la hoja entera a la vista (la de «Ajustar»); si el visor todavía no tiene tamaño, la de 1200 × 800."""
        vw, vh = self.viewport().width(), self.viewport().height()
        if vw < 300 or vh < 200:
            vw, vh = 1200, 800
        vw, vh = vw - 4, vh - 4  # fitInView deja 2 px de margen por lado
        return max(0.02, min(vw / max(1, ancho), vh / max(1, alto)))

    def _etiqueta(self, e, fuente, ancla, escala):
        """Número (o título de la franja) de tamaño fijo en la pantalla: el elemento ignora el acercamiento y se dibuja
        desde ``ancla`` (pixeles de la hoja), corrido lo mismo que en marcas.disponer con la hoja entera a la vista."""
        x0, y0, x1, y1 = e["rect"]
        ax, ay = ancla
        rect = QRectF((x0 - ax) * escala, (y0 - ay) * escala, (x1 - x0) * escala, (y1 - y0) * escala)
        h = e.get("hallazgo")
        if h is None:  # título de la franja
            texto = QGraphicsSimpleTextItem(e["texto"])
            texto.setFont(fuente)
            texto.setBrush(QBrush(qcolor("#262626")))
            texto.setFlag(QGraphicsItem.ItemIgnoresTransformations)
            texto.setPos(ax, ay)
            texto.setTransform(texto.transform().translate(rect.x(), rect.y() + (rect.height() - texto.boundingRect().height()) / 2))
            self.escena.addItem(texto)
            self._capas.append(texto)
            return
        fondo = _Clicable(rect, h.get("id"), self.hallazgo_seleccionado.emit)
        fondo.setFlag(QGraphicsItem.ItemIgnoresTransformations)
        fondo.setPos(ax, ay)
        color = qcolor(color_de(h), 120 if h.get("validacion") == "Descartado" else 255)
        fondo.setBrush(QBrush(color))
        fondo.setPen(QPen(Qt.NoPen))
        fondo.setToolTip(_ayuda(h))
        fondo.setZValue(2)
        texto = QGraphicsSimpleTextItem(e["texto"], fondo)
        texto.setFont(fuente)
        texto.setBrush(QBrush(Qt.white))
        caja = texto.boundingRect()
        texto.setPos(rect.x() + (rect.width() - caja.width()) / 2, rect.y() + (rect.height() - caja.height()) / 2)
        self.escena.addItem(fondo)
        self._capas.append(fondo)
        self._etiquetas.setdefault(h.get("id"), []).append(fondo)
        self.marcas.setdefault(h.get("id"), []).append(fondo)

    def alternar_marcas(self, visibles):
        self.mostrar_marcas = visibles
        for m in self._capas:
            m.setVisible(visibles)

    def ajustar(self):
        if self._pixmap is not None:
            self.fitInView(self.escena.sceneRect(), Qt.KeepAspectRatio)

    def zoom(self, factor):
        self.scale(factor, factor)

    def mostrar_zona(self, caja, texto="", cajas=None):
        """Recuadro azul punteado sobre una parte del plano (cajetín, lista de partes…) y acercamiento a ella. ``cajas``:
        recuadros finos dentro de la zona (las subnotas de una nota, los renglones de un bloque)."""
        if getattr(self, "_zona", None) is not None and self._zona.scene() is self.escena:
            self.escena.removeItem(self._zona)
        self._zona = None
        if not caja or self._pixmap is None:
            return
        ancho, alto = self._pixmap.pixmap().width(), self._pixmap.pixmap().height()

        h = self._holgura

        def rectangulo(c):
            x0, y0, x1, y1 = c
            return QRectF(x0 * ancho - h, y0 * alto - h, max(6, (x1 - x0) * ancho) + 2 * h, max(6, (y1 - y0) * alto) + 2 * h)
        rect = rectangulo(caja)
        for c in cajas or []:  # la zona abarca sus partes: así se acerca a todas
            if c:
                rect = rect.united(rectangulo(c))
        self._zona = QGraphicsRectItem(rectangulo(caja))
        self._zona.setPen(_pluma(qcolor("#0F5C99"), LINEA_RESALTADA, Qt.DashLine))
        self._zona.setBrush(QBrush(qcolor("#0F5C99", 22)))
        self._zona.setToolTip(texto)
        self._zona.setZValue(3)
        for c in cajas or []:
            if c:
                parte = QGraphicsRectItem(rectangulo(c), self._zona)
                parte.setPen(_pluma(qcolor("#0F5C99"), LINEA_FINA))
        self.escena.addItem(self._zona)
        margen = max(rect.width(), rect.height()) * 0.25 + 60
        self.fitInView(rect.adjusted(-margen, -margen, margen, margen).intersected(self.escena.sceneRect()), Qt.KeepAspectRatio)

    def resaltar(self, hallazgo_id):
        """Resalta el recuadro y la etiqueta del hallazgo y acerca el visor a su zona; uno sin zona se resalta en la franja
        y se muestra la hoja entera. El resaltado es delgado (LINEA_RESALTADA en pixeles de la pantalla) y queda encima
        de los demás recuadros: al acercarse a una cota chica, la línea no la tapa."""
        self._seleccionado = hallazgo_id
        for item, ids in self._recuadros:
            pluma = item.pen()
            elegido = hallazgo_id in ids
            pluma.setWidthF(LINEA_RESALTADA if elegido else (LINEA_FINA if getattr(item, "fino", False) else LINEA))
            item.setPen(pluma)
            item.setZValue(1 if elegido else 0)
        for hid, lista in self._etiquetas.items():
            for etiqueta in lista:
                etiqueta.setPen(_pluma(qcolor("#003E6C"), LINEA_RESALTADA) if hid == hallazgo_id else QPen(Qt.NoPen))
        items = self.marcas.get(hallazgo_id) or []
        if not items:
            return
        for item in items:
            item.setVisible(True)
        recuadros = [item for item, ids in self._recuadros if hallazgo_id in ids]
        if not recuadros:  # en la franja: la hoja entera con la franja
            self.ajustar()
            return
        area = recuadros[0].rect()
        for item in recuadros[1:]:  # las etiquetas miden pixeles de la pantalla, pegadas al recuadro: entran en el margen
            area = area.united(item.rect())
        margen = max(area.width(), area.height()) * 0.6 + 150
        self.fitInView(area.adjusted(-margen, -margen, margen, margen).intersected(self.escena.sceneRect()), Qt.KeepAspectRatio)

    def wheelEvent(self, evento):
        self.zoom(1.2 if evento.angleDelta().y() > 0 else 1 / 1.2)
