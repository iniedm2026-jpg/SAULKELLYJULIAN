"""Toma las capturas reales de SafePilot 6.5 para el manual (sin mostrar ventanas en pantalla).

Cada captura se guarda como PNG y JSON (widgets visibles con su rectángulo relativo a la imagen),
para colocar los marcadores numerados del manual.
"""
import json
import os
import shutil
import sys
import time

sys.path.insert(0, r"D:\SafePilot_Documentacion\herramientas_capturas")
import entorno as E  # noqa: E402
from PySide6 import QtCore, QtWidgets  # noqa: E402

SAL = r"D:\SafePilot_Documentacion\fuentes_manual\capturas"
EXPORT = r"D:\SafePilot_Documentacion\trabajo\export_ejemplo"
LOGS = r"D:\entrega_6_5\SafePilot Files"
LOG = os.path.join(LOGS, "2026-10-16 05-34 (ARCOLA) 2h32m.log")
LOG_PROGRESO = os.path.join(LOGS, "2026-03-01 19-59 (MSC VIRGO) 0h41m.log")
os.makedirs(SAL, exist_ok=True)
mensajes = []


class Ocultar(QtCore.QObject):
    """Ninguna ventana aparece en pantalla; los avisos (QMessageBox) se capturan y se cierran solos."""

    def eventFilter(self, obj, ev):
        if isinstance(obj, QtWidgets.QWidget) and obj.isWindow():
            if ev.type() in (QtCore.QEvent.Polish, QtCore.QEvent.Show):
                obj.setAttribute(QtCore.Qt.WA_DontShowOnScreen, True)
            if ev.type() == QtCore.QEvent.Show and isinstance(obj, QtWidgets.QMessageBox):
                def cerrar(box=obj):
                    n = f"aviso_{len(mensajes) + 1:02d}"
                    box.grab().save(f"{SAL}/{n}.png")
                    mensajes.append((n, box.windowTitle(), box.text()))
                    box.accept()
                QtCore.QTimer.singleShot(500, cerrar)
        return False


oc = Ocultar()
E.app.installEventFilter(oc)


def guardar(nombre, raiz, rect=None):
    """Captura raiz (o un rectángulo de raiz) y su árbol de widgets."""
    rect = rect or QtCore.QRect(0, 0, raiz.width(), raiz.height())
    raiz.grab(rect).save(f"{SAL}/{nombre}.png")
    filas = []
    for f in E.arbol(raiz):
        f["x"] -= rect.x()
        f["y"] -= rect.y()
        if f["x"] + f["w"] > 0 and f["y"] + f["h"] > 0 and f["x"] < rect.width() and f["y"] < rect.height():
            filas.append(f)
    json.dump(dict(w=rect.width(), h=rect.height(), widgets=filas), open(f"{SAL}/{nombre}.json", "w", encoding="utf-8"),
              ensure_ascii=False)
    print("captura", nombre, rect.width(), "x", rect.height(), flush=True)


def rect_de(w, ref, margen=0):
    p = w.mapTo(ref, QtCore.QPoint(0, 0))
    return QtCore.QRect(p.x() - margen, p.y() - margen, w.width() + 2 * margen, w.height() + 2 * margen)


def union(*rects):
    r = rects[0]
    for x in rects[1:]:
        r = r.united(x)
    return r


def modal(nombre, accion, preparar=None, espera=900):
    """Ejecuta accion (que abre un diálogo o menú modal), lo captura y lo cierra."""
    hecho = {}

    def cb():
        d = QtWidgets.QApplication.activePopupWidget() or QtWidgets.QApplication.activeModalWidget()
        if d is None:
            cands = [w for w in QtWidgets.QApplication.topLevelWidgets()
                     if w.isVisible() and w is not v and isinstance(w, (QtWidgets.QDialog, QtWidgets.QMenu))]
            d = cands[-1] if cands else None
        if d is None:
            print("SIN DIALOGO para", nombre)
            return
        if preparar:
            preparar(d)
            E.esperar(500)
        guardar(nombre, d)
        hecho["titulo"] = d.windowTitle()
        d.close()

    QtCore.QTimer.singleShot(espera, cb)
    accion()
    E.esperar(espera + 700)
    return hecho.get("titulo")


def accion_menu(texto):
    for a in v.panel_escala.btn_opciones_mapa.menu().actions():
        if a.text().replace("&", "") == texto:
            return a
    raise KeyError(texto)


def activar(texto, valor=True):
    a = accion_menu(texto)
    if a.isChecked() != valor:
        a.trigger()
    E.esperar(300)


titulos = {}
v = E.ventana(1500, 880)
E.esperar(1200)
guardar("p01_vacia", v)

# ---------- Diálogo de archivos con un log agregado ----------
v.zona_archivos.agregar([LOG_PROGRESO])
E.esperar(300)
titulos["p02_archivos"] = modal("p02_archivos", v.btn_panel_datos.click)

# ---------- Progreso del procesamiento ----------
v.procesar()
tomada = False
t0 = time.time()
while v.worker is not None or not v.resultados:
    E.esperar(250)
    if not tomada and time.time() - t0 > 0.8:
        guardar("p03_procesando", v, QtCore.QRect(0, 68, v.width(), 90))
        tomada = True
E.esperar(800)

# ---------- Cargar el tránsito de ejemplo (ARCOLA) ----------
v.zona_archivos.limpiar()
E.esperar(300)
print("lista tras limpiar:", v.zona_archivos.rutas())
v.zona_archivos.agregar([LOG])
E.esperar(300)
v.procesar()
E.esperar(500)
E.esperar_hasta(lambda: v.worker is None and v.resultados)
E.esperar(2500)
print("archivos:", [r.ruta if hasattr(r, "ruta") else r for r in v.resultados][:3])
guardar("p04_mapa_cargado", v)
guardar("p05_panel_buques", v, rect_de(v.panel_buques, v))
guardar("p06_banda", v, QtCore.QRect(0, 68, v.width(), 90))
barra = union(rect_de(v.btn_fondo_mapa, v), rect_de(v.panel_escala.btn_centrar, v))
guardar("p07_barra_mapa", v, barra.adjusted(-10, -8, 8, 8))
guardar("p08_reproduccion", v, rect_de(v.barra_replay, v, 6))
guardar("p09_ficha_buque", v, rect_de(v.panel_escala.derecha, v))

# ---------- Menú de capas y diálogo de ajustes ----------
titulos["p10_capas"] = modal("p10_capas", v.panel_escala.btn_opciones_mapa.showMenu)
btn_ajustes = [b for b in v.findChildren(QtWidgets.QAbstractButton) if b.text() == "Ajustes"][0]
titulos["p11_ajustes"] = modal("p11_ajustes", btn_ajustes.click)

# ---------- Esclusa: casco a escala, velocidad y heading ----------
from processing import esclusas  # noqa: E402
from mapview import widget_mapa  # noqa: E402

filas = [f for f in v.nav_rows if str(f.get("MMSI")) == "636021318"]
en_camara = []
for f in filas:
    try:
        c = esclusas.camara_en(float(f["Latitude"]), float(f["Longitude"]))
    except Exception:
        c = None
    if c is not None:
        en_camara.append((f, c.nombre))
print("filas ARCOLA:", len(filas), "en cámara:", len(en_camara),
      sorted({n for _, n in en_camara}))
if en_camara:
    f_lock, camara = en_camara[len(en_camara) // 3]
else:
    f_lock, camara = filas[len(filas) // 2], "?"
print("instante esclusa:", f_lock["Timestamp_Local"], camara, f_lock["Latitude"], f_lock["Longitude"])
json.dump(dict(instante=str(f_lock["Timestamp_Local"]), camara=camara, n_en_camara=len(en_camara)),
          open(f"{SAL}/esclusa.json", "w", encoding="utf-8"), ensure_ascii=False)

momento = widget_mapa.a_momento(f_lock["Timestamp_Local"])
v.panel_escala.chk_seguir.setChecked(True)
v.mapa.fijar_seguir(True)
v.mapa.ir_a(momento)
E.esperar(500)
for _ in range(5):
    v.panel_escala.btn_mas.click()
    E.esperar(250)
E.esperar(2500)
guardar("p12_esclusa", v)
guardar("p12b_esclusa_mapa", v, rect_de(v.mapa, v))

activar("Nombres sobre el mapa")
activar("Velocidad")
activar("Heading")
E.esperar(1500)
guardar("p13_velocidad_heading", v, rect_de(v.mapa, v))

# ---------- Selección de un punto: ficha, bitácora del punto, detalles ----------
pista = v.mapa.pista_seguida()
indice = pista.hasta(momento) if pista is not None else 0
v.mapa.seleccionar_fila(f_lock, centrar=True)
v._punto_del_mapa(pista, indice)
E.esperar(1500)
guardar("p14_seleccion", v)
guardar("p15_ficha_sel", v, rect_de(v.panel_escala.derecha, v))
v.panel_escala.derecha.setCurrentIndex(1)
E.esperar(800)
guardar("p16_bitacora_punto", v, rect_de(v.panel_escala.derecha, v))
v.panel_escala.derecha.setCurrentIndex(0)
E.esperar(300)
titulos["p17_detalles"] = modal("p17_detalles", v.panel_escala.panel_dimensiones.btn_detalles.click)

# ---------- Reproducción en curso ----------
v.barra_replay.btn_play.click()
E.esperar(3000)
guardar("p18_reproduciendo", v)
v.barra_replay.btn_play.click()
E.esperar(500)

# ---------- Pestañas de tabla (con la fila seleccionada resaltada) ----------
nombres_tab = ["p19_tab_navegacion", "p20_tab_bitacora", "p21_tab_ais", "p22_tab_embarcaciones", "p23_tab_resumen"]
for i, n in enumerate(nombres_tab, 1):
    v.pestanas.setCurrentIndex(i)
    E.esperar(1800)
    guardar(n, v)
v.pestanas.setCurrentIndex(0)
E.esperar(800)

# ---------- Vista general: todas las embarcaciones, ver canal ----------
activar("Velocidad", False)
activar("Heading", False)
v.panel_escala.chk_seguir.setChecked(False)
v.mapa.fijar_seguir(False)
v.panel_buques.btn_todas.click()
t0 = time.time()
while time.time() - t0 < 90:
    E.esperar(1000)
    ocupado = getattr(v, "_filtro_worker", None) is not None or getattr(v, "_filtro_pendiente", None) is not None
    if not ocupado and time.time() - t0 > 4:
        break
print("todas: %.1f s, ocupado=%s, pie=%s" % (time.time() - t0, ocupado, v.panel_buques.pie.text()))
v.panel_escala.btn_centrar.click()
E.esperar(4000)
guardar("p24_todas", v)
v.panel_buques.btn_ocho.click()
E.esperar(6000)

# ---------- Diálogos ----------
titulos["p25_video"] = modal("p25_video", v.barra_replay.btn_video.click)
titulos["p26_ayuda"] = modal("p26_ayuda", v.cabecera.btn_ayuda.click)
titulos["p27_config"] = modal("p27_config", v.cabecera.btn_config.click)

# ---------- Exportación real a una carpeta de ejemplo ----------
shutil.rmtree(EXPORT, ignore_errors=True)
os.makedirs(EXPORT, exist_ok=True)
v.campo_salida.setText(EXPORT)
v.exportar_todo()
E.esperar(300)
E.esperar_hasta(lambda: v._export_worker is None, 300000)
E.esperar(1500)
archivos = sorted((n, os.path.getsize(os.path.join(EXPORT, n))) for n in os.listdir(EXPORT))
print("exportados:", archivos)

json.dump(dict(titulos=titulos, mensajes=mensajes, exportados=archivos,
               resumen=dict(buques=len(v.vessels), nav=len(v.nav_rows), ais=len(v.ais_rows), eventos=len(v.event_rows)),
               estado=v.lbl_estado.text()),
          open(f"{SAL}/_resumen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
v.mapa.detener()
v.close()
print("fin")
