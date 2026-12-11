# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
SafePilot Log Visualizer
Visualizacion y analisis de transito maritimo — Autoridad del Canal de Panama.

Punto de entrada. Arranca la interfaz, instala el registro de errores y se
asegura de que ninguna excepcion cierre la ventana sin explicacion.

Los archivos de log se procesan UNICAMENTE en este equipo. Ni los logs ni los
datos que contienen se envian a ningun servidor, servicio de IA ni proveedor
externo. La unica peticion externa posible es la del mapa de fondo, que
descarga cartografia por coordenadas y viene desactivada.
"""

import os
import sys

# Cuando se ejecuta desde el codigo fuente, la raiz del proyecto tiene que
# estar en la ruta de busqueda para poder importar app/, processing/, etc.
_RAIZ = os.path.dirname(os.path.abspath(__file__))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)


def diagnostico():
    """
    Informe del entorno, para soporte.

    Se invoca con:  SafePilot_Log_Visualizer.exe --diagnostico
    Escribe un archivo de texto y lo muestra. Sirve para comprobar, en el
    equipo del usuario, que los recursos y FFmpeg viajan dentro del programa.
    """
    import platform

    from app import recursos, registro

    registro.iniciar()
    lineas = [
        "SafePilot Log Visualizer — diagnóstico",
        "=" * 52,
        "Fecha              : %s" % __import__("datetime").datetime.now(),
        "Equipo             : %s %s" % (platform.system(), platform.release()),
        "Python             : %s" % platform.python_version(),
        "Empaquetado (.exe) : %s" % bool(getattr(sys, "_MEIPASS", None)),
        "Raíz de recursos   : %s" % recursos.base(),
        "Carpeta de trabajo : %s" % recursos.carpeta_datos(),
        "Registro           : %s" % registro.archivo(),
        "",
        "Logo               : %s (%s)" % (recursos.logo(),
                                          os.path.isfile(recursos.logo())),
        "Icono              : %s (%s)" % (recursos.icono(),
                                          os.path.isfile(recursos.icono())),
    ]
    try:
        from PySide6 import QtCore
        lineas.append("PySide6 / Qt       : %s" % QtCore.__version__)
    except Exception as err:
        lineas.append("PySide6            : ERROR %s" % err)
    try:
        from PIL import Image
        lineas.append("Pillow             : %s" % Image.__version__)
    except Exception as err:
        lineas.append("Pillow             : ERROR %s" % err)

    try:
        from video import ffmpeg
        ruta = ffmpeg.ruta_ffmpeg()
        lineas.append("FFmpeg             : %s" % (ruta or "NO DISPONIBLE"))
        lineas.append("FFmpeg existe      : %s" % os.path.isfile(ruta or ""))
        lineas.append("FFmpeg versión     : %s" % (ffmpeg.version() or "—"))
    except Exception as err:
        lineas.append("FFmpeg             : ERROR %s" % err)

    for nombre, modulo in (("orientación", "mapview.pruebas_orientacion"),
                           ("suavizado", "mapview.pruebas_suavizado")):
        try:
            ejecutar = __import__(modulo, fromlist=["ejecutar"]).ejecutar
            ok, _ = ejecutar(verboso=False)
            lineas.append("Pruebas %-11s: %s"
                          % (nombre, "TODAS PASAN" if ok else "HAY FALLOS"))
        except Exception as err:
            lineas.append("Pruebas %-11s: ERROR %s" % (nombre, err))

    texto = "\n".join(lineas)
    destino = os.path.join(recursos.carpeta_datos(), "diagnostico.txt")
    try:
        with open(destino, "w", encoding="utf-8") as fh:
            fh.write(texto + "\n")
    except OSError:
        destino = "(no se pudo escribir)"

    try:
        from PySide6 import QtWidgets
        aplicacion = QtWidgets.QApplication(sys.argv)
        QtWidgets.QMessageBox.information(
            None, "Diagnóstico", texto + "\n\nGuardado en:\n%s" % destino)
        del aplicacion
    except Exception:
        print(texto)
    return 0


def main():
    if '--autoprueba' in sys.argv:
        from pruebas_entrega import ejecutar
        return ejecutar(sys.argv[sys.argv.index('--autoprueba') + 1])
    if '--indexar' in sys.argv:
        from processing.index_process import ejecutar
        return ejecutar(sys.argv[sys.argv.index('--indexar') + 1])
    if '--comprobar-empaquetado' in sys.argv:
        from comprobar_empaquetado import ejecutar
        return ejecutar(sys.argv[sys.argv.index('--comprobar-empaquetado') + 1])
    if "--diagnostico" in sys.argv:
        return diagnostico()

    from PySide6 import QtCore, QtGui, QtWidgets

    from app import recursos, registro, theme

    registro.iniciar()
    log = registro.obtener("SafePilot")

    QtCore.QCoreApplication.setAttribute(
        QtCore.Qt.AA_DontCreateNativeWidgetSiblings, True)
    QtGui.QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        QtCore.Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)

    aplicacion = QtWidgets.QApplication(sys.argv)
    aplicacion.setApplicationName("SafePilot Log Visualizer")
    aplicacion.setOrganizationName("Autoridad del Canal de Panama")
    aplicacion.setApplicationVersion("6.0")
    if os.path.isfile(recursos.icono()):
        aplicacion.setWindowIcon(QtGui.QIcon(recursos.icono()))

    from processing import memoria
    saved_ram = QtCore.QSettings().value('rendimiento/ram_gb',0,type=int)
    os.environ['SAFEPILOT_MEMORY_GB'] = str(saved_ram)
    theme.aplicar(aplicacion)

    def avisar(titulo, detalle):
        QtWidgets.QMessageBox.critical(
            None, titulo,
            "Ha ocurrido un error inesperado. La aplicación sigue abierta.\n\n"
            "%s\n\nEl detalle completo está en:\n%s"
            % (detalle.strip().split("\n")[-1], registro.archivo()))

    registro.instalar_captura_global(avisar)

    from app.main_window import VentanaPrincipal

    ventana = VentanaPrincipal()
    _tamano_inicial(ventana, aplicacion)
    ventana.show()
    log.info("Ventana principal mostrada")

    # los archivos pasados por linea de comandos se agregan directamente
    argumentos = [a for a in sys.argv[1:] if os.path.isfile(a)]
    if argumentos:
        ventana.zona_archivos.agregar(argumentos)

    return aplicacion.exec()


def _tamano_inicial(ventana, aplicacion):
    """
    Se adapta a la pantalla: 1366x768, 1600x900, 1920x1080, 2560x1440 y a
    cualquier escalado de Windows. Nunca se abre mas grande que el area util.
    """
    pantalla = aplicacion.primaryScreen()
    if pantalla is None:
        ventana.resize(1366, 768)
        return
    area = pantalla.availableGeometry()
    ancho = int(min(1720, area.width() * 0.94))
    alto = int(min(1000, area.height() * 0.94))
    ventana.resize(ancho, alto)
    ventana.move(area.x() + (area.width() - ancho) // 2,
                 area.y() + (area.height() - alto) // 2)
    if area.width() <= 1400:
        ventana.showMaximized()


if __name__ == "__main__":
    raise SystemExit(main())
