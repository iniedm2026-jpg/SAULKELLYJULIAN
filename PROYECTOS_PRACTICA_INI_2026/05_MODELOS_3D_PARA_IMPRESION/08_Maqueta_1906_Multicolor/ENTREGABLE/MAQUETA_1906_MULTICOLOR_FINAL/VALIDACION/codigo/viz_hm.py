# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np, cv2
d=np.load('an/heightmap_0.5.npz'); z=d['z'][:-1]; ib=d['id'][:-1]; names=d['names']
z=np.where(np.isinf(z),np.nan,z)
gy,gx=np.gradient(np.nan_to_num(z,nan=-24.39),0.5)
# hillshade
az,alt=np.radians(315),np.radians(45)
slope=np.arctan(np.hypot(gx,gy)); aspect=np.arctan2(-gx,gy)
hs=np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-aspect)
hs=np.clip(hs,0,1)
zn=(z+16.5)/(41); 
import matplotlib.cm as cm
col=cm.terrain(np.clip(zn,0,1))[:,:,:3]*(0.4+0.6*hs[:,:,None])
img=(col*255).astype(np.uint8)[:,:,::-1].copy()
# boundaries
edge=np.zeros_like(ib,bool); edge[:-1]|=ib[:-1]!=ib[1:]; edge[:,:-1]|=ib[:,:-1]!=ib[:,1:]
img[edge]=(0,0,0)
for k,n in enumerate(names):
    ys,xs=np.where(ib==k); cy,cx=int(ys.mean()),int(xs.mean())
    cv2.putText(img,n.replace('piece_',''),(cx-90,cy),cv2.FONT_HERSHEY_SIMPLEX,1.6,(255,255,255),5)
    cv2.putText(img,n.replace('piece_',''),(cx-90,cy),cv2.FONT_HERSHEY_SIMPLEX,1.6,(0,0,0),2)
# image row index = y increasing downward. Y=0 at top.
cv2.imwrite('an/hm_raw.png',img)
# rotated: long axis horizontal -> y along x
rot=cv2.rotate(img,cv2.ROTATE_90_COUNTERCLOCKWISE)
cv2.imwrite('an/hm_rot.jpg',cv2.resize(rot,None,fx=0.35,fy=0.35,interpolation=cv2.INTER_AREA))
