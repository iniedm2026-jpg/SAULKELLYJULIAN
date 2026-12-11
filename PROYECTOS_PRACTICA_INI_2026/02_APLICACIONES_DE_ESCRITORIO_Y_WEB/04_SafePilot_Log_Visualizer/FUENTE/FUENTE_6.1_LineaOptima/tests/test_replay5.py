import os,sys,time,unittest,hashlib,json
from pathlib import Path
from datetime import datetime,timedelta
from unittest.mock import patch
os.environ['QT_QPA_PLATFORM']='offscreen'
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from PySide6 import QtCore,QtGui,QtWidgets,QtTest
from mapview.pistas import Pista,Escena
from mapview.movimiento import posicion,rumbo
from mapview.proyeccion import Vista
from mapview.mapa_incluido import MapaIncluido
from app.widgets.panel_escala import PanelEscala
from app.main_window import VentanaPrincipal
from app.dialogs.dialogo_video import DialogoVideo
app=QtWidgets.QApplication([])
start=datetime(2026,9,26,8)

def track(key,n=121,offset=0):
    p=Pista(dict(MMSI=key,Vessel_Name='Buque '+key),'propio','#2a78d6',(),0)
    p.fuente,p.feed='PPU','NMEA'
    for i in range(n):
        p.agregar(9.1+i*.0001,-79.7+i*.0001,dict(MMSI=key,Latitude=9.1+i*.0001,
            Longitude=-79.7+i*.0001,Heading_deg=45,SOG_kn=10),start+timedelta(seconds=i+offset),'propio')
    return p

class Tests(unittest.TestCase):
    def setUp(self):
        self.p=track('1')
        self.other=track('2',offset=30)
        self.scene=Escena([self.p,self.other],[])
        self.fichas={k:dict(MMSI=k,Vessel_Name='Buque '+k,Vessel='Buque '+k,Positions=100,
            Source='Buque propio',Length_m=200,Beam_m=30) for k in ('1','2')}
        self.panel=PanelEscala()
        self.panel.resize(1300,650)
        self.panel.cargar(self.scene,self.fichas,list(self.fichas.values()),True)
        self.panel.show()
        app.processEvents()
        self.map=self.panel.mapa
    def tearDown(self):
        self.map.detener()
        self.map._espera_fondo.stop()
        self.assertTrue(self.map._servicio.detener())
        self.panel.close()
        self.panel.deleteLater()
        QtCore.QCoreApplication.sendPostedEvents(None,QtCore.QEvent.DeferredDelete)
        app.processEvents()
    def test_follow_controls_visible_and_button_plays_selected_ship(self):
        for control in (self.panel.chk_seguir,self.panel.combo_seguido,self.panel.btn_centrar,
                        self.panel.btn_centrar_buque,self.panel.btn_seguir_reproducir):
            self.assertTrue(control.isVisible() and control.isEnabled())
            self.assertTrue(self.panel.rect().contains(control.mapTo(self.panel,QtCore.QPoint(0,0))))
        self.panel.combo_seguido.setCurrentIndex(self.panel.combo_seguido.findData('2'))
        self.panel.btn_seguir_reproducir.click()
        self.assertTrue(self.map.seguir and self.map.reproduciendo())
        self.assertEqual(self.map.pista_seguida().clave,'2')
        self.assertEqual(self.map.t_actual,self.other.momentos[0])
        self.assertAlmostEqual(self.map.vista.mx,self.other.mx[0])
        self.assertEqual(self.map._temporizador.timerType(),QtCore.Qt.PreciseTimer)
    def test_clock_progress_pause_resume_and_end(self):
        self.panel.btn_seguir_reproducir.click()
        self.map.fijar_velocidad(2)
        self.map._temporizador.stop()
        before=self.map.t_actual
        self.map._reloj_real=100
        with patch('mapview.widget_mapa.time.monotonic',return_value=100.5):
            self.map._tic()
        self.assertEqual(self.map.t_actual,before+timedelta(seconds=1))
        self.panel.barra_replay.btn_play.click()
        self.assertFalse(self.map.reproduciendo())
        paused=self.map.t_actual
        self.panel.barra_replay.btn_play.click()
        self.assertTrue(self.map.reproduciendo())
        self.assertEqual(self.map.t_actual,paused)
        self.map.ir_a(self.scene.t_max-timedelta(seconds=.1))
        self.map._reloj_real=100
        with patch('mapview.widget_mapa.time.monotonic',return_value=101):
            self.map._tic()
        self.assertEqual(self.map.t_actual,self.scene.t_max)
        self.assertFalse(self.map.reproduciendo())
    def test_filter_keeps_playback_time_ship_and_camera(self):
        self.panel.btn_seguir_reproducir.click()
        when=start+timedelta(seconds=60)
        self.map.ir_a(when)
        x,y,zoom=self.map.vista.mx,self.map.vista.my,self.map.vista.escala
        self.panel.cargar(Escena([self.p],[]),self.fichas,list(self.fichas.values()),False)
        self.assertEqual(self.map.t_actual,when)
        self.assertTrue(self.map.reproduciendo() and self.map.seguir)
        self.assertEqual(self.map.pista_seguida().clave,'1')
        self.assertAlmostEqual(self.map.vista.mx,x)
        self.assertAlmostEqual(self.map.vista.my,y)
        self.assertEqual(self.map.vista.escala,zoom)
        self.panel.cargar(Escena([],[]),self.fichas,list(self.fichas.values()),False)
        self.assertFalse(self.map.reproduciendo() or self.map.seguir)
        self.assertFalse(self.panel.btn_seguir_reproducir.isEnabled())
    def test_drag_suspends_follow_and_can_resume(self):
        self.panel.btn_seguir_reproducir.click()
        self.map._arrastrando=True
        self.map._ultimo_raton=QtCore.QPoint(50,50)
        event=QtGui.QMouseEvent(QtCore.QEvent.MouseMove,QtCore.QPointF(70,65),QtCore.QPointF(70,65),
                               QtCore.Qt.NoButton,QtCore.Qt.LeftButton,QtCore.Qt.NoModifier)
        self.map.mouseMoveEvent(event)
        self.map._arrastrando=False
        self.assertFalse(self.map.seguir or self.panel.chk_seguir.isChecked())
        self.panel.chk_seguir.setChecked(True)
        self.assertTrue(self.map.seguir)
    def test_layers_menu_survives_repeated_panel_lifetimes(self):
        for _ in range(12):
            panel=PanelEscala()
            panel.show()
            app.processEvents()
            action=panel._acciones_capas[0]
            before=panel.chk_ppu.isChecked()
            action.trigger()
            self.assertEqual(panel.chk_ppu.isChecked(),not before)
            panel._acciones_capas[-1].trigger()
            self.assertFalse(panel.mapa.opciones.vector_cog)
            panel.close()
            panel.deleteLater()
            QtCore.QCoreApplication.sendPostedEvents(None,QtCore.QEvent.DeferredDelete)
            app.processEvents()
    def test_overview_releases_camera_and_keeps_playing(self):
        self.panel.btn_seguir_reproducir.click()
        self.panel.btn_centrar.click()
        self.assertFalse(self.map.seguir or self.panel.chk_seguir.isChecked())
        self.assertTrue(self.map.reproduciendo())
    def test_interpolation_is_smooth_and_does_not_change_records(self):
        old=list(self.p.mx),list(self.p.my),list(self.p.filas)
        i,x,y,j,f=posicion(self.p,self.p,start+timedelta(seconds=10.5))
        self.assertEqual((i,j,f),(10,11,.5))
        self.assertAlmostEqual(x,(self.p.mx[10]+self.p.mx[11])/2)
        self.assertAlmostEqual(y,(self.p.my[10]+self.p.my[11])/2)
        self.assertEqual(old,(list(self.p.mx),list(self.p.my),list(self.p.filas)))
        self.assertAlmostEqual(rumbo([359,1],(0,0,0,1,.5)),0)
        gap=track('gap',2)
        gap.momentos[1]=start+timedelta(hours=1)
        self.assertEqual(posicion(gap,gap,start+timedelta(minutes=30))[4],0)
    def test_moving_map_reuses_georeferenced_surface(self):
        self.assertFalse(self.map._servicio._hilo.isRunning())
        mapper=MapaIncluido()
        view=Vista(800,450)
        view.mx,view.my,view.escala=self.p.mx[0],self.p.my[0],.12
        self.assertFalse(mapper.componer_movimiento(view).isNull())
        before=mapper.composiciones
        times=[]
        for _ in range(40):
            view.mx+=.5/view.escala
            view.my+=.25/view.escala
            tick=time.perf_counter()
            self.assertFalse(mapper.componer_movimiento(view).isNull())
            times.append((time.perf_counter()-tick)*1000)
        self.assertEqual(mapper.composiciones,before)
        print('Moving offline background mean %.3f ms; vector redraws: 0'% (sum(times)/len(times)),flush=True)
    def test_video_speed_is_independent_of_speed_label(self):
        self.panel.barra_replay.combo_velocidad.setCurrentIndex(self.panel.barra_replay.combo_velocidad.findData(100))
        self.panel.chk_velocidad.setChecked(False)
        context=self.panel.contexto_video()
        self.assertEqual(context['velocidad'],100)
        self.assertFalse(context['mostrar_velocidad'])
        dialog=DialogoVideo(self.scene,context)
        self.assertEqual(dialog.combo_velocidad.currentData(),100)
        self.assertFalse(dialog.chk_velocidad.isChecked())
        dialog.close()
    def test_follow_source_stays_fixed_when_time_changes(self):
        p_esg=track('1',offset=300)
        p_esg.feed='ESG'
        self.panel.cargar(Escena([self.p,p_esg],[]),self.fichas,list(self.fichas.values()),True)
        self.assertIs(self.map.pista_seguida(),p_esg)
        self.map.ir_a(start+timedelta(seconds=10))
        self.assertIs(self.map.pista_seguida(),p_esg)
        self.panel.combo_fuente_seguida.setCurrentIndex(self.panel.combo_fuente_seguida.findData(['PPU','NMEA','propio']))
        self.assertIs(self.map.pista_seguida(),self.p)
        self.map.ir_a(start+timedelta(seconds=350))
        self.assertIs(self.map.pista_seguida(),self.p)
    def test_full_window_follow_controls_at_laptop_size(self):
        window=VentanaPrincipal()
        window.resize(1366,768)
        window.panel_escala.cargar(self.scene,self.fichas,list(self.fichas.values()),True)
        window.btn_panel_datos.setChecked(False)
        window.show()
        app.processEvents()
        self.assertTrue(window.panel_escala.chk_seguir.isVisible())
        self.assertTrue(window.panel_escala.btn_centrar.isVisible())
        self.assertLessEqual(window.width(),1366)
        self.assertLessEqual(window.height(),768)
        window.grab().save(str(root/'follow5_layout.png'))
        window.close()
        window.deleteLater()
        QtCore.QCoreApplication.sendPostedEvents(None,QtCore.QEvent.DeferredDelete)
        app.processEvents()

if __name__=='__main__':
    runner=unittest.main(verbosity=2,exit=False)
    app.closeAllWindows()
    app.processEvents()
    QtCore.QCoreApplication.sendPostedEvents(None,QtCore.QEvent.DeferredDelete)
    app.quit()
    sys.exit(0 if runner.result.wasSuccessful() else 1)
