"""Telemetría prioritaria; las tareas auxiliares no reinician la sesión Duet."""
import threading,time
from PyQt5 import QtCore as C
from dynamic_filament import DynamicFilament

class FilamentWorker:
    def __init__(self,duet,running):
        self.duet=duet;self.running=running;self.lock=threading.Lock();self.stop=threading.Event();self.snapshot=None;self.report={};self.engine=DynamicFilament();self.thread=threading.Thread(target=self.run,daemon=True)
    def publish(self,live,tools,job):
        with self.lock:self.snapshot=(live,tools,job,time.monotonic())
    def latest(self):
        with self.lock:return dict(self.report)
    def run(self):
        while self.running() and not self.stop.is_set():
            with self.lock:snapshot=self.snapshot
            if snapshot:
                live,tools,job,stamp=snapshot
                def valid():
                    with self.lock:current=self.snapshot
                    return self.running() and not self.stop.is_set() and current is not None and time.monotonic()-current[3]<5
                if valid():
                    try:report=self.engine.step(self.duet,live,tools,job,valid)
                    except Exception as error:report={'state':'error','message':'Sensor: '+str(error)[:160]}
                    with self.lock:self.report=report
            self.stop.wait(.25)

class ResilientPoller(C.QThread):
    data=C.pyqtSignal(dict);failed=C.pyqtSignal(str);connection=C.pyqtSignal(dict)
    def __init__(self,duet):
        super().__init__();self.duet=duet;self.running=True;self._wake=threading.Event();self.sensor=None
    def stop(self):self.running=False;self._wake.set();self.wait()
    def run(self):
        duet=self.duet;authenticated=False;failures=0;last_good=None;tools=[];job={};comp={};sensors=None;last={};reply_seq=None;last_failure_notice=0
        self.sensor=FilamentWorker(duet,lambda:self.running);self.sensor.thread.start()
        try:
            while self.running:
                started=time.monotonic();warnings=[]
                try:
                    if not authenticated:duet.connect();authenticated=True
                    live=duet.model('','d4fn',timeout=2.5) or {}
                    if not isinstance(live,dict):raise ValueError('Duet no devolvió telemetría válida')
                    if not isinstance(live.get('state'),dict) or not live['state'].get('status'):
                        live['state']=duet.model('state','d99fn',timeout=2.5)
                    if not isinstance(live.get('state'),dict) or not live['state'].get('status'):raise ValueError('Falta el estado de la impresora')
                    now=time.monotonic();seqs=live.get('seqs') or {};budget=[1]
                    def optional(key,fallback,interval):
                        if key in last and now-last[key]<interval:return fallback
                        if not budget[0]:return fallback
                        budget[0]-=1
                        last[key]=now
                        try:return duet.model(key,'d99vn',timeout=1.5)
                        except Exception:warnings.append(key);return fallback
                    # Metadatos espaciados: un fallo de éstos no pierde la conexión principal.
                    tools=optional('tools',tools,5) or tools
                    job=optional('job',job,5) or job
                    comp=optional('move.compensation',comp,45) or comp
                    sensors=optional('sensors.filamentMonitors',sensors,3)
                    if sensors is not None:
                        fresh=(live.get('sensors') or {}).get('filamentMonitors')
                        merged=sensors
                        if isinstance(fresh,list):merged=[{**(sensors[i] if i<len(sensors) and isinstance(sensors[i],dict) else {}),**value} if isinstance(value,dict) else value for i,value in enumerate(fresh)]
                        live['sensors']={**(live.get('sensors') or {}),'filamentMonitors':merged}
                    for key in ('move','heat'):
                        if not isinstance(live.get(key),dict):live[key]=optional(key,{},2) or {}
                    reply=None;current_reply=seqs.get('reply')
                    lock=getattr(duet,'command_lock',None);acquired=lock.acquire(False) if lock is not None else True
                    if acquired:
                        try:
                            if current_reply is not None and current_reply!=reply_seq:
                                try:reply=duet.get('rr_reply',timeout=1).text.strip();reply_seq=current_reply
                                except Exception:warnings.append('rr_reply')
                        finally:
                            if lock is not None:lock.release()
                    if hasattr(duet,'take_saved_replies'):
                        try:saved=duet.take_saved_replies(blocking=False)
                        except TypeError:saved=''
                        if saved:reply='\n'.join(v for v in (reply,saved) if v)
                    failures=0;last_good=time.monotonic();meta={'state':'online','failures':0,'age':0,'partial':warnings,'timestamp':time.time()}
                    self.sensor.publish(live,tools,job);self.connection.emit(meta)
                    self.data.emit({'live':live,'tools':tools,'job':job,'comp':comp,'fil':(live.get('sensors') or {}).get('filamentMonitors',sensors),'reply':reply,'dynamic_filament':self.sensor.latest(),'transport':meta})
                except Exception as error:
                    failures+=1;now=time.monotonic();age=now-last_good if last_good is not None else None
                    offline=failures>=3 or (age is not None and age>=12);message=type(error).__name__+' · sin respuesta reciente de Duet'
                    self.connection.emit({'state':'offline' if offline else 'retrying','failures':failures,'age':age,'message':message,'timestamp':time.time()})
                    if offline and (last_failure_notice==0 or now-last_failure_notice>=20):self.failed.emit(message);last_failure_notice=now
                    # La autenticación sólo se renueva al recibir 401 en el transporte.
                delay=min(6,.5*(2**min(failures,4))) if failures else .75
                self._wake.wait(max(.05,delay-(time.monotonic()-started)));self._wake.clear()
        finally:
            self.sensor.stop.set();self.sensor.thread.join(.25)
