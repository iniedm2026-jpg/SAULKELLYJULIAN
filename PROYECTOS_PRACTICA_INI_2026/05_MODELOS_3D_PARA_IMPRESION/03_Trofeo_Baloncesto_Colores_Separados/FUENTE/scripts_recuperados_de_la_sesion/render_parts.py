import sys, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, cv2, render
src=sys.argv[2]; out=sys.argv[3]; cmap=eval(sys.argv[4])
views=[tuple(map(float,x.split(','))) for x in sys.argv[5].split(';')]
lo = eval(sys.argv[6]) if len(sys.argv)>6 else None
hi = eval(sys.argv[7]) if len(sys.argv)>7 else None
parts=pickle.load(open(src,"rb"))
V=[];T=[];L=[];off=0
for k,(v,t) in parts.items():
    V.append(v);T.append(t+off);L.append(np.full(len(t),cmap[k]));off+=len(v)
V=np.vstack(V);T=np.vstack(T);L=np.concatenate(L)
if lo is not None:
    c=V[T].mean(1); m=np.all((c>=np.array(lo))&(c<=np.array(hi)),axis=1); T=T[m]; L=L[m]
    u,inv=np.unique(T,return_inverse=True); V=V[u]; T=inv.reshape(-1,3)
c=(V.min(0)+V.max(0))/2
imgs=[render.render(V-c,T,L,azim=a,elev=e,size=600) for a,e in views]
cv2.imwrite(out, render.grid(imgs,min(3,len(imgs))))
