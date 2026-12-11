# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Lectura incremental de un registro de SafePilot.

POR QUE NO SE REUTILIZA EL LECTOR ANTERIOR
------------------------------------------
processing/parser.py sigue ahi y sigue produciendo los mismos CSV: no se ha
tocado. Pero construye un diccionario por fila, y con los transitos nuevos eso
no se sostiene:

    registro antiguo de referencia .....  10.6 MB
    CSCL LONG BEACH ................... 306.1 MB
    JAG AANCHAL ....................... 620.4 MB

A 10 MB/s y con un diccionario por muestra, JAG AANCHAL tardaba mas de un
minuto y se comia varios gigabytes. Este modulo recorre el archivo una sola
vez, en binario, y deja la telemetria en arrays nativos (processing/
telemetria.Serie), que ocupan unas decenas de bytes por muestra.

La bitacora NO se materializa. Se guarda un indice -instante, numero de linea
y tipo- y el texto se lee del archivo cuando hace falta enseñarlo. Un transito
de cuatro horas tiene mas de un millon de lineas de bitacora; construirlas
todas en memoria para enseñar cincuenta en pantalla no tiene sentido.

IDENTIDAD Y PROCEDENCIA
-----------------------
Cada muestra guarda el numero de linea del archivo del que salio. Archivo mas
linea es el IDENTIFICADOR ESTABLE que enlaza mapa, tabla y bitacora. No se usa
el indice de la tabla, que cambia al filtrar, ni la marca de tiempo, que se
repite.

Las series se separan por buque, por fuente Y POR FEED desde el primer
momento. Una posicion de PPU y una de AIS del mismo buque no entran nunca en
la misma serie. Tampoco se juntan dos feeds distintos de la misma fuente: el
buque propio llega por NMEA -el GNSS del propio equipo- y por ESG -ese mismo
dato redistribuido-, y aunque los dos son PPU, son dos mediciones con tiempos
distintos. Alternarlas produce exactamente el zigzag que se queria corregir.

CANCELACION
-----------
cargar() consulta 'cancelado' cada bloque. Una carga abandonada deja de leer
enseguida y no puede pisar el resultado de una carga posterior: quien llama
compara el identificador de peticion que devuelve el Resultado.
"""

import array
import io
import os
import re
import time
from datetime import datetime, timedelta, timezone

from . import mqtt as mod_mqtt
from . import nmea as mod_nmea
from . import telemetria as mod_tel

# Cada cuantas lineas se avisa del avance y se mira si hay que cancelar.
BLOQUE = 200000

_HORA_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2}):(\d{2})"
                       r"(?:\.(\d+))?Z?$")


class Opciones(object):
    """Que se lee y con que limites."""

    __slots__ = ("limites", "incluir_ppu", "incluir_ais", "indexar_bitacora",
                 "huso_horario_h")

    def __init__(self, **kw):
        self.limites = kw.get("limites") or mod_tel.Limites()
        self.incluir_ppu = kw.get("incluir_ppu", True)
        self.incluir_ais = kw.get("incluir_ais", True)
        self.indexar_bitacora = kw.get("indexar_bitacora", True)
        # Los registros marcan la hora en UTC; el Canal trabaja en UTC-5.
        self.huso_horario_h = kw.get("huso_horario_h", -5.0)


class Bitacora(object):
    """
    Indice de la bitacora. El texto se lee del archivo cuando se pide.

    Guardar mas de un millon de cadenas para enseñar unas decenas en pantalla
    no aporta nada y multiplica la memoria.
    """

    def __init__(self, archivo=""):
        self.archivo = archivo
        self.t = array.array("d")
        self.linea = array.array("l")
        self.desplazamiento = array.array("q")
        # El tipo se guarda como indice a una tabla corta. Un transito tiene
        # mas de un millon de lineas; una cadena por linea costaria decenas de
        # megabytes para repetir cuatro palabras.
        self.tipo_codigo = array.array("b")
        self.tipos = []

    def __len__(self):
        return len(self.t)

    def agregar(self, t, linea, desplazamiento, tipo):
        self.t.append(t)
        self.linea.append(linea)
        self.desplazamiento.append(desplazamiento)
        try:
            c = self.tipos.index(tipo)
        except ValueError:
            self.tipos.append(tipo)
            c = len(self.tipos) - 1
        self.tipo_codigo.append(c)

    def tipo(self, i):
        if 0 <= i < len(self.tipo_codigo):
            return self.tipos[self.tipo_codigo[i]]
        return ""

    def texto(self, i):
        """Linea original tal cual esta en el archivo."""
        if not (0 <= i < len(self.t)) or not self.archivo:
            return ""
        try:
            with io.open(self.archivo, "rb") as fh:
                fh.seek(self.desplazamiento[i])
                return fh.readline().decode("latin-1").rstrip("\r\n")
        except (OSError, ValueError):
            return ""

    def textos(self, indices):
        """Varias lineas de una sola apertura del archivo."""
        salida = {}
        if not self.archivo:
            return salida
        try:
            with io.open(self.archivo, "rb") as fh:
                for i in indices:
                    if 0 <= i < len(self.t):
                        fh.seek(self.desplazamiento[i])
                        salida[i] = fh.readline().decode("latin-1").rstrip("\r\n")
        except (OSError, ValueError):
            pass
        return salida


class Resultado(object):
    """Todo lo que produce una carga."""

    def __init__(self, archivo="", peticion=0):
        self.archivo = archivo
        self.peticion = peticion
        self.series = []
        self.buques = {}          # clave MMSI -> ficha
        self.bitacora = Bitacora(archivo)
        self.informe = None
        self.propio = None        # MMSI del buque del transito
        self.segundos = 0.0
        self.lineas = 0
        self.cancelado = False
        self.t_min = None
        self.t_max = None
        self.avisos = []

    def series_de(self, fuentes=None, claves=None):
        """Series que pasan el filtro de fuente y de embarcacion."""
        salida = []
        for s in self.series:
            if fuentes is not None and s.fuente not in fuentes:
                continue
            if claves is not None and s.clave not in claves:
                continue
            salida.append(s)
        return salida


def _a_epoch(iso):
    """Instante ISO-8601 en UTC a segundos epoch, o None."""
    if not iso:
        return None
    m = _HORA_ISO.match(iso.strip())
    if not m:
        return None
    try:
        frac = m.group(7) or "0"
        micro = int((frac + "000000")[:6])
        d = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)),
                     int(m.group(4)), int(m.group(5)), int(m.group(6)),
                     micro, tzinfo=timezone.utc)
    except ValueError:
        return None
    return d.timestamp()


class _Acumulador(object):
    """Va montando las series conforme se lee, sin volver a recorrer nada."""

    def __init__(self, archivo, opciones):
        self.archivo = archivo
        self.op = opciones
        self.series = {}
        self.buques = {}
        self.reensamblador = mod_nmea.ReensambladorAIS()
        # ultimos valores del equipo de a bordo, para completar la posicion
        self.ult_hdt = None
        self.ult_rot = None
        self.ult_cog = None
        self.ult_sog = None

    def serie(self, clave, mmsi, nombre, fuente, feed):
        # La clave lleva TAMBIEN el feed. PPU llega por dos caminos -el GNSS
        # del propio equipo por NMEA y el mismo dato redistribuido por ESG- y
        # son dos mediciones distintas. Mezclarlas en una sola serie produce
        # justo el zigzag que se quiere evitar, aunque las dos sean PPU.
        k = (clave, fuente, feed)
        s = self.series.get(k)
        if s is None:
            s = mod_tel.Serie(clave, mmsi, nombre, fuente, feed,
                              archivo=self.archivo)
            self.series[k] = s
        elif nombre and not s.nombre:
            s.nombre = nombre
        return s

    def ficha(self, mmsi, nombre=None, fuente=None):
        from . import buques as mod_buques
        clave = mod_buques.clave(mmsi)
        if clave is None:
            return None, None
        f = self.buques.get(clave)
        if f is None:
            f = {"MMSI": str(mmsi), "Vessel_Name": nombre or "",
                 "Fuentes": set()}
            self.buques[clave] = f
        if nombre and not f.get("Vessel_Name"):
            f["Vessel_Name"] = nombre
        if fuente:
            f["Fuentes"].add(fuente)
        return clave, f


def cargar(ruta, opciones=None, progreso=None, cancelado=None, peticion=0):
    """
    Lee un registro entero y devuelve un Resultado.

    progreso(bytes_leidos, bytes_totales, mensaje) se llama cada bloque.
    cancelado() se consulta cada bloque; si devuelve verdad, se para.
    """
    from . import buques as mod_buques
    op = opciones or Opciones()
    res = Resultado(ruta, peticion)
    acc = _Acumulador(ruta, op)
    t0 = time.time()
    total = os.path.getsize(ruta) if os.path.isfile(ruta) else 0
    leidos = 0
    n = 0

    with io.open(ruta, "rb") as fh:
        while True:
            desplazamiento = fh.tell()
            cruda = fh.readline()
            if not cruda:
                break
            n += 1
            leidos += len(cruda)

            if n % BLOQUE == 0:
                if cancelado is not None and cancelado():
                    res.cancelado = True
                    break
                if progreso is not None:
                    progreso(leidos, total, u"Leyendo %s…" % os.path.basename(ruta))

            if cruda.startswith(b"#MQTTMsg"):
                _mqtt(acc, cruda, n, op, res)
                if op.indexar_bitacora:
                    _evento(res, cruda, n, desplazamiento, "MQTT")
            elif cruda.startswith(b"#NetMsg"):
                _netmsg(acc, cruda, n, op)
                if op.indexar_bitacora:
                    _evento(res, cruda, n, desplazamiento, "Red")
            elif cruda.startswith(b"#OwnVes"):
                _ownves(acc, cruda, res)
                if op.indexar_bitacora:
                    _evento(res, cruda, n, desplazamiento, "Buque")
            elif cruda.startswith(b"#"):
                if op.indexar_bitacora:
                    _evento(res, cruda, n, desplazamiento, "Evento")

    res.lineas = n
    series = list(acc.series.values())
    res.series, res.informe = mod_tel.procesar(series, op.limites)
    res.buques = acc.buques
    for f in res.buques.values():
        f["Fuentes"] = sorted(f.get("Fuentes") or ())
    # rango temporal
    for s in res.series:
        if len(s):
            res.t_min = s.t[0] if res.t_min is None else min(res.t_min, s.t[0])
            res.t_max = s.t[-1] if res.t_max is None else max(res.t_max, s.t[-1])
    res.segundos = time.time() - t0
    if progreso is not None:
        progreso(total, total, u"Listo")
    return res


def _evento(res, cruda, linea, desplazamiento, tipo):
    try:
        cuerpo = cruda.decode("latin-1").split(":", 1)
    except Exception:                                      # noqa: BLE001
        return
    if len(cuerpo) < 2:
        return
    t = cuerpo[1].split("|", 1)[0]
    try:
        seg = int(t) / 1000.0
    except ValueError:
        return
    res.bitacora.agregar(seg, linea, desplazamiento, tipo)


def _ownves(acc, cruda, res):
    from . import parser as mod_parser
    try:
        v = cruda.decode("latin-1").strip().split(":", 1)[1].split("|")
    except (IndexError, UnicodeDecodeError):
        return
    if len(v) < 6 or not v[1] or v[1] == "0":
        return
    clave, ficha = acc.ficha(v[1], (v[3] or "").strip() or None, None)
    if ficha is None:
        return
    ficha["Source"] = "Buque propio"
    res.propio = clave
    nombres = ["time", "mmsi", "imo", "name", "callId", "length", "width",
               "bridgeOffset", "alignmentPoint", "lengthOffset", "widthOffset",
               "headingOffset", "draught", "hdgAdjustment", "lengthOffsetAIS",
               "widthOffsetAIS", "lengthOffsetGPS", "widthOffsetOriginGPS",
               "widthOffsetGPS", "headingOffsetGPS", "keelOffset",
               "vesselShapeType"]
    d = dict(zip(nombres, v))

    def num(x):
        try:
            f = float(x)
        except (TypeError, ValueError):
            return None
        return None if f != f else f

    for destino, origen in (("Length_m", "length"), ("Beam_m", "width"),
                            ("Draft_m", "draught"),
                            ("Heading_Offset_deg", "headingOffset"),
                            ("Length_Offset_m", "lengthOffset"),
                            ("Width_Offset_m", "widthOffset")):
        val = num(d.get(origen))
        if val is not None:
            ficha[destino] = val
    if d.get("imo") and d["imo"] != "0":
        ficha.setdefault("IMO", d["imo"])
    # dimensiones desde la antena, con la convencion ya comprobada
    try:
        dims = mod_parser.dimensiones_buque_propio(ficha)
    except Exception:                                      # noqa: BLE001
        dims = None
    if dims:
        ficha.update(dims)


def _mqtt(acc, cruda, linea, op, res):
    # La linea se analiza UNA vez y se reparte segun el feed.
    partes = mod_mqtt.partir(cruda.decode("latin-1"))
    if partes is None:
        return
    t_ms, topico, payload = partes
    fuente, feed = mod_mqtt.clasificar(topico)
    if feed == mod_mqtt.FEED_AIS:
        if op.incluir_ais:
            sent = (payload or "").strip()
            if sent[:1] in ("!", "$"):
                _ais(acc, sent, linea, t_ms / 1000.0)
        return
    m = mod_mqtt.decodificar_partido(partes)
    if not m:
        return
    fuente = m["Fuente"]
    if fuente == mod_mqtt.FUENTE_PPU and not op.incluir_ppu:
        return
    if fuente == mod_mqtt.FUENTE_AIS and not op.incluir_ais:
        return
    clave, ficha = acc.ficha(m.get("MMSI"), m.get("Vessel_Name"), fuente)
    if clave is None:
        return
    for k in ("Dim_Bow_m", "Dim_Stern_m", "Dim_Port_m", "Dim_Starboard_m",
              "Length_m", "Beam_m", "Draft_m", "IMO"):
        if m.get(k) is not None and ficha.get(k) is None:
            ficha[k] = m[k]
    if m.get("Dim_Bow_m") is not None and not ficha.get("Dim_Source"):
        ficha["Dim_Source"] = u"SafePilot %s" % m["Feed"]
    if ficha.get("Length_m") is None and m.get("Dim_Bow_m") is not None:
        ficha["Length_m"] = round(m["Dim_Bow_m"] + m["Dim_Stern_m"], 2)
        ficha["Beam_m"] = round(m["Dim_Port_m"] + m["Dim_Starboard_m"], 2)

    # La hora propia del mensaje manda sobre la de recepcion del MQTT.
    t = _a_epoch(m.get("Instante_ISO"))
    if t is None:
        t = m["Epoch_ms"] / 1000.0
    s = acc.serie(clave, m.get("MMSI"), m.get("Vessel_Name"), fuente, m["Feed"])
    s.agregar(t, m["Latitude"], m["Longitude"], m.get("SOG_kn"),
              m.get("COG_deg"), m.get("Heading_deg"), m.get("ROT_deg_min"),
              linea)


def _ms(texto):
    try:
        return int(texto.split(":", 1)[1].split("|", 1)[0]) / 1000.0
    except (IndexError, ValueError):
        return 0.0


def _netmsg(acc, cruda, linea, op):
    texto = cruda.decode("latin-1")
    try:
        carga = texto.split("|", 4)[4].strip()
    except IndexError:
        return
    if not carga or carga[0] not in ("$", "!"):
        return
    t = _ms(texto)
    if carga[0] == "!":
        if op.incluir_ais:
            _ais(acc, carga, linea, t)
        return
    if not op.incluir_ppu:
        return
    tipo = carga[3:6]
    campos = carga.split(",")
    if tipo == "HDT":
        acc.ult_hdt = _f(campos, 1)
    elif tipo == "ROT":
        acc.ult_rot = _f(campos, 1)
    elif tipo == "VTG":
        acc.ult_cog = _f(campos, 1)
        acc.ult_sog = _f(campos, 5)
    elif tipo == "GGA":
        lat = mod_nmea.nmea_to_decimal(_s(campos, 2), _s(campos, 3))
        lon = mod_nmea.nmea_to_decimal(_s(campos, 4), _s(campos, 5))
        if lat is None or lon is None:
            return
        clave = None
        for k, f in acc.buques.items():
            if f.get("Source") == "Buque propio":
                clave = k
                break
        if clave is None:
            return
        s = acc.serie(clave, acc.buques[clave].get("MMSI"),
                      acc.buques[clave].get("Vessel_Name"),
                      mod_mqtt.FUENTE_PPU, mod_mqtt.FEED_NMEA)
        s.agregar(t, lat, lon, acc.ult_sog, acc.ult_cog, acc.ult_hdt,
                  acc.ult_rot, linea)


def _ais(acc, sentencia, linea, t):
    # ReensambladorAIS.agregar() ya devuelve el mensaje DECODIFICADO cuando
    # esta completo; los tipo 5, que traen nombre y dimensiones, siempre
    # llegan en dos fragmentos.
    try:
        d = acc.reensamblador.agregar(sentencia)
    except Exception:                                      # noqa: BLE001
        return
    if not d or d.get("Multifragmento"):
        return
    mmsi = d.get("MMSI")
    if not mmsi:
        return
    clave, ficha = acc.ficha(mmsi, d.get("Vessel_Name"), mod_mqtt.FUENTE_AIS)
    if clave is None:
        return
    for k in ("Dim_Bow_m", "Dim_Stern_m", "Dim_Port_m", "Dim_Starboard_m",
              "IMO", "Call_Sign", "Vessel_Type"):
        if d.get(k) is not None and ficha.get(k) is None:
            ficha[k] = d[k]
    if d.get("Dim_Bow_m") is not None and not ficha.get("Dim_Source"):
        ficha["Dim_Source"] = "AIS"
    lat, lon = d.get("Latitude"), d.get("Longitude")
    if lat is None or lon is None:
        return
    s = acc.serie(clave, mmsi, d.get("Vessel_Name"), mod_mqtt.FUENTE_AIS,
                  mod_mqtt.FEED_AIS)
    s.agregar(t, lat, lon, d.get("SOG_kn"), d.get("COG_deg"),
              d.get("Heading_deg"), d.get("ROT_deg_min"), linea)


def _f(campos, i):
    try:
        return float(campos[i])
    except (IndexError, ValueError):
        return None


def _s(campos, i):
    try:
        return campos[i]
    except IndexError:
        return ""
