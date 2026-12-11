# -*- coding: utf-8 -*-
"""Figuras nuevas del informe final y del documento técnico."""
import sys
sys.path.insert(0, "D:/ClaudeTemp/InformeFinal/scripts")
from fig_util import *  # noqa: F401,F403

proceso("fig_asis_planos.png", [
    "El autor entrega el juego de planos en PDF para revisión.",
    "El revisor abre cada hoja y revisa visualmente el cajetín, la revisión y la fecha.",
    "El revisor verifica títulos, numeración, cotas y textos hoja por hoja.",
    "El revisor anota los hallazgos en un documento o sobre el plano.",
    "El revisor comunica los hallazgos al autor.",
    "El autor corrige y vuelve a enviar el juego completo para una nueva revisión.",
], "Las verificaciones de forma se repiten en cada hoja y en cada versión del juego de planos.")
print("ok")

proceso("tec_despliegue.png", [
    "Respaldo de la versión vigente (definición JSON, código de pantalla o script).",
    "Cambio en una copia, preferentemente con un generador reproducible.",
    "Verificación estática: tipos, sintaxis, esquema y diferencias.",
    "Prueba aislada con datos reales (flujo o archivo temporal).",
    "Publicación del cambio en producción.",
    "Verificación posterior: definición publicada y primera ejecución real.",
], "Ningún cambio se publicó sin respaldo previo; el respaldo permite revertirlo en minutos.", destacado={2, 3}, por_fila=3)
print("ok2")

# ---------------- Arquitectura OPP-S (versión final) ----------------
fig, ax = lienzo(7.4, 5.0, ymin=0.06)
caja(ax, 0.5, 0.94, 0.7, 0.08, "Usuarios: equipo de diseño (INIE-EE), supervisor y especialistas de OPP-S, administradores", 80, 7.8)
caja(ax, 0.47, 0.76, 0.5, 0.12, "Power Apps: aplicación OPP-S (inicio, creación, editor de imágenes, editor de PDF, trazabilidad y símbolos)", 52, 7.6, negrita=True)
caja(ax, 0.88, 0.76, 0.2, 0.1, "Office 365 Users: búsqueda de personas", 20, 7.3)
caja(ax, 0.5, 0.53, 0.72, 0.11, "Power Automate: 17 flujos (12 invocados desde la app, 3 por eventos de SharePoint y 2 programados a diario)", 72, 7.8, relleno=RESALTE, borde=BORDE_RES, negrita=True)
fila = [(0.13, "SharePoint: 6 listas y 2 bibliotecas (proyectos, encargados, comentarios, trazabilidad, símbolos, archivos y documentos finales)"),
        (0.38, "Adobe PDF Services: PDF a imágenes y HTML a PDF"),
        (0.62, "Excel Online y scripts de Office: CrearZipHtml y DxfASvg"),
        (0.87, "Conector Mail: notificaciones de cada etapa y avisos diarios")]
for x, t in fila:
    caja(ax, x, 0.25, 0.23, 0.17, t, 24, 7.0)
for x, _ in fila[1:3]:
    flecha(ax, (x, 0.475), (x, 0.335))
flecha(ax, (0.81, 0.5), (0.87, 0.335))
flecha(ax, (0.2, 0.475), (0.16, 0.335), doble=True)
flecha(ax, (0.47, 0.9), (0.47, 0.82), doble=True)
flecha(ax, (0.47, 0.70), (0.47, 0.585), doble=True)
flecha(ax, (0.72, 0.76), (0.78, 0.76))
linea(ax, [(0.22, 0.76), (0.04, 0.76), (0.04, 0.335)])
nota(ax, 0.11, "La aplicación lee y escribe directamente en SharePoint; delega en los flujos los archivos, las conversiones y las notificaciones.")
guardar(fig, "fig_arq_opps.png")
print("ok3")


# ---------------- utilidades de diagramas entidad-relación ----------------
def entidad(ax, x, y, w, titulo, campos, fs=6.8, alto_fila=0.026):
    h = alto_fila * (len(campos) + 1.3)
    ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="round,pad=0.004,rounding_size=0.008", fc="white", ec=AZUL, lw=1.1, zorder=3))
    ax.add_patch(FancyBboxPatch((x, y - alto_fila * 1.15), w, alto_fila * 1.15, boxstyle="round,pad=0.004,rounding_size=0.008", fc=AZUL, ec=AZUL, lw=1.1, zorder=4))
    ax.text(x + w / 2, y - alto_fila * 0.58, titulo, ha="center", va="center", fontsize=fs + 0.6, color="white", fontweight="bold", zorder=5)
    for i, c in enumerate(campos):
        neg = c.startswith("*")
        ax.text(x + 0.008, y - alto_fila * (1.15 + 0.55 + i), c.lstrip("*"), ha="left", va="center", fontsize=fs, color=TINTA,
                fontweight="bold" if neg else "normal", zorder=5)
    return (x, y, w, h)


def rel(ax, p1, p2, etiqueta=None, discontinua=False):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle="-|>", color=GRIS, lw=1.0, linestyle="--" if discontinua else "-", shrinkA=0, shrinkB=0), zorder=2)
    if etiqueta:
        ax.text((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, etiqueta, fontsize=6.2, color=GRIS, ha="center", va="center", style="italic",
                bbox=dict(fc="white", ec="none", pad=0.6), zorder=6)


fig, ax = lienzo(7.8, 6.6, ymin=0.0)
F = 6.1
entidad(ax, 0.00, 0.98, 0.22, "OPPSencargados", ["*ID", "Encargado (persona)", "Seccion: OPPS | INI | Admin", "Email"], fs=F)
entidad(ax, 0.33, 0.98, 0.32, "OPPSproyectos", ["*ID", "No", "Descripcion", "Estado (6 valores)", "ConceptualFinal (3 tipos)", "Recibido_OPPS, Devuelto_OPPS", "Fecha_vencimiento, Dias_Faltantes", "Supervisor_OPPS → OPPSencargados", "Encargado_OPPS → OPPSencargados", "Encargado_INI → OPPSencargados", "Comentarios → OPPScomentarios (múlt.)", "Seguimiento", "Adjuntos: consolidado e informes"], fs=F)
entidad(ax, 0.76, 0.98, 0.24, "OPPScomentarios", ["*ID", "Comentario (HTML)", "CreadorComentario", "UnidadComentario", "AprobadoRechazado", "ComentarioRechazado", "EstadoAnterior", "Adjuntos: informes"], fs=F)
entidad(ax, 0.33, 0.53, 0.32, "OPPSrepositorio (biblioteca)", ["*ID", "ProyID → OPPSproyectos", "editcreate: create | editado", "ImgPDF: IMG | PDF", "NameFilter (página PNG)", "ComentariosImagen → OPPScomentarios", "AdjuntosPreliminar: Pendiente | Creado"], fs=F)
entidad(ax, 0.00, 0.53, 0.27, "OPPSadjuntosFinales", ["*ID", "ProyectoId → OPPSproyectos", "EncargadoINI → OPPSencargados", "SupervisorOPPS → OPPSencargados", "EncargadoOPPS → OPPSencargados", "Consolidado o rechazo (HTML, PDF)"], fs=F)
entidad(ax, 0.72, 0.53, 0.28, "OPP-S trazabilidad", ["*ID", "Title = No del proyecto", "ProyectoID (número, lógica)", "Estado, FechaCambio, ModificadoPor", "Copia de los datos del proyecto", "AdjuntosJSON y conteos", "Comentarios (HTML)", "Adjuntos: copias de archivos"], fs=F)
entidad(ax, 0.00, 0.24, 0.27, "OPPSsimbolos", ["*ID", "Title, Codigo", "Forma, Color, Letra, ColorLetra", "Orden, Estado", "Clase: Grupo | Oficial", "Grupo, Dibujo (SVG), Gira"], fs=F)
rel(ax, (0.33, 0.90), (0.22, 0.93), "3 búsquedas")
rel(ax, (0.65, 0.70), (0.76, 0.86), "múltiple")
rel(ax, (0.49, 0.53), (0.49, 0.62), "ProyID")
rel(ax, (0.65, 0.50), (0.82, 0.75), "ComentariosImagen")
rel(ax, (0.27, 0.47), (0.33, 0.70), "ProyectoId")
NOTA_ER = ["Flechas: columnas de búsqueda de SharePoint.",
           "«OPP-S trazabilidad» se relaciona con OPPSproyectos por el número ProyectoID (sin búsqueda)",
           "y con los archivos y comentarios por los identificadores guardados en AdjuntosJSON.",
           "OPPSsimbolos se relaciona con los SVG editados por los códigos «g<ID>» y «s|e:o<ID>»."]
ax.text(0.31, 0.14, chr(10).join(NOTA_ER), fontsize=6.4, color=GRIS, ha="left", va="center")
guardar(fig, "tec_er_opps.png")
print("ok4")

# ---------------- Arquitectura de marcaciones (versión final) ----------------
fig, ax = lienzo(7.4, 5.8, ymin=-0.06)
caja(ax, 0.5, 0.94, 0.62, 0.08, "Usuarios: colaboradores, supervisores y administradores de las secciones", 66, 7.8)
caja(ax, 0.25, 0.75, 0.42, 0.11, "Power Apps: aplicación Documentos de Marcaciones (reportes, programación, horas por proyecto y administración)", 46, 7.4, negrita=True)
caja(ax, 0.76, 0.75, 0.4, 0.11, "Microsoft Teams: tarjetas adaptables, recordatorios y avisos de inicio y fin", 44, 7.4)
caja(ax, 0.5, 0.52, 0.86, 0.12, "Power Automate: 16 flujos de revisión diaria por sección, reporte bajo demanda, reportes de horas y correo diario de marcaciones", 92, 7.8, relleno=RESALTE, borde=BORDE_RES, negrita=True)
fila = [(0.11, "Microsoft Graph: timeCards y shifts"),
        (0.33, "Excel Online y 11 scripts de Office: tabla, fórmulas, salidas no marcadas, feriados"),
        (0.56, "SharePoint: biblioteca de reportes y listas de configuración y usuarios"),
        (0.77, "Power BI: horas registradas por proyecto"),
        (0.93, "Conector Mail: correo diario")]
anchos = [0.2, 0.22, 0.22, 0.18, 0.13]
for (x, t), w in zip(fila, anchos):
    caja(ax, x, 0.27, w, 0.13, t, int(w * 105), 7.0)
    flecha(ax, (x, 0.46), (x, 0.335), doble=(x < 0.9))
caja(ax, 0.11, 0.06, 0.2, 0.09, "Turnos (Shifts) de Microsoft Teams", 22, 7.2)
flecha(ax, (0.11, 0.205), (0.11, 0.105))
flecha(ax, (0.25, 0.9), (0.25, 0.805), doble=True)
flecha(ax, (0.76, 0.9), (0.76, 0.805), doble=True)
flecha(ax, (0.25, 0.695), (0.25, 0.58))
flecha(ax, (0.76, 0.695), (0.76, 0.58), doble=True)
nota(ax, -0.035, "La aplicación también consulta directamente la biblioteca y las listas de SharePoint.")
guardar(fig, "fig_arq_marc.png")

# ---------------- Secuencia de una ejecución de marcaciones ----------------
proceso("tec_secuencia_marc.png", [
    "Disparo diario y lectura de la configuración de la sección; cálculo del período.",
    "Copia de la plantilla en /año/semana/sección y propiedades del archivo.",
    "Scripts de preparación: Script7, Idioma, Idcolumn, DíasLibres, Duplicados.",
    "Microsoft Graph: timeCards y shifts del período (Parse JSON).",
    "Una fila por marcación con su turno y descansos (Add a row).",
    "Scripts Fórmulas y DayOff: horas, marcaciones múltiples, salidas no marcadas, feriados, Id.",
    "Prerrevisión en paralelo: horas sin turno, duplicados y fin de semana.",
    "Revisión fila por fila con reglas y tarjetas adaptables; escritura de correcciones.",
    "Cierre: Separador, Excepciones, estado «Finalizado» y tarjeta con el enlace.",
], "Las fases 7 y 8 solo intervienen a las personas cuando una regla lo requiere.", destacado={5, 7}, por_fila=3)

# ---------------- Modelo de datos de marcaciones ----------------
fig, ax = lienzo(7.8, 5.6, ymin=0.0)
F = 6.1
entidad(ax, 0.00, 0.98, 0.30, "SupervisoresMarcaciones", ["*ID", "Supervisor (persona)", "Seccion", "Recurrencia: Diaria | Semanal |", "   Bisemanal | Quincenal", "ProximaMarcacion (fecha)", "SeccionSIA, RecurrenciaSIA, ProximoSIA", "InicioSIA, FinalSIA"], fs=F)
entidad(ax, 0.36, 0.98, 0.30, "Supervisores-marcaciones", ["*ID", "Nombre (persona)", "Sección (múltiple; incluye Admin)", "Email"], fs=F)
entidad(ax, 0.72, 0.98, 0.28, "Prueba Marcaciones (biblioteca)", ["*ID", "Archivo .xlsx del reporte", "Estado: En proceso | Finalizado", "Sección, seccion2", "FechadeInicio, FechaFinal", "fechafiltro", "tipoArchivo: xlsx | SIA", "Description (enlace)"], fs=F)
entidad(ax, 0.36, 0.60, 0.36, "AutoTable (libro del período, 29 columnas)", ["Legend, Date, Employee Name", "Clock In / Clock Out Time", "Shift Start / Shift End Time", "Unpaid, Paid, Hours Scheduled", "Hours Worked (y menos descanso)", "Hours Worked Past Scheduled Shift", "Break Start / End Time, Breaks Hours", "Notes, DayOff, *Id, Change", "HrsExtrDuplicadoMarcaciones"], fs=F)
entidad(ax, 0.00, 0.50, 0.28, "Shifts Colaboradores", ["*ID", "Nombre (persona)", "InicioShift, FinalShift", "Seccion, SeccionColaborador"], fs=F)
entidad(ax, 0.76, 0.50, 0.24, "Microsoft Graph", ["timeCards: userId, clockIn,", "   clockOut, breaks, notes", "shifts: userId, sharedShift", "   startDateTime, endDateTime"], fs=F)
rel(ax, (0.82, 0.74), (0.66, 0.60), "un libro por período")
rel(ax, (0.76, 0.44), (0.72, 0.44))
ax.text(0.88, 0.335, "1 fila por timeCard", fontsize=6.2, color=GRIS, ha="center", style="italic")
NOTA_MARC = ["Los flujos leen y actualizan SupervisoresMarcaciones; la aplicación filtra los reportes por las secciones",
             "del usuario en Supervisores-marcaciones. Shifts Colaboradores está conectada a la aplicación sin uso en las fórmulas.",
             "El campo Id de AutoTable es la clave de todas las actualizaciones que hace el flujo durante la revisión."]
ax.text(0.0, 0.12, chr(10).join(NOTA_MARC), fontsize=6.4, color=GRIS, ha="left", va="center")
guardar(fig, "tec_er_marc.png")
print("ok5")

# ---------------- Gráficas de resultados (paleta validada: #257de0, #f47230) ----------------
import numpy as np
S1, S2, TXT, TXT2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#E3E2DE"


def _ejes(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#BDBCB7")
    ax.tick_params(axis="y", labelsize=8, colors=TXT2, length=0)
    ax.tick_params(axis="x", length=0, labelsize=8.5, colors=TXT)
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)


# Ejecuciones semanales de OPP-S (una serie)
sem = ["27-oct", "03-nov", "10-nov", "17-nov", "24-nov", "01-dic*"]
val = [74, 28, 80, 185, 242, 16]
fig, ax = plt.subplots(figsize=(6.4, 3.0))
ax.bar(range(len(val)), val, width=0.55, color=S1, edgecolor="white", linewidth=2, zorder=3)
for i, v in enumerate(val):
    ax.text(i, v + 5, str(v), ha="center", va="bottom", fontsize=8.5, color=TXT, fontweight="bold")
ax.set_xticks(range(len(val)), sem)
ax.set_ylabel("Ejecuciones (todas correctas)", fontsize=8.5, color=TXT2)
ax.set_ylim(0, 280)
_ejes(ax)
fig.text(0.01, -0.03, "Semanas identificadas por su lunes. * Hasta el 3 de diciembre de 2026. No hubo ejecuciones fallidas en el período.", fontsize=7.2, color=TXT2)
guardar(fig, "fig_ejec_opps.png")

# Validación de INI-PY: marcaciones en Teams vs filas del reporte (dos series)
semanas = ["9–15 nov", "16–22 nov", "23–29 nov"]
teams = [82, 106, 84]
filas = [82, 106, 83]
x = np.arange(len(semanas)); w = 0.32
fig, ax = plt.subplots(figsize=(6.4, 3.1))
ax.bar(x - w / 2 - 0.01, teams, width=w, color=S1, edgecolor="white", linewidth=2, zorder=3, label="Marcaciones registradas en Teams")
ax.bar(x + w / 2 + 0.01, filas, width=w, color=S2, edgecolor="white", linewidth=2, zorder=3, label="Filas en el reporte (script anterior)")
for i in range(len(semanas)):
    ax.text(x[i] - w / 2, teams[i] + 2, str(teams[i]), ha="center", fontsize=8.5, color=TXT, fontweight="bold")
    ax.text(x[i] + w / 2, filas[i] + 2, str(filas[i]), ha="center", fontsize=8.5, color=TXT, fontweight="bold")
ax.annotate("Con el script corregido: 84 filas", xy=(x[2] + w / 2, 91), xytext=(x[2] - 0.2, 118), fontsize=7.6, color=TXT,
            arrowprops=dict(arrowstyle="-", color=TXT2, lw=0.8))
ax.set_xticks(x, semanas)
ax.set_ylim(0, 130)
ax.set_ylabel("Registros", fontsize=8.5, color=TXT2)
_ejes(ax)
ax.legend(fontsize=7.6, frameon=False, loc="upper left", ncol=2, bbox_to_anchor=(0, 1.13))
fig.text(0.01, -0.03, "Sección INI-PY. La diferencia de la tercera semana es la jornada con descanso y sin salida que eliminaba la regla anterior.", fontsize=7.2, color=TXT2)
guardar(fig, "fig_inipy_validacion.png")
print("ok6")

# ---------------- Revisión de planos: proceso propuesto ----------------
proceso("fig_tobe_planos.png", [
    "El revisor arrastra a la aplicación el plano o el juego de planos (IDW, PDF, escaneo, imagen o DXF).",
    "La aplicación lee el plano: texto del CAD o del PDF, OCR en escaneos y detector de símbolos.",
    "Se extraen cajetín, revisiones, vistas, cotas, tablas, notas, globos, zonas y símbolos.",
    "Se aplica la lista de verificación de 103 puntos y, si se pide, los cruces del juego.",
    "El revisor valida cada hallazgo marcado sobre la hoja: confirma, descarta, pide datos o deja pendiente.",
    "Se generan los reportes PDF y Excel con evidencia, corrección propuesta y hojas señaladas.",
], "Los pasos resaltados son automáticos; la decisión sobre cada hallazgo sigue siendo del revisor.", destacado={1, 2, 3}, por_fila=3)

# ---------------- Revisión de planos: arquitectura ----------------
fig, ax = lienzo(7.4, 5.6, ymin=0.0)
capas = [
    (0.92, "Presentación: interfaz Qt (PySide6) — Analizar planos, Hallazgos (visor, Información general, Cajetín y fechas, Cotas), Configuración; línea de comandos", CELESTE, AZUL),
    (0.77, "Orquestación: motor de análisis por plano, por juego y reanálisis, en un hilo de trabajo", RESALTE, BORDE_RES),
    (0.62, "Lectura y extracción: IDW sin Inventor, PDF vectorial, OCR de Windows, relectura de escaneos, contraste OCR, estructura de la hoja, cajetín, cotas, globos, detector de símbolos (red ONNX)", CELESTE, AZUL),
    (0.47, "Análisis y verificación: lista DM de 103 puntos, plano modelo, reglas de ingeniería (ISO 286-1), ortografía, juego de planos, comparación de revisiones", CELESTE, AZUL),
    (0.32, "Modelo y persistencia: modelo.json por análisis, base SQLite (análisis, hallazgos, historial), configuración JSON", CELESTE, AZUL),
    (0.17, "Salida: reportes PDF, Excel y Markdown; hojas anotadas con los hallazgos numerados", CELESTE, AZUL),
]
for y, t, f, b in capas:
    caja(ax, 0.5, y, 0.94, 0.11, t, 100, 7.2, relleno=f, borde=b, negrita=(f == RESALTE))
for y1, y2 in [(0.865, 0.825), (0.715, 0.675), (0.565, 0.525), (0.415, 0.375), (0.265, 0.225)]:
    flecha(ax, (0.5, y1), (0.5, y2))
nota(ax, 0.06, "Todo se ejecuta en el equipo del revisor; ningún dato sale de él. Recursos: modelo ONNX, diccionarios, abreviaturas de la Guía y script del OCR.")
guardar(fig, "fig_arq_planos.png")

# ---------------- Revisión de planos: red del detector ----------------
fig, ax = lienzo(7.6, 3.6, ymin=0.0)
bloques = [("Entrada: hoja a 6 px/mm, mosaico de 1536 px", 0.06), ("Bloque 1: 16 canales, escala 1/2", 0.19), ("Bloque 2: 32 canales, escala 1/4", 0.31), ("Bloque 3: 64 canales, escala 1/8", 0.43), ("Bloque 4: 96 canales, escala 1/16", 0.55), ("Bloque 5: 128 canales, escala 1/32", 0.67)]
for t, x in bloques:
    caja(ax, x, 0.78, 0.105, 0.24, t, 13, 6.6)
for i in range(len(bloques) - 1):
    flecha(ax, (bloques[i][1] + 0.05, 0.78), (bloques[i + 1][1] - 0.05, 0.78))
caja(ax, 0.55, 0.36, 0.52, 0.16, "Pirámide de rasgos (FPN): laterales 1×1 a 64 canales, subida ×2 y suma de c5→c4→c3→c2; salida cada 4 px", 60, 7.0, relleno=RESALTE, borde=BORDE_RES, negrita=True)
for x in (0.31, 0.43, 0.55, 0.67):
    flecha(ax, (x, 0.67), (min(max(x, 0.33), 0.78), 0.445))
caja(ax, 0.92, 0.62, 0.15, 0.13, "Calor: 6 clases (sigmoide)", 16, 6.8)
caja(ax, 0.92, 0.40, 0.15, 0.13, "Tamaño: ancho y alto", 16, 6.8)
caja(ax, 0.92, 0.18, 0.15, 0.13, "Desplazamiento del centro", 16, 6.8)
for y in (0.62, 0.40, 0.18):
    flecha(ax, (0.81, 0.36), (0.845, y))
nota(ax, 0.04, "860 250 parámetros; clases: globo, marco GD&T, símbolo de dato, soldadura, proyección de tercer y de primer ángulo.")
guardar(fig, "tec_red_planos.png")

# ---------------- Revisión de planos: lectura antes y después (dos series) ----------------
partes = ["Cajetín", "Notas", "Cotas", "Globos", "Zonas", "Símbolos"]
antes = [80 / 201, 65 / 162, 381 / 815, 136 / 175, 90 / 188, 44 / 72]
despues = [193 / 201, 162 / 162, 812 / 816, 175 / 175, 188 / 188, 72 / 72]
antes = [v * 100 for v in antes]; despues = [v * 100 for v in despues]
x = np.arange(len(partes)); w = 0.36
fig, ax = plt.subplots(figsize=(6.6, 3.2))
ax.bar(x - w / 2 - 0.01, antes, width=w, color=S1, edgecolor="white", linewidth=2, zorder=3, label="Versión 2.3.1")
ax.bar(x + w / 2 + 0.01, despues, width=w, color=S2, edgecolor="white", linewidth=2, zorder=3, label="Versión 2.4.0 en adelante")
for i in range(len(partes)):
    ax.text(x[i] - w / 2, antes[i] + 2, f"{antes[i]:.0f}", ha="center", fontsize=7.8, color=TXT)
    ax.text(x[i] + w / 2, despues[i] + 2, f"{despues[i]:.0f}", ha="center", fontsize=7.8, color=TXT, fontweight="bold")
ax.set_xticks(x, partes)
ax.set_ylim(0, 118)
ax.set_ylabel("% leído igual a la verdad", fontsize=8.5, color=TXT2)
_ejes(ax)
ax.legend(fontsize=7.6, frameon=False, loc="upper left", ncol=2, bbox_to_anchor=(0, 1.13))
fig.text(0.01, -0.03, "18 PDF reales de desarrollo con verdad transcrita a mano. En 4 hojas de control no usadas para ajustar: cajetín 40/40 y cotas 138/138.", fontsize=7.0, color=TXT2)
guardar(fig, "fig_lectura_planos.png")
print("ok7")

# ---------------- Cronograma ejecutado (dos categorías) ----------------
import datetime as _dt
def _d(s):
    return _dt.date(2026, int(s[3:5]), int(s[0:2])).toordinal()
filas_g = [
    ("Subproyecto 1: marcaciones", [("11/05", "31/07", S1), ("01/08", "02/12", S2)]),
    ("Subproyecto 3: OPP-S", [("01/08", "28/10", S1), ("29/10", "01/12", S2)]),
    ("Subproyecto 4: revisión de planos", [("12/10", "25/11", S1), ("26/11", "03/12", S2)]),
]
fig, ax = plt.subplots(figsize=(6.6, 2.4))
for i, (nombre, segs) in enumerate(filas_g):
    y = len(filas_g) - 1 - i
    for ini, fin, col in segs:
        ax.barh(y, _d(fin) - _d(ini), left=_d(ini), height=0.5, color=col, edgecolor="white", linewidth=2, zorder=3)
ax.set_yticks(range(len(filas_g)), [f[0] for f in filas_g][::-1], fontsize=8)
meses = [("01/05", "May"), ("01/06", "Jun"), ("01/07", "Jul"), ("01/08", "Ago"), ("01/09", "Sep"), ("01/10", "Oct"), ("01/11", "Nov"), ("01/12", "Dic")]
ax.set_xticks([_d(m) for m, _ in meses], [n for _, n in meses], fontsize=8)
ax.axvline(_d("30/10"), color=TXT2, lw=1, ls="--", zorder=4)
ax.text(_d("30/10"), 2.55, "Cierre de la práctica (30/10)", fontsize=7, color=TXT2, ha="center")
ax.set_xlim(_d("01/05"), _d("10/12"))
for s_ in ("top", "right", "left"):
    ax.spines[s_].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=S1, label="Levantamiento, desarrollo y pruebas"), Patch(color=S2, label="Operación, mejoras y consolidación")],
          fontsize=7.4, frameon=False, loc="upper left", ncol=2, bbox_to_anchor=(0, 1.32))
guardar(fig, "fig_cronograma_ejecutado.png")
print("ok8")
