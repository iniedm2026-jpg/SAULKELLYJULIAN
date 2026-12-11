# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Parser de logs SafePilot -> tabla de navegación + metadatos + bitácora.

Estructura real del archivo (declarada por el propio log en su cabecera):

    #NetMsg:<epoch_ms>|<ip>|<puerto>|<bytes>|<payload>
    #OwnVes:<epoch_ms>|mmsi|imo|name|callId|length|width|...
    #NTRIPMsgMP:<epoch_ms>|what|mountpoint|isNMEA|latitude|longitude
    #//Event:<epoch_ms>|type

Tres detalles del formato real que obligan a no parsear "a la ligera":

  1. Un payload puede traer VARIAS sentencias pegadas y la última puede venir
     CORTADA a la mitad (el log guarda trozos TCP tal cual). Por eso se trocea
     el payload y se descarta lo incompleto en lugar de usar split("|")[-1].
  2. $HEHDT y $HEROT del mismo segundo llegan ANTES del $GPGGA. Por eso las
     sentencias se asocian por CERCANÍA TEMPORAL a cada $GPGGA y no
     "rellenando la fila en curso".
  3. El archivo puede contener bytes NUL; se lee en binario y se decodifica
     con errors="replace".

Sentencias propietarias ($PTMSL, $PTMSS, $PTMSI, $PTMSD, $PTMST): su
significado no está documentado públicamente. Se registran en la bitácora con
sus campos crudos y NO se interpretan.
{{significado de las sentencias $PTMSx - confirmar con el fabricante de SafePilot}}
"""

import bisect
import os
import re
from datetime import datetime, timedelta, timezone

from . import buques, nmea
from . import mqtt as mod_mqtt

# ---------------------------------------------------------------------------
# Columnas de salida
# ---------------------------------------------------------------------------

# Las 42 columnas acordadas en el documento de referencia, en su orden.
NAV_COLUMNS_BASE = [
    "Vessel_Name", "IMO", "MMSI", "Call_Sign",
    "Length_m", "Beam_m", "Draft_m", "Vessel_Type",
    "Timestamp_Local", "Timestamp_UTC", "Elapsed_Time_s",
    "Latitude", "Longitude", "Altitude_m", "Geoid_Separation_m",
    "SOG_kn", "SOG_kmh", "COG_deg", "Heading_deg", "ROT_deg_min",
    "Distance_From_Previous_m", "Distance_From_Start_m",
    "Acceleration_m_s2", "Heading_Change_deg",
    "Fix_Type", "Satellites_Used", "HDOP", "PDOP", "VDOP",
    "RMS_Error_m", "Latitude_Error_m", "Longitude_Error_m",
    "Heading2A_Status", "Solution_Type", "Receiver_Mode",
    "Heading2A_Heading", "Heading2A_Pitch", "Heading2A_Roll",
    "Heading_StdDev", "Number_Satellites", "Base_Station", "Receiver_ID",
]

# Columnas adicionales: Transit_ID y File_Name los recomienda el propio
# documento para poder apilar todos los tránsitos en una sola tabla de
# Power BI. El resto son diagnósticos que ya venían en el log y se perdían.
NAV_COLUMNS_EXTRA = [
    "Transit_ID", "File_Name", "Row_Index",
    "Fix_Quality_Code", "GSA_Fix_Mode",
    "Age_Diff_Corr_s", "Diff_Station_ID",
    "Heading2A_Baseline_Length_m", "Heading2A_Pitch_StdDev",
    "Data_Completeness_pct",
    # Procedencia. Se anaden al FINAL para no mover ninguna columna previa.
    "Fuente", "Feed",
]

NAV_COLUMNS = ["Transit_ID", "File_Name", "Row_Index"] + NAV_COLUMNS_BASE + [
    c for c in NAV_COLUMNS_EXTRA if c not in ("Transit_ID", "File_Name", "Row_Index")
]

META_COLUMNS = [
    "Transit_ID", "File_Name", "Vessel_Name", "IMO", "MMSI", "Call_Sign",
    "Length_Offset_GPS_m", "Width_Offset_GPS_m", "Width_Offset_GPS_Origen",
    "Length_m", "Beam_m", "Draft_m", "Vessel_Type",
    "Bridge_Offset_m", "Length_Offset_m", "Width_Offset_m", "Heading_Offset_deg",
    "Keel_Offset_m", "Vessel_Shape_Type",
    "Log_Version", "Log_Creator", "Log_IP_Address",
    "Start_Timestamp_UTC", "End_Timestamp_UTC",
    "Start_Timestamp_Local", "End_Timestamp_Local",
    "Duration_s", "Navigation_Rows", "Total_Lines", "Distance_Total_m",
    "UTC_Offset_Hours", "Processed_At_Local",
]

EVENT_COLUMNS = [
    "Transit_ID", "File_Name", "Line_No",
    "Timestamp_Local", "Timestamp_UTC",
    "Vessel", "MMSI", "Source_IP", "Source_Port",
    "Category", "Sentence", "Description",
    "Latitude", "Longitude", "Raw",
]

# Posiciones del resto del trafico, decodificadas del AIS. Van en su propia
# tabla y no en NavigationData: el AIS no entrega calidad GNSS (HDOP, PDOP,
# RMS) y mezclarlos falsearia cualquier promedio en Power BI.
AIS_COLUMNS = [
    "Transit_ID", "File_Name", "Line_No",
    "Vessel", "MMSI", "Vessel_Name", "IMO", "Call_Sign", "Vessel_Type",
    "Timestamp_Local", "Timestamp_UTC",
    "Latitude", "Longitude",
    "SOG_kn", "COG_deg", "Heading_deg", "ROT_deg_min",
    "Nav_Status", "Message_Type", "Message_Type_Desc", "Channel",
    "Fuente", "Feed",
]

# Un registro por embarcacion: el buque propio y cada embarcacion vista por
# AIS. Es la tabla de dimension con la que se unen las demas, por MMSI.
VESSEL_COLUMNS = [
    "Transit_ID", "File_Name", "Source", "Vessel", "MMSI",
    "Vessel_Name", "IMO", "Call_Sign", "Vessel_Type",
    "Length_m", "Beam_m", "Draft_m", "Destino",
    "Positions", "First_Seen_Local", "Last_Seen_Local",
    "Color_Index", "Color",
    "Bridge_Offset_m", "Length_Offset_m", "Width_Offset_m",
    "Heading_Offset_deg", "Keel_Offset_m", "Vessel_Shape_Type",
    "Log_Version", "Log_Creator", "Log_IP_Address",
    "Start_Timestamp_UTC", "End_Timestamp_UTC",
    "Start_Timestamp_Local", "End_Timestamp_Local",
    "Duration_s", "Navigation_Rows", "Total_Lines", "Distance_Total_m",
    "UTC_Offset_Hours", "Processed_At_Local",
    # Distancias desde la antena hasta cada extremo del casco. Van al
    # final para no mover ninguna columna anterior. Permiten dibujar el
    # buque a escala y en su sitio: la antena no esta en el centro.
    "Dim_Bow_m", "Dim_Stern_m", "Dim_Port_m", "Dim_Starboard_m", "Dim_Source",
]

# Sentencias que alimentan la tabla de navegación del buque propio.
OWN_SHIP_SENTENCES = (
    "$GPGGA", "$GNGGA", "$GNVTG", "$GPVTG", "$GNGSA", "$GPGSA",
    "$GNGST", "$GPGST", "$HEHDT", "$GPHDT", "$HEROT", "#HEADING2A",
)

PROPRIETARY_SENTENCES = ("$PTMSL", "$PTMSS", "$PTMSI", "$PTMSD", "$PTMST")

_NETMSG_RE = re.compile(r"^#NetMsg:(\d+)\|([^|]*)\|([^|]*)\|([^|]*)\|(.*)$", re.S)
_PREFIX_RE = re.compile(r"^#(//)?([A-Za-z]+):(\d+)\|?(.*)$", re.S)

# Formato por defecto de #OwnVes (el log real declara el suyo en la cabecera;
# este mapa solo se usa si la cabecera no viene).
_OWNVES_DEFAULT_FORMAT = (
    "time|mmsi|imo|name|callId|length|width|bridgeOffset|alignmentPoint|"
    "lengthOffset|widthOffset|headingOffset|draught|hdgAdjustment|"
    "lengthOffsetAIS|widthOffsetAIS|lengthOffsetGPS|widthOffsetOriginGPS|"
    "widthOffsetGPS|headingOffsetGPS|keelOffset|vesselShapeType"
)


# ---------------------------------------------------------------------------
# Opciones
# ---------------------------------------------------------------------------

class ParseOptions(object):
    """Opciones de procesamiento (las expone la interfaz gráfica)."""

    def __init__(self, utc_offset_hours=-5.0, match_window_s=1.5,
                 decode_ais=True, log_ais=True, log_satellites=False,
                 log_proprietary=True, transit_id=None):
        # Hora local. Panamá es UTC-5 todo el año.
        self.utc_offset_hours = utc_offset_hours
        # Ventana máxima para asociar una sentencia a un $GPGGA.
        self.match_window_s = match_window_s
        # Decodificar AIVDM de otras embarcaciones (solo para la bitácora).
        self.decode_ais = decode_ais
        # Incluir el tráfico AIS en la bitácora (son ~37 mil mensajes/hora).
        self.log_ais = log_ais
        # Incluir $GPGSV/$GLGSV/$GQGSV (satélites a la vista) en la bitácora.
        self.log_satellites = log_satellites
        # Incluir sentencias propietarias $PTMSx en la bitácora.
        self.log_proprietary = log_proprietary
        self.transit_id = transit_id


class ParseResult(object):
    """Resultado de procesar un archivo."""

    def __init__(self, path, transit_id):
        self.path = path
        self.file_name = os.path.basename(path)
        self.transit_id = transit_id
        self.navigation = []   # list[dict] con NAV_COLUMNS
        self.metadata = {}     # dict con META_COLUMNS (el buque propio)
        self.events = []       # list[dict] con EVENT_COLUMNS
        self.ais = []          # list[dict] con AIS_COLUMNS
        self.vessels = {}      # clave MMSI -> dict con VESSEL_COLUMNS
        self.warnings = []
        self.counts = {}       # conteo por tipo de sentencia

    def __repr__(self):
        return "<ParseResult %s nav=%d eventos=%d ais=%d buques=%d>" % (
            self.file_name, len(self.navigation), len(self.events),
            len(self.ais), len(self.vessels))


# ---------------------------------------------------------------------------
# Tiempo
# ---------------------------------------------------------------------------

def epoch_ms_to_utc(ms):
    return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc)


def _fmt(dt):
    return dt.isoformat(sep=" ", timespec="milliseconds")[:23] if dt else ""


def _to_local(dt_utc, offset_hours):
    return dt_utc + timedelta(hours=offset_hours) if dt_utc else None


def _fix_time_from_gga(dt_utc_receipt, hhmmss):
    """
    Combina la fecha del reloj del equipo con la hora UTC del propio $GPGGA,
    que es la hora real de la solución GNSS. Corrige el salto de medianoche.
    """
    if not hhmmss:
        return dt_utc_receipt
    m = re.match(r"^(\d{2})(\d{2})(\d{2}(?:\.\d+)?)$", hhmmss.strip())
    if not m:
        return dt_utc_receipt
    hour, minute = int(m.group(1)), int(m.group(2))
    sec_f = float(m.group(3))
    second = int(sec_f)
    micro = int(round((sec_f - second) * 1e6))
    if second > 59:  # segundo intercalar
        second, micro = 59, 999999
    try:
        candidate = dt_utc_receipt.replace(
            hour=hour, minute=minute, second=second, microsecond=micro)
    except ValueError:
        return dt_utc_receipt
    delta = (candidate - dt_utc_receipt).total_seconds()
    if delta > 43200:
        candidate -= timedelta(days=1)
    elif delta < -43200:
        candidate += timedelta(days=1)
    return candidate


# ---------------------------------------------------------------------------
# Parsers por sentencia
# ---------------------------------------------------------------------------

def _parse_gga(f):
    """$GPGGA,hhmmss.ss,lat,N,lon,W,cal,sat,hdop,alt,M,geoid,M,edad,estación"""
    fix_code = nmea.to_int(_at(f, 6))
    return {
        "utc_time": _at(f, 1),
        "Latitude": nmea.nmea_to_decimal(_at(f, 2), _at(f, 3)),
        "Longitude": nmea.nmea_to_decimal(_at(f, 4), _at(f, 5)),
        "Fix_Quality_Code": fix_code,
        "Fix_Type": nmea.GGA_FIX_QUALITY.get(fix_code),
        "Satellites_Used": nmea.to_int(_at(f, 7)),
        "HDOP": nmea.to_float(_at(f, 8)),
        "Altitude_m": nmea.to_float(_at(f, 9)),
        "Geoid_Separation_m": nmea.to_float(_at(f, 11)),
        "Age_Diff_Corr_s": nmea.to_float(_at(f, 13)),
        "Diff_Station_ID": (_at(f, 14) or "").split("*")[0].strip() or None,
    }


def _parse_vtg(f):
    """$GNVTG,cog_true,T,cog_mag,M,sog_kn,N,sog_kmh,K,modo"""
    return {
        "COG_deg": nmea.to_float(_at(f, 1)),
        "SOG_kn": nmea.to_float(_at(f, 5)),
        "SOG_kmh": nmea.to_float(_at(f, 7)),
    }


def _parse_gsa(f):
    """$GNGSA,modo,fijo,sv1..sv12,PDOP,HDOP,VDOP"""
    body = [x.split("*")[0] for x in f]
    if len(body) < 18:
        return {}
    return {
        "GSA_Fix_Mode": nmea.GSA_FIX_MODE.get(nmea.to_int(_at(body, 2))),
        "PDOP": nmea.to_float(body[-3]),
        "HDOP_GSA": nmea.to_float(body[-2]),
        "VDOP": nmea.to_float(body[-1]),
    }


def _parse_gst(f):
    """$GNGST,hhmmss.ss,rms,maj,min,orient,err_lat,err_lon,err_alt"""
    return {
        "RMS_Error_m": nmea.to_float(_at(f, 2)),
        "Latitude_Error_m": nmea.to_float(_at(f, 6)),
        "Longitude_Error_m": nmea.to_float((_at(f, 7) or "").split("*")[0]),
    }


def _parse_hdt(f):
    return {"Heading_deg": nmea.to_float(_at(f, 1))}


def _parse_rot(f):
    """$HEROT,rot,A  (positivo = giro a estribor)"""
    return {"ROT_deg_min": nmea.to_float(_at(f, 1))}


def _parse_heading2a(sentence):
    """
    NovAtel HEADING2A.

        #HEADING2A,puerto,...,estado_reloj,...;<datos>*CRC32

    Campos de datos (orden documentado por NovAtel para HEADING2):
        0 sol_status  1 pos_type  2 longitud de la línea base (m)
        3 heading     4 pitch     5 reservado
        6 desv.est. heading       7 desv.est. pitch
        8 ID estación rover       9 ID estación base
       10 SV rastreados          11 SV en solución  ...

    Nota: el campo 2 (línea base) en este log ronda 0.99 m, es decir la
    separacion entre antenas; NO es un angulo de alabeo. Por eso
    Heading2A_Roll queda vacio, tal como se acordo en el documento.
    """
    if ";" not in sentence:
        return {}
    head, _, data = sentence.partition(";")
    h = head.split(",")
    d = data.split("*")[0].split(",")
    out = {
        # Estado del reloj del receptor declarado en el encabezado NovAtel
        # (FINESTEERING, COARSESTEERING, ...). Se mapea a Receiver_Mode.
        "Receiver_Mode": _at(h, 4) or None,
        "Heading2A_Port": _at(h, 1) or None,
    }
    if len(d) >= 11:
        out.update({
            "Heading2A_Status": _at(d, 0) or None,
            "Solution_Type": _at(d, 1) or None,
            "Heading2A_Baseline_Length_m": nmea.to_float(_at(d, 2)),
            "Heading2A_Heading": nmea.to_float(_at(d, 3)),
            "Heading2A_Pitch": nmea.to_float(_at(d, 4)),
            "Heading_StdDev": nmea.to_float(_at(d, 6)),
            "Heading2A_Pitch_StdDev": nmea.to_float(_at(d, 7)),
            "Receiver_ID": (_at(d, 8) or "").replace('"', "") or None,
            "Base_Station": (_at(d, 9) or "").replace('"', "") or None,
            "Number_Satellites": nmea.to_int(_at(d, 10)),
        })
    return out


def _parse_timea(sentence):
    """NovAtel TIMEA: ...;estado,offset,offset_std,utc_offset,aaaa,mm,dd,hh,mi,ms,estado_utc"""
    if ";" not in sentence:
        return {}
    d = sentence.partition(";")[2].split("*")[0].split(",")
    if len(d) < 11:
        return {}
    return {
        "clock_status": d[0],
        "utc_offset_s": nmea.to_float(d[3]),
        "utc_year": nmea.to_int(d[4]), "utc_month": nmea.to_int(d[5]),
        "utc_day": nmea.to_int(d[6]), "utc_hour": nmea.to_int(d[7]),
        "utc_min": nmea.to_int(d[8]), "utc_ms": nmea.to_int(d[9]),
        "utc_status": d[10],
    }


def _at(seq, index):
    try:
        return seq[index]
    except IndexError:
        return None


# ---------------------------------------------------------------------------
# Traducción a lenguaje natural (bitácora)
# ---------------------------------------------------------------------------

def _describe(header, sentence, fields, options, ais=None):
    """
    Devuelve (categoría, descripción, lat, lon, mmsi) para la bitácora.
    'ais' es el mensaje AIS ya reensamblado, o None si es un fragmento suelto.
    Solo describe lo que el estándar define; lo no documentado se rotula
    como tal en lugar de inventarlo.
    """
    if header in ("$GPGGA", "$GNGGA"):
        g = _parse_gga(fields)
        parts = ["Posición GNSS"]
        if g["Latitude"] is not None:
            parts.append("lat %.7f / lon %.7f" % (g["Latitude"], g["Longitude"]))
        if g["Fix_Type"]:
            parts.append("calidad: %s" % g["Fix_Type"])
        if g["Satellites_Used"] is not None:
            parts.append("%d satélites" % g["Satellites_Used"])
        if g["HDOP"] is not None:
            parts.append("HDOP %.1f" % g["HDOP"])
        if g["Altitude_m"] is not None:
            parts.append("altitud %.2f m" % g["Altitude_m"])
        return ("Posición", " | ".join(parts), g["Latitude"], g["Longitude"], None)

    if header in ("$GNVTG", "$GPVTG"):
        v = _parse_vtg(fields)
        parts = []
        if v["COG_deg"] is not None:
            parts.append("rumbo sobre el fondo %.3f deg" % v["COG_deg"])
        if v["SOG_kn"] is not None:
            parts.append("velocidad %.3f kn" % v["SOG_kn"])
        if v["SOG_kmh"] is not None:
            parts.append("%.3f km/h" % v["SOG_kmh"])
        return ("Velocidad", "Rumbo y velocidad: " + ", ".join(parts), None, None, None)

    if header in ("$HEHDT", "$GPHDT"):
        h = _parse_hdt(fields)
        if h["Heading_deg"] is None:
            return ("Rumbo", "Rumbo verdadero sin dato", None, None, None)
        return ("Rumbo", "Rumbo verdadero (proa) %.3f deg" % h["Heading_deg"],
                None, None, None)

    if header == "$HEROT":
        r = _parse_rot(fields)
        rot = r["ROT_deg_min"]
        if rot is None:
            return ("Giro", "Velocidad de giro sin dato", None, None, None)
        sentido = "a estribor" if rot > 0 else ("a babor" if rot < 0 else "sin giro")
        return ("Giro", "Velocidad de giro %.3f deg/min (%s)" % (rot, sentido),
                None, None, None)

    if header in ("$GNGSA", "$GPGSA"):
        s = _parse_gsa(fields)
        if not s:
            return ("Calidad GNSS", "Sentencia GSA incompleta", None, None, None)
        return ("Calidad GNSS",
                "Dilución de precisión: fijo %s, PDOP %s, HDOP %s, VDOP %s" % (
                    s.get("GSA_Fix_Mode"), s.get("PDOP"),
                    s.get("HDOP_GSA"), s.get("VDOP")),
                None, None, None)

    if header in ("$GNGST", "$GPGST"):
        s = _parse_gst(fields)
        return ("Calidad GNSS",
                "Error estimado de posición: RMS %s m, latitud %s m, longitud %s m" % (
                    s.get("RMS_Error_m"), s.get("Latitude_Error_m"),
                    s.get("Longitude_Error_m")),
                None, None, None)

    if header in ("$GPGSV", "$GLGSV", "$GQGSV", "$GBGSV", "$GAGSV"):
        constelacion = {"$GPGSV": "GPS", "$GLGSV": "GLONASS", "$GQGSV": "QZSS",
                        "$GBGSV": "BeiDou", "$GAGSV": "Galileo"}[header]
        total = nmea.to_int(_at(fields, 3))
        return ("Satélites",
                "Satélites %s a la vista: %s (mensaje %s de %s)" % (
                    constelacion, total, _at(fields, 2), _at(fields, 1)),
                None, None, None)

    if header == "#HEADING2A":
        d = _parse_heading2a(sentence)
        if not d.get("Heading2A_Status"):
            return ("Compás GNSS", "Mensaje HEADING2A incompleto o truncado",
                    None, None, None)
        return ("Compás GNSS",
                "Compás GNSS de doble antena: proa %s deg, cabeceo %s deg, "
                "solución %s (%s), %s satélites, base %s, rover %s" % (
                    d.get("Heading2A_Heading"), d.get("Heading2A_Pitch"),
                    d.get("Solution_Type"), d.get("Heading2A_Status"),
                    d.get("Number_Satellites"), d.get("Base_Station"),
                    d.get("Receiver_ID")),
                None, None, None)

    if header == "#TIMEA":
        t = _parse_timea(sentence)
        if not t:
            return ("Reloj", "Mensaje TIMEA incompleto", None, None, None)
        return ("Reloj",
                "Hora GNSS %s: %04d-%02d-%02d %02d:%02d UTC "
                "(desfase UTC-GPS %s s)" % (
                    t.get("utc_status"), t.get("utc_year") or 0,
                    t.get("utc_month") or 0, t.get("utc_day") or 0,
                    t.get("utc_hour") or 0, t.get("utc_min") or 0,
                    t.get("utc_offset_s")),
                None, None, None)

    if header in ("!AIVDM", "!AIVDO"):
        if not options.decode_ais:
            return ("AIS", "Mensaje AIS sin decodificar", None, None, None)
        if ais is None:
            # es un fragmento intermedio: el mensaje se completa con el
            # siguiente, y entonces sí se traduce entero
            campos = sentence.split(",")
            return ("AIS", "Fragmento AIS %s de %s (se une con el siguiente)"
                    % (_at(campos, 2), _at(campos, 1)), None, None, None)
        trozos = ["AIS %s" % ais.get("Tipo_AIS_Desc")]
        if ais.get("Vessel_Name"):
            trozos.append(ais["Vessel_Name"])
        if ais.get("MMSI"):
            trozos.append("MMSI %s" % ais["MMSI"])
        if ais.get("IMO"):
            trozos.append("IMO %s" % ais["IMO"])
        if ais.get("Call_Sign"):
            trozos.append("indicativo %s" % ais["Call_Sign"])
        if ais.get("Vessel_Type"):
            trozos.append(ais["Vessel_Type"])
        if ais.get("Latitude") is not None:
            trozos.append("lat %.6f / lon %.6f"
                          % (ais["Latitude"], ais["Longitude"]))
        if ais.get("SOG_kn") is not None:
            trozos.append("%.1f kn" % ais["SOG_kn"])
        if ais.get("COG_deg") is not None:
            trozos.append("rumbo %.1f deg" % ais["COG_deg"])
        if ais.get("Estado_Navegacion"):
            trozos.append(ais["Estado_Navegacion"])
        if ais.get("Destino"):
            trozos.append("destino declarado: %s" % ais["Destino"])
        if ais.get("Length_m"):
            trozos.append("eslora %s m" % ais["Length_m"])
        return ("AIS", " | ".join(trozos),
                ais.get("Latitude"), ais.get("Longitude"), ais.get("MMSI"))

    if header in PROPRIETARY_SENTENCES:
        campos = ", ".join(x for x in fields[1:] if x)
        return ("Propietario",
                "Sentencia propietaria %s (formato no documentado; "
                "campos crudos: %s)" % (header, campos),
                None, None, None)

    return ("Otro", "Sentencia %s sin traducción definida" % (header or "?"),
            None, None, None)


# ---------------------------------------------------------------------------
# Cabecera del log y metadatos del buque
# ---------------------------------------------------------------------------

def _ownves_index_map(format_string):
    """Convierte 'time|mmsi|imo|...' en {'mmsi': 1, 'imo': 2, ...}."""
    return {name.strip(): i for i, name in enumerate(format_string.split("|"))}


def _parse_ownves(line, index_map):
    parts = line.split("|")

    def get(key):
        i = index_map.get(key)
        if i is None or i >= len(parts):
            return None
        v = parts[i].strip()
        return None if v in ("", "nan", "-") else v

    return {
        "MMSI": get("mmsi"),
        "IMO": get("imo"),
        "Vessel_Name": get("name"),
        "Call_Sign": get("callId"),
        "Length_m": nmea.to_float(get("length")),
        "Beam_m": nmea.to_float(get("width")),
        # Ojo: el calado es 'draught' (indice 12 en el formato por defecto).
        "Draft_m": nmea.to_float(get("draught")),
        "Bridge_Offset_m": nmea.to_float(get("bridgeOffset")),
        "Length_Offset_m": nmea.to_float(get("lengthOffset")),
        "Width_Offset_m": nmea.to_float(get("widthOffset")),
        "Heading_Offset_deg": nmea.to_float(get("headingOffset")),
        "Keel_Offset_m": nmea.to_float(get("keelOffset")),
        "Vessel_Shape_Type": get("vesselShapeType"),
        # Posicion declarada del GPS dentro del casco. El log distingue el
        # equipo de SafePilot (…GPS) de la antena del AIS (…AIS).
        "Length_Offset_GPS_m": nmea.to_float(get("lengthOffsetGPS")),
        "Width_Offset_GPS_m": nmea.to_float(get("widthOffsetGPS")),
        "Width_Offset_GPS_Origen": get("widthOffsetOriginGPS"),
        # vesselShapeType = 0 no permite identificar el tipo de buque con
        # certeza, por lo que Vessel_Type queda vacio (criterio del documento).
        "Vessel_Type": None,
    }


def dimensiones_buque_propio(vessel):
    """
    Distancias de la antena a cada extremo del casco, para el buque propio.

    Convencion de #OwnVes, comprobada contra el mensaje AIS tipo 5 que emite
    el mismo buque:

      lengthOffset / lengthOffsetGPS  se miden desde la PROA
          FEDERAL IMPACT: lengthOffsetGPS = 170.74 m; su propio AIS declara
          174 m a proa y 25 m a popa. La diferencia (3.26 m) es la separacion
          entre el equipo de SafePilot y la antena del AIS; medido desde popa
          el desajuste seria de 145.74 m.

      widthOffsetGPS  se mide desde el costado indicado en widthOffsetOriginGPS
          FEDERAL IMPACT: 3.00 m desde babor, y width/2 + widthOffset =
          16.12 - 13.12 = 3.00 m. Ambos campos coinciden, lo que confirma que
          widthOffset es la separacion respecto a la crujia (negativo = babor).

    Devuelve un dict con Dim_Bow_m, Dim_Stern_m, Dim_Port_m, Dim_Starboard_m y
    Dim_Source, o {} si el log no trae lo necesario. Nunca se inventan medidas.
    """
    eslora = vessel.get("Length_m")
    manga = vessel.get("Beam_m")
    if not eslora or not manga:
        return {}

    proa = vessel.get("Length_Offset_GPS_m")
    if proa is None:
        proa = vessel.get("Length_Offset_m")
    if proa is None or not (0.0 <= proa <= eslora):
        return {}

    babor = None
    ancho_gps = vessel.get("Width_Offset_GPS_m")
    origen = (vessel.get("Width_Offset_GPS_Origen") or "").strip().lower()
    if ancho_gps is not None and origen in ("port", "babor"):
        babor = ancho_gps
    elif ancho_gps is not None and origen in ("starboard", "stbd", "estribor"):
        babor = manga - ancho_gps
    elif vessel.get("Width_Offset_m") is not None:
        # widthOffset va referido a la crujia; negativo = hacia babor
        babor = manga / 2.0 + vessel["Width_Offset_m"]
    if babor is None or not (0.0 <= babor <= manga):
        return {}

    return {
        "Dim_Bow_m": round(proa, 2),
        "Dim_Stern_m": round(eslora - proa, 2),
        "Dim_Port_m": round(babor, 2),
        "Dim_Starboard_m": round(manga - babor, 2),
        "Dim_Source": "SafePilot #OwnVes",
    }


# ---------------------------------------------------------------------------
# Serie temporal auxiliar para asociar por cercanía
# ---------------------------------------------------------------------------

class _Series(object):
    """Muestras (epoch_ms, dict) ordenadas, con búsqueda del vecino más cercano."""

    def __init__(self):
        self.times = []
        self.values = []

    def add(self, ts_ms, value):
        self.times.append(ts_ms)
        self.values.append(value)

    def nearest(self, ts_ms, window_ms):
        if not self.times:
            return None
        i = bisect.bisect_left(self.times, ts_ms)
        best, best_d = None, None
        for j in (i - 1, i, i + 1):
            if 0 <= j < len(self.times):
                d = abs(self.times[j] - ts_ms)
                if best_d is None or d < best_d:
                    best, best_d = self.values[j], d
        if best_d is None or best_d > window_ms:
            return None
        return best


# ---------------------------------------------------------------------------
# Procesamiento principal
# ---------------------------------------------------------------------------

def _anotar_ais(ais, registro_buques, result, transit_id, dt_utc, offset,
                line_no, fuente=None, feed=None):
    """
    Guarda lo que aporta un mensaje AIS ya reensamblado: actualiza la ficha de
    la embarcacion y, si el mensaje trae posicion, agrega una fila a la tabla
    de trafico AIS.
    """
    clave_buque = buques.clave(ais.get("MMSI"))
    if clave_buque is None:
        return
    ficha = registro_buques.setdefault(
        clave_buque, {"MMSI": ais.get("MMSI"), "Source": "AIS", "Positions": 0})

    # Los datos estaticos solo se escriben una vez; si llegan repetidos con
    # distinto contenido se conserva el primero, para no oscilar.
    for campo in ("Vessel_Name", "IMO", "Call_Sign", "Vessel_Type",
                  "Length_m", "Beam_m", "Draft_m", "Destino",
                  "Dim_Bow_m", "Dim_Stern_m", "Dim_Port_m", "Dim_Starboard_m",
                  "Dim_Source"):
        valor = ais.get(campo)
        if valor not in (None, "") and ficha.get(campo) in (None, ""):
            ficha[campo] = valor

    if ais.get("Latitude") is None or ais.get("Longitude") is None:
        return

    local = _fmt(_to_local(dt_utc, offset))
    ficha["Positions"] = (ficha.get("Positions") or 0) + 1
    if not ficha.get("First_Seen_Local"):
        ficha["First_Seen_Local"] = local
    ficha["Last_Seen_Local"] = local

    result.ais.append({
        "Transit_ID": transit_id,
        "File_Name": result.file_name,
        "Line_No": line_no,
        "Vessel": "",                       # se completa al cerrar el registro
        "MMSI": ais.get("MMSI"),
        "Vessel_Name": None,                # idem: el nombre puede llegar despues
        "IMO": None,
        "Call_Sign": None,
        "Vessel_Type": None,
        "Timestamp_Local": local,
        "Timestamp_UTC": _fmt(dt_utc),
        "Latitude": ais.get("Latitude"),
        "Longitude": ais.get("Longitude"),
        "SOG_kn": _r(ais.get("SOG_kn"), 2),
        "COG_deg": _r(ais.get("COG_deg"), 2),
        "Heading_deg": _r(ais.get("Heading_deg"), 1),
        "ROT_deg_min": _r(ais.get("ROT_deg_min"), 2),
        "Nav_Status": ais.get("Estado_Navegacion"),
        "Message_Type": ais.get("Tipo_AIS"),
        "Message_Type_Desc": ais.get("Tipo_AIS_Desc"),
        "Channel": ais.get("Canal"),
        "Fuente": fuente or mod_mqtt.FUENTE_AIS,
        "Feed": feed or mod_mqtt.FEED_NMEA,
    })


def _anotar_ppu(m, registro_buques, result, transit_id, dt_utc, offset,
                line_no, propio_mmsi):
    """
    Guarda una muestra de PPU llegada por MQTT.

    Va a la tabla de navegacion si es el buque del transito y a la de trafico
    si es otro. La columna Fuente dice siempre de donde salio, de modo que la
    procedencia se puede auditar y filtrar sin suponer nada.
    """
    clave_buque = buques.clave(m.get("MMSI"))
    if clave_buque is None:
        return
    ficha = registro_buques.setdefault(
        clave_buque, {"MMSI": m.get("MMSI"), "Source": m["Fuente"],
                      "Positions": 0})
    for campo in ("Vessel_Name", "IMO", "Length_m", "Beam_m", "Draft_m",
                  "Dim_Bow_m", "Dim_Stern_m", "Dim_Port_m", "Dim_Starboard_m"):
        valor = m.get(campo)
        if valor not in (None, "") and ficha.get(campo) in (None, ""):
            ficha[campo] = valor
    if m.get("Dim_Bow_m") is not None and not ficha.get("Dim_Source"):
        ficha["Dim_Source"] = "SafePilot %s" % m["Feed"]

    local = _fmt(_to_local(dt_utc, offset))
    ficha["Positions"] = (ficha.get("Positions") or 0) + 1
    if not ficha.get("First_Seen_Local"):
        ficha["First_Seen_Local"] = local
    ficha["Last_Seen_Local"] = local

    fila = {
        "Transit_ID": transit_id,
        "File_Name": result.file_name,
        "Line_No": line_no,
        "Row_Index": None,
        "Vessel": "",
        "MMSI": m.get("MMSI"),
        "Vessel_Name": m.get("Vessel_Name"),
        "IMO": None,
        "Call_Sign": None,
        "Vessel_Type": None,
        "Timestamp_Local": local,
        "Timestamp_UTC": _fmt(dt_utc),
        "Latitude": m.get("Latitude"),
        "Longitude": m.get("Longitude"),
        "SOG_kn": _r(m.get("SOG_kn"), 2),
        "COG_deg": _r(m.get("COG_deg"), 2),
        "Heading_deg": _r(m.get("Heading_deg"), 3),
        "ROT_deg_min": _r(m.get("ROT_deg_min"), 2),
        "Nav_Status": None,
        "Message_Type": None,
        "Message_Type_Desc": None,
        "Channel": None,
        "Fuente": m["Fuente"],
        "Feed": m["Feed"],
    }
    es_propio = (propio_mmsi is not None
                 and buques.clave(propio_mmsi) == clave_buque)
    if es_propio:
        fila["Row_Index"] = len(result.navigation) + 1
        result.navigation.append(fila)
    else:
        result.ais.append(fila)
    # La lista compacta puede almacenar una vista mutable de la fila. La
    # siguiente ráfaga debe actualizar esa misma referencia, no el dict temporal.
    return result.navigation[-1] if es_propio else result.ais[-1]


def _refrescar_ppu(fila, m, dt_utc, offset, line_no):
    """
    Actualiza una fila ya anotada con una muestra de la misma rafaga.

    No se agrega un punto nuevo: se sustituye el contenido del que ya estaba,
    porque los dos llegaron practicamente en el mismo instante y solo uno
    puede ser la posicion de ese momento. Se conserva la linea de origen de la
    muestra que finalmente se dibuja, para que el identificador siga apuntando
    al mensaje correcto.
    """
    fila["Line_No"] = line_no
    fila["Timestamp_Local"] = _fmt(_to_local(dt_utc, offset))
    fila["Timestamp_UTC"] = _fmt(dt_utc)
    fila["Latitude"] = m.get("Latitude")
    fila["Longitude"] = m.get("Longitude")
    fila["SOG_kn"] = _r(m.get("SOG_kn"), 2)
    fila["COG_deg"] = _r(m.get("COG_deg"), 2)
    fila["Heading_deg"] = _r(m.get("Heading_deg"), 3)
    fila["ROT_deg_min"] = _r(m.get("ROT_deg_min"), 2)


def parse_log_file(path, options=None, progress=None, compact=False):
    """
    Procesa un archivo de log SafePilot.

    path      : ruta al .log / .txt
    options   : ParseOptions
    progress  : callable(leidos_bytes, total_bytes, mensaje) opcional

    Devuelve ParseResult.
    """
    options = options or ParseOptions()
    transit_id = options.transit_id or _default_transit_id(path)
    result = ParseResult(path, transit_id)
    if compact:
        from .compacto import FilasCompactas
        result.events = FilasCompactas()
        result.ais = FilasCompactas()
    offset = options.utc_offset_hours
    window_ms = int(options.match_window_s * 1000)

    ownves_map = _ownves_index_map(_OWNVES_DEFAULT_FORMAT)
    vessel = {}
    log_info = {}

    series = {name: _Series() for name in
              ("vtg", "gsa", "gst", "hdt", "rot", "heading2a")}
    gga_rows = []   # (epoch_ms, dt_utc_fix, dict)

    # Los mensajes AIS tipo 5 (nombre, IMO, indicativo) llegan partidos en dos
    # fragmentos: sin reensamblar, casi ninguna embarcacion tendria nombre.
    reensamblador = nmea.ReensambladorAIS()
    registro_buques = {}    # clave MMSI -> dict con VESSEL_COLUMNS

    # --- capa MQTT de los registros de SafePilot 26.3 -------------------
    # Ver processing/mqtt.py. En los transitos nuevos es donde va la posicion
    # del buque propio: CSCL LONG BEACH no tiene ni una sentencia $GPGGA, y
    # sin leer esto el mapa se quedaba sin recorrido.
    #
    # 'ultima_mqtt' guarda la ultima posicion aceptada por (MMSI, feed) para
    # no repetir el mismo punto: el feed ESG reenvia la ultima posicion
    # conocida y el 58 % de sus mensajes son repeticiones. Dibujarlas hace que
    # el buque se quede quieto y despues salte. Ver processing/telemetria.py.
    ultima_mqtt = {}
    # Fila ya anotada por (MMSI, feed) y el instante en que se anoto, para
    # poder colapsar las rafagas (ver mas abajo).
    ultima_fila_mqtt = {}
    mqtt_repetidos = 0
    mqtt_aceptados = 0
    mqtt_colapsados = 0
    # MMSI del buque del transito, fijado por la primera declaracion valida.
    propio_mmsi = None
    vessel_propio = None

    total_bytes = os.path.getsize(path)
    read_bytes = 0
    line_no = 0
    first_ms = last_ms = None

    with open(path, "rb") as fh:
        for raw in fh:
            line_no += 1
            read_bytes += len(raw)
            if progress is not None and line_no % 20000 == 0:
                progress(read_bytes, total_bytes, "Leyendo %s..." % result.file_name)

            # latin-1 y no utf-8: es una correspondencia byte a byte que no
            # pierde nada. Con utf-8 y errors="replace", los bytes de los
            # mensajes RTCM y de las cargas MQTT se sustituian por U+FFFD y
            # desplazaban los campos de la linea.
            line = raw.decode("latin-1").replace("\x00", "").strip()
            if not line:
                continue

            # --- cabecera comentada del log -------------------------------
            if line.startswith("*"):
                _absorb_header(line, log_info, ownves_map)
                continue

            m = _PREFIX_RE.match(line)
            if not m:
                continue
            is_comment, kind, ts_text, rest = m.groups()
            ts_ms = int(ts_text)
            first_ms = ts_ms if first_ms is None else min(first_ms, ts_ms)
            last_ms = ts_ms if last_ms is None else max(last_ms, ts_ms)
            dt_utc = epoch_ms_to_utc(ts_ms)

            def evento(categoria, descripcion, sentencia="", lat=None, lon=None,
                       mmsi=None, ip="", puerto="", crudo=""):
                # Todo evento queda atribuido a una embarcacion: los del
                # equipo de a bordo al buque propio, los AIS al MMSI que los
                # emitio. Asi la bitacora se puede filtrar por buque.
                if mmsi is None:
                    mmsi = vessel.get("MMSI")
                clave_buque = buques.clave(mmsi)
                ficha = registro_buques.get(clave_buque)
                result.events.append({
                    "Transit_ID": transit_id,
                    "File_Name": result.file_name,
                    "Line_No": line_no,
                    "Timestamp_Local": _fmt(_to_local(dt_utc, offset)),
                    "Timestamp_UTC": _fmt(dt_utc),
                    "Vessel": buques.etiqueta(ficha) if ficha else (
                        "MMSI %s" % mmsi if mmsi else ""),
                    "MMSI": mmsi,
                    "Source_IP": ip,
                    "Source_Port": puerto,
                    "Category": categoria,
                    "Sentence": sentencia,
                    "Description": descripcion,
                    "Latitude": lat,
                    "Longitude": lon,
                    "Raw": crudo,
                })

            # --- buque propio ---------------------------------------------
            if kind == "OwnVes":
                vessel = _parse_ownves(line, ownves_map)
                result.counts["#OwnVes"] = result.counts.get("#OwnVes", 0) + 1
                evento("Buque",
                       "Buque propio declarado: %s (IMO %s, MMSI %s, indicativo %s), "
                       "eslora %s m, manga %s m, calado %s m" % (
                           vessel.get("Vessel_Name"), vessel.get("IMO"),
                           vessel.get("MMSI"), vessel.get("Call_Sign"),
                           vessel.get("Length_m"), vessel.get("Beam_m"),
                           vessel.get("Draft_m")),
                       sentencia="#OwnVes", crudo=line)
                # MMSI 0 significa "no disponible", no es una embarcacion.
                # El registro suele traer una primera linea #OwnVes con el
                # equipo aun sin configurar, y aceptarla creaba una ficha
                # fantasma que despues heredaba el nombre de otro buque.
                crudo_mmsi = str(vessel.get("MMSI") or "").strip()
                clave_propio = (buques.clave(vessel.get("MMSI"))
                                if crudo_mmsi not in ("", "0") else None)
                if clave_propio is None:
                    # No se pierde el dato: se mantiene el buque propio que ya
                    # se hubiera identificado antes.
                    vessel = vessel_propio or vessel
                if clave_propio:
                    if propio_mmsi is None:
                        # El buque del transito es el PRIMERO que se declara
                        # con un MMSI utilizable. Las lineas #OwnVes
                        # posteriores actualizan sus datos, no lo sustituyen.
                        propio_mmsi = vessel.get("MMSI")
                        vessel_propio = vessel
                    ficha = registro_buques.setdefault(
                        clave_propio, {"MMSI": vessel.get("MMSI"),
                                       "Source": "Buque propio", "Positions": 0})
                    for campo in ("Vessel_Name", "IMO", "Call_Sign",
                                  "Length_m", "Beam_m", "Draft_m"):
                        if vessel.get(campo) is not None:
                            ficha[campo] = vessel[campo]
                continue

            if kind == "Event":
                traduccion = {"Paused": "Grabación pausada",
                              "Resumed": "Grabación reanudada",
                              "Started": "Grabación iniciada",
                              "Stopped": "Grabación detenida"}
                tipo = rest.strip()
                evento("Grabación", traduccion.get(tipo, "Evento de grabación: %s" % tipo),
                       sentencia="#//Event", crudo=line)
                result.counts["#//Event"] = result.counts.get("#//Event", 0) + 1
                continue

            if kind == "NTRIPMsgMP":
                p = rest.split("|")
                evento("Correcciones",
                       "Mensaje NTRIP (punto de montaje '%s', código %s)" % (
                           _at(p, 1) or "", _at(p, 0) or ""),
                       sentencia="#NTRIPMsgMP", crudo=line)
                result.counts["#NTRIPMsgMP"] = result.counts.get("#NTRIPMsgMP", 0) + 1
                continue

            if kind == "NTRIPMsgCnct":
                evento("Correcciones", "Conexión NTRIP: %s" % rest,
                       sentencia="#//NTRIPMsgCnct", crudo=line)
                continue

            # --- capa MQTT ------------------------------------------------
            if kind == "MQTTMsg":
                partes = mod_mqtt.partir(line)
                if partes is None:
                    continue
                _t_ms, topico, carga = partes
                fuente, feed = mod_mqtt.clasificar(topico)

                # El feed AIS publica la sentencia !AIVDM tal cual: se manda
                # al mismo reensamblador que el flujo local, sin duplicar
                # logica ni inventar un segundo decodificador.
                if feed == mod_mqtt.FEED_AIS:
                    sent = (carga or "").strip()
                    if sent[:1] in ("!", "$"):
                        payload_mqtt = sent
                    else:
                        continue
                    if not options.decode_ais:
                        continue
                    ais_m = reensamblador.agregar(payload_mqtt)
                    if not ais_m or ais_m.get("Multifragmento"):
                        continue
                    _anotar_ais(ais_m, registro_buques, result, transit_id,
                                dt_utc, offset, line_no, fuente, feed)
                    continue

                m = mod_mqtt.decodificar_partido(partes)
                if not m:
                    continue

                mmsi_m = m.get("MMSI")
                clave_m = buques.clave(mmsi_m)
                if clave_m is None:
                    continue

                # Deduplicacion: un reenvio de la misma posicion no es una
                # muestra nueva. Se descarta el punto, NO el mensaje: la
                # bitacora conserva la linea original.
                ant = ultima_mqtt.get((clave_m, feed))
                if ant is not None:
                    d = nmea.haversine_m(ant[0], ant[1],
                                         m["Latitude"], m["Longitude"])
                    if d <= 0.10:
                        mqtt_repetidos += 1
                        continue
                # Rafagas: el feed entrega a veces dos posiciones DISTINTAS
                # separadas unas decenas de milisegundos. Medido en TRITON,
                # 17 m en 0.055 s, que serian 315 m/s. No es que el buque se
                # mueva asi: la hora del mensaje es la de RECEPCION del MQTT y
                # los mensajes llegan a rachas. Dos posiciones no pueden ser
                # las dos validas en el mismo instante, asi que la rafaga se
                # colapsa en una sola muestra y se conserva LA MAS RECIENTE,
                # que es la que lleva la posicion fresca.
                anterior = ultima_fila_mqtt.get((clave_m, feed))
                colapsar = (anterior is not None
                            and 0 <= ts_ms - anterior[0] <= 200)

                ultima_mqtt[(clave_m, feed)] = (m["Latitude"], m["Longitude"])
                mqtt_aceptados += 1

                if colapsar:
                    _refrescar_ppu(anterior[1], m, dt_utc, offset, line_no)
                    ultima_fila_mqtt[(clave_m, feed)] = (ts_ms, anterior[1])
                    mqtt_colapsados += 1
                    continue

                fila_nueva = _anotar_ppu(m, registro_buques, result,
                                         transit_id, dt_utc, offset, line_no,
                                         propio_mmsi)
                if fila_nueva is not None:
                    ultima_fila_mqtt[(clave_m, feed)] = (ts_ms, fila_nueva)
                continue

            if kind != "NetMsg":
                evento("Otro", "Registro %s" % kind, sentencia="#%s" % kind, crudo=line)
                continue

            # --- mensaje de red -------------------------------------------
            nm = _NETMSG_RE.match(line)
            if not nm:
                continue
            _, ip, puerto, _bytes, payload = nm.groups()

            for sentence in nmea.split_sentences(payload):
                header = nmea.sentence_header(sentence)
                if not header:
                    continue
                result.counts[header] = result.counts.get(header, 0) + 1

                completa = nmea.is_complete(sentence)
                if not completa:
                    result.counts["_truncadas"] = result.counts.get("_truncadas", 0) + 1

                fields = sentence.split(",")

                # -- bitácora ------------------------------------------------
                registrar = True
                if header in ("!AIVDM", "!AIVDO") and not options.log_ais:
                    registrar = False
                elif header.endswith("GSV") and not options.log_satellites:
                    registrar = False
                elif header in PROPRIETARY_SENTENCES and not options.log_proprietary:
                    registrar = False

                # -- AIS: se reensambla antes de traducir ni registrar -----
                ais = None
                if header in ("!AIVDM", "!AIVDO") and completa and options.decode_ais:
                    if nmea.nmea_checksum_ok(sentence) is not False:
                        ais = reensamblador.agregar(sentence)
                    if ais:
                        _anotar_ais(ais, registro_buques, result, transit_id,
                                    dt_utc, offset, line_no)

                if registrar:
                    if completa:
                        cat, desc, lat, lon, mmsi = _describe(
                            header, sentence, fields, options, ais)
                    else:
                        cat, desc, lat, lon, mmsi = (
                            "Truncado",
                            "Sentencia %s truncada en el flujo TCP "
                            "(descartada para el CSV de navegación)" % header,
                            None, None, None)
                    evento(cat, desc, sentencia=header, lat=lat, lon=lon,
                           mmsi=mmsi, ip=ip, puerto=puerto, crudo=sentence)

                # -- tabla de navegación (solo buque propio, solo íntegras) --
                if not completa or header not in OWN_SHIP_SENTENCES:
                    continue
                if nmea.nmea_checksum_ok(sentence) is False:
                    result.counts["_checksum_malo"] = \
                        result.counts.get("_checksum_malo", 0) + 1
                    continue

                if header in ("$GPGGA", "$GNGGA"):
                    g = _parse_gga(fields)
                    if g["Latitude"] is None or g["Longitude"] is None:
                        continue
                    dt_fix = _fix_time_from_gga(dt_utc, g.pop("utc_time"))
                    gga_rows.append((ts_ms, dt_fix, g))
                elif header in ("$GNVTG", "$GPVTG"):
                    series["vtg"].add(ts_ms, _parse_vtg(fields))
                elif header in ("$GNGSA", "$GPGSA"):
                    d = _parse_gsa(fields)
                    if d:
                        series["gsa"].add(ts_ms, d)
                elif header in ("$GNGST", "$GPGST"):
                    series["gst"].add(ts_ms, _parse_gst(fields))
                elif header in ("$HEHDT", "$GPHDT"):
                    series["hdt"].add(ts_ms, _parse_hdt(fields))
                elif header == "$HEROT":
                    series["rot"].add(ts_ms, _parse_rot(fields))
                elif header == "#HEADING2A":
                    d = _parse_heading2a(sentence)
                    if d.get("Heading2A_Status"):
                        series["heading2a"].add(ts_ms, d)

    if progress is not None:
        progress(total_bytes, total_bytes, "Construyendo filas...")

    # Las series se llenan en orden de lectura; el log ya viene ordenado por
    # tiempo, pero lo garantizamos por si acaso.
    for s in series.values():
        if s.times != sorted(s.times):
            pares = sorted(zip(s.times, s.values), key=lambda p: p[0])
            s.times = [p[0] for p in pares]
            s.values = [p[1] for p in pares]
    gga_rows.sort(key=lambda r: r[0])

    # Las muestras de PPU llegadas por MQTT ya se fueron anotando durante la
    # lectura; _build_navigation arma las filas de $GPGGA. Se juntan y se
    # ordenan por tiempo, en vez de que una sustituya a la otra.
    #
    # En estos registros importa: CSCL LONG BEACH no tiene ni un $GPGGA, asi
    # que sin las muestras de MQTT la tabla de navegacion se quedaba vacia y
    # el mapa sin recorrido.
    # Las muestras de PPU del propio buque leidas ANTES de la primera linea
    # #OwnVes no sabian todavia de quien eran y fueron a parar a la tabla de
    # trafico. Se recolocan ahora, para que una misma serie no acabe partida
    # entre dos tablas.
    if propio_mmsi is not None:
        clave_propia = buques.clave(propio_mmsi)
        rezagadas = [f for f in result.ais
                     if f.get("Fuente") == mod_mqtt.FUENTE_PPU
                     and buques.clave(f.get("MMSI")) == clave_propia]
        if rezagadas:
            sobrantes = set(id(f) for f in rezagadas)
            result.ais = [f for f in result.ais if id(f) not in sobrantes]
            result.navigation.extend(rezagadas)

    nav_mqtt = result.navigation
    nav_gga = _build_navigation(
        gga_rows, series, vessel_propio or vessel, transit_id,
        result.file_name, offset, window_ms)
    if nav_mqtt:
        todas = nav_gga + nav_mqtt
        todas.sort(key=lambda f: f.get("Timestamp_UTC") or "")
        for i, fila in enumerate(todas, start=1):
            fila["Row_Index"] = i
        result.navigation = todas
    else:
        result.navigation = nav_gga

    result.metadata = _build_metadata(
        vessel, log_info, transit_id, result.file_name,
        first_ms, last_ms, result.navigation, line_no, offset)

    result.vessels = _cerrar_registro_buques(
        registro_buques, result, transit_id, offset)

    if reensamblador.descartados:
        result.counts["_ais_incompletos"] = reensamblador.descartados
    if reensamblador.pendientes():
        result.counts["_ais_incompletos"] = (
            result.counts.get("_ais_incompletos", 0) + reensamblador.pendientes())

    if not gga_rows:
        result.warnings.append(
            "No se encontró ninguna sentencia $GPGGA valida en %s." % result.file_name)
    if not vessel:
        result.warnings.append(
            "El archivo %s no declara #OwnVes; las columnas del buque quedan vacías."
            % result.file_name)
    if result.counts.get("_truncadas"):
        result.warnings.append(
            "%d sentencias llegaron truncadas en el flujo TCP de %s; se registran "
            "en la bitácora y se excluyen del CSV de navegación."
            % (result.counts["_truncadas"], result.file_name))
    return result


def _cerrar_registro_buques(registro, result, transit_id, offset):
    """
    Cierra el registro de embarcaciones: completa la ficha del buque propio
    con los datos del transito, reparte los colores y rellena las etiquetas
    en la bitacora y en la tabla de trafico AIS.

    Hace falta hacerlo al final porque el nombre de una embarcacion puede
    llegar por AIS mucho despues de sus primeras posiciones.
    """
    meta = result.metadata or {}
    propio = buques.clave(meta.get("MMSI"))
    if propio:
        ficha = registro.setdefault(propio, {"MMSI": meta.get("MMSI"),
                                             "Source": "Buque propio",
                                             "Positions": 0})
        ficha["Source"] = "Buque propio"
        ficha["Positions"] = len(result.navigation)
        if result.navigation:
            ficha["First_Seen_Local"] = result.navigation[0]["Timestamp_Local"]
            ficha["Last_Seen_Local"] = result.navigation[-1]["Timestamp_Local"]
        for campo, valor in dimensiones_buque_propio(meta).items():
            ficha[campo] = valor
        for campo in ("Vessel_Name", "IMO", "Call_Sign", "Vessel_Type",
                      "Length_m", "Beam_m", "Draft_m", "Bridge_Offset_m",
                      "Length_Offset_m", "Width_Offset_m", "Heading_Offset_deg",
                      "Keel_Offset_m", "Vessel_Shape_Type", "Log_Version",
                      "Log_Creator", "Log_IP_Address", "Start_Timestamp_UTC",
                      "End_Timestamp_UTC", "Start_Timestamp_Local",
                      "End_Timestamp_Local", "Duration_s", "Navigation_Rows",
                      "Total_Lines", "Distance_Total_m", "UTC_Offset_Hours",
                      "Processed_At_Local"):
            if meta.get(campo) is not None:
                ficha[campo] = meta[campo]

    for clave_buque, ficha in registro.items():
        ficha.setdefault("Source", "AIS")
        ficha.setdefault("Positions", 0)
        ficha["Transit_ID"] = transit_id
        ficha["File_Name"] = result.file_name
        ficha["Vessel"] = buques.etiqueta(ficha)

    buques.asignar_colores(list(registro.values()))

    # etiquetas ya definitivas en la bitacora y en el trafico AIS
    for evento in result.events:
        ficha = registro.get(buques.clave(evento.get("MMSI")))
        if ficha:
            evento["Vessel"] = ficha["Vessel"]
    for fila in result.ais:
        ficha = registro.get(buques.clave(fila.get("MMSI")))
        if not ficha:
            continue
        fila["Vessel"] = ficha["Vessel"]
        for campo in ("Vessel_Name", "IMO", "Call_Sign", "Vessel_Type"):
            fila[campo] = ficha.get(campo)

    return registro


def _absorb_header(line, log_info, ownves_map):
    """Lee la cabecera comentada del log ('* Version: 2.3', formatos, etc.)."""
    body = line.lstrip("*").strip()
    if body.startswith("Format - Own vessel:"):
        fmt = body.split(":", 1)[1].strip()
        fmt = fmt.split("#OwnVes:", 1)[-1] if "#OwnVes:" in fmt else fmt
        if "|" in fmt:
            ownves_map.clear()
            ownves_map.update(_ownves_index_map(fmt))
        return
    for clave, destino in (("Version:", "Log_Version"),
                           ("Creator:", "Log_Creator"),
                           ("IP Address:", "Log_IP_Address")):
        if body.startswith(clave):
            log_info[destino] = body.split(":", 1)[1].strip()
            return


def _build_navigation(gga_rows, series, vessel, transit_id, file_name,
                      offset, window_ms):
    """Une cada $GPGGA con la muestra mas cercana de cada otra sentencia."""
    filas = []
    prev = None
    lat0 = lon0 = None
    t0 = None
    acumulado = 0.0

    for indice, (ts_ms, dt_fix, g) in enumerate(gga_rows, start=1):
        fila = {c: None for c in NAV_COLUMNS}
        fila["Transit_ID"] = transit_id
        fila["File_Name"] = file_name
        fila["Row_Index"] = indice
        # Procedencia: estas filas salen del GNSS del propio equipo, que es la
        # PPU. Se declara para poder filtrar por fuente sin suponer nada.
        fila["Fuente"] = mod_mqtt.FUENTE_PPU
        fila["Feed"] = mod_mqtt.FEED_NMEA

        for clave in ("Vessel_Name", "IMO", "MMSI", "Call_Sign",
                      "Length_m", "Beam_m", "Draft_m", "Vessel_Type"):
            fila[clave] = vessel.get(clave)

        fila.update(g)

        dt_local = _to_local(dt_fix, offset)
        fila["Timestamp_UTC"] = _fmt(dt_fix)
        fila["Timestamp_Local"] = _fmt(dt_local)

        if t0 is None:
            t0 = dt_fix
        fila["Elapsed_Time_s"] = round((dt_fix - t0).total_seconds(), 3)

        for nombre in ("vtg", "gsa", "gst", "hdt", "rot", "heading2a"):
            muestra = series[nombre].nearest(ts_ms, window_ms)
            if not muestra:
                continue
            for k, v in muestra.items():
                if k == "HDOP_GSA":
                    # El HDOP oficial de la fila es el del $GPGGA; el de $GNGSA
                    # solo se usa como respaldo si el GGA no lo trajo.
                    if fila.get("HDOP") is None:
                        fila["HDOP"] = v
                    continue
                if k in fila:
                    fila[k] = v

        # Heading2A_Roll queda vacio: HEADING2A no entrega alabeo documentado.
        fila["Heading2A_Roll"] = None

        # --- derivadas -------------------------------------------------
        lat, lon = fila["Latitude"], fila["Longitude"]
        if lat0 is None:
            lat0, lon0 = lat, lon
        fila["Distance_From_Start_m"] = _r(nmea.haversine_m(lat0, lon0, lat, lon), 3)

        if prev is None:
            fila["Distance_From_Previous_m"] = 0.0
            fila["Acceleration_m_s2"] = None
            fila["Heading_Change_deg"] = None
        else:
            dt_s = (dt_fix - prev["_dt"]).total_seconds()
            d = nmea.haversine_m(prev["Latitude"], prev["Longitude"], lat, lon)
            fila["Distance_From_Previous_m"] = _r(d, 3)
            if dt_s > 0 and fila["SOG_kn"] is not None and prev["SOG_kn"] is not None:
                dv = (fila["SOG_kn"] - prev["SOG_kn"]) * 0.514444
                fila["Acceleration_m_s2"] = _r(dv / dt_s, 5)
            fila["Heading_Change_deg"] = _r(
                nmea.angle_difference(fila["Heading_deg"], prev["Heading_deg"]), 3)

        if fila["Distance_From_Previous_m"]:
            acumulado += fila["Distance_From_Previous_m"]

        # Porcentaje de las 42 columnas acordadas que quedaron con dato.
        llenas = sum(1 for c in NAV_COLUMNS_BASE if fila.get(c) not in (None, ""))
        fila["Data_Completeness_pct"] = round(100.0 * llenas / len(NAV_COLUMNS_BASE), 1)

        filas.append(fila)
        prev = {"_dt": dt_fix, "Latitude": lat, "Longitude": lon,
                "SOG_kn": fila["SOG_kn"], "Heading_deg": fila["Heading_deg"]}

    if filas:
        filas[-1]["_total_distance"] = acumulado
    return filas


def _build_metadata(vessel, log_info, transit_id, file_name, first_ms, last_ms,
                    nav_rows, total_lines, offset):
    meta = {c: None for c in META_COLUMNS}
    meta.update({k: v for k, v in vessel.items() if k in meta})
    meta.update({k: v for k, v in log_info.items() if k in meta})
    meta["Transit_ID"] = transit_id
    meta["File_Name"] = file_name
    meta["Navigation_Rows"] = len(nav_rows)
    meta["Total_Lines"] = total_lines
    meta["UTC_Offset_Hours"] = offset
    meta["Processed_At_Local"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if first_ms is not None:
        ini, fin = epoch_ms_to_utc(first_ms), epoch_ms_to_utc(last_ms)
        meta["Start_Timestamp_UTC"] = _fmt(ini)
        meta["End_Timestamp_UTC"] = _fmt(fin)
        meta["Start_Timestamp_Local"] = _fmt(_to_local(ini, offset))
        meta["End_Timestamp_Local"] = _fmt(_to_local(fin, offset))
        meta["Duration_s"] = round((fin - ini).total_seconds(), 3)

    if nav_rows:
        meta["Distance_Total_m"] = _r(nav_rows[-1].pop("_total_distance", None), 2)
    return meta


def _default_transit_id(path):
    base = os.path.splitext(os.path.basename(path))[0]
    return re.sub(r"\s+", "_", base.strip())


def _r(value, digits):
    return None if value is None else round(value, digits)
