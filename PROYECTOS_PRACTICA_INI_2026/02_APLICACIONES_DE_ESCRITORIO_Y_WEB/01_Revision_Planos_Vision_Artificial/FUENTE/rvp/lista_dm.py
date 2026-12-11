"""Lista de verificación de Diseño de Máquinas (ACP) como datos.

Fuente: «Nuevo visor artificial/05_conocimiento/LISTA_VERIFICACION_DM.md» v0.1 (2026-10-13), sin validar por el senior.
Cada punto conserva su código, fuente y clasificación. Se generan dos perfiles:
- «Guía ACP 2025»: planos nuevos de Diseño de Máquinas (Guía para el desarrollo de planos, 2025, y Anexos 32-34).
- «Planos históricos»: planos existentes; no se exigen las prácticas de la Guía 2025 que no regían cuando se dibujaron
  (idioma, fuente Calibri, numeración nueva, cajetín actual) y se conservan los requisitos técnicos de ASME Y14.5.
Los conflictos C-01 a C-07 de CONFIGURACION.md siguen pendientes de decisión del senior: los puntos afectados se
reportan con certeza «Inferencia» y lo indican en la evidencia.

Abreviaturas de fuente: G = Guía ACP 2025 (página del PDF); Y = ASME Y14.5-2018 (§, página impresa);
ESC = «Escalas métricas y pulgadas» (página del libro).
Niveles: Automático (regla sobre datos extraídos), Asistido (la aplicación señala y el senior decide),
Guarda (límite de la revisión: la aplicación no lo juzga).
"""
from __future__ import annotations

PERFIL_GUIA = "guia2025"
PERFIL_HISTORICO = "historico"
NOMBRES_PERFIL = {
    PERFIL_GUIA: "Diseño de Máquinas · Guía ACP 2025 (planos nuevos)",
    PERFIL_HISTORICO: "Diseño de Máquinas · Planos históricos",
}
DESCRIPCION_PERFIL = {
    PERFIL_GUIA: "Lista DM v0.1 completa: Guía ACP 2025 §2.8 y §B, Anexos 32-34 y ASME Y14.5-2018. Pendiente de validación del senior.",
    PERFIL_HISTORICO: "Lista DM v0.1 para planos existentes: requisitos técnicos (ASME Y14.5, consistencia, juego) sin las prácticas "
                      "de presentación de la Guía 2025. Pendiente de validación del senior.",
}

ESCALAS_TABLA2 = ["1:20", "1:25", "1:33.333", "1:50", "1:80", "1:100", "1:2.5", "1:5", "1:10", "1:15"]
ESCALAS_FUERA_TABLA2 = ["1:1", "1:2", "2:1", "3:1", "4:1", "5:1", "10:1"]  # conflicto C-04
ESCALAS_PULGADAS = ["1:1", "1:2", "3:8", "1:4", "1:8", "1:16"]  # ESC p. 29
ESCALAS_COMUNES = ["1:1", "1:2", "1:3", "1:4", "1:5", "1:6", "1:8", "1:10", "1:12", "1:15", "1:16", "1:20", "1:24", "1:25",
                   "1:30", "1:40", "1:48", "1:50", "1:60", "1:75", "1:80", "1:96", "1:100", "3:8", "3:16", "3:4", "2:1",
                   "3:1", "4:1", "5:1", "10:1", "1:2.5", "1:33.333"]

# (código, sección, descripción, aplica, fuente, clasificación, nivel, tipo, prioridad, parámetros comunes,
#  {perfil: {"activo": bool, "parametros": {...}}})
_ = None
PUNTOS = [
    # ---------------------------------------------------------------- A. Identificación
    ("A-01", "A. Identificación", "Identificar el tipo de plano: ensamble/mecanismo, partes o hidráulico/neumático.", "EPH",
     "G p. 27-28", "RP", "Asistido", "dm_tipo_plano", "Baja", {}, {}),
    ("A-02", "A. Identificación", "Indica en qué equipo, instalación o lugar se instalará o utilizará.", "EPH",
     "G p. 28 (a.1, a.2), p. 29 (b)", "RP", "Asistido", "dm_ubicacion", "Media", {}, {}),
    ("A-03", "A. Identificación", "Número de plano con la estructura raíz-consecutivo-disciplina-hoja (disciplina M).", "EPH",
     "G p. 36-37, Fig. 21; Anexo 33", "RP", "Automático", "dm_numero", "Media", {},
     {"guia2025": {"parametros": {"patron": r"^\d{4}-\d{4}-M-\d{4}$", "ejemplo": "4005-0040-M-0001"}},
      "historico": {"parametros": {"patron": "", "ejemplo": ""}}}),
    ("A-04", "A. Identificación", "Hoja «n de N» indicada y coherente en todo el juego.", "EPH",
     "Anexos 32, 33, 34", "AX", "Automático", "dm_hoja", "Baja", {}, {}),
    ("A-05", "A. Identificación", "Si hay relación con un sistema existente o un reemplazo: lista de planos de referencia.", "EH",
     "G p. 28 (a.1), p. 29 (b); Anexo 33 nota 5; Anexo 34 nota 1", "RP", "Asistido", "dm_planos_referencia", "Media", {}, {}),
    # ---------------------------------------------------------------- B. Hoja y cajetín
    ("B-01", "B. Hoja y cajetín", "Tamaño de hoja identificado y justificado (Arch D oficial; Arch C / ANSI B para SK o taller; "
     "los anexos DM usan A3). Conflicto C-01.", "EPH", "G p. 32 Tabla 4; Anexos 32-33", "RP", "Automático", "dm_tamano_hoja", "Baja", {},
     {"guia2025": {"parametros": {"permitidos": ["ARCH D", "ARCH C", "ANSI B (Tabloide)", "A3"], "conflicto": "C-01"}},
      "historico": {"parametros": {"permitidos": [], "conflicto": ""}}}),
    ("B-02", "B. Hoja y cajetín", "Marco con zonas de referencia (cuadrícula de letras y números) para ubicar vistas.", "EPH",
     "Anexos 32, 33, 34, 37", "AX", "Automático", "dm_zonas_referencia", "Baja", {}, {}),
    ("B-03", "B. Hoja y cajetín", "El cajetín contiene: proyecto/título, contenido, escala, fecha, dibujado/diseñado/verificado, "
     "revisado/presentado/aprobado y número de hoja.", "EPH", "G p. 34 §5.1; Anexos 32-33", "RP", "Automático", "dm_campos_cajetin",
     "Media", {},
     {"guia2025": {"parametros": {"requeridos": ["numero_plano", "titulo", "escala", "fecha", "dibujado", "disenado|verificado",
                                                 "revisado|presentado", "aprobado", "hoja"]}},
      "historico": {"parametros": {"requeridos": ["numero_plano", "titulo", "escala", "fecha", "dibujado", "aprobado"]}}}),
    ("B-04", "B. Hoja y cajetín", "El cajetín o las notas declaran la tolerancia general.", "EP",
     "Anexos 32, 33 («Gen. ISO 2768: -mK»)", "AX", "Automático", "dm_tolerancia_general", "Media", {}, {}),
    ("B-05", "B. Hoja y cajetín", "Símbolo de proyección (tercer ángulo) en el cajetín de cada hoja.", "EP",
     "G p. 28", "RP", "Automático", "dm_simbolo_proyeccion", "Media", {},
     {"historico": {"parametros": {"certeza": "Inferencia"}}}),
    ("B-06", "B. Hoja y cajetín", "Tamaño de hoja declarado en el cajetín (Anexo 33 «Tamaño: A3»).", "EP",
     "Anexos 32-33", "AX", "Automático", "dm_tamano_declarado", "Baja", {}, {"historico": {"activo": False}}),
    ("B-07", "B. Hoja y cajetín", "Tabla de revisiones con Rev., fecha, descripción, dib./ver. y pres./aprob.", "EPH",
     "G p. 35 §5.2; Anexos 32-34", "RP", "Automático", "dm_tabla_revisiones", "Media", {}, {}),
    ("B-08", "B. Hoja y cajetín", "Sello o licencia del profesional responsable cuando corresponda (aplicabilidad pendiente).", "EPH",
     "Anexo 33 (Ley 15 de 1959, JTIA)", "AX", "Asistido", "dm_sello", "Media", {}, {}),
    # 2.7.4: el usuario fijó como plano modelo de todos los análisis el «25119 - Yoke Panquiaco 2» (referencia.py)
    ("B-09", "B. Hoja y cajetín", "Hoja y cajetín con los elementos del plano modelo 25119 - Yoke Panquiaco 2 (formato vigente "
     "«Canal de Panamá», Inventor 2025).", "EPH",
     "CONFIGURACION §6; plano modelo indicado por el usuario (2026-12-03)", "HP", "Automático", "dm_plano_modelo", "Baja",
     {"exigir": True}, {"historico": {"parametros": {"exigir": False}}}),
    ("B-10", "B. Hoja y cajetín", "Fechas del cajetín y de la tabla de revisiones reales (existen en el calendario y no son "
     "futuras), en el orden de las revisiones y con un mismo formato.", "EPH",
     "G p. 34 §5.1 (escala y fecha), p. 35 §5.2; criterio del piloto", "CP", "Automático", "dm_fechas", "Media", {}, {}),
    ("B-11", "B. Hoja y cajetín", "Datos del cajetín coherentes entre sí: consecutivo de hoja del número igual a la hoja, "
     "revisión del cajetín igual a la última de la tabla, escala y tamaño reconocibles y coincidentes con la hoja, clase de "
     "ISO 2768 válida y bloque de tolerancias ordenado.", "EPH", "G p. 36-37 §B.6; Anexos 32-33; criterio del piloto", "CP",
     "Automático", "dm_coherencia_cajetin", "Media", {}, {}),
    # ---------------------------------------------------------------- C. Vistas y cortes
    ("C-01", "C. Vistas y cortes", "Vistas y secciones en tercer ángulo; disposición coherente con el símbolo.", "EP",
     "G p. 28", "RP", "Asistido", "dm_disposicion_vistas", "Media", {}, {}),
    ("C-02", "C. Vistas y cortes", "Ensamble: vistas, secciones, detalles, isométricos o explosión suficientes para entender "
     "acoplamiento e instalación.", "E", "G p. 28 (a.1); Anexo 32", "RP", "Asistido", "dm_vistas_suficientes", "Media", {}, {}),
    ("C-03", "C. Vistas y cortes", "Partes: vistas, secciones, detalles e isométricos suficientes para definir la geometría.", "P",
     "G p. 28 (a.2); Anexo 33", "RP", "Asistido", "dm_vistas_suficientes", "Media", {}, {}),
    ("C-04", "C. Vistas y cortes", "Cada vista lleva título subrayado y su escala debajo.", "EPH",
     "Anexos 32, 33, 34", "AX", "Automático", "dm_titulos_vista", "Baja", {}, {}),
    ("C-05", "C. Vistas y cortes", "Cortes: línea de corte con letras y flechas; la sección se rotula con las mismas letras.", "EP",
     "Anexo 33", "AX", "Automático", "dm_cortes", "Media", {}, {}),
    ("C-06", "C. Vistas y cortes", "Detalles: contorno identificado con letra y vista de detalle rotulada con su escala.", "EP",
     "Anexo 33", "AX", "Automático", "dm_detalles", "Baja", {}, {}),
    ("C-07", "C. Vistas y cortes", "Isométrico o modelo 3D marcado «Sin escala»; en partes puede indicar peso estimado.", "EPH",
     "Anexo 33; G p. 28", "AX", "Automático", "dm_isometrico", "Baja", {}, {"historico": {"activo": False}}),
    ("C-08", "C. Vistas y cortes", "Sin vistas redundantes ni ocultamientos que impidan acotar.", "EP",
     "CLAUDE.md §7; Y §4.1(h) p. 12", "NA", "Asistido", "dm_no_verificable", "Media",
     {"motivo": "Requiere juicio del revisor sobre la geometría; la aplicación lista las vistas como apoyo.", "mostrar": "vistas"}, {}),
    ("C-09", "C. Vistas y cortes", "Hojalatería: plano de partes con plan de desarrollo.", "P",
     "G p. 28 (a.2)", "RP", "Asistido", "dm_hojalateria", "Media", {}, {}),
    # ---------------------------------------------------------------- D. Escalas
    ("D-01", "D. Escalas", "Escalas de vistas y detalles dentro de la Tabla 2 DM. Conflicto C-04 para 1:1, 1:2 y ampliaciones.",
     "EP", "G p. 31 Tabla 2", "RP", "Automático", "dm_escalas", "Baja", {},
     {"guia2025": {"parametros": {"permitidas": ESCALAS_TABLA2, "en_conflicto": ESCALAS_FUERA_TABLA2, "conflicto": "C-04"}},
      "historico": {"parametros": {"permitidas": ESCALAS_COMUNES, "en_conflicto": [], "conflicto": ""}}}),
    ("D-02", "D. Escalas", "1:1, 1:2 o ampliaciones para piezas pequeñas: justificar (fuera de la Tabla 2).", "P",
     "ESC p. 30", "RT", "Asistido", "dm_no_verificable", "Baja",
     {"motivo": "La justificación de la escala depende del tamaño de la pieza y la legibilidad; decide el senior.", "mostrar": "escalas"},
     {"historico": {"activo": False}}),
    ("D-03", "D. Escalas", "Planos en pulgadas: escalas de ingeniero mecánico (tamaño natural, 1/2, 3/8, 1/4).", "P",
     "ESC p. 29", "RT", "Automático", "dm_escalas_pulgadas", "Baja", {"permitidas": ESCALAS_PULGADAS}, {}),
    ("D-04", "D. Escalas", "Escala de cada vista declarada y coherente con la escala real; «Indicada» en el cajetín cuando varían.",
     "EPH", "Anexos 32-34", "AX", "Automático", "dm_escala_declarada", "Media", {}, {}),
    ("D-05", "D. Escalas", "La escala permite una acotación clara (legibilidad), no solo encajar el objeto.", "EP",
     "G p. 30 §B.2", "RP", "Asistido", "dm_no_verificable", "Baja",
     {"motivo": "Requiere juicio del revisor sobre la legibilidad.", "mostrar": "escalas"}, {}),
    ("D-06", "D. Escalas", "No se miden cotas sobre el dibujo (no se escala el plano).", "EP",
     "Y §4.1(b) p. 12", "NA", "Guarda", "guarda", "Baja", {}, {}),
    # 2.7.5: indicación del usuario (2026-12-09): todas las escalas con dos puntos, como el plano modelo («Escala 1 : 18»)
    ("D-07", "D. Escalas", "Todas las escalas escritas (vistas y cajetín) con el formato «1:N», con dos puntos; no «1/N».", "EPH",
     "Plano modelo 25119 - Yoke Panquiaco 2; indicación del usuario (2026-12-09)", "CP", "Automático", "dm_formato_escala",
     "Baja", {}, {}),
    # ---------------------------------------------------------------- E. Cotas y unidades
    ("E-01", "E. Cotas y unidades", "Nota de unidades («Todas las medidas están en milímetros, a menos que se indique lo contrario»).",
     "EP", "Y §4.2.3 p. 13; Anexos 32-33", "NA", "Automático", "dm_nota_unidades", "Media", {}, {}),
    ("E-02", "E. Cotas y unidades", "Sistema métrico preferente; pulgadas solo si el diseño lo justifica.", "EPH",
     "G p. 27-28", "RP", "Automático", "dm_sistema_unidades", "Baja", {}, {"historico": {"activo": False}}),
    ("E-03", "E. Cotas y unidades", "Valores en otra unidad identificados (IN en plano en mm; mm en plano en pulgadas).", "EP",
     "Y §4.2.4 p. 13", "NA", "Automático", "dm_unidades_mixtas", "Media", {}, {}),
    ("E-04", "E. Cotas y unidades", "mm: cero antes del punto si < 1; enteros sin punto ni ceros; sin ceros a la derecha.", "PE",
     "Y §4.3.1 p. 13", "NA", "Automático", "dm_formato_mm", "Baja", {}, {}),
    ("E-05", "E. Cotas y unidades", "Pulgadas: sin cero a la izquierda (.500); mismos decimales que la tolerancia.", "PE",
     "Y §4.3.2 p. 13", "NA", "Automático", "dm_formato_pulgadas", "Baja", {}, {}),
    ("E-06", "E. Cotas y unidades", "Acotación decimal; fracciones solo para tamaños nominales comerciales.", "PE",
     "Y §4.3 p. 13", "NA", "Automático", "dm_fracciones", "Baja", {},
     {"historico": {"parametros": {"aceptar_si_tolerancia": True}}}),
    ("E-07", "E. Cotas y unidades", "Cada cota necesaria presente, sin duplicadas ni sobreacotación.", "P",
     "Y §4.1(c) p. 12", "NA", "Asistido", "dm_cotas_duplicadas", "Media", {}, {}),
    ("E-08", "E. Cotas y unidades", "Cotas de referencia entre paréntesis.", "PE", "Y §4.4.6 p. 15", "NA", "Automático",
     "dm_cotas_referencia", "Baja", {}, {}),
    ("E-09", "E. Cotas y unidades", "Si hay cota total, una intermedia se omite o se marca de referencia.", "P",
     "Y §4.4.7 p. 15", "NA", "Asistido", "dm_no_verificable", "Baja",
     {"motivo": "Requiere relacionar cotas en cadena con la geometría; la aplicación lista las cotas como apoyo.", "mostrar": "cotas"}, {}),
    ("E-10", "E. Cotas y unidades", "Cotas elegidas según función y ajuste, con una sola interpretación.", "P",
     "Y §4.1(d) p. 12", "NA", "Asistido", "dm_no_verificable", "Media",
     {"motivo": "Depende de la función de la pieza, que no consta en el plano.", "mostrar": "cotas"}, {}),
    ("E-11", "E. Cotas y unidades", "El plano no impone el método de fabricación, salvo que sea esencial.", "P",
     "Y §4.1(e) p. 12", "NA", "Guarda", "guarda", "Baja", {}, {}),
    ("E-12", "E. Cotas y unidades", "El símbolo de diámetro precede a todo valor de diámetro.", "PE",
     "Y §4.5.1 p. 15", "NA", "Automático", "dm_simbolo_diametro", "Baja", {}, {}),
    ("E-13", "E. Cotas y unidades", "Ángulos con símbolo de grado.", "PE", "Y §4.2.5 p. 13", "NA", "Automático",
     "dm_angulos", "Baja", {}, {}),
    ("E-14", "E. Cotas y unidades", "El valor de cada cota coincide con la geometría dibujada (dato del CAD, .idw); una cota "
     "fuera de escala se subraya.", "PE", "Y §4.4.9 p. 15", "NA", "Automático", "dm_cotas_escala", "Media", {}, {}),
    ("E-15", "E. Cotas y unidades", "Ensamble: medidas generales y dimensiones para fabricación, manejo, traslado e instalación.", "E",
     "G p. 28 (a.1)", "RP", "Asistido", "dm_medidas_generales", "Media", {}, {}),
    ("E-16", "E. Cotas y unidades", "Unidades coherentes con el estilo de Inventor usado (ISO = mm; B = pulgadas).", "EP",
     "REGLAS_PLANTILLAS.md", "RP", "Asistido", "dm_estilo_unidades", "Baja", {}, {}),
    # 2.7.4: cotas que concuerdan con la lista de partes (ingeniería mecánica)
    ("E-17", "E. Cotas y unidades", "El espesor de cada plancha de la lista de partes («Plancha de 3\" A36») aparece en las cotas "
     "de la pieza (en un anillo, la pared: (⌀ exterior − ⌀ interior)/2).", "EP", "Criterio del piloto (revisión mecánica)",
     "CP", "Automático", "dm_espesores_lista", "Media", {}, {}),
    # ---------------------------------------------------------------- F. Tolerancias
    ("F-01", "F. Tolerancias", "Cada característica está tolerada (directa, FCF, nota o tolerancia general).", "P",
     "Y §4.1(a) p. 12", "NA", "Automático", "dm_tolerancia_cotas", "Alta", {}, {}),
    ("F-02", "F. Tolerancias", "Tolerancias según ISO 2768 o ASME Y14.5 sin mezclar convenciones sin declararlo.", "EP",
     "G p. 28", "RP", "Automático", "dm_sistema_tolerancias", "Media", {}, {}),
    ("F-03", "F. Tolerancias", "Declara la norma de acotación con su edición (ASME Y14.5-2018) en el plano o documento referenciado.",
     "EP", "Y §1.3 p. 1", "NA", "Automático", "dm_declaracion_asme", "Media", {}, {}),
    ("F-04", "F. Tolerancias", "Tolerancias en mm: unilateral con «0» sin signo; bilateral con igual número de decimales.", "P",
     "Y §5.3.1 p. 34", "NA", "Automático", "dm_formato_tolerancias", "Baja", {"unidades": "mm"}, {}),
    ("F-05", "F. Tolerancias", "Tolerancias en pulgadas: cota y tolerancias con igual número de decimales.", "P",
     "Y §5.3.2 p. 34", "NA", "Automático", "dm_formato_tolerancias", "Baja", {"unidades": "in"}, {}),
    ("F-06", "F. Tolerancias", "Piezas recubiertas o pintadas: indica si las dimensiones aplican antes o después del recubrimiento.",
     "P", "Y §5.4.1 p. 35", "NA", "Automático", "dm_recubrimiento", "Media", {}, {}),
    ("F-07", "F. Tolerancias", "No se inventan ajustes ni tolerancias funcionales sin requisitos.", "P",
     "CLAUDE.md §7", "CP", "Guarda", "guarda", "Baja", {}, {}),
    # 2.7.4: cotas que concuerdan (ingeniería mecánica): la tolerancia escrita de un ajuste es la de su clase
    ("F-08", "F. Tolerancias", "Desviaciones de cada ajuste (H11, h6, JS7…) iguales a las de su clase ISO 286 para el tamaño "
     "nominal (en pulgadas, convertido a mm).", "EP", "ISO 286-1:2010 Tabla 1 (grados IT)", "CP", "Automático",
     "dm_ajustes_iso286", "Media", {}, {}),
    # ---------------------------------------------------------------- G. Soldadura
    ("G-01", "G. Soldadura", "Cotas y notas de soldadura donde se requiera.", "EP", "G p. 28 (a.1, a.2)", "RP", "Asistido",
     "dm_soldadura", "Media", {"aspecto": "presencia"}, {}),
    ("G-02", "G. Soldadura", "Nota: los trabajos de soldadura cumplen AWS D1.1.", "EP", "Anexos 32 (nota 6), 33 (nota 4)", "AX",
     "Automático", "dm_soldadura", "Media", {"aspecto": "aws"}, {}),
    ("G-03", "G. Soldadura", "Proceso y electrodo cuando aplique.", "EP", "Anexo 32 nota 7", "AX", "Automático", "dm_soldadura",
     "Baja", {"aspecto": "electrodo"}, {}),
    ("G-04", "G. Soldadura", "Símbolos de soldadura legibles, con flecha a la junta, tamaño y tipo; «Típ.» cuando se repite.", "EP",
     "Anexo 33 (HP: AWS A2.4 no disponible)", "AX", "Asistido", "dm_soldadura", "Baja", {"aspecto": "simbolos"}, {}),
    ("G-05", "G. Soldadura", "No se dimensiona ni se valida la resistencia de las soldaduras sin datos y análisis.", "EP",
     "CLAUDE.md §7", "CP", "Guarda", "guarda", "Baja", {}, {}),
    # ---------------------------------------------------------------- H. Lista de partes
    ("H-01", "H. Lista de partes", "El ensamble incluye lista de partes, ferretería y componentes.", "E", "G p. 28 (a.1)", "RP",
     "Automático", "dm_lista_partes", "Alta", {}, {}),
    ("H-02", "H. Lista de partes", "Columnas Ítem / Cant. / Componente / Descripción y título «Lista de partes para …».", "EP",
     "Anexos 32-33; estilos ISO español", "AX", "Automático", "dm_encabezados_lista", "Baja", {},
     {"historico": {"parametros": {"solo_columnas": True}}}),
    ("H-03", "H. Lista de partes", "Descripción con material y especificación.", "EP", "Anexos 32-33", "AX", "Automático",
     "dm_descripcion_material", "Media", {}, {}),
    ("H-04", "H. Lista de partes", "Partes con plano propio referenciadas («Ver hoja…», «See drawing…»).", "E", "Anexo 32", "AX",
     "Automático", "dm_referencia_partes", "Baja", {}, {}),
    ("H-05", "H. Lista de partes", "Comerciales identificados por modelo o número de inventario ACP.", "EH", "Anexos 32, 34", "AX",
     "Asistido", "dm_no_verificable", "Baja", {"motivo": "Requiere saber qué componentes son comerciales.", "mostrar": "tablas"}, {}),
    ("H-06", "H. Lista de partes", "Partes existentes identificadas como «Parte existente».", "EP", "Anexo 33 (ítem 3)", "AX",
     "Asistido", "dm_partes_existentes", "Baja", {}, {}),
    ("H-07", "H. Lista de partes", "Cada globo corresponde a un ítem y viceversa, sin faltantes ni duplicados.", "E",
     "CLAUDE.md §7", "CP", "Automático", "dm_globos", "Media", {}, {}),
    ("H-08", "H. Lista de partes", "Ítems numerados de abajo hacia arriba, con la lista sobre el cajetín.", "EP", "Anexos 32-33",
     "PP", "Automático", "dm_orden_items", "Baja", {}, {"historico": {"activo": False}}),
    # ---------------------------------------------------------------- I. Notas
    ("I-01", "I. Notas", "Bloque «Notas generales» numerado de forma consecutiva.", "EPH", "Anexos 32-34", "AX", "Automático",
     "dm_notas_numeradas", "Baja", {}, {}),
    ("I-02", "I. Notas", "Nota de unidades (ver E-01).", "EP", "Anexos 32-33", "AX", "Automático", "dm_nota_unidades", "Baja",
     {"referencia": "E-01"}, {"guia2025": {"activo": False}, "historico": {"activo": False}}),
    ("I-03", "I. Notas", "Nota de aristas: «Biselar y redondear todas las aristas y cantos vivos».", "EP", "Anexos 32-33", "AX",
     "Automático", "dm_nota_aristas", "Baja", {}, {}),
    ("I-04", "I. Notas", "Verificación de dimensiones en campo cuando se interviene un equipo existente.", "EP",
     "Anexo 32 (notas 4-5), Anexo 33 (nota 1)", "AX", "Automático", "dm_verificacion_campo", "Media", {}, {}),
    ("I-05", "I. Notas", "Notas de instalación, operación y especificación técnica (ensamble).", "E", "G p. 28 (a.1)", "RP",
     "Automático", "dm_notas_instalacion", "Media", {}, {}),
    ("I-06", "I. Notas", "Abreviaturas coherentes con la Tabla 5 de la Guía y listadas en las notas.", "EPH",
     "Anexos 32-34; G pp. 38-46 Tabla 5", "AX", "Asistido", "dm_abreviaturas", "Baja", {}, {"historico": {"activo": False}}),
    ("I-07", "I. Notas", "Fuente Calibri y alturas impresas según la Tabla 3 (notas 2.5 mm; títulos 6.0 mm; escala 3.0 mm). "
     "Conflicto C-03.", "EPH", "G p. 32 Tabla 3; Anexo 36", "RP", "Automático", "dm_fuente_altura", "Baja", {},
     {"guia2025": {"parametros": {"fuente": "Calibri", "minimo_mm": 1.5, "conflicto": "C-03"}},
      "historico": {"parametros": {"fuente": "", "minimo_mm": 1.5, "conflicto": ""}}}),
    # ---------------------------------------------------------------- J. Pintura
    ("J-01", "J. Pintura", "Procedimiento de preparación de superficie y sistema anticorrosivo según notas técnicas de INOA-AI.",
     "E", "G p. 28 (a.1)", "RP", "Automático", "dm_pintura", "Media", {"aspecto": "presencia"}, {}),
    ("J-02", "J. Pintura", "Estructura: preparación de superficie, aplicación (capas, espesores), equipo y colores.", "EP",
     "Anexo 33", "AX", "Automático", "dm_pintura", "Baja", {"aspecto": "estructura"}, {}),
    ("J-03", "J. Pintura", "No se inventan espesores, productos ni colores: se confirman con INOA-AI.", "EP",
     "CLAUDE.md §1, §7", "CP", "Guarda", "guarda", "Baja", {}, {}),
    # ---------------------------------------------------------------- K. Hidráulica
    ("K-01", "K. Hidráulica", "Simbología según la última versión de ISO 1219.", "H", "G p. 28 (b)", "RP", "Asistido",
     "dm_no_verificable", "Media", {"motivo": "ISO 1219 no está en la biblioteca (hipótesis pendiente).", "mostrar": ""}, {}),
    ("K-02", "K. Hidráulica", "Esquema lógico del funcionamiento del circuito y diagrama.", "H", "G p. 29", "RP", "Asistido",
     "dm_hidraulica", "Media", {"buscar": r"\b(ESQUEMA|SCHEMATIC|DIAGRAMA|DIAGRAM|CIRCUITO|CIRCUIT)\b"}, {}),
    ("K-03", "K. Hidráulica", "Lista de partes con cantidades y descripción técnica.", "H", "G p. 29", "RP", "Automático",
     "dm_lista_partes", "Media", {}, {}),
    ("K-04", "K. Hidráulica", "Notas de instalación, preparación y operación.", "H", "G p. 29; Anexo 34", "RP", "Automático",
     "dm_notas_instalacion", "Media", {}, {}),
    ("K-05", "K. Hidráulica", "Isométrico para instalación; vistas, secciones, detalles o explosión si se requiere.", "H", "G p. 29",
     "RP", "Asistido", "dm_vistas_suficientes", "Media", {}, {}),
    ("K-06", "K. Hidráulica", "Mejora de equipo existente: lista de planos de referencia de las piezas modificadas.", "H", "G p. 29",
     "RP", "Asistido", "dm_planos_referencia", "Media", {}, {}),
    ("K-07", "K. Hidráulica", "Valores de ajuste y componentes con modelo/fabricante «o similar aprobado».", "H", "Anexo 34", "AX",
     "Asistido", "dm_hidraulica", "Baja", {"buscar": r"\b(PSI|BAR|MPA|AJUSTE|SETTING|SIMILAR|EQUIVALENT)\b"}, {}),
    # ---------------------------------------------------------------- L. Revisiones
    ("L-01", "L. Revisiones", "La tabla de revisiones refleja los cambios (descripción, fecha, responsables) y coincide con la "
     "revisión indicada en el nombre del archivo.", "EPH", "G p. 35 §5.2", "RP", "Automático", "dm_revisiones", "Media", {}, {}),
    ("L-02", "L. Revisiones", "La revisión del plano coincide con la revisión declarada al registrarlo.", "EPH", "CLAUDE.md §10",
     "CP", "Automático", "dm_revision_declarada", "Media", {}, {}),
    ("L-03", "L. Revisiones", "Cambios entre revisiones del mismo plano declarados en la tabla de revisiones.", "EPH",
     "CLAUDE.md §9", "CP", "Automático", "dm_comparar_revision", "Media", {}, {}),
    # ---------------------------------------------------------------- N. Calidad del texto (criterios del piloto)
    ("N-01", "N. Calidad del texto", "Ortografía de notas, títulos y tablas.", "EPH", "Criterio del piloto", "CP", "Automático",
     "dm_ortografia", "Baja", {}, {}),
    ("N-02", "N. Calidad del texto", "Sin marcas de borrador, texto preliminar ni notas internas de revisión.", "EPH",
     "Criterio del piloto", "CP", "Automático", "dm_texto_borrador", "Media",
     {"patrones": [r"\bPRELIMINAR(Y)?\b", r"\bBORRADOR\b", r"\bDRAFT\b", r"\bREVISAR\b", r"\bPOR\s+DEFINIR\b", r"\bTBD\b",
                   r"\bXXX+\b", r"\?\?\?", r"\bPENDIENTE\b", r"\bNOT\s+FOR\s+CONSTRUCTION\b", r"\bNO\s+PARA\s+CONSTRUCCION\b",
                   r"\bCHECK\s+THIS\b", r"\bVERIFICAR\s+ESTO\b"]}, {}),
    ("N-03", "N. Calidad del texto", "Sin contenido fuera del área de la hoja (no se imprime y puede confundir).", "EPH",
     "Criterio del piloto", "CP", "Automático", "dm_fuera_hoja", "Baja", {}, {}),
    ("N-04", "N. Calidad del texto", "La verificación la firma una persona distinta de quien dibujó.", "EPH", "Criterio del piloto",
     "CP", "Automático", "dm_misma_persona", "Media", {}, {}),
    # 2.7.4: sin opinar del material de las notas (indicación del usuario)
    ("N-05", "N. Calidad del texto", "Sin bloques de notas duplicados ni piezas con un nombre en la lista de partes y otro en "
     "su vista.", "EPH", "Criterio del piloto", "CP", "Automático", "dm_notas_duplicadas", "Media", {}, {}),
    # ---------------------------------------------------------------- M. Juego de planos (se evalúan al analizar un juego)
    ("M-01", "M. Juego de planos", "La lista de planos coincide con los planos del juego (número y título).", "EPH",
     "G §B; criterio del piloto", "CP", "Automático", "juego_lista_planos", "Media", {}, {}),
    ("M-02", "M. Juego de planos", "El material de la lista coincide con la nota de material de cada plano (con equivalencias).",
     "EPH", "Criterio del piloto", "CP", "Automático", "juego_materiales", "Alta", {}, {}),
    ("M-03", "M. Juego de planos", "Los planos referenciados («See drawing…», «Ver plano…») existen en el juego.", "EPH",
     "Criterio del piloto", "CP", "Automático", "juego_referencias", "Media", {}, {}),
    ("M-04", "M. Juego de planos", "Revisión coherente entre el nombre del archivo, la tabla de revisiones y la lista.", "EPH",
     "G p. 35 §5.2", "RP", "Automático", "juego_revisiones", "Media", {}, {}),
    ("M-05", "M. Juego de planos", "Datos comunes del cajetín coherentes en el juego (proyecto, fechas, firmantes).", "EPH",
     "Criterio del piloto", "CP", "Automático", "juego_cajetin", "Baja", {}, {}),
    ("M-06", "M. Juego de planos", "Tablas sin valores autoincrementados por error al copiar filas.", "EPH", "Criterio del piloto",
     "CP", "Automático", "juego_autoincremento", "Media", {}, {}),
    ("M-07", "M. Juego de planos", "Las listas de partes de los ensambles coinciden con los planos de partes referenciados.", "E",
     "Criterio del piloto", "CP", "Automático", "juego_partes", "Media", {}, {}),
    ("M-08", "M. Juego de planos", "Errores de ortografía repetidos en varios planos (posible error de plantilla).", "EPH",
     "Criterio del piloto", "CP", "Automático", "juego_ortografia", "Baja", {}, {}),
    # ---------------------------------------------------------------- IA
    ("IA-01", "Inteligencia artificial", "Revisión visual complementaria con IA de los puntos asistidos (solo si está "
     "configurada y autorizada).", "EPH", "CLAUDE.md §2, §7", "CP", "Asistido", "ia", "Media", {}, {}),
]


# Puntos que cambiaron de verificación entre versiones: {código: tipo anterior}. En una base de datos ya creada se
# actualizan solo si conservan el tipo anterior (si el usuario los editó, se respetan). Los puntos nuevos se agregan.
# 2.3: cotas frente a lo dibujado en el .idw; 2.7.4: la hoja frente al plano modelo 25119 (antes «no se ha recibido la
# plantilla»)
MIGRACIONES = {"E-14": "dm_no_verificable", "B-09": "dm_no_verificable", "N-05": "dm_notas_contradictorias"}


def criterios(perfil):
    """Criterios del perfil en el formato de la base de datos."""
    salida = []
    for orden, (codigo, seccion, descripcion, aplica, fuente, clasificacion, nivel, tipo, prioridad, comunes, perfiles) in enumerate(PUNTOS):
        ajuste = perfiles.get(perfil, {})
        parametros = dict(comunes)
        parametros.update(ajuste.get("parametros", {}))
        salida.append({
            "codigo": codigo, "tipo": tipo, "categoria": seccion, "descripcion": descripcion, "prioridad": prioridad,
            "activo": 0 if tipo == "ia" else int(ajuste.get("activo", True)), "parametros": parametros, "orden": orden,
            "fuente": fuente, "clasificacion": clasificacion, "nivel": nivel, "aplica": aplica,
        })
    return salida


def listas():
    return [{"clave": p, "nombre": NOMBRES_PERFIL[p], "descripcion": DESCRIPCION_PERFIL[p], "criterios": criterios(p)}
            for p in (PERFIL_GUIA, PERFIL_HISTORICO)]
