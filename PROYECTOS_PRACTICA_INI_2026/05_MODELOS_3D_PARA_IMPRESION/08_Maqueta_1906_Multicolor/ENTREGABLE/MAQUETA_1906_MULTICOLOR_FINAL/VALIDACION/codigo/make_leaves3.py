# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys, pickle, numpy as np
sys.path.insert(0, 'scripts')
from render import leaves
from produce3 import names, CACHE
T = []; S = []; P = []; FI = []
for k, n in enumerate(names()):
    r = pickle.load(open('%s/%s.pkl' % (CACHE, n), 'rb'))
    t, s, f = leaves(r['V'].astype(float), r['F'], r['paint'])
    T.append(t.astype(np.float32)); S.append(s); P.append(np.full(len(s), k, np.int16)); FI.append(f)
    print(n, len(s), {int(a): int(b) for a, b in zip(*np.unique(s, return_counts=True))}, flush=True)
np.savez('cache/leaves_all.npz', tri=np.concatenate(T), state=np.concatenate(S), piece=np.concatenate(P), face=np.concatenate(FI), names=np.array(names()))
