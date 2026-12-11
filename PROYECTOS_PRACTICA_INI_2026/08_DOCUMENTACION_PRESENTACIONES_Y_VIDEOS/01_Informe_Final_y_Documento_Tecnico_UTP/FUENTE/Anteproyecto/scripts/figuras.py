"""Genera las figuras del informe (diagramas y gráficas) en PNG."""
import os
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

SALIDA = sys.argv[1]
os.makedirs(SALIDA, exist_ok=True)
plt.rcParams["font.family"] = "Arial"

AZUL = "#123B5D"
CELESTE = "#E8F0F8"
RESALTE = "#FFF4D6"
BORDE_RES = "#B7791F"
VERDE_F = "#DDF3E8"
VERDE_B = "#1B7F4B"
GRIS = "#52514E"
SERIE = "#2A78D6"
TINTA = "#0B0B0B"


def caja(ax, x, y, w, h, texto, ancho=22, fs=8.0, relleno=CELESTE, borde=AZUL, negrita=False, lw=1.2):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.008,rounding_size=0.015",
                                fc=relleno, ec=borde, lw=lw, zorder=3))
    ax.text(x, y, "\n".join(textwrap.wrap(texto, ancho)), ha="center", va="center", fontsize=fs, color=AZUL,
            fontweight="bold" if negrita else "normal", linespacing=1.15, zorder=4)


def linea(ax, puntos, flecha_final=True, color=AZUL):
    xs, ys = zip(*puntos)
    if flecha_final and len(puntos) >= 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=1.1, zorder=2, solid_capstyle="butt")
        ax.add_patch(FancyArrowPatch(puntos[-2], puntos[-1], arrowstyle="-|>", mutation_scale=10, lw=1.1,
                                     color=color, shrinkA=0, shrinkB=0, zorder=2))
    else:
        ax.plot(xs, ys, color=color, lw=1.1, zorder=2)


def flecha(ax, p1, p2, curva=0.0, doble=False):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="<|-|>" if doble else "-|>", mutation_scale=10, lw=1.1,
                                 color=AZUL, connectionstyle=f"arc3,rad={curva}", shrinkA=1, shrinkB=1, zorder=2))


def etiqueta(ax, x, y, texto, ancho=24, fs=7.0, ha="center"):
    ax.text(x, y, "\n".join(textwrap.wrap(texto, ancho)), ha=ha, va="center", fontsize=fs, color=GRIS,
            style="italic", zorder=5, bbox=dict(fc="white", ec="none", pad=0.8))


def lienzo(ancho, alto, ymin=0.0, xmax=1.02):
    fig, ax = plt.subplots(figsize=(ancho, alto))
    ax.set_xlim(-0.02, xmax)
    ax.set_ylim(ymin, 1)
    ax.axis("off")
    return fig, ax


def nota(ax, y, texto):
    ax.text(0.0, y, texto, fontsize=7.0, color=GRIS, ha="left", va="center")


def guardar(fig, nombre):
    fig.savefig(os.path.join(SALIDA, nombre), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------- Figura: estructura organizativa ----------------
fig, ax = lienzo(7.2, 7.0, ymin=-0.05)
caja(ax, 0.5, 0.95, 0.74, 0.06, "Oficina de la Administradora (Administradora y Subadministrador)", 80, 8.0, negrita=True)
of = ["Oficina de Asesoría Jurídica", "Oficina de Asuntos Corporativos", "Oficina de Proyectos Hídricos",
      "Oficina de Comunicación e Imagen Corporativa"]
xo = [0.125, 0.375, 0.625, 0.875]
linea(ax, [(0.5, 0.92), (0.5, 0.87)], False)
linea(ax, [(xo[0], 0.87), (xo[-1], 0.87)], False)
for x, t in zip(xo, of):
    linea(ax, [(x, 0.87), (x, 0.84)])
    caja(ax, x, 0.8, 0.22, 0.08, t, 22, 7.5)
fila_a = ["Vicepresidencia de Administración del Recurso Hídrico", "Vicepresidencia de Capital Humano",
          "Vicepresidencia de Finanzas"]
fila_b = ["Vicepresidencia de Infraestructura e Ingeniería", "Vicepresidencia de Operaciones",
          "Vicepresidencia de Transformación Digital"]
xv = [0.2, 0.5, 0.8]
linea(ax, [(0.5, 0.87), (0.5, 0.69)], False)
linea(ax, [(xv[0], 0.69), (xv[-1], 0.69)], False)
for x, t in zip(xv, fila_a):
    linea(ax, [(x, 0.69), (x, 0.665)])
    caja(ax, x, 0.62, 0.26, 0.085, t, 26, 7.6)
linea(ax, [(0.35, 0.69), (0.35, 0.53)], False)
linea(ax, [(xv[0], 0.53), (xv[-1], 0.53)], False)
for x, t in zip(xv, fila_b):
    linea(ax, [(x, 0.53), (x, 0.505)])
    destacado = "Infraestructura" in t
    caja(ax, x, 0.46, 0.26, 0.085, t, 26, 7.6, relleno=RESALTE if destacado else CELESTE,
         borde=BORDE_RES if destacado else AZUL, negrita=destacado)
cadena = [("División de Ingeniería (INI)", 0.31), ("Sección de Ingeniería Electromecánica (INIE)", 0.18),
          ("Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE)", 0.05)]
ytop = 0.4175
for t, y in cadena:
    linea(ax, [(0.2, ytop), (0.2, y + 0.04)])
    final = "INIE-EE" in t
    caja(ax, 0.2, y, 0.34, 0.08, t, 34, 7.8, relleno="#FDE3B3" if final else RESALTE, borde=BORDE_RES, negrita=True,
         lw=1.8 if final else 1.2)
    ytop = y - 0.04
nota(ax, -0.035, "Elementos resaltados: dependencia donde se ubica el equipo en el que se desarrolla la práctica profesional.")
guardar(fig, "fig01_organigrama.png")


# ---------------- Figuras de procesos ----------------
def proceso(nombre, pasos, nota_txt, destacado=None, por_fila=4):
    filas = (len(pasos) + por_fila - 1) // por_fila
    alto_fila = 1.55
    fig, ax = lienzo(7.4, alto_fila * filas + 0.45, ymin=0)
    gap = 0.06
    w = (1 - gap * (por_fila - 1)) / por_fila
    h = 0.62 / filas
    pos = []
    for i, p in enumerate(pasos):
        f, c = divmod(i, por_fila)
        if f % 2 == 1:
            c = por_fila - 1 - c
        x = w / 2 + c * (w + gap)
        y = 1 - (f + 0.5) * (0.86 / filas) - 0.02
        d = destacado and i in destacado
        caja(ax, x, y, w, h, f"{i + 1}. {p}", 23, 7.5, relleno=RESALTE if d else CELESTE, borde=BORDE_RES if d else AZUL)
        pos.append((x, y))
    for i in range(len(pos) - 1):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if abs(y1 - y2) < 1e-9:
            s = 1 if x2 > x1 else -1
            flecha(ax, (x1 + s * w / 2, y1), (x2 - s * w / 2, y2))
        else:
            flecha(ax, (x1, y1 - h / 2), (x2, y2 + h / 2))
    nota(ax, 0.02, nota_txt)
    guardar(fig, nombre)


proceso("fig02_asis_marcaciones.png", [
    "El colaborador marca entrada, descanso y salida en Turnos de Microsoft Teams.",
    "El supervisor obtiene manualmente los registros del período.",
    "El supervisor revisa en Excel horarios, descansos, horas extra y ausencias.",
    "El supervisor aclara cada inconsistencia por correo o chat.",
    "El supervisor corrige los registros y consolida el reporte.",
    "El reporte se archiva sin un registro estructurado de los ajustes.",
], "Tareas manuales que se repiten por cada colaborador y por cada período de revisión.")

proceso("fig03_tobe_marcaciones.png", [
    "El flujo de la sección se ejecuta a diario y calcula el período según la recurrencia configurada.",
    "Se consultan los turnos y las marcaciones mediante Microsoft Graph.",
    "Se genera el reporte en Excel y se aplican los scripts de cálculo.",
    "Cada registro se evalúa con las reglas de validación.",
    "Las inconsistencias se confirman mediante tarjetas adaptables en Teams.",
    "El reporte se actualiza con la respuesta, la nota y la marca de revisado.",
    "El supervisor recibe la notificación y consulta el reporte en la aplicación.",
], "Los pasos resaltados concentran la validación automática y la interacción con los usuarios.", destacado={3, 4})

proceso("fig05_asis_opps.png", [
    "El equipo de diseño envía el plano arquitectónico a OPP-S por correo electrónico.",
    "OPP-S indica los dispositivos de seguridad de manera informal.",
    "Se repiten aclaraciones por correo o en reuniones entre ambas unidades.",
    "El diseño incorpora las indicaciones sin un registro centralizado de versiones ni decisiones.",
], "El ciclo de aclaraciones se repite hasta acordar la ubicación y la cantidad de dispositivos.")

# ---------------- Figura: arquitectura de marcaciones ----------------
fig, ax = lienzo(7.4, 5.6, ymin=-0.06)
caja(ax, 0.5, 0.94, 0.56, 0.08, "Usuarios: colaboradores, supervisores y administradores de las secciones", 60, 7.8)
caja(ax, 0.25, 0.75, 0.4, 0.1, "Power Apps: aplicación Documentos de Marcaciones (reportes, programación y administración)", 44, 7.6, negrita=True)
caja(ax, 0.75, 0.75, 0.4, 0.1, "Microsoft Teams: tarjetas adaptables y mensajes de seguimiento", 44, 7.6)
caja(ax, 0.5, 0.52, 0.8, 0.12, "Power Automate: revisión automática diaria por sección (16 flujos), reporte bajo demanda y reporte de horas", 80, 8.0, relleno=RESALTE, borde=BORDE_RES, negrita=True)
fila = [(0.115, "Microsoft Graph: consulta de turnos y marcaciones"),
        (0.372, "Excel Online y scripts de Office: cálculos y formato del reporte"),
        (0.628, "SharePoint: biblioteca de reportes y listas de configuración y usuarios"),
        (0.885, "Power BI: modelo de horas registradas por proyecto")]
for x, t in fila:
    caja(ax, x, 0.27, 0.23, 0.12, t, 24, 7.4)
    flecha(ax, (x, 0.46), (x, 0.33), doble=True)
caja(ax, 0.115, 0.06, 0.23, 0.1, "Turnos (Shifts) de Microsoft Teams", 24, 7.4)
flecha(ax, (0.115, 0.21), (0.115, 0.11))
flecha(ax, (0.25, 0.9), (0.25, 0.8), doble=True)
flecha(ax, (0.75, 0.9), (0.75, 0.8), doble=True)
flecha(ax, (0.25, 0.7), (0.25, 0.58))
flecha(ax, (0.75, 0.7), (0.75, 0.58), doble=True)
nota(ax, -0.035, "La aplicación también consulta directamente la biblioteca y las listas de SharePoint.")
guardar(fig, "fig04_arquitectura_marcaciones.png")

# ---------------- Figura: ciclo de estados OPP-S ----------------
fig, ax = lienzo(7.6, 4.6, ymin=-0.02, xmax=1.08)
P = {"P1": (0.11, 0.78, "Pendiente por asignar especialista"), "P2": (0.37, 0.78, "En revisión"),
     "P3": (0.63, 0.78, "Pendiente aprobación"), "P4": (0.89, 0.78, "Completado"),
     "P5": (0.63, 0.27, "Comentarios rechazados"), "P6": (0.89, 0.27, "Pendiente de aprobación posterior a rechazo")}
for k, (x, y, t) in P.items():
    if k == "P4":
        caja(ax, x, y, 0.2, 0.13, t, 18, 8, relleno=VERDE_F, borde=VERDE_B, negrita=True)
    elif k == "P5":
        caja(ax, x, y, 0.2, 0.13, t, 18, 8, relleno=RESALTE, borde=BORDE_RES, negrita=True)
    else:
        caja(ax, x, y, 0.2, 0.13, t, 18, 8, negrita=True)
flecha(ax, (0.21, 0.78), (0.27, 0.78)); etiqueta(ax, 0.24, 0.94, "Supervisor de OPP-S asigna especialista", 22)
flecha(ax, (0.47, 0.78), (0.53, 0.78)); etiqueta(ax, 0.5, 0.94, "Especialista indica dispositivos y finaliza", 22)
flecha(ax, (0.73, 0.78), (0.79, 0.78)); etiqueta(ax, 0.76, 0.94, "Diseño aprueba todas las imágenes", 20)
flecha(ax, (0.63, 0.715), (0.63, 0.335)); etiqueta(ax, 0.52, 0.53, "Diseño rechaza con motivo", 14)
flecha(ax, (0.73, 0.29), (0.79, 0.29)); etiqueta(ax, 0.76, 0.44, "OPP-S corrige y reenvía", 14)
flecha(ax, (0.89, 0.335), (0.89, 0.715)); etiqueta(ax, 1.0, 0.53, "Diseño aprueba", 10)
flecha(ax, (0.85, 0.205), (0.67, 0.205), curva=-0.45); etiqueta(ax, 0.76, 0.06, "Diseño rechaza nuevamente", 26)
nota(ax, -0.01, "Cada cambio de estado genera un registro de trazabilidad con adjuntos y comentarios, y una notificación por correo.")
guardar(fig, "fig06_estados_opps.png")

# ---------------- Figura: arquitectura OPP-S ----------------
fig, ax = lienzo(7.4, 4.8, ymin=0.08)
caja(ax, 0.5, 0.94, 0.6, 0.08, "Usuarios: equipo de diseño (INI), supervisor y especialistas de OPP-S", 70, 7.8)
caja(ax, 0.5, 0.76, 0.4, 0.11, "Power Apps: aplicación OPP-S (inicio, creación, editor de imágenes, editor de PDF y trazabilidad)", 44, 7.6, negrita=True)
caja(ax, 0.88, 0.76, 0.22, 0.1, "Office 365 Users: búsqueda de personas", 22, 7.4)
caja(ax, 0.5, 0.53, 0.62, 0.11, "Power Automate: 13 flujos (creación, asignación, edición, aprobación, consolidado y trazabilidad)", 60, 7.9, relleno=RESALTE, borde=BORDE_RES, negrita=True)
fila = [(0.13, "SharePoint: listas y bibliotecas del proceso"),
        (0.38, "Adobe PDF Services: PDF a imagen y HTML a PDF"),
        (0.62, "Excel Online y script de Office: empaquetado del consolidado"),
        (0.87, "Outlook: notificaciones de cada etapa")]
for x, t in fila:
    caja(ax, x, 0.25, 0.23, 0.15, t, 22, 7.3)
for x, _ in fila[1:3]:
    flecha(ax, (x, 0.475), (x, 0.325))
flecha(ax, (0.81, 0.5), (0.87, 0.325))
flecha(ax, (0.2, 0.475), (0.16, 0.325), doble=True)
flecha(ax, (0.5, 0.9), (0.5, 0.815), doble=True)
flecha(ax, (0.5, 0.705), (0.5, 0.585), doble=True)
flecha(ax, (0.7, 0.76), (0.77, 0.76))
linea(ax, [(0.3, 0.76), (0.06, 0.76), (0.06, 0.325)])
nota(ax, 0.12, "La aplicación lee y escribe directamente en SharePoint y delega en los flujos los archivos, las conversiones y las notificaciones.")
guardar(fig, "fig07_arquitectura_opps.png")


# ---------------- Gráficas ----------------
def grafica_barras(nombre, etiquetas, valores, titulo_y, nota_txt, formato="{:.0f}"):
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    xs = list(range(len(valores)))
    ax.bar(xs, valores, width=0.55, color=SERIE, edgecolor="white", linewidth=2, zorder=3)
    ax.set_xticks(xs, etiquetas, fontsize=8.5, color=TINTA)
    ax.tick_params(axis="y", labelsize=8, colors=GRIS, length=0)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel(titulo_y, fontsize=8.5, color=GRIS)
    ax.grid(axis="y", color="#E3E2DE", lw=0.8, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#BDBCB7")
    for i, v in enumerate(valores):
        ax.text(i, v + max(valores) * 0.03, formato.format(v), ha="center", va="bottom", fontsize=8.5, color=TINTA,
                fontweight="bold")
    ax.set_ylim(0, max(valores) * 1.18)
    fig.text(0.01, -0.03, nota_txt, fontsize=7.2, color=GRIS)
    guardar(fig, nombre)


grafica_barras("fig08_reportes_mes.png", ["Jun 2026", "Jul 2026", "Ago 2026", "Sep 2026", "Oct 2026*"],
               [7, 25, 110, 82, 67], "Archivos generados", "* Octubre incluye registros hasta el 23 de octubre de 2026.")
grafica_barras("fig09_fallas_opps.png", ["15-sep", "22-sep", "29-sep", "06-oct", "20-oct"],
               [19.4, 11.6, 6.0, 11.3, 6.3], "Ejecuciones fallidas (%)",
               "Semanas identificadas por su lunes. No se registraron ejecuciones en la semana del 13 de octubre.",
               formato="{:.1f} %")
print("ok")
