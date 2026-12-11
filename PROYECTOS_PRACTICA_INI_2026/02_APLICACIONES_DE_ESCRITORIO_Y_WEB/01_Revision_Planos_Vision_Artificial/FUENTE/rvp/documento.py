"""Carga de planos (PDF, imágenes, DXF) a hojas renderizadas con su texto posicionado.

Una hoja sin texto vectorial (escaneo, imagen o PDF con el texto dibujado con trazos) se lee con el OCR de Windows:
1. orientación: si el dibujo viene girado dentro de la hoja, la hoja se gira antes de leerla y queda así para todo el
   análisis: imagen, medidas, textos, líneas y círculos (orientacion.py);
2. resolución: un PDF con el texto en trazos se lee dos veces, con la letra a unos 15 y 26 px (el OCR de Windows no lee
   igual el mismo texto a distinto tamaño), y las dos lecturas se combinan por zonas (ocr.combinar). Se le muestra solo
   la tinta con tamaño de letra (imagenes.solo_texto): las rectas inclinadas de una vista isométrica le hacen leer
   inclinado todo lo demás. Un escaneo se lee como siempre, a su resolución y sin limpiar;
3. una imagen de más de 10 000 px por lado se lee en mosaicos con solape (ocr.mosaicos y ocr.unir).
"""
from __future__ import annotations

import re
import tempfile
import time
import unicodedata
from pathlib import Path

import cv2
import fitz  # PyMuPDF
import numpy as np
from PIL import Image, ImageSequence

from . import dxf, fechas, imagenes, ocr, orientacion
from .modelos import Documento, Hoja, Texto

EXT_PDF = {".pdf"}
EXT_IMAGEN = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}
EXT_DXF = {".dxf"}
EXT_IDW = {".idw"}
EXTENSIONES = EXT_PDF | EXT_IMAGEN | EXT_DXF | EXT_IDW
MM_POR_PUNTO = 25.4 / 72
MAX_LADO_OCR = ocr.LADO_MAXIMO  # imagen de la hoja para la segunda lectura (relectura.py)
DPI_OCR = 300  # resolución del OCR de un escaneo (o de un PDF en trazos cuya letra no se pudo medir)
# alto de letra (px) de las dos lecturas de un PDF con el texto en trazos: con letra nítida el OCR de Windows lee más a
# unos 15 px (un ARCH E a 150 ppp) que a 30; a 26 px recupera lo que a 15 se le escapa (cotas cortas, letra fina)
LETRA_OCR = (15, 26)
DPI_MINIMO, DPI_MAXIMO = 100, 900  # una copia reducida (ARCH impreso en carta, letra de 1 mm) se lee a 375 y 650 ppp
PX_OCR_MAXIMO = 160e6  # píxeles de una lectura: un ARCH E a 300 ppp son 135 millones (4 mosaicos)
PNG_RAPIDO = [cv2.IMWRITE_PNG_COMPRESSION, 1]  # imágenes de trabajo grandes: se escriben rápido
HOJAS_POR_TANDA = 6  # hojas sin texto que se orientan y leen juntas (una llamada al OCR por tanda)


def normalizar(texto: str) -> str:
    """Mayúsculas sin tildes ni espacios repetidos; une palabras escritas con letras separadas (D E S C R I P C I Ó N)."""
    t = unicodedata.normalize("NFKD", texto or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("´", "")
    t = t.upper().replace("º", "O").replace("°", "O")
    t = re.sub(r"\s+", " ", t).strip()
    return re.sub(r"\b(?:[A-Z] ){3,}[A-Z]\b", lambda m: m.group(0).replace(" ", ""), t)


# una cota sola que empieza con «0» y decimales («06.35», «2X 025.40 TYP»): con fechas, rótulos o más texto no lo es
COTA_CERO = re.compile(r"(?:\d+\s*[xX]\s+)?0[1-9]\d*\.\d{2,3}(?:\s+(?:TYP|T[IÍ]P|REF|THRU|PASANTE)\.?)?")
NO_COTA = re.compile(r"\b(FECHA|DATE|REV|HOJA|SHEET|PLANO|DWG|DRAWING|ENE|FEB|MAR|ABR|APR|MAY|JUN|JUL|AGO|AUG|SEP|SET|OCT|"
                     r"NOV|DIC|DEC|JAN)\w*", re.I)


def _diametro_ocr(t):
    """El OCR de Windows no conoce «⌀» y lo lee como «0». Un valor no empieza con un cero seguido de otra cifra: con
    tolerancia, medida «a x b» o límites «a/b» ese cero es el símbolo («079.940/79.340», «080±.30», «0130 x 35»). Con
    decimales solos el cero también puede ser parte de una fecha o un código («02.01», «07.2016», «REV 02.01»): ahí se
    toma como símbolo solo en un texto que es una cota sola, con dos o tres decimales, y que no es día y mes."""
    t = re.sub(r"(?<![\w.,/-])0(?=[1-9]\d*(?:\.\d+)?\s*±|[1-9]\d+\s*[xX×]\s*\d|[1-9]\d*\.\d+\s*/\s*\.?\d)", "⌀", t)
    m = COTA_CERO.fullmatch(t.strip())
    if m and not NO_COTA.search(t):
        n = re.search(r"0([1-9]\d*)\.(\d{2,3})", t)
        if not (len(n.group(2)) == 2 and int(n.group(1)) <= 31 and 1 <= int(n.group(2)) <= 12):  # «02.01»: día y mes
            t = re.sub(r"(?<![\w.,/-])0(?=[1-9]\d*\.\d{2,3}\b)", "⌀", t, count=1)
    return t


def corregir_ocr(t: str) -> str:
    """Corrige confusiones típicas del OCR en códigos (E-lOl → E-101, 1 DEI → 1 DE 1)."""
    def codigo(m):
        return m.group(1) + m.group(2).translate(str.maketrans({"l": "1", "I": "1", "|": "1", "O": "0", "o": "0"}))
    t = re.sub(r"\b([A-Z]{1,4}[-_.])([A-Za-z0-9|]{1,8})\b",
               lambda m: codigo(m) if re.search(r"\d", m.group(2)) or re.fullmatch(r"[lIO0o1|]+", m.group(2)) else m.group(0), t)
    # en un código de letras sueltas («A-I-M-1000») el OCR lee la «I» como «1»: entre dos letras es una letra
    t = re.sub(r"(?<![A-Z0-9])([A-Z])-1-(?=[A-Z]-)", r"\1-I-", t)
    t = re.sub(r"(?<=[A-Z])l(?=[A-Z])", "I", t)  # «l» entre mayúsculas es una «I» («G83/ClCFRD»)
    t = _diametro_ocr(t)
    t = re.sub(r'^"(?=\d)', "⌀", t)  # «"85 7/8»: una marca de pulgadas no va delante de un número; es el «⌀»
    # radio con la cifra leída como letra («RI/4», «RI 1/8»): tras la «R» de radio solo sigue un número
    t = re.sub(r"(?<![A-Za-z0-9])R[Il|](?=\s?\d|/\d)", "R1", t)
    # «TYP.» con la «T» y la «Y» juntas se lee «W p.» o «WP.» detrás del valor de una cota («R 1/2 W p.»)
    t = re.sub(r"(?<=[\d\"'.])\s+W\s?[pP]\.?$", " TYP.", t)
    # cota de nivel con el punto decimal perdido: «EL -11 55» (el nivel siempre lleva decimales)
    t = re.sub(r"^(EL\.?\s*[+-]?\d{1,3}) (\d{2,3})$", r"\1.\2", t)
    # decimales con letras parecidas a cifras («1.OOO», «.OIO»): después del punto de un número solo van cifras
    t = re.sub(r"(?<![A-Za-z\d.])(\d*\.)([\dOoIl]{2,4})(?![A-Za-z\d])",
               lambda m: m.group(1) + m.group(2).translate(str.maketrans("OoIl", "0011"))
               if re.search(r"[\dOo]", m.group(2)) and (m.group(1) != "." or re.search(r"\d", m.group(2)) or
                                                          not re.search(r"[A-Za-z]", t[:m.start()][-1:]))
               else m.group(0), t)
    t = re.sub(r"^[Il|]\s?[.,](?=\s+[A-ZÁÉÍÓÚa-z])", "1.", t)  # «I. Limpieza» al comienzo de una nota numerada
    # «De» de un nombre con la «D» leída como «O» y a veces pegado al apellido («E. C. OeAvila»): «Oe» no es palabra
    t = re.sub(r"(?<![A-Za-zÁÉÍÓÚÑáéíóúñ])([Oo])e\s?(?=[A-ZÁÉÍÓÚÑ][a-záéíóúñ])", lambda m: "De " if m.group(1) == "O" else "de ", t)
    # cota doble «68.58mm [2.70]»: el OCR lee el «]» que cierra como «1» («[2.701»); un «[» sin cerrar no se escribe
    t = re.sub(r"\[(\d+\.\d+|\d+)[1lI|](?=\s|$)(?![^\[]*\])", r"[\1]", t)
    # «SCALE: 1.100»: en una escala el OCR lee los dos puntos como un punto (1:n o n:1, sin «:» después)
    t = re.sub(r"\b((?:SCALE|ESCALA)\s*:?\s*)(1)\.(\d{1,3})\b(?![.:\d])|\b((?:SCALE|ESCALA)\s*:?\s*)(\d{1,3})\.(1)\b(?![.:\d])",
               lambda m: f"{m.group(1)}{m.group(2)}:{m.group(3)}" if m.group(1) is not None
               else f"{m.group(4)}{m.group(5)}:{m.group(6)}", t, flags=re.I)
    t = re.sub(r"\b(\d+)\s*DE\s*[Il|](?=\s|$)", r"\1 DE 1", t)
    t = re.sub(r"\b(\d+)\s*DE([Il|])(?=\s|$)", r"\1 DE 1", t)
    # número de plano partido por un espacio de más: «5029-21 8» → «5029-218» (solo si el texto es el número)
    t = re.sub(r"^([A-Z]{0,3}\d{2,5}-\d{1,4})\s(\d{1,3})$", r"\1\2", t)
    # hilos por pulgada de una rosca leídos con letras («0.750-IOUNC»): entre el guion y «UNC» solo van cifras
    t = re.sub(r"(?<=-)([\dIlO|]{1,3})(?=\s?(?:UNC|UNF|UNEF|UNS|NPT)\b)",
               lambda m: m.group(1).translate(str.maketrans("IlO|", "1101")), t)
    if re.search(r"(UNC|UNF|UNEF|NPT)\b", t):  # profundidad de una rosca: el OCR lee «↧» como «V» («2B V3.00»)
        t = re.sub(r"(?<=\d[AB])\s*[Vv]\s*(?=\.?\d)", " ↧", t)
    return fechas.corregir(t)  # «27-480-2024» → «27-Ago-2024», «2O-JUN-2009» → «20-JUN-2009»


def _texto(t, caja, altura_mm, origen, **extra):
    t = re.sub(r"\s+", " ", t or "").strip()
    if origen == "ocr":
        t = corregir_ocr(t)
    if not t:
        return None
    caja = tuple(min(1.0, max(0.0, float(v))) for v in caja)
    return Texto(texto=t, caja=caja, altura_mm=round(altura_mm, 2), origen=origen, norm=normalizar(t), **extra)


def cargar(ruta, carpeta_trabajo, config, progreso=None):
    ruta = Path(ruta)
    carpeta_trabajo = Path(carpeta_trabajo)
    carpeta_trabajo.mkdir(parents=True, exist_ok=True)
    ext = ruta.suffix.lower()
    tipo = "pdf" if ext in EXT_PDF else "dxf" if ext in EXT_DXF else "idw" if ext in EXT_IDW else "imagen"
    doc = Documento(ruta=str(ruta), nombre=ruta.name, tipo=tipo)
    if ext in EXT_PDF:
        _cargar_pdf(doc, ruta, carpeta_trabajo, config, progreso)
    elif ext in EXT_IDW:
        _cargar_idw(doc, ruta, carpeta_trabajo, config, progreso)
    elif ext in EXT_IMAGEN:
        _cargar_imagen(doc, ruta, carpeta_trabajo, config, progreso)
    elif ext in EXT_DXF:
        _cargar_dxf(doc, ruta, carpeta_trabajo, progreso)
    else:
        raise ValueError(f"Formato no admitido: {ext}")
    if not doc.hojas:
        raise ValueError("El archivo no contiene hojas para analizar.")
    return doc


def _avisar(progreso, texto):
    if progreso:
        progreso(texto)


# ------------------------------------------------------------------ PDF
def _render(pagina, numero, carpeta, dpi):
    rect = pagina.rect
    lado = max(rect.width, rect.height) / 72 * dpi
    dpi_hoja = dpi if lado <= 12000 else int(dpi * 12000 / lado)
    pix = pagina.get_pixmap(dpi=dpi_hoja, alpha=False, colorspace=fitz.csGRAY)
    ruta_png = carpeta / f"hoja_{numero:03d}.png"
    pix.save(str(ruta_png))
    return Hoja(numero=numero, ancho_mm=round(rect.width * MM_POR_PUNTO, 1), alto_mm=round(rect.height * MM_POR_PUNTO, 1),
                imagen=str(ruta_png), ancho_px=pix.width, alto_px=pix.height), dpi_hoja


def _cargar_idw(doc, ruta, carpeta, config, progreso):
    """Plano de Inventor: PDF vectorial reconstruido y modelo exacto (textos, vistas, anotaciones)."""
    from . import inventor
    _avisar(progreso, "Leyendo el archivo de Inventor (.idw)")
    ruta_pdf = carpeta / f"{ruta.stem}.pdf"
    modelos, fuentes = inventor.convertir(ruta, ruta_pdf, config)
    doc.fuentes = fuentes
    doc.pdf_generado = str(ruta_pdf)
    pdf = fitz.open(str(ruta_pdf))
    dpi = int(config.get("dpi_render", 150))
    for i, (pagina, modelo) in enumerate(zip(pdf, modelos)):
        _avisar(progreso, f"Dibujando la hoja {i + 1} de {len(modelos)}")
        hoja, _ = _render(pagina, i + 1, carpeta, dpi)
        for t in modelo["textos"]:
            vista = modelo["vistas"][t["vista"]]["nombre"] if t["etiqueta"] and t["vista"] is not None else ""
            texto = _texto(t["texto"], t["caja"], t["altura_mm"], "idw", fuente=t["fuente"], rotacion=t["rotacion"],
                           grupo=t["grupo"], vista=vista, fuera=t.get("fuera", False))
            if texto:
                hoja.textos.append(texto)
        hoja.texto_vectorial = True
        hoja.vistas = modelo["vistas"]
        hoja.anotaciones = modelo["anotaciones"]
        hoja.lineas = modelo["lineas"]
        hoja.circulos = modelo["circulos"]
        doc.advertencias += [f"Hoja {i + 1}: {a}" for a in modelo["avisos"] if not a.startswith("etiqueta sin posición")]
        doc.hojas.append(hoja)
    pdf.close()


def _cargar_pdf(doc, ruta, carpeta, config, progreso):
    pdf = fitz.open(str(ruta))
    if pdf.needs_pass:
        raise ValueError("El PDF está protegido con contraseña.")
    try:
        ocgs = pdf.get_ocgs() or {}
    except Exception:
        ocgs = {}
    doc.capas = [{"nombre": v.get("name", ""), "visible": bool(v.get("on", True)), "congelada": False,
                  "entidades": None, "origen": "PDF"} for v in ocgs.values()]
    max_hojas = int(config.get("max_hojas", 60))
    if pdf.page_count > max_hojas:
        doc.advertencias.append(f"El PDF tiene {pdf.page_count} hojas; se analizaron las primeras {max_hojas}.")
    dpi = int(config.get("dpi_render", 150))
    sin_texto = []  # (hoja, número de página, dpi de la imagen, escaneo): OCR con el PDF abierto
    con_texto = []  # (hoja, número de página, dpi de la imagen): lectura OCR de contraste (contraste.py)
    contrastar = config.get("ocr_activo", True) and config.get("ocr_contraste", True)
    if contrastar:
        ocr.preparar(config.get("ocr_idioma", "es-MX"))  # el motor arranca mientras se leen las hojas
    for i, pagina in enumerate(pdf):
        if i >= max_hojas:
            break
        _avisar(progreso, f"Leyendo hoja {i + 1} de {min(pdf.page_count, max_hojas)}")
        hoja, dpi_hoja = _render(pagina, i + 1, carpeta, dpi)
        hoja.textos = _textos_pdf(pagina)
        escaneo, invisible = _es_escaneo(pagina)
        hoja.texto_vectorial = sum(len(t.texto) for t in hoja.textos) >= 15 and not (escaneo and invisible > 0.5)
        if not hoja.texto_vectorial and config.get("ocr_activo", True):
            ocr.preparar(config.get("ocr_idioma", "es-MX"))  # el motor arranca mientras se leen los trazos
        if hoja.texto_vectorial or not escaneo:  # en un escaneo las líneas salen de la imagen (relectura.py)
            hoja.lineas, hoja.circulos = _trazos_pdf(pagina, sin_capa_texto=not hoja.texto_vectorial)
            if not hoja.texto_vectorial and len(hoja.lineas) < 20:
                hoja.lineas = []  # el PDF dibuja las líneas como rellenos: salen de la imagen, como en un escaneo
        if escaneo and invisible > 0.5:
            hoja.capa_ocr = "pendiente"  # escaneo con capa de texto de otro OCR: se compara con el OCR de Windows
        if not hoja.texto_vectorial and not escaneo:
            # imágenes pegadas en un PDF con el texto en trazos: logotipos, firmas y sellos. Lo que el OCR lea ahí no es
            # texto del dibujo («HYUNDAI» del logotipo, una firma leída como «Fél»): queda anotado para quien lo use
            hoja.lectura["imagenes"] = _imagenes_pdf(pagina)
        if not hoja.texto_vectorial and config.get("ocr_activo", True):
            sin_texto.append((hoja, i, dpi_hoja, escaneo))
        elif hoja.texto_vectorial and contrastar:
            con_texto.append((hoja, i, dpi_hoja))
            hoja.lectura["imagenes_pdf"] = _imagenes_pdf(pagina)  # logotipos y sellos: lo que el OCR lea ahí no es del dibujo
        doc.hojas.append(hoja)
    try:
        for inicio in range(0, len(sin_texto), HOJAS_POR_TANDA):  # por tandas: las imágenes de muchas hojas no caben juntas
            # la lista de dibujo de cada página se interpreta una vez y sirve para todos los renders del OCR
            tanda = [(hoja, pdf[i].get_displaylist(), dpi_hoja, escaneo)
                     for hoja, i, dpi_hoja, escaneo in sin_texto[inicio:inicio + HOJAS_POR_TANDA]]
            _ocr_pdf(tanda, carpeta, config, progreso, doc)
            del tanda
        for inicio in range(0, len(con_texto), HOJAS_POR_TANDA):
            tanda = [(hoja, pdf[i].get_displaylist(), dpi_hoja) for hoja, i, dpi_hoja in con_texto[inicio:inicio + HOJAS_POR_TANDA]]
            _ocr_contraste(tanda, config, progreso, doc)
            del tanda
        for hoja, i, _ in con_texto:
            if hoja.lectura.get("fuente_ocr") in ("capa", "mixta"):
                # el texto impreso está dibujado con trazos (fuentes SHX o una capa que no es la que se imprime): las
                # letras no son líneas del dibujo, como en un PDF con el texto en trazos
                hoja.lineas, hoja.circulos = _trazos_pdf(pdf[i], sin_capa_texto=True)
                if not hoja.texto_vectorial and len(hoja.lineas) < 20:
                    hoja.lineas = []
    finally:
        pdf.close()


def _renderizar(lista, dpi, giro=0):
    """Imagen en gris de una lista de dibujo de PyMuPDF a ``dpi``, girada ``giro`` grados en sentido horario."""
    z = dpi / 72
    return _gris(lista.get_pixmap(matrix=fitz.Matrix(z, z).prerotate(giro), alpha=False, colorspace=fitz.csGRAY))


# una hoja con texto vectorial es «mixta» (parte del texto dibujado con trazos, como las fuentes SHX de AutoCAD) si el OCR
# de contraste lee al menos MINIMO_SIN_CAPA renglones reconocibles donde la capa de texto no tiene nada, y son al menos
# FRACCION_SIN_CAPA de los textos de la capa: se agregan a la lectura. Unos pocos renglones sin capa son el sello de
# impresión de AutoCAD en el margen («FILE: …/5806-A-I-M-3828-55-0.dwg», «PRINT DATE: Nov 08, 2011») y un logotipo: el
# 5806-3828 tiene 14 frente a 331 textos de la capa, y agregarlos confundía los rótulos de las zonas del marco
MINIMO_SIN_CAPA, FRACCION_SIN_CAPA = 8, 0.10
# la capa de texto no corresponde a lo impreso (una fuente sin tabla de caracteres: se imprime bien y se extrae mal) si,
# con al menos COMPARADOS_CAPA textos comparados, menos de esta fracción coincide o se parece con lo que lee el OCR
COMPARADOS_CAPA, ACUERDO_MINIMO = 20, 0.35
GIRO_RECTO = 3  # grados: un texto a menos de esto de 0° o de 90° se lee en la hoja derecha o girada; los demás, recortados
TIRA_SEPARACION = 1.6  # altos de letra entre dos recortes de la tira de textos inclinados
TIRA_ALTO_MAXIMO = 9000  # px de una tira (el OCR de Windows lee hasta 10 000)


def giro_de_lectura(rotacion):
    """«h» (texto derecho), «v» (vertical, de abajo hacia arriba) o «i» (inclinado o de cabeza) según su giro."""
    g = ((rotacion or 0) % 360 + 360) % 360
    if min(g, 360 - g) <= GIRO_RECTO:
        return "h"
    if abs(g - 90) <= GIRO_RECTO:
        return "v"
    return "i"


def _recorte_enderezado(img, t, px_mm):
    """El texto ``t`` (caja normalizada y giro antihorario) recortado de ``img`` y girado hasta quedar derecho, con un
    margen de media letra; None si no cabe en la imagen."""
    alto, ancho = img.shape[:2]
    letra = max(8.0, (t.altura_mm or 2.5) * px_mm)
    x0, y0, x1, y1 = t.caja[0] * ancho, t.caja[1] * alto, t.caja[2] * ancho, t.caja[3] * alto
    m = letra
    a, b, c, d = int(max(0, x0 - m)), int(max(0, y0 - m)), int(min(ancho, x1 + m)), int(min(alto, y1 + m))
    if c - a < 4 or d - b < 4:
        return None
    r = img[b:d, a:c]
    h, w = r.shape[:2]
    # el giro del texto es antihorario como se ve; cv2 gira en sentido antihorario con ángulo positivo: se endereza con
    # el ángulo opuesto (un texto a 90°, de abajo hacia arriba, se gira 90° en sentido horario)
    matriz = cv2.getRotationMatrix2D((w / 2, h / 2), -(t.rotacion or 0), 1.0)
    coseno, seno = abs(matriz[0, 0]), abs(matriz[0, 1])
    nw, nh = int(h * seno + w * coseno) + 2, int(h * coseno + w * seno) + 2
    matriz[0, 2] += nw / 2 - w / 2
    matriz[1, 2] += nh / 2 - h / 2
    derecho = cv2.warpAffine(r, matriz, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=255)
    # solo la franja del renglón: el centro del recorte, con el largo del texto (sin las líneas de cota vecinas)
    largo = max(letra * 2, len(t.texto) * letra * 0.9 + 2 * m)
    cy, cx = nh / 2, nw / 2
    y_a, y_b = int(max(0, cy - letra * 1.1)), int(min(nh, cy + letra * 1.1))
    x_a, x_b = int(max(0, cx - largo / 2)), int(min(nw, cx + largo / 2))
    return derecho[y_a:y_b, x_a:x_b]


def _tiras_inclinadas(hoja, img, px_mm, tmp):
    """Tiras (imágenes) con los textos inclinados o de cabeza de la hoja, cada uno recortado y enderezado, uno debajo del
    otro: [{ruta, filas: [(y0, y1, texto)]}]. El OCR de Windows no lee un recorte chico suelto, pero sí una columna de
    ellos."""
    textos = [t for t in hoja.textos if not t.fuera and giro_de_lectura(t.rotacion) == "i" and t.texto.strip()]
    tiras, filas, piezas, y = [], [], [], 0
    letra = int(LETRA_OCR[-1])

    def cerrar():
        if not piezas:
            return
        ancho = max(x.shape[1] for _, x in piezas) + 2 * letra
        lienzo = np.full((y + letra, ancho), 255, np.uint8)
        for y0, x in piezas:
            lienzo[y0:y0 + x.shape[0], letra:letra + x.shape[1]] = x
        ruta = Path(tmp) / f"hoja_{hoja.numero:03d}_ci_{len(tiras):02d}.png"
        imagenes.guardar(ruta, lienzo, parametros=PNG_RAPIDO)
        tiras.append({"ruta": str(ruta), "filas": list(filas)})
    for t in textos:
        r = _recorte_enderezado(img, t, px_mm)
        if r is None or not r.size:
            continue
        if y + r.shape[0] + letra > TIRA_ALTO_MAXIMO:
            cerrar()
            filas, piezas, y = [], [], 0
        y += int(letra * TIRA_SEPARACION)
        piezas.append((y, r))
        filas.append((y, y + r.shape[0], t))
        y += r.shape[0]
    cerrar()
    return tiras


def _ocr_contraste(tanda, config, progreso, doc):
    """Lectura OCR de contraste de hojas con texto vectorial (contraste.py): la hoja impresa leída con el OCR de Windows
    como si fuera un PDF con el texto en trazos (solo la tinta del tamaño de una letra, a los dos tamaños de LETRA_OCR);
    para los textos verticales (cotas giradas 90°), la primera lectura girada 90° en sentido horario, y los textos
    inclinados o de cabeza (cotas de AutoCAD alineadas con su línea de cota) recortados uno por uno, enderezados y leídos
    en una tira. Queda en hoja.ocr_contraste: no reemplaza al texto del PDF; sirve para comparar cada dato con lo que se
    ve impreso y para leer lo que no está en la capa de texto."""
    inicio = time.time()
    idioma = config.get("ocr_idioma", "es-MX")
    _avisar(progreso, f"Lectura OCR de contraste de {len(tanda)} hoja(s) con texto vectorial")
    with tempfile.TemporaryDirectory(prefix="rvp_contraste_") as tmp:
        planes = []
        for hoja, lista, dpi_hoja in tanda:
            gris = imagenes.leer(hoja.imagen)
            dpis = _resoluciones_ocr(hoja, gris, dpi_hoja, False)
            lecturas, vertical, tiras = [], None, []
            for n, dpi in enumerate(dpis):
                img = gris if dpi == dpi_hoja else _renderizar(lista, dpi)
                limpia = imagenes.solo_texto(img, dpi / 25.4)
                del img
                lecturas.append(_lectura(hoja, limpia, Path(tmp), f"c{n}"))
                if n == 0:  # los textos verticales se leen en la hoja girada (la letra de abajo hacia arriba queda derecha)
                    vertical = _lectura(hoja, orientacion.girar(limpia, 90), Path(tmp), "cv")
                if n == len(dpis) - 1:  # los inclinados, recortados de la lectura con la letra más grande
                    tiras = _tiras_inclinadas(hoja, limpia, dpi / 25.4, tmp)
                del limpia
            del gris
            planes.append((hoja, lecturas, vertical, tiras, lista, dpis))
        rutas = [r for _, lecturas, vertical, *_ in planes for lectura in lecturas + [vertical] for r in lectura["rutas"]]
        rutas += [x["ruta"] for _, _, _, tiras, *_ in planes for x in tiras]
        try:
            resultados = ocr.reconocer(rutas, idioma, tiempo_espera=max(600, 20 * len(rutas)))
        except Exception as exc:  # sin contraste el análisis sigue con el texto del PDF
            doc.advertencias.append(f"No fue posible hacer la lectura OCR de contraste: {exc}")
            return
    for hoja, lecturas, vertical, tiras, lista, dpis in planes:
        ref = lecturas[0]
        ancho_img, alto_img = ref["ancho"], ref["alto"]
        leidas = []
        for lectura in lecturas:
            partes = [resultados.get(str(Path(r).resolve())) for r in lectura["rutas"]]
            if any(partes):
                leidas.append((ocr.unir([(rect, (x or {}).get("lineas", [])) for rect, x in zip(lectura["rects"], partes)],
                                        lectura["ancho"], lectura["alto"]), ancho_img / lectura["ancho"]))
        textos = []
        if leidas:
            for linea in ocr.renglones(ocr.combinar(leidas), separadas=_raya_entre(hoja, ancho_img)):
                x0, y0, x1, y1 = linea["caja_px"]
                palabras = [(w["texto"], (w["caja_px"][0] / ancho_img, w["caja_px"][1] / alto_img,
                                          w["caja_px"][2] / ancho_img, w["caja_px"][3] / alto_img)) for w in linea.get("palabras") or []]
                t = _texto(linea["texto"], (x0 / ancho_img, y0 / alto_img, x1 / ancho_img, y1 / alto_img),
                           (y1 - y0) / alto_img * (hoja.alto_mm or 0), "ocr", palabras=palabras)
                if t:
                    textos.append(t)
        partes = [resultados.get(str(Path(r).resolve())) for r in vertical["rutas"]]
        if any(partes):
            # la hoja girada 90° en sentido horario mide alto × ancho: (x, y) girado → (y, alto - x) en la hoja derecha
            for linea in ocr.unir([(rect, (x or {}).get("lineas", [])) for rect, x in zip(vertical["rects"], partes)],
                                  vertical["ancho"], vertical["alto"]):
                def derecha(c):
                    return (c[1] / ancho_img, (alto_img - c[2]) / alto_img, c[3] / ancho_img, (alto_img - c[0]) / alto_img)
                a, b, c, d = linea["caja_px"]
                t = _texto(linea["texto"], derecha(linea["caja_px"]), (d - b) / ancho_img * (hoja.ancho_mm or 0), "ocr",
                           rotacion=90, palabras=[(w["texto"], derecha(w["caja_px"])) for w in linea.get("palabras") or []])
                if t:
                    textos.append(t)
        for tira in tiras:  # cada renglón leído en la tira es del texto inclinado cuyo recorte ocupa esa altura
            leido = {}
            for linea in (resultados.get(str(Path(tira["ruta"]).resolve())) or {}).get("lineas", []):
                cy = (linea["caja_px"][1] + linea["caja_px"][3]) / 2
                fila = next((f for f in tira["filas"] if f[0] - 4 <= cy <= f[1] + 4), None)
                if fila:
                    leido.setdefault(id(fila[2]), [fila[2], []])[1].append(linea["texto"])
            for t_pdf, renglones in leido.values():
                t = _texto(" ".join(renglones), t_pdf.caja, t_pdf.altura_mm, "ocr", rotacion=t_pdf.rotacion, grupo="inclinado")
                if t:
                    t.palabras = [(t.texto, t_pdf.caja)]
                    textos.append(t)
        hoja.ocr_contraste = textos
        hoja.lectura["ocr_contraste"] = {"ppp": [round(lectura["ancho"] / max(1e-6, hoja.ancho_mm / 25.4)) for lectura in lecturas],
                                         "segundos": round((time.time() - inicio) / len(planes), 1)}
        _completar_con_contraste(hoja, doc, lista, dpis)


def _completar_con_contraste(hoja, doc, lista, dpis):
    """Usa la lectura OCR de contraste donde la capa de texto del PDF no alcanza:
    - capa que no corresponde a lo impreso (casi nada de lo que dice coincide con lo que lee el OCR, y el OCR reconoce más
      palabras): la hoja se lee con el OCR, como un PDF con el texto en trazos;
    - hoja mixta (renglones impresos sin texto en la capa, como las fuentes SHX de AutoCAD): esos renglones se agregan a
      la lectura con origen «ocr» (Inferido (OCR)).
    En los demás PDF no cambia nada: el contraste solo sirve para comparar dato por dato."""
    from . import contraste
    from .ortografia import calidad
    info = hoja.lectura["ocr_contraste"]
    acuerdo = contraste.acuerdo_capa(hoja)
    info["acuerdo"] = acuerdo
    n, bien = acuerdo["comparados"], acuerdo[contraste.COINCIDE] + acuerdo[contraste.PARECIDO]
    if n >= COMPARADOS_CAPA and bien < ACUERDO_MINIMO * n:
        capa, propia = calidad([t.texto for t in hoja.textos]), calidad([t.texto for t in hoja.ocr_contraste])
        if propia > capa:
            hoja.textos = [t for t in hoja.ocr_contraste if t.grupo != "inclinado"] + \
                [t for t in hoja.ocr_contraste if t.grupo == "inclinado"]
            hoja.texto_vectorial = False
            hoja.ocr_contraste = []
            hoja.lectura.update({"fuente_ocr": "capa", "dpi_ocr": info["ppp"]})
            # la imagen grande de la segunda lectura (relectura.py), como en un PDF con el texto en trazos
            _guardar_imagen_ocr(hoja, _renderizar(lista, dpis[-1]), Path(hoja.imagen).parent / f"ocr_{hoja.numero:03d}.png")
            doc.advertencias.append(
                f"Hoja {hoja.numero}: la capa de texto del PDF no corresponde a lo que se ve impreso (de {n} textos, el OCR "
                f"lee igual o parecido solo {bien}); se leyó con OCR, como un PDF con el texto dibujado. Todo lo leído de la "
                "hoja es Inferido (OCR).")
            return
    sin_capa = contraste.texto_sin_capa(hoja)
    info["sin_capa"] = len(sin_capa)
    info["sin_capa_ejemplos"] = [t.texto[:60] for t in sin_capa[:12]]
    if len(sin_capa) >= max(MINIMO_SIN_CAPA, FRACCION_SIN_CAPA * sum(1 for t in hoja.textos if not t.fuera)):
        sin_capa = contraste.texto_sin_capa(hoja, estricto=False)  # ya es mixta: también los textos cortos
        hoja.textos += sin_capa
        info["complemento"] = len(sin_capa)
        # la hoja sigue siendo vectorial (el cajetín y lo demás que está en la capa se leen como en un PDF), pero pasa
        # además por la segunda lectura de los escaneos (relectura.py: números de globos, rótulos de zona y textos cortos
        # que el OCR no lee sueltos), que no toca el texto de la capa. En PDF sintéticos con todo el texto en trazos salvo
        # el cajetín (pruebas/pdf_sinteticos.py), así se leyeron mejor el cajetín, las zonas y los globos que agregando
        # solo los renglones o que leyendo la hoja como escaneo
        hoja.lectura.update({"fuente_ocr": "mixta", "dpi_ocr": info["ppp"]})
        _guardar_imagen_ocr(hoja, _renderizar(lista, dpis[-1]), Path(hoja.imagen).parent / f"ocr_{hoja.numero:03d}.png")
        doc.advertencias.append(
            f"Hoja {hoja.numero}: {len(sin_capa)} renglón(es) impresos no están en la capa de texto del PDF (texto dibujado "
            f"con trazos, como las fuentes SHX de AutoCAD); se leyeron con OCR y se agregaron a la lectura como Inferido "
            f"(OCR). Ejemplos: {'; '.join(t.texto[:40] for t in sin_capa[:3])}.")


def _ocr_pdf(sin_texto, carpeta, config, progreso, doc):
    """Orientación y OCR de las hojas sin texto vectorial de un PDF.

    Un PDF con el texto en trazos se lee a las dos resoluciones de LETRA_OCR, que salen del alto de su letra, y solo con
    la tinta del tamaño de una letra. Un escaneo se lee a su resolución (hasta 300 ppp y 9 800 px de lado) y tal cual.
    La orientación se prueba con recortes de la primera lectura, antes de girarla; las demás se renderizan ya giradas.
    """
    def renderizar(lista, dpi, giro=0):  # prerotate: grados en sentido horario
        z = dpi / 72
        return _gris(lista.get_pixmap(matrix=fitz.Matrix(z, z).prerotate(giro), alpha=False, colorspace=fitz.csGRAY))
    planes, fuentes = [], []
    for hoja, lista, dpi_hoja, escaneo in sin_texto:
        _avisar(progreso, f"Preparando el OCR de la hoja {hoja.numero}")
        gris = imagenes.leer(hoja.imagen)
        dpis = _resoluciones_ocr(hoja, gris, dpi_hoja, escaneo)
        primera = gris if dpis[0] == dpi_hoja else renderizar(lista, dpis[0])
        if not escaneo:
            primera = imagenes.solo_texto(primera, dpis[0] / 25.4)
        hoja.lectura.update({"fuente_ocr": "escaneo" if escaneo else "trazos", "dpi_ocr": dpis})
        planes.append((hoja, lista, escaneo, dpis, primera))
        fuentes.append((primera, dpis[0] / 25.4, _recortador(primera)))
        del gris
    _avisar(progreso, f"Buscando la orientación del dibujo en {len(sin_texto)} hoja(s) sin texto")
    orientaciones = orientacion.detectar(fuentes, config.get("ocr_idioma", "es-MX"))
    del fuentes
    with tempfile.TemporaryDirectory(prefix="rvp_mosaicos_") as tmp:
        pendientes = []
        for i, (giro, _, puntajes) in enumerate(orientaciones):
            (hoja, lista, escaneo, dpis, primera), planes[i] = planes[i], None  # la imagen se libera al terminar la hoja
            _orientar(hoja, giro, doc, puntajes)
            _avisar(progreso, f"Preparando el OCR de la hoja {hoja.numero} ({' y '.join(map(str, dpis))} ppp)")
            primera = orientacion.girar(primera, giro)
            ruta_ocr = carpeta / f"ocr_{hoja.numero:03d}.png"
            if escaneo:  # la imagen de la segunda lectura es la misma que se lee
                _guardar_imagen_ocr(hoja, primera, ruta_ocr)
                lecturas = [_lectura(hoja, primera, Path(tmp), 0, hoja.imagen_ocr)]
            else:
                lecturas = [_lectura(hoja, primera, Path(tmp), 0)]
                # la segunda lectura, y la imagen de relectura.py: la hoja entera, con el dibujo (sin limpiar)
                grande = renderizar(lista, dpis[-1], giro)
                _guardar_imagen_ocr(hoja, grande, ruta_ocr)
                if len(dpis) > 1:
                    lecturas.append(_lectura(hoja, imagenes.solo_texto(grande, dpis[-1] / 25.4), Path(tmp), 1))
                del grande
            pendientes.append({"hoja": hoja, "lecturas": lecturas})
            del primera
        _aplicar_ocr(pendientes, config, progreso, doc)


def _resoluciones_ocr(hoja, gris, dpi_hoja, escaneo):
    """Resoluciones (ppp) de las lecturas OCR de una hoja: una para un escaneo, dos para un PDF con el texto en trazos."""
    ancho_in, alto_in = hoja.ancho_mm / 25.4, hoja.alto_mm / 25.4
    if escaneo:
        # un escaneo no gana nitidez por encima de su resolución, y en el Anexo 34 (ARCH E1 a 300 ppp) el OCR leyó peor
        # los números de las notas a 300 ppp que reducido a una sola imagen: se mantiene la imagen única
        return [min(DPI_OCR, int(MAX_LADO_OCR / max(ancho_in, alto_in)))]
    tope = (PX_OCR_MAXIMO / (ancho_in * alto_in)) ** 0.5
    letra = orientacion.alto_letra_imagen(gris, gris.shape[1] / hoja.ancho_mm)  # px en la imagen de la hoja
    if letra:
        dpis = [min(tope, max(DPI_MINIMO, min(DPI_MAXIMO, dpi_hoja * objetivo / letra))) for objetivo in LETRA_OCR]
    else:  # sin letras suficientes para medir: la hoja y 300 ppp
        dpis = [min(tope, dpi_hoja), min(tope, DPI_OCR)]
    # la primera lectura usa la imagen de la hoja si su letra ya tiene el tamaño buscado (no se renderiza otra vez)
    dpis = [dpi_hoja if abs(d - dpi_hoja) <= 0.1 * dpi_hoja else int(d) for d in dpis]
    return dpis if dpis[1] > 1.2 * dpis[0] else dpis[:1]


def _recortador(img):
    """recortar(x0, y0, x1, y1, zoom) de orientacion.detectar: la región (px de ``img``) ampliada ``zoom`` veces."""
    def recortar(x0, y0, x1, y1, zoom):
        r = img[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)]
        if not r.size or abs(zoom - 1) < 0.02:
            return r
        return cv2.resize(r, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC if zoom > 1 else cv2.INTER_AREA)
    return recortar


def _guardar_imagen_ocr(hoja, gris, ruta):
    """Imagen de la segunda lectura (relectura.py): la hoja girada, hasta 9 800 px de lado."""
    alto, ancho = gris.shape[:2]
    f = min(1.0, MAX_LADO_OCR / max(ancho, alto))
    imagenes.guardar(ruta, gris if f == 1 else cv2.resize(gris, (round(ancho * f), round(alto * f)),
                                                          interpolation=cv2.INTER_AREA), parametros=PNG_RAPIDO)
    hoja.imagen_ocr = str(ruta)


def _lectura(hoja, gris, tmp, n, ruta=None):
    """Mosaicos de una lectura OCR de la hoja: {rects, rutas, ancho, alto} (``ruta``: la imagen ya guardada, si cabe en
    un solo mosaico)."""
    alto, ancho = gris.shape[:2]
    rects = ocr.mosaicos(ancho, alto)
    if len(rects) == 1 and ruta:
        return {"rects": rects, "rutas": [str(ruta)], "ancho": ancho, "alto": alto}
    rutas = []
    for k, (x0, y0, x1, y1) in enumerate(rects):
        r = tmp / f"hoja_{hoja.numero:03d}_{n}_{k:02d}.png"
        imagenes.guardar(r, gris[y0:y1, x0:x1], parametros=PNG_RAPIDO)
        rutas.append(str(r))
    return {"rects": rects, "rutas": rutas, "ancho": ancho, "alto": alto}


def _gris(pix):
    """Pixmap de PyMuPDF en gris a arreglo de numpy."""
    g = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.stride)
    return g[:, :pix.width].copy() if pix.stride != pix.width else g.copy()


def _orientar(hoja, giro, doc, puntajes=None):
    """Deja la hoja con el dibujo derecho (imagen, medidas, textos, líneas y círculos) y anota el giro y lo que el
    OCR reconoció de la muestra en cada orientación."""
    hoja.lectura["orientacion"] = giro
    if puntajes:
        hoja.lectura["orientacion_puntajes"] = {str(g): p for g, p in puntajes.items()}
    if not giro:
        return
    imagenes.guardar(hoja.imagen, orientacion.girar(imagenes.leer(hoja.imagen), giro))
    orientacion.girar_hoja(hoja, giro)
    doc.advertencias.append(f"Hoja {hoja.numero}: el dibujo está girado dentro de la hoja; se leyó girándola {giro}° en "
                            "sentido horario (la imagen y las ubicaciones del informe están en esa orientación).")


def _imagenes_pdf(pagina):
    """Cajas normalizadas (página tal como se ve) de las imágenes incrustadas que no cubren la hoja entera."""
    rect = pagina.rect
    cajas = []
    try:
        info = pagina.get_image_info()
    except Exception:
        return cajas
    for im in info:
        r = fitz.Rect(im["bbox"])
        if pagina.rotation:  # como las líneas: de la página sin girar a la página tal como se ve
            r = r * pagina.rotation_matrix
        r &= rect
        if r.is_empty or abs(r) >= 0.5 * abs(rect):
            continue
        cajas.append((round(r.x0 / rect.width, 5), round(r.y0 / rect.height, 5), round(r.x1 / rect.width, 5),
                      round(r.y1 / rect.height, 5)))
    return cajas


def _es_escaneo(pagina):
    """(la página es una imagen que la cubre casi entera, fracción de caracteres que vienen de otro OCR).

    Un PDF escaneado puede traer texto hecho por otro OCR: invisible (capa de búsqueda) o dibujado con fuentes
    sintéticas sobre el fondo («*Arial-44589», como ClearScan de Acrobat). Ese texto no es vectorial.
    """
    area = abs(pagina.rect) or 1
    # get_image_info() da las cajas sin el /Rotate de la página, como get_drawings(): sin girarlas, un escaneo guardado
    # vertical con /Rotate 90 cubre solo un 70 % de la página tal como se ve y se leería como un PDF con texto en trazos
    m = pagina.rotation_matrix if pagina.rotation else fitz.Identity
    try:
        cubierta = max((abs((fitz.Rect(i["bbox"]) * m) & pagina.rect) for i in pagina.get_image_info()), default=0)
    except Exception:
        cubierta = 0
    de_ocr = total = 0
    try:
        for tramo in pagina.get_texttrace():
            n = len(tramo.get("chars", ()))
            total += n
            if tramo.get("type") == 3 or not tramo.get("opacity", 1) or re.match(r"^\*.+-\d+$", tramo.get("font", "")):
                de_ocr += n
    except Exception:
        pass
    return cubierta >= 0.85 * area, (de_ocr / total if total else 0.0)


def _textos_pdf(pagina):
    """Textos del PDF con la misma división que en el CAD.

    Se parte de los tramos de texto tal como están escritos en el PDF (cada texto de Inventor o AutoCAD es un tramo) y
    se unen solo los que siguen pegados en la misma línea, sin un espacio escrito entre ellos (PDF que escriben letra
    por letra o con ajustes de espaciado). Si el PDF trae un espacio en el borde de un tramo o un tramo de solo espacios,
    son textos distintos. La extracción por líneas de PyMuPDF juntaba textos vecinos de un mismo renglón: «ESCALA: AS
    SHOWN FECHA: 24-JUN-2009», «REV.FECHA» o «DIS./VER.APROB.», y el cajetín perdía sus rótulos.
    """
    try:
        matriz = pagina.rotation_matrix if pagina.rotation else None
        trazas = pagina.get_texttrace()
        mac = _fuentes_orden_mac(trazas)
        tramos = [_tramo(x, matriz, mac) for tr in trazas for x in _partir_tramo(tr)]
    except Exception:
        return _textos_pdf_lineas(pagina)
    if not any(t and not t.get("blanco") for t in tramos):
        return _textos_pdf_lineas(pagina)
    rect = pagina.rect
    grupos, cerrado = [], True
    for t in tramos:
        if t is None:
            continue
        if t.get("blanco"):
            cerrado = True  # un tramo de solo espacios separa dos textos
            continue
        g = grupos[-1] if grupos else None
        if g and not cerrado and not g[-1]["espacio_fin"] and not t["espacio_ini"] and _contiguo(g[-1], t):
            g.append(t)
        else:
            grupos.append([t])
        cerrado = False
    salida = []
    for g in grupos:
        g.sort(key=lambda t: t["u0"])
        texto = g[0]["texto"]
        for a, b in zip(g, g[1:]):
            texto += ("" if b["u0"] - a["u1"] < 0.12 * a["tam"] else " ") + b["texto"]
        x0, y0 = min(t["caja"][0] for t in g), min(t["caja"][1] for t in g)
        x1, y1 = max(t["caja"][2] for t in g), max(t["caja"][3] for t in g)
        tam = max(t["tam"] for t in g)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        fuera = not (rect.x0 <= cx <= rect.x1 and rect.y0 <= cy <= rect.y1)  # escrito fuera del papel: no se imprime
        x = _texto(texto, (x0 / rect.width, y0 / rect.height, x1 / rect.width, y1 / rect.height), tam * MM_POR_PUNTO * 0.72,
                   "pdf", fuente=g[0]["fuente"], rotacion=g[0]["rotacion"], fuera=fuera)
        if x:
            salida.append(x)
    return salida


def _fuentes_orden_mac(trazas):
    """Fuentes con caracteres sin Unicode (U+FFFD) cuyos glifos siguen el orden estándar de Mac.

    AutoCAD incrusta Arial con una tabla de Unicode incompleta: parte de las cifras, puntos, «±» y «°» llegan como
    U+FFFD aunque el número de glifo es el del orden estándar de Mac (glifo = ASCII − 29; 147 = ±, 131 = °). Se decodifican
    solo si los caracteres de la fuente que sí traen Unicode cumplen ese orden (al menos 3 y el 95 %): el texto de otro
    OCR (fuentes «*Arial-44589») y las fuentes con otro orden se dejan como están.
    """
    from .fuentes import glifo_mac
    cuentas = {}
    for tr in trazas:
        chars = tr.get("chars", ())
        if not chars:
            continue
        k = cuentas.setdefault(tr.get("font", ""), [0, 0, 0])
        for c in chars:
            if c[0] == 0xFFFD:
                k[2] += 1
            elif 32 < c[0] < 127:
                k[1] += 1
                k[0] += glifo_mac(c[1]) == c[0]
    return {f for f, (bien, total, raros) in cuentas.items() if raros and total >= 3 and bien >= 0.95 * total}


def _partir_tramo(tr):
    """Trozos de un tramo de get_texttrace que el PDF escribe en lugares distintos de la hoja.

    Otros productores (Microsoft Print to PDF: los planos de ejemplo de la Guía) escriben en un solo tramo textos de
    varios renglones o de celdas y lugares distintos: «FLUJO» / «DE AIRE» en dos renglones salían «FLUJODE AIRE», y las
    letras del marco, «BCD1DCBA4321» con una caja de toda la hoja. Se corta donde el origen del carácter siguiente
    cambia de renglón, retrocede o salta más de dos alturas de letra hacia adelante (más que el avance de una letra y un
    espacio). Se usan los orígenes y no las cajas: las cajas de un texto inclinado se encierran unas a otras. En los PDF
    de AutoCAD e Inventor cada tramo es un texto de un renglón y queda entero."""
    chars = tr.get("chars", ())
    if len(chars) < 2:
        return [tr]
    dx, dy = tr.get("dir", (1, 0))
    norma = (dx * dx + dy * dy) ** 0.5 or 1.0
    dx, dy = dx / norma, dy / norma
    tam = float(tr.get("size") or 0) or 1.0
    trozos, actual, previo = [], [], None
    for c in chars:
        ox, oy = c[2]
        u, v = ox * dx + oy * dy, -ox * dy + oy * dx  # a lo largo del renglón y a través de él
        if previo is not None and (abs(v - previo[1]) > 0.5 * tam or u < previo[0] - 0.2 * tam
                                   or u - previo[0] > 2.0 * tam):
            trozos.append(actual)
            actual = []
        actual.append(c)
        previo = (u, v)
    if not trozos:
        return [tr]
    return [dict(tr, chars=tuple(t)) for t in trozos + [actual]]


def _tramo(tr, matriz=None, mac=()):
    """Tramo de texto del PDF (get_texttrace) con su caja sin los espacios de los extremos.

    mac: fuentes cuyos caracteres sin Unicode (U+FFFD) se leen por el número de glifo (_fuentes_orden_mac).
    """
    if tr.get("font", "") in mac and any(c[0] == 0xFFFD for c in tr.get("chars", ())):
        from .fuentes import glifo_mac
        tr = dict(tr, chars=[((glifo_mac(c[1]) or c[0]),) + tuple(c[1:]) if c[0] == 0xFFFD else c
                             for c in tr["chars"]])
    chars = [c for c in tr.get("chars", ()) if c[3] and c[3][2] > c[3][0]]
    if matriz is not None:  # página girada: coordenadas de la página tal como se ve
        chars = [(c[0], c[1], c[2], tuple(fitz.Rect(c[3]) * matriz)) for c in chars]
    letras = [c for c in chars if chr(c[0]).strip()]
    if not letras:
        return {"blanco": True} if tr.get("chars") else None
    dx, dy = tr.get("dir", (1, 0))
    if matriz is not None:
        dx, dy = dx * matriz.a + dy * matriz.c, dx * matriz.b + dy * matriz.d
    norma = (dx * dx + dy * dy) ** 0.5 or 1.0
    dx, dy = dx / norma, dy / norma

    def u(c):
        b = c[3]
        return [x * dx + y * dy for x in (b[0], b[2]) for y in (b[1], b[3])]

    def v(c):
        b = c[3]
        return (-(b[0] + b[2]) / 2 * dy + (b[1] + b[3]) / 2 * dx)
    crudo = "".join(chr(c[0]) for c in tr.get("chars", ()))
    texto = crudo.strip()
    if "AIGDT" in tr.get("font", "").upper():  # símbolos GD&T con los códigos ASCII de la fuente («n» = ⌀, «`» = ±)
        from .fuentes import a_unicode_aigdt
        texto = a_unicode_aigdt(texto)
    tam = float(tr.get("size") or 0) or max(c[3][3] - c[3][1] for c in letras)
    return {"texto": texto, "tam": tam, "espacio_ini": crudo[:1].isspace(), "espacio_fin": crudo[-1:].isspace(), "fuente": re.sub(r"^[A-Z]{6}\+", "", tr.get("font", "")),
            "rotacion": round(-float(np.degrees(np.arctan2(dy, dx))), 1) % 360, "dir": (round(dx, 3), round(dy, 3)),
            "u0": min(min(u(c)) for c in letras), "u1": max(max(u(c)) for c in letras),
            "v": sum(v(c) for c in letras) / len(letras),
            "caja": (min(c[3][0] for c in letras), min(c[3][1] for c in letras),
                     max(c[3][2] for c in letras), max(c[3][3] for c in letras))}


def _contiguo(a, b):
    """b sigue a a en la misma línea a no más de un espacio (mismo tamaño y dirección)."""
    if a["dir"] != b["dir"] or abs(a["tam"] - b["tam"]) > 0.15 * max(a["tam"], b["tam"]):
        return False
    if abs(a["v"] - b["v"]) > 0.25 * a["tam"]:
        return False
    return -0.2 * a["tam"] <= b["u0"] - a["u1"] <= 0.3 * a["tam"]  # un espacio de Arial mide 0,28 em


def _textos_pdf_lineas(pagina):
    salida = []
    rect = pagina.rect
    matriz = pagina.rotation_matrix
    datos = pagina.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE | fitz.TEXT_MEDIABOX_CLIP)
    for bloque in datos.get("blocks", []):
        for linea in bloque.get("lines", []):
            grupos, actual, ultimo = [], [], None
            for span in linea.get("spans", []):
                if not span.get("text", "").strip():
                    continue
                caja = fitz.Rect(span["bbox"]) * matriz
                if ultimo is not None and abs(caja.x0 - ultimo.x1) > span["size"] * 2.5:
                    grupos.append(actual)
                    actual = []
                actual.append((span, caja))
                ultimo = caja
            if actual:
                grupos.append(actual)
            for g in grupos:
                caja = fitz.Rect(g[0][1])
                for _, c in g[1:]:
                    caja |= c
                texto = "".join(s["text"] for s, _ in g)
                tam = max(s["size"] for s, _ in g)
                fuente = re.sub(r"^[A-Z]{6}\+", "", g[0][0].get("font", ""))
                dx, dy = linea.get("dir", (1, 0))
                rotacion = round(-float(np.degrees(np.arctan2(dy, dx))), 1) % 360
                t = _texto(texto, (caja.x0 / rect.width, caja.y0 / rect.height, caja.x1 / rect.width,
                                   caja.y1 / rect.height), tam * MM_POR_PUNTO * 0.72, "pdf", fuente=fuente, rotacion=rotacion)
                if t:
                    salida.append(t)
    return salida


def _trazos_pdf(pagina, maximo=250000, sin_capa_texto=False):
    """Segmentos rectos y círculos del contenido vectorial (marcos, tablas y símbolos), normalizados en la página tal
    como se ve. get_drawings() da las coordenadas sin el /Rotate de la página (planos de AutoCAD con /Rotate 270): se
    giran como el texto, o las líneas quedarían en otro lugar de la hoja.

    ``sin_capa_texto``: PDF con el texto dibujado (Acrobat Distiller, «Microsoft Print to PDF»). Ahí cada letra es un
    relleno con decenas de tramos (un ARCH E trae 50 000 a 70 000): los rellenos y los tramos de menos de 1 mm (curvas
    aproximadas con rectas) se dejan fuera, o las tablas verían columnas en los trazos de las letras. Los círculos se
    buscan también entre los arcos de un trazo mixto: el globo partido viene en un solo trazo con sus dos medios
    círculos, la raya del medio y la línea de referencia."""
    lineas, circulos = [], []
    W, H = pagina.rect.width, pagina.rect.height
    m = pagina.rotation_matrix if pagina.rotation else None
    minimo = 1.0 / MM_POR_PUNTO if sin_capa_texto else 0.0  # 1 mm en puntos

    def punto(x, y):
        if m is None:
            return x / W, y / H
        q = fitz.Point(x, y) * m
        return q.x / W, q.y / H

    try:
        dibujos = pagina.get_drawings()
    except Exception:
        return lineas, circulos
    for d in dibujos:
        items = d.get("items", [])
        if sin_capa_texto and d.get("type") == "f":
            continue  # relleno: letras dibujadas y puntas de flecha, no líneas del dibujo
        curvas = [it for it in items if it[0] == "c"]
        if len(curvas) >= 4 and len(curvas) == len(items):
            r = d["rect"] * m if m is not None else d["rect"]
            if r.width > 0 and abs(r.width - r.height) <= 0.06 * max(r.width, r.height):
                circulos.append(((r.x0 + r.x1) / 2 / W, (r.y0 + r.y1) / 2 / H, r.width / 2 / W, "", ""))
                continue
        if sin_capa_texto and len(curvas) >= 2:
            for cx, cy, radio in _circulos_de_arcos(curvas):
                circulos.append(punto(cx, cy) + (radio / W, "", ""))
        for it in items:
            if it[0] == "l":
                a, b = it[1], it[2]
                if minimo and abs(b - a) < minimo:
                    continue
                lineas.append(punto(a.x, a.y) + punto(b.x, b.y) + ("", ""))
            elif it[0] == "re":
                r = it[1]
                for a, b in (((r.x0, r.y0), (r.x1, r.y0)), ((r.x1, r.y0), (r.x1, r.y1)),
                             ((r.x1, r.y1), (r.x0, r.y1)), ((r.x0, r.y1), (r.x0, r.y0))):
                    lineas.append(punto(*a) + punto(*b) + ("", ""))
            elif it[0] == "qu":  # cuadrilátero cerrado (p. ej. el cono del símbolo de proyección)
                q = it[1]
                for a, b in ((q.ul, q.ur), (q.ur, q.lr), (q.lr, q.ll), (q.ll, q.ul)):
                    lineas.append(punto(a.x, a.y) + punto(b.x, b.y) + ("", ""))
        if len(lineas) > maximo:
            break
    return lineas, circulos


def _circulos_de_arcos(curvas, tolerancia=0.04):
    """Círculos (cx, cy, radio) en puntos que forman los arcos de Bézier de un trazo: arcos sobre una misma
    circunferencia que juntos dan casi la vuelta entera (dos medios círculos, cuatro cuartos...)."""
    import math

    def bezier(p0, p1, p2, p3, t):
        u = 1 - t
        return p0 * (u * u * u) + p1 * (3 * u * u * t) + p2 * (3 * u * t * t) + p3 * (t * t * t)

    arcos = []  # (cx, cy, r, ángulo que recorre)
    for it in curvas:
        p0, p1, p2, p3 = it[1], it[2], it[3], it[4]
        a, b, c = p0, bezier(p0, p1, p2, p3, 0.5), p3
        d = 2 * (a.x * (b.y - c.y) + b.x * (c.y - a.y) + c.x * (a.y - b.y))
        if abs(d) < 1e-9:
            continue  # recta
        s_a, s_b, s_c = a.x * a.x + a.y * a.y, b.x * b.x + b.y * b.y, c.x * c.x + c.y * c.y
        ux = (s_a * (b.y - c.y) + s_b * (c.y - a.y) + s_c * (a.y - b.y)) / d
        uy = (s_a * (c.x - b.x) + s_b * (a.x - c.x) + s_c * (b.x - a.x)) / d
        r = math.hypot(a.x - ux, a.y - uy)
        if r < 0.3 / MM_POR_PUNTO:
            continue
        if any(abs(math.hypot(q.x - ux, q.y - uy) - r) > tolerancia * r
               for q in (bezier(p0, p1, p2, p3, 0.25), bezier(p0, p1, p2, p3, 0.75))):
            continue  # no es un arco de circunferencia
        t0, tm, t3 = (math.atan2(q.y - uy, q.x - ux) for q in (a, b, c))
        dos_pi = 2 * math.pi
        directo = (tm - t0) % dos_pi + (t3 - tm) % dos_pi
        inverso = (t0 - tm) % dos_pi + (tm - t3) % dos_pi
        arcos.append((ux, uy, r, min(directo, inverso)))
    salida = []
    usados = set()
    for i, (ux, uy, r, barrido) in enumerate(arcos):
        if i in usados:
            continue
        grupo = [i] + [j for j in range(i + 1, len(arcos)) if j not in usados
                       and math.hypot(arcos[j][0] - ux, arcos[j][1] - uy) <= tolerancia * r
                       and abs(arcos[j][2] - r) <= tolerancia * r]
        if sum(arcos[j][3] for j in grupo) >= 1.8 * math.pi:
            usados.update(grupo)
            salida.append((sum(arcos[j][0] for j in grupo) / len(grupo), sum(arcos[j][1] for j in grupo) / len(grupo),
                           sum(arcos[j][2] for j in grupo) / len(grupo)))
    return salida


def _aplicar_ocr(pendientes, config, progreso, doc):
    """OCR de las hojas: ``pendientes`` [{hoja, lecturas: [{rects, rutas, ancho, alto}]}], con un mosaico por ruta en
    px de la imagen de ancho × alto que se leyó. Con dos lecturas de la misma hoja (dos tamaños de letra) queda, en cada
    zona, la que reconoce más; las cajas se expresan en la primera."""
    if not pendientes:
        return
    _avisar(progreso, f"Aplicando OCR a {len(pendientes)} hoja(s) sin texto vectorial")
    rutas = [r for p in pendientes for lectura in p["lecturas"] for r in lectura["rutas"]]
    try:  # una sola llamada para todas las hojas; el plazo crece con los mosaicos (un ARCH E son 4)
        resultados = ocr.reconocer(rutas, config.get("ocr_idioma", "es-MX"), tiempo_espera=max(600, 20 * len(rutas)))
    except Exception as exc:  # el análisis continúa con verificaciones visuales
        doc.advertencias.append(f"No fue posible aplicar OCR: {exc}")
        return
    for p in pendientes:
        hoja = p["hoja"]
        referencia = p["lecturas"][0]
        ancho_img, alto_img = referencia["ancho"], referencia["alto"]
        lecturas, errores = [], []
        for lectura in p["lecturas"]:
            partes = [resultados.get(str(Path(r).resolve())) for r in lectura["rutas"]]
            errores += [x["error"] for x in partes if x and x.get("error")]
            if any(partes):
                lecturas.append((ocr.unir([(rect, (x or {}).get("lineas", [])) for rect, x in zip(lectura["rects"], partes)],
                                          lectura["ancho"], lectura["alto"]), ancho_img / lectura["ancho"]))
        for error in dict.fromkeys(errores):
            doc.advertencias.append(f"OCR de la hoja {hoja.numero}: {error}")
        if not lecturas:
            continue
        lineas = ocr.renglones(ocr.combinar(lecturas), separadas=_raya_entre(hoja, ancho_img))
        nuevos = []
        for linea in lineas:
            x0, y0, x1, y1 = linea["caja_px"]
            altura_mm = (y1 - y0) / alto_img * hoja.alto_mm if hoja.alto_mm else 0
            t = _texto(linea["texto"], (x0 / ancho_img, y0 / alto_img, x1 / ancho_img, y1 / alto_img), altura_mm, "ocr")
            if t:
                nuevos.append(t)
        if hoja.capa_ocr == "pendiente":
            # el PDF ya traía texto de otro OCR: se conserva la lectura con más palabras reconocibles
            from .ortografia import calidad
            capa, propia = calidad([t.texto for t in hoja.textos]), calidad([t.texto for t in nuevos])
            if capa > propia * 1.1:
                hoja.capa_ocr = "usada"
                for t in hoja.textos:
                    t.origen = "ocr"
                doc.advertencias.append(f"Hoja {hoja.numero}: escaneo con capa de texto propia; se usó esa capa porque reconoce "
                                        f"más palabras que el OCR de Windows ({capa:.0f} contra {propia:.0f}).")
                continue
            hoja.capa_ocr = "descartada"
            hoja.textos = []
            doc.advertencias.append(f"Hoja {hoja.numero}: escaneo con capa de texto propia; se reemplazó por el OCR de Windows, "
                                    f"que reconoce más palabras ({propia:.0f} contra {capa:.0f}).")
        # textos visibles agregados al escaneo (sellos, rótulos de anexo) que el OCR vuelve a leer
        hoja.textos = [x for x in hoja.textos if not any(x.norm == t.norm and _solapan(x.caja, t.caja) for t in nuevos)]
        hoja.textos += nuevos


def _solapan(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def _raya_entre(hoja, ancho_ref):
    """separadas(caja_a, caja_b) para ocr.renglones: hay una raya vertical de tinta entre dos textos de un renglón
    (borde de una celda), mirada en la imagen de la hoja. Las cajas vienen en px de una imagen de ``ancho_ref`` de
    ancho; la imagen se lee solo si hace falta."""
    estado = {}

    def separadas(a, b):
        if "tinta" not in estado:
            try:
                gris = imagenes.leer(hoja.imagen)
            except (OSError, ValueError):
                estado["tinta"] = None
            else:
                estado["tinta"] = cv2.threshold(gris, 0, 1, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
        tinta = estado["tinta"]
        if tinta is None:
            return False
        f = tinta.shape[1] / ancho_ref
        x0, x1 = int(min(a[2], b[0]) * f), int(np.ceil(max(a[2], b[0]) * f))
        y0, y1 = int(max(a[1], b[1]) * f), int(np.ceil(min(a[3], b[3]) * f))
        if x1 <= x0 or y1 - y0 < 2:
            return False
        columnas = tinta[y0:y1, x0:x1 + 1].sum(axis=0)
        return bool(columnas.size) and columnas.max() >= 0.8 * (y1 - y0)
    return separadas


# ------------------------------------------------------------------ Imágenes
def _cargar_imagen(doc, ruta, carpeta, config, progreso):
    con_ocr = []
    if config.get("ocr_activo", True):
        ocr.preparar(config.get("ocr_idioma", "es-MX"))  # el motor arranca mientras se prepara la imagen
    with Image.open(str(ruta)) as img:
        dpi_info = img.info.get("dpi")
        for i, cuadro in enumerate(ImageSequence.Iterator(img)):
            if i >= int(config.get("max_hojas", 60)):
                break
            _avisar(progreso, f"Leyendo imagen {i + 1}")
            gris = cuadro.convert("L")
            ancho, alto = gris.size
            ancho_mm = alto_mm = None
            if dpi_info and dpi_info[0] and float(dpi_info[0]) > 50:
                ancho_mm = round(ancho / float(dpi_info[0]) * 25.4, 1)
                alto_mm = round(alto / float(dpi_info[1] or dpi_info[0]) * 25.4, 1)
            factor = min(1.0, MAX_LADO_OCR / max(ancho, alto))
            if factor < 1:
                gris = gris.resize((int(ancho * factor), int(alto * factor)), Image.LANCZOS)
            ruta_png = carpeta / f"hoja_{i + 1:03d}.png"
            imagenes.guardar(ruta_png, np.array(gris))
            hoja = Hoja(numero=i + 1, ancho_mm=ancho_mm, alto_mm=alto_mm, imagen=str(ruta_png),
                        ancho_px=gris.size[0], alto_px=gris.size[1])
            doc.hojas.append(hoja)
            if config.get("ocr_activo", True):
                con_ocr.append(hoja)
    if not doc.hojas[0].ancho_mm:
        doc.advertencias.append("La imagen no indica su resolución (DPI); el tamaño real de la hoja no es verificable.")
    for inicio in range(0, len(con_ocr), HOJAS_POR_TANDA):
        tanda = con_ocr[inicio:inicio + HOJAS_POR_TANDA]
        fuentes = []
        for hoja in tanda:
            g = imagenes.leer(hoja.imagen)
            px_mm = g.shape[1] / hoja.ancho_mm if hoja.ancho_mm else max(g.shape) / 420.0
            fuentes.append((g, px_mm, _recortador(g)))
        _avisar(progreso, f"Buscando la orientación del dibujo en {len(tanda)} imagen(es)")
        orientaciones = orientacion.detectar(fuentes, config.get("ocr_idioma", "es-MX"))
        del fuentes
        pendientes = []
        for hoja, (giro, _, puntajes) in zip(tanda, orientaciones):
            _orientar(hoja, giro, doc, puntajes)
            hoja.imagen_ocr = hoja.imagen  # un escaneo se lee a su resolución (hasta 9 800 px), como siempre
            hoja.lectura["fuente_ocr"] = "imagen"
            pendientes.append({"hoja": hoja, "lecturas": [{"rects": [(0, 0, hoja.ancho_px, hoja.alto_px)],
                                                            "rutas": [hoja.imagen], "ancho": hoja.ancho_px,
                                                            "alto": hoja.alto_px}]})
        _aplicar_ocr(pendientes, config, progreso, doc)


# ------------------------------------------------------------------ DXF
def _cargar_dxf(doc, ruta, carpeta, progreso):
    _avisar(progreso, "Leyendo DXF")
    datos = dxf.leer(ruta)
    info = dxf.resumen(datos)
    doc.info_dxf = info
    doc.capas = [{"nombre": c["nombre"], "visible": c["visible"], "congelada": c["congelada"],
                  "entidades": info["entidades_por_capa"].get(c["nombre"], 0), "origen": "DXF"}
                 for c in datos["capas"].values()]
    _avisar(progreso, "Dibujando el DXF")
    prims = dxf.primitivas(datos)
    ruta_png = carpeta / "hoja_001.png"
    ancho_px, alto_px, tf, extension = dxf.renderizar(prims, ruta_png)
    en_mm = str(info.get("unidades")) == "4"
    hoja = Hoja(numero=1, ancho_mm=round(extension[0], 1) if extension and en_mm else None,
                alto_mm=round(extension[1], 1) if extension and en_mm else None,
                imagen=str(ruta_png), ancho_px=ancho_px, alto_px=alto_px, texto_vectorial=True)
    if tf:
        ox, oy, escala, alto_img = tf
        for pr in prims:
            if pr[0] != "texto":
                continue
            x, y = pr[2][0]
            px, py = (x - ox) * escala, alto_img - (y - oy) * escala
            alto = max(4.0, pr[4] * escala)
            ancho = alto * 0.62 * len(pr[3])
            t = _texto(pr[3], (px / ancho_px, (py - alto) / alto_px, (px + ancho) / ancho_px, py / alto_px),
                       pr[4] if en_mm else 0, "dxf")
            if t:
                hoja.textos.append(t)
    doc.hojas.append(hoja)
