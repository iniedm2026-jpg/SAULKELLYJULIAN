"""Genera las figuras del informe (diagramas y gráficas) en PNG."""
import os
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

SALIDA = "D:/ClaudeTemp/InformeFinal/figuras"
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


