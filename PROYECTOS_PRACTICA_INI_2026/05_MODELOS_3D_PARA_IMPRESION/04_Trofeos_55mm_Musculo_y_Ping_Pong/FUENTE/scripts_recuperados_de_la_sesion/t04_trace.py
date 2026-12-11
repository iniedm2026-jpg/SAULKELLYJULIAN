import cv2, numpy as np, sys
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]
img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
H, W = img.shape[:2]
chroma = img.max(2) - img.min(2)
gray = img.mean(2)
# background chroma / gray per row from the left & right margins (x<25, x>405)
bgc = np.median(np.concatenate([chroma[:, :25], chroma[:, -20:]], 1), 1)
bgg = np.median(np.concatenate([gray[:, :25], gray[:, -20:]], 1), 1)
print("bg chroma rows 100,400,600,650:", bgc[[100,400,600,650]], "gray", bgg[[100,400,600,650]])
f_c = 1 - chroma / np.maximum(bgc[:, None], 1)
f_g = (gray - bgg[:, None]) / (215 - bgg[:, None])
f = np.clip(0.5 * f_c + 0.5 * f_g, 0, 1)
np.save(f"{out}/whiteness.npy", f)
cv2.imwrite(f"{out}/whiteness.png", (f * 255).astype(np.uint8))
# compare with simple threshold
m = f > 0.5
print("white px", m.sum())
# subpixel extents
ys = np.where(m.any(1))[0]
print("top row", ys.min(), "f col max at top rows", [round(float(f[y].max()),2) for y in range(99,104)])
for y in [600, 605, 610, 615, 618, 620, 625, 630, 640, 650, 660, 670, 676, 678, 680, 681, 682]:
    xs = np.where(m[y])[0]
    print(y, xs.min(), xs.max())
