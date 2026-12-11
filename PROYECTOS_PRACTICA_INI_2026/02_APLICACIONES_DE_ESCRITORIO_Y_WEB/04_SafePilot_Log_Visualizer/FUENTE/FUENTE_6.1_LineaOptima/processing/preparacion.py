"""Preparacion de datos sin acceso a widgets, ejecutable en segundo plano."""
from mapview import pistas
from . import buques


def combinar_buques(resultados):
    union = {}
    for resultado in resultados:
        for clave, ficha in resultado.vessels.items():
            previa = union.get(clave)
            if previa is None:
                union[clave] = dict(ficha)
                continue
            previa['Positions'] = (previa.get('Positions') or 0) + (ficha.get('Positions') or 0)
            for campo, valor in ficha.items():
                if valor not in (None, '') and previa.get(campo) in (None, ''):
                    previa[campo] = valor
            if ficha.get('Source') == 'Buque propio':
                previa['Source'] = 'Buque propio'
    buques.asignar_colores(list(union.values()))
    for ficha in union.values():
        ficha['Vessel'] = ficha.get('Vessel') or buques.etiqueta(ficha)
    return union


def preparar(resultados, cancelado=None):
    nav = [f for r in resultados for f in r.navigation]
    ais = [f for r in resultados for f in r.ais]
    eventos = [f for r in resultados for f in r.events]
    registro = combinar_buques(resultados)
    categorias = sorted({e.get('Category') for e in eventos if e.get('Category')})
    minimo = maximo = None
    for fuente in (nav, ais):
        for i, fila in enumerate(fuente):
            if i % 20000 == 0 and cancelado:
                cancelado()
            momento = pistas.a_momento(fila.get('Timestamp_Local'))
            if momento is not None:
                minimo = momento if minimo is None else min(minimo, momento)
                maximo = momento if maximo is None else max(maximo, momento)
    if minimo is None:
        momentos = [pistas.a_momento(f.get('Timestamp_Local'))
                    for fuente in (nav, ais, eventos)
                    for f in (fuente[:1] + fuente[-1:]) if fuente]
        momentos = [m for m in momentos if m is not None]
        if momentos:
            minimo, maximo = min(momentos), max(momentos)
    if cancelado:
        cancelado()
    escena = pistas.Escena(pistas.construir(nav, ais, registro), eventos)
    if cancelado:
        cancelado()
    return {'nav': nav, 'ais': ais, 'events': eventos, 'vessels': registro,
            'categories': categorias, 'range': (minimo, maximo), 'scene': escena}
