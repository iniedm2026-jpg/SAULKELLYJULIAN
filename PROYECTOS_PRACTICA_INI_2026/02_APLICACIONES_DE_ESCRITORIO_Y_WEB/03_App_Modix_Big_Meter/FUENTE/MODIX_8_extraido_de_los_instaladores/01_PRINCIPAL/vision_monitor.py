"""Clasificación visual local; los avisos son posibles fallos, no certezas."""
import json,time,threading
from pathlib import Path
import numpy as np

class VisionMonitor:
    def __init__(self,camera,enabled=True):
        self.camera=camera;self.enabled=enabled;self.lock=threading.RLock();self.stop_event=threading.Event();self.thread=None;self.printing=False;self.printer_seen=0.;self.job=None;self.roi=None;self.threshold=.85;self.hold_seconds=4.;self.result={'state':'loading','message':'Preparando análisis visual local'};self.streak=0;self.began=None;self.clear_streak=0;self.flagged=False;self.sequence=-1
    def start(self):
        if self.thread and self.thread.is_alive():return
        self.thread=threading.Thread(target=self.run,daemon=True);self.thread.start()
    def close(self):self.stop_event.set()
    def update_printer(self,state,job=None,fresh=True):
        with self.lock:
            new=(job or {}).get('file',{}).get('fileName') if isinstance((job or {}).get('file'),dict) else None
            if new!=self.job:self.job=new;self.streak=self.clear_streak=0;self.began=None;self.flagged=False
            self.printing=state=='processing' and fresh
            if fresh:self.printer_seen=time.monotonic()
    def latest(self):
        with self.lock:return dict(self.result)
    def publish(self,state,message,**fields):
        with self.lock:self.result={'state':state,'message':message,'timestamp':time.time(),**fields}
    def observe(self,score,stamp=None):
        now=time.monotonic() if stamp is None else stamp
        if score>=self.threshold:
            self.streak+=1
            if self.began is None:self.began=now
            self.clear_streak=0
            if self.streak>=3 and now-self.began>=self.hold_seconds:self.flagged=True
        else:
            self.streak=0;self.began=None
            if score<.45:self.clear_streak+=1
            else:self.clear_streak=0
            if self.clear_streak>=5:self.flagged=False
        return self.flagged
    def load_model(self):
        import onnxruntime as ort
        folder=Path(__file__).with_name('models');metadata=json.loads((folder/'config.json').read_text(encoding='utf-8'))
        labels={int(k):v for k,v in metadata['id2label'].items()}
        self.failure_index=next(k for k,v in labels.items() if v=='failure');self.normal_index=next(k for k,v in labels.items() if v=='normal')
        options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1;options.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self.session=ort.InferenceSession(str(folder/'model.onnx'),sess_options=options,providers=['CPUExecutionProvider']);self.input_name=self.session.get_inputs()[0].name
    def tensor(self,frame):
        from PIL import Image
        roi=self.roi
        if roi:
            h,w=frame.shape[:2];x0,y0,x1,y1=roi;frame=frame[max(0,int(y0*h)):max(1,int(y1*h)),max(0,int(x0*w)):max(1,int(x1*w))]
        if not frame.size:raise ValueError('El área visual está vacía')
        # El preprocesador MobileViT de este modelo invierte RGB a BGR. OpenCV ya entrega BGR.
        image=Image.fromarray(np.ascontiguousarray(frame));w,h=image.size;scale=256/min(w,h);image=image.resize((max(256,int(w*scale)),max(256,int(h*scale))),Image.Resampling.BILINEAR);w,h=image.size;image=image.crop(((w-256)//2,(h-256)//2,(w-256)//2+256,(h-256)//2+256))
        return np.asarray(image,dtype=np.float32).transpose(2,0,1)[None]/255.
    def predict(self,frame):
        output=np.asarray(self.session.run(None,{self.input_name:self.tensor(frame)})[0],dtype=np.float32).reshape(-1)
        if output.size!=2 or not np.isfinite(output).all():raise ValueError('Salida del modelo visual inválida')
        values=np.exp(output-output.max());return float(values[self.failure_index]/values.sum())
    def run(self):
        try:self.load_model();self.publish('ready','IA visual lista · esperando impresión')
        except Exception as error:self.publish('error','No se pudo cargar la IA visual: '+type(error).__name__);return
        while not self.stop_event.is_set():
            with self.lock:active=self.enabled and self.printing and time.monotonic()-self.printer_seen<6
            if not active:
                self.streak=self.clear_streak=0;self.began=None;self.flagged=False;self.publish('waiting','IA visual lista · se analiza al imprimir' if self.enabled else 'Análisis visual desactivado');self.stop_event.wait(.5);continue
            started=time.monotonic();frame,seq,stamp=self.camera.raw_snapshot()
            if frame is None or time.time()-stamp>2.5:self.publish('no_frame','IA visual sin imagen reciente');self.stop_event.wait(.5);continue
            if seq==self.sequence:self.stop_event.wait(.15);continue
            self.sequence=seq
            try:
                score=self.predict(frame);flagged=self.observe(score);ms=round((time.monotonic()-started)*1000,1)
                self.publish('suspected_failure' if flagged else 'monitoring','Posible fallo visual: revisa pieza y extrusión' if flagged else 'Analizando impresión · sin aviso visual persistente',score=round(score,4),streak=self.streak,inference_ms=ms,frame_sequence=seq,flagged=flagged)
            except Exception as error:self.publish('error','Análisis visual no disponible: '+type(error).__name__)
            self.stop_event.wait(max(.05,1.-(time.monotonic()-started)))
