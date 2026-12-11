# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Tercera verificacion: hijos 2 y 3 del flujo de una division de 2 lados, subdivididos con 1 lado (j = 0,1,2).
import sys, json, numpy as np
sys.path.insert(0, 'scripts')
from paint_codec import encode
from write3mf import write_project
from test_split12 import cube
from test_split_nested import s1, s2, L, V
cases = []
for k in (0, 1, 2):
    for which in (1, 2):
        j = (k + which) % 3
        kids = [L(0), L(0), L(0)]
        kids[which] = ('split', 1, j, [L(2), L(0)])
        cases.append(('N2c%d_k%d_j%d' % (which, k, j), ('split', 2, k, kids), s1(s2(V, k)[which], j)[0]))
objs = []
v, f = cube()
for i, (nm, tree, pred) in enumerate(cases):
    paint = [''] * len(f); paint[6] = encode(tree)
    M = np.eye(4); M[0, 3] = 25 + (i % 6) * 52; M[1, 3] = 30 + (i // 6) * 75
    objs.append(dict(name=nm, V=v, F=f, paint=paint, M=M, A=M))
write_project('clitest/splitN2.3mf', objs, settings_overrides={"enable_prime_tower": "0", "mmu_segmented_region_max_width": "0"}, title='splitN2')
json.dump([(nm, list(map(float, o['M'][:3, 3])), [list(map(float, p)) for p in pred]) for (nm, _, pred), o in zip(cases, objs)],
          open('clitest/splitN_meta.json', 'w'))
print(len(cases), 'casos')
