"""Localiza muestras por clave; la bitácora diferida se consulta por bloques."""
from .seleccion import clave_de


class IndiceFilas:
    def __init__(self, filas):
        self.filas = filas
        self.indice = None
        self.hijos = {}

    def buscar(self, fila):
        if hasattr(self.filas, 'grupos'):
            base = 0
            for grupo in self.filas.grupos:
                hijo = self.hijos.setdefault(id(grupo), IndiceFilas(grupo))
                posicion = hijo.buscar(fila)
                if posicion >= 0:
                    return base + posicion
                base += len(grupo)
            return -1
        if hasattr(self.filas, 'session') and hasattr(self.filas, 'keys'):
            return self._evento_diferido(fila)
        if self.indice is None:
            self.indice = {}
            for i, row in enumerate(self.filas):
                clave = clave_de(row)
                if clave is not None:
                    self.indice.setdefault(clave, i)
        return self.indice.get(clave_de(fila), -1)

    def _evento_diferido(self, fila):
        from processing.ram import ResultadoIndexado, BLOCK
        base = 0
        for resultado in self.filas.session.resultados:
            for clave in sorted(self.filas.keys):
                if isinstance(resultado, ResultadoIndexado):
                    cantidad = resultado.header['row_counts']['events'].get(clave, 0)
                    if (str(fila.get('MMSI') or '') == clave
                            and fila.get('File_Name') == resultado.file_name
                            and fila.get('Line_No') is not None):
                        # Los eventos conservan el orden de líneas del archivo.
                        # Se decodifican unos pocos bloques, nunca toda la bitácora.
                        objetivo = int(fila['Line_No'])
                        lo, hi = 0, (cantidad + BLOCK - 1) // BLOCK - 1
                        while lo <= hi:
                            mid = (lo + hi) // 2
                            inicio = mid * BLOCK
                            rows = resultado.rango_buque('events',clave,inicio,min(cantidad,inicio+BLOCK))
                            if not rows:
                                break
                            if objetivo < int(rows[0]['Line_No']):
                                hi = mid - 1
                            elif objetivo > int(rows[-1]['Line_No']):
                                lo = mid + 1
                            else:
                                for i, row in enumerate(rows):
                                    if clave_de(row) == clave_de(fila):
                                        return base + inicio + i
                                break
                else:
                    rows = self.filas.session.memory_groups[id(resultado),'events'].get(clave,())
                    cantidad = len(rows)
                    hijo = self.hijos.setdefault(id(rows), IndiceFilas(rows))
                    posicion = hijo.buscar(fila)
                    if posicion >= 0:
                        return base + posicion
                base += cantidad
        return -1
