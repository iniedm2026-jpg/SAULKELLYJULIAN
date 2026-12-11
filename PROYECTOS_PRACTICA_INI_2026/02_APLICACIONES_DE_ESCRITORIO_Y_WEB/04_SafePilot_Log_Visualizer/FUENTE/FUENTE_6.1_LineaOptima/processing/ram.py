"""Resultados indexados por buque; registros inmutables compartidos en RAM.

La cache se puede reconstruir desde el log. MessagePack no ejecuta codigo.
Los layouts conservan las claves originales, incluidos los campos ausentes.
"""
from collections.abc import Mapping, Sequence
from collections import defaultdict
from contextlib import closing
from pathlib import Path
import bisect
import hashlib
import json
import os
import sqlite3
import tempfile
import zlib
import msgpack

from .parser import ParseResult, ParseOptions, parse_log_file
from .cache import _hash_archivo

VERSION = 3
BLOCK = 4096
KINDS = ('navigation', 'ais', 'events')
STATIC = {'Transit_ID', 'File_Name', 'MMSI', 'Vessel', 'Vessel_Name', 'IMO',
          'Call_Sign', 'Vessel_Type', 'Fuente', 'Feed', 'Category', 'Sentence',
          'Nav_Status', 'Message_Type_Desc', 'Source_IP', 'Source_Port'}


class Registro(Mapping):
    __slots__ = ('_keys', '_index', '_values')

    def __init__(self, layout, values):
        self._keys, self._index = layout
        self._values = values

    def __getitem__(self, key):
        return self._values[self._index[key]]

    def get(self, key, default=None):
        i = self._index.get(key)
        return default if i is None else self._values[i]

    def __iter__(self):
        return iter(self._keys)

    def __len__(self):
        return len(self._keys)

    def values(self):
        return self._values


class Filas(Sequence):
    """Concatenacion sin copiar filas; solo las tablas visibles hacen una pagina."""
    def __init__(self, grupos=()):
        self.grupos = [g for g in grupos if len(g)]
        self.finales = []
        total = 0
        for g in self.grupos:
            total += len(g)
            self.finales.append(total)
        self.total = total

    def __len__(self):
        return self.total

    def __iter__(self):
        for grupo in self.grupos:
            yield from grupo

    def indice_de(self,row):
        if not hasattr(self,'_objetos'):
            self._objetos={id(r):i for i,r in enumerate(self)}
        return self._objetos.get(id(row),-1)

    def __getitem__(self, item):
        if isinstance(item, slice):
            start, stop, step = item.indices(self.total)
            if step != 1:
                return [self[i] for i in range(start, stop, step)]
            out = []
            base = 0
            for grupo, end in zip(self.grupos, self.finales):
                if base >= stop:
                    break
                if end > start:
                    out.extend(grupo[max(0, start-base):min(len(grupo), stop-base)])
                base = end
            return out
        if item < 0:
            item += self.total
        if not 0 <= item < self.total:
            raise IndexError(item)
        g = bisect.bisect_right(self.finales, item)
        base = self.finales[g-1] if g else 0
        return self.grupos[g][item-base]


def folder():
    override = os.environ.get('SAFEPILOT_RAM_CACHE_DIR')
    return Path(override) if override else Path(os.environ.get('LOCALAPPDATA', tempfile.gettempdir())) / 'SafePilotLogCSV' / 'ram-v3'


def firma(path, options):
    stat = os.stat(path)
    revision = hashlib.sha256(b'SafePilot indexed rows v3')
    for name in ('parser.py', 'mqtt.py', 'nmea.py', 'buques.py'):
        revision.update(Path(__file__).with_name(name).read_bytes())
    return dict(version=VERSION, parser=revision.hexdigest(), path=os.path.normcase(os.path.realpath(path)),
                size=stat.st_size, mtime_ns=stat.st_mtime_ns, ctime_ns=stat.st_ctime_ns,
                options=vars(options))


def destino(path, options):
    signature = firma(path, options)
    key = hashlib.sha256(json.dumps(signature, sort_keys=True).encode()).hexdigest()
    return folder() / (key + '.sqlite'), signature


def leer_cabecera(path):
    with closing(sqlite3.connect(f'file:{Path(path).as_posix()}?mode=ro', uri=True)) as con:
        return msgpack.unpackb(con.execute('SELECT payload FROM header').fetchone()[0], raw=False, strict_map_key=False)


def guardar(dest, result, signature, checksum, progress=None):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='index-', suffix='.tmp', dir=dest.parent)
    os.close(fd)
    layouts, layout_ids = [], {}
    lengths, counts, positions = {}, {}, defaultdict(int)
    categories = set()
    low = high = None
    done = 0
    total = sum(len(getattr(result, k)) for k in KINDS)
    try:
        with closing(sqlite3.connect(temp)) as con:
            con.execute('PRAGMA journal_mode=OFF')
            con.execute('CREATE TABLE header(payload BLOB)')
            con.execute('CREATE TABLE blocks(kind TEXT,mmsi TEXT,ordinal INTEGER,n INTEGER,payload BLOB,PRIMARY KEY(kind,mmsi,ordinal)) WITHOUT ROWID')
            con.execute('CREATE TABLE raw_blocks(kind TEXT,ordinal INTEGER,payload BLOB,PRIMARY KEY(kind,ordinal)) WITHOUT ROWID')
            con.execute('CREATE TABLE event_ranges(mmsi TEXT,ordinal INTEGER,start TEXT,end TEXT,PRIMARY KEY(mmsi,ordinal)) WITHOUT ROWID')
            for kind in KINDS:
                rows = getattr(result, kind)
                lengths[kind] = len(rows)
                buckets = defaultdict(list)
                ordinal = defaultdict(int)
                kindcounts = defaultdict(int)
                raw = []
                raw_ordinal = 0

                def flush(key):
                    packed = zlib.compress(msgpack.packb(buckets[key], use_bin_type=True), 1)
                    con.execute('INSERT INTO blocks VALUES (?,?,?,?,?)',
                                (kind, key, ordinal[key], len(buckets[key]), packed))
                    if kind == 'events':
                        stamps = [values[layouts[lid].index('Timestamp_Local')] for lid,values in buckets[key] if 'Timestamp_Local' in layouts[lid]]
                        stamps = [s for s in stamps if isinstance(s,str) and s]
                        con.execute('INSERT INTO event_ranges VALUES (?,?,?,?)',
                                    (key,ordinal[key],min(stamps) if stamps else '',max(stamps) if stamps else ''))
                    ordinal[key] += 1
                    buckets[key].clear()

                for row in rows:
                    mmsi = row.get('MMSI')
                    key = '' if mmsi in (None,'') else str(mmsi)
                    columns = tuple(row)
                    layout_id = layout_ids.get(columns)
                    if layout_id is None:
                        layout_id = len(layouts)
                        layouts.append(columns)
                        layout_ids[columns] = layout_id
                    buckets[key].append((layout_id, tuple(row.values())))
                    raw.append((layout_id, tuple(row.values())))
                    if len(raw)>=BLOCK:
                        con.execute('INSERT INTO raw_blocks VALUES (?,?,?)',(kind,raw_ordinal,zlib.compress(msgpack.packb(raw,use_bin_type=True),1)))
                        raw_ordinal += 1
                        raw.clear()
                    kindcounts[key] += 1
                    stamp = row.get('Timestamp_Local')
                    if kind != 'events':
                        if isinstance(stamp, str) and stamp:
                            low = stamp if low is None else min(low, stamp)
                            high = stamp if high is None else max(high, stamp)
                        lat, lon = row.get('Latitude'), row.get('Longitude')
                        if lat not in (None, '') and lon not in (None, '') and stamp:
                            positions[key] += 1
                    elif row.get('Category'):
                        categories.add(row['Category'])
                    done += 1
                    if len(buckets[key]) >= BLOCK:
                        flush(key)
                    if done % 20000 == 0 and progress:
                        progress(done, max(1,total), 'Preparando indice por buque...')
                for key in buckets:
                    if buckets[key]:
                        flush(key)
                if raw:
                    con.execute('INSERT INTO raw_blocks VALUES (?,?,?)',(kind,raw_ordinal,zlib.compress(msgpack.packb(raw,use_bin_type=True),1)))
                counts[kind] = dict(kindcounts)
            header = dict(signature=signature, checksum=checksum, layouts=layouts,
                          lengths=lengths, row_counts=counts, position_counts=dict(positions),
                          categories=sorted(categories), range=(low, high), transit_id=result.transit_id)
            header.update({k: getattr(result,k) for k in ('metadata','vessels','warnings','counts')})
            con.execute('INSERT INTO header VALUES (?)', (msgpack.packb(header, use_bin_type=True),))
            con.commit()
        os.replace(temp, dest)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def indexar(path, options, progress=None):
    dest, signature = destino(path, options)
    if dest.exists():
        try:
            header = leer_cabecera(dest)
            checksum = _hash_archivo(path, progress)
            if header['signature'] == signature and header['checksum'] == checksum and firma(path, options) == signature:
                asegurar_rango_eventos(dest,header,progress)
                return str(dest), True
        except (OSError, sqlite3.Error, ValueError, KeyError, msgpack.UnpackException):
            pass
    result = parse_log_file(path, options, progress, compact=True)
    checksum = _hash_archivo(path, progress)
    if firma(path, options) != signature:
        raise OSError('El archivo cambio durante la lectura; vuelve a procesarlo.')
    guardar(dest, result, signature, checksum, progress)
    return str(dest), False


def asegurar_rango_eventos(db,header=None,progress=None):
    # Migracion estructural de la primera cache v3; las filas permanecen iguales.
    with closing(sqlite3.connect(str(db))) as con:
        if con.execute("SELECT 1 FROM sqlite_master WHERE name='event_ranges'").fetchone():
            return
        header=header or leer_cabecera(db)
        con.execute('CREATE TABLE event_ranges(mmsi TEXT,ordinal INTEGER,start TEXT,end TEXT,PRIMARY KEY(mmsi,ordinal)) WITHOUT ROWID')
        layouts=header['layouts']
        for i,(key,ordinal,payload) in enumerate(con.execute("SELECT mmsi,ordinal,payload FROM blocks WHERE kind='events'")):
            stamps=[]
            for lid,values in msgpack.unpackb(zlib.decompress(payload),raw=False):
                if 'Timestamp_Local' in layouts[lid]:
                    s=values[layouts[lid].index('Timestamp_Local')]
                    if isinstance(s,str) and s:
                        stamps.append(s)
            con.execute('INSERT INTO event_ranges VALUES (?,?,?,?)',(key,ordinal,min(stamps) if stamps else '',max(stamps) if stamps else ''))
            if progress:
                progress(i,i+1,'Preparando indice de bitacora...')
        con.commit()


class FilasDisco(Sequence):
    """Coleccion completa para exportar; no decodifica otras naves para len()."""
    def __init__(self, result, kind):
        self.result, self.kind = result, kind

    def __len__(self):
        return self.result.header['lengths'][self.kind]

    def __iter__(self):
        # Un bloque a la vez; exportar no debe duplicar todo el conjunto en RAM.
        yield from self.result.iterar(self.kind)

    def __getitem__(self, item):
        from itertools import islice
        if isinstance(item, slice):
            a,b,s = item.indices(len(self))
            return list(islice(iter(self),a,b,s))
        if item < 0:
            item += len(self)
        if not 0 <= item < len(self):
            raise IndexError(item)
        return next(islice(iter(self),item,item+1))


class ResultadoIndexado(ParseResult):
    def __init__(self, db, original, cache_hit=False):
        self.db = str(db)
        self.header = leer_cabecera(db)
        super().__init__(original, self.header['transit_id'])
        self.cache_hit = cache_hit
        self.layouts = [(tuple(keys), {k:i for i,k in enumerate(keys)}) for keys in self.header['layouts']]
        self.ram = {}
        self.pool = {}
        for name in ('metadata','vessels','warnings','counts'):
            setattr(self,name,self.header[name])
        for kind in KINDS:
            setattr(self,kind,FilasDisco(self,kind))

    def _decode(self, data):
        rows = []
        for layout_id, values in msgpack.unpackb(zlib.decompress(data), raw=False):
            layout = self.layouts[layout_id]
            for key in STATIC.intersection(layout[1]):
                i = layout[1][key]
                v = values[i]
                if isinstance(v,str):
                    values[i] = self.pool.setdefault(v,v)
            rows.append(Registro(layout,tuple(values)))
        return rows

    def por_buque(self, kind, key, cancel=None):
        token = (kind,key)
        if token not in self.ram:
            rows = []
            with closing(sqlite3.connect(f'file:{Path(self.db).as_posix()}?mode=ro',uri=True)) as con:
                for (data,) in con.execute('SELECT payload FROM blocks WHERE kind=? AND mmsi=? ORDER BY ordinal',(kind,key)):
                    if cancel:
                        cancel()
                    rows.extend(self._decode(data))
            self.ram[token] = rows
        return self.ram[token]

    def iterar(self, kind):
        with closing(sqlite3.connect(f'file:{Path(self.db).as_posix()}?mode=ro',uri=True)) as con:
            for (data,) in con.execute('SELECT payload FROM raw_blocks WHERE kind=? ORDER BY ordinal',(kind,)):
                yield from self._decode(data)

    def rango_buque(self,kind,key,start,stop):
        out=[]
        if stop<=start:
            return out
        with closing(sqlite3.connect(f'file:{Path(self.db).as_posix()}?mode=ro',uri=True)) as con:
            query='SELECT ordinal,payload FROM blocks WHERE kind=? AND mmsi=? AND ordinal BETWEEN ? AND ? ORDER BY ordinal'
            for ordinal,payload in con.execute(query,(kind,key,start//BLOCK,(stop-1)//BLOCK)):
                rows=self._decode(payload)
                offset=ordinal*BLOCK
                out.extend(rows[max(0,start-offset):min(len(rows),stop-offset)])
        return out

    def eventos_cerca(self,key,low,high):
        from mapview.pistas import a_momento
        lo=low.isoformat(sep=' ',timespec='milliseconds')
        hi=high.isoformat(sep=' ',timespec='milliseconds')
        out=[]
        # Solo decodifica los bloques que se cruzan con la ventana del clic.
        with closing(sqlite3.connect(f'file:{Path(self.db).as_posix()}?mode=ro',uri=True)) as con:
            query="SELECT b.payload FROM blocks b JOIN event_ranges e ON e.mmsi=b.mmsi AND e.ordinal=b.ordinal WHERE b.kind='events' AND b.mmsi=? AND e.start<=? AND e.end>=? ORDER BY b.ordinal"
            for (payload,) in con.execute(query,(key,hi,lo)):
                for row in self._decode(payload):
                    t=a_momento(row.get('Timestamp_Local'))
                    if t is not None and low<=t<=high:
                        out.append(row)
        return out
