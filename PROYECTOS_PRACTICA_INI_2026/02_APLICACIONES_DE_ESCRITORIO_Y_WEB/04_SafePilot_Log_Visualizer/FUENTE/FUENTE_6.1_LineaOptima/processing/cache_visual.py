"""Geometria de lectura segura, reconstruible; referencias a filas originales."""
from pathlib import Path
from datetime import datetime
import hashlib,json,os,tempfile,zlib
import msgpack
from .ram import folder
from . import buques
from mapview.pistas import Pista
from mapview.suavizado import PistaSuave

VERSION=6


def prefijo(resultados):
    if not all(hasattr(r,'header') for r in resultados):
        return None
    value=[VERSION,[(r.header['signature'],r.header['checksum']) for r in resultados]]
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def ruta(prefix,key):
    safe=hashlib.sha256(str(key).encode()).hexdigest()
    return folder()/'visual-v3'/prefix/(safe+'.msgpack')


def tuples(value):
    return tuple(tuples(v) for v in value) if isinstance(value,list) else value


def leer(prefix,key,nav,ais,vessels):
    if prefix is None:
        return None
    try:
        path=ruta(prefix,key)
        if not path.is_file():
            return None
        saved=msgpack.unpackb(zlib.decompress(path.read_bytes()),raw=False)
        if saved['version']!=VERSION:
            return None
        result=[]
        for data in saved['tracks']:
            ficha=vessels.get(key,{'MMSI':key})
            color,trazo,_=buques.estilo(ficha.get('Color_Index'))
            if data['fuente']=='AIS':
                trazo=(7,5)
            elif data['feed'] and data['feed']!='NMEA':
                trazo=(2,3)
            p=Pista(ficha,data['origen'],color,trazo,ficha.get('Color_Index'))
            p.fuente,p.feed=data['fuente'],data['feed']
            p.archivo = data['archivo']
            if p.fuente or p.feed:
                p.etiqueta+=' · '+' '.join(x for x in (p.fuente,p.feed) if x)
            p.mx,p.my=data['mx'],data['my']
            p.momentos=[datetime.fromisoformat(t) for t in data['times']]
            p.origenes=data['origins']
            p.filas=[(nav if kind==0 else ais)[i] for kind,i in data['rows']]
            if not (len(p.mx)==len(p.my)==len(p.momentos)==len(p.origenes)==len(p.filas)):
                return None
            if data['suave'] is not None:
                d=data['suave']
                smooth=PistaSuave(d['mx'],d['my'],p.momentos,p.origenes,d['window'])
                smooth.desvio_max_m,smooth.desvio_medio_m=d['max'],d['mean']
                p._suave=tuples(d['key']),smooth
            p._rumbos=(tuples(data['rumbo_key']),data['rumbo_values']) if data['rumbo_values'] is not None else None
            result.append(p)
        return result
    except (OSError,ValueError,TypeError,KeyError,IndexError,zlib.error,msgpack.UnpackException):
        return None


def guardar(prefix,key,tracks,nav,ais):
    if prefix is None:
        return
    try:
        references={id(r):(kind,i) for kind,rows in enumerate((nav,ais)) for i,r in enumerate(rows)}
        data=[]
        for p in tracks:
            smooth=None
            if p._suave is not None and p._suave[1] is not None:
                k,s=p._suave
                smooth=dict(key=k,mx=s.mx,my=s.my,window=s.ventana_s,max=s.desvio_max_m,mean=s.desvio_medio_m)
            data.append(dict(mx=p.mx,my=p.my,times=[t.isoformat() for t in p.momentos],origins=p.origenes,
                             rows=[references[id(r)] for r in p.filas],fuente=p.fuente,feed=p.feed,origen=p.origen,
                             archivo=p.archivo,
                             suave=smooth,rumbo_key=p._rumbos[0] if p._rumbos else None,rumbo_values=p._rumbos[1] if p._rumbos else None))
        payload=zlib.compress(msgpack.packb(dict(version=VERSION,tracks=data),use_bin_type=True),1)
        path=ruta(prefix,key)
        path.parent.mkdir(parents=True,exist_ok=True)
        fd,temp=tempfile.mkstemp(dir=path.parent,prefix='visual-',suffix='.tmp')
        try:
            with os.fdopen(fd,'wb') as f:
                f.write(payload)
            os.replace(temp,path)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
    except OSError:
        pass
