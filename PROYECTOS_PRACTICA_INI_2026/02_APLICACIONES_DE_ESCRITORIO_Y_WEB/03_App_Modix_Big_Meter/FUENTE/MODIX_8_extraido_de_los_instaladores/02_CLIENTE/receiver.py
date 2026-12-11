"""Estado, cámara y geometría independientes con reconexión y entrega de último JPEG."""
import threading,time,requests
from PyQt5 import QtCore as C
from connection import connection_parts

class Receiver(C.QThread):
    state=C.pyqtSignal(dict);model=C.pyqtSignal(dict);frame=C.pyqtSignal(bytes);failed=C.pyqtSignal(str);resource_error=C.pyqtSignal(str,str)
    def __init__(self,url):
        super().__init__();self.url=url;self.stop_event=threading.Event();self.lock=threading.Lock();self.latest={};self.jpeg=None;self.frame_serial=0;self.frame_consumed=0
    def take_frame(self):
        with self.lock:
            if self.frame_consumed==self.frame_serial:return None
            self.frame_consumed=self.frame_serial;return self.jpeg
    def stop(self):self.stop_event.set();return self.wait(18000)
    def run(self):
        try:self.endpoint,self.headers=connection_parts(self.url)
        except Exception as e:self.failed.emit(str(e));return
        workers=[threading.Thread(target=fn,daemon=True) for fn in (self.status_loop,self.camera_loop,self.model_loop)]
        for thread in workers:thread.start()
        for thread in workers:thread.join()
    def session(self):
        s=requests.Session();s.trust_env=False;s.headers.update(self.headers);return s
    def status_loop(self):
        with self.session() as session:
            while not self.stop_event.is_set():
                try:
                    r=session.get(self.endpoint('/api/live'),timeout=(3,7),allow_redirects=False);r.raise_for_status();data=r.json()
                    if not isinstance(data,dict) or not isinstance(data.get('status'),dict):raise ValueError('El enlace no es un visor MODIX')
                    with self.lock:self.latest=data
                    self.state.emit(data)
                except Exception as e:self.failed.emit(self.clean_error(e))
                self.stop_event.wait(.8)
    @staticmethod
    def clean_error(error):
        # requests errors may contain URLs: do not expose an access key in status text.
        return type(error).__name__+' · Revisa la principal, el enlace y la conexión de red'
    def camera_loop(self):
        with self.session() as session:
            while not self.stop_event.is_set():
                started=time.monotonic()
                try:
                    r=session.get(self.endpoint('/camera.jpg'),timeout=(3,5),allow_redirects=False)
                    if r.status_code==304:
                        # 304 confirma una imagen aún reciente aunque la escena no cambie.
                        with self.lock:
                            if self.jpeg:self.frame_serial+=1
                        self.resource_error.emit('camera','');self.stop_event.wait(.15);continue
                    if r.status_code in (404,503,410):self.resource_error.emit('camera','La principal aún no tiene una imagen USB reciente');self.stop_event.wait(.8);continue
                    r.raise_for_status()
                    if not r.headers.get('Content-Type','').startswith('image/jpeg') or len(r.content)>4*1024*1024:raise ValueError('Respuesta de cámara inválida')
                    with self.lock:self.jpeg=r.content;self.frame_serial+=1
                    if r.headers.get('ETag'):session.headers['If-None-Match']=r.headers['ETag']
                    self.resource_error.emit('camera','')
                except Exception as e:self.resource_error.emit('camera',self.clean_error(e));self.stop_event.wait(.8)
                self.stop_event.wait(max(0,.09-(time.monotonic()-started)))
    def model_loop(self):
        revision=object();loaded=False
        with self.session() as session:
            while not self.stop_event.is_set():
                with self.lock:data=dict(self.latest)
                try:
                    new=data.get('gcode_revision')
                    if data.get('has_gcode') and (not loaded or new!=revision):
                        r=session.get(self.endpoint('/api/layers'),timeout=(3,9),allow_redirects=False);r.raise_for_status();g=r.json().get('gcode') or {}
                        if not isinstance(g,dict):raise ValueError('Modelo inválido')
                        self.model.emit(g);revision=new;loaded=True;self.resource_error.emit('model','')
                    elif data and not data.get('has_gcode') and loaded:self.model.emit({});loaded=False;revision=object()
                except Exception as e:self.resource_error.emit('model',self.clean_error(e))
                self.stop_event.wait(1)
