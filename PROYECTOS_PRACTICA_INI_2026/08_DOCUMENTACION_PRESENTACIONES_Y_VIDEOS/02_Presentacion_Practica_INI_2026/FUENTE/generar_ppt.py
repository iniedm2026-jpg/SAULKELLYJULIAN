"""Genera la presentación de la práctica (Julián, Saúl y Kelly) en PPTX editable (también en Canva).
Solo cuadros de texto, formas simples e imágenes; fuente Arial. Uso: py generar_ppt.py salida.pptx"""
import hashlib
import os
import sys

from PIL import Image, ImageChops, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

BASE = "D:/ClaudeTemp/PresentacionViernes"
CAP = f"{BASE}/capturas"
F = f"{BASE}/fuentes"
ENT = "D:/ClaudeTemp/Entregables/manual/capturas"
OPM = "D:/ClaudeTemp/OPPS-final/manual/capturas"
PV = "C:/Users/FABLAB/Downloads/Presentación viernes"
ACT = f"{F}/actividades/ACTIVIDADES"
ASSETS = f"{PV}/Kelly/OBS manager/obs_manager/assets"
IMG = f"{BASE}/img"
os.makedirs(IMG, exist_ok=True)

FUENTE = "Arial"
AZUL = "003E6B"
AZUL_OSC = "0B2540"
CLARO = "EEF3F8"
TEXTO = "1F2A37"
GRIS = "5B6B7B"
BLANCO = "FFFFFF"
CELESTE = "8DBBE8"
ROJO = "C8102E"
COLOR = {"JULIÁN": "0E7C86", "SAÚL": "B4470F", "KELLY": "7E3FA8", "SAÚL Y KELLY": "2F5D8A",
         "SAÚL Y JULIÁN": "2F5D8A", "EN CONJUNTO": AZUL, "ACTIVIDADES": AZUL}

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
VACIO = prs.slide_layouts[6]
SW, SH = 13.333, 7.5


def rgb(h):
    return RGBColor.from_string(h)


# ---------------------------------------------------------------- imágenes
def preparar(src, w_in, h_in, modo="contain", dpi=165, recorte=None, foco_y=0.5, trim=False):
    """Devuelve (ruta_jpg, ancho_in, alto_in) ajustada a la caja. cover = recorta al aspecto de la caja."""
    clave = hashlib.md5(f"{src}|{w_in}|{h_in}|{modo}|{recorte}|{foco_y}|{trim}|{dpi}".encode()).hexdigest()[:12]
    im = ImageOps.exif_transpose(Image.open(src))
    if im.mode in ("RGBA", "LA", "P"):
        fondo = Image.new("RGB", im.size, "white")
        im = im.convert("RGBA")
        fondo.paste(im, mask=im.split()[-1])
        im = fondo
    im = im.convert("RGB")
    if trim:
        dif = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255)))
        dif = dif.point(lambda v: 255 if v > 18 else 0)
        caja = dif.getbbox()
        if caja:
            im = im.crop(caja)
    if recorte:
        l, t, r, b = recorte
        im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
    if modo == "cover":
        ar = w_in / h_in
        if im.width / im.height > ar:
            nw = int(im.height * ar)
            x0 = (im.width - nw) // 2
            im = im.crop((x0, 0, x0 + nw, im.height))
        else:
            nh = int(im.width / ar)
            y0 = int((im.height - nh) * foco_y)
            im = im.crop((0, y0, im.width, y0 + nh))
        fw, fh = w_in, h_in
    else:
        ar = im.width / im.height
        if ar > w_in / h_in:
            fw, fh = w_in, w_in / ar
        else:
            fw, fh = h_in * ar, h_in
    maxpx = int(fw * dpi)
    if im.width > maxpx:
        im = im.resize((maxpx, int(im.height * maxpx / im.width)), Image.LANCZOS)
    ruta = f"{IMG}/{clave}.jpg"
    im.save(ruta, quality=86, optimize=True, progressive=True)
    return ruta, fw, fh


def imagen(s, src, x, y, w, h, modo="contain", borde=True, pie=None, alinear="c", arriba=False, **kw):
    ruta, fw, fh = preparar(src, w, h, modo, **kw)
    px = x + (w - fw) / 2 if alinear == "c" else (x if alinear == "l" else x + w - fw)
    py = y + (h - fh) / 2 if modo == "contain" else y
    if modo == "contain" and arriba:
        py = y
    pic = s.shapes.add_picture(ruta, Inches(px), Inches(py), Inches(fw), Inches(fh))
    if borde:
        pic.line.color.rgb = rgb("C9D3DE")
        pic.line.width = Pt(0.75)
    if pie:
        texto(s, px, py + fh + 0.06, fw, 0.32, pie, 11, GRIS)
    return px, py, fw, fh


def logo(s, x, y, w, blanco=False):
    src = f"{ASSETS}/logo_canal_blanco_transparent.png" if blanco else f"{ASSETS}/CP_hor_800px (1).png"
    im = Image.open(src)
    h = w * im.height / im.width
    s.shapes.add_picture(src, Inches(x), Inches(y), Inches(w), Inches(h))


# ---------------------------------------------------------------- formas y texto
def caja(s, x, y, w, h, color, forma=MSO_SHAPE.RECTANGLE, alfa=None, linea=None, guion=False, radio=0.06):
    sh = s.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    if forma == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radio
    if color:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(color)
        if alfa is not None:
            clr = sh.fill._xPr.find(qn("a:solidFill"))[0]
            clr.append(clr.makeelement(qn("a:alpha"), {"val": str(int(alfa * 1000))}))
    else:
        sh.fill.background()
    if linea:
        sh.line.color.rgb = rgb(linea)
        sh.line.width = Pt(1.5)
        if guion:
            ln = sh.line._get_or_add_ln()
            ln.append(ln.makeelement(qn("a:prstDash"), {"val": "dash"}))
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def _run(p, t, size, color, bold=False, italic=False):
    r = p.add_run()
    r.text = t
    f = r.font
    f.name = FUENTE
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = rgb(color)
    return r


def texto(s, x, y, w, h, contenido, size=16, color=TEXTO, bold=False, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, italic=False, interlinea=None, sh=None):
    """contenido: str (\\n = párrafos) o lista de párrafos; cada párrafo str o lista de (texto, {opciones})."""
    tb = sh or s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    parrafos = contenido.split("\n") if isinstance(contenido, str) else contenido
    for i, par in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if interlinea:
            p.line_spacing = interlinea
        segs = [(par, {})] if isinstance(par, str) else par
        for t, o in segs:
            _run(p, t, o.get("size", size), o.get("color", color), o.get("bold", bold), o.get("italic", italic))
    return tb


def vinetas(s, x, y, w, h, items, size=15, color=TEXTO, punto=AZUL, sep=7):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(sep)
        p.line_spacing = 1.05
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Emu(Inches(0.24))))
        pPr.set("indent", str(-Emu(Inches(0.22))))
        buClr = pPr.makeelement(qn("a:buClr"), {})
        buClr.append(buClr.makeelement(qn("a:srgbClr"), {"val": punto}))
        pPr.append(buClr)
        pPr.append(pPr.makeelement(qn("a:buFont"), {"typeface": FUENTE}))
        pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "•"}))
        segs = [(it, {})] if isinstance(it, str) else it
        for t, o in segs:
            _run(p, t, o.get("size", size), o.get("color", color), o.get("bold", False))
    return tb


def etiqueta(s, quien, x=0.6, y=0.45):
    w = 0.22 + 0.105 * len(quien)
    sh = caja(s, x, y, w, 0.34, COLOR.get(quien, AZUL), MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.5)
    texto(s, 0, 0, 0, 0, [[(quien, {"bold": True})]], 11, BLANCO, align=PP_ALIGN.CENTER,
          anchor=MSO_ANCHOR.MIDDLE, sh=sh)


NUM = [0]


def diapositiva(quien=None, titulo=None, notas=None, fondo=BLANCO, numerar=True):
    s = prs.slides.add_slide(VACIO)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(fondo)
    NUM[0] += 1
    if quien:
        etiqueta(s, quien)
    if titulo:
        texto(s, 0.6, 0.86, 10.6, 0.7, titulo, 30, AZUL, bold=True)
        logo(s, 11.45, 0.47, 1.28)
    if numerar:
        texto(s, 12.33, 7.05, 0.4, 0.25, str(NUM[0]), 10, GRIS, align=PP_ALIGN.RIGHT)
    if notas:
        s.notes_slide.notes_text_frame.text = notas
    return s


def lead(s, t, x=0.6, y=1.78, w=4.05, h=1.25, size=17):
    texto(s, x, y, w, h, t, size, TEXTO, interlinea=1.08)


def divisor(num, titulo, sub, quien, foto, notas, foco_y=0.5, modo_foto="cover"):
    s = diapositiva(notas=notas, fondo=AZUL_OSC, numerar=False)
    if modo_foto == "contain":
        caja(s, 5.35, 0, SW - 5.35, SH, "14324F")
        imagen(s, foto, 5.8, 0.6, SW - 5.35 - 0.9, SH - 1.2, "contain", borde=False)
    else:
        imagen(s, foto, 5.35, 0, SW - 5.35, SH, modo_foto, borde=False, foco_y=foco_y)
    logo(s, 0.6, 0.55, 1.35, blanco=True)
    texto(s, 0.6, 2.15, 4.4, 0.9, num, 54, CELESTE, bold=True)
    texto(s, 0.6, 3.15, 4.4, 1.6, titulo, 34, BLANCO, bold=True, interlinea=1.0)
    texto(s, 0.6, 4.85, 4.4, 1.2, sub, 16, "D6E2EE", interlinea=1.1)
    texto(s, 0.6, 6.55, 4.4, 0.4, quien, 13, CELESTE, bold=True)
    return s


def reservado(s, x, y, w, h, titulo, detalle="Espacio reservado · se añadirá más adelante", size=22):
    caja(s, x, y, w, h, "F7F9FB", MSO_SHAPE.ROUNDED_RECTANGLE, linea="9AA9B8", guion=True, radio=0.04)
    texto(s, x + 0.25, y + h / 2 - 1.25, w - 0.5, 1.2, titulo, size, AZUL, bold=True, align=PP_ALIGN.CENTER,
          anchor=MSO_ANCHOR.BOTTOM)
    texto(s, x + 0.25, y + h / 2 + 0.08, w - 0.5, 0.6, detalle, 14, GRIS, align=PP_ALIGN.CENTER)


# ================================================================= 1. Portada
s = diapositiva(fondo=AZUL_OSC, numerar=False, notas=(
    "Presentación de lo realizado por los practicantes Julián Fumarola, Saúl Barria y Kelly Reyes en la División de "
    "Ingeniería (INI). Fondo: vista aérea del simulador 3D Miraflores Locks hecho durante la práctica."))
imagen(s, f"{F}/miraflores/inicio_1920x1080_vista_aerea.jpg", 0, 0, SW, SH, "cover", borde=False)
caja(s, 0, 0, SW, SH, AZUL_OSC, alfa=78)
logo(s, 0.7, 0.6, 1.7, blanco=True)
texto(s, 0.7, 2.25, 11, 0.4, "PRÁCTICA PROFESIONAL 2026 · DIVISIÓN DE INGENIERÍA (INI)", 15, CELESTE, bold=True)
texto(s, 0.7, 2.75, 11.5, 1.9, "Lo que construimos durante la práctica", 48, BLANCO, bold=True, interlinea=0.95)
texto(s, 0.7, 4.55, 10.5, 0.8, "Aplicaciones, datos, modelos 3D, realidad virtual y apoyo al laboratorio de impresión 3D",
      19, "D6E2EE")
texto(s, 0.7, 5.75, 11, 0.45, "Julián Fumarola  ·  Saúl Barria  ·  Kelly Reyes", 20, BLANCO, bold=True)
texto(s, 0.7, 6.25, 11, 0.4, "Autoridad del Canal de Panamá  ·  Diciembre de 2026", 14, CELESTE)

# ================================================================= 2. Equipo
s = diapositiva(titulo="Tres practicantes, un mismo equipo", notas=(
    "Cada uno tuvo proyectos propios y además trabajamos juntos en el laboratorio de impresión 3D, la realidad "
    "virtual, los manuales y las actividades de la división."))
tarjetas = [
    ("J", "Julián Fumarola", "JULIÁN", "Aplicaciones y automatización",
     "VMO, OPP-S, Gestión de Entregables, Reportes de marcaciones y Revisión de planos con visión artificial."),
    ("S", "Saúl Barria", "SAÚL", "Datos, simulación y modelos 3D",
     "Dashboard de horas hombre, SafePilot, página y fotos de INI-PY, maquetas 1906 y 1930 y simulador de Miraflores."),
    ("K", "Kelly Reyes", "KELLY", "Comunicación digital y prototipos",
     "OBS para las pantallas de la división, prototipos de Bitácora y SIA, y su documentación."),
]
for i, (ini, nom, clave, rol, desc) in enumerate(tarjetas):
    x = 0.6 + i * 4.15
    caja(s, x, 1.8, 3.83, 3.85, CLARO, MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.05)
    c = caja(s, x + 0.35, 2.1, 0.85, 0.85, COLOR[clave], MSO_SHAPE.OVAL)
    texto(s, 0, 0, 0, 0, [[(ini, {"bold": True})]], 26, BLANCO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, sh=c)
    texto(s, x + 0.35, 3.15, 3.2, 0.45, nom, 21, AZUL, bold=True)
    texto(s, x + 0.35, 3.62, 3.2, 0.4, rol, 14, COLOR[clave], bold=True)
    texto(s, x + 0.35, 4.1, 3.2, 1.45, desc, 14, TEXTO, interlinea=1.08)
caja(s, 0.6, 5.9, 12.13, 0.95, AZUL, MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.12)
texto(s, 0.95, 5.9, 11.5, 0.95, [[("En equipo:  ", {"bold": True}),
      ("VMO (datos y olas), Dashboard INI, Planos a 3D, laboratorio de impresión 3D, realidad virtual, manuales de "
       "mantenimiento y actividades de la división.", {})]], 15, BLANCO, anchor=MSO_ANCHOR.MIDDLE)

# ================================================================= 3. Recorrido
s = diapositiva(titulo="Recorrido de la presentación", notas="Orden en que se presentan los trabajos.")
agenda = [("01", "Julián", "Aplicaciones para el trabajo diario de INI"),
          ("02", "Saúl", "Datos, SafePilot, INI-PY, maquetas y Miraflores"),
          ("03", "Kelly", "OBS, prototipos de Bitácora y SIA"),
          ("04", "En pareja", "VMO, Dashboard INI y Planos a 3D"),
          ("05", "Los tres en conjunto", "Impresión 3D, realidad virtual y manuales"),
          ("06", "Actividades", "Inspecciones, visitas y eventos de la división")]
for i, (n, a, b) in enumerate(agenda):
    col, fila = i // 3, i % 3
    x, y = 0.6 + col * 6.2, 1.95 + fila * 1.62
    c = caja(s, x, y, 0.95, 0.95, AZUL if col == 0 else "2F5D8A", MSO_SHAPE.OVAL)
    texto(s, 0, 0, 0, 0, [[(n, {"bold": True})]], 22, BLANCO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, sh=c)
    texto(s, x + 1.2, y + 0.06, 4.7, 0.45, a, 21, AZUL, bold=True)
    texto(s, x + 1.2, y + 0.52, 4.7, 0.45, b, 15, GRIS)

# ================================================================= 01 Julián
divisor("01", "Julián Fumarola", "Aplicaciones en Power Apps, automatización y revisión de planos con visión artificial.",
        "JULIÁN", f"{OPM}/ed_04_simbolos_colocados.png",
        "Sección de Julián: cuatro aplicaciones en Power Apps y un programa de escritorio para revisar planos.",
        modo_foto="cover")

# VMO
s = diapositiva("JULIÁN", "VMO Dimensionamiento", (
    "Aplicación en Power Apps para el portafolio de proyectos de la división. La captura muestra la vista general con "
    "557 proyectos y sus filtros."))
lead(s, "Aplicación en Power Apps para dar seguimiento al portafolio de proyectos de la división.")
vinetas(s, 0.6, 3.05, 4.05, 3.7, [
    "Vista general de los proyectos (557 al tomar la captura)",
    "Filtros por prioridad, ola, NIP, sección, etapa FEL y presupuesto",
    "Módulos para Ingeniería y para Gerencia/Supervisores",
    "Acceso al histórico de proyectos"])
imagen(s, f"{CAP}/vmo_03_gerencia.png", 5.0, 1.78, 7.73, 3.05, "cover", foco_y=0.0, pie="Vista general de proyectos")
imagen(s, f"{CAP}/vmo_01_inicio.png", 5.0, 5.3, 3.75, 1.55, "cover", foco_y=0.45, alinear="l")
texto(s, 8.98, 5.45, 3.75, 1.3, "Pantalla principal: cada usuario entra al módulo que corresponde a su función.", 13, GRIS)

# OPP-S
s = diapositiva("JULIÁN", "OPP-S: revisión de plantas arquitectónicas", (
    "OPP-S conecta a INI, que registra la planta y aprueba el resultado, con la sección OPPS, que revisa y marca sobre "
    "el plano los elementos de seguridad. Todo queda en SharePoint y en la trazabilidad."))
lead(s, "Une a INI y a la sección OPPS en la revisión de las plantas de cada proyecto.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "INI registra la planta; OPPS la revisa y comenta",
    "Editor para colocar sobre el plano los elementos de seguridad (cámaras, alarmas, sensores, lectores)",
    "Biblioteca de símbolos oficiales, incluso desde AutoCAD",
    "Cada paso queda en la trazabilidad y se avisa por correo"])
imagen(s, f"{OPM}/ed_04_simbolos_colocados.png", 5.0, 1.78, 7.73, 2.95, trim=True, pie="Editor de imágenes con símbolos colocados")
imagen(s, f"{OPM}/ini_01_inicio.png", 5.0, 5.1, 3.75, 1.5, "cover", trim=True, foco_y=0.0, alinear="l", pie="Vista general")
imagen(s, f"{CAP}/opps_02_simbolos.png", 8.98, 5.1, 3.75, 1.5, "cover", foco_y=0.0, alinear="r", pie="Símbolos del editor")

# Entregables
s = diapositiva("JULIÁN", "Gestión de Entregables", (
    "Registro, revisión y control de versiones de los entregables de ingeniería. Incluye la nueva pantalla de búsqueda "
    "con todas las versiones."))
lead(s, "Registro, revisión y control de versiones de los entregables de ingeniería.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "El ingeniero registra el entregable y sube el archivo",
    "El supervisor revisa, comenta, aprueba o devuelve con observaciones",
    "Cada versión queda guardada en SharePoint",
    "Búsqueda de todos los entregables y acceso a cada versión"])
imagen(s, f"{ENT}/n_inicio_participo.png", 5.0, 1.78, 7.73, 2.95, "cover", foco_y=0.0, pie="Vista general")
imagen(s, f"{ENT}/n_detalle.png", 5.0, 5.1, 3.75, 1.5, "cover", foco_y=0.0, alinear="l", pie="Detalle del entregable")
imagen(s, f"{ENT}/n_buscar_versiones.png", 8.98, 5.1, 3.75, 1.5, "cover", foco_y=0.25, alinear="r", pie="Búsqueda con versiones")

# Marcaciones
s = diapositiva("JULIÁN", "Reportes de marcaciones", (
    "Aplicación para consultar los reportes semanales de marcaciones de cada sección; los reportes automáticos se "
    "generan con flujos de Power Automate."))
lead(s, "Consulta en un solo lugar de los reportes semanales de marcaciones de cada sección.")
vinetas(s, 0.6, 3.05, 4.05, 3.6, [
    "Reportes generados automáticamente cada semana",
    "Búsqueda por unidad y por fecha",
    "Estado de cada reporte: en proceso o finalizado"])
imagen(s, f"{CAP}/marc_02_reporte.png", 5.0, 1.78, 7.73, 5.0, arriba=True, pie="Reporte seleccionado con sus datos")

# Revisión de planos
RVP = "D:/Proyectos práctica JFUMAROLA/Planos visión artificial/docs/capturas"
s = diapositiva("JULIÁN", "Revisión de planos con visión artificial", (
    "Programa de escritorio que revisa planos de diseño de máquinas y señala posibles errores sobre el mismo plano para "
    "que el revisor los confirme. Versión 2.7.5."))
lead(s, "Programa de escritorio que revisa planos de diseño de máquinas y señala posibles errores.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "Lee planos de Inventor, PDF, imágenes y DXF",
    "Los compara con la lista de verificación de la ACP",
    "Marca cada hallazgo sobre el plano para que el revisor lo confirme",
    "Reportes en Excel y PDF · versión 2.7.5"])
imagen(s, f"{RVP}/hallazgos.png", 5.0, 1.78, 7.73, 3.05, "cover", foco_y=0.1, pie="Hallazgos marcados sobre el plano")
imagen(s, f"{RVP}/analizar.png", 5.0, 5.3, 3.75, 1.5, "cover", foco_y=0.0, alinear="l")
imagen(s, f"{RVP}/cotas.png", 8.98, 5.3, 3.75, 1.5, "cover", foco_y=0.0, alinear="r")

# Modix (reservado)
s = diapositiva("JULIÁN", "Arreglo de la impresora Modix BIG-Meter V4", "Espacio reservado para el arreglo de la Modix.")
reservado(s, 0.6, 1.85, 12.13, 4.95, "Arreglo de la Modix BIG-Meter V4")

# ================================================================= 02 Saúl
divisor("02", "Saúl Barria", "Dashboards, SafePilot, página e imágenes de INI-PY, maquetas topográficas y simulación 3D.",
        "SAÚL", f"{F}/miraflores/juego_juego_07_D_galeria_hacia_el_norte.jpg",
        "Sección de Saúl: datos, simulación y modelos 3D.")

# Horas hombre
s = diapositiva("SAÚL", "Dashboard de horas hombre", (
    "Arreglo del tablero de Power BI con la distribución de horas hombre de la división."))
lead(s, "Arreglo del tablero de Power BI con la distribución de horas hombre de la división.")
vinetas(s, 0.6, 3.05, 4.05, 3.6, [
    "Horas por sección, equipo y año fiscal",
    "Clasificación de servicios y desglose por macrocuentas",
    "Puestos ocupados frente a necesarios y proyección"])
imagen(s, f"{PV}/Saul/Dashboard Horas Hombre pag 4.png", 5.0, 1.78, 7.73, 3.2, "cover", foco_y=0.0)
imagen(s, f"{PV}/Saul/Dashboard Horas Hombre pag 2.png", 5.0, 5.2, 3.75, 1.65, "cover", foco_y=0.0, alinear="l")
imagen(s, f"{PV}/Saul/Dashboard Horas Hombre pag 5.png", 8.98, 5.2, 3.75, 1.65, "cover", foco_y=0.0, alinear="r")

# SafePilot
s = diapositiva("SAÚL", "SafePilot Log Visualizer", (
    "Programa de escritorio que convierte los registros de tránsito del SafePilot en mapas, tablas, bitácora y video. "
    "La versión más reciente encontrada en el equipo es la 6.13; las capturas son del manual de la 6.5."))
lead(s, "Convierte los registros de tránsito del SafePilot en información fácil de revisar.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "Mapa con el recorrido del buque y reproducción del tránsito",
    "Tablas listas para Excel y Power BI",
    "Bitácora del tránsito y video MP4 del recorrido",
    "Última versión: 6.13, con instalador"])
imagen(s, f"{F}/pdfimg/sp_p10_0.jpeg", 5.0, 1.78, 7.73, 3.05, "cover", foco_y=0.3, pie="Ventana principal con el recorrido")
imagen(s, f"{F}/pdfimg/sp_p13_1.jpeg", 5.0, 5.3, 3.75, 1.5, "cover", foco_y=0.5, alinear="l")
imagen(s, f"{F}/pdfimg/sp_p18_0.jpeg", 8.98, 5.3, 3.75, 1.5, "cover", foco_y=0.1, alinear="r")

# Página INI-PY
s = diapositiva("SAÚL", "Página de INI-PY renovada", (
    "Nueva página de SharePoint del Equipo de Ingeniería de Proyectos (INI-PY), con la foto del equipo, la misión y 21 "
    "accesos directos."))
lead(s, "Nueva página de SharePoint del Equipo de Ingeniería de Proyectos (INI-PY).")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "Portada con la foto del equipo y su misión",
    "Accesos a Equipo y Portafolio de proyectos",
    "21 enlaces a sistemas y documentos de uso diario",
    "Incluye la Bóveda de Planos y el Calendario de cumpleaños"])
imagen(s, f"{CAP}/inipy_01.png", 5.0, 1.78, 3.75, 2.55, modo="cover", foco_y=0.0, pie="Inicio de la página")
imagen(s, f"{CAP}/inipy_03.png", 8.98, 1.78, 3.75, 2.55, modo="cover", foco_y=0.3, pie="Accesos y misión")
imagen(s, f"{CAP}/inipy_05.png", 5.0, 4.75, 7.73, 2.1, modo="cover", foco_y=0.1, pie="Enlaces")

# Calendario
s = diapositiva("SAÚL", "Calendario de cumpleaños de INI-PY", (
    "Lista de SharePoint con los cumpleaños del equipo, enlazada desde la página de INI-PY, y su reporte en Power BI "
    "(Calendario_Cumpleaños_INI-PY)."))
lead(s, "Lista de SharePoint con los cumpleaños del equipo, enlazada desde la página de INI-PY.")
vinetas(s, 0.6, 3.05, 4.05, 3.6, [
    "Nombre, fecha, mes y usuario de cada persona",
    "Acceso directo desde la página del equipo",
    "Reporte en Power BI: Calendario de cumpleaños"])
imagen(s, f"{CAP}/inipy_07_calendario.png", 5.0, 1.78, 7.73, 5.05, arriba=True)

# Fotos INI-PY
s = diapositiva("SAÚL", "Fotos del personal de INI-PY", (
    "Sesión de fotos del personal de INI-PY con fondo verde (croma)."))
lead(s, "Sesión de fotos del personal de INI-PY con fondo verde (croma).", w=12.1, h=0.6)
FI = f"{F}/fotos_inipy/Fotos de INI-PY"
fotos = sorted(f for f in os.listdir(FI) if f.lower().endswith(".png") and " 2." not in f)
sel = [fotos[i] for i in (0, 3, 4, 8, 11, 14, 15, 18)]
for i, f in enumerate(sel):
    x = 0.6 + i * 1.33
    imagen(s, f"{FI}/{f}", x, 2.55, 1.2, 1.75, "cover", borde=False, foco_y=0.2)
imagen(s, f"{F}/fotos_inipy/shared image.jpeg", 11.3, 2.55, 1.43, 1.75, "cover", borde=False)
texto(s, 0.6, 4.4, 12.1, 0.35, "Algunos de los retratos realizados  ·  Derecha: montaje de la cámara", 11, GRIS)
caja(s, 0.6, 5.05, 12.13, 1.7, CLARO, MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.08)
texto(s, 0.95, 5.05, 11.5, 1.7, [[("Resultado: ", {"bold": True, "color": AZUL}),
      ("retratos uniformes del personal, con fondo verde para recortarlos con facilidad y usarlos en distintos "
       "materiales del equipo.", {})]], 16, TEXTO, anchor=MSO_ANCHOR.MIDDLE)

# Maquetas
MQ = "D:/Maqueta"
s = diapositiva("SAÚL", "Maquetas topográficas 1906 y 1930", (
    "Dos rompecabezas topográficos del área del Canal: 1906 y 1930 (ya con el lago Gatún). Cada uno tiene 30 piezas "
    "pintadas, impresas una por placa en la Bambu Lab H2S."))
lead(s, "Dos rompecabezas topográficos del área del Canal, listos para imprimir.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "1906 y 1930: el antes y el después del lago Gatún",
    "30 piezas por maqueta, con su pintado original",
    "Una pieza por placa en la Bambu Lab H2S",
    "Se verificó el reensamblado con las coordenadas originales"])
imagen(s, f"{MQ}/MAQUETA 1906 FINAL PARA SEPARAR/INFORME_VERIFICACION_MAQUETA_1906/VISTA_PREVIA_MAQUETA_REENSAMBLADA.png",
       5.0, 1.78, 1.55, 5.0, "contain", borde=False, recorte=(0.24, 0.08, 0.76, 0.95), pie="1906")
imagen(s, f"{MQ}/MAQUETA 1930 FINAL PARA SEPARAR/VISTA_PREVIA_MAQUETA_REENSAMBLADA.png",
       6.75, 1.78, 1.55, 5.0, "contain", borde=False, recorte=(0.24, 0.08, 0.76, 0.95), pie="1930")
imagen(s, f"{MQ}/MAQUETA 1930 FINAL PARA SEPARAR/VISTA_PREVIA_PIEZAS_DESARMADAS.png", 8.55, 1.78, 4.18, 4.6,
       borde=False, pie="Maqueta 1930: 30 piezas")

# Miraflores Locks
s = diapositiva("SAÚL", "Simulador 3D Miraflores Locks", (
    "Simulador interactivo de las esclusas de Miraflores para computadora: recorrido guiado, exploración a pie, vista "
    "aérea y tránsito de ejemplo. Incluye el túnel PE-3 replicado del Tour 360, trabajo en conjunto. Versión 1.7."))
lead(s, "Simulador interactivo de las esclusas de Miraflores para recorrer el complejo desde la computadora.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "Recorrido guiado, exploración libre a pie, vista aérea y tránsito de ejemplo",
    "Incluye el túnel PE-3, replicado del Tour 360 (en conjunto)",
    "Versión 1.7"])
imagen(s, f"{F}/miraflores/inicio_1920x1080_menu.jpg", 5.0, 1.78, 7.73, 3.05, "cover", foco_y=0.05, pie="Menú principal")
imagen(s, f"{F}/miraflores/inicio_1920x1080_exploracion_libre.jpg", 5.0, 5.3, 3.75, 1.5, "cover", alinear="l")
imagen(s, f"{F}/miraflores/juego_juego_07_D_galeria_hacia_el_norte.jpg", 8.98, 5.3, 3.75, 1.5, "cover", alinear="r")

# Bóveda (reservado)
s = diapositiva("SAÚL", "Bóveda de planos y limpieza de la Bambu Lab", "Espacio reservado.")
reservado(s, 0.6, 1.85, 5.9, 4.95, "Bóveda de planos")
reservado(s, 6.83, 1.85, 5.9, 4.95, "Limpieza de la Bambu Lab")

# ================================================================= 03 Kelly
divisor("03", "Kelly Reyes", "Automatización de las pantallas con OBS, prototipos de Bitácora y SIA, y documentación.",
        "KELLY", f"{CAP}/kelly_bit_01.png", "Sección de Kelly: comunicación digital y prototipos.", modo_foto="contain")

# OBS
s = diapositiva("KELLY", "OBS Automation Manager", (
    "Aplicación de escritorio que controla lo que se muestra en las pantallas de la división a través de OBS Studio."))
lead(s, "Aplicación de escritorio que controla lo que se muestra en las pantallas de la división.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "Rota imágenes, videos y dashboards en vivo (como Power BI) en OBS Studio",
    "Programación por horario y canales para varias pantallas",
    "Instalador para Windows y versiones publicadas (2.2.3)"])
imagen(s, f"{F}/obs/image15.png", 5.0, 1.78, 7.73, 3.05, "cover", foco_y=0.0, pie="Centro de control de canales")
imagen(s, f"{F}/obs/image21.png", 5.0, 5.3, 3.75, 1.5, "cover", foco_y=0.0, alinear="l")
imagen(s, f"{F}/obs/image7.png", 8.98, 5.3, 3.75, 1.5, "cover", foco_y=0.3, alinear="r")

# Instalación y manual
s = diapositiva("KELLY", "Instalación en INO y manual de usuario", (
    "Puesta en marcha en las pantallas y guía paso a paso (Guía OBS Automation Manager) para operarlo."))
lead(s, "Puesta en marcha en las pantallas y guía paso a paso para operarlo.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "Solicitud e instalación en las pantallas",
    "Guía de uso: configuración de OBS, conexión y escenas",
    "Documentación del proyecto para su mantenimiento"])
imagen(s, f"{F}/obs/image28.png", 5.0, 1.78, 3.75, 2.6, "cover", pie="Pantallas")
imagen(s, f"{F}/obs/image29.png", 8.98, 1.78, 3.75, 2.6, "cover")
imagen(s, f"{F}/obs/image17.png", 5.0, 4.85, 3.75, 2.0, alinear="l", pie="Paso de la guía")
imagen(s, f"{F}/obs/image16.png", 8.98, 4.85, 3.75, 2.0, alinear="r")

# Bitácora
s = diapositiva("KELLY", "Prototipo de mejora de la Bitácora", (
    "Prototipo funcional (datos de demostración) de una bitácora más visual para dar seguimiento a los trabajos del equipo."))
lead(s, "Propuesta de una bitácora más visual para dar seguimiento a los trabajos del equipo.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "«Mi trabajo»: semáforo verde, amarillo y rojo, y alertas",
    "Vista Gantt con plazos y avances por coordinador",
    "Bandeja del equipo, personas y competencias, reportes"])
imagen(s, f"{CAP}/kelly_bit_01.png", 5.0, 1.78, 7.73, 3.4, "cover", foco_y=0.0, pie="Mi trabajo")
imagen(s, f"{CAP}/kelly_bit_02_gantt.png", 5.0, 5.5, 7.73, 1.35, "cover", foco_y=0.35, pie=None)

# SIA
s = diapositiva("KELLY", "Prototipo de mejora del SIA", (
    "Propuesta funcional y visual del Sistema Integrado de Gestión de Servicios de Ingeniería (SIGSI): una solicitud "
    "única durante todo el ciclo de vida. Incluye prototipo funcional."))
lead(s, "Propuesta funcional y visual del Sistema Integrado de Gestión de Servicios de Ingeniería (SIGSI).")
vinetas(s, 0.6, 3.25, 4.05, 3.6, [
    "Una sola solicitud durante todo su ciclo de vida",
    "Seguimiento del avance, las horas y el costo",
    "Estados claros desde la solicitud hasta el cierre",
    "Roles, permisos y mapa de navegación definidos"])
imagen(s, f"{F}/pdfimg/sia_p01_0.jpeg", 5.0, 1.78, 7.73, 3.3, pie="Prototipo: detalle de una solicitud")
imagen(s, f"{F}/pdfimg/sia_p20_0.png", 5.0, 5.4, 7.73, 1.45, "cover", foco_y=0.55, borde=False)

# Otras tareas de Kelly
s = diapositiva("KELLY", "Otros apoyos", "Imágenes pendientes: no estaban en la carpeta de Kelly.")
otros = ["Render de los pasamanos", "UltiMaker: alimentador y limpieza", "Prueba de tela para el comedor",
         "Despedida de Gianina Buendía"]
for i, t in enumerate(otros):
    x = 0.6 + i * 3.08
    reservado(s, x, 1.85, 2.85, 4.95, t, "Imagen pendiente", size=17)

# ================================================================= 04 En pareja
divisor("04", "Trabajos en pareja", "Saúl y Kelly: datos y tableros de VMO.\nSaúl y Julián: Dashboard INI y Planos a 3D.",
        "SAÚL · KELLY · JULIÁN", f"{CAP}/p3d_01_brida.png", "Trabajos hechos en pareja.", modo_foto="contain")

s = diapositiva("SAÚL Y KELLY", "VMO: carga de datos y tableros por ola", (
    "Organización de la información de VMO en listas de SharePoint y tableros de Power BI por ola."))
lead(s, "Organización de la información de VMO y tableros para revisarla por ola.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "Datos de proyectos y asignaciones por sección en SharePoint",
    "Horas por año fiscal y por persona asignada",
    "Tableros por ola con proyectos, esfuerzo estimado y presupuesto por fase FEL"])
imagen(s, f"{PV}/saul y kelly/VMO inserción de datos.png", 5.0, 1.78, 5.0, 5.05, arriba=True, pie="Datos en SharePoint")
imagen(s, f"{PV}/saul y kelly/Dashboards OLA.png", 10.25, 1.78, 2.48, 5.05, arriba=True, pie="Tableros por ola")

s = diapositiva("SAÚL Y JULIÁN", "Dashboard INI", "Tablero de Power BI para el seguimiento de los proyectos de la división.")
lead(s, "Tablero de Power BI para el seguimiento de los proyectos de la división.")
vinetas(s, 0.6, 3.05, 4.05, 3.6, [
    "Solicitudes SAA y SIA por estado, sección y año fiscal",
    "Detalle por equipo e ingeniero",
    "Horas por proyecto"])
imagen(s, f"{PV}/Saúl y julian/Dashboard INI.png", 5.0, 1.78, 7.73, 3.05, "cover", foco_y=0.15, pie="Seguimiento de proyectos")
imagen(s, f"{PV}/Saúl y julian/dashboard INI equipo.png", 5.0, 5.3, 7.73, 1.5, "cover", foco_y=0.0)

s = diapositiva("SAÚL Y JULIÁN", "Planos a 3D", (
    "Aplicación que se abre en el navegador, sin instalar nada, y convierte un plano en PDF vectorial o DXF en un modelo "
    "3D. En la captura, el plano 5029-209 (brida) y su modelo."))
lead(s, "Convierte un plano técnico en un modelo 3D que se puede girar y revisar, directamente en el navegador.",
     h=1.5)
vinetas(s, 0.6, 3.3, 4.05, 3.6, [
    "Abre planos en PDF vectorial o DXF, sin instalar nada",
    "Relaciona cada cara del modelo con su línea en el plano",
    "Exporta a GLB, STL, OBJ y PNG",
    "Edición con la imagen de la ACP"])
imagen(s, f"{CAP}/p3d_01_brida.png", 5.0, 1.78, 7.73, 5.05, arriba=True, pie="Plano de una brida y su modelo 3D")

# ================================================================= 05 En conjunto
divisor("05", "Los tres en conjunto", "Laboratorio de impresión 3D, realidad virtual para Meta Quest y manuales de mantenimiento.",
        "SAÚL · JULIÁN · KELLY", f"{PV}/Saul kelly Julian/modelo trofeos personal de campo.jpg",
        "Trabajos que hicimos los tres.")

s = diapositiva("EN CONJUNTO", "Apoyo con las impresoras del laboratorio", (
    "Apoyo en el uso de la impresora de resina Formlabs Form 3+ y reparación de la boquilla tapada de la Bambu Lab H2S. "
    "La foto de la Form 3+ es de internet (Wikimedia Commons, autor Stutamad, CC BY-SA 4.0); las de la H2S son "
    "imágenes de referencia del manual."))
caja(s, 0.6, 1.8, 5.9, 5.05, CLARO, MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.04)
texto(s, 0.95, 2.05, 5.2, 0.45, "Formlabs Form 3+", 21, AZUL, bold=True)
texto(s, 0.95, 2.55, 5.2, 0.7, "Apoyo en el uso de la impresora de resina.", 15, TEXTO)
imagen(s, f"{F}/internet/form3_commons.jpg", 0.95, 3.25, 5.2, 3.15, "cover", borde=False)
texto(s, 0.95, 6.45, 5.2, 0.3, "Imagen de referencia: Stutamad, Wikimedia Commons (CC BY-SA 4.0)", 10, GRIS)
caja(s, 6.83, 1.8, 5.9, 5.05, CLARO, MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.04)
texto(s, 7.18, 2.05, 5.2, 0.45, "Bambu Lab H2S", 21, AZUL, bold=True)
texto(s, 7.18, 2.55, 5.2, 0.7, "Reparación de la boquilla, que se tapó.", 15, TEXTO)
H2S = "D:/manual BAMBULAB H2S/H2S_Manual_Fase1/BAMBULAB_H2S_MANUAL"
imagen(s, f"{H2S}/16_Defectos_Impresion/H2S_076_Acumulacion_Filamento_Alrededor_Hotend.jpg", 7.18, 3.25, 2.5, 3.15,
       "cover", borde=False)
imagen(s, f"{H2S}/18_Cambio_Hotend/H2S_093_Extraccion_Hotend.jpg", 9.88, 3.25, 2.5, 3.15, "cover", borde=False)
texto(s, 7.18, 6.45, 5.2, 0.3, "Imágenes de referencia del manual de la H2S", 10, GRIS)

PAS = "D:/Pasamanos versión 7/Capturas"
s = diapositiva("EN CONJUNTO", "Pasamanos de Pedro Miguel en realidad virtual", (
    "Simulador del pasamanos peatonal de las esclusas de Pedro Miguel para Meta Quest y computadora (versión 5.8.4)."))
lead(s, "Simulador del pasamanos peatonal de las esclusas de Pedro Miguel, para Meta Quest y computadora.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "Muestra cómo sube y baja el pasamanos",
    "Se puede desarmar y ver cada pieza con su plano",
    "Recrea las esclusas completas con un tránsito de ejemplo",
    "Versión 5.8.4"])
imagen(s, f"{PAS}/02_inicio_pasamanos.png", 5.0, 1.78, 7.73, 3.05, "cover", pie="Pasamanos en las esclusas de Pedro Miguel")
imagen(s, f"{PAS}/14_mecanismo_desarmado.png", 5.0, 5.3, 3.75, 1.5, "cover", alinear="l")
imagen(s, f"{PAS}/21_transito_crucero_entrando.png", 8.98, 5.3, 3.75, 1.5, "cover", alinear="r")

s = diapositiva("EN CONJUNTO", "Miraflores en realidad virtual: túnel PE-3", (
    "Tour 360 para Meta Quest con fotos 360 del túnel de Miraflores Este (también corre en computadora). A partir de "
    "estas fotos, el túnel PE-3 se modeló en Blender y se llevó al simulador Miraflores Locks."))
lead(s, "Recorrido en 360° del túnel de las esclusas de Miraflores, para Meta Quest y computadora.")
vinetas(s, 0.6, 3.05, 4.05, 3.8, [
    "Tour 360 con fotos reales del túnel de Miraflores Este",
    "El túnel PE-3 se modeló en Blender a partir del tour",
    "Luego se integró al simulador Miraflores Locks"])
imagen(s, f"{CAP}/tour360_03_tunel.png", 5.0, 1.78, 7.73, 3.05, "cover", pie="Tour 360: entrada al túnel PE-3")
imagen(s, f"{F}/miraflores/juego_juego_01_A_caseta_y_bajada.jpg", 5.0, 5.3, 3.75, 1.4, "cover", alinear="l", pie="Réplica en el simulador")
imagen(s, f"{F}/miraflores/juego_juego_12_H_sala_de_maquinas.jpg", 8.98, 5.3, 3.75, 1.4, "cover", alinear="r", pie="Sala de máquinas del túnel")

s = diapositiva("EN CONJUNTO", "Impresiones 3D para la división", (
    "Trofeos del Día del Personal de Campo 2026, la chancla para el Día de la Madre y el día típico."))
items = [(f"{PV}/Saul kelly Julian/modelo trofeos personal de campo.jpg", "Trofeos del Día del Personal de Campo 2026"),
         (f"{PV}/Saul kelly Julian/Chancla día de la madre impresión.jfif", "Chancla para el Día de la Madre"),
         (f"{PV}/Saul kelly Julian/día típico.jpg", "Día típico")]
for i, (src, pie) in enumerate(items):
    x = 0.6 + i * 4.15
    imagen(s, src, x, 1.85, 3.83, 4.55, "cover", borde=False, foco_y=0.5)
    texto(s, x, 6.5, 3.83, 0.4, pie, 14, AZUL, bold=True, align=PP_ALIGN.CENTER)

s = diapositiva("EN CONJUNTO", "Manuales de mantenimiento de las impresoras", (
    "Guías resumidas de operación y mantenimiento de la Bambu Lab H2S, la Formlabs Form 4 y la Modix BIG-Meter V4, con "
    "código QR al manual completo en línea."))
lead(s, "Guías resumidas de operación y mantenimiento, con acceso al manual completo en línea (código QR).",
     w=12.1, h=0.6)
mans = [("h2s_01.png", "Bambu Lab H2S"), ("form4_01.png", "Formlabs Form 4"), ("modix_01.png", "Modix BIG-Meter V4")]
for i, (f, n) in enumerate(mans):
    x = 0.6 + i * 4.15
    imagen(s, f"{F}/pdfpng/{f}", x, 2.55, 3.83, 3.95, "contain")
    texto(s, x, 6.55, 3.83, 0.4, n, 15, AZUL, bold=True, align=PP_ALIGN.CENTER)

# ================================================================= 06 Actividades
divisor("06", "Actividades extracurriculares", "Inspecciones, visitas de campo y eventos de la división.",
        "SAÚL · JULIÁN · KELLY", f"{PV}/Actividades/día de campo con saul y julian.jpg",
        "Actividades fuera de los proyectos.", foco_y=0.5)


def galeria(s, fotos, cols=3, y0=1.8, alto=2.12, ancho=None, gap=0.28):
    ancho = ancho or (12.13 - gap * (cols - 1)) / cols
    for i, (src, pie, foco) in enumerate(fotos):
        c, r = i % cols, i // cols
        x = 0.6 + c * (ancho + gap)
        y = y0 + r * (alto + 0.62)
        imagen(s, src, x, y, ancho, alto, "cover", borde=False, foco_y=foco)
        texto(s, x, y + alto + 0.08, ancho, 0.35, pie, 13, AZUL, bold=True)


s = diapositiva("ACTIVIDADES", "Inspecciones y visitas de campo", (
    "Visitas e inspecciones: represa Madden, Edificio de la Administración, esclusas de Miraflores, Pedro Miguel y Agua "
    "Clara, y tránsito por Cocolí."))
galeria(s, [(f"{ACT}/20260922_093545.jpg", "Represa Madden", 0.45),
            (f"{ACT}/20260930_111816.jpg", "Edificio de la Administración", 0.3),
            (f"{ACT}/20261006_115331.jpg", "Esclusas de Miraflores", 0.45),
            (f"{ACT}/20261013_093541.jpg", "Esclusas de Pedro Miguel", 0.5),
            (f"{ACT}/20261118_113140(1).jpg", "Esclusas de Agua Clara", 0.5),
            (f"{ACT}/20260925_151059.jpg", "Tránsito por Cocolí", 0.55)])

s = diapositiva("ACTIVIDADES", "Eventos y apoyo a la división", (
    "Social run, apoyo a la maratón, Día del Personal de Campo con entrega de trofeos, Día de la Madre, desayuno, "
    "limpieza de los laboratorios y tránsito en buque por Cocolí."))
galeria(s, [(f"{ACT}/20261024_083532(0).jpg", "Social run (Simón)", 0.35),
            (f"{F}/heic_jpg/20261115_084153.jpg", "Apoyo a la maratón", 0.5),
            (f"{F}/heic_jpg/20261120_113215.jpg", "Día del Personal de Campo", 0.5),
            (f"{PV}/Actividades/día de campo con saul y julian.jpg", "Entrega de trofeos", 0.45),
            (f"{F}/heic_jpg/Apoyo actividad día de la madre kelly.jpg", "Día de la Madre", 0.5),
            (f"{F}/heic_jpg/20261125_073329.jpg", "Desayuno", 0.55),
            (f"{ACT}/20261029_154736.jpg", "Limpieza de los laboratorios", 0.55),
            (f"{PV}/Actividades/tránsito Julian.jfif", "Tránsito en buque por Cocolí", 0.5)],
        cols=4, alto=2.1)

# ================================================================= Cierre
s = diapositiva(fondo=AZUL_OSC, numerar=False, notas="Cierre y preguntas.")
logo(s, 0.7, 0.6, 1.5, blanco=True)
texto(s, 0.7, 1.75, 12, 1.1, "Gracias", 54, BLANCO, bold=True)
texto(s, 0.7, 2.85, 12, 0.5, "Julián Fumarola  ·  Saúl Barria  ·  Kelly Reyes", 20, CELESTE, bold=True)
datos = [("4", "aplicaciones en Power Apps"), ("3", "programas de escritorio"), ("2", "simuladores 3D y de realidad virtual"),
         ("3", "manuales de mantenimiento")]
for i, (n, t) in enumerate(datos):
    x = 0.7 + i * 3.05
    texto(s, x, 3.9, 2.8, 1.1, n, 60, BLANCO, bold=True)
    texto(s, x, 5.0, 2.7, 0.8, t, 15, "D6E2EE", interlinea=1.05)
texto(s, 0.7, 6.3, 12, 0.5, "¿Preguntas?", 22, CELESTE, bold=True)

salida = sys.argv[1] if len(sys.argv) > 1 else f"{BASE}/salida/Presentacion_practica.pptx"
os.makedirs(os.path.dirname(salida), exist_ok=True)
prs.core_properties.title = "Práctica profesional 2026 - División de Ingeniería"
prs.core_properties.author = "Julián Fumarola, Saúl Barria y Kelly Reyes"
prs.save(salida)
print("ok", salida, len(prs.slides), "diapositivas", round(os.path.getsize(salida) / 1e6, 1), "MB")
