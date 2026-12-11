"""MODIX 5: trayectorias, mapa de cama, registro persistente y cámara USB."""
from __future__ import annotations
import array, bisect, csv, hashlib, io, json, math, os, re, threading, time
from pathlib import Path

CMD = re.compile(r'^([GMT])\s*(-?\d+)', re.I)
PARAM = re.compile(r'([A-Z])\s*([-+]?(?:\d*\.\d+|\d+\.?\d*))', re.I)
ACTIVE = {'processing','simulating','resuming','paused','pausing','changingTool','cancelling'}

def arc_points(p, q, words, clockwise):
    """Arcos XY I/J o R, incluidos círculos completos y hélices."""
    if 'I' in words or 'J' in words:
        cx, cy = p[0]+words.get('I',0), p[1]+words.get('J',0)
    elif 'R' in words:
        dx,dy=q[0]-p[0],q[1]-p[1]; chord=math.hypot(dx,dy); radius=abs(words['R'])
        if chord < 1e-10 or chord > 2*radius+1e-7: return [q[:3]]
        h=math.sqrt(max(0,radius*radius-chord*chord/4))
        sign=(-1 if clockwise else 1)*(1 if words['R']>=0 else -1)
        cx=(p[0]+q[0])/2-sign*dy/chord*h
        cy=(p[1]+q[1])/2+sign*dx/chord*h
    else: return [q[:3]]
    radius=math.hypot(p[0]-cx,p[1]-cy)
    if radius < 1e-9: return [q[:3]]
    a=math.atan2(p[1]-cy,p[0]-cx); b=math.atan2(q[1]-cy,q[0]-cx)
    if clockwise:
        if b>=a-1e-9: b-=2*math.pi
    elif b<=a+1e-9: b+=2*math.pi
    sweep=b-a; n=max(2,min(360,math.ceil(abs(sweep)*radius/1.0)))
    return [[cx+radius*math.cos(a+sweep*t/n),cy+radius*math.sin(a+sweep*t/n),p[2]+(q[2]-p[2])*t/n] for t in range(1,n)]+[q[:3]]

def read_gcode(path, max_segments=50000):
    xyz=[0.,0.,0.]; e=0.; absolute=True; abs_e=True; unit=1.; plane='G17'; tool=0
    segments=[]; stride=1; seen=0; total_e=0.; tools=set(); layers={}; offsets=[]; warnings=set()
    lo=[math.inf]*3; hi=[-math.inf]*3; position=0; lines=0; sha=hashlib.sha256()
    with open(path,'rb') as source:
        for raw in source:
            position+=len(raw); lines+=1; sha.update(raw)
            text=raw.decode('utf-8','replace').split(';',1)[0].strip().upper()
            text=re.sub(r'^N\d+\s*','',text)
            match=CMD.match(text)
            if not match: continue
            command=match[1]+str(int(match[2])); w={k:float(v) for k,v in PARAM.findall(text[match.end():])}
            if not all(math.isfinite(v) for v in w.values()): raise ValueError('Coordenada no finita en G-code')
            if command=='G90': absolute=True
            elif command=='G91': absolute=False
            elif command=='M82': abs_e=True
            elif command=='M83': abs_e=False
            elif command=='G20': unit=25.4
            elif command=='G21': unit=1.
            elif command in ('G17','G18','G19'): plane=command
            elif match[1]=='T' and int(match[2])>=0: tool=int(match[2]);tools.add(tool)
            elif command in ('G0','G1','G2','G3','G92'):
                w={k:(v*unit if k in 'XYZI JRE'.replace(' ','') else v) for k,v in w.items()}
                if command=='G92':
                    for i,k in enumerate('XYZ'):
                        if k in w: xyz[i]=w[k]
                    if 'E' in w:e=w['E']
                    continue
                q=[(w[k] if absolute else xyz[i]+w[k]) if k in w else xyz[i] for i,k in enumerate('XYZ')]
                target=(w['E'] if abs_e else e+w['E']) if 'E' in w else e
                if target>e+1e-9 and (q!=xyz or command in ('G2','G3')):
                    points=[q]
                    if command in ('G2','G3'):
                        if plane=='G17': points=arc_points(xyz,q,w,command=='G2')
                        else:warnings.add('Arcos G18/G19 aproximados por sus extremos')
                    total_e+=target-e;tools.add(tool);z=round(q[2],3)
                    if z not in layers and len(layers)<25000:layers[z]=position;offsets.append([position,z])
                    start=xyz
                    for end in points:
                        for vertex in (start,end):
                            for i in range(3):lo[i]=min(lo[i],vertex[i]);hi[i]=max(hi[i],vertex[i])
                        seen+=1
                        if seen%stride==0:segments.append([*[round(v,4) for v in start],*[round(v,4) for v in end],position,tool])
                        if len(segments)>max_segments:segments=segments[::2];stride*=2
                        start=end
                xyz=q;e=target
    return {'lines':lines,'bytes':position,'sha256':sha.hexdigest(),'segments':segments,'layers':len(layers),
            'z_layers':sorted(layers),'layer_offsets':offsets,'bounds':[lo,hi] if layers else None,
            'tools':sorted(tools),'extrusion_mm':round(total_e,2),'total_segments':seen,
            'note':'Trayectorias G0/G1/G2/G3; capas deducidas por Z de extrusión. '+('; '.join(sorted(warnings)) or 'Vista muestreada de todo el archivo.')}

class LineIndex:
    """Índice de bloques: localizar línea/byte sin conservar el texto completo en RAM."""
    def __init__(self):self.signature=None;self.blocks=[];self.lines=0
    def locate(self,path,offset):
        p=Path(path);s=p.stat();signature=(str(p),s.st_size,s.st_mtime_ns)
        if self.signature!=signature:
            blocks=[];pos=0;count=0
            with p.open('rb') as f:
                for raw in f:
                    if count%1000==0:blocks.append((pos,count))
                    count+=1;pos+=len(raw)
            self.signature=signature;self.blocks=blocks;self.lines=count
        if not self.blocks:return None
        offset=max(0,min(int(offset),max(0,s.st_size-1)))
        i=max(0,bisect.bisect_right(self.blocks,(offset,10**15))-1);pos,count=self.blocks[i]
        with p.open('rb') as f:
            f.seek(pos)
            for raw in f:
                count+=1
                if pos+len(raw)>offset:return {'line':count,'line_byte':pos,'text':raw.decode('utf-8','replace').strip()[:500]}
                pos+=len(raw)

def parse_heightmap(text,name='heightmap.csv'):
    rows=list(csv.reader(io.StringIO(text)));header=None
    for i,row in enumerate(rows):
        if row and row[0].strip().lower() in ('xmin','axis0'):header=i;break
    if header is None or header+1>=len(rows):raise ValueError('No se reconoce el encabezado heightmap RRF')
    d=dict(zip([x.strip().lower() for x in rows[header]],rows[header+1]))
    def value(*keys):return float(next(d[k] for k in keys if k in d))
    try:
        nx=int(value('xnum','num0'));ny=int(value('ynum','num1'));x=value('xmin','min0');y=value('ymin','min1')
        dx=value('xspacing','spacing0');dy=value('yspacing','spacing1')
    except (ValueError,StopIteration):raise ValueError('Dimensiones del mapa inválidas')
    if not (1<=nx<=300 and 1<=ny<=300 and dx>0 and dy>0 and all(math.isfinite(v) for v in (x,y,dx,dy))):raise ValueError('Dimensiones del mapa fuera de rango')
    grid=[];valid=[]
    for row in rows[header+2:header+2+ny]:
        out=[]
        for cell in row[:nx]:
            try:v=float(cell);v=v if math.isfinite(v) else None
            except ValueError:v=None
            out.append(v)
            if v is not None:valid.append(v)
        grid.append(out+[None]*(nx-len(out)))
    while len(grid)<ny:grid.append([None]*nx)
    if not valid:raise ValueError('El mapa no tiene mediciones válidas')
    mean=sum(valid)/len(valid)
    return {'name':name,'nx':nx,'ny':ny,'x0':x,'y0':y,'dx':dx,'dy':dy,'grid':grid,'min':min(valid),'max':max(valid),
            'range':max(valid)-min(valid),'mean':mean,'std':math.sqrt(sum((v-mean)**2 for v in valid)/len(valid))}

def atomic_json(path,data):
    path=Path(path);tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),'utf-8');os.replace(tmp,path)

class Journal:
    def __init__(self,directory):
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
        self.lock=threading.RLock();self.previous=None;self.last_active=None;self.records=[];self.checkpoint_time=0;self.index=LineIndex()
        path=self.directory/'eventos.jsonl'
        if path.exists():
            from collections import deque
            with path.open(encoding='utf-8') as f:
                for line in deque(f,maxlen=300):
                    try:self.records.append(json.loads(line))
                    except ValueError:pass
    def add(self,kind,message,snapshot):
        record={'id':os.urandom(8).hex(),'time':time.strftime('%Y-%m-%d %H:%M:%S'),'kind':kind,'message':message,'snapshot':snapshot}
        with self.lock:
            with (self.directory/'eventos.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(record,ensure_ascii=False,allow_nan=False)+'\n')
            self.records.append(record);self.records=self.records[-300:]
        return record
    def snapshot(self,status,path,gcode,remote):
        snap=dict(status)
        names=[str(x).replace('\\','/').split('/')[-1].lower() for x in (path,remote) if x]
        match=bool(path and gcode and str(status.get('file') or '').replace('\\','/').split('/')[-1].lower() in names and status.get('size')==gcode.get('bytes'))
        snap['verified_file']=match;snap['source_sha256']=gcode.get('sha256') if match else None
        if match and isinstance(status.get('position'),(int,float)):
            snap.update(self.index.locate(path,status['position']) or {})
        return snap
    def observe(self,status,path=None,gcode=None,remote=None):
        with self.lock:
            prev=self.previous;snap=self.snapshot(status,path,gcode,remote);st=status.get('status');new=[]
            def emit(kind,msg,point=None):new.append(self.add(kind,msg,point or snap))
            if status.get('connected'):
                if prev and not prev.get('connected'):emit('CONEXIÓN RESTABLECIDA','La impresora vuelve a responder')
                old=(prev or {}).get('status')
                if st!=old or (prev or {}).get('file')!=status.get('file'):
                    if st=='paused':emit('PAUSA','Trabajo pausado por Duet')
                    elif st=='halted':emit('ERROR','Máquina detenida por firmware')
                    elif st=='cancelling':emit('CANCELACIÓN','Duet está cancelando el trabajo')
                    elif st in ('processing','resuming','simulating'):
                        emit('REANUDADA' if old in ('paused','pausing') else 'INICIO','Trabajo en curso: '+str(status.get('file') or 'sin nombre'))
                    elif st in ('idle','off') and old in ACTIVE:
                        point=self.last_active or snap
                        if status.get('last_cancelled'):emit('CANCELADA','Cancelación informada por firmware',point)
                        elif status.get('last_aborted'):emit('ERROR','Trabajo abortado por firmware',point)
                        elif (point.get('progress') or 0)>=99.5:emit('FINALIZADA','Trabajo finalizado según avance reportado',point)
                        else:emit('INTERRUMPIDA','El trabajo dejó de estar activo; consulta Duet para determinar la causa',point)
                before={x.get('sensor'):x.get('status') for x in (prev or {}).get('filament_sensors',[])}
                for sensor in status.get('filament_sensors',[]):
                    if sensor.get('status') in ('noFilament','tooLittleMovement','tooMuchMovement','sensorError') and before.get(sensor.get('sensor'))!=sensor.get('status'):
                        emit('FILAMENTO',f"Sensor {sensor.get('sensor')}: {sensor.get('status')}")
                old_faults=set((prev or {}).get('heater_faults',[]))
                for heater in status.get('heater_faults',[]):
                    if heater not in old_faults:emit('ERROR',f'Fallo del calentador {heater}')
                if st in ACTIVE:
                    self.last_active=snap
                    if time.monotonic()-self.checkpoint_time>4:
                        atomic_json(self.directory/'ultimo_estado.json',snap);self.checkpoint_time=time.monotonic()
            elif prev and prev.get('connected'):emit('CONEXIÓN PERDIDA','Sin respuesta de la impresora',self.last_active or snap)
            self.previous=dict(status)
            return new
    def export_csv(self):
        out=io.StringIO(newline='');writer=csv.writer(out);writer.writerow(['fecha','evento','detalle','archivo','byte','linea','capa','herramienta','progreso'])
        with self.lock:
            for event in self.records:
                s=event['snapshot'];writer.writerow([event['time'],event['kind'],event['message'],s.get('file'),s.get('position'),s.get('line'),s.get('layer'),s.get('tool'),s.get('progress')])
        return ('\ufeff'+out.getvalue()).encode('utf-8')

class _LegacyUSBCamera:
    def __init__(self,on_frame):
        self.on_frame=on_frame;self.lock=threading.RLock();self.worker=None;self.stop_event=threading.Event()
        self.index=0;self.error=None;self.running=False;self.last=0;self.jpeg=None
    def status(self):
        with self.lock:
            age=round(time.time()-self.last,1) if self.last else None
            return {'running':self.running,'live':self.running and age is not None and age<7,'age':age,'index':self.index,'error':self.error,
                    'source':'USB de la PC principal · captura nativa DirectShow','resolution':'1280 × 720 solicitada','fps':8}
    def start(self,index=0):
        if isinstance(index,bool) or not isinstance(index,int) or not 0<=index<=15:raise ValueError('Cámara: índice entre 0 y 15')
        self.stop()
        with self.lock:
            self.index=index;self.error=None;self.running=True;self.last=0;self.jpeg=None;self.stop_event=threading.Event()
            self.worker=threading.Thread(target=self._run,args=(index,self.stop_event),daemon=True);self.worker.start()
        return self.status()

    def _run(self,index,stop):
        cap=None
        try:
            import cv2
            while not stop.is_set():
                cap=cv2.VideoCapture(index,cv2.CAP_DSHOW if os.name=='nt' else cv2.CAP_ANY)
                if not cap.isOpened():
                    cap.release();cap=cv2.VideoCapture(index)
                if not cap.isOpened():
                    with self.lock:self.error='No se pudo abrir la cámara. Verifica índice, USB y permiso de Windows.'
                    cap.release();cap=None;stop.wait(4);continue
                cap.set(cv2.CAP_PROP_FRAME_WIDTH,1280);cap.set(cv2.CAP_PROP_FRAME_HEIGHT,720);cap.set(cv2.CAP_PROP_FPS,15)
                fails=0
                while not stop.is_set():
                    ok,frame=cap.read()
                    if not ok:
                        fails+=1
                        if fails>12:break
                        stop.wait(.1);continue
                    fails=0
                    if frame.shape[1]>1280:frame=cv2.resize(frame,(1280,round(frame.shape[0]*1280/frame.shape[1])))
                    ok,encoded=cv2.imencode('.jpg',frame,[cv2.IMWRITE_JPEG_QUALITY,75])
                    if ok and not stop.is_set():
                        jpeg=encoded.tobytes()
                        with self.lock:self.last=time.time();self.jpeg=jpeg;self.error=None
                        self.on_frame(jpeg)
                    stop.wait(.125)
                cap.release();cap=None
                if not stop.is_set():
                    with self.lock:self.error='Cámara desconectada; intentando recuperar la conexión…';self.jpeg=None
                    stop.wait(2)
        except Exception as e:
            with self.lock:self.error=str(e)
        finally:
            if cap is not None:cap.release()
            with self.lock:self.running=False;self.jpeg=None
    def stop(self):
        with self.lock:worker=self.worker;self.stop_event.set()
        if worker and worker.is_alive():
            worker.join(5)
            if worker.is_alive():raise RuntimeError('La cámara aún se está cerrando; espera unos segundos')
        with self.lock:self.running=False;self.jpeg=None;self.last=0
        return self.status()

from camera_engine import USBCamera
