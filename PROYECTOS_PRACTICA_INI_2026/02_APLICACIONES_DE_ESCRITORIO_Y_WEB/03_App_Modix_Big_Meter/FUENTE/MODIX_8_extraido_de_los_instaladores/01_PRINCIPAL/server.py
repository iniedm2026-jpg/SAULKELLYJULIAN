#!/usr/bin/env python3
"""MODIX Control Center 5 | Estación local Windows con cámara USB nativa."""
from __future__ import annotations
import atexit
import json, os, secrets, shutil, subprocess, sys, threading, time, traceback, urllib.parse, webbrowser, zipfile, io, bisect, socket, math
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from tempfile import mkdtemp
from concurrent.futures import ThreadPoolExecutor
from modix_core import (DuetClient,analyze_mesh,safe_filename,transformed_bounds,validate_scene,
                        export_stl,read_gcode,host_url,SUPPORTED_MODELS,SUPPORTED_GCODE,MAX_UPLOAD)
from modix_advanced import USBCamera, Journal, parse_heightmap, atomic_json

ROOT=Path(__file__).resolve().parent
WEB=ROOT/'web'
DATA=Path(os.environ.get('MODIX_DATA_DIR', str(Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'MODIX_6')))
DATA.mkdir(parents=True,exist_ok=True)
UPLOADS=DATA/'uploads'; UPLOADS.mkdir(exist_ok=True)
CONFIG=DATA/'settings.json'
LOCK=threading.RLock(); TOKEN=secrets.token_urlsafe(32)
POOL=ThreadPoolExecutor(max_workers=3)
DEFAULT={ 'plate':[980,1000,1000], 'plate_source':'manual','plate_confirmed':False,'profile_name':'Modix BIG-Meter (configuración pendiente)',
  'tools':{'0':{'diameter':0.4,'name':'Extrusor principal'},'1':{'diameter':0.4,'name':'Extrusor secundario'}},
  'slicer':'PrusaSlicer','slicer_exe':'','slicer_profile':'','cura_machine':'','cura_extruder':'',
  'layer_height':0.3,'infill':15,'perimeters':3,'supports':False,'brim':0, 'host':'', 'poll_seconds':2, 'camera_url':'','camera_index':0,'camera_autostart':False }
def read_config():
    try:
        data=json.loads(CONFIG.read_text('utf8'))
        if isinstance(data,dict):return {**DEFAULT,**data}
    except Exception: pass
    return DEFAULT.copy()
CFG=read_config()
STATUS={'connected':False,'status':'disconnected','timestamp':None,'error':None}
OBJECTS=[]; ACTIVE_FILE=None; ACTIVE_GCODE=None; REMOTE_FILE=None; CONNECTED=None
# Remote viewer is physically isolated: the control API is bound only to loopback.
# The optional LAN viewer has its own read-only server and short-lived secret.
CAMERA_JPEG=None; CAMERA_UPDATED=0.0
REMOTE_SERVER=None; REMOTE_SECRET=''; REMOTE_PORT=None
EVENTS=[]; TASK={'working':False,'message':'','result':None,'error':None,'when':0}
JOURNAL=Journal(DATA/'registros'); HEIGHTMAP=None
def receive_frame(jpeg):
    global CAMERA_JPEG,CAMERA_UPDATED
    with LOCK:CAMERA_JPEG=jpeg;CAMERA_UPDATED=time.time()
CAMERA=USBCamera(receive_frame)
atexit.register(CAMERA.stop)



def log(message,level='info'):
    with LOCK:
        EVENTS.insert(0,{'time':time.strftime('%H:%M:%S'),'message':str(message)[:320],'level':level})
        del EVENTS[100:]

def json_data(body):
    try: return json.loads(body.decode('utf-8'))
    except Exception: raise ValueError('JSON inválido')

def changed_settings(data):
    allowed=['plate','plate_source','plate_confirmed','profile_name','tools','slicer','slicer_exe','slicer_profile','cura_machine','cura_extruder','layer_height','infill','perimeters','supports','brim','host','poll_seconds','camera_url','camera_index','camera_autostart']
    with LOCK:
        draft={**CFG, **{k:data[k] for k in allowed if k in data}}
        p=draft['plate']
        if not isinstance(p,list) or len(p)!=3 or not all(isinstance(x,(int,float)) and 1<=x<=5000 for x in p):
            raise ValueError('Medidas de cama inválidas (1–5000 mm)')
        if draft['slicer'] not in ('PrusaSlicer','CuraEngine'):raise ValueError('Motor no compatible')
        draft['poll_seconds']=max(1,min(10,float(draft['poll_seconds'])))
        draft['layer_height']=max(.05,min(1.5,float(draft['layer_height'])))
        draft['infill']=max(0,min(100,float(draft['infill'])))
        draft['perimeters']=max(1,min(15,int(draft['perimeters'])))
        draft['brim']=max(0,min(25,float(draft['brim'])))
        index=draft.get('camera_index',0)
        if isinstance(index,bool) or not isinstance(index,int) or not 0<=index<=15:raise ValueError('Índice USB inválido')
        draft['camera_autostart']=bool(draft.get('camera_autostart'))
        CFG.update(draft)
        CONFIG.write_text(json.dumps(CFG,ensure_ascii=False,indent=2),'utf8')
    return CFG

def short_obj(o):
    return {k:v for k,v in o.items() if k not in ('path','preview')}

def prepare_obj(o):
    v=short_obj(o);v['preview']=o.get('preview',[]);v['worldBounds']=transformed_bounds(o)
    return v

def create_model(path,name):
    info=analyze_mesh(path)
    low,high=info['bounds']; plate=CFG['plate']
    o={'id':secrets.token_hex(6),'name':safe_filename(name),'path':str(path),**info,
      'pos':[round(plate[0]/2-(low[0]+high[0])/2,3),round(plate[1]/2-(low[1]+high[1])/2,3),-low[2]],
      'rot':[0.,0.,0.], 'scale':[1.,1.,1.], 'enabled':True}
    return o

def monitor_loop():
    global STATUS
    while True:
        with LOCK:
            duet=CONNECTED; delay=CFG['poll_seconds']
        if duet is not None:
            try:
                result=duet.status();
                with LOCK:
                    loaded=ACTIVE_GCODE;remote=REMOTE_FILE
                    if result.get('layer') is None and remote and loaded and result.get('file') and \
                         Path(str(result['file'])).name==Path(str(remote)).name and \
                         result.get('size')==loaded.get('bytes') and isinstance(result.get('position'),(float,int)):
                        offsets=loaded.get('layer_offsets') or []
                        if offsets:
                            idx=bisect.bisect_right([item[0] for item in offsets],result['position'])
                            if idx>0:
                                result['estimated_layer']=idx
                                result['layer_source']='G-code descargado + bytes procesados'
                    if CONNECTED is not duet:continue
                    STATUS=result
                try:
                    for event in JOURNAL.observe(result,ACTIVE_FILE,ACTIVE_GCODE,REMOTE_FILE):log(event['kind']+': '+event['message'])
                except Exception as exc:log('Registro: '+str(exc),'error')
            except Exception as exc:
                with LOCK:
                    if CONNECTED is not duet:continue
                    STATUS={**STATUS,'connected':False,'error':str(exc)[:200],'timestamp':time.time()}
                try:JOURNAL.observe(dict(STATUS),ACTIVE_FILE,ACTIVE_GCODE,REMOTE_FILE)
                except Exception:pass
        time.sleep(delay)

threading.Thread(target=monitor_loop,daemon=True).start()

def task_thread(label,func):
    with LOCK:
        if TASK['working']: raise RuntimeError('Ya hay una operación en progreso')
        TASK.update(working=True,message=label,result=None,error=None,when=time.time())
    def runner():
        try:
            res=func()
            with LOCK:TASK.update(working=False,result=res,error=None,when=time.time())
            log(label+' completado')
        except Exception as e:
            with LOCK:TASK.update(working=False,result=None,error=str(e),when=time.time())
            log(label+': '+str(e),'error')
    POOL.submit(runner)
    return {'started':True}

def slice_job():
    global ACTIVE_GCODE,ACTIVE_FILE,REMOTE_FILE
    with LOCK:
        data=[o.copy() for o in OBJECTS if o.get('enabled')]; cfg=CFG.copy()
    problems=validate_scene(data,cfg['plate'])
    if problems:raise ValueError('No se puede laminar: '+'; '.join(problems[:4]))
    exe=cfg['slicer_exe']; profile=cfg['slicer_profile']
    if not Path(exe).is_file(): raise ValueError('Selecciona el ejecutable del motor en Configuración')
    if cfg['slicer']=='PrusaSlicer' and not Path(profile).is_file():
        raise ValueError('Necesitas un archivo .ini de PrusaSlicer específico de tu Modix')
    temp=DATA/'slicing';temp.mkdir(exist_ok=True)
    infile=temp/'modix_placa.stl'; output=DATA/('modix_laminado_'+time.strftime('%Y%m%d_%H%M%S')+'.gcode')
    export_stl(data,infile)
    if cfg['slicer']=='PrusaSlicer':
        args=[exe,'--export-gcode','--load',profile,'--layer-height',str(cfg['layer_height']),
              '--fill-density',str(cfg['infill'])+'%', '--perimeters',str(cfg['perimeters']),
              '--output',str(output)]
        if cfg['supports']:args.append('--support-material')
        if cfg['brim']>0:args+=['--brim-width',str(cfg['brim'])]
        args.append(str(infile))
    else:
        machine=cfg['cura_machine'];extruder=cfg['cura_extruder']
        if not Path(machine).is_file():raise ValueError('CuraEngine requiere la definición .def.json de máquina')
        if not Path(extruder).is_file():raise ValueError('CuraEngine requiere la definición .def.json del extrusor')
        args=[exe,'slice','-j',machine,'-e0','-j',extruder,
              '-s','layer_height='+str(cfg['layer_height']),
              '-s','infill_sparse_density='+str(cfg['infill']),
              '-s','wall_line_count='+str(cfg['perimeters']),
              '-s','support_enable='+('true' if cfg['supports'] else 'false'),
              '-s','brim_width='+str(cfg['brim']),'-l',str(infile),'-o',str(output)]
    log('Laminado iniciado con '+cfg['slicer'])
    try:
        proc=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace',
          timeout=1800,check=False,cwd=str(Path(exe).parent))
    except subprocess.TimeoutExpired: raise RuntimeError('El laminado excedió 30 minutos; revisa el motor')
    (DATA/'ultimo_laminado.log').write_text(proc.stdout[-80000:],encoding='utf-8')
    if proc.returncode!=0 or not output.exists() or output.stat().st_size<100:
        raise RuntimeError('El motor no pudo laminar. Código '+str(proc.returncode)+'; '+' '.join(proc.stdout[-1200:].split()))
    info=read_gcode(output)
    with LOCK: ACTIVE_GCODE=info;ACTIVE_FILE=str(output);REMOTE_FILE=None
    return {'path':str(output),'file':output.name,'gcode':{k:v for k,v in info.items() if k!='segments'}}

def remote_info():
    with LOCK:
        running=REMOTE_SERVER is not None
        port=REMOTE_PORT if running else None
        code=REMOTE_SECRET if running else ''
    host='127.0.0.1'
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.connect(('10.255.255.255',1))  # no datagrams sent
            host=s.getsockname()[0]
    except OSError:
        try:host=socket.gethostbyname(socket.gethostname())
        except OSError:pass
    return {'enabled':running, 'url':f'http://{host}:{port}/?key={code}' if running else None,
            'host':host,'port':port,'camera':camera_health()}

def camera_health():
    return CAMERA.status()

def remote_gcode():
    with LOCK:
        gc=ACTIVE_GCODE
        if not gc:return None
        return {'layers':gc.get('layers',0),'z_layers':gc.get('z_layers',[]),
            'segments':gc.get('segments',[]),'bounds':gc.get('bounds'),
            'bytes':gc.get('bytes'),'layer_offsets':gc.get('layer_offsets',[]),
            'tools':gc.get('tools',[]), 'note':gc.get('note')}

class RemoteHandler(SimpleHTTPRequestHandler):
    """A read-only LAN surface with no access to main application APIs."""
    server_version='MODIXViewOnly/5'
    def log_message(self,*a): pass
    def _headers(self,code=200,content_type='application/json; charset=utf-8',size=0):
        self.send_response(code)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(size))
        self.send_header('Cache-Control','no-store, private')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
    def _send(self,payload,kind='application/json; charset=utf-8',code=200):
        self._headers(code,kind,len(payload));self.wfile.write(payload)
    def do_GET(self):
        url=urllib.parse.urlsplit(self.path);path=url.path
        auth=self.headers.get('Authorization','')
        key=auth[7:] if auth.startswith('Bearer ') else urllib.parse.parse_qs(url.query).get('key',[''])[0]
        with LOCK:correct=bool(REMOTE_SECRET) and secrets.compare_digest(key.encode('utf-8'),REMOTE_SECRET.encode('utf-8')) and REMOTE_SERVER is not None
        if not correct:
            self._send(b'Acceso denegado',kind='text/plain; charset=utf-8',code=403);return
        if path in ('/','/index.html'):
            self._send((WEB/'remote.html').read_bytes(),'text/html; charset=utf-8');return
        if path=='/api/live':
            with LOCK:
                payload={'protocol':7,'status':dict(STATUS),'camera':camera_health(),
                         'plate':list(CFG['plate']),'profile':CFG['profile_name'],
                         'tools':CFG.get('tools',{}),'has_gcode':ACTIVE_GCODE is not None,
                         'gcode_file':Path(ACTIVE_FILE).name if ACTIVE_FILE else None, 'remote_file':REMOTE_FILE,'gcode_revision':(ACTIVE_GCODE or {}).get('sha256'),'events':JOURNAL.records[-12:][::-1],'heightmap':HEIGHTMAP}
            self._send(json.dumps(payload,ensure_ascii=False,allow_nan=False).encode());return
        if path=='/api/layers':
            gc=remote_gcode()
            self._send(json.dumps({'gcode':gc},ensure_ascii=False).encode());return
        if path=='/camera.jpg':
            CAMERA.touch_viewer()
            with LOCK:
                fresh=CAMERA_JPEG is not None and time.time()-CAMERA_UPDATED<7
                frame=CAMERA_JPEG if fresh else None
            if not frame:
                self._send(b'Sin imagen de camara',kind='text/plain; charset=utf-8',code=404);return
            self._send(frame,'image/jpeg');return
        self._send(b'Ruta no disponible',kind='text/plain; charset=utf-8',code=404)
    def do_POST(self):self._send(b'Solo lectura',kind='text/plain; charset=utf-8',code=405)
    def do_PUT(self):self.do_POST()
    def do_DELETE(self):self.do_POST()
    def do_HEAD(self):self.do_POST()

def start_remote():
    global REMOTE_SERVER,REMOTE_SECRET,REMOTE_PORT
    with LOCK:
        if REMOTE_SERVER is not None:return remote_info()
        server=None
        for port in range(8778,8784):
            try:server=ThreadingHTTPServer(('0.0.0.0',port),RemoteHandler);break
            except OSError:continue
        if server is None:raise RuntimeError('No se pudo abrir el puerto remoto (8778 a 8783)')
        REMOTE_SECRET=secrets.token_urlsafe(26)
        REMOTE_PORT=port
        REMOTE_SERVER=server
        threading.Thread(target=server.serve_forever,kwargs={'poll_interval':.4},daemon=True).start()
        log('Visor LAN de solo lectura activado')
    return remote_info()

def stop_remote():
    global REMOTE_SERVER,REMOTE_SECRET,REMOTE_PORT
    with LOCK:
        server=REMOTE_SERVER;REMOTE_SERVER=None;REMOTE_SECRET='';REMOTE_PORT=None
    if server:
        server.shutdown();server.server_close()
        log('Visor LAN desactivado y enlace anterior revocado')
    return remote_info()

class Handler(SimpleHTTPRequestHandler):
    server_version='MODIXControl/5.0'
    def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(WEB),**kwargs)
    def log_message(self,*args): pass
    def _write(self,obj,status=200):
        payload=json.dumps(obj,ensure_ascii=False,allow_nan=False).encode('utf8')
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(payload)))
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(payload)
    def _send_file(self,payload,kind,filename=None):
        self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(payload)))
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
        if filename:self.send_header('Content-Disposition','attachment; filename="'+filename+'"')
        self.end_headers();self.wfile.write(payload)
    def _body(self):
        n=int(self.headers.get('Content-Length','0'))
        if n<0:raise ValueError('Longitud inválida')
        if n>MAX_UPLOAD:raise ValueError('Archivo demasiado grande (máximo 350 MB)')
        if n<=0: return b''
        return self.rfile.read(n)
    def _check_host(self):
        return self.headers.get('Host','').lower() in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
    def _authorize(self):
        if not self._check_host():raise PermissionError('Host no autorizado')
        if self.headers.get('X-Modix-Token')!=TOKEN:raise PermissionError('Token inválido: recarga la aplicación')
        origin=self.headers.get('Origin','')
        if origin and origin!=f'http://127.0.0.1:{self.server.server_port}' and origin!=f'http://localhost:{self.server.server_port}':
            raise PermissionError('Origen no autorizado')
    def do_GET(self):
        global ACTIVE_GCODE
        if not self._check_host():self._write({'error':'Host no autorizado'},403);return
        path=urllib.parse.urlsplit(self.path).path
        if path=='/api/advanced':
            with JOURNAL.lock:events=JOURNAL.records[-150:][::-1]
            self._write({'events':events,'heightmap':HEIGHTMAP,'camera':camera_health()});return
        if path=='/api/events/csv':
            self._send_file(JOURNAL.export_csv(),'text/csv; charset=utf-8','MODIX_eventos.csv');return
        if path=='/api/recovery/download':
            content=io.BytesIO()
            with zipfile.ZipFile(content,'w',zipfile.ZIP_DEFLATED) as z:
                for name in ('ultimo_estado.json','eventos.jsonl','resurrect.g'):
                    source=JOURNAL.directory/name
                    if source.exists():z.write(source,name)
                z.writestr('LEER.txt','Registro para recuperación manual con Duet. Los bytes reportados pueden corresponder a movimientos encolados. No prueban la posición física de la máquina. Verifique resurrect.g y las macros antes de reanudar. Este paquete no ejecuta comandos.')
            self._send_file(content.getvalue(),'application/zip','MODIX_recuperacion.zip');return
        if path=='/api/camera.jpg':
            with LOCK:frame=CAMERA_JPEG if camera_health()['live'] else None
            if frame:self._send_file(frame,'image/jpeg');return
            self._write({'error':'Cámara sin imagen reciente'},404);return
        if path=='/api/bootstrap':
            with LOCK:self._write({'token':TOKEN,'config':CFG,'status':STATUS,'objects':[prepare_obj(o) for o in OBJECTS],
                                  'task':TASK,'events':EVENTS[:30],'gcode':ACTIVE_GCODE,'remote_file':REMOTE_FILE,
                                  'gcode_file':Path(ACTIVE_FILE).name if ACTIVE_FILE else None})
            return
        if path=='/api/status':
            with LOCK:self._write({'status':STATUS,'events':EVENTS[:30],'task':TASK})
            return
        if path=='/api/objects':
            with LOCK:self._write({'objects':[prepare_obj(o) for o in OBJECTS], 'problems':validate_scene([o for o in OBJECTS if o['enabled']],CFG['plate'])})
            return
        if path=='/api/gcode':
            with LOCK:self._write({'file':os.path.basename(ACTIVE_FILE) if ACTIVE_FILE else None,'gcode':ACTIVE_GCODE,'remote_file':REMOTE_FILE})
            return
        if path=='/api/remote/shortcut':
            info=remote_info()
            if not info['enabled']:
                self._write({'error':'Activa primero el visor remoto'},400);return
            # Portable Windows Internet Shortcut; can be copied to the second computer.
            content=('[InternetShortcut]\r\nURL='+info['url']+'\r\n').encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type','application/internet-shortcut')
            self.send_header('Content-Disposition','attachment; filename="MODIX_VISOR_PC.url"')
            self.send_header('Content-Length',str(len(content)))
            self.send_header('Cache-Control','no-store')
            self.end_headers();self.wfile.write(content);return
        if path=='/api/remote':
            self._write(remote_info());return
        if path=='/api/camera/status':
            self._write(camera_health());return
        if path=='/api/log':
            logpath=DATA/'ultimo_laminado.log'
            self._write({'log':logpath.read_text('utf8')[-12000:] if logpath.is_file() else 'No hay registros de laminado'})
            return
        if path=='/api/project/download':
            with LOCK: objects=[o.copy() for o in OBJECTS];plate=CFG['plate'][:]
            if not objects:self._write({'error':'Añade un modelo para guardar el proyecto'},400);return
            out=DATA/'mi_proyecto.modixproj'
            manifest={'version':1,'plate':plate,'objects':[]}
            with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
                for ob in objects:
                    arc='models/'+ob['id']+Path(ob['path']).suffix.lower()
                    z.write(ob['path'],arc)
                    manifest['objects'].append({k:v for k,v in ob.items() if k not in ('path','preview')}|{'arc':arc})
                z.writestr('manifest.json',json.dumps(manifest,ensure_ascii=False))
            file=str(out);size=os.path.getsize(file)
            self.send_response(200);self.send_header('Content-Type','application/zip')
            self.send_header('Content-Disposition','attachment; filename="mi_proyecto.modixproj"')
            self.send_header('Content-Length',str(size));self.end_headers()
            with open(file,'rb') as f:shutil.copyfileobj(f,self.wfile,length=1024*256)
            return
        if path=='/api/download':
            q=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query);kind=q.get('type',['gcode'])[0]
            if kind not in ('gcode','stl'):self._write({'error':'Descarga no disponible'},400);return
            if kind=='gcode':file=ACTIVE_FILE
            elif kind=='stl':
                with LOCK:objects=[o.copy() for o in OBJECTS if o['enabled']];problems=validate_scene(objects,CFG['plate'])
                if problems:
                    self._write({'error':'; '.join(problems[:3])},400);return
                file=str(DATA/'placa_exportada.stl');export_stl(objects,file)
            else:self._write({'error':'Tipo de descarga inválido'},400);return
            if not file or not os.path.exists(file): self._write({'error':'Archivo no disponible'},404);return
            size=os.path.getsize(file)
            self.send_response(200);self.send_header('Content-Type','application/octet-stream')
            self.send_header('Content-Disposition','attachment; filename="'+safe_filename(Path(file).name)+'"')
            self.send_header('Content-Length',str(size));self.end_headers()
            with open(file,'rb') as f: shutil.copyfileobj(f,self.wfile,length=1024*256)
            return
        if path.startswith('/api/'):
            self._write({'error':'Endpoint desconocido'},404);return
        if path=='/':self.path='/index.html'
        if urllib.parse.unquote(path).startswith('/.') or Path(path).suffix not in ('','.html','.css','.js','.png','.ico','.svg'):
            self._write({'error':'Ruta no disponible'},404);return
        super().do_GET()
    def do_POST(self):
        global CONNECTED,STATUS,ACTIVE_GCODE,ACTIVE_FILE,REMOTE_FILE,CAMERA_JPEG,CAMERA_UPDATED,HEIGHTMAP
        try:
            self._authorize()
            path=urllib.parse.urlsplit(self.path).path
            body=self._body()
            raw=path in ('/api/model/upload','/api/gcode/upload','/api/project/load','/api/camera/frame')
            data={} if raw else json_data(body)
            if path=='/api/camera/start':
                self._write(CAMERA.start(data.get('index',CFG.get('camera_index',0))));return
            if path=='/api/camera/stop':
                result=CAMERA.stop()
                with LOCK:CAMERA_JPEG=None;CAMERA_UPDATED=0
                self._write(result);return
            if path=='/api/heightmap/load':
                text=data.get('text','')
                if not isinstance(text,str) or len(text)>2000000:raise ValueError('Mapa demasiado grande')
                HEIGHTMAP=parse_heightmap(text,safe_filename(data.get('name','heightmap.csv')))
                self._write({'heightmap':HEIGHTMAP});return
            if path=='/api/heightmap/fetch':
                if not CONNECTED:raise ValueError('Conecta Duet primero')
                payload=CONNECTED.download_file('0:/sys/heightmap.csv',2000000)
                HEIGHTMAP=parse_heightmap(payload.decode('utf-8-sig','replace'))
                self._write({'heightmap':HEIGHTMAP});return
            if path=='/api/recovery/capture':
                if not CONNECTED:raise ValueError('Conecta Duet primero')
                payload=CONNECTED.download_file('0:/sys/resurrect.g',2000000)
                (JOURNAL.directory/'resurrect.g').write_bytes(payload)
                log('Copia de resurrect.g guardada para revisión manual')
                self._write({'ok':True});return
            if path=='/api/camera/frame':raise ValueError('Usa la captura USB nativa de MODIX 5')
            if path=='/api/remote/start':
                self._write(start_remote());return
            if path=='/api/remote/stop':
                self._write(stop_remote());return
            if path=='/api/settings':
                self._write({'config':changed_settings(data)});return
            if path=='/api/connect':
                host=data.get('host') or CFG.get('host');client=DuetClient(host,data.get('password',''))
                result=client.connect()
                initial=client.status()
                with LOCK:
                    CONNECTED=client;STATUS=initial;CFG['host']=host;CONFIG.write_text(json.dumps(CFG,ensure_ascii=False,indent=2),'utf8')
                log('Duet conectado: '+host);self._write({'connected':True,'detail':result,'status':initial});return
            if path=='/api/disconnect':
                with LOCK:CONNECTED=None;STATUS={'connected':False,'status':'disconnected','timestamp':None}
                log('Duet desconectado');self._write({'ok':True});return
            if path=='/api/tune':
                with LOCK:client=CONNECTED;current=dict(STATUS)
                if not client or not current.get('connected'):
                    raise ValueError('Conecta Duet antes de aplicar ajustes')
                kind=data.get('kind')
                if kind not in ('speed','flow','fan','nozzle_temp'):
                    raise ValueError('Tipo de ajuste no permitido')
                if data.get('confirm') is not True:
                    raise ValueError('Confirma el cambio antes de enviarlo')
                value=data.get('value')
                if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
                    raise ValueError('Ajuste numérico inválido')
                result=client.tune(kind,value,current.get('tool'))
                log('Ajuste de operador: '+kind+' = '+str(value))
                self._write({'ok':True,'result':result});return
            if path=='/api/action':
                action=data.get('action');
                if action not in ('pause','resume','cancel','start','upload'):raise ValueError('Acción inválida')
                with LOCK:client=CONNECTED
                if not client:raise ValueError('Conecta la impresora primero')
                if action=='start':
                    name=data.get('filename','')
                    if not name or name!=data.get('confirm_filename'):raise ValueError('Debes confirmar el nombre exacto del trabajo')
                    result=client.start(name)
                elif action=='upload':
                    if not ACTIVE_FILE or not os.path.exists(ACTIVE_FILE):raise ValueError('Carga o lamina un G-code primero')
                    result=client.upload(ACTIVE_FILE)
                    with LOCK: REMOTE_FILE=result
                elif action=='cancel':
                    if data.get('confirm')!='CANCELAR':raise ValueError('Escribe CANCELAR para confirmar')
                    if (STATUS.get('status') or '').lower() not in ('paused','pausing'):
                        raise ValueError('Por seguridad pausa el trabajo antes de cancelar')
                    result=client.command('cancel')
                else:result=client.command(action)
                log('Comando enviado: '+action);self._write({'ok':True,'result':result});return
            if path=='/api/project/load':
                if not zipfile.is_zipfile(io.BytesIO(body)):raise ValueError('Proyecto MODIX inválido')
                created=[];models=[]
                try:
                    with zipfile.ZipFile(io.BytesIO(body)) as z:
                        if 'manifest.json' not in z.namelist():raise ValueError('Falta el manifiesto del proyecto')
                        manifest=json.loads(z.read('manifest.json'))
                        rawobjs=manifest.get('objects',[])
                        if not isinstance(rawobjs,list) or len(rawobjs)>100:raise ValueError('Proyecto excede el límite de objetos')
                        if sum(x.file_size for x in z.infolist())>MAX_UPLOAD*2:raise ValueError('Proyecto descomprimido demasiado grande')
                        for saved in rawobjs:
                            arc=saved.get('arc','')
                            if not arc.startswith('models/') or Path(arc).suffix.lower() not in SUPPORTED_MODELS:raise ValueError('Ruta o formato de modelo inválido')
                            target=UPLOADS/(secrets.token_hex(6)+Path(arc).suffix.lower());created.append(target)
                            with z.open(arc) as source,open(target,'wb') as dest:shutil.copyfileobj(source,dest)
                            ob=create_model(target,saved.get('name','pieza'+Path(arc).suffix))
                            for k in ('pos','rot','scale'):
                                vals=saved.get(k)
                                if not isinstance(vals,list) or len(vals)!=3 or not all(isinstance(v,(float,int)) and abs(v)<100000 for v in vals):raise ValueError('Transformación inválida en proyecto')
                                ob[k]=list(map(float,vals))
                            ob['enabled']=bool(saved.get('enabled',True));models.append(ob)
                        plate=manifest.get('plate',CFG['plate'])
                        if not isinstance(plate,list) or len(plate)!=3 or not all(isinstance(v,(int,float)) and 1<=v<=5000 for v in plate):raise ValueError('Tamaño de placa inválido')
                    with LOCK:
                        OBJECTS[:]=models;CFG['plate']=plate;CONFIG.write_text(json.dumps(CFG,ensure_ascii=False,indent=2),'utf8')
                    log('Proyecto abierto: '+str(len(models))+' modelos')
                    self._write({'objects':[prepare_obj(o) for o in models],'plate':plate});return
                except Exception:
                    for target in created:target.unlink(missing_ok=True)
                    raise
            if path=='/api/model/upload':
                filename=safe_filename(urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('filename',['modelo.stl'])[0])
                ext=Path(filename).suffix.lower()
                if ext not in SUPPORTED_MODELS:raise ValueError('Importa STL, OBJ o 3MF')
                target=UPLOADS/(secrets.token_hex(6)+'_'+filename)
                target.write_bytes(body)
                try: ob=create_model(target,filename)
                except Exception:
                    target.unlink(missing_ok=True);raise
                with LOCK: OBJECTS.append(ob)
                log('Modelo importado: '+filename)
                self._write({'object':prepare_obj(ob)});return
            if path=='/api/model/update':
                with LOCK:
                    ob=next((o for o in OBJECTS if o['id']==data.get('id')),None)
                    if not ob:raise ValueError('Modelo no encontrado')
                    for key in ('pos','rot','scale'):
                        if key in data:
                            v=data[key]
                            if not isinstance(v,list) or len(v)!=3 or not all(isinstance(x,(int,float)) and abs(x)<100000 for x in v):raise ValueError('Transformación inválida')
                            ob[key]=list(map(float,v))
                    if 'enabled' in data:ob['enabled']=bool(data['enabled'])
                    ret=prepare_obj(ob)
                self._write({'object':ret});return
            if path=='/api/model/duplicate':
                with LOCK:
                    ob=next((o for o in OBJECTS if o['id']==data.get('id')),None)
                    if not ob:raise ValueError('Modelo no encontrado')
                    clone={**ob,'id':secrets.token_hex(6),'name':safe_filename(Path(ob['name']).stem+' copia'+Path(ob['name']).suffix),
                           'pos':[ob['pos'][0]+12,ob['pos'][1]+12,ob['pos'][2]]};OBJECTS.append(clone)
                self._write({'object':prepare_obj(clone)});return
            if path=='/api/model/delete':
                with LOCK:OBJECTS[:]=[o for o in OBJECTS if o['id']!=data.get('id')]
                self._write({'ok':True});return
            if path=='/api/model/arrange':
                with LOCK:
                    gap=10.;x=gap;y=gap;row_h=0
                    for ob in OBJECTS:
                        a,b=transformed_bounds({**ob,'pos':[0,0,0]});w=b[0]-a[0];h=b[1]-a[1]
                        if x+w+gap>CFG['plate'][0]: x=gap;y+=row_h+gap;row_h=0
                        ob['pos']=[x-a[0],y-a[1],-a[2]]
                        x+=w+gap;row_h=max(row_h,h)
                self._write({'objects':[prepare_obj(o) for o in OBJECTS]});return
            if path=='/api/gcode/upload':
                filename=safe_filename(urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('filename',['trabajo.gcode'])[0])
                if Path(filename).suffix.lower() not in SUPPORTED_GCODE:raise ValueError('Archivo G-code no reconocido')
                path=UPLOADS/secrets.token_hex(6)/filename;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body)
                info=read_gcode(path)
                with LOCK:ACTIVE_GCODE=info;ACTIVE_FILE=str(path);REMOTE_FILE=None
                log('G-code cargado: '+filename)
                self._write({'file':filename,'gcode':info});return
            if path=='/api/slice':self._write(task_thread('Laminado',slice_job));return
            if path=='/api/fetchjob':
                with LOCK:client=CONNECTED
                if not client:raise ValueError('Conecta la impresora')
                def fetch():
                    global ACTIVE_FILE,ACTIVE_GCODE,REMOTE_FILE
                    tmp=DATA/('trabajo_modix_'+time.strftime('%Y%m%d_%H%M%S')+'.gcode')
                    remote=client.download_job(tmp)
                    info=read_gcode(tmp)
                    with LOCK:ACTIVE_FILE=str(tmp);ACTIVE_GCODE=info;REMOTE_FILE=str(remote)
                    return {'file':str(remote),'local':tmp.name,'gcode':{k:v for k,v in info.items() if k!='segments'}}
                self._write(task_thread('Descarga del trabajo activo',fetch));return
            self._write({'error':'Endpoint desconocido'},404)
        except (ValueError,PermissionError) as ex: self._write({'error':str(ex)},400)
        except Exception as ex:
            log(str(ex),'error');self._write({'error':str(ex),'hint':'Revisa el registro y la configuración del laminador'},500)

def serve(port=8765,open_browser=True):
    server=None
    for candidate in range(port,port+11):
        try:
            server=ThreadingHTTPServer(('127.0.0.1',candidate),Handler)
            port=candidate
            break
        except OSError as exc:
            if getattr(exc,'errno',None) not in (98,10048):raise
    if server is None:raise OSError('No hay puertos libres entre %s y %s'%(port,port+10))
    print(f'MODIX Control Center 5: http://127.0.0.1:{port}',flush=True)
    print('Datos locales: '+str(DATA),flush=True)
    if CFG.get('camera_autostart'):CAMERA.start(CFG.get('camera_index',0))
    if open_browser: threading.Timer(.7,lambda:webbrowser.open(f'http://127.0.0.1:{port}')).start()
    try:server.serve_forever(poll_interval=.4)
    except KeyboardInterrupt:pass
    finally:
        stop_remote()
        CAMERA.stop()
        server.server_close()
if __name__=='__main__':
    p=next((int(v) for v in sys.argv[1:] if v.isdigit()),8765)
    try:serve(p,'--no-browser' not in sys.argv)
    except OSError as e:
        print('Error al abrir MODIX Control Center: '+str(e));sys.exit(2)
