import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
R = [
    ("('1. BOBINA', '¿Gira libre? ¿Hay cruces/enredos? ¿Queda material?\\n¿Bobina correcta en el soporte y sin roce?', 'Desenredar, recolocar, cambiar bobina')",
     "('1. BOBINA', '¿Gira libre? ¿Hay cruces/enredos? ¿Queda material?\\n¿Bobina correcta en el soporte y sin roce?', 'Desenredar, recolocar\\no cambiar la bobina')"),
    ("'Cortar tramo mordido, abrir y limpiar alimentador')", "'Cortar el tramo mordido;\\nabrir y limpiar el alimentador')"),
    ("'Limpiar o sustituir tubo; recolocar collar y clip')", "'Limpiar o sustituir el tubo;\\nrecolocar collar y clip')"),
    ("('4. TOBERA / PRINT CORE',", "('4. TOBERA /\\nPRINT CORE',"),
    ("'Limpieza en caliente/frío; probar otro print core')", "'Limpieza en caliente/frío;\\nprobar otro print core')"),
    ("box(ax, 110, y, 44, 12, 'Si falla → ' + a, fc='#FFF4D6', ec=AMBER, fs=7.6)", "box(ax, 110, y, 44, 12, 'Si falla:\\n' + a, fc='#FFF4D6', ec=AMBER, fs=7.6)"),
    ("        fc='#E8F1FA', ec=OIL, fs=7.8)\n    save(f, 'esq_flujo_alimentador.png')", "        fc='#E8F1FA', ec=OIL, fs=7.8)\n    ax.set_ylim(39, H * 10)\n    save(f, 'esq_flujo_alimentador.png')"),
    ("ax.text(70, 52, 'Quite el clip', fontsize=8.5, color=NAVY, va='center')", "ax.text(84, 52, 'Quite el clip', fontsize=8.5, color=NAVY, va='center', ha='right')"),
    ("ax.text(64, 38, 'Presione el collar', fontsize=8.5, color=NAVY, va='center')", "ax.text(84, 38, 'Presione el collar', fontsize=8.5, color=NAVY, va='center', ha='right')"),
    ("ax.text(145, 33, 'Bahía de\\nconmutación', ha='center', va='top', fontsize=8, color=NAVY)", "ax.text(140, 33, 'Bahía de\\nconmutación', ha='right', va='top', fontsize=8, color=NAVY)"),
    ("ax.text(4, 70, 'Motor Y\\n(panel izq.)', ha='left', fontsize=7, color=NAVY, va='top')", "ax.text(2, 70, 'Motor Y\\n(panel izq.)', ha='right', fontsize=7, color=NAVY, va='top')"),
    ("'flow': 1.35,", "'flow': 1.6,"),
]
for a, b in R:
    if a not in s:
        print('MISSING', a[:70]); continue
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('done')
