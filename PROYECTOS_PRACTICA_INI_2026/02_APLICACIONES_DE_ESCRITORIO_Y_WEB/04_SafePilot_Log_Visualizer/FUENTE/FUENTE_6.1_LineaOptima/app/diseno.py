"""Composición de escritorio: controles reales sobre el motor único de la app."""
import os
from PySide6 import QtCore, QtGui, QtWidgets
from .widgets.cabecera import Cabecera
from .widgets.comunes import icono

CSS = '''
QMainWindow, QWidget#contenido {background:#edf2f8;}
QFrame#banda {background:#fff;border:1px solid #dfe7f1;border-radius:8px;}
QLabel#etiquetaCampo {font-size:10px;color:#31567d;font-weight:600;}
QPushButton#procesar, QPushButton#video {background:#ba153d;color:white;border:1px solid #d41d4d;border-radius:6px;font-weight:600;padding:8px 14px;}
QPushButton#procesar:hover, QPushButton#video:hover {background:#d11b48;}
QPushButton#procesar:disabled {background:#d7b4bf;color:#fff;}
QTabWidget#principal::pane {border:0;background:transparent;}
QTabWidget#principal>QTabBar::tab {background:#092a4b;color:#c8dbef;border:0;min-height:34px;padding:7px 15px;font-weight:500;}
QTabWidget#principal>QTabBar::tab:selected {background:#0065d7;color:#fff;border:1px solid #559be9;border-radius:5px;}
QTabWidget#principal>QTabBar {background:#092a4b;}
QFrame#reproduccion {background:rgba(7,39,62,237);border:1px solid #66899d;border-radius:10px;}
QFrame#reproduccion QLabel {color:#eef6ff;font-size:11px;}
QFrame#reproduccion QComboBox {background:#183b56;color:#ffffff;border:1px solid #547186;padding:4px;}
/* El desplegable NO hereda el blanco de la barra oscura.
   El popup de un QComboBox es hijo suyo, asi que heredaba `color:white`
   mientras su fondo lo ponia el tema general en blanco: el resultado era
   texto blanco sobre fondo blanco, y solo se leia el elemento resaltado.
   Aqui se fija el par fondo/texto de forma explicita, que es lo unico que
   evita que una herencia futura lo vuelva a romper. */
QFrame#reproduccion QComboBox QAbstractItemView {
    background:#ffffff; color:#13293d;
    border:1px solid #547186; outline:0;
    selection-background-color:#0065d7; selection-color:#ffffff;
}
QFrame#reproduccion QComboBox QAbstractItemView::item {
    color:#13293d; padding:4px 8px;
}
QFrame#reproduccion QComboBox QAbstractItemView::item:selected {
    background:#0065d7; color:#ffffff;
}
QFrame#reproduccion QComboBox QAbstractItemView::item:hover {
    background:#e2edfc; color:#0a3b73;
}
QFrame#flotante {background:rgba(255,255,255,238);border:1px solid #d1dfea;border-radius:7px;}
QListWidget {border:0;background:transparent;outline:0;}
QListWidget::item {min-height:44px;border-radius:5px;padding:3px 4px;}
QListWidget::item:selected {background:#e2edfc;color:#0a3b73;}
/* Casillas de la lista de embarcaciones.
   Las casillas de una lista NO son QCheckBox: son QListView::indicator, y el
   tema solo estilaba QCheckBox::indicator. Al quedar sin estilo dentro de una
   hoja aplicada, Qt las pintaba como un cuadro negro macizo. Se definen aqui
   los tres estados con su par fondo/borde explicito. */
QListWidget::indicator {
    width:15px; height:15px; border-radius:3px;
    border:1px solid #b9c7d6; background:#ffffff;
}
QListWidget::indicator:hover { border-color:#0065d7; }
QListWidget::indicator:checked {
    border:1px solid #0065d7; background:#0065d7;
    image:url(:/qt-project.org/styles/commonstyle/images/standardbutton-apply-16.png);
}
QListWidget::indicator:indeterminate {
    border:1px solid #0065d7; background:#b7d3f5;
}
QListWidget::indicator:disabled { border-color:#d7dee6; background:#f3f5f8; }
QSplitter::handle {background:transparent;width:9px;}
'''

class BandaAdaptable(QtWidgets.QFrame):
    def preparar(self,fields):
        previous=QtWidgets.QWidget(self)
        previous.setLayout(self.layout());previous.hide()
        self.fields=fields
        self.grid=QtWidgets.QGridLayout(self)
        self.grid.setContentsMargins(12,7,12,8);self.grid.setSpacing(9)
        self.compact=None;self.reflow()
    def reflow(self):
        if not hasattr(self,'fields'):return
        compact=self.width()<1160
        if compact==self.compact:return
        self.compact=compact
        while self.grid.count():self.grid.takeAt(0)
        for i,item in enumerate(self.fields):
            row,col=(i//3,i%3) if compact else (0,i)
            self.grid.addWidget(item,row,col)
            item.show()
        for i in range(6):self.grid.setColumnStretch(i,(3,3,3,1,2,0)[i] if not compact else (1 if i<3 else 0))
    def resizeEvent(self,event):
        super().resizeEvent(event);self.reflow()

class PoliticaVentana(QtCore.QObject):
    def __init__(self,w):super().__init__(w);self.w=w
    def eventFilter(self,obj,event):
        if event.type()==QtCore.QEvent.Resize:
            QtCore.QTimer.singleShot(0,self.aplicar)
        return False
    def aplicar(self):
        w=self.w
        if not hasattr(w,'panel_escala'):return
        p=w.panel_escala
        compact=w.width()<1200
        if getattr(p,'_compact_layout',None)==compact:return
        p._compact_layout=compact
        p.derecha.setVisible(not compact and not p.btn_ampliar.isChecked())
        p.btn_ficha_compacta.setVisible(compact)
        p.mapa.setMinimumSize(330,200 if compact else 300)
        w.cabecera.setFixedHeight(54 if compact else 68)
        p.btn_fondo_sat.setVisible(not compact)
        p.btn_opciones_mapa.setText('Capas' if compact else 'Capas y rótulos')
        p.btn_centrar.setText('Canal' if compact else 'Ver canal')
        p.chk_seguir.setText('Cámara' if compact else 'Seguir cámara')
        p.barra_replay.btn_stop.setVisible(not compact)
        p.barra_replay.btn_video.setText('Vídeo' if compact else 'Generar vídeo')
        p.barra_replay.reloj.setMinimumWidth(58 if compact else 125)
        p._zoom_layout.setContentsMargins(0,55 if compact else 80,12,0)

def campo(title, widget):
    box=QtWidgets.QWidget()
    layout=QtWidgets.QVBoxLayout(box)
    layout.setContentsMargins(0,0,0,0);layout.setSpacing(4)
    label=QtWidgets.QLabel(title);label.setObjectName('etiquetaCampo')
    layout.addWidget(label);layout.addWidget(widget)
    return box

def construir_ventana(w):
    central=QtWidgets.QWidget();central.setObjectName('contenido')
    w.setCentralWidget(central)
    main=QtWidgets.QVBoxLayout(central);main.setContentsMargins(0,0,0,0);main.setSpacing(0)
    w.cabecera=Cabecera();w.cabecera.setFixedHeight(68);main.addWidget(w.cabecera)
    # Se conservan todos los controles de procesamiento y exportación en el
    # diálogo de archivos/filtros. Los más usados se reubican en la banda.
    w.dialogo_datos=QtWidgets.QDialog(w)
    w.dialogo_datos.setWindowTitle('Archivos, filtros y exportación')
    w.dialogo_datos.resize(1050,660)
    dl=QtWidgets.QVBoxLayout(w.dialogo_datos)
    scroll=QtWidgets.QScrollArea();scroll.setWidgetResizable(True)
    w.panel_preparacion=QtWidgets.QWidget();prep=QtWidgets.QVBoxLayout(w.panel_preparacion)
    prep.addWidget(w._tarjeta_archivos());prep.addWidget(w._tarjeta_opciones());prep.addWidget(w._tarjeta_busqueda())
    scroll.setWidget(w.panel_preparacion);dl.addWidget(scroll)
    close=QtWidgets.QPushButton('Cerrar');close.clicked.connect(w.dialogo_datos.hide);dl.addWidget(close,0,QtCore.Qt.AlignRight)
    w.panel_preparacion.setMinimumWidth(980)
    body=QtWidgets.QWidget();layout=QtWidgets.QVBoxLayout(body)
    layout.setContentsMargins(12,10,12,0);layout.setSpacing(9)
    main.addWidget(body,1)
    tabs=w._pestanas();tabs.setObjectName('principal');tabs.setTabPosition(QtWidgets.QTabWidget.South)
    tabs.setDocumentMode(True);tabs.tabBar().setExpanding(True);tabs.tabBar().setUsesScrollButtons(True)
    band=BandaAdaptable();band.setObjectName('banda');row=QtWidgets.QHBoxLayout(band)
    row.setContentsMargins(12,8,12,10);row.setSpacing(12)
    w.btn_panel_datos=QtWidgets.QToolButton();w.btn_panel_datos.setCheckable(True)
    w.btn_panel_datos.setText('Abrir archivos de log…');w.btn_panel_datos.setIcon(icono('archivo'))
    w.btn_panel_datos.setToolButtonStyle(QtCore.Qt.ToolButtonTextBesideIcon)
    w.btn_panel_datos.setMinimumWidth(175);w.btn_panel_datos.setSizePolicy(QtWidgets.QSizePolicy.Expanding,QtWidgets.QSizePolicy.Fixed)
    w.btn_panel_datos.clicked.connect(lambda _: w.dialogo_datos.show())
    w.dialogo_datos.finished.connect(lambda _: w.btn_panel_datos.setChecked(False))
    row.addWidget(campo('Archivo de log',w.btn_panel_datos),3)
    datebox=QtWidgets.QWidget();dates=QtWidgets.QHBoxLayout(datebox);dates.setContentsMargins(0,0,0,0);dates.setSpacing(3)
    for d in (w.desde,w.hasta):
        d.setDisplayFormat('MM-dd HH:mm:ss');d.setFixedWidth(118);dates.addWidget(d)
    row.addWidget(campo('Rango de fecha y hora · local',datebox),0)
    combo=w.panel_escala.combo_seguido;combo.setMinimumWidth(130);combo.setMaximumWidth(16777215)
    combo.setMinimumContentsLength(12)
    row.addWidget(campo('Embarcación',combo),3)
    source=w.panel_escala.combo_fuente_seguida;source.setFixedWidth(112)
    row.addWidget(campo('Fuente del buque',source),0)
    w.campo_texto.setMinimumWidth(100);w.campo_texto.setPlaceholderText('Buscar registros…')
    w.campo_texto.setToolTip('Escribe el texto y pulsa Enter para buscar en los registros.')
    row.addWidget(campo('Búsqueda',w.campo_texto),2)
    filters=QtWidgets.QPushButton('Filtros');filters.setIcon(icono('buscar'))
    filters.clicked.connect(w.dialogo_datos.show);row.addWidget(filters,0,QtCore.Qt.AlignBottom)
    w.btn_procesar.setText('Procesar');w.btn_procesar.setObjectName('procesar');row.addWidget(w.btn_procesar,0,QtCore.Qt.AlignBottom)
    fields=[row.itemAt(i).widget() for i in range(5)]
    actions=QtWidgets.QWidget();actions_row=QtWidgets.QHBoxLayout(actions);actions_row.setContentsMargins(0,13,0,0)
    actions_row.addWidget(filters);actions_row.addWidget(w.btn_procesar)
    band.preparar(fields+[actions])
    layout.addWidget(band)
    progress=QtWidgets.QHBoxLayout();progress.setContentsMargins(0,0,0,0)
    for x in (w.barra_progreso,w.lbl_progreso,w.btn_cancelar): progress.addWidget(x)
    layout.addLayout(progress)
    layout.addWidget(tabs,1)
    w.lbl_sesion=QtWidgets.QLabel('Mapa del Canal incluido · Sin conexión')
    w.lbl_sesion.setVisible(False)
    w._barra_estado()
    # Evita que una leyenda extensa imponga un ancho de ventana gigantesco.
    w.lbl_estado.setMinimumWidth(100);w.lbl_estado.setMaximumWidth(16777215)
    w.lbl_estado.setSizePolicy(QtWidgets.QSizePolicy.Ignored,QtWidgets.QSizePolicy.Preferred)
    def files_changed():
        paths=w.zona_archivos.rutas()
        label=os.path.basename(paths[0]) if len(paths)==1 else f'{len(paths)} archivos de log' if paths else 'Abrir archivos de log…'
        w.btn_panel_datos.setText(QtGui.QFontMetrics(w.font()).elidedText(label,QtCore.Qt.ElideMiddle,235))
        w.btn_panel_datos.setToolTip('\n'.join(paths) if paths else 'Abrir, agregar o quitar logs')
    w.zona_archivos.cambio.connect(files_changed)
    QtWidgets.QApplication.instance().setStyleSheet(QtWidgets.QApplication.instance().styleSheet()+CSS)
    w._politica_visual=PoliticaVentana(w);w.installEventFilter(w._politica_visual)
    QtCore.QTimer.singleShot(0,w._politica_visual.aplicar)

def modernizar_panel(panel):
    # Transferir el layout conserva los menús, señales y controles avanzados.
    old=QtWidgets.QWidget(panel);old.setLayout(panel.layout());old.hide();panel._controles_originales=old
    root=QtWidgets.QVBoxLayout(panel);root.setContentsMargins(0,0,0,0);root.setSpacing(0)
    panel.division=QtWidgets.QSplitter(QtCore.Qt.Horizontal)
    panel.division.setChildrenCollapsible(False)
    panel.panel_buques.setMinimumWidth(215);panel.panel_buques.setMaximumWidth(275)
    panel.division.addWidget(panel.panel_buques)
    center=QtWidgets.QWidget();grid=QtWidgets.QGridLayout(center)
    grid.setContentsMargins(0,0,0,0);grid.setSpacing(0)
    panel.mapa.setMinimumSize(400,300)
    grid.addWidget(panel.mapa,0,0)
    # Barra flotante del mapa. Ninguna segunda vista ni reloj independiente.
    floating=QtWidgets.QWidget();fl=QtWidgets.QHBoxLayout(floating);fl.setContentsMargins(12,12,12,0);fl.setSpacing(6)
    controls=QtWidgets.QFrame();controls.setObjectName('flotante');cl=QtWidgets.QHBoxLayout(controls);cl.setContentsMargins(5,4,5,4);cl.setSpacing(4)
    panel.btn_fondo_mapa.setText('Mapa');panel.btn_fondo_mapa.setChecked(True)
    panel.btn_fondo_sat.setVisible(True);panel.btn_fondo_sat.setEnabled(False)
    panel.btn_fondo_sat.setToolTip('El paquete incluido es cartográfico. No se suministró un mapa satelital offline.')
    cl.addWidget(panel.btn_fondo_mapa);cl.addWidget(panel.btn_fondo_sat)
    cl.addWidget(panel.btn_opciones_mapa)
    panel.dialogo_visual=QtWidgets.QDialog(panel);panel.dialogo_visual.setWindowTitle('Representación del mapa')
    form=QtWidgets.QFormLayout(panel.dialogo_visual)
    form.addRow('Trayectoria:',panel.combo_suave);form.addRow('Orientación del casco:',panel.combo_orient)
    form.addRow('Estela:',panel.barra_replay.combo_estela)
    explain=QtWidgets.QLabel('Heading orienta el casco. COG indica el desplazamiento.\nPueden diferir por deriva o marcha atrás. Los registros se conservan.');explain.setWordWrap(True);form.addRow(explain)
    button=QtWidgets.QPushButton('Cerrar');button.clicked.connect(panel.dialogo_visual.hide);form.addRow(button)
    visual=QtWidgets.QToolButton();visual.setText('Ajustes');visual.clicked.connect(panel.dialogo_visual.show);cl.addWidget(visual)
    fl.addWidget(controls);fl.addStretch(1)
    # Estos selectores se trasladan después a la banda superior de la ventana.
    # También quedan utilizables si el panel se abre de forma independiente.
    panel.combo_seguido.setMinimumWidth(100);panel.combo_seguido.setMaximumWidth(190)
    fl.addWidget(panel.combo_seguido)
    panel.btn_seguir_reproducir.setText('Seguir')
    panel.btn_seguir_reproducir.setIcon(icono('play','#ffffff'))
    panel.btn_seguir_reproducir.setToolTip('Seguir y reproducir la embarcación seleccionada')
    fl.addWidget(panel.btn_seguir_reproducir)
    panel.btn_ficha_compacta=QtWidgets.QPushButton('Ficha')
    def open_info():
        if not hasattr(panel,'_dialogo_ficha'):
            panel._dialogo_ficha=QtWidgets.QDialog(panel);panel._dialogo_ficha.setWindowTitle('Información de la embarcación')
            panel._dialogo_ficha.resize(360,570);QtWidgets.QVBoxLayout(panel._dialogo_ficha)
        dialog=panel._dialogo_ficha;dialog.layout().addWidget(panel.derecha);panel.derecha.show()
        def restore(_):
            panel.division.addWidget(panel.derecha)
            panel.derecha.setVisible(not getattr(panel,'_compact_layout',False))
            dialog.finished.disconnect(restore)
        dialog.finished.connect(restore);dialog.show()
    panel.btn_ficha_compacta.clicked.connect(open_info);panel.btn_ficha_compacta.hide();fl.addWidget(panel.btn_ficha_compacta)
    panel.chk_seguir.setStyleSheet('QCheckBox {background:white;padding:7px;border-radius:6px;color:#103e68;}')
    panel.chk_seguir.setText('Seguir cámara');fl.addWidget(panel.chk_seguir)
    panel.btn_centrar_buque.setText('');panel.btn_centrar_buque.setIcon(icono('brujula'));panel.btn_centrar_buque.setToolTip('Centrar en la embarcación seleccionada');fl.addWidget(panel.btn_centrar_buque)
    panel.btn_centrar.setText('Ver canal');fl.addWidget(panel.btn_centrar)
    grid.addWidget(floating,0,0,QtCore.Qt.AlignTop)
    zoom=QtWidgets.QWidget();zl=QtWidgets.QVBoxLayout(zoom);zl.setContentsMargins(0,80,12,0);zl.setSpacing(3)
    panel._zoom_layout=zl
    north=QtWidgets.QLabel('▲\nN');north.setAlignment(QtCore.Qt.AlignCenter);north.setFixedSize(38,42)
    north.setStyleSheet('background:#092d4b;color:white;border-radius:19px;font-weight:700;')
    zl.addWidget(north);zl.addWidget(panel.btn_mas);zl.addWidget(panel.btn_menos);zl.addStretch()
    grid.addWidget(zoom,0,0,QtCore.Qt.AlignTop|QtCore.Qt.AlignRight)
    bottom=QtWidgets.QWidget();bl=QtWidgets.QVBoxLayout(bottom);bl.setContentsMargins(12,0,12,24);bl.setSpacing(0)
    panel.barra_replay.setObjectName('reproduccion');panel.barra_replay.layout().setContentsMargins(9,7,9,7)
    title=panel.barra_replay.layout().itemAt(0).widget()
    if title: title.hide()
    panel.barra_replay.btn_video.setText('Generar vídeo');panel.barra_replay.btn_video.setObjectName('video')
    panel.barra_replay.reloj.setMinimumWidth(125);panel.barra_replay.reloj.setStyleSheet('color:#f0f6ff;font-size:10px;')
    panel.barra_replay.combo_velocidad.setFixedWidth(62)
    for label in panel.barra_replay.findChildren(QtWidgets.QLabel):
        if label.text() == 'Estela:': label.hide()
    panel.btn_ampliar.setText('⛶');panel.btn_ampliar.setFixedWidth(34)
    replayrow=panel.barra_replay.layout().itemAt(1).layout()
    replayrow.insertWidget(replayrow.count()-1,panel.btn_ampliar)
    bl.addWidget(panel.barra_replay);grid.addWidget(bottom,0,0,QtCore.Qt.AlignBottom)
    panel.division.addWidget(center)
    panel.panel_dimensiones.setMinimumWidth(240);panel.panel_dimensiones.setMaximumWidth(310)
    panel.panel_dimensiones.esquema.setMinimumHeight(115);panel.panel_dimensiones.esquema.setMaximumHeight(140)
    panel.derecha.setMinimumWidth(250);panel.derecha.setMaximumWidth(325)
    panel.division.addWidget(panel.derecha)
    panel.division.setStretchFactor(0,0);panel.division.setStretchFactor(1,1);panel.division.setStretchFactor(2,0)
    panel.division.setSizes([220,1000,260]);root.addWidget(panel.division,1)
    panel.chk_atenuar.setChecked(False)
    panel.mapa.opciones.leyenda=False
    panel.mapa.opciones.logo=False
    vector=QtGui.QAction('Vector de desplazamiento (COG)',panel._menu_capas)
    vector.setCheckable(True)
    vector.setChecked(True)
    panel._acciones_capas.append(vector)
    panel._menu_capas.addAction(vector)
    def show_vector(value):panel.mapa.opciones.vector_cog=value;panel.mapa.update()
    vector.toggled.connect(show_vector)
    panel.lbl_seguimiento.setVisible(False)

def configurar_memoria(w):
    from processing import memoria
    dialog=QtWidgets.QDialog(w);dialog.setWindowTitle('Configuración de rendimiento');dialog.resize(440,260)
    form=QtWidgets.QFormLayout(dialog)
    total,free=memoria.estado()
    text=QtWidgets.QLabel(f'RAM física: {total/memoria.GIB:.1f} GiB\nDisponible ahora: {free/memoria.GIB:.1f} GiB\nPresupuesto de cachés útil; se ajusta al margen del sistema.')
    text.setWordWrap(True);form.addRow(text)
    choice=QtWidgets.QComboBox()
    for label,value in [('Automático',0),('Hasta 2 GB',2),('Hasta 4 GB',4),('Hasta 6 GB',6),('Hasta 8 GB',8),('Hasta 10 GB',10)]:choice.addItem(label,value)
    saved=QtCore.QSettings().value('rendimiento/ram_gb',0,type=int)
    choice.setCurrentIndex(max(0,choice.findData(saved)))
    form.addRow('Memoria:',choice)
    note=QtWidgets.QLabel('La app utiliza índices en disco, procesos de análisis separados\ny tablas paginadas. No reserva memoria vacía para acelerar.')
    note.setWordWrap(True);form.addRow(note)
    save=QtWidgets.QPushButton('Guardar');form.addRow(save)
    def apply():
        value=choice.currentData();QtCore.QSettings().setValue('rendimiento/ram_gb',value)
        os.environ['SAFEPILOT_MEMORY_GB']=str(value);dialog.accept()
    save.clicked.connect(apply);dialog.exec()
