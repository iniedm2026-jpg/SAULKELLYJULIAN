import sys, pickle, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
v,t,l = pickle.load(open("renders/A_B_B.pkl","rb"))
tri = v[t]
n = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]); a = np.linalg.norm(n,axis=1)/2; n /= (2*a[:,None]+1e-12)
cen = tri.mean(1)
def stats(mask, axis, label):
    vals = cen[mask][:,axis]; w=a[mask]
    if len(vals)==0: print(label,"none"); return
    h = collections.Counter()
    for x,ww in zip(np.round(vals,1), w): h[x]+=ww
    print(label, "n=",mask.sum(), "area", w.sum().round(1), "top:", [(k,round(x,1)) for k,x in h.most_common(6)])
for col in (1,3):
    stats((l==col)&(n[:,1]<-0.97), 1, f"col{col} front(-y) y:")
    stats((l==col)&(n[:,1]>0.97), 1, f"col{col} back(+y) y:")
    stats((l==col)&(n[:,0]>0.9), 0, f"col{col} +x x:")
    stats((l==col)&(n[:,0]<-0.97), 0, f"col{col} -x x:")
# plane fit for +x faces (tilted)
for col in (1,3):
    m=(l==col)&(n[:,0]>0.9)&(np.abs(n[:,1])<0.1)
    P=cen[m]; 
    if len(P)>3:
        c=P.mean(0); u,s,vt=np.linalg.svd(P-c); nn=vt[2]; 
        print("plane +x col",col,"normal",nn.round(4),"d",(nn@c).round(3),"rms",np.sqrt(((P-c)@nn)**2).mean().round(4), "z range", P[:,2].min().round(2),P[:,2].max().round(2), "y range",P[:,1].min().round(2),P[:,1].max().round(2))
# red edge faces
for nm,(lo,hi) in {"upper edge":((-1,0.4),(-0.4,1)),"lower edge":((0.3,-1),(1,-0.4))}.items():
    m=(l==3)&(n[:,0]>lo[0])&(n[:,0]<hi[0])&(n[:,2]>lo[1])&(n[:,2]<hi[1])&(np.abs(n[:,1])<0.5)
    P=cen[m]
    c=P.mean(0); u,s,vt=np.linalg.svd(P-c); nn=vt[2]
    print(nm, m.sum(), "area", a[m].sum().round(1), "normal", nn.round(4), "d", (nn@c).round(3), "rms", np.sqrt((((P-c)@nn)**2).mean()).round(4), "x",P[:,0].min().round(2),P[:,0].max().round(2),"z",P[:,2].min().round(2),P[:,2].max().round(2))
