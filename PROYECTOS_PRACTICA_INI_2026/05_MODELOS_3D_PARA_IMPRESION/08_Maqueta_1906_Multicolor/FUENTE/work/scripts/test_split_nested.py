# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Segunda verificacion empirica: orden de vertices de los hijos en divisiones de 1 y 2 lados (anidadas).
import sys, json, numpy as np
sys.path.insert(0, 'scripts')
from paint_codec import encode
from write3mf import write_project
from test_split12 import cube

mid = lambda a, b: tuple((np.array(a) + np.array(b)) / 2)


def s1(w, s):      # hipotesis H: flujo = [(m, r2, r0), (r0, r1, m)]
    r = [w[s % 3], w[(s + 1) % 3], w[(s + 2) % 3]]; m = mid(r[1], r[2])
    return [(m, r[2], r[0]), (r[0], r[1], m)]


def s2(w, k):      # hipotesis H: flujo invertido = [(r1,r2,mb), (ma,r1,mb), (r0,ma,mb)]
    r = [w[k % 3], w[(k + 1) % 3], w[(k + 2) % 3]]; ma = mid(r[0], r[1]); mb = mid(r[0], r[2])
    return [(r[1], r[2], mb), (ma, r[1], mb), (r[0], ma, mb)]


L = lambda s: ('leaf', s)
V = [(-10, 0), (10, 0), (10, 20)]          # (y, z) del triangulo de prueba de la cara x=+10
cases = []
for which in (0, 1):
    for j in range(3):
        kids = [L(0), L(0)]
        kids[which] = ('split', 1, j, [L(2), L(0)])
        tree = ('split', 1, 0, kids)
        pred = s1(s1(V, 0)[which], j)[0]
        cases.append(('N1_c%d_j%d' % (which, j), tree, pred))
for k in range(3):
    tree = ('split', 2, k, [L(2), L(0), L(0)])
    cases.append(('N2_k%d_first' % k, tree, s2(V, k)[0]))
# anidado: hijo 0 de una division de 2 lados, dividido con 1 lado (j=0)
for k in range(3):
    tree = ('split', 2, k, [('split', 1, 0, [L(2), L(0)]), L(0), L(0)])
    cases.append(('N21_k%d' % k, tree, s1(s2(V, k)[0], 0)[0]))
objs = []
v, f = cube()
for i, (nm, tree, pred) in enumerate(cases):
    paint = [''] * len(f); paint[6] = encode(tree)
    M = np.eye(4); M[0, 3] = 25 + (i % 6) * 52; M[1, 3] = 30 + (i // 6) * 75
    objs.append(dict(name=nm, V=v, F=f, paint=paint, M=M, A=M))
write_project('clitest/splitN.3mf', objs, settings_overrides={"enable_prime_tower": "0", "mmu_segmented_region_max_width": "0"}, title='splitN')
json.dump([(nm, list(map(float, o['M'][:3, 3])), [list(map(float, p)) for p in pred]) for (nm, _, pred), o in zip(cases, objs)],
          open('clitest/splitN_meta.json', 'w'))
print(len(cases), 'casos')
