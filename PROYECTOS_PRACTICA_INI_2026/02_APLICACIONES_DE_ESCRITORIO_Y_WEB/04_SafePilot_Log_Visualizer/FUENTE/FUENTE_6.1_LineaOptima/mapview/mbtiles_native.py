"""MBTiles local: QImage, TMS y atlas acotado. Sin dependencias de red."""
from collections import OrderedDict
from pathlib import Path
import math, sqlite3, sys
from PySide6 import QtCore, QtGui
from .proyeccion import Vista, de_mercator, R_TIERRA

NOMBRE = 'Canal de Panamá · mapa offline'
ATRIBUCION = '© OpenStreetMap contributors · ODbL 1.0'
CIRC = 2 * math.pi * R_TIERRA

def ruta():
    return Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[1])) / 'assets/maps/canal_panama.mbtiles'

def disponible():
    return ruta().is_file()

class MapaIncluido:
    def __init__(self):
        self.cache = OrderedDict()
        self.tiles = OrderedDict()
        self._atlas = None
        self.composiciones = self.tile_reads = 0
        self.path = ruta()
        with sqlite3.connect(self.path.as_uri()+'?mode=ro', uri=True) as db:
            self.metadata = dict(db.execute('SELECT name,value FROM metadata'))
        self.bounds = list(map(float, self.metadata['bounds'].split(',')))

    def _tile(self, db, z, x, y):
        key = z, x, y
        if key in self.tiles:
            self.tiles.move_to_end(key)
            return self.tiles[key]
        self.tile_reads += 1
        row = db.execute('SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?', (z,x,2**z-1-y)).fetchone()
        image = QtGui.QImage.fromData(row[0]) if row else None
        if image is not None and image.isNull(): image = None
        self.tiles[key] = image
        while len(self.tiles) > 512: self.tiles.popitem(last=False)
        return image

    def componer(self, vista, atenuar=False, coordenadas=True):
        token=(vista.mx,vista.my,vista.escala,vista.ancho,vista.alto,bool(atenuar),coordenadas)
        if token in self.cache:
            self.cache.move_to_end(token)
            return self.cache[token]
        self.composiciones += 1
        image=QtGui.QImage(int(vista.ancho),int(vista.alto),QtGui.QImage.Format_RGB32)
        image.fill(QtGui.QColor('#dce7ed'))
        with QtGui.QPainter(image) as p:
            p.setRenderHint(QtGui.QPainter.SmoothPixmapTransform, True)
            z=max(9,min(15,round(math.log2(max(vista.escala,1e-12)*CIRC/256))))
            span=CIRC/2**z; half=CIRC/2
            left,bottom,right,top=vista.recuadro_mercator()
            xa,xb=math.floor((left+half)/span),math.floor((right+half)/span)
            ya,yb=math.floor((half-top)/span),math.floor((half-bottom)/span)
            while (xb-xa+1)*(yb-ya+1)>256 and z>9:
                z-=1; span=CIRC/2**z
                xa,xb=math.floor((left+half)/span),math.floor((right+half)/span)
                ya,yb=math.floor((half-top)/span),math.floor((half-bottom)/span)
            with sqlite3.connect(self.path.as_uri()+'?mode=ro',uri=True) as db:
                for y in range(max(0,ya),min(2**z-1,yb)+1):
                    for x in range(max(0,xa),min(2**z-1,xb)+1):
                        tile=self._tile(db,z,x,y)
                        if tile is None: continue
                        px,py=vista.proyectar(x*span-half,half-y*span)
                        pixels=span*vista.escala
                        p.drawImage(QtCore.QRectF(px,py,pixels+.3,pixels+.3),tile)
            if atenuar: p.fillRect(image.rect(),QtGui.QColor(255,255,255,30))
            lat,lon=de_mercator(vista.mx,vista.my)
            w,s,e,n=self.bounds
            if not (w<=lon<=e and s<=lat<=n):
                p.setPen(QtGui.QColor('#31516d'))
                p.drawText(image.rect().adjusted(20,65,-20,-20), QtCore.Qt.AlignTop|QtCore.Qt.AlignHCenter, 'Fuera de la cobertura del mapa local del Canal')
        self.cache[token]=image
        while len(self.cache)>2: self.cache.popitem(last=False)
        return image

    def componer_movimiento(self,vista,atenuar=False):
        mxmargin=max(160,min(400,int(vista.ancho*.35)))
        mymargin=max(160,min(400,int(vista.alto*.35)))
        firma=(vista.ancho,vista.alto,vista.escala,bool(atenuar))
        valid=False
        if self._atlas is not None:
            old,extended,image=self._atlas
            dx=(vista.mx-extended.mx)*vista.escala
            dy=(extended.my-vista.my)*vista.escala
            valid=old==firma and abs(dx)<mxmargin-2 and abs(dy)<mymargin-2
        if not valid:
            extended=Vista(vista.ancho+2*mxmargin,vista.alto+2*mymargin)
            extended.mx,extended.my,extended.escala=vista.mx,vista.my,vista.escala
            image=self.componer(extended,atenuar,False)
            self._atlas=(firma,extended,image)
            dx=dy=0.
        out=QtGui.QImage(vista.ancho,vista.alto,QtGui.QImage.Format_RGB32)
        out.fill(QtGui.QColor('#dce7ed'))
        with QtGui.QPainter(out) as p:
            p.drawImage(QtCore.QPointF(-mxmargin-dx,-mymargin-dy),image)
        return out
