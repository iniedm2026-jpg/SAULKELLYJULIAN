"""Verificaciones de la lista de Diseño de Máquinas (lista_dm.py) sobre el modelo del plano.

Cada función recibe el contexto y el criterio y devuelve hallazgos con su certeza:
- Observable: dato leído del plano (texto, tabla, vista o símbolo).
- Inferencia: conclusión razonada que el senior debe confirmar.
- No verificable: la aplicación no puede decidirlo; se indica qué revisar.
Los criterios «Guarda» no producen resultados: son límites de la revisión que se listan en el informe.
"""
from __future__ import annotations

import difflib
import math
import re
from collections import Counter

from . import cajetin, estructura, ingenieria, marco, ortografia, referencia, relectura, revisiones, simbolos, verificacion, vision, zonas
from .base_texto import horizontal, renglones_texto
from .marco import rotulos_zona  # noqa: F401 (lo usan las pruebas)
from .unidades import NOTA_MM, NOTA_PULGADAS, unidades, unidades_y_origen  # noqa: F401 (unidades: interfaz anterior)
from . import cotas as lectura_cotas
from .criterios import FORMATOS, ubicacion
from .documento import normalizar
from .modelos import Hallazgo
from .vision import contiene, expandir, union

TIPOS_PLANO = {"E": "ensamble / mecanismo", "P": "partes", "H": "hidráulico / neumático", "L": "lista de planos y notas"}
MATERIAL = (r"\b(ASTM|AISI|SAE|UNS|ACERO|STEEL|IRON|HIERRO|FUNDICION|BRONCE|BRONZE|COPPER|COBRE|LATON|BRASS|MONEL|NICKEL|"
            r"ALUMIN\w*|INOX\w*|STAINLESS|NYLON|EPDM|RUBBER|CAUCHO|NEOPRENE|PHENOLIC|FENOLIC\w*|PTFE|TEFLON|ASME|ANSI|ISO|DIN|"
            r"JIS|SEE\s+(DRAWING|DWG|NOTE|ASSEMBLY)|VER\s+(PLANO|NOTA|HOJA)|DWG\.?|PLANO|EXISTING|EXISTENTE|COMMERCIAL|COMERCIAL|"
            # otros materiales y la identificación de una parte comprada (número de inventario o de catálogo, modelo)
            r"FIBRA|FIBERGLASS|FRP|GRP|HDPE|UHMW\w*|POLIETILENO|POLYETHYLENE|PVC|ACRILIC\w*|ACRYLIC|MADERA|WOOD|CONCRETO|"
            r"CONCRETE|VIDRIO|GLASS|INVENTARIO|INVENTORY|STOCK|CATALOG\w*|CATALOGO|MODEL\w*|MODELO|P/N|PART\s+(NO|NUMBER)|"
            # la norma de una pieza comercial («TUERCA … SEGÚN AS 2465», «BS 4190», «EN 14399»)
            r"(?:AS|BS|EN|CSA|API|MSS|AWWA|IEC|NEMA)\s*-?\s*\d{2,})\b")
PINTURA = r"\b(PAINT\w*|PINTUR\w*|COAT\w*|RECUBR\w*|METALLIZ\w*|METALIZ\w*|ANTICORROS\w*|PRIMER|IMPRIMANTE|SSPC|EPOXY|EPOXI\w*|GALVANIZ\w*)\b"
# una capa de pintura lleva color; un recubrimiento metálico (galvanizado, metalizado, zincado) no tiene color que indicar
CAPA_DE_PINTURA = (r"\b(PAINT\w*|PINTUR\w*|PRIMER|IMPRIMANTE|EPOX\w*|ESMALTE|ENAMEL|POLIURETAN\w*|POLYURETHANE|TOPCOATS?|"
                   r"COATS|CAPAS?\s+DE\s+(ACABADO|FONDO)|ACABADO\s+FINAL)\b")
RECUBRIMIENTO_METALICO = (r"\b(GALVANIZ\w*|METALLIZ\w*|METALIZ\w*|ZINCAD\w*|ZINC\s+PLAT\w*|CADMI\w*|ANODIZ\w*|CROMAD\w*|"
                          r"CHROME\s+PLAT\w*|NIQUELAD\w*|NICKEL\s+PLAT\w*)\b")


def espesor_de_recubrimiento(texto):
    """El texto da el espesor de la pintura o del recubrimiento: «DFT», micras, una cifra en mils («25 MIL», «4-6 MILS») o
    «espesor» / «thickness» junto a la palabra del recubrimiento. «THICKNESS -0 +20%» del bloque de tolerancias, «1/2 DE
    ESPESOR» de una placa o la norma «MIL-C-16173» no son el espesor de la pintura."""
    if re.search(r"\b(DFT|MICRON\w*|MICRAS|MICROMET\w*)\b|\d\s*MILS?\b(?!-)", texto):
        return True
    for m in re.finditer(r"\b(ESPESOR\w*|THICK\w*)\b", texto):
        # la misma oración: entre el punto y seguido anterior y el siguiente, a no más de 80 caracteres
        inicio = max(texto.rfind(". ", 0, m.start()) + 1, m.start() - 80)
        fin = texto.find(". ", m.end())
        fin = min(fin if fin >= 0 else len(texto), m.end() + 80)
        if re.search(PINTURA, texto[inicio:fin]):
            return True
    return False


# marcas del trazador o de la imprenta que van fuera del papel a propósito (líneas de corte del pliego, registro)
MARCA_PLOTEO = (r"^(LINEAS?\s+DE\s+CORTE|MARCAS?\s+DE\s+(CORTE|REGISTRO)|CUT(TING)?\s*LINES?|CUT\s+HERE|TRIM(\s+LINES?|\s+MARKS?)?|"
                r"CROP(\s+MARKS?)?|REGISTRATION(\s+MARKS?)?|BLEED(\s+LINE)?)\s*$")


# ------------------------------------------------------------------ contexto y resultados
class ContextoDM:
    def __init__(self, doc, declarados, config, anterior=None):
        self.doc = doc
        self.declarados = declarados
        self.config = config
        self.anterior = anterior  # modelo de la revisión anterior del mismo plano (para L-03)
        self._imgs = {}
        self.tipo = {}
        self.unidades = {}
        # de dónde salen las unidades de cada hoja (unidades.unidades_y_origen o «geometría de las cotas» en un .idw)
        self.unidades_origen = {}

    def img(self, hoja):
        if hoja.numero not in self._imgs:
            self._imgs[hoja.numero] = vision.ImagenHoja(hoja)
        return self._imgs[hoja.numero]

    def hojas(self):
        return self.doc.hojas


class Zonas(tuple):
    """Recuadro que abarca varias zonas precisas (``partes``): se usa como una caja, y el hallazgo marca cada parte."""
    partes = ()


def zonas_de(cajas):
    """Las cajas de los elementos que señala un hallazgo (cada cota, cada abreviatura, cada título): su unión, que sirve
    para describir la ubicación, con las cajas una por una para marcarlas en la hoja. None si no hay ninguna."""
    partes = []
    for c in cajas or []:
        if c and tuple(c) not in partes:
            partes.append(tuple(float(v) for v in c))
    if not partes:
        return None
    z = Zonas(union(partes))
    z.partes = tuple(partes)
    return z


def h(crit, resultado, hoja=0, evidencia="", caja=None, recomendacion="", certeza="Observable", consecuencia="",
      aprendizaje="", zona="", confianza=None, prioridad=None, origen="Regla", plano="", cajas=None):
    """Resultado de un punto. ``caja``: dónde está (una caja o zonas_de(...) con sus partes); ``cajas``: zonas precisas."""
    if confianza is None:
        confianza = {"Observable": 85, "Inferencia": 60, "No verificable": 30}.get(certeza, 60)
    partes = [tuple(c) for c in (cajas or getattr(caja, "partes", None) or []) if c]
    if partes and not caja:
        caja = union(partes)
    caja = tuple(caja) if caja else None
    if caja and (caja[2] - caja[0]) * (caja[3] - caja[1]) > 0.3:
        caja = None  # un recuadro que cubre media hoja no ayuda a ubicar: la evidencia lo describe y se marca cada parte
    if len(partes) <= 1:
        partes = []  # una sola zona es la caja
    lugar = ubicacion(caja) if hoja else "Documento completo"
    if hoja and partes:
        lugar = f"{len(partes)} zonas señaladas en la hoja" + (f", alrededor de {lugar[0].lower()}{lugar[1:]}" if caja else "")
    return Hallazgo(
        criterio_codigo=crit["codigo"], categoria=crit["categoria"], criterio=crit["descripcion"],
        prioridad=prioridad or crit.get("prioridad") or crit.get("severidad") or "Media", resultado=resultado, hoja=hoja,
        evidencia=evidencia, ubicacion=lugar, caja=caja,
        recomendacion=recomendacion, confianza=int(confianza), origen=origen, certeza=certeza,
        fundamento=crit.get("fuente", ""), clasificacion=crit.get("clasificacion", ""), consecuencia=consecuencia,
        aprendizaje=aprendizaje, nivel=crit.get("nivel", "Automático"), plano=plano, zona=zona, cajas=partes)


NOTAS_GENERALES = r"\b(GENERAL\s+NOTES|NOTAS\s+GENERALES|NOTAS|NOTES)\b"


def zona_notas(hoja):
    """Dónde agregar una nota que falta: el bloque de notas generales (o el bloque de notas más grande) de la hoja. None si
    no tiene notas o si el bloque cubre media hoja."""
    bloques = [n for n in hoja.notas if n.get("caja") and n["caja"][0] < 1.0]
    if not bloques:
        return None
    generales = [n for n in bloques if re.search(NOTAS_GENERALES, normalizar(n.get("titulo") or ""))]
    n = max(generales or bloques, key=lambda n: len(n.get("items") or []))
    c = n["caja"]
    return tuple(c) if (c[2] - c[0]) * (c[3] - c[1]) <= 0.3 else None


def cajas_con(hoja, patron, maximo=15):
    """Cajas de los textos visibles de la hoja cuyo texto normalizado cumple ``patron`` (en el orden de la hoja)."""
    return [t.caja for t in sorted(visibles(hoja), key=lambda t: (round(t.cy, 2), t.cx)) if re.search(patron, t.norm)][:maximo]


def p(crit, clave, defecto=None):
    return (crit.get("parametros") or {}).get(clave, defecto)


def visibles(hoja):
    return [t for t in hoja.textos if not t.fuera]


def texto_hoja(hoja):
    return " ".join(t.norm for t in visibles(hoja))


def texto_notas(hoja):
    """Texto normalizado de las notas de la hoja, con sus subpuntos («1.1», «2.10»: la nota principal no los trae)."""
    partes = []
    for n in hoja.notas:
        if n.get("caja") and n["caja"][0] >= 1.0:
            continue
        renglones = [n.get("titulo") or ""]
        for i in n["items"]:
            renglones.append(i.get("texto") or "")
            renglones += [s.get("texto") or "" for s in i.get("subnotas", [])]
        partes.append(" ".join(normalizar(x) for x in renglones if x))
    return " ".join(partes)


def vistas_visibles(hoja):
    return [v for v in hoja.vistas if not v.get("fuera")]


def _lista(items, n=6):
    items = list(items)
    texto = "; ".join(str(x) for x in items[:n])
    return texto + (f" y {len(items) - n} más" if len(items) > n else "")


def escala_texto(e):
    if not e:
        return "?"
    if e >= 1:
        return f"{e:g}:1" if abs(e - round(e)) < 1e-6 else f"{e:.3g}:1"
    inv = 1 / e
    return f"1:{round(inv):g}" if abs(inv - round(inv)) < 0.02 else f"1:{inv:.3g}"


def valor_escala_texto(s):
    a, _, b = s.partition(":")
    try:
        return float(a) / float(b)
    except (ValueError, ZeroDivisionError):
        return None


# ------------------------------------------------------------------ preparación de cada hoja
def preparar_hoja(ctx, hoja, criterios=None):
    if relectura.aplica(hoja) or hoja.lectura.get("fuente_ocr") == "mixta":  # escaneo u hoja mixta: segunda lectura
        dets = simbolos.detecciones(hoja, ctx.config) or []
        relectura.mejorar(hoja, ctx.config, [d["caja"] for d in dets if d["clase"] == "globo"],
                          vision.detectar_marco(ctx.img(hoja)))
    estructura.completar(hoja)  # celdas del cajetín y las tablas desde las líneas del archivo (hojas vectoriales)
    zonas.analizar(hoja)
    cajetin.leer(hoja, ctx.img(hoja), (ctx.config.get("patron_numero") or cajetin.PATRON_NUMERO))
    if not hoja.anotaciones:  # «VIEWS AND NOTES» del cajetín no es el título de una vista
        hoja.vistas = [v for v in hoja.vistas if v.get("origen") == "idw" or not en_cajetin(hoja, v.get("caja_etiqueta"))]
    hoja.simbolos = simbolos.detectar(hoja, ctx.config)
    if not hoja.globos:  # escaneos: globos del detector con número leído
        hoja.globos = simbolos.globos_detectados(hoja)
    if not hoja.anotaciones:  # sin objetos de Inventor: las cotas se buscan sin el cajetín, los símbolos ni el margen
        hoja.cotas = zonas.cotas(hoja)
    ctx.tipo[hoja.numero] = tipo_plano(hoja)
    unidad, origen = unidades_y_origen(hoja)
    ctx.unidades[hoja.numero] = unidad
    if unidad:
        ctx.unidades_origen[hoja.numero] = origen
    if hoja.anotaciones:  # .idw: cada cota lineal o de diámetro se compara con la longitud dibujada (cotas.py)
        por_geometria = lectura_cotas.medir(hoja, ctx.unidades[hoja.numero])
        if not ctx.unidades[hoja.numero] and por_geometria:
            ctx.unidades[hoja.numero] = por_geometria
            ctx.unidades_origen[hoja.numero] = "geometría de las cotas"
    bloque = next((t for t in hoja.tablas if t["tipo"] == "revisiones"), None)
    # «responsables»: los nombres de cada fila (diseñó, verificó, revisó, presentó, aprobó), uno por persona
    hoja.revisiones = [{"revision": f.get("revision", ""), "fecha": f.get("fecha", ""), "descripcion": f.get("descripcion", ""),
                        "responsables": list(f.get("_responsables") or []), "caja": f.get("_caja")}
                       for f in (bloque or {}).get("filas", [])]
    # dónde van las revisiones (tabla con sus filas vacías y casilla REV.), aunque no haya ninguna escrita
    hoja.espacio_revisiones = revisiones.ubicar(hoja)


def rotulo_plausible(hoja):
    """El rótulo leído, si tiene tamaño de cajetín. Un recuadro que cubre más del 15 % de la hoja no es un cajetín (ni la
    franja inferior de lado a lado llega a tanto): sale de juntar un dato leído en el dibujo («VER NUMERACIÓN EN PLANO
    5184-0002-M-0002») con el cajetín, y tomarlo quitaría las vistas de esa zona."""
    r = hoja.rotulo
    return r if r and (r[2] - r[0]) * (r[3] - r[1]) <= 0.15 else None


def cajas_cajetin(hoja):
    """Cajas del cajetín: el rótulo y la de cada dato leído, por separado. Con un rótulo en L (franja inferior y columna
    derecha) la caja que las envuelve a todas cubre la zona libre donde van los títulos de vista. No cuentan los datos
    leídos fuera del cajetín (motivo_fuera_del_cajetin); sí los mal asignados dentro de él («ING.» de un nombre)."""
    return [c for c in [rotulo_plausible(hoja)] + [d.get("caja") for k, d in hoja.datos_rotulo.items()
                                                   if d.get("valor") and not motivo_fuera_del_cajetin(hoja, k)] if c]


def en_cajetin(hoja, caja):
    """El centro de la caja cae en el rótulo o en la celda de un dato del cajetín."""
    if not caja:
        return False
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    return any(contiene(c, cx, cy) for c in cajas_cajetin(hoja))


def dato_es_cota(hoja, d):
    """Un dato del cajetín sin etiqueta (tomado por su forma y posición) que es una cota del dibujo («1/16» junto al
    cajetín leído como «hoja 1 de 16»): no es un dato del cajetín."""
    caja = (d or {}).get("caja")
    if not caja or not d.get("sin_etiqueta"):
        return False
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    return any(c.get("caja") and contiene(expandir(c["caja"], 0.001), cx, cy) for c in hoja.cotas)


def dato_cajetin(hoja, clave):
    """Dato del cajetín ({valor, caja, …}) o {} si no está o si lo leído no se toma como tal (motivo_dato_dudoso): una
    cota del dibujo, la escala del título de una vista, una palabra de una nota («VER PLANO 5184-1265»), un nombre leído a
    medias («ING.») o el título leído sobre las firmas."""
    d = hoja.datos_rotulo.get(clave) or {}
    return {} if motivo_dato_dudoso(hoja, clave) else d


def renglones(hoja, textos=None):
    """Renglones de la hoja: los textos horizontales de una misma fila unidos (el PDF puede entregar cada palabra por
    separado: «SIN» «ESCALA»). Los de toda la hoja se calculan una vez por hoja."""
    if textos is not None:
        return renglones_texto([t for t in textos if t.texto.strip()])
    guardado = getattr(hoja, "_renglones_reglas", None)
    if guardado and guardado[0] == len(hoja.textos):
        return guardado[1]
    lineas = renglones_texto([t for t in visibles(hoja) if t.texto.strip()])
    try:
        hoja._renglones_reglas = (len(hoja.textos), lineas)
    except AttributeError:  # un objeto sin atributos libres: se recalcula cada vez
        pass
    return lineas


def _renglon_de(lineas, caja):
    """Renglón que contiene el centro de la caja, o None."""
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    return next((r for r in lineas if contiene(expandir(r.caja, 0.0005), cx, cy)), None)


# título de una vista, sección o detalle («VISTA FRONTAL», «SECCIÓN A-A», «7B. BRIDA DE APRIETE», «DETAIL - KNUCKLE»)
TITULO_VISTA = (r"^(\d{1,3}[A-Z]{0,2}\.\s+[A-Z]|VISTAS?\b|SECCION\b|CORTE\b|DETALLES?\b|PLANTA\b|ELEVACION\b|ISOMETRIC\w*|"
                r"EXPLOSION\b|MODELO\s+3D|VIEWS?\b|SECTION\b|DETAILS?\b|PLAN\b|ELEVATION\b|ISO\s+VIEW)")
# palabras que, delante de un rótulo, lo vuelven parte de una frase: «VER PLANO 5184-1265», «SIN ESCALA», «SEE DWG»,
# «… EN PLANO 5184-0002-M-0002»; y renglones que remiten a otro plano («VER NUMERACIÓN EN PLANOS …», «SEE DWG …»)
ANTES_DE_ROTULO = r"\b(VER|SEE|SIN|REFER|REF|REFERENCIA|SEGUN|PER|NOT\s+TO|EN|IN|ON)\s*$"
RENGLON_REMITE = r"^(VER|SEE|REFER|REFERIRSE|CONSULTAR)\b"


def dato_en_vista(hoja, d, lineas=None):
    """El dato «del cajetín» está en el título de una vista («ESCALA 1/2"=1'» bajo «7B. BRIDA DE APRIETE / VISTA
    FRONTAL»): es la escala de esa vista, no la del cajetín. Sus comparaciones no son fiables. Se reconoce por las vistas
    leídas o, si la vista no se reconoció, por el renglón de título que tiene justo encima."""
    caja = (d or {}).get("caja")
    if not caja:
        return False
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    if any(v.get("caja_etiqueta") and contiene(expandir(v["caja_etiqueta"], 0.002), cx, cy) for v in vistas_visibles(hoja)):
        return True
    rotulo = d.get("caja_etiqueta") or caja
    cajetin_leido = rotulo_plausible(hoja)
    if cajetin_leido and contiene(cajetin_leido, (rotulo[0] + rotulo[2]) / 2, (rotulo[1] + rotulo[3]) / 2):
        return False  # dentro del cajetín leído
    lineas = renglones(hoja) if lineas is None else lineas
    propio = _renglon_de(lineas, rotulo)
    if propio is None:
        return False
    alto = propio.caja[3] - propio.caja[1]
    encima = [r for r in lineas if r is not propio and 0 <= propio.caja[1] - r.caja[3] <= 1.5 * alto
              and abs(r.caja[0] - propio.caja[0]) <= 2 * alto]
    return any(re.match(TITULO_VISTA, r.norm.strip()) for r in encima)


def _etiqueta_en_frase(hoja, d, lineas=None):
    """La etiqueta del dato es una palabra de una frase del dibujo: tiene delante «VER», «SEE» o «SIN» en el mismo
    renglón («VER PLANO 5184-1265», «SIN ESCALA»). Devuelve el renglón o ""."""
    rotulo = (d or {}).get("caja_etiqueta")
    if not rotulo or d.get("sin_etiqueta"):
        return ""
    lineas = renglones(hoja) if lineas is None else lineas
    propio = _renglon_de(lineas, rotulo)
    if propio is None:
        return ""
    antes = [t for t in visibles(hoja) if contiene(expandir(propio.caja, 0.0005), t.cx, t.cy) and t.caja[2] <= rotulo[0] + 0.0005]
    texto = " ".join(t.norm for t in sorted(antes, key=lambda t: t.caja[0]))
    if rotulo_plausible(hoja) and contiene(rotulo_plausible(hoja), propio.cx, propio.cy):
        return ""  # dentro del cajetín, «NO. DE PLANO» o «PLANO EN …» son rótulos
    return propio.texto if re.search(ANTES_DE_ROTULO, texto) or re.match(RENGLON_REMITE, propio.norm.strip()) else ""


def motivo_dato_dudoso(hoja, clave):
    """Por qué un dato leído «del cajetín» no se toma como tal ("" si no hay motivo): se leyó fuera del cajetín (una cota
    del dibujo junto a él, la escala del título de una vista o una palabra de una nota) o dentro de él pero a medias o
    en el campo equivocado (el título profesional sin el nombre, el título del plano leído sobre los nombres). Esos datos
    no se comparan ni cuentan como presentes: B-03 y B-11 los informan como lecturas dudosas."""
    d = hoja.datos_rotulo.get(clave) or {}
    if not d:
        return ""
    if clave in verificacion.PERSONAS and d.get("valor") and not d.get("valores") and \
            re.fullmatch(verificacion.NO_ES_NOMBRE, normalizar(d["valor"]).strip()):
        # «ING.» de «ING. JUAN A. PÉREZ» o «DE» de «M. C. DE LEÓN»: la lectura tomó un título o una palabra suelta
        return f"«{d['valor']}» no es un nombre: la lectura tomó solo un título o una palabra del nombre"
    if clave in ("titulo", "proyecto") and d.get("valor") and d.get("caja"):
        # el título y los nombres van en recuadros distintos: si la caja del título cubre las de dos o más personas, la
        # lectura tomó la columna de las firmas (el nombre y el cargo impresos bajo cada línea)
        encima = [k for k in verificacion.PERSONAS if _cubre(d["caja"], (hoja.datos_rotulo.get(k) or {}).get("caja"), 0.25)]
        if len(encima) >= 2:
            return (f"«{d['valor'][:40]}» se leyó sobre {len(encima)} campos de nombres del cajetín: la lectura mezcló el título "
                    "con las firmas")
    return motivo_fuera_del_cajetin(hoja, clave)


def motivo_fuera_del_cajetin(hoja, clave):
    """Por qué un dato «del cajetín» se leyó fuera de él ("" si no): una cota del dibujo junto al cajetín, la escala del
    título de una vista o una palabra de una nota («VER PLANO …»). Su caja no es parte del cajetín."""
    d = hoja.datos_rotulo.get(clave) or {}
    if not d:
        return ""
    if dato_es_cota(hoja, d):
        return f"«{d.get('valor')}» es una cota del dibujo junto al cajetín"
    if clave == "escala" and dato_en_vista(hoja, d):
        return f"«{d.get('valor') or d.get('etiqueta', '')}» se leyó en el título de una vista"
    frase = _etiqueta_en_frase(hoja, d)
    if frase:
        return f"se leyó en el texto «{frase[:60]}» del dibujo, no en el cajetín"
    return ""


def _cubre(a, b, minimo):
    """La caja a cubre al menos esa fracción del área de la caja b."""
    if not a or not b:
        return False
    ancho, alto = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    area = (b[2] - b[0]) * (b[3] - b[1])
    return ancho > 0 and alto > 0 and area > 0 and ancho * alto >= minimo * area


def consecutivo_hoja(hoja):
    """Consecutivo de hoja del número de plano con la estructura de la Guía (§B.6: raíz-consecutivo-disciplina-hoja,
    «5184-0002-M-0001» → «0001») o "". Ese número es el «número de la hoja» del pie de plano (Guía §5.1)."""
    numero = dato_cajetin(hoja, "numero_plano").get("valor", "")
    m = re.fullmatch(verificacion.GUIA_NUMERO, normalizar(numero).replace(" ", ""))
    return m.group(2) if m else ""


def zona_cajetin(hoja):
    """Caja del cajetín: el rótulo leído y los datos del cajetín de su misma columna (fecha, nombres, título y el número
    de plano del pie). Un dato leído fuera de esa columna (la escala del título de una vista) no la agranda. None si
    no se ubicó el rótulo."""
    def _en_columna(c, ref):
        return min(c[2], ref[2]) - max(c[0], ref[0]) >= 0.5 * max(c[2] - c[0], 1e-6)

    # un dato mal asignado dentro del cajetín (un nombre a medias, el título leído sobre las firmas) sigue marcando su lugar
    datos = [d["caja"] for k, d in hoja.datos_rotulo.items() if d.get("caja") and not motivo_fuera_del_cajetin(hoja, k)]
    rotulo = rotulo_plausible(hoja)
    if rotulo:
        return union([rotulo] + [c for c in datos if _en_columna(c, rotulo)])
    # sin un rótulo creíble: los datos del cajetín y los grupos de celdas de su columna que los tocan (logotipo,
    # encabezados, tabla de revisiones)
    zona = union(datos) if len(datos) >= 3 else None
    if not zona or (zona[2] - zona[0]) * (zona[3] - zona[1]) > 0.15:
        return None
    for _ in range(2):
        for b in hoja.bloques or []:
            if _en_columna(b, zona) and b[1] - zona[3] <= 0.03 and zona[1] - b[3] <= 0.03:
                zona = union([zona, b])
    return zona if (zona[2] - zona[0]) * (zona[3] - zona[1]) <= 0.15 else None


def rotulo_sin_valor(hoja, clave):
    """Rótulo del campo visible en la hoja («DIBUJADO:») sin dato leído: la lectura del cajetín falló, no falta el campo.
    Cuenta un rótulo con dos puntos o dentro del cajetín, fuera de la tabla de revisiones (sus encabezados repiten
    «DISEÑADO», «REVISADO»…)."""
    from .extraccion import CAMPOS
    patrones = CAMPOS.get(clave, {}).get("etiquetas", [])
    cajas_rev = [t["caja"] for t in hoja.tablas if t["tipo"] == "revisiones" and t.get("caja")]
    zona = zona_cajetin(hoja)
    for t in visibles(hoja):
        if len(t.norm.split()) > 3 or not any(re.search(p, t.norm) for p in patrones):
            continue
        if any(contiene(expandir(c, 0.002), t.cx, t.cy) for c in cajas_rev):
            continue
        if t.norm.rstrip().endswith(":") or (zona and contiene(zona, t.cx, t.cy)):
            return t.texto.strip()
    return ""


FLUIDOS = r"\b(HIDRAUL\w*|HYDRAUL\w*|OLEOHIDRAUL\w*|NEUMAT\w*|PNEUMAT\w*)\b"
ESQUEMA = r"\b(ESQUEMA\w*|SCHEMATIC\w*|DIAGRAMA?S?|CIRCUITO\w*|CIRCUITS?)\b"
# título de la hoja que la declara de ensamble o de piezas («… / DETALLE DE MARCO DE SOPORTE LARGO», «… / ENSAMBLE GENERAL»)
TITULO_ENSAMBLE = r"\b(ASSEMBLY|SUBASSEMBLY|ENSAMBLE|SUBENSAMBLE|CONJUNTO|MECANISMO|ARMADO)\b"
TITULO_PIEZAS = r"\b(DETALLES?|DETAILS?|PIEZAS?|PART\s+DETAILS?|PLANO\s+DE\s+PARTES)\b"
# vista de una pieza con su número de ítem delante («24C. BASE DEL CILINDRO», «1. Refuerzo 1», «33. TELESCOPIO UHMW-PE»)
VISTA_DE_PIEZA = r"^\d{1,3}[A-Z]{0,2}\.\s+[A-Z]"


def vistas_de_piezas(hoja):
    """Títulos de vista con el número de ítem de una pieza (el plano define esas piezas): los de las vistas leídas y los
    renglones del dibujo con esa forma que tienen debajo el tipo de vista o la escala («24. MARCO DE SOPORTE LARGO» /
    «VISTA SUPERIOR» / «ESCALA 3/4"=1'»), aunque la vista no se haya reconocido. No cuentan las notas ni las tablas."""
    # cada título cuenta una vez por lugar: dos vistas de la misma pieza («8. BRAZO PRINCIPAL» / «VISTA FRONTAL» y
    # «… / VISTA LATERAL») son dos vistas de piezas
    titulos = [v for v in vistas_visibles(hoja) if re.match(VISTA_DE_PIEZA, normalizar((v.get("etiqueta") or [v.get("nombre", "")])[0]).strip())]
    if hoja.texto_vectorial or hoja.anotaciones:
        fuera = [n["caja"] for n in hoja.notas if n.get("caja")] + [t["caja"] for t in hoja.tablas if t.get("caja")]
        lineas = renglones(hoja)
        for r in lineas:
            t = r.norm.strip()
            if not re.match(VISTA_DE_PIEZA, t) or len(t.split()) > 8 or any(contiene(c, r.cx, r.cy) for c in fuera):
                continue
            if any(v.get("caja_etiqueta") and contiene(expandir(v["caja_etiqueta"], 0.003), r.cx, r.cy) for v in titulos):
                continue  # ya es el título de una vista leída
            alto = r.caja[3] - r.caja[1]
            debajo = [x for x in lineas if 0 <= x.caja[1] - r.caja[3] <= 1.2 * alto and abs(x.caja[0] - r.caja[0]) <= 2 * alto]
            if any(re.match(r"(VISTA|VIEW|ESCALA|SCALE|SIN\s+ESCALA|NOT\s+TO\s+SCALE|SECCION|SECTION|DETALLE|DETAIL|PESO|WEIGHT)\b",
                            x.norm.strip()) for x in debajo):
                titulos.append({"etiqueta": [r.texto], "caja_etiqueta": r.caja})
    return titulos


# número de ítem al comienzo de un título de vista, con los que le siguen («6A. y 7A. POSTE», «2., 3. BARANDALES»)
ITEM_DE_TITULO = re.compile(r"(\d{1,3}[A-Z]{0,2})\.\s*(?:(?:,|Y|E|AND|&)\s+)?")


def items_en_titulos(hoja):
    """Números de ítem que encabezan los títulos de las vistas de piezas («24C. BASE DEL CILINDRO» → 24C; «6A. y 7A. POSTE»
    → 6A y 7A), escritos como los de la lista de partes (_norm_item)."""
    items = set()
    for v in vistas_de_piezas(hoja):
        titulo = normalizar((v.get("etiqueta") or [v.get("nombre", "")])[0]).strip()
        pos, numeros = 0, []
        while True:
            m = ITEM_DE_TITULO.match(titulo, pos)
            if not m or m.end() == pos:
                break
            numeros.append(_norm_item(m.group(1)))
            pos = m.end()
        # «1. VISTA FRONTAL» numera la vista, no una pieza: tras el número tiene que venir el nombre de la pieza
        if _palabras_de_nombre(titulo[pos:]):
            items.update(numeros)
    return items


def tipo_plano(hoja):
    """E (ensamble), P (partes), H (hidráulico o neumático) o L (lista de planos).

    El título de la hoja manda («ENSAMBLE GENERAL», «DETALLE DE …»). Si no lo dice, una hoja con dos o más vistas de
    piezas numeradas («24C. BASE DEL CILINDRO», «1. Refuerzo 1») es de partes aunque traiga la lista de las piezas
    que dibuja y sus globos (Anexo 33); la lista de partes o los globos sin vistas de piezas indican un ensamble. Un
    título mal leído (motivo_dato_dudoso) no cuenta."""
    titulo = normalizar(dato_cajetin(hoja, "titulo").get("valor", ""))
    if es_hidraulico(hoja, titulo):
        return "H"
    if any(t["tipo"] == "lista_planos" for t in hoja.tablas) and not vistas_visibles(hoja):
        return "L"
    ensamble, piezas = re.search(TITULO_ENSAMBLE, titulo), re.search(TITULO_PIEZAS, titulo)
    if ensamble and not piezas:
        return "E"
    if piezas and not ensamble:
        return "P"
    if len(vistas_de_piezas(hoja)) >= 2:
        return "P"
    if any(t["tipo"] == "lista_partes" for t in hoja.tablas) or hoja.globos or ensamble:
        return "E"
    return "P"


def es_hidraulico(hoja, titulo=None):
    """Plano hidráulico o neumático: lo dice el título, un rótulo corto o una vista nombra el esquema del circuito
    («ESQUEMA HIDRÁULICO», «HYDRAULIC SCHEMATIC») o se cita la simbología ISO 1219. Que una nota mencione un cilindro
    hidráulico no basta: el ensamble mecánico que lo sostiene o lo acciona sigue siendo un ensamble."""
    if titulo is None:
        titulo = normalizar(dato_cajetin(hoja, "titulo").get("valor", ""))
    if re.search(FLUIDOS, titulo):
        return True
    for t in visibles(hoja):
        if len(t.norm.split()) <= 8 and re.search(ESQUEMA, t.norm) and re.search(FLUIDOS, t.norm):
            return True
    texto = texto_hoja(hoja)
    if re.search(r"\bISO\s*1219\b", texto):
        return True
    esquemas = [v for v in vistas_visibles(hoja) if re.search(ESQUEMA, normalizar(" ".join(v.get("etiqueta") or [v.get("nombre", "")])))]
    return bool(esquemas) and bool(re.search(FLUIDOS, texto))


PARA_LISTAS =("A-03", "A-04", "I-01", "I-06", "I-07")  # además de B, J, L, N: identificación, cajetín y texto
# la correspondencia de globos e ítems vale en toda hoja con lista de partes: también en una de partes que lista las
# piezas que dibuja (Anexo 33, hojas de detalle de un juego)
CON_LISTA_DE_PARTES = ("dm_globos",)


def aplica(ctx, crit, hoja):
    t = ctx.tipo.get(hoja.numero, "P")
    if t == "L":  # hoja de lista de planos y notas, sin vistas
        return (crit["codigo"][0] in "BJLN" and crit["codigo"] != "B-04") or crit["codigo"] in PARA_LISTAS
    if t == "P" and crit.get("tipo") in CON_LISTA_DE_PARTES and any(x["tipo"] == "lista_partes" for x in hoja.tablas):
        return True
    return t in (crit.get("aplica") or "EPH")


def no_aplica(ctx, crit, hoja, motivo=""):
    t = ctx.tipo.get(hoja.numero, "P")
    return h(crit, "No aplica", hoja.numero, motivo or f"El plano es de tipo «{TIPOS_PLANO[t]}»; el punto aplica a "
             f"{', '.join(TIPOS_PLANO[x] for x in crit.get('aplica', '') if x in TIPOS_PLANO)}.", certeza="Inferencia")


def por_hoja(funcion):
    """Ejecuta la verificación hoja por hoja respetando a qué tipo de plano aplica el punto."""
    def envoltura(ctx, crit):
        salida = []
        for hoja in ctx.hojas():
            if not aplica(ctx, crit, hoja):
                salida.append(no_aplica(ctx, crit, hoja))
                continue
            r = funcion(ctx, crit, hoja)
            if r is None:
                continue
            salida.extend(r if isinstance(r, list) else [r])
        return salida
    envoltura.__name__ = funcion.__name__
    return envoltura


# ------------------------------------------------------------------ A. Identificación
@por_hoja
def v_tipo_plano(ctx, crit, hoja):
    t = ctx.tipo[hoja.numero]
    motivos = []
    piezas = vistas_de_piezas(hoja)
    if t == "P" and len(piezas) >= 2:
        motivos.append(f"{len(piezas)} vistas de piezas numeradas ({_lista(((v.get('etiqueta') or [v.get('nombre', '')])[0] for v in piezas), 3)})")
    if any(x["tipo"] == "lista_partes" for x in hoja.tablas):
        motivos.append("tiene lista de partes")
    if hoja.globos:
        motivos.append(f"{len(hoja.globos)} globos")
    if t == "L":
        motivos.append("lista de planos sin vistas")
    titulo = dato_cajetin(hoja, "titulo")  # un título mal leído no se cita como evidencia
    return h(crit, "Cumple", hoja.numero, f"Tipo identificado: {TIPOS_PLANO[t]} ({t})" + (f"; {', '.join(motivos)}" if motivos else "")
             + (f". Título: «{titulo['valor']}»." if titulo.get("valor") else "."), titulo.get("caja"), certeza="Inferencia",
             recomendacion="Confirme el tipo: define qué puntos de la lista aplican.")


@por_hoja
def v_ubicacion(ctx, crit, hoja):
    texto = texto_hoja(hoja)
    # «EQUIPO DE DISEÑO DE MÁQUINAS» es el cargo de quien revisa, en el cajetín: no dice dónde se usa el plano
    m = re.search(r"\b(SEE\s+ASSEMBLY\s*\w*|VER\s+ENSAMBLE\s*\w*|ALL\s+LOCKS|INSTALLED\s+(IN|ON|AT)\b[^.]{0,40}|SE\s+INSTALA[^.]{0,40}|"
                  r"UBICACION\s*:?\s*\w+|LOCATION\s*:?\s*\w+|EQUIPO\s*:?\s*(?!DE\s+DISENO\b)\w+|ESCLUSAS?\s+\w+|LOCKS?\b)", texto)
    if m:
        return h(crit, "Cumple", hoja.numero, f"Indica dónde se usa: «{m.group(0).strip()}».", certeza="Inferencia")
    # el pie de plano (Guía §5.1) lleva el nombre y la ubicación del proyecto antes del contenido de la hoja: con tres o
    # más renglones de título, los primeros nombran el proyecto o el equipo («Puerta Giratoria / Mecanismo … / Ensamble»)
    titulo = dato_cajetin(hoja, "titulo")
    lineas = [x.strip() for x in (titulo.get("valor") or "").split(" / ") if x.strip()]
    # con OCR, el renglón tiene que tener palabras reconocibles («Puerta Giratoria»), no ruido de la lectura
    legible = bool(lineas) and (hoja.texto_vectorial or any(len(w) >= 4 and ortografia.disponible() and ortografia.es_palabra(w)
                                                            for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]+", lineas[0])))
    if len(lineas) >= 3 and legible:
        return h(crit, "Cumple", hoja.numero, f"El título del cajetín nombra el proyecto o el equipo: «{lineas[0]}» (de «{' / '.join(lineas)}»).",
                 titulo.get("caja"), certeza="Inferencia", recomendacion="Confirme que ese renglón identifica el equipo o el lugar.")
    return h(crit, "Hallazgo", hoja.numero, "No se encontró en el plano en qué equipo, instalación o lugar se usa la pieza o el conjunto.",
             hoja.rotulo, "Indique el equipo o la instalación (p. ej. «Ver ensamble 1, plano …» o la ubicación).",
             certeza="Inferencia", consecuencia="Quien fabrica o instala no puede ubicar la pieza en su conjunto.",
             aprendizaje="Relacionar cada plano con su ensamble evita piezas huérfanas en el archivo técnico.")


def referencias_sin_disciplina(hoja, numero=""):
    """Números de planos del mismo juego escritos sin la disciplina («5184-0002-0014» donde la hoja y las demás referencias
    son raíz-consecutivo-disciplina-hoja, «5184-0002-M-0014»): el número no existe como está escrito. Se toma la
    estructura de la propia hoja o, si su número no se leyó, la de dos o más referencias con disciplina de la misma raíz.
    Solo en texto del archivo: con OCR una letra perdida no es evidencia."""
    texto = texto_hoja(hoja)
    con_disciplina = Counter(m.group(1) for m in re.finditer(r"\b(\d{4}-\d{4})-[A-Z]-\d{4}\b", texto))
    propio = re.fullmatch(r"(\d{4}-\d{4})-[A-Z]-\d{4}", normalizar(numero or "").replace(" ", ""))
    raices = {r for r, n in con_disciplina.items() if n >= 2} | ({propio.group(1)} if propio else set())
    return sorted({m.group(0) for r in raices for m in re.finditer(rf"\b{re.escape(r)}-\d{{4}}\b(?!-)", texto)})


def _hallazgo_referencias(ctx, crit, hoja, numero=""):
    """Hallazgo de A-03 por referencias a planos del juego escritas sin la disciplina, o None."""
    if not (hoja.texto_vectorial or ctx.doc.tipo == "idw"):
        return None
    malas = referencias_sin_disciplina(hoja, numero)
    if not malas:
        return None
    cajas = [t.caja for t in visibles(hoja) if any(x in t.norm for x in malas)]
    return h(crit, "Hallazgo", hoja.numero, f"Referencia(s) a planos del mismo juego escritas sin la disciplina: {_lista(malas)}. Las "
             "demás siguen la estructura raíz-consecutivo-disciplina-hoja (Guía §B.6).", zonas_de(cajas),
             "Corrija el número del plano referido (agregue la disciplina, p. ej. «-M-»).", prioridad="Baja",
             consecuencia="Quien busque ese número en el archivo técnico no encontrará el plano.")


@por_hoja
def v_numero(ctx, crit, hoja):
    dudoso = motivo_dato_dudoso(hoja, "numero_plano")
    if dudoso:  # «VER PLANO 5184-1265» de una nota no es el número de esta hoja
        return [h(crit, "No verificable", hoja.numero, f"El número de plano leído («{hoja.datos_rotulo['numero_plano'].get('valor')}») "
                  f"no es del cajetín: {dudoso}.", hoja.datos_rotulo["numero_plano"].get("caja"),
                  "Confirme el número de plano en el pie de plano.", certeza="No verificable")] + \
            [x for x in [_hallazgo_referencias(ctx, crit, hoja)] if x]
    campo = hoja.datos_rotulo.get("numero_plano")
    if not campo or not campo.get("valor"):
        return [h(crit, "Hallazgo", hoja.numero, "No se encontró el número de plano en el cajetín.", hoja.rotulo,
                  "Indique el número de plano en el cajetín.", prioridad="Alta",
                  consecuencia="El plano no se puede identificar ni referenciar.")] + \
            [x for x in [_hallazgo_referencias(ctx, crit, hoja)] if x]
    valor = campo["valor"]
    salida = [x for x in [_hallazgo_referencias(ctx, crit, hoja, valor)] if x]
    patron = p(crit, "patron")
    if patron and not re.fullmatch(patron, normalizar(valor)):
        salida.append(h(crit, "Hallazgo", hoja.numero, f"El número «{valor}» no sigue la estructura raíz-consecutivo-disciplina-hoja "
                        f"(ejemplo: {p(crit, 'ejemplo')}).", campo["caja"], "Use la numeración de la Guía (§B.6) con disciplina M.",
                        consecuencia="La numeración no permite ubicar el plano por proyecto y disciplina."))
    base = normalizar(ctx.doc.nombre.rsplit(".", 1)[0]).replace(" ", "")
    if len(ctx.doc.hojas) == 1 and normalizar(valor).replace(" ", "") not in base:
        salida.append(h(crit, "Hallazgo", hoja.numero, f"El número «{valor}» no aparece en el nombre del archivo «{ctx.doc.nombre}».",
                        campo["caja"], "Nombre el archivo con el número del plano.", prioridad="Baja"))
    return salida or h(crit, "Cumple", hoja.numero, f"Número de plano: {valor}" + (" (sin etiqueta en el cajetín)" if campo.get("sin_etiqueta") else "") + ".",
                       campo["caja"])


@por_hoja
def v_hoja(ctx, crit, hoja):
    campo = dato_cajetin(hoja, "hoja")  # una cota junto al cajetín («1/16») no es la hoja
    if campo and not campo.get("valor") and not hoja.texto_vectorial and ctx.doc.tipo != "idw":
        # el rótulo «Hoja» está, pero el OCR no leyó su valor: no prueba que falte
        return h(crit, "No verificable", hoja.numero, f"El cajetín tiene el rótulo «{campo.get('etiqueta') or 'Hoja'}», pero no se leyó "
                 "su valor con OCR.", campo.get("caja") or hoja.rotulo, "Confirme «Hoja n de N» en el plano.", certeza="No verificable")
    if not campo or not campo.get("valor"):
        consecutivo = consecutivo_hoja(hoja)
        if consecutivo:
            # pie de plano de la Guía: la hoja se identifica por el consecutivo del número, pero no el total del juego
            numero = dato_cajetin(hoja, "numero_plano").get("valor", "")
            return h(crit, "Hallazgo", hoja.numero, f"El cajetín no indica «Hoja n de N». El número {numero} identifica la hoja "
                     f"por su consecutivo ({consecutivo}, Guía §B.6), pero no dice cuántas hojas tiene el juego, como hacen los "
                     "Anexos 32-34 («Hoja 1/4»).", dato_cajetin(hoja, "numero_plano").get("caja") or hoja.rotulo,
                     "Agregue «Hoja n de N» o confirme con la plantilla vigente dónde se declara el total de hojas del juego.",
                     prioridad="Baja")
        return h(crit, "Hallazgo", hoja.numero, "El cajetín no indica «Hoja n de N».", hoja.rotulo,
                 "Agregue la hoja con el formato «1 de 2» o «1/2».")
    m = re.match(r"(\d+)\s*(?:DE|/|OF)\s*(\d+)", normalizar(campo["valor"]))
    if not m:
        return h(crit, "Hallazgo", hoja.numero, f"La hoja «{campo['valor']}» no indica el total de hojas (formato «n de N»).",
                 campo["caja"], "Indique el total de hojas del plano.", certeza="Inferencia")
    n, total = int(m.group(1)), int(m.group(2))
    if n > total or (len(ctx.doc.hojas) > 1 and total != len(ctx.doc.hojas)):
        return h(crit, "Hallazgo", hoja.numero, f"Indica «{campo['valor']}», pero el archivo tiene {len(ctx.doc.hojas)} hoja(s).",
                 campo["caja"], "Corrija la numeración o incluya las hojas faltantes.")
    return h(crit, "Cumple", hoja.numero, f"Hoja {n} de {total}.", campo["caja"])


@por_hoja
def v_planos_referencia(ctx, crit, hoja):
    texto = texto_hoja(hoja)
    refs = sorted(set(re.findall(r"\b(?:DWG\.?|DRAWING|PLANO)\s*(?:N[O°.]*)?\s*([A-Z]?\d{3,5}-[A-Z0-9-]{1,12})", texto)))
    existente = re.search(r"\b(EXISTING|EXISTENTE|REEMPLAZ\w*|REPLACE\w*|MODIFICA\w*)\b", texto)
    if re.search(r"\b(REFERENCE\s+DRAWINGS?|PLANOS?\s+DE\s+REFERENCIA)\b", texto):
        return h(crit, "Cumple", hoja.numero, "Incluye lista de planos de referencia" + (f": {_lista(refs)}." if refs else "."))
    if existente and not refs:
        return h(crit, "Hallazgo", hoja.numero, f"Se menciona «{existente.group(0)}» pero no hay lista de planos de referencia.",
                 recomendacion="Agregue la lista de planos de referencia del sistema existente.", certeza="Inferencia")
    if refs:
        return h(crit, "Cumple", hoja.numero, f"Referencias a otros planos: {_lista(refs)}.", certeza="Inferencia")
    return h(crit, "No verificable", hoja.numero, "No se determinó si el plano se relaciona con un sistema existente; confirme si "
             "requiere lista de planos de referencia.", certeza="No verificable")


# ------------------------------------------------------------------ B. Hoja y cajetín
def formato_de(hoja, tolerancia=6):
    if not hoja.ancho_mm:
        return None
    lados = sorted((hoja.ancho_mm, hoja.alto_mm))
    return next((n for n, (a, b) in FORMATOS.items() if abs(lados[0] - a) <= tolerancia and abs(lados[1] - b) <= tolerancia), None)


def formato_declarado(hoja):
    v = normalizar(hoja.datos_rotulo.get("tamano", {}).get("valor", "")).replace(" ", "")
    if not v:
        return None
    if re.fullmatch(r"[A-E]", v):  # la casilla «SIZE» / «Tamaño» de ASME Y14.1 lleva la letra del formato ANSI («B»)
        return next((n for n in FORMATOS if normalizar(n).replace(" ", "").startswith("ANSI" + v)), None)
    for n in FORMATOS:
        clave = normalizar(n).split("(")[0].replace(" ", "")
        if v == clave or (v in ("TABLOIDE", "TABLOID") and "TABLOIDE" in normalizar(n)) or \
                (v in ("CARTA", "LETTER") and "CARTA" in normalizar(n)):
            return n
    return None


def escala_copia(hoja):
    """(formato declarado, factor) si la hoja es una copia reducida o ampliada de otro formato con la misma proporción
    (un A3 impreso en A4: factor 1,41). None si no aplica."""
    medido, declarado = formato_de(hoja), formato_declarado(hoja)
    if not medido or not declarado or medido == declarado:
        return None
    a, b = FORMATOS[declarado]
    c, d = FORMATOS[medido]
    if abs(a / b - c / d) > 0.02:
        return None
    return declarado, b / d


@por_hoja
def v_tamano_hoja(ctx, crit, hoja):
    if not hoja.ancho_mm:
        return h(crit, "No verificable", hoja.numero, "No se conoce el tamaño real de la hoja (imagen sin resolución).",
                 certeza="No verificable")
    formato = formato_de(hoja)
    medida = f"{hoja.ancho_mm:.0f} × {hoja.alto_mm:.0f} mm"
    copia = escala_copia(hoja)
    if copia:
        # el archivo es una copia a escala: el formato del plano es el declarado en el cajetín
        nota = f"La hoja del archivo mide {medida} ({formato}), pero el cajetín declara {copia[0]}: es una copia a escala " \
               f"(factor {copia[1]:.2f})."
        permitidos = p(crit, "permitidos") or []
        if permitidos and copia[0] not in permitidos:
            return h(crit, "Hallazgo", hoja.numero, f"{nota} {copia[0]} no está en la lista de la Guía ({', '.join(permitidos)}).",
                     recomendacion="Use Arch D (oficial) o justifique otro formato.", certeza="Inferencia")
        return h(crit, "Cumple", hoja.numero, f"{nota} Formato del plano: {copia[0]}.", certeza="Inferencia",
                 recomendacion="Pida el archivo original a tamaño real para medir alturas de texto y escalas.")
    permitidos = p(crit, "permitidos") or []
    if not formato:
        return h(crit, "Hallazgo", hoja.numero, f"Tamaño no estándar: {medida}.", recomendacion="Use un formato estándar de hoja.")
    if permitidos and formato not in permitidos:
        nota = f" Conflicto {p(crit, 'conflicto')} pendiente de decisión del senior." if p(crit, "conflicto") else ""
        return h(crit, "Hallazgo", hoja.numero, f"Formato {formato} ({medida}); la Guía indica {', '.join(permitidos)}.{nota}",
                 recomendacion="Use Arch D (oficial) o justifique otro formato.", certeza="Inferencia" if nota else "Observable")
    return h(crit, "Cumple", hoja.numero, f"Formato {formato} ({medida}).")




@por_hoja
def v_zonas_referencia(ctx, crit, hoja):
    letras, numeros = rotulos_zona(hoja)
    if len(letras) >= 2 and len(numeros) >= 2:
        return h(crit, "Cumple", hoja.numero, f"Zonas de referencia en el marco: letras {''.join(sorted(letras))}, "
                 f"números {', '.join(sorted(numeros, key=int))}.", certeza="Observable" if hoja.texto_vectorial else "Inferencia")
    if not hoja.texto_vectorial and (letras or numeros):
        return h(crit, "No verificable", hoja.numero, "Se leyeron con OCR algunos rótulos del margen ("
                 + ", ".join(x for x in (f"letras {''.join(sorted(letras))}" if letras else "",
                                         f"números {', '.join(sorted(numeros, key=int))}" if numeros else "") if x)
                 + ") pero no la cuadrícula completa.", hoja.marco, "Confirme en el plano las zonas de referencia del marco.",
                 certeza="No verificable")
    return h(crit, "Hallazgo", hoja.numero, "El marco no tiene cuadrícula de zonas (letras y números en los bordes).",
             hoja.marco, "Use la plantilla con zonas de referencia para poder ubicar vistas y cambios.",
             aprendizaje="Las zonas permiten citar «detalle en zona C4» en revisiones y consultas.")


@por_hoja
def v_campos_cajetin(ctx, crit, hoja):
    from .extraccion import CAMPOS
    requeridos = p(crit, "requeridos") or []
    faltan, vacios, presentes, sin_leer = [], [], [], []
    for req in requeridos:
        opciones = req.split("|")
        # con varios rótulos de la misma persona («CHECKED» dos veces) basta con uno; un dato que no es del cajetín (una
        # cota, la escala de una vista, una palabra de una nota) no cuenta
        valor = next((dato_cajetin(hoja, o)["valor"] for o in opciones if dato_cajetin(hoja, o).get("valor")), None)
        nombre = " o ".join(CAMPOS[o]["nombre"] for o in opciones if o in CAMPOS)
        dudoso = next((motivo_dato_dudoso(hoja, o) for o in opciones if motivo_dato_dudoso(hoja, o)), "")
        rotulo = next((rotulo_sin_valor(hoja, o) for o in opciones if not hoja.datos_rotulo.get(o)), "") if not valor else ""
        if valor:
            presentes.append(f"{nombre}: {valor}")
        elif "hoja" in opciones and consecutivo_hoja(hoja):
            # pie de plano de la Guía (§5.1): el número de la hoja es el número de plano, con su consecutivo de hoja
            presentes.append(f"{nombre}: {consecutivo_hoja(hoja)} (consecutivo del número de plano)")
        elif "hoja" in opciones and motivo_dato_dudoso(hoja, "numero_plano"):
            sin_leer.append(f"{nombre} (puede ser el consecutivo del número de plano, que no se leyó del cajetín)")
        elif dudoso:
            sin_leer.append(f"{nombre} ({dudoso})")
        elif any(dato_cajetin(hoja, o) for o in opciones):
            vacios.append(nombre)
        elif rotulo:
            sin_leer.append(f"{nombre} (se ve el rótulo «{rotulo}», pero no se leyó su valor)")
        else:
            faltan.append(nombre)
    aviso = f" Lectura dudosa, confírmela en el plano: {'; '.join(sin_leer)}." if sin_leer else ""
    if faltan or vacios:
        partes = []
        if faltan:
            partes.append("no se encontró " + ", ".join(faltan))
        if vacios:
            partes.append("sin valor: " + ", ".join(vacios))
        return h(crit, "Hallazgo", hoja.numero, "Cajetín: " + "; ".join(partes) + "." + aviso, hoja.rotulo,
                 "Complete los campos del cajetín según la Guía §5.1.", certeza="Observable" if hoja.texto_vectorial else "Inferencia",
                 consecuencia="Sin estos datos no se puede trazar la responsabilidad ni la vigencia del plano.")
    if sin_leer:
        return h(crit, "No verificable", hoja.numero, "Cajetín: no se pudo confirmar la lectura de todos los campos." + aviso
                 + (f" Leídos: {'; '.join(presentes)}." if presentes else ""), hoja.rotulo, "Confirme esos campos en el plano.",
                 certeza="No verificable")
    dudosos = [] if hoja.texto_vectorial else [
        CAMPOS[k]["nombre"] for k in verificacion.PERSONAS
        if hoja.datos_rotulo.get(k, {}).get("valor") and not verificacion.nombre_plausible(hoja.datos_rotulo[k]["valor"])]
    return h(crit, "Cumple", hoja.numero, "Cajetín completo. " + "; ".join(presentes) + "."
             + (f" Nombres leídos con dudas (posible firma o lectura parcial del OCR): {', '.join(dudosos)}." if dudosos else ""),
             hoja.rotulo, certeza="Inferencia" if dudosos else "Observable")


@por_hoja
def v_tolerancia_general(ctx, crit, hoja):
    t = hoja.tolerancias
    if t:
        partes = [f"{k} decimal(es) ±{v}" for k, v in sorted(t.get("decimales", {}).items())]
        if t.get("fracciones"):
            partes.append(f"fracciones ±{t['fracciones']}")
        if t.get("angulos"):
            partes.append(f"ángulos ±{t['angulos']}")
        if t.get("iso2768"):
            partes.append(f"ISO 2768-{t['iso2768']}")
        elif "2768" in t.get("texto", ""):
            partes.append("ISO 2768 (no se leyó la clase de tolerancia)")
        return h(crit, "Cumple", hoja.numero, "Tolerancia general declarada: " + (", ".join(partes) or "bloque de tolerancias") + ".",
                 t.get("caja"))
    if re.search(r"ISO\s*2768", texto_hoja(hoja)):
        return h(crit, "Cumple", hoja.numero, "Declara tolerancias generales ISO 2768.")
    declarada = tolerancia_general_declarada(hoja)
    if declarada:  # la frase con sus valores está en la hoja aunque el bloque no se haya leído como tabla
        return h(crit, "Cumple", hoja.numero, f"Declara tolerancias generales: «{declarada[:160]}».", certeza="Inferencia",
                 recomendacion="Confirme los valores en el plano: el bloque se reconoció por su texto.")
    if sin_cotas(ctx, hoja):  # un ensamble sin cotas (vistas en 3D, globos y lista) no tiene medidas que tolerar
        return h(crit, "No aplica", hoja.numero, "La hoja no tiene cotas: no hay medidas a las que aplicar una tolerancia general.",
                 certeza="Inferencia")
    return h(crit, "Hallazgo", hoja.numero, "No se encontró la tolerancia general (bloque de tolerancias o ISO 2768).", hoja.rotulo,
             "Declare la tolerancia general en el cajetín o en las notas.",
             consecuencia="Las cotas sin tolerancia propia quedan sin límite de aceptación.")


def _lejos_del_cajetin(hoja, caja):
    """La caja está lejos del cajetín (más de 5 % de la hoja fuera de él): dentro del dibujo. Sin cajetín ubicado no se
    puede decir."""
    zona = zona_cajetin(hoja) or union(cajas_cajetin(hoja))
    return bool(zona) and not contiene(expandir(zona, 0.05), (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2)


def simbolo_proyeccion(hoja):
    """(símbolo de proyección o None, aviso). La Guía pone el símbolo en el cajetín. Decir que el plano está en primer
    ángulo es un hallazgo de prioridad alta: no se afirma por una figura de dos círculos junto a un cono que el detector
    o los trazos ubican dentro del dibujo, lejos del cajetín, porque suele ser parte de una pieza (un poste con su
    agujero). El texto «THIRD ANGLE PROJECTION» vale en cualquier lugar."""
    s = next((x for x in hoja.simbolos if x["tipo"] == "proyeccion"), None)
    if s and s.get("angulo") == "primer" and s.get("origen") in ("vector", "detector", "imagen") and s.get("caja") \
            and _lejos_del_cajetin(hoja, s["caja"]):
        return None, (f" Una figura parecida al símbolo ({s.get('angulo') or '?'} ángulo) está dentro del dibujo, lejos del "
                      "cajetín: no se toma como símbolo de proyección.")
    return s, ""


@por_hoja
def v_simbolo_proyeccion(ctx, crit, hoja):
    s, figura = simbolo_proyeccion(hoja)
    if s and s.get("angulo") == "primer":
        return h(crit, "Hallazgo", hoja.numero, "El plano declara proyección en primer ángulo; la Guía exige tercer ángulo. "
                 + s.get("evidencia", ""), s["caja"], "Cambie a proyección en tercer ángulo y su símbolo.", prioridad="Alta",
                 certeza=s.get("certeza", "Observable"))
    if s:
        return h(crit, "Cumple", hoja.numero, s["evidencia"], s["caja"], certeza=s.get("certeza", "Observable"))
    certeza = p(crit, "certeza") or ("Observable" if hoja.texto_vectorial and not figura else "Inferencia")
    return h(crit, "Hallazgo", hoja.numero, "No se encontró el símbolo de proyección (tercer ángulo) ni su texto en la hoja." + figura,
             hoja.rotulo, "Agregue el símbolo de tercer ángulo en el cajetín de cada hoja.", certeza=certeza,
             consecuencia="El lector puede interpretar al revés la posición de las vistas.",
             aprendizaje="El símbolo de proyección indica cómo se ordenan las vistas; sin él la lectura depende de suposiciones.")


@por_hoja
def v_tamano_declarado(ctx, crit, hoja):
    campo = hoja.datos_rotulo.get("tamano")
    if campo and campo.get("valor"):
        return h(crit, "Cumple", hoja.numero, f"Tamaño declarado: {campo['valor']}.", campo["caja"])
    medido = formato_de(hoja)
    return h(crit, "Hallazgo", hoja.numero, "El cajetín no declara el tamaño de la hoja" + (f" (la hoja mide {medido})" if medido else "")
             + ".", hoja.rotulo, "Indique el tamaño de hoja en el cajetín (Anexo 33: «Tamaño: A3»).")


@por_hoja
def v_tabla_revisiones(ctx, crit, hoja):
    tabla = next((t for t in hoja.tablas if t["tipo"] == "revisiones"), None)
    if not tabla:
        espacio = hoja.espacio_revisiones or {}
        casilla = (f" La revisión solo está en la casilla REV. del cajetín ({espacio['vigente']})."
                   if espacio.get("casilla") and espacio.get("vigente") else "")
        return h(crit, "Hallazgo", hoja.numero, "No se encontró la tabla de revisiones." + casilla,
                 espacio.get("caja_casilla") or hoja.rotulo,
                 "Incluya la tabla de revisiones (Rev., fecha, descripción, dib./ver., pres./aprob.).")
    caja_tabla = tabla.get("caja_bloque") or tabla["caja"]  # con sus filas vacías
    claves = set(tabla["claves"]) | set(tabla.get("claves_todas", []))
    # DESIGNED/CHECKED (Diseñado/Verificado) cumple el papel de dib./ver.; SUBMITTED (Presentado), el de pres./aprob.
    faltan = [n for n, opciones in (("Rev.", {"revision"}), ("fecha", {"fecha"}), ("descripción", {"descripcion"}),
                                    ("dib./ver.", {"dibujado", "disenado", "verificado"}),
                                    ("pres./aprob.", {"aprobado", "revisado", "presentado"}))
              if not claves & opciones]
    if faltan and not hoja.texto_vectorial and any(k.startswith("sin_titulo") for k in tabla["claves"]):
        return h(crit, "No verificable", hoja.numero, f"Tabla de revisiones con columnas {', '.join(tabla['columnas'])}: no se "
                 f"leyó el encabezado de {', '.join(faltan)}; hay columnas cuyo encabezado no leyó el OCR.", caja_tabla,
                 "Confirme los encabezados en el plano.", certeza="No verificable")
    if faltan:
        return h(crit, "Hallazgo", hoja.numero, f"La tabla de revisiones no tiene columna de {', '.join(faltan)}. "
                 f"Columnas: {', '.join(tabla['columnas'])}.", caja_tabla, "Use la tabla de revisiones de la plantilla vigente.",
                 prioridad="Baja")
    return h(crit, "Cumple", hoja.numero, f"Tabla de revisiones con columnas {', '.join(tabla['columnas'])}; "
             f"{len(tabla['filas'])} revisión(es) registrada(s)" + ("" if tabla["filas"] else " (tabla vacía)") + ".", caja_tabla)


# renglones del recuadro del sello de idoneidad («LICENCIA No. 200-016-006», «Ley 15 del 26 de Enero de 1959», «Junta
# Técnica de Ingeniería y Arquitectura») y marcas de agua o leyendas de una copia sin firmar o de solo referencia
SELLO_RENGLON = r"\b(LICENCIA\s+N|LIC\.\s*N|IDONEIDAD|JUNTA\s+TECNICA|J\.\s?T\.\s?I\.\s?A\.?|LEY\s+15\b|LICENSE\s+N)"
SIN_FIRMA = r"\b(SIN\s+FIRMA|NO\s+FIRMADO|UNSIGNED|NOT\s+SIGNED)\b"
SOLO_REFERENCIA = r"\b(SOLO\s+(PARA\s+)?REFERENCIA|PARA\s+REFERENCIA|FOR\s+REFERENCE\s+ONLY|REFERENCE\s+ONLY)\b"


def marcas_de_agua(hoja):
    """Textos de las marcas de agua y leyendas grandes de estado de la copia («SIN FIRMA», «SOLO REFERENCIA»): los que
    entregue la lectura (hoja.marcas_agua) y los de la capa de texto con esas frases. [(texto normalizado, origen)]"""
    salida = [(normalizar(m.get("texto", "") if isinstance(m, dict) else str(m)), "marca de agua")
              for m in (getattr(hoja, "marcas_agua", None) or [])]
    salida += [(r.norm, "texto") for r in renglones(hoja) if re.search(SIN_FIRMA + "|" + SOLO_REFERENCIA, r.norm)
               and len(r.norm.split()) <= 4]
    return salida


def bloque_sello(hoja):
    """Recuadro del sello de idoneidad profesional escrito en la hoja (nombre, profesión, licencia, «FIRMA», ley y
    junta): {caja, licencia, firma, texto} o None. Con los renglones de la licencia y de «FIRMA», el espacio entre
    ellos es donde van la firma y el sello (Anexo 33)."""
    lineas = renglones(hoja)
    claves = [r for r in lineas if re.search(SELLO_RENGLON, r.norm)]
    if not claves:
        return None
    base = next((r for r in claves if re.search(r"LICEN|LIC\.", r.norm)), claves[0])
    alto = base.caja[3] - base.caja[1]
    grupo = [r for r in claves if abs(r.cy - base.cy) <= 0.1 and min(r.caja[2], base.caja[2]) - max(r.caja[0], base.caja[0]) > -0.02]
    caja = union([r.caja for r in grupo])
    # nombre y profesión: los renglones de encima, en la misma columna
    for r in sorted(lineas, key=lambda r: -r.caja[1]):
        if 0 <= caja[1] - r.caja[3] <= 2.5 * alto and min(r.caja[2], caja[2]) - max(r.caja[0], caja[0]) > 0 and len(r.norm.split()) <= 5:
            caja = union([caja, r.caja])
    def _es_firma(r):  # «FIRMA» o «SIGNATURE»; con OCR, parecida («Fl MA»)
        t = re.sub(r"[^A-Z]", "", r.norm)
        return bool(t) and len(r.norm.split()) <= 2 and max(difflib.SequenceMatcher(None, t, x).ratio() for x in ("FIRMA", "SIGNATURE")) >= 0.65
    debajo = sorted([r for r in lineas if r.caja[1] > base.caja[3] - 0.001 and r.caja[1] - base.caja[3] <= 0.08
                     and min(r.caja[2], caja[2]) - max(r.caja[0], caja[0]) > 0], key=lambda r: r.caja[1])
    firma = next((r for r in debajo if _es_firma(r)), None)
    if not firma:  # sin el rótulo «FIRMA», el espacio de la firma termina en el renglón de la ley o la junta
        firma = next((r for r in debajo if r is not base and re.search(SELLO_RENGLON, r.norm)), None)
    if firma:
        caja = union([caja, firma.caja])
    licencia = base if re.search(r"LICEN|LIC\.", base.norm) else None
    texto = " / ".join(r.texto for r in sorted([x for x in lineas if contiene(expandir(caja, 0.001), x.cx, x.cy)],
                                                key=lambda r: (r.caja[1], r.caja[0])))
    return {"caja": caja, "licencia": licencia, "firma": firma, "texto": texto}


def firma_en_sello(ctx, hoja, sello):
    """Tinta en el espacio de la firma del recuadro del sello (entre la licencia y «FIRMA»), sin los textos ni las líneas
    del recuadro: True (firmado o sellado), False (vacío) o None si no se puede medir."""
    lic, firma = sello.get("licencia"), sello.get("firma")
    if not lic or not firma or firma.caja[1] - lic.caja[3] < 0.004:
        return None
    x0, x1 = sello["caja"][0], sello["caja"][2]
    espacio = (x0, lic.caja[3] + 0.001, x1, firma.caja[1] - 0.001)
    try:
        img = ctx.img(hoja)
        textos = [t.caja for t in visibles(hoja) if contiene(expandir(espacio, 0.002), t.cx, t.cy)]
        tinta = vision.densidad_tinta(img, espacio, excluir=textos)
    except Exception:  # noqa: BLE001 (sin imagen no se puede medir)
        return None
    return tinta > 0.004


def sellos_estampados(ctx, hoja):
    """Sellos circulares (visión) junto al cajetín: [(caja, confianza, motivo)]. En planos mecánicos los círculos de las
    vistas no son sellos: solo cuenta la zona del cajetín. Se calcula una vez por hoja (v_sello y la ortografía)."""
    guardados = getattr(ctx, "_sellos_estampados", None)
    if guardados is None:
        guardados = {}
        try:
            ctx._sellos_estampados = guardados
        except AttributeError:  # un contexto sin atributos libres: se recalcula
            pass
    if hoja.numero not in guardados:
        sellos = vision.detectar_sellos(ctx.img(hoja), visibles(hoja), hoja.rotulo)
        if hoja.rotulo:
            zona = expandir(hoja.rotulo, 0.06)
            sellos = [s for s in sellos if contiene(zona, (s[0][0] + s[0][2]) / 2, (s[0][1] + s[0][3]) / 2)]
        guardados[hoja.numero] = sellos
    return guardados[hoja.numero]


def zonas_de_sello(ctx, hoja):
    """Cajas del sello del profesional: el recuadro del sello de idoneidad escrito y los sellos estampados junto al cajetín.
    Dentro van su nombre, su título y la licencia («… PÉREZ GÓMEZ», leído con OCR): no son texto del plano que se
    revise con el diccionario."""
    zonas = []
    sello = bloque_sello(hoja)
    if sello:
        zonas.append(expandir(sello["caja"], 0.004))
    if hoja.rotulo:  # sin cajetín ubicado, un círculo puede ser de una vista
        try:
            zonas += [s[0] for s in sellos_estampados(ctx, hoja)]
        except Exception:  # noqa: BLE001 (sin imagen no hay sellos que ubicar)
            pass
    return zonas


@por_hoja
def v_sello(ctx, crit, hoja):
    sello = bloque_sello(hoja)
    if sello:
        # el recuadro del sello de idoneidad está en la hoja (la plantilla lo trae): se revisa que esté firmado
        marcas = marcas_de_agua(hoja)
        sin_firma = [m for m, _ in marcas if re.search(SIN_FIRMA, m)]
        referencia = [m for m, _ in marcas if re.search(SOLO_REFERENCIA, m)]
        firmado = firma_en_sello(ctx, hoja, sello)
        if firmado is False and not hoja.texto_vectorial:
            firmado = None  # en un escaneo, una firma tenue o leída como texto por el OCR no se mide bien
        resumen = f"Recuadro del sello de idoneidad: «{sello['texto'][:140]}»."
        copia = f" La hoja también dice «{referencia[0]}»: es una copia de consulta, no para fabricar." if referencia else ""
        if sin_firma or firmado is False:
            motivo = (f"la hoja lleva la marca «{sin_firma[0]}»" if sin_firma else "") + \
                     (" y " if sin_firma and firmado is False else "") + \
                     ("el espacio de la firma y del sello, sobre «FIRMA», está vacío" if firmado is False else "")
            certeza = "Observable" if sin_firma and any(o == "texto" for m, o in marcas if re.search(SIN_FIRMA, m)) and \
                hoja.texto_vectorial else "Inferencia"
            return h(crit, "Hallazgo", hoja.numero, f"{resumen} La hoja no está firmada: {motivo}.{copia}", sello["caja"],
                     "Firme y selle la hoja (Ley 15 de 1959, JTIA) antes de emitirla para fabricación.", certeza=certeza,
                     origen="Visión" if firmado is False and not sin_firma else "Regla",
                     consecuencia="Un plano sin la firma del profesional responsable no está aprobado para fabricar ni instalar.")
        if firmado:
            return h(crit, "Cumple", hoja.numero, f"{resumen} Hay tinta de firma o sello en su espacio.{copia}", sello["caja"],
                     certeza="Inferencia", origen="Visión")
        return h(crit, "No verificable", hoja.numero, f"{resumen} No se pudo comprobar si está firmado.{copia}", sello["caja"],
                 "Confirme la firma y el sello en el plano.", certeza="No verificable")
    sin_firma = [m for m, _ in marcas_de_agua(hoja) if re.search(SIN_FIRMA, m)]
    if sin_firma:  # la propia hoja dice que no está firmada, aunque no se haya ubicado el recuadro del sello
        return h(crit, "Hallazgo", hoja.numero, f"La hoja lleva la marca «{sin_firma[0]}»: no está firmada.", hoja.rotulo,
                 "Firme la hoja (y séllela si corresponde) antes de emitirla para fabricación.", certeza="Inferencia",
                 consecuencia="Un plano sin la firma del profesional responsable no está aprobado para fabricar ni instalar.")
    sellos = sellos_estampados(ctx, hoja)
    if sellos:
        caja, confianza, motivo = sellos[0]
        return h(crit, "Cumple", hoja.numero, motivo + ".", caja, certeza="Inferencia", origen="Visión")
    return h(crit, "No verificable", hoja.numero, "No se detectó sello ni zona de sello. Falta definir si este tipo de plano lo "
             "requiere (Anexo 33: Ley 15 de 1959, JTIA).", hoja.rotulo, certeza="Inferencia", origen="Visión",
             recomendacion="Confirme con el responsable si el plano debe llevar sello profesional.")


ENCABEZADO_ACP = r"\b(AUTORIDAD\s+DEL\s+CANAL\s+DE\s+PANAMA|PANAMA\s+CANAL\s+AUTHORITY|CANAL\s+DE\s+PANAMA)\b"


def cargos_de_firmas(hoja):
    """{clave: cargo} de quienes revisan, presentan y aprueban: los renglones escritos justo debajo de su casilla, en la
    misma columna («Revisado: Ing. Carlos Jaen» / «Supervisor Interino, Equipo» / «de Diseño de Máquinas»), hasta un
    renglón con otro rótulo del cajetín, una fecha o un blanco. Sirve para la información general del plano."""
    from .extraccion import TODAS_ETIQUETAS
    datos = hoja.datos_rotulo or {}
    firmas = {k: (datos.get(k) or {}).get("caja") for k in ("revisado", "presentado", "aprobado")}
    salida = {}
    for clave, caja in firmas.items():
        if not ((datos.get(clave) or {}).get("valor") and caja):
            continue
        alto = caja[3] - caja[1]
        # la columna llega hasta la casilla de la firma siguiente en la misma fila (dos cargos vecinos no se mezclan)
        vecinas = [c[0] for k, c in firmas.items() if k != clave and c and c[0] > caja[0] + 0.01
                   and abs((c[1] + c[3]) / 2 - (caja[1] + caja[3]) / 2) < 2 * alto]
        derecha = min(vecinas, default=(hoja.rotulo or (0, 0, 1.0, 1.0))[2]) - 0.002
        debajo = [t for t in visibles(hoja) if t.texto.strip() and t.caja[1] >= caja[1] + 0.5 * alto
                  and caja[0] - 0.004 <= t.caja[0] and t.caja[2] <= derecha]
        fondo, partes = caja[3], []
        for fila in sorted(renglones_texto(debajo), key=lambda r: r.caja[1]):
            if fila.caja[1] - fondo > 0.8 * alto or len(partes) >= 3:
                break
            if any(re.search(pt, fila.norm) for pt in TODAS_ETIQUETAS) or re.search(r"\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}", fila.norm):
                break
            partes.append(fila.texto.strip())
            fondo = fila.caja[3]
        if partes:
            salida[clave] = " ".join(partes)
    return salida


def pesos_escritos(hoja):
    """Pesos escritos en la hoja («Peso estimado: 2230 lb», «ESTIMATED WEIGHT: 60 LB.»)."""
    return list(dict.fromkeys(m.group(0).strip() for r in renglones(hoja) for m in referencia.PESO.finditer(r.texto)))


def elementos_del_modelo(hoja):
    """[(clave, presente, detalle)] de cada elemento de la hoja del plano modelo (referencia.ELEMENTOS_MODELO) en esta
    hoja. La lista de partes solo cuenta si la hoja tiene una. Los rótulos se leen en español o en inglés."""
    datos = hoja.datos_rotulo or {}

    def casilla(k):
        c = datos.get(k) or {}
        return bool(c.get("valor") or c.get("etiqueta"))

    salida = []
    for clave, *_ in referencia.ELEMENTOS_MODELO:
        detalle = ""
        if clave == "titulo":
            presente = bool((datos.get("titulo") or {}).get("valor"))
        elif clave == "encabezado":
            presente = any(re.search(ENCABEZADO_ACP, r.norm) for r in renglones(hoja))  # cada palabra puede ser un texto
        elif clave == "tolerancia":
            presente = bool((hoja.tolerancias or {}).get("texto"))
        elif clave == "hoja":
            presente = bool(re.search(r"\d+\s*(DE|OF|/)\s*\d+", normalizar((datos.get("hoja") or {}).get("valor") or "")))
            detalle = "" if presente or not casilla("hoja") else "sin el total de hojas («n de N»)"
        elif clave == "tabla_revisiones":
            espacio = hoja.espacio_revisiones or {}
            columnas = normalizar(" ".join(espacio.get("columnas") or []))
            faltan = [n for n, patron in (("Rev.", r"\bREV"), ("Fecha", r"\b(FECHA|DATE)"), ("Descripción", r"\bDESCRIP"),
                                          ("Dis./Ver.", r"\b(DIS|DIB|DRN|DRAWN|DESIGN|VER|CHK|CHECK)"),
                                          ("Pres./Aprob.", r"\b(PRES|SUBM|APROB|APP|APPR)")) if not re.search(patron, columnas)]
            presente = espacio.get("estado") in ("tabla vacía", "con revisiones") and not faltan
            if espacio.get("estado") in ("tabla vacía", "con revisiones") and faltan:
                detalle = "sin las columnas " + ", ".join(faltan)
        elif clave == "proyeccion":
            presente = any(s["tipo"] == "proyeccion" for s in hoja.simbolos)
        elif clave == "notas":
            presente = any(n.get("items") for n in hoja.notas)
        elif clave == "lista_partes":
            listas = [t for t in hoja.tablas if t["tipo"] == "lista_partes"]
            if not listas:
                continue  # la hoja no lleva lista de partes: H-01 dice si debía
            claves = {k for t in listas for k in (t.get("claves") or [])}
            faltan = [k.upper() for k in referencia.COLUMNAS_LISTA_MODELO if k not in claves]
            presente = not faltan
            detalle = "" if presente else "sin las columnas " + ", ".join(faltan)
        else:
            presente = casilla(clave)
        salida.append((clave, presente, detalle))
    return salida


@por_hoja
def v_plano_modelo(ctx, crit, hoja):
    """B-09: la hoja frente al plano modelo de la aplicación (referencia.PLANO_MODELO). En los planos nuevos lo que falta
    es un hallazgo; a un plano histórico no se le exige el formato vigente y la comparación queda como referencia."""
    nombres = {c: (es, en) for c, es, en, _ in referencia.ELEMENTOS_MODELO}
    elementos = elementos_del_modelo(hoja)
    faltan = [(c, d) for c, presente, d in elementos if not presente]
    modelo = f"plano modelo {referencia.PLANO_MODELO} ({referencia.FORMATO_MODELO})"
    if not faltan:
        return h(crit, "Cumple", hoja.numero, f"Tiene los {len(elementos)} elementos del cajetín y de la hoja del {modelo}.",
                 hoja.rotulo, certeza="Inferencia")
    lista = "; ".join(f"{nombres[c][0]} ({nombres[c][1]})" + (f": {d}" if d else "") for c, d in faltan)
    resumen = f"tiene {len(elementos) - len(faltan)} de {len(elementos)} elementos; le falta: {lista}."
    if not p(crit, "exigir", True):
        return h(crit, "No aplica", hoja.numero, f"Plano histórico: no se le exige el formato del {modelo}. Como referencia, "
                 + resumen, hoja.rotulo, certeza="Inferencia")
    return h(crit, "Hallazgo", hoja.numero, f"Frente al {modelo}, la hoja {resumen}", hoja.rotulo,
             "Use la plantilla del plano modelo: cajetín con todas sus casillas, tabla de revisiones, notas generales y lista de "
             "partes con sus columnas.", certeza="Inferencia",
             consecuencia="Una hoja sin las casillas del formato vigente deja datos sin registrar (quién verificó, escala, "
                          "fecha, revisión) o los pone donde el lector no los busca.")


def v_no_verificable(ctx, crit):
    salida = []
    mostrar = p(crit, "mostrar") or ""
    for hoja in ctx.hojas():
        if not aplica(ctx, crit, hoja):
            salida.append(no_aplica(ctx, crit, hoja))
            continue
        apoyo = ""
        if mostrar == "vistas":
            vs = vistas_visibles(hoja)
            apoyo = f" Vistas: {_lista([(v.get('etiqueta') or [v['nombre']])[0] for v in vs], 10)}." if vs else " La hoja no tiene vistas."
        elif mostrar == "escalas":
            esc = sorted({escala_texto(escala_de_vista(v)) for v in vistas_visibles(hoja) if escala_de_vista(v)})
            apoyo = f" Escalas usadas: {', '.join(esc)}." if esc else ""
        elif mostrar == "cotas":
            apoyo = f" Cotas leídas: {len(cotas_hoja(hoja))}."
        elif mostrar == "tablas":
            apoyo = f" Tablas: {_lista([t['titulo'] or t['tipo'] for t in hoja.tablas])}." if hoja.tablas else ""
        salida.append(h(crit, "No verificable", hoja.numero, (p(crit, "motivo") or "Requiere revisión del senior.") + apoyo,
                        certeza="No verificable", recomendacion="Revisión manual del senior."))
    return salida


# ------------------------------------------------------------------ C. Vistas y cortes
@por_hoja
def v_disposicion_vistas(ctx, crit, hoja):
    vs = vistas_visibles(hoja)
    simbolo, _ = simbolo_proyeccion(hoja)
    base = f"{len(vs)} vista(s)." + (" Símbolo de proyección detectado." if simbolo else " Sin símbolo de proyección.")
    return h(crit, "No verificable", hoja.numero, base + " Verifique que las vistas proyectadas estén en tercer ángulo "
             "(vista superior arriba de la frontal, lateral derecha a la derecha).", certeza="No verificable",
             recomendacion="Revisión manual de la disposición de las vistas.")


@por_hoja
def v_vistas_suficientes(ctx, crit, hoja):
    vs = vistas_visibles(hoja)
    if not vs and not hoja.texto_vectorial and ctx.doc.tipo != "idw":
        # con OCR, no reconocer un título de vista no prueba que la hoja no tenga vistas
        return h(crit, "No verificable", hoja.numero, "No se reconoció ningún título de vista con OCR; confirme en el plano qué "
                 "vistas tiene.", certeza="No verificable", recomendacion="Revise las vistas en el plano.")
    if not vs:
        return h(crit, "Hallazgo", hoja.numero, "La hoja no tiene vistas del objeto.", prioridad="Alta",
                 recomendacion="Agregue las vistas necesarias para definir la geometría.")
    tipos = Counter(v.get("tipo", "vista") for v in vs)
    resumen = ", ".join(f"{n} {t}" for t, n in tipos.items())
    if len(vs) == 1:
        return h(crit, "No verificable", hoja.numero, f"Una sola vista ({resumen}). Confirme que define toda la geometría "
                 "(p. ej. pieza de revolución acotada con ⌀).", vs[0].get("caja"), certeza="Inferencia")
    return h(crit, "No verificable", hoja.numero, f"{len(vs)} vistas: {resumen}. La suficiencia depende de la geometría; "
             "confirme que no quedan formas ocultas sin corte o detalle.", certeza="No verificable")


ESCALA_ESCRITA = r"^(SCALE|ESCALA|ESC\.?)\b|\b(SIN\s+ESCALA|NOT\s+TO\s+SCALE|N\.?T\.?S\.?)\b"


def escala_escrita(hoja, v):
    """Escala escrita de la vista (texto normalizado, "" si no tiene): la que leyó vistas.py o, si su título ocupa varios
    renglones («SECCIÓN C-C» / «24C. BASE DEL CILINDRO» / «ESCALA 1/4"=1'», «EXPLOSIÓN …» / «VISTA EN 3D» / «VER
    NUMERACIÓN …» / «SIN ESCALA»), la que está unos renglones más abajo, alineada con el título. Los renglones se arman
    con las palabras de cada fila: el PDF puede entregar «SIN» y «ESCALA» por separado."""
    if (v.get("escala_texto") and v.get("escala_texto") != zonas.ESCALA_ILEGIBLE) or v.get("sin_escala"):
        return normalizar(v.get("escala_texto") or "SIN ESCALA")
    caja = v.get("caja_etiqueta")
    if not caja:
        return normalizar(v.get("escala_texto") or "")
    x0, y0, x1, y1 = caja
    # alto de un renglón del título (la caja de la etiqueta puede abarcar varios)
    propios = sorted(t.caja[3] - t.caja[1] for t in visibles(hoja) if contiene(caja, t.cx, t.cy))
    alto = min(propios[len(propios) // 2] if propios else y1 - y0, y1 - y0, 0.02)
    cerca = [t for t in visibles(hoja) if y0 - 0.2 * alto <= t.caja[1] <= y1 + 5 * alto and t.caja[0] <= x1 and t.caja[2] >= x0]
    for r in renglones(hoja, cerca):
        if abs(r.caja[0] - x0) <= 3 * alto and re.search(ESCALA_ESCRITA, r.norm):
            return r.norm
    return normalizar(v.get("escala_texto") or "")


def escala_de_vista(v):
    """Valor numérico de la escala de una vista: el que leyó vistas.py o, si no lo pudo interpretar («ESCALA 1"=1"»,
    marcada ilegible), el de su etiqueta leído con las escalas en pulgadas y pies («3/4"=1'-0"»). None si no tiene."""
    e = v.get("escala") or v.get("escala_declarada")
    if e:
        return e
    for x in [v.get("escala_texto") or ""] + list(v.get("etiqueta") or []):
        m = re.match(r"^(?:SCALE|ESCALA|ESC\.?)\s*:?\s*(.+)$", normalizar(x).strip())
        valor = verificacion.escala_numerica(m.group(1) if m else x) if (m or x == v.get("escala_texto")) else None
        if valor:
            return valor
    return None


def sin_escala_escrita(hoja, v):
    """La vista dice que no está a escala («SIN ESCALA», «NTS»), en su etiqueta o unos renglones más abajo."""
    return bool(v.get("sin_escala")) or bool(re.search(r"\b(SIN\s+ESCALA|NOT\s+TO\s+SCALE|N\.?T\.?S\.?|NONE)\b",
                                                        escala_escrita(hoja, v)))


def _subrayado_en_lineas(hoja, v):
    """En una hoja vectorial, una recta horizontal dentro de la etiqueta de la vista, que empieza donde el título y mide
    lo que él: el subrayado. Inventor lo dibuja a la altura de los descendentes, dentro de la caja del texto."""
    caja = v.get("caja_etiqueta")
    if not caja or not hoja.lineas:
        return False
    x0, y0, x1, y1 = caja
    ancho = max(x1 - x0, 1e-6)
    margen = 0.15 * (y1 - y0) + 0.002
    for l in hoja.lineas:
        a, b, c, d = l[0], l[1], l[2], l[3]
        if isinstance(a, str) or abs(d - b) > 0.0005 or not (y0 - margen <= (b + d) / 2 <= y1 + margen):
            continue
        izq, der = min(a, c), max(a, c)
        if abs(izq - x0) <= 0.15 * ancho and 0.4 * ancho <= der - izq <= 1.4 * ancho:
            return True
    return False


@por_hoja
def v_titulos_vista(ctx, crit, hoja):
    sin_titulo, sin_escala, sin_subrayar, cajas = [], [], [], []
    vs = [v for v in vistas_visibles(hoja)]
    for v in vs:
        nombre = (v.get("etiqueta") or [v.get("nombre", "")])[0]
        if not v.get("etiqueta"):
            sin_titulo.append(v.get("nombre") or "vista")
            cajas.append(v.get("caja"))
            continue
        if not escala_escrita(hoja, v):
            sin_escala.append(nombre)
            cajas.append(v.get("caja_etiqueta"))
        if v.get("subrayada") is False and not (hoja.texto_vectorial and _subrayado_en_lineas(hoja, v)):
            sin_subrayar.append(nombre)
            cajas.append(v.get("caja_etiqueta"))
    if not vs:
        return h(crit, "No aplica", hoja.numero, "La hoja no tiene vistas.", certeza="Observable")
    # «(ilegible)»: vistas.py no interpretó la escala; si la etiqueta trae una escala en pulgadas («ESCALA 1"=1"»), se lee
    ilegibles = [v for v in vs if v.get("escala_texto") == zonas.ESCALA_ILEGIBLE and not escala_de_vista(v)]
    salida = []
    if ilegibles:
        salida.append(h(crit, "No verificable", hoja.numero, ("Escala escrita pero no legible con OCR en: " if not hoja.texto_vectorial
                        else "Escala escrita en un formato que no se reconoció en: ")
                        + _lista((v.get("etiqueta") or [v.get("nombre", "")])[0] for v in ilegibles) + ".",
                        zonas_de([v.get("caja_etiqueta") for v in ilegibles]), "Confirme la escala en el plano.", certeza="No verificable"))
    # dos vistas con el mismo título y sin un identificador que las distinga (círculo, letra o número): el lector no sabe
    # a cuál se refiere («Filler Ring B: Vista Frontal» a 1 : 12 y a 1/8, y la primera dibuja otra pieza)
    por_titulo = {}
    for v in vs:
        if v.get("etiqueta"):
            clave = (" ".join(normalizar(v["etiqueta"][0]).split()), v.get("identificador") or "")
            por_titulo.setdefault(clave, []).append(v)
    repetidas = [g for g in por_titulo.values() if len(g) > 1]
    partes = []
    if sin_titulo:
        partes.append(f"{len(sin_titulo)} vista(s) sin título ({_lista(sin_titulo)})")
    if sin_escala:
        partes.append(f"{len(sin_escala)} título(s) sin escala ({_lista(sin_escala)})")
    if sin_subrayar:
        partes.append(f"{len(sin_subrayar)} título(s) sin subrayar ({_lista(sin_subrayar)})")
    for g in repetidas:
        escalas_g = list(dict.fromkeys(v.get("escala_texto") or "sin escala" for v in g))
        partes.append(f"{len(g)} vistas con el mismo título «{g[0]['etiqueta'][0]}»"
                      + (f" (escalas {' y '.join(escalas_g)})" if len(escalas_g) > 1 else ""))
        cajas += [v.get("caja_etiqueta") for v in g]
    if partes:
        recomendacion = "Rotule cada vista con su título subrayado y la escala debajo." if (sin_titulo or sin_escala or sin_subrayar) \
            else "Dé a cada vista un título propio que diga qué pieza y qué vista muestra."
        return salida + [h(crit, "Hallazgo", hoja.numero, "; ".join(partes) + f". Total de vistas: {len(vs)}.", zonas_de(cajas),
                           recomendacion,
                           aprendizaje="Un título con escala en cada vista evita que el lector deduzca la escala o confunda vistas.")]
    return salida + [h(crit, "Cumple", hoja.numero, f"Las {len(vs) - len(ilegibles)} vistas legibles tienen título y escala"
                       + (f"; {len(ilegibles)} con la escala ilegible." if ilegibles else "."))]


def _marco_interior(hoja):
    """Marco interior de la hoja (dentro quedan las vistas; fuera, los rótulos de zona) o None."""
    if hoja.texto_vectorial and hoja.lineas:
        try:
            m = marco.marco_lineas(hoja)
        except Exception:  # noqa: BLE001 (un marco que no se puede armar no impide revisar los cortes)
            m = None
        if m:
            return m[0]
    return hoja.marco


def _junto_a_otro(t, vecinos, W, H):
    """Hay otro texto en el mismo renglón a menos de una letra de distancia: t es una palabra de una frase que el PDF
    entrega en tramos («DE», «EN», la «X» de «4 X ⌀2») o la letra de dato de un marco de tolerancia («◎ .50 C»)."""
    girado = abs(math.sin(math.radians(t.rotacion or 0))) > 0.7  # texto vertical: el renglón corre a lo largo de y
    a0, b0, a1, b1 = (t.caja[1] * H, t.caja[0] * W, t.caja[3] * H, t.caja[2] * W) if girado else \
        (t.caja[0] * W, t.caja[1] * H, t.caja[2] * W, t.caja[3] * H)
    alto = max(b1 - b0, 0.5)
    for x in vecinos:
        if x is t:
            continue
        c0, d0, c1, d1 = (x.caja[1] * H, x.caja[0] * W, x.caja[3] * H, x.caja[2] * W) if girado else \
            (x.caja[0] * W, x.caja[1] * H, x.caja[2] * W, x.caja[3] * H)
        solape = min(b1, d1) - max(b0, d0)
        if solape < 0.5 * min(alto, max(d1 - d0, 0.5)):
            continue  # otro renglón
        # un texto encimado (el número de un globo sobre la letra de un detalle) no forma frase con ella: en una frase
        # las palabras van una al lado de la otra
        if min(a1, c1) - max(a0, c0) > 0.5 * min(a1 - a0, c1 - c0):
            continue
        if max(c0 - a1, a0 - c1) <= 0.8 * alto:
            return True
    return False


def _letras_sueltas(hoja, excluir_vistas=True):
    """Letras aisladas de la hoja: las de las líneas de corte y los contornos de detalle («A» en cada extremo del corte).

    Son una o dos mayúsculas sin otro texto al lado en el mismo renglón. No cuentan los rótulos de zona del margen, el
    cajetín, las tablas, las notas, los marcos de tolerancia y los símbolos de dato, ni las palabras de una frase."""
    candidatas = [t for t in visibles(hoja) if re.fullmatch(r"[A-Z]{1,2}", t.texto.strip()) and not (excluir_vistas and t.vista)]
    if not candidatas:
        return Counter()
    interior = _marco_interior(hoja)
    zonas_fuera = [expandir(hoja.rotulo, 0.004)] if hoja.rotulo else []
    zonas_fuera += [t["caja"] for t in hoja.tablas if t.get("caja")]
    zonas_fuera += [n["caja"] for n in hoja.notas if n.get("caja")]
    zonas_fuera += [expandir(s["caja"], 0.003) for s in hoja.simbolos if s["tipo"] in ("marco_gdt", "simbolo_dato") and s.get("caja")]
    W, H = hoja.ancho_mm or 1000.0, hoja.alto_mm or 1000.0
    cercanos = [x for x in visibles(hoja) if x.texto.strip()]
    letras = Counter()
    for t in candidatas:
        if interior and not contiene(interior, t.cx, t.cy):
            continue  # rótulos de zona del margen
        if any(contiene(z, t.cx, t.cy) for z in zonas_fuera):
            continue
        vecinos = [x for x in cercanos if abs(x.cx - t.cx) < 0.05 and abs(x.cy - t.cy) < 0.05]
        if _junto_a_otro(t, vecinos, W, H):
            continue
        letras[t.texto.strip()] += 1
    return letras


def seccion_en_texto(hoja, letra):
    """Hay un título «SECCIÓN C-C», «SECTION C-C», «CORTE C-C» o «VISTA C-C» en el texto de la hoja."""
    patron = rf"\b(SECCION|SECTION|CORTE|VISTA|VIEW)\s+{re.escape(letra)}\s*-\s*{re.escape(letra)}\b"
    return any(re.search(patron, r.norm) for r in renglones(hoja))


# nota que manda a ver una sección, vista o detalle por su letra («VER SECCIÓN D Y SECCIÓN F», «SEE DETAIL B»)
REMITE_A = r"\b(VER|SEE|REFER\s+TO|REFERIRSE\s+A|CONSULTAR)\b"
DE_CORTE = r"SECCION(?:ES)?|SECTIONS?|CORTES?|VISTAS?|VIEWS?"
DE_DETALLE = r"DETALLES?|DETAILS?"
# la nota dice en qué plano u hoja está lo que remite («SEE SECTION B-B, DWG M-3829», «VER DETALLE A, HOJA 2 DE 3»)
EN_OTRO_PLANO = r"\b(PLANOS?|DWGS?|DRAWINGS?|HOJAS?|SHEETS?)\b|\b[A-Z]{0,3}-?\d{3,}"
COMILLA = r"[\"“”']?"  # la letra puede ir entre comillas («SEE DETAIL "A"»)


def vistas_referidas_ausentes(ctx, hoja, detalles=False):
    """Letras de las secciones y vistas (o de los detalles) que una nota manda a ver sin que la hoja las tenga ni la nota diga
    en qué otro plano están: {letra: [renglones de las notas]}. La sección existe si se reconoció su vista o si un renglón
    la titula («SECCIÓN D-D», «DETALLE B»). Solo con el texto del archivo: con OCR, no leer un título no prueba que falte."""
    if not (hoja.texto_vectorial or ctx.doc.tipo == "idw"):
        return {}
    clase = DE_DETALLE if detalles else DE_CORTE
    tipos = ("detalle",) if detalles else ("seccion", "vista")
    titulo = rf"({clase})\s+{COMILLA}([A-Z]){COMILLA}(?![\w])"
    presentes = {v["letra"] for v in vistas_visibles(hoja) if v.get("tipo") in tipos and v.get("letra")}
    # títulos verticales: los renglones solo juntan textos horizontales (un tramo horizontal suelto puede ser parte de una
    # nota «VER …», por eso no se mira aquí)
    presentes |= {m.group(2) for t in visibles(hoja) if not horizontal(t) for m in [re.match(titulo, t.norm.strip())] if m}
    referidas = {}
    for r in renglones(hoja):
        t = r.norm.strip()
        remite = re.search(REMITE_A, t)
        if not remite:
            m = re.match(titulo, t)
            if m:
                presentes.add(m.group(2))  # título de la sección o del detalle
            continue
        if re.search(EN_OTRO_PLANO, t):
            continue
        for m in re.finditer(rf"\b({clase})\s+{COMILLA}([A-Z]){COMILLA}(?:\s*[-–]\s*\2)?(?![\w-])", t[remite.start():]):
            referidas.setdefault(m.group(2), []).append(r)
    return {l: rs for l, rs in referidas.items() if l not in presentes}


def _hallazgo_referidas(crit, hoja, ausentes, que):
    """Hallazgo por notas que remiten a secciones o detalles que no están en la hoja, o None."""
    if not ausentes:
        return None
    renglones_nota = []
    for rs in ausentes.values():
        renglones_nota += [r for r in rs if all(r is not x for x in renglones_nota)]
    textos = sorted({r.texto.strip() for r in renglones_nota})
    ejemplo = "VER DETALLE B, PLANO …" if que == "detalles" else "VER SECCIÓN D-D, PLANO …"
    return h(crit, "Hallazgo", hoja.numero, f"Nota(s) que remiten a {que} que no están en la hoja: {', '.join(sorted(ausentes))} "
             f"({_lista((f'«{x[:60]}»' for x in textos), 4)}); la nota no dice en qué plano están.",
             zonas_de([r.caja for r in renglones_nota]), f"Corrija la letra o indique el plano y la zona donde está cada una "
             f"(p. ej. «{ejemplo}»).", certeza="Inferencia",
             consecuencia="Quien lee la nota no encuentra la vista a la que remite.")


def _numero_plano(texto):
    """Último grupo de cifras de un número de plano («5806-A-I-M-3833» y «M-3833» → «3833»)."""
    grupos = re.findall(r"\d+", normalizar(texto or ""))
    return grupos[-1].lstrip("0") if grupos else ""


def remite_a_otra_hoja(hoja, v):
    """La vista se llama desde otro plano: su referencia («M-3810» bajo el título, o en la mitad de abajo del círculo)
    no es el plano actual. Su línea de corte o su contorno pueden estar en esa otra hoja."""
    ref = v.get("referencia") or ""
    if not ref:
        return False
    actual = _numero_plano(hoja.datos_rotulo.get("numero_plano", {}).get("valor", ""))
    otros = {_numero_plano(r) for r in re.split(r"[,;]|\bY\b|\bAND\b", normalizar(ref)) if _numero_plano(r)}
    return bool(otros) and bool(actual) and actual not in otros


@por_hoja
def v_cortes(ctx, crit, hoja):
    # una línea de corte puede originar una sección (A-A) o una vista auxiliar (VIEW C-C)
    secciones = [v for v in vistas_visibles(hoja) if v.get("tipo") in ("seccion", "vista") and v.get("letra")]
    cortes = Counter()
    for a in hoja.anotaciones:
        if a.get("tipo") == "linea_corte" and not a.get("fuera"):
            letras = {x.strip() for x in a.get("textos", []) if re.fullmatch(r"[A-Z]{1,2}", x.strip())}
            for l in letras:
                cortes[l] += 1
    if not hoja.anotaciones:  # sin objetos de Inventor: letras sueltas repetidas
        for l, n in _letras_sueltas(hoja).items():
            if n >= 2:
                cortes[l] += 1
    # la letra de un detalle se repite en su contorno y en su título: no es una línea de corte (salvo que una sección
    # use la misma letra)
    letras_secciones = {v["letra"] for v in secciones}
    for v in vistas_visibles(hoja):
        if v.get("letra") and v.get("letra") not in letras_secciones:
            cortes.pop(v["letra"], None)
    # notas que mandan a ver una sección o vista que no está en la hoja («VER SECCIÓN D Y SECCIÓN F»)
    referida = _hallazgo_referidas(crit, hoja, vistas_referidas_ausentes(ctx, hoja), "secciones o vistas")
    if not secciones and not cortes:
        return referida or h(crit, "No aplica", hoja.numero, "La hoja no tiene secciones.")
    salida = [referida] if referida else []
    letras_seccion = Counter(v["letra"] for v in secciones)
    # la sección que se llama desde otro plano tiene su línea de corte en esa hoja
    de_otra_hoja = {v["letra"] for v in secciones if remite_a_otra_hoja(hoja, v)}
    sin_linea = [l for l in letras_seccion if l not in cortes and l not in de_otra_hoja]
    # una sección rotulada en el texto («SECCIÓN C-C») existe aunque su vista no se haya reconocido
    sin_seccion = [l for l in cortes if l not in letras_seccion and not seccion_en_texto(hoja, l)]
    # la misma letra en dos vistas distintas (dos lugares de la hoja); el mismo título leído dos veces no cuenta
    lugares = {}
    for v in secciones:
        c = v.get("caja_etiqueta") or v.get("caja")
        if c and not any(abs((c[0] + c[2]) / 2 - x) < 0.01 and abs((c[1] + c[3]) / 2 - y) < 0.01 for x, y in lugares.get(v["letra"], [])):
            lugares.setdefault(v["letra"], []).append(((c[0] + c[2]) / 2, (c[1] + c[3]) / 2))
    repetidas = [l for l, n in letras_seccion.items() if n > 1 and len(lugares.get(l, [])) != 1]
    if not hoja.texto_vectorial and (sin_linea or sin_seccion):
        # el OCR rara vez lee las letras sueltas de una línea de corte: su ausencia no es evidencia
        salida.append(h(crit, "No verificable", hoja.numero, "Hoja escaneada: "
                        + "; ".join(x for x in (f"no se leyeron las letras de la línea de corte de {', '.join(l + '-' + l for l in sin_linea)}"
                                                if sin_linea else "",
                                                f"letras sueltas {', '.join(sin_seccion)} sin sección rotulada" if sin_seccion else "") if x)
                        + ". Las letras aisladas no siempre se leen con OCR.",
                        zonas_de([v.get("caja_etiqueta") for v in secciones if v["letra"] in sin_linea]),
                        "Confirme en el plano que cada sección tenga su línea de corte rotulada.", certeza="No verificable"))
        sin_linea, sin_seccion = [], []
    if sin_linea:
        cajas = [v.get("caja_etiqueta") for v in secciones if v["letra"] in sin_linea]
        salida.append(h(crit, "Hallazgo", hoja.numero, f"Sección(es) {', '.join(l + '-' + l for l in sin_linea)} sin línea de corte "
                        "rotulada en la hoja.", zonas_de(cajas), "Dibuje la línea de corte con sus letras y flechas en la vista de origen.",
                        certeza="Observable" if hoja.anotaciones else "Inferencia",
                        consecuencia="No se sabe por dónde pasa el corte ni hacia dónde se mira."))
    if sin_seccion:
        cajas = [a["caja"] for a in hoja.anotaciones if a.get("tipo") == "linea_corte"
                 and set(x.strip() for x in a.get("textos", [])) & set(sin_seccion)]
        salida.append(h(crit, "Hallazgo", hoja.numero, f"Línea(s) de corte {', '.join(sin_seccion)} sin sección rotulada en la hoja "
                        "(puede estar fuera del área de impresión o en otra hoja).", zonas_de(cajas),
                        "Incluya la sección correspondiente o elimine la línea de corte.", certeza="Inferencia"))
    if repetidas:
        cajas = [v.get("caja_etiqueta") for v in secciones if v["letra"] in repetidas]
        detalle = "; ".join(f"{l}-{l} en " + " y ".join(f"«{(v.get('etiqueta') or [v.get('nombre', '')])[0]}»" for v in secciones
                                                          if v["letra"] == l) for l in repetidas)
        salida.append(h(crit, "Hallazgo", hoja.numero, f"Letra(s) de sección o vista repetida(s): {detalle}.",
                        zonas_de(cajas), "Use una letra distinta para cada sección y cada vista auxiliar.",
                        consecuencia="Dos secciones o vistas con la misma letra no se pueden distinguir: no se sabe a qué "
                                     "flechas corresponde cada una."))
    otra = sorted(l for l in de_otra_hoja if l not in cortes)
    propias = sorted(l for l in letras_seccion if l not in otra)
    partes = ([f"{len(propias)} sección(es) con su línea de corte rotulada: {', '.join(propias)}."] if propias else []) + \
        ([f"Sección(es) {', '.join(otra)} llamada(s) desde otro plano: su línea de corte está en esa hoja."] if otra else [])
    return salida or h(crit, "Cumple", hoja.numero, " ".join(partes), certeza="Inferencia" if otra else "Observable")


@por_hoja
def v_detalles(ctx, crit, hoja):
    detalles = [v for v in vistas_visibles(hoja) if v.get("tipo") == "detalle"]
    # notas que mandan a ver un detalle que no está en la hoja («SEE DETAIL B»)
    referida = _hallazgo_referidas(crit, hoja, vistas_referidas_ausentes(ctx, hoja, detalles=True), "detalles")
    if not detalles:
        return referida or h(crit, "No aplica", hoja.numero, "La hoja no tiene vistas de detalle.")
    letras = _letras_sueltas(hoja)
    salida = [referida] if referida else []
    # el detalle que se llama desde otro plano tiene su contorno en esa hoja
    sin_contorno = [v for v in detalles if v.get("letra") and not letras.get(v["letra"]) and not remite_a_otra_hoja(hoja, v)]
    sin_escala = [v for v in detalles if not escala_escrita(hoja, v)]
    repetidas = [l for l, n in Counter(v.get("letra") for v in detalles if v.get("letra")).items() if n > 1]
    if sin_contorno and not hoja.texto_vectorial:
        salida.append(h(crit, "No verificable", hoja.numero, "Hoja escaneada: no se leyó la letra del contorno de los detalles "
                        + ", ".join(v["letra"] for v in sin_contorno) + ". Las letras aisladas no siempre se leen con OCR.",
                        zonas_de([v.get("caja_etiqueta") for v in sin_contorno]),
                        "Confirme en el plano que cada detalle tenga su contorno con la letra.", certeza="No verificable"))
    elif sin_contorno:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Detalle(s) " + ", ".join(v["letra"] for v in sin_contorno) +
                        " sin contorno identificado con su letra en la vista de origen.", zonas_de([v.get("caja_etiqueta") for v in sin_contorno]),
                        "Marque la zona del detalle con un contorno y su letra.", certeza="Inferencia"))
    if sin_escala:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Detalle(s) sin escala: " + ", ".join(v.get("letra") or v["nombre"] for v in sin_escala) + ".",
                        zonas_de([v.get("caja_etiqueta") for v in sin_escala]), "Indique la escala de cada detalle."))
    if repetidas:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Letra(s) de detalle repetida(s): " + ", ".join(repetidas) + ".",
                        zonas_de([v.get("caja_etiqueta") for v in detalles if v.get("letra") in repetidas]),
                        "Use una letra distinta para cada detalle."))
    return salida or h(crit, "Cumple", hoja.numero, f"{len(detalles)} detalle(s) con letra y escala.")


@por_hoja
def v_isometrico(ctx, crit, hoja):
    isos = [v for v in vistas_visibles(hoja) if v.get("tipo") in ("isometrico", "explosion")]
    if not isos:
        return h(crit, "No aplica", hoja.numero, "La hoja no tiene vistas isométricas.")
    # «(ilegible)»: hay un texto de escala que no se pudo leer; no se sabe si dice «Sin escala»
    ilegibles = [v for v in isos if v.get("escala_texto") == zonas.ESCALA_ILEGIBLE and not sin_escala_escrita(hoja, v)]
    con_escala = [v for v in isos if not v.get("sin_escala") and v.get("escala_texto")
                  and v.get("escala_texto") != zonas.ESCALA_ILEGIBLE]
    sin_texto = [v for v in isos if not v.get("escala_texto") and not sin_escala_escrita(hoja, v)]
    salida = []
    if ilegibles or (sin_texto and not hoja.texto_vectorial and ctx.doc.tipo != "idw"):
        # con OCR, no leer la leyenda junto al título no prueba que falte
        dudosos = ilegibles + ([] if hoja.texto_vectorial or ctx.doc.tipo == "idw" else sin_texto)
        salida.append(h(crit, "No verificable", hoja.numero, "No se pudo leer la leyenda de escala de: " +
                        _lista((v.get("etiqueta") or [v["nombre"]])[0] for v in dudosos) + ".",
                        zonas_de([v.get("caja_etiqueta") for v in dudosos]), "Confirme en el plano que dicen «Sin escala».",
                        certeza="No verificable"))
        sin_texto = [v for v in sin_texto if all(v is not x for x in dudosos)]
    if con_escala:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Isométrico(s) con escala en lugar de «Sin escala»: " +
                        _lista(f"{(v.get('etiqueta') or [v['nombre']])[0]} ({v['escala_texto']})" for v in con_escala) + ".",
                        zonas_de([v.get("caja_etiqueta") for v in con_escala]), "Rotule los isométricos como «Sin escala».",
                        certeza="Observable", aprendizaje="En un isométrico las medidas no se pueden tomar a escala; declararlo evita errores."))
    if sin_texto:
        # sin texto de escala junto al título: puede faltar la leyenda o estar más abajo de lo que se leyó
        salida.append(h(crit, "Hallazgo", hoja.numero, "Isométrico(s) sin la leyenda «Sin escala» junto al título: " +
                        _lista((v.get("etiqueta") or [v["nombre"]])[0] for v in sin_texto) + ".",
                        zonas_de([v.get("caja_etiqueta") for v in sin_texto]), "Rotule los isométricos como «Sin escala».",
                        certeza="Inferencia"))
    return salida or h(crit, "Cumple", hoja.numero, f"{len(isos)} isométrico(s) marcados «Sin escala».")


@por_hoja
def v_hojalateria(ctx, crit, hoja):
    texto = texto_hoja(hoja)
    if not re.search(r"\b(SHEET\s+METAL|HOJALATER\w*|LAMINA\s+DOBLADA|BENT\s+PLATE|BEND\s+LINE)\b", texto):
        return h(crit, "No aplica", hoja.numero, "No se identificó una pieza de hojalatería.", certeza="Inferencia")
    if re.search(r"\b(FLAT\s+PATTERN|DESARROLLO|PLAN\s+DE\s+DESARROLLO|DEVELOPED\s+VIEW)\b", texto):
        return h(crit, "Cumple", hoja.numero, "Incluye el desarrollo plano.")
    return h(crit, "Hallazgo", hoja.numero, "Pieza de hojalatería sin plan de desarrollo.", recomendacion="Agregue el desarrollo plano.",
             certeza="Inferencia")


# ------------------------------------------------------------------ D. Escalas
def _escalas_vistas(hoja):
    salida = []
    for v in vistas_visibles(hoja):
        if v.get("sin_escala") or v.get("tipo") in ("isometrico", "explosion"):
            continue
        e = escala_de_vista(v)
        if e:
            salida.append((v, e))
    return salida


def _en_lista(e, lista):
    return any(abs(e - valor_escala_texto(x)) <= 0.004 * max(e, 0.01) for x in lista if valor_escala_texto(x))


@por_hoja
def v_escalas(ctx, crit, hoja):
    permitidas = p(crit, "permitidas") or []
    conflicto = p(crit, "en_conflicto") or []
    usadas = _escalas_vistas(hoja)
    if not usadas:
        return h(crit, "No aplica", hoja.numero, "No hay vistas con escala.")
    if ctx.unidades.get(hoja.numero) == "in" and conflicto:
        # la Tabla 2 es de escalas métricas; un plano en pulgadas usa las escalas en pulgadas (3/4"=1'-0" es 1:16)
        return h(crit, "No aplica", hoja.numero, f"El plano está en pulgadas{_segun(ctx, hoja)}: la Tabla 2 de la Guía es de "
                 "escalas métricas. Escalas usadas: " + ", ".join(sorted({escala_texto(e) for _, e in usadas})) +
                 ". Las escalas en pulgadas se revisan en D-03; el uso de pulgadas, en E-02.", certeza="Inferencia")
    fuera, en_conflicto = [], []
    for v, e in usadas:
        if _en_lista(e, permitidas):
            continue
        (en_conflicto if _en_lista(e, conflicto) else fuera).append((v, e))
    salida = []
    if fuera:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Escalas fuera de la lista: " +
                        _lista(sorted({escala_texto(e) for _, e in fuera})) + ".", zonas_de([v.get("caja_etiqueta") or v.get("caja") for v, _ in fuera]),
                        "Use escalas de la lista o justifique la elegida.", certeza="Observable"))
    if en_conflicto:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Escalas fuera de la Tabla 2 (" + ", ".join(sorted({escala_texto(e) for _, e in en_conflicto}))
                        + f"). Conflicto {p(crit, 'conflicto')} pendiente: la Tabla 2 no incluye 1:1, 1:2 ni ampliaciones.",
                        zonas_de([v.get("caja_etiqueta") or v.get("caja") for v, _ in en_conflicto]), "Confirme con el senior.",
                        certeza="Inferencia"))
    return salida or h(crit, "Cumple", hoja.numero, "Escalas dentro de la lista: " + ", ".join(sorted({escala_texto(e) for _, e in usadas})) + ".")


@por_hoja
def v_escalas_pulgadas(ctx, crit, hoja):
    if ctx.unidades.get(hoja.numero) != "in":
        return h(crit, "No aplica", hoja.numero, "El plano no está en pulgadas." if ctx.unidades.get(hoja.numero)
                 else "No se determinaron las unidades del plano.", certeza="Inferencia")
    usadas = _escalas_vistas(hoja)
    # cada escala con la forma en que la escribe el plano cuando es en pulgadas y pies («1:12 (1"=1')»): las de arquitecto
    # se escriben en pulgadas por pie
    fuera = {}
    for v, e in usadas:
        if not _en_lista(e, p(crit, "permitidas") or []):
            escrita = re.sub(r"^(SCALE|ESCALA|ESC\.?)\s*:?\s*", "", escala_escrita(hoja, v)).strip()
            pulgadas = re.search(r"[\"'′″”’]|\b(IN|FT)\b", escrita)
            fuera.setdefault(escala_texto(e), set()).update([escrita] if pulgadas else [])
    if fuera:
        detalle = ", ".join(k + (f" ({', '.join(sorted(x))})" if x else "") for k, x in sorted(fuera.items()))
        return h(crit, "Hallazgo", hoja.numero, f"Escalas que no son de ingeniero mecánico: {detalle}.",
                 zonas_de([v.get("caja_etiqueta") for v, e in usadas if escala_texto(e) in fuera]),
                 recomendacion="Prefiera tamaño natural, 1/2, 3/8 o 1/4 (referencia técnica, no obligatoria).", certeza="Inferencia")
    return h(crit, "Cumple", hoja.numero, "Escalas de ingeniero mecánico.") if usadas else None


@por_hoja
def v_escala_declarada(ctx, crit, hoja):
    salida = []
    distintas, sin_escala = [], []
    for v in vistas_visibles(hoja):
        if v.get("tipo") in ("isometrico", "explosion") or v.get("sin_escala"):
            continue
        real, declarada = v.get("escala"), v.get("escala_declarada")
        nombre = (v.get("etiqueta") or [v.get("nombre", "")])[0]
        if real and declarada and abs(real - declarada) > 0.004 * real:
            distintas.append((v, nombre, real, declarada))
        if v.get("etiqueta") and not escala_escrita(hoja, v):
            sin_escala.append((v, nombre))
    if distintas:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Escala declarada distinta de la escala real de la vista: " +
                        _lista(f"{n}: dice {escala_texto(d)}, real {escala_texto(r)}" for _, n, r, d in distintas) + ".",
                        zonas_de([v.get("caja_etiqueta") for v, *_ in distintas]), "Corrija el texto de escala de la vista.",
                        prioridad="Alta", consecuencia="Quien mida sobre el plano o lo interprete usará una escala equivocada.",
                        aprendizaje="Use el texto de escala automático de Inventor para que siga a la vista."))
    if sin_escala:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Vistas con título pero sin escala: " + _lista(n for _, n in sin_escala) + ".",
                        zonas_de([v.get("caja_etiqueta") for v, _ in sin_escala]), "Indique la escala debajo del título."))
    escalas = {round(e, 4) for _, e in _escalas_vistas(hoja)}
    campo = hoja.datos_rotulo.get("escala", {})
    # «1:20», «1/2», «3/4"=1'-0"»; la escala leída en el título de una vista o en una nota no es la del cajetín
    del_cajetin = None if motivo_dato_dudoso(hoja, "escala") else verificacion.escala_numerica(campo.get("valor", ""))
    if len(escalas) > 1 and del_cajetin:
        salida.append(h(crit, "Hallazgo", hoja.numero, f"El cajetín indica escala {campo['valor']} pero las vistas usan "
                        f"{len(escalas)} escalas distintas.", campo.get("caja"), "Use «Indicada» en el cajetín.", prioridad="Baja"))
    elif len(escalas) == 1 and del_cajetin:
        unica = next(iter(escalas))
        if abs(del_cajetin - unica) > 0.004 * unica:
            salida.append(h(crit, "Hallazgo", hoja.numero, f"El cajetín indica escala {campo['valor']} y la vista es {escala_texto(unica)}.",
                            campo.get("caja"), "Corrija la escala del cajetín.", prioridad="Media"))
    if salida:
        return salida
    texto = "Escalas declaradas coherentes" + (" con la escala real de cada vista." if any(v.get("escala") for v in hoja.vistas) else ".")
    # la mitad del punto es la escala del cajetín («Indicada» si las vistas usan varias): si no se leyó, no se afirma
    dudosa = motivo_dato_dudoso(hoja, "escala")
    if len(escalas) > 1 and not dudosa and not campo.get("valor") and campo.get("etiqueta") and campo.get("caja") \
            and hoja.texto_vectorial:
        # la casilla está y el archivo no trae nada escrito en ella (no es una lectura fallida del OCR)
        return h(crit, "Hallazgo", hoja.numero, f"La casilla «{campo['etiqueta']}» del cajetín está en blanco y las vistas "
                 f"usan {len(escalas)} escalas ({_lista(escala_texto(e) for e in sorted(escalas, reverse=True))}): debe "
                 "decir «Indicada».", campo.get("caja"), "Escriba «Indicada» en la escala del cajetín.", prioridad="Baja")
    if len(escalas) > 1 and (dudosa or not campo.get("valor")):
        texto += (f" La escala del cajetín no se pudo confirmar ({dudosa})" if dudosa else " No se leyó la escala del cajetín") \
            + f"; con {len(escalas)} escalas en las vistas debe decir «Indicada»."
        return h(crit, "Cumple", hoja.numero, texto, certeza="Inferencia", recomendacion="Confirme la escala del cajetín en el plano.")
    return h(crit, "Cumple", hoja.numero, texto)


# ------------------------------------------------------------------ E. Cotas y unidades
@por_hoja
def v_nota_unidades(ctx, crit, hoja):
    if ctx.tipo.get(hoja.numero) == "L":
        return h(crit, "No aplica", hoja.numero, "Lista de planos sin cotas.")
    texto = texto_notas(hoja) + " " + texto_hoja(hoja)
    m = re.search(r"(ALL\s+DIMENSIONS?\s+ARE\s+IN\s+\w+|DIMENSIONS?\s+(ARE\s+)?IN\s+(INCHES|MILLIMET\w*)|"
                  r"(TODAS\s+LAS\s+)?(MEDIDAS|DIMENSIONES|COTAS)\s+(ESTAN\s+)?EN\s+(MILIMETROS|PULGADAS|METROS))", texto) \
        or NOTA_MM.search(texto) or NOTA_PULGADAS.search(texto)  # «UNITS: MM», «Acotaciones en mm»
    if m:
        return h(crit, "Cumple", hoja.numero, f"Nota de unidades: «{m.group(0).strip()}».")
    if not cotas_de_medida(hoja):  # un diagrama o una lista sin cotas no necesita nota de unidades
        if hoja.texto_vectorial or ctx.doc.tipo == "idw":
            return h(crit, "No aplica", hoja.numero, "La hoja no tiene cotas.", certeza="Inferencia")
        return h(crit, "No verificable", hoja.numero, "No se leyeron cotas ni nota de unidades con OCR.", certeza="No verificable",
                 recomendacion="Confirme en el plano si hay cotas y nota de unidades.")
    return h(crit, "Hallazgo", hoja.numero, "No hay nota de unidades.", zona_notas(hoja), recomendacion="Agregue «Todas las medidas están en "
             "milímetros, a menos que se indique lo contrario» (o pulgadas).",
             consecuencia="Una cota sin unidad declarada puede leerse en mm o en pulgadas.")


def _segun(ctx, hoja):
    """« (según la nota de unidades)»: de dónde salen las unidades de la hoja, para la evidencia."""
    origen = ctx.unidades_origen.get(hoja.numero)
    return f" (según la {origen})" if origen else ""


def _certeza_unidades(ctx, hoja):
    """Las unidades son un dato del plano solo si las declara su nota (o el .idw); si se deducen de la escala gráfica,
    de las cotas o del texto, son una inferencia."""
    origen = ctx.unidades_origen.get(hoja.numero, "")
    return "Observable" if origen == "nota de unidades" or ctx.doc.tipo == "idw" else "Inferencia"


def fraccion_de_pulgada(valor):
    """El valor trae fracciones de pulgada: denominadores 2, 4, 8, 16, 32, 64 («3/4», «1 5/8», «7/16»). Una «fracción» como
    «14/22» es otra cosa (un número de equipo, una fecha o una lectura mala del OCR)."""
    fracciones = re.findall(r"(\d+)\s*/\s*(\d+)", valor or "")
    return bool(fracciones) and all(int(d) in (2, 4, 8, 16, 32, 64, 128) for _, d in fracciones)


def unidades_poco_apoyadas(ctx, hoja):
    """Por qué las unidades de una hoja leída con OCR no bastan para un hallazgo ("" si bastan): se dedujeron de las cotas y
    ninguna cota trae la unidad escrita («68.58mm») ni hay al menos dos fracciones de pulgada. Los números de un diagrama
    («1412», «14/22») no hacen un plano en pulgadas."""
    if ctx.unidades_origen.get(hoja.numero) != "unidad de las cotas" or hoja.texto_vectorial or ctx.doc.tipo == "idw":
        return ""
    u = ctx.unidades.get(hoja.numero)
    escritas = [c for c in cotas_de_medida(hoja) if c.get("unidad") == u]
    fracciones = [c for c in cotas_de_medida(hoja) if u == "in" and fraccion_de_pulgada(c["valor"]) and not c.get("rosca")]
    apoyo = escritas + [c for c in fracciones if all(c is not x for x in escritas)]
    if escritas or len(fracciones) >= 2:
        return ""
    return (f"las unidades se dedujeron de {len(apoyo)} cota(s) leída(s) con OCR"
            + (f" ({_lista((c['texto'] for c in apoyo), 3)})" if apoyo else "") + "; no bastan para decidirlas")


@por_hoja
def v_sistema_unidades(ctx, crit, hoja):
    u = ctx.unidades.get(hoja.numero)
    origen = _segun(ctx, hoja)
    if u == "mm":
        return h(crit, "Cumple", hoja.numero, f"Plano en milímetros{origen}.", certeza=_certeza_unidades(ctx, hoja))
    debil = unidades_poco_apoyadas(ctx, hoja)
    if u == "in" and debil:
        return h(crit, "No verificable", hoja.numero, f"Parece un plano en pulgadas, pero {debil}.", certeza="No verificable",
                 recomendacion="Confirme las unidades en el plano (nota de unidades o cotas).")
    if u == "in":
        return h(crit, "Hallazgo", hoja.numero, f"Plano en pulgadas{origen}: la Guía prefiere el sistema métrico y admite pulgadas "
                 "solo si el diseño lo justifica.", zonas_de(cajas_con(hoja, r"\b(INCH(ES)?|PULGADAS?)\b", 3)), recomendacion="Justifique el uso de pulgadas (p. ej. interfaz con equipo existente).",
                 certeza="Inferencia")
    return h(crit, "No verificable", hoja.numero, "No se determinaron las unidades del plano.", certeza="No verificable")


@por_hoja
def v_unidades_mixtas(ctx, crit, hoja):
    u = ctx.unidades.get(hoja.numero)
    if not u:
        return h(crit, "No verificable", hoja.numero, "No se determinaron las unidades del plano.", certeza="No verificable")
    debil = unidades_poco_apoyadas(ctx, hoja)
    if debil:
        return h(crit, "No verificable", hoja.numero, f"No se determinaron con seguridad las unidades del plano: {debil}.",
                 certeza="No verificable")
    # la unidad escrita junto al valor de cada cota («76.20mm [3.00]», «2.5 IN»); el texto de la cota puede traer
    # renglones de nota («REAM HOLE DIA IN LINE»), por eso no se busca «IN» en el texto
    otra = "mm" if u == "in" else "in"
    con_otra = [c for c in cotas_de_medida(hoja) if c.get("unidad") == otra]
    nombre = "pulgadas" if u == "in" else "milímetros"
    if con_otra:
        return h(crit, "Cumple", hoja.numero, f"Plano en {nombre}{_segun(ctx, hoja)}; {len(con_otra)} cota(s) en "
                 f"{'milímetros' if otra == 'mm' else 'pulgadas'}, identificadas con su unidad: {_lista(c['texto'] for c in con_otra)}.",
                 zonas_de([c["caja"] for c in con_otra]), certeza=_certeza_unidades(ctx, hoja))
    return h(crit, "Cumple", hoja.numero, f"Plano en {nombre}{_segun(ctx, hoja)}; no se leyeron cotas con la otra unidad escrita.",
             certeza="Inferencia")


def _decimales(v):
    m = re.search(r"\.(\d+)", v)
    return len(m.group(1)) if m else 0


def zonas_sin_cotas(hoja):
    """Zonas donde un número no es una cota: el cajetín, las tablas, las notas y el recuadro del sello («Ley 15 … de
    1959» no es una cota)."""
    zonas = [z for z in [zona_cajetin(hoja)] if z]
    zonas += [t["caja"] for t in hoja.tablas if t.get("caja")] + [n["caja"] for n in hoja.notas if n.get("caja")]
    sello = bloque_sello(hoja)
    if sello:
        zonas.append(expandir(sello["caja"], 0.004))
    return zonas


def cotas_hoja(hoja):
    """Cotas impresas en la hoja: sin las que quedan fuera del papel (no se imprimen; N-03 las informa) ni, en un PDF o
    un escaneo, los números leídos dentro del cajetín, las tablas, las notas o el recuadro del sello."""
    cotas = [c for c in hoja.cotas if not c.get("fuera")]
    if hoja.anotaciones or not cotas:  # .idw: las cotas son objetos de cota de Inventor
        return cotas
    zonas = zonas_sin_cotas(hoja)
    return [c for c in cotas if not c.get("caja")
            or not any(contiene(z, (c["caja"][0] + c["caja"][2]) / 2, (c["caja"][1] + c["caja"][3]) / 2) for z in zonas)]


def sin_cotas(ctx, hoja):
    """La hoja no tiene cotas de medida y eso es un dato fiable: en un PDF vectorial o un .idw se leen del archivo; con
    OCR, no leer cotas no prueba que no las haya."""
    return not cotas_de_medida(hoja) and (hoja.texto_vectorial or ctx.doc.tipo == "idw")


def sin_cotas_que_revisar(ctx, crit, hoja):
    """Resultado de un punto de formato de cotas cuando la hoja no tiene cotas leídas, o None si las tiene: «No aplica» si
    es un dato fiable (PDF vectorial o .idw); con OCR, «No verificable» (no leer cotas no prueba que no las haya). Así un
    punto sin nada que revisar no se informa como cumplido."""
    if cotas_de_medida(hoja):
        return None
    if sin_cotas(ctx, hoja):
        return h(crit, "No aplica", hoja.numero, "La hoja no tiene cotas.", certeza="Inferencia")
    return h(crit, "No verificable", hoja.numero, "No se leyeron cotas con OCR.", certeza="No verificable",
             recomendacion="Confirme en el plano el formato de las cotas.")


def cotas_de_medida(hoja):
    """Cotas de tamaño, posición o ángulo. Las marcas de nivel («EL 28.7», en metros sobre una referencia) no siguen las
    reglas de formato, decimales ni unidades de las cotas en mm (las marca el frente de cotas con «nivel»)."""
    return [c for c in cotas_hoja(hoja) if not c.get("nivel")]


def _valores_cota(c):
    """Valores numéricos escritos de la cota: el valor y, en una cota límite, también el otro límite."""
    return [x.strip() for x in (c.get("limites") or [c["valor"]]) if x and x.strip()]


@por_hoja
def v_formato_mm(ctx, crit, hoja):
    if ctx.unidades.get(hoja.numero) != "mm":
        return h(crit, "No aplica", hoja.numero, "El plano no está en milímetros.", certeza="Inferencia")
    vacia = sin_cotas_que_revisar(ctx, crit, hoja)
    if vacia:
        return vacia
    malas = []
    medidas = cotas_de_medida(hoja)
    for c in medidas:
        v = c["valor"].strip()
        if any(re.fullmatch(r"\.\d+", x) for x in _valores_cota(c)):
            malas.append((c, f"«{v}» sin cero antes del punto"))
        elif c.get("coma_decimal"):  # «⌀12,7»: ASME Y14.5 (§4.3) escribe los decimales con punto
            malas.append((c, f"«{c['texto']}» con coma decimal"))
        elif c.get("limites"):
            continue  # §5.3.1(c): en una cota límite los dos valores llevan los mismos decimales, con ceros si hace falta
        elif re.fullmatch(r"\d+\.0+", v):
            malas.append((c, f"«{v}» entero con decimales"))
        elif re.fullmatch(r"\d+\.\d*[1-9]0+", v) and not c["tol_sup"]:
            malas.append((c, f"«{v}» con ceros a la derecha"))
    niveles = len(cotas_hoja(hoja)) - len(medidas)
    nota = f" No se revisan {niveles} cota(s) de nivel (elevaciones en metros)." if niveles else ""
    if malas:
        return h(crit, "Hallazgo", hoja.numero, f"{len(malas)} cota(s) con formato métrico incorrecto: {_lista(m for _, m in malas)}."
                 + nota, zonas_de([c["caja"] for c, _ in malas[:20]]), "Aplique ASME Y14.5 §4.3.1.")
    return h(crit, "Cumple", hoja.numero, f"{len(medidas)} cota(s) con formato métrico correcto." + nota)


@por_hoja
def v_formato_pulgadas(ctx, crit, hoja):
    if ctx.unidades.get(hoja.numero) != "in":
        return h(crit, "No aplica", hoja.numero, "El plano no está en pulgadas.", certeza="Inferencia")
    vacia = sin_cotas_que_revisar(ctx, crit, hoja)
    if vacia and not (hoja.tolerancias or {}).get("texto"):
        return vacia
    malas = [c for c in cotas_de_medida(hoja) if any(re.fullmatch(r"0\.\d+", x) for x in _valores_cota(c))]
    # §4.3.2(a) vale para todo valor en pulgadas, también para las desviaciones de la cota («⌀1.500 -0.015/-0.020»)
    en_tolerancia = [c for c in cotas_de_medida(hoja) if all(c is not m for m in malas)
                     and any(re.fullmatch(r"[+\-±]?\s*0\.\d+", (x or "").strip()) for x in (c.get("tol_sup"), c.get("tol_inf")))]
    tolerancias = [x for x in re.findall(r"(?:±|\+/-)\s*(0\.\d+)", hoja.tolerancias.get("texto", ""))]
    partes = []
    if malas:
        partes.append(f"{len(malas)} cota(s) con cero a la izquierda ({_lista(c['valor'] for c in malas)})")
    if en_tolerancia:
        partes.append(f"{len(en_tolerancia)} cota(s) con tolerancias con cero a la izquierda ({_lista(c['texto'] for c in en_tolerancia)})")
        malas = malas + en_tolerancia
    if tolerancias:
        partes.append(f"el bloque de tolerancias usa cero a la izquierda ({', '.join(sorted(set(tolerancias)))})")
    if partes:
        return h(crit, "Hallazgo", hoja.numero, "En pulgadas los valores menores que 1 se escriben sin cero: " + "; ".join(partes) + ".",
                 zonas_de([c["caja"] for c in malas[:20]] + ([hoja.tolerancias.get("caja")] if tolerancias else [])),
                 "Escriba .040 en lugar de 0.040 (ASME Y14.5 §4.3.2).")
    return h(crit, "Cumple", hoja.numero, "Valores en pulgadas sin cero a la izquierda.")


@por_hoja
def v_fracciones(ctx, crit, hoja):
    medidas = cotas_de_medida(hoja)
    # fracciones de pulgada («3/4», «1 5/8»): «14/22» no es una medida en fracciones
    fr = [c for c in medidas if fraccion_de_pulgada(c["valor"]) and c["tipo"] not in ("nota_agujero",) and not c.get("rosca")]
    if not fr:
        leidas_del_archivo = hoja.texto_vectorial or ctx.doc.tipo == "idw"  # con OCR, las cotas leídas son una inferencia
        return h(crit, "Cumple", hoja.numero, "Cotas en formato decimal.", certeza="Observable" if leidas_del_archivo else "Inferencia") \
            if medidas else h(crit, "No aplica", hoja.numero, "Sin cotas.")
    if p(crit, "aceptar_si_tolerancia") and hoja.tolerancias.get("fracciones"):
        return h(crit, "Cumple", hoja.numero, f"{len(fr)} cota(s) en fracciones, con tolerancia general de fracciones declarada "
                 f"(±{hoja.tolerancias['fracciones']}). Práctica aceptada en planos históricos.", certeza="Inferencia")
    return h(crit, "Hallazgo", hoja.numero, f"{len(fr)} de {len(medidas)} cotas en fracciones ({_lista(c['valor'] for c in fr)}). "
             "ASME Y14.5 usa acotación decimal salvo tamaños nominales comerciales.", zonas_de([c["caja"] for c in fr[:30]]),
             "Use acotación decimal.", certeza="Observable")


@por_hoja
def v_cotas_duplicadas(ctx, crit, hoja):
    cotas = cotas_hoja(hoja)
    if not cotas:
        return h(crit, "No aplica", hoja.numero, "Sin cotas.")
    valores = Counter((c["prefijo"], c["valor"]) for c in cotas if c["tipo"] in ("cota_lineal", "cota_diametro", "cota_radio"))
    repetidas = [f"{pre}{v} ×{n}" for (pre, v), n in valores.items() if n > 1]
    return h(crit, "No verificable", hoja.numero, f"{len(cotas)} cotas leídas." + (f" Valores repetidos (revisar si son la "
             f"misma característica en dos vistas): {_lista(repetidas, 10)}." if repetidas else ""),
             certeza="Inferencia" if repetidas else "No verificable", recomendacion="Revisión del senior.")


@por_hoja
def v_cotas_referencia(ctx, crit, hoja):
    cotas = cotas_hoja(hoja)
    vacia = sin_cotas_que_revisar(ctx, crit, hoja)
    if vacia and not cotas:
        return vacia
    ref = [c for c in cotas if re.search(r"\bREF\b", normalizar(c["texto"]))]
    if ref:
        return h(crit, "Hallazgo", hoja.numero, f"{len(ref)} cota(s) de referencia marcadas con «REF»: {_lista(c['texto'] for c in ref)}. "
                 "ASME Y14.5-2018 usa paréntesis.", zonas_de([c["caja"] for c in ref]), "Escriba las cotas de referencia entre paréntesis.")
    par = [c for c in cotas if c["texto"].startswith("(")]
    return h(crit, "Cumple", hoja.numero, f"{len(par)} cota(s) de referencia entre paréntesis." if par else "Sin cotas de referencia con «REF».")


def _con_diametro(c):
    return bool(re.search(r"[Ø⌀∅]", (c.get("prefijo") or "") + c["texto"]))


@por_hoja
def v_simbolo_diametro(ctx, crit, hoja):
    rosca = r"\b(UNC|UNF|UNEF|UN|NPT|NPTF|BSP|TAP|THD|THREAD|ROSCA)\b|\bM\d+(\s*X\s*\d|\b)"
    cotas = cotas_de_medida(hoja)
    sin = [c for c in cotas if c["tipo"] == "cota_diametro" and not _con_diametro(c) and not re.search(rosca, normalizar(c["texto"]))]
    # «DIA» después del valor en lugar del símbolo; una cota que ya lleva ⌀ puede repetir «DIA» en su nota («REAM HOLE DIA»)
    dia = [c for c in cotas if re.search(r"\bDIA\b|\bDIAM\b", normalizar(c["texto"])) and not _con_diametro(c)
           and all(c is not x for x in sin)]
    if sin or dia:
        return h(crit, "Hallazgo", hoja.numero, f"Diámetros sin símbolo ⌀: {_lista(c['texto'] for c in sin + dia)}.",
                 zonas_de([c["caja"] for c in sin + dia]), "Anteponga el símbolo ⌀ al valor (ASME Y14.5 §4.5.1).")
    n = sum(1 for c in cotas if _con_diametro(c))
    return h(crit, "Cumple", hoja.numero, f"{n} diámetro(s) con símbolo ⌀.") if n else h(crit, "No aplica", hoja.numero, "Sin cotas de diámetro.")


@por_hoja
def v_angulos(ctx, crit, hoja):
    # las cotas de longitud de arco (⌒) usan la herramienta angular pero su valor es una longitud
    ang = [c for c in cotas_de_medida(hoja) if c["tipo"] == "cota_angular" and not re.search(r"[⌒^]", c["texto"])]
    if not ang:
        return h(crit, "No aplica", hoja.numero, "Sin cotas angulares.")
    sin = [c for c in ang if "°" not in c["texto"]]
    if sin:
        return h(crit, "Hallazgo", hoja.numero, f"Ángulos sin símbolo de grado: {_lista(c['texto'] for c in sin)}.",
                 zonas_de([c["caja"] for c in sin]), "Agregue «°» a cada ángulo.")
    return h(crit, "Cumple", hoja.numero, f"{len(ang)} ángulo(s) con símbolo de grado.")


@por_hoja
def v_medidas_generales(ctx, crit, hoja):
    if sin_cotas(ctx, hoja):
        # en un PDF vectorial o un .idw, un ensamble sin ninguna cota no da sus medidas generales (Guía p. 28, a.1); que
        # basten las de otra hoja del juego lo decide el revisor
        return h(crit, "Hallazgo", hoja.numero, "El ensamble no tiene cotas: no indica sus medidas generales ni las necesarias "
                 "para fabricación, manejo, traslado e instalación.", hoja.rotulo,
                 "Acote las medidas generales del conjunto y las de instalación, o remita al plano del juego que las tiene.",
                 certeza="Inferencia", consecuencia="Quien traslada o instala el conjunto no conoce su tamaño ni sus puntos de fijación.")
    return h(crit, "No verificable", hoja.numero, f"{len(cotas_hoja(hoja))} cotas en el ensamble. Confirme que estén las medidas generales y las "
             "necesarias para manejo, traslado e instalación.", certeza="No verificable", recomendacion="Revisión del senior.")


@por_hoja
def v_estilo_unidades(ctx, crit, hoja):
    fuentes = sorted({t.fuente for t in visibles(hoja) if t.fuente})
    return h(crit, "No verificable", hoja.numero, "El estilo de Inventor no se lee del archivo en esta versión. Unidades detectadas: "
             f"{ {'in': 'pulgadas', 'mm': 'milímetros'}.get(ctx.unidades.get(hoja.numero), 'no determinadas') }; fuentes: "
             f"{', '.join(fuentes) or 'no disponibles'}.", certeza="No verificable")


# ------------------------------------------------------------------ F. Tolerancias
def tolerancia_propia(c):
    """La cota trae su tolerancia: desviaciones («±0.5», «+0.2/0»), dos límites («90.050/90.100»), clase de ajuste
    («⌀25 H7») o un solo límite («25 MAX», «⌀12 MÍN.»)."""
    return bool(c.get("tol_sup") or c.get("limites") or c.get("ajuste")) or \
        bool(re.search(r"\b(MAX|MIN|MAXIMO|MINIMO)\b", normalizar(c["texto"])))


def requiere_tolerancia(c):
    """Las cotas de referencia (información, ASME Y14.5 §1.3.52), las de nivel y las roscas (su clase es la tolerancia)
    no se toleran; las notas de agujero llevan la tolerancia en su texto."""
    return not (c.get("referencia") or c.get("nivel") or c.get("rosca") or c["tipo"] == "nota_agujero")


# frase que declara las tolerancias generales; tiene que seguirla un valor («±», «+/-») para no tomar un rótulo vacío
DECLARA_TOLERANCIA = re.compile(
    r"\b(?:(?:UNLESS\s+OTHERWISE\s+(?:SPECIFIED|NOTED|STATED|INDICATED)|A\s+MENOS\s+QUE\s+SE\s+(?:INDIQUE|ESPECIFIQUE)\s+"
    r"(?:LO\s+)?CONTRARIO|SALVO\s+(?:QUE\s+SE\s+)?(?:INDIQUE|ESPECIFIQUE|INDICACION)\w*(?:\s+(?:LO\s+)?CONTRARI[OA])?|"
    r"EXCEPTO\s+DONDE\s+SE\s+INDIQUE)\b[^.]{0,60}?\bTOLERAN\w*|GENERAL\s+TOLERANCES?|TOLERANCIAS?\s+(?:GENERAL(?:ES)?|"
    r"DIMENSIONAL(?:ES)?))\b")
VALOR_TOLERANCIA = re.compile(r"(±|\+\s*/\s*-|\+-)\s*\.?\d")


def tolerancia_general_declarada(hoja):
    """Tolerancia general de la hoja: el bloque leído (notas.py), ISO 2768 citada o un texto que la declara con sus valores
    («A MENOS QUE SE INDIQUE LO CONTRARIO, LAS TOLERANCIAS … FRACCIONES: +/- 1/64») aunque el bloque no se haya leído
    como tal. Devuelve el texto encontrado o ""."""
    if hoja.tolerancias:
        return hoja.tolerancias.get("texto") or "bloque de tolerancias"
    texto = texto_hoja(hoja)
    m = re.search(r"ISO\s*2768\S*", texto)
    if m:
        return m.group(0)
    for m in DECLARA_TOLERANCIA.finditer(texto):
        v = VALOR_TOLERANCIA.search(texto, m.end(), m.end() + 200)
        if v:
            return texto[m.start():min(v.end() + 12, m.end() + 200)].strip()
    return ""


@por_hoja
def v_tolerancia_cotas(ctx, crit, hoja):
    cotas = [c for c in cotas_de_medida(hoja) if requiere_tolerancia(c)]
    if not cotas:
        return h(crit, "No aplica", hoja.numero, "Sin cotas que requieran tolerancia.")
    sin = [c for c in cotas if not tolerancia_propia(c)]
    general = tolerancia_general_declarada(hoja)
    if general:
        return h(crit, "Cumple", hoja.numero, f"{len(cotas) - len(sin)} cota(s) con tolerancia propia; las otras {len(sin)} quedan "
                 f"cubiertas por la tolerancia general («{general[:80]}»).", hoja.tolerancias.get("caja"),
                 certeza="Observable" if hoja.tolerancias else "Inferencia")
    if sin:
        return h(crit, "Hallazgo", hoja.numero, f"{len(sin)} de {len(cotas)} cota(s) sin tolerancia y el plano no declara tolerancia "
                 "general (no se cuentan las cotas de referencia, de nivel ni las roscas).",
                 zonas_de([c["caja"] for c in sin[:30]]), "Declare la tolerancia general o tolere cada cota.",
                 consecuencia="Sin tolerancia no hay criterio de aceptación en la inspección.")
    return h(crit, "Cumple", hoja.numero, "Todas las cotas tienen tolerancia propia.")


@por_hoja
def v_sistema_tolerancias(ctx, crit, hoja):
    texto = texto_hoja(hoja)
    iso = bool(re.search(r"ISO\s*2768", texto))
    asme = bool(re.search(r"ASME\s*Y\s*14\.5", texto))
    # un globo partido («1 / M-3833») que el detector tomó por un marco de tolerancia no es GD&T
    marcos = [m for m in simbolos.de_tipo(hoja, "marco_gdt")
              if not (m.get("origen") == "detector" and (re.fullmatch(r"\d{1,3}[A-Z]{0,2}\s*/?\s*[A-Z]{1,2}-\d{3,5}", (m.get("texto") or "").strip())
                                                         or any(_misma_marca(m["caja"], g["caja"]) for g in hoja.globos)))]
    gdt = len(marcos) or sum(1 for t in visibles(hoja) if re.search(r"[⌖⏥⌭↗⌰◎⌯∠⊥∥]", t.texto))
    del_detector = bool(marcos) and marcos[0].get("origen") == "detector"
    if iso and asme:
        return h(crit, "Hallazgo", hoja.numero, "Declara ISO 2768 y ASME Y14.5 a la vez. Conflicto C-05 pendiente: confirme la combinación "
                 "aceptada.", certeza="Inferencia")
    if gdt and not (iso or asme):
        return h(crit, "Hallazgo", hoja.numero, f"{gdt} marco(s) de tolerancia geométrica"
                 + (" (ubicados por el detector de símbolos)" if del_detector else "") + " sin declarar la norma (ASME Y14.5 o ISO).",
                 zonas_de([m["caja"] for m in marcos]) if del_detector else None,
                 recomendacion="Declare la norma de tolerancias geométricas.", prioridad="Media",
                 certeza="Inferencia" if del_detector else "Observable")
    return h(crit, "Cumple", hoja.numero, "Sistema de tolerancias: " + ("ASME Y14.5" if asme else "ISO 2768" if iso else
                                                                         "tolerancias directas y generales sin GD&T") + ".")


@por_hoja
def v_declaracion_asme(ctx, crit, hoja):
    if ctx.tipo.get(hoja.numero) == "L":
        return h(crit, "No aplica", hoja.numero, "Lista de planos sin cotas.")
    m = re.search(r"ASME\s*Y\s*14\.5\s*(M)?\s*[-–]?\s*((?:19|20)\d\d)?", texto_hoja(hoja))
    if not m and sin_cotas(ctx, hoja):
        return h(crit, "No aplica", hoja.numero, "La hoja no tiene cotas ni tolerancias: no hay acotación a la que aplicar la norma.",
                 certeza="Inferencia")
    if not m:
        return h(crit, "Hallazgo", hoja.numero, "El plano no declara la norma de acotación y tolerancias (ASME Y14.5 con su edición).",
                 zona_notas(hoja), recomendacion="Agregue la nota «Acotación y tolerancias según ASME Y14.5-2018».",
                 consecuencia="Sin la norma declarada, los símbolos y reglas de acotación admiten varias interpretaciones.")
    edicion = m.group(2)
    if not edicion:
        return h(crit, "Hallazgo", hoja.numero, f"Declara «{m.group(0).strip()}» sin edición.",
                 zonas_de(cajas_con(hoja, r"ASME\s*Y\s*14\.5")), recomendacion="Indique la edición (2018).",
                 prioridad="Baja")
    if edicion != "2018":
        return h(crit, "Cumple", hoja.numero, f"Declara {m.group(0).strip()}. La edición adoptada en el proyecto es 2018; la de este "
                 "plano corresponde a cuando se dibujó.", certeza="Inferencia")
    return h(crit, "Cumple", hoja.numero, f"Declara {m.group(0).strip()}.")


def v_formato_tolerancias(ctx, crit):
    salida = []
    objetivo = p(crit, "unidades")
    for hoja in ctx.hojas():
        if not aplica(ctx, crit, hoja):
            salida.append(no_aplica(ctx, crit, hoja))
            continue
        if ctx.unidades.get(hoja.numero) != objetivo:
            salida.append(h(crit, "No aplica", hoja.numero, f"El plano no está en {'milímetros' if objetivo == 'mm' else 'pulgadas'}.",
                            certeza="Inferencia"))
            continue
        medidas = cotas_de_medida(hoja)
        con_tol = [c for c in medidas if c["tol_sup"] and not re.search(r"/", c["valor"])]
        limites = [c for c in medidas if c.get("limites") and not any("/" in x for x in c["limites"])]
        malas = []  # (cota, motivo): el motivo dice qué corregir en cada una
        for c in con_tol:
            dv = _decimales(c["valor"])
            tols = [x for x in (c["tol_sup"], c["tol_inf"]) if x]
            motivos = []
            if objetivo == "in":
                # §5.3.2: la cota y sus desviaciones llevan los mismos decimales, también la nula, con su signo (.500 +.005/-.000)
                nulas = [t for t in tols if re.fullmatch(r"[+\-±]?0", t)]
                otras = [t for t in tols if t not in nulas]
                distintas = [t for t in otras if _decimales(t) != dv]
                if distintas:
                    motivos.append(f"la cota lleva {dv} decimal(es); " + ", ".join(f"{t} lleva {_decimales(t)}" for t in distintas))
                # la nula lleva los decimales de la otra desviación («⌀1.00 +.002/-0» se corrige a «⌀1.000 +.002/-.000»)
                n = max([_decimales(t) for t in otras] + [dv])
                if nulas and n:
                    signo = "+" if nulas[0] == c["tol_sup"] and nulas[0] != c["tol_inf"] else "-"
                    motivos.append(f"la desviación nula «{nulas[0]}» se escribe con su signo y {n} decimales («{signo}.{'0' * n}»)")
            else:
                # §5.3.1(a): la desviación nula es «0» sin signo y no lleva los decimales de la otra («+0.2/0» está bien)
                nulas = [t for t in tols if re.fullmatch(r"0(\.0+)?", t)]
                otras = [t for t in tols if t not in nulas]
                con_signo = [t for t in tols if re.fullmatch(r"[+\-]0(\.0+)?", t)]
                if con_signo:
                    motivos.append(f"la desviación nula «{con_signo[0]}» se escribe «0», sin signo")
                if len(otras) == 2 and _decimales(otras[0]) != _decimales(otras[1]) and not con_signo:
                    motivos.append(f"las desviaciones {otras[0]} y {otras[1]} con decimales distintos")
            if motivos:
                malas.append((c, f"«{c['texto']}»: {'; '.join(motivos)}"))
        # §5.3.1(c) y §5.3.2(c): los dos valores de una cota límite llevan los mismos decimales
        malas += [(c, f"«{c['texto']}»: los dos límites con decimales distintos") for c in limites
                  if _decimales(c["limites"][0]) != _decimales(c["limites"][1])]
        con_tol += limites
        if malas:
            salida.append(h(crit, "Hallazgo", hoja.numero, f"{len(malas)} tolerancia(s) con formato incorrecto: {_lista(m for _, m in malas)}.",
                            zonas_de([c["caja"] for c, _ in malas]), "En pulgadas use los mismos decimales en cota y tolerancias (§5.3.2); "
                            "en mm, la tolerancia unilateral nula es «0» sin signo (§5.3.1); los dos límites de una cota límite "
                            "llevan los mismos decimales."))
        elif con_tol:
            salida.append(h(crit, "Cumple", hoja.numero, f"{len(con_tol)} tolerancia(s) con formato correcto."))
        else:
            salida.append(h(crit, "No aplica", hoja.numero, "Sin tolerancias decimales en las cotas."))
    return salida


@por_hoja
def v_recubrimiento(ctx, crit, hoja):
    texto = texto_hoja(hoja)
    if not re.search(PINTURA, texto):
        return h(crit, "No aplica", hoja.numero, "No se indica recubrimiento ni pintura.", certeza="Inferencia")
    if re.search(r"\b(BEFORE|AFTER|ANTES|DESPUES)\b.{0,40}\b(COAT\w*|PLAT\w*|PAINT\w*|PINTUR\w*|RECUBR\w*|METALLIZ\w*)\b|"
                 r"\b(COAT\w*|PLAT\w*|PAINT\w*|PINTUR\w*|RECUBR\w*|METALLIZ\w*)\b.{0,40}\b(BEFORE|AFTER|ANTES|DESPUES)\b", texto):
        return h(crit, "Cumple", hoja.numero, "Indica si las dimensiones aplican antes o después del recubrimiento.", certeza="Inferencia")
    return h(crit, "Hallazgo", hoja.numero, "La pieza lleva recubrimiento o pintura y no se indica si las dimensiones aplican antes o "
             "después de aplicarlo.", zonas_de(cajas_con(hoja, PINTURA)), recomendacion="Agregue la nota (ASME Y14.5 §5.4.1).",
             certeza="Inferencia",
             consecuencia="Ajustes y tolerancias estrechas pueden no cumplirse tras el recubrimiento.")


# ------------------------------------------------------------------ G. Soldadura
@por_hoja
def v_soldadura(ctx, crit, hoja):
    simbolos_s = simbolos.de_tipo(hoja, "soldadura")
    del_detector = bool(simbolos_s) and simbolos_s[0].get("origen") == "detector"
    texto = texto_hoja(hoja)
    por_texto = re.search(r"\b(WELD\w*|SOLDAD\w*|SOLDAR)\b", texto)
    hay = simbolos_s or por_texto
    if not hay:
        return h(crit, "No aplica", hoja.numero, "Sin soldaduras.", certeza="Inferencia")
    aspecto = p(crit, "aspecto")
    caja = zonas_de([a["caja"] for a in simbolos_s])
    origen = " (símbolos ubicados por el detector; confírmelos)" if del_detector and not por_texto else ""
    # una ausencia en texto de OCR no es observable: el OCR pudo leer mal la nota
    certeza_hay = "Inferencia" if (del_detector and not por_texto) or not hoja.texto_vectorial else "Observable"
    if aspecto == "aws":
        if re.search(r"AWS\s*D\s*[1IL]\s*\.\s*[1IL]\b", texto):  # el OCR confunde 1, I y l
            return h(crit, "Cumple", hoja.numero, "Nota de soldadura según AWS D1.1.")
        return h(crit, "Hallazgo", hoja.numero, "Hay soldaduras y no se cita AWS D1.1 en las notas" + origen + ".", caja,
                 "Agregue «Los trabajos de soldadura cumplirán AWS D1.1, última versión».", certeza=certeza_hay)
    if aspecto == "electrodo":
        if re.search(r"\b(E\s?70\d\d|E\s?60\d\d|E\s?70XX|ELECTRODES?|ELECTRODOS?|LOW\s+HYDROGEN|BAJO\s+(CONTENIDO\s+DE\s+)?HIDROGENO|"
                     r"ARCO\s+ELECTRICO|GMAW|SMAW|FCAW|GTAW|SAW)\b", texto):
            return h(crit, "Cumple", hoja.numero, "Indica proceso o electrodo de soldadura.")
        return h(crit, "Hallazgo", hoja.numero, "No se indica proceso ni electrodo de soldadura" + origen + ".", caja,
                 "Indique proceso y electrodo (Anexo 32 nota 7).", certeza="Inferencia")

    def _texto(a):
        return " ".join(a.get("textos", [])) if "textos" in a else a.get("texto", "")
    if not simbolos_s:
        return h(crit, "No verificable", hoja.numero, "Las notas mencionan soldadura, pero no se ubicaron símbolos de soldadura en "
                 "la hoja.", recomendacion="Verifique en el plano si las soldaduras están indicadas con su símbolo.",
                 certeza="No verificable")
    if aspecto == "simbolos":
        return h(crit, "No verificable", hoja.numero, f"{len(simbolos_s)} símbolo(s) de soldadura{origen}: {_lista(_texto(a) for a in simbolos_s)}. "
                 "Revise flecha, tamaño, tipo y «Típ.» (AWS A2.4 no disponible).", caja, certeza="No verificable")
    return h(crit, "Cumple", hoja.numero, f"{len(simbolos_s)} símbolo(s) de soldadura en la hoja{origen}.", caja, certeza="Inferencia")


# ------------------------------------------------------------------ H. Lista de partes
def listas_partes(hoja):
    return [t for t in hoja.tablas if t["tipo"] == "lista_partes"]


def globos_con_plano(hoja):
    """Globos partidos que remiten al plano de su parte («1 / M-3831»): la parte se define en ese plano."""
    return [g for g in hoja.globos if (g.get("referencia") or "").strip()]


# renglón que remite a otro plano por la numeración o la lista de las piezas («VER NUMERACIÓN EN PLANOS 5184-0002-M-0001
# Y …», «SEE DWG 1234 FOR PARTS LIST», «PARA LA LISTA DE PARTES VER PLANO …»)
REMITE_LISTA = (r"\b(VER|SEE|REFER\s+TO|CONSULTAR)\b.{0,40}\b(NUMERACION|LISTA(?:DO)?\s+DE\s+(PARTES|MATERIALES|COMPONENTES)|PARTS?\s+LIST|"
                r"BILL\s+OF\s+MATERIALS?|ITEM\s+NUMBERS?|B\.?O\.?M\.?)\b|\b(NUMERACION|LISTA(?:DO)?\s+DE\s+PARTES|PARTS?\s+LIST|ITEM\s+NUMBERS?)\b"
                r".{0,40}\b(VER|SEE|EN\s+(EL\s+)?PLANO|ON\s+(DWG|DRAWING))\b")


def lista_en_otro_plano(hoja):
    """Renglón que remite a otro plano por la numeración o la lista de partes de la hoja, o None."""
    return next((r for r in renglones(hoja) if re.search(REMITE_LISTA, r.norm)
                 and re.search(r"\b(PLANOS?|DWGS?|DRAWINGS?|HOJAS?|SHEETS?)\b|\d{3,}", r.norm)), None)


@por_hoja
def v_lista_partes(ctx, crit, hoja):
    lp = listas_partes(hoja)
    if lp:
        return h(crit, "Cumple", hoja.numero, f"{len(lp)} lista(s) de partes con {sum(len(t['filas']) for t in lp)} ítem(s).",
                 zonas_de([t["caja"] for t in lp]))
    con_plano = globos_con_plano(hoja)
    if hoja.globos and len(con_plano) >= 0.8 * len(hoja.globos):
        # las partes se identifican por su plano: la lista del ensamble puede estar en otra hoja del juego
        planos = sorted({g["referencia"].strip() for g in con_plano})
        return h(crit, "No verificable", hoja.numero, f"La hoja no tiene lista de partes; {len(con_plano)} de sus {len(hoja.globos)} "
                 f"globos remiten al plano de cada parte ({_lista(planos, 8)}): la lista puede estar en otro plano del juego.",
                 zonas_de([g["caja"] for g in con_plano]), "Confirme que el juego incluya la lista de partes, ferretería y componentes "
                 "del ensamble.", certeza="Inferencia")
    remite = lista_en_otro_plano(hoja)
    if remite:
        return h(crit, "No verificable", hoja.numero, f"La hoja no tiene lista de partes y remite a otro plano para la numeración de "
                 f"sus piezas: «{remite.texto[:120]}».", remite.caja, "Confirme que ese plano tenga la lista de partes del ensamble.",
                 certeza="Inferencia")
    return h(crit, "Hallazgo", hoja.numero, "El ensamble no tiene lista de partes.", recomendacion="Agregue la lista de partes, "
             "ferretería y componentes.", consecuencia="No se puede comprar ni armar el conjunto sin la lista de partes.")


@por_hoja
def v_encabezados_lista(ctx, crit, hoja):
    lp = listas_partes(hoja)
    if not lp:
        return h(crit, "No aplica", hoja.numero, "Sin lista de partes.")
    salida = []
    for t in lp:
        claves = set(t["claves"])
        faltan = [n for n, k in (("Ítem", "item"), ("Cant.", "cantidad"), ("Componente", "parte"), ("Descripción", "descripcion"))
                  if k not in claves]
        problemas = []
        sin_titulo = [k for k in t["claves"] if k.startswith("sin_titulo")]
        if faltan and sin_titulo and not hoja.texto_vectorial:
            salida.append(h(crit, "No verificable", hoja.numero, f"Lista «{t.get('titulo') or 'sin título'}»: no se leyeron las "
                            f"columnas {', '.join(faltan)}; hay {len(sin_titulo)} columna(s) cuyo encabezado no leyó el OCR. "
                            f"Columnas: {', '.join(t['columnas'])}.", t["caja"], "Confirme los encabezados en el plano.",
                            certeza="No verificable"))
            continue
        if faltan:
            problemas.append("faltan las columnas " + ", ".join(faltan))
        if not p(crit, "solo_columnas") and not re.search(r"LISTA(?:DO)?\s+DE\s+PARTES|PARTS\s+LIST", normalizar(t.get("titulo", ""))):
            # con título leído que no es de lista de partes se dice cuál es: «sin título» sería falso
            problemas.append(f"el título «{t['titulo']}» no es «Lista de partes para …»" if (t.get("titulo") or "").strip()
                             else "no tiene título «Lista de partes para …»")
        if problemas:
            salida.append(h(crit, "Hallazgo", hoja.numero, f"Lista «{t.get('titulo') or 'sin título'}»: " + "; ".join(problemas) +
                            f". Columnas: {', '.join(t['columnas'])}.", t["caja"], "Use la lista de partes del estilo ISO español."))
    return salida or h(crit, "Cumple", hoja.numero, f"{len(lp)} lista(s) de partes con encabezados completos.", zonas_de([t["caja"] for t in lp]))


@por_hoja
def v_descripcion_material(ctx, crit, hoja):
    lp = listas_partes(hoja)
    if not lp:
        return h(crit, "No aplica", hoja.numero, "Sin lista de partes.")
    sin = []
    for t in lp:
        for f in t["filas"]:
            texto = normalizar(" ".join(v for k, v in f.items() if k not in ("item", "cantidad") and not k.startswith("_")))
            if not re.search(MATERIAL, texto):
                sin.append((f.get("item", "?"), f.get("parte") or f.get("descripcion") or "", f.get("_caja")))
    if sin:
        return h(crit, "Hallazgo", hoja.numero, f"{len(sin)} ítem(s) sin material, especificación ni plano de referencia: "
                 f"{_lista(f'{i} {d}' for i, d, _ in sin)}.", zonas_de([c for *_, c in sin]),
                 "Agregue material y especificación (p. ej. «Acero ASTM A36, espesor 1/2 in»).", certeza="Inferencia",
                 consecuencia="Compras y taller deben consultar qué material usar.")
    return h(crit, "Cumple", hoja.numero, "Todos los ítems indican material, especificación o plano de referencia.")


@por_hoja
def v_referencia_partes(ctx, crit, hoja):
    lp = listas_partes(hoja)
    if not lp:
        return h(crit, "No aplica", hoja.numero, "Sin lista de partes.")
    con = sin = 0
    for t in lp:
        for f in t["filas"]:
            if re.search(r"\b(SEE\s+(DRAWING|DWG|ASSEMBLY)|VER\s+(PLANO|HOJA|ENSAMBLE))\b|\b\d{3,5}-\d{1,4}\b", normalizar(" ".join(map(str, f.values())))):
                con += 1
            else:
                sin += 1
    return h(crit, "Cumple" if con else "No verificable", hoja.numero, f"{con} ítem(s) remiten a su plano; {sin} sin referencia "
             "(pueden ser comerciales o ferretería).", certeza="Inferencia")


@por_hoja
def v_partes_existentes(ctx, crit, hoja):
    texto = texto_hoja(hoja)
    existentes = re.findall(r"EXISTING\s+[A-Z ]{3,40}|[A-Z ]{3,30}\s+EXISTENTE", texto)
    if not existentes:
        return h(crit, "No aplica", hoja.numero, "No se mencionan partes existentes.", certeza="Inferencia")
    return h(crit, "Cumple", hoja.numero, f"Partes existentes identificadas: {_lista(sorted(set(x.strip() for x in existentes)))}.",
             certeza="Inferencia")


def _norm_item(x):
    return re.sub(r"[^A-Z0-9]", "", normalizar(x or ""))


def _misma_marca(a, b):
    """Dos cajas marcan el mismo globo: el centro de una cae dentro de la otra."""
    return contiene(expandir(b, 0.002), (a[0] + a[2]) / 2, (a[1] + a[3]) / 2) or \
        contiene(expandir(a, 0.002), (b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def globos_de_hoja(ctx, hoja):
    """(globos, círculos del detector sin número). Los globos son los leídos y, si el detector ubicó otros círculos de
    globo con su número escrito dentro (en un PDF vectorial, «24A» del texto del archivo), también esos: la lectura de
    globos no siempre reconoce los alfanuméricos. Un círculo del detector que ya es un globo leído no se cuenta dos veces.
    En un plano hidráulico o neumático los círculos sin número son componentes del esquema (bomba, motor, manómetro)."""
    globos = list(hoja.globos)
    if hoja.anotaciones or ctx.tipo.get(hoja.numero) == "H":
        return globos, []
    detectados = [s for s in hoja.simbolos if s["tipo"] == "globo" and s.get("origen") == "detector"]
    for g in simbolos.globos_detectados(hoja):
        if not any(_misma_marca(g["caja"], x["caja"]) for x in globos):
            globos.append(g)
    sin_numero = [s for s in detectados if not any(_misma_marca(s["caja"], x["caja"]) for x in globos)]
    return globos, sin_numero


@por_hoja
def v_globos(ctx, crit, hoja):
    lp = listas_partes(hoja)
    # escaneos: globos que el detector ubicó pero cuyo número no se pudo leer
    globos_hoja, detectados = globos_de_hoja(ctx, hoja)
    sin_numero = len(detectados)
    if not lp and not globos_hoja and not detectados:
        return h(crit, "No aplica", hoja.numero, "Sin globos ni lista de partes.")
    items = {_norm_item(f.get("item")) for t in lp for f in t["filas"] if f.get("item")}
    sin_numero_lista = sum(1 for t in lp for f in t["filas"] if f.get("_sin_item"))  # filas cuyo ítem no leyó el OCR
    globos = Counter(_norm_item(g["numero"]) for g in globos_hoja)
    # el globo partido que remite a otro plano («1 / M-3831») identifica la parte en ese plano, no en la lista de esta hoja
    con_plano = {_norm_item(g["numero"]) for g in globos_hoja if (g.get("referencia") or "").strip()}
    aviso = (f" El detector ubicó {sin_numero} globo(s) más sin número legible: la correspondencia no se puede completar."
             if sin_numero else "")
    if not globos_hoja:
        if sin_numero:
            return h(crit, "No verificable", hoja.numero, f"La lista de partes tiene {len(items)} ítem(s) y el detector ubicó "
                     f"{sin_numero} globo(s) cuyo número no se pudo leer.", zonas_de([s["caja"] for s in detectados]),
                     "Compare los globos con la lista de partes en el plano.", certeza="No verificable")
        if not items:
            return h(crit, "No verificable", hoja.numero, "Hay una lista de partes sin ítems legibles y la hoja no tiene globos.",
                     zonas_de([t["caja"] for t in lp]), "Revise la lista de partes y los globos en el plano.", certeza="No verificable")
        return h(crit, "Hallazgo", hoja.numero, f"La lista de partes tiene {len(items)} ítem(s) y la hoja no tiene globos.",
                 zonas_de([t["caja"] for t in lp]), "Identifique cada ítem con un globo en las vistas.",
                 certeza="Observable" if hoja.texto_vectorial else "Inferencia")
    if not items:
        n = sum(globos.values()) + sin_numero
        n_plano = sum(1 for g in globos_hoja if (g.get("referencia") or "").strip())
        remite = lista_en_otro_plano(hoja)
        return h(crit, "No verificable", hoja.numero, f"{n} globo(s) en la hoja y no se encontró o no se pudo leer la lista de "
                 "partes (puede estar en otra hoja)." + (f" {n_plano} globo(s) remiten al plano de su parte." if n_plano else "")
                 + (f" La hoja remite a otro plano: «{remite.texto[:100]}»." if remite else ""),
                 zonas_de([g["caja"] for g in globos_hoja] + [s["caja"] for s in detectados]),
                 "Compare los globos con la lista de partes del conjunto.", certeza="No verificable")
    sin_globo = sorted(items - set(globos), key=lambda x: (len(x), x))
    # en una hoja de partes, la vista titulada con el número de la pieza («24C. BASE DEL CILINDRO») la identifica como lo
    # haría un globo: no leer su globo no es evidencia de que falte
    por_titulo = sorted(items_en_titulos(hoja) & set(sin_globo), key=lambda x: (len(x), x)) \
        if ctx.tipo.get(hoja.numero) == "P" and sin_globo else []
    sin_globo = [x for x in sin_globo if x not in por_titulo]
    nota_titulos = (f" {len(por_titulo)} ítem(s) sin globo leído se identifican por el título de su vista: "
                    f"{_lista(por_titulo, 8)}." if por_titulo else "")
    sin_item = sorted(set(globos) - items - con_plano, key=lambda x: (len(x), x))
    # números leídos con OCR (en un escaneo); en un PDF vectorial el número del globo del detector es texto del archivo
    por_ocr = any(g.get("origen") == "detector" for g in globos_hoja) and not hoja.texto_vectorial
    del_detector = sum(1 for g in globos_hoja if g.get("origen") == "detector" and all(g is not x for x in hoja.globos))
    nota_detector = (f" {del_detector} globo(s) se ubicaron con el detector de símbolos y su número se leyó dentro del círculo."
                     if del_detector else "")
    salida = []
    if sin_globo and sin_numero:
        salida.append(h(crit, "No verificable", hoja.numero, f"Ítems de la lista sin globo leído: {_lista(sin_globo, 15)}." + aviso,
                        zonas_de([t["caja"] for t in lp]), "Compare los globos sin número legible con estos ítems.",
                        certeza="No verificable"))
    elif sin_globo:
        salida.append(h(crit, "Hallazgo", hoja.numero, f"Ítems de la lista sin globo en la hoja: {_lista(sin_globo, 15)}."
                        + nota_detector + nota_titulos,
                        zonas_de([t["caja"] for t in lp]), "Agregue los globos faltantes o confirme que el ítem se muestra en otra hoja.",
                        certeza="Observable" if hoja.anotaciones else "Inferencia"))
    if sin_item and (por_ocr or sin_numero_lista):
        cajas = [g["caja"] for g in globos_hoja if _norm_item(g["numero"]) in sin_item]
        salida.append(h(crit, "No verificable", hoja.numero, f"Números de globo que no aparecen en la lista de partes leída: "
                        f"{_lista(sin_item, 15)}."
                        + (f" La lista tiene {sin_numero_lista} fila(s) cuyo número de ítem no se pudo leer." if sin_numero_lista else "")
                        + (" Los números se leyeron con OCR y pueden tener errores." if por_ocr else ""), zonas_de(cajas),
                        "Compare esos globos con la lista de partes en el plano.", certeza="No verificable"))
    elif sin_item:
        cajas = [g["caja"] for g in globos_hoja if _norm_item(g["numero"]) in sin_item]
        salida.append(h(crit, "Hallazgo", hoja.numero, f"Globos sin ítem en la lista de partes: {_lista(sin_item, 15)}." + nota_detector,
                        zonas_de(cajas), "Corrija el número del globo o agregue el ítem.",
                        certeza="Observable" if hoja.anotaciones else "Inferencia",
                        consecuencia="Un globo sin ítem deja una pieza sin identificar para compra o armado."))
    return salida or h(crit, "Cumple", hoja.numero, f"{len(globos)} globo(s) y {len(items)} ítem(s) se corresponden." + nota_detector
                       + nota_titulos, certeza="Inferencia" if del_detector or por_titulo else "Observable")


@por_hoja
def v_orden_items(ctx, crit, hoja):
    lp = listas_partes(hoja)
    if not lp:
        return h(crit, "No aplica", hoja.numero, "Sin lista de partes.")
    salida = []
    for t in lp:
        filas = [f for f in t["filas"] if f.get("_caja")]
        if len(filas) < 2:
            continue
        ys = [f["_caja"][1] for f in filas]
        abajo_arriba = ys == sorted(ys, reverse=True)
        if not abajo_arriba:
            salida.append(h(crit, "Hallazgo", hoja.numero, f"Lista «{t.get('titulo') or 'sin título'}» numerada de arriba hacia abajo; "
                            "los anexos numeran de abajo hacia arriba con la lista sobre el cajetín.", t["caja"],
                            "Preferencia de presentación de los anexos; confirme con el senior.", certeza="Observable"))
    return salida or h(crit, "Cumple", hoja.numero, "Ítems numerados de abajo hacia arriba.")


# ------------------------------------------------------------------ I. Notas
@por_hoja
def v_notas_numeradas(ctx, crit, hoja):
    bloques = [n for n in hoja.notas if not (n.get("caja") and n["caja"][0] >= 1.0)]
    if not bloques:
        if ctx.tipo.get(hoja.numero) in ("E", "P", "H"):
            return h(crit, "Hallazgo", hoja.numero, "No hay bloque de notas generales.", recomendacion="Agregue «Notas generales» numeradas.")
        return h(crit, "No aplica", hoja.numero, "Sin notas.")
    salida = []
    for n in bloques:
        titulo = n.get("titulo") or "(sin título)"
        numeros = [int(i["numero"]) for i in n["items"] if str(i["numero"]).isdigit()]
        if not numeros:
            salida.append(h(crit, "Hallazgo", hoja.numero, f"El bloque «{titulo}» no está numerado.", n["caja"], "Numere las notas."))
            continue
        detalle = _numeracion(numeros)
        # subpuntos de cada nota: «3.1», «3.2», … seguidos y con el número de su nota
        for i in n["items"]:
            subs = i.get("subnotas") or []
            if not subs:
                continue
            ajenos = [s["numero"] for s in subs if str(s["numero"]).split(".")[0] != str(i["numero"])]
            orden = [int(str(s["numero"]).split(".")[1]) for s in subs if re.fullmatch(r"\d+\.\d+", str(s["numero"]))]
            sub_detalle = _numeracion(orden) if orden else []
            if ajenos:
                sub_detalle.append("subpuntos de otra nota " + ", ".join(map(str, ajenos)))
            if sub_detalle:
                detalle.append(f"subpuntos de la nota {i['numero']}: {'; '.join(sub_detalle)}")
        if detalle:
            salida.append(h(crit, "Hallazgo", hoja.numero, f"«{titulo}»: numeración no consecutiva ({'; '.join(detalle)}).", n["caja"],
                            "Renumere las notas de forma consecutiva y revise las referencias «ver nota n».",
                            consecuencia="Las referencias «ver nota n» pueden apuntar a la nota equivocada."))
    def _resumen(n):
        subs = sum(len(i.get("subnotas") or []) for i in n["items"])
        return (f"«{n.get('titulo') or '(sin título)'}» con {len(n['items'])} notas numeradas"
                + (f" y {subs} subpuntos" if subs else ""))
    return salida or h(crit, "Cumple", hoja.numero, "; ".join(_resumen(n) for n in bloques) + ".", zonas_de([n["caja"] for n in bloques]))


def _numeracion(numeros):
    """Problemas de una numeración que debe ser 1, 2, 3…: números repetidos, faltantes o fuera de orden."""
    if numeros == list(range(1, len(numeros) + 1)):
        return []
    repetidos = sorted({x for x in numeros if numeros.count(x) > 1})
    faltan = sorted(set(range(1, max(numeros) + 1)) - set(numeros))
    detalle = []
    if repetidos:
        detalle.append("números repetidos " + ", ".join(map(str, repetidos)))
    if faltan:
        detalle.append("faltan " + ", ".join(map(str, faltan)))
    if not detalle:
        detalle.append("orden " + ", ".join(map(str, numeros)))
    return detalle


@por_hoja
def v_nota_aristas(ctx, crit, hoja):
    m = re.search(r"\b(DEBURR\w*|BREAK\s+(ALL\s+)?SHARP\s+(EDGES|CORNERS)|BISELAR|REDONDEAR\s+TODAS\s+LAS\s+ARISTAS|ARISTAS|"
                  r"CANTOS\s+VIVOS|REMOVE\s+(ALL\s+)?BURRS|ELIMINAR\s+REBABAS)\b", texto_hoja(hoja))
    if m:
        return h(crit, "Cumple", hoja.numero, f"Nota de aristas: «{m.group(0)}».")
    return h(crit, "Hallazgo", hoja.numero, "No hay nota de aristas vivas.", zona_notas(hoja),
             recomendacion="Agregue «Biselar y redondear todas las "
             "aristas y cantos vivos».", consecuencia="Aristas vivas causan cortes en el montaje y concentran esfuerzos.")


@por_hoja
def v_verificacion_campo(ctx, crit, hoja):
    texto = texto_hoja(hoja)
    m = re.search(r"\b(VERIFY|VERIFICAR|CONFIRM|CONFIRMAR|FIELD\s+MEASURE|MEDIR\s+EN\s+(CAMPO|SITIO))\b.{0,60}\b(FIELD|CAMPO|SITE|SITIO)\b|"
                  r"\bIN\s+(THE\s+)?FIELD\b|\b(DIMENSIONES|MEDIDAS)\b.{0,40}\bVERIFICAD\w*\b.{0,60}\bANTES\b|"
                  r"\bREVISAD\w*\s+EN\s+(CAMPO|SITIO)\b", texto)
    if m:  # la nota está («VERIFICAR MEDIDAS EN CAMPO, ANTES DE …»): el plano prevé trabajar sobre lo ya instalado
        return h(crit, "Cumple", hoja.numero, f"Incluye verificación de dimensiones en campo: «{m.group(0)}».", certeza="Inferencia")
    if not re.search(r"\b(EXISTING|EXISTENTE)\b", texto):
        return h(crit, "No aplica", hoja.numero, "No se interviene un equipo existente.", certeza="Inferencia")
    return h(crit, "Hallazgo", hoja.numero, "Se interviene un equipo existente y no hay nota de verificar dimensiones en campo.",
             recomendacion="Agregue «Verificar dimensiones en campo antes de fabricar».", certeza="Inferencia",
             consecuencia="Piezas fabricadas con medidas de plano pueden no ajustar al equipo real.")


@por_hoja
def v_notas_instalacion(ctx, crit, hoja):
    # «SE INSTALARÁ», «SE COLOCA EN EL LADO …», «INSTALL WITH …»: también los verbos en español
    m = re.search(r"\b(INSTAL\w*|ASSEMBL\w*\s+PROCEDURE|PROCEDIMIENTO|MONTAJE|MONTAR\w*|OPERAC\w*|OPERATION|TORQUE|"
                  r"TIGHTEN\w*|APRIET\w*|ALIGN\w*|ALINE\w*|SE\s+COLOCA\w*|COLOCAR\w*)\b", texto_notas(hoja))
    if m:
        return h(crit, "Cumple", hoja.numero, f"Notas de instalación u operación («{m.group(0)}»).", certeza="Inferencia")
    # la Guía (a.1) pide notas «de instalación, operación, especificación técnica, entre otras»: también cuentan las que
    # explican cómo funciona el conjunto o especifican el proceso de soldadura, la alimentación o un artículo comercial
    m = re.search(NOTA_OPERACION_O_ESPECIFICACION, texto_notas(hoja))
    if m:
        return h(crit, "Cumple", hoja.numero, f"Notas de operación o de especificación técnica («{m.group(0)}»).", certeza="Inferencia",
                 recomendacion="Confirme que las notas cubren la instalación y la operación del conjunto.")
    # bloque propio fuera de las notas generales («PROCEDIMIENTO DE INSTALACIÓN EN COMPUERTA», «OPERACIÓN»)
    m = next((re.match(r"(PROCEDIMIENTO\s+DE\s+(INSTALACION|MONTAJE|OPERACION)\b.*|INSTALLATION\s+PROCEDURE\b.*|"
                       r"OPERACION|OPERATION|SECUENCIA\s+DE\s+OPERACION\b.*)$", t.norm) for t in visibles(hoja)
              if re.match(r"(PROCEDIMIENTO\s+DE\s+(INSTALACION|MONTAJE|OPERACION)|INSTALLATION\s+PROCEDURE|OPERACION$|"
                          r"OPERATION$|SECUENCIA\s+DE\s+OPERACION)", t.norm)), None)
    if m:
        return h(crit, "Cumple", hoja.numero, f"Bloque de instalación u operación: «{m.group(0)}».", certeza="Inferencia")
    # instrucciones de montaje en las notas con flecha («INSTALL WITH LOCTITE 243 AND TORQUE SECURELY», «APRETAR A 50 N·m»)
    instruccion = INSTRUCCION_MONTAJE
    con_flecha = [t for t in visibles(hoja) if re.search(instruccion, t.norm) and not en_cajetin(hoja, t.caja)
                  and not any(contiene(x["caja"], t.cx, t.cy) for x in hoja.tablas if x.get("caja"))]
    if con_flecha:
        return h(crit, "Cumple", hoja.numero, f"Instrucciones de instalación en {len(con_flecha)} nota(s) con flecha: "
                 f"{_lista((f'«{t.texto[:70]}»' for t in con_flecha), 3)}.", zonas_de([t.caja for t in con_flecha[:10]]), certeza="Inferencia",
                 recomendacion="Confirme que las notas con flecha cubren la instalación y operación del conjunto.")
    # la nota con flecha puede venir partida en renglones («… TYPE 316 INSTALL» / «AND TIGHTEN» / «SECURELY.»)
    m = re.search(instruccion, texto_hoja(hoja))
    if m:
        return h(crit, "Cumple", hoja.numero, f"Instrucción de instalación en una nota con flecha: «{m.group(0)}…».", certeza="Inferencia",
                 recomendacion="Confirme que las notas con flecha cubren la instalación y operación del conjunto.")
    return h(crit, "Hallazgo", hoja.numero, "No se encontraron notas de instalación, operación ni especificación técnica.",
             zona_notas(hoja), recomendacion="Agregue las notas de instalación y operación del conjunto.", certeza="Inferencia")


# nota que explica el funcionamiento («NORMALMENTE ABIERTA, CUANDO LA ALIMENTACIÓN ELÉCTRICA …») o especifica un proceso
# o un artículo («EL MÉTODO DE SOLDADURA DEBERÁ SER …», «ELECTRODOS DE BAJO HIDRÓGENO», «ARTÍCULO DE INVENTARIO ACP»)
NOTA_OPERACION_O_ESPECIFICACION = (r"\b(FUNCIONAMIENTO|NORMALMENTE\s+(ABIERT|CERRAD)\w*|NORMALLY\s+(OPEN|CLOSED)|ALIMENTACION\s+ELECTRICA|"
                                   r"POWER\s+SUPPLY|LUBRIC\w*|GREASE\w*|ENGRAS\w*|MANTENIMIENTO|MAINTENANCE|METODO\s+DE\s+SOLDADURA|"
                                   r"WELDING\s+(PROCESS|PROCEDURE|METHOD)|ELECTRODOS?|ELECTRODES?|ARTICULO\s+DE\s+INVENTARIO|"
                                   r"INVENTORY\s+(ITEM|NUMBER))\b")
# instrucción de montaje en imperativo, con su complemento: no basta la palabra suelta («INSTALLATION» en un título)
INSTRUCCION_MONTAJE = (r"\b(INSTALL\s+(WITH|USING|AND|IN|ON|PER)\b|TORQUE\s+(TO\s+[\d.]|SECURELY)|TIGHTEN\s+(TO|SECURELY)|"
                       r"ASSEMBLE\s+(WITH|USING|PER)\b|INSTALAR\s+(CON|EN|SEGUN)\b|APRETAR\s+(A|CON|HASTA)\b|"
                       r"APLICAR\s+(TORQUE|PAR)\b|ENSAMBLAR\s+(CON|SEGUN)\b|MONTAR\s+(CON|EN)\b)")


def _abreviaturas_guia():
    import json
    from .rutas import recurso
    try:
        datos = json.loads(recurso("abreviaturas_guia_acp.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    salida = set()
    for x in datos.get("abreviaturas", []):
        # en la tabla extraída hay filas corridas (la abreviatura quedó en «significado»): se leen las dos columnas y se
        # guardan las partes cortas («D / DIÁM. / DIA» → D, DIAM, DIA)
        for campo in ("abreviatura", "significado"):
            for parte in re.split(r"\s*/\s*|,", x.get(campo) or ""):
                parte = normalizar(parte).strip(" .()")
                if parte and len(parte) <= 8 and len(parte.split()) <= 2:
                    salida.add(parte)
                    salida.add(parte.replace(".", "").replace(" ", ""))
    return salida


# unidades y símbolos de magnitudes («27.5 NM.», «2220 LB.», «Ra 3.2»), designaciones de roscas y tubos normalizadas
# (UNC, NPT) y grados de material («GRADE BC»): no son abreviaturas del autor
UNIDADES_Y_DESIGNACIONES = {"MM", "CM", "M", "KM", "NM", "KN", "N", "KG", "KGF", "G", "LB", "LBS", "LBF", "OZ", "PSI", "PSIG",
                            "KSI", "MPA", "KPA", "GPA", "PA", "BAR", "IN", "FT", "YD", "HP", "KW", "W", "V", "A", "RPM", "GPM",
                            "LPM", "ML", "L", "RA", "RZ", "HRC", "HRB", "HB", "BHN", "DEG", "HZ", "UNC", "UNF", "UNEF", "UN",
                            "UNS", "NPT", "NPTF", "NPS", "BSP", "BSPT", "SCH", "AWG", "ASTM", "AISI", "SAE", "ANSI", "ASME",
                            "ISO", "DIN", "AWS", "SSPC"}


# abreviaturas de ASME Y14.38 (planos en inglés): no son un error aunque no estén en la Tabla 5 de la Guía (en español)
ABREVIATURAS_ASME = {"TYP", "REF", "DIA", "MIN", "MAX", "NTS", "THD", "THDS", "EQ", "CL", "THRU", "SQ", "CBORE", "CSK", "DP",
                     "NOM", "APPROX", "ASSY", "DWG", "REQD", "SPEC", "MATL", "QTY", "NO", "HEX", "HD", "STL", "SS", "GALV",
                     "PL", "ID", "OD", "TOL", "SYM", "EA", "MFG", "MFR", "ALUM", "BRZ", "CRS", "HRS", "CI", "FAB", "FIN",
                     "FL", "GA", "LG", "BC", "CHAM", "CTR", "CTRS", "DET", "DIM", "ELEV", "EXT", "FIG", "HORIZ", "VERT",
                     "INT", "LH", "RH", "MACH", "MAT", "MECH", "OPP", "PCS", "PT", "RAD", "REV", "SCH", "SECT", "SHT", "SPA",
                     "STD", "THK", "WT", "BOT", "CONT", "SST", "SPCD", "EQSP", "CONC", "ECC", "PCD"}


@por_hoja
def v_abreviaturas(ctx, crit, hoja):
    guia = _abreviaturas_guia()
    texto = texto_hoja(hoja)
    # abreviaturas que el propio plano define: en una lista («Abreviaturas: Típ.: Típico. in.: Pulgadas.») o en una nota
    # («5. TÍP.: TÍPICO. PL.: ESPESOR DE PLACA. C.: CHAFLÁN.»)
    lista = re.search(r"\b(ABREVIATURAS|ABBREVIATIONS)\b", texto)
    definidas = set(re.findall(r"\b([A-Z]{1,6})\.?\s*:\s*[A-Z]", texto[lista.end():lista.end() + 600])) if lista else set()
    definidas |= set(re.findall(r"\b([A-Z]{1,6})\.\s*[:=]\s*[A-Z]", texto_notas(hoja)))
    # los rótulos de la plantilla (Rev., Dis., Aprob., Tol. Gen.) no son abreviaturas del autor, ni los logotipos
    plantilla = [c for c in [hoja.rotulo] + [t.get("encabezado_caja") for t in hoja.tablas] if c]
    # ni el recuadro del sello («EDGAR MAURICIO VÁSQUEZ TREJOS.»: el punto cierra el nombre, no abrevia)
    logos = textos_de_logotipos(hoja) | textos_del_sello(hoja)
    usadas = Counter()
    for t in visibles(hoja):
        if id(t) in logos or any(contiene(expandir(c, 0.003), t.cx, t.cy) for c in plantilla):
            continue
        for m in re.finditer(r"\b([A-Z]{1,6})\.(?=[\s,;:)]|$)", t.norm):
            if re.search(r"\b(GRADE|GRADO|CLASS|CLASE|TYPE|TIPO)\s*$", t.norm[:m.start()]) and len(m.group(1)) <= 2:
                continue  # «GRADE BC.», «TYPE 2.»: la designación de un grado o tipo
            if len(m.group(1)) <= 3 and re.fullmatch(r"\s*[A-Z][A-Z'’-]{1,14}\s*", t.norm[m.end():]) and m.start() <= 4:
                continue  # «JY. LEE», «MH. PARK»: las iniciales de un nombre
            if len(m.group(1)) >= 3 and re.search(r"[a-záéíóúñ]", t.texto) and \
                    re.search(rf"(?<![A-Za-z]){m.group(1)}\.", t.texto):
                continue  # en un texto con minúsculas, la sigla al final de la oración («personal de la ACP.») no es abreviatura
            if not (len(m.group(1)) >= 3 and ortografia.disponible() and ortografia.es_palabra(m.group(1))):
                usadas[m.group(1)] += 1  # una palabra completa al final de una oración no es una abreviatura
        for m in re.finditer(r"\b(TYP|MIN|MAX|DIA|REF|NTS|THD|EQ|CL)\b", t.norm):
            usadas[m.group(1)] += 1
    fuera = sorted(a for a in usadas if a not in guia and a not in definidas and a not in UNIDADES_Y_DESIGNACIONES and len(a) > 1)
    if not ortografia.es_espanol([x.texto for x in visibles(hoja)]):
        # en un plano en inglés, las abreviaturas normalizadas de ASME Y14.38 («TYP», «REF», «THRU») están bien escritas
        fuera = [a for a in fuera if a not in ABREVIATURAS_ASME]
    if fuera:
        patron = r"\b(" + "|".join(re.escape(a) for a in fuera) + r")\b"
        donde = [c for t, c in ((t, t.caja) for t in visibles(hoja)) if id(t) not in logos and re.search(patron, t.norm)
                 and not any(contiene(expandir(z, 0.003), t.cx, t.cy) for z in plantilla)]
        return h(crit, "Hallazgo", hoja.numero, f"Abreviaturas que no están en la Tabla 5 de la Guía: {_lista(fuera, 15)}."
                 + ("" if lista else " La hoja no tiene lista de abreviaturas."), zonas_de(donde[:15]), certeza="Inferencia",
                 recomendacion="Use las abreviaturas de la Tabla 5 o defínalas en las notas.")
    return h(crit, "Cumple", hoja.numero, "Abreviaturas coherentes con la Tabla 5." if usadas else "Sin abreviaturas.")


def textos_del_sello(hoja):
    """id() de los textos del recuadro del sello de idoneidad (nombre, profesión, licencia, ley): un nombre, no
    abreviaturas ni palabras que revisar."""
    sello = bloque_sello(hoja)
    if not sello:
        return set()
    zona = expandir(sello["caja"], 0.004)
    return {id(t) for t in visibles(hoja) if contiene(zona, t.cx, t.cy)}


def textos_de_plantilla(hoja):
    """id() de los textos que trae la plantilla de la hoja y no escribe el autor: el cajetín (con el número del pie), la
    tabla de revisiones, el recuadro del sello, los logotipos y lo que queda fuera del marco interior (rótulos de zona).
    La Guía (§B, p. 34) dice que las plantillas ya traen configurados el tipo y el tamaño de letra: su fuente no es una
    elección del dibujante."""
    ids = set(textos_de_logotipos(hoja))
    zonas_plantilla = [z for z in [zona_cajetin(hoja)] if z]
    zonas_plantilla += [t["caja"] for t in hoja.tablas if t["tipo"] == "revisiones" and t.get("caja")]
    sello = bloque_sello(hoja)
    if sello:
        zonas_plantilla.append(expandir(sello["caja"], 0.004))
    interior = _marco_interior(hoja)
    for t in visibles(hoja):
        if any(contiene(z, t.cx, t.cy) for z in zonas_plantilla) or (interior and not contiene(interior, t.cx, t.cy)):
            ids.add(id(t))
    return ids


@por_hoja
def v_fuente_altura(ctx, crit, hoja):
    plantilla = textos_de_plantilla(hoja)  # cajetín, sello, logotipos y marco: los trae la plantilla
    textos = [t for t in visibles(hoja) if t.altura_mm and id(t) not in plantilla]
    if not textos:
        return h(crit, "No verificable", hoja.numero, "Sin texto con altura medible.", certeza="No verificable")
    salida = []
    fuente = p(crit, "fuente")
    if fuente and hoja.texto_vectorial:  # en un escaneo las fuentes son las de la capa del OCR, no las del plano
        otras = Counter(t.fuente for t in textos if t.fuente and fuente.lower() not in t.fuente.lower()
                        and "aigdt" not in t.fuente.lower() and "gdt" not in t.fuente.lower())
        if otras:
            # de ejemplo, el texto más largo de cada fuente (una nota o un título, no una letra suelta)
            ejemplos = {f: max((t.texto for t in textos if t.fuente == f), key=len) for f, _ in otras.most_common(3)}
            salida.append(h(crit, "Hallazgo", hoja.numero, f"Fuentes distintas de {fuente} en el dibujo y las notas: "
                            + ", ".join(f"{f} ({n} textos, p. ej. «{ejemplos[f][:30]}»)" if f in ejemplos else f"{f} ({n} textos)"
                                        for f, n in otras.most_common(5))
                            + f". No se cuentan los textos de la plantilla (cajetín, tabla de revisiones, sello y marco). Conflicto "
                            f"{p(crit, 'conflicto')} pendiente (los estilos de Inventor usan ISOCPEUR).",
                            union([t.caja for t in textos if t.fuente in otras][:30]),
                            certeza="Inferencia", recomendacion=f"Use {fuente} o confirme el estilo vigente con el senior."))
    minimo = float(p(crit, "minimo_mm", 1.5))
    copia = escala_copia(hoja)
    factor = copia[1] if copia else 1.0  # copia a escala: la altura real es la medida por el factor
    nota = f" Alturas corregidas por la copia a escala ({copia[0]}, factor {factor:.2f})." if copia else ""
    pequenos = [t for t in textos if t.altura_mm * factor < minimo - 0.05]
    if pequenos and not hoja.texto_vectorial:
        # con OCR la altura sale de la caja del renglón leído: varía con la letra y con el escaneo
        salida.append(h(crit, "No verificable", hoja.numero, f"{len(pequenos)} texto(s) leídos con OCR miden menos de {minimo} mm: " +
                        _lista(f"«{t.texto[:25]}» {t.altura_mm * factor:.1f} mm" for t in pequenos[:8]) + "." + nota,
                        zonas_de([t.caja for t in pequenos[:30]]), "Mida la altura en el archivo original.", certeza="No verificable"))
    elif pequenos:
        salida.append(h(crit, "Hallazgo", hoja.numero, f"{len(pequenos)} texto(s) de menos de {minimo} mm: " +
                        _lista(f"«{t.texto[:25]}» {t.altura_mm * factor:.1f} mm" for t in pequenos[:8]) + "." + nota,
                        zonas_de([t.caja for t in pequenos[:30]]), "Aumente la altura del texto según la Tabla 3."))
    return salida or h(crit, "Cumple", hoja.numero, f"Textos de al menos {minimo} mm" + (f" en {fuente}" if fuente else "") + "." + nota)


# ------------------------------------------------------------------ J. Pintura
@por_hoja
def v_pintura(ctx, crit, hoja):
    texto = texto_hoja(hoja)
    hay = re.search(PINTURA, texto)
    if p(crit, "aspecto") == "presencia":
        if hay:
            return h(crit, "Cumple", hoja.numero, f"Incluye notas de recubrimiento o pintura («{hay.group(0)}»).", certeza="Inferencia")
        return h(crit, "Hallazgo", hoja.numero, "El ensamble no incluye el procedimiento de preparación de superficie y pintura.",
                 zona_notas(hoja), recomendacion="Incluya el procedimiento según las notas técnicas de INOA-AI (o refiera el plano del juego que lo tiene).",
                 certeza="Inferencia")
    if not hay:
        return h(crit, "No aplica", hoja.numero, "Sin notas de pintura.", certeza="Inferencia")
    # el color se pide a la pintura; un recubrimiento metálico solo («ZINC GALVANIZATION OF 25 MIL») o un acabado sin pintura
    # («COATED WITH CORROSION INHIBITING FINISHES») no lleva color
    pintura = re.search(CAPA_DE_PINTURA, texto)
    requisitos = [("preparación de superficie", r"\b(SSPC|BLAST\w*|CHORRO|LIMPIEZA|SA\s?2|CLEAN\w*)\b")]
    if pintura:
        requisitos.append(("colores", r"\b(COLOR(ES)?|COLOU?RS?)\b"))
    faltan = [n for n, patron in requisitos if not re.search(patron, texto)]
    if not espesor_de_recubrimiento(texto):
        faltan = sorted(faltan + ["espesores"], key=["preparación de superficie", "espesores", "colores"].index)
    metalico = re.search(RECUBRIMIENTO_METALICO, texto)
    que = "El procedimiento de pintura" if pintura else \
        f"El recubrimiento metálico («{metalico.group(0)}»)" if metalico else f"El recubrimiento («{hay.group(0)}»)"
    if faltan:
        return h(crit, "Hallazgo", hoja.numero, f"{que} no indica: " + ", ".join(faltan) + ".",
                 zonas_de(cajas_con(hoja, PINTURA)), recomendacion="Complete el procedimiento con datos de INOA-AI (no invente productos ni espesores).", certeza="Inferencia")
    return h(crit, "Cumple", hoja.numero, f"{que} indica " + ("preparación, espesores y colores." if pintura else
             "preparación y espesores; sin pintura, no hay color que indicar."), certeza="Inferencia")


@por_hoja
def v_hidraulica(ctx, crit, hoja):
    m = re.search(p(crit, "buscar") or r"$^", texto_hoja(hoja))
    if m:
        return h(crit, "Cumple", hoja.numero, f"Se encontró «{m.group(0)}».", certeza="Inferencia")
    return h(crit, "Hallazgo", hoja.numero, "No se encontró la información requerida para planos hidráulicos.", certeza="Inferencia")


# ------------------------------------------------------------------ L. Revisiones
def revision_en_nombre(nombre):
    base = re.sub(r"\.[A-Za-z0-9]+$", "", nombre)
    m = re.search(r"\s-\s*(\d{1,3}|[A-Z])\s*$", base)
    if m:
        return m.group(1)
    from .extraccion import revision_en_nombre as v1
    return v1(nombre)


@por_hoja
def v_revisiones(ctx, crit, hoja):
    tabla = next((t for t in hoja.tablas if t["tipo"] == "revisiones"), None)
    en_nombre = revision_en_nombre(ctx.doc.nombre)
    filas = (tabla or {}).get("filas", [])
    caja_tabla = (tabla or {}).get("caja_bloque") or (tabla or {}).get("caja")
    if tabla is None:
        # sin tabla no se sabe si hubo revisiones: B-07 señala que falta; la casilla REV. dice la vigente, no su historia
        espacio = hoja.espacio_revisiones or {}
        vigente = espacio.get("vigente") if espacio.get("casilla") else ""
        return h(crit, "No verificable", hoja.numero, "No se encontró la tabla de revisiones" +
                 (f"; la casilla REV. del cajetín indica la revisión {vigente}" if vigente else "") +
                 ": no se puede comprobar el registro de cambios (ver B-07).", espacio.get("caja_casilla") or hoja.rotulo,
                 "Confirme en el plano si tiene tabla de revisiones.", certeza="No verificable")
    if filas:
        ultima = max((f.get("revision", "") for f in filas), key=lambda r: (r.isdigit(), int(r) if r.isdigit() else 0, r))
        incompletas = [f.get("revision", "?") for f in filas if not f.get("fecha") or not f.get("descripcion")]
        salida = []
        if incompletas:
            salida.append(h(crit, "Hallazgo", hoja.numero, f"Revisiones sin fecha o descripción: {', '.join(incompletas)}.", caja_tabla,
                            "Complete fecha, descripción y responsables de cada revisión."))
        if en_nombre and en_nombre.lstrip("0") != ultima.lstrip("0"):
            salida.append(h(crit, "Hallazgo", hoja.numero, f"El nombre del archivo indica revisión {en_nombre} y la tabla tiene como última "
                            f"la {ultima}.", caja_tabla, "Actualice la tabla o el nombre del archivo."))
        return salida or h(crit, "Cumple", hoja.numero, f"{len(filas)} revisión(es); última: {ultima}.", caja_tabla)
    if en_nombre:
        return h(crit, "Hallazgo", hoja.numero, f"El nombre del archivo indica revisión «{en_nombre}», pero la tabla de revisiones está vacía.",
                 caja_tabla or hoja.rotulo, "Registre en la tabla los cambios de cada revisión o corrija el nombre del archivo.",
                 certeza="Inferencia", consecuencia="No se puede saber qué cambió entre versiones del plano.",
                 aprendizaje="La tabla de revisiones es el registro de qué cambió, cuándo y quién lo aprobó.")
    return h(crit, "Cumple", hoja.numero, "Tabla de revisiones ubicada y sin revisiones registradas (emisión inicial, por inferencia).",
             caja_tabla, certeza="Inferencia")


@por_hoja
def v_revision_declarada(ctx, crit, hoja):
    declarada = (ctx.declarados.get("revision") or "").strip().upper()
    if not declarada:
        return h(crit, "No verificable", hoja.numero, "No se declaró la revisión al registrar el plano.", certeza="No verificable",
                 recomendacion="Indique la revisión en «Nuevo análisis» para compararla.")
    tabla = next((t for t in hoja.tablas if t["tipo"] == "revisiones"), None)
    revs = [f.get("revision", "").upper() for f in (tabla or {}).get("filas", [])]
    en_nombre = (revision_en_nombre(ctx.doc.nombre) or "").upper()
    fuentes = {"tabla de revisiones": revs[-1] if revs else "", "nombre del archivo": en_nombre}
    distintas = {k: v for k, v in fuentes.items() if v and v.lstrip("0") != declarada.lstrip("0")}
    if distintas:
        return h(crit, "Hallazgo", hoja.numero, f"Revisión declarada {declarada}; " + "; ".join(f"{k}: {v}" for k, v in distintas.items()) + ".",
                 (tabla or {}).get("caja"), "Verifique qué revisión se está revisando.")
    return h(crit, "Cumple", hoja.numero, f"Revisión declarada {declarada} coherente.")


def v_comparar_revision(ctx, crit):
    from . import comparar
    if not ctx.anterior:
        return [h(crit, "No verificable", 0, "No hay una revisión anterior de este plano en la aplicación para comparar.",
                  certeza="No verificable", recomendacion="Analice antes la revisión anterior del mismo número de plano.")]
    return comparar.hallazgos(ctx, crit, h)


# ------------------------------------------------------------------ N. Calidad del texto
def nombres_de_personas(hoja):
    """Palabras de los nombres de personas: campos de persona del cajetín (con todos sus rótulos), responsables de cada
    revisión y columnas de personas de la tabla de revisiones. Un nombre propio no se revisa con el diccionario."""
    nombres = []
    for k in verificacion.PERSONAS:
        nombres += verificacion.personas(hoja.datos_rotulo, k)
    for r in hoja.revisiones:
        nombres += list(r.get("responsables") or [])
    for t in hoja.tablas:
        if t["tipo"] == "revisiones":
            for f in t["filas"]:
                nombres += [str(f.get(k) or "") for k in verificacion.PERSONAS] + list(f.get("_responsables") or [])
    return {w for n in nombres for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]+", n)}


def textos_de_logotipos(hoja):
    """id() de los textos de los logotipos del cajetín: nombre, dirección o teléfono de una empresa («ENGINEERS INC.»,
    «Suite 400», «425-635-1000») y los pegados a ellos dentro de su celda (cajetin._logotipos). No son texto del plano:
    no se revisa su ortografía ni su altura. Solo se buscan en las celdas cerradas y en el rótulo, no en las notas."""
    zona = expandir(hoja.rotulo, 0.01) if hoja.rotulo else None
    celdas = list(getattr(hoja, "celdas", None) or [])
    textos = [t for t in visibles(hoja) if (zona and contiene(zona, t.cx, t.cy)) or any(contiene(c, t.cx, t.cy) for c in celdas)]
    if not textos:
        return set()
    buscar = getattr(cajetin, "_logotipos", None)
    if buscar:
        try:
            return buscar(textos, hoja, celdas)
        except Exception:  # noqa: BLE001 (sin la expansión quedan los textos de empresa)
            pass
    return {id(t) for t in textos if re.search(cajetin.EMPRESA, t.norm)}


@por_hoja
def v_ortografia(ctx, crit, hoja):
    if not ortografia.disponible():
        return h(crit, "No verificable", hoja.numero, "Diccionarios no disponibles.", certeza="No verificable")
    nombres = nombres_de_personas(hoja)
    logos = textos_de_logotipos(hoja)  # nombre, dirección y teléfono de una empresa en su logotipo
    sellos = zonas_de_sello(ctx, hoja)  # nombre y licencia del profesional en su sello
    revisables = [t for t in visibles(hoja) if id(t) not in logos and not any(contiene(z, t.cx, t.cy) for z in sellos)]
    errores = []
    for t in revisables:
        for palabra, sugerida in ortografia.errores(t.texto, nombres):
            errores.append((palabra, sugerida, t))
    unicos = {}
    for palabra, sugerida, t in errores:
        unicos.setdefault((palabra, sugerida), []).append(t)
    if not hoja.texto_vectorial:
        # en un escaneo casi todas son letras mal leídas por el OCR («reatizadas», «Eauipo»): se listan para revisar
        if not unicos:
            return h(crit, "Cumple", hoja.numero, "Sin errores ortográficos detectados (texto leído con OCR).", certeza="Inferencia")
        return h(crit, "No verificable", hoja.numero, "Texto leído con OCR: posibles errores, que pueden ser de lectura: "
                 + _lista((f"«{p}» → ¿«{s}»?" for (p, s) in unicos), 10) + ".",
                 zonas_de([t.caja for ts in unicos.values() for t in ts][:30]), "Revise esas palabras en el plano.",
                 certeza="No verificable", prioridad="Baja")
    salida = [h(crit, "Hallazgo", hoja.numero, f"«{palabra}» → ¿«{sugerida}»?" + (f" ({len(ts)} veces)" if len(ts) > 1 else "") +
                f" En: «{ts[0].texto[:80]}».", zonas_de([t.caja for t in ts]), f"Corrija «{palabra}».", certeza="Inferencia",
                prioridad="Baja") for (palabra, sugerida), ts in list(unicos.items())[:15]]
    salida += _ortografia_espanol(hoja, revisables, nombres, crit)
    return salida or h(crit, "Cumple", hoja.numero, "Sin errores ortográficos detectados.", certeza="Inferencia")


# ------------------------------------------------------------------ cotas que concuerdan (ingeniería mecánica, 2.7.4)
@por_hoja
def v_ajustes_iso286(ctx, crit, hoja):
    """F-07: las desviaciones escritas de un ajuste son las de su clase ISO 286 para el tamaño nominal («⌀8.68 H11
    (+.01/-.00)»: IT11 para 220.5 mm = 290 µm = .0114 in, que a dos decimales es .01). Se comparan a los decimales con
    que están escritas. Se comprueban las clases H, h, JS y js (ingenieria.desviaciones_iso286)."""
    con_ajuste = [c for c in hoja.cotas if c.get("ajuste") and not c.get("fuera")]
    if not con_ajuste:
        return h(crit, "No aplica", hoja.numero, "Sin cotas con clase de ajuste (H7, h6, …).")
    unidad_hoja = ctx.unidades.get(hoja.numero) or ""
    bien, mal, sin_comprobar = [], [], []
    for c in con_ajuste:
        unidad, nominal, clase = c.get("unidad") or unidad_hoja, ingenieria.numero(c.get("valor")), c["ajuste"]
        mm = nominal * ingenieria.MM_POR_PULGADA if (nominal and unidad == "in") else nominal
        esperado = ingenieria.desviaciones_iso286(mm, clase) if (mm and unidad in ("in", "mm") and "/" not in clase) else None
        if not esperado:
            sin_comprobar.append(c)
            continue
        sup, inf, it = esperado
        factor = 1 / ingenieria.MM_POR_PULGADA if unidad == "in" else 1.0
        sup, inf = sup * factor, inf * factor
        ts, ti = c.get("tol_sup") or "", c.get("tol_inf") or ""
        if ts.startswith("±"):
            ws = ingenieria.desviacion_escrita(ts[1:])
            wi = -ws if ws is not None else None
        else:
            ws, wi = ingenieria.desviacion_escrita(ts), ingenieria.desviacion_escrita(ti)
        nominal_txt = f"{c.get('valor')} in ({mm:.1f} mm)" if unidad == "in" else f"{c.get('valor')} mm"
        esperado_txt = f"{sup:+.4f}/{inf:+.4f} in" if unidad == "in" else f"{sup:+.3f}/{inf:+.3f} mm"
        if ws is None and wi is None:
            bien.append(f"{c['texto']}: la clase {clase} define las desviaciones ({esperado_txt})")
            continue
        margen = 0.5 * 10 ** -max(ingenieria.decimales(ts), ingenieria.decimales(ti), 0) + 1e-9
        ok = (ws is None or abs(ws - sup) <= margen) and (wi is None or abs(wi - inf) <= margen)
        texto = f"«{c['texto']}»: {clase} para {nominal_txt} es {esperado_txt} (IT{it_grado(clase)} = {it} µm)"
        (bien if ok else mal).append((texto, c) if not ok else texto)
    if mal:
        return h(crit, "Hallazgo", hoja.numero, "Desviaciones que no corresponden a la clase de ajuste ISO 286: "
                 + _lista(t for t, _ in mal) + ".", zonas_de([c["caja"] for _, c in mal]),
                 "Corrija las desviaciones o la clase de ajuste (ISO 286-1, Tabla 1).", certeza="Observable",
                 consecuencia="El taller fabrica con un juego distinto del que pide la clase de ajuste: la pieza puede quedar "
                              "suelta o no entrar.")
    if bien:
        return h(crit, "Cumple", hoja.numero, f"{len(bien)} ajuste(s) con las desviaciones de su clase ISO 286: " + _lista(bien) + "."
                 + (f" Sin comprobar: {_lista(c['texto'] for c in sin_comprobar)} (solo clases H, h y JS)." if sin_comprobar else ""))
    return h(crit, "No verificable", hoja.numero, "Clases de ajuste que la aplicación no comprueba (solo H, h y JS): "
             + _lista(c["texto"] for c in sin_comprobar) + ".", zonas_de([c["caja"] for c in sin_comprobar]),
             "Compruebe las desviaciones con ISO 286-2.", certeza="No verificable")


# escala con el formato del plano modelo: dos números separados por dos puntos («1:10», «1 : 18», «2:1»)
FORMATO_ESCALA = re.compile(r"^\d+(?:[.,]\d+)?\s*:\s*\d+(?:[.,]\d+)?$")
# lo que no es una razón de escala y no se juzga por su formato: «SIN ESCALA», «INDICADA», «N/A»…
NO_ES_RAZON = re.compile(r"\b(SIN\s+ESCALA|NTS|N\.?T\.?S|NOT\s+TO\s+SCALE|NO\s+SCALE|NONE|NINGUNA|INDICADA|SE\s+INDICA|COMO\s+SE\s+"
                         r"MUESTRA|VARIAS|AS\s+SHOWN|AS\s+NOTED|N\s*/\s*A|S\s*/\s*E)\b")


@por_hoja
def v_formato_escala(ctx, crit, hoja):
    """D-07 (indicación del usuario, 2026-12-09): toda escala escrita en la hoja (cada vista y el cajetín) va con el formato
    «1:N», con dos puntos, como en el plano modelo («Escala 1 : 18»). La que está escrita de otra forma («1/8», «1/4"=1'»,
    «FULL SIZE») es un hallazgo, con su equivalente («1:8»)."""
    distintas, revisadas = [], 0
    for v in vistas_visibles(hoja):
        texto = (v.get("escala_texto") or "").strip()
        if not texto or v.get("sin_escala") or texto == zonas.ESCALA_ILEGIBLE or NO_ES_RAZON.search(normalizar(texto)):
            continue
        revisadas += 1
        if not FORMATO_ESCALA.match(texto):
            valor = v.get("escala_declarada") or escala_de_vista(v)
            distintas.append((f"«{(v.get('etiqueta') or [v.get('nombre', '')])[0]}» dice «{texto}»"
                              + (f" (es {escala_texto(valor)})" if valor else ""), v.get("caja_etiqueta")))
    campo = (hoja.datos_rotulo or {}).get("escala") or {}
    valor_cajetin = (campo.get("valor") or "").strip()
    if valor_cajetin and not motivo_dato_dudoso(hoja, "escala") and not NO_ES_RAZON.search(normalizar(valor_cajetin)) \
            and re.search(r"\d", valor_cajetin):
        revisadas += 1
        if not FORMATO_ESCALA.match(valor_cajetin):
            valor = verificacion.escala_numerica(valor_cajetin)
            distintas.append((f"el cajetín dice «{valor_cajetin}»" + (f" (es {escala_texto(valor)})" if valor else ""),
                              campo.get("caja")))
    if distintas:
        return h(crit, "Hallazgo", hoja.numero, "Escalas escritas con otro formato que «1:N» (con dos puntos): "
                 + _lista((t for t, _ in distintas), 10) + ".", zonas_de([c for _, c in distintas]),
                 "Escriba todas las escalas con dos puntos («1:8», no «1/8»), como el plano modelo.", certeza="Observable",
                 prioridad="Baja", consecuencia="Una escala escrita de otra forma («1/8») se puede leer como una cota o una "
                                                "fracción, y el plano no se ve uniforme.")
    if not revisadas:
        return h(crit, "No aplica", hoja.numero, "La hoja no tiene escalas escritas (solo «Sin escala» o sin vistas).")
    return h(crit, "Cumple", hoja.numero, f"Las {revisadas} escalas escritas tienen el formato «1:N».")


def it_grado(clase):
    m = re.search(r"\d+$", clase or "")
    return m.group(0) if m else ""


def v_espesores_lista(ctx, crit):
    """E-17: el espesor de cada plancha de la lista de partes («Plancha de 3" A36») aparece en las cotas de la hoja donde
    está la vista de esa pieza (la que la nombra en su título): una cota igual o, en un anillo, la pared (⌀ exterior −
    ⌀ interior)/2. Se compara en las unidades de la hoja, a ±.005 in o ±0.15 mm (la precisión de las cotas)."""
    from itertools import combinations
    filas, vistos = [], set()
    for hoja in ctx.hojas():
        for t in hoja.tablas:
            if t["tipo"] != "lista_partes":
                continue
            for f in t.get("filas", []):
                clave = (f.get("item"), normalizar(f.get("parte") or f.get("descripcion") or ""))
                if clave not in vistos:
                    vistos.add(clave)
                    filas.append(f)
    if not filas:
        return [h(crit, "No aplica", 0, "Sin lista de partes.")]
    bien, mal, sin_vista = [], [], []
    for f in filas:
        e = ingenieria.espesor(" ".join(str(f.get(k) or "") for k in ("descripcion", "parte", "material")))
        if not e:
            continue
        valor, unidad = e
        nombre = (f.get("parte") or "").strip()
        clave = normalizar(nombre)
        vistas = [(hj, v) for hj in ctx.hojas() for v in hj.vistas if len(clave) >= 4 and not v.get("fuera")
                  and clave in normalizar(" ".join(v.get("etiqueta") or [v.get("nombre", "")]))]
        if not vistas:
            sin_vista.append(nombre or f.get("item", ""))
            continue
        encontrado = None
        for hj in {id(hj): hj for hj, _ in vistas}.values():  # cada hoja una vez (Hoja no es hashable)
            u = ctx.unidades.get(hj.numero) or unidad
            esp = valor * ingenieria.MM_POR_PULGADA if (unidad == "in" and u == "mm") else \
                valor / ingenieria.MM_POR_PULGADA if (unidad == "mm" and u == "in") else valor
            # a la precisión de las cotas: «3.00» es 3", «.25» es 1/4"; un «.24» vecino (otro bisel) no lo es
            tol = 0.0051 if u == "in" else 0.15 if u == "mm" else 0.01 * esp
            cotas_h = [(ingenieria.numero(c.get("valor")), c) for c in hj.cotas if not c.get("fuera")]
            igual = next((c for v, c in cotas_h if v and c.get("tipo") in ("cota", "cota_lineal") and abs(v - esp) <= tol), None)
            if igual:
                encontrado = f"{nombre}: «{f.get('descripcion') or ''}» = cota {igual['texto']} (hoja {hj.numero})"
                break
            # primero los diámetros sin ajuste (el anillo «⌀8.00 / ⌀7.51», no el agujero «⌀7.51 H11» de otra pieza)
            diametros = sorted(((v, c) for v, c in cotas_h if v and c.get("tipo") == "cota_diametro"),
                               key=lambda x: bool(x[1].get("ajuste")))
            par = next(((a, b) for (a, b) in combinations(diametros, 2) if abs(abs(a[0] - b[0]) / 2 - esp) <= tol), None)
            if par:
                (a, ca), (b, cb) = sorted(par, key=lambda x: -x[0])
                encontrado = (f"{nombre}: «{f.get('descripcion') or ''}» = ({ca['texto']} − {cb['texto']})/2 = {(a - b) / 2:.3f} "
                              f"(hoja {hj.numero})")
                break
        if encontrado:
            bien.append(encontrado)
        else:
            hj, v = vistas[0]
            mal.append((f"ítem {f.get('item', '')} «{nombre}»: la lista dice «{f.get('descripcion') or ''}», pero ninguna cota de la "
                        f"hoja {hj.numero} (vista «{(v.get('etiqueta') or [v.get('nombre', '')])[0]}») mide {valor:g}"
                        + (" in" if unidad == "in" else " mm" if unidad == "mm" else "") + " ni lo da la pared de un anillo",
                        hj, v))
    salida = [h(crit, "Hallazgo", hj.numero, "Espesor de la lista de partes que no aparece en las cotas: " + texto + ".",
                v.get("caja_etiqueta"), "Corrija el espesor en la lista de partes o acote el espesor de la pieza.",
                certeza="Inferencia", consecuencia="Se compra la plancha de un espesor y el plano de la pieza pide otro.")
              for texto, hj, v in mal]
    if not salida:
        if not bien:
            return [h(crit, "No aplica", 0, "La lista de partes no indica espesores de plancha con una vista de la pieza."
                      + (f" Sin vista con su nombre: {_lista(sin_vista)}." if sin_vista else ""))]
        salida.append(h(crit, "Cumple", 0, f"Espesores de la lista de partes que concuerdan con las cotas: {_lista(bien)}."
                        + (f" Sin vista con su nombre en el título: {_lista(sin_vista)}." if sin_vista else "")))
    return salida


def _ortografia_espanol(hoja, textos, nombres, crit):
    """Errores de escritura que el diccionario no ve (2.7.4): en una hoja en español, las palabras sin tilde o sin eñe
    («Tip.» por «Típ.», «LAMINAS», «SECCION», «DISENO»); en cualquier hoja, la nota sin espacio tras su número
    («1.Verificar»), la palabra repetida («de de») y la pieza escrita con mayúsculas distintas en la lista de partes y en
    el título de su vista («Bearing plate» y «Bearing Plate»)."""
    salida = []
    renglones_hoja = renglones(hoja, textos)
    if ortografia.es_espanol([t.texto for t in textos]):
        sin_tilde = {}
        for r in renglones_hoja:
            for palabra, correcta in ortografia.tildes(r.texto, nombres):
                sin_tilde.setdefault((palabra, correcta), []).append(r)
        if sin_tilde:
            salida.append(h(crit, "Hallazgo", hoja.numero, "Palabras sin tilde o sin eñe: " + _lista(
                (f"«{p}» → «{c}»" + (f" ({len(rs)} veces)" if len(rs) > 1 else "") for (p, c), rs in sin_tilde.items()), 12)
                + f". En: «{next(iter(sin_tilde.values()))[0].texto[:70]}».", zonas_de([r.caja for rs in sin_tilde.values()
                                                                                       for r in rs][:30]),
                "Escriba las tildes y las eñes, también en mayúsculas (Ortografía de la RAE).", certeza="Observable",
                prioridad="Baja"))
    pegadas = [r for r in renglones_hoja if re.match(r"^\s*\d{1,2}\.(?=[A-Za-zÁÉÍÓÚÑáéíóúñ]{3})", r.texto)
               and any(contiene(expandir(n["caja"], 0.005), r.cx, r.cy) for n in hoja.notas if n.get("caja"))]
    if pegadas:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Nota sin espacio entre su número y el texto: "
                        + _lista(f"«{r.texto.strip()[:40]}»" for r in pegadas) + ".", zonas_de([r.caja for r in pegadas]),
                        "Deje un espacio después del número de la nota («1. Verificar…»).", prioridad="Baja"))
    repetidas = []
    en_notas = [r for r in renglones_hoja if any(contiene(expandir(n["caja"], 0.005), r.cx, r.cy) for n in hoja.notas if n.get("caja"))]
    for r in en_notas:  # en las notas (en una fila de tabla, dos columnas vecinas pueden decir lo mismo)
        for m in re.finditer(r"\b([A-Za-zÁÉÍÓÚÑáéíóúñ]{2,})\s+\1\b", r.texto, re.I):
            repetidas.append((m.group(0), r))
    if repetidas:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Palabra repetida: " + _lista(f"«{x}» en «{r.texto[:60]}»" for x, r in repetidas)
                        + ".", zonas_de([r.caja for _, r in repetidas]), "Quite la palabra repetida.", prioridad="Baja"))
    distintas = _nombres_con_otra_mayuscula(hoja)
    if distintas:
        salida.append(h(crit, "Hallazgo", hoja.numero, "Pieza escrita con mayúsculas distintas: " + _lista(
            f"«{a}» en la lista de partes y «{b}» en el título de su vista" for a, b, _ in distintas) + ".",
            zonas_de([c for *_, c in distintas]), "Escriba el nombre de la pieza igual en la lista y en la vista.",
            certeza="Observable", prioridad="Baja"))
    return salida


def _nombres_con_otra_mayuscula(hoja):
    """[(nombre en la lista, nombre en la vista, caja)] de las piezas cuyo nombre en la lista de partes y en el título de
    su vista («Bearing Plate: Vista Frontal») son la misma palabra con otras mayúsculas («Bearing plate»)."""
    salida, vistos = [], set()
    partes = {f.get("parte", "").strip() for t in hoja.tablas if t["tipo"] == "lista_partes" for f in t.get("filas", [])}
    for v in hoja.vistas:
        titulo = (v.get("etiqueta") or [v.get("nombre", "")])[0]
        pieza = titulo.split(":")[0].strip() if ":" in titulo else ""
        for parte in partes:
            if (pieza and parte and pieza != parte and pieza.lower() == parte.lower() and (parte, pieza) not in vistos
                    and not (pieza.isupper() or parte.isupper())):
                vistos.add((parte, pieza))
                salida.append((parte, pieza, v.get("caja_etiqueta")))
    return salida


def _palabra_en_prosa(texto, m):
    """La palabra de borrador se usa con su sentido común dentro de una frase: tras un artículo («AS A PRELIMINARY
    REQUIREMENT», «LA PENDIENTE»), antes de una cifra («PENDIENTE 2 %», una pendiente) o como término técnico («DRAFT
    ANGLE», el ángulo de desmoldeo). Una marca de borrador va sola o encabeza el texto («PRELIMINAR», «REVISAR PLANO»)."""
    if not re.search(r"[A-Z]", m.group(0)):
        return False  # «???», «XXX»: siempre son marcas
    antes, despues = texto[:m.start()], texto[m.end():]
    if re.search(r"\b(A|AN|THE|THIS|THAT|UN|UNA|EL|LA|LOS|LAS|ESTA|ESTE|SU|SUS|ITS)\s*$", antes):
        return True
    if re.match(r"\s*(DE\s+|OF\s+)?[\d.(]", despues) or re.match(r"\s*(ANGLES?|ANGULOS?)\b", despues):
        return True
    return False


@por_hoja
def v_texto_borrador(ctx, crit, hoja):
    patrones = p(crit, "patrones") or []
    salida = []
    for t in visibles(hoja):
        m = next((x for pt in patrones for x in re.finditer(pt, t.norm) if not _palabra_en_prosa(t.norm, x)), None)
        if m:
            salida.append(h(crit, "Hallazgo", hoja.numero, f"Texto «{t.texto[:80]}» («{m.group(0)}»).", expandir(t.caja, 0.004),
                            "Elimine marcas de borrador y notas internas antes de emitir el plano.",
                            consecuencia="Un plano con marcas preliminares o notas internas no está listo para fabricación."))
    return salida[:10] or h(crit, "Cumple", hoja.numero, "Sin marcas de borrador ni notas internas.")


@por_hoja
def v_fuera_hoja(ctx, crit, hoja):
    if ctx.doc.tipo != "idw" and not hoja.texto_vectorial:
        return h(crit, "No aplica", hoja.numero, "Solo se puede comprobar en archivos .idw y PDF vectoriales.", certeza="Observable")
    # las marcas de ploteo («LINEA DE CORTE», «TRIM») van fuera del papel a propósito: no son contenido del plano
    marcas = [t for t in hoja.textos if t.fuera and re.match(MARCA_PLOTEO, t.norm or normalizar(t.texto))]
    textos = [t for t in hoja.textos if t.fuera and all(t is not m for m in marcas)]
    vistas = [v for v in hoja.vistas if v.get("fuera")]
    nota = f" No cuentan {len(marcas)} marca(s) de ploteo o de corte del papel." if marcas else ""
    if not textos and not vistas:
        return h(crit, "Cumple", hoja.numero, "Sin contenido fuera de la hoja." + nota)
    muestras = [t.texto for t in textos if len(t.texto) > 3][:6]
    return h(crit, "Hallazgo", hoja.numero, f"{len(textos)} texto(s) y {len(vistas)} vista(s) fuera del área de la hoja (no se imprimen). "
             f"Ejemplos: {_lista(muestras)}." + nota, recomendacion="Elimine o mueva a la hoja el contenido sobrante.",
             consecuencia="Contenido oculto puede contener datos obsoletos de otro plano.")


def _persona(v):
    if v == cajetin.FIRMA:
        return ""  # una firma manuscrita no identifica a la persona
    return re.sub(r"[^A-Z]", "", normalizar(v or ""))


@por_hoja
def v_misma_persona(ctx, crit, hoja):
    datos = hoja.datos_rotulo
    # con varios rótulos «CHECKED» (DESIGNED/CHECKED y DRAWN/CHECKED) cuentan todos los que verificaron
    verificadores = verificacion.personas(datos, "verificado") or verificacion.personas(datos, "revisado")
    # sin «Verificado», la comparación se hace con quien revisó: la evidencia nombra el rótulo que se usó
    rol = "verificó" if verificacion.personas(datos, "verificado") else "revisó"
    if not [x for x in verificadores if _persona(x)]:
        return h(crit, "No verificable", hoja.numero, "El cajetín no indica quién verificó (o no se leyó).", certeza="No verificable")
    dibujantes = verificacion.personas(datos, "dibujado")
    if not [x for x in dibujantes if _persona(x)]:  # sin el nombre de quien dibujó no hay con qué comparar
        return h(crit, "No verificable", hoja.numero, f"El cajetín no indica quién dibujó (o no se leyó); {rol} "
                 f"{', '.join(verificadores)}.", certeza="No verificable")
    comun = verificacion.misma_persona(datos)
    if comun:
        caja = zonas_de([datos.get(k, {}).get("caja") for k in ("dibujado", "verificado", "revisado")])
        return h(crit, "Hallazgo", hoja.numero, f"Dibujado y verificado por la misma persona ({comun}).", caja,
                 "La verificación la debe hacer una persona distinta de quien dibujó.",
                 consecuencia="Sin revisión independiente, los errores del dibujante pasan sin control.")
    return h(crit, "Cumple", hoja.numero, f"Dibujó {', '.join(dibujantes) or '?'}; {rol} {', '.join(verificadores)}.")


@por_hoja
def v_notas_contradictorias(ctx, crit, hoja):
    salida = []
    # dos bloques sin título (notas sueltas «NOTE 1:» bajo las vistas) no son un bloque duplicado
    titulos = Counter(normalizar(n["titulo"]) for n in hoja.notas if (n.get("titulo") or "").strip())
    repetidos = [t for t, n in titulos.items() if n > 1]
    for t in repetidos:
        bloques = [n for n in hoja.notas if normalizar(n["titulo"]) == t]
        fuera = sum(1 for n in bloques if n.get("caja") and n["caja"][0] >= 1.0)
        salida.append(h(crit, "Hallazgo", hoja.numero, f"{len(bloques)} bloques «{bloques[0]['titulo']}»" +
                        (f" ({fuera} fuera de la hoja)" if fuera else "") + ".", zonas_de([n["caja"] for n in bloques]),
                        "Deje un solo bloque de notas generales y elimine el sobrante."))
    # 2.7.4: las notas no se juzgan por el material que piden (indicación del usuario); se revisan su escritura (N-01),
    # que no falten (E-01, I-01 a I-04, G-02) y que no se repitan
    if hoja.texto_vectorial or ctx.doc.tipo == "idw":  # con OCR, una palabra mal leída parecería otro nombre
        distintos = nombres_distintos(hoja)
        if distintos:
            salida.append(h(crit, "Hallazgo", hoja.numero, "Piezas con un nombre en la lista de partes y otro en el título de su "
                            "vista: " + _lista(f"{i}: «{lista}» en la lista y «{titulo}» en la vista" for i, lista, titulo, _ in distintos)
                            + ".", union([c for *_, c in distintos]), "Use el mismo nombre en la lista de partes y en el título de "
                            "la vista.", certeza="Inferencia", prioridad="Baja",
                            consecuencia="Quien compra o fabrica no sabe si la vista y el renglón de la lista son la misma pieza."))
    return salida or h(crit, "Cumple", hoja.numero, "Sin bloques de notas duplicados ni piezas con dos nombres.")


# palabras que no nombran la pieza: artículos y el tipo de vista que puede seguir al nombre en el título
NO_ES_NOMBRE_DE_PIEZA = {"DE", "DEL", "LA", "LAS", "EL", "LOS", "Y", "E", "CON", "PARA", "A", "EN", "AL", "OF", "THE", "AND",
                         "FOR", "WITH", "VISTA", "VISTAS", "VIEW", "FRONTAL", "LATERAL", "SUPERIOR", "INFERIOR", "POSTERIOR",
                         "ISOMETRICA", "ISOMETRICO", "3D", "SECCION", "DETALLE", "FRONT", "SIDE", "TOP", "BOTTOM", "REAR",
                         "ESCALA", "SCALE", "TIPICA", "TIPICO", "TYPICAL"}


def _palabras_de_nombre(texto):
    return {w for w in re.findall(r"[A-Z0-9][A-Z0-9-]*", normalizar(texto or "")) if len(w) >= 2 and w not in NO_ES_NOMBRE_DE_PIEZA}


def nombres_distintos(hoja):
    """[(ítem, nombre en la lista, título de la vista, caja)] de las piezas que se llaman distinto en la lista de partes y en
    el título de su vista («11A»: «CONTRAPESO CILÍNDRICO» en la lista y «11A. CONTRAPESO REDONDO» en la vista). Cuenta
    cuando los nombres comparten una palabra y ninguno contiene al otro: un título abreviado («7B. BRIDA DE APRIETE» de
    «BRIDA DE APRIETE CON EXTENSIÓN …») no es una contradicción, y dos nombres sin nada en común suelen ser una mala
    asociación de la lectura."""
    lista = {_norm_item(f.get("item")): f.get("parte") or "" for t in listas_partes(hoja) for f in t["filas"] if f.get("item")}
    salida, vistos = [], set()
    for v in vistas_de_piezas(hoja):
        etiqueta = (v.get("etiqueta") or [v.get("nombre", "")])[0]
        m = re.match(r"^(\d{1,3}[A-Z]{0,2})\.\s+(.+)$", normalizar(etiqueta).strip())
        if not m or re.match(r"^(Y|E|AND|&|,)\s", m.group(2)):
            continue  # el título nombra varios ítems («6A. y 7A. POSTE»)
        item = _norm_item(m.group(1))
        if item in vistos or not lista.get(item):
            continue
        a, b = _palabras_de_nombre(m.group(2)), _palabras_de_nombre(lista[item])
        if any(_palabras_de_nombre(x) == a for x in lista.values()):
            continue  # el nombre del título está en otra fila: la lectura pudo correr los renglones de la lista
        if a and b and a & b and not (a <= b or b <= a):
            salida.append((m.group(1), lista[item].strip(), etiqueta.strip(), v.get("caja_etiqueta")))
            vistos.add(item)
    return salida


def v_guarda(ctx, crit):
    return []


# ------------------------------------------------------------------ B-10 y B-11: fechas y coherencia del cajetín
GRAVEDAD = {"Alta": 0, "Media": 1, "Baja": 2}


def _problemas_a_hallazgo(crit, hoja, problemas, recomendacion, consecuencia=""):
    graves = [p for p in problemas if p[1] in GRAVEDAD]
    if not graves:
        return None
    prioridad = min((p[1] for p in graves), key=GRAVEDAD.get)
    certeza = "Observable" if hoja.texto_vectorial and all(p[1] != "Baja" for p in graves) else "Inferencia"
    return h(crit, "Hallazgo", hoja.numero, " ".join(p[0] for p in graves), union([p[2] for p in graves if p[2]]),
             recomendacion, certeza=certeza, prioridad=prioridad, consecuencia=consecuencia)


@por_hoja
def v_fechas(ctx, crit, hoja):
    filas, problemas = verificacion.revisar_fechas(ctx, hoja)
    if not filas:
        return h(crit, "No verificable", hoja.numero, "No se encontraron fechas en el cajetín ni en la tabla de revisiones "
                 "(B-03 indica si falta el campo Fecha).", hoja.rotulo, certeza="No verificable",
                 recomendacion="Confirme la fecha en el plano.")
    hallazgo = _problemas_a_hallazgo(crit, hoja, problemas, "Corrija la fecha. Escriba las fechas con el mes en letras "
                                     "(27-Ago-2024), como en los Anexos 32-33.",
                                     "Una fecha imposible o fuera de orden impide saber qué versión del plano está vigente.")
    if hallazgo:
        return hallazgo
    if any(p[1] == "No verificable" for p in problemas):
        return h(crit, "No verificable", hoja.numero, " ".join(p[0] for p in problemas), union([p[2] for p in problemas if p[2]]),
                 "Confirme la fecha en el plano.", certeza="No verificable")
    leidas = [f for f in filas if f["valor"] and f["estado"] != "Sin dato"]
    dudas = [f for f in leidas if f["estado"] == "Con dudas"]
    texto = "; ".join(f"{f['dato']}: {f['valor']}" for f in leidas) or "sin fechas leídas"
    return h(crit, "Cumple", hoja.numero, f"Fechas reales, no futuras y en orden. {texto}."
             + (f" Leídas con dudas del OCR: {', '.join(f['dato'] for f in dudas)}." if dudas else ""),
             union([f["caja"] for f in leidas if f.get("caja")]), certeza="Inferencia" if dudas else "Observable")


@por_hoja
def v_coherencia_cajetin(ctx, crit, hoja):
    filas, problemas = verificacion.revisar_cajetin(ctx, hoja)
    filas_t, problemas_t = verificacion.revisar_tolerancia(hoja)
    problemas += problemas_t
    hallazgo = _problemas_a_hallazgo(crit, hoja, problemas, "Corrija el dato del cajetín que no coincide.",
                                     "Datos contradictorios en el cajetín hacen dudar de cuál es el correcto.")
    if hallazgo:
        return hallazgo
    revisados = [f for f in filas + filas_t if f["valor"] and f["estado"] in ("Correcto", "Con dudas")]
    if not revisados:
        return h(crit, "No verificable", hoja.numero, "No se leyeron datos del cajetín para comparar entre sí.", hoja.rotulo,
                 certeza="No verificable", recomendacion="Revise el cajetín en el plano.")
    dudas = [f["dato"] for f in revisados if f["estado"] == "Con dudas"]
    return h(crit, "Cumple", hoja.numero, f"Sin contradicciones entre los {len(revisados)} datos leídos del cajetín "
             f"({', '.join(f['dato'] for f in revisados)})." + (f" Con dudas de lectura: {', '.join(dudas)}." if dudas else ""),
             hoja.rotulo, certeza="Inferencia" if dudas or not hoja.texto_vectorial else "Observable")


# ------------------------------------------------------------------ E-14: cotas frente a lo dibujado
def _estado_dibujo(c):
    return (c.get("geometria") or {}).get("estado")


@por_hoja
def v_cotas_escala(ctx, crit, hoja):
    if not hoja.anotaciones:
        return h(crit, "No verificable", hoja.numero, f"{len(cotas_hoja(hoja))} cotas leídas. Sin objetos de Inventor no se compara el "
                 "valor de las cotas con lo dibujado: no se miden cotas sobre imágenes (D-06).", certeza="No verificable",
                 recomendacion="Para esta comprobación, analice el .idw del plano.")
    medibles = [c for c in hoja.cotas if _estado_dibujo(c) in ("coincide", "distinta")]
    no_medibles = [c for c in hoja.cotas if _estado_dibujo(c) == "no_medible" and not c.get("fuera")]
    if not medibles:
        return h(crit, "No aplica", hoja.numero, "No hay cotas lineales ni de diámetro con dos flechas para comparar con lo dibujado"
                 + (f" ({len(no_medibles)} radios, ángulos o notas)." if no_medibles else "."), certeza="Inferencia")
    distintas = [c for c in medibles if _estado_dibujo(c) == "distinta"]
    if distintas:
        detalle = _lista(f"«{c['texto']}»: lo dibujado en la vista {c['geometria']['vista']} "
                         f"({lectura_cotas.escala_corta(c['geometria']['escala'])}) equivale a {lectura_cotas.formato_medido(c)}"
                         for c in distintas)
        return h(crit, "Hallazgo", hoja.numero, f"{len(distintas)} de {len(medibles)} cotas comparadas no coinciden con la longitud "
                 f"dibujada (dato extraído del .idw: distancia entre flechas a la escala de la vista): {detalle}. No se puede "
                 "saber desde el archivo si la cota está subrayada.", union([c["caja"] for c in distintas]),
                 "Confirme con el modelo 3D. Si el valor escrito es el correcto, actualice la geometría; si la cota se sobrescribió a "
                 "propósito, subráyela (ASME Y14.5 §4.4.9).", certeza="Inferencia",
                 consecuencia="Quien fabrique con el modelo 3D o mida el dibujo obtendrá una medida distinta de la escrita.",
                 aprendizaje="En Inventor, una cota con el valor tecleado deja de seguir a la geometría; mejor cambiar el modelo.")
    return h(crit, "Cumple", hoja.numero, f"{len(medibles)} cotas comparadas con lo dibujado: todas coinciden a la escala de su "
             f"vista" + (f"; {len(no_medibles)} no se comparan (radios, ángulos, notas o cotas con una flecha)." if no_medibles else "."))


VERIFICACIONES = {
    "dm_tipo_plano": v_tipo_plano, "dm_ubicacion": v_ubicacion, "dm_numero": v_numero, "dm_hoja": v_hoja,
    "dm_planos_referencia": v_planos_referencia, "dm_tamano_hoja": v_tamano_hoja, "dm_zonas_referencia": v_zonas_referencia,
    "dm_campos_cajetin": v_campos_cajetin, "dm_tolerancia_general": v_tolerancia_general,
    "dm_simbolo_proyeccion": v_simbolo_proyeccion, "dm_tamano_declarado": v_tamano_declarado,
    "dm_tabla_revisiones": v_tabla_revisiones, "dm_sello": v_sello, "dm_no_verificable": v_no_verificable,
    "dm_plano_modelo": v_plano_modelo, "dm_notas_duplicadas": v_notas_contradictorias, "dm_ajustes_iso286": v_ajustes_iso286,
    "dm_espesores_lista": v_espesores_lista, "dm_formato_escala": v_formato_escala,
    "dm_disposicion_vistas": v_disposicion_vistas, "dm_vistas_suficientes": v_vistas_suficientes,
    "dm_titulos_vista": v_titulos_vista, "dm_cortes": v_cortes, "dm_detalles": v_detalles, "dm_isometrico": v_isometrico,
    "dm_hojalateria": v_hojalateria, "dm_escalas": v_escalas, "dm_escalas_pulgadas": v_escalas_pulgadas,
    "dm_escala_declarada": v_escala_declarada, "dm_nota_unidades": v_nota_unidades, "dm_sistema_unidades": v_sistema_unidades,
    "dm_unidades_mixtas": v_unidades_mixtas, "dm_formato_mm": v_formato_mm, "dm_formato_pulgadas": v_formato_pulgadas,
    "dm_fracciones": v_fracciones, "dm_cotas_duplicadas": v_cotas_duplicadas, "dm_cotas_referencia": v_cotas_referencia,
    "dm_simbolo_diametro": v_simbolo_diametro, "dm_angulos": v_angulos, "dm_medidas_generales": v_medidas_generales,
    "dm_estilo_unidades": v_estilo_unidades, "dm_tolerancia_cotas": v_tolerancia_cotas,
    "dm_sistema_tolerancias": v_sistema_tolerancias, "dm_declaracion_asme": v_declaracion_asme,
    "dm_formato_tolerancias": v_formato_tolerancias, "dm_recubrimiento": v_recubrimiento, "dm_soldadura": v_soldadura,
    "dm_lista_partes": v_lista_partes, "dm_encabezados_lista": v_encabezados_lista,
    "dm_descripcion_material": v_descripcion_material, "dm_referencia_partes": v_referencia_partes,
    "dm_partes_existentes": v_partes_existentes, "dm_globos": v_globos, "dm_orden_items": v_orden_items,
    "dm_notas_numeradas": v_notas_numeradas, "dm_nota_aristas": v_nota_aristas, "dm_verificacion_campo": v_verificacion_campo,
    "dm_notas_instalacion": v_notas_instalacion, "dm_abreviaturas": v_abreviaturas, "dm_fuente_altura": v_fuente_altura,
    "dm_pintura": v_pintura, "dm_hidraulica": v_hidraulica, "dm_revisiones": v_revisiones,
    "dm_revision_declarada": v_revision_declarada, "dm_comparar_revision": v_comparar_revision, "dm_ortografia": v_ortografia,
    "dm_texto_borrador": v_texto_borrador, "dm_fuera_hoja": v_fuera_hoja, "dm_misma_persona": v_misma_persona,
    "dm_notas_contradictorias": v_notas_contradictorias, "guarda": v_guarda, "dm_fechas": v_fechas,
    "dm_coherencia_cajetin": v_coherencia_cajetin, "dm_cotas_escala": v_cotas_escala,
}
