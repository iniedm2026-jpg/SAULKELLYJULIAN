import sys, pickle, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
v,t,l = pickle.load(open("renders/A_B_B.pkl","rb"))
tri = v[t]; cen=tri.mean(1)
n = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]); a = np.linalg.norm(n,axis=1)/2; n /= (2*a[:,None]+1e-12)
# perfil: para cada franja z, extremos en x,y del material (por vértices)
print("z      xmin   xmax   ymin   ymax  | red: xmin xmax")
for z0 in np.arange(-24.8, 9.8, 1.0):
    m = np.abs(v[:,2]-z0)<0.5
    if not m.any(): continue
    P=v[m]
    rm = np.abs(cen[:,2]-z0)<0.5
    r = cen[rm & (l==3)]
    rs = f"{r[:,0].min():6.2f} {r[:,0].max():6.2f} n={len(r)}" if len(r) else "-"
    print(f"{z0:6.1f} {P[:,0].min():6.2f} {P[:,0].max():6.2f} {P[:,1].min():6.2f} {P[:,1].max():6.2f} | {rs}")
# red tris with x<-5
m=(l==3)&(cen[:,0]<-5)
print("red x<-5:", m.sum(), a[m].sum().round(2), "z", cen[m][:,2].min() if m.any() else None, cen[m][:,2].max() if m.any() else None, "y", np.unique(np.round(cen[m][:,1])) if m.any() else None)
