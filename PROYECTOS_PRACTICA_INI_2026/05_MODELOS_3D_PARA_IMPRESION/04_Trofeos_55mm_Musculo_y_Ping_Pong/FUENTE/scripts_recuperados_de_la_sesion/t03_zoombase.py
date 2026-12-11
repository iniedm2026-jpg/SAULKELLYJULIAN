import cv2, numpy as np, sys
src, out = sys.argv[1], sys.argv[2]
img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR)
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
def crop(name, x0,y0,x1,y1, f=6):
    c = g[y0:y1, x0:x1].astype(np.float32)
    m = c > 150
    lo, hi = np.percentile(c[m], 1) if m.any() else 0, 255
    c = np.clip((c-lo)/(hi-lo),0,1)*255
    c = cv2.resize(c.astype(np.uint8), None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    c = cv2.cvtColor(c, cv2.COLOR_GRAY2BGR)
    for yy in range(y0 - y0%5, y1, 5):
        if yy<y0: continue
        col = (0,0,255) if yy%20==0 else (0,160,0)
        cv2.line(c,(0,(yy-y0)*f),(c.shape[1],(yy-y0)*f),col,1)
        if yy%20==0: cv2.putText(c,str(yy),(2,(yy-y0)*f-2),0,0.4,(0,0,255),1)
    for xx in range(x0 - x0%5, x1, 5):
        if xx<x0: continue
        col = (0,0,255) if xx%20==0 else (0,160,0)
        cv2.line(c,((xx-x0)*f,0),((xx-x0)*f,c.shape[0]),col,1)
        if xx%20==0: cv2.putText(c,str(xx),((xx-x0)*f+2,10),0,0.4,(0,0,255),1)
    cv2.imwrite(f"{out}/{name}.png", c)
crop("zb_left", 35, 560, 145, 690)
crop("zb_right", 300, 560, 400, 690)
crop("zb_center", 140, 560, 300, 640, f=5)
