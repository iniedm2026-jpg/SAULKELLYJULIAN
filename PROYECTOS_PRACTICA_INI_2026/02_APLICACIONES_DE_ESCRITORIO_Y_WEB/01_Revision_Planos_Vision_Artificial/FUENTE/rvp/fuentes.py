"""Fuentes para dibujar planos de Inventor: Arial/Times del sistema y una copia Unicode de AIGDT.

AIGDT (símbolos GD&T de Autodesk) solo trae una tabla de caracteres de símbolos: la letra «n» dibuja ⌀,
«j» dibuja ⌖, etc. La aplicación no redistribuye esa fuente: si está instalada en Windows, genera en la
carpeta de la aplicación una copia que asigna cada glifo a su carácter Unicode, para que el PDF tenga
texto con los símbolos reales. Sin AIGDT se usa Segoe UI Symbol.
"""
from __future__ import annotations

import os
import threading
from pathlib import Path

from .rutas import CARPETA_BASE

CARPETA_FUENTES = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
ARCHIVOS = {
    ("arial", False): "arial.ttf", ("arial", True): "arialbd.ttf",
    ("tahoma", False): "tahoma.ttf", ("tahoma", True): "tahomabd.ttf",
    ("times new roman", False): "times.ttf", ("times new roman", True): "timesbd.ttf",
    ("calibri", False): "calibri.ttf", ("calibri", True): "calibrib.ttf",
    ("isocpeur", False): "isocpeur.ttf", ("isocpeur", True): "isocpeur.ttf",
}

# Carácter de AIGDT → símbolo Unicode (fuente AutoCAD/Inventor GDT)
AIGDT_UNICODE = {
    "a": "∠", "b": "⊥", "c": "⏥", "d": "⌓", "e": "○", "f": "∥", "g": "⌭", "h": "↗", "i": "⌯", "j": "⌖",
    "k": "⌒", "l": "Ⓛ", "m": "Ⓜ", "n": "⌀", "o": "□", "p": "Ⓟ", "q": "℄", "r": "◎", "s": "Ⓢ", "t": "⌰",
    "u": "⏤", "v": "⌴", "w": "⌵", "x": "↧", "y": "⌲", "z": "⌳", "`": "±", "^": "⌒",
}

# Orden estándar de los glifos de Macintosh (tabla «post» de TrueType, 258 glifos) → carácter; «\x00» si no tiene.
# AutoCAD incrusta Arial con caracteres sin Unicode (U+FFFD) que se leen por este orden: glifo = ASCII − 29,
# 131 = «°», 147 = «±» (documento._fuentes_orden_mac).
ORDEN_MAC = (
    '\x00\x00\x00 !"#$%&\'()*+,-./0123456789:;<'
    '=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\'
    ']^_`abcdefghijklmnopqrstuvwxyz{|'
    '}~ÄÅÇÉÑÖÜáàâäãåçéèêëíìîïñóòôöõúù'
    'ûü†°¢£§•¶ß®©™´¨≠ÆØ∞±≤≥¥µ∂∑∏π∫ªºΩ'
    'æø¿¡¬√ƒ≈∆«»… ÀÃÕŒœ–—“”‘’÷◊ÿŸ⁄¤‹›'
    'ﬁﬂ‡·‚„‰ÂÊÁËÈÍÎÏÌÓÔ\x00ÒÚÛÙıˆ˜¯˘˙˚¸˝'
    '˛ˇŁłŠšŽž¦ÐðÝýÞþ−×¹²³½¼¾₣ĞğİŞşĆćČ'
    'čđ'
)
_bloqueo = threading.Lock()


def a_unicode_aigdt(texto: str) -> str:
    return "".join(AIGDT_UNICODE.get(c, c) for c in texto)


def glifo_mac(gid: int) -> int | None:
    """Código Unicode del glifo número gid en el orden estándar de Mac, o None si no tiene carácter."""
    if 0 <= gid < len(ORDEN_MAC) and ORDEN_MAC[gid] != "\x00":
        return ord(ORDEN_MAC[gid])
    return None


def ruta_aigdt() -> Path | None:
    """Copia Unicode de AIGDT en la carpeta de la aplicación (se genera una vez). None si no hay AIGDT."""
    destino = CARPETA_BASE / "fuentes" / "AIGDT_unicode.ttf"
    if destino.exists():
        return destino
    origen = next((CARPETA_FUENTES / n for n in ("AIGDT___.TTF", "aigdt___.ttf") if (CARPETA_FUENTES / n).exists()), None)
    if origen is None:
        return None
    with _bloqueo:
        if destino.exists():
            return destino
        try:
            from fontTools.ttLib import TTFont
        except ImportError:
            return None
        fuente = TTFont(str(origen))
        mapa = fuente.getBestCmap() or {}
        if not mapa:  # fuente de símbolos: solo tiene la tabla (3, 0)
            for t in fuente["cmap"].tables:
                if t.platformID == 3 and t.cmap:
                    mapa.update(t.cmap)
        nuevo = {}
        for codigo, glifo in mapa.items():
            if 0xF000 <= codigo <= 0xF0FF:  # tabla de símbolos: los caracteres están desplazados a U+F0xx
                codigo -= 0xF000
            c = chr(codigo)
            if c in AIGDT_UNICODE:
                nuevo[ord(AIGDT_UNICODE[c])] = glifo  # el glifo queda solo con su símbolo Unicode
            elif codigo < 0x80:
                nuevo[codigo] = glifo
        tablas = [t for t in fuente["cmap"].tables if t.platformID == 3]
        for t in tablas:
            t.platEncID = 1
            t.format = 4 if max(nuevo) <= 0xFFFF else 12
            t.cmap = dict(nuevo)
        fuente["cmap"].tables = [tablas[0]] if tablas else fuente["cmap"].tables
        destino.parent.mkdir(parents=True, exist_ok=True)
        temporal = destino.with_suffix(".tmp")
        fuente.save(str(temporal))
        os.replace(temporal, destino)
    return destino


def archivo_fuente(nombre: str, negrita: bool) -> Path:
    """Archivo TTF para una fuente de Inventor; Arial si no está instalada."""
    clave = (nombre or "arial").strip().lower()
    if clave == "aigdt":
        ruta = ruta_aigdt()
        if ruta:
            return ruta
        simbolos = CARPETA_FUENTES / "seguisym.ttf"
        if simbolos.exists():
            return simbolos
        clave = "arial"
    archivo = ARCHIVOS.get((clave, negrita)) or ARCHIVOS[("arial", negrita)]
    ruta = CARPETA_FUENTES / archivo
    return ruta if ruta.exists() else CARPETA_FUENTES / ARCHIVOS[("arial", negrita)]
