# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Panel «Dimensiones del buque» de la pestaña Buque a escala.

Muestra, para la embarcación seleccionada, los datos REALES que trae el
archivo: nombre, identificador, eslora, manga, las cuatro distancias de la
antena a cada extremo del casco, rumbo, COG y posición.

Si un campo no existe en el archivo, no se muestra ni se rellena con un valor
inventado. Cuando no hay dimensiones suficientes, se indica «Dimensiones no
disponibles» y la embarcación se sigue dibujando con la representación de
siempre.

Debajo se dibuja un esquema del casco a escala con el punto del GPS en su
sitio, que es la comprobación visual de dónde está instalado el equipo.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from mapview import casco as mod_casco
from mapview import suavizado as mod_suave
from mapview import orientacion as mod_orient

from .. import theme
from .comunes import icono


class EsquemaCasco(QtWidgets.QWidget):
    """Silueta del casco vista desde arriba, con la antena marcada."""

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setMinimumHeight(150)
        self.dim = None
        self.color = theme.AZUL
        self.vacio = "Ninguna embarcación seleccionada"

    def poner(self, dim, color=None, vacio=None):
        self.dim = dim
        if color:
            self.color = color
        if vacio is not None:
            self.vacio = vacio
        self.update()

    def paintEvent(self, _evento):
        pintor = QtGui.QPainter(self)
        pintor.setRenderHint(QtGui.QPainter.Antialiasing, True)
        rect = self.rect().adjusted(8, 8, -8, -8)
        pintor.fillRect(self.rect(), QtGui.QColor("#F7FAFD"))

        if self.dim is None or not self.dim.valida():
            pintor.setPen(QtGui.QColor(theme.TEXTO_TENUE))
            pintor.setFont(QtGui.QFont(theme.FUENTE, 9))
            pintor.drawText(rect, QtCore.Qt.AlignCenter, self.vacio)
            return

        puntos = mod_casco.poligono_local(self.dim)
        eslora, manga = self.dim.eslora, self.dim.manga
        margen = 22
        escala = min((rect.width() - 2 * margen) / manga,
                     (rect.height() - 2 * margen) / eslora)
        cx = rect.center().x()
        cy = rect.center().y()
        # el centro del dibujo es el centro del casco; el GPS queda donde toca
        desplazamiento_y = (self.dim.proa - self.dim.popa) / 2.0
        desplazamiento_x = (self.dim.estribor - self.dim.babor) / 2.0

        def a_pantalla(x, y):
            return QtCore.QPointF(cx + (x - desplazamiento_x) * escala,
                                  cy - (y - desplazamiento_y) * escala)

        forma = QtGui.QPolygonF([a_pantalla(x, y) for x, y in puntos])
        relleno = QtGui.QColor(self.color)
        relleno.setAlpha(60)
        pintor.setPen(QtGui.QPen(QtGui.QColor(self.color), 1.8))
        pintor.setBrush(QtGui.QBrush(relleno))
        pintor.drawPolygon(forma)

        # antena
        gps = a_pantalla(0.0, 0.0)
        pintor.setPen(QtCore.Qt.NoPen)
        pintor.setBrush(QtGui.QBrush(QtGui.QColor(theme.ROJO)))
        pintor.drawEllipse(gps, 3.4, 3.4)

        pintor.setFont(QtGui.QFont(theme.FUENTE, 7))
        pintor.setPen(QtGui.QColor(theme.TEXTO_SEC))
        arriba = a_pantalla(desplazamiento_x, self.dim.proa)
        abajo = a_pantalla(desplazamiento_x, -self.dim.popa)
        pintor.drawText(QtCore.QRectF(arriba.x() - 40, arriba.y() - 16, 80, 13),
                        QtCore.Qt.AlignCenter, "PROA")
        pintor.drawText(QtCore.QRectF(abajo.x() - 40, abajo.y() + 3, 80, 13),
                        QtCore.Qt.AlignCenter, "POPA")
        pintor.drawText(QtCore.QRectF(gps.x() + 7, gps.y() - 7, 90, 13),
                        QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, "GPS")
        pintor.end()


def _modo_orientacion(suavizado):
    """Nombre legible del modo de estabilizacion del casco."""
    if suavizado is None or not suavizado.activo:
        return "ninguna (rumbo registrado)"
    for nombre, clave in mod_suave.ORIENTACIONES:
        if clave == suavizado.orientacion:
            return nombre
    return suavizado.orientacion


class PanelDimensiones(QtWidgets.QFrame):
    """Ficha de la embarcación seleccionada y esquema del casco."""

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setObjectName("tarjeta")
        self.setMinimumWidth(240)
        self.setMaximumWidth(440)

        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(10, 10, 10, 10)
        raiz.setSpacing(7)

        fila = QtWidgets.QHBoxLayout()
        fila.setSpacing(6)
        marca = QtWidgets.QLabel()
        marca.setPixmap(icono("buque", theme.AZUL_PROFUNDO, 17).pixmap(17, 17))
        fila.addWidget(marca)
        titulo = QtWidgets.QLabel("INFORMACIÓN DEL BUQUE")
        titulo.setStyleSheet("color: %s; font-weight: 700; font-size: 11px;"
                             % theme.AZUL_PROFUNDO)
        fila.addWidget(titulo)
        fila.addStretch(1)
        raiz.addLayout(fila)

        self.esquema = EsquemaCasco()
        raiz.addWidget(self.esquema)

        self.texto = QtWidgets.QTextBrowser()
        self.texto.setStyleSheet(
            "QTextBrowser { border: none; background: transparent; }")
        raiz.addWidget(self.texto, 1)

        self.limpiar()
        self.btn_detalles = QtWidgets.QPushButton('Ver detalles completos  ›')
        self.btn_detalles.clicked.connect(self._abrir_detalles)
        raiz.addWidget(self.btn_detalles)

    def _abrir_detalles(self):
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle('Datos originales y diagnóstico de orientación')
        dialog.resize(600,700)
        layout=QtWidgets.QVBoxLayout(dialog)
        browser=QtWidgets.QTextBrowser()
        browser.setHtml(getattr(self,'_detalle_html',_ESTILO+_AYUDA))
        layout.addWidget(browser)
        button=QtWidgets.QPushButton('Cerrar');button.clicked.connect(dialog.accept);layout.addWidget(button)
        dialog.exec()
        dialog.deleteLater()

    # -- contenido ---------------------------------------------------------

    def limpiar(self):
        self._firma_mostrada = None
        self._detalle_html = _ESTILO + _AYUDA
        self.esquema.poner(None, vacio="Ninguna embarcación seleccionada")
        self.texto.setHtml(_ESTILO + _AYUDA)

    def mostrar(self, pista, indice, ficha, escena=None,
                corregir_montaje=True, suavizado=None):
        ficha = getattr(pista, 'ficha', None) or ficha
        if pista is None or not (0 <= indice < len(pista)):
            self.limpiar()
            return
        firma = (id(pista),indice,id(ficha),id(escena),bool(corregir_montaje),
                 suavizado.clave_rumbo() if suavizado is not None else None,
                 getattr(self,'momento_visual',None))
        if getattr(self,'_firma_mostrada',None)==firma:
            return
        self._firma_mostrada = firma
        fila = pista.filas[indice]
        dim = mod_casco.Dimensiones.desde_ficha(ficha)
        # Para el rumbo se usa la misma trayectoria con la que se ha
        # dibujado el casco: si no hay rumbo ni COG, se deduce de las
        # posiciones, y el panel tiene que decir lo que se ve. Los
        # valores de la fila (latitud, longitud, rumbo registrado) salen
        # del archivo sin tocar, aqui y en los CSV.
        trazo = mod_suave.vista(pista, suavizado)
        orient = mod_orient.resolver(fila, ficha, trazo, indice,
                                     corregir_montaje)
        # El bearing solo se calcula cuando hace falta para elegir el rumbo.
        # Aqui se muestra siempre, asi que se pide aparte.
        if orient.bearing_trayectoria is None:
            orient.bearing_trayectoria = mod_orient.bearing_de(trazo, indice)
        # Lo que de verdad se ha dibujado: la serie estabilizada.
        serie = mod_suave.rumbos(pista, ficha, suavizado, corregir_montaje)
        dibujado = serie[indice] if indice < len(serie) else None
        momento_visual=getattr(self,'momento_visual',None)
        if momento_visual is not None and pista.hasta(momento_visual)==indice:
            from mapview.movimiento import posicion, rumbo as interpolar_rumbo
            muestra=posicion(pista,trazo,momento_visual)
            dibujado=interpolar_rumbo(serie,muestra)
        rumbo, fuente_rumbo = dibujado, orient.fuente
        self.esquema.poner(dim, pista.color,
                           vacio="Dimensiones no disponibles")

        partes = [_ESTILO,
                  "<div class='tit'>%s</div>" % _e(pista.etiqueta)]

        if dim is None:
            partes.append(
                "<div class='aviso'>Dimensiones no disponibles</div>"
                "<div class='sub'>El archivo no trae las medidas de esta "
                "embarcación, así que se dibuja con la representación de "
                "siempre. No se inventan medidas.</div>")
        else:
            partes.append("<div class='ok'>Representación a escala: ACTIVADA"
                          "</div>")

        partes.append("<table class='d'>")

        def campo(etiqueta, valor, unidad=""):
            if valor in (None, "", "None"):
                return
            partes.append("<tr><td class='k'>%s</td><td class='v'>%s%s</td></tr>"
                          % (_e(etiqueta), _e(_fmt(valor)), unidad))

        campo("Nombre", ficha.get("Vessel_Name") if ficha else None)
        campo("MMSI", ficha.get("MMSI") if ficha else fila.get("MMSI"))
        campo("IMO", (ficha or {}).get("IMO"))
        campo("Indicativo", (ficha or {}).get("Call_Sign"))
        campo("Tipo", (ficha or {}).get("Vessel_Type"))

        if dim is not None:
            partes.append("<tr><td class='sep' colspan='2'>Casco</td></tr>")
            campo("Eslora total", round(dim.eslora, 2), " m")
            campo("Manga total", round(dim.manga, 2), " m")
            partes.append("<tr><td class='sep' colspan='2'>"
                          "Antena → extremos</td></tr>")
            campo("Hacia proa", round(dim.proa, 2), " m")
            campo("Hacia popa", round(dim.popa, 2), " m")
            campo("Hacia babor", round(dim.babor, 2), " m")
            campo("Hacia estribor", round(dim.estribor, 2), " m")
            campo("Origen del dato", dim.origen)
        else:
            campo("Eslora declarada", (ficha or {}).get("Length_m"), " m")
            campo("Manga declarada", (ficha or {}).get("Beam_m"), " m")

        partes.append("<tr><td class='sep' colspan='2'>Instante</td></tr>")
        campo("Hora local", fila.get("Timestamp_Local"))
        campo("Latitud", fila.get("Latitude"))
        campo("Longitud", fila.get("Longitude"))
        campo("Heading", fila.get("Heading_deg"), "°")
        campo("COG", fila.get("COG_deg"), "°")
        campo("Velocidad", fila.get("SOG_kn"), " kn")
        if rumbo is not None:
            campo("Casco orientado por", "%s (%.2f°)" % (fuente_rumbo, rumbo))
            campo("Estabilización del casco", _modo_orientacion(suavizado))
        else:
            partes.append("<tr><td class='k'>Casco orientado por</td>"
                          "<td class='v'>sin rumbo disponible</td></tr>")
        partes.append("</table>")

        # comprobacion de escala, en vivo (requisito 19)
        if dim is not None and rumbo is not None:
            control = mod_casco.verificar_escala(
                dim, rumbo, pista.mx[indice], pista.my[indice])
            if control.get("ok"):
                partes.append(
                    "<div class='chk'>Comprobación de escala: el polígono "
                    "dibujado mide %.2f m × %.2f m (declarado %.2f × %.2f).</div>"
                    % (control["eslora_medida"], control["manga_medida"],
                       control["eslora_declarada"], control["manga_declarada"]))
            else:
                partes.append("<div class='aviso'>La comprobación de escala no "
                              "cuadra; revisa el registro.</div>")

        partes.append(self._diagnostico(orient, dim, pista, indice,
                                        dibujado, suavizado))

        self._detalle_html="".join(partes)
        ficha=ficha or {}
        nombre=ficha.get('Vessel_Name') or pista.nombre
        simple=[_ESTILO,"<div style='font-size:16px;font-weight:700;color:#083e70;margin-bottom:8px'>"+_e(nombre)+"</div>"]
        simple.append("<div style='color:#087443;margin-bottom:10px'>"+_e(pista.fuente or 'Fuente no indicada')+" · "+_e(pista.feed or '')+"</div><table class='d'>")
        fields=[('MMSI',ficha.get('MMSI') or fila.get('MMSI')),('Tipo',ficha.get('Vessel_Type')),('IMO',ficha.get('IMO')),
                ('Eslora × manga',f'{dim.eslora:g} m × {dim.manga:g} m' if dim else None),('Calado',str(ficha.get('Draft_m'))+' m' if ficha.get('Draft_m') is not None else None),
                ('Velocidad',f"{fila.get('SOG_kn'):.1f} kn" if isinstance(fila.get('SOG_kn'),(int,float)) else None),
                ('Proa en el mapa',f'{dibujado:.1f}°' if dibujado is not None else 'Sin rumbo válido'),
                ('Dirección de marcha',f"{fila.get('COG_deg'):.1f}°" if isinstance(fila.get('COG_deg'),(int,float)) and 0<=fila.get('COG_deg')<360 else None),
                ('Fuente de la proa',orient.fuente or None)]
        for label,value in fields:
            if value not in (None,''):
                simple.append("<tr><td class='k'>"+_e(label)+"</td><td class='v'>"+_e(value)+"</td></tr>")
        simple.append('</table>')
        self.texto.setHtml(''.join(simple))
        self.texto.verticalScrollBar().setValue(0)


    def _diagnostico(self, orient, dim, pista, indice, dibujado=None,
                     suavizado=None):
        """
        Diagnostico de orientacion: deja ver de donde sale cada grado.

        Sirve para comprobar que el casco apunta a donde dice el dato, y para
        distinguir una diferencia real entre rumbo y derrota de un error de
        dibujo.
        """
        filas = [
            ("Heading registrado", _grados(orient.heading_bruto)),
            ("Heading normalizado", _grados(orient.heading_normalizado)),
            ("Corrección de montaje", ("−%.2f°" % orient.correccion)
             if orient.correccion else "0° (no aplica)"),
            ("Heading del buque", _grados(orient.heading_corregido)),
            ("COG", _grados(orient.cog)),
            ("Rumbo de la trayectoria", _grados(orient.bearing_trayectoria)),
            ("Origen usado", orient.fuente or "ninguno"),
            ("Rumbo resuelto", _grados(orient.rumbo)),
            ("Estabilización", _modo_orientacion(suavizado)),
            ("Rotación aplicada", _grados(dibujado)),
        ]
        if (dibujado is not None and orient.rumbo is not None):
            corrida = abs((dibujado - orient.rumbo + 180.0) % 360.0 - 180.0)
            filas.append(("Estabilización aplicada", "%.2f°" % corrida))
        referencia = dibujado if dibujado is not None else orient.rumbo
        if dim is not None and referencia is not None:
            from mapview.pruebas_orientacion import eje_del_casco
            medido = eje_del_casco(dim, referencia, pista.mx[indice],
                                   pista.my[indice])
            filas.append(("Eje proa-popa dibujado", _grados(medido)))
            if medido is not None:
                error = abs((medido - referencia + 180.0) % 360.0 - 180.0)
                filas.append(("Error de rotación", "%.4f°" % error))

        trozos = ["<div class='tit2diag'>Diagnóstico de orientación</div>",
                  "<table class='d'>"]
        for clave, valor in filas:
            trozos.append("<tr><td class='k'>%s</td><td class='v'>%s</td></tr>"
                          % (_e(clave), _e(valor)))
        trozos.append("</table>")

        if (orient.correccion and orient.heading_normalizado is not None):
            trozos.append(
                "<div class='nota'>El compás de doble antena va montado a "
                "%.0f° del eje del buque, según declara el propio archivo "
                "(<i>headingOffset</i>). El rumbo registrado es el de la línea "
                "base entre antenas; el del buque es el corregido.</div>"
                % orient.correccion)
        if (orient.fuente == mod_orient.FUENTE_HEADING
                and orient.bearing_trayectoria is not None
                and orient.rumbo is not None):
            desvio = abs((orient.rumbo - orient.bearing_trayectoria + 180.0)
                         % 360.0 - 180.0)
            if desvio > 25.0:
                trozos.append(
                    "<div class='nota'>El casco va %.0f° desviado respecto a "
                    "la estela. Comprueba procedencia, montaje y vigencia "
                    "del dato. Una diferencia también puede corresponder "
                    "a deriva, maniobra o marcha atrás.</div>" % desvio)
        return "".join(trozos)


def _grados(valor):
    """Angulo con dos decimales. Acepta tambien texto, que es como llegan los
    valores cuando se leen de un CSV en vez del motor."""
    if valor is None or valor == "":
        return "no disponible"
    try:
        return "%.2f°" % float(valor)
    except (TypeError, ValueError):
        return str(valor)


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
 .tit  { font-size: 13px; font-weight: 700; color: %(az)s; margin-bottom: 3px; }
 .sub  { font-size: 10px; color: %(ts)s; margin-bottom: 6px; }
 .ok   { color: %(vd)s; font-weight: 700; font-size: 10px; margin-bottom: 6px; }
 .aviso{ color: %(am)s; font-weight: 700; font-size: 10px; margin-bottom: 4px; }
 .chk  { color: %(ts)s; font-size: 10px; margin-top: 8px;
         border-top: 1px solid %(bd)s; padding-top: 5px; }
 table.d { width: 100%%; border-collapse: collapse; }
 td.k  { color: %(ts)s; padding: 2px 8px 2px 0; white-space: nowrap; }
 td.v  { color: %(t)s; font-weight: 600; padding: 2px 0; }
 td.sep{ color: %(az)s; font-weight: 700; font-size: 10px;
         padding: 8px 0 2px 0; }
 .tit2diag { font-size: 11px; font-weight: 700; color: %(az)s;
             margin: 14px 0 4px 0; border-top: 1px solid %(bd)s;
             padding-top: 8px; }
 .nota { color: %(ts)s; font-size: 10px; margin-top: 6px; }
</style>
""" % {"t": theme.TEXTO, "ts": theme.TEXTO_SEC, "az": theme.AZUL_PROFUNDO,
       "vd": theme.VERDE, "am": theme.AMBAR, "bd": theme.BORDE}


_AYUDA = """
<div class='sub'>Elige una embarcación en el panel de la izquierda, o haz clic
sobre su casco en el mapa, para ver aquí sus dimensiones reales.</div>

<div class='tit' style='font-size:11px'>Qué muestra esta pestaña</div>
<div class='sub'>Cada buque se dibuja como un polígono con su
<b>eslora y manga reales</b>, orientado por su rumbo y colocado alrededor de la
posición que da el archivo. Al acercar o alejar el mapa el casco cambia de
tamaño en pantalla, pero sus dimensiones sobre el terreno son siempre las
mismas.</div>

<div class='tit' style='font-size:11px'>El punto rojo</div>
<div class='sub'>Marca dónde está instalada la antena GPS dentro del casco.
No tiene por qué estar en el centro: el casco se construye alrededor de ella
usando las distancias a proa, popa, babor y estribor que trae el archivo.</div>
"""
