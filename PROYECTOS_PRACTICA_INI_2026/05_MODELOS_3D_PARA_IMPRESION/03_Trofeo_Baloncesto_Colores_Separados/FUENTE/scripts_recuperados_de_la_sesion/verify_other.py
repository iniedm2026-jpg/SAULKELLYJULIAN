import sys, time, pickle, collections
sys.path.insert(0, sys.argv[1])
import numpy as np, m3f, geom, verify
t0=time.time()
# ---- aro
o = m3f.load_objects("orig/3D/Objects/object_18.model")['19']
v,t = o['verts'], o['tris']
lab = geom.labels_from_paint(o['paint'])
lab = geom.cleanup_labels(v,t,lab,min_area=5.0)
print("hoop cleaned labels", dict(zip(*np.unique(lab,return_counts=True))), round(time.time()-t0,1))
lab_eff = np.where(lab==0, 2, lab)   # cara de corte del soporte -> blanco
sp = pickle.load(open("work/hoop_split.pkl","rb"))
parts = {"orange":(geom.to_mf(*sp["orange"]),4), "white":(geom.to_mf(*sp["white"]),2)}
conf, w, pts, exp, got = verify.verify(v,t,lab_eff,parts,n_samples=40000,tol=0.02)
print("HOOP (area/sample %.4f mm2)" % w)
for k,c in sorted(conf.items()): print("  expected",k[0],"got",k[1],"n",c,"~mm2",round(c*w,2))
# ---- cabezal
o = m3f.load_objects("orig/3D/Objects/object_20.model")['3']
v,t = o['verts'], o['tris']
lab = geom.labels_from_paint(o['paint'])
fn,_ = geom.face_normals(v,t); cen=v[t].mean(1)
end = (lab==0)&(fn[:,1]<-0.99)&(np.abs(cen[:,1]+10.696)<0.01)
lab_eff = np.where(end, 2, np.where(lab==0, 1, lab))
sp = pickle.load(open("work/head_split.pkl","rb"))
parts = {"white":(geom.to_mf(*sp["white"]),2), "blue":(geom.to_mf(*sp["blue"]),1)}
conf, w, pts, exp, got = verify.verify(v,t,lab_eff,parts,n_samples=40000,tol=0.02)
print("HEAD (area/sample %.4f mm2)" % w)
for k,c in sorted(conf.items()): print("  expected",k[0],"got",k[1],"n",c,"~mm2",round(c*w,2))
print("time", round(time.time()-t0,1))
