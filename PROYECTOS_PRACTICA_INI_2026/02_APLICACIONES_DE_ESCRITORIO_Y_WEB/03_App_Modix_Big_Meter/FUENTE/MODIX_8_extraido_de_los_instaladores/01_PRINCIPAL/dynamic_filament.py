"""Ciclo M591 del extrusor activo, ejecutado por el hilo de telemetría."""
import math,re,time

NUMBER=r'[-+]?(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][-+]?\d+)?'
MEASURED=re.compile(r'\bmeasured\s+(?:sensitivity\s+)?('+NUMBER+r')\s*mm\s*/\s*pulse\b',re.I)
CHECK=re.compile(r'\bcheck\s+every\s+('+NUMBER+r')\s*mm\b',re.I)
PIN=re.compile(r'\bPulse[- ]type\s+filament\s+monitor\s+on\s+pin\s+(.+?),\s*(?:enabled\b|disabled\b)',re.I)
BAD={'noFilament','tooLittleMovement','tooMuchMovement','sensorError','noDataReceived','noMonitor','sensorNotDetected'}

def positive(value):
    if isinstance(value,bool):return None
    try:result=float(str(value).replace(',','.'))
    except (ValueError,TypeError):return None
    return result if math.isfinite(result) and 0<result<=1000000 else None

def active_drive(state,tools):
    if not isinstance(state,dict) or state.get('status')!='processing':return None
    number=state.get('currentTool')
    if isinstance(number,bool) or not isinstance(number,int) or number<0:return None
    matches=[t for t in tools or [] if isinstance(t,dict) and t.get('number')==number]
    if len(matches)!=1:return None
    tool=matches[0];drives=tool.get('extruders')
    if not isinstance(drives,list) or not drives or any(isinstance(d,bool) or not isinstance(d,int) for d in drives):return None
    if len(drives)>1:
        mix=tool.get('mix')
        if not isinstance(mix,list) or len(mix)!=len(drives):return None
        if any(not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) or v<0 for v in mix):return None
        drives=[d for d,weight in zip(drives,mix) if weight>0]
    return (number,drives[0]) if len(drives)==1 and drives[0] in (0,1) else None

def parse_report(text,drive):
    if drive not in (0,1) or not isinstance(text,str):return None
    reports=re.split(r'(?=Pulse[- ]type\s+filament\s+monitor\s+on\s+pin\b)',text,flags=re.I);matches=[]
    for report in reports:
        pin=PIN.search(report)
        if not pin:continue
        pins=set(int(v) for v in re.findall(r'(?<![A-Za-z0-9_])e([01])stop(?![A-Za-z0-9_])',pin[1],flags=re.I))
        if pins!={drive}:continue
        result={'drive':drive,'raw':report.strip(),'pin':f'e{drive}stop','measured':None,'sample_distance':None,'reason':'Esperando datos de calibración'}
        measured=list(MEASURED.finditer(report));sample=list(CHECK.finditer(report))
        if len(measured)==1 and len(sample)==1:
            result['measured']=positive(measured[0][1]);result['sample_distance']=positive(sample[0][1])
            if result['measured'] and result['sample_distance']:result['reason']='Medición válida'
        matches.append(result)
    return matches[0] if len(matches)==1 else None

def configuration(report):
    drive=report.get('drive');length=positive(report.get('measured'));sample=positive(report.get('sample_distance'))
    if drive not in (0,1) or not length or not sample:raise ValueError('Falta una sensibilidad medida y un E válidos en la respuesta nueva de M591')
    return f'M591 D{drive} P7 C"e{drive}stop" S1 L{length:.9g} E{sample:.9g} R5:800'

class DynamicFilament:
    def __init__(self,clock=time.monotonic):
        self.clock=clock;self.last=None;self.context=None;self.report={'state':'waiting','message':'Esperando impresión','drive':None};self.pending=None
    def status(self,state,message,**values):
        self.report={'state':state,'message':message,'timestamp':time.time(),**values};return dict(self.report)
    def step(self,duet,live,tools,job,running=lambda:True):
        options=dict(getattr(duet,'filament_options',{}));enabled=options.get('enabled',False)
        if not enabled:
            self.last=self.context=None;return self.status('disabled','Ajuste dinámico M591 desactivado')
        target=active_drive(live.get('state') or {},tools)
        if target is None:
            self.last=self.context=None
            message='Esperando impresión; no se modifica el sensor'
            if (live.get('state') or {}).get('status')=='processing':message='Duet no identificó un único extrusor D0/D1 para la herramienta activa'
            return self.status('waiting',message)
        tool,drive=target;file=(job or {}).get('file') or {};context=(tool,drive,file.get('fileName'),file.get('size'));now=self.clock();interval=10 if options.get('interval')==10 else 15
        if self.context==context and self.last is not None and now-self.last<interval:return dict(self.report)
        self.context=context;self.last=now;epoch=getattr(duet,'interrupt_epoch',0);check=lambda:running() and bool(getattr(duet,'filament_options',{}).get('enabled')) and getattr(duet,'interrupt_epoch',0)==epoch
        base={'tool':tool,'drive':drive,'interval':interval}
        try:
            if not check():return self.status('waiting','Ciclo cancelado antes de consultar',**base)
            text=duet.query_filament(drive,lambda value:parse_report(value,drive) is not None,check)
            report=parse_report(text,drive)
            if report is None:return self.status('skipped','Respuesta M591 ausente, ambigua o de otro sensor; no se modifica nada',**base)
            base.update({'query':f'M591 D{drive}','reply':report['raw'][:3000]})
            if not report['measured'] or not report['sample_distance']:return self.status('waiting','Sin medición nueva válida; se mantiene la configuración actual',**base)
            command=configuration(report);base.update({'measured_L':report['measured'],'retained_E':report['sample_distance'],'command':command})
            if not check():return self.status('skipped','Se desactivó el ciclo antes de aplicar',**base)
            # Volver a leer el firmware: la herramienta puede cambiar durante la consulta.
            state=duet.model('state','d99vn',timeout=3) or {};current_tools=duet.model('tools','d99vn',timeout=3) or []
            if active_drive(state,current_tools)!=target:return self.status('skipped','La impresión o el extrusor cambiaron; se descarta esta lectura',**base)
            monitor=duet.model(f'sensors.filamentMonitors[{drive}]','d99vn',timeout=3)
            if not isinstance(monitor,dict) or monitor.get('status') not in ('ok','disabled'):
                return self.status('skipped','Sensor sin estado correcto; no se reinicia ni se oculta un fallo',**base)
            if not check():return self.status('skipped','Ciclo cancelado antes de enviar',**base)
            # Revisión inmediata del estado, tras las lecturas de configuración.
            state=duet.model('state','d99vn',timeout=3) or {}
            if active_drive(state,current_tools)!=target:return self.status('skipped','Cambio de herramienta o pausa antes de aplicar',**base)
            response=duet.gcode(command);data=response.json()
            if isinstance(data,dict) and data.get('err',0):raise RuntimeError('Duet rechazó el M591 dinámico')
            return self.status('sent',f'D{drive}: enviado L{report["measured"]:.9g}; E{report["sample_distance"]:.9g} conservado',**base)
        except Exception as error:return self.status('error','Ciclo M591 omitido: '+str(error)[:180],**base)
        finally:self.last=self.clock()
