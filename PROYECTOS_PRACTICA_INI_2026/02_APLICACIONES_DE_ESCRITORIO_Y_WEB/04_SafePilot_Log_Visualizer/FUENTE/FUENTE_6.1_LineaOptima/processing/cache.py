"""Cache local de resultados, atomica y sin ejecutar codigo al leerla.

SQLite guarda bloques MessagePack comprimidos. No cambia las filas ni las
columnas del parser. Evita repetir la decodificacion al abrir el mismo log.
La primera carga y la memoria del resultado siguen dependiendo del archivo.
"""
import hashlib
from contextlib import closing
import json
import logging
import os
from pathlib import Path
import sqlite3
import tempfile
import time
import zlib

try:
    import msgpack
except ImportError:
    msgpack = None

from .parser import ParseResult, parse_log_file

VERSION = 1
BLOCK_ROWS = 4096
MAX_CACHE_BYTES = 2 * 1024 ** 3
_STATIC_FIELDS = frozenset(("Transit_ID", "File_Name", "MMSI", "Vessel",
    "Vessel_Name", "IMO", "Call_Sign", "Vessel_Type", "Fuente", "Feed",
    "Nav_Status", "Message_Type_Desc", "Channel", "Source_IP", "Source_Port",
    "Category", "Sentence"))
_LOG = logging.getLogger("SafePilot.cache")


def carpeta_cache():
    if os.environ.get('SAFEPILOT_CACHE_DIR'):
        return Path(os.environ['SAFEPILOT_CACHE_DIR'])
    base = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
    return Path(base) / "SafePilotLogCSV" / "resultados-v1"


def _revision():
    h = hashlib.sha256()
    h.update(str(VERSION).encode())
    for name in ("parser.py", "mqtt.py", "nmea.py", "buques.py", "cache.py"):
        source = Path(__file__).with_name(name)
        h.update(source.read_bytes() if source.is_file()
                 else ('frozen:' + name).encode())
    return h.hexdigest()


def _firma(path, options):
    s = os.stat(path)
    return {"version": VERSION, "parser": _revision(),
            "path": os.path.normcase(os.path.realpath(path)),
            "size": s.st_size, "mtime_ns": s.st_mtime_ns,
            "ctime_ns": s.st_ctime_ns, "options": vars(options)}


def _hash_archivo(path, progress=None):
    h = hashlib.sha256()
    total = os.path.getsize(path)
    n = 0
    with open(path, "rb") as fh:
        while chunk := fh.read(4 * 1024 * 1024):
            h.update(chunk)
            n += len(chunk)
            if progress:
                progress(n, total, "Verificando archivo...")
    return h.hexdigest()


def _pack(value):
    return zlib.compress(msgpack.packb(value, use_bin_type=True), 1)


def _unpack(value):
    return msgpack.unpackb(zlib.decompress(value), raw=False,
                          strict_map_key=False)


def _restore(path, file_path, expected, checksum, progress):
    with closing(sqlite3.connect(str(path))) as con:
        header_row = con.execute("SELECT payload FROM header").fetchone()
        if header_row is None:
            raise ValueError("cache sin cabecera")
        header = _unpack(header_row[0])
        if header['signature'] != expected or header['checksum'] != checksum:
            return None
        r = ParseResult(file_path, header['transit_id'])
        for key in ('metadata', 'vessels', 'warnings', 'counts'):
            setattr(r, key, header[key])
        pool = {}
        done = 0
        total = sum(header['lengths'].values())
        for name in ('navigation', 'ais', 'events'):
            rows = getattr(r, name)
            for (payload,) in con.execute(
                    "SELECT payload FROM blocks WHERE kind=? ORDER BY ordinal", (name,)):
                block = _unpack(payload)
                for row in block:
                    # Compartir nombres y procedencias repetidos como el parser
                    # original, sin retenerlos globalmente entre cargas.
                    for key in _STATIC_FIELDS.intersection(row):
                        value = row[key]
                        if isinstance(value, str):
                            row[key] = pool.setdefault(value, value)
                rows.extend(block)
                done += len(block)
                if progress:
                    progress(done, max(1, total), "Abriendo resultado local...")
            if len(rows) != header['lengths'][name]:
                raise ValueError("cache incompleta")
    r.cache_hit = True
    return r


def _save(path, r, signature, checksum, progress):
    fd, temporary = tempfile.mkstemp(prefix=path.stem + '-', suffix='.tmp', dir=path.parent)
    os.close(fd)
    try:
        with closing(sqlite3.connect(temporary)) as con:
            con.execute("CREATE TABLE header(payload BLOB NOT NULL)")
            con.execute("CREATE TABLE blocks(kind TEXT, ordinal INTEGER, payload BLOB, PRIMARY KEY(kind,ordinal))")
            header = {"signature": signature, "checksum": checksum,
                      "transit_id": r.transit_id,
                      "lengths": {n: len(getattr(r, n)) for n in ('navigation', 'ais', 'events')}}
            header.update({n: getattr(r, n) for n in ('metadata', 'vessels', 'warnings', 'counts')})
            con.execute("INSERT INTO header VALUES (?)", (_pack(header),))
            total = sum(header['lengths'].values())
            done = 0
            for name in ('navigation', 'ais', 'events'):
                rows = getattr(r, name)
                for i in range(0, len(rows), BLOCK_ROWS):
                    block = rows[i:i + BLOCK_ROWS]
                    con.execute("INSERT INTO blocks VALUES (?,?,?)", (name, i, _pack(block)))
                    done += len(block)
                    if progress:
                        progress(done, max(1, total), "Guardando resultado local...")
            con.commit()
        if os.path.getsize(temporary) > MAX_CACHE_BYTES:
            return
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _prune(folder, keep):
    entries = sorted(folder.glob('*.sqlite'), key=lambda p: p.stat().st_mtime, reverse=True)
    size = 0
    for entry in entries:
        size += entry.stat().st_size
        if size > MAX_CACHE_BYTES and entry != keep:
            try:
                entry.unlink()
            except OSError:
                pass


def parse_cached(path, options, progress=None, cache_dir=None):
    if msgpack is None:
        return parse_log_file(path, options, progress)
    folder = Path(cache_dir) if cache_dir else carpeta_cache()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        signature = _firma(path, options)
    except OSError:
        return parse_log_file(path, options, progress)
    key = hashlib.sha256(json.dumps(signature, sort_keys=True).encode()).hexdigest()
    destination = folder / (key + '.sqlite')
    checksum = None
    if destination.exists():
        checksum = _hash_archivo(path, progress)
        try:
            result = _restore(destination, path, signature, checksum, progress)
        except (OSError, sqlite3.Error, ValueError, KeyError, TypeError,
                zlib.error, msgpack.UnpackException) as err:
            _LOG.warning("Cache no valida; se releera el log: %s", err)
            result = None
        if result is not None:
            try:
                os.utime(destination, None)
            except OSError:
                pass
            return result
    result = parse_log_file(path, options, progress)
    result.cache_hit = False
    # Si el archivo cambia durante la lectura, no publicar una cache mezclada.
    if _firma(path, options) == signature:
        checksum = checksum or _hash_archivo(path, progress)
        if _firma(path, options) == signature:
            try:
                _save(destination, result, signature, checksum, progress)
                _prune(folder, destination)
            except (OSError, sqlite3.Error) as err:
                _LOG.warning("No se pudo guardar cache: %s", err)
    return result
