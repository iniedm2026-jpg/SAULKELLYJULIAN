import cv2, numpy as np, sys, json
from scipy import ndimage as ndi
from skimage import morphology, measure
work = sys.argv[1]
f = np.load(f"{work}/whiteness.npy").astype(np.float32)
f = cv2.GaussianBlur(f, (0, 0), 0.6)
# ---- design constants (px space of the source image, pixel centers) ----
Y_TOP, Y_JUN, X_C = 100.35, 618.0, 218.0          # fist top, figure/base junction, base centre
H_TOT, H_BASE = 55.0, 6.0
K = (H_TOT - H_BASE) / (Y_JUN - Y_TOP)            # mm per px
XL, XR = 68.8, 370.2                              # plinth vertical sides (px)
EXT = 1.5                                         # mm the figure sinks into the base
RES = 0.0125                                      # fine grid mm/px
print("K mm/px", K)
# fine grid in mm: X right, Z up ; figure spans z from H_BASE-EXT to 55
x0 = (22 - X_C) * K; x1 = (410 - X_C) * K
z0 = H_BASE - EXT - 0.6; z1 = H_TOT + 0.6
nx = int(np.ceil((x1 - x0) / RES)); nz = int(np.ceil((z1 - z0) / RES))
xs = x0 + (np.arange(nx) + 0.5) * RES
zs = z1 - (np.arange(nz) + 0.5) * RES             # row 0 = top
px = (X_C + xs / K).astype(np.float32)
py = (Y_JUN - (zs - H_BASE) / K).astype(np.float32)
mapx, mapy = np.meshgrid(px, py)
fine = cv2.remap(f, mapx, mapy, cv2.INTER_CUBIC, borderValue=0)
mask = fine > 0.5
PX, PY = mapx, mapy
# figure only above the junction; enforce plinth straight sides and solid bottom
mask[PY > Y_JUN] = False
low = PY >= 598
mask[low & ((PX < XL) | (PX > XR))] = False
mask[(PY >= 613) & (PX >= XL) & (PX <= XR)] = True
# sink into the base: rows below junction copy the plinth span
mask[(PY > Y_JUN) & (PX >= XL) & (PX <= XR) & ((zs[:, None] + 0*PX) >= H_BASE - EXT)] = True
# keep largest component
lab, n = ndi.label(mask)
sizes = ndi.sum(mask, lab, range(1, n + 1))
print("components", n, "sizes(mm2)", sorted((sizes * RES**2).round(3))[-5:])
mask = lab == (np.argmax(sizes) + 1)
# holes analysis
holes = ndi.binary_fill_holes(mask) & ~mask
hl, hn = ndi.label(holes)
edt_h = ndi.distance_transform_edt(holes, sampling=RES)
info = []
for i in range(1, hn + 1):
    sl = ndi.find_objects(hl == i)[0] if False else None
objs = ndi.find_objects(hl)
for i, sl in enumerate(objs, 1):
    reg = hl[sl] == i
    area = reg.sum() * RES**2
    w = 2 * edt_h[sl][reg].max()
    cy = (sl[0].start + sl[0].stop) / 2; cx = (sl[1].start + sl[1].stop) / 2
    info.append((round(area, 3), round(w, 3), round(z1 - cy * RES, 1), round(x0 + cx * RES, 1)))
info.sort(key=lambda t: -t[0])
print("holes: (area mm2, max width mm, z, x)")
for t in info: print("  ", t)
np.savez_compressed(f"{work}/figmask.npz", mask=mask, x0=x0, z1=z1, res=RES, K=K)
json.dump(dict(K=K, x0=x0, z1=z1, nx=nx, nz=nz), open(f"{work}/figmeta.json", "w"))
# thickness of solid along skeleton (coarser for speed)
small = cv2.resize(mask.astype(np.uint8), None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA) > 0
edt_s = ndi.distance_transform_edt(small, sampling=RES * 4)
sk = morphology.skeletonize(small)
th = 2 * edt_s[sk]
print("solid thickness along skeleton: pct 1/5/10/50:", np.percentile(th, [1, 5, 10, 50]).round(2))
# where are the thin spots (<0.9 mm)?
yy, xx = np.where(sk & (2 * edt_s < 0.9))
pts = sorted(set((round(z1 - y * RES * 4, 0), round(x0 + x * RES * 4, 0)) for y, x in zip(yy, xx)))
print("thin(<0.9mm) at (z,x) mm:", pts[:60])
# overlay for QA on the original
img = cv2.imdecode(np.fromfile("D:/musculo/Músculo.png", np.uint8), cv2.IMREAD_COLOR)
big = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
cs = measure.find_contours(mask[::2, ::2].astype(float), 0.5)
for c in cs:
    yy = c[:, 0] * 2; xx = c[:, 1] * 2
    pxx = (X_C + (x0 + (xx + 0.5) * RES) / K) * 3; pyy = (Y_JUN - ((z1 - (yy + 0.5) * RES) - H_BASE) / K) * 3
    pts = np.stack([pxx, pyy], 1).astype(np.int32)
    cv2.polylines(big, [pts], True, (0, 0, 255), 1, cv2.LINE_AA)
cv2.imwrite(f"{work}/overlay.png", big)
print("grid", nx, nz)
