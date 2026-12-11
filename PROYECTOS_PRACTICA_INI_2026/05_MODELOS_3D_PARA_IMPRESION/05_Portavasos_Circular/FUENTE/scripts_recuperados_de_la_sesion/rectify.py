import cv2, numpy as np
im = cv2.imread(r'D:\portavasos\Portavaso.png')
h,w = im.shape[:2]
f = im.astype(np.float32)
B,G,R = f[...,0],f[...,1],f[...,2]
light = (R>200)&(G>195)&(B>190)
# flood fill light region from a face point
mask = np.zeros((h+2,w+2),np.uint8)
lf = light.astype(np.uint8)*255
ff = lf.copy()
cv2.floodFill(ff, mask, (700,250), 128)
face = (ff==128).astype(np.uint8)*255
# fill holes
cnts,_ = cv2.findContours(face, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
c = max(cnts, key=cv2.contourArea)
print('area', cv2.contourArea(c), 'npts', len(c))
hull = cv2.convexHull(c)
# boundary pts of the contour that lie on the convex hull (within 2px)
pts = c[:,0,:].astype(np.float32)
d = np.array([cv2.pointPolygonTest(hull, (float(x),float(y)), True) for x,y in pts])
on = pts[np.abs(d)<1.5]
print('on hull', len(on))
# RANSAC-ish: fit, drop outliers, refit
e = cv2.fitEllipse(on)
for it in range(5):
    (cx,cy),(MA,ma),ang = e
    # algebraic distance approx: transform to unit circle
    t = np.deg2rad(ang)
    ct,st = np.cos(t),np.sin(t)
    X = on[:,0]-cx; Y = on[:,1]-cy
    u = ( X*ct + Y*st)/(MA/2); v = (-X*st + Y*ct)/(ma/2)
    r = np.sqrt(u*u+v*v)
    keep = np.abs(r-1) < 0.006
    e = cv2.fitEllipse(on[keep])
    print(it, e, keep.sum())
np.save('ellipse.npy', np.array([e[0][0],e[0][1],e[1][0],e[1][1],e[2]]))
dbg = im.copy()
cv2.ellipse(dbg, e, (0,255,0), 2)
cv2.drawContours(dbg,[hull],-1,(255,0,255),1)
for x,y in on[keep]: cv2.circle(dbg,(int(x),int(y)),1,(0,255,255),-1)
cv2.imwrite('dbg_ellipse.png', dbg)
