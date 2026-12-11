"""UI remota con diagnóstico separado y tiempos de impresión."""
import time,colorsys
import numpy as np
from PyQt5 import QtCore as C,QtWidgets as W,QtGui as G
from studio_widgets import CameraWindow,VideoSurface,icon
from ui_theme import card,label

def duration(value):
    if not isinstance(value,(int,float)) or value<0:return '—'
    v=int(value);return f'{v//3600:02d}:{v//60%60:02d}:{v%60:02d}'

def upgrade_main(Base):
    class CompleteClient(Base):
        def __init__(self):
            self.camera_window=None;self._last_qimage=None;super().__init__();self.setWindowTitle('MODIX 8 · Cliente · Cámara y capas remotas');self.errors={};self.last_received=0;self.last_state=0
            self.resource_status=label('Cámara: esperando conexión · Modelo: esperando conexión','muted');self.resource_status.setWordWrap(True);v=self.centralWidget().layout();v.insertWidget(v.count()-1,self.resource_status)
            row=v.itemAt(2).layout()
            for key,title in [('elapsed','TRANSCURRIDO'),('remaining','RESTANTE ≈')]:
                tile=card();tv=W.QVBoxLayout(tile);tv.addWidget(label(title,'metricCaption'));self.metrics[key]=label('—','metric');tv.addWidget(self.metrics[key]);row.addWidget(tile)
            self.timer=C.QTimer(self);self.timer.timeout.connect(self.receive_latest);self.timer.start(50)
            camera=self.video.parentWidget();old=self.video;self.video=VideoSurface(old.text());camera.layout().replaceWidget(old,self.video);old.deleteLater();expand=W.QPushButton('Ampliar cámara');expand.setIcon(icon('expand'));expand.clicked.connect(self.expand_camera);camera.layout().insertWidget(1,expand);self.video.doubleClicked.connect(self.expand_camera)
            self.alert_status=label('Vigilancia: esperando telemetría de la principal','muted');self.alert_status.setWordWrap(True);v.insertWidget(v.count()-1,self.alert_status)
            from responsive_ui import install_client
            install_client(self)
        def expand_camera(self):
            if self.camera_window is None:self.camera_window=CameraWindow(self)
            if self._last_qimage is not None:self.camera_window.video.setImage(self._last_qimage)
            self.camera_window.show();self.camera_window.raise_();self.camera_window.activateWindow()
        def closeEvent(self,event):
            if self.camera_window:self.camera_window.close()
            super().closeEvent(event)
        def connect_server(self):
            super().connect_server()
            if self.worker:self.worker.resource_error.connect(self.on_resource_error)
        def receive_latest(self):
            if self.worker:
                jpeg=self.worker.take_frame()
                if jpeg:self.on_frame(jpeg)
            if self.last_received and time.time()-self.last_received>8:
                self.video.clear();self.video.setText('La imagen dejó de llegar. Reconectando…');self.last_frame=None;self._last_qimage=None;self.last_received=0
                if self.camera_window:self.camera_window.video.setText('La imagen dejó de llegar. Reconectando…')
        def disconnect(self):
            result=super().disconnect()
            if result:
                self.data={};self.last_frame=None;self._last_qimage=None;self.last_received=0;self.last_state=0;self.video.clear();self.video.setText('Cliente desconectado');self.job.setText('Sin conexión');self.temps.clear()
                if self.camera_window:self.camera_window.video.setText('Cliente desconectado')
                for value in self.metrics.values():value.setText('—')
                self.draw()
            return result
        def on_error(self,error):
            self.status.setText('Estado sin actualizar · '+error)
            if self.last_state and time.time()-self.last_state>5:
                self.metrics['status'].setText('Datos desactualizados');self.data={};self.draw()
            # La cámara tiene su conexión y su propio indicador de antigüedad.
        def on_resource_error(self,resource,error):
            self.errors[resource]=error;self.resource_status.setText(' · '.join(name+': '+(self.errors.get(key) or 'recibiendo') for key,name in [('camera','Cámara'),('model','Modelo 3D')]))
        def on_state(self,data):
            self.last_state=time.time()
            # Conserva el fotograma reciente si el estado USB se interrumpe brevemente.
            state=dict(data)
            if self.last_received and time.time()-self.last_received<8:state['camera']={**data.get('camera',{}),'live':True}
            super().on_state(state)
            for key in ('elapsed','remaining'):self.metrics[key].setText(duration(data.get('status',{}).get(key)))
            s=data.get('status',{});p=s.get('plate_info',{});n=s.get('nozzle_info',{});dims=p.get('dimensions')
            if dims:self.job.setText(self.job.text()+'\nPlaca '+('confirmada: ' if p.get('confirmed') else 'de referencia: ')+' × '.join(f'{v:g}' for v in dims)+' mm')
            if n.get('confirmed'):self.job.setText(self.job.text()+f"\nBoquilla T{n.get('tool')}: {n.get('diameter')} mm")
            alerts=s.get('alerts') or [];vision=s.get('vision') or {};self.alert_status.setText((' · '.join(a.get('message','') for a in alerts) if alerts else 'Sin avisos activos en la telemetría recibida')+'\n'+vision.get('message',''))
        def on_frame(self,jpeg):
            self.last_received=time.time()
            if jpeg is self.last_frame:return
            image=G.QImage.fromData(jpeg,'JPG')
            if image.isNull():return
            self.last_frame=jpeg;self._last_qimage=image;self.video.setImage(image)
            if self.camera_window and self.camera_window.isVisible():self.camera_window.video.setImage(image)
        def on_model(self,gcode):
            # Validar antes de emitir buffers a OpenGL.
            segments=np.asarray(gcode.get('segments',[]),np.float64)
            if segments.size and (segments.ndim!=2 or segments.shape[1]!=8 or len(segments)>100000 or not np.isfinite(segments).all()):self.on_resource_error('model','El modelo recibido no es válido');return
            super().on_model(gcode)
    return CompleteClient
