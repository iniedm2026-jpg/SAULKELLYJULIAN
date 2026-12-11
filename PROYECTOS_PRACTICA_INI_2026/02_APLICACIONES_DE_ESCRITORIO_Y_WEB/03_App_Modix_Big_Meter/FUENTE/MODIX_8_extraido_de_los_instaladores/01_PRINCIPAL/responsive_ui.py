"""Distribución adaptable de las ventanas Qt sin recortar controles."""
from PyQt5 import QtCore as C,QtWidgets as W

class FlowLayout(W.QLayout):
    def __init__(self,parent=None):
        super().__init__(parent);self.items=[];self.setContentsMargins(0,0,0,0);self.setSpacing(8)
    def addItem(self,item):self.items.append(item)
    def count(self):return len(self.items)
    def itemAt(self,index):return self.items[index] if 0<=index<len(self.items) else None
    def takeAt(self,index):return self.items.pop(index) if 0<=index<len(self.items) else None
    def expandingDirections(self):return C.Qt.Horizontal
    def hasHeightForWidth(self):return True
    def heightForWidth(self,width):return self.arrange(C.QRect(0,0,max(1,width),0),True)
    def minimumSize(self):return C.QSize(0,32)
    def sizeHint(self):return C.QSize(650,self.heightForWidth(650))
    def setGeometry(self,rect):super().setGeometry(rect);self.arrange(rect,False)
    def arrange(self,rect,test):
        y=rect.y();gap=self.spacing();rows=[];row=[];used=0
        for item in self.items:
            widget=item.widget()
            if widget is None or widget.isHidden():continue
            width=min(max(1,rect.width()),max(widget.minimumWidth(),item.sizeHint().width()))
            width=min(width,widget.maximumWidth())
            if row and used+gap+width>rect.width():rows.append(row);row=[];used=0
            row.append([item,widget,width]);used+=width+(gap if len(row)>1 else 0)
        if row:rows.append(row)
        for row in rows:
            spare=rect.width()-sum(entry[2] for entry in row)-gap*(len(row)-1)
            growing=[entry for entry in row if entry[1].sizePolicy().horizontalPolicy()==W.QSizePolicy.Expanding]
            for index,entry in enumerate(growing):
                extra=min(max(0,spare//(len(growing)-index)),max(0,entry[1].maximumWidth()-entry[2]));entry[2]+=extra;spare-=extra
            height=0;heights=[]
            for item,widget,width in row:
                h=max(30,item.sizeHint().height())
                if widget.hasHeightForWidth():h=max(30,widget.heightForWidth(width))
                heights.append(h);height=max(height,h)
            x=rect.x()
            for (item,widget,width),h in zip(row,heights):
                if not test:item.setGeometry(C.QRect(x,y,width,h))
                x+=width+gap
            y+=height+gap
        return max(0,y-rect.y()-gap)

class MetricGrid(W.QWidget):
    def __init__(self,widgets):
        super().__init__();self.tiles=widgets;self.columns=0;self.grid=W.QGridLayout(self);self.grid.setContentsMargins(0,0,0,0);self.grid.setSpacing(8);self.setSizePolicy(W.QSizePolicy.Expanding,W.QSizePolicy.Fixed)
        for tile in widgets:
            tile.setMinimumWidth(0);tile.setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Preferred)
            for text in tile.findChildren(W.QLabel):text.setWordWrap(True);text.setMinimumWidth(0);text.setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Preferred)
        self.reflow(1000)
    def reflow(self,width):
        cols=6 if width>=1120 else 3 if width>=570 else 2 if width>=380 else 1
        if cols!=self.columns:
            self.columns=cols
            while self.grid.count():self.grid.takeAt(0)
            for index,tile in enumerate(self.tiles):self.grid.addWidget(tile,index//cols,index%cols)
            for i in range(6):self.grid.setColumnStretch(i,1 if i<cols else 0)
        for tile in self.tiles:
            for text in tile.findChildren(W.QLabel):
                if text.objectName()=='metric':text.setStyleSheet('font-size:16px;font-weight:800')
        row_height=84
        for tile in self.tiles:
            text_width=max(60,width//cols-24-34-14)
            heights=[max(text.fontMetrics().height(),text.heightForWidth(text_width)) for text in tile.findChildren(W.QLabel) if text.objectName() in ('metric','metricCaption')]
            row_height=max(row_height,sum(heights)+26)
        self.setFixedHeight(((len(self.tiles)+cols-1)//cols)*(row_height+8)-8);self.updateGeometry()
    def resizeEvent(self,event):super().resizeEvent(event);self.reflow(event.size().width())

def replace_row(parent,index):
    old=parent.itemAt(index).layout();widgets=[]
    while old.count():
        item=old.takeAt(0)
        if item.widget():widgets.append(item.widget())
    parent.takeAt(index);old.setParent(None);old.deleteLater();wrapper=W.QWidget();flow=FlowLayout(wrapper)
    for widget in widgets:flow.addWidget(widget)
    wrapper.setMinimumWidth(0);wrapper.setSizePolicy(W.QSizePolicy.Expanding,W.QSizePolicy.Preferred);parent.insertWidget(index,wrapper);return wrapper

def replace_metrics(parent,index):
    old=parent.itemAt(index).layout();widgets=[]
    while old.count():
        item=old.takeAt(0)
        if item.widget():widgets.append(item.widget())
    parent.takeAt(index);old.setParent(None);old.deleteLater();grid=MetricGrid(widgets);parent.insertWidget(index,grid);return grid

def wrap_toolbars(root):
    simple=(W.QPushButton,W.QCheckBox,W.QComboBox,W.QLineEdit,W.QSpinBox,W.QDoubleSpinBox,W.QLabel)
    for parent in list(root.findChildren(W.QVBoxLayout)):
        for index in reversed(range(parent.count())):
            row=parent.itemAt(index).layout()
            if not isinstance(row,W.QHBoxLayout):continue
            widgets=[row.itemAt(j).widget() for j in range(row.count()) if row.itemAt(j).widget()]
            if widgets and all(isinstance(w,simple) for w in widgets):replace_row(parent,index)

def relax(root):
    for label in root.findChildren(W.QLabel):
        if label.objectName() not in ('brand',):label.setWordWrap(True)
        label.setMinimumWidth(0)
    for combo in root.findChildren(W.QComboBox):
        combo.setMinimumContentsLength(10);combo.setSizeAdjustPolicy(W.QComboBox.AdjustToMinimumContentsLengthWithIcon);combo.setMinimumWidth(100);combo.setSizePolicy(W.QSizePolicy.Expanding,W.QSizePolicy.Fixed)
    for form in root.findChildren(W.QFormLayout):form.setRowWrapPolicy(W.QFormLayout.WrapLongRows);form.setFieldGrowthPolicy(W.QFormLayout.AllNonFixedFieldsGrow)
    for tabs in root.findChildren(W.QTabWidget):tabs.setMinimumWidth(0);tabs.tabBar().setUsesScrollButtons(True);tabs.tabBar().setExpanding(False)

class Responsive(C.QObject):
    def __init__(self,window,content,area,main=True,side=None,metrics=None):
        super().__init__(window);self.window=window;self.content=content;self.area=area;self.main=main;self.side=side;self.metrics=metrics;self.queued=False;self.mode=None
        self.nav_text=[b.text() for b in window.nav_buttons] if main else []
        self.brand=side.findChild(W.QLabel,'brand') if side else None
        self.brand_text=self.brand.text() if self.brand else ''
        self.splits=list(content.findChildren(W.QSplitter));self.split=next((s for s in self.splits if s.count()==2 and s.widget(0).isAncestorOf(window.view)),None)
        if self.split:
            self.split.setChildrenCollapsible(False)
            for i in range(self.split.count()):self.split.widget(i).setMinimumWidth(0);self.split.widget(i).setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Preferred)
        window.view.setMinimumSize(0,220);window.video.setMinimumSize(0,150)
        if main:
            window.pages.setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Expanding);window.pages.setMinimumWidth(0);window.pages.currentChanged.connect(self.schedule)
            self.prep_split=next(iter(window.preparation.findChildren(W.QSplitter)),None)
            window.preparation.list.setMinimumWidth(0)
            for i in range(window.tabs.count()):
                page=window.tabs.widget(i)
                if isinstance(page,(W.QPlainTextEdit,W.QScrollArea)):continue
                title=window.tabs.tabText(i);window.tabs.removeTab(i);scroll=W.QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(W.QFrame.NoFrame);scroll.setWidget(page);scroll.setMinimumSize(0,140);window.tabs.insertTab(i,scroll,title)
            # Las páginas grandes no deben imponer su altura mínima a todas las otras.
            for i in range(window.pages.count()):
                page=window.pages.widget(i)
                if isinstance(page,W.QScrollArea):continue
                window.pages.removeWidget(page);scroll=W.QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(W.QFrame.NoFrame);scroll.setMinimumSize(0,0);scroll.setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Ignored);scroll.setWidget(page);window.pages.insertWidget(i,scroll)
            window.pages.setCurrentIndex(0)
        window.installEventFilter(self);area.viewport().installEventFilter(self);self.apply()
        screen=window.screen() or W.QApplication.primaryScreen()
        if screen:
            bounds=screen.availableGeometry();width=min(1600 if main else 1460,max(640,bounds.width()-48));height=min(1000 if main else 930,max(480,bounds.height()-56));window.setMinimumSize(640,480);window.resize(width,height);window.move(bounds.x()+(bounds.width()-width)//2,bounds.y()+(bounds.height()-height)//2)
        self.schedule()
    def eventFilter(self,obj,event):
        if event.type() in (C.QEvent.Resize,C.QEvent.Show):self.schedule()
        return False
    def schedule(self,*args):
        if not self.queued:self.queued=True;C.QTimer.singleShot(0,self.apply)
    def apply(self):
        self.queued=False
        if self.main:
            compact=self.window.width()<1450 or self.window.height()<700;self.side.setFixedWidth(66 if compact else 205);self.side.layout().setContentsMargins(6 if compact else 17,16,6 if compact else 17,16)
            if self.brand:self.brand.setText('M' if compact else self.brand_text);self.brand.setAlignment(C.Qt.AlignCenter if compact else C.Qt.AlignLeft)
            for label in self.side.findChildren(W.QLabel):
                if label is not self.brand:label.setVisible(not compact)
            short=['Monitor','Placa','Laminar','Cama','Ajustes','Control']
            for index,(button,text) in enumerate(zip(self.window.nav_buttons,self.nav_text)):
                button.setText(short[index] if compact and index<len(short) else text);button.setToolTip(text);button.setStyleSheet('padding:12px 3px;text-align:center;font-size:10px' if compact else '')
        width=max(1,self.area.viewport().width()-24);narrow=width<1040
        if self.metrics:self.metrics.reflow(width)
        if self.split and self.mode!=narrow:
            self.mode=narrow;self.split.setOrientation(C.Qt.Vertical if narrow else C.Qt.Horizontal)
            if narrow:
                self.split.widget(0).setMinimumHeight(330);self.split.widget(1).setMinimumHeight(470 if self.main else 430);self.split.setSizes([360,480])
            else:
                self.split.widget(0).setMinimumHeight(220);self.split.widget(1).setMinimumHeight(390 if self.main else 350);self.split.setSizes([max(420,width*3//5),max(340,width*2//5)])
        if self.main:
            page=self.window.pages.currentIndex();height=(880 if narrow else 470) if page==0 else 940 if page==1 and narrow else 560
            self.window.pages.setMinimumHeight(height)
            if self.prep_split:
                self.prep_split.setOrientation(C.Qt.Vertical if narrow else C.Qt.Horizontal);self.window.preparation.list.setMaximumHeight(130 if narrow else 16777215)
                self.window.preparation.view.setMinimumHeight(300 if narrow else 220)
        elif self.split:self.split.setMinimumHeight(800 if narrow else 420)
        self.content.updateGeometry()

def install_main(window):
    if hasattr(window,"studio_scene"):
        from studio_layout import install
        return install(window)
    root=window.centralWidget();outer=root.layout();side=outer.itemAt(0).widget();content=outer.itemAt(1).widget();layout=content.layout();metrics=replace_metrics(layout,3)
    relax(content);title=content.findChild(W.QLabel,'title');title.setSizePolicy(W.QSizePolicy.Expanding,W.QSizePolicy.Preferred);window.ip.setMinimumWidth(160);window.ip.setMaximumWidth(280);window.pw.setMinimumWidth(110);window.auto_download.setText('Cargar G-code automáticamente');wrap_toolbars(content);layout.setContentsMargins(12,12,12,12);layout.setSpacing(8)
    outer.removeWidget(content);area=W.QScrollArea();area.setWidgetResizable(True);area.setFrameShape(W.QFrame.NoFrame);area.setHorizontalScrollBarPolicy(C.Qt.ScrollBarAlwaysOff);area.setMinimumWidth(0);area.setWidget(content);outer.addWidget(area,1)
    window._responsive=Responsive(window,content,area,True,side,metrics)

def install_client(window):
    content=window.takeCentralWidget();layout=content.layout();metrics=replace_metrics(layout,2);relax(content);window.url.setMinimumWidth(260);window.url.setMaximumWidth(650);wrap_toolbars(content);layout.setContentsMargins(12,12,12,12);layout.setSpacing(8)
    area=W.QScrollArea();area.setWidgetResizable(True);area.setFrameShape(W.QFrame.NoFrame);area.setHorizontalScrollBarPolicy(C.Qt.ScrollBarAlwaysOff);area.setWidget(content);window.setCentralWidget(area);window._responsive=Responsive(window,content,area,False,None,metrics)
