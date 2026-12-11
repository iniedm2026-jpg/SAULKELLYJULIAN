# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Panel derecho: bitacora del punto seleccionado.

Sin seleccion muestra las instrucciones de uso. Con un punto elegido muestra
la informacion REAL de esa fila -hora local y UTC, embarcacion, posicion,
velocidad, rumbos, calidad GNSS o estado AIS- y todos los mensajes de la
bitacora de ese instante para esa misma embarcacion.

Nada de esto se inventa: sale de las filas que produjo el motor.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from .. import theme
from .comunes import icono

MAX_MENSAJES = 80


class PanelBitacora(QtWidgets.QFrame):

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setObjectName("tarjeta")
        self.setMinimumWidth(300)
        self.setMaximumWidth(430)

        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(10, 10, 10, 10)
        raiz.setSpacing(7)

        fila = QtWidgets.QHBoxLayout()
        fila.setSpacing(6)
        marca = QtWidgets.QLabel()
        marca.setPixmap(icono("bitacora", theme.AZUL_PROFUNDO, 17).pixmap(17, 17))
        fila.addWidget(marca)
        titulo = QtWidgets.QLabel("Bitácora del punto seleccionado")
        titulo.setStyleSheet("color: %s; font-weight: 700; font-size: 11px;"
                             % theme.AZUL_PROFUNDO)
        fila.addWidget(titulo)
        fila.addStretch(1)
        raiz.addLayout(fila)

        self.texto = QtWidgets.QTextBrowser()
        self.texto.setOpenExternalLinks(False)
        self.texto.setStyleSheet(
            "QTextBrowser { border: none; background: transparent; }")
        raiz.addWidget(self.texto, 1)

        self.limpiar()

    # -- contenido ---------------------------------------------------------

    def limpiar(self):
        self.texto.setHtml(_AYUDA)

    def mostrar(self, pista, indice, escena):
        if pista is None or not (0 <= indice < len(pista)):
            self.limpiar()
            return
        fila = pista.filas[indice]
        momento = pista.momentos[indice]
        origen = pista.origenes[indice]

        partes = [_ESTILO]
        partes.append(
            "<div class='tit'>%s</div>"
            "<div class='sub'>%s</div>"
            % (_e(pista.etiqueta),
               "Posición GNSS del equipo de a bordo" if origen == "propio"
               else "Posición recibida por AIS"))

        partes.append("<table class='d'>")
        campos = [("Hora local", "Timestamp_Local", ""),
                  ("Hora UTC", "Timestamp_UTC", ""),
                  ("Latitud", "Latitude", ""),
                  ("Longitud", "Longitude", ""),
                  ("Velocidad", "SOG_kn", " kn"),
                  ("Rumbo sobre el fondo", "COG_deg", "°"),
                  ("Rumbo verdadero", "Heading_deg", "°"),
                  ("Velocidad de giro", "ROT_deg_min", " °/min")]
        if origen == "propio":
            campos += [("Desde el punto previo", "Distance_From_Previous_m", " m"),
                       ("Desde el inicio", "Distance_From_Start_m", " m"),
                       ("Calidad del fijo", "Fix_Type", ""),
                       ("Satélites", "Satellites_Used", ""),
                       ("HDOP", "HDOP", ""),
                       ("PDOP", "PDOP", ""),
                       ("Error RMS", "RMS_Error_m", " m")]
        else:
            campos += [("Estado de navegación", "Nav_Status", ""),
                       ("Tipo de buque", "Vessel_Type", ""),
                       ("IMO", "IMO", ""),
                       ("Indicativo", "Call_Sign", ""),
                       ("Mensaje AIS", "Message_Type_Desc", ""),
                       ("Canal", "Channel", "")]
        for etiqueta, clave, unidad in campos:
            valor = fila.get(clave)
            if valor in (None, ""):
                continue
            partes.append("<tr><td class='k'>%s</td><td class='v'>%s%s</td></tr>"
                          % (_e(etiqueta), _e(_fmt(valor)), unidad))
        partes.append("</table>")

        eventos = escena.eventos_en(momento, fila.get("MMSI")) if escena else []
        partes.append("<div class='tit2'>Bitácora de ese instante "
                      "<span class='n'>(%d mensajes de esta embarcación)</span>"
                      "</div>" % len(eventos))
        if not eventos:
            partes.append("<div class='vacio'>Sin mensajes para este instante. "
                          "Revisa si la búsqueda por categoría los excluye.</div>")
        for evento in eventos[:MAX_MENSAJES]:
            hora = (evento.get("Timestamp_Local") or "")[11:]
            partes.append(
                "<div class='ev'><span class='h'>%s</span> "
                "<span class='c'>%s</span><br><span class='m'>%s</span></div>"
                % (_e(hora), _e(evento.get("Category") or ""),
                   _e(evento.get("Description") or "")))
        if len(eventos) > MAX_MENSAJES:
            partes.append("<div class='vacio'>… y %d mensajes más.</div>"
                          % (len(eventos) - MAX_MENSAJES))

        self.texto.setHtml("".join(partes))
        self.texto.verticalScrollBar().setValue(0)


def _fmt(valor):
    if isinstance(valor, float):
        texto = "%.7f" % valor
        return texto.rstrip("0").rstrip(".") if "." in texto else texto
    return str(valor)


def _e(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


_ESTILO = """
<style>
 body { font-family: 'Segoe UI'; font-size: 11px; color: %(t)s; }
 .tit  { font-size: 13px; font-weight: 700; color: %(az)s; margin-bottom: 1px; }
 .sub  { font-size: 10px; color: %(ts)s; margin-bottom: 8px; }
 .tit2 { font-size: 11px; font-weight: 700; color: %(az)s;
         margin: 12px 0 5px 0; }
 .n    { font-weight: 400; color: %(ts)s; }
 table.d { width: 100%%; border-collapse: collapse; }
 td.k  { color: %(ts)s; padding: 2px 8px 2px 0; white-space: nowrap; }
 td.v  { color: %(t)s; font-weight: 600; padding: 2px 0; }
 .ev   { margin-bottom: 7px; padding-left: 7px;
         border-left: 2px solid %(bd)s; }
 .h    { font-family: Consolas; color: %(ts)s; font-size: 10px; }
 .c    { color: %(az)s; font-weight: 600; font-size: 10px; }
 .m    { color: %(t)s; }
 .vacio{ color: %(tt)s; font-style: italic; }
</style>
""" % {"t": theme.TEXTO, "ts": theme.TEXTO_SEC, "tt": theme.TEXTO_TENUE,
       "az": theme.AZUL_PROFUNDO, "bd": theme.BORDE}


_AYUDA = _ESTILO + """
<div class='sub'>Haz clic en cualquier punto del recorrido para ver qué pasó en
ese momento.</div>

<div class='tit2'>NAVEGAR EL MAPA</div>
<table class='d'>
 <tr><td class='k'>Rueda del ratón</td><td class='v'>Acercar y alejar</td></tr>
 <tr><td class='k'>Arrastrar</td><td class='v'>Mover el mapa</td></tr>
 <tr><td class='k'>Doble clic</td><td class='v'>Acercar</td></tr>
 <tr><td class='k'>Barra espaciadora</td><td class='v'>Reproducir o pausar</td></tr>
 <tr><td class='k'>Inicio</td><td class='v'>Ajustar a la vista</td></tr>
</table>

<div class='tit2'>REPRODUCCIÓN</div>
<div class='m'>Recorre el tránsito en el tiempo. La estela controla cuánto
rastro deja cada embarcación. Mientras la línea de tiempo no esté al final, el
mapa muestra sólo lo ocurrido hasta ese instante.</div>

<div class='tit2'>EMBARCACIONES</div>
<div class='m'>El panel de la izquierda elige qué embarcaciones se ven, aquí y
en todas las pestañas. Las ocho primeras llevan color propio; las demás se
dibujan en gris y se identifican por su nombre.</div>

<div class='tit2'>GENERAR VIDEO</div>
<div class='m'>El botón junto a los controles de reproducción exporta la
animación a MP4, con las mismas opciones que ves en pantalla.</div>

<div class='tit2'>MAPA DE FONDO</div>
<div class='m'>El desplegable «Fondo» superpone un mapa real. Encenderlo
consulta un servicio externo a la ACP: se envía el recuadro de coordenadas que
estás mirando, <b>nunca los datos del log</b>.</div>
"""
