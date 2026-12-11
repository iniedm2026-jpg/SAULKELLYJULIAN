import sys, re
p = sys.argv[1]
s = open(p, encoding='utf-8').read()

# tag above the drawing area so it never overlaps titles
i = s.index('def tag(ax, w, h')
j = s.index('\n\n\ndef box(', i)
s = s[:i] + '''def tag(ax, w, h, extra='no a escala'):
    ax.text(0, h * 10 + 1.2, f'ESQUEMA · no es una fotografía · {extra}', fontsize=7.5, color=WHITE,
            ha='left', va='bottom', fontweight='bold', clip_on=False,
            bbox=dict(boxstyle='round,pad=0.35', fc=TEAL, ec='none'))''' + s[j:]

s = s.replace("('Desacoplador\\n(parte trasera)', GREY)", "('Desacoplador', GREY)")

old = '''for fn in ALL:
    if not ONLY or fn.__name__ in ONLY:
        fn()'''
new = '''KF = {'path': 1.6, 'collet': 1.45, 'plate': 1.6, 'lift': 1.5, 'lube': 1.5, 'flow': 1.35, 'menus': 1.6}
K0 = K
for fn in ALL:
    if not ONLY or fn.__name__ in ONLY:
        K = KF.get(fn.__name__, K0)
        fn()'''
assert old in s
s = s.replace(old, new)
open(p, 'w', encoding='utf-8').write(s)
print('ok', "Desacoplador', GREY)" in s)
