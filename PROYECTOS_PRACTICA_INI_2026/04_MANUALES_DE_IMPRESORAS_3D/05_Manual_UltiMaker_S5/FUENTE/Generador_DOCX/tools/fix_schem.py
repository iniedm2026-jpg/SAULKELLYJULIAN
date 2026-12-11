import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
a = s.index('# ---------------------------------------------------------------- E01 rear block map')
b = s.index('# ---------------------------------------------------------------- E02 filament path')
new = r'''# ---------------------------------------------------------------- E01 rear block map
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


'''
s = s[:a] + new + s[b:]

R = [
    (r"callout(ax, 'Clip de sujeción\n(abrazadera)', (8 + 20, 37.5), (8 + 34, 52))",
     r"callout(ax, 'Clip de sujeción (abrazadera):\nva entre el collar y la pieza;\nimpide que el collar baje', (8 + 21, 33.6), (8 + 34, 48))"),
    (r"callout(ax, 'Collar de acoplamiento\n(se presiona hacia abajo\npara liberar el tubo)', (8 + 18, 34), (8 + 34, 30))",
     r"callout(ax, 'Collar de acoplamiento\n(se presiona hacia abajo\npara liberar el tubo)', (8 + 19, 37.5), (8 + 34, 28))"),
    (r"arrow(ax, 80, 26, 80, 5, color=RED, lw=2.5)", r"arrow(ax, 80, 36, 80, 22, color=RED, lw=2.5)"),
    (r"ax.text(84, 6, 'Deslizar hacia delante,\nsin levantar ni inclinar', fontsize=8, color=RED, va='center')",
     r"ax.text(84, 29, 'Retirar: deslizar hacia delante,\nsin levantar ni inclinar', fontsize=8, color=RED, va='center')"),
    (r"num(ax, 60, 24, 2); ax.text(25, 30, 'Lleve el cabezal a mano hasta\nque el interruptor encaje\nfirmemente en la bahía', fontsize=8, color=NAVY, va='center')",
     r"num(ax, 22, 24, 2); ax.text(25, 24, 'Lleve el cabezal a mano hasta que el\ninterruptor encaje firmemente en la bahía', fontsize=8, color=NAVY, va='center')"),
    (r"callout(ax, 'Anillo inferior\n(lado ancho abajo)', (66, 16.5), (4, 14))",
     r"callout(ax, 'Anillo inferior: anote su\norientación al desmontar', (66, 16.5), (4, 14))"),
    (r"Ejes Z lisos: ACEITE si se notan secos (6 meses)", r"Ejes Z lisos: ACEITE (1 gota) si se notan secos"),
]
for o, n in R:
    if o not in s:
        print('MISSING:', o[:60])
    s = s.replace(o, n)
open(p, 'w', encoding='utf-8').write(s)
print('done')
