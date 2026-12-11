# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys,numpy as np,cv2,time
sys.path.insert(0,'scripts')
from render import raster, shade
d=np.load('cache/leaves_all.npz'); tri=d['tri'].astype(np.float64); st=d['state']; pc=d['piece']; names=d['names']
res=float(sys.argv[1]) if len(sys.argv)>1 else 0.5
# orientacion de la panoramica: r10 a la izquierda, c3 arriba (giro 180 grados respecto a X+ derecha / Y+ arriba)
W=int(np.ceil(2860.5/res)); H=int(np.ceil(625/res))
scr=np.empty_like(tri)
scr[...,0]=(2860.5-tri[...,1])/res; scr[...,1]=(312.5-tri[...,0])/res; scr[...,2]=tri[...,2]
t=time.time(); zb,ib=raster(scr,W,H); print('raster',time.time()-t,'holes',(ib<0).sum())
np.savez_compressed('cache/top_%.2f.npz'%res,zb=zb,ib=ib)
img=shade(tri,st,ib,zworld=zb)
out=(img[...,::-1]*255).astype(np.uint8)
cv2.imwrite('cache/top_color_%.2f.png'%res,out)
pid=np.where(ib>=0,pc[np.clip(ib,0,None)],-1); np.save('cache/top_pid_%.2f.npy'%res,pid)

# mapa de estado visible (1 crema, 2 rojo de capa completa, 3 azul, 4 verde) para comparaciones
from colormodel import RED_BANDS, Z0
S=np.where(ib>=0,st[np.clip(ib,0,None)],0).astype(np.uint8); S[S==0]=1; S[ib<0]=0
hz=zb-Z0; inb=np.zeros(S.shape,bool)
for a,b in RED_BANDS: inb|=(hz>=a)&(hz<b)
S[(S==1)&inb]=2
np.save('cache/top_state_%.2f.npy'%res,S)
