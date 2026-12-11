import cv2, numpy as np, sys
src, out = sys.argv[1], sys.argv[2]
img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR)
print("shape", img.shape)
def crop(name, x0, y0, x1, y1, f=1.0, step=50):
    c = img[y0:y1, x0:x1].copy()
    c = cv2.resize(c, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
    for gx in range((x0 // step + 1) * step, x1, step):
        X = int((gx - x0) * f); col = (0, 0, 255) if gx % 200 == 0 else (0, 200, 0)
        cv2.line(c, (X, 0), (X, c.shape[0]), col, 1)
        if gx % 200 == 0: cv2.putText(c, str(gx), (X + 2, 14), 0, 0.45, (0, 0, 255), 1)
    for gy in range((y0 // step + 1) * step, y1, step):
        Y = int((gy - y0) * f); col = (0, 0, 255) if gy % 200 == 0 else (0, 200, 0)
        cv2.line(c, (0, Y), (c.shape[1], Y), col, 1)
        if gy % 200 == 0: cv2.putText(c, str(gy), (2, Y - 2), 0, 0.45, (0, 0, 255), 1)
    cv2.imwrite(f"{out}/{name}.png", c)
crop("whole", 950, 350, 1850, 1536, f=0.85)
crop("rackets", 980, 380, 1800, 1000, f=1.0)
crop("handles", 1180, 640, 1560, 1000, f=2.0, step=25)
crop("base_tl", 1040, 940, 1260, 1110, f=3.0, step=10)
crop("base_br", 1600, 1300, 1800, 1480, f=3.0, step=10)
crop("base_bl", 990, 1300, 1190, 1480, f=3.0, step=10)
crop("base_tr", 1560, 940, 1720, 1110, f=3.0, step=10)
