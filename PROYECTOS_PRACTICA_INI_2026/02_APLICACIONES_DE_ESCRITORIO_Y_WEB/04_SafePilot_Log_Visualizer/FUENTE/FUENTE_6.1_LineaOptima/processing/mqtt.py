# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Capa MQTT de los registros de SafePilot 26.3 (formato de archivo 2.3).

POR QUE EXISTE ESTE MODULO
--------------------------
Los registros nuevos traen una linea que el lector anterior ignoraba por
completo:

    #MQTTMsg:time|?|?|largoTopico|topico|largoPayload|payload

En el transito de CSCL LONG BEACH esa linea es el 75 % del archivo: 863 697 de
1 150 272 lineas. Y no es relleno: ES DONDE VA LA POSICION DEL BUQUE PROPIO.

    $GPGGA en ese archivo ......... 0
    $HEHDT ........................ 16 087
    #MQTTMsg con el buque propio .. 25 815

Sin leer MQTT, el lector antiguo devolvia CERO filas de navegacion para ese
transito y el buque solo se veia por AIS. De ahi venia buena parte del
movimiento a saltos.

QUE TRAE CADA TOPICO  (comprobado, no supuesto)
-----------------------------------------------
El topico declara la procedencia. Medido sobre CSCL LONG BEACH:

    mmsi/<MMSI>/VTSPPU/vessel .............. 427 859   JSON
    area/<n>/<celda>/mmsi/<MMSI>/ESG/A/<n> . 314 932   binario
    area/<n>/<celda>/mmsi/<MMSI>/AIS/<n> ... 120 906   AIS
    mmsi/<MMSI>/AIS/<n> .................... incluido arriba

  · VTSPPU  JSON autodescriptivo. Lleva mmsi, imo, nombre, tipo AIS, las
    cuatro distancias a proa/popa/babor/estribor, calado, posicion en grados
    decimales, cog, sog, rot, hdg y un instante ISO-8601 propio.
  · ESG     Estructura binaria de 90 + largo del nombre bytes. Se describe
    abajo. Es la que lleva al buque propio.
  · AIS     Sentencias NMEA !AIVDM en texto plano, tal cual. Se entregan al
    mismo decodificador AIS que ya usaba el lector para el flujo local, con su
    reensamblador de mensajes multiparte.

POR QUE ESG SE CLASIFICA COMO PPU
---------------------------------
No por su nombre, sino por una medicion. El campo HDG de ESG se comparo con la
sentencia $HEHDT del equipo de a bordo, emparejando cada mensaje con el $HEHDT
mas cercano dentro de 0.6 s, sobre 25 397 parejas del transito de
CSCL LONG BEACH:

    coincidencia EXACTA (<0.0005 grados) ... 62.4 %
    diferencia mediana ..................... 0.00001 grados
    diferencia en el percentil 90 .......... 0.086 grados

No se parece al rumbo del equipo de a bordo: ES el mismo valor. El AIS jamas
podria coincidir asi, porque transmite el rumbo en grados enteros. Ademas ESG
entrega la posicion en dobles de precision completa, mientras que el AIS la
cuantiza a 1/10000 de minuto. Por tanto ESG redistribuye el dato de la propia
PPU, y se clasifica como PPU.

Se conserva SIEMPRE el nombre del feed real (VTSPPU, ESG, AIS, NMEA) en una
columna aparte, de modo que la clasificacion se puede auditar y nada se pierde.
Un topico que no encaje en ninguno queda como "Origen desconocido"; no se le
asigna una fuente por conveniencia.

ESTRUCTURA BINARIA ESG  (deducida y verificada contra #OwnVes y $HEHDT)
-----------------------------------------------------------------------
    offset  tam  campo
    0       3    marca 0x11 0x21 0x80   (por eso el base64 empieza por "ESG")
    3       1    version (1)
    4       8    identificador de emisor
    12      4    largo del nombre (uint32 LE)
    16      n    nombre en ASCII
    16+n    1    indicador (0x14 con bloque estatico, 0x00 sin el)
    +1      4    float  eslora (m)
    +5      4    float  manga (m)
    +9      4    float  (no disponible en los registros vistos)
    +13     4    float  distancia de la proa al punto de referencia (m)
    +17     4    float  desplazamiento transversal (m)
    +21     4    float  (0 en los registros vistos)
    +25     4    float  calado (m)
    +29     4    float  (0 en los registros vistos)
    +33     8    double LATITUD   (grados decimales)
    +41     8    double LONGITUD  (grados decimales)
    +49     4    float  COG (grados)
    +53     4    float  SOG (nudos)
    +57     4    float  ROT (grados/min)
    +61     4    float  HDG (grados)
    +65     9    cola

Verificacion contra el #OwnVes del mismo archivo (CSCL LONG BEACH):

    eslora   ESG 337.000   #OwnVes length 337.00        coincide
    manga    ESG  46.000   #OwnVes width   46.00        coincide
    proa     ESG 258.000   #OwnVes lengthOffset 257.74  coincide al redondeo
    HDG      ESG 246.936   $HEHDT,246.936               identico
    ROT      ESG  -3.859   $HEROT,-3.859                identico

Los campos no disponibles llegan como NaN de 32 bits (0x7FC00000), igual que
los "nan" en texto de #OwnVes.

EL PAYLOAD Y SU LARGO
---------------------
El campo largoPayload cuenta CARACTERES DE BASE64, no bytes binarios. Hay que
tomar exactamente ese numero de caracteres y rellenar el relleno base64 uno
mismo. Si se parte la linea por | sin limite, un payload JSON con | dentro se
rompe; por eso se parte con limite 6.

El archivo se lee en BINARIO y se decodifica con latin-1. Leerlo como UTF-8
con reemplazo corrompe los bytes de los mensajes RTCM y desplaza los campos.
"""

import base64
import json
import math
import re
import struct

try:
    import orjson
except ImportError:
    orjson = None


def _json_carga(payload):
    if orjson is not None:
        try:
            return orjson.loads(payload)
        except (ValueError, TypeError):
            # Mantener la tolerancia del lector original (p. ej. NaN).
            pass
    return json.loads(payload)

# Fuentes logicas que entiende la aplicacion.
FUENTE_PPU = "PPU"
FUENTE_AIS = "AIS"
FUENTE_DESCONOCIDA = "Origen desconocido"

# Nombre del feed real, que se conserva para poder auditar la clasificacion.
FEED_VTSPPU = "VTSPPU"
FEED_ESG = "ESG"
FEED_AIS = "AIS"
FEED_NMEA = "NMEA"

MARCA_ESG = b"\x11\x21\x80"

_MMSI = re.compile(r"(?:^|/)mmsi/(\d+)(?:/|$)")

# Centinela de "no disponible" que usan tanto ESG como #OwnVes.
def _num(valor):
    """float utilizable, o None si es NaN, infinito o no numerico."""
    if valor is None:
        return None
    try:
        v = float(valor)
    except (TypeError, ValueError):
        return None
    if math.isnan(v) or math.isinf(v):
        return None
    return v


def mmsi_de(topico):
    """MMSI que declara el topico, o None."""
    m = _MMSI.search(topico or "")
    return m.group(1) if m else None


def clasificar(topico):
    """
    (fuente logica, nombre del feed) de un topico MQTT.

    La clasificacion se apoya en el topico, que es la procedencia que declara
    el propio archivo. Lo que no se reconoce queda como desconocido: no se le
    asigna una fuente por comodidad.
    """
    t = topico or ""
    if "/VTSPPU/" in t or t.endswith("/VTSPPU"):
        return FUENTE_PPU, FEED_VTSPPU
    if "/ESG/" in t:
        # Clasificado como PPU por la medicion descrita en la cabecera del
        # modulo: su HDG es identico al $HEHDT del equipo de a bordo.
        return FUENTE_PPU, FEED_ESG
    if "/AIS/" in t:
        return FUENTE_AIS, FEED_AIS
    return FUENTE_DESCONOCIDA, t.split("/")[-1] if t else ""


def partir(linea):
    """
    Descompone una linea #MQTTMsg. Devuelve None si no lo es o esta rota.

    Devuelve (epoch_ms, topico, payload) con el payload ya recortado al largo
    que declara el archivo.
    """
    if not linea.startswith("#MQTTMsg"):
        return None
    try:
        cuerpo = linea.split(":", 1)[1]
    except IndexError:
        return None
    # limite 6: el payload puede contener | y no debe partirse
    p = cuerpo.split("|", 6)
    if len(p) < 7:
        return None
    try:
        t = int(p[0])
        largo = int(p[5])
    except ValueError:
        return None
    return t, p[4], p[6][:largo] if largo > 0 else p[6].strip()


def decodificar_vtsppu(payload):
    """
    Mensaje JSON de VTSPPU. Devuelve un dict normalizado o None.

    Trae instante propio, que es mejor que la hora de recepcion del MQTT.
    """
    try:
        j = _json_carga(payload)
    except (ValueError, TypeError):
        return None
    msg = j.get("message")
    if not isinstance(msg, dict):
        return None
    est = msg.get("static") or {}
    din = msg.get("dynamic") or {}
    pos = din.get("position") or {}
    lat, lon = _num(pos.get("latitude")), _num(pos.get("longitude"))
    if lat is None or lon is None:
        return None
    return {
        "MMSI": str(est.get("mmsi")) if est.get("mmsi") else None,
        "IMO": str(est.get("imo")) if est.get("imo") else None,
        "Vessel_Name": (est.get("name") or "").strip() or None,
        "AIS_Type_Code": est.get("ais_ship_type"),
        "Dim_Bow_m": _num(est.get("bow_dist")),
        "Dim_Stern_m": _num(est.get("stern_dist")),
        "Dim_Port_m": _num(est.get("port_dist")),
        "Dim_Starboard_m": _num(est.get("starboard_dist")),
        "Draft_m": _num(est.get("draught")),
        "Latitude": lat,
        "Longitude": lon,
        "COG_deg": _num(din.get("cog")),
        "SOG_kn": _num(din.get("sog")),
        "ROT_deg_min": _num(din.get("rot")),
        "Heading_deg": _num(din.get("hdg")),
        "Instante_ISO": din.get("time"),
    }


def decodificar_esg(binario):
    """
    Estructura binaria ESG. Devuelve un dict normalizado o None.

    La disposicion esta descrita y verificada en la cabecera del modulo.
    """
    b = binario
    if len(b) < 20 or b[:3] != MARCA_ESG:
        return None
    try:
        largo_nombre = struct.unpack_from("<I", b, 12)[0]
    except struct.error:
        return None
    if largo_nombre > 64 or 16 + largo_nombre + 65 > len(b):
        return None
    nombre = b[16:16 + largo_nombre].decode("ascii", "replace").strip()
    base = 16 + largo_nombre
    try:
        eslora, manga, _r1, proa, travs, _r2, calado, _r3 = struct.unpack_from(
            "<8f", b, base + 1)
        lat, lon = struct.unpack_from("<2d", b, base + 33)
        cog, sog, rot, hdg = struct.unpack_from("<4f", b, base + 49)
    except struct.error:
        return None
    lat, lon = _num(lat), _num(lon)
    if lat is None or lon is None or not (-90.0 <= lat <= 90.0):
        return None
    if not (-180.0 <= lon <= 180.0):
        return None
    d = {
        "Vessel_Name": nombre or None,
        "Latitude": lat,
        "Longitude": lon,
        "COG_deg": _num(cog),
        "SOG_kn": _num(sog),
        "ROT_deg_min": _num(rot),
        "Heading_deg": _num(hdg),
        "Length_m": _num(eslora),
        "Beam_m": _num(manga),
        "Draft_m": _num(calado),
        "Length_Offset_m": _num(proa),
        "Width_Offset_m": _num(travs),
    }
    # Las cuatro distancias desde el punto de referencia, cuando el mensaje
    # trae eslora, manga y la distancia a la proa. Misma convencion que
    # processing/parser.dimensiones_buque_propio: el offset se mide DESDE LA
    # PROA, comprobado alli contra el AIS tipo 5 del propio buque.
    if d["Length_m"] and d["Beam_m"] and d["Length_Offset_m"] is not None:
        proa_m = d["Length_Offset_m"]
        if 0.0 <= proa_m <= d["Length_m"]:
            d["Dim_Bow_m"] = round(proa_m, 2)
            d["Dim_Stern_m"] = round(d["Length_m"] - proa_m, 2)
            medio = d["Beam_m"] / 2.0
            lado = d["Width_Offset_m"] or 0.0
            babor = medio + lado
            if 0.0 <= babor <= d["Beam_m"]:
                d["Dim_Port_m"] = round(babor, 2)
                d["Dim_Starboard_m"] = round(d["Beam_m"] - babor, 2)
    return d


def sentencia_nmea(linea):
    """
    Sentencia NMEA que transporta una linea #MQTTMsg del feed AIS, o None.

    El feed AIS no reempaqueta nada: publica el !AIVDM tal cual. Se devuelve
    para que lo procese el mismo decodificador y el mismo reensamblador de
    multiparte que ya atiende al flujo local, en vez de duplicar esa logica.
    """
    partes = partir(linea)
    if partes is None:
        return None
    _t, topico, payload = partes
    _fuente, feed = clasificar(topico)
    if feed != FEED_AIS:
        return None
    s = (payload or "").strip()
    return s if s[:1] in ("!", "$") else None


def decodificar_partido(partes):
    """
    Igual que decodificar(), pero partiendo de la linea YA analizada.

    Quien lee el archivo llama a partir() una sola vez y usa esto: analizar la
    misma linea dos veces, una para mirar si es AIS y otra para decodificarla,
    costaba un recorrido de mas por cada uno de los cientos de miles de
    mensajes del transito.
    """
    if partes is None:
        return None
    t_ms, topico, payload = partes
    fuente, feed = clasificar(topico)
    mmsi = mmsi_de(topico)

    datos = None
    if feed == FEED_VTSPPU:
        datos = decodificar_vtsppu(payload)
    else:
        s = payload.strip()
        if not s:
            return None
        if s[0] == "{":
            datos = decodificar_vtsppu(s)
        else:
            relleno = s + "=" * (-len(s) % 4)
            try:
                crudo = base64.b64decode(relleno)
            except Exception:
                return None
            if crudo[:3] == MARCA_ESG:
                datos = decodificar_esg(crudo)
    if not datos:
        return None
    datos["Epoch_ms"] = t_ms
    datos["Fuente"] = fuente
    datos["Feed"] = feed
    datos["Topico"] = topico
    if mmsi and not datos.get("MMSI"):
        datos["MMSI"] = mmsi
    return datos


def decodificar(linea):
    """
    Lee una linea #MQTTMsg completa.

    Devuelve un dict con la muestra y su procedencia, o None si la linea no
    aporta una posicion utilizable. Nunca lanza por un payload corrupto: un
    mensaje roto se descarta y se sigue leyendo.
    """
    partes = partir(linea)
    if partes is None:
        return None
    t_ms, topico, payload = partes
    fuente, feed = clasificar(topico)
    mmsi = mmsi_de(topico)

    datos = None
    if feed == FEED_VTSPPU:
        datos = decodificar_vtsppu(payload)
    else:
        s = payload.strip()
        if not s:
            return None
        if s[0] == "{":
            # algun feed publica JSON en un topico que no es VTSPPU
            datos = decodificar_vtsppu(s)
        else:
            relleno = s + "=" * (-len(s) % 4)
            try:
                crudo = base64.b64decode(relleno)
            except Exception:
                return None
            if crudo[:3] == MARCA_ESG:
                datos = decodificar_esg(crudo)
    if not datos:
        return None

    datos["Epoch_ms"] = t_ms
    datos["Fuente"] = fuente
    datos["Feed"] = feed
    datos["Topico"] = topico
    if mmsi and not datos.get("MMSI"):
        datos["MMSI"] = mmsi
    return datos
