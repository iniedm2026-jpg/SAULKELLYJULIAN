# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Miniaturas de cada pieza (vista superior) para incrustarlas en su 3MF.
import os
import numpy as np, cv2
os.makedirs('an/thumbs3', exist_ok=True)
img = cv2.imread('cache/top_color_0.50.png'); pid = np.load('cache/top_pid_0.50.npy'); names = np.load('cache/leaves_all.npz')['names']
for k, n in enumerate(names):
    ys, xs = np.where(pid == k); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    c = img[y0:y1, x0:x1].copy(); c[pid[y0:y1, x0:x1] != k] = 255
    s = 480 / max(c.shape[:2]); c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    can = np.full((512, 512, 3), 255, np.uint8); oy = (512 - c.shape[0]) // 2; ox = (512 - c.shape[1]) // 2
    can[oy:oy + c.shape[0], ox:ox + c.shape[1]] = c
    cv2.imwrite('an/thumbs3/%s.png' % n, can)
print('thumbs ok', len(names))
