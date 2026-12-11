import os,sys,unittest,math,sqlite3,tempfile
from pathlib import Path
from datetime import datetime,timedelta
from unittest.mock import patch
os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PySide6 import QtWidgets,QtGui
from app import theme
from mapview import orientacion,movimiento,mapa_incluido
from mapview.proyeccion import a_mercator,Vista
from mapview.pistas import Pista,ORIGEN_PROPIO,ORIGEN_AIS
from mapview.suavizado import Ajuste,rumbos
from processing import memoria
app=QtWidgets.QApplication([]);theme.aplicar(app)

class Tests(unittest.TestCase):
    def track(self):
        p=Pista({'MMSI':'1'},ORIGEN_PROPIO,'#007acc',(),0)
        t=datetime(2026,9,26,12)
        for k,h in enumerate((359,1)):
            p.agregar(9+k*.0001,-79.7,{'Heading_deg':h,'COG_deg':180,'SOG_kn':4},t+timedelta(seconds=10*k),ORIGEN_PROPIO)
        return p
    def test_short_rotation_and_position_share_time(self):
        p=self.track();m=movimiento.posicion(p,p,p.momentos[0]+timedelta(seconds=5))
        self.assertAlmostEqual(m[2],(p.my[0]+p.my[1])/2)
        self.assertAlmostEqual(movimiento.rumbo([359,1],m),0)
    def test_no_interpolation_across_long_gap_or_bad_position(self):
        p=self.track();p.momentos[1]+=timedelta(seconds=200)
        self.assertEqual(movimiento.posicion(p,p,p.momentos[0]+timedelta(seconds=5))[4],0)
        p.momentos[1]=p.momentos[0]+timedelta(seconds=10);p.mx[1]+=100000
        self.assertEqual(movimiento.posicion(p,p,p.momentos[0]+timedelta(seconds=5))[4],0)
    def test_heading_and_cog_are_independent(self):
        o=orientacion.resolver({'Heading_deg':90,'COG_deg':270,'SOG_kn':3})
        self.assertEqual((o.rumbo,o.cog),(90,270))
    def test_missing_cog_is_not_north(self):
        for v in (360,3600,None,float('nan'),-1):
            self.assertIsNone(orientacion.resolver({'Heading_deg':511,'COG_deg':v}).rumbo)
    def test_stationary_gps_does_not_rotate_to_noise_cog(self):
        self.assertIsNone(orientacion.resolver({'Heading_deg':511,'COG_deg':123,'SOG_kn':0}).rumbo)
        self.assertEqual(orientacion.resolver({'Heading_deg':90,'COG_deg':123,'SOG_kn':0}).rumbo,90)
    def test_offset_once_only_for_onboard(self):
        p=self.track();p.ficha={'Source':'Buque propio','Heading_Offset_deg':90}
        for f in p.filas:f['Heading_deg']=180
        self.assertEqual(rumbos(p,{},Ajuste(0))[0],90)
        p.origenes=[ORIGEN_AIS]*2;p._rumbos=None
        self.assertEqual(rumbos(p,{},Ajuste(0))[0],180)
    def test_per_file_offset_wins_over_combined_vessel(self):
        p=self.track();p.ficha={'Source':'Buque propio','Heading_Offset_deg':15}
        self.assertEqual(rumbos(p,{'Source':'Buque propio','Heading_Offset_deg':90},Ajuste(0))[0],344)
    def test_map_xyz_to_tms_png_and_portable_path(self):
        provider=mapa_incluido.MapaIncluido();z=15;lat,lon=9.272,-79.923
        x=int((lon+180)/360*2**z);y=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**z)
        with sqlite3.connect(provider.path.as_uri()+'?mode=ro',uri=True) as db:
            image=provider._tile(db,z,x,y)
            raw=db.execute('SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?',(z,x,2**z-1-y)).fetchone()[0]
        self.assertEqual((image.width(),image.height()),(256,256))
        self.assertEqual(image,QtGui.QImage.fromData(raw))
        self.assertIs(provider.tiles[(z,x,y)],image)
    def test_map_atlas_reused_during_follow(self):
        p=mapa_incluido.MapaIncluido();v=Vista(800,500);v.mx,v.my=a_mercator(9.272,-79.923);v.escala=.1
        p.componer_movimiento(v);count=p.composiciones
        for k in range(30):v.mx+=1;p.componer_movimiento(v)
        self.assertEqual(p.composiciones,count)
        self.assertLessEqual(len(p.cache),2)
    def test_memory_budget_does_not_allocate_or_exceed_ten(self):
        with patch.dict(os.environ,{'SAFEPILOT_MEMORY_GB':'10'}),patch('processing.memoria.estado',return_value=(16*memoria.GIB,2*memoria.GIB)),patch('processing.memoria.rss',return_value=memoria.GIB):
            self.assertLess(memoria.limite(),3*memoria.GIB)
        with patch.dict(os.environ,{'SAFEPILOT_MEMORY_GB':'999'}),patch('processing.memoria.estado',return_value=(64*memoria.GIB,60*memoria.GIB)),patch('processing.memoria.rss',return_value=memoria.GIB):
            self.assertEqual(memoria.limite(),10*memoria.GIB)
    def test_visual_cache_accepts_one_sample_without_smoothing(self):
        from processing import cache_visual
        p=self.track()
        for name in ('mx','my','momentos','filas','origenes'):
            setattr(p,name,getattr(p,name)[:1])
        p._suave=(('ajuste',),None)
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'SAFEPILOT_RAM_CACHE_DIR':tmp}):
            cache_visual.guardar('one-sample-test','1',[p],p.filas,[])
            loaded=cache_visual.leer('one-sample-test','1',p.filas,[],{'1':{'MMSI':'1'}})
            self.assertIsNotNone(loaded)
            self.assertEqual(loaded[0].mx,p.mx)
            self.assertEqual(loaded[0].filas,p.filas)
    def test_follow_path_pan_is_georeferenced_without_reprojection(self):
        from mapview import geometria
        p=self.track();v=Vista(800,500);v.mx,v.my=p.mx[0],p.my[0];v.escala=.5
        before=geometria.camino_cacheado(p,0,1,v,p)
        v.mx+=1;v.my+=2
        with patch('mapview.geometria.construir_camino',side_effect=AssertionError('reproyección innecesaria')):
            after=geometria.camino_cacheado(p,0,1,v,p)
        self.assertAlmostEqual(after[1],before[1]-.5)
        self.assertAlmostEqual(after[2],before[2]+1)
        self.assertAlmostEqual(after[0].boundingRect().x(),before[0].boundingRect().x()-.5)
        self.assertAlmostEqual(after[0].boundingRect().y(),before[0].boundingRect().y()+1)
        v.mx+=1000
        with patch('mapview.geometria.construir_camino',wraps=geometria.construir_camino) as rebuild:
            geometria.camino_cacheado(p,0,1,v,p)
            self.assertEqual(rebuild.call_count,1)
    def test_layouts_at_1366_and_1920(self):
        from app.main_window import VentanaPrincipal
        w=VentanaPrincipal()
        for width,height in ((1366,768),(1920,1080)):
            w.resize(width,height);w.show();app.processEvents()
            self.assertGreater(w.mapa.width(),600)
            self.assertTrue(w.btn_procesar.isVisible())
            self.assertTrue(w.panel_escala.btn_seguir_reproducir.isVisible())
            self.assertEqual(w.mapa.nombre_fondo(),mapa_incluido.NOMBRE)
            self.assertFalse(w.panel_escala.btn_fondo_sat.isEnabled())
        w.close();app.processEvents()

if __name__=='__main__':unittest.main(verbosity=2)
