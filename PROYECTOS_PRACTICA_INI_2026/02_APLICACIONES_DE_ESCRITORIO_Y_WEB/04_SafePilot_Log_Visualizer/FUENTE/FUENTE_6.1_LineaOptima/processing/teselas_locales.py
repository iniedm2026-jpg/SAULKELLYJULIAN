"""Lectura local de teselas raster MBTiles y carpetas empaquetadas.

No descarga ni crea cartografia. MBTiles usa filas TMS; metadata scheme=xyz
permite paquetes XYZ. Los formatos vectoriales PBF se rechazan.
"""
from contextlib import closing
from functools import lru_cache
import io
import os
from pathlib import Path
import sqlite3
import sys


def raices():
    roots = []
    if os.environ.get('SAFEPILOT_MAP_DIR'):
        roots.append(Path(os.environ['SAFEPILOT_MAP_DIR']))
    if getattr(sys, 'frozen', False):
        roots.append(Path(sys.executable).parent / 'mapas')
        roots.append(Path(sys._MEIPASS) / 'mapas')
    else:
        roots.append(Path(__file__).resolve().parent.parent / 'mapas')
    roots.append(Path(os.environ.get('LOCALAPPDATA') or os.environ.get('TEMP', '.'))
                 / 'SafePilotLogCSV' / 'mapas')
    return roots


def conexion(path):
    return sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)


def inspeccionar(path):
    path = Path(path).resolve()
    stat = path.stat()
    return dict(_inspeccionar(str(path), stat.st_mtime_ns, stat.st_size))


@lru_cache(maxsize=8)
def _inspeccionar(path, mtime_ns, size):
    with closing(conexion(path)) as con:
        meta = dict(con.execute('SELECT name,value FROM metadata'))
        if meta.get('format', '').lower() not in ('jpg', 'jpeg', 'png', 'webp'):
            raise ValueError('El mapa debe contener teselas raster PNG, JPEG o WebP.')
        if meta.get('scheme', 'tms').lower() not in ('tms', 'xyz'):
            raise ValueError('Esquema de teselas no compatible.')
        sample = con.execute('SELECT tile_data FROM tiles LIMIT 1').fetchone()
        if sample is None:
            raise ValueError('El mapa no contiene teselas.')
        from PIL import Image
        with Image.open(io.BytesIO(sample[0])) as img:
            if img.size != (256, 256):
                raise ValueError('Esta version requiere teselas de 256 x 256 pixeles.')
            img.verify()
        zmin, zmax = con.execute('SELECT min(zoom_level), max(zoom_level) FROM tiles').fetchone()
        meta['minzoom'], meta['maxzoom'] = int(zmin), int(zmax)
        return meta


def buscar(servicio):
    nombre = servicio.replace('/', '_') + '.mbtiles'
    for root in raices():
        candidato = root / nombre
        if candidato.is_file():
            return candidato
    return None


def leer(servicio, z, x, y):
    nombre = servicio.replace('/', '_')
    for root in raices():
        for ext in ('img', 'png', 'jpg', 'jpeg', 'webp'):
            path = root / nombre / str(z) / str(y) / (str(x) + '.' + ext)
            if path.is_file():
                return str(path)
    path = buscar(servicio)
    if path is None:
        return None
    with closing(conexion(path)) as con:
        scheme = con.execute("SELECT value FROM metadata WHERE name='scheme'").fetchone()
        row = y if scheme and scheme[0].lower() == 'xyz' else (1 << z) - 1 - y
        tile = con.execute('SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?',
                           (z, x, row)).fetchone()
    return io.BytesIO(tile[0]) if tile else None


def instalar(path):
    """Copia atomica a la carpeta local de datos, conservando el archivo origen."""
    import shutil
    import tempfile
    meta = inspeccionar(path)
    destination_dir = raices()[-1]
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / 'Local_Map.mbtiles'
    if Path(path).resolve() != destination.resolve():
        fd, temp = tempfile.mkstemp(dir=destination_dir, suffix='.tmp')
        os.close(fd)
        try:
            shutil.copyfile(path, temp)
            os.replace(temp, destination)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
    return meta
