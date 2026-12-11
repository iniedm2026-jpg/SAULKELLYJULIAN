"""Genera docs/Manual_de_usuario.pdf con capturas reales de la aplicación (planos 5029 de Planos/Planos.zip).

Requiere QT_QPA_PLATFORM=offscreen y QT_QPA_FONTDIR=<carpeta de fuentes de Windows> para las capturas.
"""
import html
import io
import json
import sys
import tempfile
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import fitz  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from rvp import NOMBRE_COMPLETO, VERSION, lista_dm, motor  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402
from rvp.ui.estilo import QSS  # noqa: E402
from rvp.ui.ventana import VentanaPrincipal  # noqa: E402

CAPTURAS = RAIZ / "docs" / "capturas"
MUESTRAS = RAIZ / "pruebas" / "muestras"
AZUL = "#003E6C"
PLANOS = ("5029-200", "5029-206", "5029-211", "5029-218")


def _idw():
    destino = Path(tempfile.mkdtemp(prefix="rvp_manual_idw_"))
    with zipfile.ZipFile(RAIZ / "Planos" / "Planos.zip") as z:
        for n in z.namelist():
            if any(x in n for x in PLANOS) and not Path(n).name.lower().startswith("copy"):
                z.extract(n, destino)
    return sorted(destino.rglob("*.idw"))


def capturas():
    CAPTURAS.mkdir(parents=True, exist_ok=True)
    for viejo in CAPTURAS.glob("*.png"):  # capturas de pantallas que ya no existen
        viejo.unlink()
    app = QApplication.instance() or QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config["carpeta_datos"] = tempfile.mkdtemp(prefix="rvp_manual_")
    config["usuario"] = "Revisor"
    v = VentanaPrincipal(config)
    historico = next(l["id"] for l in v.db.listas() if "históricos" in l["nombre"])
    lote = v.db.nuevo_codigo("LOTE")
    idw = _idw()
    ids = [motor.ejecutar(v.db, config, r, {"lista_id": historico, "lote": lote}) for r in idw]
    juego = motor.ejecutar_juego(v.db, config, lote, {"lista_id": historico})
    v.statusBar().hide()
    v.resize(1440, 900)
    v.show()
    h = v.hallazgos

    def foto(nombre):
        app.processEvents()
        v.grab().save(str(CAPTURAS / f"{nombre}.png"))

    v.navegacion.setCurrentRow(0)
    v.analizar.archivos.agregar([str(r) for r in idw])
    foto("analizar")
    v.analizar.archivos.clear()
    cuna = ids[next(i for i, r in enumerate(idw) if "5029-206" in r.name)]  # una cota no coincide con lo dibujado
    v.mostrar_analisis(cuna)
    h.t_hallazgos.selectRow(0)
    foto("hallazgos")
    h.pestanas.setCurrentIndex(1)
    fila = next((i for i in range(h.t_rotulo.rowCount()) if "Fecha" in h.t_rotulo.item(i, 1).text()), 0)
    h.t_rotulo.selectRow(fila)
    foto("datos")
    h.pestanas.setCurrentIndex(2)
    h.f_cotas.setCurrentIndex(1)  # para revisar
    h.t_cotas.selectRow(0)
    foto("cotas")
    v.mostrar_analisis(juego)
    h.pestanas.setCurrentIndex(0)
    h.t_hallazgos.selectRow(0)
    foto("juego")
    v.navegacion.setCurrentRow(2)
    foto("configuracion")
    v.close()


def e(t):
    return html.escape(str(t))


def tabla(encabezados, filas, por_bloque=18):
    """Tablas cortas: el motor de maquetación de MuPDF no parte bien tablas largas entre páginas."""
    th = "".join(f'<th style="background-color:{AZUL};color:#FFFFFF;padding:3px;text-align:left;">{e(h)}</th>' for h in encabezados)
    bloques = []
    for i in range(0, max(1, len(filas)), por_bloque):
        tr = "".join("<tr>" + "".join(f'<td style="padding:3px;border-bottom:1px solid #D9D9D9;">{c}</td>' for c in f) + "</tr>"
                     for f in filas[i:i + por_bloque])
        bloques.append(f'<table style="width:100%;border-collapse:collapse;font-size:7.5pt;"><tr>{th}</tr>{tr}</table>')
    return "<p></p>".join(bloques)


def img(nombre, titulo):
    if not (CAPTURAS / f"{nombre}.png").exists():
        return ""
    return f'<p style="text-align:center;"><img src="{nombre}.png" width="500"/><br/><i style="font-size:8pt;color:#5F6B76;">{e(titulo)}</i></p>'


def h1(t):
    return f'<h1 style="color:{AZUL};font-size:15pt;margin-top:14px;">{e(t)}</h1>'


def h2(t):
    return f'<h2 style="color:{AZUL};font-size:11.5pt;margin-top:10px;">{e(t)}</h2>'


def p(t):
    return f'<p style="text-align:justify;">{t}</p>'


def lista(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def contenido():
    puntos = tabla(["Código", "Punto", "Nivel", "Fuente"],
                   [[f"<b>{c[0]}</b>", e(c[2]), e(c[6]), e(c[4])] for c in lista_dm.PUNTOS])
    return "".join([
        f'<h1 style="color:{AZUL};font-size:22pt;margin-bottom:0;">Manual de usuario</h1>',
        f'<p style="font-size:13pt;color:#5F6B76;margin-top:2px;">{e(NOMBRE_COMPLETO)} · Versión {VERSION}</p>',
        h1("1. Para qué sirve"),
        p("La aplicación revisa planos de <b>Diseño de Máquinas</b> de la ACP y entrega sus <b>hallazgos</b>: lee cada plano "
          "(cajetín, vistas, cotas, tablas, notas, tolerancias y símbolos), aplica la lista de verificación DM (Guía para el "
          "desarrollo de planos 2025, Anexos 32-34 y ASME Y14.5-2018) y señala en la hoja dónde está cada hallazgo. Cada "
          "hallazgo trae su evidencia, consecuencia, fundamento, corrección propuesta, prioridad y certeza, y queda "
          "<b>pendiente</b> hasta que el revisor lo valida."),
        p("<b>La aplicación no aprueba ni certifica planos.</b> Lo que no encuentra no demuestra que el plano cumpla. Todo se "
          "procesa en el equipo: lectura de .idw, PDF y DXF, OCR de Windows y visión artificial con OpenCV."),
        p("Tiene dos pantallas de trabajo: <b>Analizar planos</b> y <b>Hallazgos</b>, más la <b>Configuración</b>."),
        h1("2. Instalación"),
        lista([f"Ejecute <b>RevisionPlanos_Setup_{VERSION}.exe</b>. No requiere permisos de administrador ni Python.",
               "Requisitos: Windows 10 u 11 de 64 bits.",
               "Los análisis se guardan en <i>%LOCALAPPDATA%\\RevisionPlanos\\datos</i>; al actualizar la aplicación se conservan."]),
        h1("3. Analizar planos"),
        lista(["Arrastre los planos o una carpeta completa a la lista (.idw de Inventor, PDF, DXF, PNG, JPG, TIF), o use "
               "<b>Agregar planos</b> y <b>Agregar carpeta</b>.",
               "Elija la lista de verificación: <b>Guía ACP 2025</b> para planos nuevos o <b>Planos históricos</b>, que no exige "
               "prácticas que no regían cuando se dibujó el plano (idioma, Calibri, numeración nueva) y conserva los requisitos "
               "técnicos de ASME Y14.5.",
               "Con varios planos, <b>Revisar también el juego completo</b> cruza los planos entre sí: lista de planos, materiales, "
               "referencias y revisiones (puntos M-01 a M-08).",
               "Pulse <b>Analizar</b>. Al terminar se abren los hallazgos. Si ya existe otra revisión del mismo número de plano, "
               "se comparan las dos (punto L-03)."]),
        img("analizar", "Analizar planos: una carpeta con cuatro planos .idw"),
        h1("4. Hallazgos"),
        p("A la izquierda están los planos analizados (los más recientes arriba) con sus hallazgos de prioridad alta (A), media "
          "(M) y baja (B) y los que faltan validar (Pend.); un juego aparece como una fila propia. Al elegir uno se ve a la "
          "derecha: arriba, la hoja con cada hallazgo señalado; abajo, la lista de hallazgos y el detalle del elegido."),
        lista(["<b>Números en la hoja</b>: cada hallazgo tiene el mismo número en la lista y en la hoja, con el color de su "
               "prioridad (rojo alta, naranja media, ocre baja; gris los no verificables). Los hallazgos de una misma zona comparten "
               "el recuadro y ponen sus números uno al lado del otro; uno que señala varios elementos (cada cota en fracciones, cada "
               "abreviatura) marca cada uno; los que no tienen una zona en la hoja (el marco entero, las fuentes, un texto fuera "
               "del papel, los del documento completo) van en la franja de arriba. Un clic en un número elige su hallazgo. "
               "Los recuadros se dibujan con una línea delgada, un poco por fuera de lo marcado, y los números tienen tamaño "
               "fijo: al acercarse con la rueda del mouse no crecen y quedan pegados a su recuadro, así una cota chica y sus "
               "vecinas se leen completas.",
               "<b>Detalle</b>: punto de la lista, prioridad, resultado, certeza, evidencia, ubicación, consecuencia, corrección "
               "propuesta, lo que aprende el autor y fundamento.",
               "<b>Confirmar</b>: el hallazgo es correcto. <b>Descartar</b>: falsa alarma (el motivo es obligatorio y sirve para "
               "mejorar la regla). <b>Requiere datos</b>: no se puede decidir sin más información (motivo obligatorio). "
               "<b>Pendiente</b>: deshace la decisión. Cuando no queda ninguno pendiente, el análisis pasa a «Validado».",
               "<b>Qué cambia al validar</b>: la decisión queda en el análisis con el usuario, la fecha y el motivo; un "
               "hallazgo descartado deja de contarse (A, M, B y Pend.), se ve tenue en la hoja y sale del reporte PDF a un "
               "anexo de descartados. La validación no entrena la aplicación ni cambia otros análisis (tampoco otro análisis "
               "del mismo archivo), y <b>Reanalizar</b> la borra. Las reglas se ajustan en una versión nueva, a partir de los "
               "motivos de los descartes.",
               "Los filtros muestran solo hallazgos, solo no verificables, los puntos que cumplen o los que no aplican, por "
               "prioridad y por hoja.",
               "<b>Reanalizar</b> vuelve a analizar el plano con la versión actual (se pierden las validaciones). <b>Eliminar</b> "
               "quita el análisis de la lista."]),
        img("hallazgos", "Hallazgos del plano 5029-206 con el primero elegido y su recuadro resaltado en la hoja"),
        h2("4.1 Cajetín y cotas"),
        p("Como apoyo para validar, la pestaña <b>Cajetín y fechas</b> muestra cada dato del cajetín, cada fecha, la tolerancia "
          "general y la tabla de revisiones con el valor leído, su origen (escrito en el plano, extraído del CAD o inferido por "
          "OCR) y lo que se comprobó. La pestaña <b>Cotas</b> hace lo mismo con cada cota. Al elegir una fila, la hoja muestra el "
          "dato. En un PDF con texto vectorial, la columna <b>OCR</b> dice si el OCR lee lo mismo impreso en la zona del dato: "
          "<b>Coincide</b>, <b>Parecido</b>, <b>Difiere</b> (el dato pasa a «Con dudas»: confirme en el plano que el texto del "
          "PDF es el que se ve) o <b>Sin lectura</b>."),
        lista(["<b>Correcto</b>: se leyó y pasa sus comprobaciones. <b>Revisar</b>: tiene un problema o no coincide con otro "
               "dato. <b>Con dudas</b>: lectura por confirmar. <b>Sin dato</b>: vacío o no encontrado. <b>Sin "
               "comprobaciones</b>: ninguna regla revisa esa cota (pies y pulgadas «2'-4\"»).",
               "<b>Fracción</b> (E-06, 2.7.2): cada cota en fracciones de pulgada («1 3/4», «R1/4 TYP.») dice qué pasa con "
               "ella en el punto E-06 de su hoja y el número del hallazgo que la señala. Mientras ese hallazgo esté pendiente, "
               "confirmado o con «Requiere datos», la cota queda «Revisar»; si se descarta (con su motivo) o la hoja acepta "
               "las fracciones por su tolerancia general (planos históricos), queda «Correcto». Cambia en cuanto se valida el "
               "hallazgo.",
               "<b>Fechas</b> (B-10): reales, no posteriores al análisis y en orden. <b>Coherencia del cajetín</b> (B-11): número y "
               "hoja, revisión del cajetín y de la tabla, tamaño declarado y de la hoja, escala reconocible.",
               "<b>Revisiones</b> (2.7): en cada hoja se ubica el espacio de las revisiones, la tabla de revisiones completa (con sus "
               "filas vacías) y la casilla REV. del cajetín, aunque no tenga nada escrito. Las filas <b>Revisión</b> y <b>Tabla de "
               "revisiones</b> dicen si la tabla está vacía (el plano no escribe una revisión), si tiene revisiones (la vigente es la "
               "más reciente o la de la casilla), si solo hay casilla o si no se encontró; al elegirlas se marcan en la hoja.",
               "<b>Cotas frente a lo dibujado</b> (E-14, solo .idw): la distancia entre las flechas, a la escala de la vista, debe "
               "dar el valor escrito. En el juego 5029 coinciden 319 cotas y 3 no (5029-206, -207 y -210).",
               "<b>Planos de Inventor 2025</b> (formato «Canal de Panamá», 2.7.3): se leen los títulos con la pieza antes de la "
               "vista («Yoke Plate B: Vista Lateral»), los ajustes con sus desviaciones entre paréntesis («⌀8.68 H11 "
               "(+.01/-.00)») como una sola cota con su tolerancia, los datos de las soldaduras apiladas en una raya vertical "
               "(tamaños, aberturas y ángulos: no son cotas) y la lista de abreviaturas que anuncia una nota («6. Abreviaturas:»). "
               "Si el OCR de la hoja entera lee distinto un dato, se vuelve a leer el recorte de su zona antes de dejarlo «Con "
               "dudas» (un nombre subrayado del cajetín ya no queda con dudas).",
               "<b>Plano modelo</b> (2.7.4): todos los análisis toman como base el plano «25119 - Yoke Panquiaco 2». El punto "
               "B-09 compara cada hoja con los 17 elementos de su cajetín y de su hoja (casillas Dibujado, Diseñado, Verificado, "
               "Escala, Tolerancia, Fecha, Hoja, Tamaño, Revisado, Presentado y Aprobado, encabezado de la ACP, tabla de "
               "revisiones, símbolo de proyección, notas generales y lista de partes con sus columnas). En los planos nuevos lo "
               "que falta es un hallazgo; en los históricos queda como referencia.",
               "<b>Información general</b> (2.7.4): la pestaña del mismo nombre resume el plano con cada dato en español y en "
               "inglés: identificación, quién dibujó, diseñó, verificó, revisó, presentó y aprobó (con su cargo), el sello y si "
               "está firmado, el contenido (partes, materiales, peso, vistas, cotas, soldaduras, notas y normas citadas) y el "
               "resultado. Los reportes PDF, Excel y Markdown traen la misma sección. En «Cajetín y fechas» cada dato también "
               "lleva su nombre en inglés («Dibujado por / Drawn by»).",
               "<b>Solo errores</b> (2.7.4): la lista de hallazgos muestra de entrada solo los errores (filtro «Solo hallazgos "
               "(errores)») y la hoja marca solo esos. Lo que el plano modelo hace no es un error: las pulgadas, sus escalas "
               "(1:2 a 1:18 y 1/8), sus fuentes (Calibri, Tahoma, ISOCPEUR), la hoja sin cuadrícula de zonas, la lista de partes "
               "numerada de arriba hacia abajo, la vista 3D con escala, el tamaño de hoja y no declarar la edición de ASME Y14.5 quedan «No aplica» "
               "con lo observado. Las notas no se juzgan por el material que piden: se revisa que estén escritas sin errores y "
               "que no falte ninguna.",
               "<b>Cotas que concuerdan</b> (2.7.4): F-08 comprueba que las desviaciones de cada ajuste (H11, h6, JS7) sean las "
               "de su clase ISO 286 para el tamaño nominal (en pulgadas, pasado a mm); E-17, que el espesor de cada plancha de "
               "la lista de partes aparezca en las cotas de la pieza (en un anillo, la pared). <b>Ortografía</b> (N-01): además "
               "de las palabras mal escritas, las tildes y eñes que faltan en las hojas en español («Tip.» por «Típ.», "
               "«LAMINAS», «SECCION»), la nota sin espacio tras su número («1.Verificar»), la palabra repetida y la pieza "
               "escrita con mayúsculas distintas en la lista y en su vista.",
               "<b>Formato de las escalas</b> (D-07, 2.7.5): todas las escalas escritas, en cada vista y en el cajetín, van "
               "con dos puntos («1:10», «Escala 1 : 18»), como el plano modelo. Una escala escrita de otra forma («1/8», "
               "«1/4\"=1'», «FULL SIZE») es un hallazgo, con su equivalente («es 1:8»). «Sin escala» e «Indicada» no se "
               "juzgan por su formato."]),
        img("datos", "Cajetín y fechas del 5029-206: la fecha elegida y sus comprobaciones"),
        img("cotas", "Cotas para revisar del 5029-206: el valor escrito no coincide con lo dibujado"),
        h2("4.2 Juego de planos"),
        p("El análisis del juego cruza los planos analizados juntos: lista de planos frente a planos incluidos (M-01), materiales "
          "(M-02), referencias a otros planos (M-03), revisiones (M-04), nombre del proyecto (M-05), valores autoincrementados al "
          "copiar filas (M-06), listas de partes frente a los planos referenciados (M-07) y errores ortográficos repetidos (M-08). "
          "El selector de hoja muestra cada plano del juego."),
        img("juego", "Hallazgos del juego 5029"),
        h2("4.3 Reportes"),
        lista(["<b>Reporte PDF</b>: resumen sin dictamen, hallazgos con su evidencia, consecuencia, fundamento y corrección, lo "
               "que no se pudo comprobar, los datos leídos del plano y cada hoja con los hallazgos señalados con su número.",
               "<b>Excel</b>: los hallazgos con todos sus campos y todo lo leído del plano (cajetín, revisiones, cotas, tablas, "
               "notas, vistas, globos y la lectura OCR de contraste de cada dato)."]),
        h1("5. Qué se lee de cada formato"),
        tabla(["Formato", "Qué se lee", "Certeza"], [
            ["<b>Inventor .idw</b>", "Texto exacto, vistas con su escala real, cotas con sus tolerancias y flechas, globos, "
             "marcos GD&T, símbolos de dato, líneas de corte, soldaduras y listas de partes. Cada cota lineal o de diámetro se "
             "compara con la longitud dibujada.", "Alta (datos del archivo)"],
            ["PDF vectorial", "Cada texto tal como está escrito en el PDF, trazos y círculos; las cotas con su tolerancia y las "
             "vistas por su título. El OCR lee además la hoja impresa y compara cada dato con lo que se ve; si la capa de texto no "
             "corresponde a lo impreso, la hoja se lee con OCR, y el texto dibujado con trazos que no está en la capa se agrega "
             "como inferido.", "Alta (lo leído con OCR: Inferencia)"],
            ["Imagen o PDF escaneado", "OCR de Windows con una segunda lectura por celdas y recortes, la hoja girada (cotas "
             "verticales) y ampliada, y un detector de símbolos propio (globos, marcos GD&T, símbolos de dato, soldaduras y "
             "proyección).", "Media (Inferencia)"],
            ["DXF (ASCII)", "Entidades, capas, bloques y atributos.", "Alta"]]),
        h1("6. Configuración"),
        lista(["<b>Usuario revisor</b>: el nombre que se registra en las validaciones y los reportes.",
               "<b>Carpeta de datos</b>: dónde se guardan los análisis (se aplica al reiniciar).",
               "<b>Lectura del plano</b>: OCR de las hojas escaneadas, comparación de cada dato de los PDF vectoriales con lo que el "
               "OCR lee impreso (suma unos segundos por hoja), idioma del OCR y detector de símbolos."]),
        img("configuracion", "Configuración"),
        h1("7. Lista de verificación de Diseño de Máquinas"),
        p("Los puntos de <i>LISTA_VERIFICACION_DM.md</i> más los criterios del piloto (B-10 fechas, B-11 coherencia del "
          "cajetín, N calidad del texto y M juego). <b>Automático</b>: regla sobre datos extraídos. <b>Asistido</b>: la "
          "aplicación aporta evidencia y decide el senior. <b>Guarda</b>: límite de la revisión, no produce resultados. Ningún "
          "punto está validado todavía por el senior."),
        puntos,
        h1("8. Límites"),
        lista(["No se miden cotas sobre imágenes ni se inventan tolerancias, ajustes, materiales, espesores o tamaños de soldadura.",
               "La comparación de cotas con lo dibujado usa la geometría del .idw y solo cubre cotas lineales y de diámetro con dos "
               "flechas.",
               "En escaneos el OCR lee bien el cajetín, pero confunde «⌀», «°» y las barras de fracción en parte de las cotas: "
               "revise las cotas de un escaneo en el plano. Lo que no pudo leer queda «No verificable», no como ausencia, y en "
               "un escaneo ningún hallazgo es «Observable».",
               "La lectura de .idw se hizo por ingeniería inversa (InventorLoader, GPL-2.0) y se validó con 30 planos de un mismo "
               "origen: conserve también el PDF oficial.",
               "La suficiencia de vistas, la disposición en tercer ángulo, la sobreacotación y la soldadura requieren juicio del senior."]),
        h1("9. Línea de comandos"),
        p("<tt>RevisionPlanos.exe --analizar &lt;archivo o carpeta&gt; --salida &lt;carpeta&gt; [--lista \"históricos\"] [--juego]"
          "</tt><br/>Genera por plano un PDF, un Excel y un informe Markdown; con --juego, también el análisis del juego; y "
          "<i>resumen_analisis.json</i>."),
    ])


def generar():
    capturas()
    cuerpo = f'<html><body style="font-family:sans-serif;font-size:9.5pt;color:#262626;">{contenido()}</body></html>'
    historia = fitz.Story(html=cuerpo, archive=fitz.Archive(str(CAPTURAS)))
    caja = fitz.paper_rect("a4")
    area = caja + (50, 50, -50, -50)
    memoria = io.BytesIO()
    escritor = fitz.DocumentWriter(memoria)
    mas, n = 1, 0
    while mas and n < 120:
        n += 1
        dispositivo = escritor.begin_page(caja)
        mas, _ = historia.place(area)
        historia.draw(dispositivo)
        escritor.end_page()
    escritor.close()
    doc = fitz.open("pdf", memoria.getvalue())
    for i, pagina in enumerate(doc, 1):
        pagina.insert_text((50, caja.height - 25), f"{NOMBRE_COMPLETO} · Manual de usuario", fontsize=7, color=(0.4, 0.4, 0.4))
        pagina.insert_text((caja.width - 100, caja.height - 25), f"Página {i} de {doc.page_count}", fontsize=7, color=(0.4, 0.4, 0.4))
    doc.set_metadata({"title": "Manual de usuario", "subject": NOMBRE_COMPLETO, "creator": NOMBRE_COMPLETO})
    destino = RAIZ / "docs" / "Manual_de_usuario.pdf"
    doc.save(str(destino), garbage=3, deflate=True)
    print("Manual:", destino, doc.page_count, "páginas")


if __name__ == "__main__":
    generar()
