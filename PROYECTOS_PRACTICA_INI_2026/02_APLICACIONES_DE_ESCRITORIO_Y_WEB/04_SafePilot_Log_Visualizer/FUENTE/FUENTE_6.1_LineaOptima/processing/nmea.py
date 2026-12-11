# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Utilidades NMEA 0183 / NovAtel ASCII y decodificación AIS (AIVDM).

Todo lo implementado aquí proviene de formatos públicos y estándar:
  - NMEA 0183 (checksum XOR, coordenadas ddmm.mmmm)
  - NovAtel OEM ASCII (encabezado con ';' y checksum CRC32 hexadecimal)
  - ITU-R M.1371 / AIVDM (armadura de 6 bits)
No se inventa el significado de sentencias propietarias no documentadas.
"""

import math
import re
from functools import lru_cache

# ---------------------------------------------------------------------------
# Troceo de payloads
# ---------------------------------------------------------------------------

# Un mensaje de red de SafePilot puede contener VARIAS sentencias pegadas
# (el log guarda el trozo TCP tal cual) e incluso una sentencia cortada a la
# mitad. Cortamos delante de cada '$', '!' o '#' seguido de una letra.
_SENTENCE_SPLIT = re.compile(r"(?=[$!#][A-Za-z])")


def split_sentences(payload):
    """Devuelve la lista de sentencias contenidas en un payload de red."""
    if not payload:
        return []
    return [s for s in (p.strip() for p in _SENTENCE_SPLIT.split(payload)) if s]


def sentence_header(sentence):
    """'$GPGGA,181302.00,...' -> '$GPGGA'. Devuelve '' si no aplica."""
    m = re.match(r"^([$!#][A-Za-z0-9_]{2,12})[,;]", sentence)
    return m.group(1) if m else ""


# ---------------------------------------------------------------------------
# Checksums
# ---------------------------------------------------------------------------

@lru_cache(maxsize=8192)
def nmea_checksum_ok(sentence):
    """
    Valida el checksum XOR de una sentencia NMEA ('$...*HH' o '!...*HH').

    Devuelve True/False si hay checksum, o None si la sentencia no lo trae
    (típicamente porque quedó truncada entre dos trozos TCP).
    """
    if not sentence or sentence[0] not in "$!":
        return None
    star = sentence.rfind("*")
    if star < 0 or star + 3 > len(sentence):
        return None
    try:
        expected = int(sentence[star + 1:star + 3], 16)
    except ValueError:
        return None
    acc = 0
    for ch in sentence[1:star]:
        acc ^= ord(ch)
    return acc == expected


def novatel_is_complete(sentence):
    """
    Una sentencia NovAtel ASCII completa termina en '*' + 8 hex.
    No validamos el CRC32 (no aporta al objetivo y encarece el recorrido),
    solo comprobamos que el mensaje no quedó truncado.
    """
    return bool(re.search(r"\*[0-9A-Fa-f]{8}\s*$", sentence))


def is_complete(sentence):
    """True si la sentencia parece íntegra (no cortada por el troceo TCP)."""
    if not sentence:
        return False
    if sentence[0] == "#":
        return novatel_is_complete(sentence)
    return nmea_checksum_ok(sentence) is not None


# ---------------------------------------------------------------------------
# Conversiones
# ---------------------------------------------------------------------------

def to_float(value):
    """Convierte a float tolerando vacíos, 'nan', '-' y basura."""
    if value is None:
        return None
    value = str(value).strip()
    if not value or value in ("-", "nan", "NaN", "N/A"):
        return None
    try:
        out = float(value)
    except ValueError:
        return None
    return None if math.isnan(out) else out


def to_int(value):
    f = to_float(value)
    return None if f is None else int(f)


def nmea_to_decimal(coord, hemisphere):
    """
    Convierte coordenadas NMEA ddmm.mmmm / dddmm.mmmm a grados decimales.

        '0853.3058637', 'N' ->   8.888431
        '07930.0310692', 'W' -> -79.500518

    Los minutos son SIEMPRE los dos últimos dígitos de la parte entera,
    independientemente de si es latitud (2 dígitos de grado) o longitud (3).
    """
    if coord is None or hemisphere is None:
        return None
    coord = str(coord).strip()
    hemisphere = str(hemisphere).strip().upper()
    if not coord or hemisphere not in ("N", "S", "E", "W"):
        return None
    try:
        value = float(coord)
    except ValueError:
        return None
    degrees = int(value // 100)
    minutes = value - degrees * 100
    if minutes >= 60.0:
        return None
    decimal = degrees + minutes / 60.0
    if hemisphere in ("S", "W"):
        decimal = -decimal
    return decimal


EARTH_RADIUS_M = 6371008.8  # radio medio WGS-84 (IUGG)


def haversine_m(lat1, lon1, lat2, lon2):
    """Distancia ortodrómica en metros entre dos puntos en grados decimales."""
    if None in (lat1, lon1, lat2, lon2):
        return None
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(min(1.0, math.sqrt(a)))


def angle_difference(a, b):
    """Diferencia angular a-b normalizada al rango (-180, 180]."""
    if a is None or b is None:
        return None
    d = (a - b + 180.0) % 360.0 - 180.0
    return 180.0 if d == -180.0 else d


# ---------------------------------------------------------------------------
# Tablas de significado (estándar NMEA 0183 / ITU-R M.1371)
# ---------------------------------------------------------------------------

GGA_FIX_QUALITY = {
    0: "Sin fijo (inválido)",
    1: "GPS autónomo (SPS)",
    2: "Diferencial (DGPS/SBAS)",
    3: "PPS",
    4: "RTK fijo",
    5: "RTK flotante",
    6: "Estimado (navegación a estima)",
    7: "Entrada manual",
    8: "Simulación",
    9: "WAAS",
}

GSA_FIX_MODE = {1: "Sin fijo", 2: "2D", 3: "3D"}

AIS_MESSAGE_TYPES = {
    1: "Informe de posición (Clase A)",
    2: "Informe de posición asignado (Clase A)",
    3: "Informe de posición por interrogación (Clase A)",
    4: "Informe de estación base",
    5: "Datos estáticos y de viaje (Clase A)",
    9: "Informe de posición de aeronave SAR",
    18: "Informe de posición estándar (Clase B)",
    19: "Informe de posición extendido (Clase B)",
    21: "Ayuda a la navegación",
    24: "Datos estáticos (Clase B)",
    27: "Informe de posición de largo alcance",
}

AIS_NAV_STATUS = {
    0: "En navegación con motor",
    1: "Fondeado",
    2: "Sin gobierno",
    3: "Maniobrabilidad restringida",
    4: "Restringido por su calado",
    5: "Amarrado",
    6: "Varado",
    7: "Dedicado a la pesca",
    8: "En navegación a vela",
    11: "Remolcando por popa",
    12: "Remolcando por proa",
    14: "AIS-SART / MOB / EPIRB",
    15: "No definido",
}


# ---------------------------------------------------------------------------
# Decodificación AIVDM (armadura de 6 bits, ITU-R M.1371)
# ---------------------------------------------------------------------------

_AIS_SIXBIT_CHARS = (
    "@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_ !\"#$%&'()*+,-./0123456789:;<=>?"
)


# Tabla de los 128 caracteres posibles al blindaje de 6 bits del AIS. Se
# calcula una vez al importar. Antes se llamaba a format(c, "06b") por cada
# caracter de cada sentencia: con 218 929 sentencias en un solo transito eso
# eran casi un millon de llamadas.
_SEIS_BITS = {}
for _c in range(128):
    _v = _c - 48
    if _v > 40:
        _v -= 8
    if 0 <= _v <= 63:
        _SEIS_BITS[chr(_c)] = format(_v, "06b")


def _ais_bitstring(payload):
    """Carga AIS a cadena de bits. Devuelve "" si algun caracter no es valido."""
    tabla = _SEIS_BITS
    try:
        return "".join([tabla[ch] for ch in payload])
    except KeyError:
        return ""


def _u(bits, start, length):
    chunk = bits[start:start + length]
    return int(chunk, 2) if len(chunk) == length else None


def _i(bits, start, length):
    value = _u(bits, start, length)
    if value is None:
        return None
    if value >= (1 << (length - 1)):
        value -= (1 << length)
    return value


def _text(bits, start, chars):
    out = []
    for k in range(chars):
        code = _u(bits, start + 6 * k, 6)
        if code is None:
            break
        out.append(_AIS_SIXBIT_CHARS[code])
    return "".join(out).split("@")[0].strip()


AIS_SHIP_TYPES = {
    20: "Nave de efecto suelo (WIG)",
    30: "Pesca",
    31: "Remolcador",
    32: "Remolcador (remolque largo)",
    33: "Draga u obra submarina",
    34: "Buceo",
    35: "Militar",
    36: "Vela",
    37: "Embarcación de recreo",
    40: "Nave de alta velocidad",
    50: "Lancha de práctico",
    51: "Búsqueda y rescate",
    52: "Remolcador de puerto",
    53: "Embarcación de servicio de puerto",
    54: "Anticontaminación",
    55: "Fuerza pública",
    56: "Auxiliar",
    57: "Auxiliar",
    58: "Transporte médico",
    59: "Buque especial",
    60: "Pasaje",
    70: "Carga",
    80: "Tanquero",
    90: "Otro tipo",
}


def tipo_de_buque(codigo):
    """Traduce el código de tipo de buque de ITU-R M.1371."""
    if codigo is None or codigo == 0:
        return None
    exacto = AIS_SHIP_TYPES.get(codigo)
    if exacto:
        return exacto
    decena = (codigo // 10) * 10
    base = AIS_SHIP_TYPES.get(decena)
    if base is None:
        return "Tipo %d" % codigo
    # el segundo dígito indica la carga transportada (1=peligrosa A, etc.)
    matiz = {1: " (carga peligrosa A)", 2: " (carga peligrosa B)",
             3: " (carga peligrosa C)", 4: " (carga peligrosa D)"}
    return base + matiz.get(codigo % 10, "")


def _coordenada(crudo, divisor, no_disponible):
    if crudo is None or crudo == no_disponible:
        return None
    return crudo / divisor


def decodificar_bits(bits, canal=None):
    """
    Decodifica el contenido binario de un mensaje AIS ya reensamblado.

    Solo se leen campos definidos en ITU-R M.1371; nada se infiere.
    """
    if bits is None or len(bits) < 38:
        return None
    msg_type = _u(bits, 0, 6)
    out = {
        "Tipo_AIS": msg_type,
        "Tipo_AIS_Desc": AIS_MESSAGE_TYPES.get(msg_type, "Tipo %s" % msg_type),
        "MMSI": _u(bits, 8, 30),
        "Canal": canal or None,
    }

    if msg_type in (1, 2, 3) and len(bits) >= 137:
        status = _u(bits, 38, 4)
        rot_raw = _i(bits, 42, 8)
        sog_raw = _u(bits, 50, 10)
        cog_raw = _u(bits, 116, 12)
        hdg_raw = _u(bits, 128, 9)
        out.update({
            "Estado_Navegacion": AIS_NAV_STATUS.get(status),
            "ROT_deg_min": None if rot_raw in (None, -128) else
                           math.copysign((rot_raw / 4.733) ** 2, rot_raw),
            "SOG_kn": None if sog_raw in (None, 1023) else sog_raw / 10.0,
            "Longitude": _coordenada(_i(bits, 61, 28), 600000.0, 0x6791AC0),
            "Latitude": _coordenada(_i(bits, 89, 27), 600000.0, 0x3412140),
            "COG_deg": None if cog_raw in (None, 3600) else cog_raw / 10.0,
            "Heading_deg": None if hdg_raw in (None, 511) else float(hdg_raw),
        })

    elif msg_type == 18 and len(bits) >= 133:
        sog_raw = _u(bits, 46, 10)
        cog_raw = _u(bits, 112, 12)
        hdg_raw = _u(bits, 124, 9)
        out.update({
            "SOG_kn": None if sog_raw in (None, 1023) else sog_raw / 10.0,
            "Longitude": _coordenada(_i(bits, 57, 28), 600000.0, 0x6791AC0),
            "Latitude": _coordenada(_i(bits, 85, 27), 600000.0, 0x3412140),
            "COG_deg": None if cog_raw in (None, 3600) else cog_raw / 10.0,
            "Heading_deg": None if hdg_raw in (None, 511) else float(hdg_raw),
        })

    elif msg_type == 19 and len(bits) >= 271:
        sog_raw = _u(bits, 46, 10)
        cog_raw = _u(bits, 112, 12)
        hdg_raw = _u(bits, 124, 9)
        out.update({
            "SOG_kn": None if sog_raw in (None, 1023) else sog_raw / 10.0,
            "Longitude": _coordenada(_i(bits, 57, 28), 600000.0, 0x6791AC0),
            "Latitude": _coordenada(_i(bits, 85, 27), 600000.0, 0x3412140),
            "COG_deg": None if cog_raw in (None, 3600) else cog_raw / 10.0,
            "Heading_deg": None if hdg_raw in (None, 511) else float(hdg_raw),
            "Vessel_Name": _text(bits, 143, 20) or None,
            "Vessel_Type": tipo_de_buque(_u(bits, 263, 8)),
        })

    elif msg_type == 5 and len(bits) >= 422:
        # Datos estáticos y de viaje (Clase A). Llega partido en dos
        # fragmentos, por eso hay que reensamblar antes de leerlo.
        proa = _u(bits, 240, 9)
        popa = _u(bits, 249, 9)
        babor = _u(bits, 258, 6)
        estribor = _u(bits, 264, 6)
        calado = _u(bits, 294, 8)
        out.update({
            "IMO": _u(bits, 40, 30) or None,
            "Call_Sign": _text(bits, 70, 7) or None,
            "Vessel_Name": _text(bits, 112, 20) or None,
            "Vessel_Type": tipo_de_buque(_u(bits, 232, 8)),
            "Length_m": (proa + popa) if (proa or popa) else None,
            "Beam_m": (babor + estribor) if (babor or estribor) else None,
            "Draft_m": (calado / 10.0) if calado else None,
            "Destino": _text(bits, 302, 20) or None,
            # Las cuatro distancias van referidas a la ANTENA, no al centro
            # del casco (ITU-R M.1371). Hacen falta para dibujar el buque en
            # su sitio: la suma pierde donde esta instalado el equipo.
            "Dim_Bow_m": proa if (proa or popa) else None,
            "Dim_Stern_m": popa if (proa or popa) else None,
            "Dim_Port_m": babor if (babor or estribor) else None,
            "Dim_Starboard_m": estribor if (babor or estribor) else None,
            "Dim_Source": "AIS tipo 5" if (proa or popa) else None,
        })

    elif msg_type == 24 and len(bits) >= 40:
        parte = _u(bits, 38, 2)
        if parte == 0 and len(bits) >= 160:
            out["Vessel_Name"] = _text(bits, 40, 20) or None
        elif parte == 1 and len(bits) >= 162:
            proa = _u(bits, 132, 9)
            popa = _u(bits, 141, 9)
            babor = _u(bits, 150, 6)
            estribor = _u(bits, 156, 6)
            out.update({
                "Vessel_Type": tipo_de_buque(_u(bits, 40, 8)),
                "Call_Sign": _text(bits, 90, 7) or None,
                "Length_m": (proa + popa) if (proa or popa) else None,
                "Beam_m": (babor + estribor) if (babor or estribor) else None,
                "Dim_Bow_m": proa if (proa or popa) else None,
                "Dim_Stern_m": popa if (proa or popa) else None,
                "Dim_Port_m": babor if (babor or estribor) else None,
                "Dim_Starboard_m": estribor if (babor or estribor) else None,
                "Dim_Source": "AIS tipo 24" if (proa or popa) else None,
            })

    elif msg_type == 21 and len(bits) >= 219:
        out.update({
            "Vessel_Name": _text(bits, 43, 20) or None,
            "Longitude": _coordenada(_i(bits, 164, 28), 600000.0, 0x6791AC0),
            "Latitude": _coordenada(_i(bits, 192, 27), 600000.0, 0x3412140),
        })

    return out


def decode_aivdm(sentence):
    """
    Decodifica una sentencia !AIVDM/!AIVDO de un solo fragmento.

    Los mensajes partidos en varios fragmentos necesitan ReensambladorAIS;
    aquí solo se informa de que lo son.
    """
    fields = sentence.split(",")
    if len(fields) < 7:
        return None
    try:
        total = int(fields[1])
        part = int(fields[2])
    except ValueError:
        return None
    payload = fields[5]
    if total != 1 or part != 1 or not payload:
        return {"Multifragmento": True, "Fragmentos": total, "Fragmento": part}
    return decodificar_bits(_ais_bitstring(payload), fields[4])


class ReensambladorAIS(object):
    """
    Junta los fragmentos de los mensajes AIS partidos.

    Los mensajes tipo 5 (nombre, IMO, indicativo y dimensiones de los buques
    de Clase A) SIEMPRE llegan en dos fragmentos. Sin reensamblarlos el
    registro de embarcaciones se queda casi sin nombres: en el log de
    referencia, 47 nombres para 435 embarcaciones.

    Formato: !AIVDM,<total>,<parte>,<secuencia>,<canal>,<carga>,<relleno>*CS
    Los fragmentos se agrupan por (canal, secuencia); los bits de relleno del
    último fragmento se descartan al unir.
    """

    def __init__(self, maximo_pendientes=200):
        self._pendientes = {}
        self._orden = []
        self._maximo = maximo_pendientes
        self.descartados = 0

    def agregar(self, sentence):
        """Devuelve el mensaje decodificado cuando ya está completo, o None."""
        campos = sentence.split(",")
        if len(campos) < 7:
            return None
        try:
            total = int(campos[1])
            parte = int(campos[2])
            relleno = int((campos[6].split("*")[0] or "0").strip() or 0)
        except ValueError:
            return None
        carga = campos[5]
        canal = campos[4]
        if not carga:
            return None

        if total == 1:
            return decodificar_bits(_ais_bitstring(carga), canal)

        clave = (canal, campos[3])
        registro = self._pendientes.get(clave)
        if registro is None or registro["total"] != total or parte == 1:
            if clave not in self._pendientes:
                self._orden.append(clave)
            registro = {"total": total, "partes": {}, "relleno": 0}
            self._pendientes[clave] = registro
            self._recortar()
        registro["partes"][parte] = carga
        if parte == total:
            registro["relleno"] = relleno

        if len(registro["partes"]) != total:
            return None

        self._pendientes.pop(clave, None)
        try:
            self._orden.remove(clave)
        except ValueError:
            pass
        bits = "".join(_ais_bitstring(registro["partes"][i])
                       for i in range(1, total + 1))
        if registro["relleno"]:
            bits = bits[:-registro["relleno"]]
        return decodificar_bits(bits, canal)

    def _recortar(self):
        """Descarta los fragmentos huérfanos más viejos."""
        while len(self._orden) > self._maximo:
            viejo = self._orden.pop(0)
            if self._pendientes.pop(viejo, None) is not None:
                self.descartados += 1

    def pendientes(self):
        return len(self._pendientes)
