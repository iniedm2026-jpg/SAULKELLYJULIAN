"""Prueba de integración del mismo ejecutable portable, sin instalación externa."""
import json,os,sys,time,traceback
from pathlib import Path

def ejecutar(request_path):
    request=json.loads(Path(request_path).read_text(encoding='utf8'))
    if not request.get('visible'):os.environ['QT_QPA_PLATFORM']='offscreen'
    from PySide6 import QtWidgets,QtCore
    from app import theme
    from app.main_window import VentanaPrincipal
    from processing import memoria
    app=QtWidgets.QApplication([]);theme.aplicar(app)
    window=VentanaPrincipal();window.resize(*request.get('size',[1366,768]));window.show()
    out=Path(request['output']);out.mkdir(parents=True,exist_ok=True)
    status={'version':'6.0','frozen':bool(getattr(sys,'frozen',False)),'paths':request['paths'],'errors':[],'rss_peak_bytes':0}
    began=time.perf_counter();last=began
    beats=[];paints=[];load_done=False;finish_at=None;last_publish=began
    rss_samples=[]
    original=window.mapa.paintEvent
    def paint(event):
        at=time.perf_counter();original(event);paints.append((time.perf_counter()-at)*1000)
    window.mapa.paintEvent=paint
    def stats(values):
        ordered=sorted(values)
        return {'n':len(values),'mean':sum(values)/len(values) if values else 0,'p95':ordered[min(len(values)-1,int(len(values)*.95))] if values else 0,'max':max(values,default=0)}
    def publish():
        status.update(elapsed_s=round(time.perf_counter()-began,3),heartbeat_ms=stats(beats),paint_ms=stats(paints),memory_samples=rss_samples)
        (out/'resultado.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf8')
    def shutdown():
        window.mapa.detener()
        publish();window.grab().save(str(out/'interfaz.png'))
        window.close();app.quit()
    def loaded():
        nonlocal load_done,finish_at
        status['load_seconds']=round(time.perf_counter()-began,3)
        status['rows']={kind:len(getattr(window,kind)) for kind in ('nav_rows','ais_rows','event_rows')}
        status['vessels']=len(window.vessels)
        status['cache_hits']=[r.cache_hit for r in window.resultados]
        status['map']=window.mapa.nombre_fondo()
        status['map_pixels']=[window.mapa.width(),window.mapa.height()]
        status['window_pixels']=[window.width(),window.height()]
        load_done=True
        window.panel_escala._seguir_reproducir()
        window.barra_replay.combo_velocidad.setCurrentIndex(window.barra_replay.combo_velocidad.findData(1))
        selected=window.mapa.pista_seguida()
        status['selected']=selected.nombre if selected else None
        status['initial_time']=str(window.mapa.t_actual)
        finish_at=time.perf_counter()+request.get('duration',15)
        status['run_duration_s']=request.get('duration',15)
        # Captura de vista general y prueba de filtros sólo al solicitarlo.
        if request.get('all_ships'):
            window.panel_buques.btn_todas.click()
        window.grab().save(str(out/'interfaz_cargada.png'))
        publish()
    def tick():
        nonlocal last,last_publish
        now=time.perf_counter();beats.append((now-last)*1000);last=now
        if window.worker is None and window.resultados and not load_done: loaded()
        if now-last_publish>2:
            memory=memoria.rss();rss_samples.append([round(now-began,2),memory])
            status['rss_peak_bytes']=max(status['rss_peak_bytes'],memory)
            status['state']=window.lbl_estado.text();publish();last_publish=now
        if load_done and now>=finish_at:
            visible={p.clave for p in window.escena.pistas if len(p)}
            status['visible_vessels']=len(visible)
            status['filter_pending']=window._filtro_worker is not None or window._filtro_pendiente is not None
            if request.get('all_ships'):
                expected={k for k,n in window.sesion_ram.position_counts.items() if n>0}
                status['expected_visible_vessels']=len(expected)
                status['all_ships_loaded']=expected.issubset(visible) and not status['filter_pending']
                if not status['all_ships_loaded']:
                    status['errors'].append('La selección de todas las embarcaciones no terminó correctamente.')
            status['final_time']=str(window.mapa.t_actual)
            status['playing']=window.mapa.reproduciendo()
            status['tile_reads']=window.mapa._mapa_incluido.tile_reads
            status['map_compositions']=window.mapa._mapa_incluido.composiciones
            status['completed']=True;shutdown()
        elif now-began>request.get('timeout',600):
            status['errors'].append('Tiempo límite de la prueba');shutdown()
    def start():
        try:
            window.zona_archivos.agregar(request['paths']);window.procesar()
        except Exception:
            status['errors'].append(traceback.format_exc());shutdown()
    def error(etype,value,tb):
        status['errors'].append(''.join(traceback.format_exception(etype,value,tb)))
        publish();shutdown()
    sys.excepthook=error
    timer=QtCore.QTimer();timer.setTimerType(QtCore.Qt.PreciseTimer);timer.timeout.connect(tick);timer.start(20)
    QtCore.QTimer.singleShot(100,start)
    app.exec()
    print(json.dumps({k:v for k,v in status.items() if k!='memory_samples'},ensure_ascii=False),flush=True)
    return 0 if status.get('completed') and not status['errors'] else 1
