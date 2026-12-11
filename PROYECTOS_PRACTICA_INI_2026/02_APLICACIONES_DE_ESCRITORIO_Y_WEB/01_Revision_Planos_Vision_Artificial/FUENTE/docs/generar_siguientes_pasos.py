"""Genera docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf: estado medido de la aplicación y plan de mejoras priorizado.

  py -3.12 docs\\generar_siguientes_pasos.py
Usa PyMuPDF (fitz.Story: HTML y CSS a PDF) con la fuente Calibri de Windows; no envía nada fuera del equipo.
"""
from __future__ import annotations

import html
from pathlib import Path

import fitz

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "docs" / "Siguientes_pasos_RevisionPlanos_2.7.0.pdf"
FUENTES = Path(r"C:\Windows\Fonts")

AZUL = "#1F4E79"
GRIS = "#5F6B76"


def e(x):
    return html.escape(str(x))


# ------------------------------------------------------------------ datos medidos (2026-11-23)
ESTADO = [
    # (parte, resultado medido, cómo se midió)
    ("Número de plano", "88 de 88 hojas", "Censo de 88 hojas: 30 PDF y 31 .idw del juego 5029, 18 PDF reales, 4 de control 5184 y 5 de la Draga AAZ"),
    ("Espacio de revisiones ubicado", "88 de 88 hojas", "79 tablas vacías, 8 con revisiones (5806, A-I-M, G-I-M) y 1 solo con casilla REV. (Cocolí, «UA»)"),
    ("Análisis guardados del usuario (35, reanalizados con la 2.7.0)", "38 de 38 hojas",
     "Número, título y espacio de revisiones en todas las hojas: 26 tablas vacías, 11 con revisiones, 1 solo casilla; sin errores"),
    ("Revisión vigente", "10 de 10 hojas que la escriben", "5806-3828…3833 «0», A-I-M y G-I-M «AB1», Cocolí «UA»; en las 78 restantes no hay revisión escrita"),
    ("Cajetín (18 PDF reales)", "193 de 201 datos (96 %)", "pruebas/probar_reales.py frente a la verdad transcrita a mano; revisiones 10/10 y responsables 10/10"),
    ("Cotas (18 PDF reales)", "812 de 816 (99,5 %)", "0 cotas inventadas en 815 leídas; notas 162/162, vistas 120/120, globos 175/175"),
    ("Control ciego 5184 (4 hojas)", "cajetín 40/40 · cotas 138/138", "Hojas que nadie ajusta: vistas 34/34, 0 cotas inventadas; lista de partes 54/55 y símbolos 14/16 (ver paso 10)"),
    ("PDF frente al .idw (10 planos 5029)", "cajetín 90/90 · cotas 261/262", "pruebas/probar_pdf.py: puntos de la lista con el mismo resultado 762/777 (98 %)"),
    ("Escaneo simulado a 200 ppp (8 planos)", "cajetín 48/48 · cotas 132/184 (72 %)", "pruebas/probar_escaneo.py: título 65/65 palabras, fechas 8/8"),
    ("Contraste OCR dato por dato", "96,9 % coincide o se parece", "Control 5184: 353 datos, 1 «Difiere», 10 sin lectura"),
    ("Regresión", "15 de 15 pruebas pasan", "pruebas/regresion.py, incluidas interfaz, OCR, detector, PDF y escaneos frente al .idw"),
]

CORREGIDO = [
    ("Espacio de revisiones en cada hoja (nuevo, rvp/revisiones.py)",
     "La tabla de revisiones se ubica completa, con sus filas vacías (por las líneas que separan sus columnas), junto con "
     "la casilla REV. del cajetín. En «Cajetín y fechas» siempre aparecen las filas «Revisión» y «Tabla de revisiones», "
     "con uno de cuatro estados: vacía, con revisiones, solo casilla o no encontrada. Al elegirlas se marcan en la hoja. "
     "Antes, una tabla vacía se mostraba como «sin revisiones leídas», sin distinguir «vacía» de «no encontrada»."),
    ("Formato ACP 2025: «HOJA» y «TAMAÑO:» fuera de la tabla de revisiones",
     "En la Draga AAZ (y en los Anexos 32-33) el encabezado REV. · DESCRIPCIÓN · DIS. · PRES. comparte fila con las "
     "casillas HOJA y TAMAÑO. La aplicación las tomaba como columnas de la tabla, así que el cajetín perdía «1 DE 5» y "
     "«A3» y A-04 daba un falso «no indica Hoja n de N»."),
    ("Fila de firmas tomada por tabla (Draga, hoja 4)",
     "«PESO APROX.: 18.56 kg … REVISADO: … APROBADO:» formaba una tabla falsa de 12 filas que cubría el cajetín. La hoja "
     "quedaba con 3 datos leídos en vez de 12."),
    ("Nombre partido en dos renglones",
     "«PRESENTADO: ING. EMERSON» / «BARAHONA» ahora se lee «ING. EMERSON BARAHONA». No se une un cargo ni un nombre "
     "impreso bajo la línea de firma."),
    ("L-01 y B-07",
     "Sin tabla de revisiones, L-01 ya no dice «Cumple: emisión inicial». Dice «No verificable» e indica lo que trae la "
     "casilla REV. Las marcas de B-07 y L-01 señalan la tabla completa."),
]

# (prioridad, título, problema observado con evidencia, propuesta técnica, criterio de aceptación, esfuerzo)
PASOS = [
    ("P1", "Validación del senior: medir la precisión real de cada regla",
     "Hay 0 hallazgos validados en la base: 502 hallazgos y 517 «no verificables» en 35 análisis, todos pendientes. Sin "
     "validaciones no se sabe qué reglas aciertan; el Excel de la base de verdad del juego 5029 y las decisiones C-01…C-07 "
     "siguen pendientes.",
     "Sesiones de validación de 1 h con el senior sobre 3 juegos (5029, 5184, Draga). Exportar Confirmado/Descartado y el "
     "motivo por regla, y calcular la precisión por regla: hallazgos confirmados sobre hallazgos emitidos. Las reglas por "
     "debajo de 70 % bajan a «No verificable» hasta corregirlas.",
     "≥ 150 hallazgos validados; precisión por regla publicada en el reporte; ninguna regla activa por debajo de 70 %.",
     "2-3 semanas (depende de la agenda del senior)"),
    ("P1", "Lista de verificación propuesta según la época del plano",
     "16 análisis de planos 5029 (2009) se hicieron con la Guía ACP 2025. Los 16 dan hallazgos de prácticas que no regían "
     "entonces: A-03 estructura del número, A-04 «Hoja n de N», B-05 símbolo de proyección, B-06 tamaño declarado e I-07 "
     "fuente Calibri (80 hallazgos en total).",
     "Al agregar planos, proponer la lista según la fecha leída del cajetín y el formato detectado: antes de 2025 o "
     "formato distinto del ACP 2025 → «Planos históricos». Mostrar el motivo y dejar que el usuario la cambie.",
     "En el juego 5029 la propuesta es «Planos históricos»; en el 5184, la Draga y los Anexos 32-33, la Guía; 0 cambios "
     "en la lectura.",
     "2-3 días"),
    ("P1", "Versión de la aplicación guardada con cada análisis",
     "La tabla «analisis» no registra qué versión lo produjo. Los análisis del 13-oct (lector v1) mostraban títulos vacíos "
     "y no había cómo saber que venían de una versión antigua: fue la causa del reporte de la 2.6.1.",
     "Columna «version_app» (migración automática). Aviso en «Hallazgos»: «Analizado con 2.6.0: reanalice para ver las "
     "mejoras». Botón «Reanalizar todos los desactualizados» con un respaldo previo de la base.",
     "Cada análisis muestra su versión; el aviso aparece solo en los anteriores a la instalada; el reanálisis en lote "
     "conserva las validaciones o avisa cuántas se pierden.",
     "2 días"),
    ("P1", "Hallazgos repetidos por hoja: uno por documento",
     "En la Draga (5 hojas), B-08 (sello), F-03 (norma de acotación), L-01 (revisión 4 en el nombre y tabla vacía) y B-10 "
     "(fecha ambigua) salen 5 veces cada uno; B-11 e I-07, 4 veces. 28 de sus 36 hallazgos repiten 6 problemas, y el "
     "revisor valida lo mismo varias veces.",
     "Agrupar en un solo hallazgo los de la misma regla y la misma evidencia en varias hojas, con la lista de hojas y una "
     "marca en cada una. Al validar uno se validan todos.",
     "Draga: 14 hallazgos (uno por problema, con sus hojas) en vez de 36; el número de problemas distintos no cambia.",
     "2-3 días"),
    ("P2", "Escaneos: relectura de las casillas chicas del cajetín",
     "En el Anexo 33 (escaneo) el OCR lee «I del» donde dice «1 de 2», y la hoja queda sin dato. El OCR de Windows "
     "pierde caracteres en celdas de menos de 30 px.",
     "Recortar la celda del rótulo (HOJA, REV., TAMAÑO, FECHA), ampliarla ×3 sin líneas y leerla con un patrón esperado "
     "(n DE N, código de revisión, formato de hoja, fecha). Tomar la lectura que cumple el patrón y coincide en al menos "
     "dos variantes del recorte; si no, «Con dudas». Nunca inventar el valor.",
     "Anexos 32-34 y escaneos simulados: hoja y revisión ≥ 95 %, 0 valores fuera del patrón.",
     "1 semana"),
    ("P2", "Cotas en escaneos",
     "En el escaneo simulado a 200 ppp se leen igual 132 de 184 cotas del .idw (72 %, probar_escaneo.py), contra 99,5 % en "
     "los PDF vectoriales. Las fracciones apiladas son la mayor pérdida.",
     "Detectar las fracciones apiladas con el detector propio (clase nueva) y leer numerador y denominador por separado. "
     "Usar como prior la cota vecina del mismo valor en el .idw solo para medir, nunca para escribir el dato.",
     "Escaneo simulado ≥ 85 % de cotas, sin cotas inventadas.",
     "2-3 semanas"),
    ("P2", "L-02 sin revisión declarada",
     "L-02 sale «No verificable» en las 38 hojas de los análisis guardados porque la revisión no se declara al registrar el "
     "plano.",
     "Mostrar la revisión leída (espacio de revisiones) y la del nombre del archivo en el diálogo de análisis, con un "
     "clic para declararla. L-02 compara las tres fuentes y dice cuál discrepa.",
     "L-02 verificable en todas las hojas con revisión escrita o en el nombre.",
     "1-2 días"),
    ("P2", "Comparación entre revisiones (L-03)",
     "L-03 queda «No verificable» en 32 análisis: no hay en la aplicación una revisión anterior del mismo número.",
     "Al analizar, buscar automáticamente en la base el mismo número con otra revisión. Si no la hay, ofrecer cargar la "
     "anterior desde una carpeta. Resumir las diferencias de cajetín, notas, cotas y lista de partes, y confirmar que "
     "estén en la tabla de revisiones.",
     "Con dos revisiones del mismo plano, L-03 lista los cambios no declarados.",
     "1-2 semanas"),
    ("P2", "Verdad a mano más amplia y control ciego por formato",
     "La verdad cubre 18 PDF y el control 4 hojas del 5184. La Draga, el juego 5029 en PDF y los escaneos no tienen "
     "verdad completa del cajetín y las tablas.",
     "Transcribir la verdad de 20 hojas más (Draga, 5029-200/201/203, escaneos) y apartar un control por formato que no "
     "vean quienes ajustan las reglas.",
     "≥ 40 hojas con verdad; control por formato ≥ 95 % en el cajetín.",
     "1-2 semanas"),
    ("P2", "Errores residuales medidos en la verdad y el control",
     "Quedan 8 datos de 201 del cajetín de los PDF reales sin leer igual que la verdad (p. ej. la hoja «1 de 2» del Anexo 33, que "
     "el OCR lee «I del»). En el control ciego falta la fila 23D de la lista de partes del 5184-0002-M-0006 (54/55) y el "
     "símbolo de proyección de 2 de 16 casos (5184-0010 y -0014). El cajetín da 193/201 desde la 2.4.0 y la fila 23D falta "
     "también con el código anterior a la 2.7.0: no son efectos de esta versión.",
     "Abrir un caso por error con su recorte y la causa: fila partida entre dos celdas, símbolo vectorial con otra "
     "geometría, celda chica en un escaneo. Corregir cada uno con su prueba y medir que el control no baje.",
     "Cajetín de PDF reales ≥ 98 %; control: lista de partes 55/55 y símbolos 16/16.",
     "1 semana"),
    ("P3", "Rendimiento en juegos grandes",
     "La hoja 1 de la Draga tiene 8 004 trazos vectoriales; un plano tarda 10 s en promedio y hasta 26 s. Un juego de 30 "
     "planos ronda los 5 min.",
     "Perfilar estructura.completar y tablas (índices espaciales ya usados en _Lineas) y analizar los planos de un lote en "
     "paralelo (3 procesos, como el censo). Guardar en caché el OCR de contraste por hoja.",
     "Juego de 30 planos ≤ 2 min en el equipo FABLAB.",
     "1 semana"),
    ("P3", "Registro de errores e instalador",
     "Un error en el equipo del usuario solo se ve si lo cuenta. El instalador no está firmado (aviso de SmartScreen).",
     "Archivo de registro local rotativo (%LOCALAPPDATA%\\RevisionPlanos\\registro) con versión, plano y traza; botón "
     "«Copiar diagnóstico». Firmar el instalador con el certificado de la ACP.",
     "Cada error deja traza local; el instalador no muestra la advertencia.",
     "2-3 días (más el trámite del certificado)"),
    ("P3", "Pruebas sobre todo el corpus en cada versión",
     "La regresión mide 18 PDF reales con verdad y muestras por formato; el censo de número y espacio de revisiones sobre "
     "las 88 hojas disponibles se corrió a mano para esta versión.",
     "Convertir el censo en una prueba de la regresión (todas las hojas de Planos/PDF, los .idw, pruebas/reales, el control "
     "y pruebas/revisiones) que falle si una hoja pierde el número, el título o el espacio de revisiones, y guardar el "
     "resultado por versión para comparar.",
     "Cada compilación informa número, título y espacio de revisiones en 100 % de las hojas, o falla.",
     "1-2 días"),
]

PRINCIPIOS = [
    "Ningún dato sale de la PC: OCR, extracción y búsqueda son internos.",
    "No se modifican los CAD originales; las cotas de fabricación no se miden en píxeles.",
    "Cada dato distingue lo escrito, lo extraído del CAD y lo inferido; una tabla vacía no se convierte en «revisión 0».",
    "Los hallazgos nuevos empiezan pendientes; no hallar errores no significa que el plano cumpla todas las normas.",
    "Cada mejora se mide con verdad a mano y con un control que nadie ajusta; ninguna se acepta si empeora la regresión.",
]


def construir(metricas):
    filas_estado = "".join(f"<li><b>{e(p)}: <span class='num'>{e(r.format(**metricas))}</span>.</b> {e(c)}.</li>"
                           for p, r, c in ESTADO)
    corregido = "".join(f"<li><b>{e(t)}.</b> {e(d)}</li>" for t, d in CORREGIDO)
    resumen = "".join(f"<tr><td><span class='pri {p.lower()}'>[{p}]</span> {i}. {e(t)}</td><td>{e(s)}</td></tr>"
                      for i, (p, t, _, _, _, s) in enumerate(PASOS, 1))
    pasos = []
    for i, (p, t, problema, propuesta, aceptacion, esfuerzo) in enumerate(PASOS, 1):
        pasos.append(
            f"<div class='paso'><h3><span class='pri {p.lower()}'>[{p}]</span> {i}. {e(t)}</h3>"
            f"<p><b>Problema observado.</b> {e(problema)}</p>"
            f"<p><b>Propuesta.</b> {e(propuesta)}</p>"
            f"<p><b>Criterio de aceptación.</b> {e(aceptacion)}</p>"
            f"<p class='esf'>Esfuerzo estimado: {e(esfuerzo)}</p></div>")
    principios = "".join(f"<li>{e(x)}</li>" for x in PRINCIPIOS)
    return f"""
<h1>Revisión de Planos · Siguientes pasos</h1>
<p class='sub'>Aplicación de revisión de planos de Diseño de Máquinas · versión 2.7.0 · 23 de noviembre de 2026</p>

<h2>1. Estado medido</h2>
<p>Cifras medidas sobre los planos disponibles en el equipo, no estimadas. Una hoja sin revisión escrita (tabla vacía) cuenta
como ubicada: su espacio de revisiones se encontró y está vacío.</p>
<ul>{filas_estado}</ul>

<h2>2. Qué se corrigió en la 2.7.0</h2>
<ul>{corregido}</ul>

<h2>3. Plan priorizado</h2>
<p>P1: alto impacto en la confianza del revisor; hacer primero. P2: amplía lo que la aplicación lee. P3: operación y
mantenimiento. Cada paso tiene un criterio de aceptación medible.</p>
<table><tr><th>Paso (prioridad y número)</th><th>Esfuerzo estimado</th></tr>{resumen}</table>

<h2>4. Detalle de cada paso</h2>
{''.join(pasos)}

<h2>5. Principios que no cambian</h2>
<ul>{principios}</ul>

<h2>6. Secuencia recomendada</h2>
<ol>
<li><b>Semanas 1-2:</b> pasos 3 (versión por análisis), 2 (lista según la época), 4 (hallazgos agrupados) y 7 (L-02). Son cambios
cortos que reducen el ruido antes de pedir validaciones.</li>
<li><b>Semanas 2-4:</b> paso 1 (validación del senior) sobre los análisis ya limpios, y paso 9 (verdad y control por formato) en
paralelo.</li>
<li><b>Semanas 4-8:</b> pasos 5, 6 y 10 (escaneos y errores residuales), medidos contra la verdad ampliada; después el 8
(comparación entre revisiones).</li>
<li><b>Continuo:</b> pasos 11 a 13 (rendimiento, registro e instalador, y la prueba sobre todo el corpus) en cada versión.</li>
</ol>
"""


CSS = """
@font-face { font-family: cal; src: url(calibri.ttf); }
@font-face { font-family: cal; src: url(calibrib.ttf); font-weight: bold; }
@font-face { font-family: cal; src: url(calibrii.ttf); font-style: italic; }
body { font-family: cal; font-size: 10pt; color: #262626; line-height: 1.3; }
h1 { font-size: 20pt; color: %(azul)s; margin: 0 0 2pt 0; }
.sub { color: %(gris)s; font-size: 10pt; margin: 0 0 10pt 0; }
h2 { font-size: 13pt; color: %(azul)s; margin: 12pt 0 4pt 0; border-bottom: 1px solid %(azul)s; }
h3 { font-size: 11pt; margin: 8pt 0 2pt 0; color: #1A1A1A; }
p { margin: 2pt 0 4pt 0; text-align: justify; }
ul, ol { margin: 2pt 0 4pt 0; }
li { margin-bottom: 3pt; text-align: justify; }
table { border-collapse: collapse; width: 100%%; margin: 4pt 0 6pt 0; }
th { color: %(azul)s; font-weight: bold; font-size: 9pt; text-align: left; padding: 3pt; border-bottom: 2px solid %(azul)s; border-top: 1px solid #C9D3DD; }
td { border: 1px solid #C9D3DD; font-size: 9pt; padding: 3pt; vertical-align: top; }
.num { font-weight: bold; color: %(azul)s; }
.pri { font-weight: bold; }
.p1 { color: #C00000; }
.p2 { color: #C55A11; }
.p3 { color: #38761D; }
.paso { margin-bottom: 6pt; }
.esf { color: %(gris)s; font-style: italic; }
""" % {"azul": AZUL, "gris": GRIS}


def generar(metricas):
    """El texto va primero a un borrador (fitz.DocumentWriter retiene su archivo en Windows hasta que se libera); el PDF
    final se escribe aparte con el pie de página y solo los caracteres usados de Calibri (unos cientos de KB)."""
    import gc
    borrador = SALIDA.with_name(SALIDA.stem + "_borrador.pdf")
    archivo = fitz.Archive(str(FUENTES))
    story = fitz.Story(html=construir(metricas), user_css=CSS, archive=archivo)
    escritor = fitz.DocumentWriter(str(borrador))
    pagina = fitz.paper_rect("letter")
    area = pagina + (54, 54, -54, -60)
    n = 0
    mas = True
    while mas:
        dispositivo = escritor.begin_page(pagina)
        mas, _ = story.place(area)
        story.draw(dispositivo)
        escritor.end_page()
        n += 1
    escritor.close()
    del escritor, dispositivo, story
    gc.collect()
    doc = fitz.open(str(borrador))
    fuente = fitz.Font(fontfile=str(FUENTES / "calibri.ttf"))
    for i, p in enumerate(doc, 1):  # pie de página con el número de hoja
        p.insert_font(fontname="cal", fontbuffer=fuente.buffer)
        p.insert_text((54, p.rect.height - 30), f"Revisión de Planos 2.7.0 · Siguientes pasos · página {i} de {len(doc)}",
                      fontname="cal", fontsize=8, color=(0.37, 0.42, 0.46))
    doc.set_metadata({"title": "Revisión de Planos · Siguientes pasos (2.7.0)", "author": "Revisión de Planos",
                      "subject": "Estado medido y plan de mejoras priorizado"})
    doc.subset_fonts()
    doc.save(str(SALIDA), garbage=4, deflate=True)
    doc.close()
    gc.collect()
    try:
        borrador.unlink()
    except OSError:
        pass  # se borra en la próxima generación
    return n


if __name__ == "__main__":
    import json
    import sys
    metricas = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {
        "cajetin": "—", "cotas": "—", "control": "—", "regresion": "—"}
    print(SALIDA, generar(metricas), "páginas")
