"""Fallos de firmware confirmados y avisos de inspección diferenciados."""
import time

FILAMENT={'noFilament':'sin filamento','tooLittleMovement':'movimiento insuficiente: posible atasco','tooMuchMovement':'movimiento de filamento excesivo','sensorError':'fallo del sensor','noDataReceived':'sensor sin datos','sensorNotDetected':'sensor no detectado'}
class PrintAlerts:
    def __init__(self):self.active={};self.events=[];self.previous=None;self.last_position=None;self.last_motion=time.monotonic();self.aborted_latched=False
    def update(self,live,job,tools,transport=None,vision=None,camera=None,clock=None):
        now=time.monotonic() if clock is None else clock;state=(live.get('state') or {}).get('status');found={};current=(live.get('state') or {}).get('currentTool')
        def add(key,severity,message,source='Duet',confirmed=True):found[key]={'key':key,'severity':severity,'message':message,'source':source,'confirmed':confirmed}
        if state=='halted':add('halted','critical','Duet está detenido por un fallo crítico o una parada de emergencia')
        for index,heater in enumerate((live.get('heat') or {}).get('heaters') or []):
            if isinstance(heater,dict) and heater.get('state')=='fault':add('heater-'+str(index),'critical',f'Fallo confirmado del calentador {index}')
        active_drives=set()
        for tool in tools or []:
            if isinstance(tool,dict) and tool.get('number')==current:active_drives.update(d for d in tool.get('extruders',[]) if isinstance(d,int))
        monitors=(live.get('sensors') or {}).get('filamentMonitors') or []
        if state in ('processing','paused','pausing','resuming'):
            for index,monitor in enumerate(monitors):
                if not isinstance(monitor,dict) or (active_drives and index not in active_drives):continue
                status=monitor.get('status')
                if status in FILAMENT:
                    if active_drives:add('filament-'+str(index),'critical' if status in ('noFilament','tooLittleMovement','tooMuchMovement') else 'warning',f'D{index}: {FILAMENT[status]}')
                    else:add('filament-unknown-'+str(index),'warning',f'Sensor D{index}: {FILAMENT[status]}; falta confirmar la asignación de la herramienta','Sensor',False)
            if camera and camera.get('running') and not camera.get('live'):add('camera','warning','La cámara no entrega imagen reciente; no se puede vigilar visualmente','Cámara',False)
        if state=='paused':add('paused','warning','Impresión pausada; revisa sensores y el mensaje de Duet')
        message=(live.get('state') or {}).get('displayMessage')
        if message and any(word in str(message).lower() for word in ('error','fault','runout','filament','atasco')):add('firmware-message','warning',str(message)[:300])
        if self.previous in ('processing','paused','pausing','resuming') and state in ('idle','off'):
            if job.get('lastFileAborted'):self.aborted_latched=True
        if state=='processing':self.aborted_latched=False
        if self.aborted_latched:add('aborted','critical','El firmware informa que la impresión fue abortada')
        position=(job or {}).get('filePosition');axes=(live.get('move') or {}).get('axes') or [];signature=(position,tuple(a.get('machinePosition') for a in axes if isinstance(a,dict)))
        heating=any(isinstance(h,dict) and isinstance(h.get('active'),(int,float)) and isinstance(h.get('current'),(int,float)) and h['active']-h['current']>12 for h in (live.get('heat') or {}).get('heaters',[]))
        if signature!=self.last_position or state!='processing' or heating:self.last_position=signature;self.last_motion=now
        elif state=='processing' and position is not None and now-self.last_motion>=120:add('no-progress','warning','Sin avance ni movimiento reciente: revisa si Duet está esperando una operación','Telemetría',False)
        if transport and transport.get('state')=='offline':add('connection','critical','Sin comunicación reciente con Duet; esto no confirma que la máquina se haya detenido','Conexión',True)
        if vision and vision.get('state')=='suspected_failure':add('vision','warning','Posible fallo visual persistente; revisa pieza, adhesión y extrusión','IA visual',False)
        new=[]
        for key,item in found.items():
            old=self.active.get(key)
            if not old or old['message']!=item['message']:
                record={**item,'time':time.strftime('%H:%M:%S'),'timestamp':time.time()};self.events.append(record);new.append(record)
        self.events=self.events[-200:];self.active=found;self.previous=state
        return sorted(found.values(),key=lambda a:a['severity']!='critical'),new
