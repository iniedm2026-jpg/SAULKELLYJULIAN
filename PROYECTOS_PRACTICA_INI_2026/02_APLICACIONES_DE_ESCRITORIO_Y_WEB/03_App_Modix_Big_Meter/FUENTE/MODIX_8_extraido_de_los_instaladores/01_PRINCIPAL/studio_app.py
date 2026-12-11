"""Interfaz UV4, vídeo ampliable, estado persistente y avisos de impresión."""
import time
import numpy as np
from PyQt5 import QtCore as C,QtGui as G,QtWidgets as W
import server
from studio_widgets import CameraWindow,icon
from print_alerts import PrintAlerts
from vision_monitor import VisionMonitor

def upgrade_studio(Base):
    class StudioMain(Base):
        def __init__(self):
            self._transport_meta={'state':'disconnected','age':None};self._last_data=0.;self.alert_center=PrintAlerts();self.vision=None;self.camera_window=None;self._last_qimage=None;self._render_sequence=-1;self._last_alert_key=None;self._last_vision_stamp=None;self._sounding=0
            super().__init__();self.setWindowTitle('MODIX BIGMETER UV4 · Control Center 8');self._camera_timer.setInterval(33);self.vision=VisionMonitor(server.CAMERA,self.visual_enabled.isChecked());self.vision.threshold=self.visual_threshold.value();self.vision.start();self._watch_timer=C.QTimer(self);self._watch_timer.timeout.connect(self.update_alerts);self._watch_timer.start(400)
        def _build_ui(self):
            super()._build_ui()
            from studio_layout import build
            build(self)
        def msg(self,text):
            if hasattr(self,'status'):self.status.setText(text)
            self.statusBar().showMessage(text,7000)
        def make_alert_page(self):
            page=W.QWidget();v=W.QVBoxLayout(page);row=W.QHBoxLayout();self.visual_enabled=W.QCheckBox('Analizar la cámara al imprimir');self.visual_enabled.setChecked(self.cfg.value('vision_enabled',True,type=bool));self.visual_enabled.toggled.connect(self.change_vision);row.addWidget(self.visual_enabled);row.addWidget(W.QLabel('Umbral visual'));self.visual_threshold=W.QDoubleSpinBox();self.visual_threshold.setRange(.65,.99);self.visual_threshold.setSingleStep(.01);self.visual_threshold.setDecimals(2);self.visual_threshold.setValue(float(self.cfg.value('vision_threshold',.85)));self.visual_threshold.valueChanged.connect(self.change_vision);row.addWidget(self.visual_threshold);select=W.QPushButton('Seleccionar área de la pieza');select.clicked.connect(self.select_visual_region);row.addWidget(select);reset=W.QPushButton('Usar imagen completa');reset.clicked.connect(lambda:self.set_visual_region(None));row.addWidget(reset);v.addLayout(row)
            self.vision_state=W.QLabel('Preparando análisis visual local');self.vision_state.setWordWrap(True);v.addWidget(self.vision_state);hint=W.QLabel('Duet confirma sus fallos y sensores. La IA emite avisos de posible fallo visual persistente; revisa la imagen antes de actuar. No pausa ni cancela automáticamente.');hint.setWordWrap(True);hint.setObjectName('muted');v.addWidget(hint);self.alert_list=W.QListWidget();self.alert_list.setMinimumHeight(90);v.addWidget(self.alert_list,1);self.alert_history=W.QPlainTextEdit();self.alert_history.setReadOnly(True);self.alert_history.setMaximumBlockCount(150);v.addWidget(self.alert_history,1);return page
        def change_vision(self,*args):
            self.cfg.setValue('vision_enabled',self.visual_enabled.isChecked());self.cfg.setValue('vision_threshold',self.visual_threshold.value())
            if self.vision:self.vision.enabled=self.visual_enabled.isChecked();self.vision.threshold=self.visual_threshold.value()
        def select_visual_region(self):
            if self.video.image is None:self.msg('Activa la cámara y encuadra la pieza antes de seleccionar el área');return
            self.pages.setCurrentIndex(0);self.nav_buttons[0].setChecked(True);self.video.selecting=True;self.video.setCursor(C.Qt.CrossCursor);self.msg('Arrastra sobre la imagen de la cámara para marcar la zona de impresión')
            self.video.ensurePolished()
        def set_visual_region(self,region):
            self.video.roi=region;self.video.update()
            if self.vision:
                with self.vision.lock:self.vision.roi=region;self.vision.streak=0;self.vision.began=None;self.vision.flagged=False
            self.msg('Área visual seleccionada' if region else 'Análisis de la imagen completa')
        def expand_camera(self):
            if self.camera_window is None:self.camera_window=CameraWindow(self)
            if self._last_qimage is not None:self.camera_window.video.setImage(self._last_qimage)
            self.camera_window.show();self.camera_window.raise_();self.camera_window.activateWindow()
        def frame(self):
            camera=server.CAMERA.status();raw,sequence,stamp=server.CAMERA.raw_snapshot()
            if raw is not None and camera.get('live'):
                if sequence!=self._render_sequence:
                    self._render_sequence=sequence;target=max(480,self.video.width())
                    if self.camera_window and self.camera_window.isVisible():target=max(target,self.camera_window.video.width())
                    frame=raw
                    if frame.shape[1]>target:
                        import cv2
                        frame=cv2.resize(frame,(target,max(1,round(frame.shape[0]*target/frame.shape[1]))),interpolation=cv2.INTER_AREA)
                    frame=np.ascontiguousarray(frame);h,w=frame.shape[:2];image=G.QImage(frame.data,w,h,frame.strides[0],G.QImage.Format_BGR888).copy();self._last_qimage=image;self.video.setImage(image)
                    if self.camera_window and self.camera_window.isVisible():self.camera_window.video.setImage(image)
                self.camera_online.setText('● En línea');self.camera_online.setStyleSheet('color:#00e5a0');self.camera_info.setText(f"{camera.get('resolution','—')} · {camera.get('fps',0):.1f} FPS de captura · doble clic para ampliar")
            else:
                message=camera.get('error') or ('Conectando cámara USB…' if camera.get('running') else 'CÁMARA USB DE ESTA PC\n\nSelecciona la cámara y pulsa Activar.')
                if self.video.text()!=message or self.video.image is not None:self.video.setText(message)
                if self.camera_window and self.camera_window.isVisible():self.camera_window.video.setText(message)
                self.camera_online.setText('● Sin imagen');self.camera_online.setStyleSheet('color:#d0a55c')
            if self.camera_window and self.camera_window.isVisible():self.camera_window.info.setText(f"Cámara USB · {camera.get('resolution','—')} · {camera.get('fps',0):.1f} FPS · Esc para salir de pantalla completa")
        def stop_cam(self):
            super().stop_cam();self._render_sequence=-1;self._last_qimage=None
            if self.camera_window:self.camera_window.video.setText('Cámara USB detenida')
        def toggle_connect(self):
            super().toggle_connect()
            if self.poller and hasattr(self.poller,'connection'):self.poller.connection.connect(self.on_transport)
            elif not self.poller:self._transport_meta={'state':'disconnected','age':None};self._last_data=0;self.update_connection_badge()
        def on_transport(self,meta):
            self._transport_meta=meta
            if meta.get('state')=='retrying':
                self.msg(f"Duet: reintentando comunicación ({meta.get('failures',1)}/3). Se conservan los últimos datos con su antigüedad.")
                if meta.get('age') is not None and meta['age']>5:self._transport_ok=False
            self.update_connection_badge()
        def update_connection_badge(self):
            if not hasattr(self,'connection_badge'):return
            state=self._transport_meta.get('state');age=self._transport_meta.get('age');text,color=('Conectado','#00e6a0') if state=='online' else ('Reintentando'+(f' · {age:.0f}s' if isinstance(age,(int,float)) else ''),'#ffbd52') if state=='retrying' else ('Sin conexión','#ff5371');self.connection_badge.setText('● '+text);self.connection_badge.setStyleSheet(f'color:{color};border:1px solid {color};border-radius:12px;padding:4px 8px;font-size:11px')
        def on_poll(self,data):
            self._last_data=time.monotonic();self._transport_meta=data.get('transport') or {'state':'online','age':0};super().on_poll(data);self.update_connection_badge()
            if self.vision:self.vision.update_printer((self.live.get('state') or {}).get('status'),self.job,True)
            self.update_alerts()
        def on_fail(self,error):
            self._transport_meta={**self._transport_meta,'state':'offline'};super().on_fail(error);self.update_connection_badge();self.update_alerts()
        def update_alerts(self):
            if not hasattr(self,'alert_list'):return
            vision=self.vision.latest() if self.vision else {'state':'loading','message':'Preparando análisis visual local'}
            if self.vision and self._last_data and time.monotonic()-self._last_data>6:self.vision.update_printer('unknown',self.job,False)
            if vision.get('timestamp')!=self._last_vision_stamp:
                self._last_vision_stamp=vision.get('timestamp');score=vision.get('score');self.vision_state.setText(vision.get('message','')+(f" · puntuación visual {score:.0%}" if isinstance(score,(int,float)) else ''))
            alerts,new=self.alert_center.update(self.live,self.job,self.tools,self._transport_meta,vision,server.CAMERA.status());key=tuple((a['key'],a['message']) for a in alerts)
            if key!=self._last_alert_key:
                self._last_alert_key=key;self.alert_list.clear()
                if not alerts:self.alert_list.addItem('Sin alertas activas confirmadas de Duet ni sospechas visuales persistentes.')
                for alert in alerts:
                    item=W.QListWidgetItem(('● ' if alert['confirmed'] else '⚠ ')+alert['message']);item.setForeground(G.QColor('#ff5271' if alert['severity']=='critical' else '#ffc567'));self.alert_list.addItem(item)
            for event in new:
                self.alert_history.appendPlainText(event['time']+' · '+event['source']+' · '+event['message'])
                try:server.JOURNAL.add('ALERTA '+event['source'].upper(),event['message'],{'confirmed':event['confirmed'],'severity':event['severity']})
                except OSError:pass
                W.QApplication.alert(self,3000)
                if time.monotonic()-self._sounding>30:W.QApplication.beep();self._sounding=time.monotonic()
            with server.LOCK:
                if isinstance(server.STATUS,dict):server.STATUS['alerts']=alerts;server.STATUS['vision']={k:v for k,v in vision.items() if k not in ('raw','image')}
        def publish_status(self):
            result=super().publish_status();result['transport']=dict(self._transport_meta);result['alerts']=list(self.alert_center.active.values());result['vision']=self.vision.latest() if self.vision else {'state':'loading'};return result
        def closeEvent(self,event):
            if self.vision:self.vision.close()
            if hasattr(self,'_watch_timer'):self._watch_timer.stop()
            if self.camera_window:self.camera_window.close()
            super().closeEvent(event)
    return StudioMain
