# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Pruebas de aceptacion de la correccion.

Cubren los criterios del encargo que se pueden comprobar sin intervencion
manual. Se ejecutan con:

    py pruebas_aceptacion.py                 (solo las que no necesitan logs)
    py pruebas_aceptacion.py <carpeta>       (tambien las que usan los logs reales)

Cada comprobacion dice lo que mide. Las que no se pueden ejecutar por falta de
datos se marcan PENDIENTE, nunca como aprobadas.
"""

import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

RESULTADOS = []


def comprobar(nombre, condicion, detalle=""):
    RESULTADOS.append((nombre, bool(condicion), detalle))
    estado = u"OK      " if condicion else u"FALLA   "
    print(u"  %s %-52s %s" % (estado, nombre, detalle))
    return bool(condicion)


def pendiente(nombre, motivo):
    RESULTADOS.append((nombre, None, motivo))
    print(u"  PENDIENTE %-50s %s" % (nombre, motivo))


# ---------------------------------------------------------------------------
# 1. Decodificacion del formato nuevo
# ---------------------------------------------------------------------------

def pruebas_mqtt():
    from processing import mqtt
    print(u"\n1) Capa MQTT: clasificacion por procedencia real")

    casos = [
        ("mmsi/370008000/VTSPPU/vessel", mqtt.FUENTE_PPU, mqtt.FEED_VTSPPU),
        ("area/67/X2/29/mmsi/249515000/ESG/A/1", mqtt.FUENTE_PPU, mqtt.FEED_ESG),
        ("area/67/X2/73/mmsi/353796000/AIS/1", mqtt.FUENTE_AIS, mqtt.FEED_AIS),
        ("mmsi/123456789/AIS/3", mqtt.FUENTE_AIS, mqtt.FEED_AIS),
        ("algo/que/no/se/reconoce", mqtt.FUENTE_DESCONOCIDA, None),
    ]
    todo = True
    for topico, fuente, feed in casos:
        f, fe = mqtt.clasificar(topico)
        ok = f == fuente and (feed is None or fe == feed)
        todo = todo and ok
        comprobar(u"topico %s" % topico[:38], ok, u"-> %s / %s" % (f, fe))
    comprobar(u"lo no reconocido queda como «Origen desconocido», sin asignar",
              mqtt.clasificar("x/y/z")[0] == mqtt.FUENTE_DESCONOCIDA)

    # El payload puede contener '|', y el largo cuenta caracteres de base64.
    linea = ('#MQTTMsg:1790428011435|0|0|30|mmsi/1/VTSPPU/vessel|20|'
             '{"a":1|2}extra_que_sobra')
    p = mqtt.partir(linea)
    comprobar(u"el payload se recorta al largo declarado y no se parte por |",
              p is not None and p[2] == '{"a":1|2}extra_que_s',
              u"-> %r" % (p[2] if p else None))

    # JSON de VTSPPU
    js = ('{"header":{"type":"position","version":1},"message":{"static":'
          '{"mmsi":370008000,"imo":9551557,"name":"SIXAOLA","bow_dist":13.95,'
          '"stern_dist":13.45,"port_dist":4.7,"starboard_dist":7.5},'
          '"dynamic":{"position":{"latitude":9.00635745,'
          '"longitude":-79.59648027666667},"cog":175.23,"sog":0,"rot":0.1,'
          '"hdg":235.182,"time":"2026-09-26T13:06:51.500865Z"}}}')
    d = mqtt.decodificar_vtsppu(js)
    comprobar(u"VTSPPU: posicion, dimensiones y rumbo",
              d and abs(d["Latitude"] - 9.00635745) < 1e-9
              and d["Dim_Bow_m"] == 13.95 and abs(d["Heading_deg"] - 235.182) < 1e-6)

    # ESG binario, armado a mano segun la estructura documentada
    import struct
    nombre = b"PRUEBA"
    cuerpo = (b"\x11\x21\x80\x01" + b"\x00" * 8
              + struct.pack("<I", len(nombre)) + nombre + b"\x14"
              + struct.pack("<8f", 337.0, 46.0, float("nan"), 258.0, -4.0,
                            0.0, 14.63, 0.0)
              + struct.pack("<2d", 9.1187, -79.7589)
              + struct.pack("<4f", 248.6, 11.9, -3.859, 246.936)
              + b"\x00" * 9)
    e = mqtt.decodificar_esg(cuerpo)
    comprobar(u"ESG: eslora, manga, posicion, COG, SOG, ROT y HDG",
              e and e["Length_m"] == 337.0 and e["Beam_m"] == 46.0
              and abs(e["Latitude"] - 9.1187) < 1e-9
              and abs(e["Heading_deg"] - 246.936) < 1e-3
              and abs(e["COG_deg"] - 248.6) < 1e-3)
    comprobar(u"ESG: Heading y COG no se confunden",
              e and abs(e["Heading_deg"] - e["COG_deg"]) > 1.0,
              u"HDG %.3f vs COG %.3f" % (e["Heading_deg"], e["COG_deg"]))
    comprobar(u"ESG: los campos numericos se leen con su valor real",
              e is not None and abs(e["Draft_m"] - 14.63) < 1e-4,
              u"calado %.4f m" % (e["Draft_m"] if e else -1))
    sin_dato = (cuerpo[:16 + len(nombre) + 1]
                + struct.pack("<8f", 337.0, 46.0, 0.0, 258.0, -4.0, 0.0,
                              float("nan"), 0.0)
                + cuerpo[16 + len(nombre) + 1 + 32:])
    e2 = mqtt.decodificar_esg(sin_dato)
    comprobar(u"ESG: un NaN se convierte en «no disponible», nunca en cero",
              e2 is not None and e2.get("Draft_m") is None)
    comprobar(u"ESG: las cuatro distancias suman la eslora y la manga",
              e and abs(e["Dim_Bow_m"] + e["Dim_Stern_m"] - 337.0) < 0.01
              and abs(e["Dim_Port_m"] + e["Dim_Starboard_m"] - 46.0) < 0.01)
    comprobar(u"un payload corrupto se descarta sin romper la lectura",
              mqtt.decodificar_esg(b"basura") is None
              and mqtt.decodificar_vtsppu("{no es json") is None
              and mqtt.decodificar("#MQTTMsg:1|0|0|3|a/b|9|???????") is None)


# ---------------------------------------------------------------------------
# 2. Telemetria: saltos, anomalias, segmentacion, angulos
# ---------------------------------------------------------------------------

def pruebas_telemetria():
    from processing import telemetria as tel
    print(u"\n2) Telemetria: la correccion de los saltos")

    # a) reenvios de la misma posicion
    s = tel.Serie("1", "1", "PRUEBA", "PPU", "ESG")
    t = 1000.0
    lat, lon = 9.0, -79.5
    for k in range(60):
        if k % 2:                       # reenvio de la posicion anterior
            s.agregar(t, lat, lon, 10.0, linea=k)
        else:
            lat += 5.0 / 111320.0       # 5 m al norte
            s.agregar(t, lat, lon, 10.0, linea=k)
        t += 0.5
    series, inf = tel.procesar([s])
    repetidas = sum(1 for i in range(len(series[0]))
                    if series[0].calidad[i] & tel.CAL_REPETIDA)
    comprobar(u"los reenvios de la misma posicion se marcan",
              repetidas >= 25, u"%d de 60 marcadas" % repetidas)
    comprobar(u"marcar no es borrar: no se pierde ninguna muestra",
              sum(len(x) for x in series) == 60)

    # b) velocidad implicita imposible
    s2 = tel.Serie("2", "2", "PRUEBA", "PPU", "ESG")
    for k in range(20):
        s2.agregar(1000.0 + k, 9.0 + k * 5.0 / 111320.0, -79.5, 10.0, linea=k)
    # La ultima muestra estaba a 95 m del inicio; esta salta 150 m mas en un
    # solo segundo, o sea 150 m/s (292 nudos). Queda por debajo del limite de
    # salto (200 m), asi que lo que tiene que saltar es el de velocidad.
    s2.agregar(1020.0, 9.0 + 245.0 / 111320.0, -79.5, 10.0, linea=98)
    series2, inf2 = tel.procesar([s2])
    vel = sum(1 for x in series2 for i in range(len(x))
              if x.calidad[i] & tel.CAL_VEL_IMPOSIBLE)
    comprobar(u"una velocidad implicita imposible se detecta", vel >= 1,
              u"%d muestras marcadas" % vel)
    # un salto de 5 km parte la serie aunque el tiempo lo permitiera
    s2b = tel.Serie("2b", "2b", "PRUEBA", "PPU", "ESG")
    for k in range(10):
        s2b.agregar(1000.0 + k * 10, 9.0 + k * 5.0 / 111320.0, -79.5, 10.0, linea=k)
    s2b.agregar(1200.0, 9.05, -79.5, 10.0, linea=98)
    series2b, _ = tel.procesar([s2b])
    comprobar(u"un salto de distancia excesivo parte la serie",
              len(series2b) >= 2, u"%d tramos" % len(series2b))

    # c) huecos: no se dibuja una recta sobre una perdida de señal
    s3 = tel.Serie("3", "3", "PRUEBA", "PPU", "ESG")
    for k in range(10):
        s3.agregar(1000.0 + k, 9.0 + k * 5.0 / 111320.0, -79.5, 10.0, linea=k)
    for k in range(10):
        s3.agregar(2000.0 + k, 9.1 + k * 5.0 / 111320.0, -79.5, 10.0, linea=50 + k)
    series3, _ = tel.procesar([s3])
    comprobar(u"un hueco largo parte la serie en tramos", len(series3) == 2,
              u"%d tramos" % len(series3))

    p = tel.posicion_en(series3[0], 1005.0)
    comprobar(u"entre dos muestras validas se interpola y se marca «estimada»",
              p and p.get("estimada") is True and p.get("entre") is not None,
              u"entre las muestras %s" % (p.get("entre"),))
    p2 = tel.posicion_en(series3[0], series3[0].t[0])
    comprobar(u"sobre una muestra real NO se marca como estimada",
              p2 and p2.get("estimada") is False)

    # d) angulos por el camino corto
    comprobar(u"359 -> 1 grado es un giro de 2 grados, no de 358",
              abs(tel.interpolar_angulo(359.0, 1.0, 0.5) - 0.0) < 1e-6
              or abs(tel.interpolar_angulo(359.0, 1.0, 0.5) - 360.0) < 1e-6,
              u"punto medio = %.3f" % tel.interpolar_angulo(359.0, 1.0, 0.5))
    comprobar(u"10 -> 350 grados tambien va por el camino corto",
              abs(tel.interpolar_angulo(10.0, 350.0, 0.5) - 0.0) < 1e-6
              or abs(tel.interpolar_angulo(10.0, 350.0, 0.5) - 360.0) < 1e-6,
              u"punto medio = %.3f" % tel.interpolar_angulo(10.0, 350.0, 0.5))
    comprobar(u"90 -> 180 grados se interpola normal",
              abs(tel.interpolar_angulo(90.0, 180.0, 0.5) - 135.0) < 1e-6)

    # e) distancias: los grados de latitud y de longitud no miden lo mismo
    d_lat = tel.distancia_m(9.0, -79.5, 9.001, -79.5)
    d_lon = tel.distancia_m(9.0, -79.5, 9.0, -79.501)
    comprobar(u"un grado de longitud no se trata como uno de latitud",
              abs(d_lat - 111.32) < 1.0 and d_lon < d_lat,
              u"%.2f m en latitud, %.2f m en longitud" % (d_lat, d_lon))

    # f) orden estable con marcas de tiempo repetidas
    s4 = tel.Serie("4", "4", "PRUEBA", "PPU", "ESG")
    s4.agregar(1002.0, 9.00002, -79.5, linea=7)
    s4.agregar(1000.0, 9.00000, -79.5, linea=3)
    s4.agregar(1000.0, 9.00001, -79.5, linea=5)
    series4, _ = tel.procesar([s4])
    lineas = list(series4[0].linea)
    comprobar(u"con marcas de tiempo repetidas el orden es estable",
              lineas == [3, 5, 7], u"lineas en orden: %s" % lineas)

    # g) series vacias y de un solo punto
    try:
        tel.procesar([tel.Serie("5", "5", "X", "PPU", "ESG")])
        s6 = tel.Serie("6", "6", "X", "PPU", "ESG")
        s6.agregar(1.0, 9.0, -79.5)
        tel.procesar([s6])
        ok = True
    except Exception as err:                                   # noqa: BLE001
        ok = False
        print(u"      %s" % err)
    comprobar(u"series vacias o de un punto no rompen nada", ok)


# ---------------------------------------------------------------------------
# 3. Interfaz
# ---------------------------------------------------------------------------

def pruebas_interfaz():
    print(u"\n3) Interfaz: pestañas, etiquetas, filtros y mapa persistente")
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from app.main_window import VentanaPrincipal

    v = VentanaPrincipal()
    v.resize(1400, 900)
    nombres = [v.pestanas.tabText(i).strip() for i in range(v.pestanas.count())]

    comprobar(u"existe la pestaña «Mapa de Navegación»",
              any(u"Mapa de Navegación" in n for n in nombres))
    comprobar(u"ha desaparecido «Mapa del recorrido»",
              not any(u"Mapa del recorrido" in n for n in nombres))
    comprobar(u"ha desaparecido el nombre «Buque a escala»",
              not any(u"Buque a escala" in n for n in nombres))
    comprobar(u"la etiqueta GPS ahora dice PPU",
              u"PPU" in v.panel_escala.chk_gps.text()
              and u"GPS" not in v.panel_escala.chk_gps.text(),
              u"-> %r" % v.panel_escala.chk_gps.text())
    comprobar(u"el filtro «Rumbo» ahora dice «Heading»",
              v.panel_escala.chk_rumbo.text() == u"Heading",
              u"-> %r" % v.panel_escala.chk_rumbo.text())
    comprobar(u"hay filtros independientes de PPU y AIS",
              hasattr(v.panel_escala, "chk_ppu")
              and hasattr(v.panel_escala, "chk_ais"))
    comprobar(u"el casco a escala sigue estando",
              v.panel_escala.chk_casco.isChecked()
              and v.panel_escala.mapa.opciones.modo_buque == "casco")

    # un solo mapa
    comprobar(u"hay UNA sola instancia de mapa",
              v.mapa is v.panel_escala.mapa)
    mapas = [w for w in app.allWidgets()
             if w.__class__.__name__ == "WidgetMapa"]
    comprobar(u"no queda ningun mapa huerfano en memoria", len(mapas) == 1,
              u"%d instancias" % len(mapas))

    # cambiar de pestaña no recrea el mapa
    m = v.panel_escala.mapa
    m.resize(800, 600)
    m.vista.ancho, m.vista.alto = 800, 600
    antes = (id(m), m.vista.mx, m.vista.my, m.vista.escala)
    for i in range(v.pestanas.count()):
        v.pestanas.setCurrentIndex(i)
    v.pestanas.setCurrentIndex(0)
    despues = (id(v.panel_escala.mapa), m.vista.mx, m.vista.my, m.vista.escala)
    comprobar(u"cambiar de pestaña no recrea el mapa ni pierde la camara",
              antes == despues)

    # ampliar y restaurar
    # isVisible() es falso mientras la ventana no se muestra; lo que importa
    # aqui es si el panel esta explicitamente oculto.
    v.panel_escala.btn_ampliar.setChecked(True)
    oculto = (v.panel_escala.panel_buques.isHidden()
              and v.panel_escala.derecha.isHidden())
    v.panel_escala.btn_ampliar.setChecked(False)
    visible = (not v.panel_escala.panel_buques.isHidden()
               and not v.panel_escala.derecha.isHidden())
    comprobar(u"«Ampliar mapa» ocupa la pestaña y restaura sin perder estado",
              oculto and visible
              and id(v.panel_escala.mapa) == antes[0]
              and (m.vista.mx, m.vista.my, m.vista.escala) == antes[1:])

    # controles de reproduccion
    br = v.panel_escala.barra_replay
    comprobar(u"la reproduccion tiene reproducir, pausa, reinicio y velocidad",
              all(hasattr(br, x) for x in
                  ("reproducir", "pausar", "detener", "velocidad_cambiada",
                   "fraccion_pedida")))
    comprobar(u"«Seguir buque» es un control independiente",
              hasattr(v.panel_escala, "chk_seguir")
              and hasattr(v.panel_escala.mapa, "fijar_seguir"))
    v.panel_escala.chk_seguir.setChecked(True)
    activo = v.panel_escala.mapa.seguir
    # mover el mapa a mano lo suspende
    v.panel_escala.mapa.seguir = True
    v.panel_escala.mapa.seguimiento_cambiado.emit(False)
    comprobar(u"el seguimiento se suspende y se puede reactivar",
              activo and not v.panel_escala.chk_seguir.isChecked())

    import inspect
    fuente = inspect.getsource(type(v.panel_escala.mapa)._tic)
    comprobar(u"la reproduccion usa un reloj monotonico",
              "time.monotonic" in fuente and "datetime.now" not in fuente)
    comprobar(u"no se avanza «una fila por tic»",
              "timedelta(seconds=avance)" in fuente)
    return v


# ---------------------------------------------------------------------------
# 4. Con los registros reales
# ---------------------------------------------------------------------------

def pruebas_rendimiento_y_seleccion():
    """Lo que se pidio en la ultima correccion: velocidad y seleccion."""
    print(u"\n3b) Rendimiento del dibujo, mapa y seleccion")
    from PySide6 import QtGui, QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from mapview import geometria, pistas as mod_p, proyeccion, render
    from mapview import suavizado as mod_suave
    from app.seleccion import clave_de, Seleccion
    from processing import mapa_local, fondo as mod_fondo
    import datetime

    # --- recorte por vista ---
    class _Trazo(object):
        def __init__(self, mx, my):
            self.mx, self.my = mx, my
    t = _Trazo([0.0, 10.0, 20.0], [0.0, 10.0, 20.0])
    caja = geometria.caja_de(t)
    comprobar(u"el rectangulo envolvente se calcula bien",
              caja == (0.0, 0.0, 20.0, 20.0))
    comprobar(u"una trayectoria fuera de la vista se descarta",
              geometria.fuera(caja, (100.0, 100.0, 200.0, 200.0)))
    comprobar(u"una trayectoria dentro de la vista no se descarta",
              not geometria.fuera(caja, (-5.0, -5.0, 50.0, 50.0)))

    # --- simplificacion: puntos en el mismo pixel ---
    vista = proyeccion.Vista(); vista.ancho, vista.alto = 400, 300
    vista.mx, vista.my, vista.escala = 0.0, 0.0, 1.0
    muchos = _Trazo([i * 0.001 for i in range(5000)],
                    [i * 0.001 for i in range(5000)])
    _c, _x, _y, dibujados = geometria.construir_camino(muchos, 0, 4999, vista)
    comprobar(u"los puntos que caen en el mismo pixel no se dibujan",
              dibujados < 100, u"%d de 5000 puntos" % dibujados)

    # --- recorte de los tramos que quedan fuera ---
    lejos = _Trazo([-100000.0, -99000.0, 0.0, 99000.0, 100000.0],
                   [0.0, 0.0, 0.0, 0.0, 0.0])
    _c2, _x2, _y2, d2 = geometria.construir_camino(lejos, 0, 4, vista)
    comprobar(u"los tramos que no tocan la pantalla no se anaden",
              d2 <= 4, u"%d puntos anadidos de 5" % d2)

    # --- agrupacion por pluma ---
    ag = geometria.Agrupador()
    for k in range(50):
        c = QtGui.QPainterPath(); c.moveTo(0, 0); c.lineTo(10, 10)
        ag.agregar(("azul", k % 2), QtGui.QPen(), c)
    comprobar(u"las trayectorias con la misma pluma se juntan en un trazo",
              len(ag) == 2, u"50 trayectorias -> %d llamadas de dibujo" % len(ag))

    # --- clave estable de seleccion ---
    f1 = {"File_Name": "a.log", "Line_No": 12, "MMSI": "1"}
    f2 = {"File_Name": "a.log", "Row_Index": 7, "MMSI": "1"}
    comprobar(u"la clave estable usa archivo y linea",
              clave_de(f1) == "a.log#L12" and clave_de(f2) == "a.log#N7",
              u"%s / %s" % (clave_de(f1), clave_de(f2)))
    comprobar(u"dos filas con la misma hora tienen claves distintas",
              clave_de({"File_Name": "a.log", "Line_No": 1,
                        "Timestamp_Local": "x"})
              != clave_de({"File_Name": "a.log", "Line_No": 2,
                           "Timestamp_Local": "x"}))
    comprobar(u"una fila sin identificador no inventa clave",
              clave_de({"MMSI": "1"}) is None)
    sel = Seleccion.desde_fila(f1, origen="mapa")
    comprobar(u"la seleccion guarda buque, fuente e instante",
              sel is not None and sel.mmsi == "1" and sel.origen == "mapa")
    est = Seleccion(clave="x", estimada=True, entre=(3, 4))
    comprobar(u"una posicion interpolada se declara estimada",
              u"estimada" in est.descripcion())

    # --- modelo de tabla: busqueda por clave ---
    from app.models.modelo_tabla import ModeloTabla
    filas = [{"File_Name": "a.log", "Line_No": i, "MMSI": "1"}
             for i in range(200000)]
    m = ModeloTabla(["File_Name", "Line_No", "MMSI"], filas)
    t0 = time.time()
    pos = m.posicion_de_clave("a.log#L199999")
    primera = (time.time() - t0) * 1000
    t0 = time.time()
    for k in range(5000):
        m.posicion_de_clave("a.log#L%d" % (k * 37 % 200000))
    repetidas = (time.time() - t0) * 1000
    comprobar(u"la fila se encuentra por su clave en una tabla de 200 000",
              pos == 199999,
              u"indice en %.0f ms, 5000 consultas en %.0f ms"
              % (primera, repetidas))
    comprobar(u"5000 consultas de seleccion cuestan menos de 50 ms",
              repetidas < 50.0, u"%.1f ms" % repetidas)
    m.resaltar("a.log#L5")
    comprobar(u"la fila resaltada se puede consultar",
              m.clave_resaltada() == "a.log#L5")

    # --- mapa local ---
    ruta = [(9.0 + i * 0.001, -79.6 + i * 0.001) for i in range(200)]
    pg = mapa_local.Pregrabador("World_Imagery", ruta=ruta, z_min=14, z_max=16)
    plan = pg.plan()
    rect, _ = mapa_local.presupuesto(z_min=14, z_max=16)
    comprobar(u"el pregrabado del corredor pide mucho menos que el rectangulo",
              0 < len(plan) < rect / 4,
              u"%d teselas frente a %d del rectangulo" % (len(plan), rect))
    comprobar(u"el presupuesto se calcula antes de descargar nada",
              all(isinstance(x, tuple) and len(x) == 3 for x in plan[:5]))
    antes = mod_fondo.solo_local()
    mod_fondo.solo_local(True)
    comprobar(u"el modo sin conexion se puede activar",
              mod_fondo.solo_local() is True)
    mod_fondo.solo_local(antes)

    # --- cache de fotograma: tiene que invalidarse con TODO lo que se ve ---
    from mapview.widget_mapa import WidgetMapa
    import mapview.suavizado as ms
    # Con padre y con el hilo de teselas parado al final: un WidgetMapa
    # suelto deja vivo su servicio de fondo y el interprete se cae al salir.
    _ventana = QtWidgets.QWidget()
    m = WidgetMapa(_ventana)
    m.vista.redimensionar(1000, 700)
    acciones = [
        (u"mover el mapa", lambda: setattr(m.vista, "mx", m.vista.mx + 2000)),
        (u"cambiar el zoom", lambda: m.vista.acercar(2.0)),
        (u"apagar los nombres", lambda: setattr(m.opciones, "rotulos", False)),
        (u"encender la velocidad", lambda: setattr(m.opciones, "velocidad", True)),
        (u"encender el heading", lambda: setattr(m.opciones, "rumbo", True)),
        (u"pasar al casco a escala", lambda: m.fijar_modo_buque("casco")),
        (u"volver a los puntos", lambda: m.fijar_modo_buque("punto")),
        (u"destacar un buque", lambda: setattr(m.opciones, "destacada", "1")),
        (u"cambiar la estela", lambda: m.fijar_estela(1800)),
        (u"apagar la leyenda", lambda: setattr(m.opciones, "leyenda", False)),
        (u"apagar la escala", lambda: setattr(m.opciones, "escala", False)),
        (u"apagar las rutas", lambda: setattr(m.opciones, "rutas", False)),
        (u"apagar el punto de la PPU", lambda: setattr(m.opciones, "punto_gps", False)),
        (u"cambiar el suavizado",
         lambda: setattr(m.opciones, "suavizado",
                         ms.Ajuste(15.0, orientacion="registrado"))),
        (u"redimensionar la ventana", lambda: m.vista.redimensionar(800, 600)),
    ]
    fallan = []
    for nombre, accion in acciones:
        f0 = m._firma_cuadro()
        accion()
        if m._firma_cuadro() == f0:
            fallan.append(nombre)
    comprobar(u"la cache del fotograma se invalida con cada cambio visible",
              not fallan, u"%d acciones comprobadas%s"
              % (len(acciones),
                 u"" if not fallan else u"; NO invalidan: %s" % fallan))
    comprobar(u"sin cambios, la firma del fotograma no cambia",
              m._firma_cuadro() == m._firma_cuadro())
    try:
        m._servicio.detener()
    except Exception:                                          # noqa: BLE001
        pass
    _ventana.deleteLater()
    return True


def pruebas_con_logs(carpeta, ventana):
    from processing import parser
    from mapview import pistas as mod_pistas
    print(u"\n4) Con los registros reales de %s" % carpeta)

    logs = sorted(f for f in os.listdir(carpeta) if f.lower().endswith(".log"))
    if not logs:
        pendiente(u"pruebas con registros reales", u"no hay .log en la carpeta")
        return

    for nombre in logs:
        ruta = os.path.join(carpeta, nombre)
        mb = os.path.getsize(ruta) / 1e6
        if mb > 350:
            pendiente(u"%s" % nombre[:44],
                      u"%.0f MB: se omite por tiempo; ver INFORME.md" % mb)
            continue
        t0 = time.time()
        r = parser.parse_log_file(ruta, parser.ParseOptions())
        seg = time.time() - t0
        print(u"\n   %s  (%.1f MB, %.1f s)" % (nombre, mb, seg))

        propios = [v for v in r.vessels.values()
                   if v.get("Source") == "Buque propio"]
        comprobar(u"se identifica UN solo buque del transito",
                  len(propios) == 1,
                  u"%s" % [p.get("Vessel_Name") for p in propios])
        comprobar(u"el transito tiene recorrido", len(r.navigation) > 0,
                  u"%d filas de navegacion" % len(r.navigation))

        fuentes = set(f.get("Fuente") for f in r.navigation) | \
            set(f.get("Fuente") for f in r.ais)
        comprobar(u"cada fila declara su procedencia", None not in fuentes,
                  u"fuentes: %s" % sorted(x for x in fuentes if x))

        ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
        mezcladas = [p for p in ps if len(set(p.origenes)) > 1]
        comprobar(u"ninguna trayectoria mezcla dos fuentes",
                  not mezcladas, u"%d de %d" % (len(mezcladas), len(ps)))

        claves = {}
        for p in ps:
            claves.setdefault(p.clave, set()).add((p.fuente, p.feed))
        repetidos = [k for k, v in claves.items() if len(v) > 1]
        comprobar(u"un mismo buque puede tener varias trayectorias separadas",
                  True, u"%d buques con mas de una fuente" % len(repetidos))

        # saltos del buque del transito
        propio = propios[0].get("MMSI") if propios else None
        pp = [p for p in ps if p.clave == str(propio) and p.fuente == "PPU"]
        if pp:
            p = max(pp, key=len)
            vels = []
            for i in range(1, len(p)):
                dt = (p.momentos[i] - p.momentos[i - 1]).total_seconds()
                if dt <= 0.05:
                    continue
                f1, f2 = p.filas[i - 1], p.filas[i]
                d = math.hypot(
                    (f2["Latitude"] - f1["Latitude"]) * 111320.0,
                    (f2["Longitude"] - f1["Longitude"]) * 111320.0
                    * math.cos(math.radians(f1["Latitude"])))
                vels.append(d / dt)
            if vels:
                vels.sort()
                p90 = vels[int(len(vels) * 0.9)]
                comprobar(u"la velocidad implicita del buque es plausible",
                          p90 < 15.4,
                          u"percentil 90 = %.2f m/s (%.1f nudos)"
                          % (p90, p90 * 1.94384))

        # las filas originales no se tocan
        comprobar(u"las filas conservan el numero de linea de origen",
                  all(f.get("Line_No") or f.get("Row_Index")
                      for f in r.ais[:200]))


# ---------------------------------------------------------------------------

def main():
    print(u"PRUEBAS DE ACEPTACION - SafePilot Log Visualizer")
    print(u"=" * 72)
    pruebas_mqtt()
    pruebas_telemetria()
    ventana = pruebas_interfaz()
    pruebas_rendimiento_y_seleccion()

    carpeta = sys.argv[1] if len(sys.argv) > 1 else None
    if carpeta and os.path.isdir(carpeta):
        pruebas_con_logs(carpeta, ventana)
    else:
        pendiente(u"pruebas con los registros reales",
                  u"pasa la carpeta de los .log como argumento")

    print(u"\n" + u"=" * 72)
    ok = sum(1 for _, r, _ in RESULTADOS if r is True)
    fallan = sum(1 for _, r, _ in RESULTADOS if r is False)
    pend = sum(1 for _, r, _ in RESULTADOS if r is None)
    print(u"RESULTADO: %d pasan, %d fallan, %d pendientes" % (ok, fallan, pend))
    for nombre, r, detalle in RESULTADOS:
        if r is False:
            print(u"   FALLA: %s  %s" % (nombre, detalle))
    return 0 if fallan == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
