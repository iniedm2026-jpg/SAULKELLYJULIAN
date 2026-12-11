# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys, time, numpy as np
sys.path.insert(0, 'scripts')
from build_piece import load_piece
from paint3 import paint_faces
name = sys.argv[1]
V, F = load_piece(name)
t = time.time(); out, n = paint_faces(V.astype(np.float64), F)
L = [len(s) for s in out]
print(name, 'caras refinadas', n, 'tiempo %.1f s' % (time.time() - t), 'caras pintadas', sum(1 for s in out if s), 'caracteres', sum(L), 'max', max(L))
