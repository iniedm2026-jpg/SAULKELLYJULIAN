import sys, pickle, time
sys.path.insert(0, sys.argv[1])
import numpy as np, cv2, zbuf, render
src=sys.argv[2]; out=sys.argv[3]; cmap=eval(sys.argv[4])
views=[tuple(map(float,x.split(','))) for x in sys.argv[5].split(';')]
size=int(sys.argv[6]) if len(sys.argv)>6 else 500
parts=pickle.load(open(src,"rb"))
V=[];T=[];L=[];off=0
for k,(v,t) in parts.items():
    if k not in cmap: continue
    V.append(v);T.append(t+off);L.append(np.full(len(t),cmap[k]));off+=len(v)
V=np.vstack(V);T=np.vstack(T);L=np.concatenate(L)
c=(V.min(0)+V.max(0))/2
t0=time.time()
imgs=[zbuf.render_z(V-c,T,L,azim=a,elev=e,size=size) for a,e in views]
cv2.imwrite(out, render.grid(imgs,min(3,len(imgs))))
print("render secs", round(time.time()-t0,1))
