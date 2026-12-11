"""Revisión ortográfica conservadora para textos de planos (inglés y español).

Una palabra se marca solo si no está en ninguno de los dos diccionarios ni en la lista técnica, y existe una
palabra conocida a una sola edición de distancia (letra faltante, sobrante, cambiada o transpuesta).
Así se evitan falsas alarmas con nombres propios, marcas y términos técnicos sin palabra parecida.
"""
from __future__ import annotations

import gzip
import re
import threading
import unicodedata

from .rutas import recurso

_LETRAS = "abcdefghijklmnopqrstuvwxyzñ"
_bloqueo = threading.Lock()
_DICCIONARIO = None

# Términos técnicos, normas, marcas y abreviaturas frecuentes en planos mecánicos (no se marcan)
TECNICOS = """
deburr deburred deburring microinches microinch metallized metallizing metallize fillister phenolic monel epdm astm aisi sae uns
ansi asme iso din jis awm aws sspc devoe ameron devgrip devguard preprime inventor autocad chamfer chamfered countersink
counterbore counterbored counterdrilled spotface spotfaced unc unf unef npt nptf thd thds typ ref dia rad min max nom
galvanized galvanizado zincado cadmiado anodizado anodized nylon teflon ptfe neoprene viton buna nitrile elastomer
durometer shore rockwell brinell hrc hrb bhn psi ksi mpa kpa lbf ftlb inlb newton torque torqued
cv2010 acp corozal miraflores gatun pedromiguel cocoli agua clara panama panamá
isometric isométrico isometrica isométrica subassembly subensamble weldment weldments drawing drawings dwg dwgs
schedule sch od id cl centerline centreline datum datums gdt fcf mmc lmc rfs
coupler couplers chelated interferences lockage lockages adaptor adaptors tolerancing dimensioning keyway keyseat
rev pres aprob dis dib verif cant tol gen esc tip typ esp
""".split()

# Más términos de taller y de las esclusas que faltan en los diccionarios. Solo evitan que la revisión ortográfica los
# marque (no entran en calidad(), que elige entre lecturas del OCR): «FLANGED» no es «FLAGGED» ni «BALINERA» es «SALINERA»
TERMINOS_PLANO = set("""
flanged flanging peen peened peening chamf chamfering splined swaged swaging gudgeon pintle pintles padeye padeyes
trunnion trunnions helicoil helicoils weldability postweld interpass toeboard degrease degreased degreasing passivate
passivated passivation loctite uhmw flowmeter panamax neopanamax
balinera balineras izaje izajes nitrurado rigidizador rigidizadores atiesador atiesadores soldable precalentamiento
interpase guardapie guardapies guardacabo guardacabos orejeta orejetas lechada rejilla rejillas presostato presostatos
electrovalvula electrovalvulas catarina catarinas niple niples oring orings pasacables
""".split())


def _normal(p):
    return "".join(c for c in unicodedata.normalize("NFKD", p.lower()) if not unicodedata.combining(c))


_TECNICOS_SIN_TILDE = {_normal(x) for x in TECNICOS}


def diccionario():
    global _DICCIONARIO
    with _bloqueo:
        if _DICCIONARIO is None:
            palabras = set(TECNICOS)
            for idioma in ("en", "es"):
                ruta = recurso(f"ortografia/{idioma}.txt.gz")
                if ruta.exists():
                    with gzip.open(ruta, "rt", encoding="utf-8") as f:
                        palabras.update(f.read().split())
            _DICCIONARIO = palabras
    return _DICCIONARIO


def disponible():
    return recurso("ortografia/en.txt.gz").exists()


def _ediciones(p):
    divisiones = [(p[:i], p[i:]) for i in range(len(p) + 1)]
    borrados = [a + b[1:] for a, b in divisiones if b]
    transpuestos = [a + b[1] + b[0] + b[2:] for a, b in divisiones if len(b) > 1]
    cambios = [a + c + b[1:] for a, b in divisiones if b for c in _LETRAS]
    inserciones = [a + c + b for a, b in divisiones for c in _LETRAS]
    return set(borrados + transpuestos + cambios + inserciones)


def sugerencia(palabra):
    """Palabra conocida a una edición de distancia o None. Si la palabra es conocida, None."""
    d = diccionario()
    p = _normal(palabra)
    # los diccionarios van sin tildes; los términos técnicos se comparan igual («ISOMÉTRICO» es «isométrico»)
    if len(p) < 5 or p in d or p in TERMINOS_PLANO or p in _TECNICOS_SIN_TILDE or not p.isalpha():
        return None
    if (p.endswith("s") and p[:-1] in d) or (p.endswith("es") and p[:-2] in d):
        return None  # plural de una palabra conocida
    candidatas = sorted(c for c in _ediciones(p) if c in d and len(c) >= 4)
    if not candidatas:
        return None
    # preferir la que conserva la primera y la última letra
    candidatas.sort(key=lambda c: (c[0] != p[0], c[-1] != p[-1], abs(len(c) - len(p))))
    return candidatas[0]


def es_palabra(p):
    """La palabra está en los diccionarios o en la lista técnica (sin distinguir mayúsculas ni tildes)."""
    return _normal(p) in diccionario()


def calidad(textos):
    """Puntaje de legibilidad de una lectura: caracteres en palabras conocidas y números, menos el ruido.

    Sirve para elegir entre dos lecturas OCR de la misma zona; no mide si el texto del plano es correcto.
    """
    d = diccionario()
    puntos = 0.0
    for texto in textos:
        for m in re.finditer(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+|\d+|[^\sA-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ.,:;()\-/\"'°±%]", texto or ""):
            w = m.group(0)
            if w.isdigit():
                puntos += len(w)
            elif w.isalpha():
                puntos += len(w) if (len(w) >= 2 and _normal(w) in d) else 0.25 * len(w)
            else:
                puntos -= 1  # símbolos raros: ruido típico del OCR
    return puntos


_NOMBRE = r"[A-ZÁÉÍÓÚÑ][A-Za-zÁÉÍÓÚÑáéíóúñ'’]+"
# nombre de persona tras sus iniciales («A. PÉREZ», «M. C. De León», «J.A.Gómez») o tras un título («ING. JUAN CARLOS»)
NOMBRE_TRAS_INICIAL = re.compile(rf"(?<![A-Za-z])(?:[A-ZÁÉÍÓÚÑ]\.\s*){{1,3}}((?:{_NOMBRE}\s*){{1,3}})")
NOMBRE_TRAS_TITULO = re.compile(rf"\b(?:ING|ARQ|LIC|DR|DRA|SR|SRA|SRTA|MR|MRS|MS|ENG|ENGR)\.\s*((?:{_NOMBRE}\s*){{1,4}})")


def palabras_de_nombres(texto):
    """Palabras de los nombres de personas de un texto (tras iniciales con punto o un título): no se revisan."""
    salida = set()
    for patron in (NOMBRE_TRAS_INICIAL, NOMBRE_TRAS_TITULO):
        for m in patron.finditer(texto or ""):
            salida.update(_normal(x) for x in m.group(1).split())
    return salida


# ------------------------------------------------------------------ tildes y eñes (planos en español)
# Palabras de los planos mecánicos y electromecánicos que llevan tilde o eñe y que, sin ella, no son otra palabra
# («TIPICO», «LAMINAS», «DISENO»). Las terminadas en -ción y -sión se reconocen solas (tildes()). No están las que sin
# tilde son otra palabra válida («esta», «limite», «calculo», «termino», «practica»): se dejan para no avisar de más.
def _armar_tildes():
    """{forma sin tilde (minúsculas, sin tildes): forma correcta}."""
    pares = {
        "tipico": "típico", "tipica": "típica", "tipicos": "típicos", "tipicas": "típicas", "diametro": "diámetro",
        "diametros": "diámetros", "angulo": "ángulo", "angulos": "ángulos", "minimo": "mínimo", "minima": "mínima",
        "minimos": "mínimos", "maximo": "máximo", "maxima": "máxima", "maximos": "máximos", "hidraulico": "hidráulico",
        "hidraulica": "hidráulica", "hidraulicos": "hidráulicos", "neumatico": "neumático", "neumatica": "neumática",
        "neumaticos": "neumáticos", "electrico": "eléctrico", "electrica": "eléctrica", "electricos": "eléctricos",
        "mecanico": "mecánico", "mecanica": "mecánica", "mecanicos": "mecánicos", "electromecanico": "electromecánico",
        "electromecanica": "electromecánica", "tecnico": "técnico", "tecnica": "técnica", "tecnicas": "técnicas",
        "tecnicos": "técnicos", "valvula": "válvula", "valvulas": "válvulas", "tuberia": "tubería", "tuberias": "tuberías",
        "cilindrico": "cilíndrico", "cilindrica": "cilíndrica", "geometrico": "geométrico", "geometrica": "geométrica",
        "isometrico": "isométrico", "isometrica": "isométrica", "lamina": "lámina", "laminas": "láminas",
        "milimetro": "milímetro", "milimetros": "milímetros", "centimetros": "centímetros", "metrico": "métrico",
        "metrica": "métrica", "ultima": "última", "ultimo": "último", "tambien": "también", "despues": "después",
        "ademas": "además", "segun": "según", "estan": "están", "deberan": "deberán", "podran": "podrán", "seran": "serán",
        "estaran": "estarán", "tendran": "tendrán", "area": "área", "areas": "áreas", "codigo": "código",
        "plastico": "plástico", "acrilico": "acrílico", "pagina": "página", "titulo": "título", "indice": "índice",
        "perimetro": "perímetro", "solido": "sólido", "termico": "térmico", "termica": "térmica", "dinamico": "dinámico",
        "estatico": "estático", "automatico": "automático", "manometro": "manómetro", "termometro": "termómetro",
        "camara": "cámara", "rapido": "rápido", "vastago": "vástago", "embolo": "émbolo", "piston": "pistón",
        "pinon": "piñón", "grua": "grúa", "gruas": "grúas", "camion": "camión", "caracteristica": "característica",
        "caracteristicas": "características", "metodo": "método", "basico": "básico", "unico": "único", "unica": "única",
        "electronico": "electrónico", "linea": "línea", "lineas": "líneas", "maquina": "máquina", "maquinas": "máquinas",
        "ingenieria": "ingeniería", "geometria": "geometría", "simetria": "simetría", "energia": "energía",
        "bateria": "batería", "tornilleria": "tornillería", "ferreteria": "ferretería", "numero": "número",
        "numeros": "números", "aqui": "aquí", "asi": "así", "diseno": "diseño", "disenos": "diseños",
        "disenado": "diseñado", "disenada": "diseñada", "tamano": "tamaño", "tamanos": "tamaños", "pequeno": "pequeño",
        "pequena": "pequeña", "espanol": "español", "compania": "compañía", "helice": "hélice",
        "hidrostatico": "hidrostático", "panama": "Panamá",
    }
    return pares


TILDES = _armar_tildes()
# palabras del español frecuentes en notas y títulos: dicen si un texto está en español
PALABRAS_ES = {"DE", "LA", "EL", "LOS", "LAS", "DEL", "CON", "PARA", "POR", "EN", "Y", "QUE", "SE", "AL", "LO", "UNA", "UN",
               "TODAS", "TODOS", "DEBERAN", "SEGUN", "VISTA", "ESCALA", "HOJA", "NOTAS", "SECCION", "DETALLE"}
PALABRAS_EN = {"THE", "OF", "AND", "TO", "WITH", "FOR", "IN", "ON", "BY", "IS", "ARE", "BE", "SHALL", "ALL", "VIEW", "SCALE",
               "SHEET", "NOTES", "SECTION", "DETAIL"}


def es_espanol(textos):
    """Los textos (de una hoja) están en español: más palabras frecuentes del español que del inglés."""
    es = en = 0
    for texto in textos:
        for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]+", texto or ""):
            w = _normal(w).upper()
            es += w in PALABRAS_ES
            en += w in PALABRAS_EN
    return es > en


def _como(palabra, correcta):
    """La corrección con las mayúsculas de la palabra escrita («LAMINAS» → «LÁMINAS», «Tipico» → «Típico»)."""
    if palabra.isupper():
        return correcta.upper()
    if palabra[:1].isupper():
        return correcta[:1].upper() + correcta[1:]
    return correcta


_INGLES = None


def _ingles():
    """Palabras del diccionario inglés (sin el español): «DIMENSION» y «TENSION» son también inglés."""
    global _INGLES
    with _bloqueo:
        if _INGLES is None:
            ruta = recurso("ortografia/en.txt.gz")
            _INGLES = set()
            if ruta.exists():
                with gzip.open(ruta, "rt", encoding="utf-8") as f:
                    _INGLES.update(f.read().split())
    return _INGLES


def _con_espanol(texto):
    return any(_normal(w).upper() in PALABRAS_ES for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]+", texto or ""))


def _en_ingles(texto):
    """El texto tiene más palabras frecuentes del inglés que del español («TENSION ROD ASSEMBLY»)."""
    palabras = [_normal(w).upper() for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]+", texto or "")]
    return sum(w in PALABRAS_EN for w in palabras) > sum(w in PALABRAS_ES for w in palabras)


def tildes(texto, excluir=()):
    """[(palabra escrita, corregida)] de las palabras de un texto en español a las que les falta la tilde o la eñe: las
    de TILDES, las terminadas en -ción o -sión («SECCION», «Revision»: toda palabra así lleva tilde en singular) y la
    abreviatura «Tip.» de «Típico». No se revisan ``excluir`` (nombres de personas), las palabras que ya llevan tilde ni,
    en un texto en inglés, las terminadas en -sion («DIMENSION», «TENSION»)."""
    salida = []
    excluidas = {_normal(x) for x in excluir}
    ingles = _en_ingles(texto)
    for m in re.finditer(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", texto or ""):
        palabra = m.group(0)
        n = _normal(palabra)
        if n in excluidas or re.search(r"[áéíóúüñÁÉÍÓÚÜÑ]", palabra):
            continue
        correcta = TILDES.get(n)
        if not correcta and not ingles and len(n) >= 5 and n.endswith(("cion", "sion"))                 and not (n in _ingles() and not _con_espanol(texto)):  # «TENSION ROD»: un nombre en inglés
            correcta = n[:-2] + "ón"  # «seccion» → «sección»
        if not correcta and n == "tip" and texto[m.end():m.end() + 1] == ".":
            correcta = "típ"  # «Tip.» por «Típ.» (Típico)
        if correcta:
            salida.append((palabra, _como(palabra, correcta)))
    return salida


def errores(texto, excluir=()):
    """[(palabra, sugerencia)] de un texto. ``excluir``: palabras que no se revisan (nombres del cajetín). Tampoco se
    revisan los nombres de personas escritos con sus iniciales («A. PÉREZ») o con su título («ING. JUAN GÓMEZ»)."""
    salida = []
    excluidas = {_normal(x) for x in excluir} | palabras_de_nombres(texto)
    for m in re.finditer(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]{5,}(?![A-Za-z0-9])", texto or ""):
        palabra = m.group(0)
        if _normal(palabra) in excluidas or texto[m.end():m.end() + 1] == ".":
            continue  # nombres del cajetín y abreviaturas con punto (VERIF., APROB.)
        s = sugerencia(palabra)
        if s:
            salida.append((palabra, s.upper() if palabra.isupper() else s))
    return salida
