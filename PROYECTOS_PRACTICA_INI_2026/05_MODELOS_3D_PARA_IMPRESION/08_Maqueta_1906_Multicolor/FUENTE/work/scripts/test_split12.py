# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Verificacion empirica de la semantica de divisiones de 1 y 2 lados (TriangleSelector de Bambu Studio):
# cubos de 20 mm con un triangulo de la cara x=+10 pintado segun la hipotesis; se lamina y se compara.
import sys, json, numpy as np
sys.path.insert(0, 'scripts')
from paint_codec import encode
from write3mf import write_project


def cube():
    v = np.array([[-10, -10, 0], [10, -10, 0], [10, 10, 0], [-10, 10, 0],
                  [-10, -10, 20], [10, -10, 20], [10, 10, 20], [-10, 10, 20]], np.float32)
    f = [[0, 2, 1], [0, 3, 2],            # base (normal -z)
         [4, 5, 6], [4, 6, 7],            # tapa (+z)
         [0, 1, 5], [0, 5, 4],            # y=-10
         [1, 2, 6], [1, 6, 5],            # x=+10  -> cara de prueba: tri 6 = (1,2,6), tri 7 = (1,6,5)
         [2, 3, 7], [2, 7, 6],            # y=+10
         [3, 0, 4], [3, 4, 7]]            # x=-10
    return v, np.array(f)


def leaf(s): return ('leaf', s)


cases = []
# 1 lado: special s; hijos (hipotesis): r=[v_s,v_s+1,v_s+2], m=mid(r1,r2); c0=(r0,r1,m) ROJO, c1=(m,r2,r0)
for s in range(3):
    cases.append(('S1_s%d' % s, ('split', 1, s, [leaf(2), leaf(0)])))
# 2 lados: special k (lado que se conserva); r=[v_k,..]; ma=mid(r0,r1), mb=mid(r0,r2); c0=(r0,ma,mb), c1=(ma,r1,mb) ROJO, c2=(r1,r2,mb)
for k in range(3):
    cases.append(('S2_k%d' % k, ('split', 2, k, [leaf(0), leaf(2), leaf(0)])))
objs = []
v, f = cube()
for i, (nm, tree) in enumerate(cases):
    paint = [''] * len(f)
    paint[6] = encode(tree)
    M = np.eye(4); M[0, 3] = 40 + (i % 3) * 90; M[1, 3] = 60 + (i // 3) * 120
    objs.append(dict(name=nm, V=v, F=f, paint=paint, M=M, A=M))
write_project('clitest/split12.3mf', objs, settings_overrides={"enable_prime_tower": "0", "mmu_segmented_region_max_width": "0"}, title='split12')
json.dump([(nm, list(map(float, o['M'][:3, 3]))) for (nm, _), o in zip(cases, objs)], open('clitest/split12_meta.json', 'w'))
print('ok', [c[0] for c in cases], [encode(c[1]) for c in cases])
