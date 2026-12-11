import sys, pickle, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
v,t,l = pickle.load(open("renders/A_B_B.pkl","rb"))
tri = v[t]; cen=tri.mean(1)
n = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]); a = np.linalg.norm(n,axis=1)/2; n /= (2*a[:,None]+1e-12)
print("z     blue: xmin xmax ymin ymax")
for z0 in [-24.8,-24.5,-24.2,-23.9,-23.6,-23.3,-23.0,-22.5,-22,-21,-20,-19.5,-19,-18.5,-18,-15,-10,0,5]:
    m=(np.abs(cen[:,2]-z0)<0.15)&(l==1)
    P=cen[m]
    print(f"{z0:6.1f} {P[:,0].min():7.2f} {P[:,0].max():7.2f} {P[:,1].min():7.2f} {P[:,1].max():7.2f}  n={m.sum()}")
# blue tris outside column faces envelope (y<14.3 or y>33.7) above z=-22
m=(l==1)&(cen[:,2]>-22)&((cen[:,1]<14.3)|(cen[:,1]>33.7))
print("blue outside y-envelope above z=-22:", m.sum(), a[m].sum().round(2))
m=(l==3)&(cen[:,2]>-22)&((cen[:,1]>14.75)&(cen[:,1]<33.25))&(np.abs(n[:,1])>0.9)
print("red on column y faces (inside envelope):", m.sum(), a[m].sum().round(2))
