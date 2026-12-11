# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Pestana de resumen: cifras grandes y detalle por archivo.

Todas las cifras salen de lo que produjo el motor. No hay ninguna estadistica
inventada ni estimada: si un dato no esta en el log, no aparece.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from .. import theme
from .comunes import icono


def _miles(n):
    try:
        return "{:,}".format(int(n)).replace(",", " ")
    except (TypeError, ValueError):
        return str(n)


class Tarjeta(QtWidgets.QFrame):
    """Cifra grande con su etiqueta. El numero manda; el texto lo explica."""

    def __init__(self, etiqueta, nombre_icono, padre=None):
        super().__init__(padre)
        self.setObjectName("tarjeta")
        self.setMinimumWidth(190)
        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(16, 13, 16, 14)
        raiz.setSpacing(3)

        fila = QtWidgets.QHBoxLayout()
        fila.setSpacing(6)
        marca = QtWidgets.QLabel()
        marca.setPixmap(icono(nombre_icono, theme.AZUL, 16).pixmap(16, 16))
        fila.addWidget(marca)
        titulo = QtWidgets.QLabel(etiqueta.upper())
        titulo.setStyleSheet("color: %s; font-size: 10px; font-weight: 700;"
                             " letter-spacing: 0.4px;" % theme.TEXTO_SEC)
        fila.addWidget(titulo)
        fila.addStretch(1)
        raiz.addLayout(fila)

        self.valor = QtWidgets.QLabel("—")
        self.valor.setStyleSheet("color: %s;" % theme.AZUL_PROFUNDO)
        self.valor.setFont(QtGui.QFont(theme.FUENTE, 24, QtGui.QFont.Bold))
        raiz.addWidget(self.valor)

        self.nota = QtWidgets.QLabel("")
        self.nota.setStyleSheet("color: %s; font-size: 10px;" % theme.TEXTO_TENUE)
        raiz.addWidget(self.nota)

    def poner(self, valor, nota=""):
        self.valor.setText(_miles(valor))
        self.nota.setText(nota)


class PanelResumen(QtWidgets.QWidget):

    def __init__(self, padre=None):
        super().__init__(padre)
        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(14, 14, 14, 14)
        raiz.setSpacing(12)

        fila = QtWidgets.QHBoxLayout()
        fila.setSpacing(12)
        self.t_buques = Tarjeta("Buques", "buque")
        self.t_nav = Tarjeta("Registros de navegación", "brujula")
        self.t_ais = Tarjeta("Mensajes AIS", "antena")
        self.t_bitacora = Tarjeta("Registros de bitácora", "bitacora")
        for t in (self.t_buques, self.t_nav, self.t_ais, self.t_bitacora):
            fila.addWidget(t)
        raiz.addLayout(fila)

        self.detalle = QtWidgets.QTextBrowser()
        self.detalle.setStyleSheet(
            "QTextBrowser { border: 1px solid %s; border-radius: 8px;"
            " background: #FFFFFF; padding: 10px; }" % theme.BORDE)
        raiz.addWidget(self.detalle, 1)

        self.limpiar()

    def limpiar(self):
        for t in (self.t_buques, self.t_nav, self.t_ais, self.t_bitacora):
            t.poner("—", "")
        self.detalle.setHtml(
            _ESTILO + "<div class='vacio'>Procesa uno o más archivos para ver "
                      "el resumen.</div>")

    # -- contenido ---------------------------------------------------------

    def poner(self, resultados, vessels, nav, ais, eventos):
        con_nombre = sum(1 for v in vessels.values() if v.get("Vessel_Name"))
        propios = sum(1 for v in vessels.values()
                      if v.get("Source") == "Buque propio")
        self.t_buques.poner(len(vessels),
                            "%s con nombre · %s propio(s)"
                            % (_miles(con_nombre), propios))
        self.t_nav.poner(len(nav), "buque propio, calidad GNSS completa")
        self.t_ais.poner(len(ais), "posiciones del resto del tráfico")
        self.t_bitacora.poner(len(eventos), "mensajes traducidos")

        partes = [_ESTILO]
        for r in resultados:
            m = r.metadata or {}
            partes.append("<div class='arch'>%s</div>" % _e(r.file_name))
            partes.append("<table class='d'>")
            filas = [
                ("Tránsito", r.transit_id),
                ("Buque propio", m.get("Vessel_Name")),
                ("IMO / MMSI / Indicativo",
                 " · ".join(str(m.get(k)) for k in ("IMO", "MMSI", "Call_Sign")
                            if m.get(k))),
                ("Dimensiones",
                 self._dimensiones(m)),
                ("Inicio", "%s local  ·  %s UTC"
                 % (m.get("Start_Timestamp_Local"), m.get("Start_Timestamp_UTC"))),
                ("Fin", "%s local  ·  %s UTC"
                 % (m.get("End_Timestamp_Local"), m.get("End_Timestamp_UTC"))),
                ("Duración", "%s s" % m.get("Duration_s")),
                ("Filas de navegación", _miles(m.get("Navigation_Rows") or 0)),
                ("Posiciones AIS", _miles(len(r.ais))),
                ("Embarcaciones vistas",
                 "%s (%s con nombre)"
                 % (_miles(len(r.vessels)),
                    _miles(sum(1 for v in r.vessels.values()
                               if v.get("Vessel_Name"))))),
                ("Recorrido", "%s m (suma de tramos consecutivos)"
                 % m.get("Distance_Total_m")),
                ("Líneas del log", _miles(m.get("Total_Lines") or 0)),
                ("Registrador", "%s (versión %s)"
                 % (m.get("Log_Creator"), m.get("Log_Version"))),
            ]
            for clave, valor in filas:
                if valor in (None, "", "None"):
                    continue
                partes.append("<tr><td class='k'>%s</td><td class='v'>%s</td></tr>"
                              % (_e(clave), _e(valor)))
            partes.append("</table>")

            conteos = {k: v for k, v in (r.counts or {}).items()
                       if not k.startswith("_")}
            if conteos:
                partes.append("<div class='sub'>Mensajes encontrados</div>"
                              "<table class='c'>")
                for k in sorted(conteos):
                    partes.append("<tr><td class='k'>%s</td>"
                                  "<td class='v'>%s</td></tr>"
                                  % (_e(k), _miles(conteos[k])))
                partes.append("</table>")

            internos = {k: v for k, v in (r.counts or {}).items()
                        if k.startswith("_")}
            if internos:
                etiquetas = {
                    "_truncadas": "sentencias truncadas por el flujo TCP",
                    "_checksum_malo": "sentencias con checksum inválido",
                    "_ais_incompletos": "mensajes AIS multiparte incompletos"}
                partes.append("<div class='sub'>Control de calidad</div>"
                              "<table class='c'>")
                for k in sorted(internos):
                    partes.append("<tr><td class='k'>%s</td>"
                                  "<td class='v'>%s</td></tr>"
                                  % (_e(etiquetas.get(k, k)), _miles(internos[k])))
                partes.append("</table>")

            if r.warnings:
                partes.append("<div class='sub'>Observaciones</div>")
                for aviso in r.warnings:
                    partes.append("<div class='av'>• %s</div>" % _e(aviso))

        partes.append(
            "<div class='sub'>Columnas vacías a propósito</div>"
            "<div class='nota'><b>Vessel_Type</b> del buque propio: el log "
            "declara vesselShapeType = 0, que no identifica el tipo de buque."
            "<br><b>Heading2A_Roll</b>: el mensaje HEADING2A entrega proa y "
            "cabeceo, no un alabeo documentado.</div>")
        self.detalle.setHtml("".join(partes))
        self.detalle.verticalScrollBar().setValue(0)

    @staticmethod
    def _dimensiones(m):
        piezas = []
        if m.get("Length_m"):
            piezas.append("eslora %s m" % m["Length_m"])
        if m.get("Beam_m"):
            piezas.append("manga %s m" % m["Beam_m"])
        if m.get("Draft_m"):
            piezas.append("calado %s m" % m["Draft_m"])
        return ", ".join(piezas)


def _e(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


_ESTILO = """
<style>
 body { font-family: 'Segoe UI'; font-size: 11px; color: %(t)s; }
 .arch { font-size: 12px; font-weight: 700; color: %(az)s;
         margin: 10px 0 6px 0; }
 .sub  { font-size: 11px; font-weight: 700; color: %(az)s;
         margin: 12px 0 4px 0; }
 table.d, table.c { border-collapse: collapse; }
 td.k  { color: %(ts)s; padding: 2px 14px 2px 0; white-space: nowrap; }
 td.v  { color: %(t)s; font-weight: 600; padding: 2px 0; }
 table.c td.v { font-family: Consolas; }
 .av   { color: %(am)s; margin-bottom: 3px; }
 .nota { color: %(ts)s; }
 .vacio{ color: %(tt)s; font-style: italic; }
</style>
""" % {"t": theme.TEXTO, "ts": theme.TEXTO_SEC, "tt": theme.TEXTO_TENUE,
       "az": theme.AZUL_PROFUNDO, "am": theme.AMBAR}
