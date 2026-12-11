import os, sys, time, tempfile, unittest
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
root = Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from PySide6 import QtCore, QtGui, QtWidgets, QtTest
from mapview import render, casco, geometria
from mapview.pistas import Pista, Escena
from mapview.representacion import pistas_unicas, serie
from mapview.movimiento import posicion
from mapview.proyeccion import Vista
from app.main_window import VentanaPrincipal
from app.widgets.tabla import TablaDatos
from app.seleccion import clave_de, Seleccion
from app.indice_filas import IndiceFilas
from app.correspondencia import muestra_relacionada
from processing.parser import ParseResult
from processing.ram import guardar, ResultadoIndexado, Filas
from processing.sesion import SesionRAM, EventosDiferidos
app = QtWidgets.QApplication([])
for font in ('segoeui.ttf','segoeuib.ttf'):
    QtGui.QFontDatabase.addApplicationFont('C:/Windows/Fonts/'+font)
t0 = datetime(2026,9,26,8)
ficha = dict(MMSI='1',Vessel_Name='PRUEBA',Vessel='PRUEBA (1)',Source='Buque propio',
             Dim_Bow_m=100,Dim_Stern_m=100,Dim_Port_m=15,Dim_Starboard_m=15,Positions=6004)

def pista(key='1',fuente='PPU',feed='ESG',origen='propio',n=3,offset=0,heading=45):
    p = Pista(dict(ficha,MMSI=key),origen,'#f27536',(),0)
    p.fuente,p.feed = fuente,feed
    for i in range(n):
        tiempo = t0+timedelta(seconds=i+offset)
        row = dict(File_Name='sample.log',Line_No=1000+i,Row_Index=i+1 if origen=='propio' else None,
            MMSI=key,Fuente=fuente,Feed=feed,Timestamp_Local=tiempo.isoformat(sep=' ',timespec='milliseconds'),
            Latitude=9.1+i*.0001,Longitude=-79.7+i*.0001,SOG_kn=3,Heading_deg=heading,COG_deg=heading)
        p.agregar(row['Latitude'],row['Longitude'],row,tiempo,origen)
    return p

def pintar(scene,op,t):
    p = pistas_unicas(scene,op.series)[0]
    view = Vista(800,500)
    sample = posicion(p,p,t)
    view.mx,view.my,view.escala = sample[1],sample[2],1
    img = QtGui.QImage(800,500,QtGui.QImage.Format_RGB32)
    painter = QtGui.QPainter(img)
    render.dibujar(painter,scene,view,op,t)
    painter.end()
    return img,view

def cerrar(widget):
    widget.close()
    widget.deleteLater()
    QtCore.QCoreApplication.sendPostedEvents(None,QtCore.QEvent.DeferredDelete)
    app.processEvents()

class Tests(unittest.TestCase):
    def test_one_hull_label_and_source_per_mmsi(self):
        p = pista()
        others = [pista(feed='NMEA',heading=180),pista(fuente='AIS',feed='NMEA',origen='ais',heading=270)]
        scene = Escena(others+[p])
        op = render.Opciones(modo_buque='casco',fichas={'1':ficha},rumbo=True,velocidad=True,leyenda=False,escala=False)
        with patch('mapview.render._casco',wraps=render._casco) as hull, patch('mapview.render._texto_con_halo',wraps=render._texto_con_halo) as labels:
            img,_ = pintar(scene,op,t0+timedelta(seconds=.5))
            self.assertEqual(hull.call_count,1)
            self.assertIs(hull.call_args.args[1],p)
            self.assertEqual(labels.call_count,1)
            self.assertIn('045°',labels.call_args.args[-1])
        img.save(str(root/'concordance5_fixture.png'))
    def test_source_preferences_keep_one_vessel_and_stay_fixed(self):
        p,old = pista(),pista(feed='NMEA',offset=-18000)
        second = pista(key='2')
        scene = Escena([old,p,second])
        self.assertEqual(pistas_unicas(scene),[p,second])
        preferred={'1':serie(old)}
        for moment in (t0-timedelta(hours=5),t0,t0+timedelta(seconds=1)):
            op=render.Opciones(series=preferred)
            with patch('mapview.render._casco',return_value=False) as hull:
                pintar(scene,op,moment)
            self.assertEqual(len(pistas_unicas(scene,preferred)),2)
            self.assertIs(pistas_unicas(scene,preferred)[0],old)
    def test_replay_range_uses_only_displayed_sources(self):
        from mapview.representacion import rango
        p,early = pista(),pista(feed='NMEA',offset=-18000)
        scene=Escena([early,p])
        self.assertEqual(rango(scene),(p.momentos[0],p.momentos[-1]))
        self.assertEqual(rango(scene,{'1':serie(early)}),(early.momentos[0],early.momentos[-1]))
    def test_heading_hull_and_label_interpolate_same_shortest_rotation(self):
        p = pista(n=2)
        p.filas[0]['Heading_deg']=359
        p.filas[1]['Heading_deg']=1
        op=render.Opciones(modo_buque='casco',fichas={'1':ficha},rumbo=True,leyenda=False,escala=False)
        with patch('mapview.render.mod_casco.construir',wraps=casco.construir) as hull, patch('mapview.render._texto_con_halo') as label:
            pintar(Escena([p]),op,t0+timedelta(seconds=.5))
            self.assertAlmostEqual(hull.call_args.args[1],0,places=6)
            self.assertIn('000°',label.call_args.args[-1])
            self.assertEqual(p.filas[0]['Heading_deg'],359)
    def test_trail_reaches_interpolated_position_without_mutating_cache(self):
        p=pista(n=2)
        op=render.Opciones(leyenda=False,escala=False)
        with patch('mapview.render.mod_geo.Agrupador.agregar',autospec=True) as lines:
            _,view=pintar(Escena([p]),op,t0+timedelta(seconds=.5))
            self.assertEqual(lines.call_count,2)
            path=lines.call_args.args[-1]
            self.assertAlmostEqual(path.currentPosition().x(),400)
            self.assertAlmostEqual(path.currentPosition().y(),250)
            self.assertEqual(p._camino[1][0].elementCount(),1)
    def test_stationary_current_marker_has_priority_over_old_positions(self):
        p=pista(n=101)
        p.mx=[p.mx[0]]*len(p)
        p.my=[p.my[0]]*len(p)
        view=Vista(800,500)
        view.mx,view.my,view.escala=p.mx[0],p.my[0],1
        found=render.punto_mas_cercano(Escena([p]),view,400,250,t0+timedelta(seconds=99.5),detallar=True)
        self.assertEqual(found,(p,99,True))
    def test_click_inside_hull_far_from_gps_selects_current_vessel(self):
        p=pista(n=2,heading=0)
        view=Vista(800,500)
        sample=posicion(p,p,t0+timedelta(seconds=.5))
        view.mx,view.my,view.escala=sample[1],sample[2],1
        op=render.Opciones(modo_buque='casco',fichas={'1':ficha})
        found=render.punto_mas_cercano(Escena([p]),view,400,190,t0+timedelta(seconds=.5),opciones=op,detallar=True)
        self.assertEqual(found,(p,0,True))
    def test_history_point_is_identified_as_history(self):
        p=pista(n=30)
        view=Vista(800,500)
        view.mx,view.my,view.escala=p.mx[2],p.my[2],1
        found=render.punto_mas_cercano(Escena([p]),view,400,250,t0+timedelta(seconds=25),detallar=True)
        self.assertEqual(found,(p,2,False))
    def test_same_packet_line_different_mmsi_and_feed_have_different_keys(self):
        row=pista().filas[0]
        self.assertNotEqual(clave_de(row),clave_de(dict(row,MMSI='2')))
        self.assertNotEqual(clave_de(row),clave_de(dict(row,Feed='NMEA')))
        self.assertEqual(clave_de(row),clave_de(dict(row)))
    def test_same_feed_from_different_files_and_tables_remains_separate(self):
        from mapview.pistas import construir
        own = pista(n=3)
        received = [dict(row,File_Name='another.log',Row_Index=None) for row in own.filas]
        tracks = construir(own.filas,received,{'1':ficha})
        self.assertEqual(len(tracks),2)
        chosen = pistas_unicas(Escena(tracks))[0]
        self.assertEqual((chosen.origen,chosen.archivo),('propio','sample.log'))
        other = pistas_unicas(Escena(tracks),{'1':('PPU','ESG','ais','another.log')})[0]
        self.assertEqual((other.origen,other.archivo),('ais','another.log'))
        self.assertTrue(all(r.get('File_Name')==other.archivo and r.get('Row_Index') is None for r in other.filas))
    def test_cloned_row_jumps_page_clears_local_search_and_keeps_global_number_after_sort(self):
        p=pista(n=6004)
        table=TablaDatos(['File_Name','Line_No','Timestamp_Local','MMSI'])
        table.poner_paginado(Filas([p.filas]))
        table.filtro.setText('nothing matches')
        table._aplicar_filtro(table.filtro.text())
        self.assertTrue(table.seleccionar(dict(p.filas[6000])))
        self.assertEqual(table.pagina.value(),2)
        self.assertTrue(table.busqueda_despejada)
        table.modelo.sort(1,QtCore.Qt.DescendingOrder)
        self.assertTrue(table.seleccionar(dict(p.filas[6000])))
        i=table.vista.selectionModel().selectedRows()[0].row()
        self.assertEqual(table.modelo.headerData(i,QtCore.Qt.Vertical),6001)
        cerrar(table)
    def test_click_snapshot_synchronizes_navigation_ais_and_original_event_pages(self):
        p=pista(n=6004)
        q=pista(fuente='AIS',feed='NMEA',origen='ais',n=6004)
        for i,row in enumerate(q.filas):
            row['Line_No']=20000+i
        r=ParseResult('sample.log','sample')
        r.vessels={'1':dict(ficha)}
        r.navigation=p.filas
        r.ais=q.filas
        r.events=[dict(File_Name='sample.log',Line_No=row['Line_No'],MMSI='1',
            Timestamp_Local=row['Timestamp_Local'],Category='PPU',Description='origin') for row in p.filas]
        w=VentanaPrincipal()
        try:
            w.resize(1366,768)
            w.show()
            w._proceso_listo([r])
            app.processEvents()
            track=w.mapa.pista_seguida()
            moment=t0+timedelta(seconds=6000.5)
            w.mapa.ir_a(moment)
            from mapview.suavizado import vista
            sample=posicion(track,vista(track,w.mapa.opciones.suavizado),moment)
            w.mapa.vista.mx,w.mapa.vista.my,w.mapa.vista.escala=sample[1],sample[2],.5
            w.mapa.update()
            app.processEvents()
            QtTest.QTest.mouseClick(w.mapa,QtCore.Qt.LeftButton,pos=QtCore.QPoint(w.mapa.width()//2,w.mapa.height()//2))
            self.assertEqual(w.seleccion.indice,6000)
            self.assertTrue(w.seleccion.estimada)
            self.assertEqual(w.mapa.t_actual,moment)
            self.assertFalse(w.mapa.reproduciendo())
            for tab,table in ((1,w.tabla_nav),(3,w.tabla_ais),(2,w.tabla_eventos)):
                w.pestanas.setCurrentIndex(tab)
                app.processEvents()
                self.assertEqual(table.pagina.value(),2)
                self.assertIsNotNone(table.fila_seleccionada())
                self.assertEqual(table.fila_seleccionada()['Timestamp_Local'],p.filas[6000]['Timestamp_Local'])
                self.assertIn('Fila 6001',table.lbl_seleccion.text())
                idx=table.vista.selectionModel().selectedRows()[0]
                self.assertTrue(table.vista.viewport().rect().contains(table.vista.visualRect(idx).center()))
            w.pestanas.setCurrentIndex(4)
            app.processEvents()
            self.assertEqual(str(w.tabla_buques.fila_seleccionada()['MMSI']),'1')
            self.assertIn('Ficha del buque',w.tabla_buques.lbl_seleccion.text())
            copied=dict(p.filas[6001])
            self.assertTrue(w.mapa.seleccionar_fila(copied,True))
            self.assertEqual(w.mapa.seleccion[1],6001)
            self.assertEqual(w.mapa.t_actual,t0+timedelta(seconds=6001))
        finally:
            cerrar(w)
    def test_other_vessel_does_not_highlight_own_ship_navigation(self):
        own=pista()
        other=pista(key='2',fuente='AIS',feed='NMEA',origen='ais')
        sel=Seleccion.desde_fila(other.filas[1],pista=other,indice=1,origen='mapa')
        row,detail=muestra_relacionada(Escena([own,other]),sel,'nav')
        self.assertIsNone(row)
        self.assertIn('este MMSI',detail)
    def test_deferred_event_page_lookup_does_not_materialize_whole_bitacora(self):
        with tempfile.TemporaryDirectory(dir=root) as temp:
            r=ParseResult('sample.log','sample')
            r.events=[dict(File_Name='sample.log',Line_No=i+1,MMSI='1',Category='PPU',
                Timestamp_Local=(t0+timedelta(milliseconds=i)).isoformat(sep=' ',timespec='milliseconds')) for i in range(50000)]
            db=Path(temp)/'fixture.sqlite'
            guardar(db,r,{},'test')
            result=ResultadoIndexado(db,'sample.log')
            session=SesionRAM([result])
            rows=Filas([EventosDiferidos(session,{'1'})])
            with patch.object(session,'filas',side_effect=AssertionError('Full bitacora materialized')),patch.object(result,'rango_buque',wraps=result.rango_buque) as block:
                found=IndiceFilas(rows).buscar(dict(r.events[42001]))
                self.assertEqual(found,42001)
                self.assertLessEqual(block.call_count,5)
                self.assertEqual(result.ram,{})

if __name__=='__main__':
    run=unittest.main(verbosity=2,exit=False)
    app.closeAllWindows()
    QtCore.QCoreApplication.sendPostedEvents(None,QtCore.QEvent.DeferredDelete)
    app.quit()
    sys.exit(0 if run.result.wasSuccessful() else 1)
