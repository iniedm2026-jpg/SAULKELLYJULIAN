# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
# Build final warped panorama at 2 px/mm in "pano-view digital frame" (rows i: X=312.5-i mm, cols j: Y=2860.5-j mm)
P=cv2.imread('ref/1906/20260930_110318.jpg')
di=np.load('an/field_di.npy'); dj=np.load('an/field_dj.npy')
H,W=1250,5722
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
im=(yy+0.5)/2-0.5; jm=(xx+0.5)/2-0.5   # mm grid coords (1mm grid index)
Di=cv2.remap(di,jm,im,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
Dj=cv2.remap(dj,jm,im,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# 1mm grid index (i,j) -> pano full-res: u=742+4.96*j, v=283+4.86*i (WARP_INVERSE_MAP of affine w/ pixel centers ~)
pi=im+Di; pj=jm+Dj
u=(742+4.96*pj).astype(np.float32); v=(283+4.86*pi).astype(np.float32)
out=cv2.remap(P,u,v,cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# light anti-alias: precompute blurred source
cv2.imwrite('an/pano_reg2.png',out)
np.save('an/pano_map_u.npy',u[::2,::2]); np.save('an/pano_map_v.npy',v[::2,::2])
print(out.shape)
