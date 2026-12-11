"""Una fuente estable y una representación física por MMSI."""


def serie(pista):
    base = pista.fuente, pista.feed, pista.origen
    return (*base,pista.archivo) if pista.archivo else base


def prioridad(pista):
    return (pista.fuente == 'PPU', pista.feed == 'ESG',
            pista.origen == 'propio', pista.feed == 'NMEA', len(pista))


def elegir(pistas, preferida=None):
    candidatas = [p for p in pistas if len(p)]
    if preferida is not None:
        coincidentes = [p for p in candidatas if serie(p) == tuple(preferida)]
        if coincidentes:
            candidatas = coincidentes
    return max(candidatas, key=prioridad, default=None)


def pistas_unicas(escena, preferidas=None):
    grupos = {}
    for pista in escena.pistas:
        if len(pista):
            grupos.setdefault(pista.clave, []).append(pista)
    preferidas = preferidas or {}
    return [elegir(grupo, preferidas.get(clave)) for clave, grupo in grupos.items()]


def rango(escena, preferidas=None):
    pistas = pistas_unicas(escena,preferidas)
    if not pistas:
        return None,None
    return min(p.momentos[0] for p in pistas),max(p.momentos[-1] for p in pistas)
