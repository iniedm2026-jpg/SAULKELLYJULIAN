"""Una sola consulta activa y la ultima pendiente; se descartan consultas viejas."""
from PySide6 import QtCore
import traceback


class WorkerFiltro(QtCore.QThread):
    listo = QtCore.Signal(int,object,bool)
    fallo = QtCore.Signal(int,str)

    def __init__(self,session,generation,criteria,sources,adjustment,reframe,padre=None):
        super().__init__(padre)
        self.session,self.generation,self.criteria = session,generation,criteria
        self.sources,self.adjustment,self.reframe = sources,adjustment,reframe

    def run(self):
        try:
            def cancel():
                if self.isInterruptionRequested():
                    raise InterruptedError()
            data = self.session.seleccionar(self.criteria,self.sources,cancel,self.adjustment)
            cancel()
            self.listo.emit(self.generation,data,self.reframe)
        except InterruptedError:
            pass
        except Exception:
            self.fallo.emit(self.generation,traceback.format_exc())
