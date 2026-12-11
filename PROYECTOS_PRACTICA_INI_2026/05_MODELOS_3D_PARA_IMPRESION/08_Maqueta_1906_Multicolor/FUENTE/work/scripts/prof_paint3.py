# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys, time, numpy as np, collections
sys.path.insert(0, 'scripts')
from build_piece import load_piece
import paint3
from paint3 import refine, count_nodes, crosses
name = sys.argv[1]
V, F = load_piece(name); tri = V[F].astype(np.float64)
nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nz = nrm[:, 2] / (np.linalg.norm(nrm, axis=1) + 1e-30)
wall = np.abs(nz) < 0.05
rng = np.random.default_rng(0)
for lab, sel in (('pared', np.where(wall)[0]), ('terreno', np.where(~wall & (nz > -0.99))[0])):
    cand = [k for k in sel if crosses(tri[k, :, 2].min(), tri[k, :, 2].max())]
    pick = rng.choice(cand, min(150, len(cand)), replace=False)
    nodes = [count_nodes(refine(tri[k], bool(wall[k]))) for k in pick]
    ncross = [int(((paint3.EDGES > tri[k, :, 2].min()) & (paint3.EDGES < tri[k, :, 2].max())).sum()) for k in pick]
    print(lab, 'caras que cruzan', len(cand), 'nodos/cara media %.0f' % np.mean(nodes), 'nodos/cruce %.0f' % (np.sum(nodes) / max(1, np.sum(ncross))), 'estimado total %.0f' % (np.mean(nodes) * len(cand)))
