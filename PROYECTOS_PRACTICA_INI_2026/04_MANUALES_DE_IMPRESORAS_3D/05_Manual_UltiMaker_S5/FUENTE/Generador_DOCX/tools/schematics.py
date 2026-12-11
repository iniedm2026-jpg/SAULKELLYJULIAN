"""Labeled explanatory schematics (not photos) for the UltiMaker S5 manual."""
import os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon, FancyArrowPatch, Ellipse, Wedge, Arc
import numpy as np

OUT = os.environ.get('SCHEM_OUT') or os.path.join(sys.argv[1], 'work', 'fig')
from matplotlib.axes import Axes
K = float(os.environ.get('SCHEM_K', '1.0'))
_orig_text = Axes.text
def _k_text(self, x, y, s, *a, **kw):
    fs = kw.pop('fontsize', None) or kw.pop('size', None) or plt.rcParams['font.size']
    kw['fontsize'] = fs * K
    return _orig_text(self, x, y, s, *a, **kw)
Axes.text = _k_text
_orig_ann = Axes.annotate
def _k_ann(self, text, *a, **kw):
    fs = kw.pop('fontsize', None) or plt.rcParams['font.size']
    kw['fontsize'] = fs * K
    return _orig_ann(self, text, *a, **kw)
Axes.annotate = _k_ann
os.makedirs(OUT, exist_ok=True)
plt.rcParams['font.family'] = 'Segoe UI'
plt.rcParams['font.size'] = 10

NAVY = '#1F3A5F'; TEAL = '#2A7F8E'; GREY = '#D9DEE5'; LGREY = '#EEF1F5'; MID = '#9AA5B1'
RED = '#C62828'; AMBER = '#E0A100'; GREEN = '#2E7D32'; OIL = '#1565C0'; GREASE = '#E65100'; WHITE = '#FFFFFF'


def fig(w, h):
    f, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, w * 10); ax.set_ylim(0, h * 10); ax.set_aspect('equal'); ax.axis('off')
    return f, ax


def tag(ax, w, h, extra='no a escala'):
    ax.text(0, h * 10 + 1.2, f'ESQUEMA · no es una fotografía · {extra}', fontsize=7.5, color=WHITE,
            ha='left', va='bottom', fontweight='bold', clip_on=False,
            bbox=dict(boxstyle='round,pad=0.35', fc=TEAL, ec='none'))


def box(ax, x, y, w, h, text='', fc=LGREY, ec=NAVY, lw=1.4, fs=9, tc=NAVY, bold=False, r=0.8, ls='-', ha='center', zorder=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw, ls=ls, zorder=zorder)
    ax.add_patch(p)
    if text:
        tx = x + w / 2 if ha == 'center' else x + 1
        ax.text(tx, y + h / 2, text, ha=ha, va='center', fontsize=fs, color=tc,
                fontweight='bold' if bold else 'normal', zorder=zorder + 1, linespacing=1.2)
    return p


def arrow(ax, x1, y1, x2, y2, color=NAVY, lw=1.6, style='-|>', ms=12, ls='-', zorder=4, rad=0):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=ms, color=color, lw=lw,
                        linestyle=ls, zorder=zorder, connectionstyle=f'arc3,rad={rad}')
    ax.add_patch(a)


def callout(ax, text, xy, xytext, fs=8.5, color=NAVY, ha='left', bold=False):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, color=color, ha=ha, va='center',
                fontweight='bold' if bold else 'normal', linespacing=1.15,
                arrowprops=dict(arrowstyle='-', color=color, lw=1.0, shrinkA=2, shrinkB=0),
                bbox=dict(boxstyle='round,pad=0.25', fc=WHITE, ec=color, lw=0.8), zorder=10)
    ax.add_patch(Circle(xy, 0.45, color=color, zorder=11))


def num(ax, x, y, n, color=RED, r=1.3, fs=9):
    ax.add_patch(Circle((x, y), r, color=color, zorder=12))
    ax.text(x, y, str(n), ha='center', va='center', color=WHITE, fontsize=fs, fontweight='bold', zorder=13)


def save(f, name):
    f.savefig(os.path.join(OUT, name), bbox_inches='tight', pad_inches=0.08, facecolor='white')
    plt.close(f)
    print(name)


# ---------------------------------------------------------------- E01 rear block map
def rear():
    W, H = 16, 10
    f, ax = fig(W, H); tag(ax, W, H, 'vista posterior simplificada')
    box(ax, 20, 8, 120, 78, fc='#F7F8FA', ec=NAVY, lw=2, r=2)
    ax.text(80, 80, 'Panel posterior de la UltiMaker S5 (visto desde atrás)', ha='center', fontsize=10, color=NAVY, fontweight='bold')
    # feeders: seen from behind, feeder 2 left, feeder 1 right
    box(ax, 26, 50, 18, 20, 'Alimentador\n2', fc=GREY, bold=True, zorder=3)
    box(ax, 116, 50, 18, 20, 'Alimentador\n1', fc=GREY, bold=True, zorder=3)
    for x in (35, 125):
        ax.plot([x, x], [70, 95], color=MID, lw=4, solid_capstyle='round', zorder=1)
        ax.plot([x, x], [70, 95], color=WHITE, lw=1.5, zorder=1)
    ax.text(80, 95.5, 'Tubos Bowden (tubos guía) hacia el cabezal', ha='center', fontsize=8.5, color=NAVY)
    # spool
    ax.add_patch(Circle((80, 44), 15, fc='#C9D3DF', ec=NAVY, lw=1.2, zorder=3))
    ax.add_patch(Circle((80, 44), 4, fc=WHITE, ec=NAVY, lw=1, zorder=4))
    ax.text(80, 64, 'Soporte de bobina doble\n(con lector NFC)', ha='center', fontsize=7.8, color=NAVY, zorder=5)
    ax.text(80, 27.5, 'Bobina 2: más cerca del panel\nBobina 1: sobre la guía de material', ha='center', va='top', fontsize=7.2, color=NAVY, zorder=5)
    ax.plot([67, 52, 35, 35], [38, 36, 42, 50], color='#8A6100', lw=1.5, ls='--', zorder=2)
    ax.plot([93, 108, 125, 125], [38, 36, 42, 50], color=TEAL, lw=1.5, ls='--', zorder=2)
    ax.text(47, 33, 'material 2 →\nalimentador 2\n(entra por abajo)', fontsize=7.2, color='#8A6100', ha='center', va='top')
    ax.text(113, 33, 'material 1 →\nalimentador 1\n(entra por abajo)', fontsize=7.2, color=TEAL, ha='center', va='top')
    y = 10
    box(ax, 23, y, 14, 9, 'Ventilador\ndel sistema', fc=WHITE, ec=TEAL, fs=6.8, ls='--', zorder=3)
    box(ax, 42, y, 22, 9, 'Toma NFC\n(cable del soporte)', fc=WHITE, ec=TEAL, fs=6.8, ls='--', zorder=3)
    box(ax, 82, y, 16, 9, 'Puerto\nEthernet', fc=WHITE, ec=TEAL, fs=6.8, ls='--', zorder=3)
    box(ax, 101, y, 14, 9, 'Ventilador\ndel sistema', fc=WHITE, ec=TEAL, fs=6.8, ls='--', zorder=3)
    box(ax, 118, y, 20, 9, 'Toma de corriente\n+ interruptor', fc='#FDECEA', ec=RED, fs=6.8, zorder=3)
    ax.text(80, 2, 'Disposición según la figura de componentes del manual de usuario (2018). Verifique el número marcado en cada alimentador '
            'antes de intervenir.', ha='center', fontsize=7.2, color='#555555', style='italic')
    save(f, 'esq_posterior.png')


# ---------------------------------------------------------------- E02 filament path
def path():
    W, H = 17, 8.6
    f, ax = fig(W, H); tag(ax, W, H)
    ax.text(85, 80, 'Recorrido del filamento — S5 sin Material Station', fontsize=10.5, color=NAVY, fontweight='bold', ha='center')
    steps = [('Bobina en el\nsoporte\n(lector NFC)', GREY), ('Alimentador\n(rueda moleteada,\nsensor de flujo,\ntensor, palanca)', GREY),
             ('Collar + clip\n(extremo\nalimentador)', '#FFF4D6'), ('Tubo Bowden\n(tubo guía)', GREY),
             ('Collar + clip\n(extremo\ncabezal)', '#FFF4D6'), ('Print core\n(calentador\ny tobera)', GREY), ('Placa de\nimpresión', '#E8F1FA')]
    x = 2; ws = 21.5
    for i, (t, c) in enumerate(steps):
        box(ax, x, 50, ws, 22, t, fc=c, fs=8)
        num(ax, x + 2, 70.5, i + 1, r=1.6, fs=8)
        if i < len(steps) - 1:
            arrow(ax, x + ws + 0.3, 61, x + ws + 2.2, 61)
        x += ws + 2.5
    ax.text(85, 44, 'Diagnóstico «el filamento no avanza»: revise en este orden 1 → 2 → 4 → 6 (bobina, agarre, tubo, tobera).',
            ha='center', fontsize=8.5, color=RED, fontweight='bold')
    ax.text(85, 34, 'Con Material Station (Pro Bundle) — opcional', fontsize=10, color=NAVY, fontweight='bold', ha='center')
    steps2 = [('Bobina en bahía\n(A–F) con NFC', GREY), ('Prealimentador\n(entrada 1 o 2)', GREY), ('Desacoplador', GREY),
              ('Tubo Bowden', GREY), ('Alimentador de\nla impresora', GREY), ('Tubo Bowden →\ncabezal → print core', GREY)]
    x = 6; ws = 23.5
    for i, (t, c) in enumerate(steps2):
        box(ax, x, 8, ws, 18, t, fc=c, fs=8)
        if i < len(steps2) - 1:
            arrow(ax, x + ws + 0.3, 17, x + ws + 3, 17)
        x += ws + 3.5
    ax.text(85, 2.5, 'Con Material Station los materiales se precargan y se cargan/descargan automáticamente; los procedimientos manuales de carga cambian.',
            ha='center', fontsize=7.5, color='#555555', style='italic')
    save(f, 'esq_ruta_filamento.png')


# ---------------------------------------------------------------- E03 collet and clip
def collet():
    W, H = 16, 8
    f, ax = fig(W, H); tag(ax, W, H)
    def assembly(ox, clip=True, title=''):
        # housing (feeder top or print head top)
        ax.add_patch(Rectangle((ox, 10), 30, 22, fc=GREY, ec=NAVY, lw=1.4))
        ax.text(ox + 15, 13, 'Alimentador / cabezal', ha='center', fontsize=7.5, color=NAVY)
        # collet
        fy = 35.5 if clip else 32
        ax.add_patch(Rectangle((ox + 10, fy), 10, 3.5, fc='#B0BEC5', ec=NAVY, lw=1.2))  # flange
        ax.add_patch(Rectangle((ox + 11.5, 22), 7, 10, fc='#CFD8DC', ec=NAVY, lw=1.0))
        # tube
        ax.add_patch(Rectangle((ox + 13, 20), 4, 40, fc=WHITE, ec=MID, lw=1.2, zorder=3))
        ax.plot([ox + 15, ox + 15], [20, 60], color=TEAL, lw=1, zorder=4)
        if clip:
            ax.add_patch(Rectangle((ox + 8, 32), 14, 3.2, fc='#263238', ec='#263238', zorder=5))
        ax.text(ox + 15, 66, title, ha='center', fontsize=9, color=NAVY, fontweight='bold')
    assembly(8, True, 'Montado y asegurado')
    callout(ax, 'Clip de sujeción (abrazadera):\nva entre el collar y la pieza;\nimpide que el collar baje', (8 + 21, 33.6), (8 + 34, 48))
    callout(ax, 'Collar de acoplamiento\n(se presiona hacia abajo\npara liberar el tubo)', (8 + 19, 37.5), (8 + 34, 28))
    callout(ax, 'Tubo Bowden', (8 + 17, 50), (8 + 34, 62))
    assembly(92, False, 'Para retirar el tubo')
    num(ax, 86, 52, 1); ax.text(84, 52, 'Quite el clip', fontsize=8.5, color=NAVY, va='center', ha='right')
    arrow(ax, 101, 30, 101, 35, color=RED, style='<|-', lw=2)
    num(ax, 86, 38, 2); ax.text(84, 38, 'Presione el collar', fontsize=8.5, color=NAVY, va='center', ha='right')
    arrow(ax, 115, 45, 115, 58, color=RED, lw=2)
    num(ax, 124, 52, 3); ax.text(127, 52, 'Tire del tubo\nhacia arriba', fontsize=8.5, color=NAVY, va='center')
    ax.text(80, 3, 'Al reinstalar: inserte el tubo hasta el fondo (extremo achaflanado hacia el alimentador) y vuelva a colocar el clip.',
            ha='center', fontsize=8, color='#555555', style='italic')
    save(f, 'esq_collar_clip.png')


# ---------------------------------------------------------------- E04 print cores
def cores():
    W, H = 17, 9
    f, ax = fig(W, H); tag(ax, W, H, 'forma simplificada')
    def core(ox, label, sub, col):
        ax.add_patch(Rectangle((ox, 30), 16, 40, fc=WHITE, ec=NAVY, lw=1.6))
        ax.add_patch(Rectangle((ox + 16, 50), 3, 18, fc='#C9A227', ec=NAVY, lw=0.8))  # contacts at back
        ax.add_patch(Rectangle((ox - 2, 64), 10, 4, fc='#263238', ec='#263238'))     # lever
        ax.add_patch(Rectangle((ox + 4, 20), 8, 10, fc='#B0BEC5', ec=NAVY, lw=1.2))   # heater block
        ax.add_patch(Polygon([[ox + 6, 20], [ox + 10, 20], [ox + 8, 15]], fc='#8D6E63', ec=NAVY, lw=1))  # nozzle
        box(ax, ox + 2, 40, 12, 10, label, fc=col, ec=NAVY, fs=11, bold=True, tc=WHITE, r=0.6)
        ax.text(ox + 8, 9, sub, ha='center', va='top', fontsize=8, color=NAVY, linespacing=1.2)
    core(12, 'AA', 'Materiales de construcción\nno abrasivos (PLA, Tough PLA,\nPETG, ABS, CPE, CPE+, Nylon,\nPC, TPU 95A, PP) y Breakaway\nTamaños: 0.25 · 0.4 · 0.8', NAVY)
    core(72, 'BB', 'Material de soporte\nPVA (BB 0.4 y 0.8)\nBreakaway (BB 0.4, desde\nCura 5.11)', TEAL)
    core(132, 'CC', 'Compuestos abrasivos\n(PET CF, Nylon CF Slide\ny compatibles de terceros)\nTobera resistente al desgaste\nTamaños: 0.4 · 0.6', '#6D4C41')
    callout(ax, 'Palanca negra\n(apretar hacia arriba\npara soltar/insertar)', (13, 66), (30, 80))
    callout(ax, 'Contactos PCB:\nNO tocar con\nlos dedos', (31, 60), (44, 44), color=RED)
    callout(ax, 'Tobera', (20, 16), (40, 24))
    callout(ax, 'Etiqueta con tipo\ny diámetro (p. ej. «AA 0.4»)', (80, 45), (96, 78))
    save(f, 'esq_printcores.png')


# ---------------------------------------------------------------- E05 build plate & clamps
def plate():
    W, H = 16, 10
    f, ax = fig(W, H); tag(ax, W, H, 'vista superior, posiciones aproximadas')
    ax.add_patch(Rectangle((30, 20), 100, 62, fc='#E3F2FD', ec=NAVY, lw=2))
    ax.text(80, 52, 'Placa de vidrio\n(vista desde arriba)', ha='center', va='center', fontsize=11, color=NAVY, fontweight='bold')
    ax.text(80, 86, 'PARTE TRASERA', ha='center', fontsize=9, color=NAVY)
    ax.text(80, 12, 'PARTE DELANTERA (puertas)', ha='center', fontsize=9, color=NAVY)
    for x in (34, 118):  # back clamps
        ax.add_patch(Rectangle((x, 78), 8, 5, fc='#78909C', ec=NAVY))
    for x in (34, 118):  # front clamps
        ax.add_patch(Rectangle((x, 17), 8, 6, fc='#FFB300', ec=NAVY))
    callout(ax, 'Abrazaderas traseras\n(sujetan el borde posterior)', (38, 81), (2, 92))
    callout(ax, 'Abrazaderas delanteras:\nabrir para retirar,\ncerrar SIEMPRE al instalar', (122, 20), (133, 34), color='#8A6100')
    # thumb wheels
    for (x, y, t, ls) in [(40, 30, 'Rueda delantera\nizquierda', '-'), (120, 30, 'Rueda delantera\nderecha', '-'), (80, 72, 'Rueda trasera', '--')]:
        ax.add_patch(Circle((x, y), 3.2, fc='white', ec=GREEN, lw=2, ls=ls))
        ax.text(x, y + 4.5, t, ha='center', va='bottom', fontsize=7.5, color=GREEN)
    arrow(ax, 80, 36, 80, 22, color=RED, lw=2.5)
    ax.text(84, 29, 'Retirar: deslizar hacia delante,\nsin levantar ni inclinar', fontsize=8, color=RED, va='center')
    ax.text(80, -2, 'Ruedas de ajuste bajo la placa (verde). Los puntos de medición de la nivelación manual son: 1 = atrás (se ajusta con la pantalla), '
            '2 = delante derecha, 3 = delante izquierda (con las ruedas).', ha='center', fontsize=7.3, color='#555555', style='italic', wrap=True)
    save(f, 'esq_placa_abrazaderas.png')


# ---------------------------------------------------------------- E06 calibration card
def card():
    W, H = 17, 6.6
    f, ax = fig(W, H); tag(ax, W, H, 'vista lateral')
    def nozzle(ox, oy):
        ax.add_patch(Rectangle((ox - 5, oy + 6), 10, 8, fc='#B0BEC5', ec=NAVY))
        ax.add_patch(Polygon([[ox - 2.5, oy + 6], [ox + 2.5, oy + 6], [ox, oy]], fc='#8D6E63', ec=NAVY))
    titles = ['1 · Nivelación aproximada', '2 · Ajuste fino con la tarjeta', '3 · Desplazamiento Z (tobera 2)']
    for i in range(3):
        ox = 25 + i * 55
        ax.text(ox, 60, titles[i], ha='center', fontsize=9.5, color=NAVY, fontweight='bold')
        ax.add_patch(Rectangle((ox - 22, 18), 44, 4, fc='#E3F2FD', ec=NAVY))
        ax.text(ox, 12, 'Placa de vidrio', ha='center', fontsize=7.5, color=NAVY)
        if i == 0:
            nozzle(ox, 32)
            ax.annotate('', xy=(ox + 8, 22), xytext=(ox + 8, 32), arrowprops=dict(arrowstyle='<->', color=RED, lw=1.5))
            ax.text(ox + 10, 27, '≈ 1 mm\nsin tocar', fontsize=8, color=RED, va='center')
        else:
            nozzle(ox, 22.6)
            ax.add_patch(Rectangle((ox - 16, 22), 30, 0.9, fc='#FFF59D', ec='#8A6100', lw=0.8, zorder=5))
            arrow(ax, ox - 18, 26, ox - 8, 26, color='#8A6100', style='<|-|>', lw=1.2, ms=8)
            ax.text(ox, 40, 'Tarjeta de calibración:\nleve fricción al moverla', ha='center', fontsize=7.8, color='#8A6100')
            if i == 2:
                ax.text(ox, 48, 'sin tocar las ruedas;\nsolo controles de pantalla', ha='center', fontsize=7.5, color=RED)
    ax.text(80, 2, 'No presione la placa mientras usa la tarjeta: falsea la medición. Use siempre la misma fricción en todos los puntos.',
            ha='center', fontsize=7.8, color='#555555', style='italic')
    save(f, 'esq_tarjeta_calibracion.png')


# ---------------------------------------------------------------- E07 XY reading
def xy():
    W, H = 16, 7
    f, ax = fig(W, H); tag(ax, W, H, 'numeración ilustrativa')
    def comb(ox, title, best):
        ax.text(ox + 30, 58, title, ha='center', fontsize=9.5, color=NAVY, fontweight='bold')
        for i in range(9):
            x = ox + 4 + i * 6.5
            off = (i - best) * 0.9
            ax.plot([x, x], [30, 44], color=NAVY, lw=2.4)
            ax.plot([x + off, x + off], [44, 52], color=AMBER, lw=2.4)
            ax.text(x, 25, str(i + 1), ha='center', fontsize=8, color='#333333')
        bx = ox + 4 + best * 6.5
        ax.add_patch(Rectangle((bx - 2.5, 28.5), 5, 25, fill=False, ec=RED, lw=1.8))
        ax.text(bx, 17, f'Mejor alineación → introducir «{best + 1}»', ha='center', fontsize=8, color=RED)
    comb(8, 'Cuadrícula X (sobre la hoja de calibración)', 5)
    comb(88, 'Cuadrícula Y (sobre la hoja de calibración)', 3)
    ax.text(80, 6, 'Azul = líneas de la tobera 1 · Ámbar = líneas de la tobera 2. Si duda entre dos valores, introduzca el intermedio (p. ej., 4.5).',
            ha='center', fontsize=8, color='#555555', style='italic')
    save(f, 'esq_xy_lectura.png')


# ---------------------------------------------------------------- E08 lift switch
def lift():
    W, H = 16, 8
    f, ax = fig(W, H); tag(ax, W, H, 'vista superior simplificada')
    ax.add_patch(Rectangle((10, 10), 140, 62, fill=False, ec=NAVY, lw=2))
    ax.text(80, 75, 'Marco de la impresora (vista superior)', ha='center', fontsize=9, color=NAVY)
    ax.text(80, 4, 'PARTE DELANTERA', ha='center', fontsize=8.5, color=NAVY)
    # head
    ax.add_patch(Rectangle((90, 34), 22, 18, fc=GREY, ec=NAVY, lw=1.6))
    ax.text(101, 43, 'Cabezal', ha='center', va='center', fontsize=8.5, color=NAVY)
    # lift switch on right side
    ax.add_patch(Rectangle((112, 40), 4, 6, fc=AMBER, ec=NAVY))
    # switch bay on right frame
    ax.add_patch(Rectangle((140, 36), 10, 14, fc=WHITE, ec=NAVY, lw=1.5))
    ax.text(140, 33, 'Bahía de\nconmutación', ha='right', va='top', fontsize=8, color=NAVY)
    callout(ax, 'Interruptor de elevación\n(lateral derecho del cabezal)', (116, 43), (100, 62))
    num(ax, 120, 24, 1); ax.text(123, 24, 'Mueva el interruptor\nhacia usted (al frente)', fontsize=8, color=NAVY, va='center')
    arrow(ax, 114, 39, 114, 30, color=RED, lw=2)
    num(ax, 22, 24, 2); ax.text(25, 24, 'Lleve el cabezal a mano hasta que el\ninterruptor encaje firmemente en la bahía', fontsize=8, color=NAVY, va='center')
    arrow(ax, 118, 52, 138, 46, color=RED, lw=2, rad=-0.2)
    save(f, 'esq_interruptor_elevacion.png')


# ---------------------------------------------------------------- E09 feeder
def feeder():
    W, H = 16, 10.5
    f, ax = fig(W, H); tag(ax, W, H, 'alimentador abierto, simplificado')
    # housing
    ax.add_patch(FancyBboxPatch((40, 15), 60, 70, boxstyle='round,pad=0,rounding_size=3', fc=LGREY, ec=NAVY, lw=2))
    for (x, y) in [(44, 81), (96, 81), (44, 19), (96, 19)]:
        ax.add_patch(Circle((x, y), 1.6, fc=MID, ec=NAVY))
    callout(ax, '4 tornillos de la carcasa\n(apretar en cruz)', (96, 81), (110, 92))
    # filament vertical path
    ax.plot([70, 70], [4, 98], color=TEAL, lw=3, zorder=3)
    ax.text(72, 5, 'Entrada del filamento (abajo)', fontsize=8, color=TEAL, va='center')
    # knurled wheel left of filament
    ax.add_patch(Circle((62, 50), 8, fc='#90A4AE', ec=NAVY, lw=1.5, zorder=4))
    for a in np.linspace(0, 2 * np.pi, 28, endpoint=False):
        ax.plot([62 + 8 * np.cos(a), 62 + 9.2 * np.cos(a)], [50 + 8 * np.sin(a), 50 + 9.2 * np.sin(a)], color=NAVY, lw=0.9, zorder=4)
    callout(ax, 'Rueda moleteada (tracción):\nlimpiar con cepillo pequeño', (57, 52), (4, 62))
    # flow sensor axis right
    ax.add_patch(Circle((77.5, 50), 6.5, fc=WHITE, ec=NAVY, lw=1.5, zorder=4))
    ax.add_patch(Circle((77.5, 50), 2, fc='#B0BEC5', ec=NAVY, zorder=5))
    callout(ax, 'Eje/rueda del sensor de flujo\n(gira con el filamento)', (80, 46), (104, 46))
    # tension bolt & indicator
    ax.add_patch(Rectangle((86, 60), 6, 18, fc=WHITE, ec=NAVY))
    for yy, t in [(76, 'mín.'), (69, 'medio'), (62, 'máx.')]:
        ax.plot([86, 88], [yy, yy], color=NAVY, lw=1)
    ax.add_patch(Rectangle((86.5, 68.4), 5, 1.4, fc=RED, ec=RED))
    callout(ax, 'Indicador de tensión:\nmarca central para materiales\nUltiMaker (tornillo superior)', (89, 69), (104, 66))
    # collet + tube top
    ax.add_patch(Rectangle((66, 85), 8, 5, fc='#CFD8DC', ec=NAVY))
    ax.add_patch(Rectangle((68, 90), 4, 10, fc=WHITE, ec=MID))
    callout(ax, 'Collar + clip + tubo Bowden', (70, 88), (4, 92))
    # lever
    ax.add_patch(Rectangle((32, 30), 8, 18, fc='#263238', ec='#263238'))
    callout(ax, 'Palanca del alimentador:\ndebe quedar ABAJO', (36, 36), (4, 30), color=RED)
    # bottom ring
    ax.add_patch(Rectangle((64, 15), 12, 3, fc='#B0BEC5', ec=NAVY))
    callout(ax, 'Anillo inferior: anote su\norientación al desmontar', (66, 16.5), (4, 14))
    # motor gear behind
    ax.add_patch(Circle((55, 30), 5, fill=False, ec=GREASE, lw=1.5, ls='--'))
    callout(ax, 'Engranajes (detrás, con grasa;\nsolo se acceden desmontando\nel alimentador del panel)', (59, 28), (104, 26), color=GREASE)
    save(f, 'esq_alimentador.png')


# ---------------------------------------------------------------- E10 ground filament
def ground():
    W, H = 16, 5.4
    f, ax = fig(W, H); tag(ax, W, H)
    def fil(oy, title, kind):
        ax.add_patch(FancyBboxPatch((10, oy), 120, 6, boxstyle='round,pad=0,rounding_size=3', fc='#E0F2F1', ec=TEAL, lw=1.5))
        ax.text(135, oy + 3, title, fontsize=8.5, color=NAVY, va='center', fontweight='bold')
        if kind == 'ok':
            for x in np.arange(20, 125, 4):
                ax.plot([x, x + 1], [oy + 6, oy + 5.2], color=TEAL, lw=0.8)
        else:
            ax.add_patch(Polygon([[55, oy + 6.05], [62, oy + 2.4], [80, oy + 2.4], [87, oy + 6.05]], fc=WHITE, ec=RED, lw=1.5, zorder=5))
            for x in np.arange(63, 80, 2):
                ax.plot([x, x + 0.7], [oy + 2.4, oy + 1.4], color=RED, lw=0.6, zorder=6)
            ax.text(71, oy - 3, 'muesca aplanada + polvo de filamento', ha='center', fontsize=7.8, color=RED)
    fil(34, 'Correcto: marcas finas y regulares', 'ok')
    fil(12, 'Filamento «mordido» (molido)', 'bad')
    ax.text(70, 1, 'Si aparece una muesca: pare, descargue, corte el tramo dañado, limpie alimentador y tubo, y revise la tobera.',
            ha='center', fontsize=7.8, color='#555555', style='italic')
    save(f, 'esq_filamento_mordido.png')


# ---------------------------------------------------------------- E11 head underside
def head():
    W, H = 16, 9.5
    f, ax = fig(W, H); tag(ax, W, H, 'vista desde abajo; izquierda/derecha como se ven desde el frente')
    ax.add_patch(FancyBboxPatch((45, 20), 70, 55, boxstyle='round,pad=0,rounding_size=3', fc=LGREY, ec=NAVY, lw=2))
    ax.text(80, 78, 'PARTE TRASERA', ha='center', fontsize=8.5, color=NAVY)
    ax.text(80, 12, 'PARTE DELANTERA', ha='center', fontsize=8.5, color=NAVY)
    # front fan bracket
    ax.add_patch(Rectangle((50, 20), 60, 14, fc='#CFD8DC', ec=NAVY, lw=1.4))
    ax.text(80, 27, 'Soporte del ventilador frontal (se abre hacia delante)', ha='center', fontsize=7.5, color=NAVY)
    # nozzle cover
    ax.add_patch(FancyBboxPatch((58, 40), 44, 20, boxstyle='round,pad=0,rounding_size=4', fc='#FFCC80', ec='#8A6100', lw=1.5))
    ax.add_patch(Circle((70, 50), 3.2, fc=WHITE, ec=NAVY, lw=1.4)); ax.add_patch(Circle((70, 50), 1, fc='#8D6E63'))
    ax.add_patch(Circle((90, 50), 3.2, fc=WHITE, ec=NAVY, lw=1.4)); ax.add_patch(Circle((90, 50), 1, fc='#8D6E63'))
    ax.text(70, 44, '1', ha='center', fontsize=8, fontweight='bold', color=NAVY)
    ax.text(90, 44, '2', ha='center', fontsize=8, fontweight='bold', color=NAVY)
    # side fans
    for x in (47, 104):
        ax.add_patch(Rectangle((x, 38), 9, 26, fc='#B0BEC5', ec=NAVY))
    ax.add_patch(Rectangle((115, 46), 4, 7, fc=AMBER, ec=NAVY))
    callout(ax, 'Cubierta de la tobera (silicona):\nagujeros redondos, sin roturas\nni quemaduras', (98, 58), (122, 72), color='#8A6100')
    callout(ax, 'Tobera del print core 1', (70, 50), (2, 62))
    callout(ax, 'Tobera del print core 2\n(se eleva/baja)', (90, 50), (122, 54))
    callout(ax, 'Ventiladores laterales\n(enfrían la pieza)', (51, 40), (2, 44))
    callout(ax, 'Ventilador frontal y sensor\ncapacitivo (en el soporte)', (60, 27), (2, 24))
    callout(ax, 'Interruptor de elevación', (117, 49), (122, 38))
    save(f, 'esq_cabezal_inferior.png')


# ---------------------------------------------------------------- E12 lubrication map
def lube():
    W, H = 17, 10
    f, ax = fig(W, H); tag(ax, W, H)
    # top view
    ax.text(40, 92, 'Vista superior del pórtico', ha='center', fontsize=9.5, color=NAVY, fontweight='bold')
    ax.add_patch(Rectangle((8, 20), 64, 64, fill=False, ec=NAVY, lw=1.5))
    ax.plot([10, 70], [80, 80], color=OIL, lw=3.5); ax.plot([10, 70], [24, 24], color=OIL, lw=3.5)   # X axles back/front
    ax.plot([12, 12], [22, 82], color=OIL, lw=3.5); ax.plot([68, 68], [22, 82], color=OIL, lw=3.5)   # Y axles left/right
    ax.plot([12, 68], [50, 50], color=OIL, lw=2.2, ls='-'); ax.plot([42, 42], [24, 80], color=OIL, lw=1.8)  # head shafts
    ax.add_patch(Rectangle((37, 45), 10, 10, fc=GREY, ec=NAVY, zorder=5)); ax.text(42, 50, 'cabezal', fontsize=6.5, ha='center', va='center', zorder=6)
    ax.add_patch(Rectangle((64, 84), 6, 5, fc='#455A64')); ax.text(67, 91, 'Motor X\n(panel trasero)', ha='center', fontsize=7, color=NAVY)
    ax.add_patch(Rectangle((3, 74), 5, 6, fc='#455A64')); ax.text(2, 70, 'Motor Y\n(panel izq.)', ha='right', fontsize=7, color=NAVY, va='top')
    ax.text(40, 14, 'Ejes X: delantero, trasero y eje de 10 mm del cabezal\nEjes Y: izquierdo, derecho y eje de 8 mm del cabezal',
            ha='center', fontsize=7.5, color=OIL)
    ax.text(40, 4, 'Correas cortas: tensas, «suenan» como cuerda', ha='center', fontsize=7.5, color=NAVY)
    # front view Z
    ax.text(125, 92, 'Vista frontal del eje Z', ha='center', fontsize=9.5, color=NAVY, fontweight='bold')
    ax.add_patch(Rectangle((95, 20), 60, 64, fill=False, ec=NAVY, lw=1.5))
    ax.plot([105, 105], [22, 82], color=OIL, lw=3.5); ax.plot([145, 145], [22, 82], color=OIL, lw=3.5)
    yy = np.linspace(22, 82, 80)
    ax.plot(125 + 1.2 * np.sin(yy * 2.2), yy, color=GREASE, lw=2.5)
    ax.add_patch(Rectangle((100, 52), 50, 5, fc='#E3F2FD', ec=NAVY, zorder=5)); ax.text(125, 54.5, 'plataforma', ha='center', va='center', fontsize=7, zorder=6)
    ax.add_patch(Rectangle((120, 20), 10, 4, fc='#455A64'))
    ax.text(125, 14, 'Husillo Z (motor Z abajo): GRASA cada 3 meses\nEjes Z lisos: ACEITE (1 gota) si se notan secos', ha='center', fontsize=7.5, color=NAVY)
    # legend
    ax.plot([96, 104], [4, 4], color=OIL, lw=3.5); ax.text(106, 4, 'Aceite del kit (1 gota)', va='center', fontsize=8, color=OIL)
    ax.plot([132, 140], [4, 4], color=GREASE, lw=3.5); ax.text(142, 4, 'Grasa del kit', va='center', fontsize=8, color=GREASE)
    ax.text(125, 0, 'Nunca grasa en ejes lisos · nunca aceite en el husillo', ha='center', fontsize=7.5, color=RED, fontweight='bold', va='top')
    save(f, 'esq_lubricacion.png')


# ---------------------------------------------------------------- E13 first layer
def first_layer():
    W, H = 17, 6
    f, ax = fig(W, H); tag(ax, W, H, 'corte transversal de la primera capa')
    data = [('Correcta', 'Líneas ligeramente aplastadas,\nunidas entre sí, superficie lisa', GREEN, 'ok'),
            ('Tobera demasiado alta', 'Cordones redondos, separados;\nse despegan o arrastran', AMBER, 'high'),
            ('Tobera demasiado baja', 'Capa transparente/fina, crestas,\nmaterial que no sale o raspa', RED, 'low')]
    for i, (t, d, c, k) in enumerate(data):
        ox = 6 + i * 56
        ax.text(ox + 24, 54, t, ha='center', fontsize=10, color=c, fontweight='bold')
        ax.add_patch(Rectangle((ox, 18), 48, 4, fc='#E3F2FD', ec=NAVY))
        for j in range(6):
            cx = ox + 5 + j * 7.6
            if k == 'ok':
                ax.add_patch(Ellipse((cx, 24.4), 8.4, 4.8, fc='#90CAF9', ec=NAVY))
            elif k == 'high':
                ax.add_patch(Circle((cx, 26.5), 2.6, fc='#90CAF9', ec=NAVY))
            else:
                ax.add_patch(Ellipse((cx, 23.0), 9.6, 2.0, fc='#90CAF9', ec=NAVY))
                ax.add_patch(Polygon([[cx + 3.8, 23.4], [cx + 4.4, 25.6], [cx + 5.0, 23.4]], fc='#90CAF9', ec=NAVY))
        ax.text(ox + 24, 10, d, ha='center', va='top', fontsize=8, color='#333333')
        ax.text(ox + 24, 44, '✓' if k == 'ok' else '✗', ha='center', fontsize=16, color=c, fontfamily='Segoe UI Symbol')
    save(f, 'esq_primera_capa.png')


# ---------------------------------------------------------------- E14 defects
def defects():
    W, H = 17, 10.5
    f, ax = fig(W, H); tag(ax, W, H, 'ejemplos didácticos')
    cells = [(4, 54), (60, 54), (116, 54), (4, 6), (60, 6), (116, 6)]
    titles = ['Pieza correcta', 'Poca adherencia /\nesquinas levantadas', 'Hilos (stringing)',
              'Subextrusión', 'Desplazamiento de capas', 'Bandas en Z']
    for (x, y), t in zip(cells, titles):
        ax.add_patch(Rectangle((x, y), 50, 44, fill=False, ec=MID, lw=1))
        ax.text(x + 25, y + 40, t, ha='center', va='top', fontsize=9, color=NAVY, fontweight='bold')
    # correct
    x, y = cells[0]; ax.add_patch(Rectangle((x + 8, y + 8), 34, 2, fc='#E3F2FD', ec=NAVY))
    for k in range(10): ax.plot([x + 13, x + 37], [y + 11 + k * 2.2, y + 11 + k * 2.2], color=GREEN, lw=1.6)
    # warping
    x, y = cells[1]; ax.add_patch(Rectangle((x + 8, y + 8), 34, 2, fc='#E3F2FD', ec=NAVY))
    pts = [[x + 12, y + 14], [x + 38, y + 14], [x + 38, y + 32], [x + 12, y + 32]]
    ax.add_patch(Polygon([[x + 10, y + 16], [x + 14, y + 10.5], [x + 36, y + 10.5], [x + 40, y + 16], [x + 40, y + 32], [x + 10, y + 32]], fc='#FFE0B2', ec=NAVY))
    ax.annotate('', xy=(x + 10, y + 16), xytext=(x + 10, y + 10.3), arrowprops=dict(arrowstyle='<->', color=RED))
    ax.text(x + 25, y + 4, 'esquinas despegadas', ha='center', fontsize=7.5, color=RED)
    # stringing
    x, y = cells[2]; ax.add_patch(Rectangle((x + 8, y + 8), 34, 2, fc='#E3F2FD', ec=NAVY))
    ax.add_patch(Rectangle((x + 10, y + 10), 7, 22, fc='#BBDEFB', ec=NAVY)); ax.add_patch(Rectangle((x + 33, y + 10), 7, 22, fc='#BBDEFB', ec=NAVY))
    for k in range(6):
        yy = y + 14 + k * 3
        xs = np.linspace(x + 17, x + 33, 30); ax.plot(xs, yy - 1.2 * np.sin((xs - xs[0]) / 16 * np.pi), color=RED, lw=0.6)
    ax.text(x + 25, y + 4, 'filamentos entre torres', ha='center', fontsize=7.5, color=RED)
    # underextrusion
    x, y = cells[3]; ax.add_patch(Rectangle((x + 8, y + 8), 34, 2, fc='#E3F2FD', ec=NAVY))
    rng = np.random.default_rng(3)
    for k in range(10):
        yy = y + 11 + k * 2.2; xs = x + 13
        while xs < x + 37:
            seg = rng.uniform(1.5, 5); ax.plot([xs, min(xs + seg, x + 37)], [yy, yy], color='#90A4AE', lw=1.4)
            xs += seg + rng.uniform(0.6, 1.8)
    ax.text(x + 25, y + 4, 'huecos, capas finas, paredes débiles', ha='center', fontsize=7.5, color=RED)
    # layer shift
    x, y = cells[4]; ax.add_patch(Rectangle((x + 8, y + 8), 34, 2, fc='#E3F2FD', ec=NAVY))
    ax.add_patch(Rectangle((x + 13, y + 10), 20, 11, fc='#BBDEFB', ec=NAVY)); ax.add_patch(Rectangle((x + 19, y + 21), 20, 11, fc='#BBDEFB', ec=NAVY))
    ax.text(x + 25, y + 4, 'escalón brusco en X o Y', ha='center', fontsize=7.5, color=RED)
    # Z banding
    x, y = cells[5]; ax.add_patch(Rectangle((x + 8, y + 8), 34, 2, fc='#E3F2FD', ec=NAVY))
    for k in range(10):
        dx = 1.2 if k % 3 == 0 else 0
        ax.plot([x + 13 + dx, x + 37 + dx], [y + 11 + k * 2.2, y + 11 + k * 2.2], color='#64B5F6', lw=1.6)
    ax.text(x + 25, y + 4, 'rayas horizontales periódicas', ha='center', fontsize=7.5, color=RED)
    save(f, 'esq_defectos.png')


# ---------------------------------------------------------------- E15 feeder troubleshooting flow
def flow():
    W, H = 16, 15
    f, ax = fig(W, H); tag(ax, W, H, 'diagrama de decisión')
    box(ax, 40, 136, 80, 9, 'Síntoma: el alimentador (trasero) no empuja el filamento\no hay aviso del sensor de flujo / subextrusión', fc='#FDECEA', ec=RED, fs=8.5, bold=True, tc=RED)
    steps = [
        ('1. BOBINA', '¿Gira libre? ¿Hay cruces/enredos? ¿Queda material?\n¿Bobina correcta en el soporte y sin roce?', 'Desenredar, recolocar\no cambiar la bobina'),
        ('2. AGARRE', 'Palanca abajo · tensión en marca central ·\n¿muesca en el filamento? ¿polvo en la rueda?', 'Cortar el tramo mordido;\nabrir y limpiar el alimentador'),
        ('3. TUBO BOWDEN', 'Con el tubo suelto, ¿el filamento pasa con\nfacilidad? ¿Partículas, rayas, collar flojo?', 'Limpiar o sustituir el tubo;\nrecolocar collar y clip'),
        ('4. TOBERA /\nPRINT CORE', 'A temperatura, ¿sale material empujando a mano\ncon el tubo retirado del cabezal?', 'Limpieza en caliente/frío;\nprobar otro print core'),
    ]
    y = 118
    for i, (t, q, a) in enumerate(steps):
        box(ax, 6, y, 30, 12, t, fc=NAVY, ec=NAVY, tc=WHITE, fs=9, bold=True)
        box(ax, 40, y, 66, 12, q, fc=LGREY, fs=7.8)
        box(ax, 110, y, 44, 12, 'Si falla:\n' + a, fc='#FFF4D6', ec=AMBER, fs=7.6)
        arrow(ax, 106, y + 6, 110, y + 6, color=AMBER)
        if i < len(steps) - 1:
            arrow(ax, 21, y, 21, y - 6.5)
            ax.text(23, y - 3.3, 'OK', fontsize=7.5, color=GREEN, fontweight='bold', va='center')
        y -= 18.5
    arrow(ax, 80, 136, 80, 131, color=RED)
    arrow(ax, 21, y + 18.5, 21, y + 12)
    box(ax, 6, y - 2, 148, 13, 'Si todo está OK y el aviso de flujo persiste: revise el cable del sensor de flujo (ER43/ER35), registre el texto exacto del\n'
        'mensaje, guarde los registros (logs) en USB y contacte con soporte/distribuidor. Desactivar el sensor es solo un paliativo temporal.',
        fc='#E8F1FA', ec=OIL, fs=7.8)
    ax.set_ylim(39, H * 10)
    save(f, 'esq_flujo_alimentador.png')


# ---------------------------------------------------------------- E16 menu map
def menus():
    W, H = 17, 11.5
    f, ax = fig(W, H); tag(ax, W, H, 'mapa de menús, no es captura')
    ax.text(85, 108, 'Menú principal de la pantalla táctil: tres iconos', ha='center', fontsize=10, color=NAVY, fontweight='bold')
    cols = [
        ('Estado', ['Progreso de la impresión', 'Imprimir desde USB', 'Pausar / Reanudar / Abortar\n(durante la impresión)', 'Confirmar retirada de la\nimpresión']),
        ('Configuración', ['Print core 1 / 2:\nCambiar · Cargar · Descargar', 'Material 1 / 2:\nCambiar · Cargar · Descargar', 'Definir temperatura\n(menú de cada print core)', 'Placa de impresión:\ntipo · temperatura · subir/bajar']),
        ('Preferencias (engranaje)', ['Ajustes: idioma,\nsensores de flujo, etc.', 'Mantenimiento → Placa de impresión →\nNivelación manual · Mover placa', 'Mantenimiento → Cabezal →\nCalibrar desplazamiento XY ·\nCalibrar interruptor de elevación ·\nLimpieza de print core', 'Mantenimiento → Diagnóstico ·\nActualizar firmware · Registros\n(logs) · Filtro del Air Manager', 'Red: Wi-Fi · Ethernet ·\nconfiguración por USB']),
    ]
    xs = [4, 60, 116]
    for (title, items), x in zip(cols, xs):
        box(ax, x, 92, 50, 9, title, fc=NAVY, tc=WHITE, fs=9.5, bold=True)
        y = 80
        for it in items:
            hgt = 11 if it.count('\n') < 2 else 14
            box(ax, x + 2, y - hgt + 9, 46, hgt, it, fc=LGREY, fs=7.6)
            arrow(ax, x + 1, y + 4, x + 2, y + 4, style='-', lw=1)
            y -= hgt + 3
        ax.plot([x + 1, x + 1], [92, y + 14], color=NAVY, lw=1)
    ax.text(85, 2, 'Nombres según el manual de usuario en español (2018) y la documentación vigente en inglés (Preferences → Maintenance …). '
            'El texto exacto puede variar con la versión de firmware.', ha='center', fontsize=7.5, color='#555555', style='italic')
    save(f, 'esq_menus.png')


ALL = (rear, path, collet, cores, plate, card, xy, lift, feeder, ground, head, lube, first_layer, defects, flow, menus)
ONLY = sys.argv[2:]
KF = {'path': 1.6, 'collet': 1.45, 'plate': 1.6, 'lift': 1.7, 'lube': 1.75, 'flow': 1.6, 'menus': 1.6}
K0 = K
for fn in ALL:
    if not ONLY or fn.__name__ in ONLY:
        K = KF.get(fn.__name__, K0)
        fn()
