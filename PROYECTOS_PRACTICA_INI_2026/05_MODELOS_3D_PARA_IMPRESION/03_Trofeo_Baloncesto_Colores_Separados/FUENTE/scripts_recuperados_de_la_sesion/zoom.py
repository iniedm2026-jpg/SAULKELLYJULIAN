import sys, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, cv2, render
name=sys.argv[2]; out=sys.argv[3]
lo=np.array(eval(sys.argv[4])); hi=np.array(eval(sys.argv[5])); az=float(sys.argv[6]); el=float(sys.argv[7])
edges = len(sys.argv)<=8 or sys.argv[8]!='0'
if name.endswith('.pkl'):
    v,t,l = pickle.load(open(name,"rb"))
else:
    v,t,l = pickle.load(open(f"renders/{name}.pkl","rb"))
c=v[t].mean(1); m=np.all((c>=lo)&(c<=hi),axis=1)
tt=t[m]; u,inv=np.unique(tt,return_inverse=True)
vv=v[u]; tt=inv.reshape(-1,3)
img=render.render(vv-(lo+hi)/2,tt,l[m],azim=az,elev=el,size=900,edges=edges)
cv2.imwrite(out,img)
