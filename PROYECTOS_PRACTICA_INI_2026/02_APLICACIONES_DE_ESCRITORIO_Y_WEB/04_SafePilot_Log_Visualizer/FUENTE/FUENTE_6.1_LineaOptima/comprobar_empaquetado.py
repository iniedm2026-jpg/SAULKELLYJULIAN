"""Comprobacion no interactiva del ejecutable y sus dependencias."""
import json
import os
from pathlib import Path
import sys
import time


def ejecutar(destination):
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    t = time.perf_counter()
    from PySide6 import QtCore, QtGui, QtWidgets
    from PIL import Image
    import msgpack
    import orjson
    from app import recursos
    from app.main_window import VentanaPrincipal
    from processing import fondo
    app = QtWidgets.QApplication([])
    for font in ('segoeui.ttf','segoeuib.ttf'):
        QtGui.QFontDatabase.addApplicationFont(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/font))
    w = VentanaPrincipal()
    w.resize(1400, 850)
    w.show()
    app.processEvents()
    picture = w.grab()
    from video import ffmpeg
    result = {'frozen': bool(getattr(sys, 'frozen', False)),
              'startup_inside_python_s': round(time.perf_counter() - t, 3),
              'qt': QtCore.__version__, 'orjson': orjson.__version__,
              'msgpack': msgpack.__version__,
              'logo_exists': os.path.isfile(recursos.logo()),
              'icon_exists': os.path.isfile(recursos.icono()),
              'ffmpeg_exists': os.path.isfile(ffmpeg.ruta_ffmpeg() or ''),
              'offline_default': fondo.solo_local(),
              'window_rendered': not picture.isNull()}
    from mapview import mapa_incluido
    import numpy
    result['numpy'] = numpy.__version__
    result['map_embedded'] = mapa_incluido.disponible() and w.mapa._mapa_incluido is not None
    test_log = os.environ.get('SAFEPILOT_SMOKE_LOG')
    if test_log:
        from app.workers.worker_indexado import WorkerProceso
        from processing.parser import ParseOptions
        paths=json.loads(test_log) if test_log.startswith('[') else [test_log]
        worker=WorkerProceso(paths,ParseOptions(),w)
        w.worker=worker
        start=time.perf_counter()
        stage=[0]
        selected=[set()]
        def failed(message):
            result['error']=message
            worker.cancelar()
            QtCore.QTimer.singleShot(200,app.quit)
        def ready(parsed):
            result['load_s']=round(time.perf_counter()-start,4)
            w._proceso_listo(parsed)
            selected[0]=w.panel_buques.seleccion()
            result['top3']=sorted(selected[0])
            result['initial_unique_ships']=len({p.clave for p in w.escena.pistas})
            result['rows_total']=sum(len(r.navigation)+len(r.ais)+len(r.events) for r in parsed)
            result['cache_hits']=[r.cache_hit for r in parsed]
            w.panel_buques.marcar(set())
            QtCore.QTimer.singleShot(10,poll)
        def poll():
            if w._filtro_worker is not None or w._filtro_pendiente is not None:
                QtCore.QTimer.singleShot(10,poll)
                return
            if stage[0]==0:
                result['none_is_empty']=w.escena.vacia()
                stage[0]=1
                w.panel_buques.marcar({next(iter(selected[0]))})
                w.panel_buques.marcar(selected[0])
                QtCore.QTimer.singleShot(10,poll)
            else:
                result['latest_selection_wins']={p.clave for p in w.escena.pistas}==selected[0]
                from datetime import timedelta
                import math
                from mapview import suavizado
                panel=w.panel_escala
                if panel.combo_seguido.findData('419745000')>=0:
                    panel.combo_seguido.setCurrentIndex(panel.combo_seguido.findData('419745000'))
                pista=w.mapa.pista_seguida()
                trazo=suavizado.vista(pista,w.mapa.opciones.suavizado)
                indice=0
                moving=False
                for i in range(0,len(pista),max(1,len(pista)//500)):
                    j=pista.hasta(pista.momentos[i]+timedelta(seconds=120))
                    if j>i and math.hypot(trazo.mx[j]-trazo.mx[i],trazo.my[j]-trazo.my[i])>300:
                        indice=i
                        moving=True
                        break
                w.mapa.ir_a(pista.momentos[indice])
                panel.barra_replay.combo_velocidad.setCurrentIndex(panel.barra_replay.combo_velocidad.findData(100))
                panel.btn_seguir_reproducir.click()
                initial=(w.mapa.vista.mx,w.mapa.vista.my,w.mapa.t_actual)
                def finish_follow():
                    travelled=math.hypot(w.mapa.vista.mx-initial[0],w.mapa.vista.my-initial[1])
                    advanced=(w.mapa.t_actual-initial[2]).total_seconds()
                    result['follow']={
                        'mmsi':pista.clave,'source':[pista.fuente,pista.feed],
                        'camera_active':w.mapa.seguir,'moving_segment':moving,
                        'camera_travel_m':round(travelled,2),'advanced_s':round(advanced,3),
                        'controls_visible':all(c.isVisible() for c in (panel.chk_seguir,panel.combo_fuente_seguida,panel.btn_seguir_reproducir,panel.btn_centrar))}
                    if not w.mapa.seguir or advanced<=0 or (moving and travelled<=20):
                        result['error']='Follow check failed'
                    w.mapa.detener()
                    result['pause_works']=not w.mapa.reproduciendo()
                    from verificar_concordancia import ejecutar as comprobar_concordancia
                    try:
                        result['concordance'] = comprobar_concordancia(w,destination)
                    except Exception as exc:
                        import traceback
                        result['error'] = 'Concordance check: '+str(exc)
                        result['traceback'] = traceback.format_exc()
                    w.mapa.repaint()
                    w.grab().save(str(Path(destination).with_suffix('.png')))
                    app.quit()
                QtCore.QTimer.singleShot(1800,finish_follow)
        worker.terminado.connect(ready)
        worker.fallo.connect(failed)
        worker.start()
        QtCore.QTimer.singleShot(90000,lambda:failed('timeout'))
        app.exec()
    w.close()
    app.processEvents()
    Path(destination).write_text(json.dumps(result, indent=2), encoding='utf-8')
    return 0 if all(result[k] for k in ('logo_exists', 'icon_exists',
             'ffmpeg_exists', 'offline_default', 'window_rendered','map_embedded')) and 'error' not in result else 1
