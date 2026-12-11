import cv2, numpy as np, sys
src, out = sys.argv[1], sys.argv[2]
img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
hsv = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
S, V = hsv[...,1], hsv[...,2]
# whiteness score
white = ((S < 40) & (V > 140)).astype(np.uint8)
cv2.imwrite(f"{out}/mask_raw.png", white*255)
# profile: per-row white extents
for y in range(560, 700, 4):
    xs = np.where(white[y])[0]
    print(y, (xs.min(), xs.max(), len(xs)) if len(xs) else None)
# column profile of the top
ys = np.where(white.any(1))[0]; xs = np.where(white.any(0))[0]
print("bbox y", ys.min(), ys.max(), "x", xs.min(), xs.max())
# histogram of S for pixels with V>140
