"""Captura continua con un único fotograma reciente: sin cola acumulada de vídeo."""
from __future__ import annotations
import os,time,threading

PROFILES={
    'fluida':{'name':'Fluida · 640 × 360','width':640,'height':360,'fps':30,'jpeg_fps':12,'quality':62,'jpeg_width':640},
    'equilibrada':{'name':'Equilibrada · 1280 × 720','width':1280,'height':720,'fps':30,'jpeg_fps':10,'quality':70,'jpeg_width':960},
    'detalle':{'name':'Detalle · 1920 × 1080','width':1920,'height':1080,'fps':30,'jpeg_fps':8,'quality':80,'jpeg_width':1280},
}
class USBCamera:
    def __init__(self,on_frame):
        self.on_frame=on_frame;self.lock=threading.RLock();self.worker=None;self.encoder=None;self.stop_event=threading.Event()
        self.index=0;self.profile='fluida';self.error=None;self.running=False;self.last=0.;self.jpeg=None;self.jpeg_time=0.;self.raw=None;self.raw_time=0.;self.sequence=0;self.encoded_sequence=0;self.capture_fps=0.;self.viewer_seen=0.;self.actual_size=None
    def status(self):
        with self.lock:
            age=round(time.time()-self.raw_time,2) if self.raw_time else None;p=PROFILES[self.profile]
            return {'running':self.running,'live':self.running and age is not None and age<4,'age':age,'index':self.index,'error':self.error,
                    'profile':self.profile,'profile_name':p['name'],'source':'USB de la PC principal · fotograma más reciente',
                    'resolution':' × '.join(map(str,self.actual_size)) if self.actual_size else 'Abriendo cámara',
                    'width':self.actual_size[0] if self.actual_size else None,'height':self.actual_size[1] if self.actual_size else None,
                    'fps':round(self.capture_fps,1),'requested_fps':p['fps'],'jpeg_fps':p['jpeg_fps'],'sequence':self.sequence}
    def touch_viewer(self):
        with self.lock:self.viewer_seen=time.time()
    def raw_snapshot(self):
        with self.lock:return self.raw,self.sequence,self.raw_time
    def start(self,index=0,profile=None):
        if isinstance(index,bool) or not isinstance(index,int) or not 0<=index<=15:raise ValueError('Selecciona una cámara entre 0 y 15')
        if profile is not None and profile not in PROFILES:raise ValueError('Calidad de cámara desconocida')
        self.stop()
        with self.lock:
            self.index=index;self.profile=profile or self.profile;self.error=None;self.running=True;self.last=self.raw_time=self.jpeg_time=0.;self.jpeg=self.raw=None;self.sequence=self.encoded_sequence=0;self.capture_fps=0.;self.actual_size=None;self.stop_event=threading.Event();stop=self.stop_event
            self.worker=threading.Thread(target=self._capture,args=(index,stop),daemon=True);self.encoder=threading.Thread(target=self._encode,args=(stop,),daemon=True)
            self.worker.start();self.encoder.start()
        return self.status()
    def _capture(self,index,stop):
        cap=None
        try:
            import cv2
            p=PROFILES[self.profile]
            while not stop.is_set():
                cap=cv2.VideoCapture(index,cv2.CAP_DSHOW if os.name=='nt' else cv2.CAP_ANY)
                if not cap.isOpened():cap.release();cap=cv2.VideoCapture(index)
                if not cap.isOpened():
                    with self.lock:self.error='No se pudo abrir la cámara de la principal. Revisa USB, selección y permiso de Windows.'
                    cap.release();cap=None;stop.wait(3);continue
                cap.set(cv2.CAP_PROP_FOURCC,cv2.VideoWriter_fourcc(*'MJPG'));cap.set(cv2.CAP_PROP_FRAME_WIDTH,p['width']);cap.set(cv2.CAP_PROP_FRAME_HEIGHT,p['height']);cap.set(cv2.CAP_PROP_FPS,p['fps']);cap.set(cv2.CAP_PROP_BUFFERSIZE,1)
                failures=0;count=0;since=time.monotonic()
                while not stop.is_set():
                    started=time.monotonic();ok,frame=cap.read()
                    if not ok:
                        failures+=1
                        if failures>15:break
                        stop.wait(.025);continue
                    failures=0;count+=1;now=time.time()
                    with self.lock:self.raw=frame;self.raw_time=now;self.sequence+=1;self.actual_size=(int(frame.shape[1]),int(frame.shape[0]));self.error=None
                    duration=time.monotonic()-since
                    if duration>=1:
                        with self.lock:self.capture_fps=count/duration
                        since=time.monotonic();count=0
                    # Real devices block in read(). Yield when a test/fallback device returns instantly.
                    if time.monotonic()-started<.001:stop.wait(.001)
                cap.release();cap=None
                if not stop.is_set():
                    with self.lock:self.error='Se perdió la cámara USB; intentando reconectarla…';self.raw=None
                    stop.wait(1.5)
        except Exception as e:
            with self.lock:self.error='Cámara: '+str(e)
        finally:
            if cap is not None:cap.release()
            with self.lock:self.running=False;self.raw=None
            stop.set()
    def _encode(self,stop):
        try:
            import cv2
            p=PROFILES[self.profile];previous=-1
            while not stop.is_set():
                frame,seq,stamp=self.raw_snapshot()
                if frame is not None and seq!=previous:
                    source=frame
                    if source.shape[1]>p['jpeg_width']:source=cv2.resize(source,(p['jpeg_width'],round(source.shape[0]*p['jpeg_width']/source.shape[1])))
                    ok,encoded=cv2.imencode('.jpg',source,[cv2.IMWRITE_JPEG_QUALITY,p['quality']])
                    if ok and not stop.is_set():
                        jpeg=encoded.tobytes()
                        with self.lock:self.jpeg=jpeg;self.last=time.time();self.jpeg_time=stamp;self.encoded_sequence=seq
                        self.on_frame(jpeg);previous=seq
                with self.lock:active=time.time()-self.viewer_seen<8
                stop.wait(1/p['jpeg_fps'] if active else .5)
        except Exception as e:
            with self.lock:self.error='Codificación de cámara: '+str(e)
    def stop(self):
        with self.lock:self.stop_event.set();workers=[self.worker,self.encoder]
        for thread in workers:
            if thread and thread.is_alive():
                thread.join(5)
                if thread.is_alive():raise RuntimeError('La cámara aún está cerrándose. Espera unos segundos.')
        with self.lock:self.running=False;self.jpeg=self.raw=None;self.last=self.raw_time=self.jpeg_time=0.
        return self.status()
