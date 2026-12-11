"""Controles vectoriales y vídeo con pintado directo, sin efectos de desenfoque."""
import time
from pathlib import Path
from PyQt5 import QtCore as C,QtGui as G,QtWidgets as W,QtSvg

PATHS={
 'monitor':'<rect x="3" y="4" width="26" height="18" rx="2"/><path d="M16 22v6M9 28h14"/>',
 'layers':'<path d="M3 11L16 3l13 8-13 8zM3 17l13 8 13-8M3 23l13 7 13-7"/>',
 'camera':'<path d="M4 9h6l3-4h7l3 4h5v19H4z"/><circle cx="16" cy="18" r="6"/>',
 'cube':'<path d="M16 2l13 7v14l-13 7-13-7V9zM3 9l13 8 13-8M16 17v13M10 5l13 8"/>',
 'printer':'<path d="M6 4h20v6H6zM3 11h26v15H3zM9 19h14v11H9zM8 15h2M23 15h2"/>',
 'file':'<path d="M7 2h12l7 7v21H7zM19 2v8h7M11 16h11M11 21h11M11 26h8"/>',
 'clock':'<circle cx="16" cy="17" r="12"/><path d="M16 8v10l6 3"/>',
 'timer':'<circle cx="16" cy="19" r="11"/><path d="M11 2h10M16 2v6M16 12v8l5-5M25 8l3-3"/>',
 'heat':'<path d="M12 19 V6 A4 4 0 0 1 20 6 V19 A8 8 0 1 1 12 19 Z M16 9 V24"/>',
 'settings':'<path d="M12 3h8l1 5 4 2 4-1 2 7-4 3-1 4 1 4-7 3-3-4-5-1-3 2-5-6 3-4V12L3 9l5-5z"/><circle cx="17" cy="16" r="5"/>',
 'control':'<path d="M3 7h26M3 16h26M3 25h26"/><circle cx="11" cy="7" r="3"/><circle cx="22" cy="16" r="3"/><circle cx="9" cy="25" r="3"/>',
 'folder':'<path d="M2 7h11l3 4h14v17H2zM2 7V4h11l3 3h12v4"/>',
 'link':'<path d="M13 10l5-5a7 7 0 0110 10l-5 5M19 22l-5 5A7 7 0 014 17l5-5M10 22l12-12"/>',
 'expand':'<path d="M3 12V3h9M20 3h9v9M29 20v9h-9M12 29H3v-9M3 3l9 9M29 3l-9 9M29 29l-9-9M3 29l9-9"/>',
 'play':'<path d="M9 4l20 12L9 28z"/>',
 'pause':'<path d="M10 5v22M22 5v22"/>',
 'close':'<path d="M6 6l20 20M26 6L6 26"/>',
 'refresh':'<path d="M27 14 C25 4 13 1 6 8 C-1 15 4 29 16 29 C20 29 24 27 26 24 M27 3 V14 H16"/>',
 'eye':'<path d="M2 16s6-10 14-10 14 10 14 10-6 10-14 10S2 16 2 16z"/><circle cx="16" cy="16" r="4"/>',
 'upload':'<path d="M16 23V3M8 11l8-8 8 8M3 22v8h26v-8"/>',
 'bed':'<path d="M3 7h26v20H3zM3 16c5-8 10 8 15 0s8 0 11 0"/>',
 'alert':'<path d="M16 2L1 29h30zM16 11v9M16 24v1"/>'}
def icon(name,color='#c6d5f7',size=26):
    svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><g fill="none" stroke="'+color+'" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">'+PATHS.get(name,PATHS['cube'])+'</g></svg>'
    renderer=QtSvg.QSvgRenderer(C.QByteArray(svg.encode()));pix=G.QPixmap(size,size);pix.fill(C.Qt.transparent);p=G.QPainter(pix);renderer.render(p);p.end();return G.QIcon(pix)

class AccentFrame(W.QFrame):
    def __init__(self,parent=None):super().__init__(parent);self.setObjectName('studioCard')
    def paintEvent(self,event):
        painter=G.QPainter(self);painter.setRenderHint(G.QPainter.Antialiasing);rect=C.QRectF(self.rect()).adjusted(1,1,-1,-1);bg=G.QLinearGradient(0,0,self.width(),self.height());bg.setColorAt(0,G.QColor('#101827'));bg.setColorAt(1,G.QColor('#070d17'));painter.setBrush(bg);edge=G.QLinearGradient(0,0,self.width(),0);edge.setColorAt(0,G.QColor('#fa1642'));edge.setColorAt(.45,G.QColor('#26344e'));edge.setColorAt(1,G.QColor('#008eff'));painter.setPen(G.QPen(G.QBrush(edge),1.2));painter.drawRoundedRect(rect,13,13)

class Header(W.QWidget):
    def __init__(self):
        super().__init__();self.setMinimumHeight(63);h=W.QHBoxLayout(self);h.setContentsMargins(2,6,8,6);title=W.QLabel('MODIX <span style="color:#ff173f">BIGMETER</span> <span style="color:#b9c9ef">UV4</span>');title.setObjectName('studioTitle');h.addWidget(title);self.partner=W.QLabel();self.partner.setObjectName('partner');self.partner.setPixmap(G.QPixmap(str(Path(__file__).with_name('assets')/'canal_panama_blanco.png')).scaled(230,49,C.Qt.KeepAspectRatio,C.Qt.SmoothTransformation));self.partner.setToolTip('Canal de Panamá');self.partner.setAccessibleName('Emblema del Canal de Panamá');h.addWidget(self.partner);h.addStretch();self.station=W.QLabel('●  Estación Principal');self.station.setObjectName('station');h.addWidget(self.station)
    def resizeEvent(self,event):super().resizeEvent(event);self.partner.setVisible(self.width()>750)
    def paintEvent(self,event):
        p=G.QPainter(self);p.setRenderHint(G.QPainter.Antialiasing)
        for offset,color in ((0,'#004585'),(90,'#005fbd'),(195,'#be1238')):
            x=self.width()-260+offset;p.setPen(G.QPen(G.QColor(color),9));p.drawLine(x+60,0,x,self.height())

class VideoSurface(W.QLabel):
    doubleClicked=C.pyqtSignal();regionSelected=C.pyqtSignal(tuple)
    def __init__(self,text=''):
        super().__init__(text);self.image=None;self.selecting=False;self.start_pos=None;self.current_pos=None;self.roi=None;self.setAlignment(C.Qt.AlignCenter);self.setMinimumSize(180,130);self.setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Ignored);self.setWordWrap(True);self.setObjectName('videoSurface')
    def setImage(self,image):self.image=image;self.update()
    def setText(self,text):self.image=None;super().setText(text)
    def clear(self):self.image=None;super().clear()
    def sizeHint(self):return C.QSize(480,270)
    def targetRect(self):
        if self.image is None:return C.QRectF(self.rect())
        size=self.image.size();size.scale(self.size(),C.Qt.KeepAspectRatio);return C.QRectF((self.width()-size.width())/2,(self.height()-size.height())/2,size.width(),size.height())
    def paintEvent(self,event):
        if self.image is None:super().paintEvent(event);return
        p=G.QPainter(self);p.fillRect(self.rect(),G.QColor('#050a12'));p.drawImage(self.targetRect(),self.image)
        rect=self.targetRect()
        if self.roi:
            a,b,c,d=self.roi;p.setPen(G.QPen(G.QColor('#00dcb3'),2));p.drawRect(C.QRectF(rect.x()+a*rect.width(),rect.y()+b*rect.height(),(c-a)*rect.width(),(d-b)*rect.height()))
        if self.selecting and self.start_pos is not None and self.current_pos is not None:p.setPen(G.QPen(G.QColor('#ff194b'),2,C.Qt.DashLine));p.drawRect(C.QRect(self.start_pos,self.current_pos).normalized())
    def mouseDoubleClickEvent(self,event):self.doubleClicked.emit()
    def mousePressEvent(self,event):
        if self.selecting and event.button()==C.Qt.LeftButton:self.start_pos=event.pos();self.current_pos=event.pos();self.update()
        else:super().mousePressEvent(event)
    def mouseMoveEvent(self,event):
        if self.selecting and self.start_pos is not None:self.current_pos=event.pos();self.update()
    def mouseReleaseEvent(self,event):
        if not self.selecting or self.start_pos is None:return
        selection=C.QRect(self.start_pos,event.pos()).normalized();target=self.targetRect();selection=C.QRectF(selection).intersected(target)
        if selection.width()>15 and selection.height()>15 and target.width()>0 and target.height()>0:
            self.roi=((selection.left()-target.left())/target.width(),(selection.top()-target.top())/target.height(),(selection.right()-target.left())/target.width(),(selection.bottom()-target.top())/target.height());self.regionSelected.emit(self.roi)
        self.selecting=False;self.start_pos=self.current_pos=None;self.unsetCursor();self.update()

class CameraWindow(W.QDialog):
    def __init__(self,owner):
        super().__init__(owner,C.Qt.Window);self.setWindowTitle('MODIX · Cámara ampliada');self.resize(1100,720);v=W.QVBoxLayout(self);row=W.QHBoxLayout();self.info=W.QLabel('La misma cámara USB de la principal');row.addWidget(self.info,1);b=W.QPushButton('Pantalla completa');b.setIcon(icon('expand'));b.clicked.connect(self.toggle_full);row.addWidget(b);v.addLayout(row);self.video=VideoSurface('Activa la cámara USB desde la principal');v.addWidget(self.video,1);self.video.doubleClicked.connect(self.toggle_full)
    def toggle_full(self):self.showNormal() if self.isFullScreen() else self.showFullScreen()
    def keyPressEvent(self,event):
        if event.key()==C.Qt.Key_Escape and self.isFullScreen():self.showNormal()
        else:super().keyPressEvent(event)
