# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Cobertura de color en planta: referencia registrada frente al conjunto digital (estado visible v2).
import numpy as np, cv2, json
cls = np.load('an/cls.npy'); bar = np.load('an/barmask.npy')
pid = cv2.resize(np.load('cache/top_pid_0.50.npy').astype(np.float32), (5722, 1250), interpolation=cv2.INTER_NEAREST).astype(int)
S2 = cv2.resize(np.load('cache/top_state_0.50.npy'), (5722, 1250), interpolation=cv2.INTER_NEAREST)
names = np.load('cache/leaves_all.npz')['names']
valid = np.isin(cls, [0, 1, 2, 3, 6]) & ~bar
out = {}
for k, n in enumerate(names):
    mk = (pid == k) & valid
    ref = [(cls[mk] == c).mean() * 100 for c in (0, 1, 2, 3)]
    ref[0] += (cls[mk] == 6).mean() * 100
    out[str(n)] = dict(ref=[round(x, 2) for x in ref], dig=[round((S2[mk] == c).mean() * 100, 2) for c in (1, 2, 3, 4)])
mk = valid & (pid >= 0)
print('dig global', [round((S2[mk] == c).mean() * 100, 2) for c in (1, 2, 3, 4)])
json.dump(out, open('cache/ref_vs_dig.json', 'w'), indent=1)
