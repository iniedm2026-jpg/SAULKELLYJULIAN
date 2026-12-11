"""Indices de sesion y trayectorias reutilizables. Ningun widget accede al disco."""
from collections import defaultdict, OrderedDict
from datetime import timedelta
import bisect
from mapview import pistas, suavizado
from .ram import Filas, ResultadoIndexado, KINDS
from .preparacion import combinar_buques
from . import buques
from . import cache_visual


class EscenaRAM(pistas.Escena):
    def __init__(self, tracks, events, event_indices,consulta=None):
        # Se reutilizan indices de tiempo de cada buque, no se vuelven a ordenar.
        self.pistas, self.eventos = tracks, events
        self.indices = event_indices
        self.consulta = consulta
        self._horas = ()
        moments = [t for p in tracks if p.momentos for t in (p.momentos[0],p.momentos[-1])]
        self.t_min = min(moments) if moments else None
        self.t_max = max(moments) if moments else None

    def eventos_en(self, momento, mmsi=None, antes=.5, despues=1.0):
        if momento is None:
            return []
        low, high = momento-timedelta(seconds=antes), momento+timedelta(seconds=despues)
        if self.consulta is not None:
            return self.consulta(low,high,mmsi)
        out = []
        for key,times,rows in self.indices:
            if mmsi is None or str(mmsi)==key:
                a,b = bisect.bisect_left(times,low), bisect.bisect_right(times,high)
                out.extend(rows[a:b])
        out.sort(key=lambda r:r.get('Timestamp_Local') or '')
        return out


class SesionRAM:
    def __init__(self, resultados):
        self.resultados = resultados
        self.visual_prefix = cache_visual.prefijo(resultados)
        self.visual_saved = set()
        self.vessels = combinar_buques(resultados)
        self.fichas_archivo = {(r.file_name,str(k)):v for r in resultados for k,v in r.vessels.items()}
        self.ordenadas = buques.ordenar(list(self.vessels.values()))
        self.tracks, self.event_indices = {}, {}
        self.source_rows = {}
        self.scene_cache = OrderedDict()
        self.position_counts = defaultdict(int)
        self.categories = set()
        self.range = (None,None)
        self.keys = set()
        lows, highs = [],[]
        self.memory_groups = {}
        for result in resultados:
            if isinstance(result,ResultadoIndexado):
                h = result.header
                for key,n in h['position_counts'].items():
                    self.position_counts[key] += n
                self.categories.update(h['categories'])
                low, high = h['range']
                if low:
                    lows.append(pistas.a_momento(low))
                    highs.append(pistas.a_momento(high))
                for kind in KINDS:
                    self.keys.update(h['row_counts'][kind])
            else:
                for kind in KINDS:
                    groups = defaultdict(list)
                    for row in getattr(result,kind):
                        key = str(row.get('MMSI') or '')
                        groups[key].append(row)
                        self.keys.add(key)
                        if kind != 'events' and row.get('Latitude') not in (None,'') and row.get('Longitude') not in (None,''):
                            self.position_counts[key] += 1
                        if kind == 'events' and row.get('Category'):
                            self.categories.add(row['Category'])
                    self.memory_groups[id(result),kind] = groups
                for kind in ('navigation','ais'):
                    times = [r.get('Timestamp_Local') for r in getattr(result,kind) if r.get('Timestamp_Local')]
                    if times:
                        lows.append(pistas.a_momento(min(times)))
                        highs.append(pistas.a_momento(max(times)))
        self.keys.update(str(k) for k in self.vessels)
        lows, highs = [t for t in lows if t], [t for t in highs if t]
        if lows:
            self.range = min(lows),max(highs)
        self.top3 = set(sorted((k for k in self.position_counts if k),key=lambda k:(-self.position_counts[k],k))[:3])

    def filas(self, kind, keys, cancel=None):
        groups = []
        for result in self.resultados:
            for key in sorted(keys):
                if isinstance(result,ResultadoIndexado):
                    groups.append(result.por_buque(kind,key,cancel))
                else:
                    groups.append(self.memory_groups[id(result),kind].get(key,()))
        return Filas(groups)

    def eventos_cerca(self,keys,low,high,mmsi):
        keys = keys if mmsi is None else keys.intersection({str(mmsi)})
        rows=[]
        for result in self.resultados:
            for key in keys:
                if isinstance(result,ResultadoIndexado):
                    rows.extend(result.eventos_cerca(key,low,high))
                else:
                    for row in self.memory_groups[id(result),'events'].get(key,()):
                        t=pistas.a_momento(row.get('Timestamp_Local'))
                        if t is not None and low<=t<=high:
                            rows.append(row)
        rows.sort(key=lambda r:r.get('Timestamp_Local') or '')
        return rows

    def _event_index(self,key,rows):
        if key not in self.event_indices:
            pairs = [(pistas.a_momento(r.get('Timestamp_Local')),r) for r in rows]
            pairs = [(t,r) for t,r in pairs if t is not None]
            pairs.sort(key=lambda p:p[0])
            self.event_indices[key] = ([t for t,r in pairs],[r for t,r in pairs])
        times, ordered = self.event_indices[key]
        return key,times,ordered

    def seleccionar(self, criterios, fuentes, cancel=None, ajuste=None):
        keys,low,high,timefield,lat,lon,text,category = criterios
        keys = self.keys if keys is None else set(keys)
        from . import memoria
        if memoria.presion():
            # Solo referencias inactivas; la escena que aún dibuja la GUI
            # mantiene sus propias referencias hasta el intercambio atómico.
            self.scene_cache.clear()
            self.tracks = {k:v for k,v in self.tracks.items() if k in keys}
            self.source_rows = {k:v for k,v in self.source_rows.items() if k[1] in keys}
            self.event_indices = {k:v for k,v in self.event_indices.items() if k in keys}
            for result in self.resultados:
                if isinstance(result,ResultadoIndexado):
                    result.ram = {k:v for k,v in result.ram.items() if k[1] in keys}
        simple = low is None and high is None and all(x is None for x in lat+lon) and not text and category in (None,'(todas)','')
        token = (frozenset(keys),frozenset(fuentes))
        if simple and token in self.scene_cache:
            data = self.scene_cache.pop(token)
            self.scene_cache[token] = data
            self._preparar_dibujo(data['scene'],ajuste,cancel)
            return data

        def accepts(row,event=False):
            if not event:
                origin = row.get('Fuente')
                if not (bool(fuentes) if origin is None else origin in fuentes):
                    return False
            if low is not None or high is not None:
                t = pistas.a_momento(row.get(timefield))
                if t is None or (low is not None and t<low) or (high is not None and t>high):
                    return False
            for field,bounds in (('Latitude',lat),('Longitude',lon)):
                if any(x is not None for x in bounds):
                    value = pistas.numero(row.get(field))
                    if value is None or (bounds[0] is not None and value<bounds[0]) or (bounds[1] is not None and value>bounds[1]):
                        return False
            if event and category not in (None,'(todas)','') and row.get('Category')!=category:
                return False
            return not text or any(v is not None and text in str(v).lower() for v in row.values())

        navgroups,aisgroups,eventgroups,tracks,indices = [],[],[],[],[]
        for key in sorted(keys):
            if cancel:
                cancel()
            nav = self.filas('navigation',{key},cancel)
            ais = self.filas('ais',{key},cancel)
            events = EventosDiferidos(self,{key}) if simple else self.filas('events',{key},cancel)
            if simple:
                if key not in self.tracks:
                    self.tracks[key] = cache_visual.leer(self.visual_prefix,key,nav,ais,self.vessels)
                    if self.tracks[key] is None:
                        visibles=lambda rows:[r for r in rows if r.get('Fuente') is None or r.get('Fuente') in ('PPU','AIS')]
                        self.tracks[key] = pistas.construir(visibles(nav),visibles(ais),self.vessels)
                    else:
                        self.visual_saved.add(key)
                tracks.extend(p for p in self.tracks[key] if (bool(fuentes) if not p.fuente else p.fuente in fuentes))
                # Separar por fuente una vez, incluyendo las filas sin posicion.
                for original,target in ((nav,navgroups),(ais,aisgroups)):
                    kind = 'navigation' if original is nav else 'ais'
                    source_token = (kind,key)
                    if source_token not in self.source_rows:
                        grouped = defaultdict(list)
                        for row in original:
                            grouped[row.get('Fuente')].append(row)
                        self.source_rows[source_token] = grouped
                    target.extend(group for source,group in self.source_rows[source_token].items()
                                  if source is None and bool(fuentes))
                    target.extend(group for source,group in self.source_rows[source_token].items()
                                  if source is not None and source in fuentes)
                eventgroups.append(events)
            else:
                nav2,ais2,events2 = [],[],[]
                for rows,dest,event in ((nav,nav2,False),(ais,ais2,False),(events,events2,True)):
                    for i,row in enumerate(rows):
                        if i%4096==0 and cancel:
                            cancel()
                        if accepts(row,event):
                            dest.append(row)
                navgroups.append(nav2)
                aisgroups.append(ais2)
                eventgroups.append(events2)
                tracks.extend(pistas.construir(nav2,ais2,self.vessels))
                pairs = [(pistas.a_momento(r.get('Timestamp_Local')),r) for r in events2]
                pairs = sorted(((t,r) for t,r in pairs if t),key=lambda p:p[0])
                indices.append((key,[t for t,r in pairs],[r for t,r in pairs]))
        tracks.sort(key=lambda p:(0 if p.origen==pistas.ORIGEN_PROPIO else 1,-len(p)))
        events = Filas(eventgroups)
        consulta = (lambda lo,hi,mmsi:self.eventos_cerca(set(keys),lo,hi,mmsi)) if simple else None
        scene = EscenaRAM(tracks,events,indices,consulta)
        data = dict(nav=Filas(navgroups),ais=Filas(aisgroups),events=events,
                    vessels=[f for f in self.ordenadas if str(f.get('MMSI')) in keys],scene=scene)
        self._preparar_dibujo(scene,ajuste,cancel)
        if simple and ajuste is not None:
            for key in keys:
                if key not in self.visual_saved and self.tracks.get(key):
                    if cancel:
                        cancel()
                    cache_visual.guardar(self.visual_prefix,key,self.tracks[key],
                                         self.filas('navigation',{key},cancel),self.filas('ais',{key},cancel))
                    self.visual_saved.add(key)
        if simple:
            self.scene_cache[token] = data
            while len(self.scene_cache)>12:
                self.scene_cache.popitem(last=False)
        return data

    def _preparar_dibujo(self,scene,ajuste,cancel):
        if ajuste is None:
            return
        from mapview import geometria
        for track in scene.pistas:
            if cancel:
                cancel()
            own = self.fichas_archivo.get((track.archivo,track.clave))
            track.ficha = dict(self.vessels.get(track.clave,{}),**(own or {}))
            # Se pasa la ficha: la capa de realismo necesita la manga para
            # saber cuanto hueco deja la camara. Sin ella, lo que precalcula
            # este hilo no coincidiria con lo que pide el dibujo y la cache no
            # serviria de nada: el trabajo se repetiria en la interfaz.
            view = suavizado.vista(track,ajuste,track.ficha)
            suavizado.rumbos(track,self.vessels.get(track.clave,{}),ajuste,True)
            geometria.caja_de(view,track,ajuste.clave())


def preparar_ram(resultados,cancelado=None):
    session = SesionRAM(resultados)
    criterios = (session.top3,None,None,'Timestamp_Local',(None,None),(None,None),'','(todas)')
    initial = session.seleccionar(criterios,{'PPU','AIS'},cancelado,suavizado.Ajuste())
    return dict(session=session, initial=initial, nav=Filas([r.navigation for r in resultados]),
                ais=Filas([r.ais for r in resultados]),events=Filas([r.events for r in resultados]),
                vessels=session.vessels,categories=sorted(session.categories),range=session.range)


class EventosDiferidos:
    def __init__(self,session,keys):
        self.session,self.keys=session,keys
        self.total=sum(sum(r.header['row_counts']['events'].get(k,0) for k in keys)
                       if isinstance(r,ResultadoIndexado) else sum(len(session.memory_groups[id(r),'events'].get(k,())) for k in keys)
                       for r in session.resultados)

    def __len__(self):
        return self.total

    def __iter__(self):
        # Tablas/exportacion son quienes solicitan la bitacora completa.
        yield from self.session.filas('events',self.keys)

    def __getitem__(self,item):
        from itertools import islice
        if isinstance(item,slice):
            a,b,s=item.indices(self.total)
            if s==1:
                out=[]
                offset=0
                for result in self.session.resultados:
                    for key in sorted(self.keys):
                        if isinstance(result,ResultadoIndexado):
                            size=result.header['row_counts']['events'].get(key,0)
                            if offset<b and offset+size>a:
                                out.extend(result.rango_buque('events',key,max(0,a-offset),min(size,b-offset)))
                        else:
                            rows=self.session.memory_groups[id(result),'events'].get(key,())
                            size=len(rows)
                            if offset<b and offset+size>a:
                                out.extend(rows[max(0,a-offset):min(size,b-offset)])
                        offset+=size
                        if offset>=b:
                            return out
                return out
            return list(islice(iter(self),a,b,s))
        if item<0:
            item+=self.total
        if not 0<=item<self.total:
            raise IndexError(item)
        return next(islice(iter(self),item,item+1))
