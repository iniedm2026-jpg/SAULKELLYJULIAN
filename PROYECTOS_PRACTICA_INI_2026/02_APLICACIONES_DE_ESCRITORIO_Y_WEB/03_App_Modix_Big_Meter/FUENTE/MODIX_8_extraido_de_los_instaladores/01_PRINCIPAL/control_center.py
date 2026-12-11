"""Extensiones nativas: captura fluida, duración, datos verificados y control Duet."""
import time,copy
import numpy as np
import pyqtgraph.opengl as gl
from pyqtgraph import Vector
from PyQt5 import QtCore as C,QtGui as G,QtWidgets as W
import server
from ui_theme import button,label,card
from camera_engine import PROFILES
from machine_controls import MachineControls

def duration(value):
    if not isinstance(value,(int,float)) or value<0:return '—'
    value=int(value);return f'{value//3600:02d}:{value//60%60:02d}:{value%60:02d}'

def upgrade_main(Base):
    class CompleteMain(Base):
        def _remote_tab(self):
            from internet_bridge import InternetPanel
            self.internet=InternetPanel(self,super()._remote_tab());return self.internet
        def closeEvent(self,event):
            if hasattr(self,'internet') and not self.internet.close_access():event.ignore();self.msg('Esperando cerrar el puente HTTPS…');return
            super().closeEvent(event)
        def __init__(self):
            self._raw_sequence=-1;self._inspected_duet=None;self._filament_report={};self._last_filament_log=None
            super().__init__();self.setWindowTitle('MODIX 7 · Principal · Centro de control');self._camera_timer.setInterval(33);self.publish_status();self.update_metrics()
            from responsive_ui import install_main
            install_main(self)
        def _build_ui(self):
            super()._build_ui()
            layout=self.centralWidget().layout().itemAt(1).widget().layout();metrics=layout.itemAt(3).layout()
            for key,title in [('elapsed','TIEMPO TRANSCURRIDO'),('remaining','TIEMPO RESTANTE ≈')]:
                tile=card();v=W.QVBoxLayout(tile);v.addWidget(label(title,'metricCaption'));value=label('—','metric');v.addWidget(value);self.metric_labels[key]=value;metrics.addWidget(tile)
            self.hardware=label('Placa y boquillas pendientes de confirmar en Configuración.','muted');self.hardware.setWordWrap(True);layout.insertWidget(4,self.hardware)
            self.controls=MachineControls(self);index=self.pages.addWidget(self.controls);b=button('⊕  Control de máquina');b.setCheckable(True);b.setProperty('nav',True);self.nav_group.addButton(b,index);self.nav_buttons.append(b);self.centralWidget().layout().itemAt(0).widget().layout().insertWidget(8,b);b.clicked.connect(lambda:self.pages.setCurrentIndex(index))
            self.camera_quality=W.QComboBox()
            for key,p in PROFILES.items():self.camera_quality.addItem(p['name'],key)
            key=self.cfg.value('camera_profile','fluida');self.camera_quality.setCurrentIndex(max(0,self.camera_quality.findData(key)));self.camera_quality.currentIndexChanged.connect(self.change_camera_quality)
            self.camera_info=label('Calidad y FPS reales de la cámara','muted');camera_layout=self.video.parentWidget().layout();camera_layout.insertWidget(2,self.camera_quality);camera_layout.addWidget(self.camera_info)
            self.plate_outline=gl.GLLinePlotItem(width=2,color=(1,.15,.2,.8));self.view.addItem(self.plate_outline);self.update_plate_outline();layout.insertWidget(5,button('Ver placa completa',self.fit_plate))
        def update_plate_outline(self):
            if not hasattr(self,'plate_outline'):return
            x,y=server.CFG['plate'][:2];self.plate_outline.setData(pos=np.array([[0,0,0],[x,0,0],[x,y,0],[0,y,0],[0,0,0]],dtype=np.float32))
        def fit_plate(self):
            x,y=server.CFG['plate'][:2];self.view.opts['center']=Vector(x/2,y/2,0);self.view.setCameraPosition(distance=max(x,y)*1.6,elevation=45,azimuth=-60);self.pages.setCurrentIndex(0);self.nav_buttons[0].setChecked(True)
        def settings_page(self):
            base=super().settings_page();v=base.layout();v.insertWidget(1,label('Las dimensiones iniciales son una referencia. Confirma las medidas físicas de tu Modix. El recorrido de Duet se muestra por separado.','muted'))
            self.plate_confirmed=W.QCheckBox('He confirmado estas medidas físicas de placa y altura útil');self.plate_confirmed.setChecked(bool(server.CFG.get('plate_confirmed')));v.insertWidget(3,self.plate_confirmed)
            for spin in self.plate_fields:spin.valueChanged.connect(lambda:self.plate_confirmed.setChecked(False))
            group=W.QGroupBox('Boquillas instaladas');form=W.QFormLayout(group);self.nozzle_tool=W.QSpinBox();self.nozzle_tool.setRange(0,31);form.addRow('Herramienta T',self.nozzle_tool);self.nozzle_name=W.QLineEdit();form.addRow('Nombre',self.nozzle_name);self.nozzle_diameter=W.QDoubleSpinBox();self.nozzle_diameter.setRange(.1,5);self.nozzle_diameter.setDecimals(2);self.nozzle_diameter.setSuffix(' mm');form.addRow('Diámetro físico',self.nozzle_diameter);self.nozzle_confirmed=W.QCheckBox('Diámetro comprobado en la boquilla instalada');form.addRow(self.nozzle_confirmed);tip=label('Duet informa la herramienta activa; el diámetro físico se confirma aquí porque el firmware no lo mide.','muted');tip.setWordWrap(True);form.addRow(tip);form.addRow(button('Guardar boquilla',self.save_nozzle,True));self.nozzle_tool.valueChanged.connect(self.load_nozzle);self.nozzle_diameter.valueChanged.connect(lambda:self.nozzle_confirmed.setChecked(False));self.load_nozzle();v.insertWidget(4,group)
            area=W.QScrollArea();area.setWidgetResizable(True);area.setWidget(base);return area
        def load_nozzle(self):
            item=server.CFG.get('tools',{}).get(str(self.nozzle_tool.value()),{});self.nozzle_name.setText(item.get('name',''));self.nozzle_diameter.setValue(float(item.get('diameter',.4)));self.nozzle_confirmed.setChecked(bool(item.get('confirmed')))
        def save_nozzle(self):
            try:
                tools=copy.deepcopy(server.CFG.get('tools',{}));tools[str(self.nozzle_tool.value())]={'name':self.nozzle_name.text().strip(),'diameter':self.nozzle_diameter.value(),'confirmed':self.nozzle_confirmed.isChecked()};server.changed_settings({'tools':tools});self.publish_status();self.update_metrics();self.msg('Datos de boquilla guardados')
            except Exception as e:self.msg(str(e))
        def save_native_settings(self):
            super().save_native_settings()
            try:server.changed_settings({'plate_confirmed':self.plate_confirmed.isChecked(),'plate_source':'Medida confirmada por operador' if self.plate_confirmed.isChecked() else 'Referencia pendiente de confirmar'});self.update_plate_outline();self.publish_status();self.update_metrics()
            except Exception as e:self.msg(str(e))
        def start_cam(self):
            index=self.cam_sel.currentData()
            if not isinstance(index,int):self.msg('Selecciona una cámara USB');return
            try:
                profile=self.camera_quality.currentData();server.CAMERA.start(index,profile);self._raw_sequence=-1;self.cfg.setValue('cam_index',index);self.cfg.setValue('cam',self.cam_sel.currentText());self.cfg.setValue('camera_profile',profile);self.msg('Abriendo cámara USB…')
            except Exception as e:self.msg(str(e))
        def change_camera_quality(self):
            self.cfg.setValue('camera_profile',self.camera_quality.currentData())
            if server.CAMERA.status()['running']:self.start_cam()
        def frame(self):
            c=server.CAMERA.status();raw,seq,stamp=server.CAMERA.raw_snapshot()
            if raw is not None and c['live']:
                if seq==self._raw_sequence:return
                import cv2
                self._raw_sequence=seq;target=max(320,self.video.width());image=raw
                if image.shape[1]>target:image=cv2.resize(image,(target,round(image.shape[0]*target/image.shape[1])))
                rgb=cv2.cvtColor(image,cv2.COLOR_BGR2RGB);h,w=rgb.shape[:2];q=G.QImage(rgb.data,w,h,rgb.strides[0],G.QImage.Format_RGB888).copy();self.video.setPixmap(G.QPixmap.fromImage(q).scaled(self.video.size(),C.Qt.KeepAspectRatio,C.Qt.FastTransformation))
            elif c['live'] and server.CAMERA.jpeg:super().frame()
            elif c['running'] or c.get('error'):self.video.clear();self.video.setText(c.get('error') or 'Abriendo cámara USB…')
            if hasattr(self,'camera_info'):self.camera_info.setText(f"{c.get('resolution','—')} · {c.get('fps',0):.1f} FPS reales · {c.get('profile_name','')}")
        def publish_status(self):
            s=super().publish_status();tool=s.get('tool');info=server.CFG.get('tools',{}).get(str(tool),{});s['nozzle_info']={'tool':tool,**info};s['plate_info']={'dimensions':list(server.CFG['plate']),'confirmed':bool(server.CFG.get('plate_confirmed')),'source':server.CFG.get('plate_source','manual')}
            s['dynamic_filament']=dict(self._filament_report)
            if isinstance(s.get('elapsed'),(int,float)) and isinstance(s.get('remaining'),(int,float)):s['total_estimated']=s['elapsed']+s['remaining']
            with server.LOCK:server.STATUS=s
            return s
        def update_metrics(self):
            super().update_metrics();s=server.STATUS
            for key in ('elapsed','remaining'):
                if key in self.metric_labels:self.metric_labels[key].setText(duration(s.get(key)))
            if not hasattr(self,'hardware'):return
            p=server.CFG['plate'];plate=' × '.join(f'{v:g}' for v in p)+' mm';confirmed=server.CFG.get('plate_confirmed');nozzle=server.CFG.get('tools',{}).get(str(s.get('tool')),{});diam=f"{nozzle.get('diameter'):g} mm" if nozzle.get('confirmed') and isinstance(nozzle.get('diameter'),(int,float)) else 'diámetro por confirmar'
            travel=' · '.join(f"{a['axis']}: {a['max']-a['min']:g} mm" for a in s.get('axes',[]) if a.get('axis') in 'XYZ' and isinstance(a.get('min'),(int,float)) and isinstance(a.get('max'),(int,float)))
            self.hardware.setText(f"Placa {'confirmada' if confirmed else 'de referencia'}: {plate} · T{s.get('tool','—')}: {diam}\nRecorrido de Duet: {travel or 'pendiente de conexión'} · Duración total estimada: {duration(s.get('total_estimated'))}")
            self.controls.refresh_readings()
        def toggle_connect(self):
            super().toggle_connect();self.controls.filament.apply()
        def on_poll(self,data):
            if isinstance(data.get('dynamic_filament'),dict):self._filament_report=data['dynamic_filament']
            super().on_poll(data)
            self.controls.filament.update_report(self._filament_report)
            if self._filament_report.get('state')=='sent' and self._filament_report.get('timestamp')!=self._last_filament_log:
                self._last_filament_log=self._filament_report['timestamp']
                try:server.JOURNAL.add('SENSOR DINÁMICO',self._filament_report.get('command',''),{'drive':self._filament_report.get('drive'),'measured_L':self._filament_report.get('measured_L'),'retained_E':self._filament_report.get('retained_E')})
                except OSError:pass
            if data.get('reply') and hasattr(self.controls,'console_output'):self.controls.console_output.appendPlainText(str(data['reply']))
            if self.duet is not self._inspected_duet and hasattr(self.duet,'get'):
                self._inspected_duet=self.duet;self.controls.discover()
    return CompleteMain
