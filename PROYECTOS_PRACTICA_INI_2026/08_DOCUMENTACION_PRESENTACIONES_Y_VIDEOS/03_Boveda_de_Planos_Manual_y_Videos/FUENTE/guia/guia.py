"""Guía visual (sin voz) de la Búsqueda de planos: pantallas con números verdes y leyenda.
Uso: py -I guia.py muestras | py -I guia.py video <salida.mp4>"""
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

VID = "D:/ClaudeTemp/PresentacionViernes/boveda/video.py"
src = open(VID, encoding="utf-8").read()
exec(src.split("# ------------------------------------------------------------------ grabaciones")[0])

MODO = sys.argv[1] if len(sys.argv) > 1 else "muestras"
SALIDA = sys.argv[2] if len(sys.argv) > 2 else B + "/guia/guia_busqueda_de_planos.mp4"
QA = B + "/guia/qa"
os.makedirs(QA, exist_ok=True)
VERDE_M = (26, 127, 69)        # #1A7F45
VERDE_CLARO = (227, 242, 233)
CAP = Z + "/Screenshot 2026-12-10 "
V2P = Z + "/Portal Interno - Home and 3 more pages - Work - Microsoft_ Edge 2026-12-10 09-38-10 (1).mp4"
V1P = Z + "/Screen Recording 2026-12-10 092525.mp4"


AVATARES = {"082717": [(900, 125), (852, 328)], "082735": [(898, 127), (229, 689)], "082744": [(897, 160), (231, 722)]}


def fuente_img(f):
    tipo, v = f
    if tipo == "png":
        a = np.asarray(Image.open(CAP + v + ".png").convert("RGB")).copy()
        if v in AVATARES:
            m = np.zeros(a.shape[:2], np.uint8)
            for x, y in AVATARES[v]:
                cv2.circle(m, (x, y), 17, 255, -1)
            a = cv2.inpaint(a, m, 6, cv2.INPAINT_TELEA)
        return a
    ruta, ancho = (V2P, 1920) if tipo == "v2" else (V1P, 1918)
    b = subprocess.run([FF, "-loglevel", "error", "-ss", str(v), "-i", ruta, "-frames:v", "1", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(1040, ancho, 3)


M = lambda n, r, c, t, d: (n, r, c, t, d)   # número, rect (fuente), centro del círculo (fuente), título, descripción

PANTALLAS = [
    dict(titulo="Vista general de la Búsqueda de planos", f=("png", "082717"), rec=(0, 0, 1662, 821), modo="lateral", marcas=[
        M(1, None, (560, 150), "Mapa", "Muestra los edificios; se puede mover y acercar."),
        M(2, (708, 236, 900, 317), (688, 236), "Edificio seleccionado", "Al tocar un edificio se resalta en cian (aquí, el 721)."),
        M(3, (626, 316, 1024, 506), (1046, 330), "Ficha del edificio", "Número, nombre y localidad del edificio."),
        M(4, (1314, 58, 1652, 152), (1292, 72), "Planos por disciplina", "Filtra los planos por especialidad."),
        M(5, (28, 568, 182, 599), (204, 583), "Listado de planos", "Los planos del edificio seleccionado."),
        M(6, (186, 646, 234, 780), (262, 662), "View", "Descarga el archivo del plano."),
        M(7, (1470, 567, 1646, 601), (1448, 584), "Controles de la tabla", "Selección, actualizar, columnas y acciones."),
        M(8, (2, 804, 122, 821), (146, 806), "Contadores", "Total de planos y cuántos están seleccionados.")]),
    dict(titulo="Moverse en el mapa", f=("png", "083207"), rec=(0, 30, 1655, 820), modo="lateral", marcas=[
        M(1, (9, 94, 40, 153), (66, 112), "Acercar y alejar", "Botones + y −; también con la rueda del ratón."),
        M(2, (9, 159, 40, 188), (66, 175), "Vista inicial", "Vuelve al encuadre de inicio."),
        M(3, (850, 290, 955, 345), (830, 282), "Números de edificio", "Cada edificio muestra su número; se toca para ver sus planos."),
        M(4, None, (250, 640), "Arrastrar el mapa", "Se mueve el mapa con el ratón para buscar otra zona.")]),
    dict(titulo="La ficha del edificio", f=("png", "082717"), rec=(560, 225, 1100, 520), modo="lateral", emax=2.0, marcas=[
        M(1, (708, 236, 900, 317), (686, 244), "Edificio resaltado", "El edificio tocado en el mapa."),
        M(2, (643, 399, 1006, 422), (603, 410), "Número de edificio", "721."),
        M(3, (643, 425, 1006, 464), (603, 445), "Nombre", "Ofics. Div. Ingeniería / Sección de Recursos Hídricos."),
        M(4, (643, 467, 1006, 492), (603, 480), "Localidad", "Corozal Oeste: distingue edificios con el mismo número."),
        M(5, (658, 362, 728, 385), (603, 373), "Zoom to", "Centra el mapa en el edificio."),
        M(6, (905, 322, 1020, 352), (1050, 336), "Botones de la ventana", "Acoplar, minimizar o cerrar la ficha.")]),
    dict(titulo="Filtrar por disciplina", f=("png", "082735"), rec=(1000, 0, 1663, 520), modo="lateral", emax=1.6, marcas=[
        M(1, (1334, 112, 1632, 142), (1308, 127), "Seleccione la disciplina", "Abre la lista de especialidades."),
        M(2, (1341, 150, 1624, 177), (1308, 168), "Buscar", "Se escribe para encontrar una disciplina."),
        M(3, (1340, 179, 1400, 201), (1428, 190), "- All -", "Muestra los planos de todas las disciplinas."),
        M(4, (1351, 203, 1476, 346), (1505, 272), "Especialidades", "Arquitectónica, Civil y Arquitectura, Eléctrica, Eléctrica y Mecánica, Estructura y Mecánica.")]),
    dict(titulo="El listado de planos", f=("png", "082717"), rec=(0, 565, 1662, 800), modo="inferior", marcas=[
        M(1, (12, 612, 186, 640), (100, 592), "ACP_EDIF_LOC", "Edificio y localidad del plano."),
        M(2, (188, 612, 356, 640), (272, 592), "DESCARGAR PLANO", "Enlace «View» para bajar el archivo."),
        M(3, (360, 612, 528, 640), (444, 592), "doc_no", "Número del plano (ej. 2077-405)."),
        M(4, (533, 612, 702, 640), (617, 592), "disciplina", "Especialidad del plano."),
        M(5, (706, 612, 876, 640), (791, 592), "hoja", "Número de hoja."),
        M(6, (880, 612, 1222, 640), (1051, 592), "title / subtitle", "Proyecto y subtítulo del plano."),
        M(7, (1225, 612, 1396, 640), (1310, 592), "descripción", "Qué muestra la hoja."),
        M(8, (1400, 612, 1640, 640), (1420, 592), "location / building", "Localidad y número de edificio.")]),
    dict(titulo="Descargar el plano", f=("png", "082744"), rec=(0, 35, 1658, 828), modo="lateral", marcas=[
        M(1, (184, 679, 222, 706), (246, 662), "View", "Al tocarlo, el navegador descarga el plano."),
        M(2, (1246, 37, 1553, 165), (1232, 150), "Descargas", "Panel de descargas del navegador."),
        M(3, (1254, 83, 1330, 101), (1585, 82), "03VL.tiff", "Archivo del plano descargado."),
        M(4, (1275, 103, 1330, 121), (1585, 140), "Open file", "Abre el plano en el visor de imágenes.")]),
    dict(titulo="El plano abierto", f=("png", "082807"), rec=(0, 0, 1195, 822), modo="lateral", marcas=[
        M(1, (144, 83, 972, 367), (126, 92), "Planta", "Comunicaciones de la planta alta del edificio 721."),
        M(2, (405, 378, 720, 410), (385, 394), "Título y escala", "Nombre del dibujo, escala 1:75."),
        M(3, (60, 405, 470, 760), (42, 392), "Detalle", "Cuarto de telecomunicaciones."),
        M(4, (998, 555, 1158, 762), (978, 548), "Cajetín", "Datos del plano: proyecto, edificio y responsables."),
        M(5, (1070, 759, 1158, 786), (1172, 740), "Número del plano", "2077-405: el mismo de la tabla."),
        M(6, (920, 761, 1055, 786), (900, 800), "Nota de reemplazo", "Indica que este plano fue reemplazado.")]),
    dict(titulo="El cajetín del plano", f=("v1", 93.0), rec=(1180, 200, 1918, 996), modo="lateral", marcas=[
        M(1, (1372, 228, 1918, 322), (1346, 240), "Revisiones", "Historial de cambios del plano."),
        M(2, (1375, 338, 1905, 390), (1346, 364), "Autoridad del Canal de Panamá", "Institución dueña del plano."),
        M(3, (1375, 392, 1918, 472), (1346, 432), "Departamento y división", "Ingeniería y Proyectos · División de Ingeniería."),
        M(4, (1375, 495, 1918, 585), (1346, 540), "Proyecto", "Relocalización de la División de Ingeniería, edificio 721 (Corozal Oeste)."),
        M(5, (1375, 588, 1918, 668), (1346, 628), "Contenido", "Planta de comunicaciones, planta alta y cuarto de telecomunicaciones."),
        M(6, (1375, 688, 1660, 858), (1346, 770), "Responsables", "Quién diseñó, dibujó y verificó el plano."),
        M(7, (1665, 900, 1918, 996), (1640, 930), "Número del plano", "2077-405: coincide con la tabla."),
        M(8, (1180, 915, 1545, 992), (1215, 892), "Nota", "Este plano fue reemplazado: revisar la versión vigente.")]),
    dict(titulo="Resultado del filtro", f=("png", "082841"), rec=(0, 33, 1656, 835), modo="lateral", marcas=[
        M(1, (1328, 140, 1634, 170), (1305, 155), "Disciplina elegida", "Aquí: Eléctrica y Mecánica."),
        M(2, (706, 267, 902, 346), (688, 262), "Edificio 721", "El filtro se aplica a los planos de este edificio."),
        M(3, (528, 672, 705, 810), (722, 658), "Listado filtrado", "Solo quedan planos de esa disciplina."),
        M(4, (10, 675, 1628, 706), (1600, 690), "Fila seleccionada", "Se marca en azul al tocarla.")]),
    dict(titulo="Más columnas de la tabla", f=("png", "082857"), rec=(0, 590, 1653, 847), modo="inferior", marcas=[
        M(1, (248, 642, 592, 668), (420, 616), "location / building", "Localidad y número del edificio."),
        M(2, (595, 642, 768, 668), (681, 616), "escala", "Escala indicada en el registro."),
        M(3, (768, 642, 1283, 668), (1025, 616), "diseñado / dibujado / verificado", "Responsables del plano."),
        M(4, (1288, 642, 1458, 668), (1340, 616), "aprobado", "Quién aprobó el plano."),
        M(5, (1460, 642, 1628, 668), (1442, 616), "archivo_creado", "Fecha en que se cargó el registro."),
        M(6, (688, 820, 1618, 836), (662, 828), "Barra de desplazamiento", "Mueve la tabla a los lados para ver más columnas."),
        M(7, (2, 834, 122, 847), (148, 832), "Contador", "Total: 142 | Selection: 1.")]),
    dict(titulo="Controles de la tabla", f=("png", "082918"), rec=(1250, 560, 1659, 835), modo="lateral", emax=2.2, marcas=[
        M(1, (1470, 606, 1502, 637), (1486, 582), "Mostrar selección", "Deja en la tabla solo lo seleccionado."),
        M(2, (1510, 606, 1542, 637), (1526, 582), "Quitar selección", "Limpia la selección."),
        M(3, (1545, 606, 1575, 637), (1560, 582), "Actualizar", "Recarga el listado si se cargaron planos nuevos."),
        M(4, (1578, 606, 1608, 637), (1593, 582), "Columnas", "Elige qué columnas se ven."),
        M(5, (1613, 606, 1645, 637), (1629, 582), "Actions", "Más opciones: exportar, filtrar y estadísticas.")]),
    dict(titulo="El menú «Actions»", f=("png", "082918"), rec=(1250, 560, 1659, 835), modo="lateral", emax=2.2, marcas=[
        M(1, (1506, 645, 1641, 667), (1484, 656), "Selected (1)", "Opciones solo para el plano seleccionado."),
        M(2, (1506, 670, 1641, 692), (1484, 681), "Related data", "Datos relacionados con ese registro."),
        M(3, (1506, 695, 1641, 717), (1484, 706), "Export", "Exporta el plano seleccionado."),
        M(4, (1506, 719, 1641, 742), (1484, 731), "All data (142)", "Opciones para todo el listado."),
        M(5, (1506, 745, 1641, 767), (1484, 756), "Set filter", "Filtra el listado con una condición."),
        M(6, (1506, 770, 1641, 791), (1484, 781), "Statistics", "Resumen estadístico de una columna."),
        M(7, (1506, 794, 1641, 816), (1484, 806), "Export", "Exporta todo el listado.")]),
    dict(titulo="Elegir las columnas", f=("png", "082933"), rec=(1250, 340, 1655, 680), modo="lateral", emax=2.2, marcas=[
        M(1, (1575, 610, 1604, 640), (1590, 662), "Botón Columnas", "Abre la lista de columnas."),
        M(2, (1437, 370, 1599, 395), (1414, 382), "Buscar", "Encuentra una columna por su nombre."),
        M(3, (1434, 398, 1596, 563), (1414, 470), "Casillas", "Se marcan o desmarcan para mostrar u ocultar cada columna.")]),
    dict(titulo="Mostrar solo la selección", f=("png", "083020"), rec=(0, 590, 1659, 858), modo="inferior", marcas=[
        M(1, (1472, 604, 1503, 635), (1448, 619), "Mostrar selección", "Al tocarlo, la tabla muestra solo lo seleccionado."),
        M(2, (12, 679, 1641, 714), (40, 746), "Fila seleccionada", "Queda un solo plano en la tabla."),
        M(3, (2, 841, 110, 857), (132, 846), "Contador", "Total: 1 | Selection: 1. Se vuelve a tocar para ver todo.")]),
    dict(titulo="Exportar la tabla", f=("png", "083120"), rec=(1300, 600, 1664, 830), modo="lateral", emax=2.2,
         nota="Exporta los datos de la tabla, no los archivos de los planos.", marcas=[
        M(1, (1506, 642, 1643, 664), (1484, 653), "Selected (1)", "Opciones para el plano seleccionado."),
        M(2, (1506, 690, 1643, 714), (1652, 702), "Export", "Abre los formatos de exportación."),
        M(3, (1366, 695, 1501, 717), (1344, 706), "Export to JSON", "Archivo de datos JSON."),
        M(4, (1366, 719, 1501, 741), (1344, 730), "Export to CSV", "Tabla que se abre en Excel."),
        M(5, (1366, 743, 1501, 765), (1344, 754), "Export to Item", "Opción del entorno GIS."),
        M(6, (1506, 716, 1643, 739), (1652, 728), "All data (142)", "Las mismas opciones, para todo el listado.")]),
    "PARTE2",
    dict(titulo="Portal Interno", f=("v2", 5.0), rec=(60, 158, 1520, 1040), modo="lateral", marcas=[
        M(1, (230, 226, 380, 256), (208, 241), "Portal Interno", "Página de inicio en SharePoint."),
        M(2, (553, 255, 657, 282), (605, 300), "APLICACIONES", "Abre el listado de aplicaciones.")]),
    dict(titulo="Otras Aplicaciones", f=("v2", 21.0), rec=(380, 158, 1640, 880), modo="lateral", marcas=[
        M(1, (443, 430, 744, 474), (418, 452), "Otras Aplicaciones", "Sección al final del listado."),
        M(2, (1064, 516, 1150, 616), (1106, 492), "Sistemas de Información Geográfica", "Abre la página de los mapas.")]),
    dict(titulo="Sistema de Información Geográfica", f=("v2", 25.0), rec=(60, 158, 1460, 1040), modo="lateral", marcas=[
        M(1, (750, 705, 956, 828), (725, 725), "Sistema de Información Geográfica", "Bloque con los mapas del Canal."),
        M(2, (557, 890, 666, 1000), (612, 866), "Infraestructura del Canal", "Abre el visor Infraestructura de la ACP.")]),
    dict(titulo="Aviso de responsabilidad", f=("v2", 30.2), rec=(400, 300, 1520, 880), modo="lateral", marcas=[
        M(1, (636, 372, 1276, 420), (612, 396), "Límite de Responsabilidad", "Condiciones de uso del mapa."),
        M(2, (479, 741, 926, 767), (455, 754), "Estoy de acuerdo", "Se marca para aceptar."),
        M(3, (1365, 777, 1444, 813), (1472, 795), "OK", "Entra al visor.")]),
    dict(titulo="Visor Infraestructura de la ACP", f=("v2", 52.0), rec=(0, 114, 1920, 1040), modo="lateral",
         nota="Aquí se integrará la Búsqueda de planos (pendiente).", marcas=[
        M(1, (1437, 117, 1918, 153), (1414, 136), "Herramientas del visor", "Capas, medir, buscar, imprimir y más."),
        M(2, (1549, 157, 1914, 1036), (1528, 190), "Lista de capas", "Capas de información del mapa."),
        M(3, (9, 155, 46, 224), (74, 172), "Acercar y alejar", "Botones + y −."),
        M(4, (975, 420, 1245, 620), (950, 414), "Zona del edificio 721", "Sector de Corozal Oeste del ejemplo.")]),
]

LX, LY, LW, LH = 40, 172, 1350, 868      # área de imagen (modo lateral)
PX, PW = 1420, 460                        # panel de leyenda
T0, PASO, FIN = 0.9, 1.3, 3.2
TOTAL_P = sum(1 for p in PANTALLAS if isinstance(p, dict))


def marco_base(n, titulo):
    f = np.zeros((H, W, 3), np.uint8)
    f[:] = CLARO
    pill = forma(96, 38, SAUL, r=19)
    tx = bloque("SAÚL", 20, BLANCO, "b")
    pill.alpha_composite(tx, ((96 - tx.width) // 2, (38 - tx.height) // 2 + 1))
    pegar(f, pill, 40, 26)
    ti = bloque("Bóveda de planos", 30, AZUL, "b")
    pegar(f, ti, 152, 28)
    pegar(f, bloque("|   Guía visual de la Búsqueda de planos", 26, GRIS), 152 + ti.width + 20, 31)
    lg = logo(LOGO_C, 42)
    pegar(f, lg, W - 40 - lg.width, 24)
    pegar(f, circulo_num(n, 54, VERDE_M, 28), 40, 98)
    pegar(f, bloque(titulo, 38, AZUL, "b"), 110, 104)
    cnt = bloque(f"{n} / {TOTAL_P}", 24, GRIS, maxw=200, align="r")
    pegar(f, cnt, W - 40 - 200, 112)
    return f


def rect_img(w, h, grosor=4):
    s = 2
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), radius=8 * s, outline=(255, 255, 255, 230), width=(grosor + 3) * s)
    d.rounded_rectangle((s * 2, s * 2, w * s - 1 - s * 2, h * s - 1 - s * 2), radius=7 * s, outline=VERDE_M + (255,), width=grosor * s)
    return np.asarray(im.resize((w, h), Image.LANCZOS))


def marca_img(n, d=46):
    im = forma(d, d, BLANCO, circulo=True)
    im.alpha_composite(circulo_num(n, d - 6, VERDE_M, 24), (3, 3))
    return np.asarray(im)


def item_img(n, titulo, desc, ancho, activo, ts=24, ds=21, pad=14):
    t = bloque(titulo, ts, TEXTO, "b", maxw=ancho - 90, inter=1.15)
    dsc = bloque(desc, ds, GRIS, maxw=ancho - 90, inter=1.22)
    h = max(52, t.height + dsc.height + 2 * pad + 2)
    im = forma(ancho, h, VERDE_CLARO if activo else BLANCO, r=12)
    im.alpha_composite(circulo_num(n, 40, VERDE_M, 22), (16, pad))
    im.alpha_composite(t, (72, pad))
    im.alpha_composite(dsc, (72, pad + t.height + 2))
    return np.asarray(im)


class Pantalla:
    def __init__(self, p, n):
        self.p, self.nm = p, n
        img = fuente_img(p["f"])
        x0, y0, x1, y1 = p["rec"]
        img = np.ascontiguousarray(img[y0:y1, x0:x1])
        ih, iw = img.shape[:2]
        if p["modo"] == "lateral":
            s = min(LW / iw, LH / ih, p.get("emax", 9))
            tw, th = int(iw * s), int(ih * s)
            ax, ay = LX + (LW - tw) // 2, LY + (LH - th) // 2
        else:
            s = min(1840 / iw, 420 / ih, p.get("emax", 9))
            tw, th = int(iw * s), int(ih * s)
            ax, ay = 40 + (1840 - tw) // 2, 180
        self.s, self.ax, self.ay, self.x0, self.y0 = s, ax, ay, x0, y0
        r = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        base = marco_base(n, p["titulo"])
        base[ay:ay + th, ax:ax + tw] = r
        base[ay - 1, ax - 1:ax + tw + 1] = BORDE; base[ay + th, ax - 1:ax + tw + 1] = BORDE
        base[ay - 1:ay + th + 1, ax - 1] = BORDE; base[ay - 1:ay + th + 1, ax + tw] = BORDE
        self.base = base
        self.marcas = []
        for num, rc, c, tit, des in p["marcas"]:
            ri = None
            if rc:
                a, b_ = self.a_pant(rc[0], rc[1]), self.a_pant(rc[2], rc[3])
                pad = 5
                ri = (rect_img(b_[0] - a[0] + 2 * pad, b_[1] - a[1] + 2 * pad), a[0] - pad, a[1] - pad)
            cx, cy = self.a_pant(*c)
            self.marcas.append((ri, marca_img(num), cx - 23, cy - 23, num, tit, des))
        # leyenda
        self.items = []
        if p["modo"] == "lateral":
            panel = forma(PW, LH, BLANCO, r=16)
            pegar(self.base, panel, PX, LY)
            limite = LY + LH - (90 if p.get("nota") else 16)
            for ts, ds, pad, gap in ((24, 21, 14, 8), (22, 19, 11, 6), (21, 18, 9, 4), (20, 17, 7, 3)):
                y, self.items = LY + 16, []
                for _, _, _, _, num, tit, des in self.marcas:
                    a = item_img(num, tit, des, PW - 24, False, ts, ds, pad)
                    b_ = item_img(num, tit, des, PW - 24, True, ts, ds, pad)
                    self.items.append((a, b_, PX + 12, y))
                    y += a.shape[0] + gap
                if y <= limite:
                    break
            if p.get("nota"):
                nt = bloque(p["nota"], 22, SAUL, "b", maxw=PW - 48, inter=1.25)
                self.nota = (np.asarray(nt), PX + 24, LY + LH - nt.height - 22)
            else:
                self.nota = None
            if y > limite:
                print("AVISO: leyenda larga en", p["titulo"], y)
        else:
            y0 = ay + th + 34
            colw = 900
            ys = [y0, y0]
            for k, (_, _, _, _, num, tit, des) in enumerate(self.marcas):
                col = 0 if k < (len(self.marcas) + 1) // 2 else 1
                a, b_ = item_img(num, tit, des, colw, False), item_img(num, tit, des, colw, True)
                self.items.append((a, b_, 40 + col * (colw + 40), ys[col]))
                ys[col] += a.shape[0] + 8
            self.nota = None
            if max(ys) > 1050:
                print("AVISO: leyenda larga en", p["titulo"], max(ys))
        self.dur = T0 + len(self.marcas) * PASO + FIN
        self.nombre = p["titulo"]

    def a_pant(self, x, y):
        return int(round(self.ax + (x - self.x0) * self.s)), int(round(self.ay + (y - self.y0) * self.s))

    def n(self):
        return int(round(self.dur * FPS))

    def frame(self, t):
        f = self.base.copy()
        k_act = int((t - T0) // PASO)
        for i, (ri, mi, mx, my, *_r) in enumerate(self.marcas):
            p = (t - (T0 + i * PASO)) / 0.35
            if p <= 0:
                continue
            e = ease(p)
            if ri is not None:
                pegar(f, ri[0], ri[1], ri[2], e)
        for i, (ri, mi, mx, my, *_r) in enumerate(self.marcas):
            p = (t - (T0 + i * PASO)) / 0.35
            if p <= 0:
                continue
            e = ease(p)
            pegar(f, mi, mx, my + int((1 - e) * -14), e)
            a, b_, x, y = self.items[i]
            pegar(f, b_ if i == k_act and t < T0 + len(self.marcas) * PASO + 1.5 else a, x, y + int((1 - e) * 12), e)
        if self.nota is not None:
            p = (t - (T0 + len(self.marcas) * PASO)) / 0.4
            if p > 0:
                pegar(f, self.nota[0], self.nota[1], self.nota[2], ease(p))
        return f

    def frames(self):
        for i in range(self.n()):
            yield self.frame(i / FPS)


def construir():
    C05 = fuente_img(("png", "082717")); C07 = fuente_img(("png", "082735"))
    v2 = fuente_img(("v2", 52.0))[160:1040, 60:1520]
    seg = [divisor(None, "Guía visual: Búsqueda de planos", "Cada número señala una parte de la pantalla y explica para "
                   "qué sirve. Pausa el video cuando quieras explicar.", C05[40:560, 470:1010], dur=5.0, panel=860,
                   etiqueta="BÓVEDA DE PLANOS · SAÚL BARRIA"),
           divisor("01", "Búsqueda de planos", "La demostración, pantalla por pantalla", C07[0:806, 560:1663], dur=3.5, fx=0.4)]
    n = 0
    for p in PANTALLAS:
        if p == "PARTE2":
            seg.append(divisor("02", "Acceso desde el Portal Interno", "Cómo se llega al visor Infraestructura de la ACP",
                               v2, dur=3.5))
            continue
        n += 1
        seg.append(Pantalla(p, n))
    t = Tarjeta(4.0, fondo_navy(False), "fin")
    lg = logo(LOGO_B, 64)
    t.add(lg, (W - lg.width) // 2, 360, 0.1)
    t.add(bloque("Fin de la guía", 70, BLANCO, "b", maxw=1600, align="c"), 160, 480, 0.3)
    t.add(bloque("Bóveda de planos · Búsqueda de planos", 30, CELESTE, maxw=1600, align="c"), 160, 590, 0.5)
    seg.append(t)
    return seg


def barra(f, p, oscuro):
    f[1070:1076, :] = (40, 70, 100) if oscuro else (214, 222, 230)
    f[1070:1076, :int(W * p)] = VERDE_M


def main():
    seg = construir()
    total = sum(s.n() for s in seg)
    print("total", round(total / FPS, 1), "s,", len(seg), "segmentos")
    if MODO == "muestras":
        for i, s in enumerate(seg):
            f = s.frame(s.dur - 0.2)
            barra(f, 0.5, not isinstance(s, Pantalla))
            Image.fromarray(f).save(f"{QA}/p{i:02d}.png")
        return
    cmd = [FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
           "-crf", "18", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-c:a", "aac", "-b:a", "64k", "-shortest", "-movflags", "+faststart", SALIDA]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    k, last = 0, None
    for s in seg:
        j = 0
        for f in s.frames():
            if last is not None and j < 9:
                a = (j + 1) / 10
                f = (last.astype(np.float32) * (1 - a) + f.astype(np.float32) * a).astype(np.uint8)
            barra(f, k / total, not isinstance(s, Pantalla))
            enc.stdin.write(f.tobytes())
            prev = f; k += 1; j += 1
        last = prev
    enc.stdin.close(); enc.wait()
    print("listo", SALIDA, round(os.path.getsize(SALIDA) / 1e6, 1), "MB")


main()
