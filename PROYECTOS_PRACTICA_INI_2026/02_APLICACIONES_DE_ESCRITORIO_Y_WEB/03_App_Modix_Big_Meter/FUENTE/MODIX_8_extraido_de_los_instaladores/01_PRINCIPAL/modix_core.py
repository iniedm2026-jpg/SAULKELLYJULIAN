"""MODIX Control Center. Standard-library-only geometry, G-code and Duet helpers."""
from __future__ import annotations
import json, math, os, re, struct, tempfile, time, uuid, zipfile, io, xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPCookieProcessor
from urllib.error import HTTPError, URLError
import http.cookiejar
import threading

SUPPORTED_MODELS = {'.stl','.obj','.3mf'}
SUPPORTED_GCODE = {'.gcode','.gco','.g','.gc'}
MAX_UPLOAD = 350*1024*1024

def safe_filename(name):
    text=Path(str(name).replace('\\','/')).name
    return re.sub(r'[^a-zA-Z0-9_. -]', '_', text)[:140] or 'archivo'

def iter_triangles(filename):
    """Yield STL/OBJ/3MF triangles in mm. No external packages required."""
    ext=Path(filename).suffix.lower()
    if ext=='.stl':
        with open(filename,'rb') as f:
            header=f.read(84)
            if len(header)<84: raise ValueError('STL incompleto')
            n=struct.unpack_from('<I',header,80)[0]
            if n>0 and os.fstat(f.fileno()).st_size==84+50*n:
                for _ in range(n):
                    b=f.read(50)
                    if len(b)<50: raise ValueError('STL incompleto')
                    vals=struct.unpack_from('<12f',b)
                    yield (vals[3:6],vals[6:9],vals[9:12])
                return
        vertices=[]
        with open(filename,'r',encoding='utf-8',errors='replace') as f:
            for line in f:
                s=line.strip().split()
                if len(s)>=4 and s[0].lower()=='vertex':
                    try: vertices.append(tuple(float(v) for v in s[1:4]))
                    except ValueError: continue
                    if len(vertices)==3:
                        yield tuple(vertices); vertices=[]
        return
    if ext=='.obj':
        verts=[]
        with open(filename,'r',encoding='utf-8',errors='replace') as f:
            for line in f:
                if line.startswith('v '):
                    x=line.split()
                    if len(x)>=4: verts.append(tuple(map(float,x[1:4])))
                elif line.startswith('f '):
                    face=[]
                    for p in line.split()[1:]:
                        index=int(p.split('/')[0]); index=(len(verts)+index if index<0 else index-1)
                        face.append(index)
                    for i in range(1,len(face)-1):
                        try: yield (verts[face[0]],verts[face[i]],verts[face[i+1]])
                        except IndexError: raise ValueError('OBJ tiene índices de vértice inválidos')
        return
    if ext=='.3mf':
        with zipfile.ZipFile(filename) as z:
            members=[x for x in z.namelist() if x.lower().endswith('.model') and not x.startswith('Metadata/')]
            if not members: raise ValueError('3MF sin archivo 3D válido')
            info=z.getinfo(members[0]);
            if info.file_size>150*1024*1024: raise ValueError('Modelo 3MF demasiado grande')
            root=ET.fromstring(z.read(members[0]))
            unit=root.attrib.get('unit','millimeter').lower()
            factor={'micron':.001,'millimeter':1,'centimeter':10,'meter':1000,'inch':25.4,'foot':304.8}.get(unit,1)
            ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
            geometry={}
            for obj in root.findall('.//m:resources/m:object',ns):
                mesh=obj.find('m:mesh',ns)
                if mesh is None: continue
                vert=[]
                for v in mesh.findall('m:vertices/m:vertex',ns):
                    vert.append((float(v.get('x',0))*factor,float(v.get('y',0))*factor,float(v.get('z',0))*factor))
                triangles=[]
                for t in mesh.findall('m:triangles/m:triangle',ns):
                    triangles.append((int(t.get('v1')),int(t.get('v2')),int(t.get('v3'))))
                geometry[obj.get('id')]=(vert,triangles)
            build=root.findall('.//m:build/m:item',ns)
            if not build: build=[{'objectid':oid} for oid in geometry]
            for item in build:
                oid=item.get('objectid'); mesh=geometry.get(oid)
                if not mesh: continue
                verts, faces=mesh
                transform=item.get('transform')
                if transform:
                    m=list(map(float,transform.split()))
                    if len(m)==12:
                        def xf(v):
                            x,y,z=v
                            return (m[0]*x+m[3]*y+m[6]*z+m[9]*factor,
                                    m[1]*x+m[4]*y+m[7]*z+m[10]*factor,
                                    m[2]*x+m[5]*y+m[8]*z+m[11]*factor)
                    else: xf=lambda v:v
                else: xf=lambda v:v
                for a,b,c in faces:
                    try: yield (xf(verts[a]),xf(verts[b]),xf(verts[c]))
                    except IndexError: raise ValueError('3MF con índices inválidos')
        return
    raise ValueError('Formato no compatible')

def analyze_mesh(filename, sample_limit=1800):
    low=[float('inf')]*3; high=[-float('inf')]*3; total=0; preview=[]
    for tri in iter_triangles(filename):
        total+=1
        for v in tri:
            for i in range(3):
                if not math.isfinite(v[i]): raise ValueError('Malla con coordenadas inválidas')
                low[i]=min(low[i],v[i]); high[i]=max(high[i],v[i])
        if len(preview)<sample_limit:
            preview.append([round(float(t),3) for v in tri for t in v])
        elif total%sample_limit==0:
            preview[(total//sample_limit)%sample_limit]=[round(float(t),3) for v in tri for t in v]
    if not total: raise ValueError('No se encontraron triángulos de un modelo 3D.')
    return {'bounds':[low,high], 'triangles':total, 'preview':preview}

def transform_vertex(point, obj):
    x,y,z=[point[i]*float(obj.get('scale',[1,1,1])[i]) for i in range(3)]
    rx,ry,rz=[math.radians(v) for v in obj.get('rot',[0,0,0])]
    y,z=y*math.cos(rx)-z*math.sin(rx),y*math.sin(rx)+z*math.cos(rx)
    x,z=x*math.cos(ry)+z*math.sin(ry),-x*math.sin(ry)+z*math.cos(ry)
    x,y=x*math.cos(rz)-y*math.sin(rz),x*math.sin(rz)+y*math.cos(rz)
    p=obj.get('pos',[0,0,0]); return (x+p[0],y+p[1],z+p[2])

def transformed_bounds(obj):
    a,b=obj['bounds']; corners=[transform_vertex((x,y,z),obj) for x in (a[0],b[0]) for y in (a[1],b[1]) for z in (a[2],b[2])]
    return [[min(p[i] for p in corners) for i in range(3)],[max(p[i] for p in corners) for i in range(3)]]

def validate_scene(objects, plate):
    if not objects: return ['No hay modelos en la placa']
    if len(objects)>100: return ['Límite de 100 modelos por proyecto']
    problems=[]; boxes=[]
    for obj in objects:
        if not all(math.isfinite(float(v)) for v in obj['pos']+obj['rot']+obj['scale']): problems.append(f"{obj['name']}: transformación inválida"); continue
        if any(float(v)<=0 for v in obj['scale']): problems.append(f"{obj['name']}: escala inválida"); continue
        a,b=transformed_bounds(obj); boxes.append((obj,a,b))
        if a[0]<-.01 or a[1]<-.01 or a[2]<-.01 or b[0]>plate[0]+.01 or b[1]>plate[1]+.01 or b[2]>plate[2]+.01:
            problems.append(f"{obj['name']}: excede el volumen configurado")
    for i,(ob,a,b) in enumerate(boxes):
        for other,c,d in boxes[i+1:]:
            if all(min(b[k],d[k])-max(a[k],c[k])>0.5 for k in (0,1,2)):
                problems.append(f"Posible superposición: {ob['name']} / {other['name']}")
    return problems

def export_stl(objects, target):
    count=sum(o['triangles'] for o in objects)
    if count>2**32-1: raise ValueError('Demasiados triángulos para STL binario')
    with open(target,'wb') as out:
        out.write(b'MODIX CONTROL CENTER - STL Export'.ljust(80,b'\x00')); out.write(struct.pack('<I',count))
        for ob in objects:
            for tri in iter_triangles(ob['path']):
                a,b,c=[transform_vertex(p,ob) for p in tri]
                ux,uy,uz=[b[i]-a[i] for i in range(3)]; vx,vy,vz=[c[i]-a[i] for i in range(3)]
                n=(uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx)
                length=math.sqrt(sum(t*t for t in n))
                n=tuple(v/length for v in n) if length else (0,0,0)
                out.write(struct.pack('<12fH',*(n+a+b+c),0))
    return count

WORD=re.compile(r'([XYZEF])\s*([-+]?\d*\.?\d+)',re.I)
def read_gcode(path,max_segments=20000):
    """Streaming G-code analyzer with deterministic visual sampling and byte-position tracking."""
    size=os.path.getsize(path); sample=max(1,size//(max_segments*75)); segments=[]; layers=set(); layer_offsets=[]; e_total=0.0
    xyz=[0.,0.,0.]; extr=0.; a_xyz=True; a_e=True; tool=0; tools=set(); lines=0; p=0
    meta={}; minimum=[float('inf')]*3; maximum=[-float('inf')]*3
    with open(path,'rb') as f:
        for raw in f:
            p+=len(raw); lines+=1
            line=raw.decode('utf-8',errors='ignore').strip()
            if line.startswith(';'):
                m=re.match(r';\s*(?:LAYER|layer)\s*:\s*(\d+)',line)
                if m: meta['layer_comment']=int(m.group(1))+1
                continue
            cmd=line.split(';',1)[0].strip().upper()
            if not cmd: continue
            key=cmd.split()[0]
            if key=='G90': a_xyz=True; continue
            if key=='G91': a_xyz=False; continue
            if key=='M82': a_e=True; continue
            if key=='M83': a_e=False; continue
            if re.fullmatch(r'T\d+',key): tool=int(key[1:]); tools.add(tool); continue
            if key not in ('G0','G1','G00','G01','G92'): continue
            words={k:float(v) for k,v in WORD.findall(cmd)}
            if key=='G92':
                for k,i in [('X',0),('Y',1),('Z',2)]:
                    if k in words: xyz[i]=words[k]
                if 'E' in words: extr=words['E']
                continue
            new=xyz[:]
            for k,i in [('X',0),('Y',1),('Z',2)]:
                if k in words: new[i]=words[k] if a_xyz else new[i]+words[k]
            target=extr
            if 'E' in words: target=words['E'] if a_e else extr+words['E']
            delta=target-extr
            if delta>0 and new!=xyz:
                e_total+=delta; zlayer=round(new[2],3)
                if zlayer not in layers and len(layer_offsets)<25000:layer_offsets.append([p,zlayer])
                layers.add(zlayer); tools.add(tool)
                for v in (xyz,new):
                    for j in range(3): minimum[j]=min(minimum[j],v[j]); maximum[j]=max(maximum[j],v[j])
                if lines%sample==0 and len(segments)<max_segments:
                    segments.append([*[round(v,3) for v in xyz],*[round(v,3) for v in new],p,tool])
            xyz=new; extr=target
    if not layers: return {'lines':lines,'bytes':size,'segments':[],'layers':0,'extrusion_mm':0,'bounds':None,'tools':sorted(tools),'note':'No se detectó extrusión'}
    return {'lines':lines,'bytes':size,'segments':segments,'layers':len(layers), 'z_layers':sorted(layers)[:25000],
        'layer_offsets':layer_offsets,'extrusion_mm':round(e_total,1),'bounds':[minimum,maximum],'tools':sorted(tools),'note':'Capas deducidas de movimientos con extrusión'}

def host_url(value):
    text=str(value or '').strip()
    if not text: raise ValueError('Escribe la IP o el nombre de red de la impresora')
    if not text.startswith(('http://','https://')): text='http://'+text
    u=urlsplit(text)
    if u.scheme not in ('http','https') or not u.hostname or u.username or u.password or u.path not in ('','/') or u.query or u.fragment:
        raise ValueError('Usa únicamente una IP o dirección local, sin rutas ni credenciales')
    if u.port and not 1<=u.port<=65535: raise ValueError('Puerto inválido')
    return f'{u.scheme}://{u.netloc}'

class DuetClient:
    def __init__(self,host,password=''):
        self.host=host_url(host); self.password=password; self.opener=build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar())); self.key=None; self._request_lock=threading.RLock()
    def req(self,path,params=None,data=None,timeout=5):
        with self._request_lock:
            try:return self._req(path,params,data,timeout)
            except HTTPError as exc:
                if exc.code not in (401,403) or path=='/rr_connect':raise
                self.connect()
                return self._req(path,params,data,timeout)
    def _req(self,path,params=None,data=None,timeout=5):
        from urllib.parse import urlencode
        url=self.host+path+('?' + urlencode(params) if params else '')
        headers={'User-Agent':'MODIX-Control-Center/3.0'}
        if self.key is not None: headers['X-Session-Key']=str(self.key)
        if data is not None: headers['Content-Type']='application/octet-stream'
        with self.opener.open(Request(url,data=data,headers=headers,method='POST' if data is not None else 'GET'),timeout=timeout) as response:
            body=response.read(30*1024*1024)
        try: return json.loads(body)
        except Exception: return body.decode('utf-8','replace')
    def connect(self):
        # Legacy rr API works in both Duet standalone and SBC mode.
        r=self.req('/rr_connect',{'password':self.password,'sessionKey':'yes'},timeout=6)
        if not isinstance(r,dict) or r.get('err',1)!=0:
            # Some RRF versions don't understand sessionKey and need plain rr_connect.
            r=self.req('/rr_connect',{'password':self.password},timeout=6)
        if not isinstance(r,dict) or r.get('err',1)!=0:
            raise ConnectionError('Duet rechazó la autenticación. Verifica IP y contraseña.')
        self.key=r.get('sessionKey')
        return r
    def model(self,key):
        response=self.req('/rr_model',{'key':key,'flags':'d99vn'},timeout=4)
        if not isinstance(response,dict) or 'result' not in response: raise ConnectionError(f'Duet no devolvió modelo {key}: {response}')
        return response['result']
    def status(self):
        # Request each subtree to avoid relying on truncated nested model results.
        result={}
        for key in ('state','job','move.axes','heat','tools','fans','sensors'):
            try: result[key]=self.model(key)
            except Exception as e:
                if key in ('state','job'): raise
                result[key]=None
        return normalize_status(result)
    def tune(self,kind,value,active_tool=None):
        """Only a narrow allow-list is accepted. No arbitrary G-code escapes."""
        if not isinstance(value,(int,float)) or not math.isfinite(value):
            raise ValueError('El valor debe ser un número válido')
        if kind=='speed':
            if not 25<=value<=150:raise ValueError('Velocidad permitida: 25 a 150%')
            gcode=f'M220 S{int(round(value))}'
        elif kind=='flow':
            if not 60<=value<=140:raise ValueError('Flujo permitido: 60 a 140%')
            gcode=f'M221 S{int(round(value))}'
        elif kind=='fan':
            if not 0<=value<=100:raise ValueError('Ventilador permitido: 0 a 100%')
            gcode=f'M106 P0 S{value/100:.3f}'
        elif kind=='nozzle_temp':
            if not 0<=value<=290:raise ValueError('Temperatura permitida: 0 a 290 °C')
            if not isinstance(active_tool,int) or not 0<=active_tool<=20:
                raise ValueError('Duet debe confirmar qué herramienta está activa')
            gcode=f'M568 P{active_tool} S{int(round(value))}'
        else:
            raise ValueError('Ajuste no permitido')
        result=self.req('/rr_gcode',{'gcode':gcode},timeout=8)
        if isinstance(result,dict) and result.get('err',0):
            raise ConnectionError('Duet rechazó el ajuste: '+str(result)[:150])
        return {'command':gcode,'response':result}

    def command(self,action):
        commands={'pause':'M25','resume':'M24','cancel':'M0'}
        if action not in commands: raise ValueError('Acción no permitida')
        return self.req('/rr_gcode',{'gcode':commands[action]},timeout=6)
    def upload(self,path):
        name=safe_filename(Path(path).name)
        with open(path,'rb') as f: data=f.read(MAX_UPLOAD+1)
        if len(data)>MAX_UPLOAD: raise ValueError('G-code demasiado grande')
        r=self.req('/rr_upload',{'name':'0:/gcodes/'+name},data=data,timeout=180)
        if not isinstance(r,dict) or r.get('err',1)!=0: raise ConnectionError(f'Duet no confirmó la subida: {r}')
        return name
    def start(self,name):
        name=safe_filename(name)
        if not name.lower().endswith(tuple(SUPPORTED_GCODE)): raise ValueError('Solo se inicia G-code')
        # File name is sanitised to prevent G-code injection.
        return self.req('/rr_gcode',{'gcode':f'M32 "0:/gcodes/{name}"'},timeout=8)
    def download_file(self,name,max_size=2000000):
        from urllib.parse import urlencode
        headers={'X-Session-Key':str(self.key)} if self.key is not None else {}
        with self._request_lock:
            request=Request(self.host+'/rr_download?'+urlencode({'name':name}),headers=headers)
            with self.opener.open(request,timeout=15) as response:
                body=response.read(max_size+1)
        if len(body)>max_size:raise ValueError('Archivo remoto demasiado grande')
        return body
    def download_job(self,target,max_size=MAX_UPLOAD):
        job=self.model('job'); name=(job or {}).get('file',{}).get('fileName')
        if not name: raise ValueError('No hay un trabajo activo para descargar')
        from urllib.parse import urlencode
        u=self.host+'/rr_download?'+urlencode({'name':name})
        headers={'User-Agent':'MODIX-Control-Center/3.0'}
        if self.key is not None: headers['X-Session-Key']=str(self.key)
        total=0
        with self.opener.open(Request(u,headers=headers),timeout=90) as response,open(target,'wb') as out:
            while True:
                part=response.read(1024*256)
                if not part: break
                total+=len(part)
                if total>max_size: raise ValueError('G-code remoto excede el límite')
                out.write(part)
        return name

def normalize_status(raw):
    state=raw.get('state') or {}; job=raw.get('job') or {}; move=raw.get('move.axes') or []
    heat=raw.get('heat') or {}; tools=raw.get('tools') or []; fans=raw.get('fans') or []; sensors=raw.get('sensors') or {}
    file=(job.get('file') or {}); heaters=heat.get('heaters') or []
    raw_tool=state.get('currentTool'); tool=next((t for t in tools if t.get('number')==raw_tool),None)
    # RRF tool identifiers may be sparse (e.g. T0, T2); index is not the tool number.
    heater_indices=(tool or {}).get('heaters') or []
    hotends=[]
    for t in tools:
        ids=t.get('heaters') or []; temps=[heaters[i] for i in ids if isinstance(i,int) and 0<=i<len(heaters)]
        hotends.append({'number':t.get('number'),'name':t.get('name') or f"T{t.get('number','?')}",
          'active':t.get('number')==raw_tool,'heaters':[{'current':h.get('current'),'target':h.get('active'),'state':h.get('state')} for h in temps]})
    bed_heaters=heat.get('bedHeaters') or []
    beds=[{'number':number,'current':heaters[i].get('current'),'target':heaters[i].get('active'),'state':heaters[i].get('state')}
          for number,i in enumerate(bed_heaters) if isinstance(i,int) and 0<=i<len(heaters)]
    current_heater=next((heaters[i] for i in heater_indices if isinstance(i,int) and 0<=i<len(heaters)),None)
    filaments=[]
    for i,monitor in enumerate(sensors.get('filamentMonitors') or []):
        if not isinstance(monitor,dict):continue
        filaments.append({'sensor':i,'status':monitor.get('status'),'present':monitor.get('filamentPresent'),
          'mode':monitor.get('enableMode'),'type':monitor.get('type'),'extruder':monitor.get('extruder')})
    axes=[]
    for i,a in enumerate(move):
        if not isinstance(a,dict): continue
        low=a.get('min'); high=a.get('max')
        travel=high-low if isinstance(low,(int,float)) and isinstance(high,(int,float)) else None
        axes.append({'axis':a.get('letter', 'XYZ'[i] if i<3 else str(i)), 'position':a.get('machinePosition'),
                    'userPosition':a.get('userPosition'),'min':low,'max':high,'travel':travel,'homed':a.get('homed')})
    size=file.get('size'); at=job.get('filePosition'); frac=(at/size if isinstance(at,(int,float)) and isinstance(size,(int,float)) and size>0 else None)
    frac=max(0,min(1,frac)) if frac is not None else None
    times=job.get('timesLeft') or {}
    remaining_source=next((k for k in ('slicer','file','filament') if isinstance(times.get(k),(int,float)) and times[k]>0),None)
    remaining=times.get(remaining_source) if remaining_source else (0 if any(v==0 for v in times.values()) else None)
    return {'connected':True,'status':state.get('status','unknown'),'message':state.get('displayMessage'),
        'tool':raw_tool,'tool_name':(tool or {}).get('name'),'tools':hotends,
        'nozzle':{'current':current_heater.get('current'),'target':current_heater.get('active')} if current_heater else None,
        'beds':beds,'axes':axes,'fans':[{'actual':x.get('actualValue'),'requested':x.get('requestedValue')} for x in fans if isinstance(x,dict)],
        'file':file.get('fileName'),'size':size,'position':at,'progress':round(frac*100,2) if frac is not None else None,
        'layer':job.get('layer'),'total_layers':file.get('numLayers'), 'z_max':file.get('height'),
        'layer_height':file.get('layerHeight'),'elapsed':job.get('duration'),'remaining':remaining,'remaining_source':remaining_source,
        'filament':file.get('filament'),'alarm':state.get('status') in ('halted','off'),
        'last_cancelled':job.get('lastFileCancelled'),'last_aborted':job.get('lastFileAborted'),
        'heater_faults':[i for i,h in enumerate(heaters) if isinstance(h,dict) and h.get('state')=='fault'],
        'timestamp':time.time(),'source':'Duet / RepRapFirmware', 'filament_sensors':filaments}

# Unified parser with arcs and sampling across the full model.
from modix_advanced import read_gcode
