"""Exportacion fuera del hilo de la ventana; publica CSV completos al terminar."""
from pathlib import Path
import os,tempfile,traceback
from PySide6 import QtCore
from processing.export import export_all,write_csv


class WorkerExportacion(QtCore.QThread):
    listo=QtCore.Signal(list)
    fallo=QtCore.Signal(str)
    cancelado=QtCore.Signal()

    def __init__(self,folder,resultados=(),prefix=None,one_file=True,jobs=None,padre=None):
        super().__init__(padre)
        self.folder,self.resultados=folder,resultados
        self.prefix,self.one_file,self.jobs=prefix,one_file,jobs

    def _rows(self,rows):
        for i,row in enumerate(rows):
            if i%1024==0 and self.isInterruptionRequested():
                raise InterruptedError()
            yield row

    def run(self):
        try:
            directory=Path(self.folder).resolve()
            directory.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(prefix='SafePilot-export-',dir=directory) as temp:
                if self.jobs is not None:
                    paths=[write_csv(str(Path(temp)/name),cols,self._rows(rows)) for name,cols,rows in self.jobs]
                else:
                    owner=self
                    class ResultView:
                        def __init__(self,result):
                            self.result=result
                        def __getattr__(self,key):
                            value=getattr(self.result,key)
                            return owner._rows(value) if key in ('navigation','ais','events') else value
                    paths=export_all([ResultView(r) for r in self.resultados],temp,self.prefix,self.one_file)
                if self.isInterruptionRequested():
                    raise InterruptedError()
                outputs=[]
                for path in paths:
                    target=directory/Path(path).name
                    os.replace(path,target)
                    outputs.append(str(target))
            self.listo.emit(outputs)
        except InterruptedError:
            self.cancelado.emit()
        except Exception:
            self.fallo.emit(traceback.format_exc())
