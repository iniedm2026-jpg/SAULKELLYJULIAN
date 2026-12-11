from pathlib import Path
import sys,tempfile,math,json,time,os,unittest
os.environ['QT_QPA_PLATFORM']='offscreen'
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from processing.parser import ParseResult,ParseOptions
from processing.ram import guardar,ResultadoIndexado,Filas
from processing.sesion import SesionRAM
from PySide6 import QtWidgets,QtGui,QtCore
from mapview import mapa_incluido
from mapview.proyeccion import Vista,a_mercator

app=QtWidgets.QApplication([])
QtGui.QFontDatabase.addApplicationFont('C:/Windows/Fonts/segoeui.ttf')

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=root)
        self.old_cache=os.environ.get('SAFEPILOT_RAM_CACHE_DIR')
        os.environ['SAFEPILOT_RAM_CACHE_DIR']=str(Path(self.temp.name)/'cache')
        r=ParseResult('sample.log','sample')
        r.vessels={str(k):dict(MMSI=str(k),Vessel=f'Ship {k}',Positions=k,Source='AIS') for k in range(1,6)}
        for k in range(1,6):
            for i in range(k):
                row=dict(MMSI=str(k),Latitude=9+i*.0001,Longitude=-79.7,
                         Timestamp_Local=f'2026-09-26 09:00:0{i}.000',Timestamp_UTC=f'2026-09-26 14:00:0{i}.000',
                         Fuente='AIS',Feed='VTS',Line_No=k*10+i,File_Name='sample.log',SOG_kn=4,Heading_deg=90)
                r.ais.append(row)
                r.events.append(dict(row,Category='AIS',Description='motion'))
        r.events.append(dict(MMSI=None,Timestamp_Local='2026-09-26 09:00:00.000',Category='General',Description='global',Float=float('nan'),Zero=-0.0))
        self.original=r
        dest=Path(self.temp.name)/'sample.sqlite'
        guardar(dest,r,dict(version=3),'test')
        self.result=ResultadoIndexado(dest,'sample.log')
        self.session=SesionRAM([self.result])

    def tearDown(self):
        if self.old_cache is None:
            os.environ.pop('SAFEPILOT_RAM_CACHE_DIR',None)
        else:
            os.environ['SAFEPILOT_RAM_CACHE_DIR']=self.old_cache
        self.temp.cleanup()

    def test_lossless_fields_order_and_values(self):
        for kind in ('navigation','ais','events'):
            expected=getattr(self.original,kind)
            actual=list(getattr(self.result,kind))
            self.assertEqual(len(expected),len(actual))
            for a,b in zip(expected,actual):
                self.assertEqual(json.dumps(a,sort_keys=True),json.dumps(dict(b),sort_keys=True))

    def test_top_three_and_no_selection(self):
        self.assertEqual(self.session.top3,{'3','4','5'})
        for keys,n in (({'5'},5),(set(),0),({'2','4'},6)):
            c=(keys,None,None,'Timestamp_Local',(None,None),(None,None),'','(todas)')
            data=self.session.seleccionar(c,{'AIS'})
            self.assertEqual(len(data['ais']),n)
            self.assertEqual({p.clave for p in data['scene'].pistas},keys)

    def test_source_event_and_timestamp_filter(self):
        from datetime import datetime
        c=({'5'},datetime(2026,9,26,14,0,2),datetime(2026,9,26,14,0,3),'Timestamp_UTC',(None,None),(None,None),'','AIS')
        data=self.session.seleccionar(c,{'AIS'})
        self.assertEqual(len(data['ais']),2)
        self.assertEqual(len(data['events']),2)
        c=({'5'},None,None,'Timestamp_Local',(None,None),(None,None),'','(todas)')
        data=self.session.seleccionar(c,set())
        self.assertEqual(len(data['ais']),0)
        self.assertEqual(len(data['events']),5)

    def test_ram_and_tracks_reused(self):
        from unittest.mock import patch
        mock_pressure = patch('processing.memoria.presion',return_value=False)
        mock_pressure.start()
        self.addCleanup(mock_pressure.stop)
        c=({'5'},None,None,'Timestamp_Local',(None,None),(None,None),'','(todas)')
        a=self.session.seleccionar(c,{'AIS'})
        b=self.session.seleccionar(c,{'AIS'})
        self.assertIs(a,b)
        self.assertIs(a['scene'].pistas[0],b['scene'].pistas[0])
        row=a['ais'][0]
        self.assertIs(row,self.result.por_buque('ais','5')[0])

    def test_event_time_index(self):
        from datetime import datetime
        c=({'5'},None,None,'Timestamp_Local',(None,None),(None,None),'','(todas)')
        scene=self.session.seleccionar(c,{'AIS'})['scene']
        self.assertEqual(len(scene.eventos_en(datetime(2026,9,26,9,0,2),'5',.1,.1)),1)
        self.assertEqual(scene.eventos_en(datetime(2026,9,26,9,0,2),'other'),[])

    def test_checkbox_semantics_and_search(self):
        from app.widgets.panel_buques import PanelBuques
        panel=PanelBuques()
        panel.cargar(self.session.ordenadas)
        panel.marcar({'4','5'})
        item=panel.lista.item(0)
        panel.marcar({'3'})
        self.assertIs(item,panel.lista.item(0))
        panel.btn_ninguna.click()
        self.assertEqual(panel.seleccion(),set())
        panel.busqueda.setText('Ship 5')
        panel.btn_todas.click()
        self.assertEqual(panel.seleccion(),{'5'})

    def test_table_pagination_and_event_pages(self):
        from app.widgets.tabla import TablaDatos
        from processing.sesion import EventosDiferidos
        table=TablaDatos(['MMSI','Line_No'])
        table.poner_paginado(self.result.ais,2)
        self.assertEqual(table.pagina.maximum(),8)
        self.assertEqual(table.modelo.rowCount(),2)
        table.pagina.setValue(8)
        self.assertEqual(table.modelo.rowCount(),1)
        deferred=EventosDiferidos(self.session,{'5'})
        self.assertEqual([r['Line_No'] for r in deferred[2:4]],[52,53])
        self.assertNotIn(('events','5'),self.result.ram)
        allrows=list(self.result.ais)
        table.poner_paginado(Filas([allrows]),2)
        self.assertTrue(table.seleccionar(allrows[-1],False))
        self.assertEqual(table.pagina.value(),8)

    def test_persistent_visual_cache(self):
        from mapview.suavizado import Ajuste
        c=({'5'},None,None,'Timestamp_Local',(None,None),(None,None),'','(todas)')
        a=self.session.seleccionar(c,{'AIS'},ajuste=Ajuste())
        second=SesionRAM([self.result])
        b=second.seleccionar(c,{'AIS'},ajuste=Ajuste())
        self.assertIn('5',second.visual_saved)
        pa,pb=a['scene'].pistas[0],b['scene'].pistas[0]
        self.assertEqual(pa.mx,pb.mx)
        self.assertEqual(pa.momentos,pb.momentos)
        self.assertEqual(pa._rumbos,pb._rumbos)

    def test_export_background_and_cancellation(self):
        from app.workers.worker_exportacion import WorkerExportacion
        from processing.export import write_csv
        target=Path(self.temp.name)/'export'
        worker=WorkerExportacion(str(target),resultados=[self.result],prefix='fixture')
        worker.start()
        self.assertTrue(worker.wait(10000))
        self.assertEqual(len(list(target.glob('*.csv'))),4)
        baseline=Path(self.temp.name)/'expected.csv'
        write_csv(str(baseline),['MMSI','Line_No'],self.original.ais)
        worker=WorkerExportacion(str(target),jobs=[('compare.csv',['MMSI','Line_No'],self.result.ais)])
        worker.start()
        self.assertTrue(worker.wait(10000))
        self.assertEqual(baseline.read_bytes(),(target/'compare.csv').read_bytes())
        original=(target/'compare.csv').read_bytes()
        worker=WorkerExportacion(str(target),jobs=[('compare.csv',['MMSI','Line_No'],self.result.ais)])
        worker.requestInterruption()
        # QThread clears pre-start interruption; cancel after start with a long iterator.
        worker.jobs=[('compare.csv',['MMSI'],({'MMSI':i} for i in range(1000000)))]
        worker.start()
        time.sleep(.01)
        worker.requestInterruption()
        self.assertTrue(worker.wait(10000))
        self.assertEqual(original,(target/'compare.csv').read_bytes())
        self.assertEqual(list(target.glob('SafePilot-export-*')),[])

    def test_included_map_georeference(self):
        from unittest.mock import patch
        vista=Vista(1000,700)
        vista.ajustar_a([a_mercator(8.85,-79.58),a_mercator(9.43,-79.98)])
        start=time.perf_counter()
        with patch('urllib.request.urlopen',side_effect=AssertionError('network forbidden')):
            m=mapa_incluido.MapaIncluido()
            image=m.componer(vista)
            self.assertFalse(image.isNull())
            self.assertIs(image,m.componer(vista))
            image.save(str(root/'map3_preview.png'))
        print('Map first compose',round(time.perf_counter()-start,3),'seconds',flush=True)

if __name__=='__main__':
    unittest.main(verbosity=2)
