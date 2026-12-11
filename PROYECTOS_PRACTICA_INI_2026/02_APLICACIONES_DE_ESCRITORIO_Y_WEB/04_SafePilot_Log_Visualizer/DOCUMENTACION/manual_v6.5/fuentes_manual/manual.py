"""Genera manual.html (manual de usuario y documentación técnica de SafePilot 6.5) a partir de capturas reales.
Mismo sistema de diseño que el manual de OPP-S. Luego se imprime a PDF con Edge (imprimir_pdf.ps1)."""
import html
import json
import os

from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
CAP = f"{BASE}/capturas"
IMG = f"{BASE}/img"
os.makedirs(IMG, exist_ok=True)
CSS_PX = 688  # ancho útil de la página A4 (182 mm) en píxeles CSS

RES = json.load(open(f"{CAP}/_resumen.json", encoding="utf-8"))  # conteos y exportación del ejemplo (capturas.py)
UI = json.load(open(f"{CAP}/datos_ui.json", encoding="utf-8"))  # opciones reales de los desplegables (datos_ui.py)
COLUMNAS = json.load(open(f"{CAP}/columnas_csv.json", encoding="utf-8"))  # encabezados de los CSV exportados

# ---------- imágenes ----------
tam = {}
_json = {}


def jpg(nombre):
    src = f"{CAP}/{nombre}.png"
    dst = f"{IMG}/{nombre}.jpg"
    im = Image.open(src).convert("RGB")
    tam[nombre] = im.size
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src) or os.path.getmtime(dst) < os.path.getmtime(__file__):
        im.save(dst, quality=88, optimize=True, progressive=True)
    return f"img/{nombre}.jpg"


def _guardar_derivada(nombre, im, widgets):
    im.save(f"{CAP}/{nombre}.png")
    json.dump(dict(w=im.width, h=im.height, widgets=widgets), open(f"{CAP}/{nombre}.json", "w", encoding="utf-8"),
              ensure_ascii=False)


def derivar_partida(base, nuevo, corte, sep=8):
    """Parte una franja ancha en dos filas (izquierda arriba, derecha abajo) para que se lea en la página."""
    im = Image.open(f"{CAP}/{base}.png").convert("RGB")
    d = json.load(open(f"{CAP}/{base}.json", encoding="utf-8"))
    ancho = max(corte, im.width - corte)
    out = Image.new("RGB", (ancho, im.height * 2 + sep), "#ffffff")
    out.paste(im.crop((0, 0, corte, im.height)), (0, 0))
    out.paste(im.crop((corte, 0, im.width, im.height)), (0, im.height + sep))
    ws = []
    for r in d["widgets"]:
        r = dict(r)
        if r["x"] >= corte:
            r["x"] -= corte
            r["y"] += im.height + sep
        ws.append(r)
    _guardar_derivada(nuevo, out, ws)


def derivar_margen(base, nuevo, arriba=28, color="#ffffff"):
    """Agrega un margen superior para colocar los marcadores encima de los botones."""
    im = Image.open(f"{CAP}/{base}.png").convert("RGB")
    d = json.load(open(f"{CAP}/{base}.json", encoding="utf-8"))
    out = Image.new("RGB", (im.width, im.height + arriba), color)
    out.paste(im, (0, arriba))
    _guardar_derivada(nuevo, out, [dict(r, y=r["y"] + arriba) for r in d["widgets"]])


def derivar_recorte(base, nuevo, caja):
    im = Image.open(f"{CAP}/{base}.png").convert("RGB")
    _guardar_derivada(nuevo, im.crop(caja), [])


def derivar_franjas(base, nuevo, franjas, sep=6):
    """Une franjas horizontales de una captura (quita el espacio vacío intermedio)."""
    im = Image.open(f"{CAP}/{base}.png").convert("RGB")
    partes = [im.crop((0, a, im.width, b)) for a, b in franjas]
    out = Image.new("RGB", (im.width, sum(p.height for p in partes) + sep * (len(partes) - 1)), "#d5dde6")
    y = 0
    for p in partes:
        out.paste(p, (0, y))
        y += p.height + sep
    _guardar_derivada(nuevo, out, [])


derivar_franjas("p25b_video_progreso", "p25bs_video_progreso", [(0, 165), (596, 661)])
derivar_franjas("p25c_video_final", "p25cs_video_final", [(0, 160), (596, 661)])
derivar_partida("p03_procesando", "p03s_procesando", 750)
derivar_partida("p06_banda", "p06s_banda", 750)
derivar_margen("p07_barra_mapa", "p07p_barra_mapa")
derivar_margen("p08_reproduccion", "p08p_reproduccion")
derivar_recorte("p12b_esclusa_mapa", "p12c_esclusa", (130, 80, 865, 570))


def W(cap, clave, por="attr", dy=0.5, dx=0, n=0, arriba=False):
    """Coordenada (x, y) del control 'clave' en la captura 'cap', leída del árbol de widgets guardado con ella.
    Con arriba=True, el marcador va centrado encima del control."""
    if cap not in _json:
        _json[cap] = json.load(open(f"{CAP}/{cap}.json", encoding="utf-8"))
    hallados = []
    for r in _json[cap]["widgets"]:
        if r["w"] < 2 or r["h"] < 2:
            continue
        ok = (por == "attr" and r["attr"].endswith(clave)) or (por == "texto" and r["texto"].strip().startswith(clave)) \
            or (por == "tip" and r["tip"].startswith(clave))
        if ok:
            hallados.append(r)
    if len(hallados) <= n:
        raise KeyError(f"{cap}: {clave}")
    r = hallados[n]
    if arriba:
        return (r["x"] + r["w"] / 2 + dx, r["y"] - 13, "c")
    return (r["x"] + dx, r["y"] + r["h"] * dy)


def figura(nombre, pie, marcas=None, ancho=100, disp=None):
    """Imagen con marcadores numerados y pie de figura. (x, y) = inicio del elemento en píxeles de la captura;
    el marcador se dibuja justo a su izquierda para no tapar el texto."""
    ruta = jpg(nombre)
    Wd, H = tam[nombre]
    disp = disp or CSS_PX * ancho / 100
    esc = Wd / disp  # píxeles de imagen por píxel CSS
    m = ""
    for i, marca in enumerate(marcas or [], 1):
        x, y = marca[0], marca[1]
        if len(marca) < 3:  # a la izquierda del control
            x = max(x - 10 * esc, 9 * esc)
        else:  # centrado (encima del control)
            y = max(y, 9 * esc)
        m += f'<span class="marca" style="left:{x / Wd * 100:.2f}%;top:{y / H * 100:.2f}%">{i}</span>'
    figura.n += 1
    return (f'<figure style="width:{ancho}%"><div class="lienzo"><img src="{ruta}" alt="">{m}</div>'
            f'<figcaption>Figura {figura.n}. {pie}</figcaption></figure>')


figura.n = 0


def leyenda(items):
    filas = "".join(f"<tr><td class='num'><span class='marca chica'>{i}</span></td><td><b>{html.escape(a)}</b></td><td>{b}</td></tr>"
                    for i, (a, b) in enumerate(items, 1))
    return f"<table class='leyenda'>{filas}</table>"


def lado(fig, contenido, ancho_fig=34):
    return f"<div class='lado'><div style='flex:0 0 {ancho_fig}%'>{fig}</div><div class='der'>{contenido}</div></div>"


def pasos(items):
    return "<ol class='pasos'>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>"


def nota(texto, tipo="nota"):
    t = {"nota": "Nota", "imp": "Importante", "tip": "Consejo"}[tipo]
    return f"<div class='aviso {tipo}'><b>{t}.</b> {texto}</div>"


def boton(t):
    return f"<span class='btn'>{html.escape(t)}</span>"


def tabla(cab, filas, anchos=None, clase="tabla"):
    col = "".join(f"<col style='width:{a}'>" for a in anchos) if anchos else ""
    th = "".join(f"<th>{c}</th>" for c in cab)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    if len(filas) <= 5:  # las tablas cortas no se parten entre páginas
        clase += " junta"
    return f"<table class='{clase}'><colgroup>{col}</colgroup><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"


def ruta(t):
    return f"<code>{html.escape(t)}</code>"


def opciones(clave, contiene, por_defecto=None):
    """Opciones reales de un desplegable leídas de la aplicación (datos_ui.json). 'contiene' debe ser una opción exacta
    o el comienzo de una."""
    for c in UI.get(clave, []):
        if any(it == contiene or it.startswith(contiene) for it in c["items"]):
            act = por_defecto or c["actual"]
            return ", ".join(f"<b>{html.escape(i)}</b>" if i == act else html.escape(i) for i in c["items"])
    return None


secciones = []  # (id, titulo, nivel)


def h(nivel, id_, titulo, salto=False):
    secciones.append((id_, titulo, nivel))
    clase = " class='salto'" if salto else ""
    return f"<h{nivel} id='{id_}'{clase}>{html.escape(titulo)}</h{nivel}>"


def mb(b):
    return f"{b / 1048576:,.1f} MB".replace(",", " ").replace(".", ",")


def miles(n):
    return f"{n:,}".replace(",", " ")


R = RES["resumen"]
EXP = dict(RES["exportados"])

# ====================================================================================================
cuerpo = []
A = cuerpo.append

# ---------- 1. Introducción ----------
A(h(1, "intro", "1. Introducción", salto=True))
A(h(2, "intro-proposito", "1.1 Propósito de la aplicación"))
A("<p><b>SafePilot Log Visualizer</b> es una aplicación de escritorio para Windows que convierte los archivos de registro "
  "(<i>logs</i>) que graba la unidad portátil del práctico (<b>PPU SafePilot</b>) en tablas CSV legibles en Excel y Power BI, y que "
  "permite revisar el tránsito sobre un mapa del Canal de Panamá: trayectoria del buque propio y del tráfico AIS, buques dibujados "
  "a escala con su eslora y manga reales, reproducción del tránsito en el tiempo y exportación de la reproducción a vídeo MP4.</p>")
A("<p>Un log de la PPU mezcla en texto plano, línea por línea, las sentencias NMEA del receptor GNSS, los mensajes AIS del tráfico "
  "cercano, los datos del buque y los mensajes de correcciones y de registro. La aplicación interpreta cada línea, la traduce a una "
  "bitácora legible y separa la información en cuatro tablas relacionadas por <b>MMSI</b> y <b>Transit_ID</b>.</p>")
A(nota("Los archivos se procesan únicamente en el equipo del usuario. Ni los logs ni los datos que contienen se envían a ningún "
       "servidor. El mapa del Canal viene incluido en la aplicación y funciona sin conexión a Internet."))

A(h(2, "intro-doc", "1.2 Contenido de este documento"))
A("<p>El documento tiene dos partes. La <b>Parte A</b> explica el uso de la aplicación, pantalla por pantalla. La <b>Parte B</b> es la "
  "documentación técnica: arquitectura, algoritmos, compilación y distribución, y el registro del desarrollo realizado entre el "
  "24 de septiembre y el 23 de octubre de 2026, con el estado en que quedó la versión entregada y lo que queda pendiente.</p>")
A("<p>Todas las figuras de la Parte A son <b>capturas reales de la versión 6.5</b> (identificador de compilación "
  f"{ruta('a7c4940d186c')}), tomadas el 3 de diciembre de 2026 con el log de ejemplo {ruta('2026-10-16 05-34 (ARCOLA) 2h32m.log')} "
  "que viene en la carpeta de entrega: el tránsito del buque de carga <b>ARCOLA</b> (199 m × 32 m) por las Esclusas de Miraflores, "
  f"con {miles(R['buques'])} embarcaciones vistas por AIS durante el tránsito.</p>")
A(nota("Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2). Los datos técnicos se verificaron contra el ejecutable 6.5, "
       "las carpetas de entrega y los informes de cada versión; la sección B11 señala lo que no se pudo verificar."))

A(h(2, "intro-flujo", "1.3 Flujo de trabajo"))
A("""<div class='flujo'>
<div class='paso'><div class='actor ini'>Entrada</div>Log de la PPU<br><small>.log · .txt · .nmea</small></div>
<div class='flecha'>➜</div>
<div class='paso'><div class='actor opps'>Procesar</div>Lectura, decodificación NMEA, AIS y MQTT, índice en caché</div>
<div class='flecha'>➜</div>
<div class='paso'><div class='actor opps'>Revisar</div>Mapa, buques a escala, reproducción y tablas</div>
<div class='flecha'>➜</div>
<div class='paso'><div class='actor ver'>Resultados</div>4 archivos CSV<br>Vídeo MP4</div>
</div>""")
A("<p>El procesamiento no modifica el log original. Los ajustes de dibujo (suavizado de la trayectoria, orientación del casco, "
  "estela) solo cambian lo que se ve en el mapa y en el vídeo: los CSV conservan siempre los valores registrados.</p>")

A(h(2, "intro-entrada", "1.4 Datos de entrada"))
A("<p>La aplicación acepta archivos <b>.log</b>, <b>.txt</b> y <b>.nmea</b>, uno o varios a la vez, o una carpeta completa. Los "
  "logs reales de la PPU se nombran como " + ruta("AAAA-MM-DD HH-MM (BUQUE) XhYYm.log") + "; cuando el buque lleva dos unidades, se "
  "graban dos archivos, uno de proa (<i>BOW</i>) y otro de puente (<i>BRIDGE</i>). El archivo empieza con una cabecera de texto "
  "(" + ruta("* File: SafePilot logfile") + ", versión del formato, aplicación que lo grabó) y sigue con una línea por mensaje, "
  "todas con la hora en milisegundos:</p>")
A(tabla(["Tipo de línea", "Contenido", "Uso en SafePilot"], [
    [ruta("#NetMsg"), "Sentencias recibidas por la red: NMEA del GNSS (" + ruta("$GPGGA") + ", " + ruta("$GPVTG") + ", "
     + ruta("$GNGSA") + ", " + ruta("$GNGST") + ", " + ruta("$HEHDT") + ", " + ruta("$HEROT") + ", " + ruta("#HEADING2A")
     + ") y AIS (" + ruta("!AIVDM") + " / " + ruta("!AIVDO") + ").", "Posición, velocidad, rumbo, calidad GNSS y tráfico AIS."],
    [ruta("#OwnVes"), "Datos del buque propio: MMSI, IMO, nombre, indicativo, eslora, manga, calado y distancias de montaje "
     "de la antena.", "Identidad y casco a escala del buque propio."],
    [ruta("#MQTTMsg"), "Mensajes MQTT del formato 2.3 (SafePilot 26.3): tópicos " + ruta("VTSPPU") + ", " + ruta("ESG")
     + " y AIS.", "Segunda fuente de posición y tráfico."],
    [ruta("#NTRIPMsgMP") + ", " + ruta("#//Event"), "Correcciones diferenciales y eventos de la grabación.", "Bitácora."],
    ["Sentencias propietarias " + ruta("$PTMSx"), "Formato no documentado.", "Se registran en crudo en la bitácora; no se interpretan."],
], ["22%", "50%", "28%"]))
A(nota("Los mensajes de un mismo instante no llegan juntos (por ejemplo, " + ruta("$HEHDT") + " llega antes que " + ruta("$GPGGA")
       + "). Por eso cada sentencia se asocia a la posición " + ruta("$GPGGA") + " más próxima dentro de una <b>ventana de "
       "asociación</b> de 1,5 s por omisión (configurable, apartado A2)."))

A(h(2, "intro-salida", "1.5 Resultados: archivos CSV"))
A("<p>Se generan cuatro archivos CSV en UTF-8 con BOM (Excel abre las tildes correctamente). Las cifras son las del ejemplo "
  "ARCOLA, exportado con la versión 6.5 para este documento:</p>")
A(tabla(["Archivo", "Contenido", "Columnas", "Filas (ejemplo)", "Tamaño (ejemplo)"], [
    [ruta("<buque>_NavigationData.csv"), "Buque propio: una fila por posición GNSS (1 por segundo) con su calidad (HDOP, PDOP, "
     "RMS, satélites, tipo de solución).", "54", miles(R["nav"]), mb(EXP["ARCOLA_NavigationData.csv"])],
    [ruta("<buque>_AISTraffic.csv"), "Resto del tráfico, decodificado del AIS.", "23", miles(R["ais"]), mb(EXP["ARCOLA_AISTraffic.csv"])],
    [ruta("<buque>_EventLog.csv"), "Bitácora traducida: cada línea del log con su categoría y una descripción en español.", "15",
     miles(R["eventos"]), mb(EXP["ARCOLA_EventLog.csv"])],
    [ruta("<buque>_VesselMetadata.csv"), "Un registro por embarcación: identidad, dimensiones, posiciones, primera y última "
     "vez vista, color en el mapa y datos del archivo.", "42", miles(R["buques"]), mb(EXP["ARCOLA_VesselMetadata.csv"])],
], ["27%", "41%", "9%", "11%", "12%"]))
A("<p>Las tablas se relacionan por <b>MMSI</b> y <b>Transit_ID</b>. La navegación del buque propio y el tráfico AIS van en "
  "archivos separados a propósito: el AIS no trae calidad GNSS (HDOP, PDOP, RMS) y mezclarlos falsearía cualquier promedio. "
  "La lista completa de columnas está en el apartado B12.</p>")

A(h(2, "intro-requisitos", "1.6 Requisitos e instalación"))
A(tabla(["Requisito", "Detalle"], [
    ["Sistema", "Windows 10 u 11 de 64 bits. Probada en Windows 10 Pro 19045."],
    ["Instalación", "No requiere instalación, permisos de administrador, Python ni FFmpeg: todo viaja dentro de la carpeta."],
    ["Memoria", "Según el tamaño del log; en las pruebas documentadas, de unos 115 MB a 865 MB."],
    ["Disco", "La carpeta portable ocupa unos 250 MB (unos 1,5 GB si incluye el mosaico satelital). Los índices de los logs "
     "procesados se guardan en " + ruta("%LOCALAPPDATA%\\SafePilotLogCSV") + "."],
    ["Pantalla", "1366 × 768 o mayor. La interfaz se adapta al tamaño de la ventana."],
    ["Internet", "No es necesario."],
], ["20%", "80%"]))
A(pasos([
    "Copie la carpeta " + ruta("SafePilot_Portable") + " completa al equipo (por ejemplo, al escritorio o a " + ruta("D:\\") + ").",
    "Abra la carpeta y ejecute " + ruta("SafePilot_Log_Visualizer.exe") + ".",
    "La primera vez, Windows puede mostrar el aviso de SmartScreen porque el ejecutable no está firmado. Pulse "
    "<b>Más información</b> y luego <b>Ejecutar de todas formas</b>.",
]))
A(nota("No separe el ejecutable de la carpeta " + ruta("_internal") + ": contiene Qt, FFmpeg, el mapa del Canal y los recursos de la "
       "aplicación. Para compartir la aplicación, comprima y envíe la carpeta " + ruta("SafePilot_Portable") + " completa.", "imp"))
A("<p>Para desinstalar, basta con borrar la carpeta. Si además se quiere liberar el espacio de los índices, se pueden borrar "
  + ruta("%LOCALAPPDATA%\\SafePilotLogCSV") + " y " + ruta("%LOCALAPPDATA%\\SafePilotLogVisualizer") + ".</p>")

# ====================================================================================================
# PARTE A — USO
A("<div class='portadilla salto'><div class='etq ini'>PARTE A</div><h1 id='parte-a'>Uso de la aplicación</h1>"
  "<p>Ventana principal · Carga y procesamiento · Mapa de navegación · Reproducción · Tablas · Filtros y exportación · Vídeo</p></div>")
secciones.append(("parte-a", "PARTE A — Uso de la aplicación", 0))

# ---------- A1 ----------
A(h(1, "a1", "A1. Ventana principal", salto=True))
A("<p>Al abrir la aplicación se muestra la ventana principal con el mapa del Canal y sin datos. Todas las funciones están en "
  "esta ventana; las opciones menos frecuentes se abren en ventanas auxiliares.</p>")
p = "p01_vacia"
A(figura(p, "Ventana principal al abrir la aplicación, antes de cargar un log.", [
    (140, 34), (25, 98), (46, 173), (249, 187), (597, 483), W(p, "btn_mas", dy=-0.9), (1244, 172),
    W(p, "barra_replay"), (90, 834), (36, 870), W(p, "btn_ayuda")]))
A(leyenda([
    ("Cabecera", "Logo del Canal de Panamá y nombre de la aplicación."),
    ("Banda de trabajo", "Archivo de log, rango de fecha y hora, embarcación seguida, fuente del buque, búsqueda, "
     + boton("Filtros") + " y " + boton("Procesar") + " (apartados A2 y A6)."),
    ("Embarcaciones", "Lista de las embarcaciones del log, con su color en el mapa (apartado A3.1)."),
    ("Barra del mapa", "Fondo del mapa, capas y rótulos, ajustes, seguimiento y encuadre (apartado A3.2)."),
    ("Mapa", "Mapa del Canal con las trayectorias y los buques a escala."),
    ("Norte y zoom", "▲N orienta el mapa al norte; + y − acercan y alejan."),
    ("Panel derecho", "Pestañas <b>Buque</b> (ficha de la embarcación seleccionada) y <b>Bitácora</b> (mensajes del punto "
     "seleccionado) (apartado A3.4)."),
    ("Reproducción", "Controles para reproducir el tránsito en el tiempo y generar el vídeo (apartados A3.5 y A7)."),
    ("Pestañas", "<b>Mapa de Navegación</b>, <b>Navegación</b>, <b>Bitácora traducida</b>, <b>Tráfico AIS</b>, "
     "<b>Embarcaciones</b> y <b>Resumen</b> (apartados A4 y A5)."),
    ("Barra de estado", "Contadores «visibles de total» de buques, navegación, AIS y bitácora, y mensajes de la aplicación."),
    ("Ayuda y Configuración", "Ayuda (F1) y configuración de memoria (apartado A8)."),
]))

# ---------- A2 ----------
A(h(1, "a2", "A2. Cargar y procesar archivos de log", salto=True))
A(pasos([
    "Pulse " + boton("Abrir archivos de log…") + " en la banda de trabajo. Se abre la ventana <b>Archivos, filtros y "
    "exportación</b>.",
    "Agregue los archivos con " + boton("Agregar archivos…") + " o " + boton("Agregar carpeta…") + ", o arrástrelos desde el "
    "Explorador de Windows a la lista. Los archivos repetidos se omiten y los de otro tipo se ignoran.",
    "Revise las opciones de procesamiento (normalmente no hace falta cambiarlas).",
    "Pulse " + boton("Procesar") + " (o la tecla <b>F5</b>). Puede cerrar la ventana auxiliar con " + boton("Cerrar") + ".",
]))
p = "p02_archivos"
A(figura(p, "Ventana «Archivos, filtros y exportación» con un log agregado.", [
    (22, 31), W(p, "btn_archivos"), W(p, "btn_carpeta"), W(p, "btn_quitar"), W(p, "btn_limpiar"),
    W(p, "Hora local", "texto"), W(p, "Ventana de asoc", "texto"), W(p, "Incluir AIS", "texto"),
    W(p, "Carpeta de salida", "texto"), W(p, "Un solo juego", "texto"), W(p, "Exportar los CSV", "texto"), (22, 477),
    W(p, "Cerrar", "texto")]))
A(leyenda([
    ("1. Archivos de log", "Lista de archivos que se procesarán. Admite arrastrar y soltar archivos o carpetas."),
    ("Agregar archivos…", "Elige uno o varios archivos .log, .txt o .nmea."),
    ("Agregar carpeta…", "Agrega todos los archivos compatibles de una carpeta."),
    ("Quitar selección", "Quita de la lista los archivos seleccionados."),
    ("Limpiar lista", "Vacía la lista."),
    ("Hora local (UTC)", "Diferencia horaria para mostrar la hora local: " + (opciones("archivos_filtros", "-8") or "") +
     ". Por omisión <b>−5</b> (Panamá)."),
    ("Ventana de asociación (s)", "Tiempo máximo para asociar cada sentencia a la posición más próxima: "
     + (opciones("archivos_filtros", "0.5") or "") + " s."),
    ("Contenido de la bitácora", "<i>Incluir AIS de otros buques en la bitácora</i> (activo), <i>Incluir satélites a la vista "
     "(GSV)</i> (inactivo) e <i>Incluir sentencias propietarias</i> (activo)."),
    ("Carpeta de salida", "Dónde se guardan los CSV. Por omisión " + ruta("Documentos\\SafePilot_CSV") + "; "
     + boton("Elegir…") + " permite cambiarla."),
    ("Un solo juego de CSV", "Con varios logs, genera un solo juego de cuatro CSV para todos los tránsitos."),
    ("Exportación", boton("Exportar los CSV completos") + ", " + boton("Exportar sólo lo filtrado") + " y "
     + boton("Abrir carpeta de salida") + " (apartado A6.3)."),
    ("3. Búsqueda y filtros", "Filtros por fecha, coordenadas, categoría y texto (apartado A6.2)."),
    ("Cerrar", "Cierra la ventana. Los archivos y opciones se conservan."),
]))
A("<p>Durante el procesamiento, debajo de la banda de trabajo se muestra una barra de progreso con el archivo en curso y el "
  "porcentaje. El botón " + boton("Cancelar") + " detiene el proceso en cualquier momento.</p>")
A(figura("p03s_procesando", "Banda de trabajo durante la lectura de un log (mitad izquierda arriba, mitad derecha abajo).", [
    (14, 103), W("p03s_procesando", "lbl_progreso"), W("p03s_procesando", "btn_cancelar")]))
A(leyenda([("Progreso", "Porcentaje del archivo en curso."),
           ("Estado", "Etapa (lectura del archivo, preparación de los buques) y nombre del archivo."),
           ("Cancelar", "Detiene el procesamiento sin cerrar la aplicación.")]))
A("<p>Al terminar, la barra de estado muestra <i>Listo: N archivo(s) procesado(s).</i>, el mapa se centra en el tránsito y "
  "quedan marcadas las tres embarcaciones con más posiciones (normalmente el buque propio y los remolcadores que lo asisten).</p>")
A(nota("La primera vez que se procesa un log, la aplicación crea un índice en " + ruta("%LOCALAPPDATA%\\SafePilotLogCSV") + "; "
       "las siguientes aperturas del mismo archivo lo usan y son mucho más rápidas. En las pruebas de este documento, la primera "
       "lectura de un log de 24 MB tardó unos 19 s y la de uno de 33 MB unos 43 s.", "tip"))

# ---------- A3 ----------
A(h(1, "a3", "A3. Mapa de Navegación", salto=True))
A("<p>La pestaña <b>Mapa de Navegación</b> muestra las trayectorias sobre el mapa del Canal. El buque propio (registrado por la "
  "PPU) se dibuja con línea continua y el tráfico AIS con línea discontinua. Cada embarcación conserva su color en el mapa, en la "
  "lista y en el vídeo.</p>")
p = "p04_mapa_cargado"
A(figura(p, "Mapa de Navegación con el tránsito de ARCOLA cargado.", [
    W(p, "combo_seguido"), W(p, "combo_fuente_seguida"), (33, 253), (548, 186), (783, 430), (733, 525), (1244, 362),
    (36, 870)]))
A(leyenda([
    ("Embarcación", "Embarcación seguida por la reproducción, la cámara y el vídeo."),
    ("Fuente del buque", "Fuente que representa a esa embarcación (por ejemplo, <i>PPU · NMEA</i> o AIS). Una sola fuente "
     "representa a cada buque en el mapa."),
    ("Embarcaciones marcadas", "Al procesar quedan marcadas las tres con más posiciones."),
    ("Buque propio", "Posición en el instante actual de la reproducción, con su nombre."),
    ("Trayectoria PPU", "Recorrido del buque propio (línea continua)."),
    ("Trayectoria AIS", "Recorrido de otra embarcación vista por AIS (línea discontinua), aquí un remolcador."),
    ("Ficha del buque", "Datos de la embarcación seguida o seleccionada."),
    ("Contadores", "Buques, filas de navegación, mensajes AIS y bitácora visibles frente al total."),
]))
A("<p><b>Ratón y teclado en el mapa.</b> La rueda acerca y aleja; arrastrar mueve el mapa; doble clic acerca; un clic sobre una "
  "trayectoria o un casco selecciona ese punto (apartado A3.4). La tecla <b>Inicio</b> ajusta la vista a todo el recorrido y la "
  "<b>barra espaciadora</b> reproduce o pausa.</p>")

A(h(2, "a3-1", "A3.1 Lista de embarcaciones"))
p = "p05_panel_buques"
A(lado(figura(p, "Panel Embarcaciones.", [
    W(p, "PanelBuques.titulo"), W(p, "PanelBuques.busqueda"), (21, 99), W(p, "btn_todas"), W(p, "btn_ninguna"),
    W(p, "btn_ocho"), W(p, "PanelBuques.pie")], disp=CSS_PX * 0.30), leyenda([
    ("EMBARCACIONES (n)", "Total de embarcaciones encontradas en los logs."),
    ("Filtrar embarcaciones…", "Busca por nombre o MMSI."),
    ("Casilla y color", "Muestra u oculta la embarcación. El punto indica su color; las cuatro primeras se distinguen con punto "
     "relleno, las cuatro siguientes con anillo y, desde la novena, en gris."),
    ("Todas", "Marca todas las embarcaciones (vea la nota)."),
    ("Ninguna", "Desmarca todas."),
    ("Top 3", "Marca las tres embarcaciones con más posiciones."),
    ("Pie", "Cuántas embarcaciones están marcadas."),
])))
A("<p>Las embarcaciones marcadas determinan lo que se ve en el mapa, lo que muestran las tablas (apartado A4) y los contadores de la "
  "barra de estado. Por ejemplo, con las tres embarcaciones del Top 3 marcadas, la tabla de tráfico AIS muestra "
  "<i>4 677 de 52 424</i> mensajes.</p>")
A(nota("Con muchas embarcaciones, <b>Todas</b> tarda en prepararse. En la prueba con el log de ejemplo (458 embarcaciones), la "
       "barra de estado mostró <i>Preparando selección de embarcaciones…</i> durante unos 5 minutos antes de <i>Selección "
       "actualizada</i>. Para un análisis normal conviene marcar solo las embarcaciones de interés.", "imp"))

A(h(2, "a3-2", "A3.2 Barra del mapa: fondo, capas y ajustes"))
p = "p07p_barra_mapa"
A(figura(p, "Barra flotante del mapa.", [
    W(p, "btn_fondo_mapa", arriba=True), W(p, "btn_fondo_sat", arriba=True), W(p, "btn_opciones_mapa", arriba=True),
    W(p, "Ajustes", "texto", arriba=True), W(p, "btn_seguir_reproducir", arriba=True), W(p, "chk_seguir", arriba=True),
    W(p, "btn_centrar_buque", arriba=True), W(p, "PanelEscala.btn_centrar", arriba=True)]))
A(leyenda([
    ("Mapa", "Mapa del Canal incluido en la aplicación, sin conexión."),
    ("Satélite", "Fondo satelital. En la versión 6.5 está deshabilitado (vea la nota)."),
    ("Capas y rótulos", "Elementos que se dibujan sobre el mapa (Figura siguiente)."),
    ("Ajustes", "Suavizado de la trayectoria, orientación del casco y estela."),
    ("Seguir", "Reproduce el tránsito siguiendo a la embarcación elegida en la banda de trabajo."),
    ("Seguir cámara", "La cámara acompaña a la embarcación durante la reproducción."),
    ("Centrar", "Centra el mapa en la embarcación seleccionada."),
    ("Ver canal", "Encuadra todo el Canal."),
]))
A(nota("En la versión 6.5 el botón <b>Satélite</b> aparece deshabilitado, con el aviso <i>«El paquete incluido es cartográfico. "
       "No se suministró un mapa satelital offline.»</i>, también en la entrega que incluye el mosaico satelital "
       "(" + ruta("D:\\SafePilot_Satelite") + "). Ver apartados B6 y B11.", "imp"))
fig_capas = figura("p10_capas", "Menú «Capas y rótulos» con sus valores por omisión.", disp=CSS_PX * 0.30)
A(lado(fig_capas, tabla(["Opción", "Qué dibuja"], [
    ["PPU", "Trayectorias registradas por la PPU (línea continua)."],
    ["AIS", "Trayectorias del tráfico AIS (línea discontinua)."],
    ["Atenuar", "Aclara el mapa de fondo para resaltar las trayectorias."],
    ["Nombres sobre el mapa", "Rótulo con el nombre de cada embarcación."],
    ["Velocidad", "Agrega al rótulo la velocidad sobre el fondo, en nudos."],
    ["Heading", "Agrega al rótulo el rumbo de la proa, en grados."],
    ["Punto de la PPU", "Punto rojo donde está la antena de la PPU dentro del casco."],
    ["Casco a escala", "Dibuja cada buque con su eslora y manga reales."],
    ["Corregir montaje del compás", "Aplica al rumbo la corrección de montaje declarada en el log (apartado B5)."],
    ["Leyenda con cada fuente", "Leyenda que distingue las fuentes de cada embarcación."],
    ["Vector de desplazamiento (COG)", "Flecha con la dirección real de desplazamiento."],
], ["38%", "62%"])))
A("<p>El botón " + boton("Ajustes") + " abre la ventana <b>Representación del mapa</b>:</p>")
op_tray = opciones("ajustes", "Normal") or "Desactivado, Suave (5 s), <b>Normal (7 s)</b>, Fuerte (15 s)"
op_orient = opciones("ajustes", "Rumbo registrado") or "Rumbo registrado, <b>Rumbo suavizado</b>, Según la trayectoria"
op_estela = opciones("ajustes", "Sin estela") or "Sin estela, 1 min, <b>5 min</b>, 10 min, 30 min, Completa"
A(lado(figura("p11_ajustes", "Ventana «Representación del mapa».", disp=CSS_PX * 0.36), tabla(["Ajuste", "Opciones (en negrita, la de omisión)"], [
    ["Trayectoria", op_tray + ". Suaviza el dibujo de la línea en una ventana de tiempo."],
    ["Orientación del casco", op_orient + "."],
    ["Estela", op_estela + ". Largo del rastro que deja cada buque durante la reproducción."],
], ["30%", "70%"]), ancho_fig=36))
A(nota("Ninguno de estos ajustes cambia los datos ni los CSV: solo cambian el dibujo del mapa y del vídeo. El texto de la ventana "
       "lo recuerda: <i>Heading orienta el casco. COG indica el desplazamiento. Pueden diferir por deriva o marcha atrás.</i>"))

A(h(2, "a3-3", "A3.3 Buque a escala, velocidad y heading"))
A("<p>Cada buque se dibuja como un polígono con su <b>eslora y manga reales</b>, orientado por su rumbo y colocado alrededor de la "
  "posición de la antena, usando las distancias a proa, popa, babor y estribor que trae el archivo. Al acercar o alejar el mapa "
  "el casco cambia de tamaño en pantalla, pero sus dimensiones sobre el terreno son siempre las mismas. La Figura muestra a "
  "ARCOLA dentro de una cámara de las Esclusas de Miraflores, con <b>Nombres</b>, <b>Velocidad</b> y <b>Heading</b> "
  "activados y <b>Seguir cámara</b> marcado.</p>")
A(figura("p13_velocidad_heading", "ARCOLA a escala dentro de una cámara de las Esclusas de Miraflores (16-10-2026, 07:00:29).", [
    (452, 279), (480, 344, "c"), (566, 299, "c"), (566, 374, "c")]))
A(leyenda([
    ("Casco a escala", "Polígono de 199 m × 32 m orientado por el heading corregido."),
    ("Punto de la PPU", "Posición de la antena registrada por la PPU."),
    ("Rótulo", "Nombre, velocidad (0,7 kn) y heading (316°)."),
    ("Vector COG", "Dirección real de desplazamiento sobre el fondo."),
]))
A(nota("Si una embarcación no declara sus dimensiones o su rumbo, se dibuja como un punto en lugar de un casco."))

A(h(2, "a3-4", "A3.4 Selección de un punto: ficha y bitácora"))
A("<p>Un clic sobre una trayectoria o un casco selecciona ese instante. El punto elegido queda resaltado en el mapa y, en color "
  "ámbar, en las tablas de las demás pestañas (apartado A4). El panel derecho muestra dos pestañas:</p>")
p1, p2 = "p15_ficha_sel", "p16_bitacora_punto"
A(lado(figura(p1, "Pestaña Buque: ficha de la embarcación seleccionada.",
              [(14, 71), (16, 208), (16, 252), W(p1, "btn_detalles")], disp=CSS_PX * 0.30), leyenda([
    ("Esquema del casco", "Proa, popa y posición de la PPU en el casco."),
    ("Identidad", "Nombre y fuente que la representa (aquí <i>PPU · NMEA</i>)."),
    ("Datos", "MMSI, tipo, IMO, eslora × manga, calado, velocidad, proa en el mapa, dirección de marcha y fuente de la proa "
     "(por ejemplo, <i>HEADING</i>)."),
    ("Ver detalles completos", "Abre los datos originales y el diagnóstico de orientación (Figura siguiente)."),
])))
A(lado(figura(p2, "Pestaña Bitácora: datos del punto seleccionado.", [(14, 56), (14, 98), (14, 455)], disp=CSS_PX * 0.30),
       leyenda([
           ("Bitácora del punto", "Embarcación, fuente y tipo de posición."),
           ("Datos del instante", "Hora local y UTC, latitud, longitud, velocidad, rumbo sobre el fondo, rumbo verdadero, "
            "velocidad de giro, distancias, calidad del fijo (por ejemplo, <i>RTK fijo</i>), satélites, HDOP, PDOP y error RMS."),
           ("Bitácora de ese instante", "Mensajes del log de esa embarcación en ese momento, traducidos."),
       ])))
A("<p>" + boton("Ver detalles completos ›") + " abre la ventana <b>Datos originales y diagnóstico de orientación</b>, con la "
  "identidad del buque, las dimensiones del casco, las distancias de la antena a cada extremo y su origen, los valores del "
  "instante y el diagnóstico del rumbo: heading registrado, corrección de montaje aplicada y heading resultante. Sirve para "
  "comprobar por qué un casco aparece orientado o colocado de cierta forma.</p>")
A(figura("p17_detalles", "Datos originales y diagnóstico de orientación de ARCOLA. El compás de la PPU está montado a 90°: "
         "el heading registrado (45,65°) se corrige −90° y resulta 315,65°.", ancho=62))

A(h(2, "a3-5", "A3.5 Reproducción del tránsito"))
p = "p08p_reproduccion"
A(figura(p, "Barra de reproducción.", [W(p, k, arriba=True) for k in (
    "btn_inicio", "btn_play", "btn_stop", "btn_fin", "combo_velocidad", "reloj", "BarraReproduccion.barra", "btn_ampliar",
    "btn_video")]))
op_vel = opciones("barra_reproduccion", "30") or "1×, 2×, 5×, 10×, 20×, <b>30×</b>, 50×, 100×, 200×, 500×"
A(leyenda([
    ("Ir al inicio", "Vuelve al primer instante del rango."),
    ("Reproducir / pausar", "También con la barra espaciadora."),
    ("Detener", "Detiene y vuelve al inicio."),
    ("Ir al final", "Salta al último instante."),
    ("Velocidad", op_vel + "."),
    ("Reloj", "Fecha y hora del instante mostrado."),
    ("Barra temporal", "Arrastre para ir a cualquier instante."),
    ("Ampliar mapa ⛶", "Oculta los paneles para ver solo el mapa; vuelva a pulsar para restaurarlos."),
    ("Generar vídeo", "Exporta la reproducción a MP4 (apartado A7)."),
]))
A(pasos([
    "Elija la embarcación en <b>Embarcación</b> (banda de trabajo) y, si tiene más de una, su <b>Fuente del buque</b>.",
    "Pulse " + boton("▶ Seguir") + ": la reproducción empieza y la cámara acompaña a la embarcación.",
    "Ajuste la <b>Velocidad</b>. Desmarque <b>Seguir cámara</b> para mover el mapa libremente durante la reproducción.",
    "Toque un casco para pausar en ese instante y ver su ficha.",
]))
A(nota("Entre dos posiciones registradas, la reproducción interpola la posición y el giro para que el movimiento sea continuo. "
       "No inventa posiciones antes ni después de los datos, no rellena huecos de más de 2 minutos y no mezcla fuentes."))

# ---------- A4 ----------
A(h(1, "a4", "A4. Tablas de datos", salto=True))
A("<p>Las pestañas <b>Navegación</b>, <b>Bitácora traducida</b>, <b>Tráfico AIS</b> y <b>Embarcaciones</b> muestran el contenido de "
  "los cuatro CSV, con todas sus columnas. Funcionan igual:</p>")
p = "p19_tab_navegacion"
A(figura(p, "Pestaña Navegación con el punto seleccionado en el mapa resaltado.", [
    W(p, "TablaDatos.filtro"), W(p, "lbl_conteo"), W(p, "btn_anterior"), W(p, "lbl_seleccion"), (62, 533), (96, 252),
    W(p, "btn_copiar"), W(p, "btn_ancho")]))
A(leyenda([
    ("Filtrar dentro de esta tabla…", "Busca un texto en las filas de la página actual."),
    ("Conteo", "Filas de la página y total de la tabla."),
    ("Paginación", "Las tablas se muestran en páginas de 5 000 filas: ‹ página anterior, número de página, › siguiente."),
    ("Aviso de selección", "Datos del punto seleccionado en el mapa: MMSI, instante, fila, fuente y archivo."),
    ("Fila resaltada", "Fila que corresponde al punto seleccionado. La tabla salta a su página."),
    ("Encabezados", "Un clic ordena por esa columna."),
    ("Copiar selección", "Copia las celdas seleccionadas para pegarlas en Excel (también Ctrl+C)."),
    ("Ajustar columnas", "Ajusta el ancho de las columnas al contenido."),
]))
A(tabla(["Pestaña", "Contenido", "CSV equivalente"], [
    ["Navegación", "Posiciones del buque propio con su calidad GNSS (una por segundo).", ruta("NavigationData")],
    ["Bitácora traducida", "Cada línea del log con su categoría, sentencia y descripción en español.", ruta("EventLog")],
    ["Tráfico AIS", "Posiciones, velocidad, rumbo y estado de navegación de las demás embarcaciones.", ruta("AISTraffic")],
    ["Embarcaciones", "Una fila por embarcación con identidad, dimensiones y número de posiciones.", ruta("VesselMetadata")],
], ["22%", "56%", "22%"]))
A(nota("Las tablas muestran solo las embarcaciones marcadas en el panel Embarcaciones y el rango de fecha y hora de la banda de "
       "trabajo. Si una fila esperada no aparece, revise esas dos selecciones."))
A(figura("p20_tab_bitacora", "Pestaña Bitácora traducida: cada sentencia con su categoría y su descripción. El evento más próximo "
         "al punto seleccionado queda resaltado."))
cats = [c for c in (opciones("archivos_filtros", "(todas)") or "").split(", ") if c and "todas" not in c]
A("<p>Cada mensaje de la bitácora tiene una categoría. En el log de ejemplo aparecen: " + ", ".join(cats) + ". La categoría "
  "<i>Satélites</i> aparece cuando se incluyen las sentencias GSV.</p>")
A(figura("p22_tab_embarcaciones", "Pestaña Embarcaciones con las tres embarcaciones marcadas: el buque propio y dos remolcadores "
         "de puerto vistos por AIS."))

# ---------- A5 ----------
A(h(1, "a5", "A5. Resumen", salto=True))
A("<p>La pestaña <b>Resumen</b> muestra los totales del procesamiento y una ficha por cada archivo de log.</p>")
A(figura("p23_tab_resumen", "Pestaña Resumen del log de ejemplo.", [(43, 190), (410, 190), (775, 190), (1140, 190), (41, 311),
                                                                    (41, 598)]))
A(leyenda([
    ("Buques", "Embarcaciones encontradas (con nombre y buques propios)."),
    ("Registros de navegación", "Filas del buque propio con calidad GNSS completa."),
    ("Mensajes AIS", "Posiciones del resto del tráfico."),
    ("Registros de bitácora", "Mensajes traducidos."),
    ("Ficha del archivo", "Tránsito, buque propio, IMO / MMSI / indicativo, dimensiones, inicio y fin (local y UTC), duración, "
     "filas, posiciones AIS, embarcaciones vistas, recorrido, líneas del log y aplicación que lo grabó."),
    ("Mensajes encontrados", "Cantidad de cada tipo de sentencia en el log. Más abajo, el control de calidad: sentencias "
     "truncadas, sentencias con suma de verificación inválida y mensajes AIS multiparte incompletos."),
]))

# ---------- A6 ----------
A(h(1, "a6", "A6. Búsqueda, filtros y exportación", salto=True))
A(h(2, "a6-1", "A6.1 Búsqueda rápida y rango de fecha"))
A("<p>En la banda de trabajo, el cuadro <b>Búsqueda</b> filtra los registros que contienen un texto: escriba el texto y pulse "
  "<b>Enter</b>. Los campos <b>Rango de fecha y hora · local</b> (desde y hasta) limitan el mapa y las tablas a ese intervalo.</p>")
p = "p06s_banda"
A(figura(p, "Banda de trabajo con el log de ejemplo procesado (mitad izquierda arriba, mitad derecha abajo).", [
    W(p, "btn_panel_datos"), W(p, "VentanaPrincipal.desde"), W(p, "combo_seguido"),
    W(p, "campo_texto"), W(p, "Filtros", "texto"), W(p, "btn_procesar")]))
A(leyenda([("Archivo de log", "Archivo cargado (o «N archivos de log»). Abre la ventana de archivos."),
           ("Rango de fecha y hora", "Desde y hasta, en hora local."),
           ("Embarcación y fuente", "Embarcación seguida y fuente que la representa."),
           ("Búsqueda", "Texto a buscar; se aplica con Enter."),
           ("Filtros", "Abre la ventana de archivos, filtros y exportación."),
           ("Procesar", "Procesa los archivos de la lista (F5).")]))
A(h(2, "a6-2", "A6.2 Filtros avanzados"))
A("<p>La sección <b>3. Búsqueda y filtros</b> de la ventana <b>Archivos, filtros y exportación</b> (" + boton("Filtros") + ") "
  "combina varios criterios:</p>")
A(tabla(["Filtro", "Uso"], [
    ["Desde / Hasta y <i>Filtrar por fecha</i>", "Limita los registros a un intervalo. <i>Comparar contra UTC</i> usa la hora UTC en "
     "lugar de la local. " + boton("Todo el registro") + " vuelve a todo el intervalo del log."],
    ["Latitud mín./máx. y Longitud mín./máx.", "Limita los registros a un rectángulo geográfico."],
    ["Categoría (bitácora)", "Muestra solo una categoría de la bitácora, o <i>(todas)</i>."],
    ["El texto contiene…", "Texto que deben contener los registros."],
    [boton("Aplicar búsqueda") + " / " + boton("Limpiar"), "Aplica los criterios o los borra."],
], ["35%", "65%"]))
A(h(2, "a6-3", "A6.3 Exportar los CSV"))
A(pasos([
    "Abra " + boton("Filtros") + " y revise la <b>Carpeta de salida</b>.",
    "Pulse " + boton("Exportar los CSV completos") + " para exportar todo, o " + boton("Exportar sólo lo filtrado") + " para "
    "exportar solo lo que se ve con los filtros y embarcaciones actuales.",
    "La exportación se hace en segundo plano; la barra de estado indica <i>Exportando los CSV... Puedes seguir usando el mapa.</i>",
    "Al terminar, un aviso lista los archivos generados. " + boton("Abrir carpeta de salida") + " abre la carpeta en el Explorador.",
]))
A(tabla(["Exportación", "Nombre de los archivos"], [
    ["Completa", ruta("<prefijo>_NavigationData.csv") + ", " + ruta("_AISTraffic.csv") + ", " + ruta("_EventLog.csv") + ", "
     + ruta("_VesselMetadata.csv") + ". El prefijo es el nombre del buque si hay un solo log, o <i>SafePilot</i> si hay varios."],
    ["Solo lo filtrado", ruta("<prefijo>_<Tabla>_filtrado_<AAAAmmdd_HHMMSS>.csv") + ": la fecha y hora evitan sobrescribir "
     "exportaciones anteriores."],
], ["22%", "78%"]))
A(lado(figura("aviso_01", "Aviso al terminar la exportación del ejemplo.", disp=CSS_PX * 0.4),
       "<p>En la prueba, la exportación completa del ejemplo ARCOLA generó los cuatro archivos ("
       + ", ".join(f"{ruta(n)} {mb(s)}" for n, s in RES["exportados"]) + ").</p>", ancho_fig=40))

# ---------- A7 ----------
A(h(1, "a7", "A7. Generar vídeo del tránsito", salto=True))
A("<p>" + boton("Generar vídeo") + " (barra de reproducción) exporta la reproducción a un archivo MP4 (H.264), con FFmpeg incluido "
  "en la aplicación.</p>")
p = "p25_video"
A(figura(p, "Ventana «Generar video del tránsito».", [
    (16, 56), (328, 56), W(p, "combo_velocidad"), W(p, "combo_estela"), W(p, "combo_resolucion"), W(p, "combo_fps"),
    W(p, "combo_calidad"), W(p, "combo_encuadre"), (16, 455), W(p, "lbl_estimacion"), W(p, "btn_generar")], ancho=78))
op = {k: opciones("video", s) for k, s in (("res", "1920"), ("fps", "60"), ("cal", "Alta"), ("enc", "Conservar"))}
A(leyenda([
    ("Rango", "<i>Todo el tránsito</i>, <i>Rango actualmente filtrado</i> o <i>Desde / Hasta</i>."),
    ("Embarcaciones", "<i>Todas las visibles</i>, <i>Sólo la embarcación seleccionada</i> o <i>Seleccionar embarcaciones</i> de la lista."),
    ("Velocidad", "Factor de reproducción del vídeo (1× a 500×)."),
    ("Estela", "Largo del rastro de cada buque."),
    ("Resolución", op["res"] or "1280 × 720 (HD), 1920 × 1080 (Full HD), 2560 × 1440 (2K) o la resolución actual del mapa."),
    ("FPS", op["fps"] or "24, 30 o 60 fotogramas por segundo."),
    ("Calidad", op["cal"] or "Alta, Media u Optimizada."),
    ("Encuadre", op["enc"] or "Ajustar a todo el recorrido o conservar el encuadre actual del mapa."),
    ("Mostrar en el video", "Fecha y hora, nombres, rutas, escala, logo del Canal de Panamá, mapa de fondo, buques a escala, "
     "velocidad y rumbo."),
    ("Resultado", "Estimación de fotogramas, duración y resolución del vídeo."),
    ("GENERAR VIDEO", "Inicia la generación."),
]))
A("<p>Durante la generación se muestra el avance, el fotograma en curso y el tiempo restante estimado, con el botón "
  + boton("Cancelar generación") + ". Al terminar se ofrecen " + boton("Reproducir video") + ", "
  + boton("Guardar / Descargar video") + " y " + boton("Abrir ubicación") + ".</p>")
A("<div class='dos'>" + figura("p25bs_video_progreso", "Generación en curso (todo el tránsito, 1920 × 1080).")
  + figura("p25cs_video_final", "Vídeo terminado.") + "</div>")
A(figura("p25d_fotograma", "Fotograma del vídeo generado: leyenda de embarcaciones, fecha y hora, escala gráfica, logo del Canal "
         "y trayectorias de ARCOLA (PPU) y de dos remolcadores (AIS).", ancho=88))
A(nota("Pruebas con la versión 6.5 para este documento: un vídeo de 3 minutos del tránsito a 30× y 1280 × 720 (6 s de vídeo, "
       "H.264, 30 fps, 0,3 MB) se generó en menos de 2 s; para todo el tránsito en 1920 × 1080 (9 219 fotogramas) la aplicación "
       "estimó 1 min 32 s. Al cancelar una generación no queda ningún archivo a medio escribir."))
A(nota("El vídeo se escribe primero en la carpeta de trabajo " + ruta("%LOCALAPPDATA%\\SafePilotLogVisualizer") + " con el nombre "
       + ruta("SafePilot_Transit_AAAA-MM-DD_HH-MM-SS.mp4") + ". Use " + boton("Guardar / Descargar video") + " para guardarlo "
       "donde lo necesite."))

# ---------- A8 ----------
A(h(1, "a8", "A8. Ayuda y configuración", salto=True))
A("<p>El botón de ayuda de la cabecera (o la tecla <b>F1</b>) abre la ayuda integrada, con el uso básico, el contenido de los CSV y "
  "los controles del mapa. Sus botones abren el registro de la aplicación (útil para soporte) y ejecutan la comprobación de la "
  "orientación del casco.</p>")
A(figura("p26_ayuda", "Ayuda integrada (F1).", ancho=80))
A(nota("La ayuda integrada de la versión 6.5 conserva algunos textos de versiones anteriores (por ejemplo, menciona la pestaña "
       "«Buque a escala», que ya forma parte de «Mapa de Navegación»). Este manual describe la interfaz real de la 6.5."))
A("<p>El botón de engranaje abre <b>Configuración de rendimiento</b>: muestra la memoria del equipo y permite fijar el "
  "presupuesto de memoria de la aplicación (<b>Automático</b> o un tope de 2 a 10 GB). El valor se guarda con "
  + boton("Guardar") + ".</p>")
A(figura("p27_config", "Configuración de rendimiento.", ancho=50))

# ---------- A9 ----------
A(h(1, "a9", "A9. Atajos y solución de problemas", salto=True))
A(h(2, "a9-1", "A9.1 Atajos de teclado y ratón"))
A(tabla(["Acción", "Atajo"], [
    ["Abrir la ayuda", "F1"], ["Procesar", "F5"], ["Reproducir / pausar", "Barra espaciadora"],
    ["Ajustar el mapa a todo el recorrido", "Inicio"], ["Acercar / alejar", "+ / −, rueda del ratón o doble clic (acercar)"],
    ["Mover el mapa", "Arrastrar con el ratón"], ["Seleccionar un punto", "Clic sobre la trayectoria o el casco"],
    ["Copiar celdas de una tabla", "Ctrl+C"],
], ["55%", "45%"]))
A(h(2, "a9-2", "A9.2 Mensajes y solución de problemas"))
A(tabla(["Situación", "Qué hacer"], [
    ["Windows muestra «Windows protegió su PC» al abrir el programa.", "Pulse <b>Más información</b> → <b>Ejecutar de todas formas</b>. "
     "El ejecutable no está firmado digitalmente."],
    ["El programa no abre o falta un componente.", "Compruebe que " + ruta("SafePilot_Log_Visualizer.exe") + " está junto a la carpeta "
     + ruta("_internal") + ". Ejecute " + ruta("SafePilot_Log_Visualizer.exe --diagnostico") + ": genera "
     + ruta("diagnostico.txt") + " con el estado de los recursos y de FFmpeg."],
    ["Aparece «Ha ocurrido un error inesperado. La aplicación sigue abierta.»", "La aplicación no se cierra. El detalle queda en "
     + ruta("%LOCALAPPDATA%\\SafePilotLogVisualizer\\SafePilot.log") + " (Ayuda → <i>Abrir el registro de la aplicación</i>)."],
    ["Un archivo no se agrega a la lista.", "Solo se admiten .log, .txt y .nmea. Los archivos " + ruta(".ukc") + " que acompañan a "
     "algunos logs no se procesan."],
    ["La primera apertura de un log grande tarda.", "Es la creación del índice; las siguientes aperturas son rápidas."],
    ["Un buque aparece como punto y no como casco.", "El log no trae sus dimensiones o su rumbo."],
    ["Un casco parece girado o fuera de su carril.", "Revise <b>Ver detalles completos</b> (diagnóstico de orientación) y el ajuste "
     "<b>Orientación del casco</b>. Los datos registrados no se alteran."],
    ["El botón Satélite está gris.", "Comportamiento de la versión 6.5 (apartado B11). Use el fondo <b>Mapa</b>."],
], ["40%", "60%"]))

# ====================================================================================================
# PARTE B — TÉCNICA
A("<div class='portadilla salto'><div class='etq opps'>PARTE B</div><h1 id='parte-b'>Documentación técnica</h1>"
  "<p>Arquitectura · Procesamiento · Representación en el mapa · Mapas base · Rendimiento · Compilación y distribución · "
  "Registro del desarrollo · Estado y pendientes</p></div>")
secciones.append(("parte-b", "PARTE B — Documentación técnica", 0))

A(h(1, "b1", "B1. Arquitectura", salto=True))
A("<p>SafePilot es una aplicación de escritorio en Python 3.12 con interfaz Qt (PySide6), empaquetada con PyInstaller como "
  "carpeta portable. El código se organiza en cuatro paquetes con responsabilidades separadas:</p>")
A("""<div class='capas'>
<div class='capa'><div class='actor opps'>app/</div><b>Interfaz</b><br>Ventana principal, banda de trabajo, paneles, tablas, diálogos y
procesos de trabajo en segundo plano.</div>
<div class='capa'><div class='actor opps'>processing/</div><b>Procesamiento</b><br>Lectura del log, NMEA, AIS y MQTT, telemetría,
índices y caché, exportación CSV, esclusas y mapas base.</div>
<div class='capa'><div class='actor opps'>mapview/</div><b>Visualización</b><br>Proyección, trayectorias, casco a escala, orientación,
suavizado, reproducción y dibujo del mapa.</div>
<div class='capa'><div class='actor opps'>video/</div><b>Vídeo</b><br>Generación de fotogramas con el mismo dibujo del mapa y
codificación con FFmpeg.</div>
</div>""")
A("""<div class='flujo'>
<div class='paso'><div class='actor ini'>Log</div>Archivo .log</div><div class='flecha'>➜</div>
<div class='paso'><div class='actor opps'>Proceso de indexado</div>Proceso aparte: parser → tablas → índice SQLite + MessagePack</div><div class='flecha'>➜</div>
<div class='paso'><div class='actor opps'>Sesión en memoria</div>Filas por demanda, filtros en hilos</div><div class='flecha'>➜</div>
<div class='paso'><div class='actor opps'>Escena</div>Pistas por MMSI y fuente</div><div class='flecha'>➜</div>
<div class='paso'><div class='actor ver'>Salidas</div>Mapa · Tablas · CSV · MP4</div>
</div>""")
A("<p>El análisis de cada archivo corre en un proceso independiente (dos en paralelo si la memoria lo permite) para que la interfaz "
  "no se bloquee y para liberar la memoria al terminar. El resultado se guarda como índice en disco, identificado por el "
  "contenido del archivo, de modo que volver a abrir el mismo log no exige leerlo de nuevo. Los filtros y la exportación también "
  "se ejecutan en hilos de trabajo.</p>")

A(h(2, "b2", "B2. Pila tecnológica"))
A(tabla(["Componente", "Versión", "Uso"], [
    ["Python (x64)", "3.12.14", "Lenguaje de la aplicación. El motor de lectura usa solo la biblioteca estándar."],
    ["PySide6 (Qt)", "6.11.2", "Interfaz gráfica, estilo Fusion con hoja de estilos institucional, fuente Segoe UI."],
    ["NumPy", "2.5.3", "Cálculo de trayectorias y suavizado."],
    ["Pillow", "12.3.0", "Imágenes y teselas del mapa."],
    ["orjson / msgpack", "3.13.0 / 1.2.3", "Serialización rápida de índices y resultados."],
    ["psutil", "7.2.2", "Medición de memoria para el presupuesto de cachés."],
    ["imageio-ffmpeg", "0.6.0 (FFmpeg 7.1)", "Codificación del vídeo MP4 (H.264)."],
    ["PyInstaller", "6.22.3", "Empaquetado como carpeta portable."],
], ["24%", "20%", "56%"]))
A("<p>Fuente: " + ruta("requirements.lock.txt") + " de la versión 6.1 y diagnóstico del ejecutable 6.5 (" + ruta("--diagnostico") + "), "
  "que confirma Python 3.12.14, PySide6 6.11.2, Pillow 12.3.0 y FFmpeg 7.1.</p>")

A(h(2, "b3", "B3. Estructura del código fuente"))
A(tabla(["Módulo", "Responsabilidad"], [
    [ruta("main.py"), "Punto de entrada; opciones de línea de comandos " + ruta("--diagnostico") + ", " + ruta("--indexar")
     + ", " + ruta("--autoprueba") + " y " + ruta("--comprobar-empaquetado") + "."],
    [ruta("app/main_window.py"), "Ventana principal: procesamiento, filtros, exportación y selección sincronizada."],
    [ruta("app/diseno.py") + ", " + ruta("app/theme.py"), "Banda de trabajo, diálogos compactos, diseño adaptable y colores institucionales."],
    [ruta("app/seleccion.py") + ", " + ruta("correspondencia.py") + ", " + ruta("indice_filas.py"),
     "Selección central y correspondencia del punto elegido entre el mapa y las tablas."],
    [ruta("app/widgets/"), "Cabecera, zona de archivos, panel de buques, pestaña del mapa, ficha, bitácora, reproducción, tablas y resumen."],
    [ruta("app/dialogs/"), "Vídeo, ayuda y configuración."],
    [ruta("app/workers/"), "Procesamiento, indexado, filtros y exportación en segundo plano."],
    [ruta("processing/parser.py") + ", " + ruta("nmea.py") + ", " + ruta("mqtt.py"),
     "Lectura del log: NMEA 0183, NovAtel ASCII, AIS con reensamblado multiparte y MQTT."],
    [ruta("processing/telemetria.py"), "Detección de reenvíos, velocidades imposibles, saltos y huecos."],
    [ruta("processing/buques.py") + ", " + ruta("export.py"), "Identidad y colores de las embarcaciones; escritura de los CSV."],
    [ruta("processing/ram.py") + ", " + ruta("cache.py") + ", " + ruta("memoria.py") + ", " + ruta("index_process.py") + " y otros",
     "Índices en disco, caché y presupuesto de memoria."],
    [ruta("processing/esclusas.py"), "Geometría de las cámaras de las esclusas."],
    [ruta("mapview/"), "Proyección Web Mercator, pistas, casco, orientación, suavizado, línea óptima, movimiento, dibujo, teselas "
     "y, en 6.5, " + ruta("navegacion_visual") + ", " + ruta("transito_esclusa") + ", " + ruta("orientacion_visual") + " y "
     + ruta("compuertas_visuales") + "."],
    [ruta("video/"), "Generador de fotogramas y enlace con FFmpeg."],
    [ruta("tests/"), "Unas 40 pruebas y mediciones, y " + ruta("pruebas_aceptacion.py") + " (62 comprobaciones)."],
], ["38%", "62%"]))
A(nota("El código fuente editable más reciente en disco es el de la versión 6.1 (" + ruta("D:\\SafePilot_LineaOptima\\FUENTE") + "). "
       "La versión 6.5 solo existe compilada; ver B11.", "imp"))

A(h(1, "b4", "B4. Procesamiento del log", salto=True))
A(pasos([
    "<b>Lectura.</b> Se lee el archivo línea por línea, tolerando bytes nulos, varias sentencias en un mismo mensaje de red y la "
    "última cortada (trozos TCP).",
    "<b>Decodificación.</b> Cada sentencia se valida (suma de verificación) y se interpreta: GGA (posición y calidad), VTG (rumbo y "
    "velocidad sobre el fondo), GSA/GST (precisión), HDT/HEADING2A (rumbo de la proa), ROT (giro), AIS (tipos 1–3, 5, 18, 19, 24 y "
    "otros, con reensamblado multiparte) y los tópicos MQTT.",
    "<b>Asociación temporal.</b> Cada sentencia se asocia a la posición GGA más próxima dentro de la ventana de asociación.",
    "<b>Telemetría.</b> Se calculan distancias, aceleración, cambio de rumbo y completitud de datos, y se marcan reenvíos, saltos "
    "y velocidades imposibles.",
    "<b>Tablas.</b> Se generan las tablas de navegación, AIS, bitácora y embarcaciones, y se guardan como índice en disco.",
]))
A("<p>Los mensajes MQTT del formato 2.3 aportan una segunda fuente: el tópico " + ruta("VTSPPU") + " (JSON), el " + ruta("ESG")
  + " (binario, clasificado como PPU porque su rumbo coincide con " + ruta("$HEHDT") + ") y el AIS. Cuando una embarcación tiene "
  "varias fuentes, se elige una para representarla en el mapa (<b>Fuente del buque</b>).</p>")

A(h(1, "b5", "B5. Representación en el mapa", salto=True))
A("<p>Principio de diseño: <b>ningún algoritmo de dibujo modifica los datos ni los CSV</b>. Todos trabajan sobre una copia "
  "visual de la trayectoria y se calculan una sola vez por embarcación.</p>")
A(tabla(["Técnica", "Descripción"], [
    ["Suavizado de la trayectoria", "Mediana móvil seguida de un ajuste local de segundo grado, en una ventana simétrica de tiempo "
     "(5, 7 o 15 s). Límite de 12 m de corrección por punto."],
    ["Línea óptima", "Minimiza la distancia a los puntos registrados más λ (= 5) veces la curvatura medida en el tiempo. Sistema "
     "pentadiagonal resuelto en tiempo lineal. La serie se corta en huecos y en saltos de más de 30 m/s."],
    ["Orientación del casco", "Prioridad: heading → COG → dirección entre puntos. <i>Corregir montaje del compás</i> resta el "
     + ruta("headingOffset") + " declarado (solo al buque propio). Un rumbo girado un cuarto de vuelta de forma sostenida se "
     "detecta por buque y se deshace. Sin arrancada no se deduce dirección."],
    ["Casco a escala", "Polígono en metros con origen en la antena y las cuatro distancias (AIS tipo 5 o 24, o " + ruta("#OwnVes")
     + "), corregido por la latitud. La comprobación de escala del panel confirma que el polígono mide lo declarado."],
    ["Interpolación en la reproducción", "Posición y giro entre muestras por el camino más corto (359° → 0°). No extrapola, no "
     "rellena huecos de más de 2 min y no mezcla fuentes."],
    ["Tránsito por esclusas (6.5)", "Reconstrucción visual con regresión monótona por tiempo y curva Hermite continua; el contorno "
     "del casco se encaja en un carril de 33,53 m definido por cámara (Miraflores, Pedro Miguel, Gatún, Cocolí y Agua Clara) en "
     + ruta("corredores_esclusas.json") + ". Límites de velocidad angular según la eslora (" + ruta("ejes_orientacion.json") + ")."],
    ["Compuertas (6.5)", "Dibuja las compuertas abiertas durante un paso reconstruido. <b>No indica su estado operativo real.</b>"],
], ["26%", "74%"]))
A("<p>El cambio que motivó buena parte de estas técnicas se ve en la comparación siguiente: en las pruebas del 20 de octubre, un "
  "buque aparecía montado sobre el muro de la cámara y con la estela en zigzag; en la versión 6.5 el casco queda dentro de su "
  "carril.</p>")
A("<div class='dos'>" + figura("err_ubicacion", "Error reportado el 20-10-2026: JAG AANCHAL montado sobre el muro de una cámara de "
                               "Miraflores.") + figura("p12c_esclusa", "Versión 6.5: ARCOLA dentro de su cámara en las "
                                                   "Esclusas de Miraflores.") + "</div>")

A(h(2, "b6", "B6. Mapas base"))
A(tabla(["Mapa", "Detalle"], [
    ["Mapa del Canal (incluido)", ruta("_internal\\assets\\maps\\canal_panama.mbtiles") + ": 21 MB, teselas PNG de zoom 9 a 15 "
     "(6 614 teselas) entre 80,05° y 79,35° O y 8,75° y 9,55° N. Generado del extracto de OpenStreetMap de Geofabrik; licencia "
     "ODbL (© colaboradores de OpenStreetMap)."],
    ["Mosaico satelital", ruta("mapas\\World_Imagery.mbtiles") + " (entrega " + ruta("D:\\SafePilot_Satelite") + "): 1 377 MB, "
     "WebP, zoom 8 a 18, entre 8,80° y 9,48° N y 79,45° y 80,11° O; detalle de unos 0,6 m por píxel en el Canal. Es una imagen "
     "<b>editada</b> (se retiraron los barcos) de imágenes © Esri y sus licenciantes, solo para uso interno."],
    ["Fondos en línea", "El código conserva fondos de Esri (satélite, calles, topográfico, gris), pero la versión 6.x funciona en "
     "modo solo local y no los muestra."],
], ["24%", "76%"]))
A("<p>El programa busca archivos " + ruta(".mbtiles") + " en este orden: la variable de entorno " + ruta("SAFEPILOT_MAP_DIR")
  + ", la carpeta " + ruta("mapas") + " junto al ejecutable, " + ruta("_internal\\mapas") + " y "
  + ruta("%LOCALAPPDATA%\\SafePilotLogCSV\\mapas") + ".</p>")

A(h(2, "b7", "B7. Rendimiento y memoria"))
A("<p>Los índices de cada log se guardan en SQLite con bloques MessagePack comprimidos en " + ruta("%LOCALAPPDATA%\\SafePilotLogCSV")
  + " (" + ruta("ram-v3") + " y " + ruta("resultados-v1") + "). El presupuesto de memoria es, en modo automático, el menor entre "
  "10 GB y el 55 % de la RAM. El dibujo usa caché del fotograma, recorte por vista y simplificación por píxel; al desplazar el "
  "mapa se conserva el fondo anterior hasta que llegan las teselas nuevas.</p>")
A(tabla(["Medición", "Resultado", "Fuente"], [
    ["Log de 10,6 MB (FEDERAL IMPACT)", "6,6 s de proceso; redibujado de unos 150 ms", "README de " + ruta("build_safepilot")],
    ["5 logs, 1,55 GB, 5 059 768 registros, ya indexados", "8,2 s; 460 MB de RAM", ruta("INFORME_COMPLETO_4.md")],
    ["Log de 268 MB, primera indexación (6.1)", "58,2 s; 865 MiB; dibujo p95 de 7,8 ms", "LEEME de " + ruta("SafePilot_Corregido")],
    ["Redibujado con 913 trayectorias", "De 307 ms a 51 ms tras la optimización (20–26 FPS)", ruta("INFORME_RENDIMIENTO.md")],
    ["Log de 24 MB (ARCOLA), primera lectura, versión 6.5", "≈ 19 s", "Prueba de este documento"],
    ["Log de 33 MB (VITA KOUAN), primera lectura, versión 6.5", "≈ 43 s", "Prueba de este documento"],
    ["«Todas» con 458 embarcaciones, versión 6.5", "≈ 300 s", "Prueba de este documento"],
], ["44%", "33%", "23%"]))

A(h(1, "b8", "B8. Compilación y distribución", salto=True))
A("<p>La aplicación se compila con PyInstaller en modo <b>carpeta</b> (" + ruta("onedir") + ") mediante "
  + ruta("compilar_portable.bat") + " y " + ruta("build_portable.spec") + ". El resultado es la carpeta "
  + ruta("SafePilot_Portable") + ":</p>")
A(tabla(["Elemento", "Contenido"], [
    [ruta("SafePilot_Log_Visualizer.exe"), "Ejecutable (5,5 MB). SHA-256 de la 6.5: " + ruta("471028F9779FE36B…95011233") + "."],
    [ruta("_internal\\"), "Python, Qt, FFmpeg, recursos (logo, icono), mapa del Canal, geometría de esclusas, "
     + ruta("version.json") + ", " + ruta("MANIFIESTO_FUENTES.txt") + " y licencias (ODbL, Leaflet BSD-2, MIT)."],
    [ruta("mapas\\") + " (opcional)", "Mosaico satelital " + ruta("World_Imagery.mbtiles") + "."],
], ["30%", "70%"]))
A(tabla(["Paquete", "Tamaño"], [
    ["Carpeta portable sin mosaico", "≈ 251 MB (281 archivos)"],
    ["Carpeta portable con mosaico satelital", "≈ 1 564 MB (282 archivos)"],
    ["Comprimido (" + ruta("SafePilot_Portable.zip") + ", sin mosaico)", "109 MB"],
], ["60%", "40%"]))
A(nota("Compile siempre desde una ruta <b>sin acentos ni caracteres especiales</b>: con una ruta no ASCII, PyInstaller produce un "
       "ejecutable que no funciona, sin avisar. El identificador de compilación es el hash de las fuentes "
       "(" + ruta("version.json") + ", " + ruta("MANIFIESTO_FUENTES.txt") + ").", "imp"))
A(tabla(["Dato", "Ubicación"], [
    ["Registro de la aplicación, diagnóstico y vídeos temporales", ruta("%LOCALAPPDATA%\\SafePilotLogVisualizer\\")],
    ["Índices de logs, resultados, teselas y mapas del usuario", ruta("%LOCALAPPDATA%\\SafePilotLogCSV\\")],
    ["CSV exportados (por omisión)", ruta("%USERPROFILE%\\Documents\\SafePilot_CSV\\")],
    ["Preferencias (memoria, opciones)", "Configuración de Qt de la organización «Autoridad del Canal de Panama»."],
], ["45%", "55%"]))

A(h(1, "b9", "B9. Registro del desarrollo", salto=True))
A("<p>La aplicación se desarrolló con apoyo de Claude Code entre el 24 de septiembre y el 23 de octubre de 2026, a partir de "
  "un documento Word de referencia que definía las 42 columnas de datos acordadas. Cada entrega se guardó en su propia carpeta. "
  "La tabla resume la evolución:</p>")
A(nota("Las sesiones de trabajo originales ya no se conservan en el equipo: el proyecto estaba en "
       + ruta("C:\\Users\\FABLAB\\Downloads\\LOG A CSV") + ", carpeta que ya no existe, y el historial de las sesiones se borró con la "
       "limpieza automática. Este registro se reconstruyó a partir del historial de instrucciones dadas durante el desarrollo y de "
       "los documentos " + ruta("LEEME") + " e " + ruta("INFORME") + " de cada carpeta de entrega."))
A(tabla(["Fecha", "Versión / carpeta", "Cambios principales"], [
    ["24-sep", "Versión inicial", "Conversión del log a CSV, búsqueda por fecha y latitud, ejecutable sin Python, puntos en el mapa "
     "con mapa de fondo, bitácora al hacer clic, replay y selector de buques por colores."],
    ["28–29-sep", "Mejoras de visualización", "Buques a escala (eslora y manga), suavizado de «ganchos» en la trayectoria, casco "
     "estable y exportación a MP4."],
    ["30-sep – 1-oct", "Velocidad y heading", "Rótulos de velocidad y heading activables; caché del fotograma y selección "
     "sincronizada entre mapa y tablas."],
    ["7–8-oct", "Rápido 3, Completo 4 y 5 (" + ruta("D:\\dist_safepilot") + ")", "Top 3, índices en disco, tablas de 5 000 filas, "
     "mapa del Canal incluido sin conexión, seguimiento de cámara, velocidades de 1× a 500× y concordancia mapa ↔ tablas."],
    ["8–20-oct", "Fuente en " + ruta("D:\\build_safepilot"), "Variante con motor en Rust (B10), mapa " + ruta("canal_panama.mbtiles")
     + " e interpolación de la reproducción."],
    ["20-oct", "6.0 «Lista para entregar»", "Nuevo diseño de la interfaz (banda de trabajo, barra flotante del mapa, panel derecho)."],
    ["20-oct", "6.1 " + ruta("SafePilot_Estable_Final"), "Referencia lateral del casco corregida en esclusas."],
    ["20-oct", "6.1 " + ruta("SafePilot_Final_Probar"), "Buques girados, desplegable de velocidades legible y casillas de la lista."],
    ["20-oct", "6.1 " + ruta("SafePilot_Corregido") + " (respaldo " + ruta("SafePilot_BACKUP_c1721f6da8ad") + ")",
     "Giro de un cuarto de vuelta detectado por buque y signo lateral corregido."],
    ["20-oct", "6.1 " + ruta("SafePilot_Trayectorias") + ", " + ruta("SafePilot_Fluido") + ", " + ruta("SafePilot_LineaOptima"),
     "Realismo en esclusas, corrección de un recálculo en cada repintado y línea óptima."],
    ["21-oct", "<b>6.5</b> " + ruta("D:\\entrega_6_5"), "Reconstrucción visual en esclusas, carriles por cámara, compuertas y "
     "orientación robusta. Incluye 30 logs de ejemplo."],
    ["21–22-oct", "6.5 + mosaico " + ruta("D:\\SafePilot_Satelite"), "Se agrega " + ruta("mapas\\World_Imagery.mbtiles") + "; el "
     "ejecutable es el mismo de la 6.5."],
], ["12%", "30%", "58%"]))
A("<p>Los errores visuales reportados durante las pruebas del 20 de octubre se guardaron como capturas en las carpetas "
  + ruta("Correciones") + " y " + ruta("Error") + " de cada entrega. Dos ejemplos:</p>")
A("<div class='dos'>" + figura("err_girado", "Casco atravesado respecto a su estela (rumbo girado 90°), corregido en la 6.1.")
  + figura("err_movimiento", "Movimiento irreal dentro de una cámara de Miraflores, origen de la reconstrucción en esclusas.")
  + "</div>")

A(h(2, "b10", "B10. Variante con motor en Rust"))
A("<p>El 8 de octubre se pidió una versión con el motor de lectura en Rust para mejorar el rendimiento. Se implementó como una "
  "biblioteca nativa (" + ruta("safepilot_rs.pyd") + ", con PyO3) que Python carga en lugar del lector propio; la variable "
  + ruta("SAFEPILOT_MOTOR=rust|python") + " elige el motor y, si falta la biblioteca, se usa Python. Midió 0,92 s para un log de "
  "27,1 MB (29 MB/s).</p>")
A(tabla(["Elemento", "Ubicación"], [
    ["Compilado distribuido", ruta("D:\\pyi_dist5\\SafePilot_Portable\\_internal\\safepilot_rs.pyd")],
    ["Integración en la fuente", ruta("D:\\build_safepilot\\processing\\motor_rust.py") + " y " + ruta("safepilot_rs.pyd")],
    ["Biblioteca y herramientas", ruta("D:\\rust\\target\\release\\safepilot_rs.dll") + " (Rust 1.99, MSVC)"],
    ["Código fuente Rust", "Estaba en " + ruta("C:\\Users\\FABLAB\\Downloads\\LOG A CSV\\ULTIMAVERSIÓN\\safepilot-rust") + ". "
     "<b>Esa carpeta ya no existe.</b>"],
], ["30%", "70%"]))
A(nota("La línea 6.x (6.0, 6.1 y 6.5) no incluye el motor en Rust: usa el lector en Python con índices en disco."))

A(h(1, "b11", "B11. Estado de la versión 6.5 y pendientes", salto=True))
A("<p style='text-align:left'><b>Versión entregada:</b> 6.5, identificador " + ruta("a7c4940d186c") + ", del 21-10-2026. "
  "Los dos ejecutables siguientes son idénticos (mismo SHA-256):</p>")
A("<ul class='rutas'><li>" + ruta("D:\\SafePilot_Satelite\\SafePilot_Portable\\SafePilot_Log_Visualizer.exe") + " (con el mosaico "
  "satelital)</li><li>" + ruta("D:\\entrega_6_5\\SafePilot_Portable\\SafePilot_Log_Visualizer.exe") + " (con los logs de "
  "ejemplo)</li></ul>")
A(tabla(["Tema", "Estado verificado", "Recomendación"], [
    ["Fondo satelital", "El botón <b>Satélite</b> está deshabilitado en la 6.5, también con el mosaico en " + ruta("mapas\\") + ".",
     "Habilitar el botón cuando exista el mosaico y validar el uso interno de la imagen editada."],
    ["Código fuente 6.5", "No hay fuente editable de la 6.5 en disco; la más cercana es la 6.1 (" + ruta("SafePilot_LineaOptima")
     + "). Faltan los módulos nuevos de la 6.5.", "Recuperar o reconstruir la fuente antes de cualquier cambio."],
    ["Pruebas internas", "El diagnóstico del ejecutable (21-10-2026) reporta «Pruebas orientación: TODAS PASAN» y «Pruebas "
     "suavizado: HAY FALLOS».", "Revisar las pruebas de suavizado al recuperar la fuente."],
    ["Versión mostrada", "La ventana y el aviso de exportación dicen «6.0».", "Actualizar el número de versión."],
    ["Ayuda integrada", "Conserva textos de versiones anteriores (pestaña «Buque a escala», fondo con Esri).", "Actualizar la ayuda."],
    ["Selección «Todas»", "≈ 300 s para 458 embarcaciones.", "Optimizar o advertir al usuario."],
    ["Esclusas", "La reconstrucción de la 6.5 es visual; la traza registrada y el eje cartográfico difieren unos 13 m.",
     "Usar la geometría oficial de las cámaras."],
    ["Datos", "Las sentencias " + ruta("$PTMSx") + " no se interpretan; el tipo del buque propio puede quedar vacío; los archivos "
     + ruta(".ukc") + " no se procesan.", "Documentar los formatos propietarios si se requieren."],
    ["Distribución", "Ejecutable sin firma digital (aviso de SmartScreen).", "Firmar el ejecutable con el certificado institucional."],
    ["Pruebas pendientes", "No constan pruebas de reproducción de 20 min, de cinco logs a la vez con la 6.5 ni de escalado de "
     "pantalla al 125 % y 150 %.", "Incluirlas en la aceptación."],
], ["17%", "48%", "35%"]))
A(nota("En este documento sí se probaron con la versión 6.5: procesamiento, mapa, capas, ajustes, selección, reproducción, tablas, "
       "resumen, exportación completa de CSV" + (" y generación de vídeo" if UI.get("video_archivos") else "") + "."))

A(h(2, "b12", "B12. Columnas de los CSV"))
for nombre in ("NavigationData", "AISTraffic", "EventLog", "VesselMetadata"):
    cab = COLUMNAS[nombre]
    A(f"<p class='cols'><b>{nombre}</b> ({len(cab)} columnas): " + ", ".join(ruta(c) for c in cab) + "</p>")

A(h(2, "b13", "B13. Ubicación de los archivos"))
A(tabla(["Qué", "Ruta"], [
    ["Versión 6.5 con mosaico satelital", ruta("D:\\SafePilot_Satelite\\SafePilot_Portable\\")],
    ["Versión 6.5 con logs de ejemplo", ruta("D:\\entrega_6_5\\") + " (" + ruta("SafePilot_Portable") + " y " + ruta("SafePilot Files") + ")"],
    ["Paquete 6.5 comprimido y mosaico original", ruta("D:\\SafePilot_6.0\\") + " (el nombre de la carpeta no coincide con la versión)"],
    ["Fuente editable más reciente (6.1)", ruta("D:\\SafePilot_LineaOptima\\FUENTE\\")],
    ["Respaldo estable 6.1", ruta("D:\\SafePilot_BACKUP_c1721f6da8ad\\")],
    ["Fuente de la línea anterior y motor Rust", ruta("D:\\build_safepilot\\") + ", " + ruta("D:\\pyi_dist5\\") + ", " + ruta("D:\\rust\\")],
    ["Este documento y sus fuentes", ruta("D:\\SafePilot_Documentacion\\")],
], ["40%", "60%"]))

# ====================================================================================================
indice = "<div class='indice salto'><h1 id='indice'>Contenido</h1><ul>"
for id_, t, n in secciones:
    indice += f"<li class='n{n}'><a href='#{id_}'>{html.escape(t)}</a></li>"
indice += "</ul></div>"

portada = """<div class='portada'><img class='logo' src='img/logo_canal.png' alt='Canal de Panamá'><div class='bloque'><div class='titulo-p'>Manual de usuario y documentación técnica de SafePilot Log Visualizer</div><div class='barra'></div><div class='version'>Versión 6.5</div></div><div class='pie'>Autoridad del Canal de Panamá<br>Diciembre de 2026</div></div>"""

CSS = """
@page { size: A4; margin: 16mm 14mm 18mm 14mm;
  @bottom-left { content: "Manual de usuario SafePilot"; font: 8.5pt 'Segoe UI', Arial; color: #6b7785; }
  @bottom-right { content: "Página " counter(page) " de " counter(pages); font: 8.5pt 'Segoe UI', Arial; color: #6b7785; } }
@page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.2pt; color: #1f2a37; line-height: 1.45; margin: 0; }
h1 { font-size: 17pt; color: #003e6b; border-bottom: 2.5px solid #003e6b; padding-bottom: 4px; margin: 0 0 10px; }
h2 { font-size: 12.5pt; color: #003e6b; margin: 16px 0 6px; break-after: avoid; }
.salto { break-before: page; }
p { margin: 6px 0; text-align: justify; }
code { font-family: Consolas, 'Cascadia Mono', monospace; font-size: 8.6pt; background: #f1f4f8; padding: 0 3px; border-radius: 3px; overflow-wrap: anywhere; }
figure { margin: 10px auto 12px; break-inside: avoid; }
.lienzo { position: relative; border: 1px solid #c9d3de; }
.lienzo img { display: block; width: 100%; }
figcaption { font-size: 8.8pt; color: #4b5a6a; margin-top: 4px; text-align: center; }
.marca { position: absolute; transform: translate(-50%, -50%); width: 17px; height: 17px; border-radius: 50%; background: #1A7F45;
  color: #fff; font: bold 9.5px/17px 'Segoe UI', Arial; text-align: center; border: 1.5px solid #fff; box-shadow: 0 0 0 1px #1A7F45; }
.marca.chica { width: 18px; height: 18px; font-size: 9.5px; line-height: 18px; }
.marca.chica { position: static; transform: none; display: inline-block; }
table.leyenda { width: 100%; border-collapse: collapse; margin: 4px 0 10px; font-size: 9.4pt; break-inside: auto; }
table.leyenda td { padding: 3px 6px; border-bottom: 1px solid #e3e8ee; vertical-align: top; }
table.leyenda td.num { width: 30px; text-align: center; }
table.leyenda tr { break-inside: avoid; }
table.leyenda td:nth-child(2) { width: 30%; }
table.tabla { width: 100%; border-collapse: collapse; margin: 8px 0 12px; font-size: 9.2pt; }
table.tabla th { background: #003e6b; color: #fff; text-align: left; padding: 5px 7px; }
table.tabla td { border: 1px solid #d5dde6; padding: 5px 7px; vertical-align: top; }
table.tabla tr { break-inside: avoid; }
table.tabla.junta { break-inside: avoid; }
.btn { display: inline-block; border: 1px solid #003e6b; color: #003e6b; border-radius: 4px; padding: 0 6px; font-size: 8.8pt; font-weight: 600; white-space: nowrap; margin: 1px 0; }
ol.pasos { margin: 6px 0 10px; padding-left: 22px; } ol.pasos li { margin: 3px 0; }
.aviso { border-left: 4px solid #2F6FBF; background: #EEF4FB; padding: 7px 10px; margin: 10px 0; font-size: 9.6pt; break-inside: avoid; }
.aviso.imp { border-color: #B00000; background: #FCEDED; } .aviso.tip { border-color: #3E7D1E; background: #EEF6EA; }
.dos { display: flex; gap: 10px; align-items: flex-start; break-inside: avoid; } .dos figure { flex: 1; margin: 8px 0; }
.dos > .der { flex: 1.25; }
.lado { display: flex; gap: 14px; align-items: flex-start; break-inside: avoid; margin: 6px 0 10px; }
.lado figure { margin: 4px 0; } .lado .der { flex: 1; } .lado table.leyenda td:nth-child(2) { width: 36%; }
.flujo { display: flex; align-items: stretch; gap: 4px; margin: 10px 0 10px; break-inside: avoid; }
.flujo .paso { flex: 1; border: 1px solid #c9d3de; border-radius: 6px; padding: 6px; font-size: 8.8pt; text-align: center; background: #fafcfe; }
.flujo .flecha { align-self: center; color: #003e6b; font-size: 14pt; }
.capas { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin: 10px 0; break-inside: avoid; }
.capa { border: 1px solid #c9d3de; border-radius: 6px; padding: 8px; font-size: 9pt; background: #fafcfe; }
.capa .actor { display: inline-block; padding: 1px 8px; margin-bottom: 4px; font-family: Consolas, monospace; }
.actor { font-weight: 700; font-size: 8pt; color: #fff; border-radius: 3px; margin-bottom: 4px; padding: 1px 0; }
.actor.ini { background: #7a4a00; } .actor.opps { background: #003e6b; } .actor.ver { background: #3E7D1E; }
p.cols { font-size: 8.8pt; text-align: left; line-height: 1.7; }
ul.rutas { margin: 4px 0 10px; padding-left: 22px; font-size: 9.6pt; } ul.rutas li { margin: 2px 0; }
.indice ul { list-style: none; padding: 0; } .indice li { margin: 3px 0; } .indice li.n0 { margin-top: 12px; font-weight: 700; color: #003e6b; }
.indice li.n2 { padding-left: 18px; font-size: 9.6pt; } .indice a { color: #1f2a37; text-decoration: none; }
.portadilla { height: 240mm; display: flex; flex-direction: column; justify-content: center; text-align: center; }
.portadilla h1 { border: none; font-size: 34pt; margin: 8px 0; }
.portadilla .etq { display: inline-block; margin: 0 auto; color: #fff; padding: 4px 16px; border-radius: 4px; font-weight: 700; letter-spacing: 2px; }
.etq.ini { background: #7a4a00; } .etq.opps { background: #003e6b; }
.portadilla p { text-align: center; color: #4b5a6a; font-size: 11.5pt; }
a { color: #0f5fa8; }

@font-face { font-family: 'League Spartan'; src: url('LeagueSpartan.ttf') format('truetype'); font-weight: 100 900; }
@page :first { margin: 0; }
.portada { position: relative; display: block; height: 296mm; width: 210mm; padding: 0; overflow: hidden; }
.portada .logo { position: absolute; top: 26mm; left: 50%; transform: translateX(-50%); width: 53mm; }
.portada .bloque { position: absolute; top: 112mm; left: 16mm; right: 16mm; text-align: center; }
.portada .titulo-p { font-family: 'League Spartan', 'Segoe UI', Arial, sans-serif; font-weight: 800; font-size: 30pt; line-height: 1.15;
  color: #24344A; text-transform: uppercase; text-wrap: balance; letter-spacing: -0.6px; }
.portada .barra { width: 67mm; height: 0.95mm; background: #000; margin: 2.5mm auto 0; }
.portada .version { font-family: 'League Spartan', 'Segoe UI', Arial, sans-serif; font-weight: 400; font-size: 15pt; color: #24344A;
  letter-spacing: 0.62em; padding-left: 0.62em; text-transform: uppercase; margin-top: 23mm; }
.portada .pie { position: absolute; bottom: 10mm; left: 0; right: 0; text-align: center; font-family: 'League Spartan', 'Segoe UI', Arial, sans-serif;
  font-weight: 400; font-size: 8.6pt; line-height: 1.65; color: #24344A; letter-spacing: 0.48em; padding-left: 0.48em; text-transform: uppercase; }
"""

doc = (f"<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Manual de usuario SafePilot</title><style>{CSS}</style></head>"
       f"<body>{portada}{indice}{''.join(cuerpo)}</body></html>")
open(f"{BASE}/manual.html", "w", encoding="utf-8").write(doc)
print("ok", figura.n, "figuras;", len(secciones), "secciones")
