import cv2, numpy as np
out = cv2.imread('rect.png').astype(np.float32)
B,G,R = out[...,0],out[...,1],out[...,2]
lum = 0.299*R+0.587*G+0.114*B
red  = (R-G > 95) & (R > 140)
blue = (~red) & (lum < 150) & (B > R)
N = out.shape[0]
yy,xx = np.mgrid[0:N,0:N]
r = np.hypot((xx-N/2)/20,(yy-N/2)/20)
inside = r < 46.0
red &= inside; blue &= inside
cv2.imwrite('m_red.png', (red*255).astype(np.uint8))
cv2.imwrite('m_blue.png', (blue*255).astype(np.uint8))
np.save('m_red.npy', red); np.save('m_blue.npy', blue)
ink = red|blue
# row profile within x in [-35,35]mm for text rows
cols = slice(int(N/2-36*20), int(N/2+36*20))
prof = ink[:,cols].sum(1)
def mm(v): return -(v-N/2)/20
rows = np.where(prof>0)[0]
# print runs of rows with ink between y_up 20 and -6 mm
runs=[]; start=None
for v in range(int(N/2-22*20), int(N/2+7*20)):
    on = prof[v]>0
    if on and start is None: start=v
    if not on and start is not None: runs.append((start,v-1)); start=None
for a,b in runs:
    seg = ink[a:b+1, cols]
    xs = np.where(seg.any(0))[0] + cols.start
    print(f"rows y_up {mm(a):6.2f}..{mm(b):6.2f} (h={(b-a+1)/20:.2f}) x {(xs.min()-N/2)/20:6.2f}..{(xs.max()-N/2)/20:6.2f}  red%={red[a:b+1,cols].sum()/max(1,seg.sum()):.2f}")
