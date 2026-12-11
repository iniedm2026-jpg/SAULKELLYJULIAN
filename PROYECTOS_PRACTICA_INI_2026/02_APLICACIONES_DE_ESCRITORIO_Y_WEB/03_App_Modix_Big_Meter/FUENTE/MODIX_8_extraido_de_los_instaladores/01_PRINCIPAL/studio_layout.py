"""Composición de MODIX BIGMETER UV4 a partir de los controles reales existentes."""
from PyQt5 import QtCore as C,QtWidgets as W
from ui_theme import label,button
from studio_widgets import AccentFrame,Header,VideoSurface,icon

def take(layout):
    items=[]
    while layout.count():items.append(layout.takeAt(0))
    return items

def build(window):
    root=window.centralWidget();outer=root.layout();side=outer.itemAt(0).widget();content=outer.itemAt(1).widget();v=content.layout();window.studio_content=content
    header_layout=v.itemAt(0).layout()
    for item in take(header_layout):
        if item.widget():item.widget().hide();item.widget().deleteLater()
    window.studio_header=Header();header_layout.addWidget(window.studio_header)
    # Tarjetas de conexión, conservando IP, contraseña y señales originales.
    row=v.itemAt(1).layout();old=take(row);other=[item.widget() for item in old if item.widget() and item.widget() not in (window.ip,window.pw)]
    ipcard=AccentFrame();ipcard.setMinimumWidth(270);ipcard.setMaximumWidth(440);ipcard.setSizePolicy(W.QSizePolicy.Expanding,W.QSizePolicy.Fixed);h=W.QHBoxLayout(ipcard);h.setContentsMargins(12,8,12,8);symbol=label('');symbol.setPixmap(icon('link','#ff153d',30).pixmap(30,30));h.addWidget(symbol);texts=W.QVBoxLayout();texts.setSpacing(0);texts.addWidget(label('IP del Duet','metricCaption'));window.ip.setMinimumWidth(135);window.ip.setStyleSheet('border:0;background:transparent;padding:2px;font-weight:700');texts.addWidget(window.ip);h.addLayout(texts,1);window.connection_badge=label('Sin conexión');window.connection_badge.setObjectName('connectionBadge');h.addWidget(window.connection_badge)
    pwcard=AccentFrame();pwcard.setMinimumWidth(185);pwcard.setMaximumWidth(320);pwcard.setSizePolicy(W.QSizePolicy.Expanding,W.QSizePolicy.Fixed);h=W.QHBoxLayout(pwcard);h.setContentsMargins(12,8,12,8);symbol=label('');symbol.setPixmap(icon('layers','#ff153d',30).pixmap(30,30));h.addWidget(symbol);texts=W.QVBoxLayout();texts.setSpacing(0);texts.addWidget(label('Contraseña Duet','metricCaption'));window.pw.setMinimumWidth(70);window.pw.setMaximumWidth(240);window.pw.setStyleSheet('border:0;background:transparent;padding:2px');texts.addWidget(window.pw);h.addLayout(texts,1);eye=W.QToolButton();eye.setIcon(icon('eye'));eye.setCheckable(True);eye.setToolTip('Mostrar contraseña');eye.toggled.connect(lambda checked:window.pw.setEchoMode(W.QLineEdit.Normal if checked else W.QLineEdit.Password));h.addWidget(eye);row.addWidget(ipcard);row.addWidget(pwcard)
    for widget in other:row.addWidget(widget)
    window.b_con.setMinimumHeight(42);window.b_con.setIcon(icon('link','#ffffff'));window.b_con.setText('Conectar')
    for widget in other:
        if isinstance(widget,W.QPushButton):
            if 'Abrir' in widget.text():widget.setIcon(icon('folder'))
            elif 'Traer' in widget.text():widget.setIcon(icon('upload'))
    # Métricas en tarjetas, con sus valores originales enlazados a telemetría.
    metrics=v.itemAt(3).layout()
    for index in range(metrics.count()):
        tile=metrics.itemAt(index).widget();old_items=take(tile.layout());labels=[item.widget() for item in old_items if item.widget()];h=W.QHBoxLayout();symbol=label('');symbol.setPixmap(icon(('printer','layers','file','heat','clock','timer')[index],'#ff163e',34).pixmap(34,34));symbol.setFixedWidth(38);h.addWidget(symbol);text=W.QVBoxLayout();text.setSpacing(3)
        for item in labels:text.addWidget(item)
        h.addLayout(text,1);tile.layout().addLayout(h);tile.layout().setContentsMargins(12,8,12,8)
    # Barra lateral compacta y reconocible como la referencia.
    nav=side.layout();old_buttons=list(window.nav_buttons);replacements=[]
    for index,(text,name) in enumerate(zip(('Monitor','Placa','Laminar','Cama','Ajustes','Control'),('monitor','cube','layers','bed','settings','control'))):
        old=old_buttons[index];position=nav.indexOf(old);nav.removeWidget(old);window.nav_group.removeButton(old);old.hide();old.deleteLater();b=W.QToolButton();b.setText(text);b.setIcon(icon(name));b.setIconSize(C.QSize(30,30));b.setToolButtonStyle(C.Qt.ToolButtonTextUnderIcon);b.setCheckable(True);b.setProperty('nav',True);b.setMinimumHeight(64);b.setSizePolicy(W.QSizePolicy.Expanding,W.QSizePolicy.Fixed);window.nav_group.addButton(b,index);b.clicked.connect(lambda checked=False,i=index:window.pages.setCurrentIndex(i));nav.insertWidget(position,b);replacements.append(b)
    window.nav_buttons=replacements;replacements[0].setChecked(True);side.findChild(W.QLabel,'brand').setText('M')
    for item in side.findChildren(W.QLabel):
        if item.objectName()!='brand':item.hide()
    window.studio_footer=label('●  Listo');window.studio_footer.setStyleSheet('color:#00e3a0');nav.addWidget(window.studio_footer)
    # Vista superior: modelo 3D y cámara con el mismo origen USB.
    monitor=window.pages.widget(0);mv=monitor.layout();old_scene=mv.takeAt(0).widget();actions=mv.takeAt(0).layout();old_model=old_scene.widget(0);old_model_items=take(old_model.layout())
    mode_row=old_model_items[3].layout();ghost_row=old_model_items[4].layout()
    for old_layout in (mode_row,ghost_row,actions):old_layout.setParent(None)
    old_model_items[0].widget().hide();old_model_items[0].widget().deleteLater();old_model_items[2].widget().hide();old_model_items[2].widget().deleteLater()
    model=AccentFrame();model_v=W.QVBoxLayout(model);model_v.setContentsMargins(12,10,12,10);h=W.QHBoxLayout();symbol=label('');symbol.setPixmap(icon('cube','#ff163e').pixmap(26,26));h.addWidget(symbol);h.addWidget(label('Modelo 3D · Vista de impresión','panelTitle'),1);fit=button('Ver placa');fit.setIcon(icon('cube'));fit.clicked.connect(window.fit_plate);h.addWidget(fit);model_v.addLayout(h);model_v.addWidget(window.view,1);window.view.setBackgroundColor((5,11,21));window.view.setMinimumHeight(190)
    cam=window.video.parentWidget();cv=cam.layout();old_title=cv.takeAt(0).widget();old_title.hide();old_title.deleteLater();old_video=window.video;surface=VideoSurface('CÁMARA USB DE ESTA PC\n\nSelecciona la cámara y pulsa Activar.');cv.replaceWidget(old_video,surface);old_video.hide();old_video.deleteLater();window.video=surface
    h=W.QHBoxLayout();symbol=label('');symbol.setPixmap(icon('camera','#ff163e').pixmap(26,26));h.addWidget(symbol);h.addWidget(label('Cámara USB en directo','panelTitle'),1);window.camera_online=label('● Sin imagen');h.addWidget(window.camera_online);expand=button('Ampliar');expand.setIcon(icon('expand'));expand.clicked.connect(window.expand_camera);h.addWidget(expand);cv.insertLayout(0,h);surface.doubleClicked.connect(window.expand_camera);surface.regionSelected.connect(window.set_visual_region)
    for b in cam.findChildren(W.QPushButton):
        if b.text()=='Activar':b.setIcon(icon('play','#ffffff'))
        elif b.text()=='Detener':b.setIcon(icon('pause'))
        elif b.text()=='↻':b.setText('');b.setIcon(icon('refresh'))
    window.studio_scene=W.QSplitter();window.studio_scene.setChildrenCollapsible(False);window.studio_scene.addWidget(model);cam.setParent(None);window.studio_scene.addWidget(cam);window.studio_scene.setSizes([800,510]);mv.addWidget(window.studio_scene,3)
    # Panel inferior de G-code: controles a la izquierda, código a la derecha.
    window.tabs.removeTab(0);controls=W.QWidget();control_v=W.QVBoxLayout(controls);control_v.setContentsMargins(10,10,10,10);control_v.addWidget(label('Vista por capas · Girar y acercar con el ratón','panelTitle'));control_v.addLayout(mode_row);control_v.addLayout(ghost_row);control_v.addWidget(window.slider);control_v.addWidget(window.line_lbl);control_v.addStretch();control_v.addLayout(actions)
    for b in controls.findChildren(W.QPushButton):
        for prefix,name in (('Pausar','pause'),('Reanudar','play'),('Cancelar','close'),('Subir','upload')):
            if b.text().startswith(prefix):b.setIcon(icon(name,'#ffffff' if prefix=='Pausar' else '#c6d5f7'));break
    code_split=W.QSplitter();code_split.setChildrenCollapsible(False);code_split.addWidget(controls);code_split.addWidget(window.code);window.code.show();code_split.setSizes([700,580]);window.studio_code_split=code_split;window.studio_layer_controls=controls;window.tabs.insertTab(0,code_split,icon('file'),'G-code');window.tabs.setTabIcon(1,icon('clock'));window.tabs.setTabIcon(2,icon('monitor'));window.tabs.setParent(None);mv.addWidget(window.tabs,2);window.tabs.setCurrentIndex(0);window.tabs.setMinimumHeight(240)
    telemetry=W.QWidget();tv=W.QVBoxLayout(telemetry);window.noz.setParent(None);v.removeWidget(window.hardware);tv.addWidget(window.hardware);tv.addWidget(window.noz);tv.addStretch();window.tabs.addTab(telemetry,'Telemetría');window.tabs.addTab(window.make_alert_page(),icon('alert','#ffcc55'),'Alertas e IA')
    old_scene.hide();old_scene.deleteLater()
    for i in range(v.count()):
        widget=v.itemAt(i).widget()
        if isinstance(widget,W.QPushButton) and widget.text()=='Ver placa completa':widget.hide()
    window.status.setWordWrap(True);window.status.hide()

class StudioResponsive(C.QObject):
    def __init__(self,window,content,area,side,metrics):
        super().__init__(window);self.window=window;self.content=content;self.area=area;self.side=side;self.metrics=metrics;self.queued=False;self.narrow=None;window.installEventFilter(self);area.viewport().installEventFilter(self);window.pages.currentChanged.connect(self.schedule);self.apply()
        screen=window.screen() or W.QApplication.primaryScreen();bounds=screen.availableGeometry();window.setMinimumSize(700,500);window.resize(min(1640,bounds.width()-30),min(1000,bounds.height()-45));window.move(bounds.x()+15,bounds.y()+15);self.schedule()
    def eventFilter(self,obj,event):
        if event.type() in (C.QEvent.Resize,C.QEvent.Show):self.schedule()
        return False
    def schedule(self,*args):
        if not self.queued:self.queued=True;C.QTimer.singleShot(0,self.apply)
    def apply(self):
        self.queued=False;w=max(1,self.area.viewport().width()-20);narrow=w<980;self.side.setFixedWidth(90 if self.window.width()>900 else 70);self.side.layout().setContentsMargins(4,12,4,8);self.metrics.reflow(w)
        for b in self.window.nav_buttons:
            compact=self.window.height()<=650;b.setMinimumHeight(52 if compact else 64);b.setIconSize(C.QSize(24,24) if compact else C.QSize(30,30));b.setStyleSheet('padding:4px 2px;font-size:11px' if compact else 'padding:7px 3px;font-size:12px')
        if self.narrow!=narrow:
            self.narrow=narrow;self.window.studio_scene.setOrientation(C.Qt.Vertical if narrow else C.Qt.Horizontal);self.window.studio_scene.setSizes([300,300] if narrow else [int(w*.61),int(w*.39)])
        vertical=w<720;split=self.window.studio_code_split;orientation=C.Qt.Vertical if vertical else C.Qt.Horizontal
        if split.orientation()!=orientation:split.setOrientation(orientation);split.setSizes([260,180] if vertical else [int(w*.53),int(w*.47)])
        controls=self.window.studio_layer_controls;control_width=w-24 if vertical else max(220,int(w*.53)-24);needed=max(230,controls.layout().totalHeightForWidth(control_width));controls.setMinimumHeight(needed);self.window.code.setMinimumHeight(140);tab_height=needed+(160 if vertical else 42);self.window.tabs.setMinimumHeight(tab_height)
        scene_height=530 if narrow else 280;self.window.studio_scene.setMinimumHeight(scene_height);self.window.pages.setMinimumHeight((scene_height+tab_height+16) if self.window.pages.currentIndex()==0 else 550)
        prep=self.window.preparation.findChildren(W.QSplitter)
        if prep:prep[0].setOrientation(C.Qt.Vertical if narrow else C.Qt.Horizontal);self.window.preparation.list.setMaximumHeight(120 if narrow else 16777215)

def install(window):
    from responsive_ui import replace_metrics,replace_row,relax,wrap_toolbars
    root=window.centralWidget();outer=root.layout();side=outer.itemAt(0).widget();content=outer.itemAt(1).widget();v=content.layout();metrics=replace_metrics(v,3);replace_row(v,1);relax(content);window.studio_header.findChild(W.QLabel,'studioTitle').setWordWrap(False);window.studio_header.partner.setWordWrap(False)
    for title in content.findChildren(W.QLabel,'panelTitle'):title.setWordWrap(False);title.setSizePolicy(W.QSizePolicy.Expanding,W.QSizePolicy.Preferred)
    for tile in metrics.tiles:
        for text in tile.findChildren(W.QLabel):
            if text.pixmap() is not None and not text.pixmap().isNull():text.setFixedWidth(34);text.setSizePolicy(W.QSizePolicy.Fixed,W.QSizePolicy.Preferred)
    wrap_toolbars(window.pages);v.setContentsMargins(12,4,12,8);v.setSpacing(8);window.pages.setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Expanding)
    for i in range(window.pages.count()):
        page=window.pages.widget(i)
        if isinstance(page,W.QScrollArea):continue
        window.pages.removeWidget(page);scroll=W.QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(W.QFrame.NoFrame);scroll.setWidget(page);scroll.setMinimumSize(0,0);scroll.setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Ignored);window.pages.insertWidget(i,scroll)
    window.pages.setCurrentIndex(0);outer.removeWidget(content);area=W.QScrollArea();area.setWidgetResizable(True);area.setFrameShape(W.QFrame.NoFrame);area.setHorizontalScrollBarPolicy(C.Qt.ScrollBarAlwaysOff);area.setMinimumWidth(0);area.setWidget(content);outer.addWidget(area,1);window._responsive=StudioResponsive(window,content,area,side,metrics)
