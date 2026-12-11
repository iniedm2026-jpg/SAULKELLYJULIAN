"""Lista de verificación predeterminada e implementación de cada tipo de verificación."""
from __future__ import annotations

import re
from pathlib import Path

import cv2

from . import extraccion as ex
from . import imagenes, ocr, vision
from .documento import _texto, normalizar
from .modelos import PRIORIDAD_V1, RESULTADO_V1, Hallazgo

# ------------------------------------------------------------------ catálogo
LISTA_PREDETERMINADA = {
    "nombre": "Verificación general de planos",
    "descripcion": "Control de calidad preliminar: rótulo, sellos y firmas, revisiones, consistencia, capas, listas y formato.",
    "criterios": [
        ("ROT-01", "rotulo_presente", "Rótulo", "El plano tiene un rótulo (cuadro de títulos) identificable.", "Crítico", {}),
        ("ROT-02", "campo_rotulo", "Rótulo", "El rótulo indica el número de plano.", "Mayor", {"campo": "numero_plano"}),
        ("ROT-03", "campo_rotulo", "Rótulo", "El rótulo indica el título del plano.", "Menor", {"campo": "titulo"}),
        ("ROT-04", "campo_rotulo", "Rótulo", "El rótulo indica la escala (o «Sin escala» / «Indicada»).", "Menor", {"campo": "escala"}),
        ("ROT-05", "campo_rotulo", "Rótulo", "El rótulo indica la fecha.", "Menor", {"campo": "fecha"}),
        ("ROT-06", "campo_rotulo", "Rótulo", "El rótulo indica la revisión vigente.", "Mayor", {"campo": "revision"}),
        ("ROT-07", "campo_rotulo", "Rótulo", "La casilla «Dibujado por» está completa.", "Menor", {"campo": "dibujado"}),
        ("ROT-08", "campo_rotulo", "Rótulo", "La casilla «Revisado por» está completa.", "Mayor", {"campo": "revisado"}),
        ("ROT-09", "campo_rotulo", "Rótulo", "La casilla «Aprobado por» está completa.", "Mayor", {"campo": "aprobado"}),
        ("ROT-10", "campo_rotulo", "Rótulo", "El rótulo indica el proyecto.", "Menor", {"campo": "proyecto"}),
        ("ROT-11", "campo_rotulo", "Rótulo", "El rótulo indica el número de hoja (Hoja x de y).", "Informativo", {"campo": "hoja"}),
        ("SEL-01", "sello", "Sellos y firmas", "El plano presenta sello profesional.", "Mayor", {"requerido": True}),
        ("SEL-02", "firmas", "Sellos y firmas", "Las casillas de revisión y aprobación presentan firma o rúbrica.", "Mayor",
         {"campos": ["revisado", "aprobado"], "umbral_tinta": 0.012}),
        ("REV-01", "bloque_revisiones", "Bloque de revisiones", "El plano tiene bloque o tabla de revisiones.", "Mayor", {}),
        ("REV-02", "revisiones_completas", "Bloque de revisiones", "Cada revisión registrada tiene fecha y descripción.", "Menor", {}),
        ("CON-01", "revision_consistente", "Consistencia",
         "La revisión coincide entre el rótulo, el bloque de revisiones, el nombre del archivo y la revisión declarada.", "Mayor", {}),
        ("CON-02", "numero_consistente", "Consistencia",
         "El número de plano coincide con el declarado y con el nombre del archivo.", "Menor", {"comparar_archivo": True}),
        ("CON-03", "hojas_consistentes", "Consistencia",
         "Las hojas del juego son coherentes entre sí (proyecto, tamaño y numeración de hojas).", "Menor", {}),
        ("CAP-01", "capas", "Capas y objetos",
         "Capas: sin objetos en capas no permitidas, sin capas ocultas con contenido y nombres según patrón.", "Menor",
         {"capas_no_permitidas": ["DEFPOINTS"], "objetos_en_capa_0": True, "patron_nombre": ""}),
        ("CAP-02", "atributos_dxf", "Capas y objetos", "Los atributos del bloque de rótulo (DXF) están completos.", "Mayor", {}),
        ("CAP-03", "referencias_externas", "Capas y objetos", "El DXF no depende de referencias externas sin consolidar.", "Informativo", {}),
        ("LIS-01", "palabras_clave", "Listas y notas", "El juego de planos incluye notas generales.", "Menor",
         {"patrones": [r"\bNOTAS?\s+GENERALES\b", r"\bGENERAL\s+NOTES\b", r"^NOTAS?\s*:?$"], "alcance": "documento"}),
        ("LIS-02", "palabras_clave", "Listas y notas", "El juego de planos incluye leyenda o simbología.", "Informativo",
         {"patrones": [r"\bLEYENDA\b", r"\bSIMBOLOGIA\b", r"\bLEGEND\b", r"\bSIMBOLOS\b"], "alcance": "documento"}),
        ("LIS-03", "lista_planos", "Listas y notas",
         "La lista o índice de planos coincide con las hojas incluidas en el juego.", "Mayor",
         {"patrones_encabezado": [r"\bLISTA\s+DE\s+(PLANOS|HOJAS|LAMINAS)\b", r"\bINDICE\s+DE\s+(PLANOS|HOJAS|LAMINAS)\b",
                                  r"\bDRAWING\s+(LIST|INDEX)\b"]}),
        ("FOR-01", "formato_hoja", "Formato", "El tamaño de la hoja corresponde a un formato estándar (ISO A / ANSI / ARCH).", "Menor",
         {"tolerancia_mm": 6}),
        ("FOR-02", "marco", "Formato", "La hoja tiene marco o recuadro de dibujo.", "Menor", {}),
        ("FOR-03", "texto_minimo", "Formato", "La altura del texto es legible a la escala de impresión.", "Menor",
         {"altura_minima_mm": 1.8, "max_ejemplos": 5}),
        ("FOR-04", "texto_prohibido", "Contenido",
         "El plano no contiene marcas de borrador, texto pendiente o de relleno.", "Mayor",
         {"patrones": [r"\bBORRADOR\b", r"\bDRAFT\b", r"\bNO\s+PARA\s+CONSTRUCCION\b", r"\bNOT\s+FOR\s+CONSTRUCTION\b",
                       r"\bPOR\s+DEFINIR\b", r"\bTBD\b", r"\bXXX+\b", r"\?\?\?", r"\bLOREM\b"]}),
        ("FOR-05", "resolucion", "Formato", "Los planos escaneados tienen resolución suficiente para su lectura.", "Menor",
         {"dpi_minimo": 150}),
        ("IA-01", "ia", "Inteligencia artificial",
         "Revisión visual complementaria con IA (solo si está configurada y autorizada en Configuración).", "Menor", {}),
    ],
}

TIPOS = {
    "rotulo_presente": "Detección del rótulo",
    "campo_rotulo": "Campo del rótulo",
    "sello": "Sello profesional",
    "firmas": "Firmas en casillas",
    "bloque_revisiones": "Bloque de revisiones",
    "revisiones_completas": "Revisiones completas",
    "revision_consistente": "Consistencia de revisión",
    "numero_consistente": "Consistencia de número",
    "hojas_consistentes": "Consistencia entre hojas",
    "capas": "Capas",
    "atributos_dxf": "Atributos DXF",
    "referencias_externas": "Referencias externas DXF",
    "palabras_clave": "Palabras clave",
    "lista_planos": "Lista de planos",
    "formato_hoja": "Formato de hoja",
    "marco": "Marco",
    "texto_minimo": "Altura de texto",
    "texto_prohibido": "Texto no permitido",
    "resolucion": "Resolución",
    "ia": "Inteligencia artificial",
}

FORMATOS = {
    "A0": (841, 1189), "A1": (594, 841), "A2": (420, 594), "A3": (297, 420), "A4": (210, 297),
    "ANSI A (Carta)": (216, 279), "ANSI B (Tabloide)": (279, 432), "ANSI C": (432, 559), "ANSI D": (559, 864),
    "ANSI E": (864, 1118), "ARCH A": (229, 305), "ARCH B": (305, 457), "ARCH C": (457, 610), "ARCH D": (610, 914),
    "ARCH E": (914, 1219), "ARCH E1": (762, 1067), "Oficio / Legal": (216, 356),
}


def ubicacion(caja):
    if not caja:
        return "Documento completo"
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    v = "superior" if cy < 0.33 else "central" if cy < 0.66 else "inferior"
    h = "izquierda" if cx < 0.33 else "centro" if cx < 0.66 else "derecha"
    zona = "Zona central" if v == "central" and h == "centro" else f"Zona {v} {h}".replace(" centro", " central")
    return f"{zona} (x {cx:.0%}, y {cy:.0%})"


class Contexto:
    def __init__(self, doc, declarados, config):
        self.doc = doc
        self.declarados = declarados  # numero, revision
        self.config = config
        self._imgs = {}

    def img(self, hoja):
        if hoja.numero not in self._imgs:
            self._imgs[hoja.numero] = vision.ImagenHoja(hoja)
        return self._imgs[hoja.numero]


def _h(crit, resultado, hoja=0, evidencia="", caja=None, recomendacion="", confianza=80, origen="Regla", severidad=None):
    """Hallazgo de la lista general (versión 1) con el vocabulario de la versión 2."""
    prioridad = PRIORIDAD_V1.get(severidad, severidad) or crit.get("prioridad") or PRIORIDAD_V1.get(crit.get("severidad"), "Media")
    certeza = "No verificable" if resultado == "No verificable" else ("Observable" if confianza >= 75 else "Inferencia")
    return Hallazgo(
        criterio_codigo=crit["codigo"], categoria=crit["categoria"], criterio=crit["descripcion"],
        prioridad=prioridad, resultado=RESULTADO_V1.get(resultado, resultado), hoja=hoja, evidencia=evidencia,
        ubicacion=ubicacion(caja) if hoja else "Documento completo", caja=caja, recomendacion=recomendacion,
        confianza=int(max(0, min(100, confianza))), origen=origen, certeza=certeza,
        fundamento=crit.get("fuente", ""), clasificacion=crit.get("clasificacion", ""), nivel=crit.get("nivel", "Automático"),
    )


# ------------------------------------------------------------------ extracción previa por hoja
def preparar_hoja(ctx, hoja, criterios):
    """Detecta marco, rótulo, bloque de revisiones y campos del rótulo; los guarda en la hoja."""
    img = ctx.img(hoja)
    hoja.marco = vision.detectar_marco(img)
    hoja.rotulo, hoja.rotulo_confianza = vision.detectar_rotulo(img, hoja.textos)
    bloque = ex.bloque_revisiones(hoja.textos, hoja)
    hoja.revisiones = bloque["filas"] if bloque else []
    hoja._bloque = bloque
    excluir = []
    if bloque:
        excluir = [t for t in hoja.textos if vision.contiene(bloque["caja"], t.cx, t.cy)]
    parametros_campo = {c["parametros"].get("campo"): c["parametros"] for c in criterios if c["tipo"] == "campo_rotulo"}
    celdas = img.rectangulos()

    def extraer():
        datos = {}
        for clave in ex.CAMPOS:
            campo = ex.extraer_campo(clave, hoja.textos, hoja, hoja.rotulo, parametros_campo.get(clave), excluir, celdas)
            if campo is None and hoja.rotulo:
                campo = ex.extraer_campo(clave, hoja.textos, hoja, None, parametros_campo.get(clave), excluir, celdas)
                if campo:
                    campo["fuera_del_rotulo"] = True
            if campo:
                datos[clave] = campo
        return datos

    datos = extraer()
    if _ocr_ampliado(ctx, hoja, img, datos):
        datos = extraer()
    hoja.datos_rotulo = datos


def _ocr_ampliado(ctx, hoja, img, datos):
    """Segundo pase de OCR, ampliado, sobre las celdas de los campos que quedaron sin valor."""
    faltantes = [(k, c) for k, c in datos.items() if not c["valor"] and not c.get("fuera_del_rotulo")]
    if not faltantes or hoja.texto_vectorial or not ctx.config.get("ocr_activo", True):
        return False
    carpeta = Path(hoja.imagen).parent / f"ampliado_{hoja.numero:03d}"
    carpeta.mkdir(exist_ok=True)
    recortes = []
    for clave, campo in faltantes:
        e = campo["caja_etiqueta"]
        celda = vision.celda_de(img, e, hoja.rotulo)
        if celda is None:
            alto, ancho = e[3] - e[1], e[2] - e[0]
            celda = (max(0.0, e[0] - alto), max(0.0, e[1] - alto * 0.5), min(1.0, e[2] + ancho * 1.5 + alto * 6),
                     min(1.0, e[3] + alto * 4))
        x0, y0, x1, y1 = img.a_px(celda)
        recorte = img.gris[y0:y1, x0:x1]
        if recorte.size == 0:
            continue
        factor = 3 if max(recorte.shape) * 3 < 9000 else 1
        recorte = cv2.resize(recorte, None, fx=factor, fy=factor, interpolation=cv2.INTER_CUBIC)
        recorte = cv2.copyMakeBorder(recorte, 30, 30, 30, 30, cv2.BORDER_CONSTANT, value=255)
        ruta = carpeta / f"{clave}.png"
        imagenes.guardar(ruta, recorte)
        recortes.append((ruta, x0, y0, factor))
    try:
        resultados = ocr.reconocer([r[0] for r in recortes], ctx.config.get("ocr_idioma", "es-MX"))
    except Exception:
        return False
    nuevos = []
    for ruta, x0, y0, factor in recortes:
        for linea in (resultados.get(str(Path(ruta).resolve())) or {}).get("lineas", []):
            lx0, ly0, lx1, ly1 = linea["caja_px"]
            caja = img.a_norm(x0 + (lx0 - 30) / factor, y0 + (ly0 - 30) / factor, x0 + (lx1 - 30) / factor, y0 + (ly1 - 30) / factor)
            altura = (caja[3] - caja[1]) * (hoja.alto_mm or 0)
            t = _texto(linea["texto"], caja, altura, "ocr")
            if t and not any(vision._iou(t.caja, o.caja) > 0.3 for o in hoja.textos + nuevos):
                nuevos.append(t)
    hoja.textos.extend(nuevos)
    return bool(nuevos)


# ------------------------------------------------------------------ verificaciones
def v_rotulo_presente(ctx, crit):
    salida = []
    for hoja in ctx.doc.hojas:
        if hoja.rotulo:
            salida.append(_h(crit, "Cumple", hoja.numero, f"Rótulo identificado ({len(hoja.datos_rotulo)} campos reconocidos).",
                             hoja.rotulo, confianza=hoja.rotulo_confianza, origen="Visión"))
        elif not hoja.textos:
            salida.append(_h(crit, "No verificable", hoja.numero, "La hoja no tiene texto legible (ni vectorial ni por OCR).",
                             recomendacion="Verifique la calidad del archivo o active el OCR.", confianza=40, origen="Visión"))
        else:
            salida.append(_h(crit, "No cumple", hoja.numero, "No se identificó un cuadro de títulos con las etiquetas habituales.",
                             recomendacion="Incluya el rótulo institucional completo en la hoja.", confianza=65, origen="Visión"))
    return salida


def v_campo_rotulo(ctx, crit):
    clave = crit["parametros"].get("campo", "")
    if clave not in ex.CAMPOS:
        return []
    nombre = ex.CAMPOS[clave]["nombre"]
    salida = []
    for hoja in ctx.doc.hojas:
        campo = hoja.datos_rotulo.get(clave)
        if not hoja.textos:
            salida.append(_h(crit, "No verificable", hoja.numero, "Sin texto legible en la hoja.", confianza=30))
        elif campo is None:
            salida.append(_h(crit, "No cumple", hoja.numero, f"No se encontró la etiqueta «{nombre}».", hoja.rotulo,
                             f"Agregue el campo «{nombre}» al rótulo.", 60 if hoja.rotulo else 45))
        elif not campo["valor"]:
            img = ctx.img(hoja)
            celda = vision.celda_de(img, campo["caja_etiqueta"], hoja.rotulo)
            if not hoja.texto_vectorial and celda and vision.densidad_tinta(img, celda, [campo["caja_etiqueta"]]) > 0.004:
                salida.append(_h(crit, "No verificable", hoja.numero,
                                 f"La celda «{campo['etiqueta']}» tiene contenido que el OCR no pudo leer.", celda,
                                 "Verifique visualmente el valor.", 50))
            else:
                salida.append(_h(crit, "No cumple", hoja.numero, f"La etiqueta «{campo['etiqueta']}» no tiene valor legible.",
                                 campo["caja"], f"Complete el campo «{nombre}».", 70))
        else:
            fuera = " (fuera del rótulo detectado)" if campo.get("fuera_del_rotulo") else ""
            salida.append(_h(crit, "Cumple", hoja.numero, f"{nombre}: {campo['valor']}{fuera}", campo["caja"],
                             confianza=85 if not fuera else 65))
    return salida


def v_sello(ctx, crit):
    salida = []
    for hoja in ctx.doc.hojas:
        sellos = vision.detectar_sellos(ctx.img(hoja), hoja.textos, hoja.rotulo)
        if sellos:
            caja, confianza, motivo = sellos[0]
            extra = f" Se detectaron {len(sellos)} posibles sellos." if len(sellos) > 1 else ""
            salida.append(_h(crit, "Cumple", hoja.numero, motivo + "." + extra, caja, confianza=confianza, origen="Visión"))
        elif crit["parametros"].get("requerido", True):
            salida.append(_h(crit, "No cumple", hoja.numero, "No se detectó sello circular ni zona de sello con contenido.",
                             hoja.rotulo, "Verifique que el plano emitido lleve el sello del profesional responsable.", 55,
                             origen="Visión"))
    return salida


def v_firmas(ctx, crit):
    umbral = float(crit["parametros"].get("umbral_tinta", 0.012))
    salida = []
    for hoja in ctx.doc.hojas:
        img = ctx.img(hoja)
        for clave in crit["parametros"].get("campos", ["revisado", "aprobado"]):
            campo = hoja.datos_rotulo.get(clave)
            nombre = ex.CAMPOS.get(clave, {}).get("nombre", clave)
            if not campo:
                continue
            celda = vision.celda_de(img, campo["caja_etiqueta"], hoja.rotulo)
            if celda is None:
                e = campo["caja_etiqueta"]
                celda = (e[0], e[1] - (e[3] - e[1]), min(1.0, e[2] + (e[2] - e[0]) * 2.5), min(1.0, e[3] + (e[3] - e[1]) * 2.5))
            excluir = [campo["caja_etiqueta"]]
            if hoja.texto_vectorial:
                excluir += [t.caja for t in hoja.textos if vision.contiene(celda, t.cx, t.cy)]
            tinta = vision.densidad_tinta(img, celda, excluir)
            if tinta >= umbral:
                salida.append(_h(crit, "Cumple", hoja.numero, f"Se observa trazo de firma en «{nombre}» (tinta {tinta:.1%}).",
                                 celda, confianza=60, origen="Visión"))
            else:
                salida.append(_h(crit, "No cumple", hoja.numero, f"No se observa firma o rúbrica en «{nombre}».", celda,
                                 "Confirme si el plano requiere firma en esta etapa.", 55, origen="Visión"))
    return salida


def v_bloque_revisiones(ctx, crit):
    salida = []
    for hoja in ctx.doc.hojas:
        bloque = getattr(hoja, "_bloque", None)
        if bloque:
            revs = ", ".join(f["revision"] for f in bloque["filas"]) or "sin filas legibles"
            salida.append(_h(crit, "Cumple", hoja.numero, f"Bloque de revisiones con {len(bloque['filas'])} fila(s): {revs}.",
                             bloque["caja"], confianza=80))
        elif hoja.textos:
            salida.append(_h(crit, "No cumple", hoja.numero, "No se encontró una tabla con encabezados de revisión y descripción.",
                             hoja.rotulo, "Incluya el bloque de revisiones con número, fecha y descripción.", 60))
    return salida


def v_revisiones_completas(ctx, crit):
    salida = []
    for hoja in ctx.doc.hojas:
        bloque = getattr(hoja, "_bloque", None)
        if not bloque or not bloque["filas"]:
            continue
        incompletas = [f for f in bloque["filas"] if not f["fecha"] or not f["descripcion"]]
        if incompletas:
            detalle = "; ".join(f"Rev. {f['revision']}: " + ", ".join(
                x for x, falta in (("sin fecha", not f["fecha"]), ("sin descripción", not f["descripcion"])) if falta)
                for f in incompletas)
            salida.append(_h(crit, "No cumple", hoja.numero, detalle, vision.union([f["caja"] for f in incompletas]),
                             "Complete la fecha y la descripción de cada revisión.", 70))
        else:
            salida.append(_h(crit, "Cumple", hoja.numero, "Todas las revisiones tienen fecha y descripción.", bloque["caja"]))
    return salida


def _norm_codigo(v):
    return re.sub(r"[^A-Z0-9]", "", normalizar(v or ""))


def v_revision_consistente(ctx, crit):
    salida = []
    declarada = _norm_codigo(ctx.declarados.get("revision"))
    en_archivo = ex.revision_en_nombre(ctx.doc.nombre)
    for hoja in ctx.doc.hojas:
        fuentes = {}
        campo = hoja.datos_rotulo.get("revision")
        if campo and campo["valor"]:
            fuentes["rótulo"] = _norm_codigo(campo["valor"])
        bloque = getattr(hoja, "_bloque", None)
        if bloque and bloque["ultima"]:
            fuentes["bloque de revisiones (última)"] = _norm_codigo(bloque["ultima"])
        if en_archivo:
            fuentes["nombre del archivo"] = en_archivo
        if declarada:
            fuentes["revisión declarada"] = declarada
        if len(fuentes) < 2:
            salida.append(_h(crit, "No verificable", hoja.numero,
                             "No hay suficientes fuentes de revisión para comparar: " + (", ".join(fuentes) or "ninguna") + ".",
                             hoja.rotulo, confianza=50))
            continue
        detalle = "; ".join(f"{k}: {v}" for k, v in fuentes.items())
        caja = vision.union([campo["caja"] if campo else None, bloque["caja"] if bloque else None])
        if len(set(fuentes.values())) == 1:
            salida.append(_h(crit, "Cumple", hoja.numero, f"Revisión coherente ({detalle}).", caja, confianza=85))
        else:
            salida.append(_h(crit, "No cumple", hoja.numero, f"Revisiones distintas ({detalle}).", caja,
                             "Actualice el rótulo, el bloque de revisiones y el nombre del archivo a la misma revisión.", 80))
    return salida


def v_numero_consistente(ctx, crit):
    salida = []
    declarado = _norm_codigo(ctx.declarados.get("numero"))
    nombre = _norm_codigo(ctx.doc.nombre.rsplit(".", 1)[0])
    numeros = {h.numero: _norm_codigo(h.datos_rotulo.get("numero_plano", {}).get("valor")) for h in ctx.doc.hojas}
    for hoja in ctx.doc.hojas:
        numero = numeros[hoja.numero]
        campo = hoja.datos_rotulo.get("numero_plano")
        if not numero:
            continue
        problemas = []
        if declarado and len(ctx.doc.hojas) == 1 and numero != declarado:
            problemas.append(f"no coincide con el número declarado ({ctx.declarados.get('numero')})")
        if crit["parametros"].get("comparar_archivo", True) and len(ctx.doc.hojas) == 1 and numero not in nombre:
            problemas.append(f"no aparece en el nombre del archivo ({ctx.doc.nombre})")
        if problemas:
            salida.append(_h(crit, "No cumple", hoja.numero, f"El número {campo['valor']} " + " y ".join(problemas) + ".",
                             campo["caja"], "Verifique el número de plano y el nombre del archivo.", 75))
        else:
            salida.append(_h(crit, "Cumple", hoja.numero, f"Número de plano {campo['valor']} coherente.", campo["caja"]))
    if len(ctx.doc.hojas) > 1:
        repetidos = {}
        for n, v in numeros.items():
            if v:
                repetidos.setdefault(v, []).append(n)
        for v, hojas in repetidos.items():
            if len(hojas) > 1:
                salida.append(_h(crit, "No cumple", 0, f"El número de plano {v} se repite en las hojas {', '.join(map(str, hojas))}.",
                                 recomendacion="Cada hoja del juego debe tener un número único.", confianza=80))
        if declarado and declarado not in numeros.values():
            salida.append(_h(crit, "No cumple", 0, f"El número declarado {ctx.declarados.get('numero')} no aparece en ninguna hoja.",
                             confianza=70))
    return salida


def v_hojas_consistentes(ctx, crit):
    hojas = ctx.doc.hojas
    salida = []
    if len(hojas) > 1:
        proyectos = {normalizar(h.datos_rotulo["proyecto"]["valor"]) for h in hojas if h.datos_rotulo.get("proyecto", {}).get("valor")}
        if len(proyectos) > 1:
            salida.append(_h(crit, "No cumple", 0, "El proyecto indicado difiere entre hojas: " + " | ".join(sorted(proyectos)) + ".",
                             recomendacion="Unifique el nombre del proyecto en todos los rótulos.", confianza=70))
        tamanos = {(round(h.ancho_mm or 0), round(h.alto_mm or 0)) for h in hojas if h.ancho_mm}
        if len(tamanos) > 1:
            salida.append(_h(crit, "No cumple", 0, "El juego mezcla tamaños de hoja: " +
                             ", ".join(f"{a}×{b} mm" for a, b in sorted(tamanos)) + ".", confianza=90, severidad="Informativo"))
    for hoja in hojas:
        campo = hoja.datos_rotulo.get("hoja")
        if not campo or not campo["valor"]:
            continue
        m = re.match(r"(\d+)\s*(?:DE|/|OF)\s*(\d+)", normalizar(campo["valor"]))
        if not m:
            continue
        x, y = int(m.group(1)), int(m.group(2))
        if x > y:
            salida.append(_h(crit, "No cumple", hoja.numero, f"Numeración de hoja inválida: {campo['valor']}.", campo["caja"], confianza=85))
        elif len(hojas) > 1 and y != len(hojas):
            salida.append(_h(crit, "No cumple", hoja.numero,
                             f"La hoja indica «{campo['valor']}» pero el archivo contiene {len(hojas)} hojas.", campo["caja"],
                             "Verifique si faltan hojas en el juego o si la numeración está desactualizada.", 70))
    if not salida and len(hojas) > 1:
        salida.append(_h(crit, "Cumple", 0, f"{len(hojas)} hojas coherentes entre sí.", confianza=70))
    return salida


def v_capas(ctx, crit):
    capas = ctx.doc.capas
    p = crit["parametros"]
    if ctx.doc.tipo == "imagen":
        return []
    if not capas:
        return [_h(crit, "No verificable", 0, "El archivo no conserva capas (PDF exportado sin capas).",
                   recomendacion="Para verificar capas, exporte el PDF con capas o analice el DXF.", confianza=90,
                   severidad="Informativo")]
    salida = []
    no_permitidas = {normalizar(c) for c in p.get("capas_no_permitidas", [])}
    for capa in capas:
        nombre = capa["nombre"]
        ent = capa.get("entidades")
        if normalizar(nombre) in no_permitidas and (ent is None or ent > 0):
            detalle = f" con {ent} objeto(s)" if ent else ""
            salida.append(_h(crit, "No cumple", 0, f"Capa no permitida «{nombre}»{detalle}.",
                             recomendacion="Mueva los objetos a una capa válida.", confianza=90))
        if (not capa["visible"] or capa["congelada"]) and (ent is None or ent > 0):
            estado = "congelada" if capa["congelada"] else "apagada"
            salida.append(_h(crit, "No cumple", 0, f"Capa «{nombre}» {estado}" + (f" con {ent} objeto(s)" if ent else "") +
                             "; su contenido no se imprimirá.", recomendacion="Confirme si el contenido debe mostrarse.",
                             confianza=80, severidad="Informativo"))
        if p.get("patron_nombre") and nombre not in ("0",) and not re.fullmatch(p["patron_nombre"], nombre):
            salida.append(_h(crit, "No cumple", 0, f"La capa «{nombre}» no sigue el patrón de nombres configurado.",
                             recomendacion="Renombre la capa según la convención del área.", confianza=95))
    if p.get("objetos_en_capa_0", True) and ctx.doc.tipo == "dxf":
        n0 = ctx.doc.info_dxf.get("entidades_por_capa", {}).get("0", 0)
        if n0:
            salida.append(_h(crit, "No cumple", 0, f"Hay {n0} objeto(s) dibujados directamente en la capa 0.",
                             recomendacion="Asigne los objetos a capas por disciplina o elemento.", confianza=95))
    if not salida:
        salida.append(_h(crit, "Cumple", 0, f"{len(capas)} capa(s) revisadas sin observaciones.", confianza=90))
    return salida


def v_atributos_dxf(ctx, crit):
    if ctx.doc.tipo != "dxf":
        return []
    atributos = ctx.doc.info_dxf.get("atributos", [])
    if not atributos:
        return [_h(crit, "No verificable", 0, "El DXF no contiene bloques con atributos (rótulo como texto simple).", confianza=80,
                   severidad="Informativo")]
    vacios = [a for a in atributos if not a["valor"]]
    if vacios:
        return [_h(crit, "No cumple", 0, "Atributos vacíos: " + ", ".join(f"{a['bloque']}.{a['etiqueta']}" for a in vacios[:15]) + ".",
                   recomendacion="Complete los atributos del rótulo.", confianza=95)]
    return [_h(crit, "Cumple", 0, f"{len(atributos)} atributo(s) del rótulo completos.", confianza=95)]


def v_referencias_externas(ctx, crit):
    if ctx.doc.tipo != "dxf":
        return []
    xrefs = ctx.doc.info_dxf.get("xrefs", [])
    if xrefs:
        return [_h(crit, "No cumple", 0, "Referencias externas: " + ", ".join(f"{x['nombre']} ({x['ruta']})" for x in xrefs) + ".",
                   recomendacion="Consolide (bind) las referencias externas antes de emitir el plano.", confianza=95)]
    return [_h(crit, "Cumple", 0, "Sin referencias externas.", confianza=95)]


def v_palabras_clave(ctx, crit):
    patrones = crit["parametros"].get("patrones", [])
    por_documento = crit["parametros"].get("alcance", "documento") == "documento"
    encontrados = []
    for hoja in ctx.doc.hojas:
        for t in hoja.textos:
            if any(re.search(p, t.norm) for p in patrones):
                encontrados.append((hoja, t))
                break
    if por_documento:
        if encontrados:
            hoja, t = encontrados[0]
            return [_h(crit, "Cumple", hoja.numero, f"Encontrado «{t.texto}» en la hoja {hoja.numero}.", t.caja)]
        if not any(h.textos for h in ctx.doc.hojas):
            return [_h(crit, "No verificable", 0, "Sin texto legible.", confianza=30)]
        return [_h(crit, "No cumple", 0, "No se encontró en ninguna hoja.", confianza=60)]
    con = {h.numero for h, _ in encontrados}
    return [_h(crit, "Cumple" if h.numero in con else "No cumple", h.numero,
               "Encontrado." if h.numero in con else "No encontrado en la hoja.", confianza=60) for h in ctx.doc.hojas]


def _patron_forma(valor):
    forma = re.sub(r"[A-Z]", "[A-Z]", re.sub(r"\d", r"\\d", re.escape(valor)))
    return re.sub(r"(\\d)+", r"\\d+", forma)


def v_lista_planos(ctx, crit):
    hojas = ctx.doc.hojas
    numeros = {normalizar(h.datos_rotulo["numero_plano"]["valor"]) for h in hojas if h.datos_rotulo.get("numero_plano", {}).get("valor")}
    if not numeros:
        return []
    patrones_encabezado = crit["parametros"].get("patrones_encabezado", [])
    for hoja in hojas:
        for enc in hoja.textos:
            if not any(re.search(p, enc.norm) for p in patrones_encabezado):
                continue
            formas = {_patron_forma(n) for n in numeros}
            debajo = [t for t in hoja.textos if t.cy > enc.cy and abs(t.caja[0] - enc.caja[0]) < 0.12 and t.cy - enc.cy < 0.6]
            listados = set()
            for t in debajo:
                for f in formas:
                    for m in re.finditer(r"\b" + f + r"\b", t.norm):
                        listados.add(m.group(0))
            if not listados:
                return [_h(crit, "No verificable", hoja.numero, "Se encontró la lista de planos, pero no se reconocieron números en ella.",
                           enc.caja, confianza=50)]
            faltan = sorted(listados - numeros)
            sobran = sorted(numeros - listados)
            salida = []
            if faltan:
                salida.append(_h(crit, "No cumple", hoja.numero, "Planos listados que no están en el archivo: " + ", ".join(faltan) + ".",
                                 enc.caja, "Incluya las hojas faltantes o actualice la lista.", 70))
            if sobran:
                salida.append(_h(crit, "No cumple", hoja.numero, "Hojas del archivo que no aparecen en la lista: " + ", ".join(sobran) + ".",
                                 enc.caja, "Actualice la lista de planos.", 65, severidad="Menor"))
            return salida or [_h(crit, "Cumple", hoja.numero, f"La lista coincide con las {len(numeros)} hojas.", enc.caja)]
    return []


def v_formato_hoja(ctx, crit):
    tol = float(crit["parametros"].get("tolerancia_mm", 6))
    salida = []
    for hoja in ctx.doc.hojas:
        if not hoja.ancho_mm:
            if ctx.doc.tipo == "imagen":
                salida.append(_h(crit, "No verificable", hoja.numero, "La imagen no indica resolución; no se conoce el tamaño real.",
                                 confianza=90, severidad="Informativo"))
            continue
        lados = sorted((hoja.ancho_mm, hoja.alto_mm))
        formato = next((n for n, (a, b) in FORMATOS.items() if abs(lados[0] - a) <= tol and abs(lados[1] - b) <= tol), None)
        texto = f"{hoja.ancho_mm:.0f} × {hoja.alto_mm:.0f} mm"
        if formato:
            salida.append(_h(crit, "Cumple", hoja.numero, f"Formato {formato} ({texto}).", confianza=95))
        else:
            salida.append(_h(crit, "No cumple", hoja.numero, f"Tamaño no estándar: {texto}.",
                             recomendacion="Emita el plano en un formato estándar.", confianza=90))
    return salida


def v_marco(ctx, crit):
    salida = []
    for hoja in ctx.doc.hojas:
        if hoja.marco:
            salida.append(_h(crit, "Cumple", hoja.numero, "Marco de dibujo detectado.", hoja.marco, confianza=85, origen="Visión"))
        else:
            salida.append(_h(crit, "No cumple", hoja.numero, "No se detectó un marco o recuadro que delimite el área de dibujo.",
                             recomendacion="Utilice la plantilla de hoja con marco.", confianza=60, origen="Visión"))
    return salida


def v_texto_minimo(ctx, crit):
    minimo = float(crit["parametros"].get("altura_minima_mm", 1.8))
    salida = []
    for hoja in ctx.doc.hojas:
        medibles = [t for t in hoja.textos if t.origen in ("pdf", "dxf") and t.altura_mm > 0]
        if not medibles:
            continue
        pequenos = [t for t in medibles if t.altura_mm < minimo]
        if pequenos:
            ejemplos = ", ".join(f"«{t.texto[:25]}» ({t.altura_mm:.1f} mm)" for t in pequenos[: int(crit["parametros"].get("max_ejemplos", 5))])
            salida.append(_h(crit, "No cumple", hoja.numero,
                             f"{len(pequenos)} de {len(medibles)} textos miden menos de {minimo} mm de altura: {ejemplos}.",
                             vision.union([t.caja for t in pequenos[:20]]), "Aumente la altura del texto para su impresión.", 85))
        else:
            salida.append(_h(crit, "Cumple", hoja.numero, f"Todos los textos miden al menos {minimo} mm.", confianza=85))
    return salida


def v_texto_prohibido(ctx, crit):
    patrones = crit["parametros"].get("patrones", [])
    salida = []
    for hoja in ctx.doc.hojas:
        for t in hoja.textos:
            m = next((re.search(p, t.norm) for p in patrones if re.search(p, t.norm)), None)
            if m:
                salida.append(_h(crit, "No cumple", hoja.numero, f"Texto «{t.texto[:60]}».", vision.expandir(t.caja, 0.005),
                                 "Elimine o complete el texto antes de emitir el plano.", 85))
    if not salida and any(h.textos for h in ctx.doc.hojas):
        salida.append(_h(crit, "Cumple", 0, "No se encontraron marcas de borrador ni texto pendiente."))
    return salida


def v_resolucion(ctx, crit):
    if ctx.doc.tipo == "dxf":
        return []
    minimo = float(crit["parametros"].get("dpi_minimo", 150))
    salida = []
    for hoja in ctx.doc.hojas:
        if hoja.texto_vectorial or not hoja.ancho_mm:
            continue
        dpi = hoja.ancho_px / (hoja.ancho_mm / 25.4)
        if ctx.doc.tipo == "pdf":
            continue  # la hoja escaneada se renderiza a la resolución configurada
        if dpi < minimo:
            salida.append(_h(crit, "No cumple", hoja.numero, f"Resolución aproximada {dpi:.0f} ppp (mínimo {minimo:.0f}).",
                             recomendacion="Escanee nuevamente con mayor resolución.", confianza=90))
        else:
            salida.append(_h(crit, "Cumple", hoja.numero, f"Resolución aproximada {dpi:.0f} ppp.", confianza=90))
    return salida


VERIFICACIONES = {
    "rotulo_presente": v_rotulo_presente,
    "campo_rotulo": v_campo_rotulo,
    "sello": v_sello,
    "firmas": v_firmas,
    "bloque_revisiones": v_bloque_revisiones,
    "revisiones_completas": v_revisiones_completas,
    "revision_consistente": v_revision_consistente,
    "numero_consistente": v_numero_consistente,
    "hojas_consistentes": v_hojas_consistentes,
    "capas": v_capas,
    "atributos_dxf": v_atributos_dxf,
    "referencias_externas": v_referencias_externas,
    "palabras_clave": v_palabras_clave,
    "lista_planos": v_lista_planos,
    "formato_hoja": v_formato_hoja,
    "marco": v_marco,
    "texto_minimo": v_texto_minimo,
    "texto_prohibido": v_texto_prohibido,
    "resolucion": v_resolucion,
}
