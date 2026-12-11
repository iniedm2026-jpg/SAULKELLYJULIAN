"""Entrada privada del proceso de analisis, independiente de Qt."""
import gc
import json
import os
from pathlib import Path
import time
import traceback
import subprocess,sys,ctypes,tempfile
from .parser import ParseOptions
from .ram import indexar


def paralelismo(paths):
    if len(paths)<2 or (os.cpu_count() or 1)<4:
        return 1
    try:
        class Mem(ctypes.Structure):
            _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(name,ctypes.c_ulonglong) for name in ('total','available','pagefile','available_pagefile','virtual','available_virtual','extra')]
        mem=Mem()
        mem.length=ctypes.sizeof(mem)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
        estimates=[]
        for path in paths:
            try:
                size=os.path.getsize(path)
            except OSError:
                size=0
            estimates.append(max(256*1024**2,size*5))
        largest=sorted(estimates,reverse=True)[:2]
        reserve=min(3*1024**3,int(mem.available*.35))
        return 2 if sum(largest)<max(0,mem.available-reserve) else 1
    except (OSError,AttributeError):
        return 1


def ejecutar_lote(request,job,publish,state,workers):
    active={}
    completed={}
    pending=list(enumerate(request['paths']))
    partial=[0]*len(pending)
    warnings=[]
    cancel_start=None
    try:
        while pending or active:
            cancelled=(job/'cancel').exists()
            while pending and len(active)<workers and not cancelled:
                i,path=pending.pop(0)
                child=Path(tempfile.mkdtemp(prefix='file-%d-'%i,dir=job))
                req=child/'request.json'
                req.write_text(json.dumps(dict(paths=[path],options=request['options'])),encoding='utf-8')
                command=[sys.executable]
                if not getattr(sys,'frozen',False):
                    command.append(str(Path(__file__).resolve().parents[1]/'main.py'))
                command+=['--indexar',str(req)]
                errors=(child/'stderr.txt').open('w',encoding='utf-8')
                proc=subprocess.Popen(command,stdout=subprocess.DEVNULL,stderr=errors,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
                active[i]=(proc,child,errors)
            if cancelled:
                pending.clear()
                cancel_start=cancel_start or time.monotonic()
            for i,(proc,child,errors) in list(active.items()):
                if cancelled:
                    (child/'cancel').touch(exist_ok=True)
                    if time.monotonic()-cancel_start>1.5 and proc.poll() is None:
                        proc.terminate()
                try:
                    current=json.loads((child/'state.json').read_text(encoding='utf-8'))
                    partial[i]=max(partial[i],current.get('percentage',0))
                except (OSError,ValueError):
                    current={}
                if proc.poll() is not None:
                    proc.wait()
                    errors.close()
                    for attempt in range(10):
                        try:
                            current=json.loads((child/'state.json').read_text(encoding='utf-8'))
                        except (OSError,ValueError):
                            current={}
                        if current.get('done'):
                            break
                        time.sleep(.02)
                    if not cancelled:
                        if current.get('results') and not current.get('error'):
                            completed[i]=current['results'][0]
                        else:
                            detail=current.get('error') or (child/'stderr.txt').read_text(encoding='utf-8') or ('proceso sin resultado, codigo %s'%proc.returncode)
                            warnings.append('No se pudo procesar %s: %s' % (request['paths'][i],detail))
                    partial[i]=100
                    del active[i]
                else:
                    state.update(file=request['paths'][i],file_index=i+1,file_total=len(partial))
            state.update(percentage=min(99,int(sum(partial)/len(partial))),
                         text='Analizando %d archivos en procesos separados...' % len(active))
            publish()
            time.sleep(.08)
        if cancelled:
            state.update(done=True,cancelled=True)
        elif completed:
            state.update(done=True,percentage=100,results=[completed[i] for i in sorted(completed)],warnings=warnings,text='Indices listos')
        else:
            state.update(done=True,error='\n'.join(warnings) or 'No se pudo procesar ningun archivo')
        publish(True)
        return 1 if state.get('error') else 0
    finally:
        for proc,child,errors in active.values():
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=5)
            errors.close()


def ejecutar(request_path):
    job = Path(request_path).parent
    request = json.loads(Path(request_path).read_text(encoding='utf-8'))
    state = dict(done=False, percentage=0, text='Preparando indice...', results=[])
    last = 0

    def publish(force=False):
        nonlocal last
        now = time.monotonic()
        if force or now-last>=.2:
            temp = job/'state.tmp'
            temp.write_text(json.dumps(state,ensure_ascii=False),encoding='utf-8')
            # Windows puede negar el reemplazo durante la lectura breve del
            # monitor. Reintentar sin convertir un log sano en un fallo.
            for attempt in range(20):
                try:
                    os.replace(temp,job/'state.json')
                    break
                except PermissionError:
                    if attempt==19:
                        raise
                    time.sleep(.01)
            last = now

    try:
        workers=paralelismo(request['paths'])
        state['workers']=workers
        if workers>1:
            return ejecutar_lote(request,job,publish,state,workers)
        total = len(request['paths'])
        for i,path in enumerate(request['paths']):
            state.update(file=path,file_index=i+1,file_total=total)
            publish(True)
            def progress(n, size, text):
                if (job/'cancel').exists():
                    raise InterruptedError('Cancelado')
                state.update(percentage=min(99,int(100*(i+(n/size if size else 1))/max(1,total))),text=text)
                publish()
            try:
                dest, hit = indexar(path,ParseOptions(**request['options']),progress)
            except InterruptedError:
                raise
            except Exception:
                state.setdefault('warnings',[]).append('No se pudo procesar %s: %s' % (path,traceback.format_exc()))
                continue
            state['results'].append(dict(db=dest,path=path,cache_hit=hit))
            gc.collect()
        if not state['results']:
            raise RuntimeError('\n'.join(state.get('warnings',[])) or 'No se pudo procesar ningun archivo')
        state.update(done=True,percentage=100,text='Indice listo')
        publish(True)
        return 0
    except InterruptedError:
        state.update(done=True,cancelled=True)
        publish(True)
        return 0
    except Exception:
        state.update(done=True,error=traceback.format_exc())
        publish(True)
        return 1
