"""Verificación de cada dato del plano: campos del cajetín, fechas, tabla de revisiones, tolerancia general y cotas.

Cada dato queda con su valor, de dónde se leyó, las comprobaciones hechas y un estado:
- «Correcto»: se leyó y pasa las comprobaciones.
- «Revisar»: tiene un problema (formato, fecha imposible o futura, incoherencia con otro dato o con lo dibujado).
- «Con dudas»: viene del OCR y la lectura no es segura; confírmelo en el plano.
- «Sin dato»: el campo está vacío o no se encontró.
El estado describe el dato; los puntos de la lista resumen los problemas como hallazgos (B-10 fechas, B-11 coherencia
del cajetín, E-14 cotas frente a lo dibujado) y los demás puntos siguen verificando su tema.
"""
from __future__ import annotations

import datetime as dt
import re

from . import cotas as lectura_cotas
from . import fechas, zonas
from .documento import normalizar
from .extraccion import CAMPOS, orden_revision

ESTADOS = ["Revisar", "Con dudas", "Sin dato", "Correcto"]
ORDEN_CAMPOS = ["numero_plano", "titulo", "proyecto", "escala", "fecha", "hoja", "tamano", "revision", "dibujado",
                "disenado", "verificado", "revisado", "presentado", "aprobado"]
SIEMPRE = ("numero_plano", "titulo", "escala", "fecha", "hoja", "dibujado", "aprobado")  # se listan aunque falten
PERSONAS = ("dibujado", "disenado", "verificado", "revisado", "presentado", "aprobado")
ESCALA_TEXTO = r"^(INDICADA|SE\s+INDICA|COMO\s+SE\s+MUESTRA|VARIAS|AS\s+SHOWN|AS\s+NOTED|AS\s+INDICATED|SIN\s+ESCALA|S\s*/\s*E|" \
               r"N\.?T\.?S\.?|NOT\s+TO\s+SCALE|NONE|FULL\s+SIZE|HALF|N\s*/\s*A|NO\s+APLICA|NOT\s+APPLICABLE)$"
CLASES_2768 = r"^-?([FMCV])([HKL])?$"
GUIA_NUMERO = r"^\d{4}-\d{4}-([A-Z])-(\d{4})$"
# escala de arquitecto o de ingeniero en pulgadas: «3/4"=1'-0"», «3"=1'», «1 1/2"=1'-0"» (pulgadas del papel por pie)
_PULG = r"(?:\"|''|′′|”|″|IN\.?)"
ESCALA_PIES = re.compile(rf"^((?:\d+\s+)?\d+(?:/\d+)?)\s*{_PULG}\s*=\s*(\d+)\s*(?:'|’|′|FT\.?)\s*-?\s*"
                         rf"((?:\d+\s+)?\d+(?:/\d+)?)?\s*{_PULG}?$")
ESCALA_PULGADAS = re.compile(rf"^((?:\d+\s+)?\d+(?:/\d+)?)\s*{_PULG}\s*=\s*((?:\d+\s+)?\d+(?:/\d+)?)\s*{_PULG}$")
# en una revisión leída con OCR se confunden I y 1, O y 0, l y 1, S y 5 («ABI» es «AB1»)
CONFUSION_OCR = str.maketrans({"I": "1", "L": "1", "O": "0", "S": "5"})
# un título profesional solo («ING.», «ARQ.»), sin el nombre que lo sigue, o una palabra suelta de un nombre leído a
# medias («DE» de «M. C. DE LEÓN»): no identifican a nadie
TITULO_PERSONA = r"(ING|ARQ|LIC|DR|DRA|SR|SRA|MR|MRS|MS|ENG|ENGR|TEC|TEC\.\s*ING)\.?"
NO_ES_NOMBRE = TITULO_PERSONA + r"|(DE|DEL|LA|LAS|LOS|EL|Y|E|OF|THE|AND)"


def _fraccion(texto):
    """«1 1/2» → 1.5; «3/4» → 0.75; «3» → 3.0; None si no es un número."""
    m = re.fullmatch(r"(?:(\d+)\s+)?(\d+)/(\d+)", (texto or "").strip())
    if m:
        return int(m.group(1) or 0) + int(m.group(2)) / int(m.group(3)) if int(m.group(3)) else None
    try:
        return float(texto)
    except (TypeError, ValueError):
        return None


def escala_numerica(texto):
    """Valor de una escala escrita: «1:20», «2:1», «1/2», «FULL SIZE» y las de pulgadas «3/4"=1'-0"», «1/2"=1"».
    None si no se reconoce."""
    v = normalizar(texto or "").strip()
    numerica = zonas.valor_escala(v.replace(" ", ""))
    if numerica:
        return numerica
    m = ESCALA_PIES.match(v)
    if m:
        papel, real = _fraccion(m.group(1)), int(m.group(2)) * 12 + (_fraccion(m.group(3)) or 0 if m.group(3) else 0)
        return papel / real if papel and real else None
    m = ESCALA_PULGADAS.match(v)
    if m:
        papel, real = _fraccion(m.group(1)), _fraccion(m.group(2))
        return papel / real if papel and real else None
    return None


def misma_revision(a, b, ocr=False):
    """Dos revisiones iguales («0» y «00», «B» y «b»). Leídas con OCR, también con las confusiones típicas («ABI» y «AB1»)."""
    a, b = normalizar(a or "").strip(" .").lstrip("0"), normalizar(b or "").strip(" .").lstrip("0")
    if a == b:
        return True
    return ocr and a.translate(CONFUSION_OCR) == b.translate(CONFUSION_OCR)


def _fila(grupo, dato, valor, lectura, comprobaciones, caja=None, estado=None, codigos=()):
    """comprobaciones: [(texto, estado)]; el estado del dato es el peor de sus comprobaciones."""
    if estado is None:
        estados = [e for _, e in comprobaciones]
        estado = next((e for e in ESTADOS if e in estados), "Correcto")
    return {"grupo": grupo, "dato": dato, "valor": valor or "", "lectura": lectura, "estado": estado,
            "comprobaciones": [{"texto": t, "estado": e} for t, e in comprobaciones], "caja": list(caja) if caja else None,
            "codigos": list(codigos)}


def _origen(hoja):
    if hoja.anotaciones:
        return "Inventor (.idw)"
    return "texto del PDF" if hoja.texto_vectorial else "OCR"


def _lectura(hoja, d):
    base = _origen(hoja)
    if d.get("origen") == "tabla de revisiones":
        return f"{base}; tomada de la fila más reciente de la tabla de revisiones (el cajetín no tiene casilla de revisión)"
    if d.get("firma"):
        return f"{base}; tinta de firma junto a la etiqueta «{d.get('etiqueta', '')}»"
    if d.get("sin_etiqueta"):
        return f"{base}; sin etiqueta (por su forma y posición en el cajetín)"
    return f"{base}; etiqueta «{d.get('etiqueta', '')}»"


def nombre_plausible(valor):
    """Un nombre de persona legible: «M. C. De León», «J.A.Pérez», «LUIS GÓMEZ». No «Oto», «Avita d'», «fihmeh»."""
    v = valor.strip()
    if not v or v.startswith("("):
        return True
    if re.search(r"[^A-Za-zÁÉÍÓÚÑáéíóúñü.,\s\-]", v):
        return False
    palabras = [p for p in re.split(r"[\s.,]+", v) if p]
    largas = [p for p in palabras if len(p) >= 3]
    return bool(largas) and (len(palabras) >= 2 or len(largas[0]) >= 5) and all(len(p) >= 2 or p.isupper() for p in palabras)


def orden_fechas(hoja):
    textos = [t.texto for t in hoja.textos]
    orden = fechas.orden_de(textos)
    if orden:
        return orden
    rotulos = " ".join(normalizar(x) for x in textos[:4000])
    return "MDA" if re.search(r"\bDRAWN\b.*\bCHECKED\b|\bDATE\s*:", rotulos) and not re.search(r"\bFECHA\b", rotulos) else "DMA"


# ------------------------------------------------------------------ fechas
def revisar_fechas(ctx, hoja, hoy=None):
    """Fechas del cajetín y de la tabla de revisiones. Devuelve (filas, problemas). Cada problema: (texto, gravedad, caja)
    con gravedad «Alta», «Media», «Baja» o «No verificable»."""
    hoy = hoy or dt.date.today()
    orden = orden_fechas(hoja)
    filas, problemas, leidas = [], [], []
    campo = hoja.datos_rotulo.get("fecha")
    original = None
    if campo is not None:
        valor = campo.get("valor", "")
        f = fechas.leer(valor, orden) if valor else None
        comp = []
        if not valor:
            comp.append(("el cajetín tiene la etiqueta «Fecha» pero no se leyó una fecha junto a ella", "Sin dato"))
            if not hoja.texto_vectorial:
                problemas.append(("La fecha del cajetín no se pudo leer (OCR).", "No verificable", campo.get("caja")))
        elif not f:
            comp.append((f"«{valor}» no tiene forma de fecha", "Revisar"))
            problemas.append((f"La fecha del cajetín «{valor}» no se reconoce como fecha.", "Media", campo.get("caja")))
        else:
            original = f
            comp += _comprobar_fecha(f, hoy, "del cajetín", problemas, campo.get("caja"))
            leidas.append(("cajetín", f, campo.get("caja")))
        filas.append(_fila("Fechas", "Fecha del cajetín", valor, _lectura(hoja, campo), comp, campo.get("caja"), codigos=["B-10"]))
    revisiones = sorted([r for r in hoja.revisiones], key=lambda r: orden_revision(r.get("revision", "")))
    previa = None
    for r in revisiones:
        texto = r.get("fecha") or ""
        f = fechas.leer(texto, orden) if texto else None
        if not f:  # la fecha puede venir en otra columna (encabezados «Rev. / Fecha» apilados)
            f = next((x for v in (r.get("descripcion", ""), r.get("revision", "")) for x in fechas.buscar(v, orden)), None)
            texto = f.texto if f else texto
        nombre = f"Fecha de la revisión {r.get('revision') or '?'}"
        comp = []
        if not f:
            comp.append(("sin fecha", "Sin dato"))
        else:
            comp += _comprobar_fecha(f, hoy, f"de la revisión {r.get('revision')}", problemas, r.get("caja"))
            leidas.append((f"revisión {r.get('revision')}", f, r.get("caja")))
            if f.fecha and original and original.fecha and f.fecha < original.fecha:
                comp.append((f"anterior a la fecha del cajetín ({original.corta()})", "Revisar"))
                problemas.append((f"La revisión {r.get('revision')} tiene fecha {f.corta()}, anterior a la fecha del cajetín "
                                  f"{original.corta()}.", "Baja", r.get("caja")))
            if f.fecha and previa and previa[1].fecha and f.fecha < previa[1].fecha:
                comp.append((f"anterior a la revisión {previa[0]} ({previa[1].corta()})", "Revisar"))
                problemas.append((f"La revisión {r.get('revision')} ({f.corta()}) tiene fecha anterior a la revisión {previa[0]} "
                                  f"({previa[1].corta()}): las fechas no siguen el orden de las revisiones.", "Media", r.get("caja")))
            if f.fecha:
                previa = (r.get("revision"), f)
        filas.append(_fila("Fechas", nombre, texto, f"{_origen(hoja)}; tabla de revisiones", comp, r.get("caja"), codigos=["B-10"]))
    estilos = {fechas.estilo(f) for _, f, _ in leidas if f.valida}
    if len(estilos) > 1:
        problemas.append((f"Fechas escritas con formatos distintos en la misma hoja: {', '.join(sorted(estilos))}.", "Baja",
                          None))
    return filas, problemas


def _comprobar_fecha(f, hoy, donde, problemas, caja):
    comp = []
    if f.corregida:
        comp.append((f"leída como «{f.texto}» y corregida a «{f.corregida}» (confusión de cifras y letras del OCR)", "Con dudas"))
    if not f.valida:
        comp.append((f.problema, "Revisar"))
        problemas.append((f"La fecha {donde} «{f.texto}» no es una fecha real: {f.problema}.", "Alta", caja))
        return comp
    comp.append((f"fecha real: {f.legible()}", "Correcto"))
    if f.fecha > hoy:
        comp.append((f"posterior a hoy ({hoy:%d-%m-%Y})", "Revisar"))
        problemas.append((f"La fecha {donde} {f.corta()} es posterior a la fecha del análisis.", "Media", caja))
    if f.ambigua:
        comp.append((f"«{f.texto}» puede leerse como día/mes o mes/día", "Con dudas"))
        problemas.append((f"La fecha {donde} «{f.texto}» es ambigua (día y mes pueden intercambiarse); los Anexos 32-33 escriben "
                          f"el mes en letras ({f.corta()}).", "Baja", caja))
    if f.anio_corto:
        comp.append(("año con dos cifras", "Con dudas"))
    if not f.dia:
        comp.append(("sin día (solo mes y año)", "Correcto"))
    comp.append((f"formato {f.formato}", "Correcto"))
    return comp


# ------------------------------------------------------------------ cajetín
def revisar_cajetin(ctx, hoja, patron_numero=""):
    """Campos del cajetín con sus comprobaciones. Devuelve (filas, problemas) con los problemas de coherencia (B-11)."""
    from . import reglas_dm  # evita la importación circular
    datos = hoja.datos_rotulo
    filas, problemas = [], []
    hoja_n = None
    # un dato que no se toma como del cajetín: leído fuera de él (una cota junto a él, «1/16»; la escala de una vista; una
    # palabra de una nota) o dentro pero a medias o en otro campo («ING.» sin el nombre, el título leído sobre las firmas)
    dudosos = {k: reglas_dm.motivo_dato_dudoso(hoja, k) for k in datos}
    m = re.match(r"(\d+)\s*(?:DE|/|OF)\s*(\d+)", normalizar((datos.get("hoja") or {}).get("valor", "")))
    if m and not dudosos.get("hoja"):
        hoja_n = (int(m.group(1)), int(m.group(2)))
    tabla_rev = next((t for t in hoja.tablas if t["tipo"] == "revisiones"), None)
    ultima = max((f.get("revision", "") for f in (tabla_rev or {}).get("filas", []) if f.get("revision")), key=orden_revision,
                 default="")
    for clave in ORDEN_CAMPOS:
        d = datos.get(clave)
        nombre = CAMPOS[clave]["nombre"] if clave in CAMPOS else clave
        if clave == "fecha":
            continue  # va en el grupo de fechas
        if not d:
            consecutivo = reglas_dm.consecutivo_hoja(hoja) if clave == "hoja" else ""
            if consecutivo:  # pie de plano de la Guía: el número de la hoja es el del plano (§5.1 y §B.6)
                filas.append(_fila("Cajetín", nombre, consecutivo, "consecutivo de hoja del número de plano",
                                   [("el cajetín no tiene casilla de hoja: la hoja es el consecutivo del número de plano "
                                     "(Guía §B.6); el total de hojas del juego no se indica (A-04)", "Correcto")],
                                   datos.get("numero_plano", {}).get("caja"), codigos=["B-03", "A-04"]))
            elif clave == "revision":
                filas.append(_revision_sin_casilla(ctx, hoja, nombre))
            elif clave in SIEMPRE:
                filas.append(_fila("Cajetín", nombre, "", "no se encontró la etiqueta ni el valor",
                                   [("no se encontró en el cajetín", "Sin dato")], hoja.rotulo, codigos=["B-03"]))
            continue
        valor = d.get("valor", "")
        comp = []
        caja = d.get("caja")
        if dudosos.get(clave):
            # el valor no se toma como dato del cajetín: no se compara con nada
            comp.append((f"{dudosos[clave]}: puede no ser el dato del cajetín", "Con dudas"))
        elif not valor:
            comp.append(("etiqueta sin valor", "Sin dato"))
        elif clave == "numero_plano":
            v = normalizar(valor).replace(" ", "")
            if patron_numero:
                ok = re.fullmatch(patron_numero, v)
                comp.append(("estructura raíz-consecutivo-disciplina-hoja de la Guía" if ok else
                             "no sigue la estructura de la Guía (ej. 4005-0040-M-0001)", "Correcto" if ok else "Revisar"))
            base = normalizar(ctx.doc.nombre.rsplit(".", 1)[0]).replace(" ", "")
            if len(ctx.doc.hojas) == 1:
                comp.append(("aparece en el nombre del archivo" if v in base else f"no aparece en el nombre del archivo «{ctx.doc.nombre}»",
                             "Correcto" if v in base else "Revisar"))
            g = re.fullmatch(GUIA_NUMERO, v)
            if g and hoja_n:
                ok = int(g.group(2)) == hoja_n[0]
                comp.append((f"el consecutivo de hoja {g.group(2)} coincide con la hoja {hoja_n[0]}" if ok else
                             f"el consecutivo de hoja {g.group(2)} no coincide con la hoja {hoja_n[0]} de {hoja_n[1]}",
                             "Correcto" if ok else "Revisar"))
                if not ok:
                    problemas.append((f"El número {valor} termina en la hoja {g.group(2)}, pero el cajetín indica hoja {hoja_n[0]} de "
                                      f"{hoja_n[1]} (Guía §B.6: el consecutivo identifica la hoja de la disciplina; confirme si "
                                      f"«Hoja n de N» cuenta las mismas hojas).", "Baja", caja))
            # el número de las otras hojas, si es del cajetín (no el de una nota que remite a otro plano)
            otros = {reglas_dm.dato_cajetin(h, "numero_plano").get("valor") for h in ctx.doc.hojas if h is not hoja}
            otros.discard(None)
            otros.discard("")
            g_otros = [x for x in otros if re.fullmatch(GUIA_NUMERO, normalizar(x).replace(" ", ""))]
            if g and g_otros and any(normalizar(x).rsplit("-", 1)[0].replace(" ", "") != v.rsplit("-", 1)[0] for x in g_otros):
                comp.append(("la raíz del número cambia entre hojas del mismo archivo", "Revisar"))
        elif clave == "titulo":
            lineas = [x for x in valor.split(" / ") if x.strip()]
            comp.append((f"{len(lineas)} línea(s)", "Correcto"))
            if not hoja.texto_vectorial:
                from .ortografia import calidad
                if calidad([valor]) < 0.5 * len(re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñ]{3,}", valor)):
                    comp.append(("palabras poco reconocibles: la lectura del OCR puede tener errores", "Con dudas"))
        elif clave == "escala":
            v = normalizar(valor)
            numerica = escala_numerica(valor)
            if numerica:
                comp.append((f"escala {valor}", "Correcto"))
            elif re.match(ESCALA_TEXTO, v):
                # «Indicada» remite a la escala de cada vista; «N/A» o «Sin escala», a una hoja que no se dibuja a escala
                sin = re.match(r"^(SIN\s+ESCALA|S\s*/\s*E|N\.?T\.?S\.?|NOT\s+TO\s+SCALE|NONE|N\s*/\s*A|NO\s+APLICA|NOT\s+APPLICABLE)$", v)
                comp.append((f"«{valor}»: la hoja no se dibuja a escala" if sin else f"«{valor}»: escala indicada en cada vista",
                             "Correcto"))
            else:
                comp.append((f"«{valor}» no es una escala reconocible", "Revisar"))
                problemas.append((f"La escala del cajetín «{valor}» no tiene un formato reconocible (1:20, 2:1, Indicada).", "Baja", caja))
            escalas = {round(e, 4) for _, e in reglas_dm._escalas_vistas(hoja)}
            if numerica and len(escalas) > 1:
                comp.append((f"las vistas usan {len(escalas)} escalas: debería decir «Indicada» (D-04)", "Revisar"))
            elif numerica and len(escalas) == 1 and abs(next(iter(escalas)) - numerica) > 0.004 * numerica:
                comp.append((f"la vista usa {reglas_dm.escala_texto(next(iter(escalas)))} (D-04)", "Revisar"))
        elif clave == "hoja":
            if not hoja_n:
                comp.append((f"«{valor}» no indica el total de hojas (n de N)", "Revisar"))
            else:
                n, total = hoja_n
                comp.append((f"hoja {n} de {total}", "Correcto" if 0 < n <= total else "Revisar"))
                if len(ctx.doc.hojas) > 1 and total != len(ctx.doc.hojas):
                    comp.append((f"el archivo tiene {len(ctx.doc.hojas)} hojas (A-04)", "Revisar"))
        elif clave == "tamano":
            medido, declarado = reglas_dm.formato_de(hoja), reglas_dm.formato_declarado(hoja)
            copia = reglas_dm.escala_copia(hoja)
            if not declarado:
                comp.append((f"«{valor}» no es un formato conocido", "Con dudas"))
            elif not medido:
                comp.append(("no se conoce el tamaño real de la hoja para compararlo", "Correcto"))
            elif medido == declarado:
                comp.append((f"coincide con la hoja medida ({medido})", "Correcto"))
            elif copia:
                comp.append((f"la hoja mide {medido}: copia a escala (factor {copia[1]:.2f}) del {declarado}", "Correcto"))
            else:
                # más chica en los dos lados: el plano se imprimió reducido en otra hoja («SIZE B» en una hoja carta)
                a, b = sorted(reglas_dm.FORMATOS[declarado])
                reducida = all(x < y - 6 for x, y in zip(sorted((hoja.ancho_mm, hoja.alto_mm)), (a, b)))
                nota = f": parece una copia reducida del {declarado} impresa en otro formato" if reducida else ""
                comp.append((f"la hoja mide {hoja.ancho_mm:.0f} × {hoja.alto_mm:.0f} mm ({medido}){nota}", "Revisar"))
                problemas.append((f"El cajetín declara {valor}, pero la hoja mide {hoja.ancho_mm:.0f} × {hoja.alto_mm:.0f} mm ({medido})"
                                  + (f"{nota}; las medidas sobre la hoja no están a la escala del plano." if reducida else "."),
                                  "Media", caja))
        elif clave == "revision":
            v = normalizar(valor).strip(" .")
            ocr = not hoja.texto_vectorial
            if d.get("origen") == "tabla de revisiones":
                # sin casilla de revisión en el cajetín, la revisión vigente se toma de la tabla: coincide por construcción
                comp.append((f"el cajetín no tiene casilla de revisión: es la fila más reciente de la tabla ({valor})", "Correcto"))
            elif ultima:
                igual = misma_revision(v, ultima)
                parecida = not igual and misma_revision(v, ultima, ocr)
                comp.append((f"coincide con la última revisión de la tabla ({ultima})" if igual else
                             f"la tabla de revisiones termina en «{ultima}»: igual salvo una confusión de letras y cifras del OCR"
                             if parecida else f"la tabla de revisiones termina en {ultima}",
                             "Correcto" if igual else "Con dudas" if parecida else "Revisar"))
                if not igual and not parecida:
                    problemas.append((f"El cajetín indica revisión {valor} y la última de la tabla de revisiones es {ultima}.",
                                      "Media", caja))
            en_nombre = reglas_dm.revision_en_nombre(ctx.doc.nombre)
            if en_nombre:
                ok = misma_revision(en_nombre, v, ocr)
                comp.append((f"el nombre del archivo indica revisión {en_nombre}", "Correcto" if ok else "Revisar"))
        elif clave in PERSONAS:
            if d.get("firma"):
                comp.append(("firma manuscrita detectada; el nombre no se lee con OCR", "Correcto"))
            elif re.fullmatch(NO_ES_NOMBRE, normalizar(valor).strip()):
                # «ING.» de «ING. JUAN A. PÉREZ» o «DE» de «M. C. DE LEÓN»: la lectura se quedó a medias
                comp.append((f"«{valor}» no es un nombre (un título o una palabra suelta): la lectura del nombre está incompleta",
                             "Con dudas"))
            elif not hoja.texto_vectorial and not nombre_plausible(valor):
                comp.append((f"«{valor}» no parece un nombre completo: puede ser una firma o una lectura parcial del OCR", "Con dudas"))
            else:
                comp.append(("nombre legible", "Correcto"))
        else:
            comp.append(("leído", "Correcto"))
        filas.append(_fila("Cajetín", nombre, valor, _lectura(hoja, d), comp, caja, codigos=["B-03", "B-11"]))
    if misma_persona(datos):
        for f in filas:
            if f["dato"] in ("Dibujado por", "Verificado por"):
                f["comprobaciones"].append({"texto": "la misma persona dibujó y verificó (N-04)", "estado": "Revisar"})
                f["estado"] = "Revisar"
    return filas, problemas


def _revision_sin_casilla(ctx, hoja, nombre):
    """Fila «Revisión» de una hoja sin revisión leída (ni casilla REV. con valor ni filas en la tabla): siempre se lista,
    para que se vea si la tabla está vacía (el plano no escribe revisión) o si no se encontró dónde va."""
    from . import reglas_dm  # evita la importación circular
    espacio = hoja.espacio_revisiones or {}
    en_nombre = reglas_dm.revision_en_nombre(ctx.doc.nombre)
    if espacio.get("estado") == "con revisiones":  # filas leídas cuya revisión no tiene forma de código («A-1» o vacía)
        comp = [(f"la tabla de revisiones tiene {espacio.get('filas')} fila(s), pero su revisión no se pudo tomar como la "
                 "vigente: confírmela en el plano", "Con dudas")]
        lectura = f"{_origen(hoja)}; tabla de revisiones"
    elif espacio.get("tabla"):
        comp = [("la tabla de revisiones está ubicada y vacía: el plano no escribe una revisión (emisión inicial, por "
                 "inferencia)", "Correcto")]
        lectura = f"{_origen(hoja)}; tabla de revisiones sin filas"
    elif espacio.get("casilla"):
        comp = [("la casilla REV. del cajetín está vacía", "Sin dato")]
        lectura = f"{_origen(hoja)}; casilla REV. sin valor"
    else:
        comp = [("no se encontró la casilla REV. del cajetín ni la tabla de revisiones", "Sin dato")]
        lectura = "no se encontró dónde va la revisión"
    if en_nombre:
        comp.append((f"el nombre del archivo indica revisión {en_nombre}, que el plano no registra", "Revisar"))
    return _fila("Cajetín", nombre, "", lectura, comp, espacio.get("caja") or hoja.rotulo, codigos=["B-03", "L-01"])


def revisar_espacio_revisiones(hoja):
    """Fila «Tabla de revisiones»: dónde está el espacio de las revisiones y qué dice (revisiones.ubicar)."""
    espacio = hoja.espacio_revisiones or {}
    if not espacio:
        return []
    estado = espacio.get("estado")
    if estado == "con revisiones":
        valor = f"{espacio['filas']} revisión(es); vigente {espacio['vigente']}"
        comp = [(espacio["texto"], "Correcto")]
    elif estado == "tabla vacía":
        valor = "ubicada, sin revisiones registradas"
        comp = [(espacio["texto"], "Correcto")]
    elif estado == "solo casilla":
        valor = f"no tiene; revisión {espacio['vigente']} en la casilla REV." if espacio.get("vigente") else "no tiene"
        comp = [("el plano no tiene tabla de revisiones: la revisión está solo en la casilla REV. del cajetín (B-07)", "Revisar")]
    else:
        valor = ""
        comp = [("no se encontró la tabla de revisiones ni la casilla REV. del cajetín", "Sin dato")]
    if espacio.get("columnas"):
        comp.append((f"columnas: {', '.join(espacio['columnas'])}", "Correcto"))
    fila = _fila("Revisiones", "Tabla de revisiones", valor, f"{_origen(hoja)}; encabezado y líneas de la tabla",
                 comp, espacio.get("caja_tabla") or espacio.get("caja") or hoja.rotulo, codigos=["B-07", "L-01"])
    # el valor describe la tabla («ubicada, sin revisiones registradas»): lo impreso que el OCR puede confirmar son los
    # encabezados de sus columnas (contraste.anotar_datos los compara palabra por palabra, en cualquier orden)
    fila["impreso"] = " ".join(espacio.get("columnas") or []).replace(" / ", " ")  # «Rev. / Fecha»: dos rótulos apilados
    return [fila]


def personas(datos, clave):
    """Nombres de un campo de persona del cajetín: todos los de sus rótulos («valores», dos «CHECKED») o el valor. Una
    firma sin nombre impreso no identifica a nadie."""
    d = datos.get(clave) or {}
    nombres = d.get("valores") or ([d["valor"]] if d.get("valor") else [])
    # un título suelto («ING.») es una lectura incompleta del nombre: no identifica a nadie
    return [x for x in nombres if x and not x.strip().startswith("(") and not re.fullmatch(NO_ES_NOMBRE, normalizar(x).strip())]


def _clave_persona(nombre):
    return re.sub(r"[^A-Z]", "", normalizar(nombre or ""))


def misma_persona(datos):
    """Nombre de quien dibujó y también verificó (o revisó, si no hay verificador), o ""."""
    dibujantes = {_clave_persona(x): x for x in personas(datos, "dibujado")}
    verificadores = personas(datos, "verificado") or personas(datos, "revisado")
    return next((dibujantes[_clave_persona(x)] for x in verificadores if _clave_persona(x) in dibujantes and _clave_persona(x)), "")


# ------------------------------------------------------------------ tolerancia general
def revisar_tolerancia(hoja):
    t = hoja.tolerancias or {}
    if not t:
        return [], []
    comp, problemas = [], []
    if t.get("iso2768") or "2768" in t.get("texto", ""):
        clase = (t.get("iso2768") or "").upper()
        if not clase:
            comp.append(("no se leyó la clase de tolerancia (f, m, c, v y H, K, L)", "Con dudas" if not hoja.texto_vectorial else "Revisar"))
        elif re.fullmatch(CLASES_2768, clase):
            comp.append((f"ISO 2768-{clase.lower()[0]}{clase[1:].upper()}: clase válida", "Correcto"))
        else:
            comp.append((f"«{clase}» no es una clase de ISO 2768", "Revisar"))
            problemas.append((f"La tolerancia general «{t.get('texto')}» no indica una clase válida de ISO 2768 (f, m, c o v; H, K o L).",
                              "Media", t.get("caja")))
    decimales = t.get("decimales") or {}
    if decimales:
        valores = []
        for n, v in sorted(decimales.items()):
            try:
                valores.append((n, float(v)))
            except ValueError:
                pass
        mal = [(a, b) for a, b in zip(valores, valores[1:]) if b[1] > a[1]]
        if mal:
            (n1, v1), (n2, v2) = mal[0]
            comp.append((f"{n2} decimales (±{v2:g}) tiene más tolerancia que {n1} (±{v1:g})", "Revisar"))
            problemas.append((f"Bloque de tolerancias: {n2} decimales ±{v2:g} es más holgada que {n1} decimal(es) ±{v1:g}; "
                              f"más decimales indican más precisión.", "Media", t.get("caja")))
        else:
            comp.append(("las tolerancias se estrechan con los decimales: " +
                         ", ".join(f"{n} dec. ±{v:g}" for n, v in valores), "Correcto"))
    if t.get("fracciones"):
        comp.append((f"fracciones ±{t['fracciones']}", "Correcto"))
    if t.get("angulos"):
        comp.append((f"ángulos ±{t['angulos']}", "Correcto"))
    if not comp:
        comp.append(("bloque de tolerancias leído", "Correcto"))
    return [_fila("Tolerancia general", "Tolerancia general", t.get("texto", "")[:120], _origen(hoja), comp, t.get("caja"),
                  codigos=["B-04", "B-11"])], problemas


# ------------------------------------------------------------------ cotas
def revisar_cotas(ctx, hoja):
    unidades = ctx.unidades.get(hoja.numero)
    filas = []
    for c in hoja.cotas:
        if c.get("fuera"):
            continue
        comp = lectura_cotas.revisar(c, unidades)
        if c.get("corregida"):
            comp.append(("Lectura", "Con dudas", "símbolo corregido de la lectura del OCR (⌀ o °)", ""))
        elif not hoja.texto_vectorial and len(c["valor"].strip()) == 1:
            comp.append(("Lectura", "Con dudas", "un solo carácter leído con OCR: puede ser parte del dibujo (una tuerca se lee «8»)", ""))
        elif not hoja.texto_vectorial:
            comp.append(("Lectura", "Correcto", "leída con OCR", ""))
        g = c.get("geometria") or {}
        if g.get("estado") == "no_medible" and hoja.anotaciones:
            comp.append(("Dibujo", "No verificable", f"no se compara con lo dibujado: {g.get('motivo', '')}", "E-14"))
        estado = next((e for e in ("Revisar", "Con dudas", "Correcto") if any(x[1] == e for x in comp)), "Sin comprobaciones")
        filas.append({"cota": c["texto"], "tipo": lectura_cotas.NOMBRES_TIPO.get(c["tipo"], c["tipo"]), "estado": estado,
                      "comprobaciones": [{"nombre": n, "estado": e, "texto": t, "codigo": k} for n, e, t, k in comp],
                      "caja": list(c["caja"]) if c.get("caja") else None,
                      "dibujo": g.get("estado", ""), "tolerancia": f"{c['tol_sup']}/{c['tol_inf']}" if c["tol_inf"] else c["tol_sup"]})
    return filas


def de_hoja(ctx, hoja, patron_numero=""):
    """Datos verificados de la hoja (se guardan con el análisis y se muestran en la aplicación y los informes)."""
    f_caj, _ = revisar_cajetin(ctx, hoja, patron_numero)
    f_fec, _ = revisar_fechas(ctx, hoja)
    f_tol, _ = revisar_tolerancia(hoja)
    f_rev = revisar_espacio_revisiones(hoja)
    return {"datos": f_caj + f_rev + f_fec + f_tol, "cotas": revisar_cotas(ctx, hoja), "orden_fechas": orden_fechas(hoja)}
