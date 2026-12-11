"""Cliente de escritorio MODIX: vídeo USB remoto, modelo 3D y capas en su ventana."""
from __future__ import annotations
import os,sys,json,math,argparse,time,traceback,threading
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
import numpy as np,requests
from PyQt5 import QtWidgets as W,QtCore as C,QtGui as G
import pyqtgraph.opengl as gl
from pyqtgraph import Vector
from connection import validate_url
from ui_theme import apply_theme,button,label,card

from receiver import Receiver

class Main(W.QMainWindow):
    def __init__(self):
        super().__init__();self.setWindowTitle('MODIX 6 · Cliente · Supervisión por capas');self.resize(1460,930);self.setWindowIcon(G.QIcon(str(Path(__file__).with_name('modix.ico'))));self.worker=None;self.data={};self.gcode={};self.segments=None;self.fitted=False;self.last_frame=None
        self.directory=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'MODIX_6_Cliente';self.directory.mkdir(exist_ok=True);self.config=self.directory/'conexion.json'
        root=W.QWidget();v=W.QVBoxLayout(root);v.setContentsMargins(22,18,22,18);v.setSpacing(13);self.setCentralWidget(root)
        header=W.QHBoxLayout();header.addWidget(label('MODIX','brand'));header.addWidget(label('CLIENTE DE SUPERVISIÓN','section'));header.addStretch();header.addWidget(label('SOLO LECTURA · CÁMARA DE LA PRINCIPAL','muted'));v.addLayout(header)
        row=W.QHBoxLayout();self.url=W.QLineEdit();self.url.setPlaceholderText('Pega el enlace privado copiado desde la principal');row.addWidget(self.url,1);self.connect_button=button('Conectar',self.connect_server,True);row.addWidget(self.connect_button);row.addWidget(button('Desconectar',self.disconnect));self.remember=W.QCheckBox('Recordar enlace');row.addWidget(self.remember);v.addLayout(row)
        try:self.url.setText(json.loads(self.config.read_text(encoding='utf-8'))['url']);self.remember.setChecked(True)
        except Exception:pass
        self.metrics={};row=W.QHBoxLayout()
        for key,text in [('status','ESTADO DUET'),('layer','CAPA ACTUAL'),('progress','AVANCE'),('tool','HERRAMIENTA')]:
            tile=card();tv=W.QVBoxLayout(tile);tv.addWidget(label(text,'metricCaption'));self.metrics[key]=label('—','metric');tv.addWidget(self.metrics[key]);row.addWidget(tile)
        v.addLayout(row)
        sp=W.QSplitter();v.addWidget(sp,1)
        left=card();lv=W.QVBoxLayout(left);lv.addWidget(label('MODELO 3D · SEGUIMIENTO DE IMPRESIÓN','section'));self.view=gl.GLViewWidget();self.view.setBackgroundColor((19,14,22));lv.addWidget(self.view,1)
        self.pending=gl.GLLinePlotItem(mode='lines',width=1,glOptions='translucent');self.done=gl.GLLinePlotItem(mode='lines',width=1.5);self.current=gl.GLLinePlotItem(mode='lines',width=2.5);self.nozzle=gl.GLScatterPlotItem(size=12,color=(1,.25,.38,1));
        for item in (self.pending,self.done,self.current,self.nozzle):self.view.addItem(item)
        row=W.QHBoxLayout();self.mode=W.QComboBox();self.mode.addItems(['En vivo','Modelo completo','Manual por capa']);self.mode.currentIndexChanged.connect(self.draw);row.addWidget(self.mode);self.ghost=W.QCheckBox('Pendiente en gris');self.ghost.setChecked(True);self.ghost.toggled.connect(self.draw);row.addWidget(self.ghost);row.addStretch();lv.addLayout(row)
        self.slider=W.QSlider(C.Qt.Horizontal);self.slider.valueChanged.connect(self.slider_changed);lv.addWidget(self.slider);self.layer_info=label('Esperando el G-code de la principal','muted');self.layer_info.setWordWrap(True);lv.addWidget(self.layer_info);sp.addWidget(left)
        right=W.QWidget();rv=W.QVBoxLayout(right);rv.setContentsMargins(0,0,0,0);camera=card();cv=W.QVBoxLayout(camera);cv.addWidget(label('CÁMARA USB DE LA PC PRINCIPAL','section'));self.video=label('Conecta el cliente para recibir la imagen.');self.video.setAlignment(C.Qt.AlignCenter);self.video.setMinimumSize(320,240);self.video.setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Ignored);self.video.setStyleSheet('background:#0c090f;border:1px solid #4a2a3f;border-radius:8px');cv.addWidget(self.video,1);rv.addWidget(camera,3)
        info=card();iv=W.QVBoxLayout(info);iv.addWidget(label('TRABAJO Y TEMPERATURAS','section'));self.job=label('Sin datos');self.job.setWordWrap(True);iv.addWidget(self.job);self.temps=label('');self.temps.setWordWrap(True);iv.addWidget(self.temps);rv.addWidget(info,1)
        self.events=W.QPlainTextEdit();self.events.setReadOnly(True);self.events.setMaximumBlockCount(30);rv.addWidget(self.events,1);sp.addWidget(right);sp.setSizes([850,530]);self.status=label('Pega el enlace que genera Compartir en la red en la principal.','muted');v.addWidget(self.status)
    def connect_server(self):
        if not self.disconnect():return
        text=self.url.text().strip()
        if not text:self.status.setText('Pega el enlace de la principal');return
        self.worker=Receiver(text);self.worker.state.connect(self.on_state);self.worker.model.connect(self.on_model);self.worker.frame.connect(self.on_frame);self.worker.failed.connect(self.on_error);self.worker.start();self.status.setText('Conectando con la principal…')
        if self.remember.isChecked():self.config.write_text(json.dumps({'url':text}),encoding='utf-8')
        else:self.config.unlink(missing_ok=True)
    def disconnect(self):
        if self.worker:
            if not self.worker.stop():self.status.setText('Esperando el cierre de la conexión anterior');return False
            self.worker=None
        self.on_error('Cliente desconectado');return True
    def on_error(self,error):
        self.status.setText('Sin conexión · '+error);self.metrics['status'].setText('Sin datos actuales')
        for key in ('layer','progress','tool'):self.metrics[key].setText('—')
        self.job.setText('Sin datos actuales de la principal');self.temps.clear();self.video.clear();self.video.setText('Sin imagen actual de la principal');self.data={};self.draw()
    def on_state(self,data):
        self.data=data;s=data.get('status',{});names={'processing':'Imprimiendo','idle':'En espera','paused':'Pausada','pausing':'Pausando','resuming':'Reanudando','halted':'Detenida','disconnected':'Desconectada'}
        self.metrics['status'].setText(names.get(s.get('status'),str(s.get('status','—'))) if s.get('connected') else 'Duet sin conexión');self.metrics['layer'].setText(f"{s.get('layer') or '—'} / {self.gcode.get('layers') or '—'}");self.metrics['progress'].setText(f"{s['progress']:.1f} %" if s.get('progress') is not None else '—');self.metrics['tool'].setText('T'+str(s['tool']) if s.get('tool') is not None and s['tool']>=0 else '—')
        xyz=' · '.join(f"{a['axis']} {a.get('position',0):.2f}" for a in s.get('axes',[]) if isinstance(a.get('position'),(float,int)));self.job.setText(f"{s.get('file') or 'Sin trabajo activo'}\n{xyz}\nPerfil: {data.get('profile','Modix')}")
        temp=[]
        for tool in s.get('tools',[]):
            h=(tool.get('heaters') or [{}])[0];temp.append(f"T{tool.get('number')}: {h.get('current','—')} / {h.get('target','—')} °C")
        for bed in s.get('beds',[]):temp.append(f"Cama: {bed.get('current','—')} / {bed.get('target','—')} °C")
        self.temps.setText('\n'.join(temp));self.events.setPlainText('\n'.join(e.get('time','')+' · '+e.get('kind','')+' · '+e.get('message','') for e in data.get('events',[])));self.status.setText('Recibiendo datos de la principal · '+time.strftime('%H:%M:%S'))
        if not data.get('camera',{}).get('live'):self.video.clear();self.video.setText('Cámara USB sin imagen en la principal')
        self.draw()
    def on_frame(self,jpeg):
        self.last_frame=jpeg;image=G.QImage.fromData(jpeg,'JPG')
        if not image.isNull():self.video.setPixmap(G.QPixmap.fromImage(image).scaled(self.video.size(),C.Qt.KeepAspectRatio,C.Qt.SmoothTransformation))
    def on_model(self,gcode):
        self.gcode=gcode;self.segments=np.asarray(gcode.get('segments',[]),np.float64).reshape(-1,8);self.slider.setRange(0,max(0,len(gcode.get('z_layers',[]))-1));self._points=self.segments[:,:6].reshape(-1,2,3);self._heights=np.maximum(self.segments[:,2],self.segments[:,5]);self._colors=np.array([(*__import__('colorsys').hsv_to_rgb((float(z)*.07)%1,.7,1),1) for z in self._heights],np.float32).reshape(-1,4)
        bounds=gcode.get('bounds')
        if bounds:
            a,b=np.asarray(bounds,dtype=float);c=(a+b)/2;self.view.opts['center']=Vector(*c);self.view.setCameraPosition(distance=max(40,float(max(b-a))*2.2),elevation=32,azimuth=-55)
        self.draw()
    def slider_changed(self):
        if self.slider.isSliderDown():self.mode.setCurrentIndex(2)
        self.draw()
    def draw(self):
        seg=self.segments
        if seg is None or not len(seg):
            for item in (self.pending,self.done,self.current):item.setData(pos=np.empty((0,3)),color=(1,1,1,1))
            return
        s=self.data.get('status',{});layers=self.gcode.get('z_layers',[]);mode=self.mode.currentIndex();count=len(layers)
        basename=lambda text:str(text or '').replace('\\','/').split('/')[-1].lower()
        matched=bool(s.get('connected') and s.get('file') and s.get('size')==self.gcode.get('bytes') and basename(s['file']) in [basename(self.data.get('gcode_file')),basename(self.data.get('remote_file'))])
        position=s.get('position');verified=matched and isinstance(position,(float,int))
        if mode==0 and isinstance(s.get('layer'),int) and count:
            self.slider.blockSignals(True);self.slider.setValue(max(0,min(count-1,s['layer']-1)));self.slider.blockSignals(False)
        elif mode==0 and verified and count:
            completed=np.flatnonzero(seg[:,6]<=position)
            if len(completed):
                z_done=float(seg[completed[-1],5]);index=int(np.argmin(np.abs(np.asarray(layers)-z_done)));self.slider.blockSignals(True);self.slider.setValue(index);self.slider.blockSignals(False);self.metrics['layer'].setText(f'{index+1} / {count} · estimada')
        z=layers[self.slider.value()] if layers else 0;heights=self._heights
        mask=np.ones(len(seg),bool) if mode==1 else (heights<=z+.001 if mode==2 else seg[:,6]<=position if verified else np.zeros(len(seg),bool))
        points=self._points;colors=self._colors
        self.done.setData(pos=points[mask].reshape(-1,3),color=np.repeat(colors[mask],2,axis=0));pending=~mask if self.ghost.isChecked() else np.zeros(len(seg),bool);self.pending.setData(pos=points[pending].reshape(-1,3),color=(.7,.62,.7,.18));highlight=mask&(np.abs(heights-z)<.01);self.current.setData(pos=points[highlight].reshape(-1,3),color=(1,.7,.8,1))
        coords=[]
        for k in 'XYZ':
            axis=next((a for a in s.get('axes',[]) if a.get('axis')==k),{});coords.append(axis.get('userPosition'))
        self.nozzle.setData(pos=np.array([coords],np.float32) if s.get('connected') and all(isinstance(x,(int,float)) for x in coords) else np.empty((0,3)))
        self.layer_info.setText(f'Capa {self.slider.value()+1} / {count} · Z {z:.3f} mm · '+('Sincronizado por bytes con el trabajo' if verified else 'Vista local · Sin coincidencia comprobada con el trabajo'))
    def closeEvent(self,event):
        if not self.disconnect():event.ignore();return
        super().closeEvent(event)

from client_improvements import upgrade_main
Main=upgrade_main(Main)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--url');parser.add_argument('--smoke',action='store_true');args=parser.parse_args();C.QCoreApplication.setAttribute(C.Qt.AA_EnableHighDpiScaling,True);C.QCoreApplication.setAttribute(C.Qt.AA_UseDesktopOpenGL,True);C.QCoreApplication.setAttribute(C.Qt.AA_ShareOpenGLContexts,True);app=W.QApplication(sys.argv);apply_theme(app);window=Main();window.show()
    if args.url:window.url.setText(args.url);C.QTimer.singleShot(300,window.connect_server)
    if args.smoke:C.QTimer.singleShot(3000,window.close)
    return app.exec_()

if __name__=='__main__':
    try:sys.exit(main())
    except Exception:
        error=traceback.format_exc();directory=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'MODIX_6_Cliente';directory.mkdir(exist_ok=True);(directory/'error_cliente.log').write_text(error,encoding='utf-8');print(error,file=sys.stderr);sys.exit(1)
