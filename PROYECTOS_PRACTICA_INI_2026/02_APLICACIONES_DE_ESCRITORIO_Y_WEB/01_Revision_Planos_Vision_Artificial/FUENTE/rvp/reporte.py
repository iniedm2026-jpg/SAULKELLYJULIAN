"""Reportes de revisión en PDF, Excel y Markdown.

El contenido sigue CLAUDE.md §7 y la plantilla 06_resultados/_plantilla/REVISION_PLANTILLA.md del proyecto:
alcance, entrada, método y limitaciones, datos del cajetín, hallazgos (evidencia, consecuencia, fundamento,
corrección, prioridad, certeza, validación), lo que aprende el autor, aciertos, lo no comprobado y la lista aplicada.
El informe no certifica que el plano cumpla: es apoyo para el revisor.
"""
from __future__ import annotations

import hashlib
import html
import io
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import fitz
from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from . import NOMBRE_COMPLETO, VERSION, referencia
from .contraste import datos_comparados, texto_estado
from .cotas import RE_ROSCA
from .extraccion import CAMPOS
from .referencia import PLANO_MODELO, bilingue as _bilingue
from .partes import UNIDADES, clave_natural, globo_en_lista, nombre_simbolo, numero_vista, segun, serie, tipo_vista
from .reglas_dm import fraccion_de_pulgada

COLOR_PRIORIDAD = {"Alta": "#C00000", "Media": "#D9640A", "Baja": "#B38600"}
COLOR_RESULTADO = {"Con hallazgos de prioridad alta": "#C00000", "Con hallazgos": "#B38600", "Sin hallazgos detectados": "#38761D"}
COLOR_LECTURA = {"Leída": "#38761D", "Leída con dudas": "#D9640A", "No encontrada": "#C00000", "No aplica": "#9AA5B1"}
NOTA_PARTES = ("El estado describe la lectura de cada parte, no su cumplimiento: «Leída con dudas» y «No encontrada» indican "
               "dónde conviene mirar el plano con más cuidado, y una parte leída no demuestra que el plano cumpla. Origen: "
               "«Escrito en el plano» (texto del PDF), «Extraído del CAD» (objetos del .idw) o «Inferido» (OCR, visión o "
               "deducción; se confirma en el plano).")
ORIGEN_TEXTO_HOJA = {"vectorial": "Escrito en el plano", "OCR": "Inferido (OCR)", "Inventor (.idw)": "Extraído del CAD"}
NOMBRES_TABLA = {"revisiones": "Tabla de revisiones", "lista_partes": "Lista de partes", "lista_planos": "Lista de planos",
                 "tabla": "Tabla"}
CLAVES_FIJAS = ("item", "revision", "cantidad", "parte", "descripcion", "material", "especificacion", "observaciones")


def filas_partes(a):
    """[(hoja, parte)] de todas las hojas del análisis."""
    return [(n, p) for n, d in (a["datos_rotulo"] or {}).items() for p in d.get("partes", [])]


# ------------------------------------------------------------------ lo leído de cada hoja (también análisis anteriores)
def origen_de(origen, lectura=""):
    """Origen guardado de un dato; en análisis anteriores se deduce de cómo se leyó («texto del PDF», «OCR»)."""
    if origen:
        return origen
    t = (lectura or "").lower()
    if "inventor" in t or ".idw" in t:
        return "Extraído del CAD"
    if "ocr" in t:
        return "Inferido (OCR)"
    if "pdf" in t or "dxf" in t or "vectorial" in t:
        return "Escrito en el plano"
    return ""


def origen_base(d):
    """Origen del texto de la hoja: el guardado o, en análisis anteriores, el de su forma de lectura."""
    return d.get("origen_texto") or ORIGEN_TEXTO_HOJA.get(d.get("texto"), "")


def responsables_de(d, i, r):
    """Responsables de la revisión ``i`` (``r``); un análisis anterior los tiene solo en la fila de la tabla."""
    if r.get("responsables") is not None:
        return list(r["responsables"])
    tabla_rev = next((t for t in d.get("tablas", []) if t.get("tipo") == "revisiones"), None)
    filas = (tabla_rev or {}).get("filas", [])
    return list(filas[i].get("_responsables") or []) if i < len(filas) else []


def columnas_de(t):
    """[(clave, nombre)] de las columnas de una tabla guardada (sin «claves» en análisis anteriores: las de sus filas)."""
    claves = t.get("claves") or []
    nombres = t.get("columnas") or []
    if claves and len(claves) == len(nombres):
        # dos columnas leídas con la misma clave comparten el valor de la fila: se muestran una vez, con los dos nombres
        salida = {}
        for clave, nombre in zip(claves, nombres):
            salida[clave] = f"{salida[clave]} / {nombre}" if clave in salida and nombre not in salida[clave] else \
                salida.get(clave, nombre)
        return list(salida.items())
    vistas = []
    for f in t.get("filas", []):
        vistas += [k for k in f if not str(k).startswith("_") and k not in vistas]
    return [(k, k.replace("_", " ").capitalize()) for k in vistas]


# peso del ancho de cada columna de una tabla leída en el reporte PDF, según lo que suele llevar
PESO_COLUMNA = {"item": 5, "revision": 5, "cantidad": 6, "fecha": 9, "parte": 18, "descripcion": 40, "observaciones": 28,
                "material": 14, "especificacion": 18, "plano": 14, "titulo": 30}


def anchos_tabla(cols):
    """Ancho de cada columna de una tabla leída: el ítem y la cantidad angostos, la descripción y las observaciones
    anchas. Una lista de partes de 30 a 40 filas con descripciones largas ocupa así menos renglones por fila."""
    pesos = [PESO_COLUMNA.get(k, 12) for k, _ in cols]
    total = sum(pesos) or 1
    return [f"{p * 100 / total:.1f}%" for p in pesos]


def otros_datos(t, f):
    """Columnas de una fila que no caben en las columnas comunes (ítem, cantidad, parte, descripción, material)."""
    partes = [f"{nombre}: {f[k]}" for k, nombre in columnas_de(t) if k not in CLAVES_FIJAS and f.get(k)]
    if f.get("_responsables"):
        partes.append("Responsables: " + ", ".join(f["_responsables"]))
    return " · ".join(partes)


def nombre_campo(clave):
    return (CAMPOS.get(clave) or {}).get("nombre") or clave


def orden_campos(campos):
    """Claves del cajetín en el orden de extraccion.CAMPOS (número, título, escala, fecha, revisión, personas…), no en el
    orden en que se leyeron; las que no son de CAMPOS van al final."""
    orden = list(CAMPOS)
    return sorted(campos, key=lambda k: orden.index(k) if k in orden else len(orden))


def campos_cajetin(d):
    """[(clave, valor, todos los valores, origen, cómo)] del cajetín de una hoja."""
    cajetin, base = d.get("cajetin") or {}, origen_base(d)
    salida = []
    campos = d.get("campos") or {}
    for clave in orden_campos(campos):
        valor = campos[clave]
        c = cajetin.get(clave) or {}
        valores = [x for x in (c.get("valores") or []) if x]
        salida.append((clave, valor, valores if len(valores) > 1 else [], c.get("origen") or (base if valor else ""),
                       c.get("como", "")))
    return salida


def filas_revisiones(d):
    """[(revisión, fecha, descripción, responsables, origen)] de una hoja."""
    base = origen_base(d)
    return [(r.get("revision", ""), r.get("fecha", ""), r.get("descripcion", ""), responsables_de(d, i, r),
             r.get("origen") or base) for i, r in enumerate(d.get("revisiones", []))]


def filas_notas(d):
    """[(bloque, número, texto, número de la nota de una subnota o «», origen)]: cada nota seguida de sus subnotas."""
    base, salida = origen_base(d), []
    for n in d.get("notas", []):
        if n.get("fuera"):
            continue
        for i in n.get("items", []):
            salida.append((n.get("titulo", ""), i.get("numero"), i.get("texto", ""), "",
                           i.get("origen") or ("Inferido (deducción)" if i.get("inferido") else base)))
            for s in i.get("subnotas") or []:
                salida.append((n.get("titulo", ""), s.get("numero"), s.get("texto", ""), i.get("numero"), s.get("origen") or base))
    return salida


def datos_vista(v, base=""):
    """Lo que se muestra de una vista guardada: nombre, rótulo tal como se leyó, leyenda, tipo, número de vista o de pieza
    («24C», «6A y 7A»), referencia, escala escrita, su razón («3/4"=1'» → 1:16), escala real del CAD y origen. Sirve para
    análisis anteriores (sin rótulo ni razón: se dice lo que haya)."""
    from .partes import escala_equivalente
    nombre = v.get("nombre", "")
    rotulo = v.get("rotulo") or ""
    if rotulo and normalizar_texto(rotulo) == normalizar_texto(nombre):
        rotulo = ""
    # lo escrito bajo el primer renglón del título (tipo de vista, escala, plano de referencia), tal como se leyó
    debajo = v["debajo"] if "debajo" in v else (rotulo[len(nombre) + 3:] if rotulo.startswith(nombre + " / ") else rotulo)
    escrita = v.get("escala_texto") or ("sin escala" if v.get("sin_escala") else "")
    return {"nombre": nombre, "rotulo": f"Rótulo leído: {rotulo}" if rotulo else "", "debajo": debajo or "",
            "leyenda": f"Leyenda: {v['leyenda']}" if v.get("leyenda") else "", "tipo": tipo_vista(v),
            "identificador": numero_vista(v), "referencia": v.get("referencia") or "",
            "escala_escrita": escrita or "—",
            "nota_escala": "razón deducida de una lectura dudosa del OCR" if v.get("escala_inferida") else "",
            "equivale": v.get("escala_equivalente") or escala_equivalente(v) or "", "escala_real": v.get("escala") or "—",
            "origen": v.get("origen") or base}


def normalizar_texto(t):
    return " ".join(str(t or "").upper().split())


def texto_confianza(confianza):
    if confianza is None or confianza == "":
        return ""
    try:
        confianza = float(confianza)
    except (TypeError, ValueError):
        return str(confianza)
    return f"{confianza * 100:.0f} %" if confianza <= 1 else f"{confianza:.0f} %"


def fila_globo(g):
    """(objeto, número, referencia, origen, confianza) de un globo; los que solo ubicó el detector se dicen así."""
    if g.get("detector"):
        return ("Globo (detector)", g.get("numero") or "(sin número legible)", g.get("referencia") or "",
                g.get("origen") or "", texto_confianza(g.get("confianza")))
    return ("Globo", g.get("numero", ""), g.get("referencia") or "", g.get("origen") or "", "")


def orden_globos(globos):
    """Globos en orden natural de su número («2» < «10» < «24A» < «24B»), los que no tienen número al final."""
    return sorted(globos or [], key=lambda g: (not g.get("numero"), clave_natural(g.get("numero") or "")))


def filas_objetos(d):
    """[(objeto, número o dato, referencia, origen, confianza)]: globos con su referencia (también los que solo ubicó el
    detector, con el número escrito dentro: «24A») en orden natural, y símbolos uno por uno."""
    globos = d.get("globos_lista")
    salida = [fila_globo(g) for g in orden_globos(globos)]
    for s in d.get("simbolos_lista", []):
        nombre = s.get("nombre") or nombre_simbolo(s.get("tipo", ""), 1)
        if s.get("tipo") == "globo" and globos is not None:
            if globo_en_lista(s, globos) or not s.get("caja"):
                continue  # ya está entre los globos, con su número
            # fuera de un ensamble el círculo del detector no se cuenta como globo (válvula, manómetro)
            nombre = "círculo del detector (no se cuenta como globo en este tipo de plano)"
        dato = (f"{s['angulo']} ángulo" if s.get("angulo") else "") if s.get("tipo") == "proyeccion" else s.get("texto") or ""
        salida.append((nombre[:1].upper() + nombre[1:], " ".join(str(dato).split()), "", s.get("origen") or "",
                       texto_confianza(s.get("confianza"))))
    return salida


def filas_objetos_agrupadas(d):
    """[(objeto, número o dato, veces, referencia, origen, confianza)]: las filas de filas_objetos con las iguales juntas
    («Globo 24G ×3»: el mismo ítem señalado en tres vistas). Así los 30 a 40 globos de un ensamble caben en pocas filas
    del reporte; el Excel y la aplicación los traen uno por uno, con su ubicación. La confianza es la menor."""
    def valor(confianza):
        try:
            return float(str(confianza).rstrip(" %"))
        except ValueError:
            return None

    grupos = {}
    for objeto, dato, referencia, origen, confianza in filas_objetos(d):
        clave = (objeto, dato, referencia, origen)
        veces, menor = grupos.get(clave, (0, ""))
        if confianza and (not menor or (valor(confianza) is not None and valor(menor) is not None
                                        and valor(confianza) < valor(menor))):
            menor = confianza
        grupos[clave] = (veces + 1, menor)
    return [(objeto, dato, veces, referencia, origen, menor) for (objeto, dato, referencia, origen), (veces, menor) in grupos.items()]


def lineas_lectura(n, d):
    """Cómo se leyó la hoja: tamaño, origen del texto, unidades con su origen, zonas del marco, orientación y la lectura
    con OCR. Sirve también para análisis anteriores (dice lo que haya)."""
    base = origen_base(d)
    u = d.get("unidades") or ""
    unidades = UNIDADES.get(u, u) if u else "sin determinar"
    origen_u = d.get("unidades_origen") or ""
    # los globos del detector van con los globos, no entre los símbolos («3 globos …; símbolos: 14 globos» confundía)
    simbolos = ", ".join(f"{c} {nombre_simbolo(t, c)}" for t, c in (d.get("simbolos") or {}).items()
                         if t != "globo" or d.get("globos_lista") is None) or "ninguno"
    lineas = [f"Hoja {n}: {d.get('tamano') or 'tamaño no disponible'}; texto {d.get('texto') or '—'}"
              + (f" ({base})" if base else "") + ".",
              f"  Unidades: {unidades}" + (f", {segun(origen_u)}" if origen_u else "")
              + (f" ({d['unidades_lectura']})" if d.get("unidades_lectura") else "") + "."]
    z = d.get("zonas") or {}
    if z.get("letras") or z.get("numeros"):
        lineas.append(f"  Zonas del marco: letras {serie(z.get('letras') or []) or 'ninguna'} y números "
                      f"{serie(z.get('numeros') or []) or 'ninguno'}" + (f" ({z['origen']})" if z.get("origen") else "") + ".")
    elif "zonas" in d:
        lineas.append("  Zonas del marco: no se leyeron rótulos de zona.")
    lectura = d.get("lectura") or {}
    o = d.get("orientacion") or {}
    if o or "orientacion" in lectura:
        giro = o.get("giro", lectura.get("orientacion")) or 0
        lineas.append("  Orientación: " + (f"el dibujo estaba girado; se leyó girando la hoja {giro}° en sentido horario"
                                          if giro else "el dibujo está derecho en la hoja") + " (Inferido: muestras del OCR).")
    detector = [g for g in d.get("globos_lista") or [] if g.get("detector")]
    globos = f"{d.get('globos', 0)} globos" + (f" y {len(detector)} más ubicados por el detector "
                                               f"({sum(1 for g in detector if g.get('numero'))} con su número)" if detector else "")
    lineas.append(f"  Leído: {d.get('cotas', 0)} cotas, {globos}; símbolos: {simbolos}.")
    detalles = []
    if lectura.get("fuente_ocr"):
        detalles.append("OCR de " + {"escaneo": "un escaneo", "trazos": "texto dibujado con trazos", "imagen": "una imagen",
                                     "capa": "la hoja impresa (la capa de texto del PDF no corresponde a lo que se ve)"}
                        .get(lectura["fuente_ocr"], str(lectura["fuente_ocr"])))
    if lectura.get("dpi_ocr"):
        dpis = lectura["dpi_ocr"] if isinstance(lectura["dpi_ocr"], list) else [lectura["dpi_ocr"]]
        detalles.append("a " + " y ".join(str(x) for x in dpis) + " ppp")
    if lectura.get("celdas"):
        detalles.append(f"{lectura['celdas']} celdas" + (f", {lectura['celdas_releidas']} releídas" if lectura.get("celdas_releidas") else ""))
    if lectura.get("textos_girados"):
        detalles.append(f"{lectura['textos_girados']} textos verticales leídos con la hoja girada")
    if lectura.get("imagenes"):
        detalles.append(f"{len(lectura['imagenes'])} imagen(es) pegada(s) en el PDF (logotipos, firmas o sellos): lo leído "
                        "ahí no es texto del dibujo")
    if d.get("capa_ocr"):
        detalles.append(f"capa de texto de otro OCR {d['capa_ocr']}")
    if detalles:
        lineas.append("  Lectura: " + "; ".join(detalles) + ".")
    c = d.get("contraste") or {}
    if c.get("hecho"):
        from .contraste import NOMBRE_PARTE, resumen
        total = c.get("total") or {}
        por_parte = "; ".join(f"{NOMBRE_PARTE.get(p, p)} {resumen(x)}" for p, x in (c.get("partes") or {}).items())
        lineas.append(f"  Lectura OCR de contraste (cada dato del PDF comparado con lo que el OCR lee impreso en su zona): "
                      f"{sum(total.values())} datos, {resumen(total)}" + (f". Por parte: {por_parte}" if por_parte else "") + ".")
        if c.get("complemento"):
            lineas.append(f"  Texto sin capa de texto leído con OCR: {c['complemento']} renglón(es) dibujados con trazos se "
                          "agregaron a la lectura (Inferido (OCR)).")
    elif c.get("motivo"):
        lineas.append(f"  Lectura OCR de contraste: no se hizo ({c['motivo']}).")
    return lineas


COLOR_DATO = {"Correcto": "#38761D", "Revisar": "#C00000", "Con dudas": "#D9640A", "Sin dato": "#6B6B6B",
              "Sin comprobaciones": "#9AA5B1"}
COLOR_OCR = {"Coincide": "#38761D", "Parecido": "#7F4F00", "Difiere": "#C00000", "Sin lectura": "#6B6B6B"}
NOTA_GENERAL = ("Resumen del plano leído, con cada dato en español y en inglés: identificación, quién dibujó, diseñó, "
                "verificó, revisó, presentó y aprobó, el sello y si está firmado, el contenido y el resultado de la revisión. "
                f"El plano modelo de la aplicación es el {PLANO_MODELO}: el punto B-09 compara cada hoja con él.")
NOTA_DATOS = ("Cada dato del cajetín, las fechas y la tolerancia general con lo que se comprobó. «Revisar»: el dato tiene un "
              "problema o no coincide con otro; «Con dudas»: lectura del OCR por confirmar en el plano; «Sin dato»: vacío o no "
              "encontrado.")
NOTA_COTAS = ("Comprobaciones de cada cota: formato del valor y de la tolerancia, símbolos, fracciones de pulgada (E-06, con "
              "el hallazgo que las señala) y, con un .idw, si el valor coincide con la longitud dibujada a la escala de la "
              "vista (dato extraído del CAD; en escaneos no se mide nada).")


def filas_datos(a):
    """[(hoja, dato verificado)] del cajetín, fechas y tolerancia general (verificacion.py)."""
    return [(n, f) for n, d in (a["datos_rotulo"] or {}).items() for f in (d.get("verificacion") or {}).get("datos", [])]


def filas_cotas(a, hallazgos=None):
    """[(hoja, cota verificada)]. Con ``hallazgos``, cada cota en fracciones de pulgada lleva además la comprobación
    «Fracción» del punto E-06 de su hoja (con_fracciones)."""
    filas = [(n, c) for n, d in (a["datos_rotulo"] or {}).items() for c in (d.get("verificacion") or {}).get("cotas", [])]
    return con_fracciones(filas, hallazgos) if hallazgos else filas


ORDEN_ESTADO_COTA = ("Revisar", "Con dudas", "Correcto", "Sin comprobaciones")


def es_fraccion(c):
    """La cota está en fracciones de pulgada como las cuenta el punto E-06 (reglas_dm.v_fracciones): «1 3/4», «R1/4 TYP.»;
    no las notas de agujero, las roscas («1/2-13 UNC») ni un «14/22» (no es una medida en fracciones)."""
    texto = c.get("cota") or ""
    return fraccion_de_pulgada(texto) and c.get("tipo") not in ("Nota de agujero", "Nivel") and not RE_ROSCA.search(texto)


def comprobacion_fraccion(c, h):
    """Comprobación «Fracción» de una cota según el resultado del punto E-06 en su hoja (``h``); None si no corresponde."""
    if not h or not es_fraccion(c):
        return None
    base = {"nombre": "Fracción", "codigo": "E-06"}
    if h["resultado"] == "Cumple" and "fracciones" in (h.get("evidencia") or ""):
        return base | {"estado": "Correcto", "texto": "en fracciones de pulgada, aceptadas: la hoja declara la tolerancia "
                                                      "general de las fracciones (planos históricos)"}
    if h["resultado"] != "Hallazgo":
        return None
    if h.get("validacion") == "Descartado":
        return base | {"estado": "Correcto", "texto": f"en fracciones de pulgada; el hallazgo #{h['numero']} se descartó al "
                                                      "validar" + (f": {h['comentario']}" if h.get("comentario") else "")}
    validacion = {"Confirmado": ", confirmado", "Requiere datos": ", requiere datos"}.get(h.get("validacion"), "")
    return base | {"estado": "Revisar", "texto": "en fracciones de pulgada: ASME Y14.5 usa acotación decimal salvo tamaños "
                                                 f"nominales comerciales (hallazgo #{h['numero']}{validacion})"}


def con_fracciones(cotas, hallazgos):
    """Las cotas [(hoja, cota)] con la comprobación «Fracción» (E-06) en las que están en fracciones de pulgada, y su estado
    con ella: la regla de las fracciones se evalúa sobre la hoja entera («8 de 18 cotas en fracciones») y sin esto la
    pestaña Cotas mostraba «Correcto» o «Sin comprobaciones» en una cota que el hallazgo señala. Se calcula al mostrarla,
    con la validación vigente (un hallazgo descartado deja la fracción aceptada); no cambia lo guardado."""
    por_hoja = {}
    for h in hallazgos or []:
        if h["criterio_codigo"] == "E-06" and h.get("hoja") and h["resultado"] in ("Hallazgo", "Cumple"):
            actual = por_hoja.get(int(h["hoja"]))
            if not actual or (actual["resultado"] != "Hallazgo" and h["resultado"] == "Hallazgo"):
                por_hoja[int(h["hoja"])] = h
    if not por_hoja:
        return cotas
    salida = []
    for n, c in cotas:
        x = comprobacion_fraccion(c, por_hoja.get(int(n)) if str(n).isdigit() else None)
        if x:
            comprobaciones = list(c.get("comprobaciones") or [])
            ocr = next((i for i, y in enumerate(comprobaciones) if y.get("nombre") == "OCR"), len(comprobaciones))
            comprobaciones.insert(ocr, x)  # antes de la lectura OCR, que no es una regla
            estado = min(c["estado"], x["estado"],
                         key=lambda s: ORDEN_ESTADO_COTA.index(s) if s in ORDEN_ESTADO_COTA else len(ORDEN_ESTADO_COTA))
            c = dict(c, comprobaciones=comprobaciones, estado=estado)
        salida.append((n, c))
    return salida


def texto_comprobaciones(f):
    return "; ".join((f"{c['nombre']}: " if c.get("nombre") else "") + c["texto"] for c in f.get("comprobaciones", []))


def resumen_cotas(cotas):
    """«120 cotas: 3 para revisar, …; comparadas con lo dibujado: 80 coinciden, 1 no coincide»."""
    if not cotas:
        return ""
    conteo = Counter(c["estado"] for _, c in cotas)
    dibujo = Counter(c.get("dibujo") for _, c in cotas)
    texto = (f"{len(cotas)} cotas leídas: {conteo['Revisar']} para revisar, {conteo['Con dudas']} con dudas de lectura, "
             f"{conteo['Correcto']} correctas")
    # las que ninguna regla revisa (pies y pulgadas «2'-4"»; fracciones en una hoja sin el punto E-06) también se cuentan
    texto += f" y {conteo['Sin comprobaciones']} sin comprobaciones." if conteo["Sin comprobaciones"] else "."
    if dibujo["coincide"] or dibujo["distinta"]:
        texto += f" Comparadas con lo dibujado: {dibujo['coincide']} coinciden y {dibujo['distinta']} no coinciden."
    return texto


AZUL = "#003E6C"
AVISO = ("Este informe es un apoyo a la revisión: no certifica que el plano cumpla las normas ni aprueba su contenido técnico. "
         "Los hallazgos son pendientes hasta que el revisor los valida. Que una verificación «cumpla» no demuestra que el diseño sea correcto.")
LIMITES = [
    "No se miden cotas sobre el dibujo ni se deducen dimensiones de fabricación de la imagen (ASME Y14.5 §4.1(b)).",
    "No se inventan tolerancias, ajustes, materiales, espesores de pintura ni tamaños de soldadura: se formulan como pregunta.",
    "No se valida la resistencia de soldaduras ni la capacidad del conjunto.",
    "Los puntos «Asistido» requieren juicio del senior; la aplicación solo aporta evidencia.",
    "No se evalúa la estética de cajetines históricos (CLAUDE.md §4).",
]


def e(v):
    return html.escape(str(v if v is not None else ""))


ENVOLVER = '<html><body style="font-family:sans-serif;font-size:9pt;color:#262626;">{}</body></html>'.format


ANCHO_PAGINA = 770  # ancho útil de la página del reporte en puntos (A4 apaisado menos los márgenes de 36 pt)


RELLENO_CELDA = 12  # pt que MuPDF suma al ancho de cada columna (relleno, borde y el corrimiento de la tabla), medido
# las dos columnas del encabezado (datos del archivo y resumen) caben en ANCHO_PAGINA con su relleno y la separación
# de 12 pt entre ellas: con 446 + 324 pt el resumen se salía 39 pt del margen derecho
ANCHO_DATOS = 430
ANCHO_RESUMEN = ANCHO_PAGINA - ANCHO_DATOS - 3 * RELLENO_CELDA


def _ancho(valor, total=ANCHO_PAGINA):
    """Ancho de columna en puntos: la maquetación del PDF (MuPDF) no respeta los porcentajes y reparte las columnas por
    igual, así que la columna «Hoja» quedaba tan ancha como «Qué se leyó» y una lista de partes larga ocupaba páginas.
    MuPDF suma el relleno al ancho: sin descontarlo, una tabla de 9 columnas se salía del margen derecho."""
    texto = str(valor).strip()
    if texto.endswith("%"):
        try:
            return f"{max(8.0, float(texto[:-1]) * total / 100 - RELLENO_CELDA):.0f}pt"
        except ValueError:
            return ""
    return texto


def _tabla(encabezados, filas, anchos=None, total=ANCHO_PAGINA):
    """Tabla del reporte. Sin color de fondo en las celdas: MuPDF dibuja el fondo de las filas de una tabla que pasa de
    página en otro lugar (franjas grises o azules sobre el texto de las páginas siguientes); el encabezado va en azul con
    una raya debajo y cada fila con una raya gris."""
    th = "".join(f'<th style="color:{AZUL};padding:3px;text-align:left;border-bottom:1.5px solid {AZUL};'
                 f'{f"width:{_ancho(anchos[i], total)};" if anchos else ""}">{e(h)}</th>' for i, h in enumerate(encabezados))
    cuerpo = "".join("<tr>" + "".join(f'<td style="padding:3px;border-bottom:1px solid #D9D9D9;">{c}</td>' for c in fila)
                     + "</tr>" for fila in filas)
    return f'<table style="width:100%;border-collapse:collapse;font-size:7.5pt;"><tr>{th}</tr>{cuerpo}</table>'


def _ubicacion(h):
    partes = []
    if h.get("plano"):
        partes.append(e(h["plano"]))
    partes.append(f"Hoja {h['hoja']}" if h["hoja"] else "Documento")
    if h.get("zona"):
        partes.append(e(h["zona"]))
    if h.get("ubicacion") and h["hoja"]:
        partes.append(e(h["ubicacion"]))
    return "<br/>".join(partes)


def _sha(ruta):
    try:
        hsh = hashlib.sha256()
        with open(ruta, "rb") as f:
            for bloque in iter(lambda: f.read(1 << 20), b""):
                hsh.update(bloque)
        return hsh.hexdigest()[:16] + "…"
    except OSError:
        return "—"


def _cantidad(p):
    return p.get("cantidad_texto") or ("" if p.get("cantidad") is None else str(p["cantidad"]))


def origen_parte(p):
    """Origen de lo leído en una parte; en análisis anteriores se deduce de su forma de lectura (si se leyó)."""
    if p.get("origen"):
        return p["origen"]
    return origen_de("", p.get("lectura")) if p.get("estado") in ("Leída", "Leída con dudas") else ""


def _valor_dato(f):
    """Valor de un dato verificado; con varios nombres en el campo (dos «CHECKED»), todos."""
    valores = f.get("valores") or []
    return " · ".join(valores) if len(valores) > 1 else (f.get("valor") or "(sin valor)")


def _subtitulo(texto):
    return f'<p style="font-size:9pt;color:{AZUL};font-weight:bold;margin-bottom:2px;">{e(texto)}</p>'


def _html_datos_hoja(n, d, max_filas=300):
    """Todo lo leído de una hoja, parte por parte y con su origen: cajetín, revisiones con sus responsables, tablas con sus
    columnas, notas con sus subnotas, tolerancia, vistas, globos y símbolos, unidades, zonas y orientación."""
    partes = [f'<h2 style="color:{AZUL};font-size:12pt;">Datos leídos · hoja {e(n)}</h2>',
              "<p style='font-size:8pt;'>" + "<br/>".join(e(x.strip()) for x in lineas_lectura(n, d)) + "</p>"]
    campos = campos_cajetin(d)
    if campos:
        partes.append(_subtitulo("Cajetín") + _tabla(
            ["Campo", "Valor", "Origen"],
            [[e(nombre_campo(k)), e(" · ".join(vs) if vs else v), e(origen + (f" ({como})" if como else ""))]
             for k, v, vs, origen, como in campos],
            ["22%", "48%", "30%"]))
    revisiones = filas_revisiones(d)
    espacio = d.get("espacio_revisiones") or {}
    if espacio.get("texto"):  # dónde van las revisiones y qué dicen, aunque la tabla esté vacía
        partes.append(f"<p style='font-size:8pt;'><b>Revisiones:</b> {e(espacio['texto'])}</p>")
    if revisiones:
        partes.append(_subtitulo("Tabla de revisiones") + _tabla(
            ["Rev.", "Fecha", "Descripción", "Responsables", "Origen"],
            [[e(r), e(f or "—"), e(ds or "—"), e(", ".join(rs) or "—"), e(o)] for r, f, ds, rs, o in revisiones],
            ["6%", "12%", "40%", "27%", "15%"]))
    base = origen_base(d)
    for t in d.get("tablas", []):
        if t.get("tipo") == "revisiones" and revisiones:
            continue
        cols = columnas_de(t)
        filas = t.get("filas", [])
        nombre = t.get("titulo") or NOMBRES_TABLA.get(t.get("tipo"), t.get("tipo", ""))
        if not filas or not cols:  # una tabla de solo encabezado se dice en un renglón (y el PDF no la dibuja encimada)
            partes.append(f"<p style='font-size:8pt;'><b>{e(nombre)}:</b> sin filas (columnas: "
                          f"{e(', '.join(t.get('columnas', [])) or '—')}; {e(t.get('origen') or base)}).</p>")
            continue
        partes.append(_subtitulo(f"{nombre} ({len(filas)} filas · {t.get('origen') or base})") + _tabla(
            [c for _, c in cols], [[e(f.get(k, "")) for k, _ in cols] for f in filas[:max_filas]], anchos_tabla(cols)))
        if len(filas) > max_filas:
            partes.append(f"<p style='font-size:8pt;'>… y {len(filas) - max_filas} filas más (el Excel trae todas).</p>")
    notas = filas_notas(d)
    if notas:
        partes.append(_subtitulo("Notas") + _tabla(
            ["Bloque", "N.º", "Nota", "Origen"],
            [[e(b), e(num), ("&nbsp;&nbsp;&nbsp;&nbsp;" if padre else "") + e(texto), e(o)] for b, num, texto, padre, o in notas],
            ["15%", "6%", "64%", "15%"]))
    tol = d.get("tolerancias") or {}
    if tol:
        partes.append(f"<p style='font-size:8pt;'><b>Tolerancia general:</b> {e(tol.get('texto', ''))}"
                      f"{' (' + e(tol['origen']) + ')' if tol.get('origen') else ''}</p>")
    if d.get("vistas"):
        filas = []
        for v in d["vistas"]:
            x = datos_vista(v, base)
            # bajo el nombre, lo escrito debajo del título tal como se leyó («VISTA SUPERIOR / ESCALA 3/4"=1'»)
            extra = "".join(f"<br/><span style='color:#595959;'>{e(t)}</span>" for t in (x["debajo"], x["leyenda"]) if t)
            filas.append([f"<b>{e(x['nombre'])}</b>{extra}", e(x["tipo"]), e(x["identificador"]), e(x["referencia"]),
                          e(x["escala_escrita"]) + (f"<br/><i>{e(x['nota_escala'])}</i>" if x["nota_escala"] else ""),
                          e(x["equivale"]), e(x["escala_real"]), e(x["origen"]), "Sí" if v.get("fuera") else ""])
        partes.append(_subtitulo("Vistas") + _tabla(
            ["Vista (y lo escrito debajo del título)", "Tipo", "N.º / pieza", "Referencia", "Escala escrita", "Equivale a",
             "Escala real (CAD)", "Origen", "Fuera de la hoja"], filas, ["29%", "10%", "7%", "10%", "11%", "7%", "8%", "12%", "6%"]))
    objetos = filas_objetos_agrupadas(d)
    if objetos:
        partes.append(_subtitulo("Globos y símbolos") + _tabla(
            ["Objeto", "Número / dato", "Veces", "Referencia", "Origen", "Confianza"],
            [[e(o), f"<b>{e(n)}</b>", e(v if v > 1 else ""), e(r), e(og), e(c)] for o, n, v, r, og, c in objetos],
            ["25%", "22%", "7%", "18%", "18%", "10%"]))
    distintos = [x for x in datos_comparados(d) if x[3] and x[3]["estado"] in ("Difiere", "Parecido")]
    if distintos:  # lo que el OCR lee distinto de lo que dice el PDF (todos los datos comparados están en el Excel)
        partes.append(_subtitulo(f"Contraste con el OCR: {len(distintos)} dato(s) que el OCR lee distinto en la hoja impresa")
                      + _tabla(["Parte", "Dato", "Texto del PDF", "Lo que lee el OCR", "Resultado"],
                               [[e(p), e(dato), e(valor), e(x.get("texto", "")),
                                 f"<span style='color:{COLOR_OCR.get(x['estado'], '#595959')}'><b>{e(x['estado'])}</b></span>"]
                                for p, dato, valor, x in distintos[:max_filas]], ["13%", "17%", "30%", "30%", "10%"]))
    cotas = (d.get("verificacion") or {}).get("cotas", [])
    if cotas:  # todas las cotas en un párrafo: las que hay que revisar están arriba con sus comprobaciones
        origenes = Counter(c.get("origen") or base for c in cotas)
        partes.append(f"<p style='font-size:8pt;'><b>Cotas leídas ({len(cotas)}; "
                      f"{e(', '.join(f'{o} {n}' if len(origenes) > 1 else o for o, n in origenes.items()))}):</b> "
                      + "; ".join(e(c["cota"]) for c in cotas) + "</p>")
    return "".join(partes)


def separar(hallazgos):
    activos = [h for h in hallazgos if h["resultado"] == "Hallazgo" and h["validacion"] != "Descartado"]
    no_verif = [h for h in hallazgos if h["resultado"] == "No verificable" and h["validacion"] != "Descartado"]
    no_aplica = [h for h in hallazgos if h["resultado"] == "No aplica"]
    cumple = [h for h in hallazgos if h["resultado"] == "Cumple" and h["validacion"] != "Descartado"]
    descartados = [h for h in hallazgos if h["validacion"] == "Descartado"]
    return activos, no_verif, no_aplica, cumple, descartados


def resumen_lista(hallazgos):
    """Por bloque de la lista (A..N, M): cuántos cumplen, hallazgos, no aplica y no verificables."""
    bloques = defaultdict(Counter)
    for h in hallazgos:
        bloques[h["categoria"]][h["resultado"]] += 1
    return dict(sorted(bloques.items()))


def _html(db, analisis_id, con_imagenes=True):
    a = db.obtener_analisis(analisis_id)
    hallazgos = db.hallazgos(analisis_id)
    activos, no_verif, no_aplica, cumple, descartados = separar(hallazgos)
    por_validar = [h for h in hallazgos if h["resultado"] == "Hallazgo"]
    validados = sum(1 for h in por_validar if h["validacion"] != "Pendiente")
    color = COLOR_RESULTADO.get(a["resultado"], AZUL)
    hoja1 = next(iter(a["datos_rotulo"].values()), {}) if a["datos_rotulo"] else {}
    campos = hoja1.get("campos", {})
    unidades = {"in": "pulgadas", "mm": "milímetros"}.get(hoja1.get("unidades"), "no determinadas")
    tipos = {"E": "Ensamble / mecanismo", "P": "Partes", "H": "Hidráulico / neumático", "L": "Lista de planos y notas",
             "juego": "Juego de planos"}

    partes = [f"""
    <h1 style="color:{AZUL};font-size:16pt;margin-bottom:2px;">Revisión de plano</h1>
    <p style="color:#595959;font-size:8.5pt;margin-top:0;">{e(NOMBRE_COMPLETO)} {e(VERSION)} · {e(a['codigo'])} · emitido el {datetime.now():%d/%m/%Y %H:%M}
    · Estado: <b>{e(a['estado'])}</b></p>
    <p style="font-size:8pt;color:#7F4F00;border:1px solid #D9640A;padding:4px;">{e(AVISO)}</p>
    <table style="width:100%;font-size:9pt;"><tr>
      <td style="width:{ANCHO_DATOS}pt;vertical-align:top;">
        {_tabla(["Dato", "Valor"], [[e(k), e(v)] for k, v in (
            ("Archivo", a["archivo_nombre"]), ("Número de plano (cajetín)", a.get("numero_plano") or campos.get("numero_plano") or "—"),
            ("Título", campos.get("titulo") or "—"), ("Tipo de plano", tipos.get(a.get("tipo_plano"), a.get("tipo_plano") or "—")),
            ("Unidades", unidades), ("Revisión declarada", a["revision_declarada"] or "—"), ("Proyecto", a.get("proyecto") or "—"),
            ("Lista de verificación (perfil)", a.get("lista") or "—"), ("Hojas", a["hojas"]), ("Formato de entrada", (a["tipo"] or "").upper()),
            ("SHA-256", _sha(a["archivo_ruta"]) if a["archivo_ruta"] else "—"), ("Fecha de análisis", a["fecha"]),
            ("Analizado por", a["usuario"]))], ["40%", "60%"], ANCHO_DATOS)}
      </td>
      <td style="width:{ANCHO_RESUMEN}pt;vertical-align:top;padding-left:12px;">
        <p style="font-size:10pt;color:#595959;margin:0;">Resumen (no es un dictamen)</p>
        <p style="font-size:15pt;font-weight:bold;color:{color};margin:2px 0;">{e(a['resultado'])}</p>
        <p style="font-size:9pt;">Prioridad alta: <b>{a.get('altas') or 0}</b> · Media: <b>{a.get('medias') or 0}</b> · Baja: <b>{a.get('bajas') or 0}</b></p>
        <p style="font-size:9pt;">No verificables: <b>{a['no_verificables']}</b> · No aplica: <b>{a.get('no_aplica') or 0}</b> · Cumple: <b>{len(cumple)}</b></p>
        <p style="font-size:9pt;">Validados por el revisor: <b>{validados} de {len(por_validar)}</b></p>
        {f'<p style="font-size:9pt;">Comentario: {e(a["comentario"])}</p>' if a.get("comentario") else ""}
      </td></tr></table>"""]

    general = referencia.informacion_general(a, hallazgos)
    partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Información general del plano / General drawing information</h2>'
                  f'<p style="font-size:8pt;color:#595959;">{e(NOTA_GENERAL)}</p>')
    partes.append(_tabla(["Grupo", "Dato / Item", "Valor / Value"],
                         [[e(g if g != previo else ""), f"<b>{e(es)}</b> / {e(en)}", e(v)]
                          for (g, es, en, v), previo in zip(general, [None] + [x[0] for x in general])],
                         ["16%", "26%", "58%"]))

    lectura = filas_partes(a)
    if lectura:
        partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Partes del plano: qué se leyó</h2>'
                      f'<p style="font-size:8pt;color:#595959;">{e(NOTA_PARTES)}</p>')
        partes.append(_tabla(["Hoja", "Parte", "Estado", "Cantidad", "Origen", "OCR (contraste)", "Lectura", "Qué se leyó",
                               "No se pudo leer", "Puntos de la lista"],
                             [[e(n), f"<b>{e(p['parte'])}</b>",
                               f'<span style="color:{COLOR_LECTURA.get(p["estado"], "#000")};font-weight:bold;">{e(p["estado"])}</span>',
                               e(_cantidad(p)), e(origen_parte(p)), e(p.get("ocr", "")), e(p.get("lectura", "")),
                               e(p.get("detalle", "")),
                               f'<span style="color:#C00000;">{e("; ".join(p.get("faltante") or []))}</span>',
                               e(p.get("puntos", ""))] for n, p in lectura],
                             ["4%", "8%", "6%", "6%", "8%", "9%", "8%", "26%", "11%", "14%"]))

    datos = filas_datos(a)
    if datos:
        partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Cajetín y fechas: cada dato verificado</h2>'
                      f'<p style="font-size:8pt;">{e(NOTA_DATOS)}</p>')
        partes.append(_tabla(["Hoja", "Dato", "Valor leído", "Origen", "OCR (contraste)", "Estado", "Comprobaciones"],
                             [[e(n), f"<b>{e(referencia.bilingue(f['dato']))}</b>", e(_valor_dato(f)),
                               e(origen_de(f.get("origen"), f.get("lectura"))),
                               f"<span style='color:{COLOR_OCR.get((f.get('ocr') or {}).get('estado'), '#595959')}'>"
                               f"{e(texto_estado(f.get('ocr')))}</span>",
                               f"<span style='color:{COLOR_DATO.get(f['estado'], AZUL)}'><b>{e(f['estado'])}</b></span>",
                               e(texto_comprobaciones(f))] for n, f in datos], ["5%", "13%", "18%", "10%", "13%", "8%", "33%"]))
    cotas = filas_cotas(a, hallazgos)
    if cotas:
        para_revisar = [(n, c) for n, c in cotas if c["estado"] in ("Revisar", "Con dudas")]
        partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Cotas</h2>'
                      f'<p style="font-size:8pt;">{e(NOTA_COTAS)} {e(resumen_cotas(cotas))}'
                      f'{" Se listan las cotas para revisar o con dudas; el Excel trae todas." if para_revisar else ""}</p>')
        if para_revisar:
            partes.append(_tabla(["Hoja", "Cota", "Tipo", "Estado", "Origen", "Comprobaciones"],
                                 [[e(n), f"<b>{e(c['cota'])}</b>", e(c['tipo']),
                                   f"<span style='color:{COLOR_DATO.get(c['estado'], AZUL)}'><b>{e(c['estado'])}</b></span>",
                                   e(c.get("origen", "")), e(texto_comprobaciones(c))] for n, c in para_revisar[:200]],
                                 ["5%", "18%", "10%", "8%", "11%", "48%"]))
    partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Hallazgos ({len(activos)})</h2>')
    if activos:
        partes.append(_tabla(
            ["#", "Ubicación", "Evidencia observada", "Consecuencia", "Fundamento", "Corrección propuesta", "Prioridad", "Certeza", "Validación"],
            [[e(h["numero"]), _ubicacion(h), f"<b>{e(h['criterio_codigo'])}</b> {e(h['evidencia'])}", e(h.get("consecuencia") or "—"),
              e(h.get("fundamento") or "—") + (f" ({e(h['clasificacion'])})" if h.get("clasificacion") else ""), e(h["recomendacion"]),
              f'<span style="color:{COLOR_PRIORIDAD.get(h["prioridad"], "#000")};font-weight:bold;">{e(h["prioridad"])}</span>',
              e(h.get("certeza")), e(h["validacion"]) + (f"<br/><i>{e(h['comentario'])}</i>" if h["comentario"] else "")] for h in activos],
            ["3%", "12%", "27%", "13%", "10%", "15%", "6%", "7%", "7%"]))
    else:
        partes.append('<p style="font-size:9pt;">Sin hallazgos activos.</p>')

    aprendizajes = sorted({h["aprendizaje"] for h in activos if h.get("aprendizaje")})
    if aprendizajes:
        partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Lo que aprende el autor</h2>')
        partes.append("<ul style='font-size:8.5pt;'>" + "".join(f"<li>{e(x)}</li>" for x in aprendizajes) + "</ul>")

    partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">No comprobado y revisión manual ({len(no_verif)})</h2>')
    partes.append(_tabla(["#", "Ubicación", "Punto", "Qué falta o qué revisar", "Certeza"],
                         [[e(h["numero"]), _ubicacion(h), f"<b>{e(h['criterio_codigo'])}</b> {e(h['criterio'])}", e(h["evidencia"]),
                           e(h.get("certeza"))] for h in no_verif], ["4%", "14%", "30%", "44%", "8%"]) if no_verif else
                  '<p style="font-size:9pt;">—</p>')

    partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Aciertos y verificaciones que cumplen ({len(cumple)})</h2>')
    partes.append(_tabla(["Hoja", "Punto", "Evidencia"], [[e(h["hoja"] or "Doc."), f"{e(h['criterio_codigo'])} {e(h['criterio'])}",
                                                           e(h["evidencia"])] for h in cumple], ["6%", "40%", "54%"]))

    if no_aplica:
        partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">No aplica ({len(no_aplica)})</h2>')
        partes.append(_tabla(["Punto", "Motivo"], [[e(h["criterio_codigo"]), e(h["evidencia"])] for h in no_aplica], ["10%", "90%"]))

    if descartados:
        partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Descartados en la validación ({len(descartados)})</h2>')
        partes.append(_tabla(["#", "Punto", "Evidencia", "Motivo", "Validado por"],
                             [[e(h["numero"]), e(h["criterio_codigo"]), e(h["evidencia"]), e(h["comentario"]), e(h["validado_por"])]
                              for h in descartados]))

    bloques = resumen_lista(hallazgos)
    partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Lista de verificación aplicada</h2>')
    partes.append(_tabla(["Bloque", "Cumple", "Hallazgo", "No verificable", "No aplica"],
                         [[e(b), c["Cumple"], c["Hallazgo"], c["No verificable"], c["No aplica"]] for b, c in bloques.items()]))

    if a["tipo"] != "juego":
        for n, d in (a["datos_rotulo"] or {}).items():
            partes.append(_html_datos_hoja(n, d))

    partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Método de lectura y límites de la revisión</h2>')
    metodo = {"idw": "Lectura directa del archivo de Inventor (.idw): texto, fuentes, vistas con su escala real y objetos de anotación.",
              "pdf": "PDF: texto vectorial con posición y trazos; render a la resolución configurada.",
              "imagen": "Imagen: OCR de Windows y visión artificial (OpenCV); menor certeza.",
              "dxf": "DXF: entidades, capas y atributos.", "juego": "Cruce de los modelos guardados de cada plano del juego."}
    partes.append("<ul style='font-size:8.5pt;'>" + f"<li>{e(metodo.get(a['tipo'], a['tipo']))}</li>" +
                  "".join(f"<li>{e(x)}</li>" for x in LIMITES) + "</ul>")
    if a["advertencias"]:
        partes.append("<p style='font-size:8.5pt;'><b>Observaciones del procesamiento:</b></p><ul style='font-size:8pt;'>" +
                      "".join(f"<li>{e(x)}</li>" for x in a["advertencias"][:40]) + "</ul>")
    if a.get("resumen_ia"):
        partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Revisión complementaria con IA</h2>')
        partes.append(f'<p style="font-size:8.5pt;">{e(a["resumen_ia"]).replace(chr(10), "<br/>")}</p>')
    historial = db.historial(analisis_id)
    partes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Historial</h2>')
    partes.append(_tabla(["Fecha", "Usuario", "Acción", "Detalle"], [[e(x["fecha"]), e(x["usuario"]), e(x["accion"]), e(x["detalle"])]
                                                                    for x in historial], ["14%", "14%", "12%", "60%"]))
    imagenes = []
    if con_imagenes:
        carpeta = Path(a["carpeta"]) / "anotadas"
        nombres = {int(k): d.get("texto", "") for k, d in (a["datos_rotulo"] or {}).items() if str(k).isdigit()}
        for img in sorted(carpeta.glob("hoja_*.jpg")):
            with fitz.open(str(img)) as im:
                ancho_img, alto_img = im[0].rect.width, im[0].rect.height
            ancho = int(min(740, 430 * ancho_img / max(1, alto_img)))
            n = int(img.stem.split("_")[1])
            titulo = f"{nombres.get(n)}" if a["tipo"] == "juego" else f"Hoja {n}"
            imagenes.append(f'<h2 style="color:{AZUL};font-size:12pt;">{e(titulo)} — hallazgos señalados</h2>'
                            f'<img src="anotadas/{img.name}" width="{ancho}"/>')
        comparacion = Path(a["carpeta"]) / "comparacion"
        for img in sorted(comparacion.glob("hoja_*.png")):
            imagenes.append(f'<h2 style="color:{AZUL};font-size:12pt;">Comparación con la revisión anterior · hoja {int(img.stem.split("_")[1])}</h2>'
                            f'<p style="font-size:8pt;">Rojo: eliminado. Azul: agregado.</p><img src="comparacion/{img.name}" width="740"/>')
    return ENVOLVER("".join(partes)), [ENVOLVER(x) for x in imagenes], a


# ------------------------------------------------------------------ paginación del reporte PDF
# fitz.Story (MuPDF) a veces repite páginas sin fin cuando una tabla larga cruza de página en ciertas posiciones: el
# reporte de una hoja llegaba al tope de 300 páginas con las primeras repetidas y sin el resto del contenido, y basta
# otra posición de los saltos de página para que pase en otro plano. Por eso cada bloque (título, párrafo, lista o tramo
# de filas de una tabla) se coloca solo si cabe entero en lo que queda de la página: MuPDF no parte ninguna tabla, el
# encabezado de cada tabla se repite en cada página y la paginación siempre termina.
_ETIQUETA_BLOQUE = re.compile(r"<(/?)(table|p|h1|h2|h3|ul|ol|div|img)\b[^>]*>", re.I)
_TABLA = re.compile(r"(<table\b[^>]*>)(.*)</table>", re.S)
SEPARACION_BLOQUES = 4  # pt entre bloques
# cada bloque es una historia aparte: sin el margen de arriba del cuerpo ni de párrafos, listas y tablas (en un solo
# flujo se juntan con el margen de abajo del bloque anterior; separados se sumaban y dejaban huecos)
CSS_BLOQUE = "body {margin-top:0; margin-bottom:0} p, ul, ol, table {margin-top:0}"
LIBRE_BAJO_TITULO = 60  # pt que deben quedar bajo un título para que no quede solo al pie de la página
MAX_FILAS_PAGINA = 90  # ninguna página lleva más filas (7.5 pt por renglón): acota la búsqueda del tramo que cabe
MAX_PAGINAS_BLOQUE = 30  # un bloque más alto que una página (una fila enorme) no puede llenar el reporte
MIN_ESPACIO = 12  # pt: con menos espacio al pie de la página no cabe ni un renglón


def bloques_html(contenido):
    """Elementos de primer nivel del cuerpo de un HTML (títulos, párrafos, listas, tablas e imágenes), en orden."""
    inicio = contenido.find("<body")
    cuerpo = contenido[contenido.index(">", inicio) + 1:contenido.rindex("</body>")] if inicio >= 0 else contenido
    salida, profundidad, desde = [], 0, None
    for m in _ETIQUETA_BLOQUE.finditer(cuerpo):
        if m.group(2).lower() == "img" or m.group(0).endswith("/>"):
            if profundidad == 0:
                salida.append(m.group(0))
            continue
        if not m.group(1):
            if profundidad == 0:
                desde = m.start()
            profundidad += 1
        elif profundidad:
            profundidad -= 1
            if profundidad == 0 and desde is not None:
                salida.append(cuerpo[desde:m.end()])
                desde = None
    return salida


def filas_de_tabla(bloque):
    """(apertura, fila de encabezado, filas) de una tabla del reporte, o None si no es una tabla simple (con encabezado
    y sin tablas dentro) que se pueda partir por filas."""
    m = _TABLA.fullmatch(bloque.strip())
    if not m or "<table" in m.group(2):
        return None
    filas = re.findall(r"<tr\b[^>]*>.*?</tr>", m.group(2), flags=re.S)
    if len(filas) < 2 or "<th" not in filas[0]:
        return None
    return m.group(1), filas[0], filas[1:]


def _es_titulo(bloque):
    """Título de sección o subtítulo de una tabla (párrafo corto en negrita): no debe quedar solo al pie de la página."""
    return bool(re.match(r"<h[1-3]\b", bloque) or (re.match(r"<p\b[^>]*font-weight:bold", bloque) and len(bloque) < 600))


class Paginador:
    """Coloca bloques de HTML en las páginas de un fitz.DocumentWriter sin dejar que MuPDF parta las tablas."""

    def __init__(self, escritor, caja, area, archivo, envolver):
        self.escritor, self.caja, self.area, self.archivo, self.envolver = escritor, caja, area, archivo, envolver
        self.dispositivo = None
        self.y = area.y0

    def nueva_pagina(self):
        if self.dispositivo is not None:
            self.escritor.end_page()
        self.dispositivo = self.escritor.begin_page(self.caja)
        self.y = self.area.y0

    def terminar(self):
        if self.dispositivo is None:
            self.nueva_pagina()  # el PDF necesita al menos una página
        self.escritor.end_page()
        self.dispositivo = None

    def _al_tope(self):
        return self.y <= self.area.y0 + 1

    def _espacio(self):
        """Página nueva si en la actual ya no cabe ni un renglón."""
        if self.dispositivo is None or self.area.y1 - self.y < MIN_ESPACIO:
            self.nueva_pagina()

    def _probar(self, html_bloque):
        """(historia, cabe entero en lo que queda de la página, rectángulo que ocupa). Con muy poco espacio MuPDF dice que
        todo cupo y lo coloca debajo del margen: cabe solo si además termina dentro de la página."""
        historia = fitz.Story(html=self.envolver(html_bloque), user_css=CSS_BLOQUE, archive=self.archivo)
        mas, lleno = historia.place(fitz.Rect(self.area.x0, self.y, self.area.x1, self.area.y1))
        lleno = fitz.Rect(lleno)
        return historia, not mas and lleno.y1 <= self.area.y1 + 1, lleno

    def _dibujar(self, historia, lleno):
        historia.draw(self.dispositivo)
        self.y = min(self.area.y1, max(self.y, lleno.y1)) + SEPARACION_BLOQUES

    def _repartir(self, html_bloque):
        """Un bloque más alto que una página: MuPDF lo reparte en páginas seguidas, con un tope."""
        historia = fitz.Story(html=self.envolver(html_bloque), user_css=CSS_BLOQUE, archive=self.archivo)
        mas, paginas, lleno = True, 0, self.area
        while mas and paginas < MAX_PAGINAS_BLOQUE:
            if paginas:
                self.nueva_pagina()
            mas, lleno = historia.place(fitz.Rect(self.area.x0, self.y, self.area.x1, self.area.y1))
            historia.draw(self.dispositivo)
            paginas += 1
        self.y = min(self.area.y1, fitz.Rect(lleno).y1) + SEPARACION_BLOQUES

    def bloque(self, html_bloque):
        self._espacio()
        historia, cabe, lleno = self._probar(html_bloque)
        if cabe and _es_titulo(html_bloque) and self.area.y1 - lleno.y1 < LIBRE_BAJO_TITULO:
            cabe = self._al_tope()
        if not cabe and not self._al_tope():
            self.nueva_pagina()
            historia, cabe, lleno = self._probar(html_bloque)
        if cabe:
            self._dibujar(historia, lleno)
        else:
            self._repartir(html_bloque)

    def tabla(self, apertura, encabezado, filas):
        """Las filas en tramos que caben enteros en cada página, cada tramo con el encabezado de la tabla."""
        i = 0
        while i < len(filas):
            self._espacio()
            bajo, alto, mejor = i + 1, min(len(filas), i + MAX_FILAS_PAGINA), None
            while bajo <= alto:  # el tramo más largo que cabe en lo que queda de la página
                medio = (bajo + alto) // 2
                historia, cabe, lleno = self._probar(apertura + encabezado + "".join(filas[i:medio]) + "</table>")
                if cabe:
                    mejor, bajo = (medio, historia, lleno), medio + 1
                else:
                    alto = medio - 1
            if mejor:
                i, historia, lleno = mejor
                self._dibujar(historia, lleno)
            elif not self._al_tope():
                self.nueva_pagina()
            else:  # una sola fila más alta que la página
                self._repartir(apertura + encabezado + filas[i] + "</table>")
                i += 1

    def html(self, contenido):
        for b in bloques_html(contenido):
            partes = filas_de_tabla(b)
            if partes:
                self.tabla(*partes)
            else:
                self.bloque(b)


def generar_pdf(db, analisis_id, ruta_salida):
    contenido, imagenes, a = _html(db, analisis_id)
    archivo = fitz.Archive(str(Path(a["carpeta"])))
    caja_pagina = fitz.paper_rect("a4-l")
    area = caja_pagina + (36, 40, -36, -36)
    memoria = io.BytesIO()
    escritor = fitz.DocumentWriter(memoria)
    paginador = Paginador(escritor, caja_pagina, area, archivo, ENVOLVER)
    paginador.html(contenido)
    for html_parte in imagenes:  # cada imagen anotada inicia en una página nueva
        paginador.nueva_pagina()
        paginador.html(html_parte)
    paginador.terminar()
    escritor.close()
    pdf = fitz.open("pdf", memoria.getvalue())
    total = pdf.page_count
    for i, pagina in enumerate(pdf, 1):
        pagina.insert_text((36, 24), f"{a['codigo']} · {a['archivo_nombre']}", fontsize=7, color=(0.35, 0.35, 0.35))
        pagina.insert_text((caja_pagina.width - 90, caja_pagina.height - 16), f"Página {i} de {total}", fontsize=7,
                           color=(0.35, 0.35, 0.35))
    pdf.set_metadata({"title": f"Revisión de plano {a['codigo']}", "subject": a["archivo_nombre"],
                      "creator": NOMBRE_COMPLETO, "author": a["usuario"] or ""})
    pdf.save(str(ruta_salida), garbage=3, deflate=True)
    pdf.close()
    return Path(ruta_salida)


def _md(v):
    return str(v if v is not None else "").replace("|", "\\|").replace("\n", " ")


def _o(lista, vacio):
    return lista or [vacio]


DOCUMENTOS = [
    (r"\bG p\.|\bG §|Guía", "Guía para el desarrollo de planos (ACP)", "27-may-2025"),
    (r"\bY §|ASME", "ASME Y14.5", "2018"),
    (r"Anexo", "Anexos 32-37 de la Guía ACP", "2025"),
    (r"\bESC\b", "Escalas métricas y pulgadas (extracto de libro)", "PENDIENTE"),
    (r"CLAUDE\.md|piloto", "Instrucciones y criterios del piloto (CLAUDE.md)", "1.1"),
    (r"REGLAS_PLANTILLAS|CONFIGURACION", "Registros del proyecto (plantillas y configuración)", "2026-10-13"),
]


def _fuentes(hallazgos):
    import re
    grupos = defaultdict(set)
    for h in hallazgos:
        f = h.get("fundamento") or ""
        for patron, nombre, edicion in DOCUMENTOS:
            if re.search(patron, f):
                grupos[(nombre, edicion)].add(f)
    return [(n, ed, "; ".join(sorted(refs))[:400]) for (n, ed), refs in grupos.items()]


def _md_datos_hoja(n, d):
    """Lo leído de una hoja en Markdown: lectura, revisiones con responsables, tablas, notas con subnotas, vistas y globos."""
    lineas = ["", f"### Datos leídos · hoja {n}", "", *[f"- {x.strip()}" for x in lineas_lectura(n, d)]]
    campos = campos_cajetin(d)
    if campos:
        lineas += ["", "| Campo del cajetín | Valor | Origen |", "|---|---|---|",
                   *[f"| {_md(nombre_campo(k))} | {_md(' · '.join(vs) if vs else v)} | {_md(o + (f' ({c})' if c else ''))} |"
                     for k, v, vs, o, c in campos]]
    revisiones = filas_revisiones(d)
    if revisiones:
        lineas += ["", "| Rev. | Fecha | Descripción | Responsables | Origen |", "|---|---|---|---|---|",
                   *[f"| {_md(r)} | {_md(f or '—')} | {_md(ds or '—')} | {_md(', '.join(rs) or '—')} | {_md(o)} |"
                     for r, f, ds, rs, o in revisiones]]
    for t in d.get("tablas", []):
        if t.get("tipo") == "revisiones" and revisiones:
            continue
        cols = columnas_de(t)
        nombre = t.get("titulo") or NOMBRES_TABLA.get(t.get("tipo"), t.get("tipo", ""))
        if not cols or not t.get("filas"):
            lineas += ["", f"**{_md(nombre)}**: sin filas (columnas: {_md(', '.join(t.get('columnas', [])) or '—')})."]
            continue
        lineas += ["", f"**{_md(nombre)}** ({len(t.get('filas', []))} filas · {_md(t.get('origen') or origen_base(d))})", "",
                   "| " + " | ".join(_md(c) for _, c in cols) + " |", "|" + "---|" * len(cols),
                   *["| " + " | ".join(_md(f.get(k, "")) for k, _ in cols) + " |" for f in t.get("filas", [])]]
    notas = filas_notas(d)
    if notas:
        lineas += ["", "| Bloque | N.º | Nota | Origen |", "|---|---|---|---|",
                   *[f"| {_md(b)} | {_md(num)} | {'↳ ' if padre else ''}{_md(texto)} | {_md(o)} |" for b, num, texto, padre, o in notas]]
    if d.get("vistas"):
        lineas += ["", "| Vista (rótulo leído) | Tipo | N.º / pieza | Referencia | Escala escrita | Equivale a | Escala real (CAD) | Origen |",
                   "|---|---|---|---|---|---|---|---|"]
        for v in d["vistas"]:
            if v.get("fuera"):
                continue
            x = datos_vista(v, origen_base(d))
            nombre = " / ".join(t for t in (x["nombre"], x["debajo"], x["leyenda"]) if t)
            escala = x["escala_escrita"] + (f" ({x['nota_escala']})" if x["nota_escala"] else "")
            lineas.append(f"| {_md(nombre)} | {_md(x['tipo'])} | {_md(x['identificador'])} | {_md(x['referencia'])} | "
                          f"{_md(escala)} | {_md(x['equivale'])} | {_md(x['escala_real'])} | {_md(x['origen'])} |")
    objetos = filas_objetos_agrupadas(d)
    if objetos:
        lineas += ["", "| Globo o símbolo | Número / dato | Veces | Referencia | Origen | Confianza |", "|---|---|---|---|---|---|",
                   *[f"| {_md(o)} | {_md(n)} | {v if v > 1 else ''} | {_md(r)} | {_md(og)} | {_md(c)} |"
                     for o, n, v, r, og, c in objetos]]
    distintos = [x for x in datos_comparados(d) if x[3] and x[3]["estado"] in ("Difiere", "Parecido")]
    if distintos:
        lineas += ["", f"**Contraste con el OCR**: {len(distintos)} dato(s) que el OCR lee distinto en la hoja impresa "
                   "(confírmelos en el plano; el Excel trae todos los datos comparados).", "",
                   "| Parte | Dato | Texto del PDF | Lo que lee el OCR | Resultado |", "|---|---|---|---|---|",
                   *[f"| {_md(p)} | {_md(dato)} | {_md(valor)} | {_md(x.get('texto', ''))} | {_md(x['estado'])} |"
                     for p, dato, valor, x in distintos]]
    return lineas


def generar_markdown(db, analisis_id, ruta_salida):
    """Informe con la estructura de 06_resultados/_plantilla/REVISION_PLANTILLA.md."""
    a = db.obtener_analisis(analisis_id)
    hallazgos = db.hallazgos(analisis_id)
    activos, no_verif, no_aplica, cumple, descartados = separar(hallazgos)
    hoja1 = next(iter(a["datos_rotulo"].values()), {}) if a["datos_rotulo"] else {}
    campos = hoja1.get("campos", {})
    tol = hoja1.get("tolerancias") or {}
    cotas = filas_cotas(a, hallazgos)
    lineas = [
        f"# REVISIÓN: {a.get('numero_plano') or a['archivo_nombre']} · rev {a['revision_declarada'] or 'PENDIENTE'} · {a['fecha'][:10]}",
        "", f"Modo: REVISAR · Estado del informe: **{'pendiente de validación del senior' if a['estado'] != 'Validado' else 'validado'}** · "
        f"Generado por {NOMBRE_COMPLETO} {VERSION} ({a['codigo']})", "", f"> {AVISO}", "",
        "## 1. Alcance",
        f"- Plano y hojas revisadas: {a['archivo_nombre']} ({a['hojas']} hoja(s))",
        f"- Tipo de dibujo: {hoja1.get('tipo_plano') or a.get('tipo_plano') or 'no determinado'}",
        f"- Lista aplicada: {a.get('lista') or '—'}",
        f"- NO APLICA: " + ("; ".join(f"{h['criterio_codigo']} ({h['evidencia']})" for h in no_aplica[:40]) or "—"),
        "", "## Información general del plano / General drawing information", "", NOTA_GENERAL, "",
        "| Grupo | Dato / Item | Valor / Value |", "|---|---|---|",
        *[f"| {_md(g)} | {_md(es)} / {_md(en)} | {_md(v)} |" for g, es, en, v in referencia.informacion_general(a, hallazgos)],
        "", "## 2. Entrada", "| Archivo | Revisión | SHA-256 | Hojas | Formato |", "|---|---|---|---|---|",
        f"| {_md(a['archivo_nombre'])} | {_md(a['revision_declarada'] or 'PENDIENTE')} | {_sha(a['archivo_ruta']) if a['archivo_ruta'] else '—'} | "
        f"{a['hojas']} | {_md((a['tipo'] or '').upper())} |",
        "", "## 3. Fuentes consultadas", "| Fuente | Edición | Secciones/páginas consultadas |", "|---|---|---|",
        *[f"| {_md(n)} | {_md(ed)} | {_md(refs)} |" for n, ed, refs in _fuentes(hallazgos)],
        "", "## 4. Método de lectura y limitaciones",
        f"- Formato de entrada: {(a['tipo'] or '').upper()}; texto: {hoja1.get('texto', '—')}.",
        *[f"- {x}" for x in LIMITES],
        f"- Zonas NO VERIFICABLES: {len(no_verif)} punto(s), ver §9.",
        "", "## 5. Datos del cajetín (solo información técnica)", "| Dato | Valor observado | Consistencia |", "|---|---|---|",
        f"| Unidades | {_md({'in': 'pulgadas', 'mm': 'milímetros'}.get(hoja1.get('unidades'), 'no determinadas'))}"
        f"{_md(' (' + segun(hoja1['unidades_origen']) + ')' if hoja1.get('unidades_origen') else '')} | ver E-01 |",
        f"| Escala | {_md(campos.get('escala', '—'))} | ver D-04 |",
        f"| Proyección | {'símbolo detectado' if (hoja1.get('simbolos') or {}).get('proyeccion') else 'no detectada'} | ver B-05 |",
        f"| Tolerancia general | {_md(tol.get('texto', '—')[:120])} | ver B-04 |",
        f"| Revisión | {_md(', '.join(r['revision'] for r in hoja1.get('revisiones', [])) or 'tabla vacía')} | ver L-01 |",
        *(["", "### Partes del plano: qué se leyó", "", NOTA_PARTES, "",
           "| Hoja | Parte | Estado | Cantidad | Origen | Lectura | Qué se leyó | No se pudo leer | Puntos de la lista |",
           "|---|---|---|---|---|---|---|---|---|",
           *[f"| {_md(n)} | {_md(p['parte'])} | {_md(p['estado'])} | {_md(_cantidad(p))} | {_md(origen_parte(p))} | "
             f"{_md(p.get('lectura', ''))} | {_md(p.get('detalle', ''))} | {_md('; '.join(p.get('faltante') or []))} | "
             f"{_md(p.get('puntos', ''))} |" for n, p in filas_partes(a)]] if filas_partes(a) else []),
        *(["", "### Cajetín y fechas: cada dato verificado", "", NOTA_DATOS, "",
           "| Hoja | Dato | Valor leído | Origen | Estado | Comprobaciones |", "|---|---|---|---|---|---|",
           *[f"| {_md(n)} | {_md(_bilingue(f['dato']))} | {_md(_valor_dato(f))} | {_md(origen_de(f.get('origen'), f.get('lectura')))} | "
             f"{_md(f['estado'])} | {_md(texto_comprobaciones(f))} |"
             for n, f in filas_datos(a)]] if filas_datos(a) else []),
        *[x for n, d in (a["datos_rotulo"] or {}).items() if a["tipo"] != "juego" for x in _md_datos_hoja(n, d)],
        *(["", "### Cotas", "", NOTA_COTAS + " " + resumen_cotas(cotas), "",
           "| Hoja | Cota | Tipo | Estado | Comprobaciones |", "|---|---|---|---|---|",
           *[f"| {_md(n)} | {_md(c['cota'])} | {_md(c['tipo'])} | {_md(c['estado'])} | {_md(texto_comprobaciones(c))} |"
             for n, c in cotas if c["estado"] in ("Revisar", "Con dudas")]]
          if any(c["estado"] in ("Revisar", "Con dudas") for _, c in cotas) else
          (["", "### Cotas", "", NOTA_COTAS + " " + resumen_cotas(cotas)] if cotas else [])),
        "", "## 6. Hallazgos",
        "| ID | Hoja/vista/zona | Evidencia observada | Problema o duda | Consecuencia | Fundamento y referencia | Corrección propuesta | Prioridad | Certeza | Validación |",
        "|---|---|---|---|---|---|---|---|---|---|",
        *[f"| {h['numero']} | {_md(('Hoja ' + str(h['hoja'])) if h['hoja'] else 'Doc.')}{_md(' · ' + h['plano'] if h.get('plano') else '')}"
          f"{_md(' · ' + h['zona'] if h.get('zona') else '')} | {_md(h['evidencia'])} | {_md(h['criterio_codigo'] + ': ' + h['criterio'])} | "
          f"{_md(h.get('consecuencia') or '—')} | {_md(h.get('fundamento') or '—')} ({_md(h.get('clasificacion') or '')}) | {_md(h['recomendacion'])} | "
          f"{_md(h['prioridad'])} | {_md(h.get('certeza'))} | {_md(h['validacion'])}{_md(' — ' + h['comentario'] if h['comentario'] else '')} |"
          for h in activos],
        "", "Prioridad: alta / media / baja · Certeza: observable / inferencia / no verificable · Validación: pendiente / confirmado / descartado / requiere datos",
        "", "## 7. Lo que aprende el autor", *_o([f"- {x}" for x in sorted({h['aprendizaje'] for h in activos if h.get('aprendizaje')})], "-"),
        "", "## 8. Aciertos reutilizables", *_o([f"- {h['criterio_codigo']}: {h['evidencia']}" for h in cumple[:40]], "-"),
        "", "## 9. No comprobado", *_o([f"- {h['criterio_codigo']} (hoja {h['hoja'] or 'doc.'}): {h['evidencia']}" for h in no_verif], "-"),
        "", "## 10. Preguntas para el responsable / senior",
        *_o([f"{i}. {h['criterio_codigo']}: {h['evidencia']}"
             for i, h in enumerate([h for h in activos if h.get('certeza') == 'Inferencia'][:15], 1)], "1."),
        "", "## 11. Lista de verificación aplicada", "| Bloque | Cumple | Hallazgo | No verificable | No aplica |", "|---|---|---|---|---|",
        *[f"| {_md(b)} | {c['Cumple']} | {c['Hallazgo']} | {c['No verificable']} | {c['No aplica']} |" for b, c in resumen_lista(hallazgos).items()],
    ]
    if descartados:
        lineas += ["", "## Anexo. Hallazgos descartados por el revisor", "| ID | Punto | Evidencia | Motivo | Validado por |", "|---|---|---|---|---|",
                   *[f"| {h['numero']} | {_md(h['criterio_codigo'])} | {_md(h['evidencia'])} | {_md(h['comentario'])} | {_md(h['validado_por'])} |"
                     for h in descartados]]
    Path(ruta_salida).write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return Path(ruta_salida)


def _celda_excel(v):
    """Valor que openpyxl acepta: los caracteres de control de un texto leído (OCR, fuentes de AutoCAD) hacían fallar todo
    el libro; una lista o un diccionario va como texto."""
    if isinstance(v, (list, tuple, set, dict)):
        v = ", ".join(map(str, v)) if not isinstance(v, dict) else json.dumps(v, ensure_ascii=False, default=str)
    return ILLEGAL_CHARACTERS_RE.sub("", v) if isinstance(v, str) else v


def _libro_hojas(libro):
    encabezado = Font(bold=True, color="FFFFFF")
    relleno = PatternFill("solid", fgColor=AZUL[1:])
    borde = Border(bottom=Side(style="thin", color="D9D9D9"))

    def hoja(nombre, columnas, filas, anchos):
        ws = libro.create_sheet(nombre)
        ws.append(columnas)
        for c in ws[1]:
            c.font, c.fill = encabezado, relleno
            c.alignment = Alignment(vertical="center", wrap_text=True)
        for f in filas:
            ws.append([_celda_excel(v) for v in f])
        for fila in ws.iter_rows(min_row=2):
            for c in fila:
                c.alignment = Alignment(vertical="top", wrap_text=True)
                c.border = borde
        for i, ancho in enumerate(anchos, 1):
            ws.column_dimensions[get_column_letter(i)].width = ancho
        ws.freeze_panes = "A2"
        if filas:
            ws.auto_filter.ref = ws.dimensions
        return ws
    return hoja


def generar_excel(db, analisis_id, ruta_salida):
    a = db.obtener_analisis(analisis_id)
    hallazgos = db.hallazgos(analisis_id)
    libro = Workbook()
    libro.remove(libro.active)
    hoja = _libro_hojas(libro)
    hoja("Resumen", ["Dato", "Valor"], [
        ["Código", a["codigo"]], ["Archivo", a["archivo_nombre"]], ["Número de plano", a.get("numero_plano") or ""],
        ["Tipo de plano", a.get("tipo_plano") or ""], ["Proyecto", a.get("proyecto") or ""], ["Revisión declarada", a["revision_declarada"]],
        ["Lista de verificación", a.get("lista") or ""], ["Hojas", a["hojas"]], ["Fecha de análisis", a["fecha"]],
        ["Analizado por", a["usuario"]], ["Estado", a["estado"]], ["Resumen", a["resultado"]], ["Prioridad alta", a.get("altas")],
        ["Prioridad media", a.get("medias")], ["Prioridad baja", a.get("bajas")], ["No verificables", a["no_verificables"]],
        ["No aplica", a.get("no_aplica")], ["Comentario", a.get("comentario") or ""], ["Aviso", AVISO]], [28, 90])
    hoja("Información general", ["Grupo", "Dato", "Item", "Valor / Value"],
         [list(x) for x in referencia.informacion_general(a, hallazgos)], [24, 30, 30, 110])
    hoja("Hallazgos", ["#", "Plano", "Hoja", "Zona", "Código", "Bloque", "Punto", "Resultado", "Prioridad", "Certeza", "Nivel", "Evidencia",
                       "Consecuencia", "Fundamento", "Clasificación", "Corrección", "Aprendizaje", "Ubicación", "Confianza", "Origen",
                       "Validación", "Comentario", "Validado por", "Fecha validación"],
         [[h["numero"], h.get("plano", ""), h["hoja"] or "Documento", h.get("zona", ""), h["criterio_codigo"], h["categoria"], h["criterio"],
           h["resultado"], h["prioridad"], h.get("certeza", ""), h.get("nivel", ""), h["evidencia"], h.get("consecuencia", ""),
           h.get("fundamento", ""), h.get("clasificacion", ""), h["recomendacion"], h.get("aprendizaje", ""), h["ubicacion"],
           h["confianza"], h["origen"], h["validacion"], h["comentario"], h["validado_por"], h["fecha_validacion"]] for h in hallazgos],
         [5, 22, 9, 14, 8, 18, 40, 13, 9, 12, 11, 60, 30, 26, 8, 36, 30, 22, 9, 8, 12, 30, 14, 18])
    datos_hojas = [(n, d) for n, d in (a["datos_rotulo"] or {}).items()] if a["tipo"] != "juego" else []
    if filas_partes(a):
        hoja("Partes del plano", ["Hoja", "Parte", "Estado", "Cantidad", "Origen", "OCR (contraste)", "Lectura", "Qué se leyó",
                                  "No se pudo leer", "Puntos de la lista"],
             [[n, p["parte"], p["estado"], _cantidad(p), origen_parte(p), p.get("ocr", ""), p.get("lectura", ""),
               p.get("detalle", ""), "; ".join(p.get("faltante") or []), p.get("puntos", "")] for n, p in filas_partes(a)],
             [6, 18, 16, 16, 22, 30, 30, 80, 36, 40])
    if datos_hojas:
        hoja("Lectura de las hojas", ["Hoja", "Lectura"], [[n, x.strip()] for n, d in datos_hojas for x in lineas_lectura(n, d)],
             [6, 140])
    if filas_datos(a):
        hoja("Cajetín y fechas", ["Hoja", "Grupo", "Dato", "Valor leído", "Todos los valores", "Origen", "OCR (contraste)",
                                  "Estado", "Lectura", "Comprobaciones", "Puntos de la lista"],
             [[n, f["grupo"], _bilingue(f["dato"]), f["valor"], ", ".join(f.get("valores") or []), origen_de(f.get("origen"), f.get("lectura")),
               texto_estado(f.get("ocr")), f["estado"], f.get("lectura", "") + (f"; {f['como']}" if f.get("como") else ""),
               texto_comprobaciones(f), ", ".join(f.get("codigos", []))] for n, f in filas_datos(a)],
             [6, 16, 22, 34, 30, 20, 30, 12, 34, 80, 14])
    else:
        hoja("Cajetín", ["Hoja", "Campo", "Valor", "Todos los valores", "Origen"],
             [[n, nombre_campo(k), v, ", ".join(vs), o] for n, d in (a["datos_rotulo"] or {}).items()
              for k, v, vs, o, _ in campos_cajetin(d)],
             [8, 22, 60, 30, 20])
    if datos_hojas:
        hoja("Revisiones", ["Hoja", "Rev.", "Fecha", "Descripción", "Responsables", "Origen"],
             [[n, r, f, ds, ", ".join(rs), o] for n, d in datos_hojas for r, f, ds, rs, o in filas_revisiones(d)],
             [6, 8, 14, 60, 40, 20])
    cotas = filas_cotas(a, hallazgos)
    if cotas:
        hoja("Cotas", ["Hoja", "Cota", "Tipo", "Tolerancia", "Estado", "Frente a lo dibujado", "Origen", "OCR (contraste)",
                       "Comprobaciones"],
             [[n, c["cota"], c["tipo"], c.get("tolerancia", ""), c["estado"],
               {"coincide": "Coincide", "distinta": "No coincide", "no_medible": "No se compara"}.get(c.get("dibujo"), ""),
               c.get("origen", ""), texto_estado(c.get("ocr")), texto_comprobaciones(c)] for n, c in cotas],
             [6, 30, 14, 14, 12, 16, 20, 30, 90])
    filas = []
    for n, d in (a["datos_rotulo"] or {}).items():
        for t in d.get("tablas", []):
            for f in t.get("filas", []):
                filas.append([n, t["tipo"], t.get("titulo", "")] + [f.get(k, "") for k in ("item", "cantidad", "parte", "descripcion",
                                                                                          "material", "especificacion", "revision", "fecha")]
                             + [otros_datos(t, f), t.get("origen") or origen_base(d)])
    hoja("Tablas", ["Hoja", "Tipo", "Título", "Ítem/Rev.", "Cant.", "Parte/Plano", "Descripción", "Material", "Especificación", "Revisión",
                    "Fecha", "Otros datos", "Origen"], filas, [6, 12, 30, 8, 6, 18, 40, 20, 30, 8, 12, 60, 20])
    filas = [[n, num, texto, padre, b, o] for n, d in datos_hojas for b, num, texto, padre, o in filas_notas(d)]
    if filas:
        hoja("Notas", ["Hoja", "N.º", "Nota", "Subnota de la nota", "Bloque", "Origen"], filas, [6, 8, 100, 10, 24, 20])
    filas = []
    for n, d in (a["datos_rotulo"] or {}).items():
        for v in d.get("vistas", []):
            x = datos_vista(v, origen_base(d))
            filas.append([n, x["nombre"], v.get("rotulo") or "", v.get("leyenda") or "", x["tipo"], x["identificador"],
                          x["referencia"], x["escala_escrita"] if x["escala_escrita"] != "—" else "", x["equivale"],
                          v.get("escala") or "", x["nota_escala"], x["origen"], "Sí" if v.get("fuera") else ""])
    hoja("Vistas", ["Hoja", "Vista", "Rótulo leído", "Leyenda", "Tipo", "N.º / pieza", "Plano de referencia", "Escala escrita",
                    "Equivale a", "Escala real (CAD)", "Lectura de la escala", "Origen", "Fuera de la hoja"], filas,
         [6, 36, 40, 24, 16, 9, 18, 14, 10, 12, 20, 20, 10])
    filas = [[n] + list(fila) for n, d in datos_hojas for fila in filas_objetos(d)]
    if filas:
        hoja("Globos y símbolos", ["Hoja", "Objeto", "Número / dato", "Referencia", "Origen", "Confianza"], filas,
             [6, 30, 20, 18, 20, 10])
    # cada dato con lo que el OCR lee impreso en su zona (contraste.py)
    filas = [[n, parte, dato, valor, (x or {}).get("texto", ""), (x or {}).get("estado", "—"),
              "" if not x else f"{x.get('parecido', 0):.0%}"]
             for n, d in datos_hojas if (d.get("contraste") or {}).get("hecho") for parte, dato, valor, x in datos_comparados(d)]
    if filas:
        hoja("Contraste OCR", ["Hoja", "Parte", "Dato", "Texto del PDF", "Lo que lee el OCR en su zona", "Resultado", "Parecido"],
             filas, [6, 18, 30, 60, 60, 12, 10])
    hoja("Historial", ["Fecha", "Usuario", "Acción", "Detalle"],
         [[x["fecha"], x["usuario"], x["accion"], x["detalle"]] for x in db.historial(analisis_id)], [20, 16, 14, 80])
    libro.save(str(ruta_salida))
    return Path(ruta_salida)


ORIGENES = {
    "Escrito en el plano": "texto del PDF o del DXF tal como está escrito en el plano",
    "Extraído del CAD": "objetos del archivo de Inventor (.idw): textos, vistas con su escala real, cotas y globos",
    "Inferido": "leído con OCR o reconocido por visión, o deducido (número de nota por el orden, unidades por las cotas); "
                "se confirma en el plano",
}


def generar_json(db, analisis_id, ruta_salida):
    """Todo lo leído de cada hoja (cada parte con su origen, el inventario de partes y la lectura de la hoja) y los
    hallazgos, en JSON para revisarlo o usarlo en otras herramientas. Lleva el aviso: no certifica que el plano cumpla."""
    a = db.obtener_analisis(analisis_id)
    claves = ("codigo", "archivo_nombre", "tipo", "hojas", "numero_plano", "tipo_plano", "proyecto", "lista", "lote",
              "numero_declarado", "revision_declarada", "disciplina", "fecha", "usuario", "duracion", "estado", "resultado",
              "altas", "medias", "bajas", "no_verificables", "no_aplica", "total", "comentario")
    salida = {
        "aplicacion": f"{NOMBRE_COMPLETO} {VERSION}", "exportado": datetime.now().isoformat(timespec="seconds"), "aviso": AVISO,
        "origenes": ORIGENES, "analisis": {k: a.get(k) for k in claves}, "advertencias": a.get("advertencias") or [],
        "hojas": a.get("datos_rotulo") or {},
        "hallazgos": [{k: v for k, v in h.items() if k != "severidad"} for h in db.hallazgos(analisis_id)],
    }
    Path(ruta_salida).write_text(json.dumps(salida, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return Path(ruta_salida)


def exportar_listado(filas, ruta_salida):
    libro = Workbook()
    ws = libro.active
    ws.title = "Análisis"
    columnas = [("codigo", "Código", 22), ("fecha", "Fecha", 18), ("archivo_nombre", "Archivo", 36), ("numero_plano", "Número", 14),
                ("tipo_plano", "Tipo", 7), ("proyecto", "Proyecto", 26), ("lista", "Lista", 30), ("revision_declarada", "Rev.", 7),
                ("hojas", "Hojas", 7), ("resultado", "Resumen", 30), ("altas", "Alta", 7), ("medias", "Media", 7), ("bajas", "Baja", 7),
                ("no_verificables", "No verif.", 9), ("estado", "Estado", 22), ("usuario", "Usuario", 14), ("lote", "Lote", 22)]
    ws.append([c[1] for c in columnas])
    for c in ws[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor=AZUL[1:])
    for f in filas:
        ws.append([f.get(c[0]) for c in columnas])
    for i, c in enumerate(columnas, 1):
        ws.column_dimensions[get_column_letter(i)].width = c[2]
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    libro.save(str(ruta_salida))
    return Path(ruta_salida)
