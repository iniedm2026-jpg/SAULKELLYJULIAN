"""Prueba de humo de la interfaz: recorre las pantallas y guarda capturas (QT_QPA_PLATFORM=offscreen).

La aplicación tiene dos pantallas de trabajo, «Analizar planos» y «Hallazgos», más la configuración. Se analizan desde la
pantalla, con el hilo de trabajo real, dos planos .idw del juego 5029 (de Planos/Planos.zip) como juego; se validan
hallazgos y se recorren las pestañas de apoyo (cajetín y cotas). Se abren además un escaneo real (Anexo 32), un PDF del
formato ACP 2025 (con su lectura OCR de contraste) y un análisis guardado por una versión anterior.
"""
import json
import sys
import tempfile
import time
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import os  # noqa: E402

if os.environ.get("QT_QPA_PLATFORM") == "offscreen" and Path(r"C:\Windows\Fonts").exists():
    os.environ.setdefault("QT_QPA_FONTDIR", r"C:\Windows\Fonts")  # sin esto el modo offscreen dibuja cuadros, no letras

from PySide6.QtWidgets import QApplication  # noqa: E402

from rvp import motor  # noqa: E402
import rvp.reporte as reporte  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402
from rvp.ui.estilo import QSS  # noqa: E402
from rvp.ui.ventana import ANALIZAR, CONFIGURACION, HALLAZGOS, VentanaPrincipal  # noqa: E402

salida = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="rvp_capturas_"))
salida.mkdir(parents=True, exist_ok=True)
planos = Path(tempfile.mkdtemp(prefix="rvp_idw_"))
with zipfile.ZipFile(RAIZ / "Planos" / "Planos.zip") as z:
    for n in z.namelist():
        if any(x in n for x in ("5029-206", "5029-218")) and not Path(n).name.lower().startswith("copy"):
            z.extract(n, planos)
idw = sorted(planos.rglob("*.idw"))
assert len(idw) == 2, f"faltan los .idw de prueba: {idw}"

app = QApplication(sys.argv)
app.setStyle("Fusion")
app.setStyleSheet(QSS)
config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
config["carpeta_datos"] = str(Path(tempfile.mkdtemp(prefix="rvp_ui_")))
config["usuario"] = "Revisor de prueba"
v = VentanaPrincipal(config)
v.resize(1440, 900)
v.show()
h = v.hallazgos


def captura(nombre):
    app.processEvents()
    v.grab().save(str(salida / f"{nombre}.png"))


# ---------------------------------------------------------- pantallas
textos = [v.navegacion.item(i).text() for i in range(v.navegacion.count())]
assert textos == ["Analizar planos", "Hallazgos", "Configuración"], f"pantallas de más o de menos: {textos}"
assert v.paginas.currentIndex() == ANALIZAR, "sin análisis guardados debe abrir en «Analizar planos»"
v.navegacion.setCurrentRow(HALLAZGOS)
captura("2a_hallazgos_vacio")
v.navegacion.setCurrentRow(CONFIGURACION)
captura("4_configuracion")

# ---------------------------------------------------------- analizar todos los planos desde la pantalla
v.navegacion.setCurrentRow(ANALIZAR)
historico = next(l["id"] for l in v.db.listas() if "históricos" in l["nombre"])
v.analizar.lista.setCurrentIndex(v.analizar.lista.findData(historico))
v.analizar.archivos.agregar([str(planos)])  # una carpeta: se agregan todos sus planos
assert v.analizar.archivos.count() == 2 and "2" in v.analizar.b_analizar.text(), "la carpeta no agregó sus dos planos"
captura("1_analizar")
v.analizar._analizar()
inicio = time.time()
while v.analizar.trabajo is not None and time.time() - inicio < 900:
    app.processEvents()
    time.sleep(0.05)
app.processEvents()
assert v.analizar.trabajo is None, "el análisis no terminó"
assert v.paginas.currentIndex() == HALLAZGOS, "al terminar no se abrieron los hallazgos"
assert h.t_planos.rowCount() == 3, f"deben quedar dos planos y el juego: {h.t_planos.rowCount()}"
assert h.es_juego(), "con varios planos se abre primero el juego"
captura("2b_juego")

# ---------------------------------------------------------- hallazgos de un plano y su validación
fila_206 = next(i for i in range(h.t_planos.rowCount()) if "5029-206" in h.t_planos.item(i, 0).text())
h.t_planos.selectRow(fila_206)
app.processEvents()
assert "5029-206" in h.l_titulo.text() and h.t_hallazgos.rowCount() > 0, "no se cargó el plano elegido"
captura("2c_hallazgos")
h.t_hallazgos.selectRow(0)
captura("2d_hallazgo_seleccionado")
assert "En la hoja:" in h.l_detalle.text(), "el detalle no dice dónde está el número en la hoja"
pendientes_antes = h.t_planos.item(h.t_planos.currentRow(), 4).text()
h.comentario.setText("Práctica aceptada en planos históricos")
h._validar("Descartado")
h.t_hallazgos.selectRow(1)
h._validar("Confirmado")
h.t_hallazgos.selectRow(2)
h.comentario.setText("Falta la especificación del proveedor")
h._validar("Requiere datos")
pendientes_despues = h.t_planos.item(h.t_planos.currentRow(), 4).text()
assert pendientes_antes != pendientes_despues, f"«Por validar» no cambió al validar: {pendientes_antes} → {pendientes_despues}"
captura("2e_validados")
h.pestanas.setCurrentIndex(1)  # 2.7.4: información general, con cada dato en español y en inglés
general = {h.t_general.item(f, 1).text(): h.t_general.item(f, 2).text() for f in range(h.t_general.rowCount())}
assert "Dibujado por / Drawn by" in general and "Aprobado por / Approved by" in general and "Título / Title" in general,     f"faltan datos en la información general: {sorted(general)}"
captura("3_general")
h.pestanas.setCurrentIndex(2)
h.t_rotulo.selectRow(0)
captura("3a_cajetin")
h.pestanas.setCurrentIndex(3)
h.f_cotas.setCurrentIndex(1)
h.t_cotas.selectRow(0)
assert h.t_cotas.rowCount() >= 1 and "1 5/8" in h.t_cotas.item(0, 1).text(), "falta la cota 1 5/8 para revisar"
captura("3b_cotas_revisar")
h.pestanas.setCurrentIndex(0)

# ---------------------------------------------------------- escaneo real y PDF del formato ACP 2025
guia_id = next(l["id"] for l in v.db.listas() if "Guía" in l["nombre"])
guia = RAIZ / "Nuevo visor artificial" / "03_normas_y_bibliografia" / "Guía para el desarrollo de planos.pdf"
if guia.exists():  # escaneo real (Anexo 32): lo leído con OCR se muestra como inferido
    import fitz
    anexo = planos / "Anexo 32 SK-55-17.pdf"
    with fitz.open(str(guia)) as g, fitz.open() as pdf:
        pdf.insert_pdf(g, from_page=111, to_page=111)
        pdf.save(str(anexo))
    v.mostrar_analisis(motor.ejecutar(v.db, config, anexo, {"lista_id": guia_id}))
    h.pestanas.setCurrentIndex(2)
    origenes = {h.t_rotulo.item(f, 3).text() for f in range(h.t_rotulo.rowCount())}
    assert any(o.startswith("Inferido") for o in origenes), f"el cajetín leído con OCR no se muestra como inferido: {origenes}"
    captura("5a_escaneo_cajetin")
acp2025 = RAIZ / "pruebas" / "reales" / "5184-0002-M-0003.pdf"
if acp2025.exists():  # formato ACP 2025: cada dato del cajetín con su lectura OCR de contraste
    v.mostrar_analisis(motor.ejecutar(v.db, config, acp2025, {"lista_id": guia_id}))
    h.pestanas.setCurrentIndex(2)
    ocr = [h.t_rotulo.item(f, 4).text() for f in range(h.t_rotulo.rowCount())]
    assert ocr.count("Coincide") >= 5, f"el cajetín del PDF vectorial no trae la lectura OCR de contraste: {ocr}"
    # 2.7.0: la tabla de revisiones vacía se lista como ubicada y el cajetín siempre trae la revisión y la tabla
    datos = [h.t_rotulo.item(f, 1).text().split(" / ")[0] for f in range(h.t_rotulo.rowCount())]  # «Revisión / Revision»
    assert "Número de plano" in datos and "Revisión" in datos and "Tabla de revisiones" in datos, \
        f"faltan las filas del número o de la revisión: {datos}"
    filas_rev = [h.t_revisiones.item(f, 3).text() for f in range(h.t_revisiones.rowCount())]
    assert any("tabla ubicada" in x for x in filas_rev) and "ubicada" in h.l_revisiones.text(), \
        f"la tabla de revisiones vacía no se muestra como ubicada: {filas_rev} · {h.l_revisiones.text()}"
    h.t_revisiones.selectRow(0)  # se marca en la hoja
    captura("5b_acp2025_cajetin")
    h.pestanas.setCurrentIndex(0)
    captura("5c_acp2025_hallazgos")


# ---------------------------------------------------------- análisis guardados por versiones anteriores
def como_version_anterior(d, con_partes=True):
    """datos_rotulo de una hoja como lo guardaba la versión anterior: sin origen, subnotas, responsables ni listas de
    globos y símbolos; ``con_partes=False``: como la versión 1 (sin inventario de partes ni datos verificados)."""
    viejo = {k: d[k] for k in ("campos", "tamano", "texto", "rotulo_confianza", "tipo_plano", "unidades", "cotas", "globos",
                               "simbolos", "capa_ocr", "lectura") if k in d}
    viejo["revisiones"] = [{k: r.get(k, "") for k in ("revision", "fecha", "descripcion")} for r in d.get("revisiones", [])]
    viejo["vistas"] = [{k: x.get(k) for k in ("nombre", "tipo", "escala", "escala_texto", "fuera")} for x in d.get("vistas", [])]
    viejo["tablas"] = [{"tipo": t["tipo"], "titulo": t.get("titulo", ""), "columnas": t.get("columnas", []),
                        "filas": [{k: x for k, x in f.items() if k != "_caja"} for f in t.get("filas", [])]} for t in d.get("tablas", [])]
    viejo["notas"] = [{"titulo": n["titulo"], "items": [{"numero": i["numero"], "texto": i["texto"]} for i in n["items"]]}
                      for n in d.get("notas", [])]
    viejo["tolerancias"] = {k: x for k, x in (d.get("tolerancias") or {}).items() if k not in ("caja", "origen")}
    if con_partes:
        viejo["partes"] = [{k: p[k] for k in ("clave", "parte", "estado", "lectura", "detalle", "caja", "puntos") if k in p}
                           for p in d.get("partes", [])]
        viejo["verificacion"] = {"datos": [{k: x for k, x in f.items() if k not in ("origen", "valores", "como", "clave", "ocr")}
                                           for f in (d.get("verificacion") or {}).get("datos", [])],
                                 "cotas": [{k: x for k, x in c.items() if k not in ("origen", "ocr")}
                                           for c in (d.get("verificacion") or {}).get("cotas", [])]}
    return viejo


aid = next(a["id"] for a in v.db.analisis() if "5029-218" in a["archivo_nombre"])
for con_partes, nombre in ((True, "6a_version_anterior"), (False, "6b_version_1")):
    a = v.db.obtener_analisis(aid)
    viejo = {n: como_version_anterior(d, con_partes) for n, d in a["datos_rotulo"].items()}
    v.db.con.execute("UPDATE analisis SET datos_rotulo = ?, carpeta = carpeta WHERE id = ?", (json.dumps(viejo, ensure_ascii=False), aid))
    v.db.con.execute("UPDATE hallazgos SET cajas = '' WHERE analisis_id = ?", (aid,))  # sin zonas precisas (antes de la 2.5)
    v.db.con.commit()
    v.mostrar_analisis(aid)
    for i in range(h.pestanas.count()):
        h.pestanas.setCurrentIndex(i)
        app.processEvents()
    for t in (h.t_hallazgos, h.t_rotulo, h.t_revisiones, h.t_cotas):
        if t.rowCount():
            t.selectRow(0)
    assert h.t_rotulo.rowCount() >= 1, "el análisis anterior no muestra el cajetín"
    h.pestanas.setCurrentIndex(0)
    captura(nombre)
    for generar, extension in ((reporte.generar_pdf, ".pdf"), (reporte.generar_excel, ".xlsx"), (reporte.generar_markdown, ".md"),
                               (reporte.generar_json, ".json")):
        assert generar(v.db, aid, salida / f"{nombre}{extension}").exists()

# ---------------------------------------------------------- eliminar un análisis
antes = h.t_planos.rowCount()
v.db.eliminar_analisis(aid)
h.refrescar_planos()
assert h.t_planos.rowCount() == antes - 1 and h.aid != aid, "el análisis eliminado sigue en la lista"
print("Capturas en", salida)
