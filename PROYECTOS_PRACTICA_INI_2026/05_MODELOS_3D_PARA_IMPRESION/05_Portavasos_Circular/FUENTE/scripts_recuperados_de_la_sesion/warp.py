import cv2, numpy as np
im = cv2.imread(r'D:\portavasos\Portavaso.png')
cx,cy,MA,ma,ang = np.load('ellipse.npy')
RF = 46.5            # radio interior (cara) en mm
S  = 20.0            # px/mm en imagen rectificada
N  = 2000            # cubre +-50 mm
t = np.deg2rad(ang)
Rm = np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])   # ejes elipse -> imagen
D  = np.diag([RF/(MA/2), RF/(ma/2)])
A  = Rm @ D @ Rm.T          # imagen(px, centrado) -> mm (y abajo)
# design (u,v) px in output -> mm: x=(u-N/2)/S, y_down=(v-N/2)/S ; image = A^-1 * mm + c
Ai = np.linalg.inv(A)
M = np.zeros((2,3))
M[:,:2] = Ai / S
M[:,2]  = np.array([cx,cy]) - Ai @ np.array([N/2,N/2]) / S
out = cv2.warpAffine(im, M, (N,N), flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP, borderValue=(200,200,200))
cv2.imwrite('rect.png', out)
np.save('warpM.npy', M)
small = cv2.resize(out,(1000,1000),interpolation=cv2.INTER_AREA)
# grid every 10mm
for k in range(-50,51,10):
    p = int((k+50)*10)
    cv2.line(small,(p,0),(p,999),(0,200,0) if k else (0,0,255),1)
    cv2.line(small,(0,p),(999,p),(0,200,0) if k else (0,0,255),1)
cv2.circle(small,(500,500),int(46.5*10),(255,0,255),1)
cv2.imwrite('rect_grid.png', small)
