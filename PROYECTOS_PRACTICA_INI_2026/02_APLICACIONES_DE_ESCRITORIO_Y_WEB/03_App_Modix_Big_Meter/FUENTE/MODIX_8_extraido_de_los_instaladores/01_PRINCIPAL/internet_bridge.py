"""Publicación HTTPS saliente. La clave del dueño nunca llega al cliente."""
import json,time,secrets,threading,gzip
from pathlib import Path
from urllib.parse import urlsplit,urlencode
import requests
from PyQt5 import QtCore as C,QtWidgets as W
import server
from ui_theme import button,label

CONFIG=server.DATA/'bridge.json'
def settings():
    from station_config import resolve
    return resolve(CONFIG)

from parallel_publisher import ParallelPublisher as Publisher, VIDEO_PROFILES

class InternetPanel(W.QWidget):
    def __init__(self,owner,lan_widget):
        super().__init__();self.owner=owner;self.publisher=None;self.stopping=False;self._copied_url='';v=W.QVBoxLayout(self);v.setContentsMargins(4,4,4,4);tabs=W.QTabWidget();v.addWidget(tabs);cloud=W.QWidget();cv=W.QVBoxLayout(cloud);tabs.addTab(cloud,'Internet · cualquier red');tabs.addTab(lan_widget,'Red local')
        cv.addWidget(label('Comparte tu cámara y tus capas','section'));tip=label('Pulsa Compartir. El enlace privado se creará y copiará automáticamente. Pégalo en el cliente de la otra computadora.','muted');tip.setWordWrap(True);cv.addWidget(tip)
        self.toggle=button('Compartir por Internet',self.switch,True);cv.addWidget(self.toggle);self.status=label('Listo para crear tu enlace.','muted');self.status.setWordWrap(True);cv.addWidget(self.status)
        self.link=W.QLineEdit();self.link.setReadOnly(True);self.link.setMinimumWidth(0);self.link.setPlaceholderText('Aquí aparecerá tu enlace para compartir');cv.addWidget(self.link);self.copy_button=button('Copiar enlace',self.copy_link);self.copy_button.setEnabled(False);cv.addWidget(self.copy_button)
        self.video_profile=W.QComboBox();self.video_profile.addItem('Vídeo fluido · hasta 8 FPS', 'fluida');self.video_profile.addItem('Ahorrar datos · hasta 4 FPS', 'ahorro');self.video_profile.addItem('Más detalle · hasta 6 FPS', 'detalle');cv.addWidget(self.video_profile);self.video_profile.currentIndexChanged.connect(self.change_video_profile)
        self.auto=W.QCheckBox('Activar la cámara USB al compartir');self.auto.setChecked(True);cv.addWidget(self.auto);tip=label('Mantén abierta la principal. Puedes cerrar el acceso cuando quieras; el enlace quedará revocado.','muted');tip.setWordWrap(True);cv.addWidget(tip);cv.addStretch()
    def change_video_profile(self):
        if self.publisher:self.publisher.video_options=dict(VIDEO_PROFILES[self.video_profile.currentData()])
    def copy_link(self):
        if self.link.text():W.QApplication.clipboard().setText(self.link.text());self.status.setText('Enlace copiado. Pégalo en el cliente de la otra computadora.')
    def switch(self):
        if self.publisher:
            self.stopping=True;self.publisher.stop_event.set();self.link.clear();self.copy_button.setEnabled(False);self.toggle.setEnabled(False);self.toggle.setText('Cerrando acceso…');self.status.setText('Cerrando y revocando el enlace…')
            return
        try:
            cfg=settings()
            worker=Publisher(cfg['url'],cfg['token']);worker.video_options=dict(VIDEO_PROFILES[self.video_profile.currentData()]);self.publisher=worker;self.stopping=False;self._copied_url='';self.link.clear();self.copy_button.setEnabled(False);self.status.setText('Creando tu enlace privado…');worker.changed.connect(lambda message,url,w=worker:self.changed(message,url) if self.publisher is w else None);worker.finished.connect(lambda w=worker:self.finished(w));worker.start();self.toggle.setText('Cerrar acceso por Internet')
            if self.auto.isChecked() and not server.CAMERA.status()['running']:self.owner.start_cam()
        except Exception as e:self.status.setText(str(e));self.owner.msg(str(e))
    def changed(self,message,url):
        if self.stopping:return
        self.status.setText(message);self.link.setText(url);self.copy_button.setEnabled(bool(url))
        if url and self._copied_url!=url:self._copied_url=url;W.QApplication.clipboard().setText(url);self.status.setText('Enlace creado y copiado. Pégalo en el cliente de la otra computadora.')
    def finished(self,worker):
        if self.publisher is not worker:return
        self.publisher=None;self.stopping=False;self.link.clear();self.copy_button.setEnabled(False);self.toggle.setEnabled(True);self.toggle.setText('Compartir por Internet');self.status.setText('Acceso cerrado. Pulsa Compartir para crear un enlace nuevo.');worker.deleteLater()
    def close_access(self):
        if self.publisher:
            self.stopping=True
            if not self.publisher.stop():return False
            self.publisher=None
        return True
