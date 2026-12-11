"""El parser corre en otro proceso; la ventana no compite con su GIL."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import traceback
from PySide6 import QtCore
from processing.ram import ResultadoIndexado
from processing.sesion import preparar_ram


class WorkerProceso(QtCore.QThread):
    progreso = QtCore.Signal(int,str)
    archivo_iniciado = QtCore.Signal(str,int,int)
    terminado = QtCore.Signal(list)
    fallo = QtCore.Signal(str)
    cancelado = QtCore.Signal()
    aviso = QtCore.Signal(str)

    def __init__(self,rutas,opciones,padre=None):
        super().__init__(padre)
        self.rutas,self.opciones = list(rutas),opciones
        self._cancelar = False
        self.preparado = None

    def cancelar(self):
        self._cancelar = True

    def run(self):
        process = None
        try:
            with tempfile.TemporaryDirectory(prefix='SafePilot-job-') as temp:
                job = Path(temp)
                request = job/'request.json'
                request.write_text(json.dumps(dict(paths=self.rutas,options=vars(self.opciones))),encoding='utf-8')
                command = [sys.executable]
                if not getattr(sys,'frozen',False):
                    command.append(str(Path(__file__).resolve().parents[2]/'main.py'))
                command += ['--indexar',str(request)]
                with (job/'stderr.txt').open('w',encoding='utf-8') as errors:
                    process = subprocess.Popen(command,stdout=subprocess.DEVNULL,stderr=errors,
                        creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
                    last_file,last_state,cancel_time = None,None,None
                    state = {}
                    while process.poll() is None:
                        if self._cancelar:
                            (job/'cancel').touch(exist_ok=True)
                            cancel_time = cancel_time or time.monotonic()
                            if time.monotonic()-cancel_time>3:
                                process.terminate()
                        try:
                            state = json.loads((job/'state.json').read_text(encoding='utf-8'))
                        except (OSError,ValueError):
                            pass
                        if state.get('file')!=last_file and state.get('file'):
                            self.archivo_iniciado.emit(os.path.basename(state['file']),state['file_index'],state['file_total'])
                            last_file = state['file']
                        progress = (state.get('percentage',0),state.get('text','Preparando...'))
                        if progress != last_state:
                            self.progreso.emit(*progress)
                            last_state = progress
                        self.msleep(80)
                    process.wait()
                if self._cancelar:
                    self.cancelado.emit()
                    return
                try:
                    state = json.loads((job/'state.json').read_text(encoding='utf-8'))
                except (OSError,ValueError):
                    raise RuntimeError((job/'stderr.txt').read_text(encoding='utf-8') or 'El proceso de analisis termino sin resultados.')
                if state.get('error'):
                    raise RuntimeError(state['error'])
                results = [ResultadoIndexado(x['db'],x['path'],x['cache_hit']) for x in state['results']]
                for message in state.get('warnings',[]):
                    self.aviso.emit(message)
                for result in results:
                    for message in result.warnings:
                        self.aviso.emit(message)
                def cancel():
                    if self._cancelar:
                        raise InterruptedError()
                self.progreso.emit(99,'Preparando los 3 buques con mas datos...')
                self.preparado = preparar_ram(results,cancel)
                self.progreso.emit(100,'Listo')
                self.terminado.emit(results)
        except InterruptedError:
            self.cancelado.emit()
        except Exception:
            self.fallo.emit(traceback.format_exc())
        finally:
            if process is not None and process.poll() is None:
                process.terminate()
                process.wait(timeout=5)
