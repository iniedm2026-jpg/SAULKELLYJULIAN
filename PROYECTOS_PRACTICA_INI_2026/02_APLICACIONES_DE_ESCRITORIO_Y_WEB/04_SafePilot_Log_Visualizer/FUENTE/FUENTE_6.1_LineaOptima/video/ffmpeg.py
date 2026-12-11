# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Envoltura de FFmpeg.

El binario viaja DENTRO del ejecutable (lo aporta imageio-ffmpeg y build.spec
lo empaqueta), asi que la generacion de video funciona en un equipo donde
FFmpeg no este instalado. Si aun asi no se encontrara, se avisa al usuario en
vez de fallar sin explicacion.

Los fotogramas se le pasan a FFmpeg por la entrada estandar como BGRA en
crudo: no hace falta escribir miles de PNG temporales en disco.
"""

import os
import subprocess
import threading
import sys

from app import recursos

CALIDADES = {
    # etiqueta -> (crf, preset)  crf menor = mas calidad y mas peso
    "Alta": (18, "medium"),
    "Media": (23, "medium"),
    "Optimizada": (28, "veryfast"),
}


class FFmpegNoDisponible(RuntimeError):
    pass


def ruta_ffmpeg() -> str:
    return recursos.ffmpeg()


def disponible() -> bool:
    return bool(ruta_ffmpeg())


def version() -> str:
    exe = ruta_ffmpeg()
    if not exe:
        return ""
    try:
        salida = subprocess.run([exe, "-version"], capture_output=True,
                                text=True, timeout=15,
                                creationflags=_sin_consola())
        return (salida.stdout or "").split("\n")[0]
    except Exception:
        return ""


def _sin_consola():
    """Evita que aparezca una ventana negra al lanzar FFmpeg en Windows."""
    if sys.platform.startswith("win"):
        return getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    return 0


class Codificador(object):
    """
    Recibe fotogramas BGRA y escribe un MP4 (H.264).

        cod = Codificador(ruta, 1920, 1080, 30, "Alta")
        cod.abrir()
        cod.escribir(bytes_del_fotograma)
        ...
        cod.cerrar()
    """

    def __init__(self, destino, ancho, alto, fps, calidad="Alta"):
        self.destino = destino
        # H.264 exige dimensiones pares
        self.ancho = int(ancho) - (int(ancho) % 2)
        self.alto = int(alto) - (int(alto) % 2)
        self.fps = int(fps)
        self.calidad = calidad
        self._proceso = None
        self._errores = []
        self._lector_error = None

    def comando(self):
        exe = ruta_ffmpeg()
        if not exe:
            raise FFmpegNoDisponible(
                "No se encontro FFmpeg. La generacion de video no esta "
                "disponible en este equipo.")
        crf, preset = CALIDADES.get(self.calidad, CALIDADES["Alta"])
        return [
            exe, "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "bgra",
            "-s", "%dx%d" % (self.ancho, self.alto),
            "-r", str(self.fps),
            "-i", "-",
            "-an",
            "-vcodec", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", preset,
            "-crf", str(crf),
            "-movflags", "+faststart",
            self.destino,
        ]

    def abrir(self):
        carpeta = os.path.dirname(os.path.abspath(self.destino))
        if carpeta and not os.path.isdir(carpeta):
            os.makedirs(carpeta, exist_ok=True)
        self._proceso = subprocess.Popen(
            self.comando(),
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            creationflags=_sin_consola())
        self._errores = []
        self._lector_error = threading.Thread(
            target=self._drenar_error, args=(self._proceso.stderr,), daemon=True)
        self._lector_error.start()

    def _drenar_error(self, pipe):
        # FFmpeg escribe progreso en stderr. Si nadie lo consume durante
        # la codificacion, el pipe se llena y ambos procesos se detienen.
        try:
            for linea in iter(pipe.readline, b''):
                self._errores.append(linea.decode('utf-8', 'replace'))
                if len(self._errores) > 200:
                    del self._errores[:-200]
        finally:
            pipe.close()

    def escribir(self, datos: bytes):
        if self._proceso is None or self._proceso.stdin is None:
            raise RuntimeError("El codificador no esta abierto")
        try:
            self._proceso.stdin.write(datos)
        except (BrokenPipeError, OSError) as err:
            raise RuntimeError("FFmpeg cerro la conexion: %s\n%s"
                               % (err, self.mensaje_error()))

    def cerrar(self):
        """Cierra y espera. Devuelve el codigo de salida de FFmpeg."""
        if self._proceso is None:
            return 0
        try:
            if self._proceso.stdin:
                self._proceso.stdin.close()
        except OSError:
            pass
        codigo = self._proceso.wait()
        if self._lector_error is not None:
            self._lector_error.join(timeout=2)
        self._proceso = None
        return codigo

    def abortar(self):
        if self._proceso is None:
            return
        try:
            self._proceso.kill()
            self._proceso.wait(timeout=5)
        except Exception:
            pass
        self._proceso = None

    def mensaje_error(self):
        """Ultimas lineas de FFmpeg, para poder diagnosticar."""
        texto = "\n".join(self._errores).strip()
        if not texto:
            return ""
        lineas = [l for l in texto.split("\n") if l.strip()]
        return "\n".join(lineas[-12:])
