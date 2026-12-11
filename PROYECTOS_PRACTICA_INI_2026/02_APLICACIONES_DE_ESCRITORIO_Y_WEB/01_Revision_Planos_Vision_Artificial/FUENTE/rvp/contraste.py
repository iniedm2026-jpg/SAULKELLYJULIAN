"""Lectura OCR de contraste: cada dato leído del texto de un PDF vectorial se compara con lo que se ve impreso.

Un PDF vectorial trae el texto que escribió el CAD y la aplicación lo lee del archivo, sin OCR. Pero el texto del archivo
no siempre es lo que se ve impreso: una fuente sin tabla de caracteres (AutoCAD escribe cifras y «±» como «�»), un texto
tapado por una máscara blanca, un texto repetido o dibujado con trazos (fuentes SHX) que no está en la capa de texto.
Por eso cada hoja con texto vectorial se lee además con el OCR de Windows (documento._ocr_contraste) y cada dato (campo
del cajetín, fecha, revisión, nota, cota, título de vista, fila de tabla, globo, tolerancia general) queda con lo que el
OCR lee en su zona y el resultado de compararlos:
- «Coincide»: el OCR lee lo mismo, salvo las confusiones típicas del OCR (O y 0, I y 1, espacios y puntos);
- «Parecido»: casi lo mismo (una o dos letras distintas, una fracción apilada leída sin la raya);
- «Difiere»: el OCR lee otra cosa en esa zona: confirme en el plano que el dato es el que se ve impreso;
- «Sin lectura»: el OCR no lee nada ahí (un número solo dentro de un globo, letra muy chica).
El OCR lee cada texto en su orientación: los derechos en la hoja, los verticales en la hoja girada 90° y los inclinados
o de cabeza (cotas de AutoCAD alineadas con su línea de cota) recortados y enderezados uno por uno.
El contraste no cambia lo leído ni crea hallazgos: lo leído del PDF sigue siendo el dato «Escrito en el plano», y el OCR
es una segunda lectura «Inferida» que ayuda a encontrar diferencias. En una hoja escaneada (o un PDF con el texto en
trazos) lo leído ya es el OCR y no hay con qué contrastarlo; en un .idw el texto es el del CAD.
"""
from __future__ import annotations

import re
from collections import Counter
from difflib import SequenceMatcher

from .documento import corregir_ocr, giro_de_lectura, normalizar

COINCIDE, PARECIDO, DIFIERE, SIN_LECTURA = "Coincide", "Parecido", "Difiere", "Sin lectura"
ESTADOS = (COINCIDE, PARECIDO, DIFIERE, SIN_LECTURA)
# letras que el OCR confunde con cifras: se comparan como la misma
CONFUSIONES = str.maketrans({"O": "0", "Q": "0", "I": "1", "L": "1", "|": "1", "!": "1", "S": "5", "Z": "2", "B": "8",
                             "G": "6", "'": "1", "’": "1"})  # el apóstrofo de los pies («2'-4"») se lee «1»
MINIMO_COINCIDE, MINIMO_PARECIDO = 0.88, 0.68


def clave(texto):
    """Texto para comparar: mayúsculas sin tildes, sin espacios, signos ni símbolos, con las confusiones del OCR igualadas."""
    t = normalizar(texto or "")
    t = re.sub(r"[⌀Ø∅]", "", t)  # el OCR lee el «⌀» como «0», «O» o nada
    return re.sub(r"[^A-Z0-9/]", "", t.translate(CONFUSIONES))


def parecido(a, b):
    """Qué tanto de ``a`` se lee en ``b`` (0 a 1): la mejor ventana de ``b`` del largo de ``a``. Lo que sobra en ``b`` (el
    rótulo «FECHA:» junto a la fecha, un texto vecino) no cuenta en contra."""
    if not a or not b:
        return 0.0
    if a in b:
        return 1.0
    n = len(a)
    if len(b) <= n + 2:
        return SequenceMatcher(None, a, b, autojunk=False).ratio()
    mejor, paso = 0.0, max(1, n // 6)
    for i in range(0, len(b) - n + paso, paso):
        r = SequenceMatcher(None, a, b[max(0, i - 1):i + n + 1], autojunk=False).ratio()
        if r > mejor:
            mejor = r
            if mejor >= 0.99:
                break
    return mejor


def fichas(texto):
    """Palabras y números del texto, cada uno como clave(): «⌀0.75 +0.008/-0.003» → 075, 0008, 0003."""
    t = re.sub(r"[⌀Ø∅]", " ", normalizar(texto or ""))
    return [x for x in (clave(p) for p in re.split(r"[\s+±=,;:()\[\]]+|(?<=\d)-|/(?=[+-])", t)) if x]


def por_fichas(valor, leido):
    """Qué parte de ``valor`` (pesada por largo) está en ``leido`` palabra por palabra, en cualquier orden: el OCR lee
    una tolerancia apilada o las columnas de una fila de tabla en otro orden que el PDF («+0.008 ⌀0.75 -0.003»)."""
    a, b = fichas(valor), fichas(leido)
    if len(a) < 2 or not b:
        return 0.0
    libres, hallado = list(b), 0.0
    for x in sorted(a, key=len, reverse=True):
        mejor, k = 0.0, -1
        for i, y in enumerate(libres):
            r = 1.0 if x == y else SequenceMatcher(None, x, y, autojunk=False).ratio()
            if r > mejor:
                mejor, k = r, i
        if mejor >= 0.75:
            hallado += mejor * len(x)
            libres.pop(k)
    return hallado / sum(len(x) for x in a)


def comparar(valor, leido):
    """(estado, parecido) de un dato frente a lo que el OCR leyó en su zona; (None, 0) si el dato no tiene qué comparar."""
    a = clave(valor)
    if not a:
        return None, 0.0
    b = clave(leido)
    if not b:
        return SIN_LECTURA, 0.0
    if len(a) <= 2:  # «3», «24A»: una lectura que lo contiene en otra palabra («1 3/4») no lo confirma
        palabras = {clave(p) for p in re.split(r"[\s,;:()]+", leido or "") if p}
        if a in palabras:
            return COINCIDE, 1.0
        r = max((SequenceMatcher(None, a, p, autojunk=False).ratio() for p in palabras if p), default=0.0)
        return (PARECIDO if r >= 0.66 else DIFIERE), r
    r = parecido(a, b)
    if r < MINIMO_COINCIDE:
        r = max(r, por_fichas(valor, leido))
    return (COINCIDE if r >= MINIMO_COINCIDE else PARECIDO if r >= MINIMO_PARECIDO else DIFIERE), r


def disponible(hoja):
    """La hoja tiene lectura OCR de contraste (PDF con texto vectorial y el OCR leyó algo)."""
    return bool(getattr(hoja, "ocr_contraste", None))


def giro_zona(hoja, caja):
    """Cómo se leyó el texto de la zona: «h» (derecho), «v» (vertical) o «i» (inclinado o de cabeza), según los textos del
    PDF que caen en ella (el que más hay)."""
    giros = Counter(giro_de_lectura(t.rotacion) for t in hoja.textos
                    if caja[0] <= t.cx <= caja[2] and caja[1] <= t.cy <= caja[3])
    return giros.most_common(1)[0][0] if giros else "h"


def _giro_linea(linea):
    if linea.grupo == "inclinado":
        return "i"
    return "v" if abs((linea.rotacion or 0) - 90) < 1 else "h"


def leer_zona(hoja, caja, giro=None):
    """Lo que el OCR de contraste leyó en la zona ``caja`` (palabras con el centro dentro de la zona, con un margen de un
    cuarto de letra), en orden de lectura. ``giro``: «h», «v» o «i» (None: el de los textos del PDF de la zona)."""
    if not caja or not disponible(hoja):
        return ""
    x0, y0, x1, y1 = caja
    giro = giro or giro_zona(hoja, caja)
    corto = (x1 - x0) if giro == "v" else (y1 - y0)
    m = max(0.0015, 0.25 * min(corto, 0.02))
    palabras = []
    for linea in hoja.ocr_contraste:
        if _giro_linea(linea) != giro:
            continue
        if linea.caja[2] < x0 - m or linea.caja[0] > x1 + m or linea.caja[3] < y0 - m or linea.caja[1] > y1 + m:
            continue
        de_linea = [texto for texto, c in (getattr(linea, "palabras", None) or [(linea.texto, linea.caja)])
                    if x0 - m <= (c[0] + c[2]) / 2 <= x1 + m and y0 - m <= (c[1] + c[3]) / 2 <= y1 + m]
        if de_linea:
            palabras.append(" ".join(de_linea))
    return corregir_ocr(" ".join(palabras)) if palabras else ""


def de_dato(hoja, valor, caja, giro=None):
    """{texto, estado, parecido} del OCR de contraste para un dato con ``valor`` escrito en ``caja``; None si la hoja no
    tiene contraste, el dato no tiene zona o no tiene qué comparar. Un dato corto en una zona mucho más ancha (la revisión
    «0» del cajetín tomada de la fila entera de la tabla de revisiones) no se compara: la zona no es la del dato."""
    if not caja or not disponible(hoja) or not clave(valor):
        return None
    giro = giro or giro_zona(hoja, caja)
    if len(clave(valor)) <= 3 and giro == "h" and (caja[2] - caja[0]) > 8 * max(1e-6, caja[3] - caja[1]):
        return None
    leido = leer_zona(hoja, caja, giro)
    estado, r = comparar(valor, leido)
    if estado is None:
        return None
    return {"texto": leido, "estado": estado, "parecido": round(r, 2)}


# a lo más tantos recortes por hoja: una hoja con muchas diferencias tiene otro problema (capa que no es lo impreso)
MAXIMO_RECORTES = 60


def releer_recortes(hoja, pendientes, idioma="es-MX"):
    """Segunda lectura de los datos que el OCR de la hoja entera lee distinto: el recorte de su zona, solo y ampliado.
    En la hoja entera se lee solo la tinta del tamaño de una letra (documento._ocr_contraste), y una letra que toca una
    raya larga (el subrayado de «Revisado: Ing. Carlos Jaen», la línea de una celda) se pierde con ella: el OCR lee
    «log:-CaLlgs-Jagn». En el recorte no se borra nada. Si el recorte lee lo mismo que el PDF, la lectura del dato pasa a
    ser la del recorte (con «recorte»: True); si lee otra cosa, queda «Difiere», como antes: una diferencia real entre
    el texto del PDF y lo impreso se ve igual en el recorte. pendientes: [(lectura, valor, caja)]; las lecturas se
    cambian en su lugar (un mismo dict puede estar en el cajetín y en la verificación)."""
    if not pendientes or not getattr(hoja, "imagen", None):
        return
    import tempfile
    from pathlib import Path

    from . import imagenes, ocr, orientacion
    try:
        import cv2
        img = imagenes.leer(hoja.imagen)
    except Exception:
        return
    alto_img, ancho_img = img.shape[:2]
    with tempfile.TemporaryDirectory(prefix="rvp_recortes_") as tmp:
        planes = []
        for i, (x, valor, caja) in enumerate(pendientes[:MAXIMO_RECORTES]):
            giro = giro_zona(hoja, caja)
            if giro == "i":
                continue  # los inclinados ya se leen recortados (las tiras de documento._ocr_contraste)
            x0, y0, x1, y1 = caja[0] * ancho_img, caja[1] * alto_img, caja[2] * ancho_img, caja[3] * alto_img
            letra = (x1 - x0) if giro == "v" else (y1 - y0)
            m = max(4.0, 0.3 * min(letra, 40.0))
            a, b = int(max(0, x0 - m)), int(max(0, y0 - m))
            c, d = int(min(ancho_img, x1 + m)), int(min(alto_img, y1 + m))
            if c - a < 4 or d - b < 4:
                continue
            recorte = img[b:d, a:c]
            if giro == "v":  # el texto vertical se lee de abajo hacia arriba: girado 90° en sentido horario queda derecho
                recorte = orientacion.girar(recorte, 90)
            recorte = cv2.resize(recorte, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            ruta = Path(tmp) / f"r{i:03d}.png"
            imagenes.guardar(ruta, recorte)
            planes.append((x, valor, str(ruta.resolve())))
        if not planes:
            return
        try:
            resultados = ocr.reconocer([r for *_, r in planes], idioma, tiempo_espera=max(120, 5 * len(planes)))
        except Exception:
            return  # sin la segunda lectura queda la primera
    for x, valor, ruta in planes:
        leido = corregir_ocr(" ".join(l["texto"] for l in (resultados.get(ruta) or {}).get("lineas", [])))
        estado, r = comparar(valor, leido)
        if estado in (COINCIDE, PARECIDO):
            x.update(texto=leido, estado=estado, parecido=round(r, 2), recorte=True)


def _comprobar(f, con_nombre):
    """Agrega a un dato verificado (verificacion.py: cajetín, fechas, tolerancia o cota) la comprobación de la lectura OCR
    de contraste. Si el OCR lee otra cosa, el dato queda «Con dudas» (si estaba correcto o sin comprobaciones): hay que
    confirmar en el plano que el texto del PDF es el que se ve impreso. Que coincida no cambia el estado."""
    x = f.get("ocr")
    if not x or x["estado"] == SIN_LECTURA:
        return
    if x["estado"] == DIFIERE:
        texto, estado = f"el OCR lee «{' '.join((x.get('texto') or '').split())[:80]}» en la hoja impresa: confirme que el " \
                        "dato es el que se ve", "Con dudas"
        if f.get("estado") in ("Correcto", "Sin comprobaciones"):
            f["estado"] = "Con dudas"
    elif x["estado"] == PARECIDO:
        texto, estado = f"el OCR lee casi lo mismo en la hoja impresa («{' '.join((x.get('texto') or '').split())[:80]}»)", \
            "Correcto"
    else:
        texto, estado = "el OCR lee lo mismo en la hoja impresa", "Correcto"
    comp = {"texto": texto, "estado": estado}
    if con_nombre:
        comp.update(nombre="OCR", codigo="")
    f.setdefault("comprobaciones", []).append(comp)


def _union(cajas):
    return (min(c[0] for c in cajas), min(c[1] for c in cajas), max(c[2] for c in cajas), max(c[3] for c in cajas))


def _texto_fila(f):
    return " ".join(str(v) for k, v in f.items() if not str(k).startswith("_") and v not in (None, ""))


def anotar_datos(hoja, datos):
    """Agrega «ocr» ({texto, estado, parecido}) a cada dato de ``datos`` (lo que motor.datos_hoja guarda de la hoja) y un
    resumen por parte en datos["contraste"]. En una hoja sin contraste deja dicho por qué."""
    if not disponible(hoja):
        if hoja.texto_vectorial and getattr(hoja, "anotaciones", None):
            motivo = "texto exacto del CAD (.idw)"
        elif not hoja.texto_vectorial and hoja.textos:
            motivo = "la hoja ya se leyó con OCR"
        else:
            motivo = "sin lectura OCR de contraste"
        datos["contraste"] = {"hecho": False, "motivo": motivo}
        return datos
    anotados, pendientes = [], []  # (parte, lectura) de cada dato comparado; y los que el OCR de la hoja lee distinto

    def comparar_dato(valor, caja):
        x = de_dato(hoja, valor, caja)
        if x and x["estado"] == DIFIERE:
            pendientes.append((x, valor, caja))
        return x

    def poner(item, parte, valor, caja, clave_ocr="ocr"):
        if str(item.get("origen") or "").startswith("Inferido (OCR)"):
            return  # leído con el OCR (hoja mixta): compararlo con el mismo OCR no dice nada
        x = comparar_dato(valor, caja)
        if x:
            item[clave_ocr] = x
            anotados.append((parte, x))
    for campo in (datos.get("cajetin") or {}).values():
        poner(campo, "cajetin", campo.get("valor"), campo.get("caja"))
    verif = datos.get("verificacion") or {}
    for f in verif.get("datos", []):
        if f.get("clave") and (datos.get("cajetin") or {}).get(f["clave"], {}).get("ocr"):
            f["ocr"] = datos["cajetin"][f["clave"]]["ocr"]  # el mismo dato: la misma lectura
        elif not str(f.get("origen") or "").startswith("Inferido (OCR)"):
            # «impreso»: lo que se ve en la hoja cuando el valor es una descripción (la fila «Tabla de revisiones»)
            x = comparar_dato(f["impreso"] if "impreso" in f else f.get("valor"), f.get("caja"))
            if x:
                f["ocr"] = x
    for c in verif.get("cotas", []):
        poner(c, "cotas", c.get("cota"), c.get("caja"))
    for r in datos.get("revisiones", []):
        poner(r, "revisiones", " ".join(str(r.get(k) or "") for k in ("revision", "fecha", "descripcion")), r.get("caja"))
    for v in datos.get("vistas", []):  # el rótulo entero (título, pieza y escala) en la zona de todos sus renglones
        cajas = [c for c in v.get("cajas") or [] if c]
        poner(v, "vistas", v.get("rotulo") or v.get("nombre"), _union(cajas) if cajas else v.get("caja"))
    for t in datos.get("tablas", []):
        parte = "revisiones" if t.get("tipo") == "revisiones" else "lista" if t.get("tipo") == "lista_partes" else "tablas"
        for f in t.get("filas", []):
            if f.get("_caja") and not str(t.get("origen") or "").startswith("Inferido (OCR)"):
                poner(f, parte, _texto_fila(f), f["_caja"], clave_ocr="_ocr")
    for n in datos.get("notas", []):
        for i in n.get("items", []):
            poner(i, "notas", i.get("texto"), i.get("caja"))
            for s in i.get("subnotas", []):
                poner(s, "notas", s.get("texto"), s.get("caja"))
    for g in datos.get("globos_lista", []):
        if not g.get("detector"):
            poner(g, "globos", g.get("numero"), g.get("caja"))
    tol = datos.get("tolerancias") or {}
    if tol.get("texto") and tol.get("caja"):
        poner(tol, "tolerancias", tol["texto"], tol["caja"])
    releer_recortes(hoja, pendientes)  # cambia en su lugar las lecturas que el recorte confirma
    cuenta = {}
    for parte, x in anotados:
        cuenta.setdefault(parte, {e: 0 for e in ESTADOS})[x["estado"]] += 1
    for f in verif.get("datos", []):
        _comprobar(f, con_nombre=False)
    for c in verif.get("cotas", []):
        _comprobar(c, con_nombre=True)
    total = {e: sum(c[e] for c in cuenta.values()) for e in ESTADOS}
    datos["contraste"] = {"hecho": True, "partes": cuenta, "total": total, **(hoja.lectura.get("ocr_contraste") or {})}
    for p in datos.get("partes") or []:
        c = cuenta.get(p.get("clave"))
        if c:
            p["ocr"] = resumen(c)
    return datos


NOMBRE_PARTE = {"cajetin": "Cajetín", "cotas": "Cotas", "revisiones": "Tabla de revisiones", "vistas": "Vistas",
                "lista": "Lista de partes", "tablas": "Otras tablas", "notas": "Notas", "globos": "Globos",
                "tolerancias": "Tolerancia general"}


def datos_comparados(d):
    """[(parte, dato, valor del PDF, ocr)] de lo guardado de una hoja (motor.datos_hoja), en el orden de la aplicación;
    ``ocr`` es {texto, estado, parecido} o None si el dato no se comparó."""
    from .extraccion import CAMPOS
    salida = []
    for k, c in (d.get("cajetin") or {}).items():
        salida.append(("Cajetín", (CAMPOS.get(k) or {}).get("nombre") or k, c.get("valor") or "", c.get("ocr")))
    for r in d.get("revisiones", []):
        salida.append(("Tabla de revisiones", f"Revisión {r.get('revision', '')}",
                       " ".join(str(r.get(k) or "") for k in ("revision", "fecha", "descripcion")).strip(), r.get("ocr")))
    for t in d.get("tablas", []):
        if t.get("tipo") == "revisiones":
            continue
        nombre = t.get("titulo") or {"lista_partes": "Lista de partes", "lista_planos": "Lista de planos"}.get(t.get("tipo"), "Tabla")
        for i, f in enumerate(t.get("filas", []), 1):
            salida.append((NOMBRE_PARTE["lista" if t.get("tipo") == "lista_partes" else "tablas"],
                           f"{nombre[:40]}, fila {f.get('item') or i}", _texto_fila(f), f.get("_ocr")))
    for n in d.get("notas", []):
        for i in n.get("items", []):
            salida.append(("Notas", f"Nota {i.get('numero')}", i.get("texto", ""), i.get("ocr")))
            for s in i.get("subnotas", []):
                salida.append(("Notas", f"Nota {s.get('numero')}", s.get("texto", ""), s.get("ocr")))
    tol = d.get("tolerancias") or {}
    if tol.get("texto"):
        salida.append(("Tolerancia general", "Bloque de tolerancias", tol["texto"], tol.get("ocr")))
    for v in d.get("vistas", []):
        salida.append(("Vistas", v.get("nombre", ""), v.get("rotulo") or v.get("nombre", ""), v.get("ocr")))
    for c in (d.get("verificacion") or {}).get("cotas", []):
        salida.append(("Cotas", c.get("tipo", "Cota"), c.get("cota", ""), c.get("ocr")))
    for g in d.get("globos_lista", []):
        if not g.get("detector"):
            salida.append(("Globos", "Globo", g.get("numero", ""), g.get("ocr")))
    return salida


def texto_estado(x, largo=60):
    """«Coincide», «Difiere: el OCR lee «…»»… para una celda de reporte; «—» sin contraste."""
    if not x:
        return "—"
    if x["estado"] in (COINCIDE, SIN_LECTURA):
        return x["estado"]
    leido = " ".join((x.get("texto") or "").split())
    return f"{x['estado']}: el OCR lee «{leido[:largo]}{'…' if len(leido) > largo else ''}»"


def resumen(c):
    """«12 de 14 coinciden; 1 difiere» para una cuenta {estado: n}."""
    n = sum(c.values())
    if not n:
        return ""
    partes = [f"{c[COINCIDE]} de {n} coinciden" if c[COINCIDE] != 1 else f"1 de {n} coincide"]
    if c[PARECIDO]:
        partes.append(f"{c[PARECIDO]} parecido{'s' if c[PARECIDO] > 1 else ''}")
    if c[DIFIERE]:
        partes.append(f"{c[DIFIERE]} difiere{'n' if c[DIFIERE] > 1 else ''}")
    if c[SIN_LECTURA]:
        partes.append(f"{c[SIN_LECTURA]} sin lectura")
    return "; ".join(partes)


def _tocan(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def texto_sin_capa(hoja, estricto=True):
    """Renglones del OCR de contraste donde la capa de texto del PDF no tiene nada: texto dibujado con trazos (las fuentes
    SHX de AutoCAD se imprimen como líneas) o pegado como imagen. [Texto] con origen «ocr». No se toman los que caen en una
    imagen pegada chica (logotipos, sellos, firmas), los que no reconocen nada (el dibujo leído como letras) ni las
    lecturas de los textos inclinados (son de textos que sí están en la capa).

    ``estricto`` (para decidir si la hoja es mixta): solo renglones de tres letras o cifras o más que no sean palotes y
    ceros. Sin él (para agregar los renglones a una hoja que ya se sabe mixta) también entran los textos cortos: una cota
    «1/2» o un número de dos cifras."""
    from .ortografia import calidad
    capa = [t.caja for t in hoja.textos if not t.fuera]
    imagenes = [c for c in hoja.lectura.get("imagenes_pdf") or [] if (c[2] - c[0]) * (c[3] - c[1]) < 0.02]
    salida = []
    for t in hoja.ocr_contraste:
        if t.grupo == "inclinado":
            continue
        x0, y0, x1, y1 = t.caja
        m = 0.4 * ((x1 - x0) if _giro_linea(t) == "v" else (y1 - y0))
        if any(_tocan((x0 - m, y0 - m, x1 + m, y1 + m), c) for c in capa):
            continue
        if any(c[0] <= t.cx <= c[2] and c[1] <= t.cy <= c[3] for c in imagenes):
            continue
        k = clave(t.texto)
        # rayados, rugosidades y símbolos dibujados que el OCR lee como letras («II», «ii», «11», «00», «3.2»): con menos de
        # tres letras o cifras, o solo palotes y ceros, no son un texto (el 5806-3833 tenía 113 así)
        if estricto and (len(k) < 3 or re.fullmatch(r"[10/]+", k) or calidad([t.texto]) < 3):
            continue
        if len(k) < 2 or calidad([t.texto]) < 2:
            continue
        salida.append(t)
    return salida


def acuerdo_capa(hoja):
    """Cuánto coincide la capa de texto del PDF con lo impreso: {comparados, Coincide, Parecido, Difiere, Sin lectura}
    sobre los textos de la capa (del PDF, no los agregados con OCR) de al menos tres letras o cifras."""
    salida = {"comparados": 0, COINCIDE: 0, PARECIDO: 0, DIFIERE: 0, SIN_LECTURA: 0}
    if not disponible(hoja):
        return salida
    for t in hoja.textos:
        if t.fuera or t.origen == "ocr" or len(clave(t.texto)) < 3:
            continue
        estado, _ = comparar(t.texto, leer_zona(hoja, t.caja, giro_de_lectura(t.rotacion)))
        salida["comparados"] += 1
        salida[estado] += 1
    return salida
