"""Correspondencias explícitas por buque, archivo e instante; sin filas inventadas."""
import bisect
from mapview.pistas import a_momento
from mapview.representacion import prioridad


def muestra_relacionada(escena, sel, tipo):
    fila = sel.fila
    if fila is None:
        return None, 'No hay una muestra seleccionada.'
    instante = a_momento(sel.instante_mapa or sel.instante)
    propio = sel.pista.origen == 'propio' if sel.pista is not None else fila.get('Row_Index') is not None
    principal = 'nav' if propio else 'ais'
    if tipo == principal:
        return fila, 'Muestra seleccionada · %s/%s · Registro %s' % (sel.fuente or '',sel.feed or '',sel.instante)
    if instante is None:
        return None, 'La muestra no tiene un instante válido.'
    archivo = fila.get('File_Name')
    if tipo == 'eventos':
        eventos = escena.eventos_en(instante,sel.mmsi,antes=5,despues=5)
        eventos = [e for e in eventos if e.get('File_Name') == archivo]
        exactos = [e for e in eventos if fila.get('Line_No') is not None and e.get('Line_No') == fila.get('Line_No')]
        if exactos:
            return exactos[0], 'Mensaje de origen · Línea %s' % fila['Line_No']
        if eventos:
            elegido = min(eventos,key=lambda e:abs((a_momento(e.get('Timestamp_Local'))-instante).total_seconds()))
            diferencia = (a_momento(elegido.get('Timestamp_Local'))-instante).total_seconds()
            return elegido, 'Evento próximo del mismo buque y archivo (%+.3f s) · %s' % (diferencia,elegido.get('Timestamp_Local'))
        return None, 'No hay eventos de este buque y archivo a menos de 5 s del instante.'
    origen = 'propio' if tipo == 'nav' else 'ais'
    candidatas = []
    for pista in escena.pistas:
        if pista.clave != sel.mmsi or pista.origen != origen:
            continue
        i = bisect.bisect_left(pista.momentos,instante)
        for j in (i-1,i):
            if 0 <= j < len(pista):
                row = pista.filas[j]
                diferencia = (pista.momentos[j]-instante).total_seconds()
                if row.get('File_Name') == archivo and abs(diferencia) <= 120:
                    candidatas.append((abs(diferencia),prioridad(pista),diferencia,row))
    if candidatas:
        mejor = min(candidatas,key=lambda x:(x[0],tuple(-int(v) for v in x[1])))
        row = mejor[3]
        return row, 'Muestra próxima del mismo buque y archivo (%+.3f s) · %s/%s · %s' % (
            mejor[2],row.get('Fuente') or '',row.get('Feed') or '',row.get('Timestamp_Local'))
    return None, 'No hay muestras de %s de este MMSI y archivo a menos de 120 s del instante.' % ('navegación' if tipo == 'nav' else 'tráfico')
