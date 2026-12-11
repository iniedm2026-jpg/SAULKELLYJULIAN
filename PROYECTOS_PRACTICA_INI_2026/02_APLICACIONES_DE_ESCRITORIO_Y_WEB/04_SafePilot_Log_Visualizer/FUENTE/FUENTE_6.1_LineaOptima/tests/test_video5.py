import json, os, sys, time
from pathlib import Path
from datetime import datetime, timedelta
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from PySide6 import QtCore, QtWidgets
from mapview.pistas import Pista, Escena, ORIGEN_AIS
from mapview.mapa_incluido import NOMBRE
from video.generador import Ajustes, GeneradorVideo
app = QtWidgets.QApplication([])
t = datetime(2026, 9, 26, 12)
p = Pista({'MMSI':'123456789','Vessel_Name':'Prueba'}, ORIGEN_AIS, '#2a78d6', (), 0)
for k in range(21):
    p.agregar(9.1 + k * .0001, -79.7 + k * .0001,
              {'Timestamp_Local':(t+timedelta(seconds=k*.1)).isoformat(), 'SOG_kn':10, 'COG_deg':45},
              t+timedelta(seconds=k*.1), ORIGEN_AIS)
aj = Ajustes()
aj.destino = str(root / 'video5.mp4')
aj.t_inicio, aj.t_fin = t, t+timedelta(seconds=2)
aj.ancho, aj.alto, aj.fps, aj.velocidad = 640, 360, 10, 1
aj.fondo = NOMBRE
aj.mostrar_logo = False
g = GeneradorVideo(Escena([p], []), aj)
result = {'expected_frames':20, 'offline_map':NOMBRE}
g.fallo.connect(lambda msg:(result.update(error=msg), app.quit()))
g.terminado.connect(lambda path:(result.update(video=path, bytes=Path(path).stat().st_size), app.quit()))
started=time.perf_counter()
g.start()
QtCore.QTimer.singleShot(45000, lambda:(result.update(error='timeout'),g.cancelar(),app.quit()))
app.exec()
g.wait(5000)
result['elapsed_s']=round(time.perf_counter()-started,4)
(root/'video5_results.json').write_text(json.dumps(result,indent=2), encoding='utf-8')
print(json.dumps(result), flush=True)
assert 'error' not in result and result['bytes']>1000
