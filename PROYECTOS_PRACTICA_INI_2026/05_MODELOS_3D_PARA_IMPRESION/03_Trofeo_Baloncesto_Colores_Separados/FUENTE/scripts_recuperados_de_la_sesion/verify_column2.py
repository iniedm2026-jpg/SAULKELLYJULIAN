import sys, time, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, m3f, geom, verify
o = m3f.load_objects("orig/3D/Objects/object_21.model")['15']
v,t = o['verts'], o['tris']
lab = pickle.load(open("work/object_21_15_clean.pkl","rb"))
lab_eff = np.where(lab==0, 1, lab)
sp = pickle.load(open(sys.argv[2],"rb"))
tol=float(sys.argv[4])
parts = {"red":(geom.to_mf(*sp["red"]),3), "blue":(geom.to_mf(*sp["blue"]),1)}
conf, w, pts, exp, got = verify.verify(v,t,lab_eff,parts,n_samples=int(sys.argv[3]),tol=tol)
zb = v[:,2].min()
onbot = np.abs(pts[:,2]-zb)<1e-3
for k,c in sorted(conf.items()): print("expected",k[0],"got",k[1],"n",c)
m=(exp==1)&(got==3)
print("blue->red on bottom cut face:", (m&onbot).sum(), " elsewhere:", (m&~onbot).sum())
if (m&~onbot).any(): print("   elsewhere pts:", np.round(pts[m&~onbot][:15],2))
m=got==-1
print("unresolved:", m.sum(), "on bottom:", (m&onbot).sum())
if m.any(): print("   pts:", np.round(pts[m][:10],3))
