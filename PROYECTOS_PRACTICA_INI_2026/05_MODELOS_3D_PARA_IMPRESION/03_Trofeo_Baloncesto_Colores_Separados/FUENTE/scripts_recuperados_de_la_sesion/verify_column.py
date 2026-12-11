import sys, time, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, m3f, geom, verify
t0=time.time()
o = m3f.load_objects("orig/3D/Objects/object_21.model")['15']
v,t = o['verts'], o['tris']
lab = pickle.load(open("work/object_21_15_clean.pkl","rb"))
lab_eff = np.where(lab==0, 1, lab)  # caras de corte sin pintar -> color por defecto del objeto (azul)
sp = pickle.load(open(sys.argv[2],"rb"))
parts = {"red":(geom.to_mf(*sp["red"]),3), "blue":(geom.to_mf(*sp["blue"]),1)}
conf, w, pts, exp, got = verify.verify(v,t,lab_eff,parts,n_samples=int(sys.argv[3]))
print("time", round(time.time()-t0,1))
for k,c in sorted(conf.items()): print("expected",k[0],"got",k[1],"n",c,"~area mm2",round(c*w,2))
bad = (exp!=got)&(got>=0)
pickle.dump((pts[bad],exp[bad],got[bad]), open("work/col_bad.pkl","wb"))
if bad.any():
    P=pts[bad]
    print("mismatch pts bbox", P.min(0).round(2), P.max(0).round(2))
    # dónde: rojo esperado->azul, y azul esperado->rojo
    for e,g in [(1,3),(3,1)]:
        m=(exp==e)&(got==g)
        if m.any():
            print(f" exp {e} got {g}: z values", np.round(np.sort(pts[m][:,2])[:20],2), "y", np.round(np.sort(pts[m][:,1])[:10],2))
