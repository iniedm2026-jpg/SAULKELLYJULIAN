import sys, pickle, collections
sys.path.insert(0, sys.argv[1])
import numpy as np, m3f
v,t,l = pickle.load(open("renders/A_B_B.pkl","rb"))
tri = v[t]
n = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]); a = np.linalg.norm(n,axis=1)/2; n /= (2*a[:,None]+1e-12)
cen = tri.mean(1)
print("bbox", v.min(0), v.max(0))
for col in (1,3,0):
    m = l==col
    # cluster normals roughly
    q = np.round(n[m]*4)/4
    keys = collections.Counter()
    for k, ar in zip(map(tuple,q), a[m]): keys[k]+=ar
    print("col",col,"area",a[m].sum().round(1))
    for k,ar in keys.most_common(12): print("   n~",k, round(ar,1))
