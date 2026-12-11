# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""Dialogos de Ayuda y Configuracion."""

import os

from PySide6 import QtCore, QtGui, QtWidgets

from .. import recursos, registro, theme


class DialogoAyuda(QtWidgets.QDialog):

    def __init__(self, padre=None):
        super().__init__(padre)
        self.setWindowTitle("Ayuda — SafePilot Log Visualizer")
        self.setMinimumSize(720, 560)

        raiz = QtWidgets.QVBoxLayout(self)
        texto = QtWidgets.QTextBrowser()
        texto.setOpenExternalLinks(False)
        texto.setHtml(_AYUDA)
        raiz.addWidget(texto)

        botones = QtWidgets.QHBoxLayout()
        abrir_log = QtWidgets.QPushButton("Abrir el registro de la aplicación")
        abrir_log.clicked.connect(self._abrir_registro)
        botones.addWidget(abrir_log)
        comprobar = QtWidgets.QPushButton("Comprobar orientación del casco")
        comprobar.setToolTip("Ejecuta las pruebas de rotación, normalización "
                             "de ángulos y corrección de montaje del compás")
        comprobar.clicked.connect(self._comprobar_orientacion)
        botones.addWidget(comprobar)
        botones.addStretch(1)
        cerrar = QtWidgets.QPushButton("Cerrar")
        cerrar.setObjectName("azul")
        cerrar.clicked.connect(self.accept)
        botones.addWidget(cerrar)
        raiz.addLayout(botones)

    def _comprobar_orientacion(self):
        """Ejecuta las pruebas de orientacion y muestra el informe."""
        from mapview.pruebas_orientacion import ejecutar
        self._informe(ejecutar, "Comprobación de orientación del casco")

    def _comprobar_suavizado(self):
        """Ejecuta las pruebas del suavizado visual y muestra el informe."""
        from mapview.pruebas_suavizado import ejecutar
        self._informe(ejecutar, "Comprobación del suavizado visual")

    def _informe(self, ejecutar, titulo):
        """Corre unas pruebas y ensena su informe tal cual."""
        try:
            ok, lineas = ejecutar(verboso=False)
        except Exception as err:
            QtWidgets.QMessageBox.critical(
                self, titulo,
                "No se pudieron ejecutar las pruebas:\n%s" % err)
            return
        informe = QtWidgets.QDialog(self)
        informe.setWindowTitle(titulo)
        informe.resize(700, 560)
        v = QtWidgets.QVBoxLayout(informe)
        cabecera = QtWidgets.QLabel(
            "TODAS LAS PRUEBAS PASAN" if ok else "HAY COMPROBACIONES QUE FALLAN")
        cabecera.setStyleSheet(
            "color: %s; font-weight: 700; font-size: 13px;"
            % (theme.VERDE if ok else theme.ROJO))
        v.addWidget(cabecera)
        texto = QtWidgets.QPlainTextEdit("\n".join(lineas))
        texto.setReadOnly(True)
        texto.setFont(QtGui.QFont("Consolas", 9))
        v.addWidget(texto)
        cerrar = QtWidgets.QPushButton("Cerrar")
        cerrar.clicked.connect(informe.accept)
        v.addWidget(cerrar, 0, QtCore.Qt.AlignRight)
        informe.exec()

    def _abrir_registro(self):
        ruta = registro.archivo()
        if os.path.isfile(ruta):
            QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(ruta))
        else:
            QtWidgets.QMessageBox.information(
                self, "Registro", "Todavía no se ha escrito ningún registro.")


class DialogoConfig(QtWidgets.QDialog):
    """Preferencias que afectan al procesamiento y a la privacidad."""

    def __init__(self, ventana, padre=None):
        super().__init__(padre)
        self.ventana = ventana
        self.setWindowTitle("Configuración")
        self.setMinimumWidth(520)

        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setSpacing(12)

        caja = QtWidgets.QGroupBox("Privacidad y datos")
        v = QtWidgets.QVBoxLayout(caja)
        aviso = QtWidgets.QLabel(
            "Los archivos de log se procesan <b>únicamente en este equipo</b>. "
            "Ni los logs ni los datos que contienen se envían a ningún "
            "servidor, servicio de IA ni proveedor externo.<br><br>"
            "La única petición externa posible es la del mapa de fondo, que "
            "descarga teselas cartográficas por coordenadas. Viene desactivado "
            "y se enciende a propósito desde el mapa.")
        aviso.setWordWrap(True)
        v.addWidget(aviso)
        raiz.addWidget(caja)

        caja2 = QtWidgets.QGroupBox("Carpetas")
        rejilla = QtWidgets.QFormLayout(caja2)
        self.lbl_datos = QtWidgets.QLineEdit(recursos.carpeta_datos())
        self.lbl_datos.setReadOnly(True)
        self.lbl_log = QtWidgets.QLineEdit(registro.archivo())
        self.lbl_log.setReadOnly(True)
        rejilla.addRow("Trabajo y caché:", self.lbl_datos)
        rejilla.addRow("Registro de errores:", self.lbl_log)
        raiz.addWidget(caja2)

        caja3 = QtWidgets.QGroupBox("Rendimiento")
        v3 = QtWidgets.QVBoxLayout(caja3)
        self.chk_limite = QtWidgets.QCheckBox(
            "Mostrar las tablas en páginas de 5 000 filas (recomendado)")
        self.chk_limite.setChecked(ventana.limite_tablas > 0)
        self.chk_limite.setToolTip(
            "Los CSV exportados llevan siempre todas las filas; esto sólo "
            "afecta a lo que se dibuja en pantalla.")
        v3.addWidget(self.chk_limite)
        raiz.addWidget(caja3)

        caja4 = QtWidgets.QGroupBox("Video")
        v4 = QtWidgets.QVBoxLayout(caja4)
        from video import ffmpeg
        version = ffmpeg.version()
        v4.addWidget(QtWidgets.QLabel(
            "FFmpeg: %s" % (version or "no disponible en este equipo")))
        ruta = ffmpeg.ruta_ffmpeg()
        if ruta:
            campo = QtWidgets.QLineEdit(ruta)
            campo.setReadOnly(True)
            v4.addWidget(campo)
        raiz.addWidget(caja4)

        raiz.addStretch(1)
        botones = QtWidgets.QHBoxLayout()
        botones.addStretch(1)
        aceptar = QtWidgets.QPushButton("Aceptar")
        aceptar.setObjectName("azul")
        aceptar.clicked.connect(self._aceptar)
        botones.addWidget(aceptar)
        raiz.addLayout(botones)

    def _aceptar(self):
        self.ventana.limite_tablas = 5000 if self.chk_limite.isChecked() else 0
        self.ventana.refrescar_tablas()
        self.accept()


_AYUDA = """
<style>
 body { font-family: 'Segoe UI'; font-size: 12px; color: #16283D; }
 h2 { color: #013363; font-size: 14px; margin: 16px 0 6px 0; }
 h3 { color: #1266B5; font-size: 12px; margin: 12px 0 4px 0; }
 td.k { color: #5C6B7A; padding-right: 14px; white-space: nowrap; }
 td.v { font-weight: 600; }
 .n { color: #5C6B7A; }
</style>

<h2>SafePilot Log Visualizer</h2>
<div class='n'>Visualización y análisis de tránsito marítimo.
Autoridad del Canal de Panamá.</div>

<h2>1. Cargar archivos</h2>
<p>Arrastra los <b>.log</b> desde el Explorador de Windows sobre la zona de
archivos, o usa <b>Agregar archivos</b> / <b>Agregar carpeta</b>. También puedes
arrastrar una carpeta entera: se buscan dentro los archivos compatibles
(.log, .txt, .nmea). Los repetidos se omiten y lo incompatible se ignora.</p>

<h2>2. Procesar</h2>
<p>El botón <b>Procesar</b> lee los archivos en segundo plano, mostrando
progreso y el archivo en curso. Se puede cancelar en cualquier momento.</p>

<h2>3. Qué produce</h2>
<table>
 <tr><td class='k'>VesselMetadata.csv</td><td class='v'>Un registro por
     embarcación</td></tr>
 <tr><td class='k'>NavigationData.csv</td><td class='v'>Buque propio, una fila
     por segundo, calidad GNSS completa</td></tr>
 <tr><td class='k'>AISTraffic.csv</td><td class='v'>El resto del tráfico,
     decodificado del AIS</td></tr>
 <tr><td class='k'>EventLog.csv</td><td class='v'>Bitácora traducida,
     atribuida a cada embarcación</td></tr>
</table>
<p class='n'>Se unen por MMSI y por Transit_ID. NavigationData y AISTraffic van
separadas a propósito: el AIS no entrega calidad GNSS (HDOP, PDOP, RMS) y
mezclarlas falsearía cualquier promedio.</p>

<h2>4. Mapa</h2>
<table>
 <tr><td class='k'>Rueda del ratón</td><td class='v'>Acercar y alejar</td></tr>
 <tr><td class='k'>Arrastrar</td><td class='v'>Mover el mapa</td></tr>
 <tr><td class='k'>Doble clic</td><td class='v'>Acercar</td></tr>
 <tr><td class='k'>Clic simple</td><td class='v'>Seleccionar un punto</td></tr>
 <tr><td class='k'>Inicio</td><td class='v'>Ajustar a la vista</td></tr>
 <tr><td class='k'>Barra espaciadora</td><td class='v'>Reproducir o pausar</td></tr>
</table>

<h3>Mapa de fondo</h3>
<p>La cartografía del área del Canal está incluida en la aplicación y aparece
automáticamente. Contiene costas, lagos, vías de agua, nombres y coordenadas
de OpenStreetMap (ODbL). Funciona sin conexión. Al procesar se seleccionan
los tres buques con más posiciones; puedes cambiar las casillas, usar
<b>Top 3</b>, <b>Todas</b> o <b>Ninguna</b>.</p>
<p>Las tablas permiten recorrer todos los registros con páginas de 5 000
filas. El buscador de cada tabla busca en la página actual; el filtro de
texto superior busca en todos los registros de los buques seleccionados.
La exportación completa conserva todas las filas.</p>

<h2>5. Colores de las embarcaciones</h2>
<p>Las ocho primeras de la lista llevan color propio: cuatro tonos (azul,
naranja, aguamarina y violeta) en trazo continuo y los mismos cuatro en trazo
discontinuo. De la novena en adelante van en gris, identificadas por su nombre
rotulado sobre el mapa.</p>
<p class='n'>Son cuatro tonos y no más porque, exigiendo que cualquier pareja
se distinga —en un mapa dos trayectorias cualesquiera pueden cruzarse—, son los
únicos que superan los umbrales de separación, incluso para visión normal.</p>

<h2>6. Generar video</h2>
<p>El botón <b>GENERAR VIDEO</b>, junto a los controles de reproducción,
exporta la animación a MP4 (H.264). Cada fotograma se dibuja con el mismo
código que pinta el mapa en pantalla, así que el vídeo se parece a lo que ves
al reproducir. Al terminar puedes reproducirlo, guardarlo donde quieras o abrir
su ubicación.</p>

<h2>7. Orientación del casco</h2>
<p>El casco se orienta con este orden de prioridad:
<b>Heading</b> (orientación física) → <b>COG</b> (dirección de desplazamiento)
→ <b>bearing</b> calculado entre posiciones. La estela nunca se usa como
rumbo; sirve sólo de comprobación visual.</p>
<p><b>Corrección de montaje.</b> El compás GNSS de doble antena de SafePilot
puede ir montado girado respecto al eje del buque. El log lo declara en
<i>headingOffset</i> de <code>#OwnVes</code>, y en ese caso
<code>$HEHDT</code> entrega el rumbo de la línea base entre antenas, no el del
buque. La aplicación resta ese offset antes de dibujar. Comprobado contra el
propio AIS del buque: sin corregir la diferencia era de −88.6°; corregida es
de +1.4°.</p>
<p class='n'>Ese ajuste sólo afecta al dibujo. La columna
<code>Heading_deg</code> de NavigationData.csv conserva el valor tal como lo
entrega el sensor.</p>
<p>El botón <b>Comprobar orientación del casco</b>, abajo, ejecuta las pruebas
de rotación en los rumbos cardinales e intermedios.</p>

<h2>8. Suavizado visual de la trayectoria</h2>
<p>Sobre la carta aparecen a veces <b>ganchos</b>: la estela avanza recta,
salta de golpe dos o tres metros de costado y vuelve en el punto siguiente.
No es movimiento del buque. El propio archivo lo dice: <code>$GNGST</code>
declara el error de posición —1.66&nbsp;m de mediana y 2.11&nbsp;m en el
percentil 90 en el log de referencia— y las muestras llegan a 1&nbsp;Hz. Un
buque de 200&nbsp;m de eslora no se desplaza tres metros de costado y regresa
en dos segundos.</p>
<p>El control <b>Suavizar trayectoria</b> de las dos pestañas de mapa aplica
una mediana móvil, que borra ese apartado, y un ajuste local de segundo grado,
que quita el temblor que queda sin comerse las maniobras: por ser de segundo
grado describe la curvatura, de modo que una caída sostenida se sigue viendo.
Ningún punto se aparta más de <b>12&nbsp;m</b> de su posición registrada.</p>
<p class='n'>Afecta <b>sólo al dibujo</b>: carta, reproducción y vídeo. Los
CSV, la tabla de Navegación, la bitácora y el panel de dimensiones siguen
mostrando la posición tal como está en el archivo. Se desactiva desde el mismo
control para ver el dato crudo. El botón <b>Comprobar suavizado</b>, abajo,
verifica que el ruido desaparece, que una caída de 90° se recorta menos de
seis metros y que los datos de la trayectoria no cambian.</p>

<h2>9. El casco no para de girar</h2>
<p>Arreglada la estela quedaba el casco, que seguía moviéndose sobre sí mismo.
Medido sobre el rumbo registrado del log de referencia: <b>23.6°</b> de giro
neto en una hora, pero <b>6673.6°</b> acumulados. Eran dos cosas distintas.</p>

<p><b>Un error, ya corregido.</b> El buque propio también se oye a sí mismo por
AIS. Esas filas traen 79°, que es el rumbo bueno, porque salen de su
girocompás. Pero se les estaba restando igualmente el <i>headingOffset</i> de
90° del compás de doble antena, y quedaban en 349°: <b>88° atravesadas</b>, 36
veces por hora. La corrección de montaje ahora mira el <b>origen de cada
fila</b>, no sólo de qué buque es. Sólo eso bajó el peor salto de <b>89.39° a
3.18°</b>.</p>

<p><b>El vaivén que quedaba.</b> El resto es balanceo del gobierno y ruido del
compás. El control <b>Casco</b>, junto al de suavizado, ofrece tres modos:</p>
<ul>
<li><b>Rumbo registrado</b> — el dato tal cual.</li>
<li><b>Rumbo suavizado</b> (por omisión) — el mismo rumbo promediado de forma
circular sobre una ventana cuatro veces más larga que la de la posición. Un
ángulo no se promedia como un número cualquiera: entre 359° y 1° hay dos
grados, no 358, así que se promedian el seno y el coseno por separado. Quita el
vaivén y <b>conserva el ángulo de deriva</b>: si el buque va atravesado, se
sigue viendo atravesado.</li>
<li><b>Según la trayectoria</b> — la proa apunta a donde el buque se dirige.
Deja el casco recto sobre su derrota, pero deja de verse la deriva.</li>
</ul>
<p class='n'>Se eligió «Rumbo suavizado» por omisión porque es el que gana en
todas las embarcaciones del log de referencia, no por prudencia. «Según la
trayectoria» pierde en las pistas del AIS, cuyas posiciones llegan espaciadas y
con ruido: una dirección calculada sobre ellas baila más que el propio compás.
Cuando el buque no tiene arrancada, o cuando la dirección calculada discrepa del
compás más de 60° —lo que delata posiciones fuera de secuencia—, manda el
compás.</p>
<p class='n'>Nada de esto toca los datos: la columna <code>Heading_deg</code> de
NavigationData.csv conserva el valor tal como lo entrega el sensor, y el panel
de dimensiones muestra el rumbo registrado, la corrección aplicada y cuánto ha
movido la estabilización.</p>

<h2>10. Velocidad y rumbo sobre el mapa</h2>
<p>Junto a «Nombres sobre el mapa», las dos pestañas de mapa traen las casillas
<b>Velocidad</b> y <b>Rumbo</b>. Cada una añade su dato al rótulo de la
embarcación:</p>
<p><code>FEDERAL IMPACT&nbsp;&nbsp;0.2 kn&nbsp;&nbsp;077°</code></p>
<p>Las tres se encienden y se apagan por separado. Si apagas el nombre y dejas
las otras dos, el rótulo queda sólo con los números; si apagas las tres, no se
escribe nada.</p>
<ul>
<li>La <b>velocidad</b> sale de la columna <code>SOG_kn</code>, que traen tanto
las filas de navegación como las del AIS, y se escribe en nudos con un decimal.</li>
<li>El <b>rumbo</b> es el mismo con el que se orienta el casco —sale de la misma
función—, de modo que el número escrito y el buque dibujado no pueden
contradecirse. Se escribe con tres cifras, como es costumbre en la mar.</li>
</ul>
<p class='n'>Cuando el archivo no trae el dato se escribe una raya, nunca un
cero: no tener velocidad y estar parado no son lo mismo. El diálogo de vídeo
hereda cómo esté la pestaña y permite cambiarlo para cada vídeo.</p>

<h2>11. Si algo falla</h2>
<p>La aplicación escribe un registro con fecha, hora, nivel, módulo, mensaje y
traza. El botón de abajo lo abre.</p>

<h2>Nota</h2>
<p>Los CSV y los vídeos que genera esta herramienta son <b>insumo técnico</b>.
Su validación y cualquier conclusión operativa corresponden al usuario
responsable y a los procesos de revisión de la ACP.</p>
<p class='n'>Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).</p>
"""
