"""Plano de referencia de la aplicación e información general de un plano.

Por indicación del usuario (2026-12-03), todos los análisis toman como base y ejemplo el plano «25119 - Yoke Panquiaco 2»
(Inventor 2025, cajetín «Canal de Panamá», hojas ANSI B): es el formato vigente con que se compara cada hoja (punto B-09,
reglas_dm.v_plano_modelo). El plano modelo aporta la forma de la hoja y del cajetín, no sus valores: sus casillas de
escala, fecha y verificado están en blanco, y eso lo siguen señalando B-03 y D-04. Tampoco trae casilla de número de
plano; la Guía lo exige igual (A-03), así que el número no entra en la comparación con el modelo.

Los nombres de cada dato del cajetín van en español y en inglés («Dibujado por / Drawn by»): los planos de la ACP vienen
en los dos idiomas y la aplicación lee los rótulos de ambos (extraccion.CAMPOS: «DIBUJADO» y «DRAWN», «APROBADO» y
«APPROVED»…).

informacion_general() arma, con lo guardado de un análisis, el resumen del plano: identificación, responsables (quién
dibujó, diseñó, verificó, revisó, presentó y aprobó, el sello y si está firmado), contenido y resultado de la revisión.
Funciona también con análisis anteriores; lo que esas versiones no guardaban (sello, cargos, peso) aparece al reanalizar.
"""
from __future__ import annotations

import re
from collections import OrderedDict

PLANO_MODELO = "25119 - Yoke Panquiaco 2"
FORMATO_MODELO = "Inventor 2025, cajetín «Canal de Panamá», hoja ANSI B"

# nombre en español → en inglés de cada dato del cajetín y de la verificación
INGLES = {
    "Número de plano": "Drawing No.", "Título del plano": "Title", "Título": "Title", "Proyecto": "Project",
    "Escala": "Scale", "Fecha": "Date", "Fecha del cajetín": "Title block date", "Hoja": "Sheet",
    "Tamaño de hoja": "Sheet size", "Revisión": "Revision", "Dibujado por": "Drawn by", "Diseñado por": "Designed by",
    "Verificado por": "Checked by", "Revisado por": "Reviewed by", "Presentado por": "Submitted by",
    "Aprobado por": "Approved by", "Tabla de revisiones": "Revision block", "Tolerancia general": "General tolerance",
    "Firma": "Signature", "Sello de idoneidad": "Professional seal",
}
# responsables del cajetín, en el orden del plano modelo
RESPONSABLES = [("dibujado", "Dibujado por", "Drawn by"), ("disenado", "Diseñado por", "Designed by"),
                ("verificado", "Verificado por", "Checked by"), ("revisado", "Revisado por", "Reviewed by"),
                ("presentado", "Presentado por", "Submitted by"), ("aprobado", "Aprobado por", "Approved by")]


def bilingue(nombre):
    """«Dibujado por» → «Dibujado por / Drawn by»; un nombre sin traducción queda igual («Fecha de revisión 2»)."""
    if not nombre:
        return nombre
    en = INGLES.get(nombre)
    if not en:  # «Fecha de la revisión B», «Revisión 2»: la primera palabra
        m = re.match(r"^(Fecha|Revisión|Hoja)\b(.*)$", nombre)
        return f"{nombre} / {INGLES[m.group(1)]}{m.group(2)}" if m else nombre
    return f"{nombre} / {en}"


# Elementos de la hoja del plano modelo (lo que trae cada hoja del 25119), con su nombre en los dos idiomas. «clave» la
# usa reglas_dm.v_plano_modelo para ver si la hoja lo tiene; «ejemplo» es lo que dice el plano modelo.
ELEMENTOS_MODELO = [
    ("titulo", "Título del plano (equipo, pieza y contenido de la hoja)", "Drawing title (equipment, part and sheet content)",
     "Aparejo de Compuertas K 32 / Nuevo Yoke 250 Ton / Ensamble General"),
    ("encabezado", "Encabezado de la ACP en el cajetín", "Panama Canal Authority heading",
     "AUTORIDAD DEL CANAL DE PANAMÁ / VICEPRESIDENCIA DE INFRAESTRUCTURA E INGENIERÍA / DIVISIÓN DE INGENIERÍA"),
    ("dibujado", "Casilla Dibujado", "Drawn by box", "Dibujado: Edgar Vásquez"),
    ("disenado", "Casilla Diseñado", "Designed by box", "Diseñado: Edgar Vásquez"),
    ("verificado", "Casilla Verificado", "Checked by box", "Verificado"),
    ("escala", "Casilla Escala", "Scale box", "Escala"),
    ("tolerancia", "Tolerancia general en el cajetín", "General tolerance in the title block", "Gen. ISO 2768: -mK"),
    ("fecha", "Casilla Fecha", "Date box", "Fecha"),
    ("hoja", "Hoja «n de N»", "Sheet «n of N»", "1 de 2"),
    ("tamano", "Casilla Tamaño", "Size box", "Tamaño: B"),
    ("revisado", "Revisado (nombre y cargo)", "Reviewed by (name and title)", "Revisado: Ing. Carlos Jaen"),
    ("presentado", "Presentado (nombre y cargo)", "Submitted by (name and title)", "Presentado: Ing. E. Barahona"),
    ("aprobado", "Aprobado (nombre y cargo)", "Approved by (name and title)", "Aprobado: Ing. Raúl R. Rojas"),
    ("tabla_revisiones", "Tabla de revisiones (Rev., Fecha, Descripción, Dis./Ver., Pres./Aprob.)",
     "Revision block (Rev., Date, Description, Drawn/Checked, Submitted/Approved)", "Rev. / Fecha · Descripción · Dis. / Ver. · Pres. / Aprob."),
    ("proyeccion", "Símbolo de proyección en tercer ángulo", "Third-angle projection symbol", "en el cajetín"),
    ("notas", "Bloque «Notas Generales» numerado", "Numbered «General Notes» block", "Notas Generales 1 a 6"),
    ("lista_partes", "Lista de partes con ITEM, CANTIDAD, PARTE, MATERIAL y DESCRIPCIÓN (si la hoja la lleva)",
     "Parts list with ITEM, QTY, PART, MATERIAL and DESCRIPTION (when the sheet has one)", "LISTA DE PARTES, 4 ítems"),
]
COLUMNAS_LISTA_MODELO = ("item", "cantidad", "parte", "material", "descripcion")


# ------------------------------------------------------------------ prácticas del plano modelo
# Lo que el plano modelo hace no es un error (indicación del usuario, 2026-12-03: «básate como prioridad en el panquiaco»;
# «el tema de las pulgadas, que permita colocarlas sin verlo como algo malo»). Un «Hallazgo» de estos puntos que solo
# señala esa práctica queda «No aplica», con lo observado y el motivo: la lista de hallazgos muestra solo errores.
# (código, texto que lleva la evidencia del hallazgo, motivo)
PRACTICAS_MODELO = [
    ("E-02", "Plano en pulgadas", "las pulgadas se aceptan, como en el plano modelo"),
    ("D-03", "Escalas que no son de ingeniero mecánico", "el plano modelo usa escalas 1:2, 1:10, 1:12, 1:14, 1:18 y 1/8"),
    ("I-07", "Fuentes distintas de", "el plano modelo usa Calibri, Tahoma e ISOCPEUR"),
    ("B-02", "El marco no tiene cuadrícula de zonas", "el plano modelo no lleva cuadrícula de zonas"),
    ("H-08", "numerada de arriba hacia abajo", "el plano modelo numera la lista de partes de arriba hacia abajo"),
    ("C-07", "Isométrico(s) con escala", "la vista 3D del plano modelo lleva escala"),
    ("F-03", "El plano no declara la norma de acotación", "el plano modelo no declara la edición de ASME Y14.5"),
    ("J-01", "El ensamble no incluye el procedimiento de preparación", "el plano modelo no lleva notas de pintura"),
    ("B-01", "la Guía indica", "el tamaño de hoja no es un error: el plano modelo es ANSI B y la Guía deja el formato pendiente "
                               "(conflicto C-01)"),
]


def aceptar_practicas_del_modelo(resultados):
    """Pasa a «No aplica» los hallazgos que solo señalan una práctica del plano modelo (PRACTICAS_MODELO). Cambia los
    objetos Hallazgo en su lugar y devuelve cuántos cambió."""
    cambiados = 0
    for r in resultados:
        if r.resultado != "Hallazgo":
            continue
        motivo = next((m for c, inicio, m in PRACTICAS_MODELO if r.criterio_codigo == c and inicio in (r.evidencia or "")),
                      None)
        if motivo:
            r.resultado = "No aplica"
            r.evidencia = f"Práctica del plano modelo {PLANO_MODELO}: {motivo}. Lo observado: {r.evidencia}"
            r.recomendacion = ""
            cambiados += 1
    return cambiados


# ------------------------------------------------------------------ información general
TIPOS = {"E": "Ensamble / mecanismo (Assembly)", "P": "Partes (Parts / details)", "H": "Hidráulico / neumático (Hydraulic)",
         "L": "Lista de planos y notas (Drawing list)"}
NORMAS = re.compile(r"\b(ISO\s*\d{3,5}(?:-\d+)?|ASTM\s*[A-Z]\s?\d+[A-Z]?|AWS\s*[A-Z]\d+(?:\.\d+)?|ASME\s*[A-Z]{0,2}\s?\d+(?:\.\d+)?[A-Z]?"
                    r"|ANSI\s*[A-Z]{0,2}\s?\d+(?:\.\d+)?|AISI\s*\d{3,4}|SAE\s*J?\d{3,4}|DIN\s*\d{2,5}|API\s*\d{2,4}|NEMA\s*[A-Z0-9-]+)\b",
                    re.I)
PESO = re.compile(r"\b(PESO(?:\s+(?:ESTIMADO|APROXIMADO|APROX\.?))?|(?:ESTIMATED\s+|APPROX\.?\s+)?WEIGHT)\s*:?\s*"
                  r"(\d[\d.,]*\s*(?:LBS?|KG|KGS|TON|T)\b\.?)", re.I)


EN_BLANCO, SIN_CASILLA = "en blanco / blank", "no tiene casilla / no box"


def _formato(d):
    """«B = ANSI B (Tabloide), la hoja mide 432 × 279 mm»: lo declarado en el cajetín y el formato de la medida."""
    from .criterios import FORMATOS
    medida = d.get("tamano") or ""
    m = re.match(r"(\d+)\D+(\d+)", medida)
    nombre = ""
    if m:
        lados = sorted((int(m.group(1)), int(m.group(2))))
        nombre = next((n for n, (a, b) in FORMATOS.items() if abs(lados[0] - a) <= 6 and abs(lados[1] - b) <= 6), "")
    declarado = (d.get("campos") or {}).get("tamano") or "sin declarar / not stated"
    return f"{declarado} (la hoja mide {medida}{', ' + nombre if nombre else ''})" if medida else declarado


def _unicos(valores):
    return list(OrderedDict.fromkeys(v for v in valores if v))


def _por_hoja(hojas, valores):
    """Un valor si todas las hojas dicen lo mismo; si no, «Hoja 1: …; Hoja 2: …»."""
    if len(set(valores)) <= 1:
        return valores[0] if valores else ""
    return "; ".join(f"Hoja {n}: {v or '—'}" for n, v in zip(hojas, valores))


def _textos(d):
    """Textos guardados de una hoja donde se citan normas, materiales y pesos: notas, tablas, tolerancia y vistas."""
    salida = [i.get("texto", "") for n in d.get("notas") or [] for i in n.get("items", [])]
    salida += [s.get("texto", "") for n in d.get("notas") or [] for i in n.get("items", []) for s in i.get("subnotas", [])]
    salida += [str(v) for t in d.get("tablas") or [] for f in t.get("filas", []) for k, v in f.items() if not str(k).startswith("_")]
    salida += [(d.get("tolerancias") or {}).get("texto", "")]
    salida += [f"{v.get('rotulo') or ''} {v.get('leyenda') or ''}" for v in d.get("vistas") or []]
    salida += list(d.get("pesos") or [])
    return [x for x in salida if x]


def _persona(d, clave):
    """(valor, estado) de un responsable en una hoja: el nombre, «(firma)», «en blanco» (la casilla está) o «no tiene
    casilla»."""
    c = (d.get("cajetin") or {}).get(clave) or {}
    valor = (d.get("campos") or {}).get(clave) or c.get("valor") or ""
    cargo = (d.get("cargos") or {}).get(clave) or ""
    if valor:
        return valor + (f" ({cargo})" if cargo else "") + (" (firma)" if c.get("firma") and "firma" not in valor.lower() else "")
    if c.get("etiqueta") or c.get("caja"):
        return EN_BLANCO
    return SIN_CASILLA


def _sello(d, hallazgos_hoja):
    """(texto del sello, firmado) de una hoja: lo guardado (2.7.4) o, en análisis anteriores, lo que cita B-08."""
    b08 = next((h for h in hallazgos_hoja if h["criterio_codigo"] == "B-08"), None)
    texto = (d.get("sello") or {}).get("texto") or ""
    if not texto and b08:
        m = re.search(r"Recuadro del sello de idoneidad: «(.+?)»", b08.get("evidencia") or "")
        texto = m.group(1) if m else ""
    if not b08:
        firmado = ""
    elif b08["resultado"] == "Cumple":
        firmado = "sí (hay tinta de firma o sello) / yes"
    elif b08["resultado"] == "Hallazgo":
        firmado = "no / no (el espacio de la firma está vacío)" if "vacío" in (b08.get("evidencia") or "") else "no / no"
    elif b08["resultado"] == "No verificable":
        firmado = "no se pudo comprobar / not verified" if texto else "sin sello ubicado / no seal found"
    else:
        firmado = ""
    return texto, firmado


def informacion_general(a, hallazgos):
    """[(grupo, dato en español, dato en inglés, valor)] con el resumen del plano analizado."""
    filas = []

    def fila(grupo, es, en, valor):
        filas.append((grupo, es, en, valor if valor not in (None, "") else "—"))

    datos = {str(k): v for k, v in (a.get("datos_rotulo") or {}).items() if str(k).isdigit()}
    hojas = sorted(datos, key=int)
    if a.get("tipo") == "juego" or not hojas:
        fila("Plano", "Archivo", "File", a.get("archivo_nombre"))
        fila("Plano", "Análisis", "Review", "Juego de planos: vea la información general de cada plano." if a.get("tipo") == "juego"
             else "Sin datos leídos.")
        return filas
    ds = [datos[n] for n in hojas]
    por_hoja = {n: [h for h in hallazgos if str(h.get("hoja")) == n] for n in hojas}

    def campo(d, k):
        return (d.get("campos") or {}).get(k) or ""

    g = "Plano / Drawing"
    fila(g, "Archivo", "File", a.get("archivo_nombre"))
    fila(g, "Número de plano", "Drawing No.", a.get("numero_plano") or _unicos(campo(d, "numero_plano") for d in ds) and
         ", ".join(_unicos(campo(d, "numero_plano") for d in ds)) or "no escrito en el plano / not written on the drawing")
    titulos = [campo(d, "titulo") for d in ds]
    fila(g, "Título", "Title", _por_hoja(hojas, titulos))
    renglones = [t.split(" / ") for t in titulos if t]
    equipo = _unicos(campo(d, "proyecto") for d in ds) or _unicos(r[0] for r in renglones if len(r) >= 3)
    fila(g, "Equipo o proyecto", "Equipment or project", ", ".join(equipo))
    fila(g, "Hojas", "Sheets", f"{len(hojas)} ({', '.join(campo(d, 'hoja') or '—' for d in ds)})")
    fila(g, "Tipo de plano", "Drawing type", _por_hoja(hojas, [TIPOS.get(d.get("tipo_plano"), d.get("tipo_plano") or "") for d in ds]))
    fila(g, "Formato de hoja", "Sheet size", _por_hoja(hojas, [_formato(d) for d in ds]))
    unidades = {"in": "pulgadas / inches", "mm": "milímetros / millimeters"}
    fila(g, "Unidades", "Units", _por_hoja(hojas, [unidades.get(d.get("unidades"), "no determinadas / not determined") for d in ds]))
    escalas_vistas = _unicos(v.get("escala_texto") or "" for d in ds for v in d.get("vistas") or [] if not v.get("fuera"))
    fila(g, "Escala del cajetín", "Title block scale", _por_hoja(hojas, [campo(d, "escala") or "en blanco / blank" for d in ds]))
    fila(g, "Escalas de las vistas", "View scales", ", ".join(escalas_vistas))
    fila(g, "Tolerancia general", "General tolerance", _por_hoja(hojas, [(d.get("tolerancias") or {}).get("texto") or "" for d in ds]))
    fila(g, "Fecha", "Date", _por_hoja(hojas, [campo(d, "fecha") or "en blanco / blank" for d in ds]))
    revs = []
    for d in ds:
        e = d.get("espacio_revisiones") or {}
        revs.append(e.get("vigente") or {"tabla vacía": "sin revisiones registradas (emisión inicial) / no revisions recorded",
                                          "no encontrado": "sin tabla de revisiones / no revision block"}.get(e.get("estado"), campo(d, "revision")))
    fila(g, "Revisión vigente", "Current revision", _por_hoja(hojas, revs))

    g = "Responsables / Responsible persons"
    for clave, es, en in RESPONSABLES:
        fila(g, es, en, _por_hoja(hojas, [_persona(d, clave) for d in ds]))
    sellos = [_sello(d, por_hoja[n]) for n, d in zip(hojas, ds)]
    fila(g, "Sello de idoneidad", "Professional seal", _por_hoja(hojas, [s[0] or "sin sello / no seal" for s in sellos]))
    fila(g, "Firmado", "Signed", _por_hoja(hojas, [s[1] for s in sellos]))

    g = "Contenido / Content"
    items = []
    for d in ds:
        for t in d.get("tablas") or []:
            if t.get("tipo") == "lista_partes":
                for f in t.get("filas", []):
                    texto = f"{f.get('item', '')} {f.get('parte') or f.get('descripcion') or ''}".strip()
                    items.append(texto + (f" ×{f['cantidad']}" if f.get("cantidad") else ""))
    items = _unicos(items)
    fila(g, "Lista de partes", "Parts list", f"{len(items)} ítem(s): " + "; ".join(items) if items else "sin lista de partes / none")
    materiales = _unicos(f.get("material") or "" for d in ds for t in d.get("tablas") or [] if t.get("tipo") == "lista_partes"
                         for f in t.get("filas", []))
    fila(g, "Materiales", "Materials", ", ".join(materiales))
    pesos = _unicos(m.group(0).strip() for d in ds for x in _textos(d) for m in PESO.finditer(x))
    fila(g, "Peso", "Weight", ", ".join(pesos) or "no escrito / not written")
    fila(g, "Vistas", "Views", _por_hoja(hojas, [str(len([v for v in d.get("vistas") or [] if not v.get("fuera")])) for d in ds]))
    cotas = []
    for d in ds:
        vc = (d.get("verificacion") or {}).get("cotas") or []
        con_tol = sum(1 for c in vc if c.get("tolerancia"))
        n = len(vc) if vc else d.get("cotas") or 0
        cotas.append(f"{n}" + (f" ({con_tol} con tolerancia propia)" if con_tol else ""))
    fila(g, "Cotas", "Dimensions", _por_hoja(hojas, cotas))
    fila(g, "Soldaduras", "Welds", _por_hoja(hojas, [str((d.get("simbolos") or {}).get("soldadura", 0)) for d in ds]))
    fila(g, "Notas generales", "General notes", _por_hoja(hojas, [str(sum(len(n.get("items", [])) for n in d.get("notas") or []))
                                                                    for d in ds]))
    normas = _unicos(re.sub(r"\s+", " ", m.group(1).upper()) for d in ds for x in _textos(d) for m in NORMAS.finditer(x))
    fila(g, "Normas citadas", "Standards cited", ", ".join(normas))

    g = "Revisión / Review"
    fila(g, "Resultado", "Result", a.get("resultado"))
    fila(g, "Hallazgos", "Findings", f"prioridad alta {a.get('altas') or 0}, media {a.get('medias') or 0}, baja {a.get('bajas') or 0}; "
                                      f"no verificables {a.get('no_verificables') or 0}")
    modelo = []
    for n in hojas:
        b09 = next((h for h in por_hoja[n] if h["criterio_codigo"] == "B-09"), None)
        modelo.append((b09.get("evidencia") or "") if b09 else "")
    fila(g, f"Frente al plano modelo {PLANO_MODELO}", "Against the model drawing", _por_hoja(hojas, modelo))
    return filas
