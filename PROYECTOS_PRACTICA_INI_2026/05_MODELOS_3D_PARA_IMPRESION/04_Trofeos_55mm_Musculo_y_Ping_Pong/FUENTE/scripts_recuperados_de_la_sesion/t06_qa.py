import cv2, numpy as np, sys, json
from skimage import measure
work = sys.argv[1]
d = np.load(f"{work}/figmask.npz"); mask = d["mask"]; x0=float(d["x0"]); z1=float(d["z1"]); RES=float(d["res"]); K=float(d["K"])
X_C, Y_JUN, H_BASE = 218.0, 618.0, 6.0
img = cv2.imdecode(np.fromfile("D:/musculo/Músculo.png", np.uint8), cv2.IMREAD_COLOR)
cs = measure.find_contours(np.pad(mask, 1).astype(float), 0.5)
def to_px(c):
    yy = c[:, 0] - 1; xx = c[:, 1] - 1
    return X_C + (x0 + (xx + 0.5) * RES) / K, Y_JUN - ((z1 - (yy + 0.5) * RES) - H_BASE) / K
def crop(name, X0, Y0, X1, Y1, F=8):
    c = cv2.resize(img[Y0:Y1, X0:X1], None, fx=F, fy=F, interpolation=cv2.INTER_CUBIC)
    for ct in cs:
        px, py = to_px(ct)
        pts = np.stack([(px - X0 + 0.5) * F - 0.5, (py - Y0 + 0.5) * F - 0.5], 1)
        cv2.polylines(c, [np.round(pts * 4).astype(np.int32)], True, (0, 0, 255), 1, cv2.LINE_AA, shift=2)
    cv2.imwrite(f"{work}/qa_{name}.png", c)
crop("fist", 215, 95, 330, 200)
crop("bicep_star", 200, 380, 330, 480)
crop("lines", 140, 440, 270, 540)
crop("elbow", 30, 270, 130, 420, F=6)
print("contours", len(cs))
