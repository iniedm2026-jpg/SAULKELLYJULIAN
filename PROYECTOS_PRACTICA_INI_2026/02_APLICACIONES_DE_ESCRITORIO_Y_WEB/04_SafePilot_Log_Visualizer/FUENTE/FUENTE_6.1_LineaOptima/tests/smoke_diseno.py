import sys,os,json,time
from pathlib import Path
os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PySide6 import QtWidgets,QtCore
from app import theme
from app.main_window import VentanaPrincipal
app=QtWidgets.QApplication([]);theme.aplicar(app)
w=VentanaPrincipal();w.resize(1366,768);w.show()
def finish():
    app.processEvents()
    out=Path(__file__).resolve().parents[2]
    w.grab().save(str(out/'diseno_inicial.png'))
    print(json.dumps({'window':[w.width(),w.height()],'minimum':[w.minimumSizeHint().width(),w.minimumSizeHint().height()],'map':[w.mapa.width(),w.mapa.height()],'provider':w.mapa.nombre_fondo(),'tiles':w.mapa._mapa_incluido.tile_reads},ensure_ascii=False),flush=True)
    w.close();app.quit()
QtCore.QTimer.singleShot(800,finish)
app.exec()
