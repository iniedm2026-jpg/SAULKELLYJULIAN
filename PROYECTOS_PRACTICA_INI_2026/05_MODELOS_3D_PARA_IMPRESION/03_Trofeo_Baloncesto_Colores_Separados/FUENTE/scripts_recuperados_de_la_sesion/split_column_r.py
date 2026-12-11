import sys, time, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, manifold3d as mf, m3f, geom
depth = float(sys.argv[2]); tol=float(sys.argv[3])
t0=time.time()
o = m3f.load_objects("orig/3D/Objects/object_21.model")['15']
v,t = o['verts'], o['tris']
lab = pickle.load(open("work/object_21_15_clean.pkl","rb"))
piece = geom.to_mf(v,t)
T, nreg, sk = geom.thicken_patch_regions(v, t, lab==3, lab==0, depth, ang_tol_deg=tol)
print("regions", nreg, "skipped", sk, "union time", round(time.time()-t0,1), "T", T.status(), T.num_tri())
blue = piece - T
comps = blue.decompose()
blue_main = max(comps, key=lambda x: x.volume())
red = piece - blue_main
print("bool time", round(time.time()-t0,1))
for nm,mm in [("piece",piece),("red",red),("blue",blue_main)]:
    cc = mm.decompose()
    print(nm, mm.status(), "vol", round(mm.volume(),4), "area", round(mm.surface_area(),3), "tris", mm.num_tri(), "comps", len(cc), sorted([round(x.volume(),5) for x in cc], reverse=True)[:6])
print("blue dropped comps:", len(comps)-1, "vol", round(sum(x.volume() for x in comps)-blue_main.volume(),6))
print("vol check", red.volume()+blue_main.volume()-piece.volume())
pickle.dump({"red":geom.from_mf(red), "blue":geom.from_mf(blue_main)}, open(f"work/column_split_r{depth}.pkl","wb"))
