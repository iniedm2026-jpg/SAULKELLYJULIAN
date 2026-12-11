# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys,time,numpy as np; sys.path.insert(0,'scripts')
from stlio import read_stl; from paint import paint_faces
tri,_,_=read_stl('stl/piece_c2_r6.stl')
v=tri.reshape(-1,3); u,inv=np.unique(v,axis=0,return_inverse=True); F=inv.reshape(-1,3)
t=time.time(); out,n=paint_faces(u,F); print('refined faces',n,'time',time.time()-t)
L=[len(s) for s in out]; print('painted',sum(1 for s in out if s),'total chars',sum(L),'max',max(L))
